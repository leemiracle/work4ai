<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS · page 8 Reference · fetched 2026-12-09 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)

</details>



This page provides comprehensive reference documentation for the MOSS-TTS Family, including generation hyperparameters, model specifications, evaluation metrics, message format structures, and configuration classes. This reference is intended for developers and researchers who need precise technical details about APIs, parameters, and system specifications.

For implementation details about how these components work together, see [Implementation Guide](#5). For practical usage patterns, see individual model documentation ([MOSS-TTS](#4.1), [MOSS-TTSD](#4.2), [MOSS-VoiceGenerator](#4.3), [MOSS-TTS-Realtime](#4.4), [MOSS-SoundEffect](#4.5)).

---

## 8.1 Generation Hyperparameters

The MOSS-TTS Family uses a set of generation hyperparameters to control the sampling behavior during autoregressive audio token generation. These parameters are passed to the `model.generate()` method and affect the quality, diversity, and stability of the synthesized audio.

### Core Generation Parameters

| Parameter | Type | Required | Description | Impact |
|---|---|---|---|---|
| `max_new_tokens` | `int` | Yes | Maximum number of audio tokens to generate. Controls duration. | **1 second ≈ 12.5 tokens**. For 30s audio, use ~375 tokens; for 1 minute, use ~750 tokens. |
| `audio_temperature` | `float` | No | Controls randomness in sampling distribution. | Higher values (>1.5) increase prosodic variation and expressiveness. Lower values (<1.0) produce more stable, conservative output. |
| `audio_top_p` | `float` | No | Nucleus sampling threshold. Considers tokens with cumulative probability ≥ p. | Lower values (0.7-0.8) are more conservative; higher values (0.9-0.95) allow more diversity. |
| `audio_top_k` | `int` | No | Limits sampling to top-k most probable tokens. | Lower values (10-25) tighten the sampling space; higher values (50-100) allow broader exploration. |
| `audio_repetition_penalty` | `float` | No | Penalizes previously generated tokens to reduce repetition. | Values >1.0 discourage repetition. Typical range: 1.0-1.2. |

**Sources:** [docs/moss_voice_generator_model_card.md:143-151](), [docs/moss_tts_model_card.md:70-76]()

### Model-Specific Recommended Settings

Optimal hyperparameter settings vary across the family based on architecture and training objectives.

| Model | audio_temperature | audio_top_p | audio_top_k | audio_repetition_penalty |
|---|---:|---:|---:|---:|
| **MOSS-TTS (Delay, 8B)** | 1.7 | 0.8 | 25 | 1.0 |
| **MOSS-TTS (Local, 1.7B)** | 1.0 | 0.95 | 50 | 1.1 |
| **MOSS-TTSD-v1.0** | 1.1 | 0.9 | 50 | 1.1 |
| **MOSS-VoiceGenerator** | 1.5 | 0.6 | 50 | 1.1 |
| **MOSS-SoundEffect** | 1.5 | 0.6 | 50 | 1.2 |

**Sources:** [docs/moss_tts_model_card.md:70-76](), [docs/moss_ttsd_model_card.md:44-46](), [docs/moss_sound_effect_model_card.md:40-42](), [docs/moss_voice_generator_model_card.md:25-27]()

### Duration Control

The `tokens` parameter in `UserMessage` provides target duration hints. 
- **1 second ≈ 12.5 audio tokens** (at 12.5 Hz frame rate from Cat tokenizer).
- For 10 seconds: `tokens=125`.

**Sources:** [docs/moss_sound_effect_model_card.md:142](), [docs/moss_tts_model_card.md:22-27]()

### Parameter Interaction Diagram

```mermaid
graph TB
    subgraph "Generation Control Flow"
        INPUT["Input: text, reference, tokens"]
        ENCODE["Processor Encoding"]
        GENERATE["model.generate()"]
        
        subgraph "Sampling Parameters"
            TEMP["audio_temperature<br/>Randomness Control"]
            TOPP["audio_top_p<br/>Nucleus Sampling"]
            TOPK["audio_top_k<br/>Top-K Filtering"]
            REP["audio_repetition_penalty<br/>Repetition Suppression"]
        end
        
        subgraph "Length Control"
            MAX["max_new_tokens<br/>Hard Upper Bound"]
            TARGET["tokens (in UserMessage)<br/>Target Duration Hint"]
        end
        
        DECODE["processor.decode()"]
        OUTPUT["Output: audio waveform"]
    end
    
    INPUT --> ENCODE
    ENCODE --> GENERATE
    
    TARGET -.->|"influences"| GENERATE
    MAX -->|"limits"| GENERATE
    TEMP -->|"modulates"| GENERATE
    TOPP -->|"filters"| GENERATE
    TOPK -->|"constrains"| GENERATE
    REP -->|"adjusts"| GENERATE
    
    GENERATE --> DECODE
    DECODE --> OUTPUT
```

**Sources:** [docs/moss_voice_generator_model_card.md:143-151](), [docs/moss_sound_effect_model_card.md:123-127]()

---

## 8.2 Model Specifications

### Complete Model Comparison Table

| Model | Architecture | Parameters | Sampling Rate | NVQ Layers | Key Capabilities |
|---|---|---:|---:|---:|---|
| **MOSS-TTS** (Delay) | `MossTTSDelay` | 8B | 24 kHz | 16-32 | Zero-shot cloning, long-form stable generation |
| **MOSS-TTS** (Local) | `MossTTSLocal` | 1.7B | 24 kHz | 32 (variable) | SOTA objective metrics, variable bitrate |
| **MOSS-TTSD** | `MossTTSDelay` | 8B | 24 kHz | 16 | Multi-speaker (1-5), ultra-long dialogue (60 min) |
| **MOSS-VoiceGenerator** | `MossTTSDelay` | 1.7B | 24 kHz | 32 | Instruction-to-voice design |
| **MOSS-TTS-Realtime** | `MossTTSRealtime` | 1.7B | 24 kHz | 16 | Real-time streaming, multi-turn context |
| **MOSS-SoundEffect** | `MossTTSDelay` | 8B | 24 kHz | 32 | Environmental sound FX generation |

**Sources:** [docs/moss_tts_model_card.md:65-68](), [docs/moss_ttsd_model_card.md:38-40](), [README.md:89-101]()

### Architecture Overview

```mermaid
graph TB
    subgraph "MOSS-TTS Family Architectures"
        
        subgraph "MossTTSDelay"
            DELAY_CORE["Single Transformer Backbone<br/>(n_vq + 1) prediction heads"]
            DELAY_PATTERN["Delay Pattern Scheduling"]
            DELAY_MODELS["Used by:<br/>MOSS-TTS (8B), MOSS-TTSD,<br/>VoiceGenerator, SoundEffect"]
            
            DELAY_CORE --> DELAY_PATTERN
            DELAY_PATTERN --> DELAY_MODELS
        end
        
        subgraph "MossTTSLocal"
            LOCAL_GLOBAL["Global Transformer<br/>Qwen3-1.7B"]
            LOCAL_LOCAL["Local Transformer<br/>RVQ block generator"]
            LOCAL_MODELS["Used by:<br/>MOSS-TTS-Local (1.7B)"]
            
            LOCAL_GLOBAL --> LOCAL_LOCAL
            LOCAL_LOCAL --> LOCAL_MODELS
        end
        
        subgraph "MossTTSRealtime"
            REAL_HIER["Hierarchical Input<br/>Text + Audio Context"]
            REAL_KV["KV Cache Reuse"]
            REAL_MODELS["Used by:<br/>MOSS-TTS-Realtime (1.7B)"]
            
            REAL_HIER --> REAL_KV
            REAL_KV --> REAL_MODELS
        end
    end
    
    subgraph "Interface"
        TOKENIZER["MOSS-Audio-Tokenizer (Cat)<br/>24kHz → 12.5Hz"]
    end
    
    DELAY_MODELS -.-> TOKENIZER
    LOCAL_MODELS -.-> TOKENIZER
    REAL_MODELS -.-> TOKENIZER
```

**Sources:** [docs/moss_tts_model_card.md:38-55](), [README.md:72-75]()

---

## 8.3 Evaluation and Benchmarks

### MOSS-TTS: Seed-TTS-eval Benchmark

| Model | EN WER (%) ↓ | EN SIM (%) ↑ | ZH CER (%) ↓ | ZH SIM (%) ↑ |
|---|---:|---:|---:|---:|
| **MossTTSDelay-8B** | **1.79** | **71.46** | **1.32** | **77.05** |
| **MossTTSLocal-1.7B** | **1.85** | **73.42** | **1.20** | **78.82** |

**Sources:** [README.md:313-314]()

### MOSS-TTSD: TTSD-eval Benchmark

| Model | ZH - SIM | ZH - ACC | ZH - WER | EN - SIM | EN - ACC | EN - WER |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **MOSS-TTSD-v1.0** | **0.7949** | **0.9587** | **0.0485** | **0.7326** | **0.9626** | 0.0988 |

**Sources:** [README.md:325]()

---

## 8.4 Message Format Reference

### UserMessage Structure

Constructed via `processor.build_user_message()`.

| Field | Type | Models | Description |
|---|---|---|---|
| `text` | `str` | All Speech | Text to synthesize. Supports Pinyin/IPA. |
| `reference` | `List[str]` | TTS, TTSD | Audio file paths for voice cloning. |
| `instruction` | `str` | VoiceGenerator | Text description of desired voice. |
| `ambient_sound` | `str` | SoundEffect | Description of sound to generate. |
| `tokens` | `int` | All | Target duration (1s ≈ 12.5 tokens). |

**Sources:** [docs/moss_sound_effect_model_card.md:138-143](), [docs/moss_voice_generator_model_card.md:135-141]()

### AssistantMessage Structure

| Field | Type | Description |
|---|---|---|
| `audio_codes_list` | `List[str]` | Audio file paths used for continuation mode prefix. |

**Sources:** [docs/moss_ttsd_model_card.md:132-140]()

---

## 8.5 Configuration Reference

### MossTTSDelayConfig

Key fields used by `MossTTSDelayModel`:

- `sampling_rate`: Default 24000. [docs/moss_ttsd_model_card.md:117]()
- `n_codebooks`: Number of RVQ layers (typically 16 or 32). [docs/moss_ttsd_model_card.md:40]()
- `audio_bos_token`: Token ID for audio start. [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:42]()
- `audio_eos_token`: Token ID for audio end. [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:43]()

### MossTTSRealtimeProcessor

Specific parameters for real-time processing:
- `delay_tokens_len`: Number of text tokens to prefill before audio start (default 12). [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:44]()
- `audio_channel_pad`: Padding value for audio channels (default 1024). [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:41]()

**Sources:** [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:34-53]()

---

