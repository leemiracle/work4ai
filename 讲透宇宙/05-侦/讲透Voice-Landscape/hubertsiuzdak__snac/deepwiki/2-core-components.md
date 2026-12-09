<!-- source: DeepWiki mcp.deepwiki.com · repo hubertsiuzdak/snac · page 2 Core Components · fetched 2026-12-09 -->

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

