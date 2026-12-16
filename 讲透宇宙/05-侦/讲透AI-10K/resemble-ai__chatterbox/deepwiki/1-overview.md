<!-- source: DeepWiki mcp.deepwiki.com · repo resemble-ai/chatterbox · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chatterbox-Turbo.jpg](Chatterbox-Turbo.jpg)
- [README.md](README.md)
- [src/chatterbox/__init__.py](src/chatterbox/__init__.py)

</details>



## Purpose and Scope

This document provides an introduction to the Chatterbox TTS family, a set of three open-source text-to-speech models developed by Resemble AI. It describes the three model variants, their key features, and the shared architectural components that power them. For detailed installation instructions, see **Getting Started**. For model-specific documentation, see **Model Variants**. For deep dives into the T3 and S3Gen architectures, see sections **T3 Model Architecture** and **S3Gen Model Architecture**.

Sources: [README.md:4-21](), [README.md:160-169]()

## The Chatterbox TTS Family

Chatterbox consists of three model variants, each optimized for different use cases while sharing a common underlying architecture. All models provide zero-shot voice cloning using reference audio prompts.

| Model | Class Name | Parameters | Languages | Key Features | Primary Use Case |
|-------|-----------|------------|-----------|--------------|------------------|
| **Chatterbox-Turbo** | `ChatterboxTurboTTS` | 350M | English | Paralinguistic tags (`[laugh]`, `[cough]`, etc.)<br/>1-step decoder<br/>Lower VRAM requirements | Low-latency voice agents<br/>Production deployments |
| **Chatterbox-Multilingual** | `ChatterboxMultilingualTTS` | 500M | 23+ | Zero-shot cloning across languages<br/>Language-specific preprocessing | Global applications<br/>Localization |
| **Chatterbox** (Original) | `ChatterboxTTS` | 500M | English | CFG and exaggeration tuning<br/>Creative control parameters | General TTS<br/>Expressive/dramatic speech |

Sources: [README.md:23-31](), [src/chatterbox/__init__.py:9-11]()

### Supported Languages (Multilingual Model)

The `ChatterboxMultilingualTTS` model supports 23 languages: Arabic (ar), Danish (da), German (de), Greek (el), English (en), Spanish (es), Finnish (fi), French (fr), Hebrew (he), Hindi (hi), Italian (it), Japanese (ja), Korean (ko), Malay (ms), Dutch (nl), Norwegian (no), Polish (pl), Portuguese (pt), Russian (ru), Swedish (sv), Swahili (sw), Turkish (tr), Chinese (zh).

Sources: [README.md:103-104](), [src/chatterbox/__init__.py:11-11]()

## System Architecture

### Model Variant APIs and Shared Components

The following diagram shows how the three model variants relate to shared core components and specific text processing logic.

**Diagram: Model Hierarchy and Code Entity Association**
```mermaid
graph TB
    subgraph "Public API Layer"
        TurboAPI["ChatterboxTurboTTS<br/>(chatterbox.tts_turbo)"]
        MultiAPI["ChatterboxMultilingualTTS<br/>(chatterbox.mtl_tts)"]
        OriginalAPI["ChatterboxTTS<br/>(chatterbox.tts)"]
        VCAPI["ChatterboxVC<br/>(chatterbox.vc)"]
    end
    
    subgraph "Core Model Components"
        T3Model["T3<br/>(chatterbox.model.t3_model)"]
        S3GenModel["S3Gen<br/>(chatterbox.model.s3gen)"]
        VoiceEnc["VoiceEncoder<br/>(chatterbox.model.campplus)"]
    end
    
    subgraph "Text Processing"
        EnTok["EnTokenizer<br/>(chatterbox.text_process.en_tokenizer)"]
        MTLTok["MTLTokenizer<br/>(chatterbox.text_process.tokenizer)"]
    end
    
    subgraph "Audio Processing"
        S3Tok["S3Tokenizer<br/>(chatterbox.model.s3tokenizer)"]
    end
    
    TurboAPI --> T3Model
    TurboAPI --> S3GenModel
    TurboAPI --> VoiceEnc
    TurboAPI --> EnTok
    
    MultiAPI --> T3Model
    MultiAPI --> S3GenModel
    MultiAPI --> VoiceEnc
    MultiAPI --> MTLTok
    
    OriginalAPI --> T3Model
    OriginalAPI --> S3GenModel
    OriginalAPI --> VoiceEnc
    OriginalAPI --> EnTok

    VCAPI --> S3GenModel
    VCAPI --> VoiceEnc
    
    S3GenModel --> S3Tok
```

All three model variants share core components but differ in configuration. `T3` handles text-to-speech-token conversion, `S3Gen` (via `S3Token2Wav` logic) handles speech-token-to-audio conversion, and `VoiceEncoder` extracts speaker embeddings from reference audio.

Sources: [README.md:13-31](), [src/chatterbox/__init__.py:9-11]()

### Two-Stage Generation Pipeline

Chatterbox uses a two-stage architecture for audio synthesis, bridging discrete tokens and continuous waveforms.

**Diagram: Data Flow and Component Interaction**
```mermaid
flowchart LR
    subgraph "Input"
        TextInput["Text Input"]
        RefAudio["Reference Audio<br/>(10s recommended)"]
    end
    
    subgraph "Stage 1: T3 Model"
        TextProc["Text Processing<br/>EnTokenizer / MTLTokenizer"]
        SpeakerEmb["VoiceEncoder<br/>extract speaker_emb"]
        T3["T3 Model<br/>Text Tokens → Speech Tokens"]
    end
    
    subgraph "Stage 2: S3Gen Model"
        S3Tokenizer["S3Tokenizer<br/>extract ref tokens"]
        FlowMatching["CausalMaskedDiffWithXvec<br/>Flow Matching<br/>Tokens → Mels"]
        Vocoder["HiFTGenerator<br/>Mel → Waveform"]
    end
    
    subgraph "Post-Processing"
        Watermark["PerTh Watermarking"]
    end
    
    subgraph "Output"
        AudioOut["Audio Output<br/>24kHz WAV"]
    end
    
    TextInput --> TextProc
    TextProc --> T3
    RefAudio --> SpeakerEmb
    SpeakerEmb --> T3
    
    T3 --> |"Speech Tokens (25Hz)"| FlowMatching
    RefAudio --> S3Tokenizer
    S3Tokenizer --> FlowMatching
    
    FlowMatching --> Vocoder
    Vocoder --> Watermark
    Watermark --> AudioOut
```

**Stage 1 (T3)**: Text is tokenized and combined with a `speaker_emb` (extracted from reference audio via `VoiceEncoder`) to generate discrete speech tokens at a 25Hz frame rate.

**Stage 2 (S3Gen)**: Speech tokens are converted to mel-spectrograms using flow matching (via `CausalMaskedDiffWithXvec`), then vocoded to 24kHz audio waveforms using `HiFTGenerator`.

Sources: [README.md:15-17](), [README.md:61-68](), [README.md:117-120]()

### Sample Rate Handling

The pipeline processes audio at specific internal sample rates:
- **16kHz (`S3_SR`)**: Used for the `VoiceEncoder` and `S3Tokenizer` (speech token extraction).
- **24kHz (`S3GEN_SR`)**: Used for the final audio output and the `HiFTGenerator` vocoder.

The T3 model produces speech tokens at 25Hz, which are upsampled to 50Hz in S3Gen to match the mel-spectrogram frame rate.

Sources: [README.md:67-68](), [README.md:83-90]()

## Key Features

### Zero-Shot Voice Cloning

All models support zero-shot voice cloning using a reference audio prompt (provided via `audio_prompt_path`). A 10-second reference clip is recommended to extract high-quality speaker embeddings.

Sources: [README.md:65](), [README.md:97-98]()

### Paralinguistic Tags (Turbo Only)

`ChatterboxTurboTTS` natively supports paralinguistic tags embedded in text, such as `[laugh]`, `[chuckle]`, and `[cough]`. These allow for non-speech vocalizations to be synthesized directly from the text input.

Sources: [README.md:17](), [README.md:62]()

### Built-in Watermarking

All models automatically embed imperceptible neural watermarks using Resemble AI's **PerTh** (Perceptual Threshold) watermarking system. This ensures responsible AI usage by allowing the origin of the audio to be identified even after compression or editing.

Sources: [README.md:117-125]()

## Configuration Differences

The model variants differ primarily in their parameter count and inference efficiency:

| Configuration | Turbo | Multilingual | Original |
|---------------|-------|--------------|----------|
| **Parameter Count** | 350M | 500M | 500M |
| **Decoder Steps** | 1 (Distilled) | 10 | 10 |
| **Language Support** | English | 23+ Languages | English |
| **Primary Tokenizer**| `EnTokenizer` | `MTLTokenizer` | `EnTokenizer` |

The `ChatterboxTurboTTS` model utilizes a distilled speech-token-to-mel decoder, reducing the required diffusion steps from 10 down to 1 for ultra-low latency.

Sources: [README.md:15](), [README.md:23-31]()

## Repository Structure

| Directory/File | Purpose |
|----------------|---------|
| `src/chatterbox/` | Main package containing model implementations. |
| `src/chatterbox/model/` | Core architectures including `T3`, `S3Gen`, and `VoiceEncoder`. |
| `src/chatterbox/text_process/` | Tokenization and language-specific normalization logic. |
| `src/chatterbox/tts_turbo.py` | Implementation of the `ChatterboxTurboTTS` class. |
| `src/chatterbox/mtl_tts.py` | Implementation of the `ChatterboxMultilingualTTS` class. |
| `src/chatterbox/tts.py` | Implementation of the original `ChatterboxTTS` class. |
| `src/chatterbox/vc.py` | Implementation of the `ChatterboxVC` voice conversion class. |

Sources: [src/chatterbox/__init__.py:1-11](), [README.md:56-101]()

---

