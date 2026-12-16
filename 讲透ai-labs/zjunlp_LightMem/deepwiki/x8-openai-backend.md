<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/LightMem · extra page OpenAI Backend · fetched 2026-11-19 -->

# OpenAI Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/lightmem/configs/memory_manager/base_config.py](src/lightmem/configs/memory_manager/base_config.py)
- [src/lightmem/factory/memory_manager/openai.py](src/lightmem/factory/memory_manager/openai.py)
- [src/lightmem/memory/utils.py](src/lightmem/memory/utils.py)

</details>



The OpenAI Backend provides integration with OpenAI's GPT models (and OpenRouter-compatible APIs) for memory extraction and consolidation operations within LightMem. This backend implements the memory manager interface to extract structured facts from conversations and merge similar memories using large language models.

For configuration of other memory manager backends, see [Transformers and vLLM Backends](#4.4.2), [Ollama Backend](#4.4.3), and [DeepSeek Backend](#4.4.4). For general memory manager configuration concepts, see [Memory Manager Configuration](#4.4).

## Overview

The OpenAI backend enables LightMem to leverage GPT models for two primary operations:

1. **Memory Extraction**: Converting conversation segments into structured memory entries with metadata
2. **Memory Consolidation**: Merging or updating similar memory entries during offline update operations

The backend is implemented in `OpenaiManager` class and supports both direct OpenAI API access and OpenRouter routing for multi-model deployments.

**Sources**: [src/lightmem/factory/memory_manager/openai.py:17-47]()

## Architecture

### Component Integration

```mermaid
graph TB
    subgraph "LightMem Core"
        LM[LightMemory]
        MemMgr[MemoryManager]
        Config[BaseMemoryConfigs]
    end
    
    subgraph "OpenAI Backend Implementation"
        Factory[MemoryManagerFactory]
        OpenaiMgr[OpenaiManager]
        BaseConfig[BaseMemoryManagerConfig]
    end
    
    subgraph "External Services"
        OpenAI["OpenAI API<br/>api.openai.com"]
        OpenRouter["OpenRouter API<br/>openrouter.ai"]
        CustomBase["Custom Base URL"]
    end
    
    subgraph "Core Operations"
        GenResp[generate_response]
        MetaExtract[meta_text_extract]
        UpdateLLM[_call_update_llm]
    end
    
    Config -->|memory_manager config| Factory
    Factory -->|instantiates| OpenaiMgr
    BaseConfig -->|configures| OpenaiMgr
    LM -->|calls| MemMgr
    MemMgr -->|delegates to| OpenaiMgr
    
    OpenaiMgr --> GenResp
    OpenaiMgr --> MetaExtract
    OpenaiMgr --> UpdateLLM
    
    GenResp -.->|OPENAI_API_KEY| OpenAI
    GenResp -.->|OPENROUTER_API_KEY| OpenRouter
    GenResp -.->|openai_base_url| CustomBase
    
    MetaExtract -->|parallel calls| GenResp
    UpdateLLM -->|sequential calls| GenResp
```

**Sources**: [src/lightmem/factory/memory_manager/openai.py:17-47](), [src/lightmem/configs/memory_manager/base_config.py:4-64]()

### Request Flow

```mermaid
flowchart TD
    Start[Memory Operation Request] --> CheckOp{Operation Type}
    
    CheckOp -->|Extraction| Extract[meta_text_extract]
    CheckOp -->|Update| Update[_call_update_llm]
    CheckOp -->|Direct| Direct[generate_response]
    
    Extract --> PrepMsg[Prepare System + User Prompts]
    Update --> PrepUpdate[Prepare Update Prompt]
    Direct --> PrepDirect[Use Provided Messages]
    
    PrepMsg --> Parallel[ThreadPoolExecutor<br/>max_workers=5]
    PrepUpdate --> GenResp
    PrepDirect --> GenResp
    
    Parallel --> |Batch Process| GenResp[generate_response]
    
    GenResp --> CheckEnv{Environment Check}
    CheckEnv -->|OPENROUTER_API_KEY| ORParams[Build OpenRouter Params<br/>models, route, extra_headers]
    CheckEnv -->|OPENAI_API_KEY| OAIParams[Build OpenAI Params<br/>model, api_key, base_url]
    
    ORParams --> APICall[client.chat.completions.create]
    OAIParams --> APICall
    
    APICall --> ParseResp[_parse_response]
    ParseResp --> CheckTools{tools provided?}
    
    CheckTools -->|Yes| ToolResp[Extract tool_calls<br/>+ content]
    CheckTools -->|No| TextResp[Extract message.content]
    
    ToolResp --> ReturnResult[Return Response + Usage]
    TextResp --> ReturnResult
    
    ReturnResult -->|Extraction| CleanResp[clean_response<br/>Parse JSON]
    ReturnResult -->|Update| JSONParse[Parse JSON Action]
    ReturnResult -->|Direct| Return[Return to Caller]
    
    CleanResp --> ConvertMem[convert_extraction_results_to_memory_entries]
    JSONParse --> Return
    ConvertMem --> Return
```

**Sources**: [src/lightmem/factory/memory_manager/openai.py:79-136](), [src/lightmem/factory/memory_manager/openai.py:138-251](), [src/lightmem/factory/memory_manager/openai.py:253-280]()

## Configuration

### Memory Manager Configuration

To use the OpenAI backend, set `model_name: "openai"` in the `memory_manager` section of your configuration:

```python
config_dict = {
    "memory_manager": {
        "model_name": "openai",
        "configs": {
            "model": "gpt-4o-mini",
            "api_key": "sk-...",
            "openai_base_url": "https://api.openai.com/v1",
            "max_tokens": 16000,
            "temperature": 0.1,
            "top_p": 0.1
        }
    }
}
```

**Sources**: [README.md:204-212]()

### Configuration Parameters

The OpenAI backend uses `BaseMemoryManagerConfig` with the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `str` | `"gpt-4o-mini"` | OpenAI model name (e.g., `gpt-4o`, `gpt-4o-mini`, `gpt-3.5-turbo`) |
| `api_key` | `str` | `None` | OpenAI API key. Falls back to `OPENAI_API_KEY` environment variable |
| `openai_base_url` | `str` | `"https://api.openai.com/v1"` | Base URL for OpenAI API. Falls back to `OPENAI_API_BASE` or `OPENAI_BASE_URL` env vars |
| `max_tokens` | `int` | `2000` | Maximum tokens in response |
| `temperature` | `float` | `0.1` | Sampling temperature (0.0-2.0). Lower values = more deterministic |
| `top_p` | `float` | `0.1` | Nucleus sampling threshold |
| `top_k` | `int` | `1` | Top-k sampling parameter |
| `seed` | `int` | `42` | Random seed for reproducibility |
| `do_sample` | `bool` | `False` | Enable sampling-based generation |
| `stop` | `List[str]` | `[]` | Stop sequences for generation |

**Sources**: [src/lightmem/configs/memory_manager/base_config.py:8-64](), [src/lightmem/factory/memory_manager/openai.py:18-27]()

### OpenRouter Integration

The backend automatically detects OpenRouter configuration via environment variables:

```python
# Set environment variable
export OPENROUTER_API_KEY="sk-or-v1-..."

# Optional configuration
config_dict = {
    "memory_manager": {
        "model_name": "openai",
        "configs": {
            "site_url": "https://yourapp.com",
            "app_name": "YourApp"
        }
    }
}
```

When `OPENROUTER_API_KEY` is present, the backend connects to `https://openrouter.ai/api/v1` instead of OpenAI's API.

**Sources**: [src/lightmem/factory/memory_manager/openai.py:31-37](), [src/lightmem/factory/memory_manager/openai.py:106-120]()

## Core Components

### OpenaiManager Class

```mermaid
classDiagram
    class OpenaiManager {
        +BaseMemoryManagerConfig config
        +OpenAI client
        +int context_windows
        +__init__(config)
        +generate_response(messages, response_format, tools, tool_choice)
        +meta_text_extract(system_prompt, extract_list, messages_use, topic_id_mapping)
        +_call_update_llm(system_prompt, target_entry, candidate_sources)
        -_parse_response(response, tools)
    }
    
    class BaseMemoryManagerConfig {
        +str model
        +str api_key
        +str openai_base_url
        +int max_tokens
        +float temperature
        +float top_p
    }
    
    class OpenAI {
        +chat.completions.create()
    }
    
    OpenaiManager --> BaseMemoryManagerConfig : uses
    OpenaiManager --> OpenAI : contains
```

**Sources**: [src/lightmem/factory/memory_manager/openai.py:17-280]()

### Initialization

The `OpenaiManager` initializes with environment-aware client selection:

1. **Context Window Detection**: Maps model names to token limits ([lines 10-14, 24-27](src/lightmem/factory/memory_manager/openai.py:10-27))
2. **Client Selection**: Chooses between OpenRouter and OpenAI based on environment ([lines 31-47](src/lightmem/factory/memory_manager/openai.py:31-47))
3. **HTTP Configuration**: Disables SSL verification for compatibility ([line 29](src/lightmem/factory/memory_manager/openai.py:29))

**Sources**: [src/lightmem/factory/memory_manager/openai.py:17-47]()

## Key Methods

### generate_response()

The core method for LLM interaction. Supports structured outputs and tool calling:

**Method Signature**:
```python
def generate_response(
    self,
    messages: List[Dict[str, str]],
    response_format: Optional[Dict[str, str]] = None,
    tools: Optional[List[Dict]] = None,
    tool_choice: str = "auto"
) -> Tuple[Union[str, Dict], Dict]
```

**Parameters**:
- `messages`: List of chat messages with `role` and `content`
- `response_format`: Forces structured output (e.g., `{"type": "json_object"}`)
- `tools`: Function calling definitions (for structured actions)
- `tool_choice`: Tool selection strategy (`"auto"`, `"none"`, or specific tool)

**Returns**: Tuple of (response, usage_info) where:
- `response`: Parsed response string or dict with `content` and `tool_calls`
- `usage_info`: Dict with `prompt_tokens`, `completion_tokens`, `total_tokens`

**Usage Example**:
```python
messages = [
    {"role": "system", "content": "Extract facts from conversation"},
    {"role": "user", "content": "My name is Alice and I like coffee."}
]

response, usage = manager.generate_response(
    messages=messages,
    response_format={"type": "json_object"}
)
```

**Sources**: [src/lightmem/factory/memory_manager/openai.py:79-136]()

### meta_text_extract()

Parallel extraction of structured facts from conversation segments:

**Method Signature**:
```python
def meta_text_extract(
    self,
    system_prompt: str,
    extract_list: List[List[List[Dict]]],
    messages_use: Literal["user_only", "assistant_only", "hybrid"] = "user_only",
    topic_id_mapping: Optional[List[List[int]]] = None
) -> List[Optional[Dict]]
```

**Processing Flow**:

```mermaid
flowchart LR
    subgraph "Input Structure"
        ExtractList["extract_list[i][j][k]<br/>i=API call<br/>j=topic<br/>k=message"]
    end
    
    subgraph "Concatenation"
        Filter["Role Filtering<br/>user_only/assistant_only/hybrid"]
        Format["Format with:<br/>sequence_number//2<br/>speaker_name<br/>timestamp + weekday"]
        Combine["Combine into:<br/>--- Topic N ---<br/>message text"]
    end
    
    subgraph "Parallel Processing"
        ThreadPool["ThreadPoolExecutor<br/>max_workers=5"]
        Process["process_segment_wrapper<br/>per API call"]
    end
    
    subgraph "LLM Call"
        SysPrompt["System: extraction prompt"]
        UserPrompt["User: formatted segments"]
        GenResp["generate_response<br/>response_format=json_object"]
    end
    
    subgraph "Output"
        Clean["clean_response<br/>Parse JSON array"]
        Result["List of:<br/>input_prompt<br/>output_prompt<br/>cleaned_result<br/>usage"]
    end
    
    ExtractList --> Filter
    Filter --> Format
    Format --> Combine
    Combine --> ThreadPool
    ThreadPool --> Process
    Process --> SysPrompt
    Process --> UserPrompt
    SysPrompt --> GenResp
    UserPrompt --> GenResp
    GenResp --> Clean
    Clean --> Result
```

**Key Features**:
- **Parallel Execution**: Processes multiple API calls concurrently with up to 5 workers ([line 194](src/lightmem/factory/memory_manager/openai.py:194))
- **Role Filtering**: Selects user/assistant/both messages based on strategy ([lines 162-171](src/lightmem/factory/memory_manager/openai.py:162-171))
- **Temporal Context**: Includes timestamps and weekdays in formatted output ([lines 183-190](src/lightmem/factory/memory_manager/openai.py:183-190))
- **Topic Preservation**: Maintains topic IDs across segments ([lines 201-212](src/lightmem/factory/memory_manager/openai.py:201-212))

**Return Structure**:
```python
[
    {
        "input_prompt": [...],      # Messages sent to LLM
        "output_prompt": "...",     # Raw LLM response
        "cleaned_result": [...],    # Parsed JSON facts
        "usage": {                  # Token usage
            "prompt_tokens": 1234,
            "completion_tokens": 567,
            "total_tokens": 1801
        }
    },
    ...
]
```

**Sources**: [src/lightmem/factory/memory_manager/openai.py:138-251](), [src/lightmem/memory/utils.py:32-55]()

### _call_update_llm()

Consolidates similar memories during offline update operations:

**Method Signature**:
```python
def _call_update_llm(
    self,
    system_prompt: str,
    target_entry: Dict,
    candidate_sources: List[Dict]
) -> Dict
```

**Parameters**:
- `system_prompt`: Instructions for update decision logic
- `target_entry`: Memory entry being updated (with `payload.memory`)
- `candidate_sources`: List of similar entries to consider merging

**Returns**: Dict with:
- `action`: One of `"merge"`, `"update"`, `"ignore"`
- `updated_memory`: New memory text (if action is `"merge"` or `"update"`)
- `usage`: Token usage statistics

**Decision Flow**:

```mermaid
stateDiagram-v2
    [*] --> PreparePrompt
    PreparePrompt --> CallLLM: Format target + candidates
    CallLLM --> ParseResponse: JSON response
    ParseResponse --> CheckAction
    
    CheckAction --> Merge: action="merge"
    CheckAction --> Update: action="update"
    CheckAction --> Ignore: action="ignore"
    
    Merge --> [*]: Return merged memory
    Update --> [*]: Return updated memory
    Ignore --> [*]: Return original memory
    
    note right of ParseResponse
        Response includes:
        - action
        - updated_memory (optional)
        - reasoning (optional)
    end note
```

**Prompt Format**:
```
Target memory: [single memory text]

Candidate memories:
- [candidate 1]
- [candidate 2]
...
```

**Sources**: [src/lightmem/factory/memory_manager/openai.py:253-280]()

## Response Parsing

### _parse_response()

Processes raw API responses into structured format:

**Tool Calling Response**:
```python
{
    "content": "I'll extract the facts...",
    "tool_calls": [
        {
            "name": "extract_fact",
            "arguments": {"fact": "Alice likes coffee", "category": "preference"}
        }
    ]
}
```

**Standard Response**:
```python
"The extracted facts are: ..."
```

**Sources**: [src/lightmem/factory/memory_manager/openai.py:49-77]()

## Context Window Management

The backend tracks context windows for token limit awareness:

| Model | Context Window |
|-------|----------------|
| `gpt-4o-mini` | 128,000 tokens |
| `qwen3-30b-a3b-instruct-2507` | 128,000 tokens |
| Default | 128,000 tokens |

This information is stored in `self.context_windows` and can be used by calling code to estimate batch sizes.

**Sources**: [src/lightmem/factory/memory_manager/openai.py:10-27]()

## Integration with Memory Pipeline

### Memory Extraction Integration

```mermaid
sequenceDiagram
    participant LM as LightMemory
    participant MM as MemoryManager
    participant OM as OpenaiManager
    participant API as OpenAI API
    participant Utils as Memory Utils
    
    LM->>MM: Extract from segments
    MM->>OM: meta_text_extract(system_prompt, extract_list)
    
    loop For each API call batch
        OM->>OM: concatenate_messages(segment)
        OM->>API: generate_response(system + user prompt)
        API-->>OM: Raw JSON response
        OM->>OM: clean_response(raw_response)
    end
    
    OM-->>MM: List of cleaned results
    MM->>Utils: convert_extraction_results_to_memory_entries
    Utils-->>MM: List[MemoryEntry]
    MM-->>LM: Extracted memories
```

**Sources**: [src/lightmem/factory/memory_manager/openai.py:138-251](), [src/lightmem/memory/utils.py:170-252]()

### Memory Update Integration

```mermaid
sequenceDiagram
    participant LM as LightMemory
    participant Update as offline_update_all_entries
    participant OM as OpenaiManager
    participant DB as Vector DB
    
    LM->>Update: Trigger offline update
    Update->>DB: Get update queue entries
    DB-->>Update: List of (target, candidates)
    
    loop For each update pair
        Update->>OM: _call_update_llm(prompt, target, candidates)
        OM->>OM: Format update prompt
        OM->>OM: generate_response(messages)
        OM->>OM: Parse action decision
        
        alt action="merge"
            Update->>DB: Delete old entries
            Update->>DB: Insert merged entry
        else action="update"
            Update->>DB: Update target entry
        else action="ignore"
            Update->>Update: Skip update
        end
    end
    
    Update-->>LM: Update complete
```

**Sources**: [src/lightmem/factory/memory_manager/openai.py:253-280]()

## Error Handling

The OpenAI backend implements graceful error handling:

1. **API Failures**: Returns empty results with usage info set to `None` ([lines 235-242](src/lightmem/factory/memory_manager/openai.py:235-242))
2. **JSON Parsing Errors**: Falls back to `{"action": "ignore"}` for update operations ([lines 278-279](src/lightmem/factory/memory_manager/openai.py:278-279))
3. **Parallel Processing Errors**: Catches exceptions per batch, continues processing remaining batches ([lines 244-249](src/lightmem/factory/memory_manager/openai.py:244-249))

**Sources**: [src/lightmem/factory/memory_manager/openai.py:235-280]()

## Environment Variables

The backend respects the following environment variables:

| Variable | Purpose | Priority |
|----------|---------|----------|
| `OPENROUTER_API_KEY` | Enables OpenRouter routing | Highest (overrides OpenAI) |
| `OPENAI_API_KEY` | OpenAI authentication | Falls back if config.api_key not set |
| `OPENAI_API_BASE` | Custom API base URL | Falls back if config.openai_base_url not set |
| `OPENAI_BASE_URL` | Alternative base URL variable | Lowest priority fallback |

**Sources**: [src/lightmem/factory/memory_manager/openai.py:31-47]()

## Usage Examples

### Basic Configuration

```python
from lightmem.memory.lightmem import LightMemory

config = {
    "memory_manager": {
        "model_name": "openai",
        "configs": {
            "model": "gpt-4o-mini",
            "api_key": "sk-...",
            "max_tokens": 8000,
            "temperature": 0.1
        }
    },
    # ... other config
}

lightmem = LightMemory.from_config(config)
```

### OpenRouter Configuration

```python
import os

# Set OpenRouter key
os.environ["OPENROUTER_API_KEY"] = "sk-or-v1-..."

config = {
    "memory_manager": {
        "model_name": "openai",
        "configs": {
            "model": "anthropic/claude-3-sonnet",  # OpenRouter model
            "site_url": "https://myapp.com",
            "app_name": "MyApp"
        }
    },
    # ... other config
}

lightmem = LightMemory.from_config(config)
```

### Custom Base URL

```python
config = {
    "memory_manager": {
        "model_name": "openai",
        "configs": {
            "model": "gpt-4o-mini",
            "api_key": "sk-...",
            "openai_base_url": "https://custom-proxy.com/v1"
        }
    }
}
```

**Sources**: [README.md:166-241]()

## Performance Characteristics

### Parallelization

The `meta_text_extract` method uses `ThreadPoolExecutor` with `max_workers=min(len(extract_list), 5)` to parallelize extraction calls. This provides:

- **Throughput**: Up to 5x faster for large batch operations
- **Resource Control**: Automatic scaling based on batch size
- **Fault Isolation**: Individual segment failures don't block others

**Sources**: [src/lightmem/factory/memory_manager/openai.py:194-249]()

### Token Usage Tracking

All methods return detailed token usage information:

```python
{
    "prompt_tokens": 1234,       # Input tokens
    "completion_tokens": 567,    # Output tokens
    "total_tokens": 1801         # Sum
}
```

This enables cost tracking and optimization in production deployments.

**Sources**: [src/lightmem/factory/memory_manager/openai.py:129-136]()

---

