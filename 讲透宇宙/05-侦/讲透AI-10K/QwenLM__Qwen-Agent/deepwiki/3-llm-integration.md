<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Agent · page 3 LLM Integration · fetched 2026-11-19 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen_agent/llm/base.py](qwen_agent/llm/base.py)
- [qwen_agent/llm/function_calling.py](qwen_agent/llm/function_calling.py)

</details>



## Purpose and Scope

This document covers the LLM integration layer in Qwen-Agent, which provides a unified abstraction for interacting with various language model backends. The integration layer sits between the Agent Layer and external LLM services, handling message preprocessing, API communication, response postprocessing, caching, and error recovery.

For detailed information on specific backend implementations, see:
- [DashScope Integration](#3.2) - Alibaba Cloud's DashScope API
- [OpenAI-Compatible Integration](#3.3) - vLLM, Ollama, and other OpenAI API servers
- [Local Model Integration](#3.4) - OpenVINO and Transformers backends
- [Function Calling System](#3.5) - Tool integration capabilities

For information on how agents use LLMs, see [Agent Base Classes](#2.1).

## Architecture Overview

The LLM integration layer uses a **registry pattern** to support multiple backends with runtime selection. All backends implement a common interface defined by `BaseChatModel`, with optional extensions like `BaseFnCallModel` for function calling support.

**LLM Integration Architecture**

```mermaid
graph TB
    subgraph "Agent Layer"
        Agent["Agent.run()"]
    end
    
    subgraph "LLM Abstraction"
        Registry["LLM_REGISTRY"]
        BaseChatModel["BaseChatModel<br/>Abstract Interface"]
        BaseFnCallModel["BaseFnCallModel<br/>+Function Calling"]
    end
    
    subgraph "Backend Implementations"
        QwenDS["QwenChatAtDS"]
        QwenVLDS["QwenVLChatAtDS"]
        QwenAudioDS["QwenAudioChatAtDS"]
        TextOAI["TextChatAtOAI"]
        QwenVLOAI["QwenVLChatAtOAI"]
        OpenVINO["OpenVINO"]
        Transformers["Transformers"]
    end
    
    subgraph "External Services"
        DashScopeAPI["DashScope API"]
        OpenAIAPI["OpenAI API<br/>vLLM/Ollama"]
        LocalFiles["Local Models"]
    end
    
    Agent -->|"llm.chat(messages, functions)"| BaseChatModel
    BaseChatModel <|-- BaseFnCallModel
    
    Registry -->|"instantiate"| BaseFnCallModel
    
    BaseFnCallModel <|-- QwenDS
    BaseFnCallModel <|-- QwenVLDS
    BaseFnCallModel <|-- QwenAudioDS
    BaseFnCallModel <|-- TextOAI
    BaseFnCallModel <|-- QwenVLOAI
    BaseFnCallModel <|-- OpenVINO
    BaseFnCallModel <|-- Transformers
    
    QwenDS --> DashScopeAPI
    QwenVLDS --> DashScopeAPI
    QwenAudioDS --> DashScopeAPI
    TextOAI --> OpenAIAPI
    QwenVLOAI --> OpenAIAPI
    OpenVINO --> LocalFiles
    Transformers --> LocalFiles
```

Sources: [qwen_agent/llm/base.py:32-42](), [qwen_agent/llm/function_calling.py:23-40]()

## LLM Registry and Model Selection

The `LLM_REGISTRY` dictionary maps model type strings to their implementation classes. Models register themselves using the `@register_llm` decorator:

```python
LLM_REGISTRY = {}

def register_llm(model_type):
    def decorator(cls):
        LLM_REGISTRY[model_type] = cls
        return cls
    return decorator
```

When an agent initializes, it uses the `model_type` field from the `llm` configuration to look up and instantiate the appropriate backend:

| Configuration Field | Description | Example Values |
|---------------------|-------------|----------------|
| `model_type` | Backend implementation to use | `'qwen_dashscope'`, `'oai'`, `'openvino'`, `'hf'` |
| `model` | Specific model name | `'qwen-max'`, `'gpt-4'`, `'qwen2.5-72b-instruct'` |
| `generate_cfg` | LLM generation parameters | `{'temperature': 0.7, 'top_p': 0.8}` |
| `cache_dir` | Directory for response caching | `'/path/to/cache'` |

Sources: [qwen_agent/llm/base.py:32-42](), [qwen_agent/llm/base.py:78-109]()

## BaseChatModel Interface

`BaseChatModel` is the abstract base class that defines the common interface for all LLM backends. Key properties and methods:

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `support_multimodal_input` | `bool` | Whether model accepts images/files in input |
| `support_multimodal_output` | `bool` | Whether model can generate multimodal content |
| `support_audio_input` | `bool` | Whether model accepts audio input |
| `model` | `str` | Model name/identifier |
| `generate_cfg` | `dict` | Generation configuration |
| `cache` | `diskcache.Cache` or `None` | Disk cache instance |

**Primary Methods:**

```python
class BaseChatModel(ABC):
    def chat(
        self,
        messages: List[Union[Message, Dict]],
        functions: Optional[List[Dict]] = None,
        stream: bool = True,
        delta_stream: bool = False,
        extra_generate_cfg: Optional[Dict] = None,
    ) -> Union[List[Message], Iterator[List[Message]]]:
        """Main interface for LLM interaction"""
        
    def quick_chat(self, prompt: str) -> str:
        """Simplified interface for single-turn text chat"""
    
    @abstractmethod
    def _chat_stream(self, messages, delta_stream, generate_cfg) -> Iterator[List[Message]]:
        """Backend-specific streaming implementation"""
    
    @abstractmethod
    def _chat_no_stream(self, messages, generate_cfg) -> List[Message]:
        """Backend-specific non-streaming implementation"""
```

Sources: [qwen_agent/llm/base.py:61-117](), [qwen_agent/llm/base.py:118-139](), [qwen_agent/llm/base.py:292-339]()

## Message Processing Pipeline

The `chat()` method orchestrates a multi-stage pipeline for processing messages:

**Message Processing Flow**

```mermaid
flowchart TD
    Input["Input Messages<br/>List[Message | Dict]"]
    
    Normalize["Normalize to List[Message]"]
    CacheLookup["Cache Lookup<br/>diskcache"]
    
    AddSystem["Add DEFAULT_SYSTEM_MESSAGE<br/>if needed"]
    Truncate["Token Truncation<br/>_truncate_input_messages_roughly()"]
    
    Preprocess["_preprocess_messages()<br/>- format_as_multimodal_message()<br/>- Add upload info"]
    
    TextOnly["Convert to text-only<br/>if !support_multimodal_input"]
    
    APICall["_chat() or<br/>_chat_with_functions()"]
    
    Postprocess["_postprocess_messages()<br/>- Remove upload info<br/>- _postprocess_stop_words()"]
    
    Format["Format output<br/>_format_as_text_messages()"]
    
    CacheStore["Cache Store"]
    
    Output["Output Messages<br/>List[Message] or Iterator"]
    
    Input --> Normalize
    Normalize --> CacheLookup
    CacheLookup -->|"cache hit"| Output
    CacheLookup -->|"cache miss"| AddSystem
    AddSystem --> Truncate
    Truncate --> Preprocess
    Preprocess --> TextOnly
    TextOnly --> APICall
    APICall --> Postprocess
    Postprocess --> Format
    Format --> CacheStore
    CacheStore --> Output
```

Sources: [qwen_agent/llm/base.py:118-290](), [qwen_agent/llm/base.py:341-406]()

### Preprocessing

The `_preprocess_messages()` method transforms input messages into the format expected by the LLM backend:

1. **Message Normalization**: Converts file paths and URLs to proper `ContentItem` objects using `format_as_multimodal_message()`
2. **Upload Info Injection**: Adds text descriptions of uploaded files (e.g., "Image uploaded: file.png") when the model doesn't support native multimodal input
3. **Text-Only Conversion**: For non-multimodal backends, converts all content to plain text using `format_as_text_message()`

Sources: [qwen_agent/llm/base.py:341-362](), [qwen_agent/llm/base.py:212-218]()

### Postprocessing

The `_postprocess_messages()` method cleans up LLM responses:

1. **Remove Upload Info**: Strips the added file upload descriptions
2. **Stop Word Processing**: Truncates output at stop words using `_postprocess_stop_words()`
3. **Partial Stop Word Removal**: Removes incomplete stop words (e.g., "Observation" when the full stop word is "Observation:")

Sources: [qwen_agent/llm/base.py:364-391](), [qwen_agent/llm/base.py:547-599]()

## Caching System

When `cache_dir` is provided in the LLM configuration, `BaseChatModel` uses `diskcache` for persistent caching of LLM responses:

**Cache Key Construction:**
```python
cache_key = dict(
    messages=messages,
    functions=functions,
    extra_generate_cfg=extra_generate_cfg
)
cache_key: str = json_dumps_compact(cache_key, sort_keys=True)
```

**Cache Behavior:**
- Cache lookup occurs before any message preprocessing
- Cache hit returns immediately without API call
- Cache miss stores the final response after all postprocessing
- Cache is disabled if `diskcache` is not installed

This caching is particularly useful for:
- Repeated development/testing runs
- Avoiding redundant API calls for identical inputs
- Reducing costs for cloud LLM services

Sources: [qwen_agent/llm/base.py:98-109](), [qwen_agent/llm/base.py:156-167](), [qwen_agent/llm/base.py:267-268](), [qwen_agent/llm/base.py:287-288]()

## Retry Mechanisms

`BaseChatModel` implements automatic retry with exponential backoff for handling transient API failures:

**Retry Configuration:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_retries` | `0` | Maximum retry attempts (0 = no retry) |
| `exponential_base` | `2.0` | Backoff multiplier |
| `max_delay` | `300.0` | Maximum delay in seconds |

**Retry Logic:**

```mermaid
flowchart TD
    CallAPI["Call LLM API"]
    Success["Return Response"]
    Error["Catch ModelServiceError"]
    
    Check400["Error code == '400'<br/>(Bad Request)?"]
    CheckHarmful["Harmful content<br/>detected?"]
    CheckContextLength["'maximum context length'<br/>in error?"]
    CheckMaxRetries["num_retries >=<br/>max_retries?"]
    
    Backoff["Exponential Backoff<br/>delay = min(delay * 2, 300) * jitter<br/>time.sleep(delay)"]
    
    Raise["Raise Error"]
    
    CallAPI --> Error
    CallAPI --> Success
    Error --> Check400
    Check400 -->|"Yes"| Raise
    Check400 -->|"No"| CheckHarmful
    CheckHarmful -->|"Yes"| Raise
    CheckHarmful -->|"No"| CheckContextLength
    CheckContextLength -->|"Yes"| Raise
    CheckContextLength -->|"No"| CheckMaxRetries
    CheckMaxRetries -->|"Yes"| Raise
    CheckMaxRetries -->|"No"| Backoff
    Backoff --> CallAPI
```

The retry mechanism wraps both streaming and non-streaming calls using `retry_model_service()` and `retry_model_service_iterator()`:

Sources: [qwen_agent/llm/base.py:83](), [qwen_agent/llm/base.py:253-259](), [qwen_agent/llm/base.py:807-875]()

## Token Truncation

When input messages exceed `max_input_tokens`, the `_truncate_input_messages_roughly()` function intelligently removes or truncates content to fit within the limit:

**Truncation Strategy (Multi-Stage):**

1. **Preserve System Message**: System message (if present) is always kept
2. **Group by Turns**: Messages are grouped into user-assistant turns
3. **Stage 1 - Minimize Function Results**: Truncate or omit function call results (role=FUNCTION)
4. **Stage 2 - Remove Middle Steps**: Remove complete intermediate turns
5. **Stage 3 - Truncate Last Turn Functions**: Shorten function results in the most recent turn
6. **Stage 4 - Truncate Content**: Truncate user/assistant message content with `keep_both_sides=True`

**Turn Structure:**
```
Turn 1: [USER] -> [ASSISTANT] -> [FUNCTION] -> [ASSISTANT]
Turn 2: [USER] -> [ASSISTANT] -> [FUNCTION]
...
```

The truncation prioritizes:
- Keeping the system message intact
- Preserving the most recent turn (most important context)
- Keeping function call messages over function results
- Using middle truncation (`keep_both_sides=True`) to preserve both start and end of long content

| Configuration | Default | Description |
|---------------|---------|-------------|
| `max_input_tokens` | `DEFAULT_MAX_INPUT_TOKENS` | Maximum tokens for input messages |

Sources: [qwen_agent/llm/base.py:189-195](), [qwen_agent/llm/base.py:602-804]()

## Function Calling Extension

`BaseFnCallModel` extends `BaseChatModel` to support tool/function calling through prompt engineering:

**Function Calling Architecture**

```mermaid
graph TB
    BaseFnCallModel["BaseFnCallModel"]
    FnCallPrompt["fncall_prompt<br/>Interface"]
    
    QwenPrompt["QwenFnCallPrompt<br/>fncall_prompt_type='qwen'"]
    NousPrompt["NousFnCallPrompt<br/>fncall_prompt_type='nous'"]
    
    Preprocess["preprocess_fncall_messages()<br/>- Inject function definitions<br/>- Format function call XML"]
    Postprocess["postprocess_fncall_messages()<br/>- Parse function calls from response<br/>- Extract thought_in_content"]
    
    BaseFnCallModel --> FnCallPrompt
    FnCallPrompt <|.. QwenPrompt
    FnCallPrompt <|.. NousPrompt
    
    QwenPrompt --> Preprocess
    QwenPrompt --> Postprocess
    NousPrompt --> Preprocess
    NousPrompt --> Postprocess
```

**Key Methods:**

The `BaseFnCallModel` overrides preprocessing and postprocessing to inject function calling logic:

```python
class BaseFnCallModel(BaseChatModel, ABC):
    def _preprocess_messages(self, messages, lang, generate_cfg, functions, use_raw_api):
        # Inject function definitions and format function call history
        messages = self.fncall_prompt.preprocess_fncall_messages(
            messages=messages,
            functions=functions,
            lang=lang,
            parallel_function_calls=generate_cfg.get('parallel_function_calls', False),
            function_choice=generate_cfg.get('function_choice', 'auto'),
        )
        return messages
    
    def _postprocess_messages(self, messages, fncall_mode, generate_cfg):
        # Parse function calls from LLM response
        messages = self.fncall_prompt.postprocess_fncall_messages(
            messages=messages,
            parallel_function_calls=generate_cfg.get('parallel_function_calls', False),
            function_choice=generate_cfg.get('function_choice', 'auto'),
            thought_in_content=generate_cfg.get('thought_in_content', False),
        )
        return messages
```

**Function Choice Modes:**

| Mode | Behavior |
|------|----------|
| `'auto'` | LLM decides whether to call a function |
| `'none'` | Function calling disabled, messages converted to text |
| `<function_name>` | Force LLM to call specific function |

When `function_choice='none'`, function call messages are converted to plain text user messages using `_remove_fncall_messages()`:

- `role=ASSISTANT` with `function_call` → Text: "The tool '{name}' was called with these arguments: {args}"
- `role=FUNCTION` → Text: "The tool has returned the following result: {result}"

Sources: [qwen_agent/llm/function_calling.py:23-165]()

## Raw API Mode

For backends that natively support function calling (like DashScope), the `use_raw_api` flag bypasses the prompt engineering layer and uses the backend's native tool calling API:

**Configuration:**
```python
llm_cfg = {
    'model': 'qwen-max',
    'model_type': 'qwen_dashscope',
    'generate_cfg': {
        'use_raw_api': True  # or set QWEN_AGENT_USE_RAW_API=true
    }
}
```

When `use_raw_api=True`:
- Functions are converted to OpenAI tool format
- Preprocessing/postprocessing is skipped
- Only full streaming mode is supported
- Messages are converted using `_conv_qwen_agent_messages_to_oai()`

This provides better performance and more accurate function calling for models that support it natively.

Sources: [qwen_agent/llm/base.py:89-96](), [qwen_agent/llm/base.py:220-223](), [qwen_agent/llm/base.py:407-420]()

## Configuration Reference

**LLM Configuration Structure:**

```python
llm_cfg = {
    'model': str,           # Model name (e.g., 'qwen-max', 'gpt-4')
    'model_type': str,      # Backend type (e.g., 'qwen_dashscope', 'oai')
    'cache_dir': str,       # Optional: path for response caching
    'generate_cfg': {
        # Generation parameters
        'temperature': float,          # Default varies by model
        'top_p': float,
        'seed': int,                   # Auto-generated if not provided
        'max_input_tokens': int,       # Default: DEFAULT_MAX_INPUT_TOKENS
        'max_retries': int,            # Default: 0
        'stop': List[str],             # Stop words
        
        # Function calling (BaseFnCallModel only)
        'fncall_prompt_type': str,     # 'qwen' or 'nous'
        'parallel_function_calls': bool,
        'function_choice': str,        # 'auto', 'none', or function name
        'thought_in_content': bool,
        
        # Backend-specific
        'use_raw_api': bool,           # Use native API instead of prompt engineering
        'lang': str,                   # 'en' or 'zh' (auto-detected if not set)
        # ... model-specific parameters
    }
}
```

Sources: [qwen_agent/llm/base.py:78-109](), [qwen_agent/llm/base.py:176-184](), [qwen_agent/llm/function_calling.py:27-39]()

---

