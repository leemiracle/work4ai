<!-- source: DeepWiki mcp.deepwiki.com · repo snakers4/silero-vad · page 1 Home · fetched 2026-11-25 -->

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This documentation covers the Silero VAD (Voice Activity Detection) system, a pre-trained enterprise-grade Voice Activity Detector that provides fast, accurate speech detection capabilities across multiple programming languages and deployment environments. The system supports both batch processing of audio files and real-time streaming applications.

For detailed installation instructions, see [Installation and Setup](#3). For basic usage patterns, see [Basic Usage](#4). For advanced streaming applications, see [Advanced Usage](#5). For language-specific implementations, see [Language Integrations](#6).

## System Overview

### Core System Architecture

The Silero VAD system is built around a modular architecture that separates model management, audio processing, and detection logic:

```mermaid
graph TB
    subgraph "Model Loading Layer"
        A["load_silero_vad()"]
        B["torch.hub.load()"]
        C["OnnxWrapper"]
        D["JIT Model"]
    end
    
    subgraph "Audio Processing Layer"
        E["read_audio()"]
        F["save_audio()"]
        G["Audio Tensor Processing"]
    end
    
    subgraph "Detection Engine"
        H["get_speech_timestamps()"]
        I["VADIterator"]
        J["collect_chunks()"]
        K["drop_chunks()"]
    end
    
    subgraph "Model Assets"
        L["silero_vad.onnx"]
        M["silero_vad.jit"]
    end
    
    A --> C
    A --> D
    B --> C
    B --> D
    C --> L
    D --> M
    
    E --> G
    G --> H
    G --> I
    
    H --> J
    H --> K
    I --> J
    I --> K
    
    J --> F
    
    style A fill:#e3f2fd
    style H fill:#f3e5f5
    style I fill:#f3e5f5
```

**Sources:** [README.md:65-90]()

### Processing Flow Diagram

The system provides two primary processing modes for different use cases:

```mermaid
flowchart TD
    subgraph "Input Sources"
        A["Audio File"]
        B["Microphone Stream"]
    end
    
    subgraph "Audio Loading"
        C["read_audio()"]
        D["Real-time Buffer"]
    end
    
    subgraph "Model Selection"
        E["load_silero_vad()"]
        F["Model Format Choice"]
        G["silero_vad.jit"]
        H["silero_vad.onnx"]
    end
    
    subgraph "Processing Mode"
        I["get_speech_timestamps()"]
        J["VADIterator()"]
    end
    
    subgraph "Output Processing"
        K["Speech Timestamps"]
        L["collect_chunks()"]
        M["save_audio()"]
    end
    
    A --> C
    B --> D
    C --> I
    D --> J
    
    E --> F
    F --> G
    F --> H
    G --> I
    G --> J
    H --> I
    H --> J
    
    I --> K
    J --> K
    K --> L
    L --> M
```

**Sources:** [README.md:65-90]()

## Quick Start

### Installation

The system can be installed using pip:

```bash
pip install silero-vad
```

### Basic Usage Examples

**Method 1: Direct Package Import**
```python
from silero_vad import load_silero_vad, read_audio, get_speech_timestamps

model = load_silero_vad()
wav = read_audio('path_to_audio_file')
speech_timestamps = get_speech_timestamps(
    wav,
    model,
    return_seconds=True,
)
```

**Method 2: PyTorch Hub**
```python
import torch
torch.set_num_threads(1)

model, utils = torch.hub.load(repo_or_dir='snakers4/silero-vad', model='silero_vad')
(get_speech_timestamps, _, read_audio, _, _) = utils

wav = read_audio('path_to_audio_file')
speech_timestamps = get_speech_timestamps(
    wav,
    model,
    return_seconds=True,
)
```

**Sources:** [README.md:62-90]()

## Key Features

| Feature | Description | Performance |
|---------|-------------|-------------|
| **Accuracy** | Excellent results on speech detection tasks | See [Quality Metrics](#2) |
| **Speed** | Single audio chunk processing | <1ms per 30ms chunk |
| **Model Size** | Lightweight JIT model | ~2MB |
| **Language Support** | Trained on diverse corpora | 6000+ languages |
| **Sampling Rates** | Flexible rate support | 8kHz, 16kHz |
| **Portability** | Cross-platform deployment | PyTorch + ONNX ecosystems |
| **License** | No vendor lock-in | MIT License |

**Sources:** [README.md:97-124]()

## System Dependencies

### Core Requirements

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.8+ | Runtime environment |
| PyTorch | ≥1.12.0 | Deep learning framework |
| torchaudio | ≥0.12.0 | Audio I/O operations |
| onnxruntime | ≥1.16.1 | ONNX model execution |

### Audio Backend Options

The system requires one of the following audio backends:

1. **FFmpeg**: `conda install -c conda-forge 'ffmpeg<7'`
2. **sox_io**: `apt-get install sox` (tested on libsox 14.4.2) 
3. **soundfile**: `pip install soundfile`

**Sources:** [README.md:37-59]()

## Project Structure

### Multi-Language Implementation Matrix

```mermaid
graph LR
    subgraph "Model Formats"
        A["silero_vad.onnx"]
        B["silero_vad.jit"]
    end
    
    subgraph "Language Implementations"
        C["Python (Reference)"]
        D["C++ ONNX"]
        E["C++ LibTorch"]
        F["Java"]
        G["Go"]
        H["C#"]
        I["Rust"]
        J["Haskell"]
    end
    
    A --> D
    A --> F
    A --> G
    A --> H
    A --> I
    B --> C
    B --> E
    B --> J
    
    style A fill:#fff3e0
    style B fill:#fff3e0
    style C fill:#e8f5e8
```

**Sources:** [README.md:174-178]()

## Typical Use Cases

The system addresses multiple deployment scenarios:

- **IoT/Edge/Mobile**: Lightweight model deployment for resource-constrained devices
- **Data Processing**: Voice detection for audio dataset cleaning and preparation  
- **Telephony**: Call-center automation and voice bot applications
- **Voice Interfaces**: Real-time voice activity detection for interactive systems

**Sources:** [README.md:130-134]()

## Community and Support

### Resources

- **Interactive Examples**: Colab notebook for hands-on experimentation
- **Real-time Demos**: Video demonstrations of streaming capabilities
- **Multi-language Examples**: Implementation guides for various programming languages
- **Performance Benchmarks**: Detailed metrics for different deployment scenarios

### Getting Help

- **Issues**: [GitHub Issues](https://github.com/snakers4/silero-vad/issues) for bug reports
- **Discussions**: [GitHub Discussions](https://github.com/snakers4/silero-vad/discussions) for questions
- **Community**: [Telegram Chat](https://t.me/silero_speech) for real-time support
- **Contact**: hello@silero.ai for direct communication

**Sources:** [README.md:148-154]()

---

