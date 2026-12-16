<!-- source: DeepWiki mcp.deepwiki.com · repo kyutai-labs/pocket-tts · page 4 Web Interface · fetched 2026-11-19 -->

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocket_tts/main.py](pocket_tts/main.py)
- [pocket_tts/static/index.html](pocket_tts/static/index.html)
- [scripts/generate_default_voices.py](scripts/generate_default_voices.py)

</details>



## Purpose and Scope

The web interface provides a browser-based user interface for interactive text-to-speech generation with real-time audio streaming. This page documents the web application's architecture, including both the FastAPI backend server and the HTML/JavaScript frontend.

For information about starting the web server from the command line, see [Serve Command](#2.2). For detailed technical information about the client-side streaming audio player implementation, see [StreamingWavPlayer](#4.1), and for audio reading/writing utilities, see [Audio I/O and Formats](#4.2).

Sources: [pocket_tts/static/index.html:1-167](), [pocket_tts/main.py:1-198]()

## Architecture Overview

The web interface consists of two main components:

1. **Backend**: FastAPI server serving both the static HTML interface and the TTS generation API.
2. **Frontend**: Single-page HTML application with JavaScript for user interaction and streaming audio playback.

### Code-to-System Mapping

The following diagram bridges the high-level system components with the specific code entities that implement them.

```mermaid
graph TB
    subgraph "BrowserClient [pocket_tts/static/index.html]"
        HTML["index.html"]
        JS["generateAudio"]
        SWP["StreamingWavPlayer"]
        UI["Tailwind CSS"]
    end
    
    subgraph "FastAPIServer [pocket_tts/main.py]"
        ROOT["root"]
        HEALTH["health"]
        TTS_EP["text_to_speech"]
    end
    
    subgraph "BackendState [pocket_tts/main.py]"
        TTS_MODEL["tts_model"]
    end
    
    subgraph "GenerationPipeline [pocket_tts/main.py]"
        QUEUE["Queue"]
        WRITER["write_to_queue"]
        GENERATOR["generate_data_with_state"]
    end
    
    HTML --> UI
    UI --> JS
    JS --> TTS_EP
    
    TTS_EP --> TTS_MODEL
    TTS_EP --> GENERATOR
    GENERATOR --> QUEUE
    QUEUE --> WRITER
    WRITER --> TTS_MODEL
    
    TTS_EP --> SWP
```

Sources: [pocket_tts/main.py:44-181](), [pocket_tts/static/index.html:115-167]()

## Backend: FastAPI Server

### Server Configuration

The FastAPI application is initialized in [pocket_tts/main.py:51-64]() with CORS middleware to allow cross-origin requests from specific domains:

| Configuration | Value |
|--------------|-------|
| Application name | `Kyutai Pocket TTS API` |
| Allowed origins | `localhost:3000`, `pod1-10007.internal.kyutai.org`, `kyutai.org` |
| CORS credentials | Enabled |
| Default host | `localhost` |
| Default port | `8000` |

Sources: [pocket_tts/main.py:51-64]()

### Endpoints

The server exposes three HTTP endpoints:

#### GET / (root)
Serves the static `index.html` file from [pocket_tts/static/index.html](). It dynamically replaces the `DEFAULT_TEXT_PROMPT` placeholder based on the loaded model's language [pocket_tts/main.py:73-82]().

#### GET /health (health)
Returns a simple health check response `{"status": "healthy"}` [pocket_tts/main.py:85-87]().

#### POST /tts (text_to_speech)
The main TTS generation endpoint. It handles text input and voice selection (via URL or file upload). It returns a `StreamingResponse` that yields WAV data in real-time [pocket_tts/main.py:147-198]().

Sources: [pocket_tts/main.py:73-198]()

### Audio Streaming Implementation

The server uses a multi-threaded approach to bridge the asynchronous FastAPI request handler with the synchronous model generation:

```mermaid
graph TB
    REQUEST["POST /tts"] --> TTS_FUNC["text_to_speech"]
    TTS_FUNC --> GEN_DATA["generate_data_with_state"]
    GEN_DATA --> QUEUE_CREATE["Queue"]
    GEN_DATA --> THREAD_START["Thread"]
    
    subgraph "WorkerThread [pocket_tts/main.py]"
        THREAD_START --> WRITER["write_to_queue"]
        WRITER --> FILE_LIKE["FileLikeToQueue"]
        FILE_LIKE --> MODEL_GEN["generate_audio_stream"]
        MODEL_GEN --> STREAM_CHUNKS["stream_audio_chunks"]
        STREAM_CHUNKS --> QUEUE_PUT["queue.put"]
    end
    
    subgraph "MainThread [pocket_tts/main.py]"
        QUEUE_CREATE --> QUEUE_GET["queue.get"]
        QUEUE_GET --> YIELD["yield data"]
        YIELD --> RESPONSE["StreamingResponse"]
    end
    
    QUEUE_PUT -.-> QUEUE_GET
    RESPONSE --> CLIENT["Client"]
```

The `FileLikeToQueue` class inside `write_to_queue()` [pocket_tts/main.py:98-110]() adapts the queue interface to work like a file object for the `stream_audio_chunks()` function [pocket_tts/main.py:116-118]().

Sources: [pocket_tts/main.py:90-145]()

## Frontend: HTML Interface

### UI Components

The interface consists of several sections defined in [pocket_tts/static/index.html:21-112]():

| Component | Element ID | Purpose |
|-----------|-----------|---------|
| Text input | `text-input` | Multi-line textarea for text to synthesize |
| Voice URL input | `voice-url-input` | Input for `hf://`, `http://`, or predefined voice names |
| Voice WAV upload | `voice-wav-input` | File upload for custom voice cloning |
| Generate button | `generate-btn` | Triggers generation workflow |
| Status display | `status` | Shows generation progress and timing metrics |
| Audio section | `audio-section` | HTML5 audio player and download link |

Sources: [pocket_tts/static/index.html:21-112]()

### Voice Selection Logic

The backend implements a priority system for voice selection [pocket_tts/main.py:168-198]():

1. **URL/Predefined**: If `voice_url` is provided, it validates the URL scheme or predefined name and uses `_cached_get_state_for_audio_prompt()` [pocket_tts/main.py:168-179]().
2. **Uploaded File**: If `voice_wav` is provided, it is saved to a temporary file and processed via `get_state_for_audio_prompt()` [pocket_tts/main.py:180-195]().
3. **Default**: If neither is provided, it falls back to `default_voice_state` [pocket_tts/main.py:196-198]().

Sources: [pocket_tts/main.py:168-198]()

## Child Pages

- **[StreamingWavPlayer](#4.1)**: Details on the JavaScript implementation for low-latency audio playback, WAV header parsing, and Web Audio API buffering.
- **[Audio I/O and Formats](#4.2)**: Documentation on the backend utilities for reading audio files, resampling, and writing streaming WAV format.

---

