<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · extra page DeepSeek Backend · fetched 2026-11-19 -->

# DeepSeek Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lightmem/factory/memory_manager/deepseek.py](src/lightmem/factory/memory_manager/deepseek.py)

</details>



## Purpose and Scope

This document describes how to configure and use the DeepSeek API as a memory manager backend in LightMem. The DeepSeek backend enables memory extraction and updates using DeepSeek's language models, with optional support for OpenRouter routing.

For general memory manager configuration concepts, see [Memory Manager Configuration](#4.4). For other backend options, see [OpenAI Backend](#4.4.1), [Transformers and vLLM Backends](#4.4.2), and [Ollama Backend](#4.4.3).

---

## Overview

The `DeepseekManager` class provides an interface to DeepSeek's API for memory extraction and update operations. It leverages the OpenAI Python client library with a custom base URL, allowing seamless integration with DeepSeek's chat completion endpoints.

**Key characteristics:**
- Uses OpenAI-compatible API interface
- Default model: `deepseek-chat`
- Supports standard chat completion and tool calling
- Parallel processing for batch metadata extraction
- Optional OpenRouter integration for advanced routing

Sources: [src/lightmem/factory/memory_manager/deepseek.py:11-18]()

---

## Component Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        BMC["BaseMemoryManagerConfig"]
        APIKey["api_key"]
        BaseURL["deepseek_base_url"]
        Model["model (deepseek-chat)"]
    end
    
    subgraph "DeepseekManager"
        Init["__init__(config)"]
        Client["OpenAI client"]
        GenResp["generate_response()"]
        MetaExt["meta_text_extract()"]
        ParseResp["_parse_response()"]
    end
    
    subgraph "External Services"
        DeepSeekAPI["DeepSeek API<br/>api.deepseek.com/v1"]
        OpenRouterAPI["OpenRouter API<br/>(optional)"]
    end
    
    subgraph "Processing Flow"
        Messages["messages: List[Dict]"]
        ToolDef["tools (optional)"]
        ResponseFmt["response_format"]
        RawResp["Raw API Response"]
        ParsedResp["Parsed Response<br/>(str or dict)"]
    end
    
    BMC --> Init
    APIKey --> Client
    BaseURL --> Client
    Model --> GenResp
    
    Init --> Client
    Init --> GenResp
    Init --> MetaExt
    GenResp --> ParseResp
    
    Messages --> GenResp
    ToolDef --> GenResp
    ResponseFmt --> GenResp
    
    Client --> DeepSeekAPI
    Client --> OpenRouterAPI
    
    DeepSeekAPI --> RawResp
    OpenRouterAPI --> RawResp
    RawResp --> ParseResp
    ParseResp --> ParsedResp
    
    MetaExt --> GenResp
```

**Diagram**: DeepseekManager component structure showing configuration inputs, processing methods, and external API connections.

Sources: [src/lightmem/factory/memory_manager/deepseek.py:11-49]()

---

## Configuration

The `DeepseekManager` is configured through a `BaseMemoryManagerConfig` instance. The factory pattern automatically instantiates it when the backend type is set to `"deepseek"`.

### Required Configuration Fields

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| `api_key` | `str` | DeepSeek API key | Required |
| `model` | `str` | Model identifier | `"deepseek-chat"` |
| `deepseek_base_url` | `str` | API base URL | `"https://api.deepseek.com/v1"` |

### Optional Generation Parameters

| Field | Type | Description |
|-------|------|-------------|
| `temperature` | `float` | Sampling temperature |
| `max_tokens` | `int` | Maximum response tokens |
| `top_p` | `float` | Nucleus sampling parameter |

### Example Configuration

```json
{
  "memory_manager": {
    "backend": "deepseek",
    "api_key": "${DEEPSEEK_API_KEY}",
    "model": "deepseek-chat",
    "temperature": 0.7,
    "max_tokens": 2048,
    "top_p": 0.95
  }
}
```

Sources: [src/lightmem/factory/memory_manager/deepseek.py:12-18]()

---

## Client Initialization

The `DeepseekManager` initializes an OpenAI client with DeepSeek-specific configuration:

```mermaid
graph LR
    Config["BaseMemoryManagerConfig"] --> Extract["Extract Fields"]
    Extract --> APIKey["api_key"]
    Extract --> BaseURL["deepseek_base_url<br/>(default: api.deepseek.com/v1)"]
    Extract --> Model["model<br/>(default: deepseek-chat)"]
    
    APIKey --> ClientInit["OpenAI(api_key, base_url)"]
    BaseURL --> ClientInit
    
    ClientInit --> Client["self.client"]
    Model --> Client
```

**Diagram**: Client initialization flow extracting configuration and creating OpenAI client instance.

The base URL is automatically stripped of trailing slashes to ensure proper endpoint construction:

```python
self.base_url = (self.config.deepseek_base_url or "https://api.deepseek.com/v1").rstrip("/")
self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)
```

Sources: [src/lightmem/factory/memory_manager/deepseek.py:16-18]()

---

## OpenRouter Integration

The DeepSeek backend supports OpenRouter for advanced model routing and load balancing. OpenRouter integration is activated by setting the `OPENROUTER_API_KEY` environment variable.

### OpenRouter Configuration Fields

| Field | Type | Description | Required |
|-------|------|-------------|----------|
| `models` | `List[str]` | List of model identifiers for routing | Optional |
| `route` | `str` | Routing strategy | Optional |
| `site_url` | `str` | HTTP referer for tracking | Optional |
| `app_name` | `str` | Application title for tracking | Optional |

### OpenRouter Parameter Handling

When `OPENROUTER_API_KEY` is detected, the manager modifies API parameters:

1. **Model routing**: If `config.models` is set, it replaces the single `model` parameter with a `models` list
2. **Custom headers**: Adds `HTTP-Referer` and `X-Title` headers if site information is configured
3. **Route specification**: Sets the routing strategy via the `route` parameter

```mermaid
graph TD
    CheckEnv{{"OPENROUTER_API_KEY<br/>environment variable?"}}
    
    CheckEnv -->|Not Set| NormalParams["Use standard params:<br/>- model<br/>- messages<br/>- temperature<br/>- max_tokens<br/>- top_p"]
    
    CheckEnv -->|Set| ModelsCheck{{"config.models<br/>provided?"}}
    
    ModelsCheck -->|Yes| AddModels["Replace 'model' with 'models'<br/>Add 'route' parameter<br/>Remove single 'model'"]
    ModelsCheck -->|No| HeaderCheck
    
    AddModels --> HeaderCheck{{"config.site_url and<br/>config.app_name?"}}
    
    HeaderCheck -->|Yes| AddHeaders["Add extra_headers:<br/>- HTTP-Referer: site_url<br/>- X-Title: app_name"]
    HeaderCheck -->|No| UpdateParams
    
    AddHeaders --> UpdateParams["Update params with<br/>OpenRouter config"]
    UpdateParams --> APICall["Call OpenAI client with<br/>modified parameters"]
    
    NormalParams --> APICall
```

**Diagram**: OpenRouter parameter modification flow based on environment variables and configuration.

Sources: [src/lightmem/factory/memory_manager/deepseek.py:77-91]()

---

## generate_response() Method

The `generate_response()` method is the core interface for chat completion, supporting both text generation and tool calling.

### Method Signature

```python
def generate_response(
    self,
    messages: List[Dict[str, str]],
    response_format: Optional[Dict[str, str]] = None,
    tools: Optional[List[Dict]] = None,
    tool_choice: str = "auto",
) -> Optional[str]
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `messages` | `List[Dict[str, str]]` | Conversation messages with `role` and `content` |
| `response_format` | `Optional[Dict[str, str]]` | Response format specification (e.g., `{"type": "json_object"}`) |
| `tools` | `Optional[List[Dict]]` | Tool definitions for function calling |
| `tool_choice` | `str` | Tool selection strategy (default: `"auto"`) |

### Return Value

- **Without tools**: Returns the text content as a string
- **With tools**: Returns a dictionary containing:
  - `content`: The text response
  - `tool_calls`: List of tool calls with `name` and `arguments`

### API Call Flow

```mermaid
sequenceDiagram
    participant Caller
    participant GenResp as "generate_response()"
    participant Params as "Parameter Builder"
    participant Client as "OpenAI Client"
    participant API as "DeepSeek/OpenRouter API"
    participant Parser as "_parse_response()"
    
    Caller->>GenResp: messages, response_format, tools
    GenResp->>Params: Build base params<br/>(model, messages, temp, etc.)
    
    alt OpenRouter enabled
        Params->>Params: Modify for OpenRouter<br/>(models, route, headers)
    end
    
    alt response_format provided
        Params->>Params: Add response_format
    end
    
    alt tools provided
        Params->>Params: Add tools, tool_choice
    end
    
    GenResp->>Client: chat.completions.create(params)
    Client->>API: HTTP POST
    API-->>Client: Raw response
    Client-->>GenResp: Response object
    
    GenResp->>Parser: response, tools
    
    alt tools provided
        Parser->>Parser: Extract content + tool_calls
        Parser-->>GenResp: {"content": str, "tool_calls": list}
    else no tools
        Parser->>Parser: Extract content only
        Parser-->>GenResp: str
    end
    
    GenResp-->>Caller: Parsed response
```

**Diagram**: Complete request-response flow for generate_response() showing parameter building, API communication, and parsing.

Sources: [src/lightmem/factory/memory_manager/deepseek.py:50-102]()

---

## Response Parsing

The `_parse_response()` method handles two distinct response formats based on whether tools are used.

### Tool-Based Response Parsing

When tools are provided, the parser extracts both text content and tool calls:

```mermaid
graph TD
    RawResp["Raw API Response"] --> ToolCheck{"tools parameter<br/>provided?"}
    
    ToolCheck -->|No| ExtractText["Extract<br/>choices[0].message.content"]
    ExtractText --> ReturnStr["Return str"]
    
    ToolCheck -->|Yes| InitDict["Initialize dict:<br/>{content: str, tool_calls: []}"]
    InitDict --> ExtractContent["Extract<br/>choices[0].message.content"]
    ExtractContent --> CheckCalls{"message.tool_calls<br/>exists?"}
    
    CheckCalls -->|No| ReturnDict1["Return dict with<br/>empty tool_calls"]
    
    CheckCalls -->|Yes| IterCalls["Iterate tool_calls"]
    IterCalls --> ParseCall["For each tool_call:<br/>- Extract function.name<br/>- Parse function.arguments JSON"]
    ParseCall --> AppendCall["Append to tool_calls list:<br/>{name: str, arguments: dict}"]
    AppendCall --> ReturnDict2["Return dict"]
```

**Diagram**: Response parsing logic branching based on tool usage.

### Tool Call Structure

When tools are used, each tool call is structured as:

```json
{
  "name": "function_name",
  "arguments": {
    "param1": "value1",
    "param2": "value2"
  }
}
```

The arguments JSON string is automatically parsed into a dictionary for convenient access.

Sources: [src/lightmem/factory/memory_manager/deepseek.py:20-48]()

---

## meta_text_extract() Method

The `meta_text_extract()` method performs parallel metadata extraction from multiple conversation segments, optimized for batch processing.

### Method Signature

```python
def meta_text_extract(
    self,
    system_prompt: str,
    extract_list: List[List[List[Dict]]],
    messages_use: Literal["user_only", "assistant_only", "hybrid"] = "user_only"
) -> List[Optional[Dict]]
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `system_prompt` | `str` | System-level instruction for extraction |
| `extract_list` | `List[List[List[Dict]]]` | Three-level nested structure: API calls → Topic segments → Messages |
| `messages_use` | `Literal` | Message role filter: `"user_only"`, `"assistant_only"`, or `"hybrid"` |

### Three-Level Structure

```mermaid
graph TD
    ExtractList["extract_list: List[...]"] --> APICall1["API Call 1"]
    ExtractList --> APICall2["API Call 2"]
    ExtractList --> APICallN["API Call N"]
    
    APICall1 --> Topic1_1["Topic Segment 1"]
    APICall1 --> Topic1_2["Topic Segment 2"]
    APICall1 --> Topic1_M["Topic Segment M"]
    
    Topic1_1 --> Msg1_1_1["Message 1<br/>{role, content, sequence_number}"]
    Topic1_1 --> Msg1_1_2["Message 2"]
    Topic1_1 --> Msg1_1_K["Message K"]
    
    style ExtractList fill:#f9f9f9
    style APICall1 fill:#e6f3ff
    style Topic1_1 fill:#fff4e6
    style Msg1_1_1 fill:#f0f0f0
```

**Diagram**: Three-level nesting structure of extract_list parameter.

### Parallel Processing Architecture

```mermaid
graph TB
    Input["extract_list:<br/>List of API call segments"] --> CheckEmpty{"List empty?"}
    CheckEmpty -->|Yes| ReturnEmpty["Return []"]
    CheckEmpty -->|No| CalcWorkers["Calculate max_workers:<br/>min(len(extract_list), 5)"]
    
    CalcWorkers --> CreateExecutor["ThreadPoolExecutor<br/>(max_workers)"]
    CreateExecutor --> MapTasks["executor.map(<br/>process_segment_wrapper,<br/>extract_list)"]
    
    subgraph "Parallel Execution"
        Worker1["Worker Thread 1"] --> ProcessSeg1["Process API call 1"]
        Worker2["Worker Thread 2"] --> ProcessSeg2["Process API call 2"]
        Worker3["Worker Thread 3"] --> ProcessSeg3["Process API call 3"]
        Worker4["Worker Thread 4"] --> ProcessSeg4["Process API call 4"]
        Worker5["Worker Thread 5"] --> ProcessSeg5["Process API call 5"]
        
        ProcessSeg1 --> ConcatMsgs1["concatenate_messages()"]
        ProcessSeg2 --> ConcatMsgs2["concatenate_messages()"]
        ProcessSeg3 --> ConcatMsgs3["concatenate_messages()"]
        ProcessSeg4 --> ConcatMsgs4["concatenate_messages()"]
        ProcessSeg5 --> ConcatMsgs5["concatenate_messages()"]
        
        ConcatMsgs1 --> BuildPrompt1["Build user prompt:<br/>--- Topic 1 ---<br/>--- Topic 2 ---"]
        ConcatMsgs2 --> BuildPrompt2["Build user prompt"]
        ConcatMsgs3 --> BuildPrompt3["Build user prompt"]
        ConcatMsgs4 --> BuildPrompt4["Build user prompt"]
        ConcatMsgs5 --> BuildPrompt5["Build user prompt"]
        
        BuildPrompt1 --> APICall1["generate_response()<br/>JSON format"]
        BuildPrompt2 --> APICall2["generate_response()"]
        BuildPrompt3 --> APICall3["generate_response()"]
        BuildPrompt4 --> APICall4["generate_response()"]
        BuildPrompt5 --> APICall5["generate_response()"]
        
        APICall1 --> Clean1["clean_response()"]
        APICall2 --> Clean2["clean_response()"]
        APICall3 --> Clean3["clean_response()"]
        APICall4 --> Clean4["clean_response()"]
        APICall5 --> Clean5["clean_response()"]
    end
    
    MapTasks --> Worker1
    MapTasks --> Worker2
    MapTasks --> Worker3
    MapTasks --> Worker4
    MapTasks --> Worker5
    
    Clean1 --> Result1["Result 1:<br/>{input_prompt, output_prompt, cleaned_result}"]
    Clean2 --> Result2["Result 2"]
    Clean3 --> Result3["Result 3"]
    Clean4 --> Result4["Result 4"]
    Clean5 --> Result5["Result 5"]
    
    Result1 --> Collect["Collect all results"]
    Result2 --> Collect
    Result3 --> Collect
    Result4 --> Collect
    Result5 --> Collect
    
    Collect --> Return["Return List[Dict]"]
```

**Diagram**: Parallel processing flow using ThreadPoolExecutor with up to 5 concurrent workers.

### Message Concatenation Strategy

The `concatenate_messages()` helper function filters messages based on the `messages_use` parameter:

| Strategy | Roles Included | Use Case |
|----------|----------------|----------|
| `"user_only"` | `user` | Extract facts from user input only |
| `"assistant_only"` | `assistant` | Extract facts from assistant responses |
| `"hybrid"` | `user`, `assistant` | Extract facts from full conversation |

Each message is formatted as:
```
{sequence_number}.{role}: {content}
```

Sources: [src/lightmem/factory/memory_manager/deepseek.py:104-189]()

---

## Return Value Structure

The `meta_text_extract()` method returns a list where each element corresponds to one API call and has the following structure:

```json
{
  "input_prompt": [
    {"role": "system", "content": "..."},
    {"role": "user", "content": "--- Topic 1 ---\n...\n--- Topic 2 ---\n..."}
  ],
  "output_prompt": "raw API response string",
  "cleaned_result": [
    /* Parsed JSON objects from response */
  ]
}
```

### Error Handling

If an API call fails, the method returns an empty structure for that segment:

```json
{
  "input_prompt": [],
  "output_prompt": "",
  "cleaned_result": []
}
```

This ensures the return list maintains consistent length with the input list, allowing callers to match results to inputs by index.

Sources: [src/lightmem/factory/memory_manager/deepseek.py:168-180]()

---

## Integration with LightMem Pipeline

```mermaid
graph LR
    MemoryMgr["MemoryManager"] --> Factory["MemoryManagerFactory"]
    Factory --> CreateBackend{"backend type"}
    CreateBackend -->|'deepseek'| InstantiateDSM["Instantiate<br/>DeepseekManager"]
    
    InstantiateDSM --> DSM["DeepseekManager instance"]
    
    LightMem["LightMemory.add_memory()"] --> CallExtract["Call memory manager's<br/>meta_text_extract()"]
    CallExtract --> DSM
    
    DSM --> GenResp["generate_response()"]
    GenResp --> DeepSeekAPI["DeepSeek API"]
    DeepSeekAPI --> Response["Extracted metadata"]
    
    Response --> MemEntry["Create MemoryEntry<br/>objects"]
    MemEntry --> Storage["Store in Qdrant/DB"]
```

**Diagram**: DeepseekManager integration within the LightMem memory processing pipeline.

The DeepSeek backend is transparently selected through the factory pattern based on configuration, requiring no code changes to switch between different memory manager implementations.

Sources: [src/lightmem/factory/memory_manager/deepseek.py:11-18]()

---

## Performance Characteristics

### Concurrency Settings

- **Max workers**: `min(len(extract_list), 5)` - Up to 5 parallel API calls
- **Threading model**: `ThreadPoolExecutor` for I/O-bound API requests
- **Error isolation**: Individual API call failures don't affect other segments

### Token Efficiency

The DeepSeek backend uses the `messages_use` parameter to control which messages are included in extraction prompts:

- `"user_only"`: Typically 40-60% fewer tokens than hybrid
- `"assistant_only"`: Useful for extracting assistant's knowledge
- `"hybrid"`: Maximum context but highest token usage

### API Rate Limiting

The parallel processing respects natural rate limiting through:
1. Maximum 5 concurrent workers
2. Sequential processing within each worker
3. Graceful error handling without retries (caller responsible)

Sources: [src/lightmem/factory/memory_manager/deepseek.py:147-189]()

---

## Example Usage

### Basic Configuration

```json
{
  "memory_manager": {
    "backend": "deepseek",
    "api_key": "${DEEPSEEK_API_KEY}",
    "model": "deepseek-chat",
    "temperature": 0.7,
    "max_tokens": 2048
  }
}
```

### With OpenRouter

```json
{
  "memory_manager": {
    "backend": "deepseek",
    "api_key": "${OPENROUTER_API_KEY}",
    "models": ["deepseek/deepseek-chat", "anthropic/claude-3-haiku"],
    "route": "fallback",
    "site_url": "https://myapp.com",
    "app_name": "MyMemoryApp",
    "temperature": 0.7,
    "max_tokens": 2048
  }
}
```

Set the environment variable:
```bash
export OPENROUTER_API_KEY="your_openrouter_key"
```

Sources: [src/lightmem/factory/memory_manager/deepseek.py:77-91]()

---

