<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS · page 4 Models · fetched 2026-12-09 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_tts_realtime_model_card.md](docs/moss_tts_realtime_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)

</details>



This page provides an overview of the five production-ready models in the MOSS-TTS Family: **MOSS-TTS**, **MOSS-TTSD**, **MOSS-VoiceGenerator**, **MOSS-TTS-Realtime**, and **MOSS-SoundEffect**. Each model is specialized for distinct use cases while sharing the unified MOSS-Audio-Tokenizer foundation.

For detailed architectural information about the three core architecture variants (MossTTSDelay, MossTTSLocal, MossTTSRealtime), see [Architecture Variants](#3.3). For information about the shared audio tokenizer, see [MOSS-Audio-Tokenizer (Cat)](#3.2). For implementation details of specific components, see [Implementation Guide](#5).

---

## Model Family Overview

The MOSS-TTS Family consists of five models designed for different production scenarios. The following table summarizes their key characteristics:

| Model | Architecture | Size | Primary Use Case | Key Capability |
|-------|-------------|------|------------------|----------------|
| **MOSS-TTS** | `MossTTSDelay` | 8B | General-purpose TTS | Zero-shot voice cloning, long-form generation |
| **MOSS-TTS** | `MossTTSLocal` | 1.7B | Research/streaming TTS | Variable bitrate, global+local transformer |
| **MOSS-TTSD** | `MossTTSDelay` | 8B | Multi-speaker dialogue | 1-5 speakers, up to 60 minutes continuous |
| **MOSS-VoiceGenerator** | `MossTTSDelay` | 1.7B | Voice design | Text-to-voice without reference audio |
| **MOSS-TTS-Realtime** | `MossTTSRealtime` | 1.7B | Voice agents | Multi-turn context, streaming synthesis |
| **MOSS-SoundEffect** | `MossTTSDelay` | 8B | Environmental audio | Sound effects, controllable duration |

**Sources:** [README.md:87-94](), [docs/moss_tts_model_card.md:65-68](), [docs/moss_ttsd_model_card.md:38-40]()

---

## Model Architecture Mapping

The following diagram shows how the five production models map to their underlying architecture implementations and the code classes used for loading them:

```mermaid
graph TB
    subgraph "Production Models"
        TTS_8B["MOSS-TTS (8B)<br/>OpenMOSS-Team/MOSS-TTS"]
        TTS_LOCAL["MOSS-TTS-Local (1.7B)<br/>OpenMOSS-Team/MOSS-TTS-Local-Transformer"]
        TTSD["MOSS-TTSD-v1.0 (8B)<br/>OpenMOSS-Team/MOSS-TTSD-v1.0"]
        VG["MOSS-VoiceGenerator (1.7B)<br/>OpenMOSS-Team/MOSS-VoiceGenerator"]
        SE["MOSS-SoundEffect (8B)<br/>OpenMOSS-Team/MOSS-SoundEffect"]
        TTSR["MOSS-TTS-Realtime (1.7B)<br/>OpenMOSS-Team/MOSS-TTS-Realtime"]
    end
    
    subgraph "Architecture Implementations"
        DELAY_ARCH["MossTTSDelayModel<br/>moss_tts_delay/modeling_moss_tts.py"]
        LOCAL_ARCH["MossTTSLocalModel<br/>moss_tts_local/modeling_moss_tts_local.py"]
        REAL_ARCH["MossTTSRealtime<br/>moss_tts_realtime/modeling_moss_tts_realtime.py"]
    end
    
    subgraph "Processor Classes"
        DELAY_PROC["MossTTSDelayProcessor<br/>moss_tts_delay/processing_moss_tts.py"]
        LOCAL_PROC["MossTTSLocalProcessor<br/>moss_tts_local/processing_moss_tts_local.py"]
        REAL_PROC["MossTTSRealtimeProcessor<br/>moss_tts_realtime/processing_mossttsrealtime.py"]
    end
    
    subgraph "Unified Loading Interface"
        AUTO_MODEL["AutoModel.from_pretrained()"]
        AUTO_PROC["AutoProcessor.from_pretrained()"]
    end
    
    subgraph "Shared Foundation"
        TOKENIZER["MOSS-Audio-Tokenizer (Cat)<br/>MossAudioTokenizer"]
    end
    
    TTS_8B --> DELAY_ARCH
    TTSD --> DELAY_ARCH
    VG --> DELAY_ARCH
    SE --> DELAY_ARCH
    
    TTS_LOCAL --> LOCAL_ARCH
    
    TTSR --> REAL_ARCH
    
    DELAY_ARCH --> DELAY_PROC
    LOCAL_ARCH --> LOCAL_PROC
    REAL_ARCH --> REAL_PROC
    
    AUTO_MODEL --> DELAY_ARCH
    AUTO_MODEL --> LOCAL_ARCH
    AUTO_MODEL --> REAL_ARCH
    
    AUTO_PROC --> DELAY_PROC
    AUTO_PROC --> LOCAL_PROC
    AUTO_PROC --> REAL_PROC
    
    DELAY_PROC --> TOKENIZER
    LOCAL_PROC --> TOKENIZER
    REAL_PROC --> TOKENIZER
```

**Sources:** [docs/moss_tts_model_card.md:42-50](), [docs/moss_tts_realtime_model_card.md:86-87](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-29]()

---

## Model Selection Decision Flow

```mermaid
graph TD
    START["Model Selection"]
    
    START --> Q_USECASE{"Primary Use Case?"}
    
    Q_USECASE -->|"General TTS<br/>Voice Cloning"| TTS_CHOICE["MOSS-TTS"]
    Q_USECASE -->|"Multi-speaker<br/>Dialogue/Podcast"| TTSD_CHOICE["MOSS-TTSD-v1.0"]
    Q_USECASE -->|"Voice Design<br/>No Reference"| VG_CHOICE["MOSS-VoiceGenerator"]
    Q_USECASE -->|"Real-time Agent<br/>Low Latency"| TTSR_CHOICE["MOSS-TTS-Realtime"]
    Q_USECASE -->|"Sound Effects<br/>Environmental Audio"| SE_CHOICE["MOSS-SoundEffect"]
    
    TTS_CHOICE --> TTS_VARIANT{"Priority?"}
    TTS_VARIANT -->|"Production Stability<br/>Long Context"| TTS_8B_FINAL["MOSS-TTS 8B<br/>MossTTSDelay"]
    TTS_VARIANT -->|"Research Quality<br/>Variable Bitrate"| TTS_LOCAL_FINAL["MOSS-TTS-Local 1.7B<br/>MossTTSLocal"]
    
    TTSD_CHOICE --> TTSD_FINAL["MOSS-TTSD-v1.0 8B<br/>Up to 5 speakers<br/>60 min dialogue"]
    VG_CHOICE --> VG_FINAL["MOSS-VoiceGenerator 1.7B<br/>Instruction-driven<br/>Zero-shot design"]
    TTSR_CHOICE --> TTSR_FINAL["MOSS-TTS-Realtime 1.7B<br/>Streaming synthesis<br/>Context-aware"]
    SE_CHOICE --> SE_FINAL["MOSS-SoundEffect 8B<br/>Wide category coverage<br/>Controllable duration"]
```

**Sources:** [README.md:87-94](), [docs/moss_tts_model_card.md:63-69](), [docs/moss_ttsd_model_card.md:3-16]()

---

## MOSS-TTS

### Overview
MOSS-TTS is the flagship foundational TTS model designed for high-fidelity, zero-shot voice cloning and long-form speech generation. For details, see [MOSS-TTS](#4.1).

### Model Specifications
| Specification | MOSS-TTS (8B) | MOSS-TTS-Local (1.7B) |
|--------------|---------------|----------------------|
| Architecture | `MossTTSDelay` | `MossTTSLocal` |
| Parameters | 8 billion | 1.7 billion |
| Model ID (HF) | `OpenMOSS-Team/MOSS-TTS` | `OpenMOSS-Team/MOSS-TTS-Local-Transformer` |

### Key Capabilities
* **Zero-shot Voice Cloning**: Clone timbre from short reference audio (3-10s) [docs/moss_tts_model_card.md:25]().
* **Ultra-long Speech**: Supports up to 1 hour of stable generation [docs/moss_tts_model_card.md:26]().
* **Pronunciation Control**: Supports Pinyin, IPA, and mixed input modalities [docs/moss_tts_model_card.md:28-32]().

**Sources:** [docs/moss_tts_model_card.md:1-22](), [docs/moss_tts_model_card.md:63-69]()

---

## MOSS-TTSD

### Overview
MOSS-TTSD is a specialized model for generating expressive, multi-speaker dialogues with ultra-long continuity. For details, see [MOSS-TTSD](#4.2).

### Model Specifications
| Specification | Value |
|--------------|-------|
| Architecture | `MossTTSDelay` |
| Parameters | 8 billion |
| Max Speakers | 1-5 concurrent speakers |
| Max Duration | Up to 60 minutes continuous |

### Key Capabilities
* **Multi-Party Conversational Generation**: Handles natural turn-taking and persona maintenance [docs/moss_ttsd_model_card.md:19]().
* **Continuation Workflow**: Uses a prefix-based continuation for long dialogues [docs/moss_ttsd_model_card.md:48-50]().

**Sources:** [docs/moss_ttsd_model_card.md:1-26](), [docs/moss_ttsd_model_card.md:36-40]()

---

## MOSS-VoiceGenerator

### Overview
MOSS-VoiceGenerator is a voice design model that generates diverse voices and speaking styles directly from text instructions, without requiring reference audio. For details, see [MOSS-VoiceGenerator](#4.3).

### Model Specifications
| Specification | Value |
|--------------|-------|
| Architecture | `MossTTSDelay` |
| Parameters | 1.7 billion |
| Operation Mode | Instruction-driven (Zero-shot) |

### Key Capabilities
* **Instruction-driven Synthesis**: Unifies timbre design and style control via free-form text prompts [docs/moss_voice_generator_model_card.md:21]().
* **Highly Expressive**: Dynamic emotional delivery with authentic breathing and pauses [docs/moss_voice_generator_model_card.md:14-15]().

**Sources:** [docs/moss_voice_generator_model_card.md:1-21]()

---

## MOSS-TTS-Realtime

### Overview
MOSS-TTS-Realtime is a specialized model for real-time voice agents that maintains multi-turn context awareness across conversations. For details, see [MOSS-TTS-Realtime](#4.4).

### Model Specifications
| Specification | Value |
|--------------|-------|
| Architecture | `MossTTSRealtime` |
| Parameters | 1.7 billion |
| Latency (TTFB) | ~180ms (on L20 GPU) |

### Key Capabilities
* **Context-Aware Generation**: Conditions speech on both textual and acoustic history from previous turns [docs/moss_tts_realtime_model_card.md:2-4]().
* **Streaming Session**: Uses `MossTTSRealtimeInference` for incremental audio response generation [docs/moss_tts_realtime_model_card.md:121-143]().

**Sources:** [docs/moss_tts_realtime_model_card.md:1-41](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-29]()

---

## MOSS-SoundEffect

### Overview
MOSS-SoundEffect is a content creation model specialized in generating environmental sound effects and audio from textual descriptions. For details, see [MOSS-SoundEffect](#4.5).

### Model Specifications
| Specification | Value |
|--------------|-------|
| Architecture | `MossTTSDelay` |
| Parameters | 8 billion |
| Input Format | `ambient_sound` text descriptions |

### Key Capabilities
* **Category Coverage**: Natural environments, urban scenes, animals, and human actions [docs/moss_sound_effect_model_card.md:20-24]().
* **Controllable Duration**: Duration controlled via token count (1s ≈ 12.5 tokens) [docs/moss_sound_effect_model_card.md:142]().

**Sources:** [docs/moss_sound_effect_model_card.md:1-34](), [docs/moss_sound_effect_model_card.md:139-143]()

---

## Multi-turn Context Architecture (Realtime)

```mermaid
graph LR
    subgraph "Context Inputs"
        PREV_TEXT["Previous Turn Text<br/>text_history"]
        PREV_AUDIO["Acoustic History<br/>audio_tokens"]
    end
    
    subgraph "Current Turn"
        CURR_TEXT["Current Text<br/>push_text()"]
        REF_AUDIO["Reference Audio<br/>(timbre)"]
    end
    
    subgraph "MossTTSRealtime"
        PROC["MossTTSRealtimeProcessor<br/>make_ensemble() / make_user_prompt()"]
        BACKBONE["Transformer Backbone<br/>Context Modeling"]
        STREAM_GEN["Streaming Generation<br/>drain()"]
    end
    
    PREV_TEXT --> PROC
    PREV_AUDIO --> PROC
    CURR_TEXT --> PROC
    REF_AUDIO --> PROC
    
    PROC --> BACKBONE
    BACKBONE --> STREAM_GEN
    STREAM_GEN --> OUTPUT["Audio Chunks"]
```

**Sources:** [docs/moss_tts_realtime_model_card.md:10-17](), [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:107-131]()

---

