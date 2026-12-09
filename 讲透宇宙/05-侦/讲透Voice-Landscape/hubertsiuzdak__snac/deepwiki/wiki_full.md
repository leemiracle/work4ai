# Page: Overview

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

# Page: Installation & Quick Start

# Installation & Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides instructions for installing the SNAC (Multi-Scale Neural Audio Codec) package and demonstrates its basic usage with code examples. For detailed information about the multi-scale approach that makes SNAC unique, see [Multi-Scale Approach](#1.2). For comprehensive API reference, see [API Reference](#3).

## Installation

SNAC can be easily installed using pip:

```bash
pip install snac
```

This will install SNAC along with its dependencies:
- PyTorch
- NumPy
- einops
- huggingface_hub

Sources: [requirements.txt:1-4](), [README.md:35-39](), [setup.py:34]()

## Quick Start

The following example demonstrates how to encode audio into discrete codes and then decode it back to audio:

```python
import torch
from snac import SNAC

# Load a pretrained model
model = SNAC.from_pretrained("hubertsiuzdak/snac_32khz").eval().cuda()

# Prepare audio input: (batch_size, channels, time_samples)
audio = torch.randn(1, 1, 32000).cuda()  # placeholder for actual audio

# Encode and decode separately
with torch.inference_mode():
    codes = model.encode(audio)
    audio_hat = model.decode(codes)

# Or encode and decode in a single call
with torch.inference_mode():
    audio_hat, codes = model(audio)
```

Sources: [README.md:41-60]()

### Installation and Usage Flow Diagram

```mermaid
flowchart TD
    subgraph "Installation"
        A["pip install snac"] --> B["Install Dependencies"]
        B --> C["Package Ready"]
    end
    
    subgraph "Usage Flow"
        D["Import SNAC"] --> E["Load Pretrained Model"]
        E --> F["Prepare Audio Input"]
        F --> G["Encode Audio"]
        G --> H["Decode Codes"]
        F --> I["Single Call Encode-Decode"]
    end
    
    C --> D
```

Sources: [README.md:35-60]()

## Pretrained Models

SNAC provides several pretrained models optimized for different sample rates and use cases:

| Model | Bitrate | Sample Rate | Parameters | Recommended Use Case |
|-------|---------|-------------|------------|----------------------|
| hubertsiuzdak/snac_24khz | 0.98 kbps | 24 kHz | 19.8M | Speech |
| hubertsiuzdak/snac_32khz | 1.9 kbps | 32 kHz | 54.5M | Music / Sound Effects |
| hubertsiuzdak/snac_44khz | 2.6 kbps | 44 kHz | 54.5M | Music / Sound Effects |

To load a pretrained model, use the `from_pretrained` method with the model identifier:

```python
# For speech processing at 24 kHz
model = SNAC.from_pretrained("hubertsiuzdak/snac_24khz")

# For music processing at 32 kHz
model = SNAC.from_pretrained("hubertsiuzdak/snac_32khz")

# For high-quality music processing at 44 kHz
model = SNAC.from_pretrained("hubertsiuzdak/snac_44khz")
```

Sources: [README.md:23-31](), [README.md:47]()

### SNAC Code Interaction Diagram

```mermaid
graph TD
    subgraph "User Code"
        Import["import torch\nfrom snac import SNAC"]
        LoadModel["SNAC.from_pretrained(model_id)"]
        AudioInput["audio = torch.tensor(...)"]
        CallEncode["model.encode(audio)"]
        CallDecode["model.decode(codes)"]
        CallForward["model(audio)"]
    end
    
    subgraph "SNAC Internal Components"
        SNACClass["SNAC Class"]
        Encoder["Encoder"]
        VQ["ResidualVQ"]
        Decoder["Decoder"]
    end
    
    subgraph "Hugging Face"
        HFHub["huggingface_hub"]
        Models["Pretrained Models"]
    end
    
    Import --> LoadModel
    LoadModel --> SNACClass
    LoadModel --> HFHub
    HFHub --> Models
    Models --> SNACClass
    
    AudioInput --> CallEncode
    CallEncode --> SNACClass
    SNACClass --> Encoder
    Encoder --> VQ
    
    VQ --> CallDecode
    CallDecode --> SNACClass
    SNACClass --> Decoder
    
    AudioInput --> CallForward
    CallForward --> SNACClass
    
    style SNACClass stroke-width:2px
    style Encoder stroke-width:2px
    style VQ stroke-width:2px
    style Decoder stroke-width:2px
```

Sources: [README.md:41-60]()

## Understanding the Output

When encoding audio with SNAC, the `codes` output is a list of token sequences, each corresponding to a different temporal resolution. The key characteristic of SNAC is its multi-scale approach where coarse tokens are sampled less frequently than fine tokens.

For example, when processing a 1-second audio clip at 32 kHz, the output might look like:

```python
>>> [code.shape[1] for code in codes]
[12, 24, 48, 96]
```

This means:
- The first (coarsest) level has 12 tokens (approximately 10 Hz)
- The second level has 24 tokens
- The third level has 48 tokens
- The fourth (finest) level has 96 tokens

This hierarchical representation allows SNAC to efficiently compress audio while maintaining quality.

Sources: [README.md:62-68]()

### SNAC Multi-Scale Token Structure Diagram

```mermaid
graph TD
    subgraph "Audio Input"
        AudioIn["Audio Signal\n(B, 1, T)"]
    end
    
    subgraph "Encoding Process"
        AudioIn --> Encode["model.encode()"]
        Encode --> CodesList["codes (List)"]
    end
    
    subgraph "Multi-Scale Tokens"
        CodesList --> Coarse["Coarse Tokens\n~10 Hz"]
        CodesList --> Medium["Medium Tokens"]
        CodesList --> Fine["Fine Tokens"]
        CodesList --> Finest["Finest Tokens"]
    end
    
    subgraph "Decoding Process"
        Coarse --> Decode["model.decode()"]
        Medium --> Decode
        Fine --> Decode
        Finest --> Decode
        Decode --> AudioOut["Reconstructed Audio\n(B, 1, T)"]
    end
```

Sources: [README.md:12-21](), [README.md:62-68]()

## Audio Input and Output Requirements

When working with SNAC, remember these key points about audio input and output:

1. **Format**: Audio should be provided as a PyTorch tensor with shape `(B, 1, T)`, where:
   - B: Batch size (typically 1 for inference)
   - 1: Number of channels (currently only mono audio is supported)
   - T: Number of time samples (depends on your audio)

2. **Sample Rate**: Ensure your audio has the correct sample rate for the model you're using:
   - 24 kHz for the speech model
   - 32 kHz for the standard music model
   - 44 kHz for the high-quality music model

3. **Output**: The model returns:
   - `audio_hat`: Reconstructed audio with the same shape as the input
   - `codes`: A list of token sequences at different temporal resolutions

Sources: [README.md:25-31](), [README.md:48-49]()

### SNAC API Data Flow Diagram

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant SNAC as "SNAC Class"
    participant HF as "Hugging Face Hub"
    participant Enc as "Encoder"
    participant RVQ as "ResidualVQ"
    participant Dec as "Decoder"
    
    User->>SNAC: SNAC.from_pretrained("hubertsiuzdak/snac_32khz")
    SNAC->>HF: Request model weights
    HF-->>SNAC: Return pretrained weights
    
    User->>SNAC: model.encode(audio)
    SNAC->>Enc: Process audio
    Enc->>RVQ: Generate latents
    RVQ-->>SNAC: Return discrete codes list
    SNAC-->>User: Return codes
    
    User->>SNAC: model.decode(codes)
    SNAC->>RVQ: Process codes
    RVQ->>Dec: Generate audio features
    Dec-->>SNAC: Return reconstructed audio
    SNAC-->>User: Return audio_hat
```

Sources: [README.md:41-60]()

---

# Page: Multi-Scale Approach

# Multi-Scale Approach

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [snac/snac.py](snac/snac.py)

</details>



## Purpose and Scope

This document explains the multi-scale approach that makes SNAC (Multi-Scale Neural Audio Codec) unique. It details how the codec uses hierarchical tokens with variable temporal resolutions to achieve efficient audio compression. For information about the general SNAC architecture, see [Overview](#1), and for details on the implementation of vector quantization, see [Vector Quantization](#2.3).

## Introduction to Multi-Scale Audio Coding

SNAC introduces a novel approach to neural audio compression by varying the temporal resolution of discrete tokens based on their semantic importance. Unlike traditional neural audio codecs that sample tokens uniformly across all hierarchical levels, SNAC implements a multi-scale approach where coarse tokens (representing broader audio structure) are sampled less frequently than fine tokens (representing detailed audio information).

```mermaid
flowchart LR
    subgraph "Traditional Neural Audio Codec"
        A1["Audio Signal"] --> E1["Encoder"]
        E1 --> L1["Latent Space"]
        L1 --> Q1["Vector Quantization"]
        Q1 --> T1["Tokens (Uniform Sampling)"]
        T1 --> D1["Decoder"]
        D1 --> R1["Reconstructed Audio"]
    end

    subgraph "SNAC Multi-Scale Approach"
        A2["Audio Signal"] --> E2["Encoder"]
        E2 --> L2["Latent Space"]
        L2 --> Q2["Multi-Scale Quantization"]
        Q2 --> C2["Coarse Tokens\n(Low Frequency ~10 Hz)"]
        Q2 --> M2["Medium Tokens"]
        Q2 --> F2["Fine Tokens"]
        Q2 --> FF2["Finest Tokens\n(High Frequency)"]
        C2 & M2 & F2 & FF2 --> D2["Decoder"]
        D2 --> R2["Reconstructed Audio"]
    end
```

Sources: [README.md:12-20](), [snac/snac.py:46-56]()

## Technical Implementation

The multi-scale approach in SNAC is implemented through a variable stride mechanism in the vector quantization process. Each level of the hierarchy uses a different temporal stride, allowing for more efficient representation of audio information.

### Variable Stride Mechanism

SNAC uses the `vq_strides` parameter to define the temporal resolution of each token level in the hierarchy. The default configuration uses strides of `[8, 4, 2, 1]`, creating a pyramid of representations where:

- Level 1 (coarse tokens): Sampled at 1/8 the frequency of the finest level
- Level 2 (medium tokens): Sampled at 1/4 the frequency of the finest level
- Level 3 (fine tokens): Sampled at 1/2 the frequency of the finest level
- Level 4 (finest tokens): Sampled at the base resolution

```mermaid
graph TD
    subgraph "Multi-Scale Token Structure"
        Audio["Input Audio Signal"] --> Encoder["SNAC Encoder"]
        Encoder --> Latent["Latent Representation (z)"]
        Latent --> RVQ["ResidualVectorQuantize"]
        
        RVQ --> C1["Coarse Tokens (stride=8)"]
        RVQ --> C2["Medium Tokens (stride=4)"]
        RVQ --> C3["Fine Tokens (stride=2)"]
        RVQ --> C4["Finest Tokens (stride=1)"]
        
        C1 --> CodesList["List of Codes with\nVariable Lengths"]
        C2 --> CodesList
        C3 --> CodesList
        C4 --> CodesList
        
        CodesList --> Decoder["SNAC Decoder"]
        Decoder --> Out["Reconstructed Audio"]
    end
```

Sources: [snac/snac.py:26-56](), [README.md:62-68]()

### Code Structure Example

When audio is encoded, it produces a list of token sequences with variable lengths, directly reflecting the multi-scale approach:

```
>>> [code.shape[1] for code in codes]
[12, 24, 48, 96]
```

In this example, the coarsest tokens have 12 timesteps, while each subsequent level has twice as many tokens, with the finest level having 96 timesteps. This demonstrates how the system uses fewer tokens to represent broader structures and more tokens to capture fine details.

Sources: [README.md:62-68]()

## Technical Process Flow

The multi-scale approach is implemented through several key components in the SNAC architecture:

```mermaid
sequenceDiagram
    participant Audio as "Audio Input"
    participant Encoder as "Encoder"
    participant Quantizer as "ResidualVectorQuantize"
    participant Decoder as "Decoder"
    participant Output as "Reconstructed Audio"
    
    Audio->>Encoder: audio_data (B, 1, T)
    Note over Encoder: Transforms audio to latent representation
    Encoder->>Quantizer: z (latent vector)
    Note over Quantizer: Multi-scale quantization with variable strides
    Quantizer-->>Quantizer: Apply different strides [8,4,2,1]
    Quantizer->>Decoder: z_q (quantized latent)
    Note over Decoder: Reconstructs audio from quantized latent
    Decoder->>Output: audio_hat (B, 1, T)
    
    Note right of Quantizer: Also produces codes<br/>with variable lengths
```

Sources: [snac/snac.py:74-91]()

## Benefits of the Multi-Scale Approach

### Bitrate Efficiency

By sampling coarse tokens less frequently, SNAC achieves lower bitrates while maintaining audio quality. The bitrates for the pretrained models demonstrate this efficiency:

| Model | Bitrate | Sample Rate | Recommended Use Case |
|-------|---------|-------------|----------------------|
| snac_24khz | 0.98 kbps | 24 kHz | Speech |
| snac_32khz | 1.9 kbps | 32 kHz | Music/Sound Effects |
| snac_44khz | 2.6 kbps | 44 kHz | Music/Sound Effects |

Sources: [README.md:25-31]()

### Enhanced Long-Term Modeling

One of the most significant advantages of the multi-scale approach is its ability to model long-term audio structure. With coarse tokens operating at approximately 10 Hz and a context window of 2048 tokens, SNAC can effectively model consistent audio structure for up to 3 minutes. This is particularly valuable for language modeling approaches to audio generation, where maintaining coherence over longer time periods is essential.

Sources: [README.md:17-19]()

## Implementation Details

The multi-scale approach is controlled by several key parameters in the SNAC class:

- `vq_strides`: Controls the temporal resolution of each level (default: `[8, 4, 2, 1]`)
- `codebook_size`: Number of entries in each codebook (default: 4096)
- `codebook_dim`: Dimension of each codebook entry (default: 8)

During initialization, the SNAC class creates a `ResidualVectorQuantize` instance with these parameters, which handles the multi-scale quantization process. The encoder converts audio into a latent representation, which is then quantized at multiple scales by the quantizer.

```mermaid
graph TD
    subgraph "Code Structure Implementation"
        Init["SNAC.__init__"] --> CreateEncoder["Create Encoder"]
        Init --> CreateQuantizer["Create ResidualVectorQuantize\nwith vq_strides=[8,4,2,1]"]
        Init --> CreateDecoder["Create Decoder"]
        
        Encode["SNAC.encode"] --> Run1["Run encoder to get z"]
        Encode --> Run2["Run quantizer to get codes"]
        
        Decode["SNAC.decode"] --> Run3["Convert codes to z_q\nusing quantizer.from_codes"]
        Decode --> Run4["Run decoder to get audio"]
        
        Forward["SNAC.forward"] --> Run5["Combine encode and decode"]
    end
```

Sources: [snac/snac.py:14-91]()

## Comparison with Traditional Approaches

The multi-scale approach differentiates SNAC from other neural audio codecs like SoundStream, EnCodec, and DAC. While these systems also use hierarchical tokens, they typically sample all levels at the same frequency, resulting in a uniform temporal resolution across the hierarchy.

SNAC's innovation of sampling coarse tokens less frequently not only improves bitrate efficiency but also enables better modeling of long-term structure, which is particularly beneficial for applications that require understanding and generating coherent audio over extended durations.

Sources: [README.md:12-20]()

## Summary

The multi-scale approach in SNAC represents a significant advancement in neural audio coding. By varying the temporal resolution across hierarchical levels, SNAC achieves efficient compression while enabling better modeling of long-term audio structure. This approach makes SNAC particularly well-suited for applications that require both low bitrates and the ability to maintain coherence over extended time periods.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [snac/__init__.py](snac/__init__.py)
- [snac/snac.py](snac/snac.py)

</details>



This page provides an overview of the main components that make up the SNAC (Multi-Scale Neural Audio Codec) system and how they interact. SNAC is designed to compress audio into discrete codes at multiple temporal resolutions. For a general introduction to SNAC and installation instructions, see [Overview](#1) and [Installation & Quick Start](#1.1).

The SNAC system consists of four core components that work together to encode and decode audio signals:

1. **SNAC Class**: The main orchestrator class
2. **Encoder**: Transforms audio into latent representations
3. **Residual Vector Quantizer**: Converts continuous latent representations into discrete codes
4. **Decoder**: Reconstructs audio from quantized representations

For detailed information about each individual component, see their dedicated pages: [SNAC Class](#2.1), [Encoder-Decoder Architecture](#2.2), [Vector Quantization](#2.3), and [Attention Mechanism](#2.4).

## High-Level Architecture

SNAC follows a typical neural audio codec design with encoder-quantizer-decoder architecture, but with a unique multi-scale approach to token generation.

```mermaid
flowchart LR
    subgraph "SNAC System"
        direction TB
        audio["Audio Input\n(B, 1, T)"] --> preprocess["Preprocess()"]
        preprocess --> encoder["Encoder"]
        encoder --> z["Latent Space (z)"]
        z --> quantizer["ResidualVectorQuantize"]
        quantizer --> codes["Multi-scale Codes\n(Variable lengths)"]
        codes --> decoder["Decoder"]
        decoder --> audio_hat["Reconstructed Audio\n(B, 1, T)"]
    end

    style audio fill:#f5f5f5,stroke:#333,stroke-width:1px
    style audio_hat fill:#f5f5f5,stroke:#333,stroke-width:1px
    style z fill:#f5f5f5,stroke:#333,stroke-width:1px
    style codes fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [snac/snac.py:14-92](), [README.md:12-20]()

## Component Relationships

The following diagram illustrates how the core components of SNAC are implemented in the codebase and how they relate to each other:

```mermaid
classDiagram
    class SNAC {
        +sampling_rate: int
        +encoder_dim: int
        +decoder_dim: int
        +latent_dim: int
        +n_codebooks: int
        +vq_strides: List[int]
        +preprocess(audio_data)
        +forward(audio_data)
        +encode(audio_data)
        +decode(codes)
        +from_config(config_path)
        +from_pretrained(repo_id)
    }
    
    class Encoder {
        +dimension: int
        +rates: List[int]
        +forward(x)
    }
    
    class ResidualVectorQuantize {
        +input_dim: int
        +codebook_size: int
        +codebook_dim: int
        +vq_strides: List[int]
        +forward(x)
        +from_codes(codes)
    }
    
    class Decoder {
        +dimension: int
        +rates: List[int]
        +forward(x)
    }
    
    SNAC *-- Encoder : contains
    SNAC *-- ResidualVectorQuantize : contains
    SNAC *-- Decoder : contains
    
    SNAC ..> "torch.nn.Module" : inherits
```

Sources: [snac/snac.py:14-92](), [snac/__init__.py:1-4]()

## SNAC Class

The `SNAC` class is the main entry point and orchestrator of the entire audio codec system. It initializes and manages all subcomponents, providing methods for encoding audio to discrete codes and decoding these codes back to audio.

Key responsibilities:
- Initializing encoder, quantizer, and decoder components
- Preprocessing audio input to ensure proper dimensions
- Providing encode/decode interfaces
- Loading pretrained models

The class initialization accepts numerous parameters to configure the codec:

```
SNAC(
    sampling_rate=44100,
    encoder_dim=64,
    encoder_rates=[3, 3, 7, 7],
    latent_dim=None,
    decoder_dim=1536,
    decoder_rates=[7, 7, 3, 3],
    attn_window_size=32,
    codebook_size=4096,
    codebook_dim=8,
    vq_strides=[8, 4, 2, 1],
    noise=True,
    depthwise=True,
)
```

Sources: [snac/snac.py:14-65]()

## Data Flow

The following diagram illustrates the data flow through the SNAC system during encoding and decoding operations:

```mermaid
sequenceDiagram
    participant Audio as "Audio Signal"
    participant SNAC_Class as "SNAC Class"
    participant Encoder as "Encoder"
    participant VQ as "ResidualVectorQuantize"
    participant Decoder as "Decoder"
    
    Audio->>SNAC_Class: audio_data (B, 1, T)
    Note over SNAC_Class: preprocess(audio_data)
    
    SNAC_Class->>Encoder: preprocessed_audio
    Encoder->>VQ: z (latent representation)
    
    Note over VQ: Hierarchical tokens<br>at various temporal<br>resolutions
    VQ->>SNAC_Class: z_q, codes
    
    alt Decode
        SNAC_Class->>Decoder: z_q (quantized latent)
        Decoder->>SNAC_Class: audio_hat
        SNAC_Class->>Audio: Reconstructed audio
    end
```

Sources: [snac/snac.py:74-91]()

## Multi-Scale Token Structure

SNAC's distinguishing feature is its multi-scale approach to token generation. Unlike traditional neural audio codecs that sample tokens at uniform frequency, SNAC samples coarse tokens less frequently to cover broader time spans.

```mermaid
flowchart TD
    subgraph "Hierarchical Token Structure"
        direction LR
        z["Latent Space z"] --> rvq["ResidualVectorQuantize"]
        rvq --> codes["List of Token Sequences"]
        
        subgraph "codes"
            c1["Coarse Tokens\n(stride=8)"]
            c2["Medium Tokens\n(stride=4)"]
            c3["Fine Tokens\n(stride=2)"]
            c4["Finest Tokens\n(stride=1)"]
        end
    end
    
    style z fill:#f5f5f5,stroke:#333,stroke-width:1px
    style codes fill:#f5f5f5,stroke:#333,stroke-width:1px
    style rvq fill:#f5f5f5,stroke:#333,stroke-width:1px
```

The `vq_strides` parameter (default: `[8, 4, 2, 1]`) determines the temporal resolution of each token sequence. With these strides:
- Coarse tokens (stride=8) capture the broadest temporal structures
- Medium tokens (stride=4) provide intermediate resolution
- Fine tokens (stride=2) capture more details
- Finest tokens (stride=1) provide the highest resolution details

This structure enables efficient representation at low bitrates while preserving audio quality. For language modeling approaches to audio generation, the coarse tokens (~10 Hz) can effectively model consistent audio structure over extended durations.

Sources: [snac/snac.py:46-56](), [README.md:12-20]()

## Encoder Component

The Encoder transforms the input audio signal into a latent representation. It's initialized with:
- `encoder_dim`: Base dimension that expands through the network
- `encoder_rates`: Downsampling rates at each layer
- `depthwise`: Whether to use depthwise separable convolutions
- `attn_window_size`: Window size for local attention

The encoder progressively downsamples the audio, increasing the feature dimension at each step, to produce a compact latent representation.

Sources: [snac/snac.py:40-45]()

## Residual Vector Quantizer

The Residual Vector Quantizer (RVQ) discretizes the continuous latent representation into a series of discrete codes. RVQ is configured with:
- `input_dim`: Dimension of the input latent representation
- `codebook_size`: Number of entries in each codebook
- `codebook_dim`: Dimension of each codebook vector
- `vq_strides`: Strides determining temporal resolution of each codebook

The RVQ outputs discrete codes at multiple temporal resolutions, implementing SNAC's multi-scale approach. This is achieved by applying different strides to each codebook layer.

Sources: [snac/snac.py:51-56]()

## Decoder Component

The Decoder reconstructs audio from the quantized latent representation. It's initialized with:
- `latent_dim`: Dimension of the input latent representation
- `decoder_dim`: Base dimension for the decoder
- `decoder_rates`: Upsampling rates at each layer
- `noise`: Whether to add noise during upsampling
- `depthwise`: Whether to use depthwise separable convolutions
- `attn_window_size`: Window size for local attention

The decoder progressively upsamples the latent representation back to the original audio resolution, reversing the encoder's transformation.

Sources: [snac/snac.py:57-64]()

## Usage Example

The following demonstrates how the core components of SNAC interact during a typical encoding and decoding process:

```python
# Load a pretrained SNAC model
model = SNAC.from_pretrained("hubertsiuzdak/snac_32khz").eval()

# Encode audio to discrete codes
audio = torch.randn(1, 1, 32000)  # (batch, channels, samples)
codes = model.encode(audio)

# Examine the multi-scale token structure
for i, code in enumerate(codes):
    print(f"Resolution level {i}: {code.shape}")
    
# Decode tokens back to audio
audio_hat = model.decode(codes)
```

The `codes` variable is a list of token sequences, each at a different temporal resolution, reflecting the multi-scale approach that makes SNAC unique.

Sources: [README.md:33-69](), [snac/snac.py:82-91]()

## Supported Model Configurations

SNAC currently provides three pretrained models with different configurations:

| Model | Bitrate | Sample Rate | Parameters | Recommended Use Case |
|-------|---------|-------------|------------|----------------------|
| snac_24khz | 0.98 kbps | 24 kHz | 19.8 M | Speech |
| snac_32khz | 1.9 kbps | 32 kHz | 54.5 M | Music/Sound Effects |
| snac_44khz | 2.6 kbps | 44 kHz | 54.5 M | Music/Sound Effects |

Sources: [README.md:25-31]()

For detailed information about specific components, refer to [SNAC Class](#2.1), [Encoder-Decoder Architecture](#2.2), [Vector Quantization](#2.3), and [Attention Mechanism](#2.4).

---

# Page: SNAC Class

# SNAC Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [snac/__init__.py](snac/__init__.py)
- [snac/snac.py](snac/snac.py)

</details>



## Purpose and Scope

The `SNAC` class serves as the central orchestrator for the Multi-Scale Neural Audio Codec system. It integrates the encoder, vector quantizer, and decoder components into a cohesive pipeline for neural audio compression and decompression. This document details the implementation, parameters, and usage of the SNAC class.

For information about the encoder and decoder architecture, see [Encoder-Decoder Architecture](#2.2). For details on vector quantization, see [Vector Quantization](#2.3).

## Class Overview

The `SNAC` class is implemented as a PyTorch module that manages the complete audio codec pipeline, from raw audio to compressed tokens and back.

```mermaid
classDiagram
    class SNAC {
        +Encoder encoder
        +ResidualVectorQuantize quantizer
        +Decoder decoder
        +int sampling_rate
        +int hop_length
        +List[int] vq_strides
        +__init__(sampling_rate, encoder_dim, encoder_rates, etc.)
        +forward(audio_data) torch.Tensor, List[torch.Tensor]
        +encode(audio_data) List[torch.Tensor]
        +decode(codes) torch.Tensor
        +preprocess(audio_data) torch.Tensor
        +from_config(config_path) SNAC
        +from_pretrained(repo_id) SNAC
    }
    SNAC "1" --> "1" Encoder: contains
    SNAC "1" --> "1" ResidualVectorQuantize: contains
    SNAC "1" --> "1" Decoder: contains
```

Sources: [snac/snac.py:14-114]()

## Initialization Parameters

The `SNAC` class constructor accepts several parameters that define the architecture and behavior of the audio codec:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sampling_rate` | int | 44100 | Audio sampling rate in Hz |
| `encoder_dim` | int | 64 | Base dimension for encoder |
| `encoder_rates` | List[int] | [3, 3, 7, 7] | Downsampling rates for encoder layers |
| `latent_dim` | int | None | Dimension of latent space (if None, computed from encoder) |
| `decoder_dim` | int | 1536 | Base dimension for decoder |
| `decoder_rates` | List[int] | [7, 7, 3, 3] | Upsampling rates for decoder layers |
| `attn_window_size` | int | 32 | Window size for local attention |
| `codebook_size` | int | 4096 | Size of each codebook (number of codes) |
| `codebook_dim` | int | 8 | Dimension of each codebook vector |
| `vq_strides` | List[int] | [8, 4, 2, 1] | Strides for multi-scale vector quantization |
| `noise` | bool | True | Whether to add noise during decoding |
| `depthwise` | bool | True | Whether to use depthwise convolutions |

The multi-scale approach is primarily configured through the `vq_strides` parameter, which determines how frequently each level of tokens is sampled. For more information about the multi-scale approach, see [Multi-Scale Approach](#1.2).

Sources: [snac/snac.py:15-29](), [snac/snac.py:30-64]()

## Architecture and Component Relationships

The SNAC class combines three main components to create a complete audio codec:

```mermaid
flowchart TB
    subgraph "SNAC Class"
        direction TB
        Init["__init__()"] --> E
        Init --> Q
        Init --> D
        
        E["Encoder
        - encoder_dim
        - encoder_rates
        - attn_window_size"]
        
        Q["ResidualVectorQuantize
        - latent_dim
        - codebook_size
        - codebook_dim
        - vq_strides"]
        
        D["Decoder
        - latent_dim
        - decoder_dim
        - decoder_rates
        - attn_window_size"]
        
        E --> FW
        Q --> FW
        D --> FW
        
        FW["forward()"]
        
        EP["encode()"] --> E --> Q
        DP["decode()"] --> Q --> D
    end
```

The overall downsampling factor (hop_length) is computed as the product of all encoder rates. For example, with default encoder_rates of [3, 3, 7, 7], the hop_length would be 3×3×7×7 = 441, meaning each 441 input samples are represented by one unit in the latent space.

Sources: [snac/snac.py:30-64](), [snac/snac.py:39]()

## Data Flow

The following diagram illustrates the data flow through the SNAC class during encoding and decoding operations:

```mermaid
flowchart LR
    subgraph "Audio Input/Output"
        Audio["Audio Tensor
        (B, 1, T)"]
        AudioOut["Reconstructed Audio
        (B, 1, T)"]
    end
    
    subgraph "Processing Steps"
        direction TB
        Preprocess["preprocess()
        - Padding to ensure divisibility"]
        
        Encode["encoder
        - Downsampling via strided convolutions
        - Local attention processing"]
        
        Quantize["quantizer
        - Multi-scale discretization
        - Residual encoding"]
        
        Decode["decoder
        - Upsampling via transposed convolutions
        - Local attention processing"]
    end
    
    subgraph "Intermediate Representations"
        Z["Latent Representation (z)
        Continuous values"]
        
        ZQ["Quantized Representation (z_q)
        Discretized values"]
        
        Codes["Discrete Codes
        List of token indices at different scales"]
    end
    
    Audio --> Preprocess
    Preprocess --> Encode
    Encode --> Z
    Z --> Quantize
    Quantize --> ZQ
    Quantize --> Codes
    ZQ --> Decode
    Decode --> AudioOut
    
    Codes -.-> |"decode()"| ZQ
```

Sources: [snac/snac.py:66-72](), [snac/snac.py:74-80](), [snac/snac.py:82-86](), [snac/snac.py:88-91]()

## Core Methods

### Forward Method

The `forward` method implements the complete encode-decode pipeline:

```python
def forward(self, audio_data: torch.Tensor) -> Tuple[torch.Tensor, List[torch.Tensor]]:
    length = audio_data.shape[-1]
    audio_data = self.preprocess(audio_data)
    z = self.encoder(audio_data)
    z_q, codes = self.quantizer(z)
    audio_hat = self.decoder(z_q)
    return audio_hat[..., :length], codes
```

This method:
1. Preprocesses the input audio (padding to required length)
2. Encodes the audio into a latent representation
3. Quantizes the latent representation
4. Decodes the quantized representation back to audio
5. Returns both the reconstructed audio and the discrete codes

Sources: [snac/snac.py:74-80]()

### Encode Method

The `encode` method converts audio into discrete codes:

```python
def encode(self, audio_data: torch.Tensor) -> List[torch.Tensor]:
    audio_data = self.preprocess(audio_data)
    z = self.encoder(audio_data)
    _, codes = self.quantizer(z)
    return codes
```

Sources: [snac/snac.py:82-86]()

### Decode Method

The `decode` method converts discrete codes back into audio:

```python
def decode(self, codes: List[torch.Tensor]) -> torch.Tensor:
    z_q = self.quantizer.from_codes(codes)
    audio_hat = self.decoder(z_q)
    return audio_hat
```

Sources: [snac/snac.py:88-91]()

### Preprocessing

The `preprocess` method ensures the input audio has a length compatible with the model's requirements:

```python
def preprocess(self, audio_data):
    length = audio_data.shape[-1]
    lcm = math.lcm(self.vq_strides[0], self.attn_window_size or 1)
    pad_to = self.hop_length * lcm
    right_pad = math.ceil(length / pad_to) * pad_to - length
    audio_data = nn.functional.pad(audio_data, (0, right_pad))
    return audio_data
```

This method calculates the appropriate padding to ensure the audio length is divisible by both the hop length and the attention window size.

Sources: [snac/snac.py:66-72]()

## Loading Pretrained Models

SNAC provides two class methods for loading models:

### From Configuration File

```python
@classmethod
def from_config(cls, config_path):
    with open(config_path, "r") as f:
        config = json.load(f)
    model = cls(**config)
    return model
```

This method loads a model configuration from a JSON file and initializes the SNAC class with those parameters.

Sources: [snac/snac.py:93-98]()

### From Pretrained Model

```python
@classmethod
def from_pretrained(cls, repo_id, **kwargs):
    # Download model from Hugging Face Hub or load from local directory
    # Initialize model from config
    # Load weights
    # Set model to evaluation mode
    # Return model
```

This method loads a pretrained model either from the Hugging Face Hub or a local directory. It first loads the configuration, then initializes the model, and finally loads the weights.

Sources: [snac/snac.py:100-114]()

## Multi-Scale Representation

The multi-scale approach used by SNAC is implemented through the `vq_strides` parameter, which defines the sampling frequency for each level of tokens:

```mermaid
flowchart LR
    subgraph "Input Audio"
        Audio["Audio Signal"]
    end
    
    subgraph "Latent Representation"
        Latent["z: Continuous Representation"]
    end
    
    subgraph "Multi-Scale Quantized Representation"
        Coarse["Level 0
        Stride = 8
        Coarse Tokens
        (Low Frequency)"]
        
        Medium["Level 1
        Stride = 4
        Medium Tokens"]
        
        Fine["Level 2
        Stride = 2
        Fine Tokens"]
        
        Finest["Level 3
        Stride = 1
        Finest Tokens
        (High Frequency)"]
    end
    
    Audio --> |"Encoder"| Latent
    Latent --> |"RVQ Level 0"| Coarse
    Latent --> |"RVQ Level 1"| Medium
    Latent --> |"RVQ Level 2"| Fine
    Latent --> |"RVQ Level 3"| Finest
    
    Coarse --> |"Decoder"| Output
    Medium --> |"Decoder"| Output
    Fine --> |"Decoder"| Output
    Finest --> |"Decoder"| Output
    
    Output["Reconstructed Audio"]
```

With the default `vq_strides=[8, 4, 2, 1]`, each level captures different time scales:
- Level 0 (stride=8): Each token covers 8 times more audio than the finest level
- Level 1 (stride=4): Each token covers 4 times more audio than the finest level
- Level 2 (stride=2): Each token covers 2 times more audio than the finest level
- Level 3 (stride=1): Each token covers the smallest unit of audio

This multi-scale approach allows the model to efficiently capture both long-term structure and fine details in the audio signal.

Sources: [snac/snac.py:26](), [snac/snac.py:49](), [snac/snac.py:50-56]()

## Usage Examples

Basic usage of the SNAC class involves initializing a model and then using it to encode or decode audio:

```python
# Load a pretrained model
model = SNAC.from_pretrained("hubertsiuzdak/snac_32khz")

# Prepare audio tensor (B, 1, T) format
audio = torch.randn(1, 1, 32000)  # 1 second of random audio at 32kHz

# Full encode-decode pipeline
audio_reconstructed, codes = model(audio)

# Encoding only
codes = model.encode(audio)

# Decoding only
audio_reconstructed = model.decode(codes)
```

For more information about the API, see [Encoding and Decoding Methods](#3.1) and [Pretrained Models](#3.3).

Sources: [snac/snac.py:74-91](), [snac/snac.py:100-114]()

---

# Page: Encoder-Decoder Architecture

# Encoder-Decoder Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [snac/layers.py](snac/layers.py)
- [snac/snac.py](snac/snac.py)

</details>



## Purpose and Scope

This document describes the encoder-decoder architecture at the heart of the SNAC (Multi-Scale Neural Audio Codec) system. The encoder transforms raw audio signals into a latent space representation, while the decoder reconstructs audio from this latent representation. This page focuses on the neural network architecture of both components and how they process audio data. For information about the vector quantization process that occurs between encoding and decoding, see [Vector Quantization](#2.3). For details on the attention mechanism used in both the encoder and decoder, see [Attention Mechanism](#2.4).

Sources: [snac/snac.py:39-64](). [snac/layers.py:10-74]()

## Overview

The SNAC encoder-decoder architecture implements a hierarchical audio compression system through a series of downsampling and upsampling operations. The architecture uses:

- Convolutional layers with residual connections
- Dilated convolutions for increased receptive field
- Custom Snake activation functions
- Local multi-head attention for capturing temporal relationships
- Optional depthwise convolutions for efficiency

```mermaid
flowchart TD
    subgraph "Encoder-Decoder Data Flow"
        AudioInput["Audio Input\n(B, 1, T)"] --> Encoder
        Encoder --> LatentZ["Latent Representation\n(B, latent_dim, T/hop_length)"]
        LatentZ --> Quantizer["Vector Quantizer"]
        Quantizer --> QuantizedZ["Quantized Latent\n(B, latent_dim, T/hop_length)"]
        QuantizedZ --> Decoder
        Decoder --> AudioOutput["Audio Output\n(B, 1, T)"]
    end
    
    style Encoder fill:#f9f,stroke:#333,stroke-width:2px
    style Decoder fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [snac/snac.py:74-91]()

## Encoder Architecture

The encoder progressively downsamples the audio signal while increasing the feature dimension, transforming raw audio into a high-dimensional latent representation.

### Encoder Structure

```mermaid
flowchart TD
    subgraph "SNAC.encoder"
        Input["Input Audio\n(B, 1, T)"] --> InitConv["Initial Conv1d\n(B, d_model, T)"]
        InitConv --> EB1["EncoderBlock 1\nd_model → 2*d_model\nStride = encoder_rates[0]"]
        EB1 --> EB2["EncoderBlock 2\n2*d_model → 4*d_model\nStride = encoder_rates[1]"]
        EB2 --> EB3["EncoderBlock 3\n4*d_model → 8*d_model\nStride = encoder_rates[2]"]
        EB3 --> EB4["EncoderBlock 4\n8*d_model → 16*d_model\nStride = encoder_rates[3]"]
        EB4 --> LMHA["LocalMHA\n(if attn_window_size is not None)"]
        LMHA --> FinalConv["Final Conv1d\n(B, latent_dim, T/hop_length)"]
        FinalConv --> Output["Latent Representation\n(B, latent_dim, T/hop_length)"]
    end
```

Sources: [snac/layers.py:10-33]()

### EncoderBlock Details

Each EncoderBlock consists of a series of residual units with increasing dilation rates, followed by a downsampling convolution:

```mermaid
flowchart LR
    subgraph "EncoderBlock Structure"
        Input["Input\n(B, C, T)"] --> RU1["ResidualUnit\nDilation=1"]
        RU1 --> RU2["ResidualUnit\nDilation=3"]
        RU2 --> RU3["ResidualUnit\nDilation=9"]
        RU3 --> Snake["Snake1d Activation"]
        Snake --> StrideConv["Strided Conv1d\ndownsampling by stride"]
        StrideConv --> Output["Output\n(B, 2*C, T/stride)"]
    end
```

Sources: [snac/layers.py:96-115]()

## Decoder Architecture

The decoder reconstructs audio by progressively upsampling the quantized latent representation while reducing the feature dimension.

### Decoder Structure

```mermaid
flowchart TD
    subgraph "SNAC.decoder"
        Input["Quantized Latent\n(B, latent_dim, T/hop_length)"] --> InitConvs["Initial Conv1d Layer(s)"]
        InitConvs --> LMHA["LocalMHA\n(if attn_window_size is not None)"]
        LMHA --> DB1["DecoderBlock 1\nchannels → channels/2\nStride = rates[0]"]
        DB1 --> DB2["DecoderBlock 2\nchannels/2 → channels/4\nStride = rates[1]"]
        DB2 --> DB3["DecoderBlock 3\nchannels/4 → channels/8\nStride = rates[2]"]
        DB3 --> DB4["DecoderBlock 4\nchannels/8 → channels/16\nStride = rates[3]"]
        DB4 --> FinalActivation["Snake1d + Conv1d + Tanh"]
        FinalActivation --> Output["Output Audio\n(B, 1, T)"]
    end
```

Sources: [snac/layers.py:36-74]()

### DecoderBlock Details

Each DecoderBlock upsamples the signal and processes it through residual units:

```mermaid
flowchart LR
    subgraph "DecoderBlock Structure"
        Input["Input\n(B, C, T)"] --> Snake["Snake1d Activation"]
        Snake --> TransConv["Transposed Conv1d\nupsampling by stride"]
        TransConv --> NoiseOpt["Optional NoiseBlock"]
        NoiseOpt --> RU1["ResidualUnit\nDilation=1"]
        RU1 --> RU2["ResidualUnit\nDilation=3"]
        RU2 --> RU3["ResidualUnit\nDilation=9"]
        RU3 --> Output["Output\n(B, C/2, T*stride)"]
    end
```

Sources: [snac/layers.py:132-158]()

## Core Building Blocks

### ResidualUnit

The ResidualUnit is a fundamental building block used in both encoder and decoder:

```mermaid
flowchart LR
    subgraph "ResidualUnit"
        Input["Input\n(B, dim, T)"] --> Snake1["Snake1d"]
        Snake1 --> DilatedConv["Dilated Conv1d\nkernel_size=7"]
        DilatedConv --> Snake2["Snake1d"]
        Snake2 --> PointwiseConv["1x1 Conv1d"]
        Input --> AddNode("+")
        PointwiseConv --> AddNode
        AddNode --> Output["Output\n(B, dim, T)"]
    end
```

The ResidualUnit increases the receptive field through dilated convolutions (with dilation rates of 1, 3, and 9 in sequence) while maintaining the temporal resolution.

Sources: [snac/layers.py:77-93]()

### Snake1d Activation

The Snake activation function is a custom non-linear activation defined as:

```
f(x) = x + (1/alpha) * sin(alpha * x)^2
```

where `alpha` is a learnable parameter. This activation provides non-linearity while maintaining smoother gradients compared to ReLU-based activations, which is beneficial for audio processing.

Sources: [snac/layers.py:169-184]()

### Depthwise Convolutions

When `depthwise=True`, the encoder and decoder use depthwise separable convolutions, which reduce the number of parameters and computational cost by applying convolutions separately for each channel and then combining them with pointwise (1x1) convolutions.

Sources: [snac/layers.py:22-23](), [snac/layers.py:49-54]()

## Configuration Parameters

The encoder-decoder architecture can be configured with several parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `encoder_dim` | Initial number of channels in encoder | 64 |
| `encoder_rates` | Downsampling rates for each encoder block | [3, 3, 7, 7] |
| `latent_dim` | Dimension of the latent space | encoder_dim * 2^(num_blocks) |
| `decoder_dim` | Initial number of channels in decoder | 1536 |
| `decoder_rates` | Upsampling rates for each decoder block | [7, 7, 3, 3] |
| `attn_window_size` | Window size for local multi-head attention | 32 |
| `depthwise` | Whether to use depthwise convolutions | True |
| `noise` | Whether to add noise in the decoder | True |

Sources: [snac/snac.py:15-29]()

## Data Flow Through the Encoder-Decoder Architecture

```mermaid
sequenceDiagram
    participant Audio as "Audio Input (B, 1, T)"
    participant Preprocess as "Preprocessing"
    participant Encoder
    participant VQ as "Vector Quantizer"
    participant Decoder
    participant Output as "Audio Output (B, 1, T)"
    
    Audio->>Preprocess: Raw audio
    Note over Preprocess: Pad to match hop_length and attention window
    Preprocess->>Encoder: Padded audio
    Note over Encoder: Multiple EncoderBlocks with downsampling
    Encoder->>VQ: Latent representation z
    Note over VQ: Quantize to discrete codes
    VQ->>Decoder: Quantized latent representation z_q
    Note over Decoder: Multiple DecoderBlocks with upsampling
    Decoder->>Output: Reconstructed audio
```

The complete encoding-decoding pipeline in SNAC:

1. The input audio is preprocessed by padding to ensure compatibility with the encoder's downsampling factors and attention window size.
2. The encoder transforms the audio into a high-dimensional latent representation through multiple downsampling stages.
3. The latent representation is quantized into discrete codes (see [Vector Quantization](#2.3)).
4. The decoder reconstructs the audio from the quantized latent representation through multiple upsampling stages.
5. The reconstructed audio is trimmed to match the original input length.

Sources: [snac/snac.py:66-91]()

## Key Design Insights

1. **Hierarchical Structure**: The downsampling and upsampling operations create a multi-resolution representation of the audio signal, enabling the model to capture both fine-grained details and broader temporal structures.

2. **Receptive Field**: The combination of strided convolutions, dilated convolutions, and attention mechanisms provides a large receptive field, allowing the model to capture long-range dependencies in the audio signal.

3. **Snake Activation**: The custom Snake activation function allows for smoother gradient flow and better preservation of audio quality compared to traditional activation functions.

4. **Residual Connections**: Residual connections throughout the architecture help maintain information flow and facilitate training of the deep network.

5. **Efficiency Options**: The architecture supports depthwise convolutions for reduced parameter count and computational efficiency.

Sources: [snac/layers.py:10-184]()

---

# Page: Vector Quantization

# Vector Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [snac/snac.py](snac/snac.py)
- [snac/vq.py](snac/vq.py)

</details>



## Purpose and Scope

This page details the Vector Quantization (VQ) techniques implemented in the SNAC (Multi-Scale Neural Audio Codec) system. Specifically, it covers the basic Vector Quantization mechanism, the Residual Vector Quantization (RVQ) approach, and how the multi-scale quantization strategy is implemented to efficiently compress audio data. This component is responsible for transforming continuous latent representations into discrete codes that can be efficiently stored or transmitted.

For information about how the latent representations are generated, see [Encoder-Decoder Architecture](#2.2).

## Vector Quantization Overview

Vector Quantization is a technique for mapping continuous vector spaces to a discrete set of representative vectors (a codebook). In SNAC, VQ serves as the bridge between the continuous latent space produced by the encoder and the discrete tokens needed for compression.

```mermaid
flowchart LR
    subgraph "Vector Quantization Process"
        direction LR
        Z["Continuous Latent\nVector (z)"] --> VQ["VectorQuantize"]
        VQ --> Indices["Discrete Indices"]
        VQ --> ZQ["Quantized Vector (z_q)"]
        
        subgraph "Codebook"
            C1["Entry 1"]
            C2["Entry 2"]
            CN["Entry N"]
        end
        
        VQ <--> Codebook
    end
```

Sources: [snac/vq.py:11-61]()

### Basic Vector Quantization Implementation

SNAC implements Vector Quantization in the `VectorQuantize` class with several key components:

1. **Input and Output Projections**: The latent vectors are first projected to a lower-dimensional space before quantization and then back to the original space after quantization.
2. **Codebook**: A learnable embedding table that stores the representative vectors.
3. **Nearest Neighbor Search**: Each input vector is matched to its closest counterpart in the codebook.
4. **Straight-Through Gradient Estimator**: Allows gradients to flow through the discrete bottleneck during training.

```mermaid
flowchart TB
    Z["Input Latent (B×D×T)"] --> Stride{"Stride > 1?"}
    Stride -->|"Yes"| AvgPool["Average Pooling\n(Temporal Downsampling)"]
    Stride -->|"No"| InProj
    AvgPool --> InProj["in_proj\n(Dim Reduction)"]
    InProj --> ZE["Low-Dim Latent (z_e)"]
    ZE --> NNSearch["Nearest Neighbor Search"]
    Codebook["codebook\nEmbedding Table"] --> NNSearch
    NNSearch --> ZQ["Quantized Vector (z_q)"]
    NNSearch --> Indices["Discrete Indices"]
    ZE --> STE["Straight-Through\nEstimator"]
    ZQ --> STE
    STE --> OutProj["out_proj\n(Dim Expansion)"]
    OutProj --> Upsample{"Stride > 1?"}
    Upsample -->|"Yes"| Repeat["Repeat Interleave\n(Temporal Upsampling)"]
    Upsample -->|"No"| Output
    Repeat --> Output["Output (B×D×T)"]
```

Sources: [snac/vq.py:11-61](), [snac/vq.py:22-36]()

## Residual Vector Quantization

SNAC employs Residual Vector Quantization (RVQ), which extends basic VQ by using multiple quantization stages in sequence. Each stage quantizes the residual error from the previous stage, allowing for more efficient use of the codebook capacity.

### RVQ Architecture

```mermaid
flowchart LR
    Z["Input Latent (z)"] --> VQ1["VQ Stage 1"]
    VQ1 --> ZQ1["Quantized Output 1"]
    ZQ1 --> Sum1["+"]
    
    Z --> Sub1["-"]
    ZQ1 --> Sub1
    Sub1 --> Residual1["Residual 1"]
    Residual1 --> VQ2["VQ Stage 2"]
    VQ2 --> ZQ2["Quantized Output 2"]
    ZQ2 --> Sum1
    
    Residual1 --> Sub2["-"]
    ZQ2 --> Sub2
    Sub2 --> Residual2["Residual 2"]
    Residual2 --> VQ3["..."]
    VQ3 --> ZQ3["..."]
    ZQ3 --> Sum1
    
    Sum1 --> ZQ["Final Quantized\nOutput (z_q)"]
    
    VQ1 --> Code1["Code 1"]
    VQ2 --> Code2["Code 2"]
    VQ3 --> Code3["Code 3"]
    
    Code1 --> Codes["Discrete Codes List"]
    Code2 --> Codes
    Code3 --> Codes
```

Sources: [snac/vq.py:63-99](), [snac/vq.py:79-89]()

The `ResidualVectorQuantize` class implements this approach, with the following key components:

1. **Multiple VQ Stages**: A list of `VectorQuantize` instances, each operating on the residual error from the previous stage.
2. **Cumulative Output**: The final output is the sum of all quantized outputs from each stage.
3. **Code Collection**: Indices from each stage are collected into a list of codes.

## Multi-Scale Approach with Variable Strides

A key innovation in SNAC is the use of different strides for different levels of quantization, creating a multi-scale representation:

```mermaid
flowchart TB
    subgraph "RVQ with Multi-Scale Strides"
        Z["Latent (z)"] --> Q1["VQ (stride=8)"]
        Q1 --> C1["Coarse Tokens\n~10 Hz"]
        Z --> R1["-"]
        Q1 --> R1
        R1 --> Z1["Residual 1"]
        
        Z1 --> Q2["VQ (stride=4)"]
        Q2 --> C2["Medium Tokens"]
        Z1 --> R2["-"]
        Q2 --> R2
        R2 --> Z2["Residual 2"]
        
        Z2 --> Q3["VQ (stride=2)"]
        Q3 --> C3["Fine Tokens"]
        Z2 --> R3["-"]
        Q3 --> R3
        R3 --> Z3["Residual 3"]
        
        Z3 --> Q4["VQ (stride=1)"]
        Q4 --> C4["Finest Tokens"]
    end
```

Sources: [snac/vq.py:63-76](), [snac/snac.py:50-56]()

The stride parameters are configured in the `SNAC` class initialization:

```python
self.quantizer = ResidualVectorQuantize(
    input_dim=latent_dim,
    codebook_size=codebook_size,
    codebook_dim=codebook_dim,
    vq_strides=vq_strides,  # Default: [8, 4, 2, 1]
)
```

Sources: [snac/snac.py:50-56]()

### Benefits of the Multi-Scale Approach

1. **Efficient Representation**: Coarse tokens (with larger strides) capture broad temporal structure while using fewer tokens
2. **Hierarchical Information**: Different levels of detail are captured at different temporal resolutions
3. **Bandwidth Optimization**: Fewer tokens are needed to represent longer audio segments

## Code Examples and Usage

The following diagram illustrates how the Vector Quantization components integrate with the rest of the SNAC system:

```mermaid
flowchart LR
    subgraph "SNAC Class"
        direction TB
        A["Audio Input"] --> E["encoder"]
        E --> Z["Latent (z)"]
        Z --> RVQ["quantizer\n(ResidualVectorQuantize)"]
        RVQ --> ZQ["Quantized Latent (z_q)"]
        RVQ --> C["Codes List"]
        ZQ --> D["decoder"]
        D --> AO["Audio Output"]
    end
    
    subgraph "Methods"
        F["forward()"] -.-> E
        F -.-> RVQ
        F -.-> D
        
        EC["encode()"] -.-> E
        EC -.-> RVQ
        
        DC["decode()"] -.-> RVQ
        DC -.-> D
    end
```

Sources: [snac/snac.py:74-91]()

### The Quantization Process

1. **Encoding**: The input audio is encoded to a latent representation `z`
2. **Quantization**: The `ResidualVectorQuantize` converts `z` to discrete codes
3. **Decoding**: The discrete codes can be converted back to a quantized latent representation `z_q`

```
audio_data → encoder → z → quantizer → (z_q, codes) → decoder → audio_hat
```

Sources: [snac/snac.py:74-80]()

### Reconstruction from Codes

The `from_codes` method in `ResidualVectorQuantize` reconstructs the quantized latent representation from discrete codes:

```mermaid
flowchart LR
    C["Code List\n[code1, code2, ...]"] --> FC["from_codes()"]
    FC --> ZQ["Quantized Latent (z_q)"]
    
    subgraph "from_codes Implementation"
        direction TB
        CL["Code List"] --> VQ1["quantizers[0]\ndecode_code"]
        VQ1 --> ZP1["Projected Vector 1"]
        ZP1 --> OP1["out_proj"]
        OP1 --> RI1["repeat_interleave\n(stride)"]
        RI1 --> S1["+"]

        CL --> VQ2["quantizers[1]\ndecode_code"]
        VQ2 --> ZP2["Projected Vector 2"]
        ZP2 --> OP2["out_proj"]
        OP2 --> RI2["repeat_interleave\n(stride)"]
        RI2 --> S1

        S1 --> ZQ1["Final z_q"]
    end
```

Sources: [snac/vq.py:91-98]()

## Integration with SNAC

The Vector Quantization system is integrated into the SNAC class with the following key interactions:

| Operation | Method | Description |
|-----------|--------|-------------|
| Encode & Quantize | `encode()` | Converts audio to discrete codes |
| Reconstruct | `decode()` | Converts codes back to audio |
| Full Pipeline | `forward()` | Performs both encoding and decoding |

The quantizer is initialized with parameters that define:
- The size of each codebook (`codebook_size`)
- The dimensionality of codebook entries (`codebook_dim`)
- The temporal downsampling rates (`vq_strides`)

Sources: [snac/snac.py:50-56](), [snac/snac.py:74-91]()

## Technical Implementation Details

### Distance Calculation and Codebook Lookup

The `decode_latents` method in `VectorQuantize` finds the nearest codebook entry using L2 normalized distance calculation:

1. **Normalization**: Both input vectors and codebook entries are L2-normalized
2. **Distance Computation**: Euclidean distance is computed between normalized vectors
3. **Index Selection**: The index with the minimum distance is selected

Sources: [snac/vq.py:44-60]()

### Straight-Through Gradient Estimator

To allow gradients to flow through the discrete bottleneck during training, a straight-through estimator is used:

```python
z_q = z_e + (z_q - z_e).detach()
```

This operation is a no-op in the forward pass but allows gradients to flow through to `z_e` in the backward pass.

Sources: [snac/vq.py:29]()

### Temporal Resolution Adjustment

The `VectorQuantize` class handles temporal resolution changes:
- **Downsampling**: Average pooling with the specified stride
- **Upsampling**: Repeat interleave along the temporal dimension

This allows different quantization levels to operate at different temporal resolutions, supporting the multi-scale approach.

Sources: [snac/vq.py:22-36]()

---

# Page: Attention Mechanism

# Attention Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [snac/attention.py](snac/attention.py)
- [snac/layers.py](snac/layers.py)

</details>



## Purpose and Scope

This page documents the attention mechanism used in the SNAC (Multi-Scale Neural Audio Codec) system. Specifically, it covers the implementation of the `LocalMHA` (Local Multi-Head Attention) class, its integration with positional embeddings, and how it's incorporated into the encoder and decoder architectures. For information about the overall encoder-decoder architecture, see [Encoder-Decoder Architecture](#2.2), and for the full SNAC pipeline, see [SNAC Class](#2.1).

## Local Multi-Head Attention Overview

The SNAC system implements a windowed attention mechanism that processes audio in fixed-size chunks. This approach reduces computational complexity for long audio sequences while still capturing important local dependencies.

```mermaid
flowchart LR
    subgraph "LocalMHA Workflow"
        Input["Input Tensor\n(B, C, T)"] --> Norm["LayerNorm"]
        Norm --> Split["Split to Windows"]
        Split --> QKV["QKV Projection"]
        QKV --> PosEmb["Apply Positional\nEmbeddings"]
        PosEmb --> Attn["Scaled Dot-Product\nAttention"]
        Attn --> Merge["Merge Windows"]
        Merge --> OutProj["Output Projection"]
        OutProj --> Add["Add Residual"]
        Add --> Output["Output Tensor\n(B, C, T)"]
    end
```

Sources: [snac/attention.py:6-32]()

Key features of the `LocalMHA` implementation:

- **Windowed Approach**: Divides input sequence into fixed-size windows, limiting the attention context
- **Residual Connection**: Preserves information through a skip connection
- **Positional Embeddings**: Incorporates position information using rotary embeddings by default
- **Multi-Head Splitting**: Divides the embedding dimension across multiple attention heads

## Implementation Details

The `LocalMHA` class is defined in `attention.py` and works as follows:

```mermaid
classDiagram
    class LocalMHA {
        +dim: int
        +window_size: int
        +heads: int
        +dim_head: int
        +norm: LayerNorm
        +to_qkv: Linear
        +rel_pos: SinusoidalEmbeddings
        +to_out: Linear
        +forward(x): Tensor
    }
    
    class SinusoidalEmbeddings {
        +inv_freq: Buffer
        +scale: Buffer
        +use_xpos: bool
        +scale_base: int
        +forward(x): Tuple[Tensor, Tensor]
    }
    
    LocalMHA --> SinusoidalEmbeddings: uses for positional encoding
```

Sources: [snac/attention.py:6-32](), [snac/attention.py:35-58]()

### Initialization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dim` | int | 1024 | Input embedding dimension |
| `window_size` | int | 32 | Size of each attention window |
| `dim_head` | int | 64 | Dimension of each attention head |
| `use_rotary_pos_emb` | bool | True | Whether to use rotary positional embeddings |

Sources: [snac/attention.py:7-8]()

## Positional Embeddings

SNAC implements rotary positional embeddings (RoPE) to incorporate positional information into the attention mechanism. This technique directly encodes relative position into the attention computation, rather than adding separate positional encodings.

### Sinusoidal Embeddings

The `SinusoidalEmbeddings` class generates frequency-based positional encodings that are used by the rotary embedding system:

```mermaid
flowchart TD
    subgraph "Rotary Position Embedding Process"
        Seq["Sequence\nPosition"] --> Freqs["Generate\nFrequencies"]
        Freqs --> Scale["XPos\nScaling (optional)"]
        Scale --> Apply["Apply to Q, K\nvia Rotation"]
    end
```

Sources: [snac/attention.py:35-58](), [snac/attention.py:61-75]()

The rotary embeddings are applied through the `apply_rotary_pos_emb` function, which rotates query and key vectors using trigonometric functions based on position. This encodes relative position directly into the vectors used for attention computation.

## Integration with Encoder and Decoder

The `LocalMHA` module is conditionally integrated into both the encoder and decoder architectures:

```mermaid
flowchart TD
    subgraph "Encoder with Attention"
        Input["Audio Input"] --> ConvLayers["Convolutional\nLayers"]
        ConvLayers --> EncBlocks["Encoder Blocks\nwith Residual Units"]
        EncBlocks --> Attn["LocalMHA\n(if window_size != None)"]
        Attn --> FinalConv["Final Conv Layer"]
        FinalConv --> Output["Latent\nRepresentation"]
    end
    
    subgraph "Decoder with Attention"
        CodeInput["Quantized Codes"] --> InitConv["Initial Conv\nLayers"]
        InitConv --> Attn2["LocalMHA\n(if window_size != None)"]
        Attn2 --> DecBlocks["Decoder Blocks\nwith Residual Units"]
        DecBlocks --> FinalLayers["Final Layers"]
        FinalLayers --> AudioOut["Reconstructed\nAudio"]
    end
```

Sources: [snac/layers.py:10-33](), [snac/layers.py:36-74]()

Key points about integration:

1. **Optional Integration**: The attention layer is only included if `attn_window_size` is not None
2. **Positioning**: 
   - In the encoder, attention is applied after all encoder blocks but before the final convolutional layer
   - In the decoder, attention is applied immediately after the initial convolutional layer

3. **Configuration**: Both encoder and decoder use the same window size parameter to configure the attention span

## Forward Pass Through LocalMHA

The forward pass in `LocalMHA` processes the input tensor as follows:

1. **Normalization and Reshaping**: The input tensor of shape (B, C, T) is transposed and normalized
2. **Window Division**: The sequence is divided into fixed-size windows based on `window_size`
3. **QKV Projection**: Linear projection to obtain query, key, and value matrices
4. **Multi-head Reshaping**: The projections are reshaped to separate the heads
5. **Positional Encoding**: If enabled, rotary positional embeddings are applied
6. **Attention Computation**: Scaled dot-product attention is applied within each window
7. **Output Projection**: The attention output is projected back to the original dimension
8. **Residual Connection**: The output is added to the input to form a residual connection

```mermaid
sequenceDiagram
    participant Input as Input Tensor (B, C, T)
    participant Norm as Layer Normalization
    participant QKV as QKV Projection
    participant Window as Window Division
    participant Heads as Multi-Head Split
    participant PosEmb as Positional Embeddings
    participant Attn as Attention Calculation
    participant Out as Output Projection
    participant Res as Residual Addition
    
    Input->>Norm: Transpose and normalize
    Norm->>QKV: Linear projection
    QKV->>Window: Divide into windows
    Window->>Heads: Split into heads
    Heads->>PosEmb: Apply rotary embeddings (if enabled)
    PosEmb->>Attn: Compute scaled dot-product attention
    Attn->>Out: Merge and project
    Out->>Res: Add to original input
    Res->>Input: Return enhanced representation
```

Sources: [snac/attention.py:19-32]()

## Technical Implementation Details

### Window-Based Processing

The window-based approach is implemented through tensor reshaping operations, using the `rearrange` function from the `einops` library. This creates fixed-size chunks that are processed independently:

```
q, k, v = map(lambda t: rearrange(t, "b (w n) (h d) -> b h w n d", w=windows, h=self.heads), (q, k, v))
```

Sources: [snac/attention.py:25]()

### Attention Computation

SNAC uses PyTorch's built-in `scaled_dot_product_attention` function for efficient attention computation:

```
out = torch.nn.functional.scaled_dot_product_attention(q, k, v)
```

This function handles the scaling, softmax, and matrix multiplication operations of the attention mechanism.

Sources: [snac/attention.py:29]()

## Conclusion

The attention mechanism in SNAC provides a way to capture local dependencies in audio data while maintaining computational efficiency. By using a windowed approach and rotary positional embeddings, it can effectively model patterns within audio sequences without requiring attention across the entire sequence. The optional integration into both encoder and decoder allows flexibility in model configuration based on specific audio processing requirements.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [snac/__init__.py](snac/__init__.py)
- [snac/snac.py](snac/snac.py)

</details>



This page provides a comprehensive reference for the SNAC (Multi-Scale Neural Audio Codec) API. It documents all public classes, methods, and parameters available to users of the library. For a general overview of SNAC, see [Overview](#1). For details on the internal components, see [Core Components](#2).

## SNAC Class

The `SNAC` class is the primary interface for encoding and decoding audio using the Multi-Scale Neural Audio Codec. It encapsulates the encoder, vector quantizer, and decoder components.

```mermaid
classDiagram
    class SNAC {
        +int sampling_rate
        +int encoder_dim
        +list encoder_rates
        +int decoder_dim
        +list decoder_rates
        +int latent_dim
        +int hop_length
        +int n_codebooks
        +int codebook_size
        +int codebook_dim
        +list vq_strides
        +int attn_window_size
        +Encoder encoder
        +ResidualVectorQuantize quantizer
        +Decoder decoder
        +forward(audio_data) Tensor, List[Tensor]
        +encode(audio_data) List[Tensor]
        +decode(codes) Tensor
        +preprocess(audio_data) Tensor
        +from_config(config_path)$ SNAC
        +from_pretrained(repo_id)$ SNAC
    }
```

Sources: [snac/snac.py:14-114]()

### Initialization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sampling_rate` | int | 44100 | Audio sampling rate in Hz |
| `encoder_dim` | int | 64 | Base dimension for encoder |
| `encoder_rates` | List[int] | [3, 3, 7, 7] | Downsampling rates for each encoder layer |
| `latent_dim` | int | None | Dimension of latent representation (defaults to `encoder_dim * (2 ** len(encoder_rates))`) |
| `decoder_dim` | int | 1536 | Base dimension for decoder |
| `decoder_rates` | List[int] | [7, 7, 3, 3] | Upsampling rates for each decoder layer |
| `attn_window_size` | int | 32 | Window size for local attention |
| `codebook_size` | int | 4096 | Number of vectors in each codebook |
| `codebook_dim` | int | 8 | Dimension of each codebook vector |
| `vq_strides` | List[int] | [8, 4, 2, 1] | Strides defining the temporal resolution of each residual codebook |
| `noise` | bool | True | Whether to add noise during decoding |
| `depthwise` | bool | True | Whether to use depthwise separable convolutions |

Sources: [snac/snac.py:15-29]()

### Methods

#### encode

```python
def encode(self, audio_data: torch.Tensor) -> List[torch.Tensor]:
```

Encodes audio data into discrete codes.

**Parameters:**
- `audio_data` (torch.Tensor): Audio tensor with shape `(batch_size, 1, time)`

**Returns:**
- List[torch.Tensor]: A list of token sequences, each with different temporal resolution

Sources: [snac/snac.py:82-86]()

#### decode

```python
def decode(self, codes: List[torch.Tensor]) -> torch.Tensor:
```

Decodes discrete codes back into audio.

**Parameters:**
- `codes` (List[torch.Tensor]): List of token sequences returned by `encode`

**Returns:**
- torch.Tensor: Reconstructed audio with shape `(batch_size, 1, time)`

Sources: [snac/snac.py:88-91]()

#### forward

```python
def forward(self, audio_data: torch.Tensor) -> Tuple[torch.Tensor, List[torch.Tensor]]:
```

Encodes and then decodes audio in a single call.

**Parameters:**
- `audio_data` (torch.Tensor): Audio tensor with shape `(batch_size, 1, time)`

**Returns:**
- Tuple[torch.Tensor, List[torch.Tensor]]: 
  - Reconstructed audio with shape `(batch_size, 1, time)`
  - List of token sequences (codes) as returned by `encode`

Sources: [snac/snac.py:74-80]()

#### preprocess

```python
def preprocess(self, audio_data):
```

Preprocesses audio data by padding it to ensure it's compatible with the model architecture.

**Parameters:**
- `audio_data` (torch.Tensor): Audio tensor

**Returns:**
- torch.Tensor: Padded audio tensor

Sources: [snac/snac.py:66-72]()

#### from_pretrained

```python
@classmethod
def from_pretrained(cls, repo_id, **kwargs):
```

Loads a pretrained SNAC model from Hugging Face Hub or a local directory.

**Parameters:**
- `repo_id` (str): Hugging Face model repository ID or local directory path
- `**kwargs`: Additional arguments passed to `hf_hub_download`

**Returns:**
- SNAC: Initialized SNAC model with loaded weights

Sources: [snac/snac.py:100-114]()

#### from_config

```python
@classmethod
def from_config(cls, config_path):
```

Initializes a SNAC model from a configuration file.

**Parameters:**
- `config_path` (str): Path to the JSON configuration file

**Returns:**
- SNAC: Initialized SNAC model

Sources: [snac/snac.py:93-98]()

## API Usage Flow

The following diagram illustrates the typical flow of using the SNAC API:

```mermaid
flowchart TD
    subgraph "Model Initialization"
        A["Import SNAC"] --> B["SNAC.from_pretrained()"]
        B --> C["Initialized model"]
    end
    
    subgraph "Audio Processing"
        D["Input audio\n(tensor)"] --> E["model.encode(audio)"]
        E --> F["discrete codes\n(List[Tensor])"]
        F --> G["model.decode(codes)"]
        G --> H["reconstructed audio\n(tensor)"]
    end
    
    subgraph "Alternative Flow"
        D --> I["model(audio)"]
        I --> J["reconstructed audio\nand codes"]
    end
    
    C --> E
    C --> I
```

Sources: [README.md:33-68](), [snac/snac.py:74-91]()

## Data Structures

### Input and Output Formats

```mermaid
classDiagram
    class AudioInput {
        shape: [batch_size, 1, time_samples]
        type: torch.Tensor
        channels: 1 (mono)
    }
    
    class Codes {
        type: List[torch.Tensor]
        elements: Multiple tensors of shape [batch_size, codebook_dim, time_steps]
        variable_lengths: Each code has different temporal resolution
    }
    
    class AudioOutput {
        shape: [batch_size, 1, time_samples]
        type: torch.Tensor
        channels: 1 (mono)
    }
    
    AudioInput --> Codes : encode()
    Codes --> AudioOutput : decode()
```

Sources: [snac/snac.py:74-91](), [README.md:61-68]()

## Pretrained Models

SNAC provides several pretrained models accessible through the `from_pretrained` method:

| Model ID | Bitrate | Sample Rate | Parameters | Recommended Use Case |
|----------|---------|-------------|------------|----------------------|
| `hubertsiuzdak/snac_24khz` | 0.98 kbps | 24 kHz | 19.8 M | Speech |
| `hubertsiuzdak/snac_32khz` | 1.9 kbps | 32 kHz | 54.5 M | Music / Sound Effects |
| `hubertsiuzdak/snac_44khz` | 2.6 kbps | 44 kHz | 54.5 M | Music / Sound Effects |

Sources: [README.md:23-31]()

## Example Usage

Here's a basic example of using the SNAC API:

```python
import torch
from snac import SNAC

# Load a pretrained model
model = SNAC.from_pretrained("hubertsiuzdak/snac_32khz").eval().cuda()

# Create or load your audio (shape: batch_size, channels, time)
audio = torch.randn(1, 1, 32000).cuda()  # Example with 1 second of audio at 32kHz

# Encode audio to discrete codes
with torch.inference_mode():
    codes = model.encode(audio)
    
    # Decode codes back to audio
    audio_hat = model.decode(codes)
    
    # Or use the combined encode-decode in one step
    audio_hat_2, codes_2 = model(audio)
```

Sources: [README.md:41-60]()

## Code Structure

The following diagram shows how the SNAC API is structured within the codebase:

```mermaid
graph TD
    subgraph "Public API"
        SnacInit["snac/__init__.py\nExports SNAC class"]
        SnacClass["snac/snac.py\nSNAC class implementation"]
    end
    
    subgraph "Internal Components"
        EncoderDecoder["snac/layers.py\nEncoder and Decoder"]
        VQ["snac/vq.py\nResidualVectorQuantize"]
        Attention["snac/attention.py\nLocalMHA"]
    end
    
    SnacInit --> SnacClass
    SnacClass --> EncoderDecoder
    SnacClass --> VQ
    EncoderDecoder --> Attention
```

Sources: [snac/__init__.py:1-4](), [snac/snac.py:10-12]()

## Notes and Limitations

- All pretrained models currently support only single-channel (mono) audio.
- The output of `encode()` is a list of token sequences with variable lengths, where each corresponds to a different temporal resolution.
- When using `forward()` or `encode()` followed by `decode()`, the audio is slightly padded internally to ensure compatibility with the model architecture.
- The `codes` structure reflects the multi-scale nature of SNAC, with different temporal resolutions for each level of the hierarchy.

Sources: [README.md:25-68](), [snac/snac.py:66-91]()

---

# Page: Encoding and Decoding Methods

# Encoding and Decoding Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [snac/snac.py](snac/snac.py)

</details>



This page documents the core functionality of the SNAC (Multi-Scale Neural Audio Codec) system: the methods responsible for encoding audio into discrete tokens and decoding those tokens back into audio. We cover the API, parameters, return values, and internal workings of these methods.

For information about the overall SNAC class structure, see [SNAC Class](#2.1). For details about configuration options when initializing these methods, see [Configuration Options](#3.2). For available pretrained models, see [Pretrained Models](#3.3).

## Overview of Methods

The SNAC codec provides three primary methods for audio processing:

1. `encode()` - Converts raw audio into hierarchical discrete codes
2. `decode()` - Converts discrete codes back into audio
3. `forward()` (invoked when directly calling the model) - Performs both encoding and decoding in one step

These methods form the public API for audio compression and decompression using SNAC.

Sources: [snac/snac.py:82-91](), [snac/snac.py:74-80]()

## Encoding Process

The `encode()` method transforms raw audio data into discrete tokens at multiple time scales.

### Method Signature

```python
def encode(self, audio_data: torch.Tensor) -> List[torch.Tensor]:
```

- **Parameters**:
  - `audio_data` (torch.Tensor): Input audio with shape (B, 1, T) where:
    - B: Batch size
    - 1: Number of channels (mono audio)
    - T: Number of audio samples

- **Returns**: 
  - List[torch.Tensor]: A list of discrete code tensors, each at a different temporal resolution

### Data Flow: Audio to Codes

```mermaid
flowchart LR
    AudioInput["Audio Input\n(B, 1, T)"] --> Preprocess["preprocess()\nPadding"]
    Preprocess --> Encoder["encoder.forward()\nNeural Network"]
    Encoder --> Latent["Latent z"]
    Latent --> Quantizer["quantizer.forward()\nVector Quantization"]
    Quantizer --> DiscreteCodes["Discrete Codes\n(List of tensors)"]
```

### Implementation Details

The encoding process consists of three main steps:

1. **Preprocessing**: The input audio is padded to ensure its length is compatible with the model's architecture
   ```python
   audio_data = self.preprocess(audio_data)
   ```

2. **Encoding**: The preprocessed audio is transformed into a latent representation using the encoder
   ```python
   z = self.encoder(audio_data)
   ```

3. **Quantization**: The latent representation is quantized into discrete codes using Residual Vector Quantization
   ```python
   _, codes = self.quantizer(z)
   ```

The returned codes are a list of tensors, where each tensor represents tokens at a different temporal resolution. Coarser tokens (appearing earlier in the list) are sampled less frequently and cover broader time spans.

Sources: [snac/snac.py:82-86]()

## Multi-Scale Token Structure

SNAC's distinctive feature is its multi-scale approach to audio tokenization:

```mermaid
graph TD
    subgraph "Multi-Scale Encoding Scheme"
        Audio["Raw Audio\n(e.g., 32kHz)"] --> EncoderStack["Encoder"]
        
        EncoderStack --> LatentZ["Latent Representation (z)"]
        
        LatentZ --> VQ1["ResidualVQ Layer 1\n(Stride 8)"]
        LatentZ --> VQ2["ResidualVQ Layer 2\n(Stride 4)"]
        LatentZ --> VQ3["ResidualVQ Layer 3\n(Stride 2)"]
        LatentZ --> VQ4["ResidualVQ Layer 4\n(Stride 1)"]
        
        VQ1 --> Code1["Coarse Tokens\n(~10 Hz)"]
        VQ2 --> Code2["Medium Tokens\n(~20 Hz)"]
        VQ3 --> Code3["Fine Tokens\n(~40 Hz)"]
        VQ4 --> Code4["Finest Tokens\n(~80 Hz)"]
        
        Code1 --> TokenList["List of Tokens\n[codes[0], codes[1], codes[2], codes[3]]"]
        Code2 --> TokenList
        Code3 --> TokenList
        Code4 --> TokenList
    end
```

The `vq_strides` parameter (default: `[8, 4, 2, 1]`) determines the temporal resolution for each token level. Tokens with larger stride values represent broader time spans, capturing longer-term structure at lower bit rates.

For example, with a 32kHz audio input, the approximate token frequencies would be:
- Level 0 (stride 8): ~10 Hz (320 tokens per second)
- Level 1 (stride 4): ~20 Hz (640 tokens per second)
- Level 2 (stride 2): ~40 Hz (1280 tokens per second)
- Level 3 (stride 1): ~80 Hz (2560 tokens per second)

Sources: [snac/snac.py:45-56](), [README.md:12-19]()

## Decoding Process

The `decode()` method reconstructs audio from previously encoded discrete codes.

### Method Signature

```python
def decode(self, codes: List[torch.Tensor]) -> torch.Tensor:
```

- **Parameters**:
  - `codes` (List[torch.Tensor]): A list of discrete code tensors, typically obtained from `encode()`

- **Returns**: 
  - torch.Tensor: Reconstructed audio with shape (B, 1, T)

### Data Flow: Codes to Audio

```mermaid
flowchart LR
    Codes["Discrete Codes\n(List of tensors)"] --> Dequantizer["quantizer.from_codes()\nDequantization"]
    Dequantizer --> LatentRecon["Reconstructed Latent\n(z_q)"]
    LatentRecon --> Decoder["decoder.forward()\nNeural Network"]
    Decoder --> AudioOut["Reconstructed Audio\n(B, 1, T)"]
```

### Implementation Details

The decoding process consists of two main steps:

1. **Dequantization**: Converts the discrete codes back into a continuous latent representation
   ```python
   z_q = self.quantizer.from_codes(codes)
   ```

2. **Decoding**: Transforms the latent representation into audio using the decoder
   ```python
   audio_hat = self.decoder(z_q)
   ```

Sources: [snac/snac.py:88-91]()

## Combined Encode-Decode Process

The `forward()` method (invoked when calling the model directly) performs both encoding and decoding in a single operation.

### Method Signature

```python
def forward(self, audio_data: torch.Tensor) -> Tuple[torch.Tensor, List[torch.Tensor]]:
```

- **Parameters**:
  - `audio_data` (torch.Tensor): Input audio with shape (B, 1, T)

- **Returns**: 
  - Tuple containing:
    1. torch.Tensor: Reconstructed audio with shape (B, 1, T)
    2. List[torch.Tensor]: The discrete codes from the encoding process

### Complete Data Flow

```mermaid
flowchart TD
    subgraph "forward() Method"
        AudioInput["Audio Input\n(B, 1, T)"] --> SaveLength["Save Original Length"]
        SaveLength --> Preprocess["preprocess()"]
        Preprocess --> PaddedAudio["Padded Audio"]
        PaddedAudio --> Encoder["encoder()"]
        Encoder --> Latent["Latent z"]
        Latent --> Quantizer["quantizer()"]
        Quantizer --> QuantizedLatent["Quantized Latent z_q"]
        Quantizer --> Codes["Discrete Codes"]
        QuantizedLatent --> Decoder["decoder()"]
        Decoder --> FullAudio["Full Audio"]
        FullAudio --> TrimAudio["Trim to Original Length"]
        TrimAudio --> AudioOut["Reconstructed Audio"]
    
        AudioOut --> ReturnValue1["Return Value 1:\nAudio (B, 1, T)"]
        Codes --> ReturnValue2["Return Value 2:\nCodes (List of tensors)"]
    end
```

### Implementation Details

The `forward()` method combines the encoding and decoding processes in a single call:

1. Stores the original audio length: `length = audio_data.shape[-1]`
2. Preprocesses the audio data: `audio_data = self.preprocess(audio_data)`
3. Encodes the audio: `z = self.encoder(audio_data)`
4. Quantizes the latent representation: `z_q, codes = self.quantizer(z)`
5. Decodes the quantized representation: `audio_hat = self.decoder(z_q)`
6. Trims the decoded audio to the original length: `audio_hat[..., :length]`
7. Returns both the reconstructed audio and the discrete codes

This method is useful for training the model and for applications that need both the reconstructed audio and the intermediate codes.

Sources: [snac/snac.py:74-80]()

## Preprocessing Details

The `preprocess()` method ensures the audio length is compatible with the model architecture:

```mermaid
flowchart LR
    Audio["Raw Audio"] --> GetLength["Get Original Length"]
    GetLength --> CalcPadding["Calculate Padding\nBased on hop_length and strides"]
    CalcPadding --> PadRight["Pad Right Side Only"]
    PadRight --> PaddedAudio["Padded Audio"]
```

Implementation details:
```python
def preprocess(self, audio_data):
    length = audio_data.shape[-1]
    lcm = math.lcm(self.vq_strides[0], self.attn_window_size or 1)
    pad_to = self.hop_length * lcm
    right_pad = math.ceil(length / pad_to) * pad_to - length
    audio_data = nn.functional.pad(audio_data, (0, right_pad))
    return audio_data
```

The method calculates the necessary padding based on:
1. The encoder's hop length (product of all encoder_rates)
2. The least common multiple of the coarsest VQ stride and the attention window size

This ensures the audio dimensions are compatible with all components of the model.

Sources: [snac/snac.py:66-72]()

## Usage Examples

### Example 1: Basic Encoding and Decoding

```python
import torch
from snac import SNAC

# Load a pretrained model
model = SNAC.from_pretrained("hubertsiuzdak/snac_32khz").eval().cuda()

# Prepare some audio data (B, 1, T)
audio = torch.randn(1, 1, 32000).cuda()  # 1 second of audio at 32kHz

# Encode the audio to discrete codes
with torch.inference_mode():
    codes = model.encode(audio)

# Print the shapes of the code tensors
for i, code in enumerate(codes):
    print(f"Code level {i}: shape {code.shape}")

# Decode the codes back to audio
with torch.inference_mode():
    audio_reconstructed = model.decode(codes)
```

### Example 2: Combined Encode-Decode

```python
import torch
from snac import SNAC

# Load a pretrained model
model = SNAC.from_pretrained("hubertsiuzdak/snac_32khz").eval().cuda()

# Prepare some audio data
audio = torch.randn(1, 1, 32000).cuda()  # 1 second of audio at 32kHz

# Encode and decode in a single step
with torch.inference_mode():
    audio_reconstructed, codes = model(audio)
```

Sources: [README.md:41-60]()

## Technical Details

### Audio Input Requirements

- Input audio must be a 3D tensor with shape (B, 1, T)
  - B: Batch dimension (can be any size)
  - 1: Single audio channel (mono only)
  - T: Number of audio samples (time dimension)

### Codes Structure

The output of `encode()` and the second return value of `forward()` is a list of tensor arrays, each representing tokens at a different temporal resolution:

| Index | Stride | Approximate Resolution | Description |
|-------|--------|------------------------|-------------|
| 0 | 8 | ~10 Hz | Coarsest tokens, lowest bit rate |
| 1 | 4 | ~20 Hz | Medium resolution tokens |
| 2 | 2 | ~40 Hz | Fine resolution tokens |
| 3 | 1 | ~80 Hz | Finest tokens, highest bit rate |

Note that the exact frequencies depend on the sample rate of the model. The table above assumes a 32kHz model.

Each token is an index into the corresponding codebook (values from 0 to codebook_size-1). When decoding, these indices are replaced with their corresponding vectors from the learned codebook to reconstruct the latent representation.

Sources: [snac/snac.py:46-56](), [README.md:62-68]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [snac/snac.py](snac/snac.py)

</details>



This page documents all configuration options available when initializing or loading SNAC (Multi-Scale Neural Audio Codec) models. These parameters allow you to customize the neural audio codec's behavior, architecture, and performance characteristics. For information about encoding and decoding methods, see [Encoding and Decoding Methods](#3.1). For available pretrained models, see [Pretrained Models](#3.3).

## Overview of Configuration Parameters

SNAC models can be configured using various parameters that control the encoder-decoder architecture, vector quantization process, and general audio processing settings. All configuration options are passed when initializing a `SNAC` instance or stored in configuration files used with the `from_config` and `from_pretrained` methods.

```mermaid
graph TD
    subgraph "SNAC Configuration Categories"
        Audio["Audio Processing Parameters"]
        EncoderParams["Encoder Parameters"]
        DecoderParams["Decoder Parameters"]
        VQParams["Vector Quantization Parameters"]
        AttentionParams["Attention Parameters"]
        NetworkParams["Network Architecture Parameters"]
    end
    
    Audio --> SNAC["SNAC Model"]
    EncoderParams --> SNAC
    DecoderParams --> SNAC
    VQParams --> SNAC
    AttentionParams --> SNAC
    NetworkParams --> SNAC
    
    SNAC --> Performance["Model Performance\nBitrate, Quality, Size"]
```

Sources: [snac/snac.py:14-65]()

## Loading Configuration

SNAC provides two main methods for loading configurations:

### 1. Loading from Configuration File

You can load a SNAC model from a JSON configuration file using the `from_config` class method:

```python
model = SNAC.from_config("path/to/config.json")
```

The JSON file should contain all the configuration parameters as key-value pairs corresponding to the initialization parameters described below.

Sources: [snac/snac.py:93-98]()

### 2. Loading Pretrained Models

You can load pretrained models from the Hugging Face Hub or a local directory:

```python
# From Hugging Face Hub
model = SNAC.from_pretrained("hubertsiuzdak/snac_32khz")

# From local directory
model = SNAC.from_pretrained("/path/to/local/model")
```

This method automatically loads both the configuration and model weights.

Sources: [snac/snac.py:100-114]()

## Complete Configuration Parameters

The following table provides a comprehensive list of all configuration parameters, their default values, and descriptions:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `sampling_rate` | 44100 | Audio sample rate in Hz |
| `encoder_dim` | 64 | Base dimension for the encoder network |
| `encoder_rates` | [3, 3, 7, 7] | Downsampling rates for each encoder layer |
| `latent_dim` | None (auto-calculated) | Dimension of the latent representation |
| `decoder_dim` | 1536 | Base dimension for the decoder network |
| `decoder_rates` | [7, 7, 3, 3] | Upsampling rates for each decoder layer |
| `attn_window_size` | 32 | Window size for local multi-head attention |
| `codebook_size` | 4096 | Number of entries in each codebook |
| `codebook_dim` | 8 | Dimension of each codebook entry |
| `vq_strides` | [8, 4, 2, 1] | Strides for multi-scale vector quantization |
| `noise` | True | Whether to add noise during decoding |
| `depthwise` | True | Whether to use depthwise separable convolutions |

Sources: [snac/snac.py:14-65]()

## Parameter Details and Impact

### Audio Processing Parameters

#### `sampling_rate` (default: 44100)

The audio sampling rate in hertz (Hz). This determines the maximum frequency that can be represented in the audio signal (Nyquist frequency = sampling_rate/2).

- **Higher values**: Better audio quality for high-frequency content but increased computational load
- **Lower values**: Reduced quality but faster processing and lower bitrates

Different pretrained models are optimized for specific sample rates:
- 24 kHz: Optimized for speech
- 32 kHz or 44 kHz: Recommended for music and sound effects

Sources: [snac/snac.py:31](), [README.md:27-31]()

### Encoder Parameters

```mermaid
graph LR
    subgraph "Encoder Configuration Impact"
        Audio["Input Audio\n(B, 1, T)"] --> Encoder["Encoder"]
        Encoder --> Latent["Latent Representation\n(B, latent_dim, T/hop_length)"]
        
        Config1["encoder_dim: Base channel dimension"] -.- Encoder
        Config2["encoder_rates: Downsampling factors\n[3, 3, 7, 7]"] -.- Encoder
        Config3["hop_length: Product of encoder_rates"] -.- Encoder
    end
```

Sources: [snac/snac.py:32-39]()

#### `encoder_dim` (default: 64)

Base dimension for the encoder. The number of channels increases progressively through the encoder layers based on this value.

- **Higher values**: More expressive model with better audio quality but increased model size and computation
- **Lower values**: Smaller model but potentially reduced audio quality

#### `encoder_rates` (default: [3, 3, 7, 7])

List of downsampling rates for each layer of the encoder. Each value represents how much the temporal dimension is reduced at that layer.

- The product of these values determines the total downsampling factor (`hop_length`)
- Modifying these values changes the temporal resolution of the latent representation

#### `latent_dim` (default: None)

Dimension of the latent representation. If not specified (None), it's automatically calculated as:
```
latent_dim = encoder_dim * (2 ** len(encoder_rates))
```

This parameter affects the information capacity of the latent representation.

Sources: [snac/snac.py:36-38]()

### Decoder Parameters

#### `decoder_dim` (default: 1536)

Base dimension for the decoder network. This determines the internal representation size used during the decoding process.

- **Higher values**: More expressive decoder with potentially better reconstruction quality
- **Lower values**: Smaller model with potentially reduced audio quality

#### `decoder_rates` (default: [7, 7, 3, 3])

List of upsampling rates for each layer of the decoder. These values should ideally be arranged to mirror the encoder rates to reconstruct the original temporal resolution.

#### `noise` (default: True)

Whether to add noise during the decoding process. This can help prevent overfitting and improve generalization.

Sources: [snac/snac.py:34-35](), [snac/snac.py:57-64]()

### Vector Quantization Parameters

```mermaid
graph TD
    subgraph "Multi-Scale Vector Quantization"
        Latent["Latent Representation"] --> RVQ["Residual Vector Quantize"]
        RVQ --> C1["Coarse Tokens (stride=8)"]
        RVQ --> C2["Medium Tokens (stride=4)"]
        RVQ --> C3["Fine Tokens (stride=2)"]
        RVQ --> C4["Finest Tokens (stride=1)"]
        
        Config1["codebook_size: 4096"] -.- RVQ
        Config2["codebook_dim: 8"] -.- RVQ
        Config3["vq_strides: [8,4,2,1]"] -.- RVQ
    end
```

Sources: [snac/snac.py:46-56]()

#### `codebook_size` (default: 4096)

Number of entries in each codebook used for vector quantization. This determines the number of possible discrete codes.

- **Higher values**: More expressive quantization but larger model size
- **Lower values**: Smaller model but potentially reduced quality

#### `codebook_dim` (default: 8)

Dimension of each codebook entry vector. This affects how much information each quantized token can represent.

#### `vq_strides` (default: [8, 4, 2, 1])

Strides for the multi-scale vector quantization. This is a key parameter that implements SNAC's unique multi-scale approach:

- Each value represents the stride for a different level of quantization
- Larger strides (like 8) represent coarse tokens sampled less frequently
- Smaller strides (like 1) represent fine tokens sampled more frequently
- The length of this list determines the number of codebooks (`n_codebooks`)

Modifying these values directly affects the multi-scale structure and the resulting bitrate of the model.

Sources: [snac/snac.py:46-56](), [README.md:13-19]()

### Attention Mechanism Parameters

#### `attn_window_size` (default: 32)

Window size for the local multi-head attention mechanism. This limits the context window for attention calculations, making computation more efficient.

- **Higher values**: Larger context for attention, potentially capturing longer dependencies but with increased computation
- **Lower values**: More localized attention with reduced computation

Sources: [snac/snac.py:50]()

### Network Architecture Parameters

#### `depthwise` (default: True)

Whether to use depthwise separable convolutions in the encoder and decoder. Depthwise convolutions generally reduce parameter count while maintaining quality.

- **True**: More parameter-efficient model with depthwise separable convolutions
- **False**: Standard convolutions which may have more capacity but larger parameter count

Sources: [snac/snac.py:28]()

## Configuration Recommendations

### Use Case Based Recommendations

Different configurations work better for different types of audio content:

| Use Case | Recommended Sample Rate | Recommended Model |
|----------|-------------------------|-------------------|
| Speech | 24 kHz | hubertsiuzdak/snac_24khz |
| Music | 32-44 kHz | hubertsiuzdak/snac_32khz or hubertsiuzdak/snac_44khz |
| Sound Effects | 32-44 kHz | hubertsiuzdak/snac_32khz or hubertsiuzdak/snac_44khz |

Sources: [README.md:27-31]()

### Bitrate Considerations

The bitrate of a SNAC model is primarily determined by:
1. The `vq_strides` configuration (multi-scale structure)
2. The `codebook_size` (number of possible tokens)
3. The sampling rate

For applications requiring lower bitrates, consider:
- Using larger strides in `vq_strides` to reduce temporal resolution of coarse tokens
- Reducing the `codebook_size` or `codebook_dim`

For applications requiring higher quality:
- Use smaller strides or add more levels to `vq_strides`
- Increase `codebook_size` to allow more token variety

Sources: [README.md:13-19](), [README.md:27-31]()

## Configuration and Performance Relationship

```mermaid
flowchart TD
    subgraph "Configuration Impact on Performance"
        Input["Input Parameters"] --> Quality["Audio Quality"]
        Input --> Bitrate["Bitrate"]
        Input --> ModelSize["Model Size"]
        Input --> Speed["Processing Speed"]
    end
    
    subgraph "Quality Factors"
        SampleRate["sampling_rate"] --> Quality
        EncoderDecoderSize["encoder_dim / decoder_dim"] --> Quality
        CodebookParams["codebook_size / codebook_dim"] --> Quality
    end
    
    subgraph "Bitrate Factors"
        VQStrides["vq_strides"] --> Bitrate
        CodebookSize["codebook_size"] --> Bitrate 
        SampleRate --> Bitrate
    end
    
    subgraph "Model Size Factors"
        EncoderDecoderSize --> ModelSize
        CodebookParams --> ModelSize
        Depthwise["depthwise"] --> ModelSize
    end
    
    subgraph "Speed Factors"
        EncoderDecoderSize --> Speed
        AttentionWindow["attn_window_size"] --> Speed
        Depthwise --> Speed
    end
```

Sources: [snac/snac.py:14-65](), [README.md:27-31]()

## Example Configurations

Here are the configurations for the pretrained models available:

### Speech Model (24 kHz)

```json
{
  "sampling_rate": 24000,
  "encoder_dim": 64,
  "encoder_rates": [3, 3, 5, 5],
  "decoder_dim": 768,
  "decoder_rates": [5, 5, 3, 3],
  "attn_window_size": 32,
  "codebook_size": 1024,
  "codebook_dim": 8,
  "vq_strides": [8, 4, 2, 1],
  "noise": true,
  "depthwise": true
}
```

### Music Model (32 kHz)

```json
{
  "sampling_rate": 32000,
  "encoder_dim": 128,
  "encoder_rates": [3, 3, 5, 5],
  "decoder_dim": 1536,
  "decoder_rates": [5, 5, 3, 3],
  "attn_window_size": 32,
  "codebook_size": 2048,
  "codebook_dim": 8,
  "vq_strides": [8, 4, 2, 1],
  "noise": true,
  "depthwise": true
}
```

Sources: [README.md:27-31]()

## Summary

SNAC provides a highly configurable neural audio codec with options to tune the model for different use cases, quality levels, and bitrates. The key innovation of SNAC's multi-scale approach is primarily controlled through the `vq_strides` parameter, which determines how coarse tokens are sampled less frequently than fine tokens. This approach makes SNAC particularly useful for language modeling approaches to audio generation, as it allows modeling the consistent structure of audio for longer durations with a reasonable context window.

When configuring a SNAC model, consider:
1. Your audio content type (speech vs. music)
2. Target bitrate requirements
3. Quality requirements
4. Available computational resources

The pretrained models offer a good starting point for most use cases, but custom configurations can be created to meet specific requirements.

Sources: [snac/snac.py:14-65](), [README.md:13-19]()

---

# Page: Pretrained Models

# Pretrained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [snac/snac.py](snac/snac.py)

</details>



This document provides a comprehensive overview of the pretrained models available for the SNAC (Multi-Scale Neural Audio Codec) system. It details their specifications, recommended use cases, and how to load them for inference. For information about model configuration options, see [Configuration Options](#3.2).

## Available Pretrained Models

SNAC provides several pretrained models optimized for different audio sampling rates and use cases. All models are accessible via the Hugging Face Hub and can be loaded directly into your application.

### Model Specifications

Below is a summary of the currently available pretrained models:

| Model ID | Bitrate | Sample Rate | Parameters | Recommended Use Case |
|----------|---------|-------------|------------|----------------------|
| hubertsiuzdak/snac_24khz | 0.98 kbps | 24 kHz | 19.8 M | Speech |
| hubertsiuzdak/snac_32khz | 1.9 kbps | 32 kHz | 54.5 M | Music / Sound Effects |
| hubertsiuzdak/snac_44khz | 2.6 kbps | 44 kHz | 54.5 M | Music / Sound Effects |

**Note:** All models currently support only single-channel (mono) audio.

Sources: [README.md:24-31]()

## Model Architecture Overview

The following diagram illustrates the hierarchical token structure of the SNAC models, highlighting the multi-scale approach where coarse tokens are sampled less frequently than fine tokens:

```mermaid
flowchart TD
    subgraph "SNAC Architecture"
        audio["Input Audio"]
        encoder["Encoder"]
        quantizer["Residual Vector Quantizer"]
        decoder["Decoder"]
        
        subgraph "Multi-Scale Tokens"
            coarse["Coarse Tokens (Low Frequency)"]
            medium["Medium Tokens"]
            fine["Fine Tokens"]
            finest["Finest Tokens (High Frequency)"]
        end
        
        audio --> encoder
        encoder --> quantizer
        quantizer --> coarse
        quantizer --> medium
        quantizer --> fine
        quantizer --> finest
        
        coarse --> decoder
        medium --> decoder
        fine --> decoder
        finest --> decoder
        decoder --> output["Reconstructed Audio"]
    end
```

The number of token sequences and their respective resolutions vary across models, directly affecting the bitrate and reconstruction quality.

Sources: [snac/snac.py:51-56](), [README.md:12-21]()

## Loading Pretrained Models

SNAC models can be loaded from the Hugging Face Hub using the `from_pretrained` class method:

```python
from snac import SNAC

# Load a pretrained model
model = SNAC.from_pretrained("hubertsiuzdak/snac_32khz").eval()

# For GPU acceleration
model = model.cuda()
```

The loading process follows this sequence:

```mermaid
sequenceDiagram
    participant User as Developer
    participant SNAC as SNAC Class
    participant HF as Hugging Face Hub
    
    User->>SNAC: SNAC.from_pretrained("hubertsiuzdak/snac_32khz")
    SNAC->>HF: Download config.json
    SNAC->>HF: Download pytorch_model.bin
    HF-->>SNAC: Return model files
    SNAC->>SNAC: Create model from config
    SNAC->>SNAC: Load state dictionary
    SNAC->>SNAC: Set model to eval mode
    SNAC-->>User: Return initialized model
```

The `from_pretrained` method performs the following operations:
1. Downloads the model configuration file (`config.json`)
2. Downloads the model weights file (`pytorch_model.bin`)
3. Initializes the model using the configuration
4. Loads the model weights
5. Sets the model to evaluation mode
6. Returns the ready-to-use model

**Note:** If you've already downloaded the model files locally, you can pass the directory path instead of the Hugging Face repository ID.

Sources: [snac/snac.py:100-114]()

## Model Selection Guide

Choosing the right pretrained model depends on your specific use case, audio characteristics, and quality requirements.

### Use Case Decision Tree

```mermaid
flowchart TD
    start["Select SNAC Model"]
    
    speech["Speech Audio?"]
    music["Music or Sound Effects?"]
    quality["Higher Quality Needed?"]
    
    start --> speech
    
    speech -->|Yes| snac24["hubertsiuzdak/snac_24khz
    (0.98 kbps, 24 kHz)"]
    
    speech -->|No| music
    
    music -->|Yes| quality
    music -->|No| unkUseCase["Consider Different Codec"]
    
    quality -->|Yes| snac44["hubertsiuzdak/snac_44khz
    (2.6 kbps, 44 kHz)"]
    
    quality -->|No| snac32["hubertsiuzdak/snac_32khz
    (1.9 kbps, 32 kHz)"]
```

### Model Characteristics Comparison

The models differ in their parameters, which affects their capabilities:

```mermaid
graph LR
    subgraph "Model Parameter Relationship"
        sr["Sample Rate"]
        br["Bitrate"]
        complexity["Model Complexity"]
        quality["Audio Quality"]
        
        sr -->|"Increases"| br
        sr -->|"Requires"| complexity
        complexity -->|"Enables"| quality
        br -->|"Enables"| quality
    end
```

### Model-Specific Technical Details

#### snac_24khz
- Optimized for speech content
- Lower parameter count (19.8M) for faster inference
- Efficient bitrate (0.98 kbps) with good intelligibility for speech
- Audio fidelity suitable for voice communications and speech applications

#### snac_32khz
- Balanced option for music and sound effects
- Higher parameter count (54.5M) for better reconstruction
- Moderate bitrate (1.9 kbps)
- Suitable for most general-purpose audio applications

#### snac_44khz
- Highest quality model for music and sound effects
- Same parameter count as 32kHz model (54.5M)
- Highest bitrate (2.6 kbps) for better preservation of audio details
- Recommended for applications requiring high-fidelity audio reproduction

Sources: [README.md:24-31](), [snac/snac.py:14-64]()

## Usage Example

Here's a complete example showing how to load a pretrained model and process audio:

```python
import torch
from snac import SNAC

# Load pretrained model
model = SNAC.from_pretrained("hubertsiuzdak/snac_32khz").eval().cuda()

# Load your audio data (example placeholder)
audio = torch.randn(1, 1, 32000).cuda()  # (batch_size, channels, time_steps)

# Process with inference mode for efficiency
with torch.inference_mode():
    # Encode audio to discrete codes
    codes = model.encode(audio)
    
    # Decode back to audio
    audio_reconstructed = model.decode(codes)
    
    # Or perform both operations in one call
    audio_reconstructed, codes = model(audio)

# The 'codes' variable is a list of token sequences at different time resolutions
# Example of accessing the shape of each code sequence:
code_shapes = [code.shape for code in codes]
print(f"Code shapes: {code_shapes}")
```

Sources: [README.md:40-68](), [snac/snac.py:74-91]()

## Technical Implementation

The pretrained models are integrated with the Hugging Face Hub through the `from_pretrained` class method in the SNAC class:

```mermaid
classDiagram
    class SNAC {
        +sampling_rate
        +encoder_dim
        +latent_dim
        +decoder_dim
        +n_codebooks
        +codebook_size
        +__init__(sampling_rate, encoder_dim, etc.)
        +forward(audio_data)
        +encode(audio_data)
        +decode(codes)
        +from_config(config_path)$
        +from_pretrained(repo_id)$
    }
    
    class HuggingFaceHub {
        +hf_hub_download(repo_id, filename)
    }
    
    SNAC ..> HuggingFaceHub : uses
```

The `from_pretrained` method uses the `hf_hub_download` function to retrieve model files and initializes the model accordingly.

Sources: [snac/snac.py:93-114]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pypi-release.yml](.github/workflows/pypi-release.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This guide provides essential information for developers who want to contribute to or modify the SNAC (Multi-Scale Neural Audio Codec) codebase. It covers repository structure, development workflow, build processes, and distribution mechanisms. For information about using the API, refer to the [API Reference](#3), and for details about the core components, see the [Core Components](#2).

## Repository Structure

The SNAC repository follows a standard Python package structure with the core implementation residing in the `snac` directory.

```mermaid
graph TD
    subgraph "Repository Root"
        Root["GitHub Repository Root"]
        Root --> PackageDir["snac/ (Package Directory)"]
        Root --> BuildFiles["Build Configuration"]
        Root --> GitHubDir[".github/ (CI/CD)"]
        Root --> DocFiles["Documentation Files"]
    end
    
    subgraph "Core Package"
        PackageDir --> InitPy["__init__.py\n(Exports SNAC class)"]
        PackageDir --> SNACPy["snac.py\n(Main SNAC class)"]
        PackageDir --> VQPy["vq.py\n(Vector Quantization)"]
        PackageDir --> LayersPy["layers.py\n(Encoder & Decoder)"]
        PackageDir --> AttentionPy["attention.py\n(Attention Mechanism)"]
    end
    
    subgraph "Build & Configuration"
        BuildFiles --> SetupPy["setup.py\n(Package metadata & dependencies)"]
        BuildFiles --> RequirementsTxt["requirements.txt\n(Dependencies list)"]
    end
    
    subgraph "CI/CD"
        GitHubDir --> WorkflowsDir["workflows/"]
        WorkflowsDir --> PyPIRelease["pypi-release.yml\n(PyPI publishing workflow)"]
    end
    
    subgraph "Documentation"
        DocFiles --> ReadmeMd["README.md"]
        DocFiles --> LicenseTxt["LICENSE\n(MIT License)"]
    end
```

Sources: [.github/workflows/pypi-release.yml](), [.gitignore](), [LICENSE]()

### Core Module Responsibilities

| File | Primary Responsibility |
|------|------------------------|
| `snac/__init__.py` | Exports the SNAC class for user import |
| `snac/snac.py` | Main SNAC class implementation, orchestrates the encoding/decoding pipeline |
| `snac/vq.py` | Implements Vector Quantization (VQ) and Residual Vector Quantization (RVQ) |
| `snac/layers.py` | Implements encoder and decoder neural network architectures |
| `snac/attention.py` | Implements local multi-head attention (LocalMHA) mechanism |

## Development Environment Setup

### Prerequisites

- Python 3.7 or higher
- Git
- pip (Python package installer)

### Setting Up for Development

1. Clone the repository:
   ```bash
   git clone https://github.com/hubertsiuzdak/snac.git
   cd snac
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install in development mode:
   ```bash
   pip install -e .
   ```

4. Install development dependencies:
   ```bash
   pip install setuptools wheel
   ```

## Code Organization and Component Relationships

The following diagram illustrates how the core components interact within the SNAC system:

```mermaid
flowchart TD
    subgraph "SNAC Class Implementation"
        SNACClass["SNAC Class\n(snac.py)"]
    end
    
    subgraph "Neural Network Components"
        Encoder["Encoder\n(layers.py)"]
        Decoder["Decoder\n(layers.py)"]
        AttentionMech["LocalMHA\n(attention.py)"]
    end
    
    subgraph "Quantization"
        RVQ["ResidualVQ\n(vq.py)"]
    end
    
    SNACClass --> Encoder
    SNACClass --> RVQ
    SNACClass --> Decoder
    
    Encoder --> AttentionMech
    Decoder --> AttentionMech
```

Sources: [snac/snac.py](), [snac/layers.py](), [snac/vq.py](), [snac/attention.py]()

## Contribution Workflow

### Development Process

1. Fork the repository on GitHub
2. Create a feature branch from the main branch
3. Implement your changes following the existing code style
4. Test your changes thoroughly
5. Submit a pull request

### Code Style Guidelines

- Follow PEP 8 conventions
- Maintain consistent naming with the existing codebase
- Document public functions and classes with docstrings
- Keep code modular and maintainable

## Building and Distribution

SNAC uses GitHub Actions for automated building and publishing to PyPI when new releases are created.

```mermaid
sequenceDiagram
    participant Developer
    participant GitHub as GitHub Repository
    participant Actions as GitHub Actions
    participant PyPI
    
    Developer->>GitHub: Create Release (tag vX.Y.Z)
    Note over GitHub: Release event triggered
    GitHub->>Actions: Trigger pypi-release workflow
    Note over Actions: Workflow begins execution
    
    Actions->>Actions: Checkout code
    Actions->>Actions: Set up Python environment
    Actions->>Actions: Install build dependencies
    Note over Actions: python -m pip install --upgrade pip<br>pip install setuptools wheel
    
    Actions->>Actions: Build package
    Note over Actions: python setup.py sdist bdist_wheel
    
    Actions->>PyPI: Publish package
    Note over Actions,PyPI: Using pypa/gh-action-pypi-publish
    
    PyPI->>PyPI: Process upload
    PyPI-->>Developer: Package available via pip
```

Sources: [.github/workflows/pypi-release.yml:1-30]()

### PyPI Release Workflow Details

The automated publishing workflow is defined in `.github/workflows/pypi-release.yml` and executes the following steps:

1. Triggered when a new release is published on GitHub
2. Sets up a Python environment
3. Installs build dependencies (setuptools and wheel)
4. Builds the source distribution and wheel package
5. Publishes the package to PyPI using the PyPI API token stored in GitHub Secrets

### Manual Building

If you need to build the package locally:

```bash
python setup.py sdist bdist_wheel
```

This creates distribution files in the `dist/` directory:
- Source distribution (`.tar.gz`)
- Wheel distribution (`.whl`)

## License Information

SNAC is released under the MIT License, which allows for free use, modification, and distribution with minimal restrictions. The repository includes copyright notices for both Descript (2023) and Hubert Siuzdak (2024).

Sources: [LICENSE:1-22]()

## Further Resources

For more detailed information on specific aspects of the SNAC system:

- [Repository Structure](#4.1): Detailed explanation of each file and directory
- [Building and Distribution](#4.2): In-depth guide to the build and publish process
- [API Reference](#3): Comprehensive documentation of the public API
- [Core Components](#2): Detailed information about the main components and their interaction

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [setup.py](setup.py)
- [snac/__init__.py](snac/__init__.py)

</details>



This document explains the organization of the SNAC (Multi-Scale Neural Audio Codec) codebase, detailing the purpose of each file and directory. For information about building and distributing the package, see [Building and Distribution](#4.2).

## Directory Structure Overview

The SNAC repository follows a standard Python package structure, organized into core modules, configuration files, and build/distribution components.

```mermaid
graph TD
    Root["Root Directory"]
    Snac["snac/ (Main Package)"]
    Config["Configuration Files"]
    Build["Build & Distribution"]
    
    Root --> Snac
    Root --> Config
    Root --> Build
    
    Snac --> Init["__init__.py\n(Exports SNAC class)"]
    Snac --> SNACpy["snac.py\n(Main SNAC class)"]
    Snac --> VQpy["vq.py\n(Vector Quantization)"]
    Snac --> Layerspy["layers.py\n(Encoder & Decoder)"]
    Snac --> Attentionpy["attention.py\n(Attention Mechanism)"]
    
    Config --> Gitignore[".gitignore"]
    Config --> Req["requirements.txt"]
    Config --> ReadMe["README.md"]
    
    Build --> Setup["setup.py"]
    Build --> GitHub["GitHub Actions Workflow"]
```

Sources: [snac/__init__.py](), [.gitignore](), [setup.py]()

## Main Package Files

The `snac/` directory contains the core implementation of the Multi-Scale Neural Audio Codec:

| File | Purpose |
|------|---------|
| `__init__.py` | Exports the SNAC class and defines package version (1.2.1) |
| `snac.py` | Contains the main SNAC class that orchestrates encoding/decoding processes |
| `vq.py` | Implements Residual Vector Quantization (RVQ) techniques |
| `layers.py` | Contains encoder and decoder neural network implementations |
| `attention.py` | Implements the Local Multi-Head Attention (LocalMHA) mechanism |

### File Relationships and Dependencies

```mermaid
graph TD
    Init["__init__.py\n- Exports SNAC class\n- Defines version"]
    SNACpy["snac.py\n- Main SNAC class\n- Orchestrates encoding/decoding"]
    VQpy["vq.py\n- Vector Quantization\n- RVQ implementation"]
    Layerspy["layers.py\n- Encoder & Decoder classes\n- Neural network layers"]
    Attentionpy["attention.py\n- LocalMHA implementation\n- Positional embeddings"]
    
    Init --> SNACpy
    SNACpy --> VQpy
    SNACpy --> Layerspy
    Layerspy --> Attentionpy
```

Sources: [snac/__init__.py]()

## Core Module Details

### __init__.py

This file serves as the package entry point. It exports the `SNAC` class and defines the package version:

```python
from .snac import SNAC
__version__ = "1.2.1"
```

This enables users to import the main class directly: `from snac import SNAC`.

Sources: [snac/__init__.py]()

### snac.py

The `snac.py` file contains the main `SNAC` class, which acts as the central orchestrator for the audio codec system. It integrates:

- The encoder component for converting audio to latent representations
- The vector quantizer for discretizing these representations
- The decoder for reconstructing audio from discrete codes

This module provides the primary public API for encoding and decoding audio.

### vq.py

This file implements the Vector Quantization (VQ) and Residual Vector Quantization (RVQ) techniques that convert continuous latent representations into discrete codes at multiple resolutions. It's a critical component for the multi-scale approach that makes SNAC unique.

### layers.py

Contains implementations of the encoder and decoder neural networks, including various layers and transformations required to convert between audio signals and latent representations. This includes the `EncoderBlock`, `DecoderBlock`, and `ConvBlock` implementations.

### attention.py

Implements the Local Multi-Head Attention (LocalMHA) mechanism used in both encoder and decoder networks, along with the positional embeddings necessary for attention operations.

## Configuration Files

### .gitignore

Standard gitignore file that specifies which files and directories to exclude from version control, including Python bytecode files, build artifacts, virtual environments, and IDE-specific files.

Sources: [.gitignore]()

### requirements.txt

Lists package dependencies, including:
- `torch` - PyTorch framework for neural networks
- `numpy` - For numerical operations
- `einops` - For tensor manipulations
- `huggingface_hub` - For model loading/saving

## Build and Distribution

### setup.py

This file contains package metadata and build configuration used by setuptools:

```python
setup(
    name="snac",
    version=VERSION,  # Read from __init__.py
    author="Hubert Siuzdak",
    author_email="hubert.siuzdak@gmail.com",
    description="Multi-Scale Neural Audio Codec",
    url="https://github.com/hubertsiuzdak/snac",
    # Other configuration...
    install_requires=read_requirements("requirements.txt"),
)
```

The setup script reads the version from `__init__.py` and dependencies from `requirements.txt`.

Sources: [setup.py]()

## Component Interactions

The following diagram illustrates how the components relate to each other in terms of class dependencies:

```mermaid
graph TD
    User["User Code"] --> SNAC["SNAC class\n(snac.py)"]
    
    SNAC --> Encoder["Encoder\n(layers.py)"]
    SNAC --> RVQ["ResidualVQ\n(vq.py)"]
    SNAC --> Decoder["Decoder\n(layers.py)"]
    
    Encoder --> EncoderBlock["EncoderBlock\n(layers.py)"]
    Encoder --> ConvBlock["ConvBlock\n(layers.py)"]
    
    Decoder --> DecoderBlock["DecoderBlock\n(layers.py)"]
    Decoder --> ConvBlock
    
    EncoderBlock --> LocalMHA["LocalMHA\n(attention.py)"]
    DecoderBlock --> LocalMHA
    
    EncoderBlock --> Snake["Snake1d\n(layers.py)"]
    DecoderBlock --> Snake
    
    SNAC --> HF["huggingface_hub\n(External)"]
    SNAC --> Torch["torch\n(External)"]
    SNAC --> Einops["einops\n(External)"]
```

## Workflow Execution

This sequence diagram shows how different modules interact during the encoding and decoding processes:

```mermaid
sequenceDiagram
    participant User
    participant SNAC as "snac.py (SNAC class)"
    participant Encoder as "layers.py (Encoder)"
    participant VQ as "vq.py (ResidualVQ)"
    participant Decoder as "layers.py (Decoder)"
    participant Attention as "attention.py (LocalMHA)"
    
    User->>SNAC: encode(audio)
    SNAC->>Encoder: forward(audio)
    Encoder->>Attention: attention operations
    Attention-->>Encoder: attention output
    Encoder-->>SNAC: latent representation
    SNAC->>VQ: encode(latent)
    VQ-->>SNAC: quantized codes
    
    User->>SNAC: decode(codes)
    SNAC->>VQ: decode(codes)
    VQ-->>SNAC: quantized latent
    SNAC->>Decoder: forward(latent)
    Decoder->>Attention: attention operations
    Attention-->>Decoder: attention output
    Decoder-->>SNAC: reconstructed audio
    SNAC-->>User: audio output
```

## External Dependencies

The SNAC package relies on several key external libraries:

| Dependency | Purpose |
|------------|---------|
| torch | Deep learning framework for neural network implementation |
| numpy | Numerical computing library for array operations |
| einops | Library for cleaner tensor operations and reshaping |
| huggingface_hub | Used for loading and saving pretrained models |

Sources: [setup.py]()

---

# Page: Building and Distribution

# Building and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pypi-release.yml](.github/workflows/pypi-release.yml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page documents the processes for building the SNAC package from source and explains the automated distribution workflow for publishing releases to PyPI. For information about the codebase organization, see [Repository Structure](#4.1).

## Package Building

SNAC uses standard Python packaging tools for building the distribution files. The package building process is managed through the `setup.py` file, which contains the metadata and build instructions for the package.

### Build Dependencies

The following dependencies are required to build the SNAC package:

| Dependency | Purpose |
|------------|---------|
| setuptools | Core package building tool |
| wheel      | For building wheel distributions |

Runtime dependencies are specified in `requirements.txt`:

```
torch
numpy
einops
huggingface_hub
```

Sources: [requirements.txt:1-4]()

### Package Configuration

The `setup.py` file defines the package metadata and build configuration:

```mermaid
graph TD
    subgraph "setup.py Process"
        A["Extract Version"] --> B["Read README.md"]
        B --> C["Read Requirements"]
        C --> D["Configure Package"]
    end

    subgraph "Key Configuration"
        D --> E["Name: snac"]
        D --> F["Description: Multi-Scale Neural Audio Codec"]
        D --> G["Dependencies from requirements.txt"]
        D --> H["GitHub URL"]
    end
```

The setup process begins by extracting the version number from `__init__.py`, then reads the README for the long description and the requirements file for dependencies before configuring the package.

Sources: [setup.py:6-11](), [setup.py:24-35]()

### Building the Package

To build the package locally:

1. Clone the repository
2. Install build dependencies:
   ```bash
   pip install setuptools wheel
   ```
3. Build the package:
   ```bash
   python setup.py sdist bdist_wheel
   ```

This creates two distribution formats:
- Source distribution (`.tar.gz`) in the `dist/` directory
- Wheel distribution (`.whl`) in the `dist/` directory

Sources: [setup.py:24-35](), [.github/workflows/pypi-release.yml:22-25]()

## Automated Distribution Pipeline

SNAC uses GitHub Actions to automate the publishing process to PyPI when new releases are created.

### PyPI Release Workflow

The automated distribution process is defined in the GitHub Actions workflow file:

```mermaid
flowchart TD
    A["GitHub Release Created"] --> B["Trigger Workflow"]
    B --> C["Set up Python Environment"]
    C --> D["Install Build Dependencies"]
    D --> E["Build Package"]
    E --> F["Publish to PyPI"]

    subgraph "Key Steps"
        D["Install setuptools & wheel"]
        E["python setup.py sdist bdist_wheel"]
        F["pypa/gh-action-pypi-publish Action"]
    end
```

Sources: [.github/workflows/pypi-release.yml:1-29]()

### Workflow Trigger and Environment

The PyPI release workflow is triggered automatically when a new release is published on GitHub:

```mermaid
graph TD
    subgraph "Workflow Trigger"
        A["GitHub Release"] -->|"types: [published]"| B["Start Workflow"]
    end

    subgraph "Environment Setup"
        B --> C["Ubuntu Latest Runner"]
        C --> D["Python 3.x"]
        D --> E["Install Dependencies"]
    end
```

Sources: [.github/workflows/pypi-release.yml:3-22]()

### Authentication and Security

The workflow uses GitHub Secrets to securely authenticate with PyPI:

| Secret | Purpose |
|--------|---------|
| PYPI_API_TOKEN | Authenticate with PyPI for secure publishing |

This token is referenced in the workflow but stored securely in the GitHub repository settings.

Sources: [.github/workflows/pypi-release.yml:26-29]()

## Package Structure and Distribution Files

The SNAC package structure as it relates to distribution:

```mermaid
graph TD
    subgraph "Repository Files"
        A["setup.py"] --> H["Find Packages"]
        B["requirements.txt"] --> A
        C["README.md"] --> A
        D["snac/__init__.py"] -->|"Version Info"| A
    end

    subgraph "Distribution Files"
        H --> E["Source Distribution (sdist)"]
        H --> F["Wheel Distribution (bdist_wheel)"]
    end

    subgraph "Publication"
        E --> G["PyPI Repository"]
        F --> G
    end
```

The package building process gathers information from multiple files:
- Version from `__init__.py`
- Package description from `README.md`
- Dependencies from `requirements.txt`
- Package contents via `find_packages()`

Sources: [setup.py:6-35]()

## Manual Publishing Process

For manual publishing to PyPI:

1. Build the package as described above
2. Install twine:
   ```bash
   pip install twine
   ```
3. Upload to PyPI:
   ```bash
   twine upload dist/*
   ```

This requires PyPI credentials or a token configured in a `.pypirc` file or provided as environment variables.

## Version Management

The version number is defined in `snac/__init__.py` and extracted by the setup script:

```python
for line in open("snac/__init__.py"):
    line = line.strip()
    if "__version__" in line:
        context = {}
        exec(line, context)
        VERSION = context["__version__"]
```

When preparing a new release:
1. Update the version in `__init__.py`
2. Create a new release on GitHub
3. The automated workflow will build and publish the package

Sources: [setup.py:6-11]()