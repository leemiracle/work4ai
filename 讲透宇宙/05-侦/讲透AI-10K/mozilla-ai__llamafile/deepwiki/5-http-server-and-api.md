<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · page 5 HTTP Server and API · fetched 2026-11-19 -->

# HTTP Server and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama.cpp.patches/llamafile-files/BUILD.mk](llama.cpp.patches/llamafile-files/BUILD.mk)
- [llama.cpp.patches/patches/common_arg.cpp.patch](llama.cpp.patches/patches/common_arg.cpp.patch)
- [llama.cpp.patches/patches/common_common.cpp.patch](llama.cpp.patches/patches/common_common.cpp.patch)
- [llama.cpp.patches/patches/tools_server_server-models.cpp.patch](llama.cpp.patches/patches/tools_server_server-models.cpp.patch)
- [llama.cpp.patches/patches/tools_server_server.cpp.patch](llama.cpp.patches/patches/tools_server_server.cpp.patch)
- [llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch](llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch)
- [llamafile/BUILD.mk](llamafile/BUILD.mk)

</details>



The llamafile HTTP server provides a high-performance, local inference endpoint derived from `llama.cpp`'s server implementation. It is designed to be both a developer-friendly tool and a production-ready backend, supporting industry-standard APIs and advanced security features like sandboxing.

The server is integrated directly into the llamafile executable and can be invoked in multiple execution modes (e.g., `--server` or the combined TUI+Server `AUTO` mode) [llamafile/chatbot_main.cpp:158-160](). It handles model loading, state management, and request dispatching across various backends.

## Server Architecture and Execution

The server's entry point is `server_main`, a patched version of `llama_server` that allows llamafile to inject custom logic for initialization, sandboxing, and lifecycle management [llama.cpp.patches/patches/tools_server_server.cpp.patch:40-42]().

### Request Lifecycle Diagram
This diagram maps the flow of an HTTP request through the system components, from the network listener to the inference engine.

```mermaid
graph TD
    subgraph "Network Space"
        Client["HTTP Client (Browser/CURL)"]
    end

    subgraph "Server Entity Space"
        Listener["httplib::Server / SSLServer"]
        CtxHTTP["server_http_context"]
        CtxServer["server_context"]
        ModelsHandler["common_models_handler"]
    end

    subgraph "Inference Space"
        LlamaModel["llama_model"]
        LlamaCtx["llama_context"]
    end

    Client -- "POST /v1/chat/completions" --> Listener
    Listener -- "dispatch" --> CtxHTTP
    CtxHTTP -- "queue task" --> CtxServer
    CtxServer -- "request model" --> ModelsHandler
    ModelsHandler -- "inference" --> LlamaCtx
    LlamaCtx -- "weights access" --> LlamaModel
```
**Sources:** [llama.cpp.patches/patches/tools_server_server.cpp.patch:86-90](), [llama.cpp.patches/patches/tools_server_server.cpp.patch:141-145]()

## Key Features

- **OpenAI Compatibility**: Implements the `/v1/chat/completions` and `/v1/completions` endpoints, allowing llamafile to drop into existing workflows designed for OpenAI [llamafile/chatbot_api.cpp:20-50]().
- **Anthropic Messages API**: Support for Anthropic-style message formats and tool-calling structures.
- **Web UI**: An embedded user interface available at `localhost:8080` (by default) for interactive testing and configuration.
- **TLS/SSL Support**: Encrypted communication using `mbedTLS` [llamafile/BUILD.mk:73-77](). The server supports `HTTPS` via `httplib::SSLServer` [llama.cpp.patches/patches/tools_server_server-models.cpp.patch:132-144]().
- **Sandboxing**: Advanced security using `pledge()` and `unveil()` on supported platforms to restrict filesystem and network access [llama.cpp.patches/patches/tools_server_server.cpp.patch:93-102]().

## Execution Modes and Configuration

Llamafile uses a sophisticated argument parsing system to distinguish between its own flags and those passed to the underlying `llama.cpp` server logic.

| Mode | Flag | Description |
| :--- | :--- | :--- |
| **SERVER** | `--server` | HTTP server only. Enables full sandboxing by default [llamafile/args.cpp:127](). |
| **AUTO** | (default) | Combined TUI chat and HTTP server. Sandbox is disabled to allow the in-process TUI to connect to the server [llama.cpp.patches/patches/tools_server_server.cpp.patch:104-107](). |
| **CLI** | `--cli` | Single prompt/response mode using `chatbot_cli.cpp` [llamafile/chatbot_cli.cpp:148-150](). |
| **CHAT** | `--chat` | Interactive TUI only. No HTTP server is started [llamafile/chatbot_main.cpp:158-160](). |

**Sources:** [llamafile/args.cpp:127](), [llamafile/chatbot_main.cpp:158-165]()

### Initialization Flow
The following diagram illustrates how the server initializes, specifically highlighting the point where the sandbox is applied relative to model loading.

```mermaid
sequenceDiagram
    participant M as main()
    participant A as llamafile_args_parse()
    participant S as server_main()
    participant SB as llamafile_sandbox_server()
    participant L as llama_model_load_from_file()

    M->>A: Filter flags (--gpu, --server, etc.)
    A-->>M: LlamafileArgs
    M->>S: Invoke with filtered argv
    S->>S: common_init()
    Note over S: Initialize TLS (ctx_http.init)
    S->>SB: Apply pledge/unveil
    Note over SB: Restrict FS to model/media paths
    S->>L: Load GGUF (Sandboxed)
    S->>S: ctx_http.start()
```
**Sources:** [llamafile/args.cpp:127](), [llama.cpp.patches/patches/tools_server_server.cpp.patch:56-145]()

## API Endpoints and Compatibility
For detailed information on supported routes, request/response schemas, and how llamafile patches `llama.cpp` to support specific tool-calling and multimodal features, see **[API Endpoints and Compatibility](#5.1)**.

## Security and Sandboxing
Llamafile provides industry-leading security for LLM deployment via `pledge()` and `unveil()`. To learn about promise sets, Landlock LSM integration, and the `--confine-reads` flag, see **[Security and Sandboxing](#5.2)**.

## Integration Testing
The server and API surface are verified using a comprehensive Python-based integration suite. These tests cover:
- **SSL/TLS**: Verification of HTTPS serving and certificate handling [llama.cpp.patches/patches/vendor_cpp-httplib_httplib.cpp.patch:46-52]().
- **Multimodal**: API-based image description and question answering [llamafile/image.cpp:20-40]().
- **Condition Variables**: Patches ensure stability under heavy load by working around Cosmopolitan/XNU futex limitations [llama.cpp.patches/patches/tools_server_server-models.cpp.patch:17-30]().

**Sources:** [llamafile/BUILD.mk:145-168](), [llama.cpp.patches/patches/tools_server_server-models.cpp.patch:12-30]()

---

