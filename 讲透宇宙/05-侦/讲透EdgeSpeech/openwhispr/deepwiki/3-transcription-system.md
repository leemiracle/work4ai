<!-- source: DeepWiki mcp.deepwiki.com · repo OpenWhispr/openwhispr · page 3 Transcription System · fetched 2026-11-25 -->

# Transcription System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers/audioManager.js](src/helpers/audioManager.js)
- [src/hooks/useAudioRecording.js](src/hooks/useAudioRecording.js)
- [src/hooks/useSettings.ts](src/hooks/useSettings.ts)
- [src/models/ModelRegistry.ts](src/models/ModelRegistry.ts)
- [src/services/ReasoningService.ts](src/services/ReasoningService.ts)

</details>



## Purpose and Scope

This document provides a high-level overview of OpenWhispr's transcription system architecture. The system converts audio captured from microphones or files into text, supporting both local model inference and cloud transcription services. It integrates model management, audio recording, processing pipelines, and provider routing, catering to diverse user configurations and hardware environments.

The transcription system covers:

- Audio capture and pre-processing
- Local transcription using Whisper (`whisper.cpp`) and NVIDIA Parakeet (`sherpa-onnx`)
- Cloud transcription via OpenWhispr Cloud and third-party BYOK (Bring Your Own Key) providers
- Model download, caching, and management
- Specialized pipelines for meetings, diarization, and batch file transcription

This page links to child pages for detailed coverage of each subsystem.

---

## System Architecture and Transcription Pipeline

The core transcription logic runs inside the renderer process under the coordination of the `AudioManager` class. It interfaces with native binaries and services primarily via IPC communicating with the Electron main process. The system supports multiple speech-to-text engines and dynamic routing based on user preferences.

### High-Level Component Diagram

```mermaid
graph TB
    subgraph Renderer_Process
        AudioManager["AudioManager<br/>src/helpers/audioManager.js"]
        MediaRecorder["MediaRecorder API<br/>Browser Audio Capture"]
        AudioWorklet["AudioWorkletNode<br/>Streaming Audio Capture"]
        useAudioRecording["useAudioRecording Hook<br/>src/hooks/useAudioRecording.js"]
    end

    subgraph Settings_Store
        SettingsStore["settingsStore.ts<br/>Settings and Transcription Mode"]
    end

    subgraph Main_Process_IPC
        IPC_Whisper["electronAPI.transcribeLocalWhisper<br/>IPC Handler"]
        IPC_Parakeet["electronAPI.transcribeLocalParakeet<br/>IPC Handler"]
        IPC_Cloud["electronAPI.cloudTranscribe<br/>IPC Handler"]
        IPC_Streaming["STREAMING_CLIENT_BY_PROVIDER<br/>src/helpers/ipcHandlers.js"]
    end

    subgraph Main_Process_Managers
        WhisperManager["WhisperManager<br/>src/helpers/whisper.js"]
        ParakeetManager["ParakeetManager<br/>src/helpers/parakeet.js"]
        FFmpegConverter["FFmpeg Audio Converter<br/>src/helpers/ffmpegUtils.js"]
    end

    subgraph Native_Binaries
        WhisperServer["whisper-server<br/>HTTP Server on :8080"]
        SherpaWS["sherpa-onnx-ws<br/>WebSocket Server on :6006"]
    end

    subgraph Cloud_Services
        OpenWhisprCloud["OpenWhispr Cloud API<br/>/api/transcribe"]
        OpenAIAPI["OpenAI Whisper API<br/>whisper-1 model"]
        StreamingAPIs["AssemblyAI, Deepgram, OpenAI Realtime<br/>WebSocket Streaming"]
    end

    useAudioRecording --> AudioManager
    MediaRecorder --> AudioManager
    AudioWorklet --> AudioManager
    AudioManager --> SettingsStore

    AudioManager -->|Local Whisper| IPC_Whisper
    AudioManager -->|Local Parakeet| IPC_Parakeet
    AudioManager -->|OpenWhispr Cloud| IPC_Cloud
    AudioManager -->|Streaming Providers| IPC_Streaming

    IPC_Whisper --> WhisperManager
    IPC_Parakeet --> ParakeetManager

    WhisperManager --> WhisperServer
    ParakeetManager --> SherpaWS

    IPC_Cloud --> OpenWhisprCloud
    AudioManager --> OpenAIAPI
    AudioManager --> StreamingAPIs
```

---

## Transcription Provider Selection and Routing

`AudioManager` dynamically routes audio either locally or to cloud services based on settings such as `transcriptionMode`, `localTranscriptionProvider`, and other flags stored in the centralized settings store.

| Configuration (`transcriptionMode`) | Provider Selected               | Processing Backend                      |
|------------------------------------|-------------------------------|---------------------------------------|
| `"local"` + provider `"whisper"`   | Local Whisper                 | `whisper-server` HTTP API              |
| `"local"` + provider `"nvidia"`    | Local Parakeet                | `sherpa-onnx-ws` WebSocket server      |
| `"openwhispr"`                     | OpenWhispr Cloud              | Managed cloud API with session auth    |
| `"providers"`                     | Bring Your Own Key (BYOK)     | Third-party APIs (OpenAI, Groq, etc.) |
| `"self-hosted"`                   | Custom self-hosted API        | URL-configured OpenAI-compatible server|

The routing logic ensures the correct transcription path is selected and the corresponding IPC handler or API client is invoked. Real-time streaming paths are also supported for low-latency dictation scenarios.

### Real-time Streaming Provider Mapping

| Streaming Provider         | Main Process Client Class         |
|---------------------------|----------------------------------|
| `openai-realtime`          | `OpenAIRealtimeStreaming`         |
| `assemblyai-realtime`      | `AssemblyAiStreaming`             |
| `deepgram-realtime`        | `DeepgramStreaming`               |

---

## Subsystem Overviews and Links to Details

### 3.1 Audio Recording Pipeline

The pipeline handles microphone access and audio capture using Web APIs like MediaRecorder and AudioWorkletNode. The `AudioManager` class manages device selection, audio format conversions (via FFmpeg), and endpoint routing. It implements a "Local Speech Gate" to detect silence and decide when to process audio.

For comprehensive details on the pipeline, device recovery, VAD integration, and audio routing, see [Audio Recording Pipeline](#3.1).

**Sources:** [src/helpers/audioManager.js:1-178](), [src/hooks/useAudioRecording.js:1-157]()

---

### 3.2 Local Whisper Transcription

Locally runs `whisper.cpp` compiled as `whisper-server`, managed by `WhisperManager` in the main process. This subsystem includes model lifecycle management, HTTP API communication, GPU acceleration on CUDA (Windows/Linux) and CoreML (macOS), and fallback mechanisms.

For how the whisper-server is managed, model loading, VAD config, and IPC usage, see [Local Whisper Transcription](#3.2).

**Sources:** [src/helpers/ipcHandlers.js:220-242](), [src/types/electron.ts:219-230]()

---

### 3.3 Local Parakeet (NVIDIA) Transcription

Uses NVIDIA's Parakeet models operating via the `sherpa-onnx-ws` WebSocket server. The `ParakeetManager` handles server lifecycle, model file management, and streaming communication. This option targets English-only with typically faster processing times than Whisper.

For detailed architecture and communication protocol, see [Local Parakeet (NVIDIA) Transcription](#3.3).

**Sources:** [src/models/ModelRegistry.ts:100-114](), [src/helpers/ipcHandlers.js:243-262]()

---

### 3.4 Cloud and Streaming Transcription Services

Supports multiple cloud providers through a unified interface:

- **OpenWhispr Cloud:** Our managed cloud platform with chunking, session management, and usage tracking.
- **BYOK Providers:** OpenAI, Groq, Anthropic, AssemblyAI, Deepgram, Mistral, and others where users supply their own API keys.
- **Streaming APIs:** Real-time transcription using WebSocket APIs for low-latency interaction.

For chunked uploads, REST API multipart handling, streaming fallbacks, and cloud routing, see [Cloud and Streaming Transcription Services](#3.4).

**Sources:** [src/helpers/ipcHandlers.js:153-210](), [src/helpers/audioManager.js:1070-1150]()

---

### 3.5 Model Downloads and Management

The `ModelRegistry` singleton stores metadata about all available transcription and reasoning models, including Whisper and Parakeet variants. The system supports downloading, caching, and progress tracking via the `useModelDownload` React hook.

For model catalog structure, download URLs, and cache management, see [Model Downloads and Management](#3.5).

**Sources:** [src/models/ModelRegistry.ts:1-238]()

---

### 3.6 Meeting Recording and Diarization

Specialized for meeting scenarios, this pipeline includes:

- `MeetingDetectionEngine` for live diarization and speaker identification.
- `AudioActivityDetector` and echo leak prevention.
- Support for system audio capture and acoustic echo cancellation (AEC).
- Meeting UI overlays and notification integration.

For the components managing diarization, AEC helper, and meeting recordings, see [Meeting Recording and Diarization](#3.6).

**Sources:** [src/helpers/ipcHandlers.js:10-20](), [src/types/electron.ts:270-290]()

---

### 3.7 File and Batch Transcription

Supports transcription of uploaded audio files or URLs via batch processing. Uses the `fileTranscription` service and manages a queue (`batchQueueStore`) for processing multiple files asynchronously. Also integrates transcript formatting and optional translation chains.

For details on batch workflows, transcript timestamping, and ASR shim usage, see [File and Batch Transcription](#3.7).

---

## Data Structures and Configuration

### TranscriptionItem

Core entity representing transcribed text with metadata stored in SQLite:

| Field           | Type         | Description                        |
|-----------------|--------------|----------------------------------|
| `text`          | string       | Final cleaned transcription text |
| `raw_text`      | string       | Raw STT engine output             |
| `provider`      | string       | Transcription provider identifier|
| `status`        | enum         | Transcription process status      |
| `error_code`    | enum         | Error classification (optional)  |

### STT Configuration

The `getSttConfig` IPC method supplies parameters for initializing audio capture and transcription pipelines in the renderer, including model paths, language settings, and provider endpoints.

---

# Summary

OpenWhispr's transcription system is a modular, configurable pipeline supporting a rich set of local and cloud transcription engines, real-time streaming, model management, and meeting-specific processing. It is built around the `AudioManager` class, assisted by IPC and native binaries to ensure performance and flexibility.

For deep dives into individual components, refer to the linked child pages:

- [Audio Recording Pipeline](#3.1)
- [Local Whisper Transcription](#3.2)
- [Local Parakeet (NVIDIA) Transcription](#3.3)
- [Cloud and Streaming Transcription Services](#3.4)
- [Model Downloads and Management](#3.5)
- [Meeting Recording and Diarization](#3.6)
- [File and Batch Transcription](#3.7)

---

**Sources:**  
[src/helpers/audioManager.js:1-178](),  
[src/hooks/useAudioRecording.js:1-157](),  
[src/models/ModelRegistry.ts:1-238](),  
[src/helpers/ipcHandlers.js:10-80](),  
[src/helpers/ipcHandlers.js:150-210](),  
[src/types/electron.ts:1-40](),  
[src/helpers/whisper.js:1-60](),  
[src/helpers/parakeet.js:1-60]()

---

