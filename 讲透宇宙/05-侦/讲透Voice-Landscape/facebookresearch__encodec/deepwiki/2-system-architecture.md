<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/encodec · page 2 System Architecture · fetched 2026-12-09 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [architecture.png](architecture.png)
- [encodec/__init__.py](encodec/__init__.py)

</details>



This document describes the overall architecture of the EnCodec neural audio codec, explaining its encoder-decoder structure, quantization approach, and the relationships between components. For information about specific models and their capabilities, see [Models](#2.1). For details on the compression algorithm, see [Compression Algorithm](#2.2).

EnCodec is a high-fidelity neural audio codec designed to compress and decompress audio at various bandwidth settings while maintaining excellent audio quality. The system uses neural networks to transform audio into a compact, discrete representation that can be efficiently stored or transmitted.

## High-Level Architecture

The EnCodec system consists of several core components that work together to provide high-quality audio compression and decompression capabilities.

```mermaid
flowchart TD
    A["Audio Input"] --> B["EncodecModel"]
    
    subgraph "EncodecModel"
        B --> C["Encoder (ConvolutionalLSTM)"]
        C --> D["Residual Vector Quantization (RVQ)"]
        D --> E["Decoder (ConvolutionalLSTM)"]
        F["MS-STFT Discriminator"] -.-> E
        G["Balancer"] -.-> F
    end
    
    B --> H["Audio Output"]
    
    I["Bandwidth Selection"] --> D
    J["Optional Language Model"] -.-> D
```

EnCodec's architecture follows an encoder-quantizer-decoder pattern, with additional components for quality enhancement during training. The system operates on raw audio waveforms and produces compressed audio at various bitrates.

Sources: [README.md:16-22](), [encodec/__init__.py:8-13]()

## Core Components

### Encoder-Decoder Framework

EnCodec uses a neural encoder-decoder framework to process audio signals:

```mermaid
flowchart LR
    A["Raw Audio Waveform"] --> B["Encoder Network"]
    B --> C["Latent Representation"]
    C --> D["RVQ Quantization"]
    D --> E["Quantized Representation"]
    E --> F["Decoder Network"]
    F --> G["Reconstructed Audio"]
```

1. **Encoder**: Transforms the raw audio waveform into a continuous latent representation using convolutional and LSTM layers
2. **Residual Vector Quantization (RVQ)**: Converts the continuous representation into a discrete form by mapping to codebook entries
3. **Decoder**: Reconstructs the audio from the quantized representation using an architecture mirroring the encoder

This structure allows for efficient compression while preserving audio quality through neural reconstruction.

Sources: [README.md:16-22](), [README.md:166-168]()

### Residual Vector Quantization (RVQ)

The RVQ component is central to EnCodec's compression capability:

```mermaid
flowchart TD
    A["Encoder Output"] --> B["RVQ Layer"]
    
    subgraph "Residual Vector Quantization"
        B --> C["Codebook Selection"]
        C --> D{"Bandwidth Target"}
        D -->|"1.5 kbps"| E["2 Codebooks"]
        D -->|"3 kbps"| F["4 Codebooks"]
        D -->|"6 kbps"| G["8 Codebooks"]
        D -->|"12 kbps"| H["16 Codebooks"]
        D -->|"24 kbps"| I["32 Codebooks"]
    end
    
    B --> J["Quantized Codes"]
    J --> K["Decoder Input"]
```

RVQ works by iteratively quantizing the latent representation and its residuals:
1. The latent vector is quantized using the first codebook
2. The quantization error (residual) is calculated
3. The residual is quantized using the next codebook
4. This process repeats for the number of codebooks determined by the target bandwidth

The number of codebooks used directly impacts the compression rate and audio quality:
- 1.5 kbps: 2 codebooks
- 3 kbps: 4 codebooks
- 6 kbps: 8 codebooks
- 12 kbps: 16 codebooks
- 24 kbps: 32 codebooks

Note that for the 48 kHz model, the number of codebooks is halved compared to the 24 kHz model due to the doubled frame rate.

Sources: [README.md:6-13](), [README.md:166-172]()

### MS-STFT Discriminator

The MS-STFT (Multi-Scale Short-Time Fourier Transform) discriminator is a quality enhancement component used during training:

```mermaid
flowchart LR
    A["Reconstructed Audio"] --> B["MS-STFT Discriminator"]
    C["Original Audio"] --> B
    B --> D["Spectral Loss"]
    D --> E["Model Training"]
```

This discriminator evaluates the spectral characteristics of the reconstructed audio against the original, helping the model learn to preserve important perceptual audio features.

Sources: [README.md:15]()

### Balancer

The balancer component improves training stability by managing the balance between different training objectives:

```mermaid
flowchart TD
    A["Training Objectives"] --> B["Balancer"]
    B --> C["Weighted Loss"]
    C --> D["Model Update"]
```

The balancer dynamically adjusts the weights of different loss components during training to ensure stable convergence and optimal audio quality.

Sources: [README.md:15]()

## Model Variants

EnCodec provides two pre-trained model variants:

```mermaid
flowchart TD
    A["EnCodec Models"] --> B["24kHz Causal Model"]
    A --> C["48kHz Non-causal Model"]
    
    B --> D["Mono Audio"]
    B --> E["Full Signal Processing"]
    B --> F["Supports 1.5-24 kbps"]
    
    C --> G["Stereo Audio"]
    C --> H["1s Chunks with 1% Overlap"]
    C --> I["Supports 3-24 kbps"]
```

1. **24kHz Causal Model**:
   - Processes monophonic audio at 24 kHz
   - Uses a causal architecture suitable for real-time applications
   - Supports all bandwidth targets (1.5, 3, 6, 12, 24 kbps)

2. **48kHz Non-causal Model**:
   - Processes stereophonic audio at 48 kHz
   - Uses a non-causal architecture (looks at future frames)
   - Processes audio in 1-second chunks with 1% overlap
   - Supports 3, 6, 12, and 24 kbps
   - Includes audio scale normalization

The choice between models depends on the audio quality requirements, stereo vs. mono needs, and latency constraints of the application.

Sources: [README.md:6-13](), [README.md:186-188]()

## Audio Processing Flow

### Compression Flow

The audio compression process in EnCodec follows these steps:

```mermaid
flowchart LR
    A["Input Audio"] --> B["Audio Preprocessing"]
    B --> C["EncodecModel.encode()"]
    C --> D["RVQ Quantization"]
    D --> E["Discrete Codes"]
    
    F["Target Bandwidth"] --> D
    
    subgraph "Optional"
        G["Language Model"] --> H["Entropy Coding"]
        E --> H
        H --> I["Compressed File"]
    end
    
    E --> J["Storage/Transmission"]
```

1. Audio is preprocessed (resampled, channel conversion if needed)
2. The encoder transforms the audio into a latent representation
3. RVQ quantizes the representation based on the target bandwidth
4. The resulting discrete codes can be stored or transmitted
5. Optionally, a language model with entropy coding can further compress the representation

Sources: [README.md:100-112](), [README.md:119-135]()

### Decompression Flow

The decompression process reverses the compression steps:

```mermaid
flowchart LR
    A["Compressed Codes"] --> B["Entropy Decoding (Optional)"]
    B --> C["EncodecModel.decode()"]
    C --> D["Decoder Network"]
    D --> E["Reconstructed Audio"]
```

1. If entropy coding was used, the compressed data is first decoded
2. The discrete codes are fed to the decoder
3. The decoder reconstructs the audio waveform
4. The output is the reconstructed audio at the original sample rate and channel configuration

Sources: [README.md:137-144](), [README.md:146-152]()

## Code Organization

The EnCodec package is organized into several modules:

```mermaid
graph TD
    A["encodec Package"] --> B["encodec.model"]
    A --> C["encodec.modules"]
    A --> D["encodec.quantization"]
    A --> E["encodec.msstftd"]
    A --> F["encodec.balancer"]
    A --> G["encodec.compress"]
    
    B --> H["EncodecModel class"]
    C --> I["Neural Network Modules"]
    D --> J["RVQ Implementation"]
    E --> K["MS-STFT Discriminator"]
    F --> L["Balancer Implementation"]
    G --> M["compress/decompress functions"]
```

Key modules and their roles:
- `encodec.model`: Contains the main `EncodecModel` class that implements the neural codec
- `encodec.modules`: Neural network modules used in the encoder and decoder
- `encodec.quantization`: Implementation of the Residual Vector Quantization
- `encodec.msstftd`: The MS-STFT discriminator for quality enhancement
- `encodec.balancer`: The balancer component for training stability
- `encodec.compress`: High-level functions for compressing and decompressing audio

This modular organization allows for easy experimentation and improvement of individual components while maintaining the overall system architecture.

Sources: [encodec/__init__.py:8-13](), [README.md:156-183]()

## Integration Points

EnCodec provides multiple interfaces for different use cases:

```mermaid
flowchart TD
    A["EnCodec System"] --> B["Command Line Interface"]
    A --> C["Python API"]
    A --> D["Hugging Face Transformers"]
    
    B --> E["encodec command"]
    C --> F["compress() and decompress()"]
    C --> G["EncodecModel class"]
    D --> H["EncodecModel.from_pretrained()"]
```

1. **Command Line Interface**: Provides a simple way to compress and decompress audio files
2. **Python API**: Offers programmatic access to EnCodec's functionality
3. **Hugging Face Transformers**: Enables integration with the Hugging Face ecosystem

These interfaces make EnCodec accessible to various user groups, from command-line users to machine learning researchers.

Sources: [README.md:100-112](), [README.md:36-80]()

---

