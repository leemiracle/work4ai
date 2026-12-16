<!-- source: DeepWiki mcp.deepwiki.com · repo abetlen/llama-cpp-python · page 7 Server Component · fetched 2026-11-19 -->

# Server Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/server/__init__.py](llama_cpp/server/__init__.py)
- [llama_cpp/server/__main__.py](llama_cpp/server/__main__.py)
- [llama_cpp/server/app.py](llama_cpp/server/app.py)

</details>



The Server Component in `llama-cpp-python` provides an OpenAI API-compatible web server built on **FastAPI**. It allows users to serve local LLM models through familiar HTTP endpoints, enabling seamless integration with existing applications and libraries (like the OpenAI Python client) by implementing compatible interfaces for completions, chat, embeddings, and more.

For information about specific server configuration options, see [Server Configuration](#7.1).

## Architecture Overview

The server is designed to manage one or more `llama.cpp` models via a proxy layer, making them accessible through high-level FastAPI routes.

### System Components Diagram
This diagram bridges the natural language concepts of the web server to the specific code entities found in the `llama_cpp.server` package.

```mermaid
graph TD
    subgraph "Request Layer"
        api_router["APIRouter (llama_cpp/server/app.py)"]
        auth_dep["get_api_key (llama_cpp/server/app.py)"]
    end
    
    subgraph "Logic Layer"
        llama_proxy["LlamaProxy (llama_cpp/server/model.py)"]
        event_pub["get_event_publisher (llama_cpp/server/app.py)"]
        req_res["prepare_request_resources (llama_cpp/server/app.py)"]
    end
    
    subgraph "Data & State"
        model_settings["ModelSettings (llama_cpp/server/settings.py)"]
        server_settings["ServerSettings (llama_cpp/server/settings.py)"]
        inner_lock["llama_inner_lock (llama_cpp/server/app.py)"]
        outer_lock["llama_outer_lock (llama_cpp/server/app.py)"]
    end

    api_router -- "Validates with" --> auth_dep
    api_router -- "Uses" --> llama_proxy
    api_router -- "Streaming via" --> event_pub
    event_pub -- "Configures" --> req_res
    req_res -- "Instantiates" --> llama_cpp_llama["llama_cpp.Llama"]
    
    llama_proxy -- "Holds" --> model_settings
    event_pub -- "Coordinates with" --> inner_lock
    event_pub -- "Coordinates with" --> outer_lock
```
Sources: [llama_cpp/server/app.py:48-90](), [llama_cpp/server/model.py:25-27](), [llama_cpp/server/settings.py:31-32]()

## Core Components

### 1. Application Creation and Configuration
The `create_app` function [llama_cpp/server/app.py:100-155]() is the central constructor for the server. It handles:
- **Settings Initialization**: Merges command-line arguments, environment variables, and optional YAML/JSON config files [llama_cpp/server/app.py:105-131]().
- **FastAPI Setup**: Configures middleware (CORS, Request ID) and includes the main API router [llama_cpp/server/app.py:133-147]().
- **Proxy Initialization**: Instantiates the `LlamaProxy` which will manage the lifecycle of the actual LLM instances [llama_cpp/server/app.py:150]().

For details on available flags and environment variables, see [Server Configuration](#7.1).

### 2. Model Management with LlamaProxy
The `LlamaProxy` class [llama_cpp/server/model.py:25-27]() acts as a container for multiple models. 
- It maintains a mapping of model aliases to `ModelSettings` [llama_cpp/server/model.py:25-27]().
- It ensures only one model is active in memory at a time to manage resources; calling the proxy with a new model alias will close the previous one and load the new one [llama_cpp/server/model.py:36-54]().
- It handles specialized model loading, such as attaching multimodal `ChatHandler` instances (e.g., `Llava15ChatHandler`, `MoondreamChatHandler`) when a `chat_format` and `clip_model_path` are provided [llama_cpp/server/model.py:74-173]().

For details on how models are swapped and how concurrency is handled, see [Model Management and Concurrency](#7.3).

### 3. Request Processing and Concurrency
The server employs a "double-lock" pattern using `llama_outer_lock` and `llama_inner_lock` [llama_cpp/server/app.py:64-90](). This allows the server to:
1. Prevent multiple threads from accessing the underlying `llama.cpp` context simultaneously.
2. Support request interruption: if `interrupt_requests` is enabled, a new incoming request can signal a currently streaming request to cancel [llama_cpp/server/app.py:200-215]().

### Request Execution Flow
The following diagram maps the execution flow from an HTTP request to the internal code functions.

```mermaid
sequenceDiagram
    participant C as Client
    participant R as APIRouter (app.py)
    participant P as LlamaProxy (model.py)
    participant EP as get_event_publisher (app.py)
    participant L as llama_cpp.Llama
    
    C->>R: POST /v1/chat/completions
    R->>P: get_llama_proxy() (Dependency)
    P->>P: __call__(model_alias)
    Note over P: Closes old model if switching
    P-->>R: Returns Llama instance
    
    alt is streaming
        R->>EP: get_event_publisher(...)
        EP->>L: llama_call (run_in_threadpool)
        loop Tokens
            L-->>EP: yield chunk
            EP-->>C: SSE data: {...}
        end
    else non-streaming
        R->>L: create_chat_completion(...)
        L-->>C: JSON Response
    end
```
Sources: [llama_cpp/server/app.py:191-233](), [llama_cpp/server/model.py:36-54]()

## API Endpoints

The server implements standard OpenAI-compatible routes and custom "extra" routes for utility tasks.

| Endpoint | Method | Code Entity / Handler | Purpose |
| :--- | :--- | :--- | :--- |
| `/v1/completions` | POST | `create_completion` | Legacy text completion |
| `/v1/chat/completions` | POST | `create_chat_completion` | Modern chat interface |
| `/v1/embeddings` | POST | `create_embedding` | Generate vector embeddings |
| `/v1/models` | GET | `get_models` | List available model aliases |
| `/extras/tokenize` | POST | `tokenize` | Convert text to token IDs |
| `/extras/detokenize` | POST | `detokenize` | Convert IDs back to text |

For a full list of request/response schemas, see [API Endpoints](#7.2).

## Authentication
The server supports API Key authentication. When configured in `ServerSettings`, the `get_api_key` dependency validates the `Authorization: Bearer <key>` header. If the key is missing or incorrect, it raises an `HTTP_401_UNAUTHORIZED` exception.

Sources: [llama_cpp/server/app.py:237-258](), [llama_cpp/server/settings.py:32]()

## Usage
The server can be started via the command line:

```bash
python3 -m llama_cpp.server --model <path_to_model.gguf>
```

Once running, it provides interactive documentation via Swagger UI at `/docs`.

Sources: [llama_cpp/server/app.py:134-139](), [llama_cpp/server/__main__.py:18-19](), [llama_cpp/server/settings.py:32]()

---

