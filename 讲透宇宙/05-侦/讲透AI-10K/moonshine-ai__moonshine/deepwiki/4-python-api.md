<!-- source: DeepWiki mcp.deepwiki.com · repo moonshine-ai/moonshine · page 4 Python API · fetched 2026-11-19 -->

# Core Package (useful-moonshine)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/README.md](python/README.md)
- [python/src/moonshine_voice/__init__.py](python/src/moonshine_voice/__init__.py)
- [python/src/moonshine_voice/download.py](python/src/moonshine_voice/download.py)
- [python/src/moonshine_voice/requirements.txt](python/src/moonshine_voice/requirements.txt)
- [scripts/run-benchmarks.py](scripts/run-benchmarks.py)

</details>



## Purpose and Scope

The `useful-moonshine` package is the core Python package providing Keras/TensorFlow-based implementations of the Moonshine automatic speech recognition models. This package serves as the primary development and experimentation interface for Moonshine ASR, offering a high-level API for model loading, audio transcription, and performance benchmarking.

This document covers the package structure, exported APIs, dependency requirements, and architectural organization. For detailed information about specific APIs, see:
- Transcription functionality: [Transcription API](#5.1)
- Model loading and management: [Model Loading and Management](#5.2)
- Audio preprocessing: [Audio Loading and Preprocessing](#5.3)
- Performance measurement: [Benchmarking Tools](#5.4)

For deployment-focused ONNX implementations optimized for resource-constrained devices, see [ONNX Package (useful-moonshine-onnx)](#6).

**Sources:** [setup.py:1-43](), [moonshine/__init__.py:1-13](), [model-card.md:1-55]()

## Package Structure and Exports

The `useful-moonshine` package is distributed via PyPI and organized as a standard Python package with the following structure:

```
useful-moonshine/
├── setup.py              # Package configuration
├── requirements.txt      # Core dependencies
├── moonshine/
│   ├── __init__.py      # Public API exports
│   ├── version.py       # Version information
│   ├── model.py         # Keras model implementations
│   ├── transcribe.py    # High-level transcription API
│   └── assets/          # Model weights and tokenizer
```

### Primary Exports

The package exports the following public API surface through `moonshine/__init__.py`:

| Export | Type | Purpose |
|--------|------|---------|
| `transcribe()` | Function | High-level API for audio transcription |
| `load_model()` | Function | Load Moonshine models from assets |
| `Moonshine` | Class | Keras model class for encoder-decoder architecture |
| `load_audio()` | Function | Load and preprocess audio files |
| `load_tokenizer()` | Function | Load tokenizer for token-to-text conversion |
| `benchmark()` | Function | Measure transcription performance |
| `ASSETS_DIR` | Path | Directory containing model weights and tokenizer |
| `__version__` | String | Package version identifier |

**Sources:** [moonshine/__init__.py:1-13]()

### Exported API Diagram

```mermaid
graph TB
    subgraph "moonshine/__init__.py"
        INIT["Public Exports"]
    end
    
    subgraph "Core Functions"
        TRANSCRIBE["transcribe()"]
        LOAD_MODEL["load_model()"]
        LOAD_AUDIO["load_audio()"]
        LOAD_TOK["load_tokenizer()"]
        BENCHMARK["benchmark()"]
    end
    
    subgraph "Core Classes"
        MOONSHINE["Moonshine"]
    end
    
    subgraph "Constants"
        ASSETS["ASSETS_DIR"]
        VERSION["__version__"]
    end
    
    subgraph "Source Modules"
        MODEL_PY["moonshine/model.py"]
        TRANSCRIBE_PY["moonshine/transcribe.py"]
        VERSION_PY["moonshine/version.py"]
    end
    
    INIT --> TRANSCRIBE
    INIT --> LOAD_MODEL
    INIT --> LOAD_AUDIO
    INIT --> LOAD_TOK
    INIT --> BENCHMARK
    INIT --> MOONSHINE
    INIT --> ASSETS
    INIT --> VERSION
    
    MODEL_PY --> LOAD_MODEL
    MODEL_PY --> MOONSHINE
    TRANSCRIBE_PY --> TRANSCRIBE
    TRANSCRIBE_PY --> BENCHMARK
    TRANSCRIBE_PY --> LOAD_TOK
    TRANSCRIBE_PY --> LOAD_AUDIO
    VERSION_PY --> VERSION
```

**Sources:** [moonshine/__init__.py:1-13]()

## Installation and Dependencies

The package is installed via pip and supports Python 3.8 or higher:

```bash
pip install useful-moonshine
```

### Core Dependencies

The base installation requires the following core dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `numba` | Latest | JIT compilation for performance-critical operations |
| `tokenizers` | ≥0.19.0 | Fast tokenization using Hugging Face tokenizers |
| `einops` | 0.8.0 | Tensor shape manipulation |
| `librosa` | ≥0.9.0 | Audio loading and preprocessing |
| `torch` | ≥2.4.0 | PyTorch backend for tensor operations |
| `keras` | 3.6.0 | Multi-backend deep learning framework |

**Sources:** [requirements.txt:1-7](), [setup.py:30-35]()

### Optional Backend Dependencies

The package supports multiple backend frameworks through optional dependencies:

```bash
# TensorFlow backend
pip install useful-moonshine[tensorflow]

# JAX backend for CPU
pip install useful-moonshine[jax]

# JAX backend for CUDA
pip install useful-moonshine[jax-cuda]
```

#### Optional Extras Configuration

| Extra | Dependencies | Use Case |
|-------|--------------|----------|
| `tensorflow` | `tensorflow==2.17.0` | TensorFlow backend for Keras 3 |
| `jax` | `jax==0.4.34`, `keras==3.6.0` | JAX backend for CPU execution |
| `jax-cuda` | `jax[cuda12]`, `keras==3.6.0` | JAX backend with CUDA 12 support |

**Sources:** [setup.py:36-40]()

### Dependency Architecture

```mermaid
graph TD
    subgraph "Installation Options"
        BASE["pip install useful-moonshine"]
        TF["pip install useful-moonshine[tensorflow]"]
        JAX["pip install useful-moonshine[jax]"]
        JAX_CUDA["pip install useful-moonshine[jax-cuda]"]
    end
    
    subgraph "Core Dependencies"
        NUMBA["numba"]
        TOKENIZERS["tokenizers>=0.19.0"]
        EINOPS["einops==0.8.0"]
        LIBROSA["librosa>=0.9.0"]
        TORCH["torch>=2.4.0"]
        KERAS["keras==3.6.0"]
    end
    
    subgraph "Optional Backend"
        TF_DEP["tensorflow==2.17.0"]
        JAX_DEP["jax==0.4.34"]
        JAX_CUDA_DEP["jax[cuda12]"]
    end
    
    BASE --> NUMBA
    BASE --> TOKENIZERS
    BASE --> EINOPS
    BASE --> LIBROSA
    BASE --> TORCH
    BASE --> KERAS
    
    TF --> TF_DEP
    JAX --> JAX_DEP
    JAX_CUDA --> JAX_CUDA_DEP
```

**Sources:** [setup.py:30-42](), [requirements.txt:1-7]()

## Package Configuration

The package is configured through `setup.py` with the following metadata:

| Attribute | Value |
|-----------|-------|
| Package Name | `useful-moonshine` |
| License | MIT |
| Python Requirement | ≥3.8 |
| Author | Useful Sensors |
| Repository | https://github.com/moonshine-ai/moonshine |
| Description | Speech recognition for live transcription and voice commands |

### Version Management

The package version is dynamically read from `moonshine/version.py` at build time using the `read_version()` function in setup.py. The current version format is a date-based identifier (e.g., "20241016").

**Sources:** [setup.py:7-14](), [setup.py:17-28](), [moonshine/version.py:1-2]()

## Package Architecture Overview

The `useful-moonshine` package implements the Keras/TensorFlow path of the Moonshine dual-architecture system. It serves as the reference implementation for model training, experimentation, and provides the source models for ONNX conversion.

### Dual-Path Architecture Context

```mermaid
graph TB
    subgraph "User Applications"
        USER["User Code"]
    end
    
    subgraph "useful-moonshine Package"
        direction TB
        TRANSCRIBE_K["transcribe()"]
        LOAD_MODEL_K["load_model()"]
        LOAD_AUDIO_K["load_audio()"]
        
        subgraph "Keras Implementation"
            PREPROCESS_K["AudioPreprocessor"]
            ENCODER_K["Encoder"]
            DECODER_K["Decoder"]
        end
        
        ASSETS_K["ASSETS_DIR<br/>weights + tokenizer"]
    end
    
    subgraph "useful-moonshine-onnx Package"
        direction TB
        TRANSCRIBE_O["moonshine_onnx.transcribe()"]
        MODEL_O["MoonshineOnnxModel"]
        
        subgraph "ONNX Runtime"
            PREPROCESS_O["preprocess.onnx"]
            ENCODER_O["encode.onnx"]
            DECODER_O["decode.onnx"]
        end
    end
    
    subgraph "Model Conversion"
        CONVERT["convert_to_onnx.py"]
    end
    
    USER --> TRANSCRIBE_K
    USER --> TRANSCRIBE_O
    
    TRANSCRIBE_K --> LOAD_MODEL_K
    TRANSCRIBE_K --> LOAD_AUDIO_K
    
    LOAD_MODEL_K --> ASSETS_K
    LOAD_MODEL_K --> PREPROCESS_K
    LOAD_MODEL_K --> ENCODER_K
    LOAD_MODEL_K --> DECODER_K
    
    PREPROCESS_K --> CONVERT
    ENCODER_K --> CONVERT
    DECODER_K --> CONVERT
    
    CONVERT --> PREPROCESS_O
    CONVERT --> ENCODER_O
    CONVERT --> DECODER_O
    
    MODEL_O --> PREPROCESS_O
    MODEL_O --> ENCODER_O
    MODEL_O --> DECODER_O
```

**Sources:** [moonshine/__init__.py:1-13]()

### Keras 3 Multi-Backend Support

The package leverages Keras 3's multi-backend architecture, allowing users to choose between TensorFlow, JAX, or PyTorch as the execution backend. This flexibility enables:

- **TensorFlow**: Mature ecosystem with extensive tooling
- **JAX**: High-performance with XLA compilation
- **PyTorch**: Direct integration with PyTorch workflows

The backend is selected through Keras 3's environment configuration and affects model execution but not the API surface.

**Sources:** [setup.py:36-40](), [requirements.txt:6-7]()

## API Usage Patterns

### Basic Transcription Workflow

The typical usage pattern involves three steps:

1. **Load Model**: Initialize the Moonshine model from assets
2. **Load Audio**: Preprocess audio file to required format
3. **Transcribe**: Generate text from audio

```python
import moonshine

# Step 1: Load model
model = moonshine.load_model(model_name='moonshine/tiny')

# Step 2: Load audio
audio = moonshine.load_audio('example.wav')

# Step 3: Transcribe
text = moonshine.transcribe(audio, model)
```

### High-Level API Alternative

For simpler use cases, the `transcribe()` function handles model and audio loading internally:

```python
import moonshine

# One-step transcription
text = moonshine.transcribe('example.wav', 'moonshine/tiny')
```

**Sources:** [moonshine/__init__.py:6-12]()

## Asset Management

The package includes a dedicated assets directory accessible through the `ASSETS_DIR` constant:

```python
from moonshine import ASSETS_DIR

# ASSETS_DIR points to: moonshine/assets/
```

This directory contains:
- **Model Weights**: Pre-trained weights for Moonshine models
- **Tokenizer Configuration**: `tokenizer.json` for text encoding/decoding

The `load_model()` and `load_tokenizer()` functions automatically resolve paths relative to `ASSETS_DIR`.

**Sources:** [moonshine/__init__.py:4-5]()

## Development vs Deployment

The `useful-moonshine` package is optimized for:

| Aspect | Optimization |
|--------|--------------|
| **Primary Use** | Development, experimentation, training |
| **Performance** | Moderate (standard Keras execution) |
| **Flexibility** | High (full model access, gradient computation) |
| **Deployment** | Suitable for server-side with ample resources |

For deployment on resource-constrained devices (edge devices, embedded systems), the [ONNX Package](#6) provides optimized inference with 5x-15x speed improvements through:
- Operator fusion
- Quantization support
- Reduced memory footprint
- Cross-platform ONNX Runtime

**Sources:** [model-card.md:29-36]()

## Package Metadata

The package exposes version information through the `__version__` attribute:

```python
import moonshine

print(moonshine.__version__)  # e.g., "20241016"
```

This version identifier uses a date-based scheme (YYYYMMDD) indicating the release date of the package.

**Sources:** [moonshine/__init__.py:2](), [moonshine/version.py:1-2]()

---

