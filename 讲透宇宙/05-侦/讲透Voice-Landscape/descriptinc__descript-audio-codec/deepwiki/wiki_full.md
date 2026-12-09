# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Dockerfile.dev](Dockerfile.dev)
- [README.md](README.md)
- [conf/final/44khz-16kbps.yml](conf/final/44khz-16kbps.yml)
- [setup.py](setup.py)

</details>



This page explains how to install the Descript Audio Codec (DAC) package on your system. DAC can be installed through multiple methods, including pip, direct GitHub installation, and Docker. For information about how to use DAC after installation, see [Usage Guide](#3).

## Installation Methods Overview

```mermaid
flowchart TD
    Developer["Developer or User"] --> |"Standard\nInstallation"| StandardOptions["Installation Options"]
    Developer --> |"Development\nEnvironment"| DevOptions["Development Installation"]
    
    StandardOptions --> PIP["pip install\ndescript-audio-codec"]
    StandardOptions --> GitHub["pip install git+\nhttps://github.com/descriptinc/\ndescript-audio-codec"]
    StandardOptions --> Docker["docker build -t dac ."]
    
    DevOptions --> DevPIP["pip install -e \".[dev]\""]
    
    PIP --> Verification["Verify Installation"]
    GitHub --> Verification
    Docker --> Verification
    DevPIP --> Verification
    
    Verification --> |"import dac"| PythonImport["Python Import"]
    Verification --> |"python -m dac"| CommandLine["Command-line Usage"]
    
    subgraph "Hardware Compatibility"
        PythonImport --> CPU["CPU Mode"]
        PythonImport --> GPU["GPU Mode (CUDA)"]
        CommandLine --> CPU
        CommandLine --> GPU
    end
```

Sources: [README.md:21-43](), [setup.py:7-26]()

## Prerequisites

Before installing DAC, ensure your system meets the following requirements:

- Python 3.7 or higher
- Sufficient disk space for model weights (~100MB)
- For GPU acceleration: CUDA-compatible GPU with appropriate drivers

## Standard Installation Methods

### PIP Installation (Recommended)

The simplest way to install DAC is through pip:

```bash
pip install descript-audio-codec
```

This installs the latest stable release from PyPI.

Sources: [README.md:24-26]()

### GitHub Installation

To install the latest development version directly from GitHub:

```bash
pip install git+https://github.com/descriptinc/descript-audio-codec
```

This method is useful when you need features or fixes that haven't been released to PyPI yet.

Sources: [README.md:29-31]()

### Dependencies

When you install DAC using either pip or GitHub methods, the following dependencies will be automatically installed:

| Dependency | Purpose |
|------------|---------|
| argbind (>=0.3.7) | Command-line argument handling |
| descript-audiotools (>=0.7.2) | Audio processing utilities |
| einops | Tensor operations |
| numpy | Numerical computations |
| torch | Deep learning framework |
| torchaudio | Audio processing with PyTorch |
| tqdm | Progress bars |

Sources: [setup.py:29-37]()

## Docker Installation

DAC can also be installed and run inside a Docker container:

1. Clone the repository and navigate to its root directory
2. Build the Docker image:
   ```bash
   docker build -t dac .
   ```
3. This creates a Docker image with DAC installed and the default model weights cached

```mermaid
sequenceDiagram
    participant User as "User"
    participant Docker as "Docker Build Process"
    participant PyTorch as "PyTorch Base Image"
    participant DAC as "DAC Package"
    participant Cache as "Model Cache"
    
    User->>Docker: docker build -t dac .
    Docker->>PyTorch: Use pytorch/pytorch:2.0.1-cuda11.7-cudnn8-runtime image
    Docker->>PyTorch: Install git
    Docker->>DAC: pip install .
    Docker->>Cache: python3 -m dac download
    Docker-->>User: Image ready: dac
    
    Note over Cache: Default 44.1kHz model weights cached in /.cache/descript/dac/
```

Sources: [README.md:107-113](), [Dockerfile:1-12]()

## Development Installation

For developers who want to contribute to DAC or run tests, install with development dependencies:

```bash
pip install -e ".[dev]"
```

This installs the package in development mode (`-e`) with additional dependencies required for development and testing.

Development dependencies include:
- Testing tools: pytest, pytest-cov
- Hardware monitoring: pynvml, psutil
- Visualization: seaborn, jupyterlab, pandas
- Model conversion: onnx, onnx-simplifier
- Audio quality evaluation: pesq
- And others for specific development tasks

Sources: [README.md:138-141](), [setup.py:38-54]()

## Verifying Installation

After installation, you can verify that DAC is properly installed by running:

```bash
python -m dac --help
```

This should display the help information for the DAC command-line interface.

You can also verify installation by importing the package in Python:

```python
import dac
print(dac.__version__)  # Should display the installed version
```

### Downloading Model Weights

Model weights are automatically downloaded when you first run encoding or decoding operations. You can also explicitly download and cache the weights:

```bash
python -m dac download  # Downloads the default 44.1kHz model
```

For other model variants:

```bash
python -m dac download --model_type 44khz  # 44.1kHz model
python -m dac download --model_type 24khz  # 24kHz model
python -m dac download --model_type 16khz  # 16kHz model
```

Sources: [README.md:33-43]()

## System Integration

```mermaid
graph TD
    subgraph "DAC Installation Paths"
        PIP["pip install\ndescript-audio-codec"]
        GitHub["pip install git+\nhttps://github.com/\ndescriptinc/descript-audio-codec"]
        Docker["docker build -t dac ."]
    end
    
    subgraph "Model Weight Management"
        Download["dac.utils.download()"]
        Cache[".cache/descript/dac/"]
        
        Download --> Cache
        CLI["python -m dac download"] --> Cache
    end
    
    subgraph "Runtime Components"
        DACModel["dac.DAC class"]
        DACFile["dac.DACFile class"]
        AudioTools["AudioSignal from\ndescript-audiotools"]
        
        DACModel --> |"loads weights from"| Cache
        DACModel <--> DACFile
        DACModel <--> AudioTools
    end
    
    PIP --> DACModel
    GitHub --> DACModel
    Docker --> |"includes"| DACModel
    Docker --> |"pre-caches"| Cache
```

Sources: [README.md:66-105](), [setup.py:7-37]()

## Troubleshooting

### Common Installation Issues

1. **CUDA/GPU compatibility issues**:
   - If you encounter CUDA-related errors, ensure you have compatible CUDA drivers installed for your GPU
   - Try running with CPU-only mode if GPU acceleration is problematic

2. **Model download failures**:
   - If automatic model download fails, try the explicit download command
   - Check your internet connection and firewall settings

3. **Dependency conflicts**:
   - Consider using a virtual environment to avoid conflicts with other packages
   - If you encounter dependency errors, try updating your pip: `pip install --upgrade pip`

4. **Docker issues**:
   - For GPU support in Docker, ensure you have the NVIDIA Container Toolkit installed
   - Run Docker with GPU access: `docker run --gpus=all dac <command>`

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dac/__main__.py](dac/__main__.py)

</details>



This guide provides comprehensive instructions for using the Descript Audio Codec (DAC) system to compress and decompress audio files. DAC allows you to compress 44.1 kHz audio to a low 8 kbps bitrate, achieving approximately 90x compression while maintaining high fidelity.

For installation instructions, see [Installation](#2). For technical details about the system architecture, see [System Architecture](#4).

## Overview of Usage Options

The Descript Audio Codec can be used through three main interfaces:

```mermaid
flowchart TD
    User(["User"])
    
    subgraph "Usage Interfaces"
        CLI["Command Line Interface\npython -m dac"]
        API["Python API\nimport dac"]
        Docker["Docker Container\ndocker run dac"]
    end
    
    subgraph "Core Operations"
        Encode["encode\nCompress audio to .dac"]
        Decode["decode\nReconstruct audio from .dac"]
        Download["download\nGet model weights"]
    end
    
    User --> CLI
    User --> API
    User --> Docker
    
    CLI --> Encode
    CLI --> Decode
    CLI --> Download
    
    API --> Encode
    API --> Decode
    API --> Download
    
    Docker --> Encode
    Docker --> Decode
    Docker --> Download
```

Sources: [README.md:21-132]()

## Basic Workflow

The typical usage workflow follows these steps:

```mermaid
sequenceDiagram
    actor User
    participant System as "DAC System"
    participant Files as "File System"
    
    Note over User, Files: First-time setup
    User->>System: Download model weights
    System-->>Files: Cache weights
    
    Note over User, Files: Compression workflow
    User->>System: Encode audio file(s)
    System->>Files: Read input.wav
    System->>System: Process audio
    System->>Files: Write output.dac
    
    Note over User, Files: Decompression workflow
    User->>System: Decode compressed file(s)
    System->>Files: Read input.dac
    System->>System: Reconstruct audio
    System->>Files: Write output.wav
```

Sources: [README.md:33-64](), [dac/__main__.py:1-37]()

## Command-Line Interface

The command-line interface provides three main commands: `encode`, `decode`, and `download`.

### Downloading Models

Before encoding or decoding, you may want to explicitly download model weights (though they will be automatically downloaded on first use):

```
python -m dac download                  # downloads the default 44kHz variant
python -m dac download --model_type 44khz  # downloads the 44kHz variant
python -m dac download --model_type 24khz  # downloads the 24kHz variant
python -m dac download --model_type 16khz  # downloads the 16kHz variant
```

### Encoding Audio

To compress audio files:

```
python -m dac encode /path/to/input --output /path/to/output/codes
```

This command will create `.dac` files in the output directory with the same names as the input files. It preserves the directory structure relative to the input root.

### Decoding Audio

To reconstruct audio from compressed files:

```
python -m dac decode /path/to/output/codes --output /path/to/reconstructed_input
```

This command will create `.wav` files in the output directory with the same names as the input `.dac` files. It also preserves the directory structure.

### Getting Help

For more options with each command, use:

```
python -m dac encode --help
python -m dac decode --help
python -m dac download --help
```

Sources: [README.md:33-64](), [dac/__main__.py:1-37]()

## Python API

For programmatic use within Python applications, the DAC system provides a comprehensive API.

### Key Classes and Functions

```mermaid
classDiagram
    class DAC {
        +load(model_path)
        +to(device)
        +preprocess(audio_data, sample_rate)
        +encode(x)
        +decode(z)
        +compress(signal)
        +decompress(dacfile)
    }
    
    class DACFile {
        +save(path)
        +load(path)
    }
    
    class AudioSignal {
        +to(device)
        +cpu()
        +write(path)
    }
    
    DAC --> DACFile : creates/consumes
    DAC --> AudioSignal : processes
```

### Basic Usage Example

Here's a typical workflow for using the Python API:

1. Import required modules and download a model:

```python
import dac
from audiotools import AudioSignal

# Download a model
model_path = dac.utils.download(model_type="44khz")
model = dac.DAC.load(model_path)

model.to('cuda')  # Move to GPU if available
```

2. Process audio files through two different methods:

**Method 1: Direct encoding and decoding**

```python
# Load audio signal
signal = AudioSignal('input.wav')
signal.to(model.device)

# Encode audio
x = model.preprocess(signal.audio_data, signal.sample_rate)
z, codes, latents, _, _ = model.encode(x)

# Decode audio
y = model.decode(z)
```

**Method 2: Using convenience functions for longer files**

```python
# Load audio signal
signal = AudioSignal('input.wav')
signal = signal.cpu()

# Compress to DACFile
x = model.compress(signal)

# Save and load DACFile
x.save("compressed.dac")
x = dac.DACFile.load("compressed.dac")

# Decompress back to AudioSignal
y = model.decompress(x)

# Write to file
y.write('output.wav')
```

Sources: [README.md:66-105]()

## Docker Usage

The DAC system can also be deployed using Docker, which provides a consistent runtime environment.

### Building the Docker Image

```
docker build -t dac .
```

### Running Commands with Docker

For CPU operation:
```
docker run dac <command>
```

For GPU operation:
```
docker run --gpus=all dac <command>
```

Where `<command>` is one of the CLI commands described earlier. For example:

```
docker run --gpus=all dac python3 -m dac encode /path/to/input --output /path/to/output
```

Note: When using Docker, you'll need to mount volumes to access your local files:

```
docker run --gpus=all -v /local/path:/container/path dac python3 -m dac encode /container/path/input --output /container/path/output
```

Sources: [README.md:107-132]()

## File Processing Workflow

The following diagram illustrates the complete workflow for processing audio through the DAC system:

```mermaid
graph TD
    subgraph "Encoding Process"
        AudioIn["Input Audio\n(.wav)"] --> Preprocess["model.preprocess()\nSample Rate Conversion"]
        Preprocess --> EncoderFn["model.encode()\nNeural Encoding"]
        EncoderFn --> VQ["Vector Quantization"]
        VQ --> CompressedData["Compressed Data\n(DACFile object)"]
        CompressedData --> SaveDAC["x.save()\nSave .dac file"]
    end
    
    subgraph "Decoding Process"
        LoadDAC["DACFile.load()\nLoad .dac file"] --> DecompressedData["Compressed Data\n(DACFile object)"]
        DecompressedData --> DecoderFn["model.decompress()\nNeural Decoding"]
        DecoderFn --> Postprocess["Sample Rate Conversion"]
        Postprocess --> AudioOut["Output Audio\n(.wav)"]
    end
    
    SaveDAC -.-> LoadDAC
```

Sources: [README.md:66-105]()

## Model Configuration Options

DAC offers several model configurations for different quality and compression trade-offs:

| Model Type | Sample Rate | Codebooks | Bitrate | Use Case |
|------------|-------------|-----------|---------|----------|
| 16kHz      | 16 kHz      | 12        | 8 kbps  | Speech-focused applications |
| 24kHz      | 24 kHz      | 32        | 8 kbps  | General audio with medium quality |
| 44kHz      | 44.1 kHz    | 9         | 8 kbps  | High quality general audio (default) |
| 44kHz-16kbps | 44.1 kHz  | 18        | 16 kbps | Highest quality audio |

You can specify which model to use with the `--model_type` parameter in both the CLI and Python API:

```python
# Python API example
model_path = dac.utils.download(model_type="24khz")
```

```
# CLI example
python -m dac download --model_type 24khz
python -m dac encode --model_type 24khz /path/to/input --output /path/to/output
```

Sources: [README.md:33-42]()

## Best Practices and Tips

1. **Processing Long Files**:
   - For very long audio files, use the `compress`/`decompress` methods rather than direct `encode`/`decode` to avoid GPU memory issues.

2. **Hardware Acceleration**:
   - For faster processing, use a CUDA-capable GPU by moving the model with `model.to('cuda')`.
   - For CPU-only operation, use `model.to('cpu')`.

3. **Batch Processing**:
   - When encoding multiple files, the CLI automatically handles batching.
   - With the Python API, you can implement your own batching for multiple files.

4. **Directory Structure**:
   - The CLI preserves directory structure when processing multiple files.
   - For example, if input files are in `/input/dir1/file.wav` and `/input/dir2/file.wav`, with output set to `/output`, the resulting files will be in `/output/dir1/file.dac` and `/output/dir2/file.dac`.

5. **Performance Considerations**:
   - 44.1 kHz model provides the best quality but requires more computational resources.
   - 16 kHz model is faster but has lower audio quality.

Sources: [README.md:66-105](), [README.md:33-64]()

For more detailed information about specific components of the DAC system, please refer to:
- [Command-Line Interface](#3.1) for detailed CLI usage
- [Python API](#3.2) for comprehensive programmatic usage
- [Docker Usage](#3.3) for containerized execution
- [System Architecture](#4) for technical details about how the system works

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dac/__main__.py](dac/__main__.py)
- [dac/utils/decode.py](dac/utils/decode.py)
- [dac/utils/encode.py](dac/utils/encode.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



The Command-Line Interface (CLI) for the Descript Audio Codec (DAC) provides a straightforward way to compress audio files, decompress DAC files, and manage model weights. This document covers the usage of the CLI tools and their parameters. For programmatic usage within Python applications, see [Python API](#3.2).

## Overview

The DAC CLI enables three primary operations:
- **Encoding**: Compress audio files (like WAV) to the DAC format
- **Decoding**: Reconstruct audio from compressed DAC files
- **Downloading**: Explicitly download model weights

## Command Structure and General Usage

The DAC CLI is accessed through the main module using Python:

```
python -m dac <command> [arguments]
```

Where `<command>` is one of: `encode`, `decode`, or `download`.

### CLI Architecture

```mermaid
flowchart TD
    subgraph "CLI Entry Point"
        Main["dac/__main__.py\nMain entry point"]
    end
    
    subgraph "Command Implementations"
        Encode["dac/utils/encode.py\nEncode implementation"]
        Decode["dac/utils/decode.py\nDecode implementation"]
        Download["dac/utils/__init__.py\nDownload implementation"]
    end
    
    subgraph "Core Functionality"
        Model["DAC Model\nEncoding/Decoding Engine"]
    end
    
    User(["User"]) -->|"python -m dac encode input.wav"| Main
    User -->|"python -m dac decode file.dac"| Main
    User -->|"python -m dac download"| Main
    
    Main -->|"calls"| Encode
    Main -->|"calls"| Decode
    Main -->|"calls"| Download
    
    Encode -->|"uses"| Model
    Decode -->|"uses"| Model
    Download -->|"manages"| Model
```

Sources: [dac/__main__.py:1-37](), [dac/utils/encode.py:1-95](), [dac/utils/decode.py:1-96]()

## Command: encode

The `encode` command compresses audio files to the DAC format (.dac extension).

### Parameters

| Parameter | Description | Default | Required |
|-----------|-------------|---------|----------|
| `input` | Path to input audio file or directory | - | Yes |
| `output` | Path to output directory | "" (same as input) | No |
| `weights_path` | Path to model weights file | "" (auto-download) | No |
| `model_tag` | Model tag to use | "latest" | No |
| `model_bitrate` | Model bitrate ("8kbps" or "16kbps") | "8kbps" | No |
| `n_quantizers` | Number of quantizers to use | None (all) | No |
| `device` | Computation device | "cuda" | No |
| `model_type` | Model type ("44khz", "24khz", "16khz") | "44khz" | No |
| `win_duration` | Window duration for processing in seconds | 5.0 | No |
| `verbose` | Show detailed progress | False | No |

### Examples

Basic usage:
```
python -m dac encode recording.wav
```

Specify output directory and model type:
```
python -m dac encode music_folder --output compressed_music --model_type 44khz
```

Use a specific number of quantizers for higher compression:
```
python -m dac encode voice.wav --n_quantizers 3
```

### Encode Process Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as dac/__main__.py
    participant Encoder as dac/utils/encode.py
    participant Model as DAC Model
    participant FS as File System
    
    User->>CLI: python -m dac encode input.wav
    CLI->>Encoder: call encode() function
    Encoder->>Model: load_model(model_type, model_bitrate)
    Note over Model: Downloads weights if needed
    Encoder->>FS: Find audio files in input path
    loop For each audio file
        Encoder->>FS: Load audio file
        Encoder->>Model: compress(signal, win_duration)
        Model-->>Encoder: Return DAC artifact
        Encoder->>FS: Save .dac file to output path
    end
```

Sources: [dac/utils/encode.py:16-88](), [dac/__main__.py:11-28]()

## Command: decode

The `decode` command reconstructs audio files from DAC compressed files.

### Parameters

| Parameter | Description | Default | Required |
|-----------|-------------|---------|----------|
| `input` | Path to input .dac file or directory | - | Yes |
| `output` | Path to output directory | "" (same as input) | No |
| `weights_path` | Path to model weights file | "" (auto-download) | No |
| `model_tag` | Model tag to use | "latest" | No |
| `model_bitrate` | Model bitrate ("8kbps" or "16kbps") | "8kbps" | No |
| `device` | Computation device | "cuda" | No |
| `model_type` | Model type ("44khz", "24khz", "16khz") | "44khz" | No |
| `verbose` | Show detailed progress | False | No |

### Examples

Basic usage:
```
python -m dac decode recording.dac
```

Decode all files in a directory:
```
python -m dac decode compressed_folder --output reconstructed_audio
```

Use CPU instead of GPU:
```
python -m dac decode file.dac --device cpu
```

### Decode Process Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as dac/__main__.py
    participant Decoder as dac/utils/decode.py
    participant Model as DAC Model
    participant FS as File System
    
    User->>CLI: python -m dac decode input.dac
    CLI->>Decoder: call decode() function
    Decoder->>Model: load_model(model_type, model_bitrate)
    Note over Model: Downloads weights if needed
    Decoder->>FS: Find .dac files in input path
    loop For each .dac file
        Decoder->>FS: Load .dac file
        Decoder->>Model: decompress(artifact)
        Model-->>Decoder: Return reconstructed audio
        Decoder->>FS: Save .wav file to output path
    end
```

Sources: [dac/utils/decode.py:16-89](), [dac/__main__.py:11-28]()

## Command: download

The `download` command explicitly downloads model weights without performing encoding or decoding operations.

### Usage

```
python -m dac download
```

This is useful for preemptively downloading model weights before using DAC in environments with limited or no internet connectivity.

Sources: [dac/__main__.py:11-28]()

## Batch Processing

Both the `encode` and `decode` commands support processing entire directories of files. When a directory is provided as input, the CLI:

1. Finds all relevant files (audio files for encoding, .dac files for decoding)
2. Preserves the directory structure in the output
3. Processes each file with a progress bar

### Directory Structure Handling

```mermaid
graph TD
    subgraph "Input Directory"
        A["input/"]
        A --> B["song1.wav"]
        A --> C["folder/"]
        C --> D["song2.wav"]
        C --> E["song3.wav"]
    end
    
    subgraph "Output Directory"
        F["output/"]
        F --> G["song1.dac"]
        F --> H["folder/"]
        H --> I["song2.dac"]
        H --> J["song3.dac"]
    end
    
    A -->|"encode"| F
```

Sources: [dac/utils/encode.py:64-88](), [dac/utils/decode.py:59-89]()

## Model Configurations

The DAC CLI supports several model configurations:

| Model Type | Sample Rate | Description |
|------------|-------------|-------------|
| 44khz | 44.1 kHz | High quality, suitable for music and general audio |
| 24khz | 24 kHz | Medium quality, balanced performance |
| 16khz | 16 kHz | Lower quality, suitable for speech |

And two bitrate options:

| Bitrate | Description |
|---------|-------------|
| 8kbps | Standard compression (~90x for 44.1kHz audio) |
| 16kbps | Higher quality, less compression (~45x for 44.1kHz audio) |

The trade-off between these configurations is audio quality versus file size/compression ratio.

Sources: [dac/utils/encode.py:44-48](), [dac/utils/decode.py:43-48]()

## Performance Considerations

- **GPU Acceleration**: By default, DAC uses CUDA if available. For CPU-only operation, use `--device cpu`.
- **Memory Usage**: Processing long audio files consumes more memory. The `win_duration` parameter (default: 5.0 seconds) controls the processing window size.
- **Quantizers**: Reducing the number of quantizers with `--n_quantizers` increases compression ratio but may reduce audio quality.

## Implementation Details

The CLI implementation uses the `argbind` library for parameter handling. Commands are mapped to functions in the corresponding utility modules:

- `encode` → `dac.utils.encode.encode()`
- `decode` → `dac.utils.decode.decode()`
- `download` → `dac.utils.download()`

The main entry point in `dac/__main__.py` dispatches the appropriate function based on the command.

Sources: [dac/__main__.py:1-37](), [dac/utils/encode.py:17-31](), [dac/utils/decode.py:16-28](), [tests/test_cli.py:1-85]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dac/__init__.py](dac/__init__.py)
- [dac/model/base.py](dac/model/base.py)
- [dac/model/dac.py](dac/model/dac.py)
- [scripts/train.py](scripts/train.py)

</details>



This page provides detailed documentation for the Descript Audio Codec (DAC) Python API, which allows programmatic access to DAC's audio compression and decompression functionality within Python applications. For information about using DAC through the command line interface, see [Command-Line Interface](#3.1).

## Overview

The DAC Python API provides a simple interface for high-fidelity audio compression and decompression, offering more flexibility than the command-line interface when integrating audio compression into Python workflows. The API enables loading pre-trained models, compressing audio files into the compact `.dac` format, and reconstructing audio from compressed files.

```mermaid
flowchart TB
    subgraph "DAC Python API"
        Import["import dac"]
        Model["DAC Model"]
        Utils["Utility Functions"]
        DACFile["DACFile Format"]
    end
    
    subgraph "Audio Processing Flow"
        direction LR
        InputAudio["AudioSignal\ninput.wav"] --> Compress["model.compress()"]
        Compress --> CompressedData["DACFile\ncompressed.dac"]
        CompressedData --> Decompress["model.decompress()"]
        Decompress --> OutputAudio["AudioSignal\noutput.wav"]
    end
    
    Import --> Model
    Import --> Utils
    Import --> DACFile
    Model --> Compress
    Model --> Decompress
    DACFile <--> CompressedData
```

Sources: [dac/__init__.py:1-17](), [dac/model/dac.py:147-196](), [dac/model/base.py:15-55]()

## Installation

You can install the DAC Python package using pip:

```
pip install descript-audio-codec
```

Alternatively, you can install directly from GitHub:

```
pip install git+https://github.com/descriptinc/descript-audio-codec
```

Sources: [README.md:23-31]()

## Core Classes and Components

The DAC Python API consists of two main classes:

1. `DAC` - The model class that performs audio encoding and decoding
2. `DACFile` - A container for compressed audio data and metadata

```mermaid
classDiagram
    class DAC {
        +sample_rate: int
        +n_codebooks: int
        +codebook_size: int
        +codec_dim: int
        +load(model_path)
        +compress(audio_signal)
        +decompress(dac_file)
        +preprocess(audio_data, sample_rate)
        +encode(audio_data, n_quantizers)
        +decode(z)
    }
    
    class DACFile {
        +codes: Tensor
        +chunk_length: int
        +original_length: int
        +input_db: float
        +channels: int
        +sample_rate: int
        +padding: bool
        +dac_version: str
        +save(path)
        +load(path)
    }
    
    DAC --> DACFile : creates/consumes
```

Sources: [dac/model/dac.py:147-196](), [dac/model/base.py:15-55]()

## Basic Usage

### Loading a Model

The DAC API supports various pre-trained models for different sample rates (16kHz, 24kHz, and 44.1kHz). You first need to download a model and load it:

```python
import dac
from audiotools import AudioSignal

# Download a model (supported types: "44khz", "24khz", "16khz")
model_path = dac.utils.download(model_type="44khz")

# Load the model
model = dac.DAC.load(model_path)

# Move to GPU if available
model.to('cuda')
```

Sources: [README.md:67-76]()

### Encoding Audio (Compression)

There are two approaches to compress audio with DAC:

#### 1. Using encode directly (for shorter files)

```python
# Load audio signal
signal = AudioSignal('input.wav')
signal.to(model.device)

# Preprocess and encode
x = model.preprocess(signal.audio_data, signal.sample_rate)
z, codes, latents, _, _ = model.encode(x)
```

#### 2. Using the compress method (recommended for longer files)

```python
# Load audio signal
signal = AudioSignal('input.wav')

# Compress audio (handles long files efficiently)
compressed_file = model.compress(signal)

# Save to disk
compressed_file.save("compressed.dac")
```

Sources: [README.md:77-98](), [dac/model/base.py:125-233]()

### Decoding Audio (Decompression)

Similarly, there are two approaches to decompress audio:

#### 1. Using decode directly (for shorter files)

```python
# Decode from z (latent representation)
y = model.decode(z)
```

#### 2. Using the decompress method (recommended for longer files)

```python
# Load compressed file
compressed_file = dac.DACFile.load("compressed.dac")

# Decompress to audio signal
output_signal = model.decompress(compressed_file)

# Write to file
output_signal.write('output.wav')
```

Sources: [README.md:99-104](), [dac/model/base.py:235-294]()

## Advanced Usage

### Working with Long Audio Files

The DAC API provides methods for efficiently processing long audio files without running out of memory:

```mermaid
flowchart TD
    Input["Audio Input"] --> Chunking["Split into chunks\n(win_duration)"]
    Chunking --> Process["Process each chunk"]
    Process --> Combine["Combine results"]
    Combine --> Output["Output"]
    
    subgraph "Compression (model.compress)"
        Preprocess["Preprocess audio"]
        Encode["Encode chunks"]
        Package["Package as DACFile"]
        
        Preprocess --> Encode
        Encode --> Package
    end
    
    subgraph "Decompression (model.decompress)"
        Load["Load DACFile"]
        Decode["Decode chunks"]
        Postprocess["Postprocess & combine"]
        
        Load --> Decode
        Decode --> Postprocess
    end
```

For long audio files, use the `compress()` and `decompress()` methods, which automatically handle chunking:

```python
# Compress a long audio file with custom window duration (in seconds)
compressed_file = model.compress(
    signal,
    win_duration=5.0,    # Process 5 seconds at a time
    verbose=True,        # Show progress
    normalize_db=-16     # Normalize audio to -16 dB
)

# Decompress with progress indicator
output_signal = model.decompress(compressed_file, verbose=True)
```

Sources: [dac/model/base.py:125-294]()

### Customizing Compression Parameters

You can customize the compression process with several parameters:

1. **Number of quantizers** - Controls the bitrate and quality tradeoff:

```python
# Use fewer quantizers for higher compression (lower quality)
z, codes, latents, _, _ = model.encode(x, n_quantizers=5)  # Default is model.n_codebooks

# For the compress method
compressed_file = model.compress(signal, n_quantizers=5)
```

2. **Normalization** - Control the loudness of the output:

```python
# Compress audio with specific loudness normalization
compressed_file = model.compress(signal, normalize_db=-16)
```

Sources: [dac/model/dac.py:209-247](), [dac/model/base.py:125-233]()

## Complete Example

Here's a complete example workflow for compressing and decompressing audio using the DAC Python API:

```python
import dac
from audiotools import AudioSignal

# Download a model
model_path = dac.utils.download(model_type="44khz")
model = dac.DAC.load(model_path)
model.to('cuda')  # Use GPU if available

# Load audio signal
signal = AudioSignal('input.wav')

# Compress the audio
compressed_file = model.compress(signal, verbose=True)

# Save to disk
compressed_file.save("compressed.dac")

# Later, load the compressed file
compressed_file = dac.DACFile.load("compressed.dac")

# Decompress back to audio
output_signal = model.decompress(compressed_file, verbose=True)

# Write to file
output_signal.write('output.wav')

# Check compression ratio
original_size = signal.signal_length * signal.num_channels * 2  # 16-bit audio
compressed_size = compressed_file.codes.numel() * 2  # 16-bit codes
ratio = original_size / compressed_size
print(f"Compression ratio: {ratio}x")
```

Sources: [README.md:67-105]()

## Technical Details

### Model Properties

The `DAC` model has several important properties:

| Property | Description |
|----------|-------------|
| `model.sample_rate` | Native sample rate of the model (16kHz, 24kHz, or 44.1kHz) |
| `model.n_codebooks` | Number of codebooks used for quantization (determines bitrate) |
| `model.latent_dim` | Dimension of the latent representation |
| `model.hop_length` | The hop length used in the model (product of encoder rates) |
| `model.delay` | The inherent delay of the model |

Sources: [dac/model/dac.py:148-196]()

### DACFile Format

The `DACFile` class contains the compressed audio data and metadata:

| Property | Description |
|----------|-------------|
| `codes` | Tensor containing the quantized codes |
| `chunk_length` | Length of each processed chunk |
| `original_length` | Original length of the audio in samples |
| `input_db` | Input loudness in dB |
| `channels` | Number of audio channels |
| `sample_rate` | Sample rate of the original audio |
| `padding` | Whether padding was used during encoding |
| `dac_version` | Version of DAC used for compression |

Sources: [dac/model/base.py:15-55]()

## Performance Considerations

- **GPU vs CPU**: The DAC model runs significantly faster on a GPU than on a CPU.
- **Memory Usage**: For long audio files, use the `compress()` and `decompress()` methods which process audio in chunks to manage memory usage.
- **Latency**: The model has an inherent processing delay that can be accessed via `model.delay`.
- **Batch Processing**: The model supports batch processing for encoding and decoding multiple audio segments simultaneously.

Sources: [dac/model/dac.py:196-296](), [dac/model/base.py:125-294]()

---

# Page: Docker Usage

# Docker Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Dockerfile.dev](Dockerfile.dev)
- [README.md](README.md)
- [conf/final/44khz-16kbps.yml](conf/final/44khz-16kbps.yml)

</details>



This document explains how to use Docker with the Descript Audio Codec (DAC) system. Docker provides a consistent, isolated environment for running DAC operations, ensuring proper dependency management across different host systems. This page covers both production usage (for audio encoding/decoding) and development setup (for training and experimentation).

For information about using DAC without Docker, see [Command-Line Interface](#3.1) and [Python API](#3.2).

## Docker Options

DAC provides two Docker configurations:

1. **Production Docker** (`Dockerfile`) - Streamlined image for encoding and decoding audio
2. **Development Docker** (`Dockerfile.dev`) - Enhanced setup for model training and development

```mermaid
graph TD
    subgraph "Docker Configurations"
        ProdDocker["Production Docker\n(Dockerfile)"]
        DevDocker["Development Docker\n(Dockerfile.dev + docker-compose)"]
    end
    
    subgraph "Production Usage"
        ProdDocker --> BuildProd["Build Image\ndocker build -t dac ."]
        BuildProd --> RunProdCPU["Run on CPU\ndocker run dac"]
        BuildProd --> RunProdGPU["Run on GPU\ndocker run --gpus=all dac"]
    end
    
    subgraph "Development Usage"
        DevDocker --> BuildDev["Build Image\ndocker compose build"]
        BuildDev --> RunDev["Run Container\ndocker compose run dev"]
        RunDev --> DevFeatures["Development Features\n- Jupyter (port 8888)\n- TensorBoard (port 6006)\n- Mounted source code"]
    end
```

Sources: [README.md:107-132](), [README.md:144-163](), [Dockerfile:1-12](), [Dockerfile.dev:1-14]()

## Production Docker Usage

### Building the Image

The production Docker image is designed for running encoding and decoding operations with pre-trained DAC models.

```bash
docker build -t dac .
```

This command builds a Docker image named "dac" using the default Dockerfile. The build process automatically caches the default 44kHz model inside the image, enabling offline usage without an internet connection.

Sources: [README.md:43](), [README.md:111-113](), [Dockerfile:10-11]()

### Running the Container

To run DAC commands in the Docker container:

#### On CPU:
```bash
docker run dac <command>
```

#### On GPU (requires NVIDIA Container Toolkit):
```bash
docker run --gpus=all dac <command>
```

Sources: [README.md:116-124]()

### Volume Mounting for Data Access

To process files on your host machine, you need to mount directories into the container:

```bash
docker run --gpus=all -v /host/path/to/audio:/data dac python3 -m dac encode /data/input.wav --output /data/output
```

This example mounts the directory `/host/path/to/audio` from your host system to `/data` inside the container, allowing the container to access your audio files.

### Example Commands

#### Encoding Audio:
```bash
docker run --gpus=all -v /path/to/audio:/audio dac python3 -m dac encode /audio/input.wav --output /audio/output
```

#### Decoding Audio:
```bash
docker run --gpus=all -v /path/to/audio:/audio dac python3 -m dac decode /audio/output/input.dac --output /audio/reconstructed
```

Sources: [README.md:127-131]()

### Production Docker Workflow

```mermaid
sequenceDiagram
    participant User
    participant Docker as "Docker Container"
    participant DAC as "DAC Model"
    participant FS as "File System"
    
    User->>Docker: docker run --gpus=all -v /path/to/audio:/audio dac python3 -m dac encode /audio/input.wav
    Note over Docker: Container starts with<br>pre-cached model
    Docker->>FS: Access input.wav via mounted volume
    Docker->>DAC: Process with DAC model
    DAC-->>Docker: Compressed data
    Docker->>FS: Write output.dac to mounted volume
    
    User->>Docker: docker run --gpus=all -v /path/to/audio:/audio dac python3 -m dac decode /audio/output.dac
    Docker->>FS: Access output.dac via mounted volume
    Docker->>DAC: Process with DAC model
    DAC-->>Docker: Reconstructed audio
    Docker->>FS: Write reconstructed.wav to mounted volume
```

Sources: [README.md:116-132](), [Dockerfile:1-12]()

## Development Docker Usage

The development Docker setup is designed for training models and experimenting with the codebase.

### Building the Development Image

```bash
docker compose build
```

This builds the development Docker image defined in `Dockerfile.dev`.

Sources: [README.md:149-151](), [Dockerfile.dev:1-14]()

### Running the Development Container

```bash
docker compose run -p 8888:8888 -p 6006:6006 dev
```

This command starts a container with:
- Current directory mounted to `/u/home/src` inside the container
- Ports forwarded for Jupyter Notebook (8888) and TensorBoard (6006)
- Default Jupyter password: `password`

Sources: [README.md:155-162]()

### Directory Mounting and Port Forwarding

| Resource | Host | Container |
|----------|------|-----------|
| Source code | Current directory | `/u/home/src` |
| Jupyter Notebook | Port 8888 | Port 8888 |
| TensorBoard | Port 6006 | Port 6006 |

### Development Environment Diagram

```mermaid
graph TD
    subgraph "Host Machine"
        SrcDir["Source Code Directory"]
        JupyterClient["Web Browser\n(Jupyter port 8888)"]
        TBClient["Web Browser\n(TensorBoard port 6006)"]
    end
    
    subgraph "Docker Container"
        MountedSrc["/u/home/src"]
        JupyterServer["Jupyter Server"]
        TBServer["TensorBoard Server"]
        TrainingProcess["DAC Training Process"]
    end
    
    SrcDir <-->|"Mounted Volume"| MountedSrc
    JupyterClient <-->|"Port Forwarding"| JupyterServer
    TBClient <-->|"Port Forwarding"| TBServer
    
    MountedSrc --> TrainingProcess
    TrainingProcess --> TBServer
```

Sources: [README.md:144-163]()

### Running Training in the Development Container

Once inside the container, you can run training commands:

```bash
python scripts/train.py --args.load conf/ablations/baseline.yml --save_path runs/baseline/
```

For multi-GPU training:

```bash
export CUDA_VISIBLE_DEVICES=0,1
torchrun --nproc_per_node gpu scripts/train.py --args.load conf/ablations/baseline.yml --save_path runs/baseline/
```

Sources: [README.md:166-176]()

## Common Docker Commands for DAC

| Operation | Docker Command |
|-----------|----------------|
| Build production image | `docker build -t dac .` |
| Build development image | `docker compose build` |
| Encode audio (CPU) | `docker run -v /path/to/audio:/audio dac python3 -m dac encode /audio/input.wav --output /audio/output` |
| Encode audio (GPU) | `docker run --gpus=all -v /path/to/audio:/audio dac python3 -m dac encode /audio/input.wav --output /audio/output` |
| Decode audio (CPU) | `docker run -v /path/to/audio:/audio dac python3 -m dac decode /audio/output/input.dac --output /audio/reconstructed` |
| Decode audio (GPU) | `docker run --gpus=all -v /path/to/audio:/audio dac python3 -m dac decode /audio/output/input.dac --output /audio/reconstructed` |
| Start development environment | `docker compose run -p 8888:8888 -p 6006:6006 dev` |
| Run training in container | `docker compose run dev python scripts/train.py --args.load conf/ablations/baseline.yml` |

Sources: [README.md:107-132](), [README.md:144-163]()

## Docker Container Structure

```mermaid
flowchart TD
    subgraph "DAC Docker Container"
        App["/app - DAC Installation"]
        PythonPkg["Python package\ndescript-audio-codec"]
        ModelCache["~/.cache/descript/dac/\nCached model weights"]
    end
    
    subgraph "Mounted Volumes"
        InputData["Input Data\n(host directory)"]
        OutputData["Output Data\n(host directory)"]
    end
    
    App --> PythonPkg
    PythonPkg --> ModelCache
    InputData <--> |"Volume Mount"| App
    App --> |"Process Data"| OutputData
```

Sources: [Dockerfile:2-12](), [README.md:116-132]()

---

# Page: System Architecture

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

# Page: Encoding Process

# Encoding Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dac/model/base.py](dac/model/base.py)
- [dac/model/dac.py](dac/model/dac.py)
- [dac/utils/encode.py](dac/utils/encode.py)
- [scripts/train.py](scripts/train.py)

</details>



This page documents the audio encoding process in the Descript Audio Codec (DAC) system. Encoding is the first stage in the DAC pipeline, where raw audio is transformed into a compressed representation that can be efficiently stored and later decoded. This document focuses specifically on the encoding workflow and implementation; for information on the decoding process, see [Decoding Process](#4.2).

## Encoding Overview

The DAC encoding process transforms raw audio files into a highly compressed representation using neural networks and vector quantization. At a high-level, audio is processed through an encoder neural network to produce latent vectors, which are then quantized to discrete codes (indices) that can be efficiently stored.

```mermaid
flowchart LR
    AudioInput["Audio Input\n(.wav)"] --> Preprocess["Preprocess\n(Resample, Normalize)"]
    Preprocess --> EncoderNet["Encoder\nNeural Network"]
    EncoderNet --> LatentVectors["Latent Vectors"]
    LatentVectors --> VQ["Vector\nQuantization"]
    VQ --> DiscreteCodes["Discrete Codes"]
    DiscreteCodes --> DACFile["Compressed\n.dac file"]
```

Sources: [dac/model/dac.py:209-247](), [dac/model/base.py:126-234]()

## Detailed Encoding Pipeline

### Audio Input and Preprocessing 

Before encoding, the audio undergoes several preprocessing steps:

1. **Sample Rate Conversion**: Audio is resampled to match the model's sample rate (typically 44.1kHz, 24kHz, or 16kHz depending on the model)
2. **Loudness Measurement**: The input audio's loudness is measured (in dB) for later restoration
3. **Normalization**: Audio is normalized to a target loudness
4. **Chunking**: For longer audio files, the signal is divided into manageable chunks for processing

```mermaid
flowchart TD
    Input["Audio Input"] --> CheckSR["Check Sample Rate"]
    CheckSR -->|"Mismatch"| Resample["resample_fn()"]
    CheckSR -->|"Match"| Skip["Skip Resampling"]
    Resample --> MeasureLoudness["loudness_fn()"]
    Skip --> MeasureLoudness
    MeasureLoudness --> Normalize["Normalize(normalize_db)"]
    Normalize --> Reshape["Reshape Audio Data"]
    Reshape --> CheckLength["Check Signal Duration"]
    CheckLength -->|"≤ win_duration"| SetPadding["Use Full Padding"]
    CheckLength -->|"> win_duration"| DisablePadding["Disable Padding + Zero-pad by delay"]
```

Sources: [dac/model/base.py:126-186](), [dac/model/dac.py:198-207]()

### Neural Network Encoding

The preprocessed audio is passed through the encoder neural network:

```mermaid
flowchart TD
    Input["Input Audio\n[B × 1 × T]"] --> FirstConv["WNConv1d\n[B × d_model × T]"]
    FirstConv --> EncoderBlocks["EncoderBlocks\n(downsample by strides)"]
    EncoderBlocks --> FinalLayer["Snake1d + WNConv1d\n[B × d_latent × T/factor]"]
    
    subgraph "EncoderBlock Structure"
        ResUnit1["ResidualUnit(dilation=1)"] --> ResUnit3["ResidualUnit(dilation=3)"]
        ResUnit3 --> ResUnit9["ResidualUnit(dilation=9)"]
        ResUnit9 --> SnakeAct["Snake1d Activation"]
        SnakeAct --> StridedConv["WNConv1d\n(stride > 1)"]
    end
```

The encoder architecture consists of:
1. Initial convolution layer to transform audio to a higher dimension
2. Series of EncoderBlocks that:
   - Apply residual units with dilated convolutions for receptive field expansion
   - Progressively downsample the temporal dimension via strided convolutions
   - Double the channel dimension with each downsampling step
3. Final activation and convolution to produce latent vectors

Sources: [dac/model/dac.py:43-91](), [dac/model/dac.py:209-247]()

### Vector Quantization

The continuous latent vectors are transformed into discrete representations through Residual Vector Quantization (RVQ):

```mermaid
flowchart LR
    Latents["Encoder Output\n[B × D × T]"] --> RVQ["ResidualVectorQuantize"]
    RVQ --> Outputs["Outputs"]
    
    subgraph "Outputs"
        QuantizedZ["z: Quantized Vectors\n[B × D × T]"]
        Codes["codes: Codebook Indices\n[B × N × T]"]
        OrigLatents["latents: Original Vectors\n[B × D × T]"]
        CLoss["commitment_loss"]
        CbLoss["codebook_loss"]
    end
```

The RVQ process:
1. Takes the encoder's continuous output as input
2. Uses a series of codebooks (typically 8-32) to quantize the vectors
3. For each codebook, computes the closest entry and the residual error
4. Passes the residual to the next codebook in sequence
5. Returns both the quantized representation and the discrete codebook indices

The number of codebooks used can be controlled via the `n_quantizers` parameter to adjust the compression ratio and quality.

Sources: [dac/model/dac.py:180-186](), [dac/model/dac.py:243-247](), [dac/model/base.py:212]()

### DACFile Creation and Storage

The resulting codebook indices are packaged into a DACFile format along with necessary metadata:

```mermaid
classDiagram
    class DACFile {
        +codes: torch.Tensor
        +chunk_length: int
        +original_length: int
        +input_db: float
        +channels: int
        +sample_rate: int
        +padding: bool
        +dac_version: str
        +save(path)
        +load(path)
    }
```

The DACFile:
1. Stores codebook indices as uint16 values
2. Includes metadata such as original length, sample rate, and input loudness 
3. Can be saved to disk with a `.dac` extension

Sources: [dac/model/base.py:15-54](), [dac/model/base.py:218-227]()

## Encoding Implementation

### High-Level API

The main entry point for encoding is the `compress` method in the DAC model:

```mermaid
sequenceDiagram
    participant User
    participant compress as DAC.compress()
    participant encode as DAC.encode()
    participant quant as ResidualVectorQuantize
    participant DACFile as DACFile
    
    User->>compress: compress(audio_signal, win_duration)
    compress->>compress: Preprocess audio
    
    loop For each chunk
        compress->>compress: Extract chunk
        compress->>encode: encode(audio_data, n_quantizers)
        encode->>quant: quantizer(z, n_quantizers)
        quant-->>encode: z, codes, latents, losses
        encode-->>compress: codes
    end
    
    compress->>DACFile: Create DACFile(codes, metadata)
    DACFile-->>User: dac_file
```

This method manages:
1. Audio preprocessing
2. Chunking for long audio files
3. Encoding each chunk
4. Combining the results
5. Creating and returning a DACFile

Sources: [dac/model/base.py:126-234](), [dac/model/dac.py:209-247]()

### Command-Line Interface

The command-line interface provides a user-friendly way to encode audio files:

```mermaid
flowchart TD
    CLI["Command: python -m dac encode input.wav"] --> ParseArgs["Parse Arguments"]
    ParseArgs --> LoadModel["load_model(model_type, model_bitrate, tag)"]
    LoadModel --> FindAudio["Find Audio Files"]
    FindAudio --> CreateOutput["Create Output Directory"]
    
    subgraph "For Each Audio File"
        LoadAudio["Load AudioSignal"] --> EncodeAudio["generator.compress(signal, win_duration)"]
        EncodeAudio --> SaveOutput["artifact.save(output_path)"]
    end
```

The CLI supports several options:
- `input`: Path to input audio file or directory
- `output`: Path for output files 
- `model_type`: Model type (44khz, 24khz, 16khz)
- `model_bitrate`: Bitrate (8kbps, 16kbps)
- `n_quantizers`: Number of quantizers to use
- `win_duration`: Window duration for chunked processing

Sources: [dac/utils/encode.py:17-89]()

### Chunked Processing

For long audio files, the encoder processes the audio in chunks to maintain consistent memory usage:

```mermaid
flowchart TD
    Input["Long Audio Input"] --> CheckDuration{"Signal Duration > win_duration?"}
    
    CheckDuration -->|"No"| FullPadding["Use Full Padding\nProcess Entire Signal"]
    
    CheckDuration -->|"Yes"| DisablePadding["Disable Padding\nAdd Zero-pad by delay"]
    DisablePadding --> ChunkSetup["Calculate n_samples and hop"]
    ChunkSetup --> ProcessChunks["Process Each Chunk"]
    
    subgraph "Chunk Processing"
        ExtractChunk["Extract Chunk"] --> PadChunk["Zero-pad if needed"]
        PadChunk --> EncodeChunk["Encode Chunk"]
        EncodeChunk --> StoreChunk["Store Codes"]
    end
    
    ProcessChunks --> CombineResults["Concatenate All Codes"]
    FullPadding --> CreateDACFile["Create DACFile"]
    CombineResults --> CreateDACFile
```

Key parameters for chunking:
- `win_duration`: Duration of each window in seconds
- `n_samples`: Number of samples in each window
- `hop`: Number of output features per window

Sources: [dac/model/base.py:187-216]()

## Model Configuration Impact on Encoding

Different DAC model configurations affect the encoding process:

| Model Type | Sample Rate | Codebooks | Bitrate | Downsampling Factors | Compression Ratio |
|------------|-------------|-----------|---------|----------------------|-------------------|
| 44khz      | 44.1 kHz    | 9         | 8 kbps  | [2, 4, 8, 8]        | ~90x              |
| 44khz      | 44.1 kHz    | 18        | 16 kbps | [2, 4, 8, 8]        | ~45x              |
| 24khz      | 24 kHz      | 32        | 8 kbps  | [2, 4, 8]           | ~48x              |
| 16khz      | 16 kHz      | 12        | 8 kbps  | [2, 4, 8]           | ~32x              |

Each configuration offers different tradeoffs between audio quality and compression ratio. The codebook count affects both quality and bitrate - more codebooks generally mean higher quality but lower compression ratios.

Sources: [dac/model/dac.py:147-159]()

## Training the Encoder

The encoder is trained as part of the complete DAC model using a combination of:
- Reconstruction losses (STFT and Mel-spectrogram loss)
- Adversarial loss from a discriminator
- Vector quantization losses (commitment and codebook loss)

The encoder learns to create latent representations that:
1. Can be accurately quantized and decoded
2. Preserve perceptually important audio features
3. Achieve efficient compression

Sources: [scripts/train.py:226-280]()

This page covers the encoding process specifically. For information on how the compressed representation is transformed back into audio, see [Decoding Process](#4.2), and for details on the vector quantization system, see [Vector Quantization](#4.3).

---

# Page: Decoding Process

# Decoding Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dac/model/base.py](dac/model/base.py)
- [dac/model/dac.py](dac/model/dac.py)
- [dac/utils/decode.py](dac/utils/decode.py)
- [scripts/train.py](scripts/train.py)

</details>



This document details the process by which the Descript Audio Codec (DAC) transforms compressed audio representations back into reconstructed waveforms. For information about the encoding process, see [Encoding Process](#4.1).

## Overview

The DAC decoding process converts compressed representations (codebook indices stored in `.dac` files) back into high-fidelity audio waveforms. This involves dequantization, neural network-based reconstruction, and post-processing to match the original audio characteristics.

```mermaid
flowchart LR
    Compressed["Compressed\nRepresentation\n(.dac file)"] --> Decode["Decoding Process"]
    Decode --> Output["Reconstructed\nAudio\n(.wav file)"]
    
    subgraph "Decoding Pipeline"
        DACFile["DACFile\nLoad"] --> Dequantize["Dequantization\n(from_codes)"]
        Dequantize --> DecoderNN["Decoder Neural Network"]
        DecoderNN --> Postprocess["Postprocessing\n(Normalization + Resampling)"]
    end
    
    Compressed --> DACFile
    Postprocess --> Output
```

Sources: [dac/utils/decode.py:16-95](), [dac/model/base.py:236-294]()

## Decoding Components

The decoding process consists of several key components that work together to reconstruct audio:

```mermaid
classDiagram
    class DecodeCLI{
        +decode(input, output, weights_path, model_tag, model_bitrate, device, model_type, verbose)
    }
    
    class DACFile{
        +codes: Tensor
        +metadata: Object
        +load(path)
    }
    
    class DAC{
        +decompress(obj, verbose)
        +decode(z)
    }
    
    class Decoder{
        +forward(x)
    }
    
    class ResidualVectorQuantize{
        +from_codes(codes)
    }
    
    DecodeCLI --> DAC: uses
    DAC --> DACFile: loads
    DAC --> ResidualVectorQuantize: dequantizes
    DAC --> Decoder: reconstructs audio
```

Sources: [dac/utils/decode.py:16-89](), [dac/model/base.py:15-54](), [dac/model/dac.py:114-144]()

## Detailed Decoding Process

### 1. Loading Compressed Representation

The decoding process begins with loading the compressed representation from a `.dac` file:

```mermaid
flowchart TD
    start["Decode function called"] --> loadModel["Load DAC model"]
    loadModel --> findFiles["Find .dac files"]
    findFiles --> loadFile["Load DACFile"]
    loadFile --> decompress["Call generator.decompress()"]
    
    subgraph "DACFile Loading"
        readCodes["Read codebook indices"]
        readMetadata["Read metadata\n(original_length, sample_rate,\ninput_db, channels, etc.)"]
    end
    
    loadFile --> readCodes
    loadFile --> readMetadata
```

The `decode` function loads or downloads the appropriate model based on the specified parameters. It then processes each `.dac` file by:

1. Loading the compressed representation using `DACFile.load()`
2. Extracting the codebook indices and metadata
3. Calling `generator.decompress()` to reconstruct the audio

Sources: [dac/utils/decode.py:16-89](), [dac/model/base.py:15-54]()

### 2. Dequantization Process

Dequantization converts the discrete codebook indices back into continuous latent vectors:

```mermaid
flowchart LR
    codes["Codebook Indices\n[B x N x T]"] --> fromCodes["quantizer.from_codes()"]
    fromCodes --> latents["Continuous Latent Vectors\n[B x D x T]"]
    
    subgraph "ResidualVectorQuantize.from_codes"
        lookupIndices["Look up vectors in codebooks"]
        addVectors["Add vectors from all codebooks"]
    end
    
    fromCodes --> lookupIndices
    lookupIndices --> addVectors
    addVectors --> latents
```

The `from_codes` method of the `ResidualVectorQuantize` class takes the codebook indices and:

1. Maps each index to its corresponding vector in the codebook
2. Sums the vectors from all codebooks to reconstruct the full latent representation
3. Returns the continuous latent vectors that will be processed by the decoder

Sources: [dac/model/base.py:269-272]()

### 3. Neural Network Decoding

The Decoder neural network transforms the latent vectors into audio waveforms:

```mermaid
flowchart TD
    latents["Continuous Latent Vectors\n[B x D x T]"] --> decoderModel["Decoder Neural Network"]
    decoderModel --> audio["Raw Audio Waveform\n[B x 1 x T]"]
    
    subgraph "Decoder Network Structure"
        firstConv["First Convolution\nWNConv1d"]
        upsampleBlocks["DecoderBlocks\n(Upsampling)"]
        resBlocks["ResidualUnits\n(Refinement)"]
        finalConv["Final Convolution\n+ Tanh Activation"]
    end
    
    decoderModel --> firstConv
    firstConv --> upsampleBlocks
    upsampleBlocks --> resBlocks
    resBlocks --> finalConv
    finalConv --> audio
```

The Decoder neural network consists of:

1. An initial convolution layer that processes the latent vectors
2. Several DecoderBlocks that progressively upsample the representation
3. ResidualUnits within each DecoderBlock that refine the audio features
4. A final convolution layer with tanh activation that outputs the waveform

Each DecoderBlock increases the temporal resolution according to the specified decoder rates (e.g., [8, 8, 4, 2]), which are the reverse of the encoder rates.

Sources: [dac/model/dac.py:94-144](), [dac/model/dac.py:249-266]()

### 4. Post-processing

After the audio is reconstructed by the decoder, several post-processing steps are applied:

```mermaid
flowchart LR
    rawAudio["Raw Decoder Output"] --> concat["Concatenate Chunks"]
    concat --> normalize["Normalize to Original Loudness"]
    normalize --> resample["Resample to Original Rate"]
    resample --> truncate["Truncate to Original Length"]
    truncate --> reshape["Reshape to Original Channels"]
    reshape --> finalAudio["Final Audio Signal"]
```

The post-processing steps include:

1. Concatenating audio chunks if the signal was processed in chunks
2. Normalizing the audio to match the original loudness (using the stored input_db)
3. Resampling to the original sample rate if different from the model's rate
4. Truncating to the original length
5. Reshaping the audio to match the original number of channels

Sources: [dac/model/base.py:273-294]()

## Practical Implementation

The high-level decode function in `dac/utils/decode.py` provides a convenient interface for decoding `.dac` files:

| Parameter | Type | Description |
|-----------|------|-------------|
| input | str | Path to input directory or file (.dac) |
| output | str | Path to output directory for reconstructed audio |
| weights_path | str | Path to model weights (downloads from internet if not specified) |
| model_tag | str | Tag of the model to use (default: "latest") |
| model_bitrate | str | Bitrate of the model (8kbps or 16kbps) |
| device | str | Device to use (cuda or cpu) |
| model_type | str | Model type (44khz, 24khz, or 16khz) |
| verbose | bool | Enable verbose output |

The function performs the following steps:

1. Loads the appropriate DAC model
2. Finds all `.dac` files in the input path
3. For each file:
   - Loads the DACFile
   - Calls the model's `decompress` method
   - Writes the reconstructed audio to the output path as a WAV file

Sources: [dac/utils/decode.py:16-95]()

## Chunked Decoding

For long audio files, DAC processes the compressed representation in chunks to maintain constant memory usage:

```mermaid
flowchart TD
    start["decompress() called"] --> checkChunking["Check chunk_length"]
    checkChunking --> processChunks["Process codes in chunks"]
    processChunks --> concatChunks["Concatenate chunks"]
    concatChunks --> postProcess["Apply post-processing"]
    postProcess --> returnAudio["Return reconstructed audio"]
    
    subgraph "Chunk Processing"
        extractChunk["Extract chunk of codes"]
        dequantize["Dequantize chunk"]
        decode["Decode chunk"]
        toDevice["Move to specified device"]
    end
    
    processChunks --> extractChunk
    extractChunk --> toDevice
    toDevice --> dequantize
    dequantize --> decode
```

The chunking mechanism:

1. Divides the codebook indices into chunks of size `chunk_length`
2. Processes each chunk independently
3. Concatenates the resulting audio segments
4. Applies post-processing to the complete audio

This approach enables processing of arbitrarily long audio files with fixed memory requirements.

Sources: [dac/model/base.py:268-272]()

## Complete Decoding Pipeline

The entire decoding process can be visualized as follows:

```mermaid
sequenceDiagram
    participant User
    participant CLI as DecodeCLI
    participant Model as DAC Model
    participant File as DACFile
    participant RVQ as ResidualVectorQuantize
    participant Dec as Decoder
    participant Signal as AudioSignal
    
    User->>CLI: decode(input.dac, output.wav)
    CLI->>Model: load_model()
    CLI->>File: DACFile.load(input.dac)
    File-->>CLI: artifact (codes + metadata)
    CLI->>Model: decompress(artifact)
    
    loop For each chunk of codes
        Model->>RVQ: from_codes(codes)
        RVQ-->>Model: latent vectors
        Model->>Dec: decode(latent vectors)
        Dec-->>Model: audio chunk
    end
    
    Model->>Signal: Create AudioSignal
    Model->>Signal: normalize(input_db)
    Model->>Signal: resample(sample_rate)
    Model->>Signal: truncate(original_length)
    Signal-->>Model: reconstructed audio
    Model-->>CLI: reconstructed audio
    CLI->>User: Write output.wav
```

This sequence diagram shows how all components interact during the decoding process, from loading the compressed file to writing the reconstructed audio.

Sources: [dac/utils/decode.py:16-95](), [dac/model/base.py:236-294](), [dac/model/dac.py:249-266]()

## Performance Considerations

- **Memory Usage**: The chunked processing approach enables decoding of very long audio files with constant memory usage.
- **Device Selection**: Decoding can be performed on either CPU or GPU (default), with GPU providing faster processing.
- **Model Selection**: Different model configurations (44kHz, 24kHz, 16kHz) offer different quality-speed tradeoffs.

Sources: [dac/utils/decode.py:16-40]()

---

# Page: Vector Quantization

# Vector Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dac/model/dac.py](dac/model/dac.py)
- [dac/nn/quantize.py](dac/nn/quantize.py)

</details>



This document describes the Vector Quantization (VQ) system in the Descript Audio Codec (DAC), which plays a critical role in audio compression. Vector Quantization is responsible for converting continuous encoder latent representations into discrete codebook indices, enabling high compression ratios while preserving audio quality.

For broader context on how Vector Quantization fits into the overall compression pipeline, see [System Architecture](#4) and [Encoding Process](#4.1).

## Overview of Vector Quantization in DAC

Vector Quantization in DAC transforms continuous latent space vectors into discrete representations that can be efficiently stored and transmitted. The DAC implementation uses Residual Vector Quantization (RVQ), an advanced technique that employs multiple codebooks to progressively quantize the signal residuals, resulting in higher fidelity at equivalent bitrates.

The Vector Quantization system sits between the encoder and decoder in the DAC architecture:

```mermaid
graph LR
    subgraph "DAC Architecture"
        EncInput["Audio Input\n[B x 1 x T]"] --> Encoder["Encoder"]
        Encoder --> |"z\n[B x D x T]"| VQ["Vector Quantization"]
        VQ --> |"z_q\n[B x D x T]"| Decoder["Decoder"]
        VQ --> |"codes\n[B x N x T]"| Storage["Compressed\nRepresentation"]
        Decoder --> DecOutput["Audio Output\n[B x 1 x T]"]
    end
```

Sources: [dac/model/dac.py:180-186](), [dac/model/dac.py:243-247]()

## Vector Quantization Components

DAC implements two main vector quantization classes:

```mermaid
graph TD
    subgraph "VQ Implementation"
        VQ["VectorQuantize\nBasic single codebook VQ"] 
        RVQ["ResidualVectorQuantize\nMulti-codebook VQ with residuals"]
        
        RVQ --> |"uses multiple"| VQ
        
        DAC["DAC Model"] --> |"uses"| RVQ
    end
```

Sources: [dac/nn/quantize.py:13-96](), [dac/nn/quantize.py:97-256](), [dac/model/dac.py:180-186]()

### Basic Vector Quantize

The `VectorQuantize` class provides the foundation for quantization, implementing a single codebook for mapping continuous vectors to discrete codes.

Key features:
- Factorized codes: Projects input into a low-dimensional space before quantization
- L2-normalized codes: Converts euclidean distance to cosine similarity for improved training stability
- Straight-through gradient estimator: Allows gradient flow through the non-differentiable quantization operation

```mermaid
graph TD
    subgraph "VectorQuantize Class Flow"
        Input["Input z\n[B x D x T]"] --> InProj["in_proj\nWNConv1d"]
        InProj --> |"z_e\n[B x codebook_dim x T]"| Normalize["L2 Normalize\nz_e and codebook"]
        Normalize --> EuclideanDist["Compute Euclidean Distance\nto each codebook entry"]
        EuclideanDist --> NearestNeighbor["Find Nearest Neighbor\nindices [B x T]"]
        NearestNeighbor --> LookupCode["Lookup Codebook Vectors\nz_q [B x codebook_dim x T]"]
        LookupCode --> StraightThrough["Straight-Through Estimator\nz_q = z_e + (z_q - z_e).detach()"]
        StraightThrough --> OutProj["out_proj\nWNConv1d"]
        OutProj --> Output["Output z_q\n[B x D x T]"]
    end
```

Sources: [dac/nn/quantize.py:13-96]()

### Residual Vector Quantization

The `ResidualVectorQuantize` class extends basic VQ by implementing multiple codebooks in sequence, where each codebook quantizes the residual error from previous codebooks:

```mermaid
graph LR
    subgraph "Residual Vector Quantization"
        Input["Latent Input\nz [B x D x T]"] --> VQ1["VQ Layer 1"]
        VQ1 --> |"z_q_1"| Add1["Add to Output"]
        
        Input --> |"-"| Sub1["Subtract\nz_q_1"]
        Sub1 --> |"Residual 1"| VQ2["VQ Layer 2"]
        
        VQ2 --> |"z_q_2"| Add2["Add to Output"]
        Sub1 --> |"-"| Sub2["Subtract\nz_q_2"]
        
        Sub2 --> |"Residual 2"| VQ3["..."]
        VQ3 --> |"z_q_n"| AddN["Add to Output"]
        
        Add1 --> Output["Final Output\nz_q = z_q_1 + z_q_2 + ... + z_q_n"]
        Add2 --> Output
        AddN --> Output
        
        VQ1 --> |"indices_1"| Codes["Codebook Indices\ncodes [B x N x T]"]
        VQ2 --> |"indices_2"| Codes
        VQ3 --> |"indices_n"| Codes
    end
```

Sources: [dac/nn/quantize.py:97-198]()

## RVQ Implementation Details

The `ResidualVectorQuantize` class has these key features:

1. **Multiple Codebooks**: Uses 9-32 codebooks (depending on model configuration) to progressively quantize the signal
2. **Quantizer Dropout**: Randomly drops some quantizers during training for improved generalization
3. **Flexible Dimensions**: Supports different dimensions for each codebook

### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `input_dim` | int | Dimension of input vectors (default: 512) |
| `n_codebooks` | int | Number of codebooks (default: 9) |
| `codebook_size` | int | Number of entries per codebook (default: 1024) |
| `codebook_dim` | int or list | Dimension of codebook entries (default: 8) |
| `quantizer_dropout` | float | Probability of dropping quantizers during training (default: 0.0) |

Sources: [dac/nn/quantize.py:103-126]()

### Forward Pass Flow

During the forward pass, the `ResidualVectorQuantize` class:

1. Takes a latent tensor `z` of shape `[B x D x T]` (batch size, dimension, time)
2. Iterates through each quantizer in sequence
3. Quantizes the running residual using each quantizer
4. Applies optional dropout during training
5. Accumulates the quantized outputs and losses
6. Returns the quantized tensor, code indices, and associated losses

```mermaid
graph TD
    subgraph "RVQ Forward Pass"
        Input["Input z\n[B x D x T]"] --> Initialize["Initialize\nz_q = 0, residual = z"]
        
        Initialize --> QuantizerLoop["For each quantizer i in self.quantizers"]
        
        QuantizerLoop --> ApplyQuantizer["Quantize residual:\nz_q_i, indices_i = quantizer(residual)"]
        
        ApplyQuantizer --> ApplyMask["Apply dropout mask if training:\nz_q += z_q_i * mask"]
        
        ApplyMask --> UpdateResidual["Update residual:\nresidual = residual - z_q_i"]
        
        UpdateResidual --> StoreCodes["Store codes and latents"]
        
        StoreCodes --> LoopBack["Continue to next quantizer"]
        LoopBack --> QuantizerLoop
        
        StoreCodes --> Return["Return\nz_q, codes, latents, commitment_loss, codebook_loss"]
    end
```

Sources: [dac/nn/quantize.py:127-198]()

## Integration with DAC Model

The DAC model integrates `ResidualVectorQuantize` between its encoder and decoder components:

```mermaid
graph TD
    subgraph "DAC Model Architecture with VQ"
        Input["Audio Input\n[B x 1 x T]"] --> Preprocess["Preprocess Audio"]
        
        Preprocess --> Encoder["self.encoder\nEncoder"]
        
        Encoder --> |"z\n[B x latent_dim x T]"| Quantizer["self.quantizer\nResidualVectorQuantize"]
        
        Quantizer --> |"z_q\n[B x latent_dim x T]"| Decoder["self.decoder\nDecoder"]
        
        Quantizer --> |"codes\n[B x n_codebooks x T]"| CompressedRep["Compressed Representation\nfor storage"]
        
        Decoder --> |"audio\n[B x 1 x T]"| Output["Audio Output"]
    end
```

The DAC model configures Vector Quantization with these parameters:

| Parameter | Typical Values | Description |
|-----------|---------------|-------------|
| `latent_dim` | 1024-2048 | Dimension of encoder output |
| `n_codebooks` | 9, 12, 18, or 32 | Number of codebooks (varies by model) |
| `codebook_size` | 1024 | Number of entries per codebook |
| `codebook_dim` | 8 | Dimension of each codebook entry |
| `quantizer_dropout` | True/False | Whether to use quantizer dropout during training |

Sources: [dac/model/dac.py:180-186](), [dac/model/dac.py:243-247]()

## Compression Flow

The complete compression flow through Vector Quantization within the DAC model:

```mermaid
graph TD
    subgraph "Compression Flow Through Vector Quantization"
        AudioInput["Audio Input\n44.1kHz"] --> Encoder["Encoder\nNeural network"]
        
        Encoder --> |"z\n[B x D x T]"| RVQ["ResidualVectorQuantize"]
        
        RVQ --> |"codes\n[B x N x T]"| Indices["Discrete Indices\n(8-16 kbps)"]
        
        Indices --> Storage["Storage\n.dac file"]
        
        Storage --> Decode["Decode"]
        
        Decode --> VQDecode["RVQ.from_codes()"]
        
        VQDecode --> |"z_q\n[B x D x T]"| Decoder["Decoder\nNeural network"]
        
        Decoder --> AudioOutput["Audio Output\n44.1kHz"]
    end
```

Sources: [dac/model/dac.py:243-247](), [dac/model/dac.py:249-266](), [dac/nn/quantize.py:200-220]()

## Losses and Training

Vector Quantization uses two primary losses to train the system:

1. **Commitment Loss**: Forces the encoder to commit to codebook vectors by penalizing the distance between encoder outputs and their quantized versions
2. **Codebook Loss**: Updates the codebook to better match the distribution of encoder outputs

These losses are calculated as follows:

```
commitment_loss = F.mse_loss(z_e, z_q.detach())
codebook_loss = F.mse_loss(z_q, z_e.detach())
```

Sources: [dac/nn/quantize.py:61-62](), [dac/nn/quantize.py:189-190]()

## Conclusion

The Vector Quantization system in DAC is a sophisticated implementation of Residual Vector Quantization that enables high compression ratios while maintaining audio quality. By using multiple codebooks and progressive residual quantization, DAC achieves approximately 90x compression of audio data down to 8-16 kbps while preserving perceptual quality.

The system bridges the gap between the continuous latent representations produced by the encoder and the discrete representations needed for efficient storage and transmission.

Sources: [dac/nn/quantize.py:97-256](), [dac/model/dac.py:180-186]()

---

# Page: DACFile Format

# DACFile Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dac/model/base.py](dac/model/base.py)
- [scripts/train.py](scripts/train.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



The DACFile Format is the container format used by the Descript Audio Codec (DAC) system to store compressed audio data. It encapsulates both the quantized audio codes and the metadata required for accurate audio reconstruction.

For information about the encoding process that generates these files, see [Encoding Process](#4.1), and for details on the decoding process that uses them, see [Decoding Process](#4.2).

## Structure Overview

The `DACFile` class provides a structured representation of compressed audio data, implemented as a Python dataclass. It stores both the encoded audio content (as quantized codes) and the metadata required for proper decompression.

```mermaid
graph TD
    subgraph "DACFile [dac/model/base.py]"
        codes["codes: torch.Tensor\n[channels, n_quantizers, time]"]
        meta["Metadata Fields"]
    end
    
    subgraph "Metadata Fields"
        chunk_length["chunk_length: int"]
        original_length["original_length: int"]
        input_db["input_db: float"]
        channels["channels: int"]
        sample_rate["sample_rate: int"]
        padding["padding: bool"]
        dac_version["dac_version: str"]
    end
    
    codes --> |"Compressed audio\nrepresentation"| output["Output .dac file"]
    meta --> chunk_length & original_length & input_db & channels & sample_rate & padding & dac_version
    meta --> |"Reconstruction\nparameters"| output
```

Sources: [dac/model/base.py:15-27]()

## Core Components

### Compressed Codes

The primary data in a DACFile is the `codes` tensor, which contains the compressed representation of the audio:

| Property | Description |
|----------|-------------|
| **Data Type** | `uint16` (stored on disk) |
| **Shape** | `[channels, n_quantizers, time]` |
| **Contents** | Indices into vector quantization codebooks |

Each value in the codes tensor is an index that references an entry in one of the codebooks used by the Vector Quantization system. These indices, when combined with the trained codebooks in the DAC model, can reconstruct the audio.

Sources: [dac/model/base.py:30](), [tests/test_cli.py:76-81]()

### Metadata

The metadata fields provide essential information for proper audio reconstruction:

| Field | Type | Description |
|-------|------|-------------|
| `chunk_length` | int | Length of each processing chunk in the time dimension |
| `original_length` | int | Original audio length in samples |
| `input_db` | float | Input audio loudness in decibels |
| `channels` | int | Number of audio channels |
| `sample_rate` | int | Original audio sample rate in Hz |
| `padding` | bool | Whether padding was used during encoding |
| `dac_version` | str | DAC format version identifier |

Sources: [dac/model/base.py:31-39]()

## File Format Implementation

### On-Disk Format

A `.dac` file is stored as a NumPy `.npy` file containing a dictionary with two primary keys:

```mermaid
graph TD
    subgraph "DACFile On-Disk Structure"
        file[".dac file\n(NumPy binary format)"] --> dict["Dictionary"]
        dict --> codes_key["'codes': numpy.ndarray\nShape: [channels, n_quantizers, time]\nType: uint16"]
        dict --> meta_key["'metadata': dictionary"]
        
        meta_key --> meta_fields["All metadata fields\n(chunk_length, original_length,\nsample_rate, etc.)"]
    end
```

Sources: [dac/model/base.py:29-43]()

### Serialization and Deserialization

The `DACFile` class provides two key methods for handling the file format:

#### save() Method

```mermaid
flowchart LR
    subgraph "DACFile.save(path)"
        codes["self.codes\n(torch.Tensor)"] --> convert["Convert to\nnumpy.uint16"]
        meta["Metadata fields"] --> meta_dict["Create metadata\ndictionary"]
        convert --> artifacts["artifacts dictionary"]
        meta_dict --> artifacts
        artifacts --> np_save["np.save(path, artifacts)"]
        path["Input path"] --> suffix["Ensure .dac suffix"]
        suffix --> np_save
    end
```

Sources: [dac/model/base.py:28-44]()

#### load() Method

```mermaid
flowchart LR
    subgraph "DACFile.load(path)"
        path["path (.dac file)"] --> np_load["np.load(path)"]
        np_load --> artifacts["artifacts dictionary"]
        artifacts --> codes["Extract codes\n(convert to torch.Tensor)"]
        artifacts --> meta["Extract metadata"]
        meta --> version_check{"Check version\ncompatibility"}
        version_check -->|"Version OK"| create["Create new DACFile\ninstance"]
        version_check -->|"Unsupported\nversion"| error["Raise RuntimeError"]
        codes --> create
        meta --> create
    end
```

Sources: [dac/model/base.py:46-54]()

## Usage in Compression/Decompression Workflow

### In the Compression Process

```mermaid
flowchart LR
    subgraph "CodecMixin.compress()"
        input["audio_path_or_signal"] --> preprocess["Preprocess Audio"]
        preprocess --> encode["self.encode()"]
        encode --> c["c: codes tensor"]
        meta["Extract metadata\n(sample_rate, channels, etc.)"] --> create["Create DACFile instance"]
        c --> create
        create --> dacfile["DACFile object"]
        dacfile --> save["DACFile.save(path)"]
        save --> output[".dac file on disk"]
    end
```

During compression, the `compress()` method:
1. Processes the input audio through the encoder
2. Obtains quantized code indices
3. Creates a `DACFile` instance with the codes and metadata
4. Serializes it to disk as a `.dac` file

Sources: [dac/model/base.py:125-233]()

### In the Decompression Process

```mermaid
flowchart LR
    subgraph "CodecMixin.decompress()"
        input[".dac file or DACFile object"] --> load["DACFile.load(path)\n(if needed)"]
        load --> dacfile["DACFile object"]
        dacfile --> codes["Extract codes"]
        codes --> dequantize["self.quantizer.from_codes()"]
        dequantize --> z["z: latent vectors"]
        z --> decode["self.decode(z)"]
        decode --> audio["Reconstructed audio"]
        dacfile --> meta["Extract metadata"]
        meta --> postprocess["Apply metadata\n(normalize, resample, etc.)"]
        audio --> postprocess
        postprocess --> output["Final AudioSignal"]
    end
```

During decompression, the `decompress()` method:
1. Loads the `DACFile` from disk (if needed)
2. Extracts the codes and metadata
3. Dequantizes the codes to latent vectors
4. Decodes the latent vectors to audio
5. Applies metadata-based post-processing (normalization, resampling)

Sources: [dac/model/base.py:235-294]()

## Version Compatibility

The `DACFile` format includes version information to ensure compatibility across different versions of the DAC library:

- Supported versions are defined in `SUPPORTED_VERSIONS` (currently `["1.0.0"]`)
- When loading a file, its `dac_version` is checked against this list
- If the version is unsupported, a `RuntimeError` is raised

Sources: [dac/model/base.py:12](), [dac/model/base.py:50-53]()

## Format Validation

When testing the DAC system, the `.dac` file format is validated to ensure:

1. The correct number of quantizers is present in the codes tensor
2. The codes are stored with the expected `uint16` data type

This validation helps maintain the integrity of the compression process.

Sources: [tests/test_cli.py:59-81]()

## Integration with DAC System

The `DACFile` format serves as the bridge between the encoding and decoding processes in the DAC system:

```mermaid
graph TD
    subgraph "DAC System Data Flow"
        input["Audio Input\n(.wav)"] --> encode["Encode Process"]
        encode --> dacfile["DACFile Format\n(.dac)"]
        dacfile --> decode["Decode Process"]
        decode --> output["Reconstructed Audio\n(.wav)"]
        
        subgraph "DACFile Contents"
            codes["Vector Quantization Codes"]
            meta["Reconstruction Metadata"]
        end
        
        dacfile --- codes
        dacfile --- meta
    end
```

Sources: [dac/model/base.py:15-54]()

---

# Page: Model Configurations

# Model Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/final/16khz.yml](conf/final/16khz.yml)
- [conf/final/24khz.yml](conf/final/24khz.yml)
- [conf/final/44khz.yml](conf/final/44khz.yml)
- [dac/utils/__init__.py](dac/utils/__init__.py)

</details>



This page documents the different pre-trained model configurations available in the Descript Audio Codec (DAC) system. These configurations represent different trade-offs between audio quality, compression ratio, and computational requirements. For information about the encoding and decoding processes, see [Encoding Process](#4.1) and [Decoding Process](#4.2).

## Available Models

DAC provides four pre-trained model configurations, each designed for specific audio requirements:

| Model Type | Sample Rate | Bitrate | Tag   | Codebooks | Best For                         |
|------------|-------------|---------|-------|-----------|----------------------------------|
| 16kHz      | 16,000 Hz   | 8 kbps  | 0.0.5 | 12        | Speech, telephony                |
| 24kHz      | 24,000 Hz   | 8 kbps  | 0.0.4 | 32        | Speech, general audio            |
| 44.1kHz    | 44,100 Hz   | 8 kbps  | 0.0.1 | 9         | Music, high-quality audio        |
| 44.1kHz    | 44,100 Hz   | 16 kbps | 1.0.0 | 18        | Premium music, lossless quality  |

Sources: [dac/utils/__init__.py:11-39]()

## Model Architecture Differences

The different model configurations share the same high-level architecture but differ in specific parameters that affect their compression ratio, audio quality, and computational requirements.

### Architecture Comparison

```mermaid
flowchart TD
    subgraph "Common Architecture"
        Input["Input Audio"] --> Encoder["Encoder Network"]
        Encoder --> VQ["Vector Quantization"]
        VQ --> Decoder["Decoder Network"]
        Decoder --> Output["Output Audio"]
    end

    subgraph "Key Configuration Differences"
        SR["Sample Rate"] --> |affects| BW["Bandwidth"]
        NC["Number of Codebooks"] --> |affects| BR["Bitrate"]
        ER["Encoder Rates"] --> |affects| CF["Compression Factor"]
        DR["Decoder Rates"] --> |affects| RQ["Reconstruction Quality"]
    end
```

Sources: [conf/final/16khz.yml:1-12](), [conf/final/24khz.yml:1-12](), [conf/final/44khz.yml:1-12]()

## Detailed Specifications

Each model configuration is defined by a set of parameters in YAML files that determine its behavior and performance characteristics.

### Sample Rate

The sample rate defines the maximum frequency that can be represented in the audio:

- 16kHz models can represent frequencies up to 8kHz
- 24kHz models can represent frequencies up to 12kHz
- 44.1kHz models can represent frequencies up to 22.05kHz

### Encoder and Decoder Architecture

```mermaid
graph TD
    subgraph "16kHz Model"
        E16["Encoder"] --> |"rates=[2,4,5,8]"| VQ16["VQ"]
        VQ16 --> |"12 codebooks"| D16["Decoder"]
        D16 --> |"rates=[8,5,4,2]"| O16["Output"]
    end

    subgraph "24kHz Model"
        E24["Encoder"] --> |"rates=[2,4,5,8]"| VQ24["VQ"]
        VQ24 --> |"32 codebooks"| D24["Decoder"]
        D24 --> |"rates=[8,5,4,2]"| O24["Output"]
    end

    subgraph "44.1kHz Model (8kbps)"
        E44_8["Encoder"] --> |"rates=[2,4,8,8]"| VQ44_8["VQ"]
        VQ44_8 --> |"9 codebooks"| D44_8["Decoder"]
        D44_8 --> |"rates=[8,8,4,2]"| O44_8["Output"]
    end

    subgraph "44.1kHz Model (16kbps)"
        E44_16["Encoder"] --> |"rates=[2,4,8,8]"| VQ44_16["VQ"]
        VQ44_16 --> |"18 codebooks"| D44_16["Decoder"]
        D44_16 --> |"rates=[8,8,4,2]"| O44_16["Output"]
    end
```

Sources: [conf/final/16khz.yml:2-6](), [conf/final/24khz.yml:2-6](), [conf/final/44khz.yml:2-6]()

### Vector Quantization Configuration

Vector quantization is a critical component that determines the compression ratio and quality of the codec. The key parameters include:

| Model Type | Number of Codebooks | Codebook Size | Codebook Dimension | Effective Bitrate |
|------------|---------------------|---------------|-------------------|-------------------|
| 16kHz      | 12                  | 1024          | 8                 | 8 kbps            |
| 24kHz      | 32                  | 1024          | 8                 | 8 kbps            |
| 44.1kHz    | 9                   | 1024          | 8                 | 8 kbps            |
| 44.1kHz    | 18                  | 1024          | 8                 | 16 kbps           |

Note: All models use the same quantizer dropout rate of 0.5 during training.

Sources: [conf/final/16khz.yml:9-12](), [conf/final/24khz.yml:9-12](), [conf/final/44khz.yml:9-12]()

## Model Selection Guide

The choice of model configuration depends on the specific use case and requirements:

```mermaid
flowchart TD
    Start["Select Model"] --> Q1{"Primary Content Type?"}
    Q1 -->|"Speech Only"| Q2{"Quality Needed?"}
    Q1 -->|"Mixed/Music"| Q3{"Quality Needed?"}
    
    Q2 -->|"Basic Intelligibility"| M1["16kHz Model"]
    Q2 -->|"Higher Quality"| M2["24kHz Model"]
    
    Q3 -->|"Standard Quality"| Q4{"Bandwidth Constraints?"}
    Q3 -->|"Maximum Quality"| M4["44.1kHz 16kbps Model"]
    
    Q4 -->|"Strict (8kbps)"| M3["44.1kHz 8kbps Model"]
    Q4 -->|"Flexible"| M4
```

### Trade-offs

Each model configuration represents different trade-offs:

1. **16kHz Model (8kbps)**
   - **Pros**: Lowest computational requirements, smallest file size
   - **Cons**: Limited audio quality, not suitable for music
   - **Best for**: Voice calls, speech-only applications, telephony

2. **24kHz Model (8kbps)**
   - **Pros**: Good balance of quality and compression for speech
   - **Cons**: Not optimal for high-fidelity music
   - **Best for**: Podcasts, audiobooks, general-purpose audio

3. **44.1kHz Model (8kbps)**
   - **Pros**: Full audio spectrum, suitable for music, high compression ratio
   - **Cons**: Quality trade-offs at high compression
   - **Best for**: Music streaming, general audio archive

4. **44.1kHz Model (16kbps)**
   - **Pros**: Highest audio quality, full spectrum reproduction
   - **Cons**: Larger file size, higher computational requirements
   - **Best for**: Professional audio, music production, archival quality

Sources: [dac/utils/__init__.py:42-56]()

## Using Model Configurations

Models can be loaded using the utility functions provided in the DAC API:

```mermaid
sequenceDiagram
    participant User
    participant DAC as "download() Function"
    participant Cache as "Local Cache"
    participant GitHub as "GitHub Releases"
    
    User->>DAC: download(model_type="44khz", model_bitrate="8kbps")
    
    alt Model in Cache
        DAC->>Cache: Check for cached model
        Cache-->>DAC: Return cached model path
    else Model Not in Cache
        DAC->>GitHub: Request model weights
        GitHub-->>DAC: Download weights file
        DAC->>Cache: Store in ~/.cache/descript/dac/
    end
    
    DAC-->>User: Return path to model weights
    User->>DAC: load_model()
```

### Code Implementation

The model configurations are defined in two main places:

1. Model registry in `dac/utils/__init__.py`, which maps model types and versions to download URLs
2. Configuration YAML files in `conf/final/` that define the specific parameters for each model

When loading a model with `dac.utils.load_model()`, you can specify the model type, bitrate, and version tag:

```python
# Load the 16kHz model
model = dac.utils.load_model(model_type="16khz", model_bitrate="8kbps")

# Load the 44.1kHz high-quality model
model = dac.utils.load_model(model_type="44khz", model_bitrate="16kbps")
```

Sources: [dac/utils/__init__.py:112-123]()

## Storage Requirements

The different model configurations result in different file sizes for the compressed audio:

| Model           | Original Audio (1 minute) | Compressed Size | Compression Ratio |
|-----------------|---------------------------|-----------------|-------------------|
| 16kHz (8kbps)   | 1.9 MB                   | 60 KB           | ~32x              |
| 24kHz (8kbps)   | 2.9 MB                   | 60 KB           | ~48x              |
| 44.1kHz (8kbps) | 5.3 MB                   | 60 KB           | ~88x              |
| 44.1kHz (16kbps)| 5.3 MB                   | 120 KB          | ~44x              |

*Note: Values are approximate and based on stereo audio.*

Sources: [dac/utils/__init__.py:11-39]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page provides information for developers who want to contribute to the Descript Audio Codec (DAC) project or train their own models. It covers development environment setup, training processes, and testing procedures. For usage information about the DAC system, see [Usage Guide](#3).

## Development Environment Setup

To begin development on the DAC project, you'll need to set up your environment with the appropriate dependencies. The project provides multiple ways to set up a development environment.

### Installing Development Dependencies

The DAC project uses separate dependency sets for regular usage and development. To install the development dependencies:

```bash
pip install -e ".[dev]"
```

This command installs the package in development mode (`-e`) with the additional development dependencies specified in the `[dev]` extra.

### Docker Development Environment

For a more isolated and reproducible development environment, you can use the provided Docker setup:

```bash
# Build the docker image
docker compose build

# Launch a container with Jupyter and TensorBoard ports exposed
docker compose run -p 8888:8888 -p 6006:6006 dev
```

The Docker environment includes:
- Jupyter notebook server (default password: `password`)
- TensorBoard for visualization
- All required dependencies pre-installed
- The repository mounted at `/u/home/src`

Sources: [README.md:143-163]()

## Training Process

The DAC system can be trained from scratch using the provided training scripts. The training process uses a configuration-based approach, where different model architectures and hyperparameters are specified in YAML configuration files.

### Training Pipeline Overview

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        Config["Configuration Files\n(YAML)"] --> Train["scripts/train.py"]
        Train --> Model["DAC Model"]
        Data["Audio Dataset"] --> Train
        Train --> Checkpoints["Model Checkpoints"]
        Train --> Logs["Training Logs"]
        Logs --> TensorBoard["TensorBoard Visualization"]
    end
    
    subgraph "Configuration Files"
        BaselineConfig["conf/ablations/baseline.yml"]
    end
    
    Config --> BaselineConfig
```

Sources: [README.md:134-139](), [README.md:166-176]()

### Single GPU Training

For training on a single GPU:

```bash
export CUDA_VISIBLE_DEVICES=0
python scripts/train.py --args.load conf/ablations/baseline.yml --save_path runs/baseline/
```

This command:
1. Restricts training to a single GPU (device 0)
2. Loads the baseline configuration file
3. Saves model checkpoints and logs to the `runs/baseline/` directory

Sources: [README.md:166-170]()

### Multi-GPU Training

For distributed training on multiple GPUs:

```bash
export CUDA_VISIBLE_DEVICES=0,1
torchrun --nproc_per_node gpu scripts/train.py --args.load conf/ablations/baseline.yml --save_path runs/baseline/
```

This command:
1. Restricts training to GPUs 0 and 1
2. Uses PyTorch's distributed training utility (`torchrun`)
3. Automatically scales the training process across available GPUs
4. Loads the same configuration and saves to the same directory as single-GPU training

Sources: [README.md:172-176]()

### Model Configuration Options

The training configuration files in the `conf/` directory define various model architectures and hyperparameters. Key configuration options include:

```mermaid
flowchart LR
    subgraph "Model Configurations"
        Config["Training Config"] --> ModelParams["Model Parameters"]
        Config --> DataParams["Data Parameters"]
        Config --> TrainingParams["Training Parameters"]
        
        ModelParams --> Encoder["Encoder Architecture"]
        ModelParams --> Decoder["Decoder Architecture"]
        ModelParams --> VQ["Vector Quantization\nParameters"]
        
        DataParams --> SampleRate["Sample Rate"]
        DataParams --> DataAugmentation["Data Augmentation"]
        
        TrainingParams --> LearningRate["Learning Rate"]
        TrainingParams --> BatchSize["Batch Size"]
        TrainingParams --> Optimizer["Optimizer Settings"]
    end
```

Sources: [README.md:134-176]()

## Testing

The project includes automated tests to validate both the command-line interface functionality and the training pipeline. Running these tests ensures that your development changes don't break existing functionality.

### Running Tests

To run the test suite:

```bash
python -m pytest tests
```

This command runs all tests in the `tests` directory. Make sure you have installed the development dependencies as described above before running tests.

Sources: [README.md:178-184]()

### Test Structure

The test suite consists of multiple components:

```mermaid
flowchart TD
    subgraph "Test Suite"
        TestRunner["pytest"] --> CLITests["CLI Tests"]
        TestRunner --> TrainingTests["Training Pipeline Tests"]
        
        CLITests --> EncodeTest["Encode Functionality"]
        CLITests --> DecodeTest["Decode Functionality"]
        
        TrainingTests --> ModelTest["Model Architecture Tests"]
        TrainingTests --> LossTest["Loss Function Tests"]
    end
```

Sources: [README.md:178-184]()

## Project Structure

Understanding the project structure is essential for effective development:

```mermaid
flowchart TD
    subgraph "Project Structure"
        Root["Root Directory"] --> Source["dac/"]
        Root --> Scripts["scripts/"]
        Root --> Tests["tests/"]
        Root --> Conf["conf/"]
        
        Source --> Models["dac/model.py\n(DAC Model)"]
        Source --> Utils["dac/utils/\n(Utility Functions)"]
        Source --> CLI["dac/__main__.py\n(CLI Entry Point)"]
        Source --> VQ["dac/nn/vq.py\n(Vector Quantization)"]
        
        Scripts --> TrainScript["scripts/train.py"]
        
        Conf --> ConfigFiles["YAML Configuration Files"]
        
        Tests --> TestCLI["tests/test_cli.py"]
        Tests --> TestTraining["tests/test_training.py"]
    end
```

This diagram shows the high-level organization of the codebase, highlighting the main components that developers will interact with.

Sources: [README.md:134-184]()

## Contributing Guidelines

When contributing to the DAC project, follow these general guidelines:

1. **Set up your development environment** using either the pip development installation or Docker.
2. **Run tests** before submitting any code changes to ensure they don't break existing functionality.
3. **Follow the existing code style** for consistency.
4. **Document your changes** appropriately, especially for public APIs.

### Development Workflow

```mermaid
flowchart LR
    subgraph "Development Workflow"
        Setup["Setup Environment"] --> Branch["Create Feature Branch"]
        Branch --> Develop["Implement Changes"]
        Develop --> Test["Run Tests"]
        Test --> PR["Submit Pull Request"]
    end
```

Sources: [README.md:143-163](), [README.md:178-184]()

## Troubleshooting

Common issues during development and their solutions:

| Issue | Solution |
|-------|----------|
| GPU out of memory during training | Reduce batch size in configuration file |
| CUDA not found | Ensure PyTorch is installed with CUDA support |
| Tests failing | Ensure all development dependencies are installed |
| Docker container cannot access GPU | Ensure NVIDIA Docker runtime is installed and `--gpus=all` flag is used |

Sources: [README.md:166-176]()

---

# Page: Training a Model

# Training a Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/ablations/baseline.yml](conf/ablations/baseline.yml)
- [conf/final/16khz.yml](conf/final/16khz.yml)
- [conf/final/24khz.yml](conf/final/24khz.yml)
- [conf/final/44khz.yml](conf/final/44khz.yml)

</details>



This document explains the process of training a new Descript Audio Codec (DAC) model from scratch. It covers the configuration settings, dataset requirements, training process, and model evaluation. This guide is intended for developers who want to train their own DAC models for audio compression.

## Model Configuration

The DAC training process is controlled by YAML configuration files located in the `conf/final` directory. These files define all aspects of model architecture, training parameters, and dataset specifications.

### Available Model Configurations

DAC provides three primary model configurations, each optimized for a different sample rate:

| Configuration | Sample Rate | Codebooks | Encoder Rates | Decoder Rates | File |
|---------------|-------------|-----------|---------------|---------------|------|
| 16kHz         | 16,000 Hz   | 12        | [2, 4, 5, 8]  | [8, 5, 4, 2]  | [conf/final/16khz.yml]() |
| 24kHz         | 24,000 Hz   | 32        | [2, 4, 5, 8]  | [8, 5, 4, 2]  | [conf/final/24khz.yml]() |
| 44.1kHz       | 44,100 Hz   | 9         | [2, 4, 8, 8]  | [8, 8, 4, 2]  | [conf/final/44khz.yml]() |

### Configuration Structure

The configuration files follow a hierarchical structure with specific sections for different aspects of the training process:

```mermaid
flowchart TD
    subgraph "Configuration Structure"
        ConfigFile["Configuration File\n(.yml)"] --> ModelSetup["DAC Model Setup\n- sample_rate\n- encoder_dim\n- encoder_rates\n- decoder_dim\n- decoder_rates"]
        ConfigFile --> Quantization["Quantization\n- n_codebooks\n- codebook_size\n- codebook_dim\n- quantizer_dropout"]
        ConfigFile --> Discriminator["Discriminator\n- sample_rate\n- rates\n- periods\n- fft_sizes\n- bands"]
        ConfigFile --> Optimization["Optimization\n- AdamW.betas\n- AdamW.lr\n- ExponentialLR.gamma"]
        ConfigFile --> Training["Training Parameters\n- batch_size\n- num_iters\n- valid_freq\n- sample_freq\n- save_iters"]
        ConfigFile --> Loss["Loss Weights (lambdas)\n- mel/loss\n- adv/feat_loss\n- adv/gen_loss\n- vq/commitment_loss\n- vq/codebook_loss"]
        ConfigFile --> Transforms["Audio Transforms\n- preprocess\n- augment\n- postprocess"]
        ConfigFile --> Data["Dataset Configuration\n- folders\n- duration\n- n_examples"]
    end
```

Sources: [conf/final/16khz.yml:1-124](), [conf/final/24khz.yml:1-124](), [conf/final/44khz.yml:1-124]()

## Dataset Configuration

Training DAC models requires large and diverse audio datasets. The configuration files specify multiple dataset sources across different audio domains.

### Dataset Organization

Datasets are organized by audio type in the configuration files:

```mermaid
flowchart TD
    subgraph "Training Dataset Structure"
        Root["build_dataset.folders"] --> Speech["Speech Audio"]
        Root --> Music["Music Audio"]
        Root --> General["General Audio"]
        
        Speech --> SpeechHQ["speech_hq\n- vctk\n- vocalset\n- read_speech\n- french_speech"]
        Speech --> SpeechFB["speech_fb\n- daps/train"]
        Speech --> SpeechUQ["speech_uq\n- emotional_speech\n- common_voice\n- german_speech\n- russian_speech\n- spanish_speech"]
        
        Music --> MusicHQ["music_hq\n- musdb/train"]
        Music --> MusicUQ["music_uq\n- jamendo"]
        
        General --> AudioSet["general\n- audioset/data"]
    end
```

Sources: [conf/final/16khz.yml:87-107](), [conf/final/24khz.yml:87-107](), [conf/final/44khz.yml:87-107]()

### Dataset Parameters

Key dataset parameters include:

- **Duration**: Audio segment length (0.38 seconds for training, 5.0 seconds for validation)
- **Number of examples**: 10 million examples for training
- **Batch size**: 72 samples per batch
- **Audio transforms**: 
  - Preprocessing: Identity
  - Augmentation: Identity (with 0.0 probability)
  - Postprocessing: VolumeNorm, RescaleAudio, ShiftPhase

Sources: [conf/final/16khz.yml:50-60](), [conf/final/16khz.yml:72-85]()

## Training Process

The DAC training process leverages adversarial training with a combination of reconstruction and perceptual losses.

### Training Pipeline

Below is the overall training pipeline that shows how different components interact during the training process:

```mermaid
flowchart TD
    AudioData["Audio Dataset"] --> DataLoader["AudioLoader\n- shuffle: true\n- without_replacement: true"]
    Config["Configuration YAML"] --> ModelParams["DAC Parameters\n- sample_rate\n- encoder_dim\n- decoder_dim\n- n_codebooks"]
    ModelParams --> DACModel["DAC Model"]
    Config --> DiscParams["Discriminator Parameters\n- periods\n- fft_sizes\n- bands"]
    DiscParams --> Disc["Discriminator"]
    
    DataLoader --> AudioBatch["Audio Batch"]
    AudioBatch --> AudioTransform["Audio Transforms\n- VolumeNorm\n- RescaleAudio\n- ShiftPhase"]
    AudioTransform --> ProcessedAudio["Processed Audio"]
    
    ProcessedAudio --> DACModel
    DACModel --> EncodedFeatures["Encoded Features"]
    EncodedFeatures --> VQ["Residual Vector Quantize\n- n_codebooks\n- codebook_size\n- codebook_dim"]
    VQ --> QuantizedFeatures["Quantized Features"]
    QuantizedFeatures --> DACModel
    DACModel --> ReconAudio["Reconstructed Audio"]
    
    ProcessedAudio --> LossCalc["Loss Calculation"]
    ReconAudio --> LossCalc
    ReconAudio --> Disc
    Disc --> DiscFeatures["Discriminator Features"]
    DiscFeatures --> LossCalc
    VQ --> VQLosses["VQ Losses"]
    VQLosses --> LossCalc
    
    LossCalc --> TotalLoss["Total Loss"]
    TotalLoss --> Optimizer["AdamW Optimizer\n- lr: 0.0001\n- betas: [0.8, 0.99]"]
    Optimizer --> ParamUpdate["Model Parameter Update"]
    ParamUpdate --> DACModel
    ParamUpdate --> Disc
```

Sources: [conf/final/16khz.yml:1-124](), [conf/final/24khz.yml:1-124](), [conf/final/44khz.yml:1-124]()

### Training Parameters

The training configuration specifies:

- **Number of iterations**: 400,000 total training iterations
- **Validation frequency**: Every 1,000 iterations
- **Sample generation**: Every 10,000 iterations
- **Checkpoint saving**: At iterations 10,000, 50,000, 100,000, and 200,000
- **Hardware requirements**: CUDA-capable GPU (specified by `device: cuda`)
- **Worker threads**: 32 parallel workers for data loading

Sources: [conf/final/16khz.yml:31-40](), [conf/final/24khz.yml:31-40](), [conf/final/44khz.yml:31-40]()

### Loss Functions

DAC training combines multiple loss functions with specific weights:

| Loss Component | Weight | Description |
|----------------|--------|-------------|
| mel/loss | 15.0 | Mel-spectrogram loss for audio reconstruction |
| adv/feat_loss | 2.0 | Adversarial feature matching loss |
| adv/gen_loss | 1.0 | Adversarial generator loss |
| vq/commitment_loss | 0.25 | Vector quantization commitment loss |
| vq/codebook_loss | 1.0 | Vector quantization codebook loss |

The mel-spectrogram loss uses multiple scales:
- 7 different mel-band configurations: [5, 10, 20, 40, 80, 160, 320]
- 7 different window lengths: [32, 64, 128, 256, 512, 1024, 2048]

Sources: [conf/final/16khz.yml:41-69](), [conf/final/24khz.yml:41-69](), [conf/final/44khz.yml:41-69]()

## Model Evaluation and Checkpoints

### Validation Process

The validation process evaluates the model on a separate dataset:

```mermaid
sequenceDiagram
    participant Training as Training Loop
    participant ValData as Validation Dataset
    participant Model as DAC Model
    participant Metrics as Evaluation Metrics
    participant Samples as Audio Samples
    
    Training->>Training: Train for 1000 iterations
    Training->>ValData: Request validation batch
    ValData->>Model: 5-second audio segments
    Model->>Model: Encode and decode audio
    Model->>Metrics: Compute validation metrics
    Metrics->>Training: Report validation losses
    
    Note over Training: Every 10,000 iterations
    Training->>ValData: Request sample generation
    ValData->>Model: Audio samples
    Model->>Samples: Generate reconstructed audio
    Samples->>Training: Save audio samples for review
    
    Note over Training: At save_iters [10K, 50K, 100K, 200K]
    Training->>Model: Save model checkpoint
```

Sources: [conf/final/16khz.yml:31-40](), [conf/final/24khz.yml:31-40](), [conf/final/44khz.yml:31-40]()

### Validation Dataset

The validation dataset differs from the training dataset:
- Longer duration (5.0 seconds vs 0.38 seconds for training)
- 250 examples (vs 10 million for training)
- Different dataset sources, focused on high-quality examples

Sources: [conf/final/16khz.yml:76-82](), [conf/final/16khz.yml:109-115]()

### Model Comparison

Different model configurations represent trade-offs between computational requirements, audio quality, and bitrate:

```mermaid
graph TD
    subgraph "Model Configuration Comparison"
        M16k["16kHz Model\n- n_codebooks: 12\n- sample_rate: 16000\n- Approximate bitrate: 8kbps"]
        M24k["24kHz Model\n- n_codebooks: 32\n- sample_rate: 24000\n- Approximate bitrate: 8kbps"]
        M44k["44.1kHz Model\n- n_codebooks: 9\n- sample_rate: 44100\n- Approximate bitrate: 8kbps"]
        
        M16k --- |"Lower quality\nLower computational cost"| Quality
        M24k --- |"Medium quality\nMedium computational cost"| Quality
        M44k --- |"Higher quality\nHigher computational cost"| Quality
    end
```

Sources: [conf/final/16khz.yml:1-12](), [conf/final/24khz.yml:1-12](), [conf/final/44khz.yml:1-12]()

## Training Requirements

To successfully train a DAC model, you will need:

1. **Hardware**: CUDA-capable GPU with sufficient VRAM (at least 16GB recommended)
2. **Datasets**: Large and diverse audio datasets across speech, music, and general audio domains
3. **Storage**: Sufficient storage for datasets and model checkpoints
4. **Time**: Training runs for 400,000 iterations, which can take several days or weeks depending on hardware

The primary computational bottleneck is typically GPU memory, as the model and batch size can be quite large, especially for higher sample rate configurations.

Sources: [conf/final/16khz.yml:31-40](), [conf/final/24khz.yml:31-40](), [conf/final/44khz.yml:31-40]()

## Conclusion

Training a DAC model requires careful configuration of model architecture, dataset preparation, and optimization parameters. The configuration files provide a comprehensive template for different audio sample rates and quality levels. By following this guide, developers can train their own DAC models for specific audio compression needs.

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/test_cli.py](tests/test_cli.py)

</details>



This page documents the testing infrastructure for the Descript Audio Codec (DAC) project. It covers how to run the existing test suite, understand the test organization, and guidelines for adding new tests. For information about training a model, see [Training a Model](#5.1).

## Testing Overview

The DAC codebase includes a test suite designed to verify the functionality of key components, particularly focusing on the command-line interface (CLI) and the core compression/decompression processes. Tests use pytest and are organized to validate different model configurations and use cases.

```mermaid
flowchart TD
    subgraph "DAC Testing System"
        TestRunner["Test Runner\n(pytest)"] --> TestModules["Test Modules"]
        TestModules --> CLI_Tests["CLI Tests\n(encode/decode)"]
        TestModules --> Model_Tests["Model Configuration Tests\n(16kHz/24kHz/44.1kHz)"]
        CLI_Tests --> ReconstructionTests["Reconstruction Tests"]
        CLI_Tests --> CompressionTests["Compression Tests"]
    end
    
    subgraph "Test Setup"
        Setup["Setup Module"] --> GenerateAudio["Generate Test Audio"]
        TearDown["Teardown Module"] --> CleanupAssets["Remove Test Assets"]
    end

    TestRunner --> Setup
    TestRunner --> TearDown
```

Sources: [tests/test_cli.py:1-16](), [README.md:178-184]()

## Running the Tests

To run the test suite, first ensure you have installed the development dependencies:

```bash
pip install -e ".[dev]"
```

Then execute the test suite using pytest:

```bash
python -m pytest tests
```

For testing specific components, you can target individual test files:

```bash
python -m pytest tests/test_cli.py
```

If you want to see test output, add the `-s` flag:

```bash
python -m pytest tests/test_cli.py -s
```

Sources: [README.md:138-184](), [tests/test_cli.py:84-84]()

## Test Structure

The tests are organized into modules that focus on specific functionalities of the DAC system. Each test module typically contains:

1. Setup and teardown functions for test preparation and cleanup
2. Parameterized tests to validate functionality across different configurations
3. Assertions to verify expected behavior

```mermaid
classDiagram
    class TestModule {
        +setup_module(module)
        +teardown_module(module)
        +test_methods()
    }
    
    class CLI_Test_Module {
        +setup_module(module)
        +teardown_module(module)
        +test_reconstruction(model_type)
        +test_compression()
    }
    
    TestModule <|-- CLI_Test_Module
```

Sources: [tests/test_cli.py:16-25](), [tests/test_cli.py:28-31]()

### Setup and Teardown

The test suite uses a setup function to create test assets and a teardown function to clean up after tests complete:

```mermaid
sequenceDiagram
    participant TestRunner as "Test Runner"
    participant Setup as "setup_module()"
    participant Tests as "Test Functions"
    participant Teardown as "teardown_module()"
    participant FileSystem as "File System"
    
    TestRunner->>Setup: Initialize test environment
    Setup->>FileSystem: Create test directories
    Setup->>FileSystem: Generate random audio samples
    Setup-->>TestRunner: Return input directory
    TestRunner->>Tests: Run test cases
    Tests->>FileSystem: Read/write test files
    TestRunner->>Teardown: Clean up after tests
    Teardown->>FileSystem: Remove test assets
```

Sources: [tests/test_cli.py:16-31]()

## Core Test Cases

### Model Reconstruction Tests

The test suite verifies that audio can be correctly encoded and decoded using each of the supported model configurations:

1. 44kHz model
2. 24kHz model 
3. 16kHz model

Each test performs a round-trip validation:
1. Encodes audio files to the DAC format
2. Decodes the DAC files back to audio
3. Verifies the process completes without errors

```mermaid
flowchart TD
    InputAudio["Input Audio (.wav)"] --> Encode["encode()"]
    Encode --> CompressedAudio["Compressed Audio (.dac)"]
    CompressedAudio --> Decode["decode()"]
    Decode --> OutputAudio["Output Audio (.wav)"]
    
    subgraph "test_reconstruction(model_type)"
        ModelType["Model Type\n(16kHz/24kHz/44.1kHz)"] --> Encode
        ModelType --> Decode
    end
```

Sources: [tests/test_cli.py:33-56]()

### Compression Configuration Tests

This test verifies proper quantizer configuration and compression behavior:

1. Encodes audio with a specific number of quantizers
2. Verifies the compressed file has the correct structure
3. Validates the data type and number of quantizers in the compressed representation

```mermaid
flowchart TD
    InputFile["Input Audio"] --> Encode["encode(n_quantizers=3)"]
    Encode --> DACFile["DAC File"]
    DACFile --> Verify["Verify"]
    
    subgraph "Verification"
        VQ1["Check Quantizer Count"] 
        VQ2["Verify Data Type (uint16)"]
    end
    
    Verify --> VQ1
    Verify --> VQ2
```

Sources: [tests/test_cli.py:59-82]()

## Test Assets Management

The test suite creates and manages its own test assets:

1. Creates a dedicated directory structure under `tests/assets`
2. Generates random audio signals for testing
3. Cleans up all test assets after test completion

```mermaid
flowchart LR
    subgraph "Test Assets Structure"
        Assets["tests/assets/"] --> Input["input/"]
        Assets --> ModelType["model_type/"]
        ModelType --> Encoded["encoded_output/"]
        ModelType --> Decoded["decoded_output/"]
        Input --> Sample["sample_0.wav\nsample_1.wav\n..."]
        Encoded --> DACFiles["sample_0.dac\nsample_1.dac\n..."]
        Decoded --> ReconstructedFiles["sample_0.wav\nsample_1.wav\n..."]
    end
```

Sources: [tests/test_cli.py:16-31](), [tests/test_cli.py:34-56]()

## Adding New Tests

When adding new tests to the DAC codebase, follow these guidelines:

1. Place tests in the `tests/` directory
2. Use the pytest framework
3. Create clear test names that describe the functionality being tested
4. Use parameterization for testing variations (like different model types)
5. Add appropriate assertions to verify expected behavior

For testing new functionality, consider:

1. Creating setup functions to generate necessary test inputs
2. Using pytest fixtures for shared resources
3. Adding teardown procedures to clean up test artifacts
4. Testing edge cases and failure modes

## CLI Testing Implementation

The CLI tests leverage the `argbind` library to simulate command-line arguments and directly invoke the main functionality:

```mermaid
flowchart TD
    ArgBind["argbind.scope(args)"] --> RunCommand["run(command)"]
    RunCommand --> Encode["encode"]
    RunCommand --> Decode["decode"]
    
    subgraph "Test Arguments"
        InputPath["input path"]
        OutputPath["output path"]
        DeviceType["device (cuda/cpu)"]
        ModelType["model_type"]
        Quantizers["n_quantizers"]
    end
    
    InputPath --> ArgBind
    OutputPath --> ArgBind
    DeviceType --> ArgBind
    ModelType --> ArgBind
    Quantizers --> ArgBind
```

Sources: [tests/test_cli.py:33-56](), [tests/test_cli.py:59-82]()

## GPU vs CPU Testing

Tests automatically detect available hardware and run on GPU if available, falling back to CPU if no CUDA device is present:

```python
device = "cuda" if torch.cuda.is_available() else "cpu"
```

This ensures tests can run in various environments, from local development machines to CI/CD systems.

Sources: [tests/test_cli.py:42-43](), [tests/test_cli.py:67-67]()

## Testing Focus Areas

The current test suite focuses on:

1. CLI functionality for encoding and decoding
2. Verification of supported model types
3. Configuration options like quantizer count
4. Compression format verification

Future test expansions could include:

1. Performance benchmarks
2. Quality metrics for reconstructed audio
3. API usage testing
4. Training pipeline validation

Sources: [tests/test_cli.py:1-84](), [README.md:178-184]()