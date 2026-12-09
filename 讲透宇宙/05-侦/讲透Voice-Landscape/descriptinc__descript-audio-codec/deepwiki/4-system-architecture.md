<!-- source: DeepWiki mcp.deepwiki.com · repo descriptinc/descript-audio-codec · page 4 System Architecture · fetched 2026-12-09 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dac/__init__.py](dac/__init__.py)
- [dac/model/__init__.py](dac/model/__init__.py)

</details>



This document provides a high-level overview of the Descript Audio Codec (DAC) system architecture. It explains the core components and their relationships, demonstrating how they work together to achieve high-fidelity audio compression. For detailed information about specific components, please refer to:
- [Encoding Process](#4.1)
- [Decoding Process](#4.2)
- [Vector Quantization](#4.3)
- [DACFile Format](#4.4)
- [Model Configurations](#4.5)

## Overview

The Descript Audio Codec is a neural audio codec designed to compress high-quality audio (up to 44.1 kHz) to a low bitrate (8 kbps), achieving approximately 90x compression while maintaining audio fidelity. The system works across various audio domains including speech, environment sounds, and music.

```mermaid
graph TD
    subgraph "Core Components"
        direction TB
        DAC["DAC Model"]
        Encoder["Encoder"]
        VQ["Vector Quantization"]
        Decoder["Decoder"]
    end

    subgraph "Input/Output"
        direction TB
        Audio["Audio Input"]
        DACFile["DACFile"]
        ReconAudio["Reconstructed Audio"]
    end

    subgraph "Interfaces"
        direction TB
        CLI["Command-Line Interface"]
        API["Python API"]
    end

    Audio --> |"preprocess()"| Encoder
    Encoder --> |"encode()"| VQ
    VQ --> |"Quantized Codes"| DACFile
    VQ --> |"Latent Representation"| Decoder
    Decoder --> |"decode()"| ReconAudio
    
    CLI --> |"compress()/decompress()"| DAC
    API --> |"compress()/decompress()"| DAC
    
    DAC --> Encoder
    DAC --> Decoder
    DAC --> VQ
```

Sources: [README.md:12-15](), [dac/__init__.py:12-16](), [dac/model/__init__.py:1-4]()

## Core Components

### DAC Model

The central component of the system is the DAC model, which integrates the encoder, vector quantization, and decoder into a unified architecture. The model is implemented as the `DAC` class which provides high-level functions for audio compression and decompression.

```mermaid
classDiagram
    class DAC {
        +encode(x)
        +decode(z)
        +compress(signal)
        +decompress(dacfile)
        +preprocess(audio, sample_rate)
        +load(model_path)
    }
    
    class CodecMixin {
        +compress(signal)
        +decompress(dacfile)
    }
    
    class DACFile {
        +codes
        +sample_rate
        +model_hash
        +save(path)
        +load(path)
    }
    
    CodecMixin <|-- DAC
    DAC ..> DACFile : creates/consumes
```

Sources: [dac/model/__init__.py:1-4](), [README.md:67-105]()

### Encoder-Decoder Architecture

The encoder transforms the input audio into a latent representation, while the decoder reconstructs the audio from this latent space. These components are neural networks designed to extract and reconstruct audio features efficiently.

```mermaid
graph LR
    subgraph "Encoder-Decoder Pipeline"
        direction LR
        Audio["Audio Input\n[B x C x T]"] --> Preprocess["Preprocess\n(Resampling)"]
        Preprocess --> Encoder["Encoder Network"]
        Encoder --> Latents["Latent Representation\n[B x D x T]"]
        Latents --> VQ["Vector Quantization"]
        VQ --> Indices["Quantized Indices\n[B x N x T]"]
        VQ --> QuantizedLatents["Quantized Latents\n[B x D x T]"]
        QuantizedLatents --> Decoder["Decoder Network"]
        Decoder --> PostProcess["Postprocess\n(Resampling)"]
        PostProcess --> Output["Reconstructed Audio\n[B x C x T]"]
    end
```

Sources: [README.md:84-85](), [README.md:87-88]()

### Vector Quantization System

A key component of DAC is its Residual Vector Quantization (RVQGAN) system. The vector quantization converts continuous latent representations into discrete codes that can be efficiently stored. DAC uses a residual approach with multiple codebooks to achieve high compression while maintaining quality.

```mermaid
graph TD
    subgraph "Residual Vector Quantize System"
        direction TB
        Input["Encoder Output\n[B x D x T]"] --> RVQ["Residual Vector Quantize"]
        RVQ --> Codebooks["Multiple Codebooks\n(9-32 depending on model)"]
        Codebooks --> Indices["Codebook Indices\n[B x N x T]"]
        Indices --> Storage["Compressed Storage\n(.dac file)"]
    end
```

Sources: [README.md:1-5]()

### DACFile Format

The `DACFile` class encapsulates the compressed audio representation, storing the quantized codes along with metadata like sample rate and model information. This format enables efficient storage and transmission of compressed audio.

```mermaid
graph TD
    subgraph "DACFile Structure"
        direction TB
        DACFile["DACFile Class"] --> Codes["Quantized Codes"]
        DACFile --> SampleRate["Sample Rate"]
        DACFile --> ModelHash["Model Hash"]
        DACFile --> Save["save() method"]
        DACFile --> Load["load() method"]
    end
```

Sources: [README.md:97-98](), [dac/model/__init__.py:2]()

## Data Flow

The complete data flow through the DAC system involves preprocessing, encoding, quantization, storage, dequantization, decoding, and postprocessing.

```mermaid
flowchart LR
    Input["Audio Input\n(.wav)"] --> Preprocessing["Preprocessing\n(Resampling)"]
    Preprocessing --> Encoding["Encoding\nNeural Network"]
    Encoding --> Quantization["Vector Quantization"]
    Quantization --> Storage["DACFile Storage\n(.dac)"]
    Storage --> Dequantization["Dequantization"]
    Dequantization --> Decoding["Decoding\nNeural Network"]
    Decoding --> Postprocessing["Postprocessing\n(Resampling)"]
    Postprocessing --> Output["Reconstructed Audio\n(.wav)"]
    
    subgraph "DAC.compress()"
        Preprocessing
        Encoding
        Quantization
    end
    
    subgraph "DAC.decompress()"
        Dequantization
        Decoding
        Postprocessing
    end
```

Sources: [README.md:84-88](), [README.md:94-101]()

## API Integration

DAC provides both a command-line interface and a Python API for integrating with applications. These interfaces expose high-level functions for compressing and decompressing audio.

```mermaid
sequenceDiagram
    participant User
    participant CLI as Command Line Interface
    participant API as Python API
    participant Model as DAC Model
    participant FS as File System
    
    alt Command Line Usage
        User->>CLI: python -m dac encode input.wav
        CLI->>FS: Read input.wav
        CLI->>Model: compress(signal)
        Model->>FS: Write output.dac
        
        User->>CLI: python -m dac decode output.dac
        CLI->>FS: Read output.dac
        CLI->>Model: decompress(dacfile)
        Model->>FS: Write reconstructed.wav
    else Python API Usage
        User->>API: model = dac.DAC.load(model_path)
        User->>API: x = model.compress(signal)
        API->>Model: preprocess, encode
        User->>API: x.save("compressed.dac")
        
        User->>API: x = dac.DACFile.load("compressed.dac")
        User->>API: y = model.decompress(x)
        API->>Model: decode
        User->>API: y.write('output.wav')
    end
```

Sources: [README.md:46-65](), [README.md:67-105]()

## Model Configurations

DAC supports multiple model configurations for different sample rates and bitrates, each offering different trade-offs between compression ratio and audio quality.

| Model Type | Sample Rate | Codebooks | Bitrate | Compression Factor |
|------------|-------------|-----------|---------|-------------------|
| 16kHz      | 16 kHz      | 12        | 8 kbps  | High              |
| 24kHz      | 24 kHz      | 32        | 8 kbps  | Medium            |
| 44.1kHz    | 44.1 kHz    | 9         | 8 kbps  | ~90x              |
| 44.1kHz    | 44.1 kHz    | 18        | 16 kbps | ~45x              |

```mermaid
graph LR
    subgraph "Model Configuration Selection"
        direction TB
        Download["dac.utils.download()"] --> ModelType["model_type parameter"]
        ModelType --> M16["16khz"]
        ModelType --> M24["24khz"]
        ModelType --> M44["44khz (default)"]
        M16 & M24 & M44 --> Load["DAC.load(model_path)"]
    end
```

Sources: [README.md:33-42](), [README.md:72-73]()

## System Dependencies and Integration

DAC integrates with the AudioTools library for audio processing and provides built-in model download and caching capabilities.

```mermaid
graph TD
    subgraph "System Dependencies"
        direction TB
        DAC["DAC Package"] --> AudioTools["AudioTools Library"]
        DAC --> Torch["PyTorch"]
        DAC --> Einops["einops"]
    end
    
    subgraph "Deployment Options"
        direction TB
        PIP["pip install"] --> LocalDev["Local Development"]
        Docker["Docker Container"] --> Containerized["Containerized Deployment"]
    end
    
    LocalDev --> CPU["CPU Runtime"]
    LocalDev --> GPU["GPU/CUDA Runtime"]
    Containerized --> CPU
    Containerized --> GPU
```

Sources: [dac/__init__.py:6-9](), [README.md:23-31](), [README.md:107-131]()

## Code Organization

The DAC codebase is organized into several modules:

- `dac/model`: Contains core model classes (DAC, DACFile)
- `dac/nn`: Neural network components
- `dac/utils`: Utility functions including model downloading

The high-level interfaces are exposed through the main `dac` package, while implementation details are contained in submodules.

Sources: [dac/__init__.py:12-16](), [dac/model/__init__.py:1-4]()

---

