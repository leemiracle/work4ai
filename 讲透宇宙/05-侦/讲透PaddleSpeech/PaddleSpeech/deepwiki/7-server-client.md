<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleSpeech · page 7 Server & Client · fetched 2026-11-25 -->

# Server & Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/speech_server/README.md](demos/speech_server/README.md)
- [demos/speech_server/README_cn.md](demos/speech_server/README_cn.md)
- [demos/speech_server/conf/application.yaml](demos/speech_server/conf/application.yaml)
- [demos/speech_server/conf/conformer_talcs_application.yaml](demos/speech_server/conf/conformer_talcs_application.yaml)
- [demos/streaming_asr_server/README.md](demos/streaming_asr_server/README.md)
- [demos/streaming_asr_server/README_cn.md](demos/streaming_asr_server/README_cn.md)
- [demos/streaming_tts_server/README.md](demos/streaming_tts_server/README.md)
- [demos/streaming_tts_server/README_cn.md](demos/streaming_tts_server/README_cn.md)
- [demos/streaming_tts_server/client.sh](demos/streaming_tts_server/client.sh)
- [demos/streaming_tts_server/conf/tts_online_application.yaml](demos/streaming_tts_server/conf/tts_online_application.yaml)
- [demos/streaming_tts_server/conf/tts_online_ws_application.yaml](demos/streaming_tts_server/conf/tts_online_ws_application.yaml)
- [demos/streaming_tts_server/server.sh](demos/streaming_tts_server/server.sh)
- [examples/other/g2p/get_g2p_data.py](examples/other/g2p/get_g2p_data.py)
- [examples/other/g2p/path.sh](examples/other/g2p/path.sh)
- [examples/other/tn/path.sh](examples/other/tn/path.sh)
- [paddlespeech/server/__init__.py](paddlespeech/server/__init__.py)
- [paddlespeech/server/base_commands.py](paddlespeech/server/base_commands.py)
- [paddlespeech/server/bin/__init__.py](paddlespeech/server/bin/__init__.py)
- [paddlespeech/server/bin/paddlespeech_client.py](paddlespeech/server/bin/paddlespeech_client.py)
- [paddlespeech/server/bin/paddlespeech_server.py](paddlespeech/server/bin/paddlespeech_server.py)
- [paddlespeech/server/engine/asr/__init__.py](paddlespeech/server/engine/asr/__init__.py)
- [paddlespeech/server/engine/asr/python/__init__.py](paddlespeech/server/engine/asr/python/__init__.py)
- [paddlespeech/server/engine/engine_factory.py](paddlespeech/server/engine/engine_factory.py)
- [paddlespeech/server/engine/engine_warmup.py](paddlespeech/server/engine/engine_warmup.py)
- [paddlespeech/server/engine/tts/__init__.py](paddlespeech/server/engine/tts/__init__.py)
- [paddlespeech/server/engine/tts/paddleinference/__init__.py](paddlespeech/server/engine/tts/paddleinference/__init__.py)
- [paddlespeech/server/entry.py](paddlespeech/server/entry.py)
- [paddlespeech/server/restful/api.py](paddlespeech/server/restful/api.py)
- [paddlespeech/server/restful/request.py](paddlespeech/server/restful/request.py)
- [paddlespeech/server/restful/response.py](paddlespeech/server/restful/response.py)
- [paddlespeech/server/util.py](paddlespeech/server/util.py)
- [paddlespeech/server/utils/audio_handler.py](paddlespeech/server/utils/audio_handler.py)
- [utils/gen_duration_from_textgrid.py](utils/gen_duration_from_textgrid.py)

</details>



This page provides a comprehensive overview of the server-client architecture in PaddleSpeech, which enables speech services such as ASR (Automatic Speech Recognition), TTS (Text-to-Speech), CLS (Audio Classification), and more to be deployed as accessible services. For information about specific speech tasks, see the dedicated pages: [Speech-to-Text (ASR)](#3), [Text-to-Speech (TTS)](#4), [Speaker Verification & Audio Tasks](#6), etc.

## Architecture Overview

The PaddleSpeech server-client system follows a modular architecture that allows for flexible deployment and communication options. The system supports both HTTP (RESTful) and WebSocket protocols, with the latter being particularly important for streaming services.

```mermaid
graph TD
    subgraph "Client Components"
        CLI["paddlespeech_client"] --> |Command Line| ClientExecutors["Client Executors"]
        PythonAPI["Python API"] --> ClientExecutors
        
        ClientExecutors --> ASRClientExecutor["ASRClientExecutor"]
        ClientExecutors --> ASROnlineClientExecutor["ASROnlineClientExecutor"]
        ClientExecutors --> TTSClientExecutor["TTSClientExecutor"]
        ClientExecutors --> TTSOnlineClientExecutor["TTSOnlineClientExecutor"]
        ClientExecutors --> CLSClientExecutor["CLSClientExecutor"]
        ClientExecutors --> VectorClientExecutor["VectorClientExecutor"]
        
        ASRClientExecutor --> |HTTP| ASRHTTPHandler["ASRHTTPHandler"]
        ASROnlineClientExecutor --> |WebSocket| ASRWSHandler["ASRWsAudioHandler"]
        TTSClientExecutor --> |HTTP| TTSHTTPRequest["HTTP Request"]
        TTSOnlineClientExecutor --> |HTTP/WebSocket| TTSHandler["TTSHandler"]
        CLSClientExecutor --> |HTTP| CLSHTTPRequest["HTTP Request"]
        VectorClientExecutor --> |HTTP| VectorHTTPHandler["VectorHTTPHandler"]
    end
    
    ASRHTTPHandler --> |HTTP| ServerApp["FastAPI App"]
    ASRWSHandler --> |WebSocket| ServerApp
    TTSHTTPRequest --> |HTTP| ServerApp
    TTSHandler --> |HTTP/WebSocket| ServerApp
    CLSHTTPRequest --> |HTTP| ServerApp
    VectorHTTPHandler --> |HTTP| ServerApp
    
    subgraph "Server Components"
        ConfigFile["YAML Config File"] --> ServerExecutor["ServerExecutor"]
        ServerExecutor --> |Initialize| ServerApp
        
        ServerApp --> HTTPRouter["RESTful API Router"]
        ServerApp --> WSRouter["WebSocket API Router"]
        
        HTTPRouter --> |"/paddlespeech/asr"| ASRHTTPEndpoint["ASR HTTP Endpoint"]
        HTTPRouter --> |"/paddlespeech/tts"| TTSHTTPEndpoint["TTS HTTP Endpoint"]
        HTTPRouter --> |"/paddlespeech/cls"| CLSHTTPEndpoint["CLS HTTP Endpoint"]
        HTTPRouter --> |"/paddlespeech/vector"| VectorHTTPEndpoint["Vector HTTP Endpoint"]
        HTTPRouter --> |"/paddlespeech/text"| TextHTTPEndpoint["Text HTTP Endpoint"]
        
        WSRouter --> |"/paddlespeech/asr/streaming"| ASRWSEndpoint["ASRWsAudioHandler"]
        WSRouter --> |"/paddlespeech/tts/streaming"| TTSWSEndpoint["TTS WebSocket Endpoint"]
        
        ServerExecutor --> |"init_engine_pool"| EnginePool["engine_pool"]
        EnginePool --> ASREngine["ASREngine"]
        EnginePool --> TTSEngine["TTSEngine"]
        EnginePool --> CLSEngine["CLSEngine"]
        EnginePool --> VectorEngine["VectorEngine"]
        EnginePool --> TextEngine["TextEngine"]
    end
```

Sources:
- [paddlespeech/server/bin/paddlespeech_server.py:39-117]()
- [paddlespeech/server/bin/paddlespeech_client.py:40-43]()
- [paddlespeech/server/engine/engine_factory.py:21-69]()
- [paddlespeech/server/engine/engine_pool.py:1-25]()
- [paddlespeech/server/restful/api.py:1-50]()
- [paddlespeech/server/utils/audio_handler.py:74-97]()

## Engine Factory and Engine Types

The `EngineFactory` is a static utility that creates specific engine instances based on the task name and the requested engine type (e.g., `python`, `inference`, `online-onnx`). This configuration-driven design allows users to switch between experimental dynamic graph models and high-performance deployment models without changing application logic.

```mermaid
graph TD
    EF["EngineFactory.get_engine"] --> |"asr, python"| ASRPY["ASREngine (python)"]
    EF --> |"asr, inference"| ASRINF["ASREngine (inference)"]
    EF --> |"asr, online-onnx"| ASRONNX["ASREngine (online-onnx)"]
    
    EF --> |"tts, python"| TTSPY["TTSEngine (python)"]
    EF --> |"tts, inference"| TTSINF["TTSEngine (inference)"]
    EF --> |"tts, online-onnx"| TTSONNX["TTSEngine (online-onnx)"]
    
    EF --> |"cls, python"| CLSPY["CLSEngine (python)"]
    EF --> |"text, python"| TEXTPY["TextEngine (python)"]
    EF --> |"vector, python"| VECPY["VectorEngine (python)"]
    EF --> |"acs, python"| ACSPY["ACSEngine (python)"]
```

Sources:
- [paddlespeech/server/engine/engine_factory.py:21-69]()
- [paddlespeech/server/engine/engine_pool.py:1-25]()

## Server Implementation

The server is built on **FastAPI** and uses **Uvicorn** as the ASGI server. It supports a "warm-up" mechanism during startup to ensure that models are loaded and ready for the first request.

### ServerExecutor
The `ServerExecutor` handles the lifecycle of the service, including loading the YAML configuration, initializing the `engine_pool`, setting up routers for the chosen protocol (HTTP or WebSocket), and performing model warm-ups.

### Configuration
Configurations are managed via YAML files (e.g., `application.yaml`). Key parameters include:
- `engine_list`: Defines which services to start (e.g., `asr_python`, `tts_inference`).
- `protocol`: Sets the global communication protocol (`http` or `websocket`).
- `device`: Specifies the execution device (`cpu` or `gpu:id`) for each engine.

For details, see [Server Setup & Configuration](#7.1).

Sources:
- [paddlespeech/server/bin/paddlespeech_server.py:52-117]()
- [paddlespeech/server/engine/engine_warmup.py:1-30]()
- [demos/speech_server/conf/application.yaml:6-12]()

## Client Implementation

The `paddlespeech_client` provides a unified interface to interact with the server. It encapsulates complex logic such as audio chunking for streaming, Base64 encoding/decoding, and Pydantic-based request/response validation.

### Client Executors
| Executor | Task | Protocol |
| :--- | :--- | :--- |
| `ASRClientExecutor` | Offline Recognition | HTTP |
| `ASROnlineClientExecutor` | Streaming Recognition | WebSocket |
| `TTSClientExecutor` | Offline Synthesis | HTTP |
| `TTSOnlineClientExecutor` | Streaming Synthesis | HTTP / WebSocket |
| `CLSClientExecutor` | Audio Classification | HTTP |
| `VectorClientExecutor` | Speaker Verification | HTTP |

For details, see [Client Commands & APIs](#7.2).

Sources:
- [paddlespeech/server/bin/paddlespeech_client.py:46-430]()
- [paddlespeech/server/restful/response.py:32-264]()

## Request-Response Flow

### HTTP Flow
Used for offline tasks where the full audio or text is processed at once.
1. Client sends a JSON request (often containing Base64 encoded audio).
2. FastAPI router directs the request to the specific `ASREngine` or `TTSEngine`.
3. Server returns a structured JSON response (e.g., `ASRResponse` or `TTSResponse`).

### WebSocket Flow (Streaming)
Used for real-time applications like Live Captioning or Streaming Synthesis.
1. **Handshake**: Client sends a start signal with metadata (sample rate, format).
2. **Streaming**: Client sends audio chunks (PCM bytes). The server processes these via `ASRWsAudioHandler` and returns partial transcripts.
3. **End**: Client sends an end signal to receive the final result.

For details, see [Streaming Services](#7.3).

Sources:
- [paddlespeech/server/utils/audio_handler.py:149-198]()
- [paddlespeech/server/restful/response.py:36-95]()

## Usage Examples

### Starting the Server
```bash
paddlespeech_server start --config_file ./conf/application.yaml
```

### Calling from Python API
```python
from paddlespeech.server.bin.paddlespeech_client import ASRClientExecutor
asrclient_executor = ASRClientExecutor()
res = asrclient_executor(input="./zh.wav", server_ip="127.0.0.1", port=8090)
```

Sources:
- [demos/speech_server/README.md:35-37]()
- [demos/speech_server/README.md:131-142]()

---

