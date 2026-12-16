<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama-python · page 3 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ollama/__init__.py](ollama/__init__.py)
- [ollama/_client.py](ollama/_client.py)
- [ollama/_types.py](ollama/_types.py)

</details>



This page provides a comprehensive reference for all public classes, functions, and data types in the ollama-python library. It covers the core client interfaces, Pydantic data models, and utility functions that form the foundation of the library's API.

For practical usage examples, see [Usage Examples](#4). For advanced configuration and client behavior details, see [Configuration and Options](#5.2). For error handling specifics, see [Error Handling](#5.3).

## Library Architecture Overview

The ollama-python library follows a layered architecture with three main components: client classes for HTTP communication, typed data models for request/response handling, and utility functions for data processing.

### Core API Components

```mermaid
graph TB
    subgraph "ollama._client.BaseClient"
        BaseClient["BaseClient.__init__()"]
        _client["_client: httpx.Client"]
    end
    
    subgraph "ollama._client.Client"
        Client_init["Client.__init__()"]
        Client_request["Client._request()"]
        Client_generate["Client.generate()"]
        Client_chat["Client.chat()"]
        Client_embed["Client.embed()"]
        Client_pull["Client.pull()"]
        Client_push["Client.push()"]
        Client_create["Client.create()"]
        Client_list["Client.list()"]
        Client_show["Client.show()"]
        Client_delete["Client.delete()"]
        Client_copy["Client.copy()"]
        Client_ps["Client.ps()"]
        Client_web_search["Client.web_search()"]
        Client_web_fetch["Client.web_fetch()"]
    end
    
    subgraph "ollama._client.AsyncClient"
        AsyncClient_init["AsyncClient.__init__()"]
        AsyncClient_request["AsyncClient._request()"]
        AsyncClient_generate["AsyncClient.generate()"]
        AsyncClient_chat["AsyncClient.chat()"]
        AsyncClient_embed["AsyncClient.embed()"]
        AsyncClient_pull["AsyncClient.pull()"]
        AsyncClient_push["AsyncClient.push()"]
        AsyncClient_create["AsyncClient.create()"]
        AsyncClient_list["AsyncClient.list()"]
        AsyncClient_show["AsyncClient.show()"]
        AsyncClient_delete["AsyncClient.delete()"]
        AsyncClient_copy["AsyncClient.copy()"]
        AsyncClient_ps["AsyncClient.ps()"]
        AsyncClient_web_search["AsyncClient.web_search()"]
        AsyncClient_web_fetch["AsyncClient.web_fetch()"]
    end
    
    subgraph "ollama._types Request Models"
        GenerateRequest["GenerateRequest"]
        ChatRequest["ChatRequest"]
        EmbedRequest["EmbedRequest"]
        PullRequest["PullRequest"]
        CreateRequest["CreateRequest"]
        WebSearchRequest["WebSearchRequest"]
        WebFetchRequest["WebFetchRequest"]
    end
    
    subgraph "ollama._types Response Models"
        GenerateResponse["GenerateResponse"]
        ChatResponse["ChatResponse"]
        EmbedResponse["EmbedResponse"]
        ProgressResponse["ProgressResponse"]
        ListResponse["ListResponse"]
        ShowResponse["ShowResponse"]
        StatusResponse["StatusResponse"]
        ProcessResponse["ProcessResponse"]
        WebSearchResponse["WebSearchResponse"]
        WebFetchResponse["WebFetchResponse"]
    end
    
    subgraph "ollama._types Core Types"
        Message["Message"]
        Tool["Tool"]
        Options["Options"]
        Image["Image"]
    end
    
    BaseClient --> Client_init
    BaseClient --> AsyncClient_init
    
    Client_generate --> GenerateRequest
    Client_generate --> GenerateResponse
    Client_chat --> ChatRequest
    Client_chat --> ChatResponse
    Client_embed --> EmbedRequest
    Client_embed --> EmbedResponse
    Client_pull --> PullRequest
    Client_pull --> ProgressResponse
    Client_create --> CreateRequest
    Client_create --> ProgressResponse
    Client_web_search --> WebSearchRequest
    Client_web_search --> WebSearchResponse
    Client_web_fetch --> WebFetchRequest
    Client_web_fetch --> WebFetchResponse
    
    ChatRequest --> Message
    ChatRequest --> Tool
    GenerateRequest --> Image
    GenerateRequest --> Options
```

**Sources:** [ollama/_client.py:74-624](), [ollama/_types.py:104-572]()

### Request-Response Flow Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        UserInput["User Input"]
        MessagesList["messages: Sequence[Message]"]
        ToolsList["tools: Sequence[Tool]"]
        ImagesList["images: Sequence[Image]"]
        OptionsDict["options: Options"]
    end
    
    subgraph "Data Transformation"
        copy_messages_func["_copy_messages()"]
        copy_tools_func["_copy_tools()"]
        copy_images_func["_copy_images()"]
        convert_function_to_tool["convert_function_to_tool()"]
    end
    
    subgraph "Request Models"
        ChatRequestModel["ChatRequest"]
        GenerateRequestModel["GenerateRequest"]
        EmbedRequestModel["EmbedRequest"]
        PullRequestModel["PullRequest"]
        CreateRequestModel["CreateRequest"]
    end
    
    subgraph "HTTP Client Layer"
        _request_method["_request()"]
        _request_raw_method["_request_raw()"]
        httpx_client["httpx.Client / httpx.AsyncClient"]
    end
    
    subgraph "Response Models"
        ChatResponseModel["ChatResponse"]
        GenerateResponseModel["GenerateResponse"]
        EmbedResponseModel["EmbedResponse"]
        ProgressResponseModel["ProgressResponse"]
        ListResponseModel["ListResponse"]
        ShowResponseModel["ShowResponse"]
        StatusResponseModel["StatusResponse"]
        ProcessResponseModel["ProcessResponse"]
    end
    
    UserInput --> MessagesList
    UserInput --> ToolsList
    UserInput --> ImagesList
    UserInput --> OptionsDict
    
    MessagesList --> copy_messages_func
    ToolsList --> copy_tools_func
    ImagesList --> copy_images_func
    ToolsList --> convert_function_to_tool
    
    copy_messages_func --> ChatRequestModel
    copy_tools_func --> ChatRequestModel
    copy_images_func --> GenerateRequestModel
    OptionsDict --> ChatRequestModel
    OptionsDict --> GenerateRequestModel
    OptionsDict --> EmbedRequestModel
    
    ChatRequestModel --> _request_method
    GenerateRequestModel --> _request_method
    EmbedRequestModel --> _request_method
    PullRequestModel --> _request_method
    CreateRequestModel --> _request_method
    
    _request_method --> _request_raw_method
    _request_raw_method --> httpx_client
    
    httpx_client --> ChatResponseModel
    httpx_client --> GenerateResponseModel
    httpx_client --> EmbedResponseModel
    httpx_client --> ProgressResponseModel
    httpx_client --> ListResponseModel
    httpx_client --> ShowResponseModel
    httpx_client --> StatusResponseModel
    httpx_client --> ProcessResponseModel
```

**Sources:** [ollama/_client.py:155-180](), [ollama/_client.py:1146-1161](), [ollama/_types.py:189-572]()

## Client Classes

The library provides both synchronous and asynchronous client implementations that share identical method signatures. All clients inherit from `BaseClient` which handles HTTP configuration and connection management.

| Class | Location | Purpose |
|-------|----------|---------|
| `BaseClient` | [ollama/_client.py:74-109]() | Abstract base class providing common HTTP client configuration |
| `Client` | [ollama/_client.py:114-624]() | Synchronous HTTP client for Ollama API operations |
| `AsyncClient` | [ollama/_client.py:626-1144]() | Asynchronous HTTP client with identical API surface |

### Core Client Methods

Each client class implements the following operations that map directly to Ollama API endpoints:

| Method | Endpoint | Purpose | Return Type | Streaming Support |
|--------|----------|---------|-------------|-------------------|
| `generate()` | `/api/generate` | Text generation from prompts | `GenerateResponse` or `Iterator[GenerateResponse]` | ✓ |
| `chat()` | `/api/chat` | Multi-turn conversations with tool support | `ChatResponse` or `Iterator[ChatResponse]` | ✓ |
| `embed()` | `/api/embed` | Generate embeddings for text input | `EmbedResponse` | ✗ |
| `embeddings()` | `/api/embeddings` | Generate embeddings (deprecated) | `EmbeddingsResponse` | ✗ |
| `pull()` | `/api/pull` | Download models from registry | `ProgressResponse` or `Iterator[ProgressResponse]` | ✓ |
| `push()` | `/api/push` | Upload models to registry | `ProgressResponse` or `Iterator[ProgressResponse]` | ✓ |
| `create()` | `/api/create` | Create custom models from Modelfile | `ProgressResponse` or `Iterator[ProgressResponse]` | ✓ |
| `create_blob()` | `/api/blobs/{digest}` | Upload binary blob for model creation | `str` (digest) | ✗ |
| `list()` | `/api/tags` | List available local models | `ListResponse` | ✗ |
| `show()` | `/api/show` | Get detailed model information | `ShowResponse` | ✗ |
| `delete()` | `/api/delete` | Remove local models | `StatusResponse` | ✗ |
| `copy()` | `/api/copy` | Duplicate existing models | `StatusResponse` | ✗ |
| `ps()` | `/api/ps` | List currently loaded models | `ProcessResponse` | ✗ |
| `web_search()` | `https://ollama.com/api/web_search` | Perform web search queries | `WebSearchResponse` | ✗ |
| `web_fetch()` | `https://ollama.com/api/web_fetch` | Fetch web page content | `WebFetchResponse` | ✗ |

**Note:** Web operations (`web_search()`, `web_fetch()`) require API key authentication via `OLLAMA_API_KEY` environment variable.

For detailed method signatures and parameters, see [Client Classes](#3.1).

**Sources:** [ollama/_client.py:182-624](), [ollama/_client.py:694-1144]()

## Data Types and Models

The library uses Pydantic models for type-safe request/response handling and data validation. All models inherit from `SubscriptableBaseModel` which provides dictionary-like access to fields.

### Request Models

| Model | Purpose | Key Fields | Inheritance |
|-------|---------|------------|-------------|
| `GenerateRequest` | Text generation parameters | `model`, `prompt`, `system`, `images`, `options`, `think` | `BaseGenerateRequest` |
| `ChatRequest` | Chat conversation parameters | `model`, `messages`, `tools`, `format`, `think` | `BaseGenerateRequest` |
| `EmbedRequest` | Embedding generation parameters | `model`, `input`, `truncate`, `dimensions` | `BaseRequest` |
| `EmbeddingsRequest` | Legacy embedding parameters (deprecated) | `model`, `prompt`, `options` | `BaseRequest` |
| `PullRequest` | Model download parameters | `model`, `insecure`, `stream` | `BaseStreamableRequest` |
| `PushRequest` | Model upload parameters | `model`, `insecure`, `stream` | `BaseStreamableRequest` |
| `CreateRequest` | Model creation parameters | `model`, `from_`, `files`, `parameters`, `messages` | `BaseStreamableRequest` |
| `DeleteRequest` | Model deletion parameters | `model` | `BaseRequest` |
| `CopyRequest` | Model copy parameters | `source`, `destination` | `BaseModel` |
| `ShowRequest` | Model info parameters | `model` | `BaseRequest` |
| `WebSearchRequest` | Web search parameters | `query`, `max_results` | `SubscriptableBaseModel` |
| `WebFetchRequest` | Web fetch parameters | `url` | `SubscriptableBaseModel` |

### Response Models

| Model | Purpose | Key Fields | Inheritance |
|-------|---------|------------|-------------|
| `GenerateResponse` | Text generation results | `response`, `context`, `thinking`, `done` | `BaseGenerateResponse` |
| `ChatResponse` | Chat conversation results | `message`, `done_reason`, `total_duration` | `BaseGenerateResponse` |
| `EmbedResponse` | Embedding vectors | `embeddings` | `BaseGenerateResponse` |
| `EmbeddingsResponse` | Legacy embedding response | `embedding` | `SubscriptableBaseModel` |
| `ProgressResponse` | Operation progress updates | `status`, `completed`, `total`, `digest` | `StatusResponse` |
| `ListResponse` | Available models list | `models` | `SubscriptableBaseModel` |
| `ShowResponse` | Model details | `modelfile`, `parameters`, `template`, `capabilities` | `SubscriptableBaseModel` |
| `StatusResponse` | Operation status | `status` | `SubscriptableBaseModel` |
| `ProcessResponse` | Running models list | `models` | `SubscriptableBaseModel` |
| `WebSearchResponse` | Web search results | `results` | `SubscriptableBaseModel` |
| `WebFetchResponse` | Web page content | `title`, `content`, `links` | `SubscriptableBaseModel` |

### Core Data Types

| Type | Purpose | Key Features | Location |
|------|---------|--------------|----------|
| `Message` | Chat messages with role and content | Supports `images`, `tool_calls`, `thinking`, `tool_name` | [ollama/_types.py:261-313]() |
| `Tool` | Function calling specifications | JSON schema definition with `Function` and `Parameters` | [ollama/_types.py:315-342]() |
| `Options` | Model generation parameters | Temperature, context length, sampling, load-time options | [ollama/_types.py:104-138]() |
| `Image` | Multimodal image data | Base64 encoding, file path support, automatic conversion | [ollama/_types.py:161-187]() |
| `SubscriptableBaseModel` | Base class for all models | Dictionary-like access (`__getitem__`, `__setitem__`) | [ollama/_types.py:19-102]() |

For complete model specifications, see [Data Types](#3.2).

**Sources:** [ollama/_types.py:104-572]()

## Error Handling

The library defines two main exception types for error handling:

| Exception | Purpose | Fields |
|-----------|---------|--------|
| `RequestError` | Client-side request validation errors | `error` |
| `ResponseError` | Server-side API errors | `error`, `status_code` |

Both exceptions are raised by client methods when operations fail and provide structured error information for debugging.

**Sources:** [ollama/_types.py:541-572]()

## Utility Functions

Internal utility functions handle data transformation and validation:

| Function | Purpose | Location |
|----------|---------|----------|
| `_copy_images()` | Convert image inputs to `Image` objects | [ollama/_client.py:1146-1148]() |
| `_copy_messages()` | Convert message inputs to `Message` objects | [ollama/_client.py:1151-1155]() |
| `_copy_tools()` | Convert tool inputs to `Tool` objects | [ollama/_client.py:1158-1160]() |
| `_parse_host()` | Parse and normalize host URLs | [ollama/_client.py:1173-1260]() |
| `convert_function_to_tool()` | Convert Python functions to tool schemas | [ollama/_utils.py]() |

For detailed utility function documentation, see [Utility Functions](#3.3).

**Sources:** [ollama/_client.py:1146-1260]()

---

