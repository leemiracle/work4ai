<!-- source: DeepWiki mcp.deepwiki.com · repo snakers4/silero-vad · page 3 Installation and Setup · fetched 2026-11-25 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the installation requirements, setup procedures, and initial configuration for the silero-vad Voice Activity Detection system. It focuses on getting the core Python package operational across different platforms and deployment scenarios.

For advanced usage patterns and streaming applications, see [Advanced Usage](#5). For language-specific integrations beyond Python, see [Language Integrations](#6).

## System Requirements

The silero-vad system has specific hardware and software requirements that must be met before installation.

### Hardware Requirements

| Component | Minimum Requirement | Recommended |
|-----------|-------------------|-------------|
| Architecture | x86-64 systems | x86-64 with modern instruction sets |
| CPU Instructions | AVX support | AVX2, AVX-512, or AMX instruction sets |
| RAM | 1GB+ available | 2GB+ for batch processing |
| Storage | 50MB for models | 100MB+ for examples and datasets |

### Software Requirements

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.8+ | Core runtime environment |
| Operating System | Linux, macOS, Windows | Cross-platform support |

**ONNX-Only Deployments**: When using solely `onnxruntime`, the system can run on any architecture where ONNX Runtime is [supported](https://onnxruntime.ai/getting-started), but requires custom I/O implementation.

Sources: [README.md:37-59](), [pyproject.toml:12-23]()

## Dependencies

The silero-vad system requires several core dependencies and at least one audio backend for proper operation.

### Core Dependencies

```mermaid
graph TB
    subgraph "Core Dependencies"
        A["torch>=1.12.0"]
        B["torchaudio>=0.12.0"]
        C["onnxruntime>=1.16.1"]
    end
    
    subgraph "silero-vad Functions"
        D["load_silero_vad"]
        E["get_speech_timestamps"]
        F["VADIterator"]
        G["read_audio / save_audio"]
    end
    
    subgraph "Audio Backends"
        H["FFmpeg backend"]
        I["sox_io backend"]
        J["soundfile backend"]
    end
    
    A --> D
    A --> E
    A --> F
    C --> D
    B --> G
    H --> G
    I --> G
    J --> G
```

**Dependency Installation Flow**

### Audio Backend Selection

silero-vad uses `torchaudio` for audio I/O operations (`torchaudio.info`, `torchaudio.load`, `torchaudio.save`), requiring one audio backend:

| Backend | Installation Command | Use Case |
|---------|---------------------|----------|
| **FFmpeg** | `conda install -c conda-forge 'ffmpeg<7'` | General purpose, most formats |
| **sox_io** | `apt-get install sox` | Linux systems, tested on libsox 14.4.2 |
| **soundfile** | `pip install soundfile` | Simple installation, basic formats |

Sources: [README.md:43-53](), [pyproject.toml:27-31]()

## Installation Methods

silero-vad supports multiple installation approaches to accommodate different deployment scenarios and development workflows.

### Method 1: PyPI Installation (Recommended)

The simplest installation method using the published Python package:

```bash
pip install silero-vad
```

**Verification**:
```python
from silero_vad import load_silero_vad, read_audio, get_speech_timestamps
model = load_silero_vad()
# Model should load without errors
```

### Method 2: PyTorch Hub Installation

Installation through PyTorch Hub for direct model access:

```python
import torch
torch.set_num_threads(1)

model, utils = torch.hub.load(repo_or_dir='snakers4/silero-vad', model='silero_vad')
(get_speech_timestamps, _, read_audio, _, _) = utils
```

**Installation Flow Diagram**

```mermaid
flowchart TD
    subgraph "Installation Methods"
        A["pip install silero-vad"]
        B["torch.hub.load"]
    end
    
    subgraph "Package Resolution"
        C["PyPI package download"]
        D["GitHub repository clone"]
        E["hubconf.py execution"]
    end
    
    subgraph "Core Components Available"
        F["load_silero_vad function"]
        G["get_speech_timestamps function"]
        H["VADIterator class"]
        I["read_audio / save_audio functions"]
        J["OnnxWrapper class"]
    end
    
    A --> C
    B --> D
    D --> E
    C --> F
    C --> G
    C --> H
    C --> I
    E --> F
    E --> G
    E --> H
    E --> I
    F --> J
```

### Method 3: Development Installation

For development or custom modifications, install from source:

```bash
git clone https://github.com/snakers4/silero-vad.git
cd silero-vad
pip install -e .
```

Sources: [README.md:62-90](), [pyproject.toml:1-36]()

## Installation Verification

After installation, verify that all components are working correctly using this systematic approach.

### Basic Functionality Test

```python
# Test 1: Model loading
from silero_vad import load_silero_vad
model = load_silero_vad()
print(f"Model type: {type(model)}")

# Test 2: Audio I/O capabilities  
from silero_vad import read_audio
# This will fail gracefully if no audio backend is available

# Test 3: Core VAD functions
from silero_vad import get_speech_timestamps
print("All core functions imported successfully")
```

### Model Format Verification

```mermaid
graph LR
    subgraph "Verification Steps"
        A["load_silero_vad call"]
        B["Model format detection"]
        C["OnnxWrapper or JIT model"]
        D["Model ready for inference"]
    end
    
    subgraph "Possible Outcomes"
        E["ONNX model loaded"]
        F["JIT model loaded"]
        G["Error: missing dependencies"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
```

**Verification with Test Audio**

If you have an audio file available:

```python
from silero_vad import load_silero_vad, read_audio, get_speech_timestamps

model = load_silero_vad()
wav = read_audio('path_to_test_file.wav')  # Replace with actual file
speech_timestamps = get_speech_timestamps(wav, model)
print(f"Detected {len(speech_timestamps)} speech segments")
```

Sources: [README.md:65-89]()

## Environment Configuration

### Thread Configuration

For optimal performance, configure PyTorch threading:

```python
import torch
torch.set_num_threads(1)  # Recommended for single-threaded applications
```

### Memory Management

For batch processing or large files, monitor memory usage:

```python
import torch
torch.cuda.empty_cache()  # If using GPU
# Monitor RAM usage for large audio files
```

### Platform-Specific Considerations

| Platform | Configuration Notes |
|----------|-------------------|
| **Linux** | Usually works out of the box with any audio backend |
| **macOS** | May require Xcode command line tools for some backends |
| **Windows** | FFmpeg backend often requires additional PATH configuration |

Sources: [README.md:78-79]()

## Troubleshooting Common Issues

### Audio Backend Issues

**Problem**: `torchaudio` cannot load audio files  
**Solution**: Install an audio backend:
- Try `pip install soundfile` first (simplest)
- For more formats: `conda install -c conda-forge 'ffmpeg<7'`

**Problem**: ONNX Runtime errors  
**Solution**: Verify ONNX Runtime version compatibility:
```bash
pip install "onnxruntime>=1.16.1"
```

### Model Loading Issues

**Problem**: Model fails to download  
**Solution**: Check internet connection and PyTorch Hub cache:
```python
import torch
print(torch.hub.get_dir())  # Check cache directory
```

**Problem**: Memory errors during model loading  
**Solution**: Ensure sufficient RAM (1GB+ minimum)

Sources: [README.md:37-59]()

## Next Steps

After successful installation:

1. **Basic Usage**: Start with [Basic Usage](#4) for fundamental VAD operations
2. **Advanced Features**: Explore [VADIterator for Streaming](#5.1) for real-time applications  
3. **Integration**: Check [Language Integrations](#6) for non-Python deployments
4. **Performance**: Review system performance with your specific use case

The installation provides access to both ONNX and JIT model formats, enabling flexible deployment across different environments and performance requirements.

---

