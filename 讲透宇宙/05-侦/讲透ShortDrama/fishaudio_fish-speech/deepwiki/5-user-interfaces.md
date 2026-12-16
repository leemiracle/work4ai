<!-- source: DeepWiki mcp.deepwiki.com · repo fishaudio/fish-speech · page 5 User Interfaces · fetched 2026-11-12 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- fish_speech/inference_engine/reference_loader.py
- fish_speech/text/__init__.py
- tools/api_server.py
- tools/llama/quantize.py
- tools/run_webui.py
- tools/server/model_manager.py
- tools/server/model_utils.py
- tools/server/views.py

</details>



Fish Audio S2 provides four distinct user interfaces for interacting with the TTS system: **Command Line Tools** for scripting and automation, a **Gradio Web UI** for interactive experimentation, a modern **React-based Web UI** for a production-grade frontend experience, and a **REST API Server** for integration. Each interface is designed for different use cases but shares the same underlying inference engine and model management infrastructure.

For detailed information about each interface, see:
- Command-line usage and scripts: [Command Line Tools](#5.1)
- Interactive web interfaces: [Web UI (Gradio and React)](#5.2)  
- Production REST API: [API Server](#5.3)

## Interface Overview

Fish Audio S2 offers multiple ways to generate speech and manage models:

| Interface | Primary Use Case | Technology | Port/Access | Streaming |
|-----------|-----------------|------------|-------------|-----------|
| **CLI Tools** | Batch processing, development | Python Scripts | Direct | No |
| **Gradio WebUI** | Rapid testing, local usage | Gradio (Python) | 7860 | No |
| **React WebUI** | Production frontend, modern UX | React/TS/Vite | 8080 (`/ui`) | Yes |
| **REST API** | Integration, deployment | Kui (ASGI) | 8080 | Yes |

### Command Line Interface
Direct Python scripts for running inference, preprocessing data, and managing models. Key tools include `tools/llama/generate.py` for semantic token generation and `tools/llama/quantize.py` for model optimization via `WeightOnlyInt8QuantHandler` [tools/llama/quantize.py:190-209](). Best for automated workflows and batch processing.

### Web UI (Gradio)
The legacy browser-based interface built with Gradio, launched via `tools/run_webui.py`. It initializes a `TTSInferenceEngine` [tools/run_webui.py:77-82]() and provides interactive controls for model selection and reference audio upload. It supports `cuda`, `mps`, `xpu`, and `cpu` backends [tools/run_webui.py:48-57]().

### Awesome Web UI (React)
A modern, high-performance web interface located in `awesome_webui/`. It is served by the API server at the `/ui` endpoint [tools/server/views.py:61-72](). If the built static files exist at `awesome_webui/dist/index.html`, the server provides the production frontend directly [tools/server/views.py:67-68]().

### REST API Server
Production-ready HTTP server built with Kui at `tools/api_server.py`. Exposes RESTful endpoints for TTS generation, VQGAN encoding/decoding, and reference voice management [tools/server/views.py:57-188](). It uses `uvicorn` as the ASGI server and supports multi-worker configurations [tools/api_server.py:138-145]().

## Architecture

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI Tools<br/>(generate.py, quantize.py)"]
        Gradio["Gradio WebUI<br/>tools/run_webui.py"]
        ReactUI["Awesome WebUI<br/>awesome_webui/ (React)"]
        APIServer["API Server<br/>tools/api_server.py"]
    end
    
    subgraph "Shared Infrastructure"
        ModelMgr["ModelManager<br/>tools/server/model_manager.py"]
        Engine["TTSInferenceEngine<br/>fish_speech/inference_engine/"]
        RefLoader["ReferenceLoader<br/>reference_loader.py"]
    end
    
    subgraph "Core Models"
        Llama["Llama Model<br/>(launch_thread_safe_queue)"]
        Decoder["DAC/VQGAN Decoder<br/>(load_decoder_model)"]
    end
    
    subgraph "Storage"
        Checkpoints[("checkpoints/")]
        References[("references/")]
    end
    
    CLI -.direct.-> Llama
    Gradio --> Engine
    ReactUI --> APIServer
    APIServer --> ModelMgr
    
    ModelMgr --> Engine
    Engine --> RefLoader
    Engine --> Llama
    Engine --> Decoder
    
    RefLoader --> References
    ModelMgr --> Checkpoints
```

**Sources**: [tools/api_server.py:87-97](), [tools/run_webui.py:77-82](), [tools/server/model_manager.py:11-54](), [tools/server/views.py:61-72](), [tools/run_webui.py:60-72]()

## Shared Components

### ModelManager
The `ModelManager` class [tools/server/model_manager.py:11-21]() centralizes model lifecycle management for the API. It is used to handle:
- **Model Loading**: Initializes the `llama_queue` via `launch_thread_safe_queue` and the `decoder_model` [tools/server/model_manager.py:56-78]().
- **Device Management**: Automatically detects and handles placement on `cuda`, `mps`, or `cpu` [tools/server/model_manager.py:31-37]().
- **Warm-up**: Performs a dry-run inference using `ServeTTSRequest` to avoid first-time latency [tools/server/model_manager.py:80-93]().

### TTSInferenceEngine
The `TTSInferenceEngine` orchestrates the complete pipeline. In the API server, it is accessed via `app.state.model_manager.tts_inference_engine` [tools/server/views.py:153-155](). It coordinates:
1. **Reference Loading**: Managed via the `ReferenceLoader` component [fish_speech/inference_engine/reference_loader.py:23-29]().
2. **Generation**: Producing audio from text and references, supporting both synchronous and asynchronous inference [tools/server/views.py:173-197]().

### ReferenceLoader
Manages voice cloning references [fish_speech/inference_engine/reference_loader.py:23-31]():
- **Caching**: Uses `ref_by_id` and `ref_by_hash` (SHA256) to avoid redundant VQ encoding [fish_speech/inference_engine/reference_loader.py:29-30, 105-120]().
- **Persistence**: Saves new references to the `references/` directory, requiring both an audio file and a `.lab` text file [fish_speech/inference_engine/reference_loader.py:70-71, 180-184]().
- **Audio Processing**: Handles resampling and mono-conversion via `torchaudio` [fish_speech/inference_engine/reference_loader.py:141-153]().

**Sources**: [tools/server/model_manager.py:11-54](), [fish_speech/inference_engine/reference_loader.py:23-131](), [tools/server/views.py:153-155](), [tools/server/model_utils.py:51-56]()

## API Request/Response Flow

The API server uses Pydantic schemas for validation and supports efficient binary protocols.

```mermaid
sequenceDiagram
    participant Client as Web Browser / Script
    participant API as API Server (tools/api_server.py)
    participant View as views.py (tts route)
    participant Engine as TTSInferenceEngine
    
    Client->>API: POST /v1/tts (ServeTTSRequest)
    API->>View: Invoke tts()
    View->>Engine: inference_async(req, engine)
    Engine-->>View: yield audio chunks
    View-->>API: StreamResponse (audio/wav)
    API-->>Client: Binary stream
```

**Sources**: [tools/server/views.py:146-181](), [tools/server/api_utils.py:39-44](), [tools/api_server.py:69-77]()

### Request Schema
The `ServeTTSRequest` includes:
- `text`: Input text for synthesis [tools/server/views.py:159]().
- `references`: List of `ServeReferenceAudio` objects.
- `streaming`: Boolean to enable chunked delivery via `StreamResponse` [tools/server/views.py:173-180]().
- `format`: Output format, where streaming specifically requires `wav` [tools/server/views.py:166-170]().

### Serialization
The server handles multiple content types via `MsgPackRequest` [tools/api_server.py:75]():
- `application/msgpack`: High-performance binary serialization using `ormsgpack` [tools/server/views.py:104-107, 135-138]().
- `application/json`: Standard JSON for web compatibility.

**Sources**: [tools/server/views.py:146-197](), [tools/api_server.py:68-77](), [tools/server/api_utils.py:27]()

## API Endpoints

The server exposes endpoints for full TTS and Codec control [tools/server/views.py:58-206]():

| Category | Endpoint | Method | Description |
|----------|----------|--------|-------------|
| **Core** | `/v1/tts` | POST | Text-to-speech generation [tools/server/views.py:146]() |
| **Codec** | `/v1/vqgan/encode` | POST | Audio to VQ tokens via `cached_vqgan_batch_encode` [tools/server/views.py:86-98]() |
| **Codec** | `/v1/vqgan/decode` | POST | VQ tokens to audio via `batch_vqgan_decode` [tools/server/views.py:115-128]() |
| **Refs** | `/v1/references/add` | POST | Add a reference voice (ID, audio, text) [tools/server/views.py:208-211]() |
| **System** | `/v1/health` | GET/POST | Service health check [tools/server/views.py:75-83]() |
| **UI** | `/ui` | GET | Serves the React-based Awesome WebUI [tools/server/views.py:61-72]() |

**Sources**: [tools/server/views.py:58-211](), [tools/server/model_utils.py:55-86]()

## Authentication
The API server includes a `bearer_auth` middleware [tools/api_server.py:39-56]():
- If `api_key` is configured in `args`, the `verify` function checks the `Authorization` header [tools/api_server.py:40-43, 48-49]().
- Requests failing authentication raise an `HTTPException` with status 401 [tools/api_server.py:42]().

**Sources**: [tools/api_server.py:35-56]()

---

