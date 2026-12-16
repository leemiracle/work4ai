<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · extra page Ollama Backend · fetched 2026-11-19 -->

# Ollama Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lightmem/factory/memory_manager/factory.py](src/lightmem/factory/memory_manager/factory.py)
- [src/lightmem/factory/memory_manager/ollama.py](src/lightmem/factory/memory_manager/ollama.py)

</details>



This document describes the Ollama backend for memory management in LightMem. The Ollama backend enables local model deployment using Ollama's inference server, providing a privacy-focused alternative to cloud-based LLM APIs. For configuration of other memory manager backends, see [OpenAI Backend](#4.4.1), [Transformers and vLLM Backends](#4.4.2), and [DeepSeek Backend](#4.4.4). For general memory manager configuration concepts, see [Memory Manager Configuration](#4.4).

## Overview

The `OllamaManager` class implements the memory manager interface for Ollama-based local models. Ollama provides a simplified API for running large language models locally with efficient resource management. This backend is particularly useful when:

- Privacy requirements prevent cloud API usage
- Local inference is preferred for cost or latency reasons
- Working with models specifically optimized for Ollama deployment

Sources: [src/lightmem/factory/memory_manager/ollama.py:1-196]()

## Installation Requirements

The Ollama backend requires the `ollama` Python library (version >= 0.6.0 recommended). This dependency is optional in the main package and must be installed separately:

```bash
pip install ollama
```

Additionally, the Ollama server must be installed and running on the target host. The manager will connect to the Ollama API endpoint (default: `http://localhost:11434`).

If the `ollama` library is not installed, importing the `OllamaManager` raises an `ImportError` with installation instructions.

Sources: [src/lightmem/factory/memory_manager/ollama.py:5-8]()

## Component Architecture

**OllamaManager Architecture**

```mermaid
graph TB
    subgraph "Configuration Layer"
        BMC["BaseMemoryManagerConfig"]
    end
    
    subgraph "Factory Registration"
        MMF["MemoryManagerFactory"]
        Mapping["_MODEL_MAPPING<br/>'ollama' -> OllamaManager"]
    end
    
    subgraph "OllamaManager Class"
        OM["OllamaManager"]
        Client["ollama.Client"]
        ParseResp["_parse_response()"]
        GenResp["generate_response()"]
        MetaExtract["meta_text_extract()"]
    end
    
    subgraph "Ollama Server"
        OServer["Ollama API<br/>http://localhost:11434"]
        Models["Local Models<br/>llama3, mistral, etc."]
    end
    
    subgraph "Memory Pipeline"
        LM["LightMemory"]
        Extract["Memory Extraction"]
        Update["Memory Updates"]
    end
    
    BMC --> OM
    MMF --> Mapping
    Mapping --> OM
    
    OM --> Client
    OM --> ParseResp
    OM --> GenResp
    OM --> MetaExtract
    
    Client --> OServer
    OServer --> Models
    
    GenResp --> Client
    ParseResp --> GenResp
    
    MetaExtract --> GenResp
    
    LM --> Extract
    LM --> Update
    Extract --> MetaExtract
    Update --> MetaExtract
```

Sources: [src/lightmem/factory/memory_manager/ollama.py:14-16](), [src/lightmem/factory/memory_manager/factory.py:7-14]()

## Configuration

The `OllamaManager` is configured using `BaseMemoryManagerConfig`. In the configuration JSON, specify `model_name: "ollama"` to select this backend, then provide Ollama-specific settings in the `configs` section.

**Key Configuration Parameters**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `model` | `str` | Yes | None | Ollama model name (e.g., "llama3", "mistral", "qwen2.5") |
| `host` | `str` | No | `"http://localhost:11434"` | Ollama server URL |
| `seed` | `int` | No | None | Random seed for reproducibility |
| `temperature` | `float` | No | Varies | Sampling temperature (0.0 = deterministic) |
| `max_tokens` | `int` | No | Varies | Maximum tokens in response |
| `top_k` | `int` | No | None | Top-K sampling parameter |
| `top_p` | `float` | No | None | Nucleus sampling parameter |
| `stop` | `List[str]` | No | None | Stop sequences |
| `num_gpu` | `int` | No | None | Number of GPUs to use |
| `main_gpu` | `int` | No | None | Main GPU index |

**Example Configuration**

```json
{
  "memory_manager": {
    "model_name": "ollama",
    "configs": {
      "model": "qwen2.5:7b",
      "host": "http://localhost:11434",
      "temperature": 0.7,
      "max_tokens": 2048,
      "seed": 42,
      "num_gpu": 1
    }
  }
}
```

The `model` parameter must reference a model available in your Ollama installation. Refer to [https://ollama.com/docs/models](https://ollama.com/docs/models) for available models.

Sources: [src/lightmem/factory/memory_manager/ollama.py:15-21](), [src/lightmem/factory/memory_manager/ollama.py:78-104]()

## Initialization

The `OllamaManager` constructor takes a `BaseMemoryManagerConfig` and initializes the Ollama client:

```python
def __init__(self, config: BaseMemoryManagerConfig):
    self.config = config
    
    if not self.config.model:
        raise ValueError("Ollama model is not specified...")
    
    self.client = ollama.Client(host=self.config.host or "http://localhost:11434")
```

The client connects to the Ollama server at the specified `host`. If no host is provided, it defaults to `http://localhost:11434`. The manager validates that a model name is specified; otherwise, it raises a `ValueError` with guidance to the Ollama models documentation.

Sources: [src/lightmem/factory/memory_manager/ollama.py:15-21]()

## Response Generation and Processing

**Request Flow Diagram**

```mermaid
flowchart TD
    Start["generate_response()"] --> ValidateClient{Client<br/>initialized?}
    ValidateClient -->|No| Error["Raise ValueError"]
    ValidateClient -->|Yes| BuildParams["Build params dict<br/>model, messages, seed, etc."]
    
    BuildParams --> CallAPI["client.chat()<br/>Send to Ollama server"]
    
    CallAPI --> Response["Raw response from<br/>ollama.Client.chat()"]
    
    Response --> ParseCheck{Tools<br/>provided?}
    
    ParseCheck -->|Yes| ParseTools["_parse_response()<br/>Extract tool_calls"]
    ParseCheck -->|No| ParseText["_parse_response()<br/>Extract content only"]
    
    ParseTools --> StructuredResp["Return dict:<br/>{content, tool_calls}"]
    ParseText --> TextResp["Return string:<br/>message content"]
    
    StructuredResp --> End["Processed response"]
    TextResp --> End
```

Sources: [src/lightmem/factory/memory_manager/ollama.py:55-109]()

### generate_response() Method

The `generate_response()` method is the primary interface for generating LLM responses. It accepts:

- `messages`: List of message dictionaries with `role` and `content` fields
- `response_format`: Optional format specification for structured outputs
- `tools`: Optional list of tool definitions for function calling
- `think`: Optional parameter for thinking/reasoning level

The method constructs a request to the Ollama server using the `client.chat()` API, passing configuration parameters through the `options` dictionary. The Ollama-specific `options` include GPU configuration (`num_gpu`, `main_gpu`) and generation parameters.

Sources: [src/lightmem/factory/memory_manager/ollama.py:55-109]()

### _parse_response() Method

The `_parse_response()` method processes raw Ollama responses differently based on whether tools are used:

**With Tools**: Extracts both content and tool calls into a structured dictionary:
```python
{
    "content": "...",
    "tool_calls": [
        {"name": "tool_name", "arguments": {...}}
    ]
}
```

**Without Tools**: Returns the message content directly as a string.

This parsing strategy follows the Ollama tool support pattern documented at [https://ollama.com/blog/tool-support](https://ollama.com/blog/tool-support).

Sources: [src/lightmem/factory/memory_manager/ollama.py:23-53]()

## Memory Extraction Process

The `meta_text_extract()` method implements parallel memory extraction from conversation segments. This method is called by the LightMemory core during the memory extraction phase of the pipeline (see [Memory Processing Pipeline](#3.2)).

**Memory Extraction Flow**

```mermaid
flowchart TD
    Start["meta_text_extract()"] --> InputCheck{extract_list<br/>empty?}
    InputCheck -->|Yes| ReturnEmpty["Return []"]
    InputCheck -->|No| SetWorkers["Set max_workers<br/>min(len(extract_list), 5)"]
    
    SetWorkers --> ThreadPool["ThreadPoolExecutor<br/>Parallel processing"]
    
    ThreadPool --> ProcessLoop["For each api_call_segments"]
    
    ProcessLoop --> Concatenate["concatenate_messages()<br/>Based on messages_use"]
    
    Concatenate --> BuildPrompt["Build user_prompt<br/>with topic segments"]
    
    BuildPrompt --> CallGenerate["generate_response()<br/>with system + user prompt"]
    
    CallGenerate --> CleanResp["clean_response()<br/>Parse JSON output"]
    
    CleanResp --> BuildResult["Build result dict:<br/>{input_prompt,<br/>output_prompt,<br/>cleaned_result}"]
    
    BuildResult --> ErrorCheck{Error<br/>occurred?}
    ErrorCheck -->|Yes| ReturnEmpty2["Return empty structure"]
    ErrorCheck -->|No| ReturnResult["Return results list"]
    
    ReturnEmpty --> End["Complete"]
    ReturnResult --> End
    ReturnEmpty2 --> End
```

Sources: [src/lightmem/factory/memory_manager/ollama.py:111-195]()

### Method Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `system_prompt` | `str` | System prompt for metadata generation instructions |
| `extract_list` | `List[List[List[Dict]]]` | Nested list of message segments organized by API call and topic |
| `messages_use` | `Literal["user_only", "assistant_only", "hybrid"]` | Strategy for filtering messages by role |

### Message Concatenation Strategy

The `concatenate_messages()` helper function filters and formats messages based on the `messages_use` parameter:

- **`"user_only"`**: Includes only user messages
- **`"assistant_only"`**: Includes only assistant messages  
- **`"hybrid"`**: Includes both user and assistant messages

Each message is formatted as: `{sequence_number}.{role}: {content}`

This allows flexible memory extraction strategies depending on whether memories should be derived from user statements, assistant responses, or the entire conversation context.

Sources: [src/lightmem/factory/memory_manager/ollama.py:131-152]()

### Parallel Processing

The method uses `concurrent.futures.ThreadPoolExecutor` to process multiple segments in parallel. The number of worker threads is limited to `min(len(extract_list), 5)` to balance throughput with resource usage.

Each segment group is processed by `process_segment_wrapper()`, which:
1. Concatenates multiple topic segments into a single prompt
2. Calls `generate_response()` with the system and user prompts
3. Cleans the response using `clean_response()` utility
4. Returns a structured result with input/output prompts and cleaned results

If any segment fails during processing, the method catches the exception and returns an empty structure for that segment, allowing the batch to continue processing.

Sources: [src/lightmem/factory/memory_manager/ollama.py:154-195]()

## Factory Registration

The `OllamaManager` is registered in the `MemoryManagerFactory` through the `_MODEL_MAPPING` dictionary:

```python
_MODEL_MAPPING: Dict[str, str] = {
    "ollama": "lightmem.factory.memory_manager.ollama.OllamaManager",
    # ... other backends
}
```

To instantiate an `OllamaManager`, the factory:
1. Looks up `"ollama"` in `_MODEL_MAPPING`
2. Dynamically imports `lightmem.factory.memory_manager.ollama.OllamaManager`
3. Instantiates the class with the provided `BaseMemoryManagerConfig`

This allows users to select the Ollama backend by setting `model_name: "ollama"` in their configuration, without directly importing the manager class. For details on the factory pattern, see [Factory Pattern and Component Selection](#3.5).

Sources: [src/lightmem/factory/memory_manager/factory.py:7-14](), [src/lightmem/factory/memory_manager/factory.py:16-61]()

## Integration Example

**Complete Configuration to Code Flow**

```mermaid
flowchart LR
    Config["example.json<br/>model_name: ollama<br/>model: llama3"] --> FromConfig["LightMemory.from_config()"]
    
    FromConfig --> Factory["MemoryManagerFactory.from_config()"]
    
    Factory --> Lookup["_MODEL_MAPPING lookup"]
    
    Lookup --> Import["Dynamic import:<br/>OllamaManager"]
    
    Import --> Instantiate["OllamaManager(config)"]
    
    Instantiate --> ClientInit["ollama.Client(host)"]
    
    ClientInit --> Ready["OllamaManager ready"]
    
    Ready --> Extract["Memory extraction:<br/>meta_text_extract()"]
    
    Ready --> Update["Memory updates:<br/>generate_response()"]
```

When a user creates a `LightMemory` instance with an Ollama configuration:

1. The configuration specifies `model_name: "ollama"` and Ollama-specific parameters
2. `MemoryManagerFactory.from_config()` is called with the configuration
3. The factory looks up the `OllamaManager` class path in `_MODEL_MAPPING`
4. The manager is instantiated with the provided config
5. The manager initializes the `ollama.Client` connection
6. The manager is used throughout the memory lifecycle for extraction and updates

For usage examples with different LLM providers, see [Working with Different LLM Providers](#8.4).

Sources: [src/lightmem/factory/memory_manager/ollama.py:14-21](), [src/lightmem/factory/memory_manager/factory.py:16-61]()

---

