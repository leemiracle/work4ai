<!-- source: DeepWiki mcp.deepwiki.com · repo descriptinc/descript-audio-codec · page 3 Usage Guide · fetched 2026-12-09 -->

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

