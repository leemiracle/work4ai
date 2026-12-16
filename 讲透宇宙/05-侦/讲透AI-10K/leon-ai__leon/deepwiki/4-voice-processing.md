<!-- source: DeepWiki mcp.deepwiki.com · repo leon-ai/leon · page 4 Voice Processing · fetched 2026-11-19 -->

# Voice Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/data/models/audio/wake_word/embedding.onnx](core/data/models/audio/wake_word/embedding.onnx)
- [tcp_server/settings.json](tcp_server/settings.json)
- [tcp_server/src/lib/asr/api.py](tcp_server/src/lib/asr/api.py)
- [tcp_server/src/lib/constants.py](tcp_server/src/lib/constants.py)
- [tcp_server/src/lib/tcp_server.py](tcp_server/src/lib/tcp_server.py)
- [tcp_server/src/lib/tts/api.py](tcp_server/src/lib/tts/api.py)
- [tcp_server/src/lib/tts/attentions.py](tcp_server/src/lib/tts/attentions.py)
- [tcp_server/src/lib/tts/commons.py](tcp_server/src/lib/tts/commons.py)
- [tcp_server/src/lib/tts/modules.py](tcp_server/src/lib/tts/modules.py)
- [tcp_server/src/lib/utils.py](tcp_server/src/lib/utils.py)
- [tcp_server/src/lib/wake_word/api.py](tcp_server/src/lib/wake_word/api.py)

</details>



This document covers Leon's voice processing capabilities, including speech recognition, text-to-speech synthesis, and wake word detection. The voice processing system enables Leon to interact with users through natural speech, converting spoken input to text and generating audio responses.

For information about the Node.js core server and NLU processing, see [Core System Architecture](#2). For details about the client interface and voice mode, see [Client Application](#5).

## Overview

Leon's voice processing operates through a dedicated Python TCP server that manages three primary audio components: Automatic Speech Recognition (ASR), Text-to-Speech (TTS), and wake word detection. This architecture separates computationally intensive audio processing from the main Node.js server while maintaining real-time communication through TCP sockets.

```mermaid
graph TB
    subgraph "Node.js Core Server"
        Brain["Brain"]
        SocketServer["Socket Server"]
    end
    
    subgraph "Python TCP Server"
        TCPServer["TCPServer"]
        ASR["ASR (Whisper)"]
        TTS["TTS (Neural Models)"]
        WakeWord["WakeWord (OpenWakeWord)"]
        SpaCy["spaCy NLP"]
    end
    
    subgraph "Audio Hardware"
        Microphone["Microphone"]
        Speakers["Speakers"]
    end
    
    Brain --> SocketServer
    SocketServer <--> TCPServer
    TCPServer --> ASR
    TCPServer --> TTS
    TCPServer --> WakeWord
    TCPServer --> SpaCy
    
    ASR <--> Microphone
    TTS --> Speakers
    WakeWord <--> Microphone
```

**Voice Processing System Architecture**

Sources: [tcp_server/src/lib/tcp_server.py:1-266](), [tcp_server/src/lib/asr/api.py:1-218](), [tcp_server/src/lib/tts/api.py:1-200](), [tcp_server/src/lib/wake_word/api.py:1-92]()

## TCP Server Orchestration

The `TCPServer` class serves as the central orchestrator for all voice processing components. It manages initialization, coordinates audio streams, and handles communication with the Node.js core server.

### Server Initialization

The TCP server initializes voice components based on environment variables and configuration settings:

| Component | Environment Variable | Default State |
|-----------|---------------------|---------------|
| TTS | `LEON_TTS` | Enabled |
| ASR | `LEON_STT` | Enabled |
| Wake Word | `LEON_WAKE_WORD` | Enabled |

```mermaid
sequenceDiagram
    participant Core as "Node.js Core"
    participant TCP as "TCPServer"
    participant ASR as "ASR"
    participant TTS as "TTS"
    participant Wake as "WakeWord"
    
    Core->>TCP: Connect via socket
    TCP->>TTS: init_tts()
    TTS->>TCP: Model loaded
    TCP->>ASR: init_asr()
    ASR->>Wake: Initialize wake word
    Wake->>ASR: start_listening()
    TCP->>Core: Ready for commands
```

**TCP Server Initialization Flow**

### Communication Protocol

The TCP server implements a JSON-based message protocol for communication with the Node.js core:

- **Incoming**: Commands from core server (e.g., `tts-synthesize`, `asr-start-recording`)
- **Outgoing**: Status updates and results (e.g., `asr-new-speech`, `tts-audio-streaming`)

Sources: [tcp_server/src/lib/tcp_server.py:27-180](), [tcp_server/src/lib/constants.py:23-31]()

## Speech Recognition (ASR)

Leon uses the Whisper model for automatic speech recognition, implemented through the `faster-whisper` library for optimal performance.

### ASR Architecture

The `ASR` class manages the complete speech recognition pipeline:

```mermaid
graph LR
    AudioStream["Audio Stream"] --> VAD["Voice Activity Detection"]
    VAD --> Buffer["Audio Buffer"]
    Buffer --> Silence["Silence Detection"]
    Silence --> Whisper["Whisper Model"]
    Whisper --> Transcription["Text Output"]
    
    VAD --> Interrupt["interrupt_leon_speech_callback()"]
    Silence --> EndSpeech["end_of_owner_speech_callback()"]
```

**ASR Processing Pipeline**

### Voice Activity Detection

The ASR system uses RMS (Root Mean Square) analysis for voice activity detection:

- **RMS Threshold**: Configurable via `settings.json` (`rms_mic_threshold`)
- **Silence Duration**: Configurable timeout for end-of-speech detection
- **Active Listening Duration**: Maximum time to remain active after Leon speaks

### Model Configuration

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `device` | Processing device (auto/cpu/cuda) | `auto` |
| `compute_type` | Precision type | `float16` (GPU), `int8_float32` (CPU) |
| `beam_size` | Search beam size | `5` |
| `language` | Recognition language | `en` |

Sources: [tcp_server/src/lib/asr/api.py:12-218](), [tcp_server/settings.json:2-7]()

## Text-to-Speech (TTS)

Leon's TTS system uses neural voice synthesis models to generate natural-sounding speech responses.

### TTS Model Architecture

The `TTS` class implements a neural synthesizer based on the SynthesizerTrn model:

```mermaid
graph TB
    TextInput["Text Input"] --> TextProcessor["Text Processing"]
    TextProcessor --> Phonemes["Phoneme Conversion"]
    Phonemes --> BERT["BERT Embeddings"]
    BERT --> Synthesizer["SynthesizerTrn Model"]
    Synthesizer --> Audio["Audio Output"]
    
    SpeakerID["Speaker ID"] --> Synthesizer
    Speed["Speed Control"] --> Synthesizer
```

**TTS Synthesis Pipeline**

### Speaker Support

Leon supports multiple voice styles through speaker embeddings:

- **Primary Speaker**: `EN-Leon-V1_1` (default Leon voice)
- **Future Enhancement**: Planned support for emotional styles (joyful, sad, angry, tired)

### Audio Generation Process

The TTS system processes text through several stages:

1. **Text Normalization**: Clean up punctuation and emojis
2. **Sentence Splitting**: Break text into manageable segments
3. **Phoneme Conversion**: Convert text to phonetic representation
4. **Neural Synthesis**: Generate audio using the trained model
5. **Audio Concatenation**: Combine segments with proper spacing

Sources: [tcp_server/src/lib/tts/api.py:18-200](), [tcp_server/src/lib/tts/models.py](), [tcp_server/src/lib/tts/split_utils.py]()

## Wake Word Detection

Leon implements wake word detection using the OpenWakeWord library to enable hands-free activation.

### Wake Word Implementation

The `WakeWord` class provides continuous listening for the trigger phrase "Hey Leon":

```mermaid
stateDiagram-v2
    [*] --> Listening: start_listening()
    Listening --> Processing: Audio chunk received
    Processing --> Listening: Below threshold
    Processing --> Detected: Above detection_threshold
    Detected --> ASRActive: Trigger ASR
    ASRActive --> [*]: Recording complete
    ASRActive --> Listening: reset_model_state()
```

**Wake Word Detection State Machine**

### Model Configuration

| Setting | Purpose | Default Value |
|---------|---------|---------------|
| `model_file_name` | ONNX model file | `Hey_Leon.onnx` |
| `device` | Processing device | `cpu` |
| `detection_threshold` | Sensitivity threshold | `0.5` |

### Integration with ASR

When a wake word is detected:

1. Wake word detection stops temporarily
2. ASR recording begins automatically
3. User speech is transcribed
4. Wake word detection resumes after processing

Sources: [tcp_server/src/lib/wake_word/api.py:8-92](), [tcp_server/settings.json:12-16]()

## Audio Pipeline Data Flow

The complete voice interaction flow demonstrates how all components work together:

```mermaid
sequenceDiagram
    participant User
    participant Wake as "WakeWord"
    participant ASR as "ASR"
    participant TCP as "TCPServer"
    participant Core as "Node.js Core"
    participant TTS as "TTS"
    
    User->>Wake: "Hey Leon"
    Wake->>TCP: Wake word detected
    TCP->>ASR: start_recording()
    User->>ASR: Spoken command
    ASR->>TCP: asr-new-speech
    TCP->>Core: Speech text
    Core->>TCP: tts-synthesize
    TCP->>TTS: Generate audio
    TTS->>TCP: Audio file path
    TCP->>Core: tts-audio-streaming
    Core->>User: Audio response
    TCP->>Wake: Resume listening
```

**Complete Voice Interaction Flow**

### Audio Stream Management

The system carefully manages shared audio resources:

- **Microphone Access**: Shared between ASR and wake word detection
- **Stream Coordination**: Wake word detection pauses during ASR recording
- **Buffer Management**: Audio buffers are managed to prevent conflicts

### Callback System

The voice processing system uses callbacks for event coordination:

- `interrupt_leon_speech_callback`: Stops Leon's speech when user speaks
- `transcribed_callback`: Delivers speech recognition results
- `end_of_owner_speech_callback`: Signals completion of user utterance
- `active_listening_disabled_callback`: Notifies when listening times out

Sources: [tcp_server/src/lib/tcp_server.py:73-128](), [tcp_server/src/lib/asr/api.py:106-111]()

## Configuration Management

Voice processing configuration is centralized in `settings.json` with device-specific optimizations:

### Configuration Structure

```json
{
  "asr": {
    "rms_mic_threshold": 196,
    "device": "auto",
    "silence_duration": 1,
    "active_listening_duration": 10
  },
  "tts": {
    "model_file_name": "EN-Leon-V1_1-G_600000.pth",
    "device": "auto"
  },
  "wake_word": {
    "model_file_name": "Hey_Leon.onnx", 
    "device": "cpu",
    "detection_threshold": 0.5
  }
}
```

### Device Detection

The system automatically selects optimal processing devices:

- **CUDA**: Used when available for TTS and ASR
- **MPS**: Apple Metal Performance Shaders (with limitations)
- **CPU**: Fallback for all components

### Platform Optimizations

| Platform | TTS Device | ASR Compute Type | Notes |
|----------|------------|------------------|-------|
| CUDA GPU | `cuda` | `float16` | Optimal performance |
| Apple Silicon | `cpu` | `int8_float32` | MPS disabled due to memory leaks |
| CPU Only | `cpu` | `int8_float32` | Multi-threaded processing |

Sources: [tcp_server/settings.json:1-17](), [tcp_server/src/lib/utils.py:20-36](), [tcp_server/src/lib/constants.py:1-32]()

---

