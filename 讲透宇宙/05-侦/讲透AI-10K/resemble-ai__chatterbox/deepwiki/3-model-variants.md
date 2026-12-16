<!-- source: DeepWiki mcp.deepwiki.com · repo resemble-ai/chatterbox · page 3 Model Variants · fetched 2026-11-19 -->

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chatterbox-Turbo.jpg](Chatterbox-Turbo.jpg)
- [README.md](README.md)
- [src/chatterbox/__init__.py](src/chatterbox/__init__.py)

</details>



The Chatterbox TTS family consists of three distinct text-to-speech model variants and a dedicated voice conversion model. Each is optimized for specific use cases while sharing core architectural components like the T3 (Token-to-Token) and S3Gen subsystems.

## Variant Overview

The model variants differ in parameter count, language support, and optimization focus:

| Variant | Parameters | Languages | Primary Optimization | Key Differentiators |
|---------|-----------|-----------|---------------------|-------------------|
| **ChatterboxTurboTTS** | 350M | English | Low-latency inference | Paralinguistic tags, 1-step decoder, reduced VRAM |
| **ChatterboxMultilingualTTS** | 500M | 23+ languages | Global coverage | Cross-lingual transfer, language-specific processing |
| **ChatterboxTTS (Original)** | 500M | English | Expressive control | CFG tuning, exaggeration control |
| **ChatterboxVC** | N/A | Voice-agnostic | Voice conversion | Converts existing audio to target speaker |

All variants produce 24kHz output audio and integrate PerTh watermarking for responsible AI deployment.

**Sources:** [README.md:13-31](), [src/chatterbox/__init__.py:9-11]()

## Architecture Comparison

While all variants share the T3 and S3Gen subsystems, they utilize different configurations and tokenization strategies.

### System Mapping: Text to Code Entities

The following diagram bridges the high-level system names with the specific Python classes and configuration types found in the codebase.

```mermaid
graph TB
    subgraph Turbo["ChatterboxTurboTTS (350M)"]
        TurboT3["T3 Model<br/>english_only config"]
        TurboS3["S3Gen<br/>1-step MeanFlow"]
        TurboTok["EnTokenizer<br/>vocab_size: 704"]
    end
    
    subgraph Multi["ChatterboxMultilingualTTS (500M)"]
        MultiT3["T3 Model<br/>multilingual config"]
        MultiS3["S3Gen<br/>10-step CFM"]
        MultiTok["MTLTokenizer<br/>vocab_size: 2454"]
    end
    
    subgraph VC["ChatterboxVC"]
        VCS3["S3Gen<br/>Voice Conversion Path"]
        VCTok["S3Tokenizer<br/>Audio to Tokens"]
    end
    
    subgraph Shared["Shared Components"]
        VE["VoiceEncoder<br/>CAMPPlus<br/>256-dim speaker_emb"]
        Perth["PerthImplicitWatermarker"]
    end
    
    TurboTok --> TurboT3
    MultiTok --> MultiT3
    MultiT3 --> MultiS3
    TurboT3 --> TurboS3
    VCTok --> VCS3
    
    VE --> TurboT3
    VE --> MultiT3
    VE --> VCS3
    
    TurboS3 --> Perth
    MultiS3 --> Perth
    VCS3 --> Perth
```

**Sources:** [src/chatterbox/tts.py:106-127](), [src/chatterbox/mtl_tts.py:22-35](), [src/chatterbox/vc.py:16-25]()

## Key Architectural Differences

### S3Gen Decoder Optimization
The most significant performance difference lies in the `S3Gen` decoder implementation used by the Turbo variant compared to the standard models.

| Aspect | Turbo | Multilingual / Original |
|--------|-------|----------------------|
| Inference steps | 1 | 10 |
| Decoder type | Distilled 1-step | Standard CFM |
| Latency | ~10x faster | Standard |
| VRAM usage | Lower | Higher |

The 1-step decoder in Turbo was achieved through knowledge distillation, reducing generation from 10 steps to just one while retaining high-fidelity output.

**Sources:** [README.md:15-17]()

### Text Processing Pipeline

The text processing logic varies significantly between the English-only models and the multilingual model.

```mermaid
flowchart LR
    subgraph Input
        Text["Raw Text String"]
    end
    
    subgraph TurboPath["ChatterboxTurboTTS"]
        TurboTok["EnTokenizer"]
        TurboTag["Paralinguistic Tags<br/>[laugh], [cough]"]
    end
    
    subgraph MultiPath["ChatterboxMultilingualTTS"]
        MultiPre["MTL Language<br/>Preprocessing"]
        MultiTok["MTLTokenizer"]
    end
    
    subgraph T3Stage["T3 Model Forward"]
        T3["src/chatterbox/models/t3/model.py"]
    end
    
    Text --> TurboTok
    TurboTok --> TurboTag
    TurboTag --> T3
    
    Text --> MultiPre
    MultiPre --> MultiTok
    MultiTok --> T3
```

**Sources:** [src/chatterbox/tts.py:22-61](), [src/chatterbox/mtl_tts.py:37-64]()

## Use Case Selection Guide

### [ChatterboxTurboTTS](#3.1)
**Ideal for:** Low-latency voice agents, production environments, and real-time conversational AI.
- **Key Feature:** Native support for paralinguistic tags like `[laugh]`, `[cough]`, and `[chuckle]`.
- **Efficiency:** 350M parameters and 1-step inference for minimal compute overhead.

### [ChatterboxMultilingualTTS](#3.2)
**Ideal for:** Global localization and cross-lingual voice cloning.
- **Key Feature:** Supports 23+ languages including Chinese, Japanese, Korean, Russian, and Arabic.
- **Processing:** Includes language-specific text normalization (e.g., Jamo for Korean, Hiragana for Japanese).

### [ChatterboxTTS (Original)](#3.3)
**Ideal for:** Creative workflows requiring high expressiveness and manual tuning.
- **Key Feature:** Full control over `cfg_weight` and `exaggeration` parameters.
- **Tuning:** Best for dramatic or emotional speech where pacing needs manual adjustment.

### [ChatterboxVC (Voice Conversion)](#3.4)
**Ideal for:** Changing the speaker identity of existing audio recordings.
- **Key Feature:** Decouples content from identity without requiring text transcription.
- **API:** Uses `set_target_voice` to define the target speaker and `generate` to transform source audio.

**Sources:** [README.md:27-31](), [README.md:103-104](), [src/chatterbox/vc.py:35-50]()

## Generation Parameter Comparison

| Parameter | Turbo | Multilingual | Original | Purpose |
|-----------|-------|--------------|----------|---------|
| `temperature` | ✓ | ✓ | ✓ | Sampling randomness |
| `cfg_weight` | ✗ | ✓ | ✓ | Classifier-free guidance strength |
| `exaggeration` | ✗ | ✓ | ✓ | Emotional intensity control |
| `language_id` | ✗ | ✓ | ✗ | Target language code |
| Paralinguistic tags | ✓ | ✗ | ✗ | In-text expression markers |

**Sources:** [src/chatterbox/tts.py:208-218](), [src/chatterbox/mtl_tts.py:100-110]()

## Responsible AI Integration

All API classes integrate the PerTh watermarking system via `perth.PerthImplicitWatermarker()`. This watermarker is applied to the final waveform before it is returned to the user, ensuring all generated content is traceable.

**Sources:** [src/chatterbox/tts.py:126](), [src/chatterbox/tts.py:271]()

---

