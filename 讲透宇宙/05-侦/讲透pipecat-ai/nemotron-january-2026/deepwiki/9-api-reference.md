<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · page 9 API Reference · fetched 2026-11-25 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat_bots/llama_cpp_buffered_llm.py](pipecat_bots/llama_cpp_buffered_llm.py)
- [pipecat_bots/magpie_websocket_tts.py](pipecat_bots/magpie_websocket_tts.py)
- [src/nemotron_speech/server.py](src/nemotron_speech/server.py)

</details>



This document provides a comprehensive reference for the three service APIs in the Nemotron Voice Agent system: ASR (Automatic Speech Recognition), TTS (Text-to-Speech), and LLM (Large Language Model). Each service exposes a distinct protocol optimized for its use case.

**Scope**: This page provides an overview of all three APIs, their communication patterns, and common concepts. For detailed protocol specifications, request/response schemas, and implementation examples, see the individual service API pages:

- [ASR WebSocket API](#9.1)
- [TTS WebSocket API](#9.2)
- [LLM HTTP API](#9.3)

For deployment configuration and service setup, see [Local Deployment](#4) and [Cloud Deployment](#5). For client-side integration within bots, see [Bot Implementations](#7).

## Service API Overview

The system exposes three independent service APIs, each designed for its specific streaming and latency requirements:

| Service | Protocol | Default Port | Primary Purpose | Key Features |
|---------|----------|--------------|-----------------|--------------|
| ASR | WebSocket | 8080 | Streaming speech-to-text | Bidirectional streaming, incremental transcripts, soft/hard reset |
| TTS | WebSocket | 8001 | Streaming text-to-speech | Adaptive mode switching, token-by-token input, chunked audio output |
| LLM | HTTP | 8000 | Text generation | Server-Sent Events streaming, KV cache management, multiple backends |

### System-to-Code Mapping: API Interfaces

The following diagram maps the high-level service interfaces to the specific classes and files that implement them.

Title: Service Implementation Map
```mermaid
graph TB
    subgraph "Bot Client (Pipecat Pipeline)"
        NVidiaWebSocketSTTService["NVidiaWebSocketSTTService<br/>(pipecat_bots/)"]
        MagpieWebSocketTTSService["MagpieWebSocketTTSService<br/>(pipecat_bots/magpie_websocket_tts.py)"]
        LLMService["LlamaCppBufferedLLMService<br/>(pipecat_bots/llama_cpp_buffered_llm.py)"]
    end
    
    subgraph "ASR Service Port 8080"
        ASRServer["ASRServer<br/>(src/nemotron_speech/server.py)"]
        ASRWebSocket["WebSocket: /<br/>Health: GET /health"]
    end
    
    subgraph "TTS Service Port 8001"
        TTSServer["MagpieTTSServer<br/>(Modal or Local)"]
        TTSWebSocket["WebSocket: /ws/tts/stream<br/>HTTP: POST /v1/audio/speech"]
    end
    
    subgraph "LLM Service Port 8000"
        LLMServer["llama.cpp / vLLM<br/>(Modal or Local)"]
        LLMEndpoints["llama.cpp: POST /completion<br/>vLLM: POST /v1/chat/completions"]
    end
    
    NVidiaWebSocketSTTService -->|"Binary: PCM Audio<br/>JSON: reset/end"| ASRWebSocket
    ASRWebSocket -->|"JSON: transcripts"| NVidiaWebSocketSTTService
    
    MagpieWebSocketTTSService -->|"JSON: init/text/close<br/>Token-by-token"| TTSWebSocket
    TTSWebSocket -->|"Binary: Audio chunks<br/>JSON: status"| MagpieWebSocketTTSService
    
    LLMService -->|"HTTP POST<br/>JSON: prompt"| LLMEndpoints
    LLMEndpoints -->|"SSE Stream<br/>Token-by-token"| LLMService
    
    ASRServer -.implements.-> ASRWebSocket
    TTSServer -.implements.-> TTSWebSocket
    LLMServer -.implements.-> LLMEndpoints
```

**Sources**: [src/nemotron_speech/server.py:73-82](), [pipecat_bots/magpie_websocket_tts.py:147-188](), [pipecat_bots/llama_cpp_buffered_llm.py:133-186]()

## Communication Patterns

### ASR: Bidirectional Streaming WebSocket

The ASR service maintains a persistent WebSocket connection with per-session state including encoder/decoder caches. Audio streams continuously from client to server, while transcripts stream back asynchronously.

**Key Protocol Features**:
- **Binary messages**: 16-bit PCM audio at 16kHz mono [src/nemotron_speech/server.py:88-88]()
- **JSON control messages**: `reset` with `finalize` parameter for soft/hard reset modes [src/nemotron_speech/server.py:302-311]()
- **Response types**: `transcript` messages with `is_final` and `finalize` flags [src/nemotron_speech/server.py:488-493]()
- **State management**: `ASRSession` dataclass tracks accumulated audio, encoder cache, decoder state [src/nemotron_speech/server.py:38-71]()

Title: ASR Session State and Message Flow
```mermaid
sequenceDiagram
    participant Client as "Bot<br/>(NVidiaWebSocketSTTService)"
    participant Server as "ASR Server<br/>(ASRServer.websocket_handler)"
    
    Client->>Server: "WebSocket Connect"
    Server->>Server: "_init_session()<br/>Initialize encoder/decoder cache"
    Server->>Client: "{'type': 'ready'}"
    
    loop "Continuous Streaming"
        Client->>Server: "Binary: PCM audio chunk"
        Server->>Server: "_handle_audio()<br/>Accumulate & process"
        alt "Enough frames for inference"
            Server->>Server: "_process_chunk()<br/>conformer_stream_step()"
            Server->>Client: "{'type': 'transcript', 'text': '...', 'is_final': false}"
        end
    end
    
    Client->>Server: "{'type': 'reset', 'finalize': false}"
    Note over Server: "Soft reset: return current text"
    Server->>Client: "{'type': 'transcript', 'is_final': true, 'finalize': false}"
    
    Client->>Server: "{'type': 'reset', 'finalize': true}"
    Server->>Server: "_reset_session()<br/>Add padding, keep_all_outputs=True"
    Server->>Client: "{'type': 'transcript', 'is_final': true, 'finalize': true}"
    Server->>Server: "_init_session()<br/>Reset decoder state"
```

**Sources**: [src/nemotron_speech/server.py:38-71](), [src/nemotron_speech/server.py:272-333](), [src/nemotron_speech/server.py:452-574]()

### TTS: Token-Streaming WebSocket with Adaptive Modes

The TTS service receives text tokens incrementally and streams audio chunks asynchronously. It switches modes adaptively: streaming mode for first segment (fast TTFB) and batch mode for subsequent segments (quality).

**Key Protocol Features**:
- **JSON text messages**: `init`, `text`, `close`, `cancel` control messages [pipecat_bots/magpie_websocket_tts.py:161-168]()
- **Binary responses**: 16-bit PCM audio at 22kHz mono [pipecat_bots/magpie_websocket_tts.py:59-59]()
- **JSON status messages**: `stream_created`, `segment_complete`, `done`, `error` [pipecat_bots/magpie_websocket_tts.py:420-477]()
- **Mode switching**: `mode` field in text messages controls streaming vs batch inference [pipecat_bots/magpie_websocket_tts.py:157-160]()

**Sources**: [pipecat_bots/magpie_websocket_tts.py:147-168](), [pipecat_bots/magpie_websocket_tts.py:397-480](), [pipecat_bots/magpie_websocket_tts.py:493-571]()

### LLM: HTTP Streaming with Server-Sent Events

The LLM service uses HTTP POST with streaming responses via Server-Sent Events (SSE). Two backend implementations are supported: llama.cpp with custom buffering and vLLM with OpenAI-compatible API.

**Key Protocol Features**:
- **Request format**: JSON body with `prompt` string (llama.cpp) or `messages` array (OpenAI format) [pipecat_bots/llama_cpp_buffered_llm.py:133-145]()
- **Response format**: SSE stream with token-by-token text deltas
- **Backend modes**: 
  - `LlamaCppBufferedLLMService`: Custom buffering with segment size control [pipecat_bots/llama_cpp_buffered_llm.py:148-156]()
  - `OpenAILLMService`: vLLM with OpenAI-compatible `/v1/chat/completions`
- **Parameters**: `temperature`, `repeat_penalty`, `slot_id` control [pipecat_bots/llama_cpp_buffered_llm.py:157-164]()

**Sources**: [pipecat_bots/llama_cpp_buffered_llm.py:133-186](), [pipecat_bots/llama_cpp_buffered_llm.py:32-60]()

## Message Type Definitions

### ASR Message Types

The ASR WebSocket protocol uses a mix of binary (audio) and JSON (control) messages:

| Direction | Type | Format | Purpose |
|-----------|------|--------|---------|
| Client → Server | Audio | Binary | 16-bit PCM audio at 16kHz [src/nemotron_speech/server.py:88]() |
| Client → Server | `reset`/`end` | JSON | Control message with `finalize` boolean [src/nemotron_speech/server.py:302]() |
| Server → Client | `ready` | JSON | Connection established [src/nemotron_speech/server.py:288]() |
| Server → Client | `transcript` | JSON | Transcription result with `text`, `is_final`, `finalize` fields [src/nemotron_speech/server.py:488]() |

**Sources**: [src/nemotron_speech/server.py:272-333](), [src/nemotron_speech/server.py:452-574]()

### TTS Message Types

The TTS WebSocket protocol supports lifecycle management and adaptive mode switching:

| Direction | Type | Format | Purpose |
|-----------|------|--------|---------|
| Client → Server | `init` | JSON | Initialize voice and language [pipecat_bots/magpie_websocket_tts.py:162]() |
| Client → Server | `text` | JSON | Submit text with mode/preset [pipecat_bots/magpie_websocket_tts.py:163]() |
| Client → Server | `close` | JSON | Flush remaining text and finish [pipecat_bots/magpie_websocket_tts.py:164]() |
| Server → Client | Audio | Binary | 16-bit PCM audio at 22kHz [pipecat_bots/magpie_websocket_tts.py:59]() |
| Server → Client | `segment_complete` | JSON | Segment finished, includes audio_ms [pipecat_bots/magpie_websocket_tts.py:166]() |

**Sources**: [pipecat_bots/magpie_websocket_tts.py:161-168](), [pipecat_bots/magpie_websocket_tts.py:420-477]()

## Audio Format Specifications

### ASR Input Audio
- **Encoding**: 16-bit signed integer PCM
- **Sample Rate**: 16,000 Hz [src/nemotron_speech/server.py:88]()
- **Channels**: 1 (mono)
- **Processing**: Audio is accumulated and processed in chunks defined by `shift_frames` (typically 160ms) [src/nemotron_speech/server.py:161-162]()

**Sources**: [src/nemotron_speech/server.py:88-106]()

### TTS Output Audio
- **Encoding**: 16-bit signed integer PCM
- **Sample Rate**: 22,000 Hz [pipecat_bots/magpie_websocket_tts.py:59]()
- **Channels**: 1 (mono)
- **Post-processing**: `MagpieWebSocketTTSService` handles 22kHz raw audio frames [pipecat_bots/magpie_websocket_tts.py:36-36]()

**Sources**: [pipecat_bots/magpie_websocket_tts.py:59-199]()

## Connection Management

### ASR Session Lifecycle
Each WebSocket connection maintains a `ASRSession` object with persistent state:
- `accumulated_audio`: Audio received so far [src/nemotron_speech/server.py:45-46]()
- `emitted_frames`: Count of frames sent to encoder [src/nemotron_speech/server.py:49-49]()
- `cache_last_channel`/`cache_last_time`: Encoder cache state [src/nemotron_speech/server.py:52-53]()

**Sources**: [src/nemotron_speech/server.py:38-71]()

### TTS Connection State
The `MagpieWebSocketTTSService` manages stream state across multiple text segments:
- `_is_first_segment`: Used for adaptive mode switching (stream vs batch) [pipecat_bots/magpie_websocket_tts.py:228-228]()
- `_gen`: Generation counter to invalidate stale audio from previous turns [pipecat_bots/magpie_websocket_tts.py:230-230]()

**Sources**: [pipecat_bots/magpie_websocket_tts.py:217-234]()

## Health Check Endpoints

| Service | Endpoint | Response |
|---------|----------|----------|
| ASR | `GET /health` | `{"status": "healthy", "model_loaded": true}` [src/nemotron_speech/server.py:660-665]() |

**Sources**: [src/nemotron_speech/server.py:660-665]()

---

