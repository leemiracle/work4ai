<!-- source: DeepWiki mcp.deepwiki.com · repo hubertsiuzdak/snac · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [img/snac.png](img/snac.png)

</details>



SNAC (Multi-Scale Neural Audio Codec) is a neural audio compression system that efficiently encodes audio into discrete codes at low bitrates. This document provides a high-level overview of the SNAC system, its architecture, and key features. For installation instructions and quick start examples, see [Installation & Quick Start](#1.1). For an in-depth explanation of the multi-scale approach that makes SNAC unique, see [Multi-Scale Approach](#1.2).

## What is SNAC?

SNAC is a neural audio codec that converts audio signals into hierarchical discrete tokens at multiple time resolutions. Unlike other neural audio codecs (such as SoundStream, EnCodec, and DAC), SNAC employs a unique multi-scale approach where coarse tokens are sampled less frequently, covering broader time spans.

Key features of SNAC include:
- Low bitrate audio compression (0.98-2.6 kbps)
- High-quality audio reconstruction
- Support for multiple sampling rates (24kHz, 32kHz, 44kHz)
- Hierarchical token structure with multiple resolutions
- Optimized for both speech and music

Sources: [README.md:3-19]()

## System Architecture

SNAC follows an encoder-decoder architecture with residual vector quantization (RVQ) in the middle.

```mermaid
graph TD
    subgraph "High-Level Architecture"
        AudioIn["Input Audio"] --> Encoder
        Encoder --> LatentZ["Latent Representation"]
        LatentZ --> RVQ["Residual Vector Quantization"]
        RVQ --> CodesList["Multi-Scale\nToken List"]
        CodesList --> Decoder
        Decoder --> AudioOut["Reconstructed Audio"]
    end
    
    style Encoder stroke-width:2px
    style RVQ stroke-width:2px
    style Decoder stroke-width:2px
```

**System Components:**
- **Encoder**: Transforms raw audio into a latent representation
- **RVQ**: Converts continuous latent representations into discrete codes at multiple resolutions
- **Decoder**: Reconstructs audio from the quantized representations

The system is implemented as a Python package with the main `SNAC` class orchestrating the encoding, quantization, and decoding processes.

Sources: [README.md:11-21]()

## Multi-Scale Token Structure

The key innovation in SNAC is its multi-scale approach to token representation:

```mermaid
graph TD
    subgraph "Multi-Scale Token Structure"
        Audio["Raw Audio (e.g., 32kHz)"] --> Encoder
        Encoder --> Latent
        Latent --> RVQ["RVQ"]
        
        RVQ --> C1["Coarse Tokens (Level 1)\n~10 Hz temporal resolution"]
        RVQ --> C2["Medium Tokens (Level 2)\n~20 Hz temporal resolution"]
        RVQ --> C3["Fine Tokens (Level 3)\n~40 Hz temporal resolution"]
        RVQ --> C4["Finest Tokens (Level 4)\n~80 Hz temporal resolution"]
        
        C1 --> Modeling["Hierarchical\nToken Structure"]
        C2 --> Modeling
        C3 --> Modeling
        C4 --> Modeling
        
        Modeling --> Decoder
        Decoder --> RecAudio["Reconstructed Audio"]
    end
    
    style RVQ stroke-width:2px
    style Modeling stroke-width:2px
```

In this structure:
- Coarse tokens capture broad audio structures over longer time spans
- Finer tokens capture detailed information at higher temporal resolutions
- Each resolution level complements the others to provide complete audio representation

This hierarchical approach enables SNAC to efficiently represent audio content while maintaining perceptual quality at low bitrates. For example, with coarse tokens at ~10 Hz and a context window of 2048 tokens, the model can effectively capture a consistent structure of an audio track for approximately 3 minutes.

Sources: [README.md:13-19]()

## Code Structure and Module Organization

The SNAC codebase is organized into several Python modules:

```mermaid
graph TD
    subgraph "Package Structure"
        InitPy["snac/__init__.py\n(Exports SNAC class)"]
        SNACpy["snac/snac.py\n(Main SNAC class)"]
        VQpy["snac/vq.py\n(Vector Quantization)"]
        Layerspy["snac/layers.py\n(Encoder & Decoder)"]
        Attentionpy["snac/attention.py\n(Attention Mechanism)"]
    end
    
    InitPy --> SNACpy
    SNACpy --> VQpy
    SNACpy --> Layerspy
    Layerspy --> Attentionpy
    
    style SNACpy stroke-width:2px
```

The central component is the `SNAC` class which orchestrates the entire encoding and decoding process. It relies on specialized modules for vector quantization, neural network layers, and attention mechanisms.

Sources: [README.md:33-62]()

## Pretrained Models

SNAC provides several pretrained models with different configurations:

| Model | Bitrate | Sample Rate | Parameters | Recommended Use Case |
|-------|---------|-------------|------------|----------------------|
| snac_24khz | 0.98 kbps | 24 kHz | 19.8M | Speech |
| snac_32khz | 1.9 kbps | 32 kHz | 54.5M | Music / Sound Effects |
| snac_44khz | 2.6 kbps | 44 kHz | 54.5M | Music / Sound Effects |

All models currently support only single-channel (mono) audio.

Sources: [README.md:25-31]()

## Basic Usage Flow

```mermaid
sequenceDiagram
    participant User
    participant SNAC as "SNAC Model"
    participant HF as "Hugging Face Hub"
    
    User->>SNAC: Initialize model (SNAC.from_pretrained)
    SNAC->>HF: Request model weights
    HF-->>SNAC: Return weights
    SNAC-->>User: Return initialized model
    
    User->>SNAC: Encode audio (model.encode)
    SNAC-->>User: Return codes (list of variable length tensors)
    
    User->>SNAC: Decode codes (model.decode)
    SNAC-->>User: Return reconstructed audio
```

The typical workflow involves:
1. Loading a pretrained model
2. Encoding audio into discrete codes 
3. Optionally, decoding these codes back to audio

This can be achieved with a simple Python API as shown in the README examples.

Sources: [README.md:33-68]()

## Key Technical Details

- **Model Implementation**: Neural network architecture using PyTorch
- **Encoder-Decoder Architecture**: Convolutional and transformer-based components
- **Quantization**: Residual Vector Quantization (RVQ) technique
- **Attention Mechanism**: Local Multi-Head Attention (LocalMHA)
- **Activation Function**: Snake1d custom activation
- **Distribution**: Available via PyPI (`pip install snac`)
- **Integration**: Pretrained models available through Hugging Face Hub

SNAC was developed by Hubert Siuzdak, Florian Grötschla, and Luca A. Lanzendörfer, and is documented in their paper "SNAC: Multi-Scale Neural Audio Codec" presented at the Audio Imagination: NeurIPS 2024 Workshop on AI-Driven Speech, Music, and Sound Generation.

Sources: [README.md:1-8](), [CITATION.cff:1-23]()

---

