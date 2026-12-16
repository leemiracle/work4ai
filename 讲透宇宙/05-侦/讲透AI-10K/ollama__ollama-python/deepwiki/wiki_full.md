# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/chat.py](examples/chat.py)
- [examples/create.py](examples/create.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This document covers installing the ollama-python library, setting up prerequisites, and performing initial configuration to get started with your first requests. For detailed usage examples beyond basic setup, see [Usage Examples](#4). For advanced configuration options, see [Configuration and Options](#5.2).

## Prerequisites

The ollama-python library requires two main components to function properly: a Python environment and the Ollama server.

### System Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Python | ≥3.8 | As specified in [pyproject.toml:8]() |
| Ollama Server | Latest version | Must be installed and running |
| Operating System | Any | Supports Windows, macOS, Linux |

### Ollama Server Installation

Before installing the Python library, you must have the Ollama server installed and running on your system. The library communicates with this server via HTTP API calls.

1. **Download and install Ollama** from [ollama.com/download](https://ollama.com/download)
2. **Start the Ollama service** - this varies by operating system but typically runs automatically after installation
3. **Verify the server is running** by checking that it responds on the default port (11434)

```bash
# Test if Ollama server is accessible
curl http://localhost:11434/api/version
```

Sources: [README.md:7-8]()

## Installation

### Basic Installation

Install the ollama-python library using pip:

```bash
pip install ollama
```

This installs the core library with all required dependencies as defined in [pyproject.toml:9-12]().

### Dependency Information

The library has minimal dependencies to ensure compatibility and reduce bloat:

```mermaid
graph TB
    subgraph "Python Environment"
        PYTHON["Python ≥3.8"]
    end
    
    subgraph "ollama-python Package"
        MAIN["ollama"]
        HTTPX["httpx ≥0.27"]
        PYDANTIC["pydantic ≥2.9"]
    end
    
    subgraph "External Service"
        OLLAMA_SERVER["Ollama Server<br/>localhost:11434"]
    end
    
    PYTHON --> MAIN
    MAIN --> HTTPX
    MAIN --> PYDANTIC
    MAIN --> OLLAMA_SERVER
    
    HTTPX --> |"HTTP Client"| OLLAMA_SERVER
    PYDANTIC --> |"Data Validation"| MAIN
```

**Dependency Breakdown:**
- **httpx**: Modern HTTP client for making requests to the Ollama API
- **pydantic**: Data validation and parsing for request/response models

Sources: [pyproject.toml:8-12]()

## Initial Setup

### Model Management

Before making your first request, you need at least one model available in your Ollama installation:

```bash
# Pull a model (this downloads the model files)
ollama pull gemma3

# Verify available models
ollama list
```

The library works with any model available in your Ollama installation. Popular options include `gemma3`, `llama3`, `qwen2`, and others from [ollama.com/search](https://ollama.com/search).

### Setup Verification Flow

```mermaid
flowchart TD
    START["Start Setup Process"]
    INSTALL_OLLAMA["Install Ollama Server"]
    START_SERVICE["Start Ollama Service"]
    VERIFY_SERVICE["Verify Service Running<br/>curl localhost:11434"]
    INSTALL_PYTHON["pip install ollama"]
    PULL_MODEL["ollama pull gemma3"]
    TEST_REQUEST["Test First Request"]
    SUCCESS["Setup Complete"]
    
    START --> INSTALL_OLLAMA
    INSTALL_OLLAMA --> START_SERVICE
    START_SERVICE --> VERIFY_SERVICE
    VERIFY_SERVICE --> INSTALL_PYTHON
    INSTALL_PYTHON --> PULL_MODEL
    PULL_MODEL --> TEST_REQUEST
    TEST_REQUEST --> SUCCESS
    
    VERIFY_SERVICE -->|"Connection Failed"| START_SERVICE
    TEST_REQUEST -->|"Model Not Found"| PULL_MODEL
```

Sources: [README.md:7-9]()

## Verification

### Testing Your Installation

Create a simple Python script to verify everything is working:

```python
from ollama import chat
from ollama import ChatResponse

# Test basic functionality
try:
    response: ChatResponse = chat(model='gemma3', messages=[
        {
            'role': 'user',
            'content': 'Hello, can you respond with just "OK" to test the connection?',
        },
    ])
    print("✓ Installation successful!")
    print(f"Response: {response.message.content}")
except Exception as e:
    print(f"✗ Setup issue: {e}")
```

### Common Setup Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Ollama not running | Connection refused errors | Start Ollama service |
| Model not found | 404 errors | Run `ollama pull <model>` |
| Python version | Import errors | Upgrade to Python ≥3.8 |
| Network issues | Timeout errors | Check firewall/proxy settings |

Sources: [README.md:19-32](), [examples/chat.py:1-12]()

## Client Configuration

### Default Client Usage

The simplest way to use the library is through the module-level functions that use a default client configuration:

```python
from ollama import chat, generate, list

# Uses default client (localhost:11434)
response = chat(model='gemma3', messages=[{'role': 'user', 'content': 'Hello'}])
```

### Custom Client Configuration

For more control over connection settings, create a custom `Client` or `AsyncClient` instance:

```mermaid
graph LR
    subgraph "Client Configuration Options"
        HOST["host<br/>'http://localhost:11434'"]
        HEADERS["headers<br/>Custom HTTP headers"]
        HTTPX_OPTS["httpx options<br/>timeout, auth, etc."]
    end
    
    subgraph "Client Classes"
        CLIENT["Client<br/>Synchronous"]
        ASYNC_CLIENT["AsyncClient<br/>Asynchronous"]
    end
    
    subgraph "Usage Patterns"
        DIRECT["Module Functions<br/>ollama.chat()"]
        INSTANCE["Instance Methods<br/>client.chat()"]
    end
    
    HOST --> CLIENT
    HEADERS --> CLIENT
    HTTPX_OPTS --> CLIENT
    
    HOST --> ASYNC_CLIENT
    HEADERS --> ASYNC_CLIENT
    HTTPX_OPTS --> ASYNC_CLIENT
    
    CLIENT --> INSTANCE
    ASYNC_CLIENT --> INSTANCE
    
    CLIENT --> DIRECT
```

**Custom Client Example:**
```python
from ollama import Client

client = Client(
    host='http://localhost:11434',
    headers={'x-custom-header': 'value'}
)

response = client.chat(model='gemma3', messages=[
    {'role': 'user', 'content': 'Hello'}
])
```

**Async Client Example:**
```python
import asyncio
from ollama import AsyncClient

async def chat_async():
    client = AsyncClient(host='http://localhost:11434')
    response = await client.chat(model='gemma3', messages=[
        {'role': 'user', 'content': 'Hello'}
    ])
    return response

response = asyncio.run(chat_async())
```

Sources: [README.md:54-70](), [README.md:74-85](), [examples/create.py:1-3]()

## Next Steps

After completing the installation and setup:

1. **Explore basic operations** - See [Basic Operations](#4.1) for common usage patterns
2. **Learn about model management** - See [Model Management](#4.5) for pulling, creating, and managing models  
3. **Try advanced features** - Explore streaming, function calling, and multimodal capabilities in [Usage Examples](#4)
4. **Configure for production** - Review [Configuration and Options](#5.2) for production deployments

Sources: [README.md:103-176]()

---

# Page: API Reference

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

# Page: Client Classes

# Client Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ollama/__init__.py](ollama/__init__.py)
- [ollama/_client.py](ollama/_client.py)
- [tests/test_client.py](tests/test_client.py)

</details>



This page documents the core client classes in the ollama-python library: `BaseClient`, `Client`, and `AsyncClient`. These classes provide the primary interface for interacting with Ollama's API endpoints, handling both synchronous and asynchronous operations.

For information about the data types used by these clients, see [Data Types](#3.2). For details on utility functions that support client operations, see [Utility Functions](#3.3).

## Class Hierarchy

The client architecture follows a simple inheritance pattern with shared configuration and distinct execution models:

```mermaid
graph TD
    BaseClient["BaseClient<br/>HTTP Configuration & Setup"]
    Client["Client<br/>Synchronous Operations"]
    AsyncClient["AsyncClient<br/>Asynchronous Operations"]
    
    BaseClient --> Client
    BaseClient --> AsyncClient
    
    Client --> httpx_Client["httpx.Client<br/>Sync HTTP Transport"]
    AsyncClient --> httpx_AsyncClient["httpx.AsyncClient<br/>Async HTTP Transport"]
```

Sources: [ollama/_client.py:78-118](), [ollama/_client.py:123-683](), [ollama/_client.py:685-1245]()

## BaseClient

The `BaseClient` class provides common HTTP client configuration and initialization logic shared by both synchronous and asynchronous implementations.

### Configuration

`BaseClient` handles:
- **Host parsing and validation** via `_parse_host()` function
- **HTTP headers setup** including content-type, user-agent, and authorization
- **Authentication** through `OLLAMA_API_KEY` environment variable or explicit headers
- **HTTP client instantiation** with configurable timeouts and redirect behavior

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `host` | `Optional[str]` | `None` | Ollama server URL, falls back to `OLLAMA_HOST` env var |
| `follow_redirects` | `bool` | `True` | Whether to follow HTTP redirects |
| `timeout` | `Any` | `None` | Request timeout configuration |
| `headers` | `Optional[Mapping[str, str]]` | `None` | Additional HTTP headers |

### Authentication

The client automatically configures Bearer token authentication:
- Reads `OLLAMA_API_KEY` environment variable
- Sets `Authorization: Bearer {token}` header
- Required for `web_search` and `web_fetch` operations

Sources: [ollama/_client.py:78-118](), [ollama/_client.py:107-109](), [ollama/_client.py:1274-1361]()

## Client (Synchronous)

The `Client` class provides synchronous access to all Ollama API operations. It inherits from `BaseClient` and uses `httpx.Client` for HTTP transport.

### Core Operations

```mermaid
graph LR
    Client["Client"]
    
    Client --> TextGen["generate()<br/>Text Generation"]
    Client --> Chat["chat()<br/>Chat Completions"]
    Client --> Embed["embed()<br/>Embeddings"]
    Client --> ModelOps["Model Operations"]
    Client --> WebOps["Web Operations"]
    
    ModelOps --> pull["pull()"]
    ModelOps --> push["push()"]
    ModelOps --> create["create()"]
    ModelOps --> delete["delete()"]
    ModelOps --> copy["copy()"]
    ModelOps --> list["list()"]
    ModelOps --> show["show()"]
    ModelOps --> ps["ps()"]
    
    WebOps --> web_search["web_search()"]
    WebOps --> web_fetch["web_fetch()"]
```

### Request Handling

The `Client` class implements request handling through two internal methods:

- **`_request_raw()`** - Low-level HTTP request with error handling
- **`_request()`** - High-level request with response parsing and streaming support

Both methods handle:
- HTTP status error conversion to `ResponseError`
- Connection error conversion to `ConnectionError`
- JSON response parsing
- Streaming response iteration

### Streaming Support

Most operations support streaming responses through method overloads:

```python
# Non-streaming
response = client.chat(model="llama2", messages=[...], stream=False)

# Streaming  
for chunk in client.chat(model="llama2", messages=[...], stream=True):
    print(chunk['message']['content'])
```

Sources: [ollama/_client.py:123-683](), [ollama/_client.py:127-136](), [ollama/_client.py:164-189]()

## AsyncClient (Asynchronous)

The `AsyncClient` class provides asynchronous access to Ollama API operations. It mirrors the `Client` interface but uses `async`/`await` patterns and `httpx.AsyncClient` for transport.

### Async Operation Patterns

```mermaid
graph TD
    AsyncClient["AsyncClient"]
    
    AsyncClient --> SingleResp["Single Response<br/>await client.chat(...)"]
    AsyncClient --> StreamResp["Streaming Response<br/>async for chunk in client.chat(...)"]
    AsyncClient --> BatchOps["Batch Operations<br/>await asyncio.gather(...)"]
    
    SingleResp --> ChatResponse["ChatResponse"]
    StreamResp --> ChatChunks["AsyncIterator[ChatResponse]"]
    BatchOps --> MultipleResponses["List[Response]"]
```

### Key Differences from Client

- All methods are `async` and return `Coroutine` or `AsyncIterator`
- File operations use `anyio.open_file()` for async I/O
- Streaming responses yield `AsyncIterator` instead of `Iterator`
- Error handling follows same patterns but with async context managers

### Async Streaming Example

```python
async def stream_chat():
    client = AsyncClient()
    async for chunk in await client.chat(model="llama2", messages=[...], stream=True):
        print(chunk['message']['content'])
```

Sources: [ollama/_client.py:685-1245](), [ollama/_client.py:726-751](), [ollama/_client.py:1174-1195]()

## API Methods Reference

Both `Client` and `AsyncClient` implement the same set of API methods:

| Method | Purpose | Streaming | Returns |
|--------|---------|-----------|---------|
| `generate()` | Text completion | ✓ | `GenerateResponse` |
| `chat()` | Chat completion | ✓ | `ChatResponse` |
| `embed()` | Text embeddings | ✗ | `EmbedResponse` |
| `embeddings()` | Legacy embeddings | ✗ | `EmbeddingsResponse` |
| `pull()` | Download model | ✓ | `ProgressResponse` |
| `push()` | Upload model | ✓ | `ProgressResponse` |
| `create()` | Create model | ✓ | `ProgressResponse` |
| `create_blob()` | Upload blob | ✗ | `str` (digest) |
| `list()` | List models | ✗ | `ListResponse` |
| `delete()` | Delete model | ✗ | `StatusResponse` |
| `copy()` | Copy model | ✗ | `StatusResponse` |
| `show()` | Model info | ✗ | `ShowResponse` |
| `ps()` | Running processes | ✗ | `ProcessResponse` |
| `web_search()` | Web search | ✗ | `WebSearchResponse` |
| `web_fetch()` | Fetch web content | ✗ | `WebFetchResponse` |

### Method Categories

```mermaid
graph TB
    subgraph "Generation"
        generate["generate()"]
        chat["chat()"]
    end
    
    subgraph "Embeddings"
        embed["embed()"]
        embeddings["embeddings()"]
    end
    
    subgraph "Model Management"
        pull["pull()"]
        push["push()"]
        create["create()"]
        delete["delete()"]
        copy["copy()"]
        list["list()"]
        show["show()"]
        ps["ps()"]
    end
    
    subgraph "Web Operations"
        web_search["web_search()"]
        web_fetch["web_fetch()"]
    end
    
    subgraph "Blob Management"
        create_blob["create_blob()"]
    end
```

Sources: [ollama/_client.py:191-683](), [ollama/_client.py:753-1244]()

## Error Handling

Both client classes implement consistent error handling patterns:

### Exception Types

- **`ConnectionError`** - Network connectivity issues, server unavailable
- **`ResponseError`** - HTTP status errors, API-level errors
- **`ValueError`** - Missing authentication for web operations

### Error Conversion

The clients convert `httpx` exceptions to domain-specific errors:

```python
try:
    r = self._client.request(*args, **kwargs)
    r.raise_for_status()
    return r
except httpx.HTTPStatusError as e:
    raise ResponseError(e.response.text, e.response.status_code) from None
except httpx.ConnectError:
    raise ConnectionError(CONNECTION_ERROR_MESSAGE) from None
```

Sources: [ollama/_client.py:127-136](), [ollama/_client.py:689-697](), [ollama/_client.py:120]()

## Helper Functions

The client module includes several utility functions for data processing:

### Image Processing
- **`_copy_images()`** - Converts various image formats to `Image` objects

### Message Processing  
- **`_copy_messages()`** - Validates and normalizes message sequences

### Tool Processing
- **`_copy_tools()`** - Converts functions and dictionaries to `Tool` objects

### Host Parsing
- **`_parse_host()`** - Normalizes host URLs with proper scheme and port

Sources: [ollama/_client.py:1247-1272](), [ollama/_client.py:1274-1361]()

---

# Page: Data Types and Models

# Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ollama/_types.py](ollama/_types.py)
- [tests/test_type_serialization.py](tests/test_type_serialization.py)

</details>



This document provides a comprehensive reference for all Pydantic data models used in the ollama-python library. These types define the structure for API requests, responses, configuration options, and error handling throughout the system.

For information about how these types are used in client operations, see [Client Classes](#3.1). For utility functions that work with these types, see [Utility Functions](#3.3).

## Type System Architecture

The ollama-python library uses a hierarchical type system built on Pydantic models to ensure type safety and data validation across all API operations.

```mermaid
graph TB
    subgraph "Base Infrastructure"
        BaseModel["pydantic.BaseModel"]
        SubscriptableBaseModel["SubscriptableBaseModel<br/>Dict-like access"]
        BaseRequest["BaseRequest<br/>model: str"]
        BaseStreamableRequest["BaseStreamableRequest<br/>+ stream: bool"]
        BaseGenerateRequest["BaseGenerateRequest<br/>+ options, format, keep_alive"]
        BaseGenerateResponse["BaseGenerateResponse<br/>timing, model metadata"]
    end
    
    subgraph "Request Types"
        GenerateRequest["GenerateRequest<br/>prompt, images, system"]
        ChatRequest["ChatRequest<br/>messages, tools"]
        EmbedRequest["EmbedRequest<br/>input text"]
        PullRequest["PullRequest<br/>insecure flag"]
        CreateRequest["CreateRequest<br/>modelfile, parameters"]
        ShowRequest["ShowRequest"]
        DeleteRequest["DeleteRequest"]
    end
    
    subgraph "Response Types"
        GenerateResponse["GenerateResponse<br/>response text"]
        ChatResponse["ChatResponse<br/>message object"]
        EmbedResponse["EmbedResponse<br/>embeddings array"]
        ListResponse["ListResponse<br/>models array"]
        ShowResponse["ShowResponse<br/>model details"]
        StatusResponse["StatusResponse<br/>operation status"]
    end
    
    subgraph "Utility Types"
        Options["Options<br/>model parameters"]
        Image["Image<br/>multimodal data"]
        Message["Message<br/>chat content"]
        Tool["Tool<br/>function definitions"]
        ModelDetails["ModelDetails<br/>model metadata"]
    end
    
    BaseModel --> SubscriptableBaseModel
    SubscriptableBaseModel --> BaseRequest
    SubscriptableBaseModel --> BaseGenerateResponse
    SubscriptableBaseModel --> Options
    SubscriptableBaseModel --> Message
    
    BaseRequest --> BaseStreamableRequest
    BaseStreamableRequest --> BaseGenerateRequest
    BaseStreamableRequest --> PullRequest
    BaseStreamableRequest --> CreateRequest
    
    BaseGenerateRequest --> GenerateRequest
    BaseGenerateRequest --> ChatRequest
    BaseRequest --> EmbedRequest
    BaseRequest --> ShowRequest
    BaseRequest --> DeleteRequest
    
    BaseGenerateResponse --> GenerateResponse
    BaseGenerateResponse --> ChatResponse
    BaseGenerateResponse --> EmbedResponse
```

**Sources:** [ollama/_types.py:19-103](), [ollama/_types.py:140-160]()

## Base Classes

### SubscriptableBaseModel

The foundation class that extends Pydantic's `BaseModel` with dictionary-like access patterns.

| Method | Purpose | Example |
|--------|---------|---------|
| `__getitem__` | Dict-style field access | `msg['role']` |
| `__setitem__` | Dict-style field assignment | `msg['content'] = 'text'` |
| `__contains__` | Check field presence | `'role' in msg` |
| `get()` | Safe field access with default | `msg.get('content', '')` |

```mermaid
graph LR
    User["User Code"] --> Access["msg['role']"]
    Access --> Check["Field in model_fields_set?"]
    Check -->|Yes| Return["Return field value"]
    Check -->|No| Default["Check field default"]
    Default --> Return
    Default --> KeyError["Raise KeyError"]
```

**Sources:** [ollama/_types.py:19-102]()

### Request Base Classes

The library defines three levels of request base classes:

- **BaseRequest**: Requires `model` field for all operations
- **BaseStreamableRequest**: Adds optional `stream` boolean for streaming responses  
- **BaseGenerateRequest**: Adds `options`, `format`, and `keep_alive` for generation operations

**Sources:** [ollama/_types.py:140-159]()

## Request Types

### Generation Requests

#### GenerateRequest

Used for single-turn text generation with optional multimodal inputs.

| Field | Type | Purpose |
|-------|------|---------|
| `prompt` | `Optional[str]` | Input text prompt |
| `suffix` | `Optional[str]` | Text to append after response |
| `system` | `Optional[str]` | System prompt for behavior control |
| `template` | `Optional[str]` | Custom prompt template |
| `context` | `Optional[Sequence[int]]` | Tokenized conversation history |
| `images` | `Optional[Sequence[Image]]` | Multimodal image inputs |
| `think` | `Optional[bool]` | Enable thinking mode for reasoning models |

**Sources:** [ollama/_types.py:189-212]()

#### ChatRequest

Designed for multi-turn conversations with tool calling capabilities.

| Field | Type | Purpose |
|-------|------|---------|
| `messages` | `Optional[Sequence[Union[Mapping, Message]]]` | Conversation history |
| `tools` | `Optional[Sequence[Tool]]` | Available function tools |
| `think` | `Optional[bool]` | Enable thinking mode |

The `ChatRequest` includes custom serialization logic to transform `defs` to `$defs` for JSON schema compatibility.

**Sources:** [ollama/_types.py:344-362]()

### Embedding Requests

Two embedding request types exist for different API endpoints:

- **EmbedRequest**: Modern embedding API with batch input support
- **EmbeddingsRequest**: Legacy single-input embedding API

**Sources:** [ollama/_types.py:373-384](), [ollama/_types.py:395-403]()

### Model Management Requests

| Request Type | Purpose | Key Fields |
|--------------|---------|------------|
| `PullRequest` | Download models | `insecure` flag |
| `PushRequest` | Upload models | `insecure` flag |
| `CreateRequest` | Build custom models | `from_`, `files`, `parameters` |
| `DeleteRequest` | Remove models | Model name only |
| `CopyRequest` | Duplicate models | `source`, `destination` |
| `ShowRequest` | Get model info | Model name only |

The `CreateRequest` uses custom serialization to rename `from_` to `from` in JSON output.

**Sources:** [ollama/_types.py:414-506]()

## Response Types

### Generation Responses

```mermaid
graph TB
    BaseGenerateResponse["BaseGenerateResponse"] --> GenerateResponse["GenerateResponse"]
    BaseGenerateResponse --> ChatResponse["ChatResponse"]
    BaseGenerateResponse --> EmbedResponse["EmbedResponse"]
    
    subgraph "Timing Fields"
        total_duration["total_duration"]
        load_duration["load_duration"] 
        prompt_eval_duration["prompt_eval_duration"]
        eval_duration["eval_duration"]
    end
    
    subgraph "Generation Counters"
        prompt_eval_count["prompt_eval_count"]
        eval_count["eval_count"]
    end
    
    subgraph "Content Fields"
        response["response (text)"]
        message["message (Message)"]
        embeddings["embeddings (float[][])"]
        thinking["thinking (reasoning)"]
    end
    
    BaseGenerateResponse --> total_duration
    BaseGenerateResponse --> prompt_eval_count
    GenerateResponse --> response
    GenerateResponse --> thinking
    ChatResponse --> message
    EmbedResponse --> embeddings
```

**Sources:** [ollama/_types.py:214-244](), [ollama/_types.py:246-260](), [ollama/_types.py:364-371]()

### Model Information Responses

| Response Type | Content | Use Case |
|---------------|---------|----------|
| `ListResponse` | Array of `Model` objects | Get available models |
| `ShowResponse` | Detailed model metadata | Inspect model configuration |
| `ProcessResponse` | Running model instances | Monitor system resources |

**Sources:** [ollama/_types.py:463-539]()

### Status Responses

- **StatusResponse**: Basic operation status
- **ProgressResponse**: Extends status with completion tracking (`completed`, `total`, `digest`)

**Sources:** [ollama/_types.py:493-501]()

## Configuration and Utility Types

### Options

The `Options` class defines model parameters split into load-time and runtime categories:

```mermaid
graph LR
    subgraph "Load Time Options"
        numa["numa: bool"]
        num_ctx["num_ctx: int<br/>Context window size"]
        num_gpu["num_gpu: int<br/>GPU layers"]
        low_vram["low_vram: bool"]
    end
    
    subgraph "Runtime Options"
        temperature["temperature: float<br/>Randomness control"]
        top_p["top_p: float<br/>Nucleus sampling"]
        seed["seed: int<br/>Reproducibility"]
        stop["stop: Sequence[str]<br/>Stop sequences"]
    end
    
    Options --> numa
    Options --> num_ctx
    Options --> temperature
    Options --> stop
```

**Sources:** [ollama/_types.py:104-138]()

### Image

Handles multimodal image data with automatic format detection and base64 encoding:

```mermaid
graph TD
    Input["Image Input"] --> Check["Check input type"]
    Check -->|Path| ReadFile["Read file bytes"]
    Check -->|bytes| Direct["Use directly"]
    Check -->|str| Validate["Validate format"]
    
    ReadFile --> Encode["Base64 encode"]
    Direct --> Encode
    Validate -->|File path| ReadFile
    Validate -->|Base64 string| Return["Return as-is"]
    Validate -->|Invalid| Error["Raise ValueError"]
    
    Encode --> Return
```

**Sources:** [ollama/_types.py:161-187]()

### Message and Tool Types

#### Message

Chat messages support multiple content types and role flexibility:

| Field | Type | Purpose |
|-------|------|---------|
| `role` | `str` | Message author (`user`, `assistant`, `tool`, custom) |
| `content` | `Optional[str]` | Text content |
| `thinking` | `Optional[str]` | Reasoning content for thinking models |
| `images` | `Optional[Sequence[Image]]` | Multimodal attachments |
| `tool_calls` | `Optional[Sequence[ToolCall]]` | Function calls to execute |
| `tool_name` | `Optional[str]` | Name of executed tool |

**Sources:** [ollama/_types.py:261-313]()

#### Tool

Function definitions for model tool calling with JSON Schema parameters:

```mermaid
graph TB
    Tool["Tool"] --> Function["Function"]
    Function --> name["name: str"]
    Function --> description["description: str"]
    Function --> Parameters["Parameters"]
    
    Parameters --> type["type: 'object'"]
    Parameters --> properties["properties: Mapping"]
    Parameters --> required["required: Sequence[str]"]
    Parameters --> defs["defs ($defs in JSON)"]
    
    properties --> Property["Property"]
    Property --> prop_type["type: str | Sequence[str]"]
    Property --> prop_desc["description: str"]
    Property --> enum["enum: Sequence[Any]"]
```

**Sources:** [ollama/_types.py:315-342]()

## Error Types

The library defines two exception classes for different error scenarios:

### RequestError

Raised for client-side request preparation errors (validation, formatting).

### ResponseError  

Raised for server-side errors with HTTP status code tracking. Includes JSON error parsing logic for Ollama API error responses.

**Sources:** [ollama/_types.py:541-572]()

## Data Transformation Patterns

The type system handles several important data transformations:

```mermaid
graph LR
    subgraph "Input Processing"
        DictMessage["Dict messages"] --> MessageModel["Message objects"]
        FunctionList["Python functions"] --> ToolList["Tool objects"]
        ImagePath["Image paths/bytes"] --> Base64["Base64 strings"]
    end
    
    subgraph "Serialization"
        from_["from_ field"] --> from["from field"]
        defs["defs field"] --> dollar_defs["$defs field"]
        PydanticModel["Pydantic models"] --> JSON["JSON requests"]
    end
    
    subgraph "Response Processing"
        JSONResponse["JSON responses"] --> ValidatedModel["Validated models"]
        ErrorJSON["Error JSON"] --> ErrorObject["Error exceptions"]
    end
```

**Sources:** [ollama/_types.py:344-352](), [ollama/_types.py:433-438](), [ollama/_types.py:164-187]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/multimodal-generate.py](examples/multimodal-generate.py)
- [ollama/_client.py](ollama/_client.py)
- [ollama/_utils.py](ollama/_utils.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page documents utility functions in the ollama-python library. These functions handle common transformation and validation tasks, most notably converting Python functions into tool schemas for function calling capabilities. The utilities fall into two categories: public utilities intended for direct use by library consumers, and internal utilities that support the client implementation.

For information about using tools in chat interactions, see [Function Calling with Tools](#4.2). For details on the Tool type itself, see [Data Types and Models](#3.2).

---

## Overview

The utility module provides specialized functions for data transformation and validation. The primary public utility is `convert_function_to_tool`, which enables the library's function calling feature by converting standard Python functions into Tool schemas. Internal utilities handle normalization of images, messages, tools, paths, and host URLs.

**Sources:** [ollama/_utils.py:1-91]()

---

## Public Utilities

### convert_function_to_tool

The `convert_function_to_tool` function converts a Python callable into a `Tool` object that can be passed to the `chat()` method. This enables language models to call Python functions during conversations.

**Function Signature:**
```python
def convert_function_to_tool(func: Callable) -> Tool
```

**Location:** [ollama/_utils.py:56-90]()

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `func` | `Callable` | A Python function with type annotations and Google-style docstring |

**Returns:** A `Tool` object containing the function schema with name, description, and parameter specifications.

**Behavior:**

1. Extracts the function's signature and type annotations using `inspect`
2. Parses the docstring to extract function description and parameter descriptions
3. Generates a JSON schema from the function signature using Pydantic's schema generation
4. Normalizes the schema to match the Tool format expected by Ollama
5. Handles optional parameters by removing them from the required list
6. Returns a validated `Tool` object

The function requires Google-style docstrings for proper description extraction. Type annotations are used to determine parameter types, defaulting to `string` if no annotation is provided.

**Sources:** [ollama/_utils.py:56-90](), [ollama/_client.py:29](), [ollama/_client.py:1304-1306]()

#### Google-Style Docstring Format

The function expects docstrings following Google's Python style guide:

```python
def example_function(x: int, y: str) -> int:
    """
    Brief description on the first line.
    
    Args:
        x: Description of parameter x
        y: Description of parameter y
    
    Returns:
        Description of return value
    """
```

The docstring parser handles:
- Multi-line parameter descriptions
- Optional parameter type annotations in parentheses: `x (integer): Description`
- Colons in descriptions: `x: Description with :colons: inside`
- Whitespace variations and indentation inconsistencies

**Sources:** [ollama/_utils.py:13-53](), [tests/test_utils.py:116-138](), [tests/test_utils.py:140-158]()

#### Type Mapping

The function maps Python type annotations to JSON schema types:

| Python Type | JSON Schema Type | Notes |
|-------------|------------------|-------|
| `int` | `integer` | |
| `str` | `string` | Default if no annotation |
| `list`, `List`, `Sequence` | `array` | |
| `dict`, `Dict`, `Mapping` | `object` | |
| `set`, `Set` | `array` | |
| `tuple`, `Tuple` | `array` | |
| `Union[T, None]`, `Optional[T]` | `T` | Removed from required list |
| `Union[T1, T2, ...]` | Multiple types | Comma-separated string |

**Sources:** [ollama/_utils.py:69-79](), [tests/test_utils.py:47-114]()

#### Usage Example

```python
from ollama import Client, convert_function_to_tool

def get_weather(city: str, unit: str = "celsius") -> dict:
    """
    Get the current weather for a city.
    
    Args:
        city: The name of the city
        unit: Temperature unit (celsius or fahrenheit)
    
    Returns:
        Weather information as a dictionary
    """
    # Implementation here
    pass

client = Client()
tool = convert_function_to_tool(get_weather)

response = client.chat(
    model='llama3.2',
    messages=[{'role': 'user', 'content': 'What is the weather in Paris?'}],
    tools=[tool]
)
```

**Sources:** [ollama/_client.py:343-367](), [tests/test_utils.py:8-28]()

---

## Internal Utilities

These functions are used internally by the client implementation and are not part of the public API. They are prefixed with underscore to indicate their private nature.

### _parse_docstring

Parses Google-style docstrings to extract function descriptions and parameter documentation.

**Function Signature:**
```python
def _parse_docstring(doc_string: Union[str, None]) -> dict[str, str]
```

**Location:** [ollama/_utils.py:13-53]()

**Algorithm:**

1. Splits docstring into sections based on keywords: `Args:`, `Returns:`, `Yields:`, `Raises:`
2. Extracts the main description (lines before `Args:`)
3. Parses the `Args:` section to extract parameter names and descriptions
4. Handles various formatting patterns:
   - `param: description`
   - `param (type): description`
   - Multi-line descriptions with indentation
5. Returns a dictionary mapping parameter names to their descriptions

The parser uses a state machine approach, tracking the current context (description, args, returns) and accumulating text until section boundaries are encountered.

**Sources:** [ollama/_utils.py:13-53]()

### _copy_images, _copy_messages, _copy_tools

These functions normalize user inputs into their corresponding type objects. They are used by the `chat()` and `generate()` methods to accept flexible input formats.

#### _copy_images

**Function Signature:**
```python
def _copy_images(images: Optional[Sequence[Union[Image, Any]]]) -> Iterator[Image]
```

**Location:** [ollama/_client.py:1292-1294]()

Converts various image representations (strings, bytes, Image objects) into `Image` objects. If an item is already an `Image`, it's yielded as-is. Otherwise, it's wrapped in a new `Image` object with the value assigned.

#### _copy_messages

**Function Signature:**
```python
def _copy_messages(messages: Optional[Sequence[Union[Mapping[str, Any], Message]]]) -> Iterator[Message]
```

**Location:** [ollama/_client.py:1297-1301]()

Normalizes messages from dictionaries or `Message` objects. Special handling for the `images` field: if present, all images are normalized using `_copy_images`. The function filters out `None` values from the message dictionary.

#### _copy_tools

**Function Signature:**
```python
def _copy_tools(tools: Optional[Sequence[Union[Mapping[str, Any], Tool, Callable]]] = None) -> Iterator[Tool]
```

**Location:** [ollama/_client.py:1304-1306]()

Normalizes tools from various formats:
- If the tool is a `Callable`, calls `convert_function_to_tool` to generate the schema
- If it's a dictionary or `Tool` object, validates it using `Tool.model_validate`

This enables the flexible tool input format where users can pass Python functions directly to the `chat()` method.

**Sources:** [ollama/_client.py:1292-1306]()

### _as_path

**Function Signature:**
```python
def _as_path(s: Optional[Union[str, PathLike]]) -> Union[Path, None]
```

**Location:** [ollama/_client.py:1309-1316]()

Converts a string or PathLike object to a `Path` object if it represents an existing file path. Returns `None` if:
- The input is `None`
- The input is not a string or Path
- The path does not exist
- An exception occurs during path checking

This utility provides safe path conversion with existence validation.

**Sources:** [ollama/_client.py:1309-1316]()

### _parse_host

**Function Signature:**
```python
def _parse_host(host: Optional[str]) -> str
```

**Location:** [ollama/_client.py:1319-1406]()

Parses and normalizes host URL strings into a consistent format. The function handles various input formats:

**Input Handling:**

| Input Format | Output Format | Notes |
|--------------|---------------|-------|
| `None` or `''` | `http://127.0.0.1:11434` | Default Ollama host |
| `1.2.3.4` | `http://1.2.3.4:11434` | IPv4 with default port |
| `:56789` | `http://127.0.0.1:56789` | Custom port on localhost |
| `example.com` | `http://example.com:11434` | Domain with default port |
| `http://example.com` | `http://example.com:80` | HTTP explicit scheme |
| `https://example.com` | `https://example.com:443` | HTTPS explicit scheme |
| `example.com/path` | `http://example.com:11434/path` | Domain with path |
| `[::1]` | `http://[::1]:11434` | IPv6 address |

**Algorithm:**

1. Extracts scheme (`http` or `https`) from the input, defaulting to `http`
2. Determines the default port: 80 for HTTP, 443 for HTTPS, 11434 for unspecified
3. Uses `urllib.parse.urlsplit` to parse the URL components
4. Extracts hostname and port, with fallbacks to defaults
5. Handles IPv6 addresses by ensuring proper square bracket formatting
6. Preserves path components if present
7. Returns normalized URL in format: `{scheme}://{host}:{port}[/path]`

The function includes extensive doctests demonstrating all supported input formats.

**Sources:** [ollama/_client.py:1319-1406]()

---

## Function Conversion Flow

The following diagram illustrates how Python functions are converted into Tool schemas:

```mermaid
flowchart TD
    UserFunction["Python Function<br/>with annotations and docstring"]
    ConvertFunc["convert_function_to_tool()"]
    ParseDoc["_parse_docstring()"]
    InspectSig["inspect.signature()"]
    PydanticSchema["Pydantic Schema Generation"]
    SchemaTransform["Schema Transformation"]
    ToolObject["Tool Object"]
    
    UserFunction --> ConvertFunc
    ConvertFunc --> ParseDoc
    ConvertFunc --> InspectSig
    ConvertFunc --> PydanticSchema
    
    ParseDoc --> |"description text<br/>param descriptions"| SchemaTransform
    InspectSig --> |"parameter names<br/>type annotations"| PydanticSchema
    PydanticSchema --> |"JSON schema"| SchemaTransform
    
    SchemaTransform --> |"normalized schema"| ToolObject
    
    subgraph "Docstring Processing"
        ParseDoc
    end
    
    subgraph "Type Processing"
        InspectSig
        PydanticSchema
    end
```

**Sources:** [ollama/_utils.py:56-90]()

---

## Internal Utility Usage in Client

This diagram shows how internal utilities are invoked within the client implementation:

```mermaid
flowchart LR
    subgraph "User Input"
        FuncInput["Python functions"]
        DictInput["Dictionaries"]
        ObjectInput["Type objects"]
    end
    
    subgraph "Client Methods"
        ChatMethod["Client.chat()"]
        GenMethod["Client.generate()"]
    end
    
    subgraph "Internal Utilities"
        CopyTools["_copy_tools()"]
        CopyMsgs["_copy_messages()"]
        CopyImgs["_copy_images()"]
        ConvFunc["convert_function_to_tool()"]
    end
    
    subgraph "Request Construction"
        ChatReq["ChatRequest"]
        GenReq["GenerateRequest"]
    end
    
    FuncInput --> CopyTools
    DictInput --> CopyTools
    ObjectInput --> CopyTools
    
    CopyTools --> |"callable"| ConvFunc
    ConvFunc --> |"Tool"| ChatReq
    
    ChatMethod --> CopyTools
    ChatMethod --> CopyMsgs
    
    GenMethod --> CopyImgs
    
    CopyMsgs --> |"images field"| CopyImgs
    CopyMsgs --> |"Message"| ChatReq
    CopyImgs --> |"Image"| GenReq
    CopyTools --> |"Tool"| ChatReq
```

**Sources:** [ollama/_client.py:375-392](), [ollama/_client.py:1292-1306]()

---

## Docstring Parsing State Machine

The `_parse_docstring` function uses a state-based parser to extract structured information:

```mermaid
stateDiagram-v2
    [*] --> Description: Start parsing
    Description --> Args: "Args:" keyword
    Args --> ArgParsing: Parse arguments
    ArgParsing --> ArgParsing: Accumulate lines
    Args --> Returns: "Returns:" keyword
    Args --> Yields: "Yields:" keyword
    Args --> Raises: "Raises:" keyword
    
    Description --> [*]: End of docstring
    ArgParsing --> [*]: End of docstring
    Returns --> [*]: "Returns:" found
    Yields --> [*]: "Yields:" found
    Raises --> [*]: "Raises:" found
    
    note right of Description
        Hash of docstring as key
        Accumulate description text
    end note
    
    note right of ArgParsing
        Extract param name and description
        Handle multi-line descriptions
        Support various formats:
        - param: desc
        - param (type): desc
    end note
```

**Sources:** [ollama/_utils.py:13-53]()

---

## Type Annotation to JSON Schema Mapping

The conversion process transforms Python type annotations into JSON schema types:

```mermaid
flowchart TB
    subgraph "Python Type Space"
        IntType["int"]
        StrType["str"]
        ListType["list[T], List[T]"]
        DictType["dict[K,V], Dict[K,V]"]
        OptType["Optional[T], Union[T, None]"]
        UnionType["Union[T1, T2, ...]"]
        NoType["No annotation"]
    end
    
    subgraph "Processing"
        InspectSig["inspect.signature()"]
        PydanticGen["Pydantic schema generation"]
        TypeNorm["Type normalization"]
    end
    
    subgraph "JSON Schema Space"
        IntSchema["'integer'"]
        StrSchema["'string'"]
        ArrSchema["'array'"]
        ObjSchema["'object'"]
        MultiSchema["'T1, T2, ...'"]
        DefaultSchema["'string' (default)"]
    end
    
    IntType --> InspectSig
    StrType --> InspectSig
    ListType --> InspectSig
    DictType --> InspectSig
    OptType --> InspectSig
    UnionType --> InspectSig
    NoType --> InspectSig
    
    InspectSig --> PydanticGen
    PydanticGen --> TypeNorm
    
    TypeNorm --> |"int"| IntSchema
    TypeNorm --> |"str"| StrSchema
    TypeNorm --> |"array types"| ArrSchema
    TypeNorm --> |"object types"| ObjSchema
    TypeNorm --> |"Union"| MultiSchema
    TypeNorm --> |"missing"| DefaultSchema
    
    OptType -.-> |"Remove from<br/>required list"| TypeNorm
```

**Sources:** [ollama/_utils.py:69-79](), [tests/test_utils.py:47-114]()

---

## Host URL Normalization

The `_parse_host` function standardizes various host format inputs:

```mermaid
flowchart TD
    Input["Host string input"]
    CheckEmpty{"Empty or None?"}
    ParseScheme["Extract scheme<br/>(http/https)"]
    ParseHost["Parse with urlsplit"]
    CheckIPv6{"IPv6 address?"}
    AddBrackets["Add square brackets"]
    CheckPath{"Has path?"}
    BuildURL["Build normalized URL"]
    Output["Normalized URL string"]
    
    Input --> CheckEmpty
    CheckEmpty -->|"Yes"| DefaultHost["Default:<br/>http://127.0.0.1:11434"]
    CheckEmpty -->|"No"| ParseScheme
    
    ParseScheme --> ParseHost
    ParseHost --> CheckIPv6
    
    CheckIPv6 -->|"Yes"| AddBrackets
    CheckIPv6 -->|"No"| CheckPath
    AddBrackets --> CheckPath
    
    CheckPath -->|"Yes"| BuildURL
    CheckPath -->|"No"| BuildURL
    
    BuildURL --> Output
    DefaultHost --> Output
    
    note right of ParseScheme
        Default scheme: http
        Default port: 11434
        http: port 80
        https: port 443
    end note
```

**Sources:** [ollama/_client.py:1319-1406]()

---

## Complete Tool Conversion Example

The following table demonstrates the complete transformation pipeline:

| Stage | Content | Location |
|-------|---------|----------|
| **Input Function** | ```python<br/>def add_numbers(x: int, y: int = 0) -> int:<br/>    """Add two numbers.<br/>    Args:<br/>        x: First number<br/>        y: Second number<br/>    """``` | User code |
| **Signature Extraction** | `parameters: {x: int, y: int}`<br/>`defaults: {y: 0}` | `inspect.signature()` |
| **Docstring Parsing** | `description: "Add two numbers."`<br/>`x: "First number"`<br/>`y: "Second number"` | `_parse_docstring()` |
| **Pydantic Schema** | ```json<br/>{<br/>  "properties": {<br/>    "x": {"type": "integer"},<br/>    "y": {"type": "integer"}<br/>  },<br/>  "required": ["x", "y"]<br/>}``` | `pydantic.BaseModel` |
| **Schema Transformation** | Remove `y` from required (has default)<br/>Add descriptions to properties | `convert_function_to_tool()` |
| **Output Tool** | ```python<br/>Tool(<br/>  type='function',<br/>  function=Tool.Function(<br/>    name='add_numbers',<br/>    description='Add two numbers.',<br/>    parameters={<br/>      'type': 'object',<br/>      'properties': {<br/>        'x': {'type': 'integer', 'description': 'First number'},<br/>        'y': {'type': 'integer', 'description': 'Second number'}<br/>      },<br/>      'required': ['x']<br/>    }<br/>  )<br/>)``` | `Tool` object |

**Sources:** [ollama/_utils.py:56-90](), [tests/test_utils.py:8-28]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/README.md](examples/README.md)
- [examples/chat.py](examples/chat.py)
- [examples/create.py](examples/create.py)
- [examples/thinking-levels.py](examples/thinking-levels.py)

</details>



## Purpose and Scope

This section provides practical examples demonstrating how to use the ollama-python library. It covers fundamental operations through advanced features, organized by common use cases and patterns. Each subsection provides detailed code references and explanations for specific capabilities.

For API reference documentation including method signatures and type definitions, see [API Reference](#3). For configuration details and client setup, see [Configuration and Options](#5.2). For asynchronous programming patterns, see [Synchronous vs. Asynchronous](#5.1).

---

## Example Organization

The library provides over 40 example scripts in the `examples/` directory, organized by feature area. These examples demonstrate both basic and advanced usage patterns, with separate variants for synchronous, asynchronous, and streaming operations.

```mermaid
graph TB
    subgraph "examples/ Directory"
        BASIC["Basic Operations<br/>chat.py<br/>generate.py<br/>list.py"]
        ASYNC["Async Variants<br/>async-chat.py<br/>async-generate.py<br/>async-tools.py"]
        STREAM["Streaming<br/>chat-stream.py<br/>generate-stream.py<br/>gpt-oss-tools-stream.py"]
        TOOLS["Tools/Functions<br/>tools.py<br/>multi-tool.py<br/>gpt-oss-tools.py"]
        MULTI["Multimodal<br/>multimodal-chat.py<br/>multimodal-generate.py"]
        STRUCT["Structured Output<br/>structured-outputs.py<br/>async-structured-outputs.py<br/>structured-outputs-image.py"]
        MGMT["Model Management<br/>pull.py<br/>create.py<br/>show.py<br/>ps.py"]
        ADV["Advanced Features<br/>web-search.py<br/>thinking.py<br/>web-search-mcp.py"]
        FIM["Code Completion<br/>fill-in-middle.py"]
        EMBED["Embeddings<br/>embed.py"]
        HIST["History<br/>chat-with-history.py"]
    end
    
    BASIC --> ASYNC
    BASIC --> STREAM
    BASIC --> TOOLS
    TOOLS --> MULTI
    TOOLS --> STRUCT
    BASIC --> MGMT
    TOOLS --> ADV
    BASIC --> FIM
    BASIC --> EMBED
    BASIC --> HIST
    
    style BASIC fill:#f9f9f9
    style TOOLS fill:#f9f9f9
    style ADV fill:#f9f9f9
```

**Sources:** [examples/README.md:1-124]()

---

## Usage Patterns

The library provides three primary usage patterns, each suitable for different scenarios. Users can choose between top-level convenience functions, explicit client instantiation, or asynchronous clients.

```mermaid
graph LR
    subgraph "Usage Patterns"
        TOP["Top-Level Functions<br/>ollama.chat()<br/>ollama.generate()<br/>ollama.list()"]
        SYNC["Client Class<br/>client = Client()<br/>client.chat()"]
        ASYNC["AsyncClient Class<br/>client = AsyncClient()<br/>await client.chat()"]
    end
    
    subgraph "Implementation (_client.py)"
        BASE["BaseClient"]
        CLIENT_IMPL["Client"]
        ASYNC_IMPL["AsyncClient"]
    end
    
    subgraph "Use Cases"
        SIMPLE["Simple Scripts<br/>Quick prototypes"]
        CUSTOM["Custom Configuration<br/>Headers, timeouts"]
        CONCURRENT["Concurrent Operations<br/>High throughput"]
    end
    
    TOP -.delegates to.-> CLIENT_IMPL
    SYNC --> CLIENT_IMPL
    ASYNC --> ASYNC_IMPL
    
    BASE --> CLIENT_IMPL
    BASE --> ASYNC_IMPL
    
    SIMPLE --> TOP
    CUSTOM --> SYNC
    CONCURRENT --> ASYNC
    
    style TOP fill:#f9f9f9
    style SYNC fill:#f9f9f9
    style ASYNC fill:#f9f9f9
```

**Top-Level Functions** ([README.md:19-32]()) provide the simplest interface for quick scripts and prototypes:

```python
from ollama import chat
response = chat(model='gemma3', messages=[...])
```

**Client Class** ([README.md:129-146]()) enables custom configuration including host, headers, and timeouts:

```python
from ollama import Client
client = Client(host='http://localhost:11434', headers={'x-api-key': 'value'})
response = client.chat(model='gemma3', messages=[...])
```

**AsyncClient Class** ([README.md:148-175]()) supports asynchronous operations for concurrent workloads:

```python
from ollama import AsyncClient
response = await AsyncClient().chat(model='gemma3', messages=[...])
```

**Sources:** [README.md:17-175](), [examples/chat.py:1-11](), [examples/async-chat.py:1-11]()

---

## Learning Path

The examples follow a progressive learning path, starting with basic operations and advancing to complex features. This diagram shows the recommended progression through the example files.

```mermaid
graph TD
    START["New User"]
    
    subgraph "Level 1: Core Operations"
        CHAT["chat.py<br/>Basic chat interaction"]
        GEN["generate.py<br/>Text generation"]
        LIST["list.py<br/>View available models"]
    end
    
    subgraph "Level 2: Patterns"
        ASYNC_CHAT["async-chat.py<br/>Async operations"]
        STREAM["chat-stream.py<br/>Real-time streaming"]
        HIST["chat-with-history.py<br/>Multi-turn conversation"]
    end
    
    subgraph "Level 3: Advanced"
        TOOLS["tools.py<br/>Function calling"]
        MULTI["multimodal-chat.py<br/>Images + text"]
        STRUCT["structured-outputs.py<br/>JSON schemas"]
    end
    
    subgraph "Level 4: Specialized"
        MULTI_TOOL["multi-tool.py<br/>Multiple tools + thinking"]
        WEB["web-search.py<br/>Web integration"]
        MCP["web-search-mcp.py<br/>MCP server"]
    end
    
    subgraph "Model Management"
        PULL["pull.py<br/>Download models"]
        CREATE["create.py<br/>Custom models"]
        SHOW["show.py<br/>Inspect models"]
    end
    
    START --> CHAT
    START --> GEN
    START --> LIST
    
    CHAT --> ASYNC_CHAT
    CHAT --> STREAM
    CHAT --> HIST
    
    STREAM --> TOOLS
    HIST --> TOOLS
    TOOLS --> MULTI
    TOOLS --> STRUCT
    
    TOOLS --> MULTI_TOOL
    MULTI_TOOL --> WEB
    WEB --> MCP
    
    LIST --> PULL
    PULL --> CREATE
    CREATE --> SHOW
    
    style CHAT fill:#f9f9f9
    style TOOLS fill:#f9f9f9
    style MULTI_TOOL fill:#f9f9f9
```

**Sources:** [examples/README.md:1-124]()

---

## Quick Reference

This table maps common operations to their corresponding API functions and example files.

| Operation | Function/Method | Example File | Subsection |
|-----------|----------------|--------------|------------|
| Send a chat message | `chat()` or `client.chat()` | [examples/chat.py:1-11]() | [4.1](#4.1) |
| Generate text | `generate()` or `client.generate()` | [examples/generate.py:1-11]() | [4.1](#4.1) |
| List models | `list()` or `client.list()` | [examples/list.py:1-11]() | [4.5](#4.5) |
| Stream responses | Set `stream=True` parameter | [examples/chat-stream.py:1-11]() | [4.6](#4.6) |
| Call Python functions | Pass `tools` parameter | [examples/tools.py:1-50]() | [4.2](#4.2) |
| Use images | Include images in messages | [examples/multimodal-chat.py:1-30]() | [4.3](#4.3) |
| Enforce JSON schema | Pass `format` parameter | [examples/structured-outputs.py:1-40]() | [4.4](#4.4) |
| Download model | `pull()` or `client.pull()` | [examples/pull.py:1-20]() | [4.5](#4.5) |
| Create custom model | `create()` or `client.create()` | [examples/create.py:1-10]() | [4.5](#4.5) |
| Generate embeddings | `embed()` or `client.embed()` | [examples/embed.py:1-15]() | [4.1](#4.1) |
| Enable thinking mode | Pass `think` parameter | [examples/thinking.py:1-20]() | [4.8](#4.8) |
| Web search | `web_search()` or `client.web_search()` | [examples/web-search.py:1-30]() | [4.8](#4.8) |
| Maintain conversation | Append responses to messages list | [examples/chat-with-history.py:1-30]() | [4.7](#4.7) |

**Sources:** [examples/README.md:15-124](), [README.md:178-251]()

---

## Core API Functions

The library exposes its functionality through three primary API functions, each with specific use cases. These functions are available both as top-level imports and as methods on `Client`/`AsyncClient` instances.

```mermaid
graph TB
    subgraph "API Functions (ollama/__init__.py)"
        CHAT["chat()<br/>ChatRequest → ChatResponse<br/>Conversational interaction"]
        GEN["generate()<br/>GenerateRequest → GenerateResponse<br/>Text completion"]
        EMBED["embed() / embeddings()<br/>EmbedRequest → EmbedResponse<br/>Vector representations"]
    end
    
    subgraph "Request Types (_types.py)"
        CHAT_REQ["ChatRequest<br/>model, messages, tools"]
        GEN_REQ["GenerateRequest<br/>model, prompt, images"]
        EMBED_REQ["EmbedRequest<br/>model, input"]
    end
    
    subgraph "Response Types (_types.py)"
        CHAT_RESP["ChatResponse<br/>message, done, metrics"]
        GEN_RESP["GenerateResponse<br/>response, done, metrics"]
        EMBED_RESP["EmbedResponse<br/>embeddings"]
    end
    
    CHAT --> CHAT_REQ
    GEN --> GEN_REQ
    EMBED --> EMBED_REQ
    
    CHAT_REQ --> CHAT_RESP
    GEN_REQ --> GEN_RESP
    EMBED_REQ --> EMBED_RESP
    
    style CHAT fill:#f9f9f9
    style GEN fill:#f9f9f9
    style EMBED fill:#f9f9f9
```

**chat() function** ([README.md:181-185]()) is the primary interface for conversational interactions, supporting message history, tools, and multimodal inputs. See [Basic Operations](#4.1) for simple usage and [Function Calling with Tools](#4.2) for advanced patterns.

**generate() function** ([README.md:187-191]()) provides text completion with a single prompt, suitable for code generation, fill-in-the-middle, and simple text generation tasks. See [Basic Operations](#4.1) for examples.

**embed() function** ([README.md:236-245]()) generates vector embeddings for text inputs, supporting both single strings and batches. See [Basic Operations](#4.1) for embedding examples.

**Sources:** [README.md:177-251]()

---

## Example Categories Overview

Each subsection provides detailed examples for specific feature areas. The following sections are organized by complexity and feature dependency.

### Basic Operations ([4.1](#4.1))

Covers fundamental operations including `chat()`, `generate()`, `embed()`, and `list()`. These examples demonstrate the simplest usage patterns with minimal configuration.

**Key Examples:**
- [examples/chat.py:1-11]() - Basic chat interaction
- [examples/generate.py:1-11]() - Text generation
- [examples/list.py:1-11]() - List available models
- [examples/embed.py:1-15]() - Generate embeddings

### Function Calling with Tools ([4.2](#4.2))

Demonstrates tool/function calling capabilities, allowing LLMs to invoke Python functions. Includes synchronous, asynchronous, and multi-tool scenarios.

**Key Examples:**
- [examples/tools.py:1-50]() - Basic function calling
- [examples/async-tools.py:1-50]() - Async function calling
- [examples/multi-tool.py:1-100]() - Multiple tools with thinking

### Multimodal Capabilities ([4.3](#4.3))

Shows how to use images with chat and generation functions, enabling vision-language model interactions.

**Key Examples:**
- [examples/multimodal-chat.py:1-30]() - Chat with images
- [examples/multimodal-generate.py:1-30]() - Generate with images

### Structured Outputs ([4.4](#4.4))

Enforces JSON schemas and Pydantic models for structured LLM responses, ensuring predictable output formats.

**Key Examples:**
- [examples/structured-outputs.py:1-40]() - JSON schema validation
- [examples/structured-outputs-image.py:1-50]() - Structured output with images

### Model Management ([4.5](#4.5))

Covers complete model lifecycle operations including pulling, creating, inspecting, and deleting models.

**Key Examples:**
- [examples/pull.py:1-20]() - Download models
- [examples/create.py:1-10]() - Create custom models
- [examples/show.py:1-15]() - Inspect model details
- [examples/ps.py:1-15]() - Monitor running models

### Streaming Responses ([4.6](#4.6))

Demonstrates real-time output streaming for chat, generate, and model operations by setting `stream=True`.

**Key Examples:**
- [examples/chat-stream.py:1-20]() - Stream chat responses
- [examples/generate-stream.py:1-20]() - Stream generation output

### Conversation History ([4.7](#4.7))

Maintains conversation context across multiple turns by managing message history.

**Key Examples:**
- [examples/chat-with-history.py:1-30]() - Multi-turn conversation

### Advanced Features ([4.8](#4.8))

Covers specialized capabilities including web search, web fetch, thinking mode, and MCP server integration.

**Key Examples:**
- [examples/web-search.py:1-30]() - Web-augmented generation
- [examples/thinking.py:1-20]() - Expose reasoning process
- [examples/thinking-levels.py:1-26]() - Control thinking depth
- [examples/web-search-mcp.py:1-100]() - MCP server deployment

**Sources:** [examples/README.md:1-124]()

---

## Response Access Patterns

The library provides flexible ways to access response data, supporting both dictionary-style and attribute-style access through the `SubscriptableBaseModel` base class.

```mermaid
graph LR
    subgraph "Response Object"
        RESP["ChatResponse<br/>SubscriptableBaseModel"]
    end
    
    subgraph "Access Patterns"
        DICT["Dictionary Access<br/>response['message']['content']"]
        ATTR["Attribute Access<br/>response.message.content"]
        FIELD["Direct Field Access<br/>response.model_dump()"]
    end
    
    subgraph "Type Safety"
        TYPE["Type Hints<br/>response: ChatResponse"]
        VALID["Pydantic Validation<br/>Automatic parsing"]
    end
    
    RESP --> DICT
    RESP --> ATTR
    RESP --> FIELD
    
    TYPE --> RESP
    VALID --> RESP
    
    style RESP fill:#f9f9f9
    style DICT fill:#f9f9f9
    style ATTR fill:#f9f9f9
```

**Dictionary-style access** ([README.md:29]()) allows treating responses as dictionaries:
```python
print(response['message']['content'])
```

**Attribute-style access** ([README.md:31-32]()) provides cleaner syntax with IDE autocompletion:
```python
print(response.message.content)
```

Both patterns are supported by `SubscriptableBaseModel`, which extends Pydantic's validation with dictionary-like subscripting. See [Data Types and Models](#3.2) for complete type definitions.

**Sources:** [README.md:19-34]()

---

## Async and Streaming Patterns

The library supports two orthogonal concerns: asynchronous execution (using `AsyncClient`) and response streaming (using `stream=True`). These can be combined for async streaming.

| Pattern | Client Type | Stream Setting | Return Type | Example |
|---------|-------------|----------------|-------------|---------|
| Sync, blocking | `Client` | `stream=False` | Single response object | [examples/chat.py:1-11]() |
| Sync, streaming | `Client` | `stream=True` | Iterator | [examples/chat-stream.py:1-20]() |
| Async, blocking | `AsyncClient` | `stream=False` | Awaitable response | [examples/async-chat.py:1-11]() |
| Async, streaming | `AsyncClient` | `stream=True` | Async iterator | [README.md:163-175]() |

**Streaming with synchronous client** ([README.md:36-51]()) returns a standard Python iterator:
```python
for chunk in chat(model='gemma3', messages=[...], stream=True):
    print(chunk['message']['content'])
```

**Streaming with async client** ([README.md:163-175]()) returns an async generator:
```python
async for part in await AsyncClient().chat(model='gemma3', messages=[...], stream=True):
    print(part['message']['content'])
```

For detailed async patterns and concurrency considerations, see [Synchronous vs. Asynchronous](#5.1).

**Sources:** [README.md:36-175]()

---

## Cloud Model Support

The library supports both local Ollama models and cloud-hosted models through two access patterns: via local Ollama (with `ollama signin`) or directly via the Ollama API (with API key).

**Local Ollama with cloud models** ([README.md:59-89]()) requires one-time sign-in:
```bash
ollama signin
ollama pull gpt-oss:120b-cloud
```

**Direct cloud API access** ([README.md:91-127]()) requires an API key from [ollama.com](https://ollama.com/settings/keys):
```python
client = Client(
    host='https://ollama.com',
    headers={'Authorization': 'Bearer ' + os.environ['OLLAMA_API_KEY']}
)
```

Cloud models include `deepseek-v3.1:671b-cloud`, `gpt-oss:20b-cloud`, `gpt-oss:120b-cloud`, `kimi-k2:1t-cloud`, and others. See [ollama.com/search?c=cloud](https://ollama.com/search?c=cloud) for the complete list.

**Sources:** [README.md:53-127]()

---

## Next Steps

For detailed examples in each category, navigate to the relevant subsection:

- **Start with basics:** [Basic Operations](#4.1) covers chat, generate, embed, and list operations
- **Add interactivity:** [Function Calling with Tools](#4.2) enables LLM-to-function integration
- **Work with images:** [Multimodal Capabilities](#4.3) demonstrates vision-language models
- **Structure output:** [Structured Outputs](#4.4) enforces JSON schemas
- **Manage models:** [Model Management](#4.5) covers pull, create, and delete operations
- **Stream responses:** [Streaming Responses](#4.6) provides real-time output
- **Build conversations:** [Conversation History](#4.7) maintains context
- **Explore advanced features:** [Advanced Features](#4.8) covers web search, thinking, and MCP

For configuration and client customization, see [Configuration and Options](#5.2). For error handling patterns, see [Error Handling](#5.3).

**Sources:** [examples/README.md:1-124]()

---

# Page: Basic Operations

# Basic Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/README.md](examples/README.md)
- [examples/chat.py](examples/chat.py)
- [examples/create.py](examples/create.py)
- [examples/ps.py](examples/ps.py)
- [examples/show.py](examples/show.py)
- [examples/thinking-levels.py](examples/thinking-levels.py)

</details>



This document covers the fundamental operations available in the ollama-python library: chat, generate, and embed. It demonstrates both synchronous and asynchronous usage patterns using the core client classes and top-level convenience functions. For advanced features like function calling with tools, see [Function Calling with Tools](#4.2). For model management operations, see [Model Management](#4.5).

## Core Operations Overview

The ollama-python library provides three primary operations that correspond directly to the Ollama API endpoints. These operations are available through both top-level convenience functions and client instance methods.

```mermaid
graph TB
    subgraph "Top-Level Functions (ollama/__init__.py)"
        chat_func["chat()"]
        generate_func["generate()"]
        embed_func["embed()"]
        embeddings_func["embeddings()"]
    end
    
    subgraph "Client Classes (ollama/_client.py)"
        Client["Client"]
        AsyncClient["AsyncClient"]
    end
    
    subgraph "Core Methods"
        sync_chat["Client.chat()"]
        sync_generate["Client.generate()"]
        sync_embed["Client.embed()"]
        async_chat["AsyncClient.chat()"]
        async_generate["AsyncClient.generate()"]
        async_embed["AsyncClient.embed()"]
    end
    
    subgraph "API Endpoints"
        api_chat["/api/chat"]
        api_generate["/api/generate"]
        api_embed["/api/embed"]
    end
    
    chat_func --> sync_chat
    generate_func --> sync_generate
    embed_func --> sync_embed
    embeddings_func --> sync_embed
    
    Client --> sync_chat
    Client --> sync_generate
    Client --> sync_embed
    
    AsyncClient --> async_chat
    AsyncClient --> async_generate
    AsyncClient --> async_embed
    
    sync_chat --> api_chat
    sync_generate --> api_generate
    sync_embed --> api_embed
    async_chat --> api_chat
    async_generate --> api_generate
    async_embed --> api_embed
```

Sources: [ollama/__init__.py](), [ollama/_client.py](), [examples/README.md:15-27]()

## Synchronous Operations

### Chat Operation

The `chat()` function enables conversational interactions with language models using the `ChatRequest` and `ChatResponse` types. Messages follow the standard role-based format with 'user', 'assistant', and 'system' roles.

Basic chat example using the top-level function:
[examples/chat.py]()

Chat with conversation history:
[examples/chat-with-history.py:22-34]()

The response contains a `ChatResponse` object with a `message` field containing the assistant's reply. The conversation history is maintained by appending both user and assistant messages to the messages list.

### Generate Operation  

The `generate()` function provides text completion capabilities using the `GenerateRequest` and `GenerateResponse` types. It accepts a prompt string and returns generated text.

Basic generation example:
[examples/generate.py]()

The response contains a `GenerateResponse` object with a `response` field containing the generated text.

### Embed Operation

The `embed()` and `embeddings()` functions generate vector embeddings for text using the `EmbedRequest` and `EmbedResponse` types.

Basic embedding example:
[examples/embed.py]()

The response contains numerical vector representations suitable for similarity calculations and semantic search applications.

Sources: [examples/chat-with-history.py:1-35](), [examples/README.md:15-21](), [examples/README.md:22-27](), [examples/README.md:109-111]()

## Asynchronous Operations

All core operations support asynchronous execution through the `AsyncClient` class. The async methods have identical signatures to their synchronous counterparts but must be awaited.

### Async Chat

Asynchronous chat using `AsyncClient.chat()`:
[examples/async-chat.py:6-16]()

### Async Generate

Asynchronous text generation using `AsyncClient.generate()`:
[examples/async-generate.py:6-9]()

The async client must be imported and instantiated before use. All async methods return the same response types as their synchronous equivalents.

Sources: [examples/async-chat.py:1-21](), [examples/async-generate.py:1-17]()

## Client Usage Patterns

The library supports multiple usage patterns depending on application requirements. The choice between patterns affects resource management and configuration options.

```mermaid
graph LR
    subgraph "Usage Patterns"
        TopLevel["Top-level Functions"]
        DefaultClient["Default Client Instance"]
        CustomClient["Custom Client Instance"]
        AsyncClient["AsyncClient Instance"]
    end
    
    subgraph "Implementation Details"
        _client["_client = Client()"]
        client_new["client = Client(host=...)"]
        async_client["client = AsyncClient()"]
    end
    
    subgraph "Use Cases"
        Simple["Simple Scripts"]
        Configuration["Custom Configuration"]
        Async["Async Applications"]
        Concurrent["Concurrent Operations"]
    end
    
    TopLevel --> _client
    DefaultClient --> _client
    CustomClient --> client_new
    AsyncClient --> async_client
    
    Simple --> TopLevel
    Configuration --> CustomClient
    Async --> AsyncClient
    Concurrent --> AsyncClient
    
    _client -.-> "ollama.chat()"
    client_new -.-> "client.chat()"
    async_client -.-> "await client.chat()"
```

Sources: [ollama/__init__.py](), [ollama/_client.py](), [examples/async-chat.py:14](), [examples/async-generate.py:7]()

## Response Handling

### Single Responses

All basic operations return complete response objects containing the full result. The response types include:

| Operation | Response Type | Key Fields |
|-----------|---------------|------------|
| `chat()` | `ChatResponse` | `message.content`, `message.role` |
| `generate()` | `GenerateResponse` | `response` |
| `embed()` | `EmbedResponse` | `embeddings` |

### Message Structure

Chat responses use the `Message` type defined in `ollama/_types.py` with fields for `role` and `content`. The role field indicates the message source ('user', 'assistant', 'system').

Access pattern for chat responses:
[examples/chat-with-history.py:32]()

Access pattern for generate responses:
[examples/async-generate.py:9]()

### Error Handling

Basic operations may raise `RequestError` or `ResponseError` exceptions defined in `ollama/_types.py`. These should be handled appropriately in production applications.

Sources: [examples/chat-with-history.py:32-34](), [examples/async-generate.py:9](), [ollama/_types.py]()

---

# Page: Function Calling with Tools

# Function Calling with Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/async-tools.py](examples/async-tools.py)
- [examples/gpt-oss-tools-stream.py](examples/gpt-oss-tools-stream.py)
- [examples/gpt-oss-tools.py](examples/gpt-oss-tools.py)
- [examples/multi-tool.py](examples/multi-tool.py)
- [examples/multimodal-generate.py](examples/multimodal-generate.py)
- [examples/tools.py](examples/tools.py)
- [ollama/_utils.py](ollama/_utils.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page demonstrates how to use the ollama-python library's function calling capabilities, which allow language models to invoke Python functions as tools during conversations. Function calling enables models to perform actions like calculations, data retrieval, API calls, and other programmatic tasks.

For basic chat operations without tools, see [Basic Operations](#4.1). For advanced client configuration and options, see [Configuration and Options](#5.2).

## Overview

The ollama-python library supports function calling through the `tools` parameter in `chat()` methods. Tools can be defined as Python functions with proper docstrings or as explicit tool schema dictionaries. When a model determines it needs to use a tool, it returns tool calls that your application must execute and provide back to the model.

## Tool Definition Methods

### Function-Based Tools

The simplest way to define tools is as Python functions with descriptive docstrings. The library automatically converts these to the appropriate tool schema:

**Function Definition Pattern:**
```python
def function_name(param: type) -> return_type:
    """
    Description of what the function does
    
    Args:
        param (type): Description of parameter
        
    Returns:
        return_type: Description of return value
    """
    return implementation
```

**Sources:** [examples/tools.py:4-18](), [examples/async-tools.py:7-18]()

### Manual Tool Schema

Tools can also be defined using explicit dictionaries following the OpenAI function calling format:

**Schema Structure:**
```python
tool_schema = {
    'type': 'function',
    'function': {
        'name': 'function_name',
        'description': 'Function description',
        'parameters': {
            'type': 'object',
            'required': ['param1', 'param2'],
            'properties': {
                'param1': {'type': 'integer', 'description': 'Parameter description'},
                'param2': {'type': 'string', 'description': 'Parameter description'},
            },
        },
    },
}
```

**Sources:** [examples/tools.py:31-45](), [examples/async-tools.py:29-43]()

## Tool Calling Flow

The function calling process follows a specific lifecycle that requires handling tool calls and providing results back to the model:

```mermaid
graph TD
    UserInput["User Message"] --> ChatCall["client.chat(tools=tools)"]
    ChatCall --> Response["ChatResponse"]
    Response --> CheckTools{"response.message.tool_calls?"}
    
    CheckTools -->|Yes| ExtractCalls["Extract tool_calls"]
    CheckTools -->|No| DirectResponse["Use response.message.content"]
    
    ExtractCalls --> IterateTools["for tool in tool_calls"]
    IterateTools --> LookupFunction["available_functions.get(tool.function.name)"]
    LookupFunction --> ExecuteFunction["function(**tool.function.arguments)"]
    ExecuteFunction --> AddToMessages["messages.append({'role': 'tool', 'content': result})"]
    
    AddToMessages --> FinalChat["client.chat(messages=updated_messages)"]
    FinalChat --> FinalResponse["Final Response"]
    
    DirectResponse --> End["Complete"]
    FinalResponse --> End
```

**Sources:** [examples/tools.py:55-82](), [examples/async-tools.py:57-83]()

## Basic Tool Calling Implementation

### Synchronous Pattern

The standard synchronous pattern involves calling `chat()` with tools, checking for tool calls, executing them, and potentially making a follow-up call:

**Key Components:**
- `tools` parameter accepts list of functions and/or tool dictionaries
- `response.message.tool_calls` contains `ToolCall` objects
- Each `ToolCall` has `function.name` and `function.arguments`
- Tool results are added as messages with `role: 'tool'`

```mermaid
graph LR
    Functions["Python Functions"] --> ToolsList["tools=[func1, func2]"]
    ToolsList --> ChatMethod["client.chat()"]
    ChatMethod --> ToolCalls["response.message.tool_calls"]
    ToolCalls --> Execution["function(**arguments)"]
    Execution --> ToolMessages["{'role': 'tool', 'content': result}"]
    ToolMessages --> FinalChat["Second chat() call"]
```

**Sources:** [examples/tools.py:47-82]()

### Asynchronous Pattern

The async pattern follows the same flow but uses `AsyncClient` and `await` for all chat operations:

**Key Differences:**
- Use `AsyncClient()` instead of `Client()`
- All `chat()` calls must be awaited
- Tool execution remains synchronous unless tools themselves are async

**Sources:** [examples/async-tools.py:54-86]()

## Tool Call Response Handling

### Tool Call Data Structure

Tool calls are returned as `ToolCall` objects with the following structure:

**ToolCall Properties:**
- `function.name`: String name of the function to call
- `function.arguments`: Dictionary of arguments to pass to the function

### Function Lookup and Execution

A common pattern is maintaining an `available_functions` dictionary for function lookup:

```python
available_functions = {
    'function_name': function_reference,
    'another_function': another_reference,
}
```

**Execution Pattern:**
1. Check if `function_to_call := available_functions.get(tool.function.name)`
2. Call `function_to_call(**tool.function.arguments)`
3. Convert result to string for tool response message

**Sources:** [examples/tools.py:50-72](), [examples/gpt-oss-tools.py:48-81]()

## Advanced Tool Calling Patterns

### Multiple Tool Calls in Single Response

Models can return multiple tool calls in one response. The implementation must handle all tool calls before proceeding:

```mermaid
graph TD
    Response["ChatResponse"] --> MultipleTools["response.message.tool_calls"]
    MultipleTools --> Loop["for tool in tool_calls"]
    Loop --> Execute["Execute each tool"]
    Execute --> CollectResults["Collect all results"]
    CollectResults --> AddAllToMessages["Add all tool messages"]
    AddAllToMessages --> ContinueChat["Continue conversation"]
```

**Sources:** [examples/multi-tool.py:58-69]()

### Streaming with Tool Calls

Tool calls can be received in streaming responses, requiring accumulation of chunks:

**Streaming Tool Call Handling:**
- Tool calls may arrive across multiple chunks
- Use `tool_calls.extend(chunk.message.tool_calls)` to accumulate
- Process tools after stream completes

**Sources:** [examples/gpt-oss-tools-stream.py:63-106]()

### Thinking Mode Support

Some models like `gpt-oss` support "thinking" mode where they output reasoning before tool calls:

**Thinking Mode Features:**
- `response.message.thinking` contains model's reasoning
- Can be displayed to show model's thought process
- Often used with streaming to show real-time thinking

**Sources:** [examples/gpt-oss-tools.py:66-68](), [examples/multi-tool.py:54-82]()

### Iterative Tool Calling

Some scenarios require multiple rounds of tool calling until the model has all needed information:

```mermaid
graph TD
    Start["Initial Query"] --> Loop{"while True"}
    Loop --> ChatWithTools["client.chat(tools=tools)"]
    ChatWithTools --> CheckToolCalls{"tool_calls present?"}
    CheckToolCalls -->|Yes| ExecuteTools["Execute all tools"]
    ExecuteTools --> AddResults["Add tool results to messages"]
    AddResults --> Loop
    CheckToolCalls -->|No| Break["break - conversation complete"]
```

**Sources:** [examples/gpt-oss-tools.py:60-84]()

## Type Safety and Error Handling

### Argument Type Conversion

Tool call arguments may not always match exact schema types. Defensive programming includes type conversion:

```python
def add_two_numbers(a: int, b: int) -> int:
    # Cast to handle string arguments
    return int(a) + int(b)
```

**Sources:** [examples/tools.py:16-18]()

### Function Not Found Handling

Always handle cases where requested tools are not available:

```python
if function_to_call := available_functions.get(tool.function.name):
    result = function_to_call(**tool.function.arguments)
else:
    print(f'Tool {tool.function.name} not found')
    messages.append({
        'role': 'tool', 
        'content': f'Tool {tool.function.name} not found',
        'tool_name': tool.function.name
    })
```

**Sources:** [examples/gpt-oss-tools.py:74-81]()

## Client Configuration for Tools

### Model Selection

Different models have varying tool calling capabilities:
- `llama3.1`: Standard function calling support
- `gpt-oss`: Advanced thinking and streaming tool support
- `qwen3`: Multi-tool and thinking mode support

### Tool-Specific Options

Some options enhance tool calling:
- `think=True`: Enables thinking mode for supported models
- `stream=True`: Allows real-time tool call processing

**Sources:** [examples/multi-tool.py:49-51](), [examples/gpt-oss-tools-stream.py:63]()

---

# Page: Multimodal Capabilities

# Multimodal Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/thinking-levels.py](examples/thinking-levels.py)
- [ollama/_types.py](ollama/_types.py)
- [tests/test_type_serialization.py](tests/test_type_serialization.py)

</details>



This page documents the multimodal capabilities of the ollama-python library, specifically how to work with images in both chat and generation operations. Multimodal models can process both text and images as input, enabling use cases like image description, visual question answering, and image-based reasoning.

For basic chat and generate operations without images, see [Basic Operations](#4.1). For structured outputs that include image analysis, see [Structured Outputs](#4.4).

**Sources:** [examples/README.md:76-79]()

## Overview

The ollama-python library provides multimodal support through the `Image` type, which automatically handles image encoding and serialization. Images can be included in both `chat()` and `generate()` operations when using multimodal-capable models.

### Supported Operations

| Operation | Supports Images | Location in Code |
|-----------|----------------|------------------|
| `chat()` | Yes (via `Message.images`) | Message images field |
| `generate()` | Yes (via `GenerateRequest.images`) | GenerateRequest images field |
| `embed()` | No | N/A |
| Tools/Functions | No | N/A |

**Sources:** [ollama/_types.py:297-307](), [ollama/_types.py:207-208]()

## Multimodal Data Flow

```mermaid
graph TB
    subgraph "User Input Formats"
        PATH["File Path (str/Path)"]
        BYTES["Raw Bytes"]
        B64["Base64 String"]
    end
    
    subgraph "Image Type (ollama/_types.py:161-187)"
        IMAGE["Image(value)"]
        SERIALIZER["model_serializer"]
    end
    
    subgraph "Request Types"
        MSG["Message.images<br/>(Sequence[Image])"]
        GEN_REQ["GenerateRequest.images<br/>(Sequence[Image])"]
    end
    
    subgraph "Validation & Encoding"
        VALIDATE["Path Validation"]
        READ["File Reading"]
        ENCODE["Base64 Encoding"]
        CHECK["Format Checking"]
    end
    
    subgraph "API Transmission"
        JSON["JSON Request Body"]
        API["Ollama HTTP API"]
    end
    
    PATH --> IMAGE
    BYTES --> IMAGE
    B64 --> IMAGE
    
    IMAGE --> SERIALIZER
    SERIALIZER --> VALIDATE
    VALIDATE --> READ
    READ --> ENCODE
    VALIDATE --> CHECK
    CHECK --> ENCODE
    
    IMAGE --> MSG
    IMAGE --> GEN_REQ
    
    MSG --> JSON
    GEN_REQ --> JSON
    
    ENCODE --> JSON
    JSON --> API
```

**Sources:** [ollama/_types.py:161-187](), [ollama/_types.py:283-335](), [ollama/_types.py:189-218]()

## The Image Type

The `Image` class handles all image input formats and automatic serialization to base64 encoding for API transmission. It is defined in [ollama/_types.py:161-187]().

### Type Definition

```python
class Image(BaseModel):
  value: Union[str, bytes, Path]
  
  @model_serializer
  def serialize_model(self):
    # Handles conversion to base64
```

The `value` field accepts three input types:
- **`str`**: File path or base64-encoded string
- **`bytes`**: Raw image data
- **`Path`**: Path-like object pointing to image file

**Sources:** [ollama/_types.py:161-187]()

### Serialization Behavior

The `model_serializer` method [ollama/_types.py:164-186]() implements the following logic:

```mermaid
graph TD
    START["Image.value"]
    
    CHECKTYPE{"Type?"}
    
    PATH_BYTES["Path or bytes"]
    READ["Read file bytes"]
    ENCODE1["Base64 encode"]
    RETURN1["Return encoded string"]
    
    STRING["String"]
    CHECKEXIST{"File exists?"}
    READFILE["Read file"]
    ENCODE2["Base64 encode"]
    RETURN2["Return encoded string"]
    
    CHECKEXT{"Has image extension?"}
    ERROR1["ValueError: File does not exist"]
    
    CHECKB64{"Valid base64?"}
    RETURN3["Return as-is"]
    ERROR2["ValueError: Invalid image data"]
    
    START --> CHECKTYPE
    
    CHECKTYPE -->|"Path or bytes"| PATH_BYTES
    PATH_BYTES --> READ
    READ --> ENCODE1
    ENCODE1 --> RETURN1
    
    CHECKTYPE -->|"str"| STRING
    STRING --> CHECKEXIST
    CHECKEXIST -->|"Yes"| READFILE
    READFILE --> ENCODE2
    ENCODE2 --> RETURN2
    
    CHECKEXIST -->|"No"| CHECKEXT
    CHECKEXT -->|"png/jpg/jpeg/webp"| ERROR1
    CHECKEXT -->|"No extension"| CHECKB64
    
    CHECKB64 -->|"Valid"| RETURN3
    CHECKB64 -->|"Invalid"| ERROR2
```

**Sources:** [ollama/_types.py:164-186]()

## Using Images in Chat Operations

Images are added to chat messages through the `Message.images` field [ollama/_types.py:297-307](). This field accepts a sequence of `Image` objects.

### Message Type Structure

```python
class Message(SubscriptableBaseModel):
  role: str
  content: Optional[str] = None
  images: Optional[Sequence[Image]] = None
  # ... other fields
```

### Example: Single Image Chat

```python
from ollama import chat

response = chat(
  model='llava',
  messages=[{
    'role': 'user',
    'content': 'What is in this image?',
    'images': ['path/to/image.jpg']
  }]
)
```

### Example: Multiple Images

```python
from ollama import chat
from ollama._types import Image

response = chat(
  model='llava',
  messages=[{
    'role': 'user',
    'content': 'Compare these two images',
    'images': [
      Image(value='image1.jpg'),
      Image(value='image2.jpg')
    ]
  }]
)
```

**Sources:** [ollama/_types.py:283-335](), [examples/README.md:76-79]()

## Using Images in Generate Operations

The `generate()` function supports images through the `GenerateRequest.images` field [ollama/_types.py:207-208]().

### GenerateRequest Structure

```python
class GenerateRequest(BaseGenerateRequest):
  prompt: Optional[str] = None
  images: Optional[Sequence[Image]] = None
  # ... other fields
```

### Example: Image Description

```python
from ollama import generate

response = generate(
  model='llava',
  prompt='Describe this image in detail',
  images=['photo.png']
)
```

**Sources:** [ollama/_types.py:189-218](), [examples/README.md:76-79]()

## Image Input Formats

### 1. File Path (String)

The most common format. The library reads the file and encodes it automatically.

```python
# Relative path
images=['image.jpg']

# Absolute path
images=['/home/user/pictures/photo.png']

# Works with different formats
images=['diagram.webp']
```

**Validation:** If the path has an image extension (`.png`, `.jpg`, `.jpeg`, `.webp`) but doesn't exist, a `ValueError` is raised [ollama/_types.py:178-179]().

**Sources:** [ollama/_types.py:170-179](), [tests/test_type_serialization.py:42-55]()

### 2. Path Object

Python `Path` objects from `pathlib` are supported.

```python
from pathlib import Path

images=[Path('image.jpg')]
```

The file is read and base64-encoded [ollama/_types.py:166-167]().

**Sources:** [ollama/_types.py:166-167](), [tests/test_type_serialization.py:34-39]()

### 3. Raw Bytes

Pass image data directly as bytes.

```python
with open('image.jpg', 'rb') as f:
  image_data = f.read()

images=[image_data]
```

The bytes are base64-encoded [ollama/_types.py:166-167]().

**Sources:** [ollama/_types.py:166-167](), [tests/test_type_serialization.py:10-14]()

### 4. Base64 String

Pre-encoded base64 strings are passed through unchanged if valid [ollama/_types.py:182-184]().

```python
from base64 import b64encode

with open('image.jpg', 'rb') as f:
  encoded = b64encode(f.read()).decode()

images=[encoded]
```

**Sources:** [ollama/_types.py:181-186](), [tests/test_type_serialization.py:17-26]()

## Image Format Support Matrix

| Input Format | Serialization Behavior | Example |
|--------------|----------------------|---------|
| Existing file path (str) | Read file → Base64 encode | `'image.jpg'` |
| Path object | Read file → Base64 encode | `Path('image.jpg')` |
| Raw bytes | Base64 encode | `b'\x89PNG...'` |
| Valid base64 string | Pass through unchanged | `'iVBORw0KGgo...'` |
| Non-existent image path | Raise ValueError | `'missing.png'` → Error |
| Invalid string | Raise ValueError | `'not valid'` → Error |

**Sources:** [ollama/_types.py:164-186](), [tests/test_type_serialization.py:1-95]()

## Error Handling and Validation

### File Not Found

When a string path has an image extension but the file doesn't exist:

```python
try:
  image = Image(value='nonexistent.png')
  image.model_dump()
except ValueError as e:
  # "File nonexistent.png does not exist"
  pass
```

**Sources:** [ollama/_types.py:178-179](), [tests/test_type_serialization.py:49-51]()

### Invalid Image Data

When a string is neither a valid path nor valid base64:

```python
try:
  image = Image(value='not an image')
  image.model_dump()
except ValueError as e:
  # "Invalid image data, expected base64 string or path to image file"
  pass
```

**Sources:** [ollama/_types.py:185-186](), [tests/test_type_serialization.py:53-55]()

### Long Base64 Strings

Very long base64 strings are handled correctly without path validation errors [ollama/_types.py:170-175]():

```python
# Works correctly even if length exceeds path limits
long_b64 = 'iVBORw0KGgo...' * 1000
image = Image(value=long_b64)
```

**Sources:** [ollama/_types.py:170-175](), [tests/test_type_serialization.py:23-26]()

## Integration with Other Features

### With Structured Outputs

Images can be used with structured output schemas for image analysis:

```python
from ollama import chat
from pydantic import BaseModel

class ImageAnalysis(BaseModel):
  objects: list[str]
  colors: list[str]
  description: str

response = chat(
  model='llava',
  messages=[{
    'role': 'user',
    'content': 'Analyze this image',
    'images': ['photo.jpg']
  }],
  format=ImageAnalysis.model_json_schema()
)
```

For more details, see [Structured Outputs](#4.4).

**Sources:** [examples/README.md:82-85]()

### With Streaming

Images work with streaming responses. The image is sent once, and text tokens are streamed:

```python
from ollama import chat

for chunk in chat(
  model='llava',
  messages=[{
    'role': 'user',
    'content': 'Describe this image',
    'images': ['photo.jpg']
  }],
  stream=True
):
  print(chunk.message.content, end='', flush=True)
```

For more on streaming, see [Streaming Responses](#4.6).

**Sources:** [ollama/_types.py:145-148]()

### Model Compatibility

Not all models support multimodal input. Check model capabilities using `show()`:

```python
from ollama import show

model_info = show('llava')
if 'vision' in model_info.capabilities:
  # Model supports images
  pass
```

Common multimodal models include: `llava`, `llava-phi3`, `bakllava`.

**Sources:** [ollama/_types.py:543-558]()

## Best Practices

### 1. Image Format Selection

Choose the input format based on your use case:
- **File paths**: Most convenient for local files
- **Bytes**: When image is already in memory or from network
- **Base64**: When receiving pre-encoded data from APIs
- **Path objects**: When working with pathlib for file manipulation

### 2. Error Handling

Always handle potential errors when working with file paths:

```python
from pathlib import Path
from ollama import chat
from ollama._types import Image

def chat_with_image(image_path: str):
  if not Path(image_path).exists():
    raise FileNotFoundError(f"Image not found: {image_path}")
  
  return chat(
    model='llava',
    messages=[{
      'role': 'user',
      'content': 'What is in this image?',
      'images': [image_path]
    }]
  )
```

### 3. Memory Considerations

Base64 encoding increases data size by approximately 33%. For large images or batch processing:
- Consider resizing images before encoding
- Stream responses to handle long descriptions
- Process images individually rather than batching many images

### 4. Type Safety

Use explicit `Image` objects for type checking:

```python
from ollama._types import Image

# Type-safe
image = Image(value='photo.jpg')

# Works but less type-safe
image_str = 'photo.jpg'
```

**Sources:** [ollama/_types.py:161-187]()

## Example Scripts

The repository includes complete examples demonstrating multimodal capabilities:

| Script | Description | Location |
|--------|-------------|----------|
| `multimodal-chat.py` | Basic image chat | examples/ |
| `multimodal-generate.py` | Generate with images | examples/ |
| `structured-outputs-image.py` | Structured analysis of images | examples/ |

Run examples with:
```bash
python3 examples/multimodal-chat.py
# or
uv run examples/multimodal-chat.py
```

**Sources:** [examples/README.md:76-85]()

---

# Page: Structured Outputs

# Structured Outputs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/structured-outputs-image.py](examples/structured-outputs-image.py)
- [examples/thinking-levels.py](examples/thinking-levels.py)
- [ollama/_types.py](ollama/_types.py)

</details>



## Purpose and Scope

This document explains how to enforce JSON schemas and Pydantic models to ensure Large Language Models (LLMs) return structured, predictable responses. Structured outputs are essential when integrating LLM responses into applications that expect specific data formats.

For basic text generation without schema enforcement, see [Basic Operations](#4.1). For using tools and function calling (where the model decides when to call functions), see [Function Calling with Tools](#4.2).

## Overview

Structured outputs constrain the LLM to generate responses conforming to a predefined schema. The ollama-python library supports two approaches:

| Approach | Use Case | Validation |
|----------|----------|------------|
| Generic `'json'` format | Simple JSON output without strict schema | Manual parsing required |
| JSON Schema / Pydantic | Strongly-typed responses with automatic validation | Built-in via Pydantic |

The `format` parameter in [ollama/_types.py:154]() accepts either:
- `'json'` - Forces JSON output but does not enforce a specific structure
- `JsonSchemaValue` - A JSON schema object that defines the exact structure expected

**Sources:** [ollama/_types.py:150-159](), [examples/README.md:81-86]()

## Architecture and Data Flow

```mermaid
graph TB
    subgraph "User Space"
        USER["User Code"]
        PYDANTIC["Pydantic Model Definition<br/>(e.g., ImageDescription)"]
    end
    
    subgraph "Schema Generation"
        SCHEMA_METHOD["model_json_schema()"]
        JSON_SCHEMA["JSON Schema Object<br/>(JsonSchemaValue)"]
    end
    
    subgraph "Request Construction"
        CHAT_REQ["ChatRequest"]
        GEN_REQ["GenerateRequest"]
        FORMAT_FIELD["format: Union[Literal['json'], JsonSchemaValue]"]
    end
    
    subgraph "API Communication"
        CLIENT["Client / AsyncClient"]
        HTTP["HTTP Request to Ollama API"]
        RESPONSE["Raw JSON Response"]
    end
    
    subgraph "Response Processing"
        CHAT_RESP["ChatResponse"]
        MESSAGE["Message.content (JSON string)"]
        VALIDATE["model_validate_json()"]
        TYPED_OBJ["Validated Pydantic Object"]
    end
    
    USER --> PYDANTIC
    PYDANTIC --> SCHEMA_METHOD
    SCHEMA_METHOD --> JSON_SCHEMA
    JSON_SCHEMA --> FORMAT_FIELD
    
    USER --> CHAT_REQ
    USER --> GEN_REQ
    FORMAT_FIELD --> CHAT_REQ
    FORMAT_FIELD --> GEN_REQ
    
    CHAT_REQ --> CLIENT
    GEN_REQ --> CLIENT
    CLIENT --> HTTP
    HTTP --> RESPONSE
    RESPONSE --> CHAT_RESP
    CHAT_RESP --> MESSAGE
    MESSAGE --> VALIDATE
    VALIDATE --> TYPED_OBJ
    TYPED_OBJ --> USER
    
    style FORMAT_FIELD fill:#e1f5ff
    style PYDANTIC fill:#c5e1a5
    style TYPED_OBJ fill:#c5e1a5
```

**Diagram: End-to-End Structured Output Flow**

This diagram shows how Pydantic models are converted to JSON schemas, passed to the API via the `format` parameter, and the response is validated back into typed objects.

**Sources:** [ollama/_types.py:154](), [examples/structured-outputs-image.py:37](), [examples/structured-outputs-image.py:50]()

## Type System Integration

The `format` field is defined in `BaseGenerateRequest` and inherited by both `ChatRequest` and `GenerateRequest`:

```mermaid
graph TB
    subgraph "Type Hierarchy"
        BASE_GEN_REQ["BaseGenerateRequest<br/>_types.py:150"]
        FORMAT["format: Optional[Union[<br/>Literal['', 'json'],<br/>JsonSchemaValue]]<br/>_types.py:154"]
        
        GEN_REQ["GenerateRequest<br/>_types.py:189"]
        CHAT_REQ["ChatRequest<br/>_types.py:366"]
    end
    
    subgraph "Request Fields"
        MODEL["model: str"]
        MESSAGES["messages: Sequence[Message]"]
        PROMPT["prompt: str"]
        OPTIONS["options: Options"]
    end
    
    BASE_GEN_REQ --> FORMAT
    BASE_GEN_REQ --> GEN_REQ
    BASE_GEN_REQ --> CHAT_REQ
    
    GEN_REQ --> PROMPT
    CHAT_REQ --> MESSAGES
    GEN_REQ --> OPTIONS
    CHAT_REQ --> OPTIONS
    GEN_REQ --> MODEL
    CHAT_REQ --> MODEL
    
    style FORMAT fill:#ffe1e1
```

**Diagram: Format Field in Type Hierarchy**

The `format` parameter is available on all generation requests (both chat and generate endpoints).

**Sources:** [ollama/_types.py:150-159](), [ollama/_types.py:189](), [ollama/_types.py:366]()

## Using Pydantic Models (Recommended)

Pydantic models provide type safety, automatic validation, and clear schema definitions. The workflow consists of three steps:

### Step 1: Define the Schema

Create a Pydantic model that represents your desired response structure:

```python
from pydantic import BaseModel
from typing import Literal

class Object(BaseModel):
    name: str
    confidence: float
    attributes: str

class ImageDescription(BaseModel):
    summary: str
    objects: list[Object]
    scene: str
    colors: list[str]
    time_of_day: Literal['Morning', 'Afternoon', 'Evening', 'Night']
    setting: Literal['Indoor', 'Outdoor', 'Unknown']
    text_content: str | None = None
```

**Example from:** [examples/structured-outputs-image.py:9-24]()

### Step 2: Pass Schema to API

Extract the JSON schema using `model_json_schema()` and pass it to the `format` parameter:

```python
from ollama import chat

response = chat(
    model='gemma3',
    format=ImageDescription.model_json_schema(),  # Convert to JSON schema
    messages=[
        {
            'role': 'user',
            'content': 'Analyze this image...',
            'images': [path],
        },
    ],
    options={'temperature': 0},  # Recommended for deterministic output
)
```

**Example from:** [examples/structured-outputs-image.py:35-46]()

### Step 3: Validate Response

Parse and validate the JSON response into a typed object:

```python
image_analysis = ImageDescription.model_validate_json(response.message.content)
print(image_analysis.summary)
print(image_analysis.objects[0].name)
```

**Example from:** [examples/structured-outputs-image.py:50-51]()

**Sources:** [examples/structured-outputs-image.py:1-52]()

## Validation Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Model as "Pydantic Model"
    participant Client as "Client"
    participant API as "Ollama API"
    
    User->>Model: ImageDescription.model_json_schema()
    Model-->>User: JSON Schema Object
    
    User->>Client: chat(format=schema, ...)
    Client->>API: POST /api/chat<br/>{format: schema, ...}
    
    Note over API: LLM generates response<br/>constrained by schema
    
    API-->>Client: {"message": {"content": "{...}"}}
    Client-->>User: ChatResponse
    
    User->>Model: model_validate_json(response.message.content)
    
    alt Valid JSON Schema
        Model-->>User: Validated Pydantic Object
    else Invalid Schema
        Model-->>User: ValidationError
    end
```

**Diagram: Request-Response Validation Sequence**

The Pydantic model serves dual purposes: generating the schema for the request and validating the response.

**Sources:** [ollama/_types.py:366-390](), [examples/structured-outputs-image.py:35-51]()

## Response Structure

When using structured outputs, the response follows the standard format:

| Field | Type | Description |
|-------|------|-------------|
| `ChatResponse.message` | `Message` | Response message object |
| `Message.content` | `str` | JSON string conforming to schema |
| `Message.role` | `str` | Always `'assistant'` |

The `content` field contains a JSON string that must be parsed using `model_validate_json()`:

```mermaid
graph LR
    CHAT_RESP["ChatResponse<br/>_types.py:392"]
    MESSAGE["Message<br/>_types.py:283"]
    CONTENT["content: str<br/>(JSON string)"]
    VALIDATE["model_validate_json()"]
    TYPED["Typed Object"]
    
    CHAT_RESP --> MESSAGE
    MESSAGE --> CONTENT
    CONTENT --> VALIDATE
    VALIDATE --> TYPED
    
    style CONTENT fill:#ffe1e1
```

**Diagram: Response Content Extraction**

**Sources:** [ollama/_types.py:392-402](), [ollama/_types.py:283-335]()

## Schema Definition Best Practices

### Use Type Hints Extensively

| Pattern | Purpose |
|---------|---------|
| `Literal['Option1', 'Option2']` | Enumerated values |
| `list[Type]` | Arrays of specific types |
| `str \| None` | Optional fields |
| Nested `BaseModel` classes | Complex nested structures |

**Example:** [examples/structured-outputs-image.py:10-24]()

### Set Deterministic Parameters

```python
options = {
    'temperature': 0,  # More deterministic output
    'seed': 42,        # Reproducible results
}
```

Lower temperatures reduce randomness, making the model more likely to follow the schema strictly.

**Sources:** [examples/structured-outputs-image.py:45]()

### Handle Validation Errors

```python
from pydantic import ValidationError

try:
    result = ImageDescription.model_validate_json(response.message.content)
except ValidationError as e:
    print(f"Schema validation failed: {e}")
    # Handle malformed response
```

**Sources:** Implied from Pydantic usage patterns

## Synchronous vs. Asynchronous Usage

Both synchronous and asynchronous clients support structured outputs identically:

| Client Type | Function | Example File |
|-------------|----------|--------------|
| Synchronous | `chat()` | [examples/structured-outputs.py]() |
| Asynchronous | `AsyncClient.chat()` | [examples/async-structured-outputs.py]() |

The schema generation and validation steps remain the same regardless of client type.

**Sources:** [examples/README.md:83-85]()

## Common Patterns

### Multimodal with Structured Output

Combine image inputs with schema enforcement:

```python
response = chat(
    model='gemma3',
    format=ImageDescription.model_json_schema(),
    messages=[{
        'role': 'user',
        'content': 'Analyze this image',
        'images': [path],
    }],
)
```

**Example from:** [examples/structured-outputs-image.py:35-44]()

### Generic JSON Output

For simple JSON without strict schema:

```python
response = chat(
    model='llama3.2',
    format='json',  # Generic JSON, no schema validation
    messages=[{'role': 'user', 'content': 'List 3 colors in JSON'}],
)
```

**Sources:** [ollama/_types.py:154]()

## Comparison: Tools vs. Structured Outputs

| Feature | Tools (Function Calling) | Structured Outputs |
|---------|-------------------------|-------------------|
| Purpose | Model decides when to call functions | Force specific response format |
| Control | Model-driven | User-driven |
| Output | Function calls or text | Always structured JSON |
| Use Case | Dynamic tool selection | Data extraction, forms |
| Field | `tools` parameter | `format` parameter |

For tool/function calling, see [Function Calling with Tools](#4.2).

**Sources:** [ollama/_types.py:154](), [ollama/_types.py:379]()

## Type Definitions Reference

| Type | Location | Purpose |
|------|----------|---------|
| `JsonSchemaValue` | [ollama/_types.py:15]() | Type alias for JSON schema objects |
| `BaseGenerateRequest.format` | [ollama/_types.py:154]() | Format field definition |
| `ChatRequest` | [ollama/_types.py:366]() | Chat request with format support |
| `GenerateRequest` | [ollama/_types.py:189]() | Generate request with format support |
| `ChatResponse` | [ollama/_types.py:392]() | Response containing structured content |
| `Message.content` | [ollama/_types.py:291]() | JSON string to validate |

**Sources:** [ollama/_types.py:1-631]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/README.md](examples/README.md)
- [examples/chat.py](examples/chat.py)
- [examples/create.py](examples/create.py)
- [examples/ps.py](examples/ps.py)
- [examples/show.py](examples/show.py)
- [examples/thinking-levels.py](examples/thinking-levels.py)

</details>



This document provides practical examples of managing models using the ollama-python library. Model management encompasses operations for downloading, uploading, creating, deleting, and inspecting models, as well as monitoring running model processes.

For basic chat and generation operations, see [Basic Operations](#4.1). For configuration of model parameters and options, see [Configuration and Options](#5.2).

## Overview

The ollama-python library provides comprehensive model management capabilities through both synchronous and asynchronous interfaces. These operations allow you to control the entire lifecycle of language models in your Ollama instance.

### Core Model Management Operations

The following diagram illustrates the available model management operations and their relationships:

**Model Management Operation Flow**
```mermaid
graph TD
    subgraph "Model Acquisition"
        pull["pull()"]
        push["push()"]
        create["create()"]
    end
    
    subgraph "Model Information"
        list["list()"]
        show["show()"]
        ps["ps()"]
    end
    
    subgraph "Model Lifecycle"
        delete["delete()"]
        copy["copy()"]
    end
    
    subgraph "Response Types"
        PullResponse["PullResponse"]
        PushResponse["PushResponse"] 
        CreateResponse["CreateResponse"]
        ListResponse["ListResponse"]
        ShowResponse["ShowResponse"]
        ProcessResponse["ProcessResponse"]
        DeleteResponse["DeleteResponse"]
        CopyResponse["CopyResponse"]
    end
    
    pull --> PullResponse
    push --> PushResponse
    create --> CreateResponse
    list --> ListResponse
    show --> ShowResponse
    ps --> ProcessResponse
    delete --> DeleteResponse
    copy --> CopyResponse
    
    pull -.->|"Downloads model"| OllamaRegistry["Ollama Registry"]
    push -.->|"Uploads model"| OllamaRegistry
    create -.->|"Creates from Modelfile"| LocalStorage["Local Storage"]
    show -.->|"Reads metadata"| LocalStorage
    list -.->|"Lists available"| LocalStorage
    ps -.->|"Shows running"| ProcessMemory["Process Memory"]
    delete -.->|"Removes model"| LocalStorage
```

Sources: [examples/ps.py:1-28](), [examples/show.py:1-13]()

## Model Information Operations

### Listing Available Models

Use the `list()` function to retrieve all available models in your Ollama instance:

```python
from ollama import list

response = list()
for model in response.models:
    print(f"Model: {model.name}")
    print(f"Size: {model.size}")
    print(f"Modified: {model.modified_at}")
```

### Showing Model Details

The `show()` function provides comprehensive information about a specific model, including its configuration, parameters, and capabilities:

```python
from ollama import ShowResponse, show

response: ShowResponse = show('gemma3')
print('Model Information:')
print(f'Modified at:   {response.modified_at}')
print(f'Template:      {response.template}')
print(f'Modelfile:     {response.modelfile}')
print(f'License:       {response.license}')
print(f'Details:       {response.details}')
print(f'Model Info:    {response.modelinfo}')
print(f'Parameters:    {response.parameters}')
print(f'Capabilities:  {response.capabilities}')
```

Sources: [examples/show.py:1-13]()

### Monitoring Running Processes

The `ps()` function displays information about currently loaded models and their resource usage:

```python
from ollama import ProcessResponse, ps

response: ProcessResponse = ps()
for model in response.models:
    print('Model: ', model.model)
    print('  Digest: ', model.digest)
    print('  Expires at: ', model.expires_at)
    print('  Size: ', model.size)
    print('  Size vram: ', model.size_vram)
    print('  Details: ', model.details)
    print('  Context length: ', model.context_length)
    print('\n')
```

Sources: [examples/ps.py:18-28]()

## Model Acquisition Operations

### Downloading Models

Use `pull()` to download models from the Ollama registry. This operation supports streaming to monitor download progress:

```python
from ollama import pull

# Simple pull
response = pull('gemma3')

# Pull with streaming progress
response = pull('gemma3', stream=True)
progress_states = set()
for progress in response:
    if progress.get('status') in progress_states:
        continue
    progress_states.add(progress.get('status'))
    print(progress.get('status'))
```

Sources: [examples/ps.py:4-11]()

### Uploading Models

The `push()` function uploads locally created models to a registry:

```python
from ollama import push

# Upload a model
response = push('my-custom-model')

# Upload with streaming progress
for progress in push('my-custom-model', stream=True):
    print(f"Status: {progress.get('status')}")
    if 'total' in progress and 'completed' in progress:
        percentage = (progress['completed'] / progress['total']) * 100
        print(f"Progress: {percentage:.1f}%")
```

### Creating Custom Models

Use `create()` to build new models from a Modelfile:

```python
from ollama import create

modelfile = '''
FROM llama3
SYSTEM "You are a helpful assistant specialized in Python programming."
'''

response = create(model='python-assistant', modelfile=modelfile)

# Create with streaming progress
for progress in create(model='python-assistant', modelfile=modelfile, stream=True):
    print(progress.get('status'))
```

## Model Lifecycle Management

### Model Management Data Flow

The following diagram shows how data flows through the model management operations:

**Model Management Data Flow**
```mermaid
graph LR
    subgraph "External Sources"
        Registry["Ollama Registry"]
        Modelfile["Modelfile"]
        UserInput["User Input"]
    end
    
    subgraph "Client Operations"
        pullFunc["pull()"]
        createFunc["create()"]
        pushFunc["push()"]
        listFunc["list()"]
        showFunc["show()"]
        psFunc["ps()"]
        deleteFunc["delete()"]
    end
    
    subgraph "Local Ollama Instance"
        ModelStorage["Model Storage"]
        ProcessMemory["Loaded Models"]
        Metadata["Model Metadata"]
    end
    
    subgraph "Response Objects"
        Responses["PullResponse, CreateResponse, etc."]
    end
    
    Registry --> pullFunc
    Modelfile --> createFunc
    UserInput --> pullFunc
    UserInput --> createFunc
    UserInput --> showFunc
    UserInput --> deleteFunc
    
    pullFunc --> ModelStorage
    createFunc --> ModelStorage
    ModelStorage --> pushFunc
    ModelStorage --> listFunc
    ModelStorage --> showFunc
    ModelStorage --> deleteFunc
    ProcessMemory --> psFunc
    Metadata --> showFunc
    
    pullFunc --> Responses
    createFunc --> Responses
    pushFunc --> Responses
    listFunc --> Responses
    showFunc --> Responses
    psFunc --> Responses
    deleteFunc --> Responses
    
    pushFunc --> Registry
```

Sources: [examples/ps.py:1-28](), [examples/show.py:1-13]()

### Copying Models

Create copies of existing models with different names:

```python
from ollama import copy

# Copy a model
response = copy(source='gemma3', destination='gemma3-backup')
```

### Deleting Models

Remove models that are no longer needed:

```python
from ollama import delete

# Delete a model
response = delete('old-model')
print(f"Deleted: {response.status}")
```

## Asynchronous Model Management

All model management operations support asynchronous execution using `AsyncClient`:

```python
import asyncio
from ollama import AsyncClient

async def manage_models():
    async with AsyncClient() as client:
        # Async pull
        async for progress in await client.pull('gemma3', stream=True):
            print(f"Download: {progress.get('status')}")
        
        # Async show
        response = await client.show('gemma3')
        print(f"Model info: {response.details}")
        
        # Async ps
        processes = await client.ps()
        for model in processes.models:
            print(f"Running: {model.model}")

asyncio.run(manage_models())
```

## Response Type Reference

| Operation | Response Type | Key Properties |
|-----------|---------------|----------------|
| `pull()` | `PullResponse` | `status`, `digest`, `total`, `completed` |
| `push()` | `PushResponse` | `status`, `digest`, `total`, `completed` |
| `create()` | `CreateResponse` | `status` |
| `list()` | `ListResponse` | `models` (list of model info) |
| `show()` | `ShowResponse` | `modelfile`, `parameters`, `template`, `details` |
| `ps()` | `ProcessResponse` | `models` (list of running processes) |
| `delete()` | `DeleteResponse` | `status` |
| `copy()` | `CopyResponse` | `status` |

## Error Handling

Model management operations can fail due to network issues, insufficient disk space, or invalid model names. Always handle potential errors:

```python
from ollama import pull, RequestError, ResponseError

try:
    response = pull('nonexistent-model')
except RequestError as e:
    print(f"Request failed: {e}")
except ResponseError as e:
    print(f"Server error: {e}")
```

Sources: [examples/ps.py:1-28](), [examples/show.py:1-13]()

---

# Page: Streaming Responses

# Streaming Responses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/gpt-oss-tools-stream.py](examples/gpt-oss-tools-stream.py)
- [examples/gpt-oss-tools.py](examples/gpt-oss-tools.py)
- [examples/thinking-levels.py](examples/thinking-levels.py)
- [tests/test_client.py](tests/test_client.py)

</details>



Streaming responses enable incremental reception of model output as it is generated, rather than waiting for complete responses. The ollama-python library implements streaming through the `stream=True` parameter across multiple operations.

For non-streaming operations, see page 4.1. For asynchronous streaming patterns, see page 5.1.

## Overview

Streaming is implemented in [ollama/_client.py]() for both `Client` and `AsyncClient` classes. When `stream=True` is set, methods return iterators (`Iterator[ResponseType]` for sync, `AsyncIterator[ResponseType]` for async) that yield response chunks.

### Supported Operations

| Method | Return Type (stream=True) | Response Chunk Type |
|--------|---------------------------|---------------------|
| `Client.chat()` | `Iterator[ChatResponse]` | `ChatResponse` |
| `Client.generate()` | `Iterator[GenerateResponse]` | `GenerateResponse` |
| `Client.pull()` | `Iterator[ProgressResponse]` | `ProgressResponse` |
| `Client.push()` | `Iterator[ProgressResponse]` | `ProgressResponse` |
| `Client.create()` | `Iterator[ProgressResponse]` | `ProgressResponse` |
| `AsyncClient.chat()` | `AsyncIterator[ChatResponse]` | `ChatResponse` |
| `AsyncClient.generate()` | `AsyncIterator[GenerateResponse]` | `GenerateResponse` |

All response types are defined in [ollama/_types.py]().

Sources: [tests/test_client.py:102-139](), [tests/test_client.py:409-442](), [tests/test_client.py:587-614](), [tests/test_client.py:800-837]()

## Streaming Implementation Flow

**Diagram: Request to Response Chunk Iteration**

```mermaid
graph TD
    UserCall["Client.chat(stream=True)"]
    RequestPrep["_client.py: ChatRequest serialization"]
    HTTPStream["httpx.Client.stream() POST /api/chat"]
    LineIterator["Iterate over newline-delimited JSON"]
    
    subgraph ChunkParsing["Response Chunk Processing"]
        ParseJSON["json.loads(line)"]
        ValidatePydantic["ChatResponse.model_validate()"]
        YieldChunk["yield ChatResponse"]
    end
    
    UserIteration["for chunk in response_stream:"]
    AccessFields["chunk.message.content<br/>chunk.message.tool_calls<br/>chunk.message.thinking"]
    
    UserCall --> RequestPrep
    RequestPrep --> HTTPStream
    HTTPStream --> LineIterator
    LineIterator --> ParseJSON
    ParseJSON --> ValidatePydantic
    ValidatePydantic --> YieldChunk
    YieldChunk --> UserIteration
    UserIteration --> AccessFields
    AccessFields --> LineIterator
```

Sources: [tests/test_client.py:102-139](), [ollama/_client.py](), [ollama/_types.py]()

## Chat Streaming

### Basic Pattern

The `Client.chat()` method with `stream=True` returns `Iterator[ChatResponse]`. Each iteration yields a `ChatResponse` object with partial data.

Implementation reference: [examples/chat-stream.py:1-12]()

**Diagram: Client.chat() Streaming Iteration**

```mermaid
graph LR
    ChatMethod["Client.chat(model, messages, stream=True)"]
    Iterator["Iterator[ChatResponse]"]
    
    subgraph IterationLoop["for chunk in iterator"]
        CheckContent["chunk.message.content"]
        CheckRole["chunk.message.role"]
        CheckToolCalls["chunk.message.tool_calls"]
    end
    
    PrintContent["print(content, end='', flush=True)"]
    
    ChatMethod --> Iterator
    Iterator --> CheckContent
    CheckContent --> PrintContent
    Iterator --> CheckRole
    Iterator --> CheckToolCalls
```

### Async Chat Streaming

`AsyncClient.chat()` returns `AsyncIterator[ChatResponse]`, requiring `async for` iteration.

Test implementation: [tests/test_client.py:800-837]()

Key difference: Use `async for part in response` instead of `for part in response`.

Sources: [tests/test_client.py:102-139](), [tests/test_client.py:800-837](), [examples/chat-stream.py:1-12]()

## Generate Streaming

`Client.generate()` with `stream=True` returns `Iterator[GenerateResponse]`. Each chunk contains partial `response` field data.

**Diagram: Client.generate() Streaming Structure**

```mermaid
graph TD
    GenerateCall["Client.generate(model, prompt, stream=True)"]
    Iterator["Iterator[GenerateResponse]"]
    
    subgraph ChunkStructure["GenerateResponse chunk fields"]
        ModelField["chunk.model: str"]
        ResponseField["chunk.response: str (partial)"]
        DoneField["chunk.done: bool"]
        ContextField["chunk.context: Optional[List[int]]"]
    end
    
    Accumulate["Accumulate chunk.response"]
    Display["print(chunk.response, flush=True)"]
    
    GenerateCall --> Iterator
    Iterator --> ModelField
    Iterator --> ResponseField
    Iterator --> DoneField
    Iterator --> ContextField
    ResponseField --> Accumulate
    ResponseField --> Display
```

Test implementation: [tests/test_client.py:409-442]()

The test verifies streaming by comparing accumulated chunks against expected output sequence.

Sources: [tests/test_client.py:409-442](), [tests/test_client.py:895-928](), [examples/generate-stream.py]()

## Response Chunk Fields

### ChatResponse Structure

`ChatResponse` objects yielded during streaming contain:

| Field | Type | Streaming Behavior |
|-------|------|-------------------|
| `message.content` | `str \| None` | Partial text, accumulated across chunks |
| `message.role` | `str` | Always `"assistant"` |
| `message.tool_calls` | `List[ToolCall] \| None` | Complete tool calls when present |
| `message.thinking` | `str \| None` | Reasoning text (model-dependent) |

Defined in [ollama/_types.py]().

### GenerateResponse Structure

`GenerateResponse` chunks contain:

| Field | Type | Streaming Behavior |
|-------|------|-------------------|
| `response` | `str` | Partial text content |
| `model` | `str` | Model identifier |
| `done` | `bool` | `True` on final chunk |
| `context` | `List[int] \| None` | Context tokens (final chunk only) |

Test verification: [tests/test_client.py:409-442]()

Sources: [ollama/_types.py](), [tests/test_client.py:102-139](), [tests/test_client.py:409-442]()

## Tool Calling with Streaming

Tool calls in streaming responses require accumulation and post-stream execution. The pattern involves collecting all `tool_calls` from chunks, then executing them after the stream completes.

**Diagram: Tool Call Streaming Pattern**

```mermaid
graph TD
    InitVars["tool_calls = []<br/>thinking = ''<br/>content = ''"]
    StreamLoop["for chunk in client.chat(tools=[...], stream=True)"]
    
    subgraph ChunkProcessing["Process Each Chunk"]
        CheckToolCalls["chunk.message.tool_calls?"]
        ExtendToolCalls["tool_calls.extend(chunk.message.tool_calls)"]
        CheckThinking["chunk.message.thinking?"]
        AccumThinking["thinking += chunk.message.thinking"]
        CheckContent["chunk.message.content?"]
        AccumContent["content += chunk.message.content"]
    end
    
    StreamComplete["Stream exhausted"]
    HasToolCalls{"tool_calls list empty?"}
    ExecuteTools["Execute each tool_call.function"]
    AppendResults["messages.append(tool_results)"]
    NextIteration["Continue conversation loop"]
    Done["Conversation complete"]
    
    InitVars --> StreamLoop
    StreamLoop --> CheckToolCalls
    CheckToolCalls -->|Yes| ExtendToolCalls
    CheckToolCalls -->|No| CheckThinking
    ExtendToolCalls --> CheckThinking
    CheckThinking -->|Yes| AccumThinking
    CheckThinking -->|No| CheckContent
    AccumThinking --> CheckContent
    CheckContent -->|Yes| AccumContent
    CheckContent -->|No| StreamLoop
    AccumContent --> StreamLoop
    StreamLoop --> StreamComplete
    StreamComplete --> HasToolCalls
    HasToolCalls -->|No| Done
    HasToolCalls -->|Yes| ExecuteTools
    ExecuteTools --> AppendResults
    AppendResults --> NextIteration
```

Implementation example: [examples/gpt-oss-tools-stream.py:63-106]()

Key implementation details from [examples/gpt-oss-tools-stream.py:64-87]():
- `tool_calls` list is extended with `chunk.message.tool_calls`
- `thinking` and `content` are accumulated with `+=`
- After stream completes, iterate over `tool_calls` and execute each
- Results appended to `messages` list before next iteration

Sources: [examples/gpt-oss-tools-stream.py:63-106](), [ollama/_types.py]()

## Model Management Streaming

Model management operations (`pull`, `push`, `create`) support streaming to report progress.

### Pull Streaming

`Client.pull()` with `stream=True` returns `Iterator[ProgressResponse]`.

**Diagram: Client.pull() Streaming Progress**

```mermaid
graph LR
    PullCall["Client.pull(model, stream=True)"]
    Iterator["Iterator[ProgressResponse]"]
    
    subgraph ChunkSequence["Progress status chunks"]
        Status1["status: 'pulling manifest'"]
        Status2["status: 'verifying sha256 digest'"]
        Status3["status: 'writing manifest'"]
        Status4["status: 'removing any unused layers'"]
        Status5["status: 'success'"]
    end
    
    PullCall --> Iterator
    Iterator --> Status1
    Status1 --> Status2
    Status2 --> Status3
    Status3 --> Status4
    Status4 --> Status5
```

Test implementation: [tests/test_client.py:587-614]()

### Push Streaming

`Client.push()` follows the same pattern with different status messages.

Test verification: [tests/test_client.py:632-657]()

The test handler at [tests/test_client.py:633-639]() demonstrates the expected status sequence.

Sources: [tests/test_client.py:587-614](), [tests/test_client.py:632-657](), [tests/test_client.py:973-999](), [tests/test_client.py:1018-1042]()

## Performance Considerations

### Buffer Management

Streaming responses require careful buffer management to avoid memory issues:

| Pattern | Use Case | Memory Impact |
|---------|----------|---------------|
| Immediate display | Real-time UI updates | Low memory usage |
| Full accumulation | Complete response needed | High memory usage |
| Sliding window | Processing with context | Moderate memory usage |

### Error Handling in Streams

Stream interruption requires special error handling:

```python
try:
    for chunk in client.chat(model='llama3.2', messages=messages, stream=True):
        if chunk.message.content:
            print(chunk.message.content, end='', flush=True)
except Exception as e:
    print(f"\nStreaming interrupted: {e}")
```

### Network Optimization

Streaming responses depend on network connectivity and model response speed. Consider implementing timeout handling and reconnection logic for production applications.

Sources: [examples/gpt-oss-tools-stream.py:62-106](), [examples/chat-stream.py:1-12]()

---

# Page: Conversation History

# Conversation History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/chat-with-history.py](examples/chat-with-history.py)
- [examples/thinking-levels.py](examples/thinking-levels.py)
- [ollama/_types.py](ollama/_types.py)

</details>



This document explains how to maintain conversation context across multiple turns when using the ollama-python library. It covers the message structure, the pattern for accumulating history, and practical considerations for managing conversation state.

For information about basic chat operations without history, see [Basic Operations](#4.1). For streaming chat responses while maintaining history, see [Streaming Responses](#4.6). For advanced chat features like tool calling, see [Function Calling with Tools](#4.2).

## Purpose and Scope

Conversation history enables multi-turn interactions where the model retains context from previous exchanges. This is essential for building chatbots, interactive assistants, and any application requiring coherent dialogue across multiple requests. The ollama-python library manages conversation history through a simple message list pattern.

**Sources:** [examples/chat-with-history.py:1-36]()

## Message Structure

The foundation of conversation history is the `Message` class, which represents a single turn in a conversation. Each message has a role and content.

### Message Components

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `role` | `str` | Yes | Identity of the speaker: `'user'`, `'assistant'`, or `'tool'` |
| `content` | `str` | No | Text content of the message |
| `thinking` | `str` | No | Internal reasoning (thinking models only) |
| `images` | `Sequence[Image]` | No | Image data for multimodal models |
| `tool_calls` | `Sequence[ToolCall]` | No | Tool invocations made by the model |
| `tool_name` | `str` | No | Name of executed tool (for tool responses) |

**Sources:** [ollama/_types.py:283-335]()

### Message Type Definition

```mermaid
classDiagram
    class Message {
        +str role
        +Optional[str] content
        +Optional[str] thinking
        +Optional[Sequence[Image]] images
        +Optional[str] tool_name
        +Optional[Sequence[ToolCall]] tool_calls
    }
    
    class ToolCall {
        +Function function
    }
    
    class Function {
        +str name
        +Mapping[str, Any] arguments
    }
    
    class SubscriptableBaseModel {
        +__getitem__(key)
        +__setitem__(key, value)
        +__contains__(key)
        +get(key, default)
    }
    
    Message --|> SubscriptableBaseModel
    Message --> ToolCall
    ToolCall --> Function
```

**Sources:** [ollama/_types.py:283-335](), [ollama/_types.py:19-102]()

## Core Pattern: Accumulating Messages

The conversation history pattern involves maintaining a list of `Message` objects and passing the entire list to each subsequent chat request.

### Message Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant App as "Application"
    participant messages as "messages: List[Message]"
    participant chat as "chat()"
    participant Model as "Ollama Model"
    
    User->>App: "First question"
    App->>messages: Append user message
    App->>chat: chat(model, messages)
    chat->>Model: Send all messages
    Model-->>chat: ChatResponse
    chat-->>App: response
    App->>messages: Append assistant response
    App-->>User: Display response
    
    User->>App: "Follow-up question"
    App->>messages: Append user message
    Note over messages: Now contains 3 messages
    App->>chat: chat(model, messages)
    chat->>Model: Send all messages (full context)
    Model-->>chat: ChatResponse (with context)
    chat-->>App: response
    App->>messages: Append assistant response
    Note over messages: Now contains 4 messages
    App-->>User: Display response
```

**Sources:** [examples/chat-with-history.py:1-36]()

## Basic Implementation

The simplest way to maintain conversation history is to append messages to a list and pass the entire list to each `chat()` call.

### Minimal Example Pattern

```python
messages = []

# First turn
messages.append({'role': 'user', 'content': 'What is Python?'})
response = chat('llama2', messages=messages)
messages.append({'role': 'assistant', 'content': response.message.content})

# Second turn (with context from first turn)
messages.append({'role': 'user', 'content': 'Why is it popular?'})
response = chat('llama2', messages=messages)
messages.append({'role': 'assistant', 'content': response.message.content})
```

### Pre-populated History

You can initialize the messages list with prior conversation history to provide context:

```python
messages = [
  {'role': 'user', 'content': 'Why is the sky blue?'},
  {'role': 'assistant', 'content': "The sky is blue because of atmospheric scattering."},
]

# Continue from this context
messages.append({'role': 'user', 'content': 'What about sunsets?'})
response = chat('llama2', messages=messages)
```

**Sources:** [examples/chat-with-history.py:3-21]()

## Interactive Loop Implementation

For interactive applications, use a loop that continuously accepts user input and maintains history:

```python
from ollama import chat

messages = []

while True:
    user_input = input('Chat: ')
    if not user_input:
        break
    
    # Create temporary combined list for this request
    current_messages = [*messages, {'role': 'user', 'content': user_input}]
    response = chat('gemma3', messages=current_messages)
    
    # Append both user and assistant messages to history
    messages += [
        {'role': 'user', 'content': user_input},
        {'role': 'assistant', 'content': response.message.content},
    ]
    
    print(response.message.content)
```

**Sources:** [examples/chat-with-history.py:23-36]()

## Message Format Options

The `ChatRequest.messages` field accepts flexible input formats for convenience.

### Supported Message Formats

| Format | Example | Notes |
|--------|---------|-------|
| Dictionary | `{'role': 'user', 'content': 'Hello'}` | Most common format |
| Message instance | `Message(role='user', content='Hello')` | Type-safe format |
| Mixed list | `[dict1, Message(...), dict2]` | Can mix formats |

### Type Definition

```mermaid
graph TB
    ChatRequest["ChatRequest"]
    messages_field["messages: Optional[Sequence[Union[Mapping[str, Any], Message]]]"]
    dict["Dictionary<br/>{'role': 'user', 'content': '...'}"]
    msg["Message Instance<br/>Message(role='user', content='...')"]
    
    ChatRequest --> messages_field
    messages_field --> dict
    messages_field --> msg
```

**Sources:** [ollama/_types.py:366-390]()

## Context Management Considerations

### Context Window Limits

Models have finite context windows. When the conversation history exceeds this limit, you must manage the message list.

#### Common Strategies

| Strategy | Implementation | Trade-offs |
|----------|----------------|------------|
| **Truncate oldest** | Remove messages from list start | Loses early context |
| **Sliding window** | Keep only recent N messages | Simple, predictable memory |
| **Summarize** | Use model to summarize old messages | Retains key info but adds complexity |
| **Prune unimportant** | Remove low-value messages | Requires heuristics |

### Token Counting

The `GenerateResponse` and `ChatResponse` include token count information for monitoring context usage:

| Field | Description |
|-------|-------------|
| `prompt_eval_count` | Tokens in the prompt (all messages) |
| `eval_count` | Tokens generated in response |
| `total_duration` | Total processing time in nanoseconds |

```python
response = chat('llama2', messages=messages)
print(f"Prompt tokens: {response.prompt_eval_count}")
print(f"Response tokens: {response.eval_count}")
```

**Sources:** [ollama/_types.py:239-249]()

## History with Tool Calls

When using tools/function calling, tool responses must also be added to the message history as `'tool'` role messages.

### Tool Call Message Flow

```mermaid
sequenceDiagram
    participant messages as "messages list"
    participant chat as "chat()"
    participant Model
    participant Tool as "Python Function"
    
    Note over messages: Contains prior history
    messages->>chat: user message + history
    chat->>Model: Request with tools
    Model-->>chat: Response with tool_calls
    Note over messages: Append assistant message<br/>with tool_calls
    
    loop For each tool call
        chat->>Tool: Execute function
        Tool-->>chat: Result
        Note over messages: Append tool message<br/>with result
    end
    
    messages->>chat: All messages including tool results
    chat->>Model: Request with tool results
    Model-->>chat: Final response
    Note over messages: Append final assistant message
```

### Example with Tools

```python
from ollama import chat

messages = [{'role': 'user', 'content': 'What is the weather in Paris?'}]
tools = [weather_function_tool]

# First call: model requests tool
response = chat('llama3.1', messages=messages, tools=tools)
messages.append(response.message)

# Execute tool and add result
if response.message.tool_calls:
    for tool_call in response.message.tool_calls:
        result = execute_function(tool_call.function)
        messages.append({
            'role': 'tool',
            'content': str(result),
            'tool_name': tool_call.function.name,
        })

# Second call: model uses tool results
final_response = chat('llama3.1', messages=messages, tools=tools)
messages.append(final_response.message)
```

**Sources:** [ollama/_types.py:309-334](), [ollama/_types.py:366-390]()

## System Messages and Initial Context

System messages provide persistent instructions that affect all subsequent turns.

### System Message Placement

```python
messages = [
    {
        'role': 'system',
        'content': 'You are a helpful assistant specializing in Python programming.',
    },
    {'role': 'user', 'content': 'How do I read a file?'},
]

response = chat('llama2', messages=messages)
messages.append({'role': 'assistant', 'content': response.message.content})

# System message persists for all subsequent turns
messages.append({'role': 'user', 'content': 'What about writing to a file?'})
```

### Message Order Requirements

The messages list must follow this ordering:

1. Optional system message(s) at the start
2. Alternating user and assistant messages
3. Tool messages immediately after assistant messages with tool_calls

**Sources:** [ollama/_types.py:283-335](), [ollama/_types.py:366-390]()

## Persistence and Serialization

For applications requiring persistent conversation history across sessions, serialize the messages list.

### Serialization Approach

```python
import json

# Save history
with open('conversation.json', 'w') as f:
    json.dump(messages, f)

# Restore history
with open('conversation.json', 'r') as f:
    messages = json.load(f)
```

### Message Model Serialization

The `Message` class inherits from `SubscriptableBaseModel`, which provides dictionary-like access:

```python
message = Message(role='user', content='Hello')

# Access as dictionary
role = message['role']
content = message.get('content', '')

# Check field presence
has_content = 'content' in message
```

**Sources:** [ollama/_types.py:19-102](), [ollama/_types.py:283-335]()

## Performance Considerations

### Memory Usage

Each message in the history consumes memory. For long conversations:

- Monitor total message count
- Implement truncation when exceeding thresholds
- Consider storing large history externally

### API Request Size

Larger message lists result in:
- Longer request serialization time
- Increased network transfer time
- Higher prompt evaluation time on the model

### Optimization Table

| Scenario | Recommendation |
|----------|----------------|
| Short conversations (<10 turns) | Keep full history |
| Medium conversations (10-50 turns) | Implement sliding window |
| Long conversations (>50 turns) | Use summarization or pruning |
| Production chatbots | Monitor `prompt_eval_count` and implement limits |

**Sources:** [ollama/_types.py:239-249]()

## Client and AsyncClient Support

Both synchronous and asynchronous clients support conversation history identically.

### Client Comparison

```mermaid
graph TB
    subgraph "Synchronous (Client)"
        sync_messages["messages = []"]
        sync_chat["chat(model, messages=messages)"]
        sync_append["messages.append(response.message)"]
    end
    
    subgraph "Asynchronous (AsyncClient)"
        async_messages["messages = []"]
        async_chat["await client.chat(model=model, messages=messages)"]
        async_append["messages.append(response.message)"]
    end
    
    sync_messages --> sync_chat
    sync_chat --> sync_append
    
    async_messages --> async_chat
    async_chat --> async_append
```

### Async Example

```python
from ollama import AsyncClient

messages = []

async def chat_with_history(user_input):
    messages.append({'role': 'user', 'content': user_input})
    
    client = AsyncClient()
    response = await client.chat(model='llama2', messages=messages)
    
    messages.append({'role': 'assistant', 'content': response.message.content})
    return response.message.content
```

**Sources:** [ollama/_types.py:366-390]()

## Related Features

### Streaming with History

Conversation history works seamlessly with streaming responses:

```python
messages = [{'role': 'user', 'content': 'Tell me a story'}]

response_content = ''
for chunk in chat('llama2', messages=messages, stream=True):
    response_content += chunk.message.content
    print(chunk.message.content, end='', flush=True)

messages.append({'role': 'assistant', 'content': response_content})
```

For detailed streaming documentation, see [Streaming Responses](#4.6).

### Multimodal History

Images can be included in messages and maintained in history:

```python
messages = [
    {
        'role': 'user',
        'content': 'What is in this image?',
        'images': ['image1.jpg'],
    },
]

response = chat('llava', messages=messages)
messages.append(response.message)

# Follow-up without image (uses context from previous turn)
messages.append({'role': 'user', 'content': 'What colors are prominent?'})
response = chat('llava', messages=messages)
```

For multimodal capabilities, see [Multimodal Capabilities](#4.3).

**Sources:** [ollama/_types.py:297-307](), [ollama/_types.py:366-390]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/thinking-generate.py](examples/thinking-generate.py)
- [examples/thinking-levels.py](examples/thinking-levels.py)
- [examples/web-search-mcp.py](examples/web-search-mcp.py)
- [examples/web-search.py](examples/web-search.py)

</details>



## Purpose and Scope

This document covers advanced features in the ollama-python library that extend beyond basic model inference: web search integration for retrieval-augmented generation, web page fetching, thinking mode for exposing model reasoning, and MCP (Model Context Protocol) server integration for remote tool access.

For basic chat and generation, see [Basic Operations](#4.1). For tool/function calling patterns, see [Function Calling with Tools](#4.2). For streaming output, see [Streaming Responses](#4.6).

---

## Web Search

The library provides a `web_search()` function that performs web searches through Ollama's hosted search API. This enables retrieval-augmented generation (RAG) workflows where the model can search the web for current information before generating responses.

### Requirements

An API key from Ollama's cloud service is required. Create one at https://ollama.com/settings/keys and set it as an environment variable:

```bash
export OLLAMA_API_KEY="your_api_key_here"
```

The API key is automatically used by the client when making web search requests.

### Basic Usage

```python
from ollama import web_search

response = web_search(query='ollama news', max_results=5)
```

### Return Type

The function returns a `WebSearchResponse` object containing search results:

| Field | Type | Description |
|-------|------|-------------|
| `results` | `List[WebSearchResult]` | List of search result objects |

Each `WebSearchResult` contains:

| Field | Type | Description |
|-------|------|-------------|
| `title` | `Optional[str]` | Page title |
| `url` | `str` | Result URL |
| `content` | `str` | Snippet/summary of content |

### Integration with Chat

Web search is most commonly used as a tool in chat workflows, allowing the model to decide when to search:

[examples/web-search.py:45-86]()

The pattern:
1. Pass `web_search` as a tool to `chat()`
2. Model decides whether to call the tool
3. Execute tool with provided arguments
4. Append results to conversation history
5. Model generates final response using search results

**Sources:** [examples/web-search.py:1-86](), [examples/README.md:40-49]()

---

## Web Fetch

The `web_fetch()` function retrieves and extracts content from a specific URL. This complements web search by allowing the model to fetch detailed content from URLs it discovers.

### Basic Usage

```python
from ollama import web_fetch

response = web_fetch(url='https://example.com/article')
```

### Return Type

Returns a `WebFetchResponse` object:

| Field | Type | Description |
|-------|------|-------------|
| `title` | `Optional[str]` | Page title |
| `content` | `str` | Extracted page content |
| `links` | `Optional[List[str]]` | Links found on the page |

### Combined Search and Fetch Workflow

```mermaid
graph TD
    User["User Query"]
    Chat["chat() with tools"]
    Model["LLM Decision"]
    Search["web_search()"]
    Fetch["web_fetch()"]
    SearchResp["WebSearchResponse"]
    FetchResp["WebFetchResponse"]
    Context["Append to messages"]
    Final["Final Response"]
    
    User --> Chat
    Chat --> Model
    Model -->|"needs search"| Search
    Model -->|"needs URL content"| Fetch
    Model -->|"has enough info"| Final
    
    Search --> SearchResp
    Fetch --> FetchResp
    SearchResp --> Context
    FetchResp --> Context
    Context --> Chat
```

**Diagram:** Web search and fetch integration flow with chat

The model can chain multiple tool calls, first searching for URLs then fetching specific pages for detailed content [examples/web-search.py:62-85]().

**Sources:** [examples/web-search.py:1-86](), [examples/README.md:40-49]()

---

## Thinking Mode

Thinking mode exposes the model's internal reasoning process before generating the final response. This is particularly useful for complex reasoning tasks where understanding the model's thought process is valuable.

### Enabling Thinking Mode

Set the `think` parameter to `True` in `chat()` or `generate()` calls:

```python
from ollama import chat

response = chat(
    model='qwen3',
    messages=[{'role': 'user', 'content': 'Why is the sky blue?'}],
    think=True
)

print('Thinking:', response.message.thinking)
print('Response:', response.message.content)
```

### With Generate

[examples/thinking-generate.py:1-7]()

The `generate()` function returns thinking content in the `thinking` field of the response object.

### Thinking Levels

Some models (e.g., `gpt-oss`) support different thinking intensity levels:

| Level | Description | Use Case |
|-------|-------------|----------|
| `'low'` | Minimal reasoning steps | Simple queries |
| `'medium'` | Moderate reasoning | Standard problems |
| `'high'` | Extensive reasoning | Complex analysis |

[examples/thinking-levels.py:13-26]()

Specify the level as a string instead of boolean:

```python
response = chat('gpt-oss:20b', messages=messages, think='high')
```

### Thinking Data Flow

```mermaid
graph LR
    Input["User Input"]
    Model["Model Processing"]
    Think["Reasoning Phase"]
    Response["Response Generation"]
    Output["ChatResponse/GenerateResponse"]
    
    Input --> Model
    Model --> Think
    Think --> Response
    Response --> Output
    
    Think -.->|"message.thinking"| Output
    Response -.->|"message.content / response"| Output
```

**Diagram:** Thinking mode output structure

### Accessing Thinking Output

For chat:
- `response.message.thinking` - Contains the reasoning process
- `response.message.content` - Contains the final answer

For generate:
- `response.thinking` - Contains the reasoning process
- `response.response` - Contains the final answer

### Combined with Tools

Thinking mode can be combined with tool calling [examples/web-search.py:52-55]():

```python
response = chat(
    model='qwen3',
    messages=messages,
    tools=[web_search, web_fetch],
    think=True
)

if response.message.thinking:
    print('Reasoning:', response.message.thinking)
```

This allows you to see how the model decides which tools to call and why.

**Sources:** [examples/thinking-generate.py:1-7](), [examples/thinking-levels.py:1-27](), [examples/web-search.py:52-55](), [examples/README.md:113-123]()

---

## MCP Server Integration

The Model Context Protocol (MCP) is a standard for exposing tools to AI clients. The library includes an example MCP server implementation that exposes `web_search` and `web_fetch` as MCP tools.

### MCP Server Architecture

```mermaid
graph TB
    subgraph "MCP Client (e.g., Cursor, Cline)"
        Client["MCP Client"]
        LLM["LLM"]
    end
    
    subgraph "MCP Server (web-search-mcp.py)"
        Server["mcp.server.Server / FastMCP"]
        WebSearchTool["@tool web_search()"]
        WebFetchTool["@tool web_fetch()"]
        OllamaClient["ollama.Client"]
    end
    
    subgraph "Ollama API"
        API["Ollama Cloud API"]
    end
    
    Client <-->|"stdio"| Server
    LLM -->|"decides to call tool"| Client
    Server --> WebSearchTool
    Server --> WebFetchTool
    WebSearchTool --> OllamaClient
    WebFetchTool --> OllamaClient
    OllamaClient -->|"HTTP + OLLAMA_API_KEY"| API
```

**Diagram:** MCP server architecture with ollama-python

### Implementation Structure

The MCP server [examples/web-search-mcp.py:1-117]() supports two implementations:

1. **FastMCP** (preferred): Higher-level API
2. **Low-level stdio server**: Fallback for older MCP versions

Both expose the same two tools:

| Tool | Parameters | Return Type | Description |
|------|-----------|-------------|-------------|
| `web_search` | `query: str`, `max_results: int` | `Dict[str, Any]` | Performs web search |
| `web_fetch` | `url: str` | `Dict[str, Any]` | Fetches web page content |

### Running the MCP Server

```bash
uv run examples/web-search-mcp.py
```

The server runs in stdio mode, communicating via standard input/output [examples/web-search-mcp.py:112-113]().

### Client Configuration

Configure MCP clients to connect to the server [examples/README.md:59-72]():

```json
{
  "mcpServers": {
    "web_search": {
      "type": "stdio",
      "command": "uv",
      "args": ["run", "path/to/ollama-python/examples/web-search-mcp.py"],
      "env": { "OLLAMA_API_KEY": "your_api_key_here" }
    }
  }
}
```

Key configuration elements:
- `"type": "stdio"` - Uses standard input/output for communication
- `command` and `args` - How to launch the server
- `env` - Environment variables (API key required)

### Tool Implementation Details

Both tools use the ollama `Client` class internally [examples/web-search-mcp.py:37-47]():

```python
client = Client()

def _web_search_impl(query: str, max_results: int = 3) -> Dict[str, Any]:
    res = client.web_search(query=query, max_results=max_results)
    return res.model_dump()

def _web_fetch_impl(url: str) -> Dict[str, Any]:
    res = client.web_fetch(url=url)
    return res.model_dump()
```

The tools return dictionaries (via `model_dump()`) which are JSON-serializable for MCP transport.

### FastMCP vs Low-Level Implementation

```mermaid
graph TB
    subgraph "FastMCP Implementation"
        FastApp["FastMCP('ollama-search-fetch')"]
        FastDec1["@app.tool() web_search"]
        FastDec2["@app.tool() web_fetch"]
        FastRun["app.run()"]
        
        FastApp --> FastDec1
        FastApp --> FastDec2
        FastRun --> FastApp
    end
    
    subgraph "Low-Level Implementation"
        LowServer["Server('ollama-search-fetch')"]
        LowDec1["@server.tool() web_search"]
        LowDec2["@server.tool() web_fetch"]
        LowStdio["stdio_server()"]
        LowRun["server.run(read, write)"]
        
        LowServer --> LowDec1
        LowServer --> LowDec2
        LowStdio --> LowRun
        LowRun --> LowServer
    end
    
    Both["Both delegate to"]
    Impl["_web_search_impl() / _web_fetch_impl()"]
    
    FastDec1 --> Both
    FastDec2 --> Both
    LowDec1 --> Both
    LowDec2 --> Both
    Both --> Impl
```

**Diagram:** MCP server implementation variants

**FastMCP** [examples/web-search-mcp.py:50-83]():
- Synchronous tool functions
- Simpler API: `app.tool()` decorator
- Single `app.run()` call

**Low-level** [examples/web-search-mcp.py:85-116]():
- Async tool functions (using `asyncio.to_thread()`)
- Explicit stdio setup
- Manual context manager for `stdio_server()`

Both implementations expose identical functionality to MCP clients.

### Compatible MCP Clients

The server works with any MCP-compatible client [examples/README.md:53]():
- Cursor
- Cline
- Codex
- Open WebUI
- Goose
- Any other MCP-compliant tool

**Sources:** [examples/web-search-mcp.py:1-117](), [examples/README.md:51-74]()

---

## Advanced Feature Combinations

### Web Search + Thinking + Multi-Tool

The most powerful pattern combines all advanced features [examples/web-search.py:52]():

```python
response = chat(
    model='qwen3',
    messages=messages,
    tools=[web_search, web_fetch],
    think=True
)
```

This enables:
1. Model reasons about what information it needs (thinking)
2. Decides to search the web or fetch specific URLs (tools)
3. Processes results and synthesizes answer (thinking + context)

### Token Budget Management

When using web search, limit result content to prevent token overflow [examples/web-search.py:79]():

```python
# Caps result at ~2000 tokens (assuming ~4 chars per token)
messages.append({
    'role': 'tool',
    'content': formatted_results[:2000 * 4],
    'tool_name': tool_call.function.name
})
```

This ensures the conversation history stays within model context limits.

**Sources:** [examples/web-search.py:1-86]()

---

## Summary Table

| Feature | Key Function/Parameter | Return Type | Requires API Key | Documentation |
|---------|----------------------|-------------|------------------|---------------|
| Web Search | `web_search()` | `WebSearchResponse` | Yes | [API Reference](#3.1) |
| Web Fetch | `web_fetch()` | `WebFetchResponse` | Yes | [API Reference](#3.1) |
| Thinking Mode | `think=True/str` | `thinking` field | No | [API Reference](#3.2) |
| Thinking Levels | `think='low'/'medium'/'high'` | `thinking` field | No | [API Reference](#3.2) |
| MCP Server | [examples/web-search-mcp.py]() | N/A (server) | Yes | [examples/README.md]() |

**Sources:** [examples/README.md:1-124](), [examples/web-search.py:1-86](), [examples/web-search-mcp.py:1-117](), [examples/thinking-generate.py:1-7](), [examples/thinking-levels.py:1-27]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ollama/_client.py](ollama/_client.py)
- [ollama/_types.py](ollama/_types.py)

</details>



This section covers advanced concepts and patterns in the ollama-python library for users who need deeper control over client behavior, configuration, and error handling. The material here goes beyond basic usage to explain internal architecture, performance considerations, and sophisticated integration patterns.

For basic usage examples, see [Usage Examples](#4). For complete API documentation, see [API Reference](#3).

## Overview

The ollama-python library is designed with flexibility in mind, providing multiple layers of abstraction and configuration. Advanced users can leverage:

- **Dual concurrency models**: Choose between synchronous (`Client`) and asynchronous (`AsyncClient`) implementations based on application requirements
- **Fine-grained configuration**: Control model behavior, HTTP settings, timeouts, and resource management
- **Robust error handling**: Distinguish between request errors, response errors, and connection failures
- **Type safety**: Leverage Pydantic models for validation and dictionary-like access patterns

These topics are covered in detail in the following subsections:
- [Synchronous vs. Asynchronous](#5.1) - Choosing and using `Client` vs `AsyncClient`
- [Configuration and Options](#5.2) - Detailed configuration reference
- [Error Handling](#5.3) - Exception types and recovery patterns

## Client Architecture

The library implements a three-tier inheritance hierarchy that separates configuration logic from execution patterns.

### Inheritance Structure

```mermaid
graph TB
    BaseClient["BaseClient<br/>(ollama/_client.py:79-125)"]
    Client["Client<br/>(ollama/_client.py:130-709)"]
    AsyncClient["AsyncClient<br/>(ollama/_client.py:711-1289)"]
    
    httpx_Client["httpx.Client"]
    httpx_AsyncClient["httpx.AsyncClient"]
    
    ContextManager["contextlib.AbstractContextManager"]
    AsyncContextManager["contextlib.AbstractAsyncContextManager"]
    
    BaseClient --> Client
    BaseClient --> AsyncClient
    
    Client --> httpx_Client
    AsyncClient --> httpx_AsyncClient
    
    BaseClient -.implements.-> ContextManager
    BaseClient -.implements.-> AsyncContextManager
    
    style BaseClient fill:#f9f9f9
    style Client fill:#f9f9f9
    style AsyncClient fill:#f9f9f9
```

**Sources**: [ollama/_client.py:79-125](), [ollama/_client.py:130-133](), [ollama/_client.py:711-713]()

### BaseClient Initialization

`BaseClient` handles all shared configuration logic, including:

| Configuration | Source | Priority |
|---------------|--------|----------|
| Host URL | Constructor `host` parameter | Highest |
| Host URL | `OLLAMA_HOST` environment variable | Fallback |
| API Key | `Authorization` header in constructor | Highest |
| API Key | `OLLAMA_API_KEY` environment variable | Fallback |
| User Agent | Automatically generated | Fixed |
| Content Type | Always `application/json` | Fixed |

The initialization process constructs HTTP headers and parses the host URL:

```mermaid
graph LR
    Init["__init__<br/>(ollama/_client.py:80-118)"]
    ParseHost["_parse_host<br/>(ollama/_client.py:1319-1406)"]
    Headers["Build Headers<br/>(ollama/_client.py:98-110)"]
    CreateClient["Create httpx Client<br/>(ollama/_client.py:112-118)"]
    
    Init --> Headers
    Init --> ParseHost
    Headers --> CreateClient
    ParseHost --> CreateClient
    
    EnvHost["OLLAMA_HOST"]
    EnvKey["OLLAMA_API_KEY"]
    
    EnvHost -.fallback.-> ParseHost
    EnvKey -.fallback.-> Headers
```

**Sources**: [ollama/_client.py:80-118](), [ollama/_client.py:1319-1406]()

### Request Execution Patterns

Both `Client` and `AsyncClient` implement identical request methods with different execution patterns:

```mermaid
graph TB
    subgraph "Client (Synchronous)"
        ClientReq["_request<br/>(ollama/_client.py:174-199)"]
        ClientReqRaw["_request_raw<br/>(ollama/_client.py:137-145)"]
        ClientStream["_client.stream<br/>(ollama/_client.py:184)"]
        ClientHTTP["_client.request<br/>(ollama/_client.py:139)"]
    end
    
    subgraph "AsyncClient (Asynchronous)"
        AsyncReq["_request<br/>(ollama/_client.py:755-780)"]
        AsyncReqRaw["_request_raw<br/>(ollama/_client.py:718-726)"]
        AsyncStream["_client.stream<br/>(ollama/_client.py:765)"]
        AsyncHTTP["_client.request<br/>(ollama/_client.py:720)"]
    end
    
    ClientReq --> ClientReqRaw
    ClientReq --> ClientStream
    ClientReqRaw --> ClientHTTP
    
    AsyncReq --> AsyncReqRaw
    AsyncReq --> AsyncStream
    AsyncReqRaw --> AsyncHTTP
    
    style ClientReq fill:#f9f9f9
    style AsyncReq fill:#f9f9f9
```

**Sources**: [ollama/_client.py:137-199](), [ollama/_client.py:718-780]()

The key difference is synchronous iteration (`Iterator[T]`) vs asynchronous iteration (`AsyncIterator[T]`) for streaming responses.

## Type System and Validation

The library uses Pydantic for request/response validation and provides dictionary-like access patterns through `SubscriptableBaseModel`.

### Base Model Hierarchy

```mermaid
graph TB
    Pydantic["pydantic.BaseModel"]
    SubscriptableBase["SubscriptableBaseModel<br/>(ollama/_types.py:19-101)"]
    
    BaseRequest["BaseRequest<br/>(ollama/_types.py:140-142)"]
    BaseStreamable["BaseStreamableRequest<br/>(ollama/_types.py:145-147)"]
    BaseGenerate["BaseGenerateRequest<br/>(ollama/_types.py:150-158)"]
    
    Options["Options<br/>(ollama/_types.py:104-137)"]
    Message["Message<br/>(ollama/_types.py:283-334)"]
    Tool["Tool<br/>(ollama/_types.py:337-363)"]
    
    Pydantic --> SubscriptableBase
    SubscriptableBase --> BaseRequest
    SubscriptableBase --> Options
    SubscriptableBase --> Message
    SubscriptableBase --> Tool
    
    BaseRequest --> BaseStreamable
    BaseStreamable --> BaseGenerate
    
    style SubscriptableBase fill:#f9f9f9
```

**Sources**: [ollama/_types.py:19-101](), [ollama/_types.py:104-158](), [ollama/_types.py:283-363]()

### Dictionary-Like Access

`SubscriptableBaseModel` implements `__getitem__`, `__setitem__`, `__contains__`, and `get` methods to enable both attribute and dictionary-style access:

| Operation | Syntax | Implementation |
|-----------|--------|----------------|
| Get item | `model['field']` | `__getitem__` (line 20-33) |
| Set item | `model['field'] = value` | `__setitem__` (line 35-47) |
| Check existence | `'field' in model` | `__contains__` (line 49-85) |
| Get with default | `model.get('field', default)` | `get` (line 87-101) |

**Sources**: [ollama/_types.py:19-101]()

This pattern allows seamless integration with code that expects dictionaries while maintaining type safety:

```python
# Both patterns work identically
response = client.chat(model='llama2', messages=[...])
content = response.message.content  # Attribute access
content = response['message']['content']  # Dictionary access
```

## Configuration Flow

Configuration data flows through multiple layers before reaching the HTTP client.

### Configuration Data Flow

```mermaid
graph LR
    subgraph "User Input"
        InitArgs["Constructor Args<br/>host, timeout, headers"]
        RequestArgs["Method Args<br/>options, keep_alive"]
        EnvVars["Environment<br/>OLLAMA_HOST, OLLAMA_API_KEY"]
    end
    
    subgraph "BaseClient"
        ParseHost["_parse_host<br/>(ollama/_client.py:1319)"]
        HeaderBuild["Build Headers<br/>(ollama/_client.py:98-110)"]
    end
    
    subgraph "Request Assembly"
        RequestModel["Request Model<br/>e.g. ChatRequest"]
        ModelDump["model_dump<br/>(exclude_none=True)"]
    end
    
    subgraph "HTTP Layer"
        HTTPXClient["httpx.Client<br/>or AsyncClient"]
    end
    
    InitArgs --> ParseHost
    InitArgs --> HeaderBuild
    EnvVars --> ParseHost
    EnvVars --> HeaderBuild
    
    ParseHost --> HTTPXClient
    HeaderBuild --> HTTPXClient
    
    RequestArgs --> RequestModel
    RequestModel --> ModelDump
    ModelDump --> HTTPXClient
```

**Sources**: [ollama/_client.py:80-118](), [ollama/_client.py:1319-1406](), [ollama/_client.py:276-293]()

### Options Object Structure

The `Options` class defines both load-time and runtime configuration:

```mermaid
graph TB
    Options["Options<br/>(ollama/_types.py:104-137)"]
    
    subgraph "Load Time Options"
        LoadOpts["numa, num_ctx, num_batch<br/>num_gpu, main_gpu, low_vram<br/>f16_kv, use_mmap, use_mlock<br/>(ollama/_types.py:106-118)"]
    end
    
    subgraph "Runtime Options"
        RuntimeOpts["seed, temperature, top_k<br/>top_p, num_predict, stop<br/>repeat_penalty, mirostat<br/>(ollama/_types.py:121-137)"]
    end
    
    Options --> LoadOpts
    Options --> RuntimeOpts
```

**Sources**: [ollama/_types.py:104-137]()

Options can be passed as either a Pydantic `Options` object or a plain dictionary, providing flexibility for different use cases.

## Error Handling Architecture

The library defines a clear exception hierarchy for distinguishing error types.

### Exception Hierarchy

```mermaid
graph TB
    Exception["Exception<br/>(built-in)"]
    
    RequestError["RequestError<br/>(ollama/_types.py:600-608)"]
    ResponseError["ResponseError<br/>(ollama/_types.py:611-630)"]
    ConnectionError["ConnectionError<br/>(built-in)"]
    
    Exception --> RequestError
    Exception --> ResponseError
    Exception --> ConnectionError
    
    HTTPStatusError["httpx.HTTPStatusError"]
    ConnectError["httpx.ConnectError"]
    
    HTTPStatusError -.converted to.-> ResponseError
    ConnectError -.converted to.-> ConnectionError
    
    style RequestError fill:#f9f9f9
    style ResponseError fill:#f9f9f9
```

**Sources**: [ollama/_types.py:600-630](), [ollama/_client.py:142-145](), [ollama/_client.py:724-726]()

### Error Raising Points

Errors are raised at specific points in the request lifecycle:

```mermaid
graph LR
    Request["API Method Call<br/>e.g. client.chat()"]
    RequestModel["Request Model<br/>Validation"]
    HTTPRequest["HTTP Request<br/>_request_raw"]
    HTTPResponse["HTTP Response<br/>Processing"]
    ResponseModel["Response Model<br/>Validation"]
    
    Request --> RequestModel
    RequestModel --> HTTPRequest
    HTTPRequest --> HTTPResponse
    HTTPResponse --> ResponseModel
    
    RequestModel -.ValidationError.-> PydanticError["pydantic.ValidationError"]
    HTTPRequest -.ConnectError.-> ConnError["ConnectionError<br/>(ollama/_client.py:145)"]
    HTTPResponse -.HTTPStatusError.-> RespError["ResponseError<br/>(ollama/_client.py:143)"]
    HTTPResponse -.Error in JSON.-> RespError2["ResponseError<br/>(ollama/_client.py:194)"]
    ResponseModel -.ValidationError.-> PydanticError2["pydantic.ValidationError"]
```

**Sources**: [ollama/_client.py:137-145](), [ollama/_client.py:183-195](), [ollama/_client.py:718-726]()

### ResponseError Details

`ResponseError` includes both the error message and HTTP status code:

| Attribute | Type | Description |
|-----------|------|-------------|
| `error` | `str` | Error message (JSON-parsed if possible) |
| `status_code` | `int` | HTTP status code (-1 if not applicable) |

**Sources**: [ollama/_types.py:611-630]()

The error message is automatically extracted from JSON responses when available (line 619-620), falling back to raw text if JSON parsing fails.

## Connection Management

The library supports context manager patterns for automatic resource cleanup.

### Context Manager Protocol

Both `Client` and `AsyncClient` implement context manager protocols through `BaseClient`:

```mermaid
graph LR
    BaseClient["BaseClient<br/>(ollama/_client.py:79)"]
    
    AbstractContextManager["contextlib.AbstractContextManager"]
    AbstractAsyncContextManager["contextlib.AbstractAsyncContextManager"]
    
    BaseClient -.implements.-> AbstractContextManager
    BaseClient -.implements.-> AbstractAsyncContextManager
    
    EnterExit["__enter__ / __exit__<br/>(ollama/_client.py:120-121)"]
    AsyncEnterExit["__aenter__ / __aexit__<br/>(ollama/_client.py:123-124)"]
    
    Close["close()<br/>(ollama/_client.py:134-135)"]
    AsyncClose["close()<br/>(ollama/_client.py:715-716)"]
    
    AbstractContextManager --> EnterExit
    AbstractAsyncContextManager --> AsyncEnterExit
    
    EnterExit --> Close
    AsyncEnterExit --> AsyncClose
```

**Sources**: [ollama/_client.py:79](), [ollama/_client.py:120-124](), [ollama/_client.py:134-135](), [ollama/_client.py:715-716]()

Usage patterns:

```python
# Synchronous context manager
with Client() as client:
    response = client.chat(model='llama2', messages=[...])

# Asynchronous context manager
async with AsyncClient() as client:
    response = await client.chat(model='llama2', messages=[...])
```

The context managers ensure the underlying `httpx.Client` or `httpx.AsyncClient` is properly closed, releasing connection pool resources.

## Advanced Request Patterns

### Streaming with Overloads

Methods that support streaming use Python's `@overload` decorator to provide precise type hints:

```mermaid
graph TB
    ChatMethod["chat method"]
    
    Overload1["@overload<br/>stream: Literal[False]<br/>→ ChatResponse"]
    Overload2["@overload<br/>stream: Literal[True]<br/>→ Iterator[ChatResponse]"]
    Implementation["Implementation<br/>stream: bool<br/>→ Union[ChatResponse, Iterator]"]
    
    ChatMethod --> Overload1
    ChatMethod --> Overload2
    ChatMethod --> Implementation
    
    style Overload1 fill:#f9f9f9
    style Overload2 fill:#f9f9f9
    style Implementation fill:#f9f9f9
```

**Sources**: [ollama/_client.py:296-327](), [ollama/_client.py:822-862]()

This pattern ensures IDEs and type checkers understand the return type based on the `stream` parameter's literal value.

### Host Parsing Logic

The `_parse_host` function implements sophisticated URL parsing with extensive test coverage:

| Input Format | Parsed Result |
|--------------|---------------|
| `None` or `''` | `http://127.0.0.1:11434` |
| `1.2.3.4` | `http://1.2.3.4:11434` |
| `:56789` | `http://127.0.0.1:56789` |
| `http://example.com` | `http://example.com:80` |
| `https://example.com:8443/path` | `https://example.com:8443/path` |
| `[::1]` | `http://[::1]:11434` |

**Sources**: [ollama/_client.py:1319-1406]()

The function handles IPv4, IPv6, hostnames, custom ports, schemes, and paths, ensuring consistent URL formatting for `httpx`.

## Performance Considerations

### Keep-Alive Duration

The `keep_alive` parameter controls how long models stay loaded in memory:

- **Type**: `Union[float, str]` (seconds or duration string like "5m")
- **Default**: Ollama server default (5 minutes)
- **Location**: Available on all generate/chat/embed methods
- **Impact**: Reduces latency for subsequent requests but consumes memory

**Sources**: [ollama/_types.py:157](), [ollama/_types.py:414]()

### Timeout Configuration

Timeouts are passed directly to `httpx.Client` during initialization:

```python
# No timeout (default)
client = Client()

# 30 second timeout
client = Client(timeout=30.0)

# Separate timeouts for connect/read
client = Client(timeout=httpx.Timeout(connect=5.0, read=30.0))
```

**Sources**: [ollama/_client.py:86](), [ollama/_client.py:112-118]()

### Connection Pooling

Connection pooling is handled automatically by `httpx.Client`. The `follow_redirects` parameter (default: `True`) affects how redirects are processed:

**Sources**: [ollama/_client.py:85](), [ollama/_client.py:114]()

## Summary

This overview has introduced the architectural patterns and advanced concepts used throughout the ollama-python library. For detailed information on specific topics:

- **Concurrency patterns**: See [Synchronous vs. Asynchronous](#5.1)
- **Configuration reference**: See [Configuration and Options](#5.2)
- **Error handling strategies**: See [Error Handling](#5.3)

The library's design prioritizes both ease of use (simple synchronous API) and power (full async support, fine-grained configuration, robust error handling) to accommodate a wide range of use cases from prototype scripts to production services.

---

# Page: Synchronous vs. Asynchronous

# Synchronous vs. Asynchronous

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/async-tools.py](examples/async-tools.py)
- [examples/multi-tool.py](examples/multi-tool.py)
- [examples/tools.py](examples/tools.py)
- [ollama/_client.py](ollama/_client.py)
- [tests/test_client.py](tests/test_client.py)

</details>



This page explains the differences between the synchronous `Client` and asynchronous `AsyncClient` classes in ollama-python, when to use each approach, and how their usage patterns differ. This guide covers client instantiation, method invocation, streaming, and concurrency considerations.

For information about client configuration (host, headers, timeouts), see [Configuration and Options](#5.2). For details on error handling in both sync and async contexts, see [Error Handling](#5.3).

## Overview

The ollama-python library provides two client implementations that share identical APIs but differ in their execution model:

| Aspect | `Client` | `AsyncClient` |
|--------|----------|---------------|
| Base HTTP library | `httpx.Client` | `httpx.AsyncClient` |
| Method invocation | Direct call | `await` required |
| Streaming iteration | `for item in response` | `async for item in response` |
| Concurrency model | Blocking I/O | Non-blocking I/O with `asyncio` |
| Use case | Simple scripts, sequential operations | High-throughput, concurrent operations |
| Import | `from ollama import Client` | `from ollama import AsyncClient` |

**Sources:** [ollama/_client.py:130-708](), [ollama/_client.py:711-1290]()

## Client Class Hierarchy

```mermaid
graph TB
    BaseClient["BaseClient<br/>(ollama/_client.py:79)"]
    Client["Client<br/>(ollama/_client.py:130)"]
    AsyncClient["AsyncClient<br/>(ollama/_client.py:711)"]
    
    httpxClient["httpx.Client"]
    httpxAsyncClient["httpx.AsyncClient"]
    
    BaseClient -->|"inherits"| Client
    BaseClient -->|"inherits"| AsyncClient
    
    Client -->|"wraps"| httpxClient
    AsyncClient -->|"wraps"| httpxAsyncClient
    
    BaseClient -.->|"AbstractContextManager"| ContextManager
    BaseClient -.->|"AbstractAsyncContextManager"| AsyncContextManager
```

The `BaseClient` class [ollama/_client.py:79-125]() provides shared initialization logic including host parsing, header configuration, and API key management. Both `Client` and `AsyncClient` inherit from this base and implement their respective HTTP operations using the appropriate `httpx` client type [ollama/_client.py:132](), [ollama/_client.py:713]().

**Sources:** [ollama/_client.py:79-125](), [ollama/_client.py:130-136](), [ollama/_client.py:711-716]()

## Synchronous Client Usage

The `Client` class provides blocking, synchronous operations suitable for simple scripts and sequential workflows.

### Basic Operations

```python
from ollama import Client

# Initialize client
client = Client()

# All methods block until completion
response = client.chat('llama3.1', messages=[
    {'role': 'user', 'content': 'Hello'}
])
print(response.message.content)
```

The synchronous `_request` method [ollama/_client.py:174-199]() uses `httpx.Client.request()` which blocks the current thread until the HTTP request completes.

### Streaming Responses

For streaming responses, the synchronous client returns an `Iterator`:

```python
# Synchronous streaming
response = client.chat('llama3.1', messages=messages, stream=True)

# Iterate using standard for loop
for chunk in response:
    print(chunk.message.content, end='', flush=True)
```

The streaming implementation [ollama/_client.py:181-197]() uses `httpx.Client.stream()` as a context manager and yields parsed chunks line by line.

**Sources:** [ollama/_client.py:174-199](), [ollama/_client.py:243-294](), [examples/tools.py:55-72]()

## Asynchronous Client Usage

The `AsyncClient` class provides non-blocking operations that integrate with Python's `asyncio` event loop, enabling concurrent execution of multiple operations.

### Basic Operations

```python
import asyncio
from ollama import AsyncClient

async def main():
    # Initialize async client
    client = AsyncClient()
    
    # All methods must be awaited
    response = await client.chat('llama3.1', messages=[
        {'role': 'user', 'content': 'Hello'}
    ])
    print(response.message.content)

# Run the async function
asyncio.run(main())
```

The asynchronous `_request` method [ollama/_client.py:755-780]() uses `await self._client.request()` allowing the event loop to execute other tasks while waiting for the HTTP response.

### Streaming Responses

For streaming responses, the asynchronous client returns an `AsyncIterator`:

```python
# Asynchronous streaming
response = await client.chat('llama3.1', messages=messages, stream=True)

# Iterate using async for loop
async for chunk in response:
    print(chunk.message.content, end='', flush=True)
```

The async streaming implementation [ollama/_client.py:762-778]() uses `async with self._client.stream()` and `async for line in r.aiter_lines()` to yield chunks without blocking the event loop.

**Sources:** [ollama/_client.py:755-780](), [ollama/_client.py:864-914](), [examples/async-tools.py:54-87]()

## Request Flow Comparison

```mermaid
sequenceDiagram
    participant User
    participant Client
    participant httpx_Client["httpx.Client"]
    participant AsyncClient
    participant httpx_AsyncClient["httpx.AsyncClient"]
    participant API["Ollama API"]
    
    Note over User,API: Synchronous Flow
    User->>Client: client.chat(model, messages)
    Client->>httpx_Client: self._client.request(...)
    Note over httpx_Client: Thread blocks here
    httpx_Client->>API: POST /api/chat
    API-->>httpx_Client: Response
    httpx_Client-->>Client: httpx.Response
    Client-->>User: ChatResponse
    
    Note over User,API: Asynchronous Flow
    User->>AsyncClient: await client.chat(model, messages)
    AsyncClient->>httpx_AsyncClient: await self._client.request(...)
    Note over httpx_AsyncClient: Event loop continues
    httpx_AsyncClient->>API: POST /api/chat
    API-->>httpx_AsyncClient: Response
    httpx_AsyncClient-->>AsyncClient: httpx.Response
    AsyncClient-->>User: ChatResponse
```

**Sources:** [ollama/_client.py:137-199](), [ollama/_client.py:718-780]()

## Method Signatures

All methods are available in both clients with identical parameters. The key difference is the return type and invocation pattern:

### Non-Streaming Methods

| Method | Synchronous Return | Asynchronous Return |
|--------|-------------------|---------------------|
| `chat()` | `ChatResponse` | `Coroutine[ChatResponse]` |
| `generate()` | `GenerateResponse` | `Coroutine[GenerateResponse]` |
| `embed()` | `EmbedResponse` | `Coroutine[EmbedResponse]` |
| `pull()` | `ProgressResponse` | `Coroutine[ProgressResponse]` |
| `list()` | `ListResponse` | `Coroutine[ListResponse]` |
| `show()` | `ShowResponse` | `Coroutine[ShowResponse]` |

### Streaming Methods (with `stream=True`)

| Method | Synchronous Return | Asynchronous Return |
|--------|-------------------|---------------------|
| `chat()` | `Iterator[ChatResponse]` | `AsyncIterator[ChatResponse]` |
| `generate()` | `Iterator[GenerateResponse]` | `AsyncIterator[GenerateResponse]` |
| `pull()` | `Iterator[ProgressResponse]` | `AsyncIterator[ProgressResponse]` |
| `push()` | `Iterator[ProgressResponse]` | `AsyncIterator[ProgressResponse]` |
| `create()` | `Iterator[ProgressResponse]` | `AsyncIterator[ProgressResponse]` |

**Sources:** [ollama/_client.py:296-393](), [ollama/_client.py:916-1013]()

## Streaming Comparison

```mermaid
graph TB
    subgraph "Synchronous Streaming"
        SyncRequest["client.chat(stream=True)"]
        SyncInner["inner() generator<br/>(ollama/_client.py:183)"]
        SyncStream["with self._client.stream()"]
        SyncIter["for line in r.iter_lines()"]
        SyncYield["yield cls(**part)"]
        SyncUser["for chunk in response"]
        
        SyncRequest --> SyncInner
        SyncInner --> SyncStream
        SyncStream --> SyncIter
        SyncIter --> SyncYield
        SyncYield --> SyncUser
    end
    
    subgraph "Asynchronous Streaming"
        AsyncRequest["await client.chat(stream=True)"]
        AsyncInner["async inner() generator<br/>(ollama/_client.py:764)"]
        AsyncStream["async with self._client.stream()"]
        AsyncIter["async for line in r.aiter_lines()"]
        AsyncYield["yield cls(**part)"]
        AsyncUser["async for chunk in response"]
        
        AsyncRequest --> AsyncInner
        AsyncInner --> AsyncStream
        AsyncStream --> AsyncIter
        AsyncIter --> AsyncYield
        AsyncYield --> AsyncUser
    end
```

The streaming implementations are structurally identical but use async primitives. The synchronous version [ollama/_client.py:183-196]() uses standard `with` and `for` statements, while the asynchronous version [ollama/_client.py:764-776]() uses `async with` and `async for` to maintain non-blocking behavior.

**Sources:** [ollama/_client.py:181-197](), [ollama/_client.py:762-778]()

## Context Manager Usage

Both clients support context manager protocols for automatic resource cleanup:

### Synchronous Context Manager

```python
# Synchronous context manager
with Client() as client:
    response = client.chat('llama3.1', messages=messages)
    # client.close() called automatically on exit
```

The `Client` implements `__exit__` [ollama/_client.py:120-121]() which calls `close()` [ollama/_client.py:134-135]() to properly shut down the `httpx.Client`.

### Asynchronous Context Manager

```python
# Asynchronous context manager
async with AsyncClient() as client:
    response = await client.chat('llama3.1', messages=messages)
    # await client.close() called automatically on exit
```

The `AsyncClient` implements `__aexit__` [ollama/_client.py:123-124]() which awaits `close()` [ollama/_client.py:715-716]() to properly shut down the `httpx.AsyncClient`.

**Sources:** [ollama/_client.py:79-125](), [ollama/_client.py:134-135](), [ollama/_client.py:715-716]()

## Concurrency Patterns

### Sequential Operations (Synchronous)

The synchronous client executes operations sequentially:

```python
client = Client()

# These run one after another
response1 = client.chat('llama3.1', messages=messages1)
response2 = client.chat('llama3.1', messages=messages2)
response3 = client.chat('llama3.1', messages=messages3)
# Total time ≈ time1 + time2 + time3
```

### Concurrent Operations (Asynchronous)

The asynchronous client enables concurrent execution:

```python
import asyncio

client = AsyncClient()

# These run concurrently
responses = await asyncio.gather(
    client.chat('llama3.1', messages=messages1),
    client.chat('llama3.1', messages=messages2),
    client.chat('llama3.1', messages=messages3),
)
# Total time ≈ max(time1, time2, time3)
```

This concurrency advantage makes `AsyncClient` significantly more efficient for applications that need to handle multiple simultaneous operations, such as web servers processing multiple requests.

**Sources:** [ollama/_client.py:130-708](), [ollama/_client.py:711-1290]()

## Decision Guide

```mermaid
flowchart TD
    Start["Need to call Ollama API?"]
    Start --> Concurrent{"Multiple concurrent<br/>operations needed?"}
    
    Concurrent -->|"Yes"| Async["Use AsyncClient"]
    Concurrent -->|"No"| Framework{"Using async<br/>framework?"}
    
    Framework -->|"Yes<br/>(FastAPI, aiohttp)"| Async
    Framework -->|"No"| Simple{"Simple script or<br/>sequential workflow?"}
    
    Simple -->|"Yes"| Sync["Use Client"]
    Simple -->|"No"| Performance{"Performance<br/>critical?"}
    
    Performance -->|"Yes"| Async
    Performance -->|"No"| Sync
    
    Async --> AsyncNote["• Non-blocking I/O<br/>• await required<br/>• async for streaming<br/>• asyncio.run()"]
    Sync --> SyncNote["• Blocking I/O<br/>• Direct calls<br/>• for streaming<br/>• No async setup"]
```

### Use `Client` when:
- Writing simple scripts or command-line tools
- Operations are naturally sequential
- No async framework is in use
- Simplicity is more important than concurrency

### Use `AsyncClient` when:
- Building web servers (FastAPI, aiohttp, Sanic)
- Handling multiple simultaneous requests
- Integrating with async libraries
- Performance and throughput are critical
- Already using `asyncio` in the application

**Sources:** [ollama/_client.py:130-136](), [ollama/_client.py:711-716]()

## Error Handling Differences

Both clients raise identical exceptions, but error handling syntax differs:

### Synchronous Error Handling

```python
from ollama import Client, ResponseError

client = Client()
try:
    response = client.chat('llama3.1', messages=messages)
except ResponseError as e:
    print(f"Error: {e.error}, Status: {e.status_code}")
except ConnectionError as e:
    print(f"Connection failed: {e}")
```

### Asynchronous Error Handling

```python
from ollama import AsyncClient, ResponseError

client = AsyncClient()
try:
    response = await client.chat('llama3.1', messages=messages)
except ResponseError as e:
    print(f"Error: {e.error}, Status: {e.status_code}")
except ConnectionError as e:
    print(f"Connection failed: {e}")
```

The exception types and handling logic are identical; only the `await` keyword differs. Both implementations raise `ResponseError` for HTTP errors [ollama/_client.py:143](), [ollama/_client.py:724]() and `ConnectionError` for connection failures [ollama/_client.py:145](), [ollama/_client.py:726]().

**Sources:** [ollama/_client.py:137-146](), [ollama/_client.py:718-727](), [tests/test_client.py:1218-1234]()

## File Operations

File operations have subtle differences due to async I/O requirements:

### Synchronous File Upload (`create_blob`)

```python
# Synchronous file reading
with open(path, 'rb') as r:
    while True:
        chunk = r.read(32 * 1024)
        if not chunk:
            break
        sha256sum.update(chunk)
```

The synchronous `create_blob` [ollama/_client.py:597-611]() uses standard Python file I/O which blocks the thread during read operations.

### Asynchronous File Upload (`create_blob`)

```python
# Asynchronous file reading
async with await anyio.open_file(path, 'rb') as r:
    while True:
        chunk = await r.read(32 * 1024)
        if not chunk:
            break
        sha256sum.update(chunk)
```

The asynchronous `create_blob` [ollama/_client.py:1219-1240]() uses `anyio.open_file` for non-blocking file I/O and streams content via an async generator.

**Sources:** [ollama/_client.py:597-611](), [ollama/_client.py:1219-1240]()

## Testing Considerations

Test suite demonstrates both patterns using `pytest-asyncio`:

### Synchronous Tests

```python
def test_client_chat(httpserver: HTTPServer):
    client = Client(httpserver.url_for('/'))
    response = client.chat('dummy', messages=messages)
    assert response['model'] == 'dummy'
```

Standard pytest test functions work directly with the synchronous client [tests/test_client.py:37-62]().

### Asynchronous Tests

```python
async def test_async_client_chat(httpserver: HTTPServer):
    client = AsyncClient(httpserver.url_for('/'))
    response = await client.chat('dummy', messages=messages)
    assert response['model'] == 'dummy'
```

Async test functions are marked with `@pytest.mark.anyio` [tests/test_client.py:21]() and use `await` for all client operations [tests/test_client.py:773-798]().

**Sources:** [tests/test_client.py:21-26](), [tests/test_client.py:37-62](), [tests/test_client.py:773-798]()

## Performance Implications

### Synchronous Performance Profile

- **Throughput**: Limited to sequential execution
- **Latency**: Each operation adds to total time
- **Resource Usage**: One thread per operation (if multi-threaded)
- **Scalability**: Limited by thread pool size

### Asynchronous Performance Profile

- **Throughput**: High - many concurrent operations per thread
- **Latency**: Operations overlap, reducing total time
- **Resource Usage**: Single thread handles many operations
- **Scalability**: Excellent - thousands of concurrent operations possible

For a single operation, performance is nearly identical. The async advantage appears only when multiple operations can be executed concurrently.

**Sources:** [ollama/_client.py:130-708](), [ollama/_client.py:711-1290]()

## Common Patterns

### Pattern: Tool Calling (Synchronous)

```python
from ollama import chat, ChatResponse

response: ChatResponse = chat(
    'llama3.1',
    messages=messages,
    tools=[add_two_numbers],
)

if response.message.tool_calls:
    for tool in response.message.tool_calls:
        output = available_functions[tool.function.name](
            **tool.function.arguments
        )
```

The synchronous pattern [examples/tools.py:55-72]() uses direct function calls without async syntax.

### Pattern: Tool Calling (Asynchronous)

```python
from ollama import AsyncClient, ChatResponse

async def main():
    client = AsyncClient()
    response: ChatResponse = await client.chat(
        'llama3.1',
        messages=messages,
        tools=[add_two_numbers],
    )
    
    if response.message.tool_calls:
        for tool in response.message.tool_calls:
            output = available_functions[tool.function.name](
                **tool.function.arguments
            )

asyncio.run(main())
```

The asynchronous pattern [examples/async-tools.py:54-87]() wraps the logic in an `async def` function and uses `await` for API calls.

**Sources:** [examples/tools.py:55-72](), [examples/async-tools.py:54-87]()

## Implementation Notes

### Shared Initialization

Both clients share identical initialization logic through `BaseClient.__init__` [ollama/_client.py:80-118]() which handles:

- Host parsing via `_parse_host()`
- Header configuration including `User-Agent` and `Content-Type`
- API key extraction from `OLLAMA_API_KEY` environment variable
- Common httpx client parameters (timeout, follow_redirects)

The only difference is which httpx client type is instantiated [ollama/_client.py:112]().

### Type Annotations

The library uses `@overload` decorators extensively to provide precise type hints for both streaming and non-streaming variants:

```python
@overload
def chat(self, ..., stream: Literal[False]) -> ChatResponse: ...

@overload  
def chat(self, ..., stream: Literal[True]) -> Iterator[ChatResponse]: ...
```

This pattern appears in both `Client` [ollama/_client.py:296-326]() and `AsyncClient` [ollama/_client.py:916-946]() to ensure type checkers understand the return type based on the `stream` parameter.

**Sources:** [ollama/_client.py:80-118](), [ollama/_client.py:296-326](), [ollama/_client.py:916-946]()

---

# Page: Configuration and Options

# Configuration and Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ollama/_client.py](ollama/_client.py)
- [ollama/_types.py](ollama/_types.py)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the configuration mechanisms available in the ollama-python library, including client initialization settings, runtime options for model behavior, and per-request parameters. For information about synchronous vs. asynchronous client selection, see [Synchronous vs. Asynchronous](#5.1). For error handling when configuration is invalid, see [Error Handling](#5.3).

## Overview

The library provides configuration at three levels:

1. **Client-level configuration** - Set once during `Client` or `AsyncClient` initialization
2. **Model runtime options** - Control model behavior via the `Options` class
3. **Per-request parameters** - Override settings for individual API calls

```mermaid
graph LR
    subgraph "Configuration Sources"
        ENV["Environment Variables<br/>OLLAMA_HOST<br/>OLLAMA_API_KEY"]
        INIT["Client Initialization<br/>host, headers, timeout"]
        OPTIONS["Options Class<br/>temperature, num_ctx, etc."]
        REQUEST["Per-Request Params<br/>keep_alive, format"]
    end
    
    subgraph "Client Classes"
        BASE["BaseClient.__init__"]
        CLIENT["Client / AsyncClient"]
    end
    
    subgraph "API Methods"
        GENERATE["generate()"]
        CHAT["chat()"]
        EMBED["embed()"]
    end
    
    ENV --> BASE
    INIT --> BASE
    BASE --> CLIENT
    CLIENT --> GENERATE
    CLIENT --> CHAT
    CLIENT --> EMBED
    OPTIONS --> GENERATE
    OPTIONS --> CHAT
    OPTIONS --> EMBED
    REQUEST --> GENERATE
    REQUEST --> CHAT
    REQUEST --> EMBED
```

**Configuration Flow Diagram**

Sources: [ollama/_client.py:79-118](), [ollama/_types.py:104-159]()

---

## Options Class

The `Options` class defined in [ollama/_types.py:104-138]() controls model runtime behavior and resource allocation. All fields are optional and use `None` as the default.

### Load-Time Options

These options affect how the model is loaded into memory:

| Field | Type | Description |
|-------|------|-------------|
| `numa` | `bool` | Enable NUMA support for multi-socket systems |
| `num_ctx` | `int` | Context window size (number of tokens) |
| `num_batch` | `int` | Batch size for prompt processing |
| `num_gpu` | `int` | Number of GPU layers to offload |
| `main_gpu` | `int` | Primary GPU index for multi-GPU systems |
| `low_vram` | `bool` | Reduce VRAM usage at the cost of performance |
| `f16_kv` | `bool` | Use 16-bit floats for key/value cache |
| `logits_all` | `bool` | Return logits for all tokens |
| `vocab_only` | `bool` | Load vocabulary only |
| `use_mmap` | `bool` | Use memory mapping for model files |
| `use_mlock` | `bool` | Lock model in memory to prevent swapping |
| `embedding_only` | `bool` | Load model for embeddings only |
| `num_thread` | `int` | Number of threads for computation |

### Runtime Options

These options control inference behavior:

| Field | Type | Description |
|-------|------|-------------|
| `num_keep` | `int` | Number of tokens to keep from initial prompt |
| `seed` | `int` | Random seed for reproducibility |
| `num_predict` | `int` | Maximum tokens to generate (-1 for infinite) |
| `top_k` | `int` | Top-K sampling parameter |
| `top_p` | `float` | Nucleus sampling probability threshold |
| `tfs_z` | `float` | Tail-free sampling parameter |
| `typical_p` | `float` | Typical sampling parameter |
| `repeat_last_n` | `int` | Look-back tokens for repetition penalty |
| `temperature` | `float` | Sampling temperature (0.0 to 1.0+) |
| `repeat_penalty` | `float` | Penalty for token repetition |
| `presence_penalty` | `float` | Penalty for token presence |
| `frequency_penalty` | `float` | Penalty based on token frequency |
| `mirostat` | `int` | Mirostat sampling mode (0=disabled, 1=Mirostat, 2=Mirostat 2.0) |
| `mirostat_tau` | `float` | Mirostat target entropy |
| `mirostat_eta` | `float` | Mirostat learning rate |
| `penalize_newline` | `bool` | Penalize newline tokens |
| `stop` | `Sequence[str]` | Stop sequences for generation termination |

### Usage Example

```python
from ollama import Client, Options

client = Client()

# Create Options instance
options = Options(
    temperature=0.7,
    num_ctx=4096,
    top_p=0.9,
    stop=['\n\n', 'END']
)

# Pass to API method
response = client.generate(
    model='llama3.2',
    prompt='Tell me a story',
    options=options
)

# Or use dictionary
response = client.generate(
    model='llama3.2',
    prompt='Tell me a story',
    options={
        'temperature': 0.7,
        'num_ctx': 4096,
        'top_p': 0.9,
        'stop': ['\n\n', 'END']
    }
)
```

The `options` parameter accepts either an `Options` instance or a dictionary mapping field names to values. Dictionary access is supported through the `SubscriptableBaseModel` base class [ollama/_types.py:19-102]().

Sources: [ollama/_types.py:104-138](), [ollama/_client.py:218-220](), [ollama/_client.py:308-309](), [ollama/_client.py:399-400]()

---

## Client Initialization Configuration

### Constructor Parameters

The `BaseClient.__init__` method [ollama/_client.py:80-118]() accepts the following parameters:

```mermaid
graph TB
    subgraph "BaseClient.__init__ Parameters"
        HOST["host: Optional[str]<br/>Default: OLLAMA_HOST env or None"]
        FOLLOW["follow_redirects: bool<br/>Default: True"]
        TIMEOUT["timeout: Any<br/>Default: None (no timeout)"]
        HEADERS["headers: Optional[Mapping[str, str]]<br/>Default: None"]
        KWARGS["**kwargs<br/>Passed to httpx.Client"]
    end
    
    subgraph "Processing"
        PARSE_HOST["_parse_host()"]
        BUILD_HEADERS["Build Headers Dict"]
        API_KEY["Check OLLAMA_API_KEY"]
    end
    
    subgraph "httpx.Client"
        HTTP_CLIENT["httpx.Client or<br/>httpx.AsyncClient"]
    end
    
    HOST --> PARSE_HOST
    HEADERS --> BUILD_HEADERS
    API_KEY --> BUILD_HEADERS
    PARSE_HOST --> HTTP_CLIENT
    BUILD_HEADERS --> HTTP_CLIENT
    FOLLOW --> HTTP_CLIENT
    TIMEOUT --> HTTP_CLIENT
    KWARGS --> HTTP_CLIENT
```

**Client Initialization Parameter Flow**

Sources: [ollama/_client.py:80-118]()

### Host Configuration

The `host` parameter determines the Ollama server address. If not provided, it reads from the `OLLAMA_HOST` environment variable, defaulting to `http://127.0.0.1:11434`.

#### Host Parsing Logic

The `_parse_host` function [ollama/_client.py:1319-1406]() handles various host format inputs:

| Input Format | Parsed Output |
|--------------|---------------|
| `None` or `''` | `http://127.0.0.1:11434` |
| `1.2.3.4` | `http://1.2.3.4:11434` |
| `:56789` | `http://127.0.0.1:56789` |
| `1.2.3.4:56789` | `http://1.2.3.4:56789` |
| `http://1.2.3.4` | `http://1.2.3.4:80` |
| `https://1.2.3.4` | `https://1.2.3.4:443` |
| `example.com` | `http://example.com:11434` |
| `https://example.com:56789/path` | `https://example.com:56789/path` |
| `[::1]` | `http://[::1]:11434` (IPv6) |

The parser automatically:
- Adds `http://` scheme if missing
- Uses port 80 for explicit `http://`, 443 for `https://`, otherwise 11434
- Wraps IPv6 addresses in brackets
- Preserves URL paths
- Defaults hostname to `127.0.0.1` if empty

```python
from ollama import Client

# Environment variable
import os
os.environ['OLLAMA_HOST'] = 'http://localhost:11434'
client = Client()

# Explicit host
client = Client(host='http://192.168.1.100:11434')

# Short format (auto-parsed)
client = Client(host='192.168.1.100:11434')

# With path
client = Client(host='https://api.example.com/ollama')
```

Sources: [ollama/_client.py:113](), [ollama/_client.py:1319-1406]()

### Authentication and Headers

#### Automatic API Key

The client automatically checks the `OLLAMA_API_KEY` environment variable [ollama/_client.py:108-110]() and adds a Bearer token to the `Authorization` header if present:

```python
import os
os.environ['OLLAMA_API_KEY'] = 'your-api-key'

client = Client()
# Authorization header automatically set to: Bearer your-api-key
```

This is required for web integration features like `web_search()` and `web_fetch()` [ollama/_client.py:675-676](), [ollama/_client.py:698-699]().

#### Default Headers

The following headers are set automatically [ollama/_client.py:98-107]():

| Header | Value |
|--------|-------|
| `Content-Type` | `application/json` |
| `Accept` | `application/json` |
| `User-Agent` | `ollama-python/{version} ({machine} {system}) Python/{python_version}` |

#### Custom Headers

Additional headers can be provided via the `headers` parameter. Custom headers are merged with defaults, with custom values taking precedence (keys are case-insensitive):

```python
client = Client(
    headers={
        'X-Custom-Header': 'value',
        'Authorization': 'Bearer custom-token'  # Overrides OLLAMA_API_KEY
    }
)
```

Sources: [ollama/_client.py:87](), [ollama/_client.py:98-110]()

### HTTP Client Configuration

#### Timeout

The `timeout` parameter controls request timeout behavior. It accepts any value supported by `httpx.Timeout` [ollama/_client.py:86]():

```python
# No timeout (default)
client = Client(timeout=None)

# Simple timeout (seconds)
client = Client(timeout=30.0)

# Complex timeout
import httpx
client = Client(timeout=httpx.Timeout(
    connect=5.0,    # Connection timeout
    read=30.0,      # Read timeout
    write=30.0,     # Write timeout
    pool=10.0       # Pool timeout
))
```

#### Follow Redirects

The `follow_redirects` parameter defaults to `True` [ollama/_client.py:85](), [ollama/_client.py:114](). Set to `False` to disable automatic redirect following:

```python
client = Client(follow_redirects=False)
```

#### Additional httpx Parameters

The `**kwargs` parameter [ollama/_client.py:88](), [ollama/_client.py:117]() passes additional arguments directly to the underlying `httpx.Client` or `httpx.AsyncClient`. Common options include:

- `proxy`: HTTP proxy configuration
- `verify`: SSL certificate verification
- `cert`: Client certificate
- `http2`: Enable HTTP/2 support
- `limits`: Connection pool limits

```python
import httpx

client = Client(
    proxy='http://proxy.example.com:8080',
    verify=False,  # Disable SSL verification (not recommended)
    limits=httpx.Limits(max_connections=100)
)
```

Sources: [ollama/_client.py:88](), [ollama/_client.py:112-118]()

---

## Per-Request Configuration

### Keep Alive

The `keep_alive` parameter [ollama/_types.py:157-158]() controls how long a model stays loaded in memory after a request completes. It accepts either a float (seconds) or a duration string.

```python
# Keep model loaded for 5 minutes
response = client.generate(
    model='llama3.2',
    prompt='Hello',
    keep_alive='5m'
)

# Keep model loaded for 3600 seconds (1 hour)
response = client.generate(
    model='llama3.2',
    prompt='Hello',
    keep_alive=3600.0
)

# Unload immediately after request
response = client.generate(
    model='llama3.2',
    prompt='Hello',
    keep_alive=0
)

# Keep model loaded indefinitely
response = client.generate(
    model='llama3.2',
    prompt='Hello',
    keep_alive=-1
)
```

Duration string formats:
- `s` - seconds (e.g., `30s`)
- `m` - minutes (e.g., `5m`)
- `h` - hours (e.g., `2h`)

The `keep_alive` parameter is available on:
- `generate()` [ollama/_client.py:219-220](), [ollama/_client.py:840-841]()
- `chat()` [ollama/_client.py:309-310](), [ollama/_client.py:929-930]()
- `embed()` [ollama/_client.py:400-401](), [ollama/_client.py:1021-1022]()
- `embeddings()` [ollama/_client.py:422-423](), [ollama/_client.py:1043-1044]()

Sources: [ollama/_types.py:157-158](), [ollama/_client.py:219-220](), [ollama/_client.py:309-310]()

### Format Parameter

The `format` parameter [ollama/_types.py:154-155]() controls response structure. It accepts:
- `''` (empty string) - No formatting constraints
- `'json'` - Force JSON output
- JSON schema (dict) - Enforce specific structure

```python
# Simple JSON mode
response = client.generate(
    model='llama3.2',
    prompt='Generate a user profile',
    format='json'
)

# Structured output with schema
from pydantic import BaseModel

class User(BaseModel):
    name: str
    age: int
    email: str

response = client.generate(
    model='llama3.2',
    prompt='Generate a user profile for John',
    format=User.model_json_schema()
)
```

For detailed information on structured outputs, see [Structured Outputs](#4.4).

Sources: [ollama/_types.py:154-155](), [ollama/_client.py:216-217](), [ollama/_client.py:307-308]()

---

## Configuration Precedence

When multiple configuration sources provide the same setting, precedence follows this order (highest to lowest):

```mermaid
graph TD
    REQUEST["Per-Request Parameters<br/>(highest priority)"]
    OPTIONS["Options Class Instance"]
    CLIENT_INIT["Client Initialization"]
    ENV["Environment Variables<br/>(lowest priority)"]
    
    REQUEST --> OPTIONS
    OPTIONS --> CLIENT_INIT
    CLIENT_INIT --> ENV
    ENV --> DEFAULT["Built-in Defaults"]
```

**Configuration Precedence Hierarchy**

### Example Scenarios

```python
import os

# Scenario 1: Environment variable
os.environ['OLLAMA_HOST'] = 'http://server1:11434'
client = Client()  # Uses http://server1:11434

# Scenario 2: Client initialization overrides environment
os.environ['OLLAMA_HOST'] = 'http://server1:11434'
client = Client(host='http://server2:11434')  # Uses http://server2:11434

# Scenario 3: Per-request options
client = Client()
response = client.generate(
    model='llama3.2',
    prompt='Test',
    options={'temperature': 0.8}  # Overrides any client-level settings
)
```

Sources: [ollama/_client.py:80-118](), [ollama/_client.py:272-293]()

---

## Context Manager Support

Both `Client` and `AsyncClient` support context manager protocol for automatic resource cleanup [ollama/_client.py:79]():

```python
# Synchronous
with Client() as client:
    response = client.generate(model='llama3.2', prompt='Hello')
# client.close() called automatically

# Asynchronous
async with AsyncClient() as client:
    response = await client.generate(model='llama3.2', prompt='Hello')
# await client.close() called automatically
```

The `__exit__` [ollama/_client.py:120-121]() and `__aexit__` [ollama/_client.py:123-124]() methods ensure the underlying `httpx.Client` or `httpx.AsyncClient` is properly closed, releasing connection pools and resources.

Sources: [ollama/_client.py:79](), [ollama/_client.py:120-124](), [ollama/_client.py:130-135](), [ollama/_client.py:711-716]()

---

## Configuration Reference Table

### Client-Level Parameters

| Parameter | Type | Default | Description | Reference |
|-----------|------|---------|-------------|-----------|
| `host` | `str` | `OLLAMA_HOST` or `http://127.0.0.1:11434` | Server address | [ollama/_client.py:83]() |
| `follow_redirects` | `bool` | `True` | Follow HTTP redirects | [ollama/_client.py:85]() |
| `timeout` | `Any` | `None` | Request timeout | [ollama/_client.py:86]() |
| `headers` | `Mapping[str, str]` | `None` | Custom HTTP headers | [ollama/_client.py:87]() |
| `**kwargs` | - | - | Additional httpx parameters | [ollama/_client.py:88]() |

### Common Request Parameters

| Parameter | Type | Methods | Description | Reference |
|-----------|------|---------|-------------|-----------|
| `options` | `Options` or `Mapping` | `generate`, `chat`, `embed` | Model runtime options | [ollama/_types.py:151-152]() |
| `keep_alive` | `float` or `str` | `generate`, `chat`, `embed` | Model keep-alive duration | [ollama/_types.py:157-158]() |
| `format` | `str` or `JsonSchemaValue` | `generate`, `chat` | Output format constraint | [ollama/_types.py:154-155]() |
| `stream` | `bool` | Most methods | Enable streaming responses | [ollama/_types.py:146-147]() |

### Environment Variables

| Variable | Purpose | Reference |
|----------|---------|-----------|
| `OLLAMA_HOST` | Default server address | [ollama/_client.py:113]() |
| `OLLAMA_API_KEY` | Authentication token | [ollama/_client.py:108-110]() |

Sources: [ollama/_client.py:80-118](), [ollama/_types.py:104-159]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ollama/_client.py](ollama/_client.py)
- [ollama/_types.py](ollama/_types.py)
- [tests/test_client.py](tests/test_client.py)

</details>



This document covers error handling patterns and best practices in the ollama-python library. It explains the different error types that can occur during API operations, how they are handled internally, and how applications should handle them. For general configuration and client setup, see [Configuration and Options](#5.2). For information about synchronous vs asynchronous patterns, see [Synchronous vs. Asynchronous](#5.1).

## Error Type Hierarchy

The ollama-python library defines two primary custom exception types that extend Python's built-in exception hierarchy:

```mermaid
graph TD
    Exception["Exception<br/>(Built-in)"]
    ConnectionError["ConnectionError<br/>(Built-in)"]
    RequestError["RequestError<br/>(Custom)"]
    ResponseError["ResponseError<br/>(Custom)"]
    
    Exception --> ConnectionError
    Exception --> RequestError  
    Exception --> ResponseError
    
    ConnectionError --> ConnectIssues["Connection failures<br/>Network timeouts<br/>Service unavailable"]
    RequestError --> ValidationIssues["Missing required parameters<br/>Invalid request format"]
    ResponseError --> APIIssues["HTTP status errors<br/>API response errors<br/>Malformed responses"]
```

**Sources:** [ollama/_types.py:569-600]()

## Error Types Reference

| Error Type | Purpose | Common Causes | Status Code |
|------------|---------|---------------|-------------|
| `ConnectionError` | Network-level connection failures | Ollama service not running, network issues, invalid host | N/A |
| `RequestError` | Client-side request validation errors | Missing model parameter, invalid input format | N/A |
| `ResponseError` | Server-side API errors | Model not found, insufficient resources, malformed JSON | HTTP status code |

The `RequestError` class stores the error message in the `error` attribute, while `ResponseError` additionally stores the HTTP `status_code`.

**Sources:** [ollama/_types.py:569-600]()

## Connection Error Handling

Connection errors occur when the client cannot establish a connection to the Ollama service. The library catches `httpx.ConnectError` exceptions and re-raises them as Python's built-in `ConnectionError` with a descriptive message.

```mermaid
graph LR
    ClientRequest["Client Request"] --> HTTPXRequest["httpx.request()"]
    HTTPXRequest --> ConnectCheck{{"Connection<br/>Successful?"}}
    ConnectCheck -->|No| HTTPXConnectError["httpx.ConnectError"]
    ConnectCheck -->|Yes| HTTPResponse["HTTP Response"]
    
    HTTPXConnectError --> ConnectionErrorRaise["raise ConnectionError(<br/>CONNECTION_ERROR_MESSAGE)"]
    
    HTTPResponse --> StatusCheck{{"Status<br/>OK?"}}
    StatusCheck -->|No| HTTPStatusError["httpx.HTTPStatusError"] 
    StatusCheck -->|Yes| SuccessResponse["Success Response"]
    
    HTTPStatusError --> ResponseErrorRaise["raise ResponseError(<br/>response.text, status_code)"]
```

The connection error message provides guidance for users:

```python
CONNECTION_ERROR_MESSAGE = 'Failed to connect to Ollama. Please check that Ollama is downloaded, running and accessible. https://ollama.com/download'
```

**Sources:** [ollama/_client.py:120](), [ollama/_client.py:134-135](), [ollama/_client.py:696-697]()

## Response Error Handling

Response errors occur when the Ollama API returns an HTTP error status or when the response contains an error field. The library implements consistent error handling across both synchronous and asynchronous clients.

### HTTP Status Error Handling

When the HTTP response has a non-2xx status code, `httpx` raises an `HTTPStatusError`, which is caught and converted to a `ResponseError`:

```mermaid
graph TD
    HTTPResponse["HTTP Response"] --> RaiseForStatus["response.raise_for_status()"]
    RaiseForStatus --> StatusCheck{{"Status<br/>2xx?"}}
    StatusCheck -->|Yes| ParseResponse["Parse Response JSON"]
    StatusCheck -->|No| HTTPStatusError["httpx.HTTPStatusError"]
    
    HTTPStatusError --> ExtractText["Extract response.text"]
    ExtractText --> CreateResponseError["ResponseError(<br/>response.text,<br/>response.status_code)"]
    
    ParseResponse --> ResponseObject["Response Object"]
```

The `ResponseError` constructor attempts to parse the error response as JSON and extract the `error` field, falling back to the raw response text if parsing fails.

**Sources:** [ollama/_client.py:132-133](), [ollama/_client.py:694-695](), [ollama/_types.py:586-590]()

### Streaming Response Error Handling

Streaming responses require additional error handling because errors can occur after the initial HTTP response is successful. The library checks each line of the streaming response for error fields:

```mermaid
graph TD
    StreamStart["Start Stream"] --> LineByLine["Read Lines"]
    LineByLine --> ParseJSON["json.loads(line)"]
    ParseJSON --> CheckError{{"part.get('error')?"}}
    CheckError -->|Yes| StreamError["raise ResponseError(err)"]
    CheckError -->|No| CreateObject["Create Response Object"]
    CreateObject --> YieldObject["yield response"]
    YieldObject --> LineByLine
    
    StreamError --> ErrorHandled["Error Handled"]
    YieldObject --> StreamComplete{{"Stream<br/>Complete?"}}
    StreamComplete -->|No| LineByLine
    StreamComplete -->|Yes| StreamEnd["Stream End"]
```

**Sources:** [ollama/_client.py:183-184](), [ollama/_client.py:745-746]()

## Authentication Error Handling

Web operations (`web_search` and `web_fetch`) require authentication and perform explicit validation before making requests:

```python
if not self._client.headers.get('authorization', '').startswith('Bearer '):
    raise ValueError('Authorization header with Bearer token is required for web search')
```

**Sources:** [ollama/_client.py:649-650](), [ollama/_client.py:672-673]()

## Best Practices

### 1. Catch Specific Exception Types

Handle different error types appropriately based on your application's needs:

```python
import ollama

try:
    response = ollama.chat(model='llama2', messages=[...])
except ConnectionError:
    # Handle connection issues - maybe retry or show user-friendly message
    print("Cannot connect to Ollama service. Please ensure it's running.")
except ollama.ResponseError as e:
    # Handle API errors - maybe log error details and show error to user
    print(f"API error: {e.error} (status: {e.status_code})")
except Exception as e:
    # Handle unexpected errors
    print(f"Unexpected error: {e}")
```

### 2. Retry Logic for Connection Errors

Implement retry logic for transient connection issues:

```python
import time
import ollama

def chat_with_retry(model, messages, max_retries=3, delay=1):
    for attempt in range(max_retries):
        try:
            return ollama.chat(model=model, messages=messages)
        except ConnectionError as e:
            if attempt < max_retries - 1:
                time.sleep(delay * (2 ** attempt))  # Exponential backoff
                continue
            raise
```

### 3. Handle Streaming Errors

For streaming operations, errors can occur at any point in the stream:

```python
try:
    for chunk in ollama.chat(model='llama2', messages=[...], stream=True):
        print(chunk['message']['content'], end='')
except ollama.ResponseError as e:
    print(f"\nStreaming error: {e.error}")
except ConnectionError:
    print("\nConnection lost during streaming")
```

### 4. Log Error Details

When handling `ResponseError`, both the error message and status code provide useful debugging information:

```python
import logging

try:
    response = ollama.generate(model='llama2', prompt='Hello')
except ollama.ResponseError as e:
    logging.error(f"Ollama API error: {e.error}, status: {e.status_code}")
    # Handle based on status code
    if e.status_code == 404:
        print("Model not found. Please pull the model first.")
    elif e.status_code >= 500:
        print("Server error. Please try again later.")
```

**Sources:** [ollama/_types.py:595-599]()

## Client Implementation Details

Both `Client` and `AsyncClient` implement identical error handling patterns through their respective `_request_raw` methods. The key difference is that `AsyncClient` uses `await e.response.aread()` to read the response body in async contexts.

The `_request` methods (both sync and async) delegate error handling to `_request_raw` for non-streaming requests, while implementing additional JSON parsing error handling for streaming requests.

**Sources:** [ollama/_client.py:127-136](), [ollama/_client.py:689-697](), [ollama/_client.py:173-185](), [ollama/_client.py:733-747]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [pyproject.toml](pyproject.toml)

</details>



This guide provides technical instructions for contributors who want to develop or modify the Ollama Python client library. It covers environment setup, codebase structure, testing protocols, and the release process.

For information about using the library in your applications, see [Usage Examples](#4).

## Environment Setup

The Ollama Python client library uses Poetry for dependency management and development workflow.

### Prerequisites

- Python 3.8 or higher
- Poetry for dependency management

### Installation Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/ollama/ollama-python.git
   cd ollama-python
   ```

2. Install dependencies with Poetry:
   ```bash
   poetry install
   ```

3. Activate the virtual environment:
   ```bash
   poetry shell
   ```

This will install all required dependencies, including development tools like pytest and ruff.

Sources: [pyproject.toml:1-25]()

## Project Structure

The codebase is organized around several core components that work together to provide a flexible interface to the Ollama API.

### Component Architecture

```mermaid
graph TD
    subgraph "Client Interfaces"
        DirectAPI["Direct API Functions\n(ollama.chat, ollama.generate)"]
        Client["Client Class"]
        AsyncClient["AsyncClient Class"]
    end
    
    subgraph "Core Implementation"
        BaseClient["BaseClient Class"]
        subgraph "Type System"
            RequestTypes["Request Types\n(ChatRequest, GenerateRequest)"]
            ResponseTypes["Response Types\n(ChatResponse, GenerateResponse)"]
            DataModels["Data Models\n(Message, Tool, Image, Options)"]
        end
        Utils["Utility Functions"]
    end

    DirectAPI --> BaseClient
    Client --> BaseClient
    AsyncClient --> BaseClient
    BaseClient --> RequestTypes
    BaseClient --> ResponseTypes
    BaseClient --> DataModels
    BaseClient --> Utils
```

The codebase follows a layered architecture:
1. User-facing interfaces (direct functions, `Client`, and `AsyncClient`)
2. Core implementation (`BaseClient`)
3. Type system (Pydantic models for requests, responses, and data models)
4. Utility functions

Sources: Based on system architecture diagram provided

## Development Workflow

The recommended workflow for contributing to the Ollama Python client:

```mermaid
flowchart LR
    Clone["Clone Repository"] --> Install["poetry install"]
    Install --> Branch["Create Branch"]
    Branch --> Code["Make Code Changes"]
    Code --> Format["ruff format ."]
    Format --> Lint["ruff check ."]
    Lint --> Test["pytest"]
    Test --> Commit["Commit Changes"]
    Commit --> Push["Create Pull Request"]
```

### Code Formatting and Linting

The project uses ruff for both formatting and linting:

Format code:
```bash
poetry run ruff format .
```

Lint code:
```bash
poetry run ruff check .
```

Sources: [pyproject.toml:30-49]()

## Testing

The project uses pytest and several pytest plugins for comprehensive testing.

### Running Tests

Run all tests:
```bash
poetry run pytest
```

Run tests with coverage reporting:
```bash
poetry run pytest --cov=ollama
```

Run a specific test file:
```bash
poetry run pytest tests/test_specific_file.py
```

### Test Architecture

```mermaid
graph TD
    subgraph "Test Framework Components"
        PyTest["pytest"]
        PyTestAsync["pytest-asyncio"]
        PyTestCov["pytest-cov"]
        PyTestHttp["pytest-httpserver"]
    end
    
    subgraph "Test Categories"
        ClientTests["Client Tests"]
        AsyncClientTests["AsyncClient Tests"]
        DirectAPITests["Direct API Tests"]
        TypeTests["Type System Tests"]
        UtilTests["Utility Function Tests"]
    end
    
    subgraph "Mock Infrastructure"
        MockOllamaServer["Mock Ollama Server\n(pytest-httpserver)"]
        RequestHandlers["HTTP Request Handlers"]
        ResponseMocks["Response Mocks"]
    end

    ClientTests --> PyTest
    ClientTests --> MockOllamaServer
    AsyncClientTests --> PyTest
    AsyncClientTests --> PyTestAsync
    AsyncClientTests --> MockOllamaServer
    DirectAPITests --> PyTest
    DirectAPITests --> MockOllamaServer
    TypeTests --> PyTest
    UtilTests --> PyTest
    
    MockOllamaServer --> PyTestHttp
    MockOllamaServer --> RequestHandlers
    MockOllamaServer --> ResponseMocks
```

### Writing Tests

When writing tests:

1. Use pytest fixtures for test setup and teardown
2. Mock the Ollama API server using pytest-httpserver
3. Test both synchronous and asynchronous interfaces
4. Verify request formats and response handling
5. Test both streaming and non-streaming responses
6. Include edge cases and error handling tests

Sources: [pyproject.toml:20-24](), [pyproject.toml:50-51]()

## Release Process

The release process is automated via GitHub Actions and triggered when a new GitHub release is created.

### Release Workflow

```mermaid
flowchart LR
    CreateTag["Create Git Tag\n(v1.2.3)"] --> CreateRelease["Create GitHub Release"]
    CreateRelease --> WorkflowTrigger["Trigger publish.yaml\nworkflow"]
    WorkflowTrigger --> SetVersion["Set Version\npoetry version ${GITHUB_REF_NAME#v}"]
    SetVersion --> Build["Build Package\npoetry build"]
    Build --> Publish["Publish to PyPI\npypa/gh-action-pypi-publish"]
    Publish --> Upload["Upload Artifacts\ngh release upload"]
```

### Creating a Release

1. Ensure all tests pass on the main branch
2. Create a new tag following semantic versioning (e.g., `v0.1.0`)
3. Create a GitHub release using that tag
4. The GitHub Actions workflow will automatically:
   - Set package version from tag (removing 'v' prefix)
   - Build the package with Poetry
   - Publish to PyPI
   - Upload artifacts to the GitHub release

Sources: [.github/workflows/publish.yaml:1-29]()

## Dependencies

### Core Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| Python | ≥3.8 | Language runtime |
| httpx | ≥0.27,<0.29 | HTTP client for API communication |
| pydantic | ≥2.9.0 | Data validation and serialization |

### Development Dependencies

| Dependency | Purpose |
|------------|---------|
| pytest | Testing framework |
| pytest-asyncio | Testing asynchronous code |
| pytest-cov | Code coverage measurement |
| pytest-httpserver | Mock HTTP server for testing |
| ruff | Code linting and formatting |

Sources: [pyproject.toml:11-24](), [poetry.lock:1-680]()

## Code Style Guidelines

The project uses ruff for enforcing code style and quality standards.

### Style Configuration

| Setting | Value |
|---------|-------|
| Line length | 999 (effectively unlimited) |
| Indentation | 2 spaces |
| Quote style | Single quotes |
| Import sorting | Enabled |

### Enabled Linting Rules

- E: pycodestyle errors
- F: pyflakes (Python syntax errors)
- B: bugbear (likely bugs)
- I: sort imports
- RUF022: sort `__all__`

Sources: [pyproject.toml:30-49]()

## Contributing Best Practices

1. **Single Responsibility**: Keep changes focused on a single issue or feature
2. **Test Coverage**: Add tests for new functionality and bug fixes
3. **Documentation**: Update docstrings and examples when changing behavior
4. **Backward Compatibility**: Maintain compatibility when possible, or clearly document breaking changes
5. **Type Hints**: Use proper type annotations throughout the codebase
6. **Commit Messages**: Write clear and descriptive commit messages

Following these guidelines will help maintain the quality and reliability of the Ollama Python client library.

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/multimodal-generate.py](examples/multimodal-generate.py)
- [ollama/__init__.py](ollama/__init__.py)
- [ollama/_client.py](ollama/_client.py)
- [ollama/_types.py](ollama/_types.py)
- [ollama/_utils.py](ollama/_utils.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This document describes the organization of the ollama-python codebase, including the module hierarchy, architectural patterns, and how different components interact. For information about the testing infrastructure specifically, see [Testing](#6.2). For details on build configuration and dependencies, see [Dependencies and Build System](#6.4).

## Purpose and Scope

The ollama-python project is structured as a standard Python package with a clear separation between the public API, implementation details, type definitions, and utilities. The structure emphasizes maintainability through modular design and type safety through comprehensive Pydantic models.

## Directory Structure

The repository follows a conventional Python project layout:

```
ollama-python/
├── ollama/              # Core library package
│   ├── __init__.py      # Public API exports
│   ├── _client.py       # Client implementations
│   ├── _types.py        # Pydantic type definitions
│   └── _utils.py        # Utility functions
├── tests/               # Test suite
├── examples/            # 40+ demonstration scripts
├── .github/             # CI/CD workflows
└── pyproject.toml       # Project configuration
```

**Sources:** [ollama/__init__.py:1-60](), [ollama/_client.py:1-1671](), [ollama/_types.py:1-631](), [ollama/_utils.py:1-91]()

## Core Module Organization

### Module Dependency Graph

```mermaid
graph TB
    subgraph "Public Interface"
        INIT["ollama/__init__.py<br/>Public API Layer"]
    end
    
    subgraph "Implementation"
        CLIENT["ollama/_client.py<br/>Client & AsyncClient"]
        TYPES["ollama/_types.py<br/>Pydantic Models"]
        UTILS["ollama/_utils.py<br/>convert_function_to_tool"]
    end
    
    subgraph "External Dependencies"
        HTTPX["httpx"]
        PYDANTIC["pydantic"]
    end
    
    INIT -->|"imports Client, AsyncClient"| CLIENT
    INIT -->|"imports all response/request types"| TYPES
    
    CLIENT -->|"imports all request/response types"| TYPES
    CLIENT -->|"imports convert_function_to_tool"| UTILS
    
    CLIENT -->|"uses httpx.Client"| HTTPX
    CLIENT -->|"uses httpx.AsyncClient"| HTTPX
    
    TYPES -->|"extends BaseModel"| PYDANTIC
    UTILS -->|"creates dynamic models"| PYDANTIC
```

**Sources:** [ollama/__init__.py:1-60](), [ollama/_client.py:1-44](), [ollama/_utils.py:1-11]()

### ollama/__init__.py - Public API Layer

The `__init__.py` module serves as the public interface, providing two interaction patterns:

1. **Module-level convenience functions** - Direct function calls for quick usage
2. **Explicit client classes** - `Client` and `AsyncClient` for control and configuration

| Export Category | Symbols | Purpose |
|-----------------|---------|---------|
| Client Classes | `Client`, `AsyncClient` | Instantiable HTTP clients |
| Response Types | `GenerateResponse`, `ChatResponse`, `EmbedResponse`, `ListResponse`, etc. | Pydantic models for API responses |
| Request Components | `Message`, `Tool`, `Image`, `Options` | Building blocks for requests |
| Error Types | `RequestError`, `ResponseError` | Exception classes |
| Status Types | `StatusResponse`, `ProgressResponse`, `ProcessResponse`, `ShowResponse` | Operation status responses |
| Web Integration | `WebSearchResponse`, `WebFetchResponse` | Web search/fetch functionality |

The module creates a singleton `_client` instance and exports its methods as module-level functions:

```python
_client = Client()  # Singleton instance

generate = _client.generate
chat = _client.chat
embed = _client.embed
# ... etc
```

This design allows users to write:
- `ollama.chat(...)` for convenience
- `ollama.Client().chat(...)` for explicit control

**Sources:** [ollama/__init__.py:1-60]()

### ollama/_client.py - Client Implementation

This is the core implementation module containing three classes arranged in an inheritance hierarchy:

```mermaid
graph TD
    BASE["BaseClient<br/>contextlib.AbstractContextManager<br/>contextlib.AbstractAsyncContextManager"]
    CLIENT["Client<br/>Synchronous Operations"]
    ASYNC["AsyncClient<br/>Asynchronous Operations"]
    
    BASE -->|"inherits"| CLIENT
    BASE -->|"inherits"| ASYNC
    
    BASE_INIT["__init__(client, host, **kwargs)<br/>- Parse OLLAMA_HOST<br/>- Set headers<br/>- Handle OLLAMA_API_KEY<br/>- Create httpx client"]
    BASE_EXIT["__exit__ / __aexit__<br/>Context manager support"]
    
    CLIENT_REQ["_request(cls, *args, **kwargs)<br/>- Sync HTTP calls<br/>- Stream handling<br/>- JSON parsing"]
    CLIENT_METHODS["generate(), chat(), embed()<br/>pull(), push(), create()<br/>list(), delete(), copy()<br/>show(), ps()<br/>web_search(), web_fetch()"]
    
    ASYNC_REQ["_request(cls, *args, **kwargs)<br/>- Async HTTP calls<br/>- Async stream handling<br/>- JSON parsing"]
    ASYNC_METHODS["async generate(), async chat()<br/>async embed(), async pull()<br/>async create(), etc."]
    
    BASE -.->|"defines"| BASE_INIT
    BASE -.->|"defines"| BASE_EXIT
    
    CLIENT -.->|"implements"| CLIENT_REQ
    CLIENT -.->|"provides"| CLIENT_METHODS
    
    ASYNC -.->|"implements"| ASYNC_REQ
    ASYNC -.->|"provides"| ASYNC_METHODS
```

**Sources:** [ollama/_client.py:79-125](), [ollama/_client.py:130-709](), [ollama/_client.py:711-1290]()

#### BaseClient - Common Configuration

The `BaseClient` class handles initialization logic shared by both sync and async clients:

| Responsibility | Implementation | Line Reference |
|----------------|----------------|----------------|
| Host parsing | `_parse_host()` function | [ollama/_client.py:113]() |
| Header setup | Default `Content-Type`, `Accept`, `User-Agent` | [ollama/_client.py:98-107]() |
| API key handling | Read `OLLAMA_API_KEY` env var, set `Authorization` header | [ollama/_client.py:108-110]() |
| HTTP client creation | Delegate to `httpx.Client` or `httpx.AsyncClient` | [ollama/_client.py:112-118]() |
| Context manager support | `__exit__` and `__aexit__` methods | [ollama/_client.py:120-124]() |

**Sources:** [ollama/_client.py:79-125]()

#### Client - Synchronous Implementation

The `Client` class provides synchronous HTTP operations:

**Core Infrastructure Methods:**
- `_request_raw()` - Direct HTTP requests with error handling [ollama/_client.py:137-145]()
- `_request()` - Typed requests with streaming support [ollama/_client.py:174-199]()

**API Methods** (17 total):
- Model inference: `generate()`, `chat()`, `embed()`, `embeddings()` [ollama/_client.py:243-437]()
- Model management: `pull()`, `push()`, `create()`, `create_blob()`, `list()`, `delete()`, `copy()`, `show()`, `ps()` [ollama/_client.py:457-660]()
- Web integration: `web_search()`, `web_fetch()` [ollama/_client.py:662-708]()

**Sources:** [ollama/_client.py:130-709]()

#### AsyncClient - Asynchronous Implementation

The `AsyncClient` mirrors `Client` but uses async/await patterns:

**Key Differences:**
- Uses `httpx.AsyncClient` instead of `httpx.Client` [ollama/_client.py:713]()
- All public methods are `async def` [ollama/_client.py:822-1289]()
- Returns `AsyncIterator` for streaming instead of `Iterator` [ollama/_client.py:744]()
- Uses `anyio.open_file()` for async file operations in `create_blob()` [ollama/_client.py:1221]()

**Sources:** [ollama/_client.py:711-1290]()

### ollama/_types.py - Type System

This module defines the complete type system using Pydantic models. The type hierarchy is organized around four main categories:

```mermaid
graph TD
    subgraph "Base Types"
        BASE_MODEL["SubscriptableBaseModel<br/>Dict-like access + Pydantic"]
        BASE_REQ["BaseRequest<br/>model: str"]
        BASE_STREAM["BaseStreamableRequest<br/>+ stream: bool"]
        BASE_GEN["BaseGenerateRequest<br/>+ options, format, keep_alive"]
        BASE_RESP["BaseGenerateResponse<br/>duration, token counts"]
    end
    
    subgraph "Request Types"
        GEN_REQ["GenerateRequest<br/>prompt, system, images, etc."]
        CHAT_REQ["ChatRequest<br/>messages, tools"]
        EMBED_REQ["EmbedRequest<br/>input, truncate"]
        PULL_REQ["PullRequest<br/>insecure"]
        CREATE_REQ["CreateRequest<br/>from_, files, parameters"]
    end
    
    subgraph "Response Types"
        GEN_RESP["GenerateResponse<br/>response, context"]
        CHAT_RESP["ChatResponse<br/>message"]
        EMBED_RESP["EmbedResponse<br/>embeddings"]
        LIST_RESP["ListResponse<br/>models[]"]
        SHOW_RESP["ShowResponse<br/>modelfile, parameters"]
    end
    
    subgraph "Component Types"
        MESSAGE["Message<br/>role, content, tool_calls"]
        TOOL["Tool<br/>Function with Parameters"]
        IMAGE["Image<br/>base64 encoder"]
        OPTIONS["Options<br/>Model parameters"]
    end
    
    BASE_MODEL --> BASE_REQ
    BASE_REQ --> BASE_STREAM
    BASE_STREAM --> BASE_GEN
    
    BASE_GEN --> GEN_REQ
    BASE_GEN --> CHAT_REQ
    BASE_REQ --> EMBED_REQ
    BASE_STREAM --> PULL_REQ
    BASE_STREAM --> CREATE_REQ
    
    BASE_MODEL --> BASE_RESP
    BASE_RESP --> GEN_RESP
    BASE_RESP --> CHAT_RESP
    BASE_RESP --> EMBED_RESP
    BASE_MODEL --> LIST_RESP
    BASE_MODEL --> SHOW_RESP
    
    BASE_MODEL --> MESSAGE
    BASE_MODEL --> TOOL
    BASE_MODEL --> IMAGE
    BASE_MODEL --> OPTIONS
```

**Sources:** [ollama/_types.py:19-631]()

#### SubscriptableBaseModel - Base Class

The foundation of the type system extends `pydantic.BaseModel` with dictionary-like access:

| Method | Purpose | Example Usage |
|--------|---------|---------------|
| `__getitem__(key)` | Dictionary-style access | `msg['role']` returns `'user'` |
| `__setitem__(key, value)` | Dictionary-style assignment | `msg['content'] = 'hello'` |
| `__contains__(key)` | Membership testing | `'role' in msg` returns `True` |
| `get(key, default)` | Safe access with default | `msg.get('nonexistent', 'default')` |

This design allows Pydantic models to be used like dictionaries while maintaining type safety and validation.

**Sources:** [ollama/_types.py:19-102]()

#### Request Models

Request models inherit from base classes that provide common fields:

| Base Class | Adds Fields | Used By |
|------------|-------------|---------|
| `BaseRequest` | `model: str` | All request types |
| `BaseStreamableRequest` | `+ stream: bool` | Streaming operations |
| `BaseGenerateRequest` | `+ options, format, keep_alive` | Generation/chat requests |

**Key Request Types:**

**`GenerateRequest`** [ollama/_types.py:189-218]()
- Fields: `prompt`, `suffix`, `system`, `template`, `context`, `raw`, `images`, `think`, `logprobs`, `top_logprobs`
- Used by: `Client.generate()`, `AsyncClient.generate()`

**`ChatRequest`** [ollama/_types.py:366-390]()
- Fields: `messages`, `tools`, `think`, `logprobs`, `top_logprobs`
- Special serialization: Renames `defs` to `$defs` for JSON schema compatibility [ollama/_types.py:367-374]()

**`EmbedRequest`** [ollama/_types.py:404-418]()
- Fields: `input`, `truncate`, `dimensions`
- Supports both single strings and sequences

**Sources:** [ollama/_types.py:140-486]()

#### Response Models

Response models provide structured access to API results:

**`GenerateResponse`** [ollama/_types.py:265-281]()
- Fields: `response` (generated text), `thinking` (reasoning), `context` (token history), `logprobs`
- Inherits timing/metrics from `BaseGenerateResponse`

**`ChatResponse`** [ollama/_types.py:392-402]()
- Fields: `message` (contains role, content, tool_calls), `logprobs`
- The `message.tool_calls` field contains LLM function call requests

**`ListResponse`** [ollama/_types.py:497-506]()
- Contains `models` sequence with metadata: `model`, `modified_at`, `digest`, `size`, `details`

**Sources:** [ollama/_types.py:220-573]()

#### Component Types

**`Message`** [ollama/_types.py:283-335]()
- Core fields: `role`, `content`, `thinking`, `images`
- Tool integration: `tool_name`, `tool_calls` (with nested `ToolCall.Function` structure)
- Supports multimodal input via `images` field

**`Tool`** [ollama/_types.py:337-364]()
- Structure: `type: 'function'`, `function: Tool.Function`
- Function contains: `name`, `description`, `parameters: Tool.Function.Parameters`
- Parameters follow JSON Schema format with `type`, `properties`, `required`

**`Image`** [ollama/_types.py:161-186]()
- Accepts: file path (str/Path), raw bytes, or base64 string
- Custom serializer: Automatically converts to base64 for API [ollama/_types.py:164-186]()

**`Options`** [ollama/_types.py:104-138]()
- Contains 27 model parameters split into:
  - Load-time options: `numa`, `num_ctx`, `num_batch`, `num_gpu`, etc.
  - Runtime options: `temperature`, `top_k`, `top_p`, `seed`, `stop`, etc.

**Sources:** [ollama/_types.py:104-364]()

### ollama/_utils.py - Utility Functions

This module provides the `convert_function_to_tool()` function, which enables automatic conversion of Python functions to Ollama Tool schemas:

```mermaid
graph LR
    INPUT["Python Function<br/>with type hints<br/>+ Google-style docstring"]
    PARSE["_parse_docstring()<br/>Extract description<br/>Parse Args section"]
    SCHEMA["Pydantic Schema<br/>type, properties, required"]
    TOOL["Tool Object<br/>name, description, parameters"]
    
    INPUT -->|"inspect.getdoc()"| PARSE
    INPUT -->|"inspect.signature()"| SCHEMA
    PARSE -->|"docstring metadata"| TOOL
    SCHEMA -->|"type information"| TOOL
```

**Function: `convert_function_to_tool(func: Callable) -> Tool`** [ollama/_utils.py:56-90]()

**Process:**
1. Parse docstring using `_parse_docstring()` [ollama/_utils.py:13-53]()
2. Create dynamic Pydantic model from function signature [ollama/_utils.py:59-67]()
3. Extract JSON schema from model [ollama/_utils.py:59-67]()
4. Merge schema with docstring metadata [ollama/_utils.py:69-79]()
5. Build `Tool` object with complete specification [ollama/_utils.py:81-90]()

**Docstring Parsing:**
- Supports Google-style docstrings [ollama/_client.py:349]()
- Extracts function description (before "Args:")
- Parses argument descriptions from "Args:" section
- Handles multi-line descriptions
- Supports both `arg_name (type): description` and `arg_name: description` formats [ollama/_utils.py:34-51]()

**Type Mapping:**
- Uses function type hints for parameter types
- Defaults to `string` if type annotation is missing [ollama/_utils.py:63]()
- Handles `Optional` types by removing from required list [ollama/_utils.py:72-74]()
- Supports complex types via Pydantic's schema generation

**Sources:** [ollama/_utils.py:1-91](), [tests/test_utils.py:1-259]()

## Architectural Patterns

### Inheritance-Based Client Design

The client architecture uses a three-tier inheritance pattern:

```mermaid
graph TD
    ABC1["contextlib.AbstractContextManager"]
    ABC2["contextlib.AbstractAsyncContextManager"]
    
    BASE["BaseClient<br/>━━━━━━━━━━━━━━<br/>Shared initialization:<br/>• _parse_host()<br/>• header setup<br/>• API key handling<br/>• httpx client creation"]
    
    SYNC["Client<br/>━━━━━━━━━━━━━━<br/>Synchronous:<br/>• httpx.Client<br/>• Iterator[T]<br/>• def methods"]
    
    ASYNC["AsyncClient<br/>━━━━━━━━━━━━━━<br/>Asynchronous:<br/>• httpx.AsyncClient<br/>• AsyncIterator[T]<br/>• async def methods"]
    
    ABC1 --> BASE
    ABC2 --> BASE
    BASE --> SYNC
    BASE --> ASYNC
    
    SYNC -.->|"17 public methods"| SYNC_API["generate(), chat(), embed()<br/>pull(), push(), create()<br/>list(), delete(), copy()<br/>show(), ps()<br/>web_search(), web_fetch()"]
    
    ASYNC -.->|"17 async methods"| ASYNC_API["async generate(), async chat()<br/>async embed(), async pull()<br/>async create(), async list()<br/>async show(), async ps()<br/>async web_search(), etc."]
```

**Benefits:**
- Code reuse: Configuration logic centralized in `BaseClient`
- Type safety: Overloads distinguish streaming vs non-streaming [ollama/_client.py:147-172]()
- Flexibility: Users choose sync vs async based on application needs
- Consistency: Same API surface for both client types

**Sources:** [ollama/_client.py:79-1290]()

### Pydantic-Based Type System

The type system leverages Pydantic for validation and serialization:

```mermaid
graph TB
    subgraph "User Input"
        USER_DICT["Python dict"]
        USER_FUNC["Python function"]
        USER_BYTES["bytes/Path"]
    end
    
    subgraph "Validation Layer"
        VALIDATE["model_validate()<br/>JSON → Pydantic"]
        CONVERT["convert_function_to_tool()<br/>Function → Tool"]
        IMAGE_SER["Image.serialize_model()<br/>Path → base64"]
    end
    
    subgraph "Core Models"
        REQUEST["Request Models<br/>GenerateRequest<br/>ChatRequest<br/>EmbedRequest"]
        RESPONSE["Response Models<br/>GenerateResponse<br/>ChatResponse<br/>EmbedResponse"]
        COMPONENTS["Component Models<br/>Message, Tool<br/>Image, Options"]
    end
    
    subgraph "Serialization Layer"
        DUMP["model_dump()<br/>Pydantic → JSON"]
        CUSTOM["Custom Serializers<br/>$defs handling<br/>from_ → from"]
    end
    
    subgraph "HTTP Layer"
        HTTP_OUT["JSON Request Body"]
        HTTP_IN["JSON Response Body"]
    end
    
    USER_DICT --> VALIDATE
    USER_FUNC --> CONVERT
    USER_BYTES --> IMAGE_SER
    
    VALIDATE --> REQUEST
    CONVERT --> COMPONENTS
    IMAGE_SER --> COMPONENTS
    
    REQUEST --> COMPONENTS
    
    REQUEST --> DUMP
    DUMP --> CUSTOM
    CUSTOM --> HTTP_OUT
    
    HTTP_IN --> VALIDATE
    VALIDATE --> RESPONSE
```

**Key Features:**

1. **Dictionary-like access**: `SubscriptableBaseModel` enables both attribute and dict-style access [ollama/_types.py:19-102]()
2. **Automatic validation**: Pydantic validates types on construction
3. **Custom serialization**: Handles Python-to-JSON naming differences [ollama/_types.py:367-374](), [ollama/_types.py:467-472]()
4. **Image handling**: Automatic base64 encoding [ollama/_types.py:164-186]()
5. **Type coercion**: `Union` types for flexible input (e.g., `str | Sequence[str]`)

**Sources:** [ollama/_types.py:1-631]()

### Request/Response Flow Pattern

The library uses a consistent pattern for all API operations:

```mermaid
sequenceDiagram
    participant User
    participant PublicAPI as "Public API<br/>(ollama.chat)"
    participant Client as "Client._request()"
    participant Request as "ChatRequest"
    participant HTTP as "httpx"
    participant Response as "ChatResponse"
    
    User->>PublicAPI: chat(model, messages, tools)
    PublicAPI->>Client: delegate to _client.chat()
    
    Client->>Request: ChatRequest(model, messages, tools)
    Request->>Request: model_dump(exclude_none=True)
    Request->>Client: JSON dict
    
    Client->>HTTP: POST /api/chat {json}
    HTTP-->>Client: HTTP response (200 OK)
    
    Client->>Client: r.json()
    Client->>Response: ChatResponse(**json_data)
    Response->>Response: Pydantic validation
    Response-->>Client: validated ChatResponse
    
    Client-->>PublicAPI: ChatResponse object
    PublicAPI-->>User: ChatResponse object
```

**Flow Steps:**

1. **User calls public API**: Either module function or client method
2. **Build request model**: Instantiate Pydantic request type (e.g., `ChatRequest`) [ollama/_client.py:379-390]()
3. **Serialize to JSON**: Call `model_dump(exclude_none=True)` [ollama/_client.py:390]()
4. **HTTP request**: Use `httpx` to POST/GET with JSON body [ollama/_client.py:137-145]()
5. **Parse response**: Extract JSON from HTTP response [ollama/_client.py:199]()
6. **Validate response**: Construct Pydantic response type (e.g., `ChatResponse`) [ollama/_client.py:199]()
7. **Return typed object**: User receives validated, type-safe response

**Streaming Variant** [ollama/_client.py:181-197]():
- Uses `httpx.stream()` context manager
- Yields line-by-line
- Each line is parsed as JSON and validated into response type

**Sources:** [ollama/_client.py:137-199](), [ollama/_client.py:375-392]()

## File Organization Rationale

### Private vs Public Modules

The library uses underscore prefixes to distinguish implementation from interface:

| Module Type | Prefix | Examples | Purpose |
|-------------|--------|----------|---------|
| Public Interface | None | `__init__.py` | What users import |
| Implementation | `_` | `_client.py`, `_types.py`, `_utils.py` | Internal details |

**Rationale:**
- Users import from `ollama` package: `from ollama import Client, chat, Message`
- Implementation details in `_client.py` are not part of public API contract
- Type definitions in `_types.py` are re-exported through `__init__.py` [ollama/__init__.py:1-42]()
- Utilities in `_utils.py` are used internally but not exposed (except indirectly via function-to-tool conversion)

**Sources:** [ollama/__init__.py:1-60]()

### Module Size and Scope

| Module | Lines | Classes | Functions | Responsibility |
|--------|-------|---------|-----------|----------------|
| `_client.py` | ~1671 | 3 | ~35 public methods | HTTP client implementation |
| `_types.py` | ~631 | ~30 | 0 | Type definitions and validation |
| `__init__.py` | ~60 | 0 | 15 (delegates) | Public API exports |
| `_utils.py` | ~91 | 0 | 2 | Function-to-tool conversion |

**Design principles:**
- **Single responsibility**: Each module has one clear purpose
- **Type separation**: All Pydantic models in one module for easy import
- **Client completeness**: Both sync and async in same module to share patterns
- **Minimal utilities**: Only essential helpers, not a "utils dumping ground"

**Sources:** [ollama/_client.py:1-1671](), [ollama/_types.py:1-631](), [ollama/__init__.py:1-60](), [ollama/_utils.py:1-91]()

## Test and Example Organization

### Test Structure

Tests are organized by the component they validate:

```
tests/
├── test_utils.py           # Tests for _utils.py
├── test_type_serialization.py  # Tests for _types.py
└── test_client.py          # Tests for _client.py (inferred)
```

The `test_utils.py` file comprehensively tests `convert_function_to_tool()`:

| Test Function | Validates | Lines |
|---------------|-----------|-------|
| `test_function_to_tool_conversion()` | Basic conversion with required/optional args | [tests/test_utils.py:8-28]() |
| `test_function_with_no_args()` | Empty parameter list | [tests/test_utils.py:31-44]() |
| `test_function_with_all_types()` | Type mapping for all Python types | [tests/test_utils.py:47-113]() |
| `test_function_docstring_parsing()` | Multi-line docstring handling | [tests/test_utils.py:116-137]() |
| `test_skewed_docstring_parsing()` | Edge cases in arg format | [tests/test_utils.py:140-157]() |
| `test_function_with_no_docstring()` | Missing documentation | [tests/test_utils.py:160-171]() |
| `test_function_with_only_description()` | No Args section | [tests/test_utils.py:174-200]() |
| `test_function_with_yields()` | Generator functions | [tests/test_utils.py:203-219]() |
| `test_function_with_no_types()` | Untyped parameters | [tests/test_utils.py:222-230]() |
| `test_function_with_parentheses()` | Special characters in docs | [tests/test_utils.py:233-258]() |

**Sources:** [tests/test_utils.py:1-259]()

### Example Structure

The `examples/` directory contains 40+ demonstration scripts organized by feature:

**Basic operations:** `chat.py`, `generate.py`, `embed.py`, `list.py`  
**Streaming:** `chat-stream.py`, `generate-stream.py`  
**Async patterns:** `async-chat.py`, `async-generate.py`, `async-tools.py`  
**Advanced features:** `tools.py`, `multimodal-chat.py`, `structured-outputs.py`, `thinking.py`  
**Model management:** `pull.py`, `push.py`, `create.py`, `show.py`  
**Web integration:** `web-search.py`, `web-search-mcp.py`  

Example naming convention: `<feature>[-<variant>].py`

Example from multimodal demonstration [examples/multimodal-generate.py:1-27]():
```python
from ollama import generate

# Fetch xkcd comic
raw = httpx.get(comic.json().get('img'))

# Generate explanation with image
for response in generate('llava', 'explain this comic:', 
                        images=[raw.content], stream=True):
    print(response['response'], end='', flush=True)
```

**Sources:** [examples/multimodal-generate.py:1-27]()

## Configuration and Metadata

### Project Configuration (pyproject.toml)

The `pyproject.toml` file centralizes all project configuration:

**Build system:** Uses `hatchling` as build backend  
**Dependencies:** Core requirements are `httpx` and `pydantic`  
**Tool configuration:** Settings for `ruff` (linting), `hatch` (environments), and `pytest`  
**Package metadata:** Name, version, description, authors, license, URLs  

For complete details on dependencies and build configuration, see [Dependencies and Build System](#6.4).

### Version Management

Version is extracted at runtime in `_client.py`:

```python
from importlib import metadata

try:
  __version__ = metadata.version('ollama')
except metadata.PackageNotFoundError:
  __version__ = '0.0.0'
```

This version is included in the `User-Agent` header for all HTTP requests [ollama/_client.py:104]().

**Sources:** [ollama/_client.py:36-41](), [ollama/_client.py:104]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [examples/multimodal-generate.py](examples/multimodal-generate.py)
- [ollama/_utils.py](ollama/_utils.py)
- [tests/test_client.py](tests/test_client.py)
- [tests/test_type_serialization.py](tests/test_type_serialization.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This document covers the test suite for the ollama-python library, including test organization, frameworks used, and guidelines for contributing new tests. The testing approach focuses on comprehensive coverage of client functionality, type system validation, and utility function behavior through unit tests and integration tests with mocked HTTP responses.

For information about the build and release process that includes test execution, see [Build and Release Process](#6.3).

## Test Structure and Organization

The test suite is organized into three main categories that mirror the library's core components:

```mermaid
graph TB
    subgraph "Test Organization"
        TestClient["tests/test_client.py<br/>Client & AsyncClient Tests"]
        TestTypes["tests/test_type_serialization.py<br/>Type System Tests"]
        TestUtils["tests/test_utils.py<br/>Utility Function Tests"]
    end
    
    subgraph "Source Code Under Test"
        SourceClient["ollama/_client.py<br/>Client, AsyncClient, BaseClient"]
        SourceTypes["ollama/_types.py<br/>Request/Response Types, Image"]
        SourceUtils["ollama/_utils.py<br/>convert_function_to_tool"]
    end
    
    subgraph "Test Infrastructure"
        PyTest["pytest<br/>Test Runner"]
        HttpServer["pytest-httpserver<br/>HTTP Mocking"]
        Anyio["anyio<br/>Async Test Support"]
    end
    
    TestClient --> SourceClient
    TestTypes --> SourceTypes
    TestUtils --> SourceUtils
    
    TestClient --> HttpServer
    TestClient --> Anyio
    TestTypes --> PyTest
    TestUtils --> PyTest
    
    style TestClient fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style TestTypes fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style TestUtils fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
```

**Sources:** [tests/test_client.py:1-1962](), [tests/test_type_serialization.py:1-95](), [tests/test_utils.py:1-259](), [ollama/_utils.py:1-91]()

## Testing Frameworks and Dependencies

The test suite uses several key frameworks and tools:

| Component | Purpose | Usage in Tests |
|-----------|---------|----------------|
| `pytest` | Primary test runner and framework | Test discovery, fixtures, parametrization |
| `pytest-httpserver` | HTTP server mocking | Mock Ollama API endpoints |
| `httpx` | HTTP client library | Underlying client being tested |
| `anyio` | Async framework support | Enable async/await testing |
| `pydantic` | Data validation | Test response format validation |

**Sources:** [tests/test_client.py:9-16]()

## Client Testing Architecture

The client tests use a sophisticated mocking strategy to test HTTP interactions without requiring a running Ollama server:

```mermaid
graph LR
    subgraph "Test Environment"
        TestFunc["test_client_chat()"]
        HttpServer["HTTPServer<br/>pytest_httpserver"]
        ClientInstance["Client(httpserver.url_for('/'))"]
    end
    
    subgraph "HTTP Mocking Flow"
        ExpectRequest["httpserver.expect_ordered_request()<br/>'/api/chat', method='POST'"]
        MockResponse["respond_with_json()<br/>Predefined Response"]
        ActualCall["client.chat()<br/>Real Method Call"]
    end
    
    subgraph "Validation"
        AssertResponse["assert response['model'] == 'dummy'<br/>Response Validation"]
    end
    
    TestFunc --> HttpServer
    HttpServer --> ExpectRequest
    ExpectRequest --> MockResponse
    TestFunc --> ClientInstance
    ClientInstance --> ActualCall
    ActualCall --> MockResponse
    ActualCall --> AssertResponse
    
    style ExpectRequest fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style ActualCall fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
```

**Sources:** [tests/test_client.py:37-62](), [tests/test_client.py:24-35]()

### Test Categories

#### Synchronous Client Tests

The synchronous client tests cover all major API operations:

- **Chat Operations**: Basic chat, streaming chat, image inputs, JSON/Pydantic format responses
- **Generate Operations**: Text generation, image inputs, streaming, format options  
- **Model Management**: Pull, push, create, delete, copy operations
- **Error Handling**: Connection errors, invalid inputs

Key test functions include `test_client_chat()`, `test_client_generate()`, `test_client_pull()`, and their streaming variants.

**Sources:** [tests/test_client.py:37-62](), [tests/test_client.py:275-295](), [tests/test_client.py:499-513]()

#### Asynchronous Client Tests

The async tests mirror the synchronous tests but use `AsyncClient` and `await` syntax:

```python
async def test_async_client_chat(httpserver: HTTPServer):
    client = AsyncClient(httpserver.url_for('/'))
    response = await client.chat('dummy', messages=[...])
```

The `@pytest.mark.anyio` decorator enables async test execution with the `anyio_backend` fixture set to `'asyncio'`.

**Sources:** [tests/test_client.py:21-26](), [tests/test_client.py:701-726]()

#### Parametrized Tests

Several tests use `@pytest.mark.parametrize` to test multiple scenarios:

- **Message formats**: Dictionary vs Pydantic model inputs
- **File styles**: Path strings vs byte content for images
- **Response formats**: JSON strings vs Pydantic schemas

**Sources:** [tests/test_client.py:103-153]()

## Type System Testing

Type serialization tests ensure proper data transformation between Python objects and JSON:

```mermaid
graph TD
    subgraph "Image Serialization Tests"
        BytesInput["test_image_serialization_bytes()<br/>Image(value=bytes)"]
        Base64Input["test_image_serialization_base64_string()<br/>Image(value=base64_str)"]
        PathInput["test_image_serialization_path()<br/>Image(value=Path)"]
        StringInput["test_image_serialization_string_path()<br/>Image(value=str_path)"]
    end
    
    subgraph "CreateRequest Tests"
        SerializationTest["test_create_request_serialization()<br/>Field Aliasing"]
        ExcludeNone["test_create_request_serialization_exclude_none_*()<br/>None Handling"]
    end
    
    subgraph "Expected Outputs"
        Base64Output["model_dump() -> base64 string"]
        JsonOutput["model_dump() -> JSON dict"]
    end
    
    BytesInput --> Base64Output
    Base64Input --> Base64Output
    PathInput --> Base64Output
    StringInput --> Base64Output
    
    SerializationTest --> JsonOutput
    ExcludeNone --> JsonOutput
    
    style BytesInput fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style SerializationTest fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
```

**Sources:** [tests/test_type_serialization.py:10-56](), [tests/test_type_serialization.py:58-95]()

## Utility Function Testing

The utility tests focus on `convert_function_to_tool()` which transforms Python functions into tool descriptions:

### Function-to-Tool Conversion Tests

The tests cover various scenarios for converting Python functions to tool specifications:

- **Type annotations**: Testing `int`, `str`, `Union`, `List`, `Dict` types
- **Docstring parsing**: Extracting descriptions and parameter information
- **Edge cases**: Functions without docstrings, complex type annotations, malformed docstrings

**Sources:** [tests/test_utils.py:8-29](), [tests/test_utils.py:47-114]()

### Docstring Parsing Tests

Special attention is given to docstring parsing edge cases:

```python
def test_skewed_docstring_parsing():
    def add_two_numbers(x: int, y: int) -> int:
        """
        Add two numbers together.
        Args:
            x (integer): : The first number
            y (integer ): The second number
        """
```

This tests the robustness of the `_parse_docstring()` function in [ollama/_utils.py:13-53]().

**Sources:** [tests/test_utils.py:140-158](), [tests/test_utils.py:233-259]()

## Test Execution and Configuration

### Running Tests

Tests are executed using pytest with specific configuration:

```bash
pytest tests/
```

The test suite uses the `anyio` backend for async tests, configured via the `anyio_backend` fixture.

**Sources:** [tests/test_client.py:24-26]()

### Test Fixtures

Key fixtures include:

- `anyio_backend`: Configures asyncio as the async backend
- `httpserver`: Provides HTTP server mocking via `pytest-httpserver`
- `userhomedir`: Temporarily modifies the `HOME` environment variable
- `tmp_path`: Provides temporary file paths for testing file operations

**Sources:** [tests/test_client.py:587-594]()

### Mock Data

Tests use predefined mock data for consistency:

```python
PNG_BASE64 = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGNgYGAAAAAEAAH2FzhVAAAAAElFTkSuQmCC'
PNG_BYTES = base64.b64decode(PNG_BASE64)
```

This ensures reproducible test results across different environments.

**Sources:** [tests/test_client.py:18-20]()

## Contributing New Tests

### Test Organization Guidelines

When adding new tests, follow these patterns:

1. **Naming**: Use descriptive names like `test_client_operation_scenario()`
2. **Structure**: Group related tests in the same file
3. **Mocking**: Use `httpserver.expect_ordered_request()` for HTTP interactions
4. **Assertions**: Validate both successful responses and error conditions

### Testing New Client Methods

For new client methods, create both sync and async variants:

```python
def test_client_new_method(httpserver: HTTPServer):
    # Sync version
    
async def test_async_client_new_method(httpserver: HTTPServer):  
    # Async version
```

### Testing Type Serialization

For new types, test multiple input formats and edge cases:

```python
def test_new_type_serialization_format1():
def test_new_type_serialization_format2():
def test_new_type_serialization_edge_case():
```

**Sources:** [tests/test_type_serialization.py:10-21](), [tests/test_client.py:701-726]()

---

# Page: Build and Release Process

# Build and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the automated build, testing, and release infrastructure for the ollama-python library. It details the CI/CD pipeline configuration, build system setup, and the process for publishing new releases to PyPI and GitHub.

For information about the project's dependency management and build tools, see [Dependencies and Build System](#6.4). For testing procedures and test suite organization, see [Testing](#6.2).

## Build System Overview

The project uses a modern Python build system based on **hatchling** with **uv** for fast dependency resolution and package management. The build configuration is entirely declarative and defined in the project metadata.

### Project Configuration

The build system is configured through `pyproject.toml` using the hatchling backend with version control integration:

```toml
[build-system]
requires = [ 'hatchling', 'hatch-vcs' ]
build-backend = 'hatchling.build'

[tool.hatch.version]
source = 'vcs'
```

The project uses **version control system (VCS) based versioning**, meaning package versions are automatically derived from Git tags rather than being manually maintained. The package metadata includes core dependencies `httpx>=0.27` and `pydantic>=2.9` with Python 3.8+ support.

**Build System Architecture**

```mermaid
graph TB
    subgraph "Version Control"
        GitTags["Git Tags"]
        GitCommits["Git Commits"]
    end
    
    subgraph "Build Configuration"
        PyprojectToml["pyproject.toml"]
        HatchVCS["hatch-vcs"]
        Hatchling["hatchling"]
    end
    
    subgraph "Build Process"
        UVBuild["uv build"]
        WheelDist["Wheel Distribution"]
        SDistDist["Source Distribution"]
    end
    
    subgraph "Package Outputs"
        DistFolder["dist/"]
        WheelFile["ollama-*.whl"]
        TarballFile["ollama-*.tar.gz"]
    end
    
    GitTags --> HatchVCS
    GitCommits --> HatchVCS
    HatchVCS --> Hatchling
    PyprojectToml --> Hatchling
    
    UVBuild --> Hatchling
    Hatchling --> WheelDist
    Hatchling --> SDistDist
    
    WheelDist --> WheelFile
    SDistDist --> TarballFile
    WheelFile --> DistFolder
    TarballFile --> DistFolder
```

Sources: [pyproject.toml:21-26]()

## Continuous Integration Pipeline

The CI pipeline consists of two primary workflows that ensure code quality and compatibility before any release.

### Test Workflow

The test workflow ([`.github/workflows/test.yaml`]()) runs on every push to `main` and all pull requests. It performs comprehensive validation across multiple dimensions:

**Test Workflow Structure**

```mermaid
graph LR
    subgraph "Triggers"
        PushMain["push: main"]
        PullRequest["pull_request"]
    end
    
    subgraph "test_job"
        CheckoutTest["actions/checkout@v5"]
        SetupUVTest["astral-sh/setup-uv@v5"]
        HatchTest["uvx hatch test -acp"]
    end
    
    subgraph "lint_job"
        CheckoutLint["actions/checkout@v5"]
        SetupPython["actions/setup-python@v6"]
        SetupUVLint["astral-sh/setup-uv@v5"]
        CheckFormat["uvx hatch fmt --check -f"]
        CheckLint["uvx hatch fmt --check -l"]
        CheckUVLock["uv lock --check"]
        CheckRequirements["uv export > requirements.txt"]
    end
    
    PushMain --> CheckoutTest
    PullRequest --> CheckoutTest
    PushMain --> CheckoutLint
    PullRequest --> CheckoutLint
    
    CheckoutTest --> SetupUVTest
    SetupUVTest --> HatchTest
    
    CheckoutLint --> SetupPython
    SetupPython --> SetupUVLint
    SetupUVLint --> CheckFormat
    CheckFormat --> CheckLint
    CheckLint --> CheckUVLock
    CheckUVLock --> CheckRequirements
```

The test job executes `uvx hatch test -acp` which runs the full test suite with coverage reporting. The lint job performs four critical checks:

| Check | Command | Purpose |
|-------|---------|---------|
| Format | `uvx hatch fmt --check -f` | Verify code formatting compliance |
| Lint | `uvx hatch fmt --check -l --output-format=github` | Check for code quality issues |
| Lock file | `uv lock --check` | Ensure `uv.lock` is synchronized |
| Requirements | `uv export >requirements.txt` | Verify requirements.txt is current |

Sources: [.github/workflows/test.yaml:1-37]()

### Hatch Testing Environment

The testing environment is configured in `pyproject.toml` with additional test dependencies:

```toml
[tool.hatch.envs.hatch-test]
default-args = ['ollama', 'tests']
extra-dependencies = [
    'pytest-anyio',
    'pytest-httpserver',
]
```

This configuration ensures that both the main library code (`ollama`) and test suite (`tests`) are included in test runs, with async testing support via `pytest-anyio` and HTTP mocking via `pytest-httpserver`.

Sources: [pyproject.toml:28-33]()

## Release and Publishing Process

The release process is fully automated and triggered by creating a GitHub release. The publish workflow handles package building and distribution to multiple targets.

### Publish Workflow

The publish workflow ([`.github/workflows/publish.yaml`]()) activates when a release is created and performs three core operations:

**Release Pipeline Flow**

```mermaid
graph TD
    subgraph "Release Trigger"
        GitHubRelease["GitHub Release Created"]
    end
    
    subgraph "Environment Setup"
        CheckoutPub["actions/checkout@v5"]
        SetupPythonPub["actions/setup-python@v6"]
        SetupUVPub["astral-sh/setup-uv@v5"]
    end
    
    subgraph "Build Stage"
        UVBuildCmd["uv build"]
        DistCreation["dist/ artifacts created"]
    end
    
    subgraph "Publishing Stage"
        PyPIPublish["pypa/gh-action-pypi-publish@release/v1"]
        GHUpload["gh release upload $GITHUB_REF_NAME dist/*"]
    end
    
    subgraph "Distribution Targets"
        PyPIRegistry["PyPI Package Registry"]
        GitHubAssets["GitHub Release Assets"]
    end
    
    GitHubRelease --> CheckoutPub
    CheckoutPub --> SetupPythonPub
    SetupPythonPub --> SetupUVPub
    SetupUVPub --> UVBuildCmd
    
    UVBuildCmd --> DistCreation
    DistCreation --> PyPIPublish
    DistCreation --> GHUpload
    
    PyPIPublish --> PyPIRegistry
    GHUpload --> GitHubAssets
```

The workflow requires specific permissions (`id-token: write`, `contents: write`) and runs in the `release` environment for security isolation. The `uv build` command generates both wheel and source distributions, which are then published to PyPI and attached to the GitHub release.

Sources: [.github/workflows/publish.yaml:1-26]()

### Version Management

Version numbers are automatically determined from Git tags through the `hatch-vcs` plugin. When a release is created:

1. The Git tag becomes the package version
2. `hatch-vcs` extracts version information during build
3. The built package includes the correct version metadata
4. No manual version file updates are required

This approach ensures version consistency between Git tags, package metadata, and published distributions.

Sources: [pyproject.toml:25-26]()

## Code Quality and Static Analysis

The project enforces code quality through **ruff** for both linting and formatting. The configuration is optimized for the project's coding standards:

### Ruff Configuration

```toml
[tool.ruff]
line-length = 999
indent-width = 2

[tool.ruff.format]
quote-style = 'single'
indent-style = 'space'

[tool.ruff.lint]
select = [
    'F', # pyflakes
    'E', # pycodestyle errors
    'W', # pycodestyle warnings
    'I', # sort imports
    'N', # pep8-naming
    'ASYNC', # flake8-async
    'FBT', # flake8-boolean-trap
    'B', # flake8-bugbear
    'C4', # flake8-comprehensions
    'PIE', # flake8-pie
    'SIM', # flake8-simplify
    'FLY', # flynt
    'RUF', # ruff-specific rules
]
```

The configuration uses an extended line length (999 characters) with 2-space indentation and single quotes. Multiple lint rule categories are enabled to catch common Python issues, async/await problems, and code style violations.

Sources: [pyproject.toml:35-64]()

## Build Dependencies and Tool Integration

The build process integrates several modern Python tools in a cohesive pipeline:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `uv` | Fast dependency resolver and package manager | Used in all workflows |
| `hatchling` | Build backend | [pyproject.toml:22-23]() |
| `hatch-vcs` | VCS-based versioning | [pyproject.toml:25-26]() |
| `ruff` | Linting and formatting | [pyproject.toml:35-64]() |
| `pytest` | Test execution | [pyproject.toml:66-67]() |

The integration ensures fast, reliable builds with comprehensive quality checks. The `uv` tool provides particularly fast dependency resolution and virtual environment management compared to traditional pip-based workflows.

Sources: [pyproject.toml:21-67](), [.github/workflows/test.yaml:14-32](), [.github/workflows/publish.yaml:18-21]()

---

# Page: Dependencies and Build System

# Dependencies and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This document covers the dependency management and build system configuration for the ollama-python library. It details the core runtime dependencies, build tooling, development environment setup, and dependency management processes. For information about the actual CI/CD workflows and release processes, see [Build and Release Process](#6.3).

## Core Runtime Dependencies

The ollama-python library has a minimal set of runtime dependencies defined in the project configuration. These dependencies provide HTTP client functionality and data validation.

### Primary Dependencies

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `httpx` | `>=0.27` | HTTP client for making requests to Ollama API |
| `pydantic` | `>=2.9` | Data validation and serialization for request/response models |

The HTTP client functionality is built on `httpx`, which provides both synchronous and asynchronous HTTP capabilities. Data validation and type safety are handled through `pydantic` models that define the structure of requests and responses.

**Dependency Hierarchy (with Pinned Versions)**
```mermaid
graph TD
    subgraph "Direct Dependencies [pyproject.toml]"
        ollama["ollama package"]
        httpx_dep["httpx>=0.27"]
        pydantic_dep["pydantic>=2.9"]
    end
    
    subgraph "Resolved Versions [requirements.txt]"
        httpx["httpx==0.28.1"]
        pydantic["pydantic==2.10.6"]
    end
    
    subgraph "HTTP Stack Transitive Dependencies"
        httpcore["httpcore==1.0.7"]
        anyio["anyio==4.5.2 / 4.8.0"]
        certifi["certifi==2025.1.31"]
        h11["h11==0.14.0"]
        idna["idna==3.10"]
        sniffio["sniffio==1.3.1"]
    end
    
    subgraph "Pydantic Transitive Dependencies"
        pydantic_core["pydantic-core==2.27.2"]
        annotated_types["annotated-types==0.7.0"]
        typing_extensions["typing-extensions==4.12.2"]
        exceptiongroup["exceptiongroup==1.2.2"]
    end
    
    ollama --> httpx_dep
    ollama --> pydantic_dep
    httpx_dep --> httpx
    pydantic_dep --> pydantic
    
    httpx --> httpcore
    httpx --> anyio
    httpx --> certifi
    httpx --> idna
    
    httpcore --> h11
    httpcore --> certifi
    
    pydantic --> pydantic_core
    pydantic --> annotated_types
    pydantic --> typing_extensions
    
    anyio --> sniffio
    anyio --> typing_extensions
    anyio --> idna
    anyio --> exceptiongroup
```

Sources: [pyproject.toml:9-12](), [requirements.txt:4-6](), [requirements.txt:8-25](), [requirements.txt:26-29](), [requirements.txt:30-33](), [requirements.txt:34-37](), [requirements.txt:38-43](), [requirements.txt:44-149](), [requirements.txt:150-153](), [requirements.txt:154-161]()

## Build System Configuration

The project uses the Hatch build system with version control system (VCS) integration for automatic version management.

### Build Backend Configuration

The build system is configured in `pyproject.toml` using the following components:

```toml
[build-system]
requires = [ 'hatchling', 'hatch-vcs' ]
build-backend = 'hatchling.build'

[tool.hatch.version]
source = 'vcs'
```

**Build System and Version Management**
```mermaid
graph LR
    subgraph "pyproject.toml [build-system]"
        build_requires["requires = ['hatchling', 'hatch-vcs']"]
        build_backend["build-backend = 'hatchling.build'"]
    end
    
    subgraph "pyproject.toml [tool.hatch.version]"
        version_source["source = 'vcs'"]
    end
    
    subgraph "Version Derivation"
        git_tags["Git tags"]
        git_commits["Git commit history"]
        dynamic_version["dynamic = ['version']"]
    end
    
    subgraph "Build Outputs"
        wheel["*.whl (wheel)"]
        sdist["*.tar.gz (sdist)"]
    end
    
    build_backend --> wheel
    build_backend --> sdist
    version_source --> git_tags
    version_source --> git_commits
    git_tags --> dynamic_version
    git_commits --> dynamic_version
    dynamic_version --> build_backend
    build_requires --> build_backend
```

The `hatchling.build` backend handles the actual building of wheels and source distributions, while `hatch-vcs` automatically determines the package version from Git tags and commit history. The version is marked as `dynamic` in the `[project]` section, allowing `hatch-vcs` to inject it at build time.

Sources: [pyproject.toml:13](), [pyproject.toml:21-26]()

## Development Environment and Tools

The development environment includes multiple tool configurations for testing, linting, and code formatting.

### Hatch Environment Configuration

Development environments are managed through Hatch with specific configurations for testing and static analysis:

```toml
[tool.hatch.envs.hatch-test]
default-args = ['ollama', 'tests']
extra-dependencies = [
    'pytest-anyio',
    'pytest-httpserver',
]

[tool.hatch.envs.hatch-static-analysis]
dependencies = [ 'ruff>=0.9.1' ]
config-path = 'none'
```

### Development Tool Chain

**Development Tools Configuration (Code Entities)**
```mermaid
graph TB
    subgraph "pyproject.toml [tool.hatch.envs.hatch-test]"
        hatch_test["hatch-test environment"]
        default_args["default-args = ['ollama', 'tests']"]
        test_deps["extra-dependencies"]
        pytest_anyio["pytest-anyio"]
        pytest_httpserver["pytest-httpserver"]
    end
    
    subgraph "pyproject.toml [tool.hatch.envs.hatch-static-analysis]"
        hatch_static["hatch-static-analysis environment"]
        ruff_dep["dependencies = ['ruff>=0.9.1']"]
        config_path["config-path = 'none'"]
    end
    
    subgraph "pyproject.toml [tool.pytest.ini_options]"
        pytest_config["pytest configuration"]
        addopts["addopts = ['--doctest-modules']"]
    end
    
    subgraph "pyproject.toml [tool.ruff.*]"
        ruff_base["[tool.ruff]"]
        ruff_format["[tool.ruff.format]"]
        ruff_lint["[tool.ruff.lint]"]
    end
    
    subgraph "Command Execution"
        uvx_hatch_test["uvx hatch test"]
        ruff_check["ruff check"]
        ruff_format_cmd["ruff format"]
    end
    
    hatch_test --> default_args
    hatch_test --> test_deps
    test_deps --> pytest_anyio
    test_deps --> pytest_httpserver
    
    hatch_static --> ruff_dep
    hatch_static --> config_path
    
    pytest_config --> addopts
    
    ruff_base --> ruff_format
    ruff_base --> ruff_lint
    
    hatch_test --> uvx_hatch_test
    hatch_static --> ruff_check
    hatch_static --> ruff_format_cmd
```

### Ruff Configuration

The project uses Ruff for both linting and code formatting with specific rule sets enabled:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `line-length` | 320 | Maximum line length |
| `indent-width` | 2 | Indentation spaces |
| `quote-style` | `'single'` | String quote preference |
| `indent-style` | `'space'` | Indentation type |
| `docstring-code-format` | `false` | Disable code formatting in docstrings |
| Lint rules | F, E, W, I, N, ASYNC, FBT, B, C4, PIE, SIM, FLY, RUF | Enabled rule categories |
| Ignored rules | FBT001 | Boolean-typed positional arguments allowed |

The Ruff configuration is defined across multiple sections in `pyproject.toml`:

```toml
[tool.ruff]
line-length = 320 
indent-width = 2

[tool.ruff.format]
quote-style = 'single'
indent-style = 'space'
docstring-code-format = false

[tool.ruff.lint]
select = [
    'F', # pyflakes
    'E', # pycodestyle errors
    'W', # pycodestyle warnings
    'I', # sort imports
    'N', # pep8-naming
    'ASYNC', # flake8-async
    'FBT', # flake8-boolean-trap
    'B', # flake8-bugbear
    'C4', # flake8-comprehensions
    'PIE', # flake8-pie
    'SIM', # flake8-simplify
    'FLY', # flynt
    'RUF', # ruff-specific rules
]
ignore = ['FBT001'] # Boolean-typed positional argument in function definition
```

Sources: [pyproject.toml:28-33](), [pyproject.toml:35-37](), [pyproject.toml:39-64](), [pyproject.toml:66-67]()

## Dependency Management with UV

The project uses UV as the package manager for dependency resolution and lock file generation.

### Requirements File Structure

The `requirements.txt` file is automatically generated by UV and provides deterministic dependency resolution with exact versions and cryptographic hashes for all dependencies.

**UV Export and Requirements File**
```mermaid
graph TD
    subgraph "UV Command"
        uv_export["uv export"]
    end
    
    subgraph "Requirements File Structure"
        requirements_txt["requirements.txt"]
        header["# This file was autogenerated by uv via the following command:<br/>#    uv export"]
        editable_install["-e ."]
        deps_with_hashes["Dependencies with SHA256 hashes"]
    end
    
    subgraph "Dependency Entries"
        httpx_entry["httpx==0.28.1"]
        pydantic_entry["pydantic==2.10.6"]
        httpcore_entry["httpcore==1.0.7"]
        anyio_entry["anyio==4.5.2 / anyio==4.8.0"]
        other_deps["certifi, h11, idna, sniffio, etc."]
    end
    
    uv_export --> requirements_txt
    requirements_txt --> header
    requirements_txt --> editable_install
    requirements_txt --> deps_with_hashes
    
    deps_with_hashes --> httpx_entry
    deps_with_hashes --> pydantic_entry
    deps_with_hashes --> httpcore_entry
    deps_with_hashes --> anyio_entry
    deps_with_hashes --> other_deps
```

The requirements file ensures reproducible builds by pinning exact versions of all dependencies, including transitive ones, with cryptographic SHA256 hashes for security verification. Each dependency entry includes multiple hash values for different platform wheels.
</thinking>

Sources: [requirements.txt:1-3](), [requirements.txt:34-37](), [requirements.txt:44-47]()

### Python Version Compatibility

The project supports Python 3.8+ as specified in `pyproject.toml` with conditional dependencies for different Python versions:

```toml
requires-python = '>=3.8'
```

The `requirements.txt` file includes version-specific dependencies:

- **Python < 3.9**: Uses `anyio==4.5.2` and includes `exceptiongroup==1.2.2` backport
- **Python >= 3.9**: Uses `anyio==4.8.0` with enhanced features
- **Python < 3.11**: Includes `exceptiongroup==1.2.2` for exception handling compatibility

Example from `requirements.txt`:
```
anyio==4.5.2 ; python_full_version < '3.9'
anyio==4.8.0 ; python_full_version >= '3.9'
exceptiongroup==1.2.2 ; python_full_version < '3.11'
```

Sources: [pyproject.toml:8](), [requirements.txt:8-15](), [requirements.txt:22-25]()

## Project Metadata and Configuration

### Project Definition

The project metadata defines the package identity and constraints:

```toml
[project]
name = 'ollama'
description = 'The official Python client for Ollama.'
requires-python = '>=3.8'
dependencies = [
    'httpx>=0.27',
    'pydantic>=2.9',
]
dynamic = [ 'version' ]
license = "MIT"
```

**Configuration File Relationships and Tooling**
```mermaid
graph TB
    subgraph "Primary Configuration: pyproject.toml"
        project_section["[project]<br/>name, dependencies, requires-python"]
        build_section["[build-system]<br/>hatchling backend"]
        hatch_version["[tool.hatch.version]<br/>source = 'vcs'"]
        hatch_test_env["[tool.hatch.envs.hatch-test]"]
        hatch_static_env["[tool.hatch.envs.hatch-static-analysis]"]
        ruff_section["[tool.ruff], [tool.ruff.format], [tool.ruff.lint]"]
        pytest_section["[tool.pytest.ini_options]"]
    end
    
    subgraph "Generated/Derived Files"
        requirements_txt["requirements.txt<br/>(uv export)"]
        dist_wheel["dist/*.whl"]
        dist_sdist["dist/*.tar.gz"]
    end
    
    subgraph "Development Commands"
        uv_export["uv export"]
        uv_build["uv build"]
        uvx_hatch_test["uvx hatch test"]
        ruff_check["ruff check / ruff format"]
    end
    
    subgraph "CI/CD Validation"
        verify_lock["Verify requirements.txt is current"]
        run_tests["Run test suite"]
        run_lint["Format and lint checks"]
    end
    
    project_section --> uv_export
    uv_export --> requirements_txt
    
    build_section --> uv_build
    hatch_version --> uv_build
    uv_build --> dist_wheel
    uv_build --> dist_sdist
    
    hatch_test_env --> uvx_hatch_test
    pytest_section --> uvx_hatch_test
    
    hatch_static_env --> ruff_check
    ruff_section --> ruff_check
    
    requirements_txt --> verify_lock
    uvx_hatch_test --> run_tests
    ruff_check --> run_lint
```

The configuration is centralized in `pyproject.toml` following modern Python packaging standards, with UV handling dependency resolution and lock file generation for reproducible builds.

Sources: [pyproject.toml:1-19](), [pyproject.toml:16-19]()

---

# Page: Security

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [README.md](README.md)
- [examples/chat.py](examples/chat.py)
- [examples/create.py](examples/create.py)
- [ollama/_client.py](ollama/_client.py)

</details>



This document covers security considerations, policies, and best practices for the ollama-python library. It includes vulnerability reporting procedures, security architecture considerations, and guidelines for secure usage of the Python client when interacting with Ollama API servers.

For general configuration and connection setup, see [Configuration and Options](#5.2). For error handling and debugging, see [Error Handling](#5.3).

## Authentication and API Keys

The ollama-python library supports authentication through API keys for accessing cloud models and remote Ollama instances.

### API Key Configuration

API keys are configured through the `OLLAMA_API_KEY` environment variable. The client automatically reads this variable and includes it as a Bearer token in request headers.

**Environment Variable Setup:**

```bash
export OLLAMA_API_KEY=your_api_key
```

**Automatic Header Configuration:**

The `BaseClient.__init__` method automatically configures authentication headers if an API key is present:

```python
api_key = os.getenv('OLLAMA_API_KEY', None)
if not headers.get('authorization') and api_key:
    headers['authorization'] = f'Bearer {api_key}'
```

Sources: [ollama/_client.py:108-110]()

### Cloud Model Authentication

Cloud models accessed through `https://ollama.com` require API key authentication. Users must:

1. Create an API key at [ollama.com/settings/keys](https://ollama.com/settings/keys)
2. Set the `OLLAMA_API_KEY` environment variable
3. Configure the client to point to the cloud endpoint

**Example Cloud Client Configuration:**

```python
import os
from ollama import Client

client = Client(
    host='https://ollama.com',
    headers={'Authorization': 'Bearer ' + os.environ.get('OLLAMA_API_KEY')}
)
```

Sources: [README.md:95-116](), [ollama/_client.py:98-110]()

### Authorization Requirements for Specific Features

Certain features require Bearer token authentication and will raise `ValueError` if the authorization header is not properly configured:

| Feature | Method | Authorization Check |
|---------|--------|---------------------|
| Web Search | `client.web_search()` | Lines 675-676 |
| Web Fetch | `client.web_fetch()` | Lines 698-699 |

**Authorization Validation Logic:**

```python
if not self._client.headers.get('authorization', '').startswith('Bearer '):
    raise ValueError('Authorization header with Bearer token is required')
```

Sources: [ollama/_client.py:675-676](), [ollama/_client.py:698-699]()

## Security Architecture

The ollama-python library operates as a client that communicates with Ollama API servers over HTTP/HTTPS. Understanding the security boundaries and data flow is essential for secure deployment.

### Security Boundaries and Trust Model

```mermaid
graph TB
    subgraph "User_Application_Space"
        APP["User Application"]
        CLIENT["Client / AsyncClient"]
        BASE["BaseClient"]
    end
    
    subgraph "Network_Layer"
        HTTPX_CLIENT["httpx.Client"]
        HTTPX_ASYNC["httpx.AsyncClient"]
        TLS["TLS/HTTPS Layer"]
    end
    
    subgraph "Ollama_Service"
        LOCAL_API["Local Ollama API<br/>localhost:11434"]
        CLOUD_API["Cloud API<br/>ollama.com"]
        MODELS["LLM Models"]
    end
    
    subgraph "Validation_Layer"
        PYDANTIC["Pydantic Models<br/>_types.py"]
        UTILS["_copy_tools()<br/>_copy_images()"]
    end
    
    APP --> CLIENT
    APP --> BASE
    CLIENT --> HTTPX_CLIENT
    BASE --> HTTPX_ASYNC
    
    CLIENT --> PYDANTIC
    CLIENT --> UTILS
    
    HTTPX_CLIENT --> TLS
    HTTPX_ASYNC --> TLS
    
    TLS --> LOCAL_API
    TLS --> CLOUD_API
    
    LOCAL_API --> MODELS
    CLOUD_API --> MODELS
    
    PYDANTIC -.->|"Input Validation"| CLIENT
    UTILS -.->|"Sanitization"| CLIENT
```

**Security Boundaries:**

1. **Application Trust Boundary**: User code → `Client`/`AsyncClient` classes
2. **Network Trust Boundary**: `httpx` → Ollama API (local or cloud)
3. **Data Validation Boundary**: Pydantic models validate all request/response data

Sources: [ollama/_client.py:79-118](), [ollama/_client.py:130-146](), [ollama/_types.py]()

### Host Configuration and Connection Security

The client determines the Ollama host through multiple sources in order of precedence:

1. Explicitly provided `host` parameter to `Client()` or `AsyncClient()`
2. `OLLAMA_HOST` environment variable
3. Default: Parsed using `_parse_host()` utility

**Host Configuration Flow:**

```mermaid
graph LR
    ENV_VAR["OLLAMA_HOST<br/>environment variable"]
    PARAM["host parameter<br/>Client(host=...)"]
    PARSE["_parse_host()<br/>URL parsing"]
    BASE_URL["httpx base_url"]
    
    PARAM -->|"If provided"| PARSE
    ENV_VAR -->|"If not provided"| PARSE
    PARSE --> BASE_URL
```

Sources: [ollama/_client.py:113](), [ollama/_client.py:1642-1670]()

### Data Flow Security Model

**Request Processing Pipeline:**

```mermaid
flowchart TD
    subgraph "Input_Data"
        USER_INPUT["User Input Data"]
        IMAGES["Image Data<br/>str, bytes, Image"]
        FUNCTIONS["Python Functions<br/>Callable"]
    end
    
    subgraph "Validation_Layer"
        GEN_REQ["GenerateRequest<br/>model_dump()"]
        CHAT_REQ["ChatRequest<br/>model_dump()"]
        COPY_TOOLS["_copy_tools()<br/>lines 1324-1332"]
        COPY_IMAGES["_copy_images()<br/>lines 1292-1322"]
    end
    
    subgraph "Network_Layer"
        REQUEST_METHOD["_request()<br/>lines 174-199"]
        REQUEST_RAW["_request_raw()<br/>lines 137-145"]
        HTTPX_CLIENT["httpx.Client.request()"]
    end
    
    subgraph "Error_Handling"
        STATUS_CHECK["raise_for_status()"]
        RESPONSE_ERROR["ResponseError"]
        CONNECT_ERROR["ConnectionError"]
    end
    
    USER_INPUT --> GEN_REQ
    USER_INPUT --> CHAT_REQ
    IMAGES --> COPY_IMAGES
    FUNCTIONS --> COPY_TOOLS
    
    GEN_REQ --> REQUEST_METHOD
    CHAT_REQ --> REQUEST_METHOD
    COPY_IMAGES --> REQUEST_METHOD
    COPY_TOOLS --> REQUEST_METHOD
    
    REQUEST_METHOD --> REQUEST_RAW
    REQUEST_RAW --> HTTPX_CLIENT
    
    HTTPX_CLIENT --> STATUS_CHECK
    STATUS_CHECK -->|"HTTP Error"| RESPONSE_ERROR
    HTTPX_CLIENT -->|"Connection Failed"| CONNECT_ERROR
```

Sources: [ollama/_client.py:137-199](), [ollama/_client.py:1292-1332]()

## Vulnerability Reporting

The Ollama maintainer team takes security seriously and actively works to resolve security issues.

### Reporting Process

**Do not open public issues for security vulnerabilities.** Instead, report security issues by emailing `hello@ollama.com`.

Required information in vulnerability reports:
- Description of the vulnerability
- Steps to reproduce the issue  
- Assessment of potential impact
- Possible mitigations

The maintainer team requests sufficient time to investigate and address vulnerabilities before public disclosure.

Sources: [SECURITY.md:5-13]()

## Connection Security

### Transport Layer Security

The ollama-python client uses `httpx` for HTTP communications. Connection security depends on the protocol and host configuration.

| Security Aspect | Default Behavior | Code Reference | Recommended Practice |
|-----------------|------------------|----------------|---------------------|
| Protocol | HTTP for localhost:11434 | [_parse_host:1642-1670]() | HTTPS for remote servers |
| Authentication | OLLAMA_API_KEY env var | [_client.py:108-110]() | Set API key for cloud access |
| Certificate Validation | Standard httpx behavior | [_client.py:112-118]() | Verify certificates in production |
| Connection Timeout | `None` (no timeout) | [_client.py:86,94]() | Configure explicit timeouts |
| Redirects | `follow_redirects=True` | [_client.py:85,114]() | Disable for sensitive endpoints |

### HTTPS Configuration

For production deployments connecting to remote Ollama servers, always use HTTPS:

```python
from ollama import Client

# Production configuration with HTTPS
client = Client(
    host='https://ollama.example.com',
    timeout=30.0,  # Explicit timeout
    follow_redirects=False,  # Disable redirects for security
)
```

Sources: [ollama/_client.py:80-118]()

### Insecure Connections

The `pull()` and `push()` methods support an `insecure` parameter for bypassing certificate validation. This should only be used in development environments:

```python
# Development only - bypasses certificate validation
client.pull('model:latest', insecure=True)
client.push('user/model', insecure=True)
```

**Warning**: Never use `insecure=True` in production environments.

Sources: [ollama/_client.py:444,461](), [ollama/_client.py:1060-1100]()

## Input Validation and Sanitization

### Pydantic Model Validation

All requests and responses are validated through Pydantic models defined in [ollama/_types.py](). This provides automatic type checking, data validation, and serialization.

**Request Validation Pipeline:**

| Request Type | Pydantic Model | Validation Method | Code Reference |
|--------------|----------------|-------------------|----------------|
| Text Generation | `GenerateRequest` | `model_dump(exclude_none=True)` | [_client.py:276-293]() |
| Chat | `ChatRequest` | `model_dump(exclude_none=True)` | [_client.py:379-391]() |
| Embeddings | `EmbedRequest` | `model_dump(exclude_none=True)` | [_client.py:407-414]() |
| Model Management | `PullRequest`, `PushRequest`, `CreateRequest` | `model_dump(exclude_none=True)` | [_client.py:473-595]() |

**Response Validation:**

All API responses are deserialized into Pydantic models, ensuring type safety:

```python
# Response validation in _request method
return cls(**self._request_raw(*args, **kwargs).json())
```

Sources: [ollama/_client.py:199](), [ollama/_types.py]()

### Image Data Processing

Image inputs are processed through `_copy_images()` which handles multiple input formats securely:

**Supported Image Formats:**

```python
# _copy_images processes: str (path/base64), bytes, or Image objects
images: Optional[Sequence[Union[str, bytes, Image]]]
```

**Image Processing Flow:**

```mermaid
graph LR
    INPUT["Image Input"]
    TYPE_CHECK{"Input Type?"}
    IMAGE_OBJ["Image object"]
    PATH["File path<br/>str"]
    BASE64["Base64 string<br/>str"]
    BYTES["Raw bytes"]
    
    PROCESS["_copy_images()<br/>lines 1292-1322"]
    OUTPUT["Validated Image"]
    
    INPUT --> TYPE_CHECK
    TYPE_CHECK -->|"Image"| IMAGE_OBJ
    TYPE_CHECK -->|"str (path)"| PATH
    TYPE_CHECK -->|"str (base64)"| BASE64
    TYPE_CHECK -->|"bytes"| BYTES
    
    IMAGE_OBJ --> PROCESS
    PATH --> PROCESS
    BASE64 --> PROCESS
    BYTES --> PROCESS
    
    PROCESS --> OUTPUT
```

Sources: [ollama/_client.py:1292-1322]()

### Function Tool Sanitization

Python functions passed to the `tools` parameter are processed through `_copy_tools()` for safe serialization:

**Tool Processing:**

```python
# Functions are converted to Tool schemas, not executed
tools: Optional[Sequence[Union[Mapping[str, Any], Tool, Callable]]]
```

The `convert_function_to_tool()` utility extracts function metadata (signature, docstring) but never transmits function implementation code.

Sources: [ollama/_client.py:1324-1332](), [ollama/_utils.py]()

## Function Calling Security

### Function Serialization Process

When using function calling with the `tools` parameter, Python functions are converted to JSON schemas, not transmitted as executable code.

**Function Processing Pipeline:**

```mermaid
graph LR
    PY_FUNC["Python Function<br/>def add(a, b)"]
    INSPECT["convert_function_to_tool()<br/>_utils.py"]
    SCHEMA["Tool JSON Schema<br/>parameters, description"]
    API["Ollama API<br/>Model Processing"]
    RESPONSE["Tool Call Response<br/>function name + args"]
    EXECUTE["User Executes<br/>in Python"]
    
    PY_FUNC --> INSPECT
    INSPECT --> SCHEMA
    SCHEMA --> API
    API --> RESPONSE
    RESPONSE --> EXECUTE
    
    INSPECT -.->|"Extracts metadata only"| SCHEMA
    API -.->|"Returns function name<br/>+ JSON arguments"| RESPONSE
```

**What Gets Transmitted:**
- Function name
- Parameter names and types
- Docstring description
- Parameter descriptions

**What Does NOT Get Transmitted:**
- Function implementation code
- Function body
- Internal logic

Sources: [ollama/_utils.py:1-94](), [ollama/_client.py:343-392]()

### Function Execution Security

**Security Implications:**

1. **Code Execution**: Functions execute in the user's Python environment with full application privileges
2. **Input Validation**: Model-generated function arguments should be validated before execution
3. **Side Effects**: Functions may have side effects (file I/O, network calls, database modifications)
4. **Error Handling**: Function errors may expose sensitive information if not properly handled

**Recommended Security Practices:**

```python
# Example: Safe function calling with validation
def safe_function_call(func_name: str, args: dict):
    # Validate function name against allowlist
    allowed_functions = {'get_weather', 'calculate_sum'}
    if func_name not in allowed_functions:
        raise ValueError(f"Function {func_name} not allowed")
    
    # Validate arguments
    # Execute with try-except
    try:
        result = functions[func_name](**args)
        return result
    except Exception as e:
        # Log error securely, don't expose to model
        logger.error(f"Function execution failed: {e}")
        return {"error": "Function execution failed"}
```

Sources: [ollama/_utils.py](), [ollama/_client.py:343-374]()

## OIDC Publishing for Package Distribution

The ollama-python package is published to PyPI using OpenID Connect (OIDC) authentication, eliminating the need for long-lived API tokens.

### OIDC Configuration

The GitHub Actions publish workflow uses OIDC for secure, passwordless authentication:

**Workflow Configuration:**

```yaml
permissions:
  id-token: write      # Required for OIDC token generation
  contents: write      # Required for GitHub release uploads
```

**Publishing Process:**

```mermaid
graph LR
    RELEASE["GitHub Release<br/>Created"]
    BUILD["uv build<br/>Package Build"]
    OIDC["OIDC Token<br/>Generation"]
    PYPI["PyPI Publish<br/>gh-action-pypi-publish"]
    ASSETS["GitHub Release<br/>Asset Upload"]
    
    RELEASE --> BUILD
    BUILD --> OIDC
    OIDC --> PYPI
    BUILD --> ASSETS
    
    OIDC -.->|"Trusted Publisher<br/>No API tokens"| PYPI
```

**Security Benefits:**

1. **No Long-Lived Tokens**: OIDC tokens are short-lived and scope-limited
2. **Trusted Publisher**: PyPI validates the GitHub repository and workflow
3. **Audit Trail**: All publishes are tied to specific GitHub releases
4. **Reduced Attack Surface**: No secrets stored in repository or environment

Sources: [.github/workflows/publish.yaml:11-14,22]()

### Publish Workflow Security

The complete publish workflow includes:

| Step | Security Measure | Code Reference |
|------|-----------------|----------------|
| Checkout | Uses verified action (`actions/checkout@v6`) | [publish.yaml:16]() |
| Python Setup | Uses verified action (`actions/setup-python@v6`) | [publish.yaml:17]() |
| UV Setup | Uses verified action (`astral-sh/setup-uv@v5`) | [publish.yaml:18]() |
| Build | Uses `uv build` (deterministic builds) | [publish.yaml:21]() |
| PyPI Publish | Uses OIDC trusted publisher | [publish.yaml:22]() |
| Asset Upload | Uses GitHub token (scoped) | [publish.yaml:23-25]() |

Sources: [.github/workflows/publish.yaml:1-26]()

## Dependency Security

The library maintains minimal core dependencies to reduce attack surface:

| Dependency | Version Constraint | Purpose | Security Relevance |
|------------|-------------------|---------|-------------------|
| `httpx` | `>=0.27.0` | HTTP client | Network security, TLS/SSL handling |
| `pydantic` | `>=2.0.0` | Data validation | Input sanitization, type safety |
| `anyio` | `>=4.0` | Async I/O | Async file operations |

### Dependency Management

Dependencies are managed through multiple lock mechanisms:

1. **uv.lock**: Complete dependency tree with exact versions and hashes
2. **requirements.txt**: Exported from `uv.lock` for compatibility
3. **CI Validation**: Automated checks ensure lock files are synchronized

**Lock File Validation in CI:**

```yaml
# Test workflow validates dependency consistency
- name: check uv.lock is up-to-date
  run: uv lock --check
- name: check requirements.txt is up-to-date
  run: |
    uv export >requirements.txt
    git diff --exit-code requirements.txt
```

Sources: [.github/workflows/test.yaml:31-36](), [pyproject.toml]()

### Security Monitoring

**Recommended Practices:**

1. **Regular Updates**: Dependencies are validated on every push and pull request
2. **Automated Scanning**: Use tools like `pip-audit` or `safety` to scan for vulnerabilities
3. **Security Advisories**: Monitor GitHub security advisories for httpx and pydantic
4. **Lock File Review**: Review dependency changes in pull requests

Sources: [.github/workflows/test.yaml:1-37]()

## Deployment Security Best Practices

### Network Security

1. **Use HTTPS in production**: Configure TLS encryption for remote Ollama servers
2. **Network isolation**: Deploy Ollama servers in isolated network segments
3. **Access controls**: Implement authentication and authorization layers
4. **Firewall rules**: Restrict access to Ollama API ports

### Application Security

1. **Input validation**: Validate all user inputs before passing to ollama-python
2. **Error handling**: Avoid exposing sensitive information in error messages
3. **Logging**: Implement secure logging practices, avoid logging sensitive data
4. **Resource limits**: Set appropriate timeouts and resource constraints

### Monitoring and Updates

1. **Regular updates**: Keep ollama-python and dependencies updated
2. **Security monitoring**: Monitor for unusual API usage patterns  
3. **System monitoring**: Track resource usage and potential abuse
4. **Vulnerability scanning**: Regular security assessments

Sources: [SECURITY.md:17-21]()

## Error Handling and Security

### HTTP Error Handling

The client implements comprehensive error handling that prevents information leakage:

**Error Types:**

```mermaid
graph TD
    REQUEST["HTTP Request"]
    SUCCESS{"Status OK?"}
    CONNECTED{"Connected?"}
    
    RESPONSE["Successful Response"]
    HTTP_ERROR["httpx.HTTPStatusError"]
    CONNECT_ERROR["httpx.ConnectError"]
    
    RESP_ERROR["ResponseError<br/>with status code"]
    CONN_ERROR["ConnectionError<br/>generic message"]
    
    REQUEST --> CONNECTED
    CONNECTED -->|"Yes"| SUCCESS
    CONNECTED -->|"No"| CONNECT_ERROR
    SUCCESS -->|"Yes"| RESPONSE
    SUCCESS -->|"No"| HTTP_ERROR
    
    HTTP_ERROR --> RESP_ERROR
    CONNECT_ERROR --> CONN_ERROR
```

**Error Handling Implementation:**

```python
# Client._request_raw error handling
try:
    r = self._client.request(*args, **kwargs)
    r.raise_for_status()
    return r
except httpx.HTTPStatusError as e:
    raise ResponseError(e.response.text, e.response.status_code) from None
except httpx.ConnectError:
    raise ConnectionError(CONNECTION_ERROR_MESSAGE) from None
```

**Security Note**: Connection errors use a generic message to avoid exposing internal network details:
```python
CONNECTION_ERROR_MESSAGE = 'Failed to connect to Ollama. Please check that Ollama is downloaded, running and accessible. https://ollama.com/download'
```

Sources: [ollama/_client.py:137-145](), [ollama/_client.py:127]()

## Security Configuration Options

### Client Configuration

The `Client` and `AsyncClient` classes provide security-relevant configuration through the `BaseClient` constructor:

**Configuration Parameters:**

| Parameter | Type | Security Impact | Default |
|-----------|------|-----------------|---------|
| `host` | `Optional[str]` | Determines endpoint security (HTTP vs HTTPS) | `OLLAMA_HOST` env or localhost |
| `timeout` | `Any` | Prevents indefinite hangs | `None` (no timeout) |
| `follow_redirects` | `bool` | Controls redirect behavior | `True` |
| `headers` | `Optional[Mapping[str, str]]` | Custom headers (e.g., auth) | Auto-configured |
| `**kwargs` | Any | Passed to httpx client | - |

**Secure Client Configuration Example:**

```python
from ollama import Client
import os

client = Client(
    host='https://secure-ollama.example.com',  # Use HTTPS
    timeout=30.0,                               # Set explicit timeout
    follow_redirects=False,                     # Disable redirects
    headers={
        'Authorization': f'Bearer {os.environ.get("OLLAMA_API_KEY")}',
        'X-Custom-Header': 'value'
    },
    # Additional httpx configuration
    verify=True,  # Verify SSL certificates (default)
)
```

Sources: [ollama/_client.py:80-118]()

### Custom Headers and User Agent

The client automatically sets security-relevant headers:

```python
headers = {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
    'User-Agent': f'ollama-python/{__version__} ({platform.machine()} {platform.system().lower()}) Python/{platform.python_version()}',
}
```

The User-Agent header includes version information for server-side logging and debugging.

Sources: [ollama/_client.py:98-107]()

## Security Contact

For security-related questions or concerns not covered by vulnerability reporting:

- Email: `hello@ollama.com`
- Review the latest security guidelines in the project repository

Sources: [SECURITY.md:23-25]()