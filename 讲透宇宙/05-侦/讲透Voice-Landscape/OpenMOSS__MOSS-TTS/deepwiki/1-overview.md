<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/OpenMOSS_Logo.png](assets/OpenMOSS_Logo.png)
- [assets/VS_Open-Source_Models.jpg](assets/VS_Open-Source_Models.jpg)
- [assets/VS_Proprietary_Models.png](assets/VS_Proprietary_Models.png)
- [assets/arch_moss_audio_tokenizer.png](assets/arch_moss_audio_tokenizer.png)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)

</details>



## Purpose and Scope

The **MOSS-TTS Family** is an open-source suite of five specialized speech and sound generation models developed by [MOSI.AI](https://mosi.cn/#hero) and the [OpenMOSS team](https://www.open-moss.com/) [README.md:32-32](). It is designed for high-fidelity, expressive audio synthesis in complex real-world scenarios, covering long-form speech, multi-speaker dialogue, voice design, environmental sound effects, and real-time streaming [README.md:32-32]().

The family unifies these capabilities through a shared discrete audio representation layer, allowing models to be used independently or composed into complete production pipelines [README.md:87-87]().

**Sources:** [README.md:31-33](), [README.md:81-87](), [README_zh.md:33-33](), [README_zh.md:84-90]()

---

## System Architecture

The MOSS-TTS Family architecture bridges Natural Language processing with discrete Audio Codec modeling. It utilizes three core architectural patterns—**Delay**, **Local**, and **Realtime**—to address different performance and latency tradeoffs [README.md:106-110]().

### High-Level Data Flow

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI_TTS["moss_tts_app.py"]
        UI_TTSD["moss_ttsd_app.py"]
        UI_VG["moss_voice_generator_app.py"]
        UI_SE["moss_sound_effect_app.py"]
        API["AutoProcessor / AutoModel"]
    end
    
    subgraph "Model Backbone Layer"
        BACK_DELAY["MossTTSDelayModel<br/>(8B / 1.7B)"]
        BACK_LOCAL["MossTTSLocalModel<br/>(1.7B)"]
        BACK_REAL["MossTTSRealtimeModel<br/>(1.7B)"]
    end
    
    subgraph "Discrete Audio Layer"
        CAT["MOSS-Audio-Tokenizer (Cat)<br/>MossCausalAudioTokenizer<br/>32-layer RVQ"]
    end
    
    UI_TTS & UI_TTSD & UI_VG & UI_SE --> API
    API --> BACK_DELAY & BACK_LOCAL & BACK_REAL
    
    BACK_DELAY & BACK_LOCAL & BACK_REAL <-->|Discrete Tokens| CAT
    CAT <-->|24kHz Waveform| AUDIO_OUT["Audio Output / Reference"]
```

**Diagram: MOSS-TTS System Data Flow**

The system operates by converting input text and reference audio into a unified discrete token space. The **MOSS-Audio-Tokenizer (Cat)** serves as the interface, compressing 24kHz audio into a 12.5Hz frame rate using a 32-layer Residual Vector Quantizer (RVQ) [README.md:358-364]().

**Sources:** [README.md:106-110](), [README.md:358-364](), [README_zh.md:106-110](), [README_zh.md:367-374]()

---

## Model-to-Code Mapping

Each production model in the family maps to specific implementation classes and configuration files within the repository.

```mermaid
graph LR
    subgraph "Production Models"
        M_TTS["MOSS-TTS<br/>(Flagship)"]
        M_TTSD["MOSS-TTSD<br/>(Dialogue)"]
        M_VG["MOSS-VoiceGenerator<br/>(Design)"]
        M_SE["MOSS-SoundEffect<br/>(SFX)"]
        M_RT["MOSS-TTS-Realtime<br/>(Streaming)"]
    end
    
    subgraph "Core Code Entities"
        C_DELAY["MossTTSDelayModel<br/>moss_tts_delay/modeling_moss_tts.py"]
        C_LOCAL["MossTTSLocalModel<br/>moss_tts_local/modeling_moss_tts_local.py"]
        C_REAL["MossTTSRealtimeModel<br/>moss_tts_realtime/modeling_moss_tts_realtime.py"]
        
        P_DELAY["MossTTSDelayProcessor<br/>moss_tts_delay/processing_moss_tts.py"]
        P_REAL["MossTTSRealtimeProcessor<br/>moss_tts_realtime/processing_mossttsrealtime.py"]
    end

    M_TTS -->|8B variant| C_DELAY
    M_TTS -->|1.7B variant| C_LOCAL
    M_TTSD --> C_DELAY
    M_VG --> C_DELAY
    M_SE --> C_DELAY
    M_RT --> C_REAL
    
    C_DELAY --> P_DELAY
    C_REAL --> P_REAL
```

**Diagram: Production Model Implementation Mapping**

### Implementation Components
- **Model Classes**: Handle the autoregressive generation of audio tokens. `MossTTSDelayModel` uses a multi-head parallel RVQ prediction with delay scheduling [docs/moss_tts_model_card.md:42-45]().
- **Processor Classes**: Manage text tokenization and audio encoding/decoding. For example, `MossTTSRealtimeProcessor` prepares the mixed text/audio token layout [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-29]().
- **Configuration**: `MossTTSDelayConfig` and `MossTTSLocalConfig` define hyperparameters like `audio_pad_token_id` and `channels` [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:34-53]().

**Sources:** [README.md:115-125](), [docs/moss_tts_model_card.md:42-55](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-53]()

---

## The MOSS-TTS Family

The family consists of five production-ready models:

| Model | Architecture | Size | Primary Capability |
| :--- | :--- | :--- | :--- |
| **MOSS-TTS** | `MossTTSDelay` / `Local` | 8B / 1.7B | Zero-shot voice cloning, long-form synthesis (1hr), Pinyin/IPA control [docs/moss_tts_model_card.md:21-35]() |
| **MOSS-TTSD** | `MossTTSDelay` | 8B | Multi-speaker dialogue (1-5 speakers), expressive turn-taking [docs/moss_ttsd_model_card.md:19-21]() |
| **MOSS-VoiceGenerator** | `MossTTSDelay` | 1.7B | Instruction-driven voice design without reference audio [docs/moss_voice_generator_model_card.md:11-14]() |
| **MOSS-TTS-Realtime** | `MossTTSRealtime` | 1.7B | Low-latency streaming (TTFB ~180ms), multi-turn context [README_zh.md:95-95]() |
| **MOSS-SoundEffect** | `MossTTSDelay` | 8B | Environmental soundscapes and action-level cues from text [docs/moss_sound_effect_model_card.md:18-24]() |

### Unified Audio Foundation: MOSS-Audio-Tokenizer (Cat)
All models share the **Cat** (Causal Audio Tokenizer) [README.md:358-358]().
- **Architecture**: 1.6B parameter CNN-free Causal Transformer [README.md:358-360]().
- **Compression**: 24kHz audio compressed to 12.5Hz [README.md:364-364]().
- **Interface**: Uses a 32-layer RVQ to provide discrete codes for the LLM backbones [README.md:364-364]().

**Sources:** [README.md:89-96](), [README_zh.md:92-96](), [docs/moss_tts_model_card.md:21-35](), [docs/moss_ttsd_model_card.md:19-21](), [docs/moss_voice_generator_model_card.md:11-14](), [docs/moss_sound_effect_model_card.md:18-24]()

---

## Architectural Variants

The family is built upon three distinct architectural patterns:

### 1. MossTTSDelay (The "Delay" Pattern)
The flagship architecture used for **MOSS-TTS (8B)**, **MOSS-TTSD**, **MOSS-VoiceGenerator**, and **MOSS-SoundEffect** [README.md:108-108]().
- **Mechanism**: Single Transformer backbone with `(n_vq + 1)` heads [docs/moss_tts_model_card.md:43-43]().
- **Scheduling**: Uses **delay scheduling** for multi-codebook audio tokens, ensuring strong long-context stability and efficient inference [docs/moss_tts_model_card.md:44-45]().

### 2. MossTTSLocal
Used for the **MOSS-TTS-Local (1.7B)** variant [README.md:109-109]().
- **Mechanism**: A backbone produces a global latent per time step, which a lightweight **Local Transformer** uses to emit a token block [docs/moss_tts_model_card.md:48-49]().
- **Benefit**: Streaming-friendly with simpler alignment (no delay scheduling) and high objective benchmark performance [docs/moss_tts_model_card.md:50-54]().

### 3. MossTTSRealtime
A specialized architecture for real-time voice agents [README.md:110-110]().
- **Mechanism**: Employs hierarchical text-audio inputs to model multi-turn context [README.md:110-110]().
- **Streaming**: Supports incremental synthesis with KV cache reuse via the `MossTTSRealtimeStreamingSession` [README_zh.md:95-95]().

**Sources:** [README.md:106-110](), [docs/moss_tts_model_card.md:42-55](), [README_zh.md:106-110]()

---

