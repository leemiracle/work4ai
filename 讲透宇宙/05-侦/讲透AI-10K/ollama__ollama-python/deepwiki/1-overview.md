<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama-python · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/chat.py](examples/chat.py)
- [examples/create.py](examples/create.py)
- [ollama/__init__.py](ollama/__init__.py)
- [ollama/_client.py](ollama/_client.py)

</details>



## Purpose and Scope

The `ollama-python` library provides a Python interface for interacting with Ollama, enabling Python applications to perform text generation, chat interactions, embeddings, and model management. This page describes the library's high-level architecture, core components, and capabilities.

For detailed API documentation, see [API Reference](#3). For installation instructions, see [Installation and Setup](#2). For practical usage patterns, see [Usage Examples](#4).

**Sources:** [README.md:1-268](), [ollama/__init__.py:1-60]()

## Library Architecture

The library follows a three-tier architecture with a public API layer, client implementation layer, and type system layer:

```mermaid
graph TB
    subgraph "User Application"
        USER["User Code"]
    end
    
    subgraph "Public API Layer"
        INIT["ollama/__init__.py"]
        TOP_LEVEL["Top-level Functions<br/>chat(), generate(), embed()"]
        EXPORTS["Client, AsyncClient"]
    end
    
    subgraph "Client Implementation Layer"
        BASE["BaseClient<br/>ollama/_client.py:79-125"]
        CLIENT["Client<br/>ollama/_client.py:130-709"]
        ASYNC["AsyncClient<br/>ollama/_client.py:711-1290"]
    end
    
    subgraph "Type System Layer"
        TYPES["ollama/_types.py"]
        REQUEST["Request Models<br/>GenerateRequest<br/>ChatRequest"]
        RESPONSE["Response Models<br/>GenerateResponse<br/>ChatResponse"]
        SHARED["Shared Types<br/>Message, Tool, Options, Image"]
    end
    
    subgraph "External Dependencies"
        HTTPX["httpx<br/>HTTP Client"]
        PYDANTIC["pydantic<br/>Data Validation"]
    end
    
    USER --> TOP_LEVEL
    USER --> EXPORTS
    
    INIT --> TOP_LEVEL
    INIT --> EXPORTS
    
    TOP_LEVEL --> CLIENT
    EXPORTS --> CLIENT
    EXPORTS --> ASYNC
    
    BASE --> CLIENT
    BASE --> ASYNC
    
    CLIENT --> REQUEST
    CLIENT --> RESPONSE
    ASYNC --> REQUEST
    ASYNC --> RESPONSE
    
    REQUEST --> SHARED
    RESPONSE --> SHARED
    
    CLIENT --> HTTPX
    ASYNC --> HTTPX
    REQUEST --> PYDANTIC
    RESPONSE --> PYDANTIC
```

**Sources:** [ollama/__init__.py:1-60](), [ollama/_client.py:79-1290]()

## Core Components

### BaseClient

The `BaseClient` class ([ollama/_client.py:79-125]()) provides shared initialization and configuration for both synchronous and asynchronous clients. It handles:

- HTTP client initialization with `httpx`
- Host URL parsing from `OLLAMA_HOST` environment variable or constructor parameter
- Default headers including `User-Agent`, `Content-Type`, and `Accept`
- Authorization header configuration from `OLLAMA_API_KEY` environment variable
- Context manager support for resource cleanup

**Sources:** [ollama/_client.py:79-125]()

### Client

The synchronous `Client` class ([ollama/_client.py:130-709]()) wraps `httpx.Client` and provides blocking methods for all Ollama operations. Key methods include:

| Method | Purpose | Returns |
|--------|---------|---------|
| `generate()` | Text generation | `GenerateResponse` or `Iterator[GenerateResponse]` |
| `chat()` | Chat interactions | `ChatResponse` or `Iterator[ChatResponse]` |
| `embed()` | Generate embeddings | `EmbedResponse` |
| `pull()` | Download models | `ProgressResponse` or `Iterator[ProgressResponse]` |
| `push()` | Upload models | `ProgressResponse` or `Iterator[ProgressResponse]` |
| `create()` | Create custom models | `ProgressResponse` or `Iterator[ProgressResponse]` |
| `list()` | List available models | `ListResponse` |
| `show()` | Show model details | `ShowResponse` |
| `delete()` | Delete a model | `StatusResponse` |
| `copy()` | Copy a model | `StatusResponse` |
| `ps()` | List running models | `ProcessResponse` |
| `web_search()` | Perform web search | `WebSearchResponse` |
| `web_fetch()` | Fetch web content | `WebFetchResponse` |

**Sources:** [ollama/_client.py:130-709]()

### AsyncClient

The asynchronous `AsyncClient` class ([ollama/_client.py:711-1290]()) wraps `httpx.AsyncClient` and provides async/await methods with identical signatures to `Client`, but returning coroutines or async generators.

**Sources:** [ollama/_client.py:711-1290]()

### Public API Functions

The `ollama` module exposes convenience functions ([ollama/__init__.py:44-59]()) that delegate to a shared `Client` instance:

```python
_client = Client()  # ollama/__init__.py:44

generate = _client.generate
chat = _client.chat
embed = _client.embed
# ... additional methods
```

This allows users to call `ollama.chat()` directly without instantiating a client.

**Sources:** [ollama/__init__.py:44-60]()

## Request and Response Flow

```mermaid
sequenceDiagram
    participant User
    participant Client
    participant _request
    participant httpx
    participant Ollama API
    participant Pydantic

    User->>Client: chat(model, messages)
    Client->>Pydantic: ChatRequest.model_dump()
    Pydantic-->>Client: JSON dict
    Client->>_request: POST /api/chat, json
    
    alt stream=False
        _request->>httpx: request()
        httpx->>Ollama API: HTTP POST
        Ollama API-->>httpx: JSON response
        httpx-->>_request: httpx.Response
        _request->>Pydantic: ChatResponse(**json)
        Pydantic-->>_request: ChatResponse instance
        _request-->>Client: ChatResponse
        Client-->>User: ChatResponse
    else stream=True
        _request->>httpx: stream()
        loop For each JSON line
            httpx->>Ollama API: HTTP POST (streaming)
            Ollama API-->>httpx: JSON line
            httpx-->>_request: line
            _request->>Pydantic: ChatResponse(**line)
            Pydantic-->>_request: ChatResponse instance
            _request-->>User: yield ChatResponse
        end
    end
```

**Sources:** [ollama/_client.py:174-199](), [ollama/_client.py:728-780]()

## Type System

The type system is built on Pydantic models defined in [ollama/_types.py](). All models inherit from `SubscriptableBaseModel`, which provides both dictionary-style access (`response['message']`) and attribute access (`response.message`).

### Request Types

Request models encapsulate parameters for API calls:

- `GenerateRequest` - Text generation parameters
- `ChatRequest` - Chat interaction parameters  
- `EmbedRequest` / `EmbeddingsRequest` - Embedding parameters
- `PullRequest` / `PushRequest` - Model transfer parameters
- `CreateRequest` - Custom model creation parameters
- `ShowRequest` / `DeleteRequest` / `CopyRequest` - Model management

### Response Types

Response models validate and structure API responses:

- `GenerateResponse` - Generated text with metadata
- `ChatResponse` - Chat message with tool calls
- `EmbedResponse` / `EmbeddingsResponse` - Vector embeddings
- `ProgressResponse` - Progress updates for long operations
- `ListResponse` - Available models list
- `ShowResponse` - Model details
- `ProcessResponse` - Running models
- `StatusResponse` - Operation status
- `WebSearchResponse` / `WebFetchResponse` - Web integration results

### Shared Types

Common types used across requests and responses:

- `Message` - Chat message with role, content, images, tool calls
- `Tool` - Function calling schema
- `Options` - Model parameters (temperature, top_p, etc.)
- `Image` - Multimodal image data

**Sources:** [ollama/_types.py:1-500]()

## Capabilities Matrix

```mermaid
graph LR
    OLLAMA["ollama-python"]
    
    subgraph "Model Inference"
        GEN["generate()<br/>_client.py:243-294"]
        CHAT["chat()<br/>_client.py:328-392"]
        EMBED["embed()<br/>_client.py:394-415"]
    end
    
    subgraph "Model Management"
        PULL["pull()<br/>_client.py:457-479"]
        PUSH["push()<br/>_client.py:499-521"]
        CREATE["create()<br/>_client.py:557-595"]
        LIST["list()<br/>_client.py:613-618"]
        SHOW["show()<br/>_client.py:645-653"]
        DELETE["delete()<br/>_client.py:620-630"]
        COPY["copy()<br/>_client.py:632-643"]
        PS["ps()<br/>_client.py:655-660"]
    end
    
    subgraph "Advanced Features"
        TOOLS["Tool Calling<br/>tools parameter"]
        STREAM["Streaming<br/>stream=True"]
        MULTI["Multimodal<br/>images parameter"]
        STRUCT["Structured Output<br/>format parameter"]
        THINK["Thinking Mode<br/>think parameter"]
    end
    
    subgraph "Web Integration"
        SEARCH["web_search()<br/>_client.py:662-686"]
        FETCH["web_fetch()<br/>_client.py:688-708"]
    end
    
    OLLAMA --> GEN
    OLLAMA --> CHAT
    OLLAMA --> EMBED
    OLLAMA --> PULL
    OLLAMA --> PUSH
    OLLAMA --> CREATE
    OLLAMA --> LIST
    OLLAMA --> SHOW
    OLLAMA --> DELETE
    OLLAMA --> COPY
    OLLAMA --> PS
    OLLAMA --> SEARCH
    OLLAMA --> FETCH
    
    CHAT -.supports.-> TOOLS
    GEN -.supports.-> STREAM
    CHAT -.supports.-> STREAM
    CHAT -.supports.-> MULTI
    GEN -.supports.-> MULTI
    CHAT -.supports.-> STRUCT
    GEN -.supports.-> STRUCT
    CHAT -.supports.-> THINK
    GEN -.supports.-> THINK
```

**Sources:** [ollama/_client.py:243-708](), [README.md:177-252]()

## Interaction Patterns

The library supports three primary interaction patterns:

### Pattern 1: Direct Function Calls

```python
import ollama
response = ollama.chat(model='gemma3', messages=[...])
```

Uses the module-level singleton `Client` instance ([ollama/__init__.py:44-59]()).

### Pattern 2: Explicit Client Instantiation

```python
from ollama import Client
client = Client(host='http://localhost:11434')
response = client.chat(model='gemma3', messages=[...])
```

Allows custom configuration and resource management ([ollama/_client.py:130-133]()).

### Pattern 3: Async Operations

```python
from ollama import AsyncClient
client = AsyncClient()
response = await client.chat(model='gemma3', messages=[...])
```

Enables concurrent operations with async/await ([ollama/_client.py:711-1290]()).

**Sources:** [README.md:19-175](), [ollama/__init__.py:1-60](), [ollama/_client.py:130-1290]()

## Feature Support

| Feature | Client Method | Async Support | Streaming Support |
|---------|---------------|---------------|-------------------|
| Text Generation | `generate()` | ✓ | ✓ |
| Chat | `chat()` | ✓ | ✓ |
| Embeddings | `embed()` | ✓ | ✗ |
| Tool Calling | `chat(tools=[...])` | ✓ | ✓ |
| Multimodal | `chat(messages=[{images:[...]}])` | ✓ | ✓ |
| Structured Output | `chat(format={...})` | ✓ | ✓ |
| Thinking Mode | `chat(think=True)` | ✓ | ✓ |
| Model Download | `pull()` | ✓ | ✓ |
| Model Upload | `push()` | ✓ | ✓ |
| Model Creation | `create()` | ✓ | ✓ |
| Model List | `list()` | ✓ | ✗ |
| Model Details | `show()` | ✓ | ✗ |
| Running Models | `ps()` | ✓ | ✗ |
| Web Search | `web_search()` | ✓ | ✗ |
| Web Fetch | `web_fetch()` | ✓ | ✗ |

**Sources:** [ollama/_client.py:130-1290]()

## Error Handling

The library raises two primary exception types:

- `ResponseError` - Raised when the API returns an error status or error content ([ollama/_client.py:142-145](), [ollama/_client.py:186-194]())
- `ConnectionError` - Raised when unable to connect to Ollama ([ollama/_client.py:144-145](), [ollama/_client.py:127]())

Both are exported from the public API ([ollama/__init__.py:13-14]()).

**Sources:** [ollama/_client.py:127-145](), [ollama/__init__.py:13-14](), [README.md:254-267]()

## Dependencies

The library has minimal dependencies:

| Dependency | Purpose | Usage |
|------------|---------|-------|
| `httpx` | HTTP client | All network communication ([ollama/_client.py:43]()) |
| `pydantic` | Data validation | Request/response models ([ollama/_types.py]()) |
| `anyio` | Async I/O | File operations in `AsyncClient` ([ollama/_client.py:26]()) |

**Sources:** [ollama/_client.py:26-43](), [pyproject.toml]()

---

