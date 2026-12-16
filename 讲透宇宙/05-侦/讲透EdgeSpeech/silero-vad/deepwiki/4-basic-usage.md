<!-- source: DeepWiki mcp.deepwiki.com · repo snakers4/silero-vad · page 4 Basic Usage · fetched 2026-11-25 -->

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [silero-vad.ipynb](silero-vad.ipynb)

</details>



This document covers the fundamental usage patterns for getting started with Silero VAD voice activity detection. It introduces the core functions, basic workflows, and essential concepts needed to begin detecting speech in audio files.

For advanced streaming applications, see [VADIterator for Streaming](#5.1). For real-time microphone processing, see [Real-time Audio Processing](#5.2). For multi-language deployment options, see [Language Integrations](#6).

## Installation Methods

Silero VAD can be installed and used through two primary approaches: pip package installation and PyTorch Hub integration.

### Package Installation Approach

```bash
pip install silero-vad
```

This method provides direct access to the `silero_vad` module with all core functions:

```python
from silero_vad import load_silero_vad, read_audio, get_speech_timestamps
```

### PyTorch Hub Approach

```python
import torch
model, utils = torch.hub.load(repo_or_dir='snakers4/silero-vad', model='silero_vad')
(get_speech_timestamps, _, read_audio, _, _) = utils
```

Both approaches provide the same core functionality but differ in how dependencies and utilities are accessed.

**Sources:** [README.md:62-90](), [silero-vad.ipynb:46-70]()

## Basic VAD Workflow

The standard voice activity detection workflow follows a consistent pattern regardless of installation method:

**Basic VAD Workflow Diagram**
```mermaid
flowchart TD
    A["load_silero_vad()"] --> B["Model Instance"]
    C["read_audio()"] --> D["Audio Tensor"]
    B --> E["get_speech_timestamps()"]
    D --> E
    E --> F["Speech Timestamps"]
    F --> G["collect_chunks()"]
    F --> H["save_audio()"]
    G --> I["Extracted Speech"]
    H --> J["Audio Files"]
```

**Sources:** [README.md:65-89](), [silero-vad.ipynb:89-107]()

## Core Functions Overview

The basic usage revolves around four primary functions that handle the complete VAD pipeline:

**Core Function Relationships**
```mermaid
graph TB
    subgraph "Model Management"
        A["load_silero_vad"]
        B["Model Instance"]
    end
    
    subgraph "Audio I/O"
        C["read_audio"]
        D["save_audio"]
        E["Audio Tensor"]
        F["Audio Files"]
    end
    
    subgraph "VAD Processing"
        G["get_speech_timestamps"]
        H["Speech Timestamps"]
        I["collect_chunks"]
    end
    
    A --> B
    C --> E
    B --> G
    E --> G
    G --> H
    H --> I
    I --> D
    D --> F
```

### Model Loading Functions

- `load_silero_vad()`: Loads the pre-trained VAD model, supports both ONNX and JIT formats
- Returns model instance compatible with all processing functions

### Audio Processing Functions

- `read_audio(path, sampling_rate)`: Loads audio files into tensor format
- `save_audio(path, tensor, sampling_rate)`: Saves audio tensors to files
- `get_speech_timestamps(wav, model, sampling_rate)`: Detects speech segments in audio
- `collect_chunks(timestamps, wav)`: Extracts speech segments based on timestamps

**Sources:** [README.md:66-74](), [silero-vad.ipynb:52-57]()

## Simple Detection Example

The most basic usage pattern involves loading a model, reading an audio file, and detecting speech timestamps:

```python
from silero_vad import load_silero_vad, read_audio, get_speech_timestamps

# Load model
model = load_silero_vad()

# Read audio file
wav = read_audio('path_to_audio_file')

# Get speech timestamps
speech_timestamps = get_speech_timestamps(
    wav,
    model,
    return_seconds=True,  # Return timestamps in seconds vs samples
)
```

The `speech_timestamps` result contains a list of dictionaries with `start` and `end` keys indicating speech segments.

**Sources:** [README.md:65-74](), [silero-vad.ipynb:89-93]()

## Input and Output Formats

### Audio Input Requirements

- **Sampling Rate**: 8000 Hz or 16000 Hz supported
- **Format**: Single-channel (mono) audio
- **Input Types**: WAV, MP3, FLAC, and other formats supported by torchaudio backend

### Timestamp Output Format

The `get_speech_timestamps` function returns a list of dictionaries:

```python
[
    {'start': 1.5, 'end': 3.2},
    {'start': 4.1, 'end': 6.8},
    # ... more segments
]
```

- `return_seconds=True`: Timestamps in seconds (float)
- `return_seconds=False`: Timestamps in samples (int)

**Sources:** [README.md:45-54](), [silero-vad.ipynb:91-92]()

## Model Format Options

Silero VAD supports two model formats with different performance characteristics:

**Model Format Selection**
```mermaid
flowchart LR
    A["load_silero_vad()"] --> B{"onnx parameter"}
    B -->|"onnx=False"| C["JIT Model"]
    B -->|"onnx=True"| D["ONNX Model"]
    C --> E["PyTorch Backend"]
    D --> F["ONNX Runtime"]
```

### JIT Model (Default)
- Uses PyTorch's TorchScript format
- Approximately 2MB model size
- Optimized for PyTorch ecosystem

### ONNX Model
- Cross-platform compatibility
- Can run 4-5x faster under certain conditions
- Enables deployment across different runtimes

```python
# Load ONNX model
model = load_silero_vad(onnx=True)

# Load JIT model (default)
model = load_silero_vad(onnx=False)
```

**Sources:** [README.md:107-119](), [silero-vad.ipynb:47-48]()

## Audio Backend Configuration

The `read_audio` function requires a properly configured audio backend through torchaudio:

| Backend | Installation | Use Case |
|---------|-------------|----------|
| FFmpeg | `conda install -c conda-forge 'ffmpeg<7'` | General purpose, wide format support |
| sox_io | `apt-get install sox` | Linux systems, lightweight |
| soundfile | `pip install soundfile` | Simple file format support |

The backend choice affects which audio formats can be processed by `read_audio`.

**Sources:** [README.md:49-54]()

## Complete Processing Example

A typical complete workflow combines all core functions:

```python
from silero_vad import load_silero_vad, read_audio, get_speech_timestamps, save_audio, collect_chunks

# Initialize model
model = load_silero_vad()

# Process audio file
wav = read_audio('input.wav', sampling_rate=16000)
speech_timestamps = get_speech_timestamps(wav, model, sampling_rate=16000)

# Extract only speech segments
speech_audio = collect_chunks(speech_timestamps, wav)
save_audio('output_speech_only.wav', speech_audio, sampling_rate=16000)
```

This pattern represents the most common usage scenario for batch processing of audio files.

**Sources:** [silero-vad.ipynb:89-107](), [README.md:65-74]()

---

