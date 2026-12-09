<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS · page 3 Architecture · fetched 2026-12-09 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/archi_delay.png](assets/archi_delay.png)
- [assets/archi_local.png](assets/archi_local.png)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)

</details>



## Purpose and Scope

This document explains the high-level architecture of the MOSS-TTS system, focusing on the structural organization of the five production models, the shared audio tokenizer infrastructure, and the three architectural variants that implement different generation strategies. 

For detailed information about specific models and their capabilities, see [Models](#4). For implementation details including code components and generation pipelines, see [Implementation Guide](#5). For setup and usage instructions, see [Getting Started](#2).

## Architectural Philosophy

The MOSS-TTS Family is designed around three core principles:

1. **Unified Audio Representation**: All models share a common discrete audio interface through the MOSS-Audio-Tokenizer (Cat), enabling consistent audio quality and potential model composability across the family. [README.md:72-76]()

2. **Specialized Models for Specific Tasks**: Rather than building a single monolithic model, the system decomposes speech generation into five specialized models (MOSS-TTS, MOSS-TTSD, MOSS-VoiceGenerator, MOSS-TTS-Realtime, MOSS-SoundEffect), each optimized for distinct use cases. [README.md:81-97]()

3. **Architecture Diversity with Common Interfaces**: Three architectural variants (`MossTTSDelay`, `MossTTSLocal`, `MossTTSRealtime`) provide different performance-quality trade-offs while maintaining consistent APIs through `AutoProcessor` and `AutoModel`. [README_zh.md:99-110]()

**Sources**: [README.md:72-97](), [README_zh.md:99-110]()

## System Architecture Overview

The MOSS-TTS system consists of five production models built on three architectural variants, unified by a shared audio tokenizer:

```mermaid
graph TB
    subgraph "Five Production Models"
        TTS["MOSS-TTS<br/>8B Delay / 1.7B Local<br/>Zero-shot TTS"]
        TTSD["MOSS-TTSD-v1.0<br/>8B Delay<br/>Multi-speaker Dialogue"]
        VG["MOSS-VoiceGenerator<br/>1.7B Delay<br/>Voice Design"]
        TTSR["MOSS-TTS-Realtime<br/>1.7B Realtime<br/>Streaming TTS"]
        SE["MOSS-SoundEffect<br/>8B Delay<br/>Sound Generation"]
    end
    
    subgraph "Architectural Variants"
        DELAY["MossTTSDelay<br/>Multi-head Parallel RVQ<br/>Delay-Pattern Scheduling"]
        LOCAL["MossTTSLocal<br/>Global + Local Transformer<br/>Time-Synchronous RVQ"]
        REAL["MossTTSRealtime<br/>Hierarchical Text-Audio<br/>Multi-turn Context"]
    end
    
    subgraph "Unified Audio Foundation"
        CAT["MOSS-Audio-Tokenizer Cat<br/>1.6B Causal Transformer<br/>32-layer RVQ<br/>24kHz → 12.5Hz"]
    end
    
    TTS -->|"uses"| DELAY
    TTS -->|"uses"| LOCAL
    TTSD -->|"uses"| DELAY
    VG -->|"uses"| DELAY
    SE -->|"uses"| DELAY
    TTSR -->|"uses"| REAL
    
    DELAY -->|"encodes/decodes"| CAT
    LOCAL -->|"encodes/decodes"| CAT
    REAL -->|"encodes/decodes"| CAT
```

**Model-Architecture Mapping**:

| Model | Architecture | Size | Primary Use Case |
|-------|-------------|------|-----------------|
| MOSS-TTS | `MossTTSDelay` | 8B | Production-stable zero-shot TTS [docs/moss_tts_model_card.md:67]() |
| MOSS-TTS | `MossTTSLocal` | 1.7B | Research-grade high-metric TTS [docs/moss_tts_model_card.md:68]() |
| MOSS-TTSD-v1.0 | `MossTTSDelay` | 8B | Long-form multi-speaker dialogue [docs/moss_ttsd_model_card.md:40]() |
| MOSS-VoiceGenerator | `MossTTSDelay` | 1.7B | Text-to-voice design [docs/moss_voice_generator_model_card.md:21]() |
| MOSS-TTS-Realtime | `MossTTSRealtime` | 1.7B | Low-latency voice agents [README_zh.md:95]() |
| MOSS-SoundEffect | `MossTTSDelay` | 8B | Environmental audio generation [docs/moss_sound_effect_model_card.md:34]() |

**Sources**: [README.md:89-97](), [docs/moss_tts_model_card.md:42-69](), [docs/moss_ttsd_model_card.md:30-40]()

## The Shared Foundation: MOSS-Audio-Tokenizer (Cat)

The critical unifying component across all five models is the **MOSS-Audio-Tokenizer (Cat)**, which provides a unified discrete audio representation: [README.md:72-75]()

```mermaid
graph LR
    subgraph "Cat Tokenizer Architecture"
        INPUT["Raw Audio<br/>24kHz WAV"]
        ENCODER["Causal Transformer Encoder<br/>~800M params"]
        RVQ["32-layer RVQ<br/>Variable Bitrate"]
        DECODER["Causal Transformer Decoder<br/>~800M params"]
        OUTPUT["Reconstructed Audio<br/>24kHz WAV"]
    end
    
    INPUT -->|"encode"| ENCODER
    ENCODER -->|"quantize"| RVQ
    RVQ -->|"decode"| DECODER
    DECODER --> OUTPUT
    
    subgraph "Key Characteristics"
        CHARS["• Total: 1.6B parameters<br/>• CNN-free Transformer<br/>• 12.5Hz frame rate<br/>• 3M hours training<br/>• Causal for streaming"]
    end
```

**Technical Specifications**:

- **Architecture**: Pure Causal Transformer (no CNNs), enabling homogeneous structure.
- **Compression**: 24kHz audio → 12.5Hz frame rate (1920× temporal compression).
- **Quantization**: 32-layer Residual Vector Quantization (RVQ) supporting variable bitrates.
- **Training Scale**: 3 million hours of diverse audio (speech, sound effects, music).
- **Design Philosophy**: Native streaming support through causal architecture.

The Cat tokenizer acts as the "lingua franca" for all MOSS-TTS models. All reference audio encoding and generated audio decoding pass through this shared component. [README.md:358-368]()

**Sources**: [README.md:72-75](), [README.md:358-368]()

## Layered Architecture

The system implements a five-layer architecture stack:

```mermaid
graph TB
    subgraph "Layer 1: Application Layer"
        DEMOS["Gradio Web Demos<br/>moss_tts_app.py<br/>moss_ttsd_app.py"]
        SCRIPTS["CLI Scripts<br/>Batch Processing"]
    end
    
    subgraph "Layer 2: Model Interface Layer"
        AUTOPROC["AutoProcessor<br/>from_pretrained()<br/>build_user_message()"]
        AUTOMODEL["AutoModel<br/>from_pretrained()<br/>generate()"]
    end
    
    subgraph "Layer 3: Model Architecture Layer"
        DELAY_IMPL["MossTTSDelayModel<br/>MossTTSDelayProcessor"]
        LOCAL_IMPL["MossTTSLocalModel<br/>MossTTSLocalProcessor"]
        REAL_IMPL["MossTTSRealtimeModel<br/>MossTTSRealtimeProcessor"]
    end
    
    subgraph "Layer 4: Audio Foundation Layer"
        TOKENIZER["MOSS-Audio-Tokenizer<br/>processor.audio_tokenizer<br/>encode() / decode()"]
    end
    
    subgraph "Layer 5: Framework Layer"
        PYTORCH["PyTorch<br/>torch.nn.Module"]
        TRANSFORMERS["Transformers<br/>PreTrainedModel"]
    end
    
    DEMOS --> AUTOPROC
    AUTOPROC --> DELAY_IMPL
    AUTOPROC --> LOCAL_IMPL
    AUTOPROC --> REAL_IMPL
    
    AUTOMODEL --> DELAY_IMPL
    AUTOMODEL --> LOCAL_IMPL
    AUTOMODEL --> REAL_IMPL
    
    DELAY_IMPL --> TOKENIZER
    LOCAL_IMPL --> TOKENIZER
    REAL_IMPL --> TOKENIZER
```

**Layer Responsibilities**:

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Application** | User-facing interfaces | Gradio demos, CLI scripts |
| **Model Interface** | Unified API abstraction | `AutoProcessor`, `AutoModel` [docs/moss_tts_model_card.md:129-130]() |
| **Model Architecture** | Generation logic | `MossTTSDelayModel`, `MossTTSLocalModel`, `MossTTSRealtimeModel` |
| **Audio Foundation** | Discrete audio representation | `MOSS-Audio-Tokenizer` (Cat) [README.md:72]() |
| **Framework** | Computational substrate | PyTorch, Transformers [docs/moss_tts_model_card.md:92-94]() |

**Sources**: [docs/moss_tts_model_card.md:129-132](), [README.md:72-101]()

## Three Architectural Variants

The MOSS-TTS Family implements three distinct architectural patterns, each optimized for different scenarios: [README_zh.md:101-110]()

### Architectural Comparison

| Architecture | Core Mechanism | Models Using | Primary Optimization |
|--------------|---------------|--------------|---------------------|
| `MossTTSDelay` | Multi-head parallel RVQ prediction with delay-pattern scheduling | MOSS-TTS, MOSS-TTSD, MOSS-VoiceGenerator, MOSS-SoundEffect | Production stability, long-context handling |
| `MossTTSLocal` | Global Transformer + Local Transformer with time-synchronous RVQ | MOSS-TTS | Objective metrics, variable bitrate |
| `MossTTSRealtime` | Hierarchical text-audio inputs with KV cache reuse | MOSS-TTS-Realtime | Low-latency streaming, multi-turn context |

```mermaid
graph TB
    subgraph "MossTTSDelay"
        D_BACKBONE["Transformer Backbone"]
        D_HEADS["(n_vq + 1) Parallel Heads"]
        D_DELAY["Delay Scheduling<br/>Multi-codebook Tokens"]
        
        D_BACKBONE --> D_HEADS
        D_HEADS --> D_DELAY
    end
    
    subgraph "MossTTSLocal"
        L_GLOBAL["Global Transformer<br/>Qwen3-1.7B"]
        L_LOCAL["Local Transformer<br/>Token Block per Step"]
        
        L_GLOBAL --> L_LOCAL
    end
    
    subgraph "MossTTSRealtime"
        R_HIER["Hierarchical Text-Audio Input"]
        R_CACHE["KV Cache Reuse<br/>Multi-turn Context"]
        R_STREAM["Low-latency Streaming"]
        
        R_HIER --> R_CACHE
        R_CACHE --> R_STREAM
    end
```

**Design Rationale**:

- **MossTTSDelay**: The production workhorse. It uses a single backbone with multiple heads and delay scheduling for multi-codebook audio tokens, ensuring strong long-context stability. [docs/moss_tts_model_card.md:42-45]()
- **MossTTSLocal**: Separates global context modeling from local token emission. It is streaming-friendly with simpler alignment and excels on objective benchmarks. [docs/moss_tts_model_card.md:47-50]()
- **MossTTSRealtime**: Purpose-built for conversational AI. It models multi-turn context by processing historical text and audio signals to maintain coherence and identity consistency. [README.md:92-95]()

For detailed architecture specifications, see [Architecture Variants](#3.3).

**Sources**: [docs/moss_tts_model_card.md:42-50](), [README.md:92-95](), [README_zh.md:101-110]()

## Component Interaction Flow

The following diagram illustrates how system entities interact during the generation process:

```mermaid
sequenceDiagram
    participant P as "MossTTSDelayProcessor"
    participant T as "MOSS-Audio-Tokenizer (Cat)"
    participant M as "MossTTSDelayModel"
    
    Note over P,T: Audio Encoding Phase
    P->>T: encode_audios_from_wav(ref_audio)
    T-->>P: audio_codes [32, T]
    P->>P: apply_delay_pattern(audio_codes)
    
    Note over P,M: Generation Phase
    P->>M: input_ids (Text + Padded Audio)
    M->>M: backbone.forward()
    M->>M: multi_head_prediction()
    M-->>P: generated_codes
    
    Note over P,T: Audio Decoding Phase
    P->>P: apply_de_delay_pattern(generated_codes)
    P->>T: decode(audio_codes)
    T-->>P: raw_waveform (24kHz)
```

**Key Interaction Points**:

1. **Audio Encoding**: `AutoProcessor` uses the internal tokenizer to convert reference waveforms into discrete RVQ codes. [docs/moss_ttsd_model_card.md:132]()
2. **Delay Pattern**: For `MossTTSDelay` models, codes are time-shifted using a delay pattern before being fed into the transformer. [docs/moss_tts_model_card.md:44]()
3. **Model Generation**: The `generate()` method handles the autoregressive loop, predicting multiple RVQ layers in parallel. [docs/moss_tts_model_card.md:123-127]()
4. **Audio Decoding**: Predicted codes are shifted back and decoded by the Cat tokenizer into 24kHz audio. [docs/moss_tts_model_card.md:129-133]()

**Sources**: [docs/moss_tts_model_card.md:123-133](), [docs/moss_ttsd_model_card.md:132](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:44-53]()

## Summary

The MOSS-TTS architecture provides a robust, modular framework for diverse audio generation tasks. By unifying the audio representation layer (Cat) while allowing for specialized backbone architectures (Delay, Local, Realtime), the system balances production stability with research flexibility.

For details on the individual sub-topics, see:
- [System Overview](#3.1) — Details on the five production models.
- [MOSS-Audio-Tokenizer (Cat)](#3.2) — Technical details of the 1.6B parameter foundation.
- [Architecture Variants](#3.3) — Deep dive into Delay, Local, and Realtime patterns.

**Sources**: [README.md:1-100](), [README_zh.md:1-110]()

---

