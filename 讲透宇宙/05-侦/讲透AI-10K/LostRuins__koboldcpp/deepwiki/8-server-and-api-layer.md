<!-- source: DeepWiki mcp.deepwiki.com · repo LostRuins/koboldcpp · page 8 Server and API Layer · fetched 2026-11-19 -->

# Server and API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/ngram-map.cpp](common/ngram-map.cpp)
- [common/ngram-map.h](common/ngram-map.h)
- [common/speculative.cpp](common/speculative.cpp)
- [common/speculative.h](common/speculative.h)
- [embd_res/kcpp_sdui.embd](embd_res/kcpp_sdui.embd)
- [embd_res/klite.embd](embd_res/klite.embd)
- [expose.cpp](expose.cpp)
- [expose.h](expose.h)
- [gpttype_adapter.cpp](gpttype_adapter.cpp)
- [koboldcpp.py](koboldcpp.py)
- [model_adapter.cpp](model_adapter.cpp)
- [model_adapter.h](model_adapter.h)
- [otherarch/otherarch.h](otherarch/otherarch.h)
- [otherarch/sdcpp/sdtype_adapter.cpp](otherarch/sdcpp/sdtype_adapter.cpp)
- [tools/server/server-common.cpp](tools/server/server-common.cpp)
- [tools/server/server-common.h](tools/server/server-common.h)
- [tools/server/server-context.cpp](tools/server/server-context.cpp)
- [tools/server/server-context.h](tools/server/server-context.h)
- [tools/server/server-queue.cpp](tools/server/server-queue.cpp)
- [tools/server/server-queue.h](tools/server/server-queue.h)
- [tools/server/server-task.cpp](tools/server/server-task.cpp)
- [tools/server/server-task.h](tools/server/server-task.h)

</details>



This page documents the HTTP server implementation and multi-protocol API system that exposes KoboldCpp's inference capabilities. This layer acts as the bridge between external clients (like SillyTavern, OpenAI SDKs, or web browsers) and the underlying C++ inference engines.

---

## HTTP Server Architecture

KoboldCpp utilizes a high-performance C++ server implementation based on `cpp-httplib` for its core operations, while maintaining a Python orchestration layer for configuration and compatibility. The server supports concurrent request handling, authentication, and sophisticated routing.

### Server Initialization and Lifecycle

The server entry point is in `main()` within `tools/server/server.cpp`. It initializes the llama backend, parses command-line arguments into `common_params`, and sets up the HTTP context.

**Title: KoboldCpp Server Startup Sequence**
```mermaid
graph TD
    START["main()<br/>tools/server/server.cpp"] --> INIT["common_init()<br/>llama_backend_init()"]
    INIT --> PARSE["common_params_parse()<br/>common/arg.cpp"]
    PARSE --> HTTP_INIT["server_http_context::init()<br/>tools/server/server-http.cpp"]
    HTTP_INIT --> ROUTE_REG["server_routes registration<br/>tools/server/server.cpp"]
    ROUTE_REG --> LISTEN["srv->listen()<br/>cpp-httplib"]
    LISTEN --> REQ_IN["Incoming Request"]
    REQ_IN --> WRAPPER["ex_wrapper()<br/>Exception Handling"]
    WRAPPER --> HANDLER["Route Handler<br/>(e.g. post_completions)"]
```
**Sources:** [tools/server/server.cpp:73-120](), [tools/server/server-http.cpp:54-80]()

### Server Configuration and Security
The server supports both standard HTTP and HTTPS via OpenSSL integration. Security is managed through API key validation in a dedicated middleware.

*   **SSL Support:** Enabled via `params.ssl_file_key` and `params.ssl_file_cert` [tools/server/server-http.cpp:61-70]().
*   **Authentication:** `middleware_validate_api_key` checks for keys in `Authorization: Bearer <key>` or `X-Api-Key` headers [tools/server/server-http.cpp:140-180]().
*   **Ready State:** A `middleware_server_state` prevents access to endpoints while the model is still loading [tools/server/server-http.cpp:199-215]().

For details on the HTTP server architecture, including `cpp-httplib` integration and CORS proxy, see [HTTP Server Architecture](#8.1).

---

## API Protocols and Endpoints

KoboldCpp implements a wide array of API protocols to ensure compatibility with the entire LLM ecosystem. These are managed via the `server_routes` class.

### API Endpoint Mapping

**Title: Request Routing and Handler Dispatch**
```mermaid
graph TB
    subgraph Clients["Client Ecosystem"]
        ST["SillyTavern"]
        OAI_SDK["OpenAI SDK"]
        OLLAMA["Ollama CLI"]
        SD_WEB["SD WebUI"]
    end
    
    subgraph Server["server_http_context"]
        POST["POST Handlers"]
        GET["GET Handlers"]
    end
    
    subgraph Routes["server_routes"]
        KOBOLD["/api/v1/generate"]
        OAI["/v1/chat/completions"]
        OLLAMA_R["/api/chat"]
        SD_R["/sdapi/v1/txt2img"]
    end
    
    subgraph Backend["Inference Dispatch"]
        QUEUE["server_queue"]
        CTX["server_context"]
    end

    ST --> KOBOLD
    OAI_SDK --> OAI
    OLLAMA --> OLLAMA_R
    SD_WEB --> SD_R
    
    KOBOLD --> QUEUE
    OAI --> QUEUE
    OLLAMA_R --> QUEUE
    SD_R --> CTX
```
**Sources:** [tools/server/server.cpp:145-170](), [tools/server/server-http.h:20-50]()

### Supported Protocols
| Protocol | Key Endpoints | Description |
| :--- | :--- | :--- |
| **KoboldCpp Native** | `/api/v1/generate`, `/api/extra/generate/stream` | Full access to sampling parameters [tools/server/server.cpp:175-178](). |
| **OpenAI Compatible** | `/v1/chat/completions`, `/v1/embeddings` | Drop-in replacement for OAI services [tools/server/server.cpp:146-154](). |
| **Ollama** | `/api/chat`, `/api/tags`, `/api/show` | Compatibility with Ollama-based tools [tools/server/server.cpp:144-147](). |
| **Anthropic** | `/v1/messages` | Compatibility for Claude-style requests [tools/server/server.cpp:150-151](). |
| **Image (SD/A1111)** | `/sdapi/v1/txt2img` | Integration for Stable Diffusion backends [tools/server/server.cpp:180-185](). |

For full endpoint documentation, including request/response formats for KoboldCpp native, OpenAI-compatible, Ollama, A1111/Forge, ComfyUI, Whisper, XTTS, and Anthropic APIs, see [API Endpoints and Protocols](#8.2).

---

## Router Mode and Model Management

KoboldCpp can operate in **Router Mode**, allowing a single server instance to manage multiple underlying models by spawning child processes or dynamically loading/unloading GGUF files.

*   **Multi-Model Management:** The `server_models_routes` class handles proxying requests to the correct model instance [tools/server/server.cpp:130-140]().
*   **Dynamic Loading:** Supports `/models/load` and `/models/unload` endpoints for runtime model swapping [tools/server/server.cpp:168-170]().
*   **LRU Caching:** Implements Least Recently Used logic for managing memory across multiple models.

For details on router mode, multi-model management, child process spawning, LRU unloading, presets, and autoloading, see [Router Mode and Model Management](#8.3).

---

## Web UI (KoboldAI Lite)

The server bundles a high-performance web interface (KoboldAI Lite) embedded directly into the binary.

*   **Embedded Assets:** Files like `klite.embd`, `kcpp_sdui.embd`, `lcpp.gz.embd`, and `kcpp_docs.embd` are included as byte arrays [koboldcpp.py:169-175](). These embedded resources are served directly by the HTTP server.
*   **KoboldAI Lite (`klite.embd`):** Provides a comprehensive interface for text generation, story editing, and various AI features [embd_res/klite.embd]().
*   **StableUI (`kcpp_sdui.embd`):** A dedicated interface for Stable Diffusion image generation [embd_res/kcpp_sdui.embd]().
*   **Llama.cpp Svelte WebUI (`lcpp.gz.embd`):** A modern Svelte-based UI for chat and model interaction.
*   **Music UI (`embedded_musicui`):** An interface for music generation [koboldcpp.py:176]().
*   **Docs UI (`embedded_kcpp_docs`):** Provides access to documentation directly within the application [koboldcpp.py:171]().

For details on the bundled KoboldAI Lite interface, StableUI, music UI, and docs UI embedded resources, see [Web UI (KoboldAI Lite)](#8.4).

---

## Request Handling and Monitoring

Inference requests are not executed immediately but are placed into a `server_queue` to manage concurrency and hardware constraints.

### The Generation Task
Requests are encapsulated in a `server_task` which contains `task_params` (sampling, context limits) and `server_tokens` [tools/server/server-task.h:129-147]().

### Slot System
The server uses a "Slot" architecture where each `server_slot` represents an independent context state [tools/server/server-context.cpp:51-102]().
*   **State Tracking:** Slots transition through states: `SLOT_STATE_IDLE`, `SLOT_STATE_WAIT_OTHER`, `SLOT_STATE_STARTED`, `SLOT_STATE_PROCESSING_PROMPT`, `SLOT_STATE_DONE_PROMPT`, and `SLOT_STATE_GENERATING` [tools/server/server-context.cpp:100-107]().
*   **Metrics:** Real-time monitoring of tokens per second, queue depth, and memory usage via `/metrics` [tools/server/server.cpp:174]().

For details on request flow, task queue and slots, error handling, logging configuration, metrics, and MCP/server tools integration, see [Request Handling and Monitoring](#8.5).

---
**Sources:**
- [koboldcpp.py:169-176]()
- [embd_res/klite.embd]()
- [embd_res/kcpp_sdui.embd]()
- [tools/server/server.cpp:1-180]()
- [tools/server/server-http.cpp:1-215]()
- [tools/server/server-context.cpp:30-110]()
- [tools/server/server-task.h:1-150]()
- [common/arg.cpp:70-100]()

---

