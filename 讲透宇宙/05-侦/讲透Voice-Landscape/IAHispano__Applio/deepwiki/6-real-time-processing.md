<!-- source: DeepWiki mcp.deepwiki.com · repo IAHispano/Applio · page 6 Real-time Processing · fetched 2026-12-09 -->

# Real-time Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rvc/realtime/audio.py](rvc/realtime/audio.py)
- [rvc/realtime/callbacks.py](rvc/realtime/callbacks.py)
- [rvc/realtime/client.py](rvc/realtime/client.py)
- [rvc/realtime/core.py](rvc/realtime/core.py)
- [rvc/realtime/pipeline.py](rvc/realtime/pipeline.py)
- [rvc/realtime/utils/torch.py](rvc/realtime/utils/torch.py)
- [rvc/realtime/utils/vad.py](rvc/realtime/utils/vad.py)
- [rvc/realtime/worker.py](rvc/realtime/worker.py)
- [tabs/realtime/main.js](tabs/realtime/main.js)
- [tabs/realtime/realtime.py](tabs/realtime/realtime.py)

</details>



The real-time processing system enables live voice conversion in Applio, allowing users to convert their voice as they speak with minimal latency. This system processes audio input from microphones or other devices, applies RVC voice conversion models, and outputs the transformed audio to speakers, virtual cables, or monitoring devices.

For batch voice conversion, see [Inference System](#5). For training models used in real-time processing, see [Training System](#4).

## Architecture Overview

The real-time processing system consists of several interconnected components working together to achieve low-latency voice conversion. It utilizes a worker-process model to separate the heavy ML inference from the audio I/O handling.

```mermaid
graph TB
    subgraph "Audio Input Layer"
        InputDevice["Input Audio Device"]
        AudioStream["Audio (sounddevice)"]
        InputGain["Input Gain Control"]
    end
    
    subgraph "Orchestration & Workers"
        AudioCallbacks["AudioCallbacks"]
        VoiceChangerWorker["VoiceChangerWorker (Multiprocessing)"]
        VoiceChanger["VoiceChanger (core)"]
    end
    
    subgraph "Processing Pipeline"
        Realtime["Realtime (core)"]
        Pipeline["Realtime_Pipeline"]
        RealtimeVC["RealtimeVoiceConverter"]
    end
    
    subgraph "Audio Analysis"
        VAD["VADProcessor"]
        TorchGate["TorchGate (Noise Reduction)"]
        Pedalboard["Pedalboard (Post-processing)"]
    end
    
    subgraph "Voice Conversion"
        F0Extraction["F0 Extraction (RMVPE/FCPE)"]
        Hubert["HubertModelWithFinalProj"]
        IndexRetrieval["IndexWrapper (FAISS)"]
        Synthesizer["Synthesizer (net_g)"]
    end
    
    subgraph "Audio Output Layer"
        PhaseVocoder["phase_vocoder (Crossfading)"]
        SOLA["SOLA Algorithm"]
        OutputDevice["Output Audio Device"]
    end
    
    InputDevice --> AudioStream
    AudioStream --> AudioCallbacks
    AudioCallbacks --> VoiceChangerWorker
    VoiceChangerWorker --> VoiceChanger
    VoiceChanger --> Realtime
    
    Realtime --> Pipeline
    Pipeline --> RealtimeVC
    
    Realtime --> VAD
    Realtime --> TorchGate
    Realtime --> Pedalboard
    
    Pipeline --> F0Extraction
    Pipeline --> Hubert
    Pipeline --> IndexRetrieval
    RealtimeVC --> Synthesizer
    
    VoiceChanger --> PhaseVocoder
    PhaseVocoder --> SOLA
    SOLA --> OutputDevice
```

**Real-time Processing System Architecture**

Sources: [rvc/realtime/callbacks.py:12-79](), [rvc/realtime/worker.py:13-50](), [rvc/realtime/core.py:98-172](), [rvc/realtime/pipeline.py:95-127]()

## Core Components

### RealtimeVoiceConverter
The `RealtimeVoiceConverter` class handles the loading of the RVC model weights and the initialization of the `Synthesizer` generator network. It is optimized for low-latency inference by stripping unnecessary parametrizations from the model after loading.

For details, see [Real-time Architecture](#6.1).

Sources: [rvc/realtime/pipeline.py:22-93]()

### Realtime_Pipeline
The `Realtime_Pipeline` manages the inference flow, including pitch (F0) extraction using methods like `RMVPE` or `FCPE`, and feature extraction via `Hubert`. It also handles the integration of the `IndexWrapper` for speaker embedding retrieval.

For details, see [Real-time Architecture](#6.1).

Sources: [rvc/realtime/pipeline.py:95-200]()

### VoiceChanger and Worker Lifecycle
The `VoiceChanger` class (in `core.py`) manages the `SOLA` (Synchronized Overlap-Add) algorithm and crossfade windows to ensure smooth audio transitions. To prevent blocking the UI or audio streams, the `VoiceChangerWorker` runs this logic in a separate `multiprocessing` loop, communicating via `input_q` and `output_q`.

For details, see [Real-time Architecture](#6.1).

Sources: [rvc/realtime/core.py:229-260](), [rvc/realtime/worker.py:13-49]()

## Audio Device Management

### sounddevice Integration
Applio uses the `sounddevice` library to interface with hardware. The `list_audio_device` function queries available hardware and filters them into `audio_input_device` and `audio_output_device` lists.

| Class/Function | Purpose |
|----------------|---------|
| `ServerAudioDevice` | Dataclass storing device index, name, and host API. |
| `list_audio_device()` | Queries PortAudio for all available devices. |
| `resolve_sample_rate()` | Determines the optimal rate (e.g., 48kHz) for the selected device. |

For details, see [Audio Device Management](#6.2).

Sources: [rvc/realtime/audio.py:16-96](), [rvc/realtime/audio.py:99-118]()

### Client-Side Processing (FastAPI & Weblets)
Applio supports a FastAPI-based client mode where audio processing is offloaded. On the web side, `AudioWorkletProcessor` nodes (`input-processor` and `playback-processor`) handle high-performance audio buffering in the browser to maintain a stable stream to the server.

For details, see [Audio Device Management](#6.2).

Sources: [rvc/realtime/client.py:13-19](), [tabs/realtime/main.js:53-169]()

## Performance Optimization

### Latency and VAD
To minimize latency, the system uses several strategies:
- **Voice Activity Detection (VAD):** The `VADProcessor` uses `webrtcvad` to skip inference on silent frames, significantly reducing GPU load.
- **Chunk Size Tuning:** Users can adjust the `block_frame` size to balance between low latency and audio stability.
- **Noise Reduction:** `TorchGate` provides real-time noise suppression before the conversion stage.

For details, see [Performance Optimization](#6.3).

Sources: [rvc/realtime/utils/vad.py:5-25](), [rvc/realtime/core.py:156-163](), [rvc/realtime/worker.py:87-97]()

### SOLA and Crossfading
To prevent "clicks" and "pops" during real-time conversion, the `VoiceChanger` implements a `phase_vocoder` and `SOLA` algorithm. It maintains a `sola_buffer` and applies `fade_in_window` / `fade_out_window` to overlapping chunks.

For details, see [Performance Optimization](#6.3).

Sources: [rvc/realtime/core.py:34-95](), [rvc/realtime/core.py:274-342]()

## Configuration and Settings

### Dynamic Parameter Hot-Swapping
The system supports updating parameters without restarting the audio stream. The `_apply_config` function in the worker loop handles hot-swapping:
- **Model Hot-swap:** Reloading `.pth` weights via `vc.load_model()`.
- **Index Update:** Updating the `IndexWrapper` for retrieval strength.
- **F0 Method:** Switching between `rmvpe` and `fcpe` on the fly.

Sources: [rvc/realtime/worker.py:51-210](), [rvc/realtime/client.py:18-220]()

### User Interface Integration
The `realtime_tab` in Gradio provides a comprehensive dashboard for these settings, utilizing `match_index` logic to automatically pair voice models with their corresponding FAISS indexes based on file naming conventions.

Sources: [tabs/realtime/realtime.py:142-216](), [tabs/realtime/realtime.py:310-400]()

---

