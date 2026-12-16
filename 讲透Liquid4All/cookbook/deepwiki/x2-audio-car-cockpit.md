<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Audio Car Cockpit · fetched 2026-11-26 -->

# Audio Car Cockpit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/audio-car-cockpit/.gitignore](examples/audio-car-cockpit/.gitignore)
- [examples/audio-car-cockpit/.python-version](examples/audio-car-cockpit/.python-version)
- [examples/audio-car-cockpit/Makefile](examples/audio-car-cockpit/Makefile)
- [examples/audio-car-cockpit/README.md](examples/audio-car-cockpit/README.md)
- [examples/audio-car-cockpit/functions.json](examples/audio-car-cockpit/functions.json)
- [examples/audio-car-cockpit/hf_download.py](examples/audio-car-cockpit/hf_download.py)
- [examples/audio-car-cockpit/pyproject.toml](examples/audio-car-cockpit/pyproject.toml)
- [examples/audio-car-cockpit/server.py](examples/audio-car-cockpit/server.py)
- [examples/audio-car-cockpit/src/__init__.py](examples/audio-car-cockpit/src/__init__.py)
- [examples/audio-car-cockpit/src/checklist.py](examples/audio-car-cockpit/src/checklist.py)
- [examples/audio-car-cockpit/src/connection_manager.py](examples/audio-car-cockpit/src/connection_manager.py)
- [examples/audio-car-cockpit/src/functions.py](examples/audio-car-cockpit/src/functions.py)
- [examples/audio-car-cockpit/src/llamacpp_inference.py](examples/audio-car-cockpit/src/llamacpp_inference.py)
- [examples/audio-car-cockpit/src/settings.py](examples/audio-car-cockpit/src/settings.py)
- [examples/audio-car-cockpit/static/script.js](examples/audio-car-cockpit/static/script.js)

</details>



## Purpose and Scope

This document describes the Audio Car Cockpit application, a specialized demonstration combining **LFM2.5-Audio-1.5B** for speech recognition (ASR) and text-to-speech (TTS) with **LFM2-1.2B-Tool** for function calling to create a voice-controlled car cockpit simulator [examples/audio-car-cockpit/README.md:1-7](). The application runs locally in real-time without cloud API dependencies [examples/audio-car-cockpit/README.md:8]().

The system allows users to control vehicle functions (windows, climate, media, navigation) using natural voice commands processed through `server.py` [examples/audio-car-cockpit/server.py:106-194](), executed via simulated CAN-bus WebSocket messages managed by `ConnectionManager` [examples/audio-car-cockpit/src/connection_manager.py:8-88](), and confirmed via synthesized speech.

**Sources:** [examples/audio-car-cockpit/README.md:1-8](), [examples/audio-car-cockpit/server.py:106-194](), [examples/audio-car-cockpit/src/connection_manager.py:8-88]()

---

## System Overview

The Audio Car Cockpit demonstrates a dual-model architecture where `Tool` and `Audio` LFM models process voice commands and control simulated vehicle functions [examples/audio-car-cockpit/README.md:1-12](). The backend exposes a FastAPI application in `server.py` that communicates with the frontend over WebSockets [examples/audio-car-cockpit/server.py:34-104]().

### Architecture Components

```mermaid
graph TB
    subgraph "Frontend: Car Cockpit UI"
        UI["static/index.html"]
        CONTROLLER["script.js"]
        WS_CLIENT["WebSocketClient"]
    end
    
    subgraph "Backend: FastAPI Server"
        FASTAPI["FastAPI server.py"]
        CONN_MAN["ConnectionManager examples/audio-car-cockpit/src/connection_manager.py"]
        WS_AUDIO["websocket_audio_endpoint server.py"]
        TOOL_RUNTIME["ToolCallingRuntime examples/audio-car-cockpit/src/llamacpp_inference.py"]
    end
    
    subgraph "Inference Engines"
        AUDIO_SERVER["llama-liquid-audio-server"]
        LLAMA_SERVER["llama-server examples/audio-car-cockpit/src/llamacpp_inference.py"]
    end
    
    subgraph "Data Entities"
        FUNCTIONS["functions.json"]
        STATE["VehicleState"]
    end
    
    UI --> CONTROLLER
    CONTROLLER --> WS_CLIENT
    WS_CLIENT <--> CONN_MAN
    CONN_MAN --> TOOL_RUNTIME
    TOOL_RUNTIME --> FUNCTIONS
    TOOL_RUNTIME <--> LLAMA_SERVER
    
    WS_AUDIO <--> AUDIO_SERVER
    WS_AUDIO --> TOOL_RUNTIME
    
    LLAMA_SERVER -.-> STATE
```

**Diagram: Audio Car Cockpit System Architecture**

**Sources:** [examples/audio-car-cockpit/README.md:1-12](), [examples/audio-car-cockpit/server.py:33-108](), [examples/audio-car-cockpit/src/connection_manager.py:8-12]()

---

## Multi-Model Coordination

The application coordinates two inference engines running in parallel:

| Model | Purpose | Server | Port | Model Size |
|-------|---------|--------|------|------------|
| `LFM2.5-Audio-1.5B` | Speech-to-text (ASR) & Text-to-speech (TTS) | `llama-liquid-audio-server` | `8142` (env `AUDIO_SERVER_PORT`) [examples/audio-car-cockpit/Makefile:36]() | 1.5B params, `Q8_0` [examples/audio-car-cockpit/Makefile:63]() |
| `LFM2-1.2B-Tool` | Natural language understanding & Function calling | `llama-server` [examples/audio-car-cockpit/src/llamacpp_inference.py:60]() | Dynamic (`find_available_port`) [examples/audio-car-cockpit/src/llamacpp_inference.py:62]() | 1.2B params, `Q8_0` [examples/audio-car-cockpit/server.py:23]() |

### Voice Processing Pipeline

The `websocket_audio_endpoint()` in `server.py` orchestrates ASR transcription, tool execution via `ToolCallingRuntime`, and audio response synthesis [examples/audio-car-cockpit/server.py:107-194]().

```mermaid
sequenceDiagram
    participant User
    participant UI as "script.js"
    participant Backend as "server.py websocket_audio_endpoint"
    participant AudioSrv as "llama-liquid-audio-server"
    participant ToolSrv as "ToolCallingRuntime llamacpp_inference.py"
    participant ConnMan as "ConnectionManager connection_manager.py"
    
    User->>UI: "VoiceInput(WAV)"
    UI->>Backend: "WebSocket {mode: 'asr', audio: b64}"
    Backend->>AudioSrv: "ASR Request (input_audio)"
    AudioSrv-->>Backend: "Streamed Transcript"
    Backend->>ToolSrv: "completion(transcribed_text)"
    ToolSrv-->>Backend: "Tool Call: carWindows.set(id='fr', open=True)"
    Backend->>ConnMan: "send_rpc_request('carWindows.set', args)"
    ConnMan->>UI: "JSON-RPC Method Call"
    UI-->>ConnMan: "Result: Success"
    Backend->>AudioSrv: "TTS Request ('Opening front window')"
    AudioSrv-->>UI: "Audio Chunk Stream"
    UI->>User: "Audio Playback"
```

**Diagram: Voice Command Processing Flow**

**Sources:** [examples/audio-car-cockpit/server.py:107-194](), [examples/audio-car-cockpit/src/llamacpp_inference.py:151-207](), [examples/audio-car-cockpit/src/connection_manager.py:51-88]()

---

## Build and Deployment System

The application uses a `Makefile` build system to handle platform detection, dependency management via `uv`, and model downloads [examples/audio-car-cockpit/Makefile:1-164]().

### Platform Support

The build target logic inspects `uname -s` and `uname -m` to configure builds [examples/audio-car-cockpit/Makefile:77-98]().

| Platform | Architecture | Audio Server Target | llama-server Source |
|----------|-------------|---------------------|---------------------|
| macOS | `arm64` [examples/audio-car-cockpit/Makefile:88]() | Pre-built zip [examples/audio-car-cockpit/Makefile:150]() | Build from source [examples/audio-car-cockpit/Makefile:182]() |
| Ubuntu | `arm64` / `x64` [examples/audio-car-cockpit/Makefile:90-93]() | Pre-built zip [examples/audio-car-cockpit/Makefile:150]() | Build from source [examples/audio-car-cockpit/Makefile:182]() |
| Linux + ROCm | `x64` [examples/audio-car-cockpit/Makefile:92]() | PR #18641 build [examples/audio-car-cockpit/Makefile:118]() | Build with HIP [examples/audio-car-cockpit/Makefile:114]() |

**Sources:** [examples/audio-car-cockpit/Makefile:77-141](), [examples/audio-car-cockpit/README.md:16-24]()

### Build Configuration Logic

```mermaid
graph TD
    START["make audioserver serve"] --> DETECT_OS["Platform Detection uname"]
    DETECT_OS --> CHECK_ROCM{"HAS_ROCM defined?"}
    
    CHECK_ROCM -->|Yes| ROCM_PATH["Clone PR #18641<br/>CMAKE_ARGS -DGGML_HIP=ON"]
    CHECK_ROCM -->|No| CPU_PATH["Clone main branch<br/>Download runner zip"]
    
    ROCM_PATH --> BUILD_LLAMA["Build llama-server"]
    CPU_PATH --> DOWNLOAD_BINARY["Unzip runners/"]
    
    BUILD_LLAMA --> DOWNLOAD_MODELS["make LFM2.5-Audio-1.5B-GGUF LFM2-1.2B-Tool-GGUF"]
    DOWNLOAD_BINARY --> DOWNLOAD_MODELS
    
    DOWNLOAD_MODELS --> START_AUDIO["make audioserver"]
    DOWNLOAD_MODELS --> START_FASTAPI["make serve"]
```

**Diagram: Build System Decision Tree**

**Sources:** [examples/audio-car-cockpit/Makefile:100-164]()

---

## Tool Calling Runtime

The `ToolCallingRuntime` class in `examples/audio-car-cockpit/src/llamacpp_inference.py` manages execution of tool calls using `LFM2-1.2B-Tool` [examples/audio-car-cockpit/src/llamacpp_inference.py:151-188]().

### ToolCallingRuntime Architecture

```mermaid
graph TB
    subgraph "ToolCallingRuntime Class"
        INIT["__post_init__() load functions.json"]
        TEMPLATE["_apply_template() /apply-template"]
        COMPLETION["completion() /completion"]
        PARSE["Parse Tool Call & Text"]
    end
    
    subgraph "llama-server API"
        APPLY["/apply-template"]
        COMP["/completion"]
    end
    
    subgraph "Data Sources"
        FUNCTIONS_JSON["functions.json"]
        SYSTEM_PROMPT["system_prompt with tool_list_start"]
    end
    
    INIT --> FUNCTIONS_JSON
    INIT --> SYSTEM_PROMPT
    TEMPLATE --> APPLY
    COMPLETION --> COMP
    COMPLETION --> PARSE
```

**Diagram: ToolCallingRuntime Component Structure**

**Sources:** [examples/audio-car-cockpit/src/llamacpp_inference.py:151-207]()

### Function Call Parsing

The system extracts tool calls from model text output using string splitters and Python's `ast` module (`function_to_args`) [examples/audio-car-cockpit/src/llamacpp_inference.py:26-54]().

**Sources:** [examples/audio-car-cockpit/src/llamacpp_inference.py:26-54](), [examples/audio-car-cockpit/src/llamacpp_inference.py:151-207]()

---

## Server Lifecycle Management

`spawn_embedding_runtime` spawns `llama-server` as a managed subprocess, polling the `/health` endpoint until readiness [examples/audio-car-cockpit/src/llamacpp_inference.py:57-124]().

### Spawn and Cleanup Process

```mermaid
stateDiagram-v2
    [*] --> FindPort: "spawn_embedding_runtime()"
    FindPort --> SpawnProcess: "subprocess.Popen(command)"
    SpawnProcess --> HealthCheck: "GET /health (300 tries, 0.5s sleep)"
    HealthCheck --> Ready: "Status 200 OK"
    Ready --> Running: "yield process"
    
    Running --> Terminate: "Context Exit"
    Terminate --> WaitGraceful: "process.wait(timeout=4)"
    WaitGraceful --> SendSIGTERM: "Timeout"
    SendSIGTERM --> Kill: "Timeout"
    Kill --> [*]
```

**Diagram: llama-server Lifecycle State Machine**

**Sources:** [examples/audio-car-cockpit/src/llamacpp_inference.py:57-148]()

---

## Communication Protocol

The application simulates a Controller Area Network (CAN) bus over WebSockets using `ConnectionManager` [examples/audio-car-cockpit/src/connection_manager.py:8-88]().

### Connection Management

| Method | Role | File Reference |
|--------|------|----------------|
| `connect()` | Accepts WebSocket and tracks active connections | [examples/audio-car-cockpit/src/connection_manager.py:14-16]() |
| `send_rpc_request()` | Dispatches JSON-RPC requests and awaits `asyncio.Future` | [examples/audio-car-cockpit/src/connection_manager.py:51-80]() |
| `handle_websocket_message()` | Routes incoming responses or broadcasts messages | [examples/audio-car-cockpit/src/connection_manager.py:25-41]() |

### Cockpit Subsystems

Tools defined in `functions.json` map directly to vehicle subsystems:
- `carWindows`: Window open/close/toggle [examples/audio-car-cockpit/functions.json:1]()
- `media`: Playback controls [examples/audio-car-cockpit/functions.json:1]()
- `climate`: Target temperature and fan speeds [examples/audio-car-cockpit/functions.json:1]()
- `navigation`: Destination routing [examples/audio-car-cockpit/functions.json:1]()
- `audio`: Voice selection [examples/audio-car-cockpit/functions.json:1]()

**Sources:** [examples/audio-car-cockpit/functions.json:1](), [examples/audio-car-cockpit/src/connection_manager.py:8-88]()

---

## Model Download and Caching

`hf_download.py` patches `socket.getaddrinfo` to force IPv4, avoiding WSL2 network stalls during `huggingface_hub` downloads [examples/audio-car-cockpit/hf_download.py:1-35]().

| Model | Target Directory | Purpose |
|-------|------------------|---------|
| `LFM2.5-Audio-1.5B-GGUF` | `./LFM2.5-Audio-1.5B-GGUF/` [examples/audio-car-cockpit/Makefile:64]() | Loaded by `llama-liquid-audio-server` |
| `LFM2-1.2B-Tool-GGUF` | `~/.cache/huggingface/hub/` [examples/audio-car-cockpit/Makefile:68]() | Loaded by `llama-server` via `-hf` flag [examples/audio-car-cockpit/src/llamacpp_inference.py:81]() |

**Sources:** [examples/audio-car-cockpit/hf_download.py:1-35](), [examples/audio-car-cockpit/Makefile:62-70]()

---

## Testing and Debugging

Integration testing routers allow automated verification of the cockpit backend.

| Endpoint | Purpose | File Reference |
|----------|---------|----------------|
| `/checklist/quick-check` | Tests basic window and climate operations | [examples/audio-car-cockpit/src/checklist.py:14-95]() |
| `/checklist/full-system` | Exercises all window, media, and climate tools | [examples/audio-car-cockpit/src/checklist.py:97-198]() |
| `/toolcall/single/{query}` | Tests single-turn tool generation | [examples/audio-car-cockpit/server.py:70-86]() |

**Sources:** [examples/audio-car-cockpit/src/checklist.py:14-198](), [examples/audio-car-cockpit/server.py:70-86]()

---

