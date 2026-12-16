<!-- source: DeepWiki mcp.deepwiki.com · repo fishaudio/fish-speech · page 5 User Interfaces · fetched 2026-11-19 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [awesome_webui/README.md](awesome_webui/README.md)
- [tools/api_server.py](tools/api_server.py)

</details>



Fish Speech provides multiple ways to drive the system depending on whether you require programmatic HTTP integration, scriptable automation via command-line clients, or an interactive browser-based frontend. All user interfaces interact with a shared backend runtime centered around `ModelManager` [tools/server/model_manager.py:11-21]() and `TTSInferenceEngine` [fish_speech/inference_engine/inference.py:1-40]().

The primary interfaces offered by the repository are organized into the following subsystems:

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["Command Line Tools<br/>(tools/api_client.py, tools/tts_sample.py)"]
        WebUI["Awesome WebUI<br/>(awesome_webui/)"]
        API["HTTP API Server<br/>(tools/api_server.py)"]
    end
    
    subgraph "Backend Services"
        Mgr["ModelManager<br/>tools/server/model_manager.py"]
        Views["API Routes<br/>tools/server/views.py"]
        Engine["TTSInferenceEngine<br/>fish_speech/inference_engine/"]
    end
    
    CLI -->|"HTTP / REST"| API
    WebUI -->|"Served at /ui"| API
    API -->|"Routing"| Views
    Views -->|"Lifecycle"| Mgr
    Mgr -->|"Inference"| Engine
```
Sources: `[tools/api_server.py:35-102]`, `[tools/server/views.py:58-211]`, `[tools/server/model_manager.py:11-54]`

---

## 5.1 API Server

The HTTP API server is built using the `Kui` ASGI framework and served via `uvicorn` in `tools/api_server.py`. It handles multi-worker deployments, authentication via `bearer_auth` [tools/api_server.py:39-56](), and binary payload serialization using `msgpack` [tools/api_server.py:75](). The route handlers defined in `tools/server/views.py` expose endpoints for text-to-speech generation (`/v1/tts`), VQGAN encoding/decoding (`/v1/vqgan/encode`, `/v1/vqgan/decode`), reference management (`/v1/references/*`), and health checking (`/v1/health`) [tools/server/views.py:58-211](). 

For full details on request/response schemas, view routes, and exception handling, see [API Server](#5.1).

Sources: `[tools/api_server.py:35-102]`, `[tools/server/views.py:58-211]`, `[tools/server/model_manager.py:11-54]`

---

## 5.2 Command Line Tools

Command-line scripts provide automation and direct evaluation pathways without requiring an active browser or external HTTP client wrapper. These include `tools/api_client.py` for interacting with the REST API, testing utilities such as `tools/tts_sample.py` and `tools/drama3_ref_test.py`, environment configuration references like `API_FLAGS.txt`, and interactive development workflows via Jupyter notebooks (`inference.ipynb`).

For detailed usage instructions, flags, and workflow examples, see [Command Line Tools](#5.2).

Sources: `[tools/api_client.py:1-50]`, `[tools/tts_sample.py:1-30]`

---

## 5.3 Awesome WebUI

The modern user-facing frontend is built as a single-page application using React, TypeScript, and Vite inside the `awesome_webui/` directory. It uses Tailwind CSS and Radix UI primitives for layout and component design. During production builds or server runtime, the static assets are bundled and served directly at the `/ui` route by the API server [tools/server/views.py:61-72]().

For instructions on building the frontend, managing dependencies with npm, and component layouts, see [Awesome WebUI](#5.3).

Sources: `[awesome_webui/README.md:1-44]`, `[tools/server/views.py:61-72]`

---

