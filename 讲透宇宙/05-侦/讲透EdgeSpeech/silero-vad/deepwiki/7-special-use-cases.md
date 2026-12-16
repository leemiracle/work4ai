<!-- source: DeepWiki mcp.deepwiki.com · repo snakers4/silero-vad · page 7 Special Use Cases · fetched 2026-11-25 -->

# Special Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/microphone_and_webRTC_integration/README.md](examples/microphone_and_webRTC_integration/README.md)
- [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py](examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py)

</details>



This document covers specialized applications and integration patterns for silero-vad that extend beyond basic batch processing and streaming use cases. It focuses on complex integration scenarios that combine silero-vad with other technologies and frameworks for specific domain applications.

For basic microphone input processing, see [Real-time Audio Processing](#5.2). For general streaming patterns, see [VADIterator for Streaming](#5.1).

## Overview

The silero-vad system supports several specialized integration patterns that address specific deployment scenarios:

- **Hybrid VAD Systems**: Combining silero-vad with other VAD algorithms like WebRTC for enhanced accuracy
- **Real-time Pipeline Integration**: Embedding VAD into continuous audio processing workflows
- **Multi-stage Detection**: Using different VAD models in sequence for improved precision
- **Custom Audio Source Integration**: Adapting VAD to work with specialized audio input sources

The primary example implementation demonstrates a hybrid approach combining WebRTC VAD with silero-vad for microphone-based real-time speech detection.

Sources: [examples/microphone_and_webRTC_integration/README.md:1-29]()

## Hybrid VAD Architecture

### WebRTC + Silero VAD Integration

The hybrid VAD system implements a two-stage detection process where WebRTC VAD performs initial speech activity detection, and silero-vad provides secondary validation to reduce false positives.

**System Architecture:**

```mermaid
flowchart TD
    subgraph "Audio Input Layer"
        A[pyaudio_stream] --> B["Audio class"]
        B --> C["buffer_queue"]
    end
    
    subgraph "Primary VAD Stage"
        D["VADAudio class"] --> E["webrtcvad.Vad"]
        E --> F["vad_collector()"]
        F --> G["frame_generator()"]
    end
    
    subgraph "Secondary VAD Stage"
        H["silero_model"] --> I["get_speech_ts()"]
        I --> J["speech_timestamps"]
    end
    
    subgraph "Audio Processing Pipeline"
        K["Audio.read()"] --> L["VADAudio.frame_generator()"]
        L --> M["VADAudio.vad_collector()"]
        M --> N["frame_buffer"]
        N --> O["Int2Float()"]
        O --> P["torch_tensor"]
    end
    
    C --> K
    D --> G
    N --> H
    P --> I
    
    style B fill:#e8f5e8
    style D fill:#e8f5e8
    style H fill:#e8f5e8
```

**Processing Flow:**

The system processes audio through multiple stages:

1. **Audio Capture**: The `Audio` class handles microphone input via PyAudio with configurable sample rates and blocking behavior
2. **WebRTC Pre-filtering**: `VADAudio` extends the base audio class to add WebRTC VAD functionality with configurable aggressiveness levels
3. **Frame Collection**: The `vad_collector()` method buffers audio frames and uses ratio-based triggering to identify potential speech segments
4. **Silero Validation**: Detected segments are passed to silero-vad via `get_speech_ts()` for final validation

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:9-164]()

### Audio Processing Classes

```mermaid
classDiagram
    class Audio {
        +FORMAT: paInt16
        +RATE_PROCESS: 16000
        +CHANNELS: 1
        +buffer_queue: Queue
        +stream: PyAudio.Stream
        +read() bytearray
        +destroy() void
        +frame_duration_ms: property
    }
    
    class VADAudio {
        +vad: webrtcvad.Vad
        +aggressiveness: int
        +frame_generator() Generator
        +vad_collector(padding_ms, ratio) Generator
    }
    
    class webrtcvad_Vad {
        +is_speech(frame, sample_rate) bool
    }
    
    class torch_hub_model {
        +get_speech_ts() function
    }
    
    Audio <|-- VADAudio
    VADAudio --> webrtcvad_Vad
    VADAudio --> torch_hub_model
```

The `Audio` class [microphone_and_webRTC_integration.py:9-59]() provides the foundation for microphone input handling with:
- Fixed audio format configuration (`FORMAT = pyaudio.paInt16`)
- 16kHz sample rate processing (`RATE_PROCESS = 16000`)
- Threaded audio capture with callback-based buffering
- Queue-based data flow management via `buffer_queue`

The `VADAudio` class [microphone_and_webRTC_integration.py:61-110]() extends the base functionality with:
- WebRTC VAD integration via `webrtcvad.Vad(aggressiveness)`
- Frame-based processing through `frame_generator()`
- Utterance segmentation via `vad_collector()` with configurable padding and ratio thresholds

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:9-110]()

## Real-time Processing Pipeline

### Configuration Parameters

The hybrid system exposes multiple configuration parameters for fine-tuning detection behavior:

| Parameter | Default | Purpose | Code Reference |
|-----------|---------|---------|----------------|
| `webRTC_aggressiveness` | 3 | WebRTC sensitivity (0-3) | [microphone_and_webRTC_integration.py:171-172]() |
| `trig_sum` | 0.25 | Silero trigger threshold | [microphone_and_webRTC_integration.py:182-183]() |
| `neg_trig_sum` | 0.07 | Silero non-speech threshold | [microphone_and_webRTC_integration.py:185-186]() |
| `num_steps` | 8 | Overlapping window count | [microphone_and_webRTC_integration.py:188-189]() |
| `num_samples_per_window` | 4000 | Window size (250ms) | [microphone_and_webRTC_integration.py:191-192]() |
| `min_speech_samples` | 10000 | Minimum speech duration | [microphone_and_webRTC_integration.py:194-195]() |
| `min_silence_samples` | 500 | Minimum silence gap | [microphone_and_webRTC_integration.py:197-198]() |

### Processing Workflow

The main processing loop [microphone_and_webRTC_integration.py:111-154]() implements the following workflow:

```mermaid
sequenceDiagram
    participant M as "main()"
    participant V as "VADAudio"
    participant W as "WebRTC VAD"
    participant S as "Silero VAD"
    participant U as "User Output"
    
    M->>V: Initialize vad_audio
    M->>S: Load silero model via torch.hub
    
    loop "Continuous Processing"
        V->>W: Process audio frames
        W->>V: Return is_speech boolean
        
        alt "Speech detected by WebRTC"
            V->>M: Yield audio frame
            M->>M: Accumulate wav_data
        else "End of utterance"
            V->>M: Yield None
            M->>M: Convert Int2Float(wav_data)
            M->>S: Call get_speech_ts()
            S->>M: Return timestamps
            
            alt "Silero confirms speech"
                M->>U: "silero VAD has detected a possible speech"
            else "Silero detects noise"
                M->>U: "silero VAD has detected a noise"
            end
        end
    end
```

The `Int2Float()` function [microphone_and_webRTC_integration.py:156-163]() handles the conversion from integer PCM audio to floating-point tensors required by silero-vad:
- Normalizes audio data to [-1, 1] range
- Converts numpy arrays to PyTorch tensors
- Handles dynamic range scaling based on maximum amplitude

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:111-163]()

## System Dependencies

### Required Libraries

The hybrid VAD system requires specific library versions for compatibility:

| Library | Version | Purpose |
|---------|---------|---------|
| `webrtcvad` | ≥2.0.10 | WebRTC VAD implementation |
| `pyaudio` | Latest | Real-time audio I/O |
| `torch` | ≥1.8.1 | PyTorch model execution |
| `torchaudio` | ≥0.8.1 | Audio processing utilities |
| `soundfile` | ≥0.13.3 | Audio backend for torchaudio |
| `halo` | ≥0.0.31 | Terminal spinner for UI feedback |

The system uses `torchaudio.set_audio_backend("soundfile")` [microphone_and_webRTC_integration.py:121]() to ensure consistent audio processing across platforms.

### Platform Requirements

The example has been tested on Ubuntu 18.04.3 LTS with Python 3.6.9. The system requires:
- 16kHz audio input without resampling for optimal performance
- PyAudio-compatible audio devices
- Sufficient computational resources for real-time processing

Sources: [examples/microphone_and_webRTC_integration/README.md:7-28]()

## Integration Patterns

### Model Loading Strategy

The system loads silero-vad models using the torch.hub interface with configurable model selection:

```python
model, utils = torch.hub.load(repo_or_dir='snakers4/silero-vad',
                               model=ARGS.silaro_model_name,
                               force_reload=ARGS.reload)
(get_speech_ts,_,_, _,_, _, _) = utils
```

This approach supports multiple model variants:
- `silero_vad` (default)
- `silero_vad_micro`
- `silero_vad_micro_8k`  
- `silero_vad_mini`
- `silero_vad_mini_8k`

### Error Handling and Edge Cases

The implementation includes several robustness features:
- Frame size validation: `if len(frame) < 640: return` [microphone_and_webRTC_integration.py:88-89]()
- Resampling requirement checking in `frame_generator()` [microphone_and_webRTC_integration.py:70-74]()
- Audio normalization with zero-division protection in `Int2Float()` [microphone_and_webRTC_integration.py:160-161]()

Sources: [examples/microphone_and_webRTC_integration/microphone_and_webRTC_integration.py:120-152]()

---

