<!-- source: DeepWiki mcp.deepwiki.com · repo Plachtaa/seed-vc · page 2 Voice Conversion Models · fetched 2026-12-09 -->

# Voice Conversion Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [modules/audio.py](modules/audio.py)
- [modules/diffusion_transformer.py](modules/diffusion_transformer.py)
- [modules/flow_matching.py](modules/flow_matching.py)
- [modules/length_regulator.py](modules/length_regulator.py)

</details>



This page describes the voice conversion models available in the Seed-VC repository. These models transform speech from a source speaker to match the voice characteristics of a target speaker while preserving the linguistic content of the original speech.

For information about using these models through the provided interfaces, see [User Interfaces](#3). For details about specific model architectures, see [V1 Model Architecture](#2.1) and [V2 Model Architecture](#2.2).

## Overview

Seed-VC provides two main generations of voice conversion models:

1. **V1 Models**: Based on Diffusion Transformer (DiT) architecture
2. **V2 Models**: Based on Conditional Flow Matching (CFM) and Autoregressive (AR) architecture

The models differ in their architecture, capabilities, and use cases:

| Version | Name | Purpose | Sampling Rate | Content Encoder | Vocoder | Hidden Dim | N Layers | Parameters | Remarks |
|---------|------|---------|---------------|-----------------|---------|------------|----------|------------|---------|
| v1.0 | seed-uvit-tat-xlsr-tiny | Voice Conversion (VC) | 22050 | XLSR-large | HIFT | 384 | 9 | 25M | Suitable for real-time voice conversion |
| v1.0 | seed-uvit-whisper-small-wavenet | Voice Conversion (VC) | 22050 | Whisper-small | BigVGAN | 512 | 13 | 98M | Suitable for offline voice conversion |
| v1.0 | seed-uvit-whisper-base | Singing Voice Conversion (SVC) | 44100 | Whisper-small | BigVGAN | 768 | 17 | 200M | Strong zero-shot performance, singing voice conversion |
| v2.0 | hubert-bsqvae-small | Voice & Accent Conversion (VC) | 22050 | ASTRAL-Quantization | BigVGAN | 512 | 13 | 67M(CFM) + 90M(AR) | Best in suppressing source speaker traits |

Sources: [README.md:38-45]()

## Voice Conversion Pipeline

At a high level, all models in Seed-VC follow a similar voice conversion pipeline:

```mermaid
flowchart LR
    subgraph "Input"
        Source["Source Audio"]
        Target["Reference Audio"]
    end
    
    subgraph "Feature Extraction"
        Source --> SemFn["Semantic Function<br/>(Whisper/XLSR/ASTRAL)"]
        Source --> F0Fn["F0 Function<br/>(RMVPE)"]
        Target --> StyleFn["Style Extraction<br/>(CAMPPlus)"]
    end
    
    subgraph "Voice Conversion"
        SemFn --> LengthReg["Length Regulation"]
        F0Fn --> |"Optional"| LengthReg
        LengthReg --> DiffModel["Diffusion Model<br/>(DiT/CFM)"]
        StyleFn --> DiffModel
    end
    
    subgraph "Audio Synthesis"
        DiffModel --> Vocoder["Vocoder<br/>(HIFT/BigVGAN/HiFiGAN)"]
        Vocoder --> Output["Output Audio"]
    end
```

The pipeline consists of the following steps:

1. **Content Extraction**: Extract linguistic content from the source audio using content encoders (XLSR, Whisper, or ASTRAL)
2. **F0 Extraction** (optional): Extract fundamental frequency (F0) for pitch information, particularly important for singing voice conversion
3. **Speaker Extraction**: Extract speaker characteristics from the reference audio using style encoders
4. **Length Regulation**: Adjust the timing of content features to match the desired output length
5. **Voice Conversion**: Transform the source content with the reference speaker characteristics using DiT (V1) or CFM (V2)
6. **Audio Synthesis**: Generate the converted audio using a vocoder (HIFT, BigVGAN, or HiFiGAN)

Sources: [README.md:51-76](), [README.md:80-95]()

## Model Comparison

The V1 and V2 models take fundamentally different approaches to voice conversion:

```mermaid
graph TD
    subgraph "V1 Model Pipeline"
        V1Source["Source Audio"] --> V1Content["Content Encoder<br/>(XLSR/Whisper)"]
        V1Target["Reference Audio"] --> V1Style["Style Encoder<br/>(CAMPPlus)"]
        V1Content --> V1DiT["Diffusion Transformer<br/>(DiT)"]
        V1Style --> V1DiT
        V1DiT --> V1Vocoder["Vocoder<br/>(HIFT/BigVGAN)"]
        V1Vocoder --> V1Output["Converted Audio"]
    end
    
    subgraph "V2 Model Pipeline"
        V2Source["Source Audio"] --> V2Content["Speech Tokenizer<br/>(ASTRAL)"]
        V2Target["Reference Audio"] --> V2Content
        V2Target --> V2Style["Style Extraction"]
        V2Content --> V2AR["AR Model<br/>(Optional for style/accent)"]
        V2Style --> V2AR
        V2AR --> V2CFM["Conditional Flow Matching<br/>(CFM)"]
        V2Style --> V2CFM
        V2CFM --> V2Vocoder["Vocoder<br/>(BigVGAN)"]
        V2Vocoder --> V2Output["Converted Audio"]
    end
```

Key differences include:
- **V1** uses continuous diffusion models with gradual denoising
- **V2** uses discrete tokenization and flow matching with optional autoregressive components
- **V1** focuses primarily on voice timbre conversion
- **V2** better handles accent/speaking style conversion

Sources: [README.md:40-45]()

## V1 Models: Key Components

The V1 models use a Diffusion Transformer (DiT) architecture implemented in [modules/diffusion_transformer.py:407-537]().

### DiT Architecture

```mermaid
graph TD
    subgraph "DiT Model Components"
        Input["Input Mel-spectrogram"] --> xEmbed["Feature Embedder<br/>x_embedder"]
        Time["Timestep t"] --> tEmbed["Timestep Embedder<br/>t_embedder"]
        Style["Style Vector"] --> sEmb["Style Conditioning"]
        Content["Content Features"] --> cEmb["Content Projection"]
        
        xEmbed --> Merge["cond_x_merge_linear"]
        tEmbed --> Trans["transformer"]
        sEmb --> Merge
        cEmb --> Merge
        
        Merge --> Trans
        Trans --> FinalMLP["final_mlp/wavenet"]
        FinalMLP --> Output["Output Mel-spectrogram"]
    end
```

The DiT components include:
- **Feature Embedders**: Transform input mel-spectrograms into representation space
- **Timestep Embedder**: Encodes the diffusion timestep 
- **Transformer Blocks**: Process the features with self-attention and feed-forward layers
- **Conditional Layer Norm**: Applies adaptive normalization based on timestep/style
- **Final Layer**: Produces the output mel-spectrogram (either MLP or WaveNet)

Sources: [modules/diffusion_transformer.py:407-482]()

### Diffusion Process Parameters

V1 models support the following key inference parameters:
- `diffusion-steps`: Controls denoising steps (higher = better quality, slower inference)
- `inference-cfg-rate`: Controls classifier-free guidance strength (default 0.7)
- `f0-condition`: For pitch-preserving conversion (mainly for singing)
- `auto-f0-adjust`: Adjusts source pitch to target pitch level
- `semi-tone-shift`: Shifts pitch by semitones for singing conversion

Sources: [README.md:54-77]()

## V2 Models: Key Components

The V2 model uses Conditional Flow Matching (CFM) implemented in [modules/flow_matching.py:159-167]() along with an optional autoregressive (AR) model.

### Conditional Flow Matching

```mermaid
graph TD
    subgraph "CFM Components"
        Input["Input Features"] --> DiT["DiT Estimator"]
        Time["Timestep t"] --> DiT
        Style["Style Vector"] --> DiT
        Content["Content Features"] --> DiT
        
        DiT --> ODE["ODE Solver<br/>solve_euler()"]
        ODE --> Output["Output Features"]
    end
```

V2 models support these key inference parameters:
- `intelligibility-cfg-rate`: Controls content clarity (0.0-1.0)
- `similarity-cfg-rate`: Controls similarity to reference voice (0.0-1.0) 
- `convert-style`: Whether to use AR model for accent conversion
- `anonymization-only`: Ignores reference audio for pure anonymization
- `top-p`, `temperature`, `repetition-penalty`: Controls AR model behavior

Sources: [README.md:81-93](), [modules/flow_matching.py:30-112]()

## Length Regulation

A critical component in both models is the length regulator implemented in [modules/length_regulator.py:28-141](). This adjusts content feature timing to match desired output length.

```mermaid
graph TD
    subgraph "InterpolateRegulator"
        Input["Input Features"] --> Embed["Feature Embedding"]
        Lengths["Target Lengths"] --> Interp["interpolate()"]
        
        Embed --> Interp
        Interp --> Model["model (Conv Layers)"]
        Model --> Output["Length-Adjusted Features"]
        
        F0["Optional F0"] --> F0Emb["f0_embedding"]
        F0Emb --> |"+"| Model
    end
```

The regulator supports:
- Both discrete and continuous inputs 
- Optional F0 conditioning (important for singing voice conversion)
- Feature interpolation for length adjustment
- Vector quantization (optional)

Sources: [modules/length_regulator.py:28-141]()

## Model Selection Guide

Choosing the right model depends on your specific use case:

| Model | Best For | Trade-offs |
|-------|----------|------------|
| V1 tiny (XLSR) | Real-time voice conversion | Lower quality, faster inference (~150ms per chunk) |
| V1 small (Whisper) | Offline voice conversion | Better quality, slower inference |
| V1 base (Whisper) | Singing voice conversion | High quality for singing, requires F0 conditioning |
| V2 | Voice & accent conversion | Best at anonymizing source, supports accent conversion |

Sources: [README.md:142](), [README.md:38-45]()

## Summary

Seed-VC provides multiple voice conversion models to suit different use cases:
- **V1 models** use Diffusion Transformers for high-quality voice conversion
- **V2 models** combine CFM with AR techniques for better voice and accent conversion
- Different variants are optimized for real-time, offline, and singing voice conversion

For information on using these models, see [User Interfaces](#3). For training details, see [Training and Fine-tuning](#5).

Sources: [README.md:161-217]()

---

