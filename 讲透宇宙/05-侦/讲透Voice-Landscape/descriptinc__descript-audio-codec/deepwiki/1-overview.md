<!-- source: DeepWiki mcp.deepwiki.com · repo descriptinc/descript-audio-codec · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/comparsion_stats.png](assets/comparsion_stats.png)
- [assets/objective_comparisons.png](assets/objective_comparisons.png)

</details>



This document provides a comprehensive introduction to the Descript Audio Codec (DAC), a high-fidelity neural audio codec designed for efficient audio compression. It explains the system's purpose, architecture, capabilities, and components. For detailed installation instructions, see [Installation](#2), and for usage guidance, see [Usage Guide](#3).

## Purpose and Scope

The Descript Audio Codec (DAC) is a neural audio compression system that achieves exceptional compression ratios while maintaining high audio fidelity. DAC can compress 44.1 kHz audio to a bitrate as low as 8 kbps (approximately 90x compression) with minimal artifacts. Unlike domain-specific codecs, DAC works universally across speech, music, environmental sounds, and other audio domains.

Sources: [README.md:3-15]()

## Key Features and Capabilities

- **High Compression Ratio**: Approximately 90x compression for high-quality audio
- **High Fidelity**: Maintains exceptional audio quality even at low bitrates
- **Universal Application**: Works across all audio domains (speech, environment, music)
- **Multiple Sample Rates**: Supports 16 kHz, 24 kHz, and 44.1 kHz sample rates
- **Flexible Bitrates**: Configurable from 8 kbps to 16 kbps
- **Multiple Interfaces**: Command-line, Python API, and Docker support
- **Open Source Implementation**: MIT-licensed code and model weights

Sources: [README.md:12-15](), [README.md:34-36]()

## System Architecture

### High-Level Architecture

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command-Line Interface"]
        API["Python API"]
        Docker["Docker Container"]
    end

    subgraph "Core Components"
        ModelClass["DAC Class"]
        Encoder["EncoderModule"]
        VQ["ResidualVectorQuantize"]
        Decoder["DecoderModule"]
        DACFile["DACFile Format"]
    end

    subgraph "Supporting Components"
        ModelLoader["Model Loading/Download"]
        Preprocessor["Audio Preprocessing"]
    end

    CLI --> ModelLoader
    API --> ModelLoader
    Docker --> ModelLoader
    
    ModelLoader --> ModelClass
    ModelClass --> Encoder
    ModelClass --> Preprocessor
    Encoder --> VQ
    VQ --> Decoder
    ModelClass --> DACFile
    
    classDef default fill:none,stroke:#333,stroke-width:1px;
```

Sources: [README.md:21-105]()

### Data Flow Diagram

```mermaid
flowchart LR
    Input["Audio Input\n(.wav)"] --> Preprocess["preprocess()"]
    Preprocess --> Encode["encode()"]
    Encode --> Compressed["DACFile\n(.dac)"]
    Compressed --> Decode["decode()"]
    Decode --> Output["Reconstructed\nAudio Output\n(.wav)"]
    
    subgraph "Encoding Pipeline"
        PreprocessFunction["preprocess()\nSample Rate Conversion"]
        EncoderFunction["encode()\nEncoder Neural Network"]
        CompressFunction["compress()\nVector Quantization"]
        
        PreprocessFunction --> EncoderFunction
        EncoderFunction --> CompressFunction
    end
    
    subgraph "Decoding Pipeline"
        DecompressFunction["decompress()"]
        DecodeFunction["decode()\nDecoder Neural Network"]
        
        DecompressFunction --> DecodeFunction
    end
    
    classDef default fill:none,stroke:#333,stroke-width:1px;
```

Sources: [README.md:84-104]()

## Core Components

### DAC Class

The `DAC` class is the main entry point for interacting with the audio codec. It encapsulates the encoder, vector quantizer, and decoder modules, and provides methods for compressing and decompressing audio.

```mermaid
classDiagram
    class DAC {
        +EncoderModule encoder
        +ResidualVectorQuantize quantizer
        +DecoderModule decoder
        +preprocess(audio_data, sample_rate)
        +encode(x)
        +decode(z)
        +compress(signal)
        +decompress(dacfile)
        +load(model_path)
    }
    
    DAC --> EncoderModule
    DAC --> ResidualVectorQuantize
    DAC --> DecoderModule
    DAC ..> DACFile
    
    class EncoderModule {
        +forward(x)
    }
    
    class ResidualVectorQuantize {
        +codebooks
        +forward(x)
    }
    
    class DecoderModule {
        +forward(z)
    }
    
    class DACFile {
        +codes
        +sample_rate
        +channels
        +save(path)
        +load(path)
    }
```

Sources: [README.md:76-104]()

### Vector Quantization System

The Vector Quantization system is a critical component that converts continuous audio features into discrete codes, enabling high compression rates.

```mermaid
graph TD
    subgraph "ResidualVectorQuantize"
        Input["Encoder Output\n[B x D x T]"] --> RVQ["Residual Vector Quantize"]
        RVQ --> Codebooks["Multiple Codebooks\n(8-32 depending on model)"]
        Codebooks --> Indices["Codebook Indices\n[B x N x T]"]
        Indices --> Compressed["Compressed Representation"]
    end
    
    subgraph "DACFile Format"
        Compressed --> DACFile["DACFile\n- codes\n- sample_rate\n- channels"]
        DACFile --> Storage["Storage (.dac file)"]
        Storage --> Decompression["decompress()"]
        Decompression --> Reconstruction["Audio Reconstruction"]
    end
    
    classDef default fill:none,stroke:#333,stroke-width:1px;
```

Sources: [README.md:97-98]()

## Model Configurations

DAC offers multiple model configurations to address different use cases, balancing compression ratio, audio quality, and supported sample rates.

```mermaid
graph LR
    subgraph "Model Configurations"
        M1["16kHz Model\n- Lower quality\n- 8kbps bitrate"]
        M2["24kHz Model\n- Medium quality\n- 8kbps bitrate"]
        M3["44.1kHz Model\n- High quality\n- 8kbps bitrate"]
        M4["44.1kHz Model\n- Highest quality\n- 16kbps bitrate"]
    end
    
    Download["download()"] --> |"--model_type 16khz"| M1
    Download --> |"--model_type 24khz"| M2
    Download --> |"--model_type 44khz"| M3
    Download --> |"--model_type 44khz_16kbps"| M4
    
    classDef default fill:none,stroke:#333,stroke-width:1px;
```

Sources: [README.md:34-42]()

## Usage Interfaces

DAC provides multiple interfaces to accommodate different usage scenarios:

### Command-Line Interface

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command-Line Interface"
    participant Model as "DAC Model"
    participant FS as "File System"
    
    User->>CLI: python -m dac encode input.wav
    CLI->>Model: Load model
    Note over Model: Downloads model if needed
    CLI->>FS: Read input.wav
    CLI->>Model: Compress audio
    Model-->>CLI: Compressed data
    CLI->>FS: Write output.dac
    
    User->>CLI: python -m dac decode output.dac
    CLI->>Model: Load model
    CLI->>FS: Read output.dac
    CLI->>Model: Decompress audio
    Model-->>CLI: Reconstructed audio
    CLI->>FS: Write reconstructed.wav
```

Sources: [README.md:46-64]()

### Python API

The Python API provides programmatic access to DAC functionality:

```
import dac
from audiotools import AudioSignal

# Download and load a model
model_path = dac.utils.download(model_type="44khz")
model = dac.DAC.load(model_path)

# Compress audio
signal = AudioSignal('input.wav')
compressed = model.compress(signal)
compressed.save("compressed.dac")

# Decompress audio
compressed = dac.DACFile.load("compressed.dac")
reconstructed = model.decompress(compressed)
reconstructed.write('output.wav')
```

Sources: [README.md:66-105]()

## Installation Options

DAC can be installed and used in multiple ways:

| Method | Command | Notes |
|--------|---------|-------|
| PyPI | `pip install descript-audio-codec` | Simplest method for most users |
| GitHub | `pip install git+https://github.com/descriptinc/descript-audio-codec` | Latest development version |
| Docker | `docker build -t dac .` | Containerized usage, includes pre-cached model |

Sources: [README.md:23-31](), [README.md:107-131]()

## Research Background

DAC is based on the research paper "High-Fidelity Audio Compression with Improved RVQGAN". It improves upon prior neural audio codecs like EnCodec and SoundStream, achieving higher compression ratios while maintaining audio quality.

| Codec | Sample Rate | Bitrate | Compression Factor |
|-------|-------------|---------|-------------------|
| DAC | 44.1 kHz | 8 kbps | ~90x |
| EnCodec | 48 kHz | 24 kbps | ~32x |
| SoundStream | 24 kHz | 6 kbps | ~64x |

Sources: [README.md:3-8](), [README.md:17-18]()

For detailed instructions on installation, refer to [Installation](#2). For comprehensive usage examples, see [Usage Guide](#3). For technical details on the encoding and decoding processes, refer to [Encoding Process](#4.1) and [Decoding Process](#4.2).

---

