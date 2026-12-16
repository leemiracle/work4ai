<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS-Nano · page 4 Web Application & API · fetched 2026-11-12 -->

# Web Application & API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py
- infer.py
- moss_tts_nano_runtime.py

</details>



The MOSS-TTS-Nano web application is a high-concurrency, [FastAPI](https://fastapi.tiangolo.com/)-based server that provides both a user-friendly web interface and a robust REST API for speech synthesis. It orchestrates the lifecycle of the `NanoTTSService` runtime, manages background model warming, and handles complex streaming state for real-time audio generation.

The server is defined primarily in `app.py`, which serves as the integration point for the model runtime, text normalization pipeline, and asynchronous job management.

### System Architecture Overview

The web application acts as a coordinator between several decoupled sub-systems. When a request arrives, the `app.py` logic ensures the model is loaded, text is normalized, and synthesis is dispatched to the appropriate hardware-optimized thread pool.

#### Web Server Component Map

The following diagram maps the logical components of the web application to their corresponding code entities:

"Web Application Component Mapping"
```mermaid
graph TD
    subgraph "FastAPI Application (app.py)"
        API["REST Endpoints"]
        WM["WarmupManager (app.py:156)"]
        RRM["RequestRuntimeManager (app.py:270)"]
        SJM["Streaming Job Manager"]
    end

    subgraph "Core Services"
        NTTS["NanoTTSService (moss_tts_nano_runtime.py:130)"]
        TNP["Text Normalization (text_normalization_pipeline.py)"]
    end

    API --> RRM
    API --> SJM
    SJM --> NTTS
    RRM --> NTTS
    WM --> NTTS
    API --> TNP
```
Sources: [app.py:26-36](), [app.py:156-160](), [app.py:270-275](), [moss_tts_nano_runtime.py:130]()

### Startup & Lifecycle

Upon initialization, the server performs several non-blocking background tasks to ensure low-latency responses for the first user request.

1.  **Demo Metadata Loading**: The server reads `assets/demo.jsonl` via `_load_demo_entries()` to populate the frontend's voice selection menu [app.py:53-105]().
2.  **Warmup Sequence**: A `WarmupManager` instance is created to pre-load the model weights via `runtime.get_model()` and execute a dummy synthesis via `runtime.warmup()` in a background thread [app.py:156-218](). This ensures that CUDA kernels are initialized and the `NanoTTSService` is ready for immediate use.
3.  **Normalization Readiness**: If `WeTextProcessing` is enabled, the `WeTextProcessingManager` begins its own background initialization to load linguistic rules [app.py:220-225]().

### Sub-System Coordination

The `app.py` server manages three primary sub-systems to handle the complexities of TTS generation:

#### 1. REST API Reference
The server exposes a series of endpoints for both standard "generate-and-download" workflows (e.g., `/api/generate`) and advanced "real-time streaming" workflows (e.g., `/api/generate-stream/start`). It handles multipart file uploads for voice cloning and returns JSON metadata alongside audio binary data.
*   **For details, see [REST API Reference](#4.1)**.

#### 2. Streaming Job Lifecycle
To support low-latency "first-byte" audio, the server implements a `StreamingJob` manager. This system coordinates a background synthesis thread that pushes PCM chunks into an `audio_queue`, which are then consumed by the client via a dedicated streaming endpoint. It tracks `lead_seconds` to ensure the frontend `AudioContext` remains synchronized.
*   **For details, see [Streaming Job Lifecycle](#4.2)**.

#### 3. Runtime & Warmup Management
The `WarmupManager` tracks the model's readiness state [app.py:141-154](), while the `RequestRuntimeManager` dynamically adjusts the execution environment, such as setting `torch.set_num_threads()` based on whether the request is running on CPU [app.py:270-285]().
*   **For details, see [WarmupManager & RequestRuntimeManager](#4.3)**.

### Request Execution Flow

This diagram bridges the Natural Language "Request" to the Code Entities that process it:

"Request Execution Trace"
```mermaid
sequenceDiagram
    participant Client
    participant API as "app.py: POST /api/generate"
    participant RRM as "RequestRuntimeManager:enter_request"
    participant TNP as "shared_prepare_tts_request_texts"
    participant NTTS as "NanoTTSService:synthesize"

    Client->>API: Send Text & Prompt Audio
    API->>RRM: Call enter_request() [app.py:442]
    API->>TNP: Call shared_prepare_tts_request_texts() [app.py:448]
    API->>NTTS: Call synthesize() [app.py:483]
    NTTS-->>API: Return Waveform (NumPy)
    API->>Client: Return Audio (WAV/JSON)
    API->>RRM: Call exit_request() [app.py:516]
```
Sources: [app.py:433-520](), [app.py:270-310](), [text_normalization_pipeline.py:32-36]()

### Configuration & Environment
The web application respects several environment variables and CLI flags passed via `moss-tts-nano serve`. It manages a temporary directory for uploaded voice prompts defined by `PROMPT_UPLOAD_DIR` [app.py:41]() and ensures that generated files are cleaned up according to the runtime policy using `_maybe_delete_file()` [app.py:219]().

Sources: [app.py:1-42](), [app.py:156-230](), [app.py:270-300](), [moss_tts_nano_runtime.py:17-31]()

---

