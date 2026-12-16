<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/LLMxMapReduce · page 11 API Reference · fetched 2026-11-22 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/src/data_structure/digest.py](LLMxMapReduce_V2/src/data_structure/digest.py)
- [LLMxMapReduce_V2/src/decode/figure_module.py](LLMxMapReduce_V2/src/decode/figure_module.py)
- [LLMxMapReduce_V2/src/decode/orchestra_module.py](LLMxMapReduce_V2/src/decode/orchestra_module.py)
- [LLMxMapReduce_V2/src/encode/encode_pipeline.py](LLMxMapReduce_V2/src/encode/encode_pipeline.py)
- [LLMxMapReduce_V2/src/exceptions.py](LLMxMapReduce_V2/src/exceptions.py)
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py](LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py)
- [LLMxMapReduce_V2/src/start_pipeline.py](LLMxMapReduce_V2/src/start_pipeline.py)

</details>



This document provides detailed API documentation for the LLMxMapReduce framework's public interfaces and core classes. It covers the request system APIs, configuration interfaces, and pipeline orchestration methods that developers use to integrate with or extend the system.

For information about system architecture and component relationships, see [Architecture](#2). For usage examples and configuration guides, see [Usage Guide](#4) and [Configuration](#4.2).

## Core API Classes

### RequestWrapper

The `RequestWrapper` class serves as the primary API interface for making LLM requests across different providers. It provides a unified abstraction layer that handles connection management, token tracking, and provider-specific implementations.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `str` | `"gemini-2.0-flash-thinking-exp-1219"` | Model identifier for the LLM |
| `infer_type` | `str` | `"OpenAI"` | Provider type: `"OpenAI"`, `"Google"`, or `"local"` |
| `connection` | `int` | `20` | Maximum concurrent connections |
| `port` | `int` | `None` | Port for local inference server |

#### Class Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_connection_semaphore` | `Dict[str, Semaphore]` | Per-model connection limiting |
| `_calls_count` | `int` | Total API call counter |
| `_token_usage_history` | `List` | Token usage tracking history |

#### Methods

**`completion(message, **kwargs)`**

Executes LLM completion requests with automatic provider routing and connection management.

| Parameter | Type | Description |
|-----------|------|-------------|
| `message` | `str` or `List[Dict]` | User message or conversation history |
| `**kwargs` | Various | Provider-specific completion parameters |

Returns: `str` - The completion response text

The method accepts messages in two formats:
- Simple string for single-turn interactions
- List of dictionaries with `role` and `content` keys for multi-turn conversations

Sources: [LLMxMapReduce_V2/request/wrapper.py:12-68]()

## Request System API

### Provider Implementations

The request system uses a plugin architecture with provider-specific implementations:

```mermaid
graph TD
    RequestWrapper["RequestWrapper<br/>Unified API Interface"]
    OpenAIRequest["OpenAIRequest<br/>OpenAI API Integration"]
    GoogleRequest["GoogleRequest<br/>Google Generative AI"]
    LocalRequest["LocalRequest<br/>Local HTTP Server"]
    
    RequestWrapper --> OpenAIRequest
    RequestWrapper --> GoogleRequest
    RequestWrapper --> LocalRequest
    
    OpenAIRequest --> OpenAIAPI["OpenAI Chat Completions API"]
    GoogleRequest --> GoogleAPI["Google Generative AI API"]
    LocalRequest --> LocalHTTP["Local HTTP /infer Endpoint"]
```

**API Provider Selection**

The `infer_type` parameter determines the provider implementation:

| Value | Implementation | API Endpoint |
|-------|---------------|--------------|
| `"OpenAI"` | `OpenAIRequest` | OpenAI Chat Completions |
| `"Google"` | `GoogleRequest` | Google Generative AI |
| `"local"` | `LocalRequest` | HTTP POST `/infer` |

### Connection Management

Each model maintains its own connection semaphore for rate limiting:

```mermaid
graph LR
    Model1["Model A<br/>Semaphore(20)"]
    Model2["Model B<br/>Semaphore(20)"]
    Model3["Model C<br/>Semaphore(20)"]
    
    Request1["Request 1"] --> Model1
    Request2["Request 2"] --> Model1
    Request3["Request 3"] --> Model2
    Request4["Request 4"] --> Model3
    
    Model1 --> Acquire1["Acquire Lock"]
    Model2 --> Acquire2["Acquire Lock"]
    Model3 --> Acquire3["Acquire Lock"]
```

Sources: [LLMxMapReduce_V2/request/wrapper.py:13-24](), [LLMxMapReduce_V2/request/wrapper.py:52-58]()

## Pipeline Configuration API

### Command Line Arguments

The `parse_args()` function defines the pipeline configuration interface:

```python
def parse_args() -> argparse.Namespace
```

#### Core Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--topic` | `str` | None | Research topic for survey generation |
| `--description` | `str` | None | Topic description for content retrieval |
| `--input_file` | `str` | None | Path to input data file |
| `--output_file` | `str` | Required | Path to output results |
| `--config_file` | `str` | `'config\model_config.json'` | Model configuration file |

#### Processing Parameters

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--data_num` | `int` | None | Number of papers to process |
| `--parallel_num` | `int` | 1 | Concurrent pipeline instances |
| `--top_n` | `int` | 10 | Number of references to retrieve |

#### Pipeline Configuration

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--digest_group_mode` | `str` | `"llm"` | Grouping method: `"random"` or `"llm"` |
| `--skeleton_group_size` | `int` | 3 | Papers per skeleton generation |
| `--block_count` | `int` | 0 | Maximum iteration blocks |
| `--output_each_block` | `bool` | False | Output intermediate results |

#### Advanced Parameters

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--conv_layer` | `int` | 6 | Convolution layers for MCTS |
| `--conv_kernel_width` | `int` | 3 | Convolution receptive field |
| `--conv_result_num` | `int` | 10 | Suggestions per convolution layer |
| `--top_k` | `int` | 6 | Top suggestions to retain |
| `--self_refine_count` | `int` | 3 | Self-refinement cycles |
| `--self_refine_best_of` | `int` | 3 | Results per refinement cycle |

Sources: [LLMxMapReduce_V2/src/args.py:3-32]()

## Usage Examples

### Basic Request Example

```python
from request import RequestWrapper

# Initialize request wrapper
request_pool = RequestWrapper(
    model="gemini-2.0-flash-thinking-exp-01-21", 
    infer_type="OpenAI"
)

# Simple completion
prompt = "What is the capital of France?"
response = request_pool.completion(prompt)
print(response)
```

### Multi-turn Conversation

```python
# Multi-turn conversation format
conversation = [
    {"role": "user", "content": "Explain quantum computing"},
    {"role": "assistant", "content": "Quantum computing uses quantum mechanics..."},
    {"role": "user", "content": "What are the main applications?"}
]

response = request_pool.completion(conversation)
```

### Provider Configuration

```python
# OpenAI provider
openai_wrapper = RequestWrapper(
    model="gpt-4", 
    infer_type="OpenAI"
)

# Google provider
google_wrapper = RequestWrapper(
    model="gemini-pro", 
    infer_type="Google"
)

# Local server
local_wrapper = RequestWrapper(
    infer_type="local", 
    port=8080
)
```

Sources: [LLMxMapReduce_V2/test_api.py:1-12]()

## API Request Flow

### Request Processing Pipeline

```mermaid
graph TD
    UserCode["User Code<br/>completion() call"]
    Validation["Message Validation<br/>Format checking"]
    Semaphore["Semaphore Acquisition<br/>Connection limiting"]
    Provider["Provider Routing<br/>OpenAI/Google/Local"]
    Tracking["Usage Tracking<br/>Token counting"]
    Response["Response Return<br/>Result processing"]
    
    UserCode --> Validation
    Validation --> Semaphore
    Semaphore --> Provider
    Provider --> Tracking
    Tracking --> Response
    
    Validation --> Error1["ValueError<br/>Invalid format"]
    Provider --> Error2["ValueError<br/>Empty result"]
    
    subgraph "Provider Implementations"
        OpenAIReq["OpenAIRequest.completion()"]
        GoogleReq["GoogleRequest.completion()"]
        LocalReq["LocalRequest.completion()"]
    end
    
    Provider --> OpenAIReq
    Provider --> GoogleReq
    Provider --> LocalReq
```

### Token Usage Tracking

```mermaid
graph LR
    Request["API Request"]
    Counter["_calls_count++"]
    History["_token_usage_history.append()"]
    
    Request --> Counter
    Request --> History
    
    Counter --> Stats["Call Statistics"]
    History --> Analytics["Usage Analytics"]
```

Sources: [LLMxMapReduce_V2/request/wrapper.py:36-67]()

## Error Handling

### Message Validation

The API validates message formats and raises `ValueError` for invalid inputs:

- String messages are automatically converted to single-turn format
- List messages must contain dictionaries with `role` and `content` keys
- All values must be strings

### Response Validation

Empty or failed responses trigger `ValueError` with diagnostic information including message length.

### Connection Management

Semaphore-based connection limiting prevents API rate limit violations while enabling concurrent processing.

Sources: [LLMxMapReduce_V2/request/wrapper.py:36-51](), [LLMxMapReduce_V2/request/wrapper.py:63-67]()

---

