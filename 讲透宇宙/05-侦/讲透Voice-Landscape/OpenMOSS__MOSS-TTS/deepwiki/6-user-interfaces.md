<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS · page 6 User Interfaces · fetched 2026-12-09 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/moss_sound_effect_app.py](clis/moss_sound_effect_app.py)
- [clis/moss_tts_app.py](clis/moss_tts_app.py)
- [clis/moss_ttsd_app.py](clis/moss_ttsd_app.py)
- [clis/moss_voice_generator_app.py](clis/moss_voice_generator_app.py)
- [moss_tts_realtime/app.py](moss_tts_realtime/app.py)
- [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py)

</details>



This page documents the primary interfaces for interacting with MOSS-TTS models: Gradio web applications for interactive exploration, the Python API for programmatic integration, and the specialized streaming interface for real-time synthesis.

---

## Overview

MOSS-TTS provides three distinct access patterns optimized for different technical requirements:

| Interface | Use Case | Models Supported | Key Features |
|-----------|----------|------------------|--------------|
| **Gradio Demos** | Interactive testing, rapid prototyping | All models | Web UI, example presets, visual controls |
| **Python API** | Production integration, batch processing | All models | `AutoProcessor` + `AutoModel`, programmatic control |
| **Streaming Interface** | Real-time voice agents, conversational AI | MOSS-TTS-Realtime | `MossTTSRealtimeStreamingSession`, KV cache reuse |

All interfaces share a unified generation pipeline, ensuring consistent behavior across access methods.

**Sources**: [clis/moss_tts_app.py:1-23](), [clis/moss_ttsd_app.py:22-27](), [moss_tts_realtime/app.py:20-25]()

---

## 6.1 Gradio Demos

The MOSS-TTS family includes specialized Gradio applications located in the `clis/` and `moss_tts_realtime/` directories. These apps provide a high-level abstraction over the `AutoModel` and `AutoProcessor` classes.

### Code Entity Space to User Interface Mapping

The following diagram bridges the code entities used in the backend to the visual components of the Gradio interfaces.

```mermaid
graph TD
    subgraph "Code Entity Space (Backend)"
        LP["load_backend()"]
        AP["AutoProcessor.from_pretrained()"]
        AM["AutoModel.from_pretrained()"]
        BM["processor.build_user_message()"]
        MG["model.generate()"]
        PD["processor.decode()"]
    end

    subgraph "Natural Language Space (UI Components)"
        TXT["'Text to Synthesize' (Textbox)"]
        REF["'Reference Audio' (Audio)"]
        MODE["'Generation Mode' (Radio)"]
        DUR["'Duration Control' (Slider)"]
        OUT["'Generated Audio' (Output)"]
    end

    TXT --> BM
    REF --> BM
    MODE --> BM
    BM --> MG
    MG --> PD
    PD --> OUT
    
    LP --> AP
    LP --> AM
```

**Sources**: [clis/moss_tts_app.py:80-108](), [clis/moss_voice_generator_app.py:103-132](), [clis/moss_sound_effect_app.py:24-52]()

### Application Suite

| File | Target Model | Key Capabilities |
|------|--------------|------------------|
| `clis/moss_tts_app.py` | MOSS-TTS | Zero-shot cloning, continuation, duration control [clis/moss_tts_app.py:21-30]() |
| `clis/moss_ttsd_app.py` | MOSS-TTSD | Multi-speaker (1-5) dialogue generation [clis/moss_ttsd_app.py:22-27]() |
| `clis/moss_voice_generator_app.py` | MOSS-VoiceGenerator | Instruction-driven voice design [clis/moss_voice_generator_app.py:21-26]() |
| `clis/moss_sound_effect_app.py` | MOSS-SoundEffect | Ambient sound and effect synthesis [clis/moss_sound_effect_app.py:18-21]() |
| `moss_tts_realtime/app.py` | MOSS-TTS-Realtime | Low-latency streaming with warmup [moss_tts_realtime/app.py:34-47]() |

For detailed feature documentation, see [Gradio Demos](#6.1).

---

## 6.2 Python API

The programmatic interface follows the Hugging Face Transformers pattern. It centers on the interaction between `AutoProcessor` for data preparation and `AutoModel` for inference.

### Programmatic Generation Workflow

This diagram illustrates how code entities interact to transform text and reference audio into a final waveform.

```mermaid
graph LR
    subgraph "Input Preparation"
        M1["UserMessage"]
        M2["AssistantMessage"]
        PROC["AutoProcessor"]
    end

    subgraph "Model Execution"
        MODEL["AutoModel"]
        GEN["model.generate()"]
    end

    subgraph "Output Processing"
        DEC["processor.decode()"]
        WAV["Audio Waveform"]
    end

    M1 --> PROC
    M2 --> PROC
    PROC -- "input_ids / attention_mask" --> MODEL
    MODEL --> GEN
    GEN -- "audio_codes" --> DEC
    DEC --> WAV
```

**Sources**: [clis/moss_tts_app.py:245-290](), [clis/moss_voice_generator_app.py:146-186](), [clis/moss_sound_effect_app.py:96-136]()

### Standard Usage Pattern

1. **Initialization**: Load the processor and model using `from_pretrained`. Ensure the `audio_tokenizer` is moved to the target device [clis/moss_tts_app.py:90-105]().
2. **Message Building**: Use `processor.build_user_message()` to define the content, reference audio, or instructions [clis/moss_voice_generator_app.py:135-143]().
3. **Encoding**: Pass the conversation list to the processor to generate `input_ids` and `attention_mask` [clis/moss_sound_effect_app.py:121-123]().
4. **Generation**: Call `model.generate()` with specific sampling parameters like `audio_temperature` and `audio_top_p` [clis/moss_tts_app.py:273-281]().
5. **Decoding**: Convert the model's output tokens back into audio using `processor.decode()` [clis/moss_ttsd_app.py:265-266]().

For details, see [Python API](#6.2).

---

## 6.3 Streaming Interface

The streaming interface is specialized for `MOSS-TTS-Realtime`. It utilizes the `MossTTSRealtimeStreamingSession` class to manage incremental state and low-latency decoding.

### Real-time Streaming Components

| Class | Role |
|-------|------|
| `MossTTSRealtimeInference` | Wraps the model for step-wise prefill and generation [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:35-39]() |
| `MossTTSRealtimeStreamingSession` | High-level session manager for multi-turn text-to-audio streaming [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:534-538]() |
| `AudioStreamDecoder` | Progressively decodes audio tokens into PCM waveforms [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:657-661]() |

### Interaction Flow

1. **Warmup**: The system uses `WARMUP_BASE_ASSISTANT_TEXT` to prime the JIT compiler and avoid cold-start latency [moss_tts_realtime/app.py:44-47]().
2. **Push Text**: Incremental text chunks are sent to the session via `push_text()` [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:588]().
3. **Drain Audio**: Waveform chunks are retrieved using `drain()`, which yields audio as soon as the `AudioStreamDecoder` has enough tokens [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:614-619]().

For details, see [Streaming Interface](#6.3).

**Sources**: [moss_tts_realtime/app.py:20-25](), [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:35-100](), [moss_tts_realtime/mossttsrealtime/streaming_mossttsrealtime.py:534-630]()

---

