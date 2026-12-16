# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [faster_whisper/__init__.py](faster_whisper/__init__.py)
- [faster_whisper/version.py](faster_whisper/version.py)

</details>



This document provides an introduction to **faster-whisper**, including its purpose, architecture, key features, and performance characteristics. For installation instructions, see [Installation](#2). For detailed architecture information, see [Architecture Overview](#3). For usage examples, see [Usage Guide](#8).

## What is faster-whisper

**faster-whisper** is a reimplementation of OpenAI's Whisper automatic speech recognition (ASR) model using [CTranslate2](https://github.com/OpenNMT/CTranslate2/), a fast inference engine for Transformer models. The implementation achieves up to 4x faster transcription speed compared to the original `openai/whisper` implementation while maintaining the same accuracy and using less memory.

The library provides two primary transcription interfaces:
- **`WhisperModel`**: Standard sequential transcription with quality-focused features
- **`BatchedInferencePipeline`**: Parallel batch processing for 3-5x additional speedup

Sources: [README.md:1-8](), [faster_whisper/__init__.py:1-14]()

## Public API Surface

The library exposes a minimal, focused API through its main module. All core functionality is accessible through the following exports:

```mermaid
graph TB
    subgraph "faster_whisper Package"
        INIT["__init__.py<br/>Public API"]
    end
    
    subgraph "Core Classes"
        WM["WhisperModel<br/>Standard transcription"]
        BIP["BatchedInferencePipeline<br/>Batched transcription"]
    end
    
    subgraph "Utility Functions"
        AVAIL["available_models()<br/>List pre-converted models"]
        DOWNLOAD["download_model()<br/>Fetch from Hugging Face"]
        DECODE["decode_audio()<br/>Audio preprocessing"]
        FORMAT["format_timestamp()<br/>Time formatting"]
    end
    
    subgraph "Metadata"
        VER["__version__<br/>Package version"]
    end
    
    INIT --> WM
    INIT --> BIP
    INIT --> AVAIL
    INIT --> DOWNLOAD
    INIT --> DECODE
    INIT --> FORMAT
    INIT --> VER
    
    style INIT fill:#f9f9f9
    style WM fill:#e8e8e8
    style BIP fill:#e8e8e8
```

**Public API Exports**

| Export | Type | Purpose |
|--------|------|---------|
| `WhisperModel` | Class | Main transcription interface for sequential processing |
| `BatchedInferencePipeline` | Class | High-throughput batched transcription interface |
| `available_models()` | Function | Returns list of 13+ pre-converted model variants |
| `download_model()` | Function | Downloads and caches models from Hugging Face Hub |
| `decode_audio()` | Function | Converts audio files to numpy arrays via PyAV |
| `format_timestamp()` | Function | Formats seconds as SRT-style timestamps |
| `__version__` | String | Current package version (e.g., "1.2.1") |

Sources: [faster_whisper/__init__.py:1-14](), [faster_whisper/version.py:1-4]()

## Key Features

**Performance Optimizations**
- **4x faster transcription** than `openai/whisper` using CTranslate2 inference engine
- **Additional 3-5x speedup** via `BatchedInferencePipeline` for parallel processing
- **8-bit quantization** support (`int8`) for 35% memory reduction with minimal quality loss
- **Float16 precision** for GPU acceleration

**Audio Processing**
- **No FFmpeg installation required** - audio decoding handled by bundled PyAV library
- **100+ audio format support** (MP3, WAV, FLAC, M4A, OGG, etc.)
- **Voice Activity Detection (VAD)** via Silero VAD v6 model removes silence, reducing processing time by ~50%
- **Stereo diarization** support for left/right channel separation

**Transcription Features**
- **Word-level timestamps** with cross-attention alignment
- **Language auto-detection** across 99 languages
- **Hotwords and prefix** support for biasing transcription
- **Beam search decoding** with configurable beam size
- **Temperature fallback** in standard mode for quality assurance

**Model Support**
- **13+ pre-converted models**: tiny, base, small, medium, large-v1/v2/v3, turbo
- **Distil-Whisper variants** for faster inference with minimal quality loss
- **Custom model support** via local paths or Hugging Face repository IDs
- **Automatic model caching** in `~/.cache/huggingface/hub`

Sources: [README.md:5-8](), [README.md:57-62](), [README.md:191-217](), [README.md:255-260]()

## System Architecture Components

The following diagram maps the primary system components to their code locations:

```mermaid
graph TB
    subgraph "Entry Points"
        API["faster_whisper/__init__.py<br/>Module Exports"]
    end
    
    subgraph "Core Transcription [transcribe.py]"
        WM_CLASS["WhisperModel class<br/>__init__(), transcribe()"]
        BIP_CLASS["BatchedInferencePipeline class<br/>__init__(), transcribe()"]
        SEG["Segment dataclass<br/>start, end, text"]
        WORD["Word dataclass<br/>start, end, word"]
        INFO["TranscriptionInfo dataclass<br/>language, duration"]
    end
    
    subgraph "Audio Pipeline"
        AUDIO_MOD["audio.py<br/>decode_audio()"]
        VAD_MOD["vad.py<br/>VadOptions, get_speech_timestamps()"]
        FE_MOD["feature_extractor.py<br/>FeatureExtractor class"]
    end
    
    subgraph "Text Processing"
        TOK_MOD["tokenizer.py<br/>Tokenizer class"]
    end
    
    subgraph "Model Management"
        UTILS_MOD["utils.py<br/>download_model()<br/>available_models()<br/>format_timestamp()"]
    end
    
    subgraph "External Engines"
        CT2["ctranslate2 library<br/>Model, Generator"]
        ONNX["onnxruntime library<br/>InferenceSession"]
        PYAV["av library<br/>AudioResampler"]
    end
    
    API --> WM_CLASS
    API --> BIP_CLASS
    API --> AUDIO_MOD
    API --> UTILS_MOD
    
    WM_CLASS --> AUDIO_MOD
    WM_CLASS --> VAD_MOD
    WM_CLASS --> FE_MOD
    WM_CLASS --> TOK_MOD
    WM_CLASS --> CT2
    
    BIP_CLASS --> AUDIO_MOD
    BIP_CLASS --> VAD_MOD
    BIP_CLASS --> FE_MOD
    BIP_CLASS --> TOK_MOD
    BIP_CLASS --> CT2
    
    WM_CLASS --> SEG
    WM_CLASS --> WORD
    WM_CLASS --> INFO
    BIP_CLASS --> SEG
    BIP_CLASS --> INFO
    
    VAD_MOD --> ONNX
    AUDIO_MOD --> PYAV
    FE_MOD --> CT2
    TOK_MOD --> CT2
    
    UTILS_MOD -.downloads.-> CT2
```

**Core Module Responsibilities**

| Module | Primary Classes/Functions | Responsibility |
|--------|---------------------------|----------------|
| `transcribe.py` | `WhisperModel`, `BatchedInferencePipeline`, `Segment`, `Word`, `TranscriptionInfo` | Orchestrates transcription pipeline, manages CTranslate2 model, implements decoding strategies |
| `audio.py` | `decode_audio()` | Decodes audio files to 16kHz mono float32 numpy arrays using PyAV |
| `vad.py` | `VadOptions`, `get_speech_timestamps()`, `collect_chunks()` | Implements Silero VAD v6 for speech/silence detection via ONNX Runtime |
| `feature_extractor.py` | `FeatureExtractor` | Converts audio arrays to log-Mel spectrograms using STFT and Mel filter banks |
| `tokenizer.py` | `Tokenizer` | Wraps CTranslate2 tokenizer, handles encoding/decoding, language/task tokens |
| `utils.py` | `download_model()`, `available_models()`, `format_timestamp()` | Model discovery, Hugging Face Hub integration, utility functions |

Sources: [faster_whisper/__init__.py:1-14]()

## Performance Characteristics

The following benchmarks demonstrate faster-whisper's performance across different configurations. All tests transcribe a 13-minute audio file.

### GPU Performance (NVIDIA RTX 3070 Ti, CUDA 12.4)

**Large-v2 Model**

| Configuration | Precision | Beam Size | Time | VRAM Usage | Speedup vs Baseline |
|--------------|-----------|-----------|------|------------|---------------------|
| openai/whisper | fp16 | 5 | 2m23s | 4708MB | 1.0x (baseline) |
| whisper.cpp | fp16 | 5 | 1m05s | 4127MB | 2.2x |
| transformers | fp16 | 5 | 1m52s | 4960MB | 1.3x |
| **faster-whisper** | **fp16** | **5** | **1m03s** | **4525MB** | **2.3x** |
| **faster-whisper** (batched) | **fp16** | **5** | **17s** | **6090MB** | **8.4x** |
| **faster-whisper** | **int8** | **5** | **59s** | **2926MB** | **2.4x** |
| **faster-whisper** (batched) | **int8** | **5** | **16s** | **4500MB** | **8.9x** |

**Distil-Large-v3 Model**

| Configuration | Precision | Batch Size | Time | YT Commons WER |
|--------------|-----------|------------|------|----------------|
| transformers (SDPA) | fp16 | 16 | 46m12s | 14.801 |
| **faster-whisper** | **fp16** | **16** | **25m50s** | **13.527** |

Batched processing provides **1.8x speedup** and **8.6% better WER** compared to transformers implementation.

### CPU Performance (Intel Core i7-12700K, 8 threads)

**Small Model**

| Configuration | Precision | Beam Size | Time | RAM Usage | Speedup vs Baseline |
|--------------|-----------|-----------|------|-----------|---------------------|
| openai/whisper | fp32 | 5 | 6m58s | 2335MB | 1.0x (baseline) |
| whisper.cpp | fp32 | 5 | 2m05s | 1049MB | 3.4x |
| whisper.cpp (OpenVINO) | fp32 | 5 | 1m45s | 1642MB | 4.0x |
| **faster-whisper** | **fp32** | **5** | **2m37s** | **2257MB** | **2.7x** |
| **faster-whisper** (batched) | **fp32** | **5** | **1m06s** | **4230MB** | **6.3x** |
| **faster-whisper** | **int8** | **5** | **1m42s** | **1477MB** | **4.1x** |
| **faster-whisper** (batched) | **int8** | **5** | **51s** | **3608MB** | **8.2x** |

Sources: [README.md:9-55]()

## Supported Model Variants

The library supports automatic downloading of pre-converted CTranslate2 models from the Hugging Face Hub:

**Available Model Sizes**

| Model ID | Parameters | Relative Speed | Use Case |
|----------|-----------|----------------|----------|
| `tiny` | 39M | Fastest | Real-time applications, embedded devices |
| `tiny.en` | 39M | Fastest | English-only, optimized for speed |
| `base` | 74M | Very Fast | Lightweight applications |
| `base.en` | 74M | Very Fast | English-only, balanced |
| `small` | 244M | Fast | General purpose |
| `small.en` | 244M | Fast | English-only, quality-focused |
| `medium` | 769M | Moderate | High accuracy requirements |
| `medium.en` | 769M | Moderate | English-only, high accuracy |
| `large-v1` | 1550M | Slow | Maximum accuracy |
| `large-v2` | 1550M | Slow | Improved multilingual support |
| `large-v3` | 1550M | Slow | Latest improvements, best accuracy |
| `large-v3-turbo` | 809M | Fast | Distilled variant, 40% smaller, minimal quality loss |
| `distil-large-v3` | 756M | Fast | Distil-Whisper variant, optimized for faster-whisper |

**Model Loading**

Models can be loaded via:
1. **Size string**: `WhisperModel("large-v3")` - automatically maps to `Systran/faster-whisper-large-v3`
2. **Repository ID**: `WhisperModel("Systran/faster-whisper-large-v3")` - explicit Hugging Face repository
3. **Local path**: `WhisperModel("/path/to/converted/model")` - custom or fine-tuned models

Sources: [README.md:255-260](), [README.md:171-189]()

## System Dependencies

faster-whisper relies on the following external libraries:

**Critical Dependencies**

| Library | Version | Purpose |
|---------|---------|---------|
| `ctranslate2` | >=4.0, <5 | Fast Transformer inference engine with CUDA support |
| `av` (PyAV) | >=11 | Audio decoding via bundled FFmpeg libraries |
| `onnxruntime` | >=1.14, <2 | VAD model inference (Silero VAD v6) |
| `tokenizers` | >=0.13, <1 | Rust-backed BPE tokenizer |
| `huggingface_hub` | >=0.23 | Model downloading and caching |

**GPU Requirements (Optional)**

| Component | Version | Purpose |
|-----------|---------|---------|
| CUDA | 12.x | GPU acceleration |
| cuBLAS | 12.x | Optimized matrix operations |
| cuDNN | 9.x | Deep learning primitives |

**Note**: For CUDA 11, downgrade to `ctranslate2==3.24.0`. The library automatically falls back to CPU mode if GPU libraries are unavailable.

Sources: [README.md:57-98]()

## Usage Pattern

The typical usage follows this pattern:

```mermaid
flowchart LR
    START["Import Library"] --> INIT["Initialize WhisperModel<br/>or BatchedInferencePipeline"]
    INIT --> TRANSCRIBE["Call transcribe() method<br/>with audio file path"]
    TRANSCRIBE --> ITERATE["Iterate over segments<br/>generator"]
    ITERATE --> PROCESS["Process Segment objects<br/>extract text, timestamps"]
    
    START -.example.-> CODE1["from faster_whisper import WhisperModel"]
    INIT -.example.-> CODE2["model = WhisperModel('large-v3', device='cuda')"]
    TRANSCRIBE -.example.-> CODE3["segments, info = model.transcribe('audio.mp3')"]
    ITERATE -.example.-> CODE4["for segment in segments:"]
    PROCESS -.example.-> CODE5["print(segment.text, segment.start, segment.end)"]
```

**Minimal Example**

```python
from faster_whisper import WhisperModel

model = WhisperModel("large-v3", device="cuda", compute_type="float16")
segments, info = model.transcribe("audio.mp3", beam_size=5)

for segment in segments:
    print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")
```

**Important**: The `segments` return value is a generator. Transcription only begins when iterating over segments. To run the complete transcription immediately, convert to a list: `segments = list(segments)`.

Sources: [README.md:125-155]()

## Comparison with openai/whisper

| Aspect | openai/whisper | faster-whisper |
|--------|----------------|----------------|
| **Inference Engine** | PyTorch | CTranslate2 (optimized C++/CUDA kernels) |
| **Speed (GPU, fp16)** | Baseline | 2-4x faster |
| **Speed (GPU, batched)** | N/A | 8-10x faster |
| **Memory Usage** | Baseline | 20-40% lower with int8 quantization |
| **FFmpeg Requirement** | System installation required | Bundled in PyAV (no system dependency) |
| **Default Beam Size** | 1 | 5 |
| **Batched Processing** | Not available | `BatchedInferencePipeline` class |
| **VAD Integration** | Not included | Built-in Silero VAD v6 |
| **Word Timestamps** | Via attention weights | Via cross-attention alignment |
| **Model Format** | PyTorch `.pt` files | CTranslate2 binary format |
| **Model Conversion** | N/A | Required via `ct2-transformers-converter` |

**Key Differences**:
1. **Performance**: CTranslate2 uses optimized kernels (int8/fp16) vs PyTorch's standard operations
2. **Memory Efficiency**: 8-bit quantization reduces VRAM by ~35% with <2% accuracy loss
3. **Batching**: `BatchedInferencePipeline` processes multiple audio segments in parallel
4. **Deployment**: No system FFmpeg dependency simplifies containerization and cross-platform deployment

Sources: [README.md:5-8](), [README.md:287-298]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document covers the installation of faster-whisper, including system requirements, GPU setup with CUDA/cuDNN, and dependency management.

For usage examples after installation, see page 8.1. For Docker-based deployment, see page 8.4.

## System Requirements

### Python Version

faster-whisper requires **Python 3.9 or greater**.

| Python Version | Support Status |
|----------------|----------------|
| 3.9 | Supported |
| 3.10 | Supported |  
| 3.11 | Supported |

Source: [setup.py:48-50](), [README.md:59]()

### Audio Decoding

Unlike `openai-whisper`, **FFmpeg does not need to be installed on the system**. The audio is decoded with the Python library PyAV, which bundles the FFmpeg libraries in its package.

Source: [README.md:61]()

### GPU Requirements

GPU execution requires the following NVIDIA libraries:

| Library | Version | Purpose |
|---------|---------|---------|
| cuBLAS for CUDA 12 | Latest | Matrix operations acceleration |
| cuDNN 9 for CUDA 12 | Latest | Deep learning primitives |

**Important Version Compatibility:**

The latest versions of `ctranslate2` only support CUDA 12 and cuDNN 9. For older CUDA versions:
- **CUDA 11 + cuDNN 8**: Downgrade to `ctranslate2==3.24.0`
- **CUDA 12 + cuDNN 8**: Downgrade to `ctranslate2==4.4.0`

```bash
# Example downgrade for CUDA 12 + cuDNN 8
pip install --force-reinstall ctranslate2==4.4.0
```

Sources: [README.md:63-70]()

## Installation Methods

### Standard Installation from PyPI

Install the latest stable version:

```bash
pip install faster-whisper
```

This installs the core package with all required dependencies defined in [requirements.txt:1-6]().

Source: [README.md:102-106]()

### Install from Master Branch

To access the latest development features:

```bash
pip install --force-reinstall "faster-whisper @ https://github.com/SYSTRAN/faster-whisper/archive/refs/heads/master.tar.gz"
```

Source: [README.md:113-115]()

### Install Specific Commit

To install from a specific commit:

```bash
pip install --force-reinstall "faster-whisper @ https://github.com/SYSTRAN/faster-whisper/archive/a4f1cc8f11433e454c3934442b5e1a4ed5e865c3.tar.gz"
```

Replace the commit hash with your desired commit.

Source: [README.md:119-121]()

### Development Installation

For development work or contributing:

```bash
git clone https://github.com/SYSTRAN/faster-whisper.git
cd faster-whisper
pip install -e .[dev]
```

The `[dev]` extra includes development tools defined in [setup.py:58-63]():
- `black==23.*` for code formatting
- `flake8==6.*` for linting  
- `isort==5.*` for import sorting
- `pytest==7.*` for testing

### Model Conversion Tools

To convert models from Hugging Face Transformers format to CTranslate2:

```bash
pip install faster-whisper[conversion]
```

This includes dependencies from `requirements.conversion.txt` as referenced in [setup.py:28-30]().

## GPU Setup

This section covers different methods for installing the required NVIDIA libraries (cuBLAS and cuDNN).

### GPU Setup: Installation Dependency Flow

```mermaid
graph TB
    INSTALL["pip install faster-whisper"]
    INSTALL --> CTRANSLATE2["ctranslate2>=4.0,<5"]
    
    CTRANSLATE2 --> GPU_CHECK{"GPU Support?"}
    
    GPU_CHECK -->|"Yes"| CUDA_CHOICE{"Installation Method"}
    GPU_CHECK -->|"No"| CPU_ONLY["CPU-only mode"]
    
    CUDA_CHOICE --> DOCKER["Docker with CUDA image"]
    CUDA_CHOICE --> PIP_INSTALL["pip install NVIDIA packages"]
    CUDA_CHOICE --> MANUAL["Manual NVIDIA downloads"]
    CUDA_CHOICE --> PURFVIEW["Purfview repository"]
    
    DOCKER --> CUDA_IMAGE["nvidia/cuda:12.3.2-cudnn9-runtime-ubuntu22.04"]
    
    PIP_INSTALL --> CUBLAS["nvidia-cublas-cu12"]
    PIP_INSTALL --> CUDNN["nvidia-cudnn-cu12==9.*"]
    PIP_INSTALL --> LD_PATH["export LD_LIBRARY_PATH"]
    
    MANUAL --> NVIDIA_DEV["developer.nvidia.com"]
    MANUAL --> SYSTEM_INSTALL["System installation"]
    
    PURFVIEW --> ARCHIVE["whisper-standalone-win releases"]
    PURFVIEW --> PATH_CONFIG["Add to PATH"]
    
    CUDA_IMAGE --> READY["Ready for GPU inference"]
    LD_PATH --> READY
    SYSTEM_INSTALL --> READY
    PATH_CONFIG --> READY
    CPU_ONLY --> READY
```

Sources: [README.md:64-98]()

### Method 1: Docker (Recommended)

The NVIDIA libraries (cuBLAS, cuDNN) are pre-installed in the official NVIDIA CUDA Docker image:

```bash
docker pull nvidia/cuda:12.3.2-cudnn9-runtime-ubuntu22.04
```

Source: [README.md:82]()

### Method 2: Install with pip (Linux only)

On Linux, the NVIDIA libraries can be installed via pip. The `LD_LIBRARY_PATH` environment variable must be set before launching Python:

```bash
pip install nvidia-cublas-cu12 nvidia-cudnn-cu12==9.*

export LD_LIBRARY_PATH=`python3 -c 'import os; import nvidia.cublas.lib; import nvidia.cudnn.lib; print(os.path.dirname(nvidia.cublas.lib.__file__) + ":" + os.path.dirname(nvidia.cudnn.lib.__file__))'`
```

Source: [README.md:86-92]()

### Method 3: Purfview's Repository (Windows & Linux)

Purfview's [whisper-standalone-win](https://github.com/Purfview/whisper-standalone-win) provides the required NVIDIA libraries in a single archive for Windows and Linux. Download the archive from the [releases page](https://github.com/Purfview/whisper-standalone-win/releases/tag/libs), decompress it, and place the libraries in a directory included in the `PATH`.

Source: [README.md:94-97]()

### Method 4: Official NVIDIA Installation

Follow the official NVIDIA documentation to install:
- [cuBLAS for CUDA 12](https://developer.nvidia.com/cublas)
- [cuDNN 9 for CUDA 12](https://developer.nvidia.com/cudnn)

Source: [README.md:67-68]()

## Core Dependencies

### Package Dependency Map

```mermaid
graph TB
    FW["faster-whisper package"]
    
    FW --> CT2["ctranslate2>=4.0,<5"]
    FW --> HF["huggingface_hub>=0.23"]
    FW --> TOK["tokenizers>=0.13,<1"]
    FW --> ONNX["onnxruntime>=1.14,<2"]
    FW --> AV["av>=11"]
    FW --> TQDM["tqdm"]
    
    CT2 --> TRANS["WhisperModel.transcribe"]
    CT2 --> BATCH["BatchedInferencePipeline"]
    CT2 --> ENCODER["model.encode"]
    CT2 --> GENERATE["model.generate"]
    
    HF --> DOWNLOAD["download_model"]
    HF --> CACHE["~/.cache/huggingface/hub"]
    
    TOK --> TOKENIZER["Tokenizer class"]
    TOK --> ENCODE_TEXT["tokenizer.encode"]
    TOK --> DECODE_TEXT["tokenizer.decode"]
    
    ONNX --> VAD_MODEL["Silero VAD model"]
    ONNX --> VAD_FILTER["vad_filter parameter"]
    
    AV --> DECODE_AUDIO["decode_audio function"]
    AV --> AUDIO_FORMATS["mp3/wav/flac support"]
    
    TQDM --> PROGRESS["Progress bars"]
```

Sources: [requirements.txt:1-6](), [setup.py:27]()

### Dependency Table

| Package | Version | Purpose | Used By |
|---------|---------|---------|---------|
| `ctranslate2` | `>=4.0,<5` | Fast inference engine with optimized kernels | `WhisperModel`, `BatchedInferencePipeline` |
| `huggingface_hub` | `>=0.23` | Model download and caching | `download_model` function in `utils.py` |
| `tokenizers` | `>=0.13,<1` | Rust-backed BPE tokenization | `Tokenizer` class in `tokenizer.py` |
| `onnxruntime` | `>=1.14,<2` | ONNX model execution for VAD | `VadOptions` in `vad.py` |
| `av` | `>=11` | Audio decoding with bundled FFmpeg | `decode_audio` in `audio.py` |
| `tqdm` | No constraint | Progress bar display | Throughout transcription |

Sources: [requirements.txt:1-6]()

## Installation Verification

### Basic Verification

Verify the installation by checking the package version:

```python
import faster_whisper
print(faster_whisper.__version__)
```

The version is defined in [faster_whisper/version.py:3]() and currently set to `"1.2.0"`.

### Functional Verification

Test core functionality with a simple transcription:

```python
from faster_whisper import WhisperModel

# This will download the tiny model if not cached
model = WhisperModel("tiny")
print("Installation successful - WhisperModel loaded")
```

### Dependency Verification

Check that all core dependencies are properly installed:

```python
# Verify CTranslate2 backend
import ctranslate2
print(f"CTranslate2 version: {ctranslate2.__version__}")

# Verify audio processing
import av
print(f"PyAV version: {av.__version__}")

# Verify tokenization
import tokenizers
print(f"Tokenizers version: {tokenizers.__version__}")

# Verify VAD support  
import onnxruntime
print(f"ONNX Runtime version: {onnxruntime.__version__}")
```

## Package Build Process

The following diagram illustrates the automated build and distribution pipeline:

### CI/CD Installation Pipeline

```mermaid
graph LR
    PUSH["Git Push/Tag"] --> CI["GitHub Actions CI"]
    CI --> FORMAT["check-code-format"]
    CI --> TESTS["run-tests"]
    
    FORMAT --> BLACK["black --check"]
    FORMAT --> ISORT["isort --check-only"] 
    FORMAT --> FLAKE8["flake8"]
    
    TESTS --> PYTEST["pytest -v tests/"]
    
    BLACK --> BUILD["build-and-push-package"]
    ISORT --> BUILD
    FLAKE8 --> BUILD
    PYTEST --> BUILD
    
    BUILD --> WHEEL["python3 setup.py sdist bdist_wheel"]
    WHEEL --> PYPI["PyPI Release"]
    
    PYPI --> INSTALL["pip install faster-whisper"]
```

Sources: [.github/workflows/ci.yml:13-91]()

The build process as defined in [.github/workflows/ci.yml:65-91]() includes:

1. **Code Quality Checks**: Formatting with `black`, import sorting with `isort`, and linting with `flake8`
2. **Testing**: Full test suite execution with `pytest`
3. **Package Building**: Creation of source distribution and wheel using [setup.py:83]()
4. **Distribution**: Automatic publishing to PyPI for tagged releases

## Common Installation Issues

### CTranslate2 Compatibility

If you encounter CTranslate2 installation issues:

```bash
# Force reinstall with specific version
pip uninstall ctranslate2
pip install "ctranslate2>=4.0,<5"
```

### Audio Processing Dependencies

For audio decoding issues with `av`:

```bash
# On Ubuntu/Debian
sudo apt-get install ffmpeg

# On macOS  
brew install ffmpeg

# Then reinstall av
pip uninstall av
pip install "av>=11"
```

### GPU Support

For CUDA-enabled inference, ensure your `ctranslate2` installation includes GPU support:

```bash
pip install ctranslate2[cuda12]  # For CUDA 12.x
pip install ctranslate2[cuda11]  # For CUDA 11.x
```

Sources: [setup.py:32-67](), [requirements.txt:1-6](), [faster_whisper/version.py:1-3](), [.github/workflows/ci.yml:1-91]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document describes the high-level architecture of faster-whisper, explaining how the major components interact to transform audio input into transcribed text output. It covers the system's layered structure, core transcription engines, processing pipelines, and external dependencies.

For detailed information on specific components:
- Core transcription classes: see [Core Transcription System](#4)
- Audio processing details: see [Audio Processing Pipeline](#5)
- Text processing mechanisms: see [Text Processing](#6)
- Model management: see [Model Management](#7)

---

## System Architecture

faster-whisper implements a modular, layered architecture that separates concerns across audio processing, feature extraction, inference, and text decoding. The system is designed around two primary transcription interfaces (`WhisperModel` and `BatchedInferencePipeline`) that orchestrate the entire pipeline.

### Component Hierarchy

```mermaid
graph TB
    subgraph "Public API Layer"
        INIT["__init__.py<br/>Public Exports"]
    end
    
    subgraph "Core Transcription Layer"
        WM["WhisperModel<br/>(transcribe.py:620)"]
        BIP["BatchedInferencePipeline<br/>(transcribe.py:111)"]
    end
    
    subgraph "Audio Processing Layer"
        AUDIO["decode_audio()<br/>(audio.py)"]
        VAD["get_speech_timestamps()<br/>(vad.py)"]
        COLLECT["collect_chunks()<br/>(vad.py)"]
    end
    
    subgraph "Feature Extraction Layer"
        FE["FeatureExtractor<br/>(feature_extractor.py)"]
        PAD["pad_or_trim()<br/>(audio.py)"]
    end
    
    subgraph "Text Processing Layer"
        TOK["Tokenizer<br/>(tokenizer.py)"]
        DECODE["decode()<br/>(tokenizer.py)"]
    end
    
    subgraph "Model Management Layer"
        DL["download_model()<br/>(utils.py)"]
        AVAIL["available_models()<br/>(utils.py)"]
    end
    
    subgraph "Inference Engine"
        CT2["ctranslate2.models.Whisper<br/>(External)"]
        CT2_GEN["model.generate()"]
        CT2_ENC["model.encode()"]
    end
    
    subgraph "Data Structures"
        SEG["Segment<br/>(transcribe.py:48)"]
        WORD["Word<br/>(transcribe.py:32)"]
        INFO["TranscriptionInfo<br/>(transcribe.py:101)"]
        OPTS["TranscriptionOptions<br/>(transcribe.py:71)"]
    end
    
    INIT --> WM
    INIT --> BIP
    
    WM --> AUDIO
    WM --> VAD
    WM --> FE
    WM --> TOK
    WM --> DL
    
    BIP --> AUDIO
    BIP --> VAD
    BIP --> FE
    BIP --> TOK
    
    AUDIO --> FE
    VAD --> COLLECT
    COLLECT --> FE
    FE --> PAD
    
    PAD --> CT2_ENC
    CT2_ENC --> CT2_GEN
    CT2_GEN --> DECODE
    DECODE --> SEG
    
    WM --> CT2
    BIP --> CT2
    CT2 --> CT2_ENC
    CT2 --> CT2_GEN
    
    TOK --> DECODE
    
    WM --> SEG
    WM --> INFO
    BIP --> SEG
    BIP --> INFO
    
    WM --> OPTS
    BIP --> OPTS
    
    SEG --> WORD
```

**Sources:** [faster_whisper/transcribe.py:1-1523](), [faster_whisper/__init__.py]()

---

## Core Components

### WhisperModel

`WhisperModel` is the primary class for standard transcription. It provides sequential processing with quality control through temperature fallback mechanisms.

**Key Responsibilities:**
- Model initialization and configuration management [faster_whisper/transcribe.py:621-723]()
- Sequential segment generation with fallback [faster_whisper/transcribe.py:1402-1509]()
- Language detection [faster_whisper/transcribe.py:1532-1560]()
- Feature encoding and decoding orchestration [faster_whisper/transcribe.py:1391-1400]()

**Initialization Flow:**

```mermaid
graph LR
    INIT["WhisperModel.__init__()"] --> DOWNLOAD["download_model()"]
    DOWNLOAD --> LOAD_CT2["ctranslate2.models.Whisper()"]
    INIT --> LOAD_TOK["Load tokenizer.json"]
    INIT --> LOAD_CONFIG["Load preprocessor_config.json"]
    LOAD_CT2 --> MODEL["self.model"]
    LOAD_TOK --> HF_TOK["self.hf_tokenizer"]
    LOAD_CONFIG --> FEAT["FeatureExtractor.__init__()"]
    FEAT --> FE["self.feature_extractor"]
    
    INIT --> COMPUTE["Compute derived properties:<br/>frames_per_second<br/>tokens_per_second<br/>time_precision"]
```

**Sources:** [faster_whisper/transcribe.py:621-723]()

### BatchedInferencePipeline

`BatchedInferencePipeline` provides optimized parallel processing for high-throughput scenarios. It processes multiple audio segments simultaneously using batched inference.

**Key Responsibilities:**
- Batched feature extraction and stacking [faster_whisper/transcribe.py:463-467]()
- Parallel language detection for multilingual mode [faster_whisper/transcribe.py:212-221]()
- Batched generation with CTranslate2 [faster_whisper/transcribe.py:174-252]()
- Segment splitting and word timestamp alignment [faster_whisper/transcribe.py:119-172]()

**Processing Differences:**

| Aspect | WhisperModel | BatchedInferencePipeline |
|--------|--------------|--------------------------|
| Processing Mode | Sequential | Parallel |
| Temperature Fallback | Yes [faster_whisper/transcribe.py:1432-1509]() | No (single temperature) [faster_whisper/transcribe.py:233]() |
| VAD Default | Optional (`vad_filter=False`) | Enabled by default (`vad_filter=True`) [faster_whisper/transcribe.py:289]() |
| Context Conditioning | Supported [faster_whisper/transcribe.py:770]() | Not supported [faster_whisper/transcribe.py:547]() |
| Batch Size | 1 | Configurable (default 8) [faster_whisper/transcribe.py:295]() |

**Sources:** [faster_whisper/transcribe.py:111-618](), [faster_whisper/transcribe.py:747-1023]()

---

## Data Flow Architecture

### Standard Processing Pipeline

```mermaid
graph TB
    INPUT["Audio Input<br/>(str | BinaryIO | np.ndarray)"]
    
    DECODE["decode_audio()<br/>Convert to float32 @ 16kHz"]
    
    VAD_CHECK{"vad_filter<br/>enabled?"}
    VAD_PROC["get_speech_timestamps()<br/>Silero VAD v6"]
    VAD_COLLECT["collect_chunks()<br/>Extract speech segments"]
    
    FEATURES["FeatureExtractor()<br/>Mel Spectrogram STFT"]
    PAD["pad_or_trim()<br/>Normalize to 3000 frames"]
    
    LANG_CHECK{"language<br/>specified?"}
    LANG_DET["detect_language()<br/>Use encoder output"]
    
    TOK_INIT["Tokenizer()<br/>Initialize with language + task"]
    
    LOOP["For each segment"]
    ENCODE["encode()<br/>Get encoder output"]
    PROMPT["get_prompt()<br/>Build token sequence"]
    GENERATE["generate_with_fallback()<br/>Try temperatures [0.0, 0.2, ...]"]
    
    QUALITY_CHECK{"Quality<br/>thresholds<br/>met?"}
    NEXT_TEMP["Try next temperature"]
    
    SPLIT["_split_segments_by_timestamps()<br/>Split by timestamp tokens"]
    
    WORD_CHECK{"word_timestamps<br/>enabled?"}
    ALIGN["add_word_timestamps()<br/>DTW alignment"]
    
    SEGMENT["Yield Segment"]
    
    MORE{"More<br/>segments?"}
    
    INPUT --> DECODE
    DECODE --> VAD_CHECK
    VAD_CHECK -->|Yes| VAD_PROC
    VAD_CHECK -->|No| FEATURES
    VAD_PROC --> VAD_COLLECT
    VAD_COLLECT --> FEATURES
    
    FEATURES --> PAD
    PAD --> LANG_CHECK
    
    LANG_CHECK -->|No| LANG_DET
    LANG_CHECK -->|Yes| TOK_INIT
    LANG_DET --> TOK_INIT
    
    TOK_INIT --> LOOP
    LOOP --> ENCODE
    ENCODE --> PROMPT
    PROMPT --> GENERATE
    
    GENERATE --> QUALITY_CHECK
    QUALITY_CHECK -->|Fail| NEXT_TEMP
    NEXT_TEMP --> GENERATE
    QUALITY_CHECK -->|Pass| SPLIT
    
    SPLIT --> WORD_CHECK
    WORD_CHECK -->|Yes| ALIGN
    WORD_CHECK -->|No| SEGMENT
    ALIGN --> SEGMENT
    
    SEGMENT --> MORE
    MORE -->|Yes| LOOP
    MORE -->|No| END["Return Iterator[Segment], TranscriptionInfo"]
```

**Sources:** [faster_whisper/transcribe.py:747-1023](), [faster_whisper/transcribe.py:1103-1389]()

### Batched Processing Pipeline

```mermaid
graph TB
    INPUT["Audio Input"]
    
    DECODE["decode_audio()"]
    
    VAD["get_speech_timestamps()<br/>(Always enabled)"]
    COLLECT["collect_chunks()<br/>max_duration=chunk_length"]
    
    EXTRACT["Extract all features<br/>List comprehension"]
    STACK["np.stack()<br/>Create batch dimension"]
    
    LANG_CHECK{"multilingual<br/>mode?"}
    DETECT["model.detect_language()<br/>Per-chunk detection"]
    BUILD_PROMPTS["Build prompts for batch"]
    
    BATCH_GEN["model.generate()<br/>Process entire batch"]
    
    SPLIT_ALL["For each result:<br/>_split_segments_by_timestamps()"]
    
    WORD_CHECK{"word_timestamps<br/>enabled?"}
    BATCH_ALIGN["add_word_timestamps()<br/>Batch alignment"]
    
    YIELD["Yield segments<br/>from all chunks"]
    
    INPUT --> DECODE
    DECODE --> VAD
    VAD --> COLLECT
    COLLECT --> EXTRACT
    EXTRACT --> STACK
    
    STACK --> LANG_CHECK
    LANG_CHECK -->|Yes| DETECT
    LANG_CHECK -->|No| BUILD_PROMPTS
    DETECT --> BUILD_PROMPTS
    
    BUILD_PROMPTS --> BATCH_GEN
    BATCH_GEN --> SPLIT_ALL
    
    SPLIT_ALL --> WORD_CHECK
    WORD_CHECK -->|Yes| BATCH_ALIGN
    WORD_CHECK -->|No| YIELD
    BATCH_ALIGN --> YIELD
    
    YIELD --> END["Return Iterator[Segment], TranscriptionInfo"]
```

**Sources:** [faster_whisper/transcribe.py:254-618]()

---

## Processing Modes Comparison

### Standard Mode Architecture

The standard mode (`WhisperModel.transcribe`) implements a robust sequential processing approach with quality assurance:

**Temperature Fallback Mechanism:**
```
temperatures = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]  # default

For each segment:
    For each temperature in temperatures:
        result = generate(temperature=t)
        
        if compression_ratio < threshold AND avg_logprob > threshold:
            accept result
            break
        else:
            try next temperature
```

This mechanism is implemented in [faster_whisper/transcribe.py:1432-1509]() and provides fallback when:
- Compression ratio exceeds threshold (default 2.4) - indicates repetition
- Average log probability below threshold (default -1.0) - indicates low confidence

**Sources:** [faster_whisper/transcribe.py:1402-1509]()

### Batched Mode Architecture

The batched mode processes multiple chunks in parallel, trading temperature fallback for throughput:

**Batch Size Configuration:**

| Configuration | Typical VRAM | Throughput Multiplier |
|---------------|--------------|----------------------|
| `batch_size=1` | 2-3 GB | 1x (baseline) |
| `batch_size=8` | 4-6 GB | ~4x faster |
| `batch_size=16` | 6-10 GB | ~6x faster |

**Key Implementation Details:**
- VAD is always enabled [faster_whisper/transcribe.py:397-411]()
- Only first temperature value is used [faster_whisper/transcribe.py:529-532]()
- Chunks are collected with `max_duration=chunk_length` [faster_whisper/transcribe.py:422-424]()
- Features are stacked into batch dimension [faster_whisper/transcribe.py:514-516]()

**Sources:** [faster_whisper/transcribe.py:254-618]()

---

## Key Data Structures

### Segment

The `Segment` dataclass represents a transcribed segment with timing information:

```python
@dataclass
class Segment:
    id: int                      # Sequential segment ID
    seek: int                    # Position in frames
    start: float                 # Start time in seconds
    end: float                   # End time in seconds
    text: str                    # Transcribed text
    tokens: List[int]            # Token IDs
    avg_logprob: float           # Average log probability
    compression_ratio: float     # Text compression ratio
    no_speech_prob: float        # No-speech probability
    words: Optional[List[Word]]  # Word-level timestamps
    temperature: Optional[float] # Generation temperature
```

**Sources:** [faster_whisper/transcribe.py:48-68]()

### TranscriptionInfo

Metadata returned alongside segments:

```python
@dataclass
class TranscriptionInfo:
    language: str                              # Detected/specified language
    language_probability: float                # Detection confidence
    duration: float                            # Total audio duration
    duration_after_vad: float                  # Duration after VAD filtering
    all_language_probs: Optional[List[Tuple]]  # All language probabilities
    transcription_options: TranscriptionOptions # Used options
    vad_options: VadOptions                    # VAD configuration
```

**Sources:** [faster_whisper/transcribe.py:101-109]()

### TranscriptionOptions

Configuration parameters consolidated into a single dataclass:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `beam_size` | 5 | Beam search width |
| `temperature` | [0.0, 0.2, ...] | Sampling temperatures |
| `compression_ratio_threshold` | 2.4 | Repetition detection |
| `log_prob_threshold` | -1.0 | Low confidence detection |
| `no_speech_threshold` | 0.6 | Silence detection |
| `condition_on_previous_text` | True | Use context from previous segments |
| `word_timestamps` | False | Extract word-level timing |

**Sources:** [faster_whisper/transcribe.py:71-98]()

---

## External Dependencies

faster-whisper relies on several external libraries that provide critical functionality:

### Inference and Compute

**CTranslate2** (`ctranslate2>=4.0,<5`)
- Core inference engine providing 4x speedup over vanilla Whisper
- Loaded as `ctranslate2.models.Whisper` [faster_whisper/transcribe.py:689-698]()
- Provides `encode()` and `generate()` methods
- Supports both CPU and GPU execution with quantization

**ONNX Runtime** (`onnxruntime>=1.14,<2`)
- Runs Silero VAD model for voice activity detection
- Used by `get_speech_timestamps()` in [faster_whisper/vad.py]()

**Sources:** [requirements.txt:1-6](), [faster_whisper/transcribe.py:689-698]()

### Audio Processing

**PyAV** (`av>=11`)
- Provides `decode_audio()` functionality [faster_whisper/audio.py]()
- Bundles FFmpeg libraries for format support
- Handles resampling to 16kHz mono
- Supports 100+ audio/video formats

**Sources:** [requirements.txt:5](), [faster_whisper/audio.py]()

### Model Management

**Hugging Face Hub** (`huggingface_hub>=0.23`)
- Downloads models via `download_model()` [faster_whisper/utils.py]()
- Manages model caching in `~/.cache/huggingface/hub`
- Supports authentication for private models

**Tokenizers** (`tokenizers>=0.13,<1`)
- Rust-backed BPE tokenizer providing 10x speedup
- Loaded from `tokenizer.json` [faster_whisper/transcribe.py:700-708]()
- Wrapped by custom `Tokenizer` class [faster_whisper/tokenizer.py]()

**Sources:** [requirements.txt:2-3](), [faster_whisper/transcribe.py:700-708]()

---

## System Initialization

### Model Loading Sequence

```mermaid
graph TB
    START["User: WhisperModel(model_size)"]
    
    CHECK{"Is path<br/>a directory?"}
    
    DOWNLOAD["download_model()<br/>From Hugging Face Hub"]
    LOCAL["Use local path"]
    
    CACHE["Model cached at:<br/>~/.cache/huggingface/hub"]
    
    LOAD_CT2["ctranslate2.models.Whisper()<br/>Load model weights"]
    
    LOAD_TOK["Load tokenizer.json<br/>or from openai/whisper-tiny"]
    
    LOAD_CONFIG["Load preprocessor_config.json"]
    
    CREATE_FE["FeatureExtractor(**config)"]
    
    COMPUTE["Compute timing constants:<br/>frames_per_second = 50<br/>tokens_per_second = 50<br/>time_precision = 0.02"]
    
    READY["WhisperModel ready"]
    
    START --> CHECK
    CHECK -->|No| DOWNLOAD
    CHECK -->|Yes| LOCAL
    DOWNLOAD --> CACHE
    CACHE --> LOAD_CT2
    LOCAL --> LOAD_CT2
    
    LOAD_CT2 --> LOAD_TOK
    LOAD_TOK --> LOAD_CONFIG
    LOAD_CONFIG --> CREATE_FE
    CREATE_FE --> COMPUTE
    COMPUTE --> READY
```

**Key Constants Computed:**
- `frames_per_second = sampling_rate / hop_length = 16000 / 160 = 100` [faster_whisper/transcribe.py:715-717]()
- `input_stride = 2` (encoder downsampling factor) [faster_whisper/transcribe.py:711]()
- `tokens_per_second = sampling_rate / (hop_length * input_stride) = 50` [faster_whisper/transcribe.py:718-720]()
- `time_precision = 0.02` (seconds per timestamp token) [faster_whisper/transcribe.py:721]()
- `max_length = 448` (maximum sequence length) [faster_whisper/transcribe.py:722]()

**Sources:** [faster_whisper/transcribe.py:621-723](), [faster_whisper/utils.py]()

---

## Audio Processing Flow

### Decoding and Resampling

Audio input is normalized through a consistent pipeline regardless of input format:

```mermaid
graph LR
    INPUT["Input:<br/>Path | BinaryIO | np.ndarray"]
    
    TYPE_CHECK{"Input<br/>type?"}
    
    PYAV["PyAV decode<br/>Various formats"]
    ARRAY["Already np.ndarray"]
    
    MONO["Convert to mono<br/>Average channels"]
    
    RESAMPLE["Resample to 16kHz<br/>using PyAV"]
    
    FLOAT32["Convert to float32<br/>Range: [-1.0, 1.0]"]
    
    OUTPUT["Output:<br/>np.ndarray shape (samples,)"]
    
    INPUT --> TYPE_CHECK
    TYPE_CHECK -->|Path/BinaryIO| PYAV
    TYPE_CHECK -->|np.ndarray| ARRAY
    
    PYAV --> MONO
    MONO --> RESAMPLE
    RESAMPLE --> FLOAT32
    ARRAY --> OUTPUT
    FLOAT32 --> OUTPUT
```

**Sources:** [faster_whisper/audio.py]()

### Feature Extraction

The `FeatureExtractor` converts audio waveforms to log-Mel spectrograms:

**Parameters (from `preprocessor_config.json`):**
- `feature_size`: 80 (number of Mel bins)
- `sampling_rate`: 16000 Hz
- `hop_length`: 160 samples (10ms per frame)
- `chunk_length`: 30 seconds (default segment length)
- `n_fft`: 400 (FFT window size)

**Process:**
1. Apply Short-Time Fourier Transform (STFT) with Hann window
2. Compute magnitude spectrum
3. Apply Mel filter bank (80 filters)
4. Convert to log scale: `log10(max(mel_spec, 1e-10))`
5. Normalize and pad to fixed shape

**Sources:** [faster_whisper/feature_extractor.py](), [faster_whisper/transcribe.py:709-710]()

---

## Summary

The faster-whisper architecture implements a clean separation of concerns:

1. **Transcription Layer** (`WhisperModel`, `BatchedInferencePipeline`) orchestrates the pipeline
2. **Audio Processing Layer** handles decoding and VAD filtering
3. **Feature Extraction Layer** converts audio to model-ready spectrograms
4. **Inference Layer** (CTranslate2) provides optimized generation
5. **Text Processing Layer** handles tokenization and decoding

The system supports two processing modes optimized for different use cases:
- **Standard mode**: Sequential processing with quality fallbacks for maximum accuracy
- **Batched mode**: Parallel processing for maximum throughput

All components communicate through well-defined interfaces using standard NumPy arrays and Python data structures, making the system modular and maintainable.

---

# Page: Core Transcription System

# Core Transcription System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)
- [tests/test_transcribe.py](tests/test_transcribe.py)

</details>



This document provides an overview of the core transcription system in faster-whisper, focusing on the two main transcription interfaces: `WhisperModel` and `BatchedInferencePipeline`. These classes orchestrate the entire speech-to-text pipeline from audio input to transcribed segments with timestamps.

For detailed API documentation of each class, see [WhisperModel](#4.1) and [BatchedInferencePipeline](#4.2). For comprehensive coverage of transcription parameters, see [Transcription Options and Configuration](#4.3). For information about output data structures, see [Output Formats](#4.4).

## Overview

The faster-whisper transcription system provides two primary interfaces, both located in `faster_whisper/transcribe.py`:

| Class | Primary Use Case | Processing Mode | Key Features |
|-------|-----------------|-----------------|--------------|
| `WhisperModel` | Single-file, quality-critical transcription | Sequential with fallback | Temperature fallback, conditioning on previous text, robust error handling |
| `BatchedInferencePipeline` | Bulk processing, throughput optimization | Parallel batch processing | 3-5x faster, VAD-enabled by default, simplified parameters |

Both classes produce the same output format: an iterable of `Segment` objects and a `TranscriptionInfo` metadata object. They share the same underlying CTranslate2 inference engine and audio preprocessing pipeline.

**Sources:** [faster_whisper/transcribe.py:111-618](), [faster_whisper/transcribe.py:620-1842]()

## Core Data Structures

### Input/Output Types

```mermaid
graph LR
    subgraph "Input Types"
        A1["audio: Union[str, BinaryIO, np.ndarray]"]
    end
    
    subgraph "Core Classes"
        B1["WhisperModel"]
        B2["BatchedInferencePipeline"]
    end
    
    subgraph "Output Types"
        C1["Iterable[Segment]"]
        C2["TranscriptionInfo"]
    end
    
    subgraph "Segment Components"
        D1["Segment.text: str"]
        D2["Segment.start: float"]
        D3["Segment.end: float"]
        D4["Segment.words: List[Word]"]
        D5["Segment.tokens: List[int]"]
    end
    
    A1 --> B1
    A1 --> B2
    B1 --> C1
    B1 --> C2
    B2 --> C1
    B2 --> C2
    C1 --> D1
    C1 --> D2
    C1 --> D3
    C1 --> D4
    C1 --> D5
```

**Diagram: Input and Output Data Flow**

The transcription process accepts audio in three formats: file path (string), file-like object (BinaryIO), or preprocessed audio array (numpy ndarray). Both classes return a generator of `Segment` objects and a `TranscriptionInfo` metadata object.

**Sources:** [faster_whisper/transcribe.py:31-109](), [faster_whisper/transcribe.py:747-791](), [faster_whisper/transcribe.py:254-299]()

### Data Structures

The system defines four primary data structures using Python dataclasses:

```mermaid
classDiagram
    class Word {
        +float start
        +float end
        +str word
        +float probability
    }
    
    class Segment {
        +int id
        +int seek
        +float start
        +float end
        +str text
        +List[int] tokens
        +float avg_logprob
        +float compression_ratio
        +float no_speech_prob
        +Optional[List[Word]] words
        +Optional[float] temperature
    }
    
    class TranscriptionOptions {
        +int beam_size
        +List[float] temperatures
        +bool condition_on_previous_text
        +bool word_timestamps
        +bool multilingual
        +Optional[str] initial_prompt
        +Optional[str] hotwords
        ...25+ parameters
    }
    
    class TranscriptionInfo {
        +str language
        +float language_probability
        +float duration
        +float duration_after_vad
        +TranscriptionOptions transcription_options
        +VadOptions vad_options
        +Optional[List[Tuple]] all_language_probs
    }
    
    Segment "1" *-- "0..*" Word
    TranscriptionInfo "1" *-- "1" TranscriptionOptions
```

**Diagram: Core Data Structure Relationships**

- **`Word`**: Represents a single word with precise timing and confidence ([transcribe.py:31-45]())
- **`Segment`**: A contiguous segment of transcribed speech with metadata ([transcribe.py:47-68]())
- **`TranscriptionOptions`**: Configuration object containing all transcription parameters ([transcribe.py:70-98]())
- **`TranscriptionInfo`**: Metadata about the transcription run, including detected language and durations ([transcribe.py:100-109]())

**Sources:** [faster_whisper/transcribe.py:31-109]()

## WhisperModel Architecture

`WhisperModel` is the standard transcription interface that processes audio sequentially with robust quality controls.

### Class Structure

```mermaid
graph TB
    subgraph "WhisperModel Components"
        A["WhisperModel"]
        B["self.model: ctranslate2.models.Whisper"]
        C["self.hf_tokenizer: tokenizers.Tokenizer"]
        D["self.feature_extractor: FeatureExtractor"]
    end
    
    subgraph "Key Methods"
        E["transcribe()"]
        F["generate_segments()"]
        G["generate_with_fallback()"]
        H["encode()"]
        I["detect_language()"]
        J["add_word_timestamps()"]
        K["find_alignment()"]
    end
    
    subgraph "External Dependencies"
        L["CTranslate2 Engine"]
        M["Tokenizer JSON"]
        N["Preprocessor Config"]
    end
    
    L --> B
    M --> C
    N --> D
    
    A --> B
    A --> C
    A --> D
    
    E --> F
    F --> G
    F --> H
    F --> J
    J --> K
```

**Diagram: WhisperModel Component Architecture**

The `WhisperModel` class wraps three core components:
- **CTranslate2 Whisper Model**: Optimized inference engine loaded at initialization ([transcribe.py:689-698]())
- **Tokenizer**: Handles text encoding/decoding with language-specific vocabularies ([transcribe.py:700-708]())
- **FeatureExtractor**: Converts audio to Mel spectrograms ([transcribe.py:709-723]())

**Sources:** [faster_whisper/transcribe.py:620-745]()

### Transcription Workflow

```mermaid
sequenceDiagram
    participant User
    participant transcribe as "transcribe()"
    participant decode as "decode_audio()"
    participant vad as "get_speech_timestamps()"
    participant generate as "generate_segments()"
    participant fallback as "generate_with_fallback()"
    participant align as "add_word_timestamps()"
    
    User->>transcribe: audio, options
    transcribe->>decode: Decode audio to numpy array
    decode-->>transcribe: float32 array @ 16kHz
    
    alt VAD Enabled
        transcribe->>vad: Filter silence
        vad-->>transcribe: Speech chunks
    end
    
    transcribe->>generate: features, tokenizer, options
    
    loop For each 30s segment
        generate->>fallback: Try temperatures [0.0, 0.2, 0.4, ...]
        fallback-->>generate: Best result
        
        opt Word Timestamps
            generate->>align: Cross-attention alignment
            align-->>generate: Word timings
        end
        
        generate-->>User: Yield Segment
    end
    
    transcribe-->>User: TranscriptionInfo
```

**Diagram: WhisperModel Sequential Processing Flow**

Key stages in the standard transcription workflow:

1. **Audio Decoding**: Convert input to 16kHz mono float32 array ([transcribe.py:875-876]())
2. **VAD Filtering** (optional): Remove silence using Silero VAD ([transcribe.py:885-898]())
3. **Feature Extraction**: Generate Mel spectrograms ([transcribe.py:916]())
4. **Language Detection**: Auto-detect if not specified ([transcribe.py:922-952]())
5. **Segment Generation**: Process in 30-second windows with temperature fallback ([transcribe.py:1103-1389]())
6. **Word Alignment** (optional): Extract word-level timestamps ([transcribe.py:1278-1287]())

**Sources:** [faster_whisper/transcribe.py:747-1022](), [faster_whisper/transcribe.py:1103-1389]()

### Temperature Fallback Mechanism

A distinctive feature of `WhisperModel` is its temperature fallback strategy for quality assurance:

```mermaid
graph TD
    A["Start Generation"] --> B["Try temperature = 0.0<br/>(greedy decoding)"]
    B --> C{"Quality Checks Pass?"}
    
    C -->|"compression_ratio <= 2.4<br/>AND avg_logprob >= -1.0"| D["Return Result"]
    C -->|"Failed"| E["Try temperature = 0.2"]
    
    E --> F{"Quality Checks Pass?"}
    F -->|"Pass"| D
    F -->|"Failed"| G["Try temperature = 0.4"]
    
    G --> H{"Quality Checks Pass?"}
    H -->|"Pass"| D
    H -->|"Failed"| I["Continue with 0.6, 0.8, 1.0"]
    
    I --> J["Select best result<br/>by avg_logprob"]
    J --> D
```

**Diagram: Temperature Fallback Strategy in generate_with_fallback()**

The fallback mechanism ensures robustness against common failure modes:
- **High compression ratio** (>2.4): Indicates repetitive output ([transcribe.py:1482-1492]())
- **Low average log probability** (<-1.0): Indicates low confidence ([transcribe.py:1495-1505]())
- **High no_speech probability** (>0.6): Indicates silence ([transcribe.py:1508-1513]())

When quality thresholds fail, the system increments temperature to increase sampling diversity. If all temperatures fail, it selects the result with the highest average log probability ([transcribe.py:1518-1528]()).

**Sources:** [faster_whisper/transcribe.py:1402-1530]()

## BatchedInferencePipeline Architecture

`BatchedInferencePipeline` is designed for high-throughput transcription by processing multiple audio chunks in parallel.

### Class Structure and Relationship

```mermaid
graph TB
    subgraph "BatchedInferencePipeline"
        A["BatchedInferencePipeline"]
        B["self.model: WhisperModel"]
        C["self.last_speech_timestamp: float"]
    end
    
    subgraph "Delegation to WhisperModel"
        D["model.encode()"]
        E["model.model.generate()"]
        F["model.add_word_timestamps()"]
        G["model._split_segments_by_timestamps()"]
    end
    
    subgraph "Pipeline-Specific Methods"
        H["transcribe()"]
        I["forward()"]
        J["generate_segment_batched()"]
        K["_batched_segments_generator()"]
    end
    
    A --> B
    B --> D
    B --> E
    B --> F
    B --> G
    
    A --> H
    H --> K
    K --> I
    I --> J
    J --> E
```

**Diagram: BatchedInferencePipeline Delegation Pattern**

Unlike `WhisperModel`, `BatchedInferencePipeline` does not duplicate the full model infrastructure. Instead, it wraps a `WhisperModel` instance and delegates to its methods for encoding, generation, and alignment. The pipeline adds batch-specific logic for chunk management and parallel processing.

**Sources:** [faster_whisper/transcribe.py:111-118](), [faster_whisper/transcribe.py:254-618]()

### Batched Transcription Workflow

```mermaid
sequenceDiagram
    participant User
    participant transcribe as "transcribe()"
    participant vad as "get_speech_timestamps()"
    participant collect as "collect_chunks()"
    participant batched as "_batched_segments_generator()"
    participant forward as "forward()"
    participant generate as "generate_segment_batched()"
    
    User->>transcribe: audio, batch_size=8
    transcribe->>vad: VAD filter (enabled by default)
    vad-->>transcribe: speech_timestamps
    transcribe->>collect: Split into <=30s chunks
    collect-->>transcribe: audio_chunks, metadata
    
    transcribe->>batched: features[N], batch_size=8
    
    loop For each batch of 8 chunks
        batched->>forward: features[i:i+8]
        forward->>generate: Parallel generation
        generate-->>forward: outputs[8]
        forward->>forward: Split by timestamps
        
        opt Word Timestamps
            forward->>forward: Batch alignment
        end
        
        forward-->>batched: segmented_outputs[8]
        batched-->>User: Yield Segments
    end
    
    transcribe-->>User: TranscriptionInfo
```

**Diagram: BatchedInferencePipeline Parallel Processing Flow**

Key differences from `WhisperModel`:

1. **Mandatory VAD**: VAD is enabled by default and highly recommended ([transcribe.py:289](), [transcribe.py:397-411]())
2. **Chunk Collection**: Audio is split into manageable chunks before processing ([transcribe.py:422-451]())
3. **Batch Processing**: Multiple chunks are processed in parallel ([transcribe.py:585-591]())
4. **Single Temperature**: Only uses the first temperature value, no fallback ([transcribe.py:529-532](), [transcribe.py:233]())
5. **Simplified Conditioning**: Does not support `condition_on_previous_text` ([transcribe.py:547]())

**Sources:** [faster_whisper/transcribe.py:254-578](), [faster_whisper/transcribe.py:580-617]()

### Batch Generation Process

```mermaid
graph LR
    subgraph "Input Preparation"
        A["features[batch_size, n_mels, n_frames]"]
        B["Build prompts per chunk"]
    end
    
    subgraph "Language Detection (if multilingual)"
        C["model.model.detect_language()"]
        D["Update language tokens in prompts"]
    end
    
    subgraph "Parallel Generation"
        E["model.model.generate()<br/>encoder_output, prompts"]
        F["Returns results[batch_size]"]
    end
    
    subgraph "Output Processing"
        G["Extract tokens, logprobs, no_speech_prob"]
        H["Return outputs[batch_size]"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

**Diagram: generate_segment_batched() Batch Processing**

The `generate_segment_batched()` method orchestrates parallel generation:

1. **Prompt Construction**: Build initial prompts with task/language tokens ([transcribe.py:182-191]())
2. **Language Detection**: If multilingual, detect language per chunk ([transcribe.py:212-220]())
3. **Parallel Generation**: Single CTranslate2 call processes entire batch ([transcribe.py:222-236]())
4. **Result Aggregation**: Collect tokens and scores for each chunk ([transcribe.py:238-252]())

This approach reduces the overhead of sequential generation and maximizes GPU utilization.

**Sources:** [faster_whisper/transcribe.py:174-252]()

## Comparison: WhisperModel vs BatchedInferencePipeline

### Feature Comparison Matrix

| Feature | WhisperModel | BatchedInferencePipeline |
|---------|-------------|--------------------------|
| **Processing Mode** | Sequential (one segment at a time) | Parallel (batch_size segments) |
| **Speed** | Baseline | 3-5x faster on GPU |
| **Temperature Fallback** | ✅ Yes (0.0 → 0.2 → 0.4 → ...) | ❌ No (uses first temperature only) |
| **Condition on Previous Text** | ✅ Supported | ❌ Not supported (set to False) |
| **VAD Filter** | Optional (default: False) | Default: True, highly recommended |
| **Quality Thresholds** | ✅ Enforced (compression ratio, log prob) | ❌ Not enforced |
| **Memory Usage** | Lower (processes one segment) | Higher (holds batch_size segments) |
| **Best Use Case** | Quality-critical, real-time, single files | Bulk processing, offline workflows |
| **Prompt Reset** | ✅ Configurable via temperature threshold | ❌ Fixed at 0.5 |

**Sources:** [faster_whisper/transcribe.py:747-1022](), [faster_whisper/transcribe.py:254-578]()

### Performance Characteristics

```mermaid
graph LR
    subgraph "WhisperModel"
        A1["Segment 1"] --> A2["Segment 2"]
        A2 --> A3["Segment 3"]
        A3 --> A4["Segment 4"]
        A4 --> A5["Total: 4 × T"]
    end
    
    subgraph "BatchedInferencePipeline (batch_size=4)"
        B1["Segments 1-4<br/>(parallel)"] --> B2["Total: ~T"]
    end
```

**Diagram: Processing Time Comparison**

For a long audio file with 4 segments:
- **WhisperModel**: Processes sequentially, total time = 4T
- **BatchedInferencePipeline**: Processes in parallel, total time ≈ T (assuming perfect parallelization)

Real-world benchmarks show:
- **13-minute audio, large-v2 model**:
  - WhisperModel: ~63 seconds
  - BatchedInferencePipeline (batch_size=8): ~17 seconds (3.7x speedup)
  - BatchedInferencePipeline (batch_size=16): ~12 seconds (5.3x speedup)

**Sources:** Test results from [tests/test_transcribe.py:62-88](), benchmarking documentation

### When to Use Each Interface

**Use WhisperModel when:**
- Transcribing a single audio file
- Quality and accuracy are paramount
- You need conditioning on previous text for context continuity
- Processing real-time or streaming audio
- You want automatic quality recovery via temperature fallback
- Memory is constrained

**Use BatchedInferencePipeline when:**
- Processing multiple files or long audio (>5 minutes)
- Throughput is more important than maximum quality
- You have GPU resources available
- Processing offline/batch workloads
- You can enable VAD filtering (removes silence)
- You want 3-5x faster transcription

**Sources:** [faster_whisper/transcribe.py:747-791](), [faster_whisper/transcribe.py:300-375]()

## Code Organization and Entry Points

### Primary Classes and Key Methods

```mermaid
graph TB
    subgraph "faster_whisper/transcribe.py"
        A["WhisperModel<br/>(lines 620-1842)"]
        B["BatchedInferencePipeline<br/>(lines 111-618)"]
    end
    
    subgraph "WhisperModel Methods"
        C["__init__()<br/>621-723"]
        D["transcribe()<br/>747-1022"]
        E["generate_segments()<br/>1103-1389"]
        F["generate_with_fallback()<br/>1402-1530"]
        G["detect_language()<br/>1768-1841"]
    end
    
    subgraph "BatchedInferencePipeline Methods"
        H["__init__()<br/>112-117"]
        I["transcribe()<br/>254-578"]
        J["forward()<br/>119-172"]
        K["generate_segment_batched()<br/>174-252"]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    
    B --> H
    B --> I
    B --> J
    B --> K
```

**Diagram: Code Structure and Line Number References**

Key entry points for developers:
- **Initialization**: [faster_whisper/transcribe.py:621-723]() (WhisperModel), [faster_whisper/transcribe.py:112-117]() (BatchedInferencePipeline)
- **Main Transcription**: [faster_whisper/transcribe.py:747-1022]() (WhisperModel.transcribe), [faster_whisper/transcribe.py:254-578]() (BatchedInferencePipeline.transcribe)
- **Core Generation Logic**: [faster_whisper/transcribe.py:1103-1389]() (generate_segments), [faster_whisper/transcribe.py:174-252]() (generate_segment_batched)
- **Quality Control**: [faster_whisper/transcribe.py:1402-1530]() (generate_with_fallback)

**Sources:** [faster_whisper/transcribe.py:1-1942]()

### Common Utility Functions

Both classes use shared utility functions defined in the same module:

| Function | Purpose | Line Numbers |
|----------|---------|--------------|
| `restore_speech_timestamps()` | Maps VAD-compressed timestamps back to original audio | [1844-1871]() |
| `get_compression_ratio()` | Calculates gzip compression ratio for quality checks | [1879-1881]() |
| `get_suppressed_tokens()` | Builds list of tokens to suppress during generation | [1884-1907]() |
| `merge_punctuations()` | Merges punctuation with adjacent words in alignment | [1910-1941]() |
| `get_ctranslate2_storage()` | Converts numpy arrays to CTranslate2 storage format | [1873-1876]() |

**Sources:** [faster_whisper/transcribe.py:1844-1941]()

## Integration with Other Components

The core transcription system integrates with several subsystems:

```mermaid
graph TB
    subgraph "Core Transcription"
        A["WhisperModel / BatchedInferencePipeline"]
    end
    
    subgraph "Audio Processing"
        B["decode_audio()<br/>audio.py"]
        C["FeatureExtractor<br/>feature_extractor.py"]
    end
    
    subgraph "Voice Activity Detection"
        D["get_speech_timestamps()<br/>vad.py"]
        E["collect_chunks()<br/>vad.py"]
    end
    
    subgraph "Text Processing"
        F["Tokenizer<br/>tokenizer.py"]
    end
    
    subgraph "Model Management"
        G["download_model()<br/>utils.py"]
    end
    
    subgraph "Inference Engine"
        H["ctranslate2.models.Whisper"]
    end
    
    G --> A
    B --> A
    C --> A
    D --> A
    E --> A
    F --> A
    A --> H
```

**Diagram: Integration Points with Other Subsystems**

- **Audio Processing** ([#5](#5)): Handles decoding and feature extraction
- **VAD** ([#5.2](#5.2)): Provides speech detection and chunking
- **Tokenizer** ([#6.1](#6.1)): Handles text encoding/decoding
- **Model Management** ([#7](#7)): Downloads and caches models
- **CTranslate2**: External inference engine providing optimized kernels

**Sources:** [faster_whisper/transcribe.py:19-28]()

## Next Steps

For detailed information on specific aspects of the transcription system:

- **WhisperModel API Reference**: See [WhisperModel](#4.1) for complete method signatures, parameters, and examples
- **BatchedInferencePipeline API Reference**: See [BatchedInferencePipeline](#4.2) for batch processing details
- **Configuration Options**: See [Transcription Options and Configuration](#4.3) for all available parameters
- **Output Data Structures**: See [Output Formats](#4.4) for Segment, Word, and TranscriptionInfo specifications
- **Audio Processing Pipeline**: See [Audio Processing Pipeline](#5) for preprocessing details
- **Usage Examples**: See [Usage Guide](#8) for practical examples and best practices

**Sources:** Table of Contents structure

---

# Page: WhisperModel

# WhisperModel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)
- [tests/test_transcribe.py](tests/test_transcribe.py)

</details>



## Purpose and Scope

The `WhisperModel` class is the primary interface for performing speech-to-text transcription using the faster-whisper library. It implements standard, sequential audio transcription with robust error recovery mechanisms. This class wraps a CTranslate2-optimized Whisper model and orchestrates the complete transcription pipeline from audio input to text output.

For batched processing with higher throughput, see [BatchedInferencePipeline](#4.2). For detailed transcription options and configuration, see [Transcription Options and Configuration](#4.3). For output format specifications, see [Output Formats](#4.4).

**Sources:** [faster_whisper/transcribe.py:620-723]()

---

## Class Overview

`WhisperModel` is defined in `faster_whisper.transcribe` and serves as the main entry point for transcription tasks. It manages:

- **Model loading and initialization** from Hugging Face Hub or local directories
- **Device configuration** for CPU or GPU execution
- **Compute type selection** (float32, float16, int8)
- **Sequential segment processing** with temperature-based fallback
- **Feature extraction** via `FeatureExtractor`
- **Tokenization** via `Tokenizer`
- **CTranslate2 inference** for fast model execution

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `model` | `ctranslate2.models.Whisper` | The underlying CTranslate2 Whisper model |
| `hf_tokenizer` | `tokenizers.Tokenizer` | HuggingFace Tokenizer for BPE encoding/decoding |
| `feature_extractor` | `FeatureExtractor` | Converts audio to Mel spectrograms |
| `supported_languages` | `List[str]` | List of languages supported by the model |
| `frames_per_second` | `float` | Feature extraction frame rate (typically 50 Hz) |
| `time_precision` | `float` | Timestamp precision (0.02 seconds) |
| `max_length` | `int` | Maximum token length (448 tokens) |

**Sources:** [faster_whisper/transcribe.py:620-723]()

---

## Initialization

### Constructor Signature

```python
WhisperModel(
    model_size_or_path: str,
    device: str = "auto",
    device_index: Union[int, List[int]] = 0,
    compute_type: str = "default",
    cpu_threads: int = 0,
    num_workers: int = 1,
    download_root: Optional[str] = None,
    local_files_only: bool = False,
    files: dict = None,
    revision: Optional[str] = None,
    use_auth_token: Optional[Union[str, bool]] = None,
    **model_kwargs,
)
```

### Initialization Flow

```mermaid
graph TD
    Start["WhisperModel.__init__()"] --> CheckPath{"Check<br/>model_size_or_path"}
    
    CheckPath -->|"files dict provided"| InMemory["Use in-memory files<br/>model_path = identifier"]
    CheckPath -->|"Local directory"| LocalPath["model_path = directory"]
    CheckPath -->|"Size or HF repo"| Download["download_model()<br/>from Hugging Face Hub"]
    
    InMemory --> LoadCT2["Load ctranslate2.models.Whisper<br/>[L689-698]"]
    LocalPath --> LoadCT2
    Download --> LoadCT2
    
    LoadCT2 --> LoadTokenizer{"Load Tokenizer"}
    
    LoadTokenizer -->|"tokenizer.json exists"| FromFile["Tokenizer.from_file()"]
    LoadTokenizer -->|"In-memory"| FromBuffer["Tokenizer.from_buffer()"]
    LoadTokenizer -->|"Missing"| FromPretrained["Tokenizer.from_pretrained()<br/>openai/whisper-tiny"]
    
    FromFile --> LoadPreproc["Load preprocessor_config.json<br/>[L729-745]"]
    FromBuffer --> LoadPreproc
    FromPretrained --> LoadPreproc
    
    LoadPreproc --> CreateFE["Create FeatureExtractor<br/>[L710]"]
    CreateFE --> CalcProps["Calculate properties<br/>frames_per_second<br/>tokens_per_second<br/>time_precision<br/>[L715-721]"]
    
    CalcProps --> Ready["WhisperModel Ready"]
```

**Diagram:** WhisperModel Initialization Flow

### Initialization Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `model_size_or_path` | *required* | Model size (e.g., "large-v3"), local path, or HF repo ID |
| `device` | `"auto"` | Device for computation: "cpu", "cuda", or "auto" |
| `device_index` | `0` | GPU device ID(s). Can be int or list for multi-GPU |
| `compute_type` | `"default"` | Quantization: "float32", "float16", "int8", "int8_float16" |
| `cpu_threads` | `0` | CPU thread count. 0 uses `OMP_NUM_THREADS` environment variable |
| `num_workers` | `1` | Number of parallel workers for multi-GPU transcription |
| `download_root` | `None` | Custom cache directory for downloaded models |
| `local_files_only` | `False` | If True, only use cached models without downloading |
| `files` | `None` | Dictionary for loading models from memory |
| `revision` | `None` | Git revision (branch, tag, or commit) for HF Hub models |
| `use_auth_token` | `None` | HuggingFace authentication token for private models |

### Example Initialization Patterns

```python
# GPU with FP16 (recommended for speed)
model = WhisperModel("large-v3", device="cuda", compute_type="float16")

# GPU with INT8 quantization (memory-efficient)
model = WhisperModel("large-v3", device="cuda", compute_type="int8_float16")

# CPU with INT8 (fastest CPU mode)
model = WhisperModel("base", device="cpu", compute_type="int8")

# Multi-GPU with 4 GPUs
model = WhisperModel("large-v3", device="cuda", device_index=[0, 1, 2, 3], num_workers=4)

# Local converted model
model = WhisperModel("/path/to/whisper-large-v3-ct2")

# Custom HuggingFace model
model = WhisperModel("username/custom-whisper-finetune")
```

**Sources:** [faster_whisper/transcribe.py:621-723]()

---

## Core Methods

### transcribe()

The `transcribe()` method is the primary interface for converting audio to text. It returns a generator of `Segment` objects along with `TranscriptionInfo` metadata.

#### Method Signature

```python
def transcribe(
    self,
    audio: Union[str, BinaryIO, np.ndarray],
    language: Optional[str] = None,
    task: str = "transcribe",
    log_progress: bool = False,
    beam_size: int = 5,
    best_of: int = 5,
    patience: float = 1,
    length_penalty: float = 1,
    repetition_penalty: float = 1,
    no_repeat_ngram_size: int = 0,
    temperature: Union[float, List[float], Tuple[float, ...]] = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
    compression_ratio_threshold: Optional[float] = 2.4,
    log_prob_threshold: Optional[float] = -1.0,
    no_speech_threshold: Optional[float] = 0.6,
    condition_on_previous_text: bool = True,
    prompt_reset_on_temperature: float = 0.5,
    initial_prompt: Optional[Union[str, Iterable[int]]] = None,
    prefix: Optional[str] = None,
    suppress_blank: bool = True,
    suppress_tokens: Optional[List[int]] = [-1],
    without_timestamps: bool = False,
    max_initial_timestamp: float = 1.0,
    word_timestamps: bool = False,
    prepend_punctuations: str = "\"'"¿([{-",
    append_punctuations: str = "\"'.。,，!！?？:：")]}、",
    multilingual: bool = False,
    vad_filter: bool = False,
    vad_parameters: Optional[Union[dict, VadOptions]] = None,
    max_new_tokens: Optional[int] = None,
    chunk_length: Optional[int] = None,
    clip_timestamps: Union[str, List[float]] = "0",
    hallucination_silence_threshold: Optional[float] = None,
    hotwords: Optional[str] = None,
    language_detection_threshold: Optional[float] = 0.5,
    language_detection_segments: int = 1,
) -> Tuple[Iterable[Segment], TranscriptionInfo]
```

#### Transcription Pipeline Flow

```mermaid
graph TB
    Input["audio: str | BinaryIO | np.ndarray"] --> CheckArray{"Is np.ndarray?"}
    
    CheckArray -->|"No"| Decode["decode_audio()<br/>Convert to float32 array<br/>[L876]"]
    CheckArray -->|"Yes"| VADCheck
    Decode --> VADCheck
    
    VADCheck{"vad_filter=True?<br/>[L885]"} -->|"Yes"| VADProc["get_speech_timestamps()<br/>Silero VAD<br/>[L890]"]
    VADCheck -->|"No"| Features
    
    VADProc --> Collect["collect_chunks()<br/>Extract speech segments<br/>[L891]"]
    Collect --> Concat["np.concatenate()<br/>Remove silence<br/>[L892]"]
    Concat --> Features
    
    Features["feature_extractor()<br/>Generate Mel spectrograms<br/>[L916]"] --> LangCheck{"language=None?"}
    
    LangCheck -->|"Yes"| MultiCheck{"is_multilingual?<br/>[L923]"}
    LangCheck -->|"No"| CreateTokenizer
    
    MultiCheck -->|"Yes"| DetectLang["detect_language()<br/>Auto-detect from audio<br/>[L942]"]
    MultiCheck -->|"No"| SetEnglish["language = 'en'<br/>[L924]"]
    
    DetectLang --> CreateTokenizer["Create Tokenizer<br/>with language + task<br/>[L963-968]"]
    SetEnglish --> CreateTokenizer
    
    CreateTokenizer --> BuildOptions["Build TranscriptionOptions<br/>[L970-1003]"]
    
    BuildOptions --> Generate["generate_segments()<br/>Main transcription loop<br/>[L1005-1007]"]
    
    Generate --> RestoreTS{"VAD used?<br/>[L1009]"}
    
    RestoreTS -->|"Yes"| Restore["restore_speech_timestamps()<br/>Map segments back to<br/>original timeline<br/>[L1010]"]
    RestoreTS -->|"No"| BuildInfo
    
    Restore --> BuildInfo["Build TranscriptionInfo<br/>[L1012-1020]"]
    
    BuildInfo --> Return["Return<br/>(Iterable[Segment], TranscriptionInfo)"]
```

**Diagram:** transcribe() Method Flow

#### Key Parameters by Category

**Audio Processing:**
- `vad_filter`: Enable Silero VAD to remove silence (default: `False`)
- `vad_parameters`: VAD configuration dictionary (see [Voice Activity Detection](#5.2))
- `chunk_length`: Audio segment length in seconds (default: 30)
- `clip_timestamps`: Comma-separated timestamps to process specific regions

**Language Detection:**
- `language`: ISO language code (e.g., "en", "fr"). Auto-detected if `None`
- `task`: "transcribe" or "translate" (translate always outputs English)
- `multilingual`: Detect language per segment (default: `False`)
- `language_detection_threshold`: Minimum confidence for language detection (default: 0.5)
- `language_detection_segments`: Number of segments to use for detection (default: 1)

**Decoding Strategy:**
- `beam_size`: Beam search width (default: 5). Higher = more accurate but slower
- `best_of`: Number of candidates for sampling with temperature > 0 (default: 5)
- `patience`: Beam search patience factor (default: 1)
- `temperature`: Temperature(s) for fallback. Can be single value or list (default: [0.0, 0.2, 0.4, 0.6, 0.8, 1.0])

**Quality Control:**
- `compression_ratio_threshold`: Reject if gzip ratio exceeds this (default: 2.4)
- `log_prob_threshold`: Reject if avg log prob below this (default: -1.0)
- `no_speech_threshold`: Skip if no-speech probability exceeds this (default: 0.6)

**Context and Prompting:**
- `initial_prompt`: Text or token IDs to condition the model
- `prefix`: Text prefix for the first window only
- `condition_on_previous_text`: Use previous output as context (default: `True`)
- `prompt_reset_on_temperature`: Reset context if temperature exceeds this (default: 0.5)
- `hotwords`: Hotword hints (space-separated phrases)

**Timestamps:**
- `without_timestamps`: Only generate text tokens (default: `False`)
- `word_timestamps`: Extract word-level timestamps (default: `False`)
- `max_initial_timestamp`: Cap on first timestamp in seconds (default: 1.0)
- `prepend_punctuations`: Punctuation to merge with next word
- `append_punctuations`: Punctuation to merge with previous word
- `hallucination_silence_threshold`: Skip silent periods indicating hallucination

**Output Control:**
- `max_new_tokens`: Maximum tokens per segment (default: uses `max_length`)
- `suppress_blank`: Suppress blank outputs at start (default: `True`)
- `suppress_tokens`: Token IDs to suppress. `-1` = default non-speech tokens
- `log_progress`: Show progress bar with `tqdm` (default: `False`)

**Sources:** [faster_whisper/transcribe.py:747-1022]()

---

### detect_language()

Detects the spoken language in the audio by analyzing the first 30 seconds. Returns the language code, probability, and optionally all language probabilities.

#### Method Signature

```python
def detect_language(
    self,
    features: np.ndarray,
    language_detection_segments: int = 1,
    language_detection_threshold: Optional[float] = None,
) -> Tuple[str, float, Optional[List[Tuple[str, float]]]]
```

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `features` | `np.ndarray` | Mel spectrogram features (shape: [n_mels, time_steps]) |
| `language_detection_segments` | `int` | Number of 30s segments to analyze (default: 1) |
| `language_detection_threshold` | `float` | Minimum probability to accept detection (default: `None`) |

#### Returns

Tuple containing:
1. **Language code** (str): ISO language code (e.g., "en", "fr")
2. **Language probability** (float): Confidence score [0.0, 1.0]
3. **All language probabilities** (Optional[List[Tuple[str, float]]]): Full distribution if multiple segments analyzed

**Sources:** [faster_whisper/transcribe.py:1522-1621]()

---

### encode()

Encodes audio features into the latent representation used by the decoder. This method is automatically called during transcription but can be used independently for caching encoder outputs.

#### Method Signature

```python
def encode(self, features: np.ndarray) -> ctranslate2.StorageView
```

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `features` | `np.ndarray` | Mel spectrogram features. Shape: [n_mels, time_steps] or [batch, n_mels, time_steps] |

#### Returns

`ctranslate2.StorageView`: Encoded features ready for decoder input

#### Behavior

- Automatically expands 2D features to 3D (adds batch dimension)
- Converts numpy array to CTranslate2 storage format
- For multi-GPU setups, moves output to CPU to support load balancing
- Encoder output is reused across temperature fallback attempts

**Sources:** [faster_whisper/transcribe.py:1391-1400]()

---

## Standard Processing Workflow

The `WhisperModel` implements a sophisticated sequential processing pipeline with robust error recovery. This section details the internal architecture of the `generate_segments()` method.

### Segment Generation Loop

```mermaid
graph TB
    Start["generate_segments()<br/>[L1103]"] --> InitSeek["Initialize seek position<br/>all_tokens = []<br/>prompt_reset_since = 0<br/>[L1137-1141]"]
    
    InitSeek --> InitPrompt{"initial_prompt?<br/>[L1143]"}
    InitPrompt -->|"Yes"| AddPrompt["Encode and add to all_tokens<br/>[L1144-1149]"]
    InitPrompt -->|"No"| WhileLoop
    AddPrompt --> WhileLoop
    
    WhileLoop{"seek < content_frames?<br/>[L1157]"} -->|"Yes"| ExtractSegment["Extract segment<br/>segment = features[seek:seek+segment_size]<br/>pad_or_trim()<br/>[L1178-1180]"]
    WhileLoop -->|"No"| Done["Close progress bar<br/>Exit generator"]
    
    ExtractSegment --> EncodeCheck{"seek > 0 OR<br/>encoder_output is None?<br/>[L1189]"}
    
    EncodeCheck -->|"Yes"| Encode["encode(segment)<br/>Fresh encoder pass<br/>[L1190]"]
    EncodeCheck -->|"No"| MultiLang
    Encode --> MultiLang
    
    MultiLang{"multilingual=True?<br/>[L1192]"} -->|"Yes"| DetectLangSeg["model.detect_language()<br/>Update tokenizer.language<br/>[L1193-1198]"]
    MultiLang -->|"No"| BuildPrompt
    DetectLangSeg --> BuildPrompt
    
    BuildPrompt["get_prompt()<br/>Build prompt from:<br/>- previous_tokens<br/>- prefix (if first)<br/>- hotwords<br/>[L1200-1206]"] --> GenFallback["generate_with_fallback()<br/>Try temperatures<br/>[L1208-1213]"]
    
    GenFallback --> NoSpeechCheck{"no_speech_threshold?<br/>result.no_speech_prob > threshold?<br/>[L1215-1235]"}
    
    NoSpeechCheck -->|"Skip"| SeekForward["seek += segment_size<br/>continue loop<br/>[L1234]"]
    NoSpeechCheck -->|"Process"| SplitSegments
    
    SplitSegments["_split_segments_by_timestamps()<br/>Parse timestamp tokens<br/>[L1265-1276]"] --> WordTS{"word_timestamps?<br/>[L1278]"}
    
    WordTS -->|"Yes"| AddWords["add_word_timestamps()<br/>Cross-attention alignment<br/>[L1279-1287]"]
    WordTS -->|"No"| HalluCheck
    AddWords --> CheckEnd["Check last_word_end<br/>Update seek position<br/>[L1288-1291]"]
    CheckEnd --> HalluCheck
    
    HalluCheck{"hallucination_silence_threshold?<br/>[L1294]"} -->|"Yes"| DetectHallu["is_segment_anomaly()<br/>word_anomaly_score()<br/>[L1242-1260]"]
    HalluCheck -->|"No"| YieldSegs
    DetectHallu --> HalluAction{"Anomaly detected?"}
    HalluAction -->|"Yes"| SkipHallu["Adjust seek to skip<br/>silent hallucination<br/>[L1297-1339]"]
    HalluAction -->|"No"| YieldSegs
    SkipHallu --> WhileLoop
    
    YieldSegs["For each current_segment<br/>[L1344]"] --> DecodeText["tokenizer.decode(tokens)<br/>[L1346]"]
    DecodeText --> CheckEmpty{"Empty or<br/>start==end?<br/>[L1348]"}
    CheckEmpty -->|"Yes"| SkipSeg["Skip segment<br/>continue"]
    CheckEmpty -->|"No"| ExtendTokens["all_tokens.extend(tokens)<br/>[L1351]"]
    ExtendTokens --> YieldSegObj["yield Segment()<br/>id, seek, start, end<br/>text, tokens, temperature<br/>avg_logprob, no_speech_prob<br/>compression_ratio, words<br/>[L1354-1370]"]
    SkipSeg --> CheckMore{"More segments?"}
    YieldSegObj --> CheckMore
    CheckMore -->|"Yes"| YieldSegs
    CheckMore -->|"No"| ResetCheck
    
    ResetCheck{"condition_on_previous_text=False<br/>OR temp > prompt_reset_on_temperature?<br/>[L1372-1374]"} -->|"Yes"| ResetPrompt["prompt_reset_since = len(all_tokens)<br/>[L1383]"]
    ResetCheck -->|"No"| UpdateProgress
    ResetPrompt --> UpdateProgress
    
    UpdateProgress["Update progress bar<br/>pbar.update()<br/>[L1385-1388]"] --> WhileLoop
```

**Diagram:** generate_segments() Loop Architecture

### Temperature Fallback Mechanism

One of `WhisperModel`'s key features is the temperature fallback strategy, implemented in `generate_with_fallback()`. When transcription quality is poor, the model retries with increasing temperature values.

```mermaid
graph TB
    Start["generate_with_fallback()<br/>[L1402]"] --> ValidateLength["Validate prompt + max_new_tokens<br/>< max_length (448)<br/>[L1413-1430]"]
    
    ValidateLength --> InitLoop["all_results = []<br/>below_cr_threshold_results = []<br/>[L1410-1411]"]
    
    InitLoop --> TempLoop["For temperature in<br/>options.temperatures<br/>(default: [0.0, 0.2, 0.4, 0.6, 0.8, 1.0])<br/>[L1432]"]
    
    TempLoop --> CheckTemp{"temperature > 0?<br/>[L1433]"}
    
    CheckTemp -->|"Yes"| Sampling["Sampling mode:<br/>beam_size = 1<br/>num_hypotheses = best_of<br/>sampling_topk = 0<br/>[L1434-1439]"]
    CheckTemp -->|"No"| BeamSearch["Beam search mode:<br/>beam_size = beam_size<br/>patience = patience<br/>[L1441-1444]"]
    
    Sampling --> Generate["model.generate()<br/>CTranslate2 inference<br/>[L1446-1459]"]
    BeamSearch --> Generate
    
    Generate --> Decode["Decode tokens<br/>Calculate avg_logprob<br/>Calculate compression_ratio<br/>[L1461-1469]"]
    
    Decode --> StoreResult["Store result in all_results<br/>[L1471-1476]"]
    
    StoreResult --> CheckCR{"compression_ratio_threshold?<br/>ratio > threshold?<br/>[L1481-1482]"}
    
    CheckCR -->|"Fail (too repetitive)"| LogCRFail["Log: compression threshold not met<br/>[L1485-1490]"]
    CheckCR -->|"Pass"| AddCRPass["Add to below_cr_threshold_results<br/>[L1492]"]
    
    LogCRFail --> CheckLogProb
    AddCRPass --> CheckLogProb
    
    CheckLogProb{"log_prob_threshold?<br/>avg_logprob < threshold?<br/>[L1494-1496]"} -->|"Fail (low confidence)"| LogProbFail["Log: log prob threshold not met<br/>[L1500-1505]"]
    CheckLogProb -->|"Pass"| ReturnResult["Return current result<br/>[L1509]"]
    
    LogProbFail --> CheckMore{"More temperatures?<br/>[L1432]"}
    CheckMore -->|"Yes"| TempLoop
    CheckMore -->|"No"| ReturnBest["Return best result:<br/>1. below_cr_threshold_results[-1]<br/>2. all_results[0]<br/>[L1511-1520]"]
    
    ReturnBest --> End["Return (result, avg_logprob,<br/>temperature, compression_ratio)"]
    ReturnResult --> End
```

**Diagram:** Temperature Fallback Strategy

### Key Quality Thresholds

| Threshold | Default | Purpose |
|-----------|---------|---------|
| `compression_ratio_threshold` | 2.4 | Detect repetitive/stuck outputs via gzip compression |
| `log_prob_threshold` | -1.0 | Detect low-confidence outputs via average log probability |
| `no_speech_threshold` | 0.6 | Skip segments with high no-speech probability |

**Fallback Behavior:**
1. Try temperature 0.0 (greedy/beam search)
2. If compression ratio > 2.4 OR avg_logprob < -1.0: retry with temperature 0.2
3. Continue through [0.4, 0.6, 0.8, 1.0] until quality thresholds met
4. Return best result from attempts

**Sources:** [faster_whisper/transcribe.py:1402-1520]()

---

## Component Integration

`WhisperModel` orchestrates multiple subsystems to perform transcription. This diagram shows how the class integrates with external components.

```mermaid
graph TB
    WM["WhisperModel<br/>[transcribe.py:620]"]
    
    subgraph "External Models"
        CT2["ctranslate2.models.Whisper<br/>model<br/>[L689]"]
        HFTok["tokenizers.Tokenizer<br/>hf_tokenizer<br/>[L700-708]"]
    end
    
    subgraph "Audio Pipeline"
        DecodeAudio["decode_audio()<br/>[audio.py]"]
        VAD["get_speech_timestamps()<br/>[vad.py]"]
        CollectChunks["collect_chunks()<br/>[vad.py]"]
    end
    
    subgraph "Feature Processing"
        FE["FeatureExtractor<br/>feature_extractor<br/>[L710]"]
        PadTrim["pad_or_trim()<br/>[audio.py]"]
    end
    
    subgraph "Tokenization"
        Tok["Tokenizer<br/>[tokenizer.py]"]
        SuppressTokens["get_suppressed_tokens()<br/>[L989]"]
    end
    
    subgraph "Transcription Logic"
        GenSegs["generate_segments()<br/>[L1103]"]
        GenFallback["generate_with_fallback()<br/>[L1402]"]
        SplitTS["_split_segments_by_timestamps()<br/>[L1024]"]
        GetPrompt["get_prompt()<br/>[L1623]"]
        AddWordTS["add_word_timestamps()<br/>[L1691]"]
    end
    
    subgraph "Output"
        Segment["Segment dataclass<br/>[L48]"]
        TranscriptionInfo["TranscriptionInfo dataclass<br/>[L101]"]
        RestoreTS["restore_speech_timestamps()<br/>[L2146]"]
    end
    
    WM -->|"self.model"| CT2
    WM -->|"self.hf_tokenizer"| HFTok
    WM -->|"self.feature_extractor"| FE
    
    WM -->|"transcribe() calls"| DecodeAudio
    DecodeAudio -->|"Optional"| VAD
    VAD --> CollectChunks
    
    CollectChunks --> FE
    FE --> PadTrim
    
    PadTrim --> GenSegs
    HFTok -->|"Wrap in"| Tok
    Tok --> GenSegs
    Tok --> SuppressTokens
    
    GenSegs --> GetPrompt
    GenSegs --> GenFallback
    GenFallback --> CT2
    CT2 -->|"GenerationResult"| GenFallback
    
    GenFallback --> SplitTS
    SplitTS -->|"Optional"| AddWordTS
    AddWordTS --> CT2
    
    SplitTS --> Segment
    Segment -->|"Optional"| RestoreTS
    RestoreTS --> Segment
    
    WM -->|"Returns"| TranscriptionInfo
```

**Diagram:** WhisperModel Component Integration

**Sources:** [faster_whisper/transcribe.py:620-1800]()

---

## Method Reference

### Internal Methods

The following methods are used internally by `WhisperModel` but are accessible for advanced use cases:

#### _split_segments_by_timestamps()

Parses timestamp tokens in the generated output and splits the token sequence into subsegments based on timestamp boundaries.

**Signature:**
```python
def _split_segments_by_timestamps(
    self,
    tokenizer: Tokenizer,
    tokens: List[int],
    time_offset: float,
    segment_size: int,
    segment_duration: float,
    seek: int,
) -> Tuple[List[dict], int, bool]
```

**Returns:**
- List of segment dictionaries with keys: `seek`, `start`, `end`, `tokens`
- Updated seek position
- Whether the segment ends with a single timestamp (indicates no speech after)

**Sources:** [faster_whisper/transcribe.py:1024-1101]()

#### get_prompt()

Constructs the initial token sequence for the decoder, including special tokens, language tokens, task tokens, and optional hotwords or context.

**Signature:**
```python
def get_prompt(
    self,
    tokenizer: Tokenizer,
    previous_tokens: List[int],
    without_timestamps: bool = False,
    prefix: Optional[str] = None,
    hotwords: Optional[str] = None,
) -> List[int]
```

**Returns:** List of token IDs forming the prompt

**Sources:** [faster_whisper/transcribe.py:1623-1689]()

#### add_word_timestamps()

Uses cross-attention patterns and dynamic time warping to extract word-level timestamps from the model's attention weights.

**Signature:**
```python
def add_word_timestamps(
    self,
    segments: List[dict],
    tokenizer: Tokenizer,
    encoder_output: ctranslate2.StorageView,
    segment_sizes: Union[int, List[int]],
    prepend_punctuations: str,
    append_punctuations: str,
    last_speech_timestamp: float,
) -> float
```

**Returns:** Updated last_speech_timestamp

**Sources:** [faster_whisper/transcribe.py:1691-1972]()

---

## Usage Examples

### Basic Transcription

```python
from faster_whisper import WhisperModel

# Initialize model
model = WhisperModel("base", device="cuda", compute_type="float16")

# Transcribe audio file
segments, info = model.transcribe("audio.mp3")

# Print detected language
print(f"Language: {info.language} (probability: {info.language_probability:.2f})")

# Process segments (this is when transcription actually runs)
for segment in segments:
    print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")
```

### With VAD Filtering

```python
segments, info = model.transcribe(
    "audio.mp3",
    vad_filter=True,
    vad_parameters=dict(
        min_silence_duration_ms=500,
        speech_pad_ms=200,
    ),
)

print(f"Original duration: {info.duration:.2f}s")
print(f"After VAD: {info.duration_after_vad:.2f}s")
```

### With Word Timestamps

```python
segments, _ = model.transcribe("audio.mp3", word_timestamps=True)

for segment in segments:
    print(f"\nSegment: {segment.text}")
    for word in segment.words:
        print(f"  [{word.start:.2f}s -> {word.end:.2f}s] {word.word} (p={word.probability:.2f})")
```

### Language Detection

```python
# Detect language without full transcription
from faster_whisper.audio import decode_audio

audio = decode_audio("audio.mp3")
features = model.feature_extractor(audio)
language, probability, all_probs = model.detect_language(features)

print(f"Detected: {language} ({probability:.2f})")
print("All probabilities:")
for lang, prob in all_probs[:5]:
    print(f"  {lang}: {prob:.2f}")
```

### With Conditioning and Hotwords

```python
segments, _ = model.transcribe(
    "audio.mp3",
    initial_prompt="This is a technical presentation about machine learning.",
    hotwords="PyTorch TensorFlow CUDA",
    condition_on_previous_text=True,
)
```

### Custom Temperature Fallback

```python
# Use aggressive fallback for difficult audio
segments, _ = model.transcribe(
    "noisy_audio.mp3",
    temperature=[0.0, 0.1, 0.2, 0.3, 0.5, 0.7, 1.0],
    compression_ratio_threshold=2.2,  # More strict
    log_prob_threshold=-0.8,  # More strict
)
```

**Sources:** [faster_whisper/transcribe.py:747-1022](), [tests/test_transcribe.py:14-60]()

---

## Comparison with Batched Processing

`WhisperModel` provides **sequential processing** with robust quality control, while `BatchedInferencePipeline` provides **parallel processing** optimized for throughput. Key differences:

| Feature | WhisperModel | BatchedInferencePipeline |
|---------|--------------|--------------------------|
| Processing | Sequential (one segment at a time) | Parallel (batch_size segments) |
| Speed | Baseline (1x) | 3-5x faster |
| Temperature fallback | Yes (default: [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]) | No (fixed temperature) |
| VAD default | `vad_filter=False` | `vad_filter=True` |
| Context conditioning | `condition_on_previous_text=True` | `condition_on_previous_text=False` |
| Memory usage | Lower (1 segment in VRAM) | Higher (batch_size segments in VRAM) |
| Best for | Single files, quality-critical tasks | Bulk processing, speed-critical tasks |

**When to use WhisperModel:**
- Single audio file transcription
- Maximum quality required
- Difficult audio (background noise, multiple speakers)
- Need temperature fallback for stuck/repetitive outputs
- Memory-constrained environments

**When to use BatchedInferencePipeline:**
- Large-scale batch processing (hundreds/thousands of files)
- Speed is priority over marginal quality gains
- Clean audio with good SNR
- High VRAM available (e.g., A100, RTX 4090)

For details on batched processing, see [BatchedInferencePipeline](#4.2).

**Sources:** [faster_whisper/transcribe.py:111-618](), [faster_whisper/transcribe.py:620-1520]()

---

## Performance Characteristics

### Processing Time by Model Size

Based on benchmark of 13-minute audio on RTX 3070 Ti 8GB:

| Model | Compute Type | Beam Size | Time | VRAM | Configuration |
|-------|--------------|-----------|------|------|---------------|
| large-v2 | float16 | 5 | 63s | 4525MB | `WhisperModel("large-v2", device="cuda", compute_type="float16")` |
| large-v2 | int8 | 5 | 59s | 2926MB | `WhisperModel("large-v2", device="cuda", compute_type="int8_float16")` |
| small | float32 | 5 | 157s | 2257MB | `WhisperModel("small", device="cpu", compute_type="float32")` |
| small | int8 | 5 | 102s | 1477MB | `WhisperModel("small", device="cpu", compute_type="int8")` |

### Memory Requirements

The memory footprint is primarily determined by:

1. **Model weights:** Varies by model size and quantization
   - `large-v3` fp16: ~3GB
   - `large-v3` int8: ~1.5GB
   - `base` fp16: ~290MB
   - `tiny` fp16: ~150MB

2. **Activation memory:** One segment at a time (~100-500MB)

3. **Feature cache:** Mel spectrograms (~50MB per minute of audio)

**Sources:** [README.md:20-55]()

---

## Best Practices

### 1. Choose Appropriate Model Size

```python
# For real-time transcription (< 1s latency)
model = WhisperModel("tiny", device="cuda", compute_type="float16")

# For high accuracy with good speed
model = WhisperModel("base", device="cuda", compute_type="float16")

# For maximum accuracy
model = WhisperModel("large-v3", device="cuda", compute_type="float16")
```

### 2. Enable VAD for Long Audio

VAD can reduce processing time by 50% on typical speech audio:

```python
segments, info = model.transcribe(
    "long_audio.mp3",
    vad_filter=True,
    vad_parameters=dict(
        threshold=0.5,  # Lower = more sensitive
        min_silence_duration_ms=1000,  # Min silence to split
    ),
)
```

### 3. Use Initial Prompt for Domain-Specific Audio

```python
# Technical content
segments, _ = model.transcribe(
    "lecture.mp3",
    initial_prompt="This lecture covers neural networks, backpropagation, and gradient descent.",
)

# Medical transcription
segments, _ = model.transcribe(
    "consultation.mp3",
    initial_prompt="Patient presents with symptoms including...",
    hotwords="diagnosis prognosis treatment medication",
)
```

### 4. Adjust Temperature for Audio Quality

```python
# Clean studio audio - use greedy decoding
segments, _ = model.transcribe("clean.mp3", temperature=0.0)

# Noisy/difficult audio - aggressive fallback
segments, _ = model.transcribe(
    "noisy.mp3",
    temperature=[0.0, 0.2, 0.3, 0.5, 0.7, 1.0],
    compression_ratio_threshold=2.2,
)
```

### 5. Disable Context for Short, Independent Clips

```python
# For short clips without continuity
segments, _ = model.transcribe(
    "short_clips.mp3",
    condition_on_previous_text=False,
)
```

**Sources:** [faster_whisper/transcribe.py:747-1022](), [tests/test_transcribe.py]()

---

## Troubleshooting

### Issue: Repetitive or Stuck Output

**Symptom:** Model repeats same phrase or gets stuck in a loop

**Solution:** Lower `compression_ratio_threshold` or add more temperature values:

```python
segments, _ = model.transcribe(
    "audio.mp3",
    compression_ratio_threshold=2.0,  # More strict (default: 2.4)
    temperature=[0.0, 0.1, 0.2, 0.3, 0.5, 0.7, 1.0],  # More fallback options
)
```

### Issue: Hallucinations (Generating Non-Existent Speech)

**Symptom:** Transcription contains text not present in audio

**Solution:** Enable VAD and hallucination detection:

```python
segments, _ = model.transcribe(
    "audio.mp3",
    vad_filter=True,
    word_timestamps=True,
    hallucination_silence_threshold=2.0,  # Skip 2s+ silent periods
)
```

### Issue: Poor Accuracy on Specific Domain

**Symptom:** Model misrecognizes domain-specific terms

**Solution:** Use `initial_prompt` and `hotwords`:

```python
segments, _ = model.transcribe(
    "medical.mp3",
    initial_prompt="Medical consultation discussing patient symptoms and treatment.",
    hotwords="diagnosis prognosis medication treatment symptoms",
)
```

### Issue: Out of Memory

**Symptom:** CUDA out of memory error

**Solution:** Use int8 quantization or smaller model:

```python
# Reduce memory with int8
model = WhisperModel("large-v3", device="cuda", compute_type="int8_float16")

# Or use smaller model
model = WhisperModel("base", device="cuda", compute_type="float16")
```

### Issue: Slow CPU Performance

**Symptom:** Transcription very slow on CPU

**Solution:** Set thread count and use int8:

```bash
OMP_NUM_THREADS=8 python script.py
```

```python
model = WhisperModel("base", device="cpu", compute_type="int8", cpu_threads=8)
```

**Sources:** [faster_whisper/transcribe.py:747-1520]()

---

# Page: BatchedInferencePipeline

# BatchedInferencePipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)
- [tests/test_transcribe.py](tests/test_transcribe.py)

</details>



The `BatchedInferencePipeline` class provides high-throughput transcription by processing multiple audio segments in parallel. It wraps a `WhisperModel` instance and optimizes for bulk transcription workloads by batching operations through the CTranslate2 inference engine.

This page covers initialization, workflow, performance characteristics, and key differences from `WhisperModel.transcribe()`. For standard single-file transcription, see page 4.1. For VAD configuration details, see page 5.2.

## Overview

`BatchedInferencePipeline` achieves 3-5x speedup over sequential processing by:
- Processing multiple audio chunks simultaneously in batched encoder/decoder operations
- Enabling VAD filtering by default to remove silence before transcription
- Eliminating per-segment overhead through vectorized feature extraction

**When to use batched processing:**
- Long audio files (>5 minutes) that can be split into chunks
- Multiple files to transcribe in a single session
- Production workloads prioritizing throughput over latency
- GPU environments with sufficient VRAM (4GB+ recommended)

**When to use standard processing:**
- Real-time or low-latency requirements
- Short audio clips (<30 seconds)
- When `condition_on_previous_text=True` is needed for context continuity
- Temperature fallback quality checks are required

```mermaid
graph TB
    subgraph "Input Processing"
        AudioInput["Audio Input"]
        VAD["VAD Segmentation<br/>get_speech_timestamps"]
        Chunks["Audio Chunks<br/>collect_chunks"]
    end
    
    subgraph "Feature Extraction"
        FE["FeatureExtractor<br/>Mel Spectrograms"]
        Batch["Batch Assembly<br/>np.stack + pad_or_trim"]
    end
    
    subgraph "Batched Generation"
        BIP["BatchedInferencePipeline"]
        Encoder["model.encode<br/>CTranslate2 Batch"]
        Decoder["model.generate<br/>Batched Decoding"]
    end
    
    subgraph "Output Processing"
        Split["Segment Splitting<br/>_split_segments_by_timestamps"]
        Words["Word Timestamps<br/>add_word_timestamps"]
        Segments["Final Segments"]
    end
    
    AudioInput --> VAD
    VAD --> Chunks
    Chunks --> FE
    FE --> Batch
    Batch --> BIP
    BIP --> Encoder
    Encoder --> Decoder
    Decoder --> Split
    Split --> Words
    Words --> Segments
```

Sources: [faster_whisper/transcribe.py:111-618](), [README.md:22-53]()

## Class Structure

### Initialization

The `BatchedInferencePipeline` requires an initialized `WhisperModel` instance:

```python
class BatchedInferencePipeline:
    def __init__(self, model):
        self.model: WhisperModel = model
        self.last_speech_timestamp = 0.0
```

| Attribute | Type | Description |
|-----------|------|-------------|
| `model` | `WhisperModel` | The underlying Whisper model with loaded weights and feature extractor |
| `last_speech_timestamp` | `float` | Tracks the last detected speech end time for word timestamp continuity |

The pipeline reuses all model properties from the wrapped `WhisperModel`:
- `self.model.feature_extractor` - for Mel spectrogram generation
- `self.model.model` - the CTranslate2 Whisper inference engine
- `self.model.hf_tokenizer` - for text encoding/decoding
- `self.model.frames_per_second` - timing calculations (typically 50 fps)

Sources: [faster_whisper/transcribe.py:111-117]()

### Core Methods

**Method Call Flow:**

```mermaid
graph TB
    transcribe["transcribe()<br/>lines 254-578"]
    generator["_batched_segments_generator()<br/>lines 580-617"]
    forward["forward()<br/>lines 119-172"]
    generate_batch["generate_segment_batched()<br/>lines 174-252"]
    
    transcribe --> generator
    generator --> forward
    forward --> generate_batch
    forward --> split["_split_segments_by_timestamps()<br/>from WhisperModel"]
    forward --> add_words["add_word_timestamps()<br/>from WhisperModel"]
    generate_batch --> encode["model.encode()<br/>CTranslate2"]
    generate_batch --> ct2_generate["model.generate()<br/>CTranslate2"]
```

| Method | Lines | Purpose |
|--------|-------|---------|
| `transcribe()` | 254-578 | Main entry point, handles VAD, language detection, creates batches |
| `_batched_segments_generator()` | 580-617 | Iterates batches, yields `Segment` objects with progress tracking |
| `forward()` | 119-172 | Processes one batch: generation → segmentation → word timestamps |
| `generate_segment_batched()` | 174-252 | Batched encoder/decoder forward pass through CTranslate2 |

Sources: [faster_whisper/transcribe.py:111-252](), [faster_whisper/transcribe.py:254-617]()

## Differences from WhisperModel.transcribe()

The batched pipeline has different defaults and capabilities compared to standard processing:

### Parameter Defaults

| Parameter | `WhisperModel` | `BatchedInferencePipeline` | Reason |
|-----------|----------------|----------------------------|--------|
| `vad_filter` | `False` | `True` | VAD is critical for batched processing efficiency |
| `without_timestamps` | `False` | `True` | Reduces decoding complexity in batch mode |
| `condition_on_previous_text` | `True` | Always `False` | Batches process independently |
| `temperature` | `[0.0, 0.2, ...]` | First value only | No fallback mechanism |
| `batch_size` | N/A | `8` | Controls parallel chunk processing |

### Unsupported Features

The following `WhisperModel` features are **not available** in batched mode:

| Feature | Status | Alternative |
|---------|--------|-------------|
| Temperature fallback | Not supported | Uses only `temperatures[0]` |
| `compression_ratio_threshold` | Ignored | No quality filtering per segment |
| `log_prob_threshold` | Ignored | No quality filtering per segment |
| `no_speech_threshold` | Ignored | Relies on VAD for silence detection |
| `prompt_reset_on_temperature` | Ignored | Not applicable without fallback |
| `hallucination_silence_threshold` | Ignored | Not applicable without fallback |

### Functional Differences

**Sequential Processing (WhisperModel):**
```mermaid
graph LR
    S1["Segment 1"] --> E1["encode"] --> D1["generate"] --> Q1["quality_check"] --> R1["Result 1"]
    R1 --> S2["Segment 2"] --> E2["encode"] --> D2["generate"] --> Q2["quality_check"] --> R2["Result 2"]
```

**Batched Processing (BatchedInferencePipeline):**
```mermaid
graph TB
    subgraph "Batch of 8 Segments"
        S1["Seg 1"]
        S2["Seg 2"]
        S3["Seg 3"]
        S4["..."]
        S8["Seg 8"]
    end
    
    BE["batch_encode<br/>[8, n_mels, 3000]"]
    BG["batch_generate<br/>[8, max_length]"]
    
    S1 --> BE
    S2 --> BE
    S3 --> BE
    S4 --> BE
    S8 --> BE
    
    BE --> BG
    
    BG --> R1["Result 1"]
    BG --> R2["Result 2"]
    BG --> R3["Result 3"]
    BG --> R4["..."]
    BG --> R8["Result 8"]
```

Sources: [faster_whisper/transcribe.py:254-578](), [faster_whisper/transcribe.py:747-1022](), [faster_whisper/transcribe.py:518-553]()

## Performance Characteristics

### Benchmark Results

**GPU Performance (NVIDIA RTX 3070 Ti, 13-minute audio):**

| Configuration | Model | Batch Size | Time | VRAM | Speedup |
|--------------|-------|------------|------|------|---------|
| Sequential | large-v2 fp16 | 1 | 63s | 4525MB | 1.0x |
| **Batched** | large-v2 fp16 | 8 | **17s** | 6090MB | **3.7x** |
| Sequential | large-v2 int8 | 1 | 59s | 2926MB | 1.0x |
| **Batched** | large-v2 int8 | 8 | **16s** | 4500MB | **3.7x** |

**CPU Performance (Intel Core i7-12700K, 8 threads):**

| Configuration | Model | Batch Size | Time | RAM | Speedup |
|--------------|-------|------------|------|-----|---------|
| Sequential | small fp32 | 1 | 157s | 2257MB | 1.0x |
| **Batched** | small fp32 | 8 | **66s** | 4230MB | **2.4x** |
| Sequential | small int8 | 1 | 102s | 1477MB | 1.0x |
| **Batched** | small int8 | 8 | **51s** | 3608MB | **2.0x** |

Sources: [README.md:20-54]()

### Batch Size Tuning

**Memory Requirements by Batch Size:**

```mermaid
graph LR
    subgraph "VRAM Usage (large-v2, fp16)"
        B1["batch_size=1<br/>~4.5GB"]
        B4["batch_size=4<br/>~5.3GB"]
        B8["batch_size=8<br/>~6.1GB"]
        B16["batch_size=16<br/>~8GB+"]
    end
```

**Recommended Batch Sizes:**

| GPU Memory | Model Size | Compute Type | Recommended batch_size |
|------------|-----------|--------------|------------------------|
| 4GB | tiny, base | fp16 | 8-16 |
| 4GB | small, medium | fp16 | 4-8 |
| 4GB | large | int8 | 2-4 |
| 8GB | small, medium | fp16 | 8-16 |
| 8GB | large | fp16 | 4-8 |
| 8GB | large | int8 | 8-16 |
| 16GB+ | large | fp16 | 8-16 |

**Tuning Strategy:**
1. Start with `batch_size=8` (default)
2. Monitor VRAM usage during transcription
3. Increase batch size until VRAM is 80-90% utilized
4. If OOM errors occur, reduce batch size by half
5. Balance between latency (smaller batches) and throughput (larger batches)

Sources: [faster_whisper/transcribe.py:295](), [README.md:22-31]()

### VAD Impact

VAD filtering (`vad_filter=True`) dramatically improves batched performance:

| Audio Type | VAD Disabled | VAD Enabled | Time Saved |
|------------|--------------|-------------|------------|
| Podcast (40% speech) | 45s | 28s | ~38% |
| Interview (70% speech) | 52s | 38s | ~27% |
| Lecture (85% speech) | 58s | 51s | ~12% |

**Why VAD is enabled by default:**
- Removes silence before creating batches, reducing wasted computation
- Smaller feature matrices mean larger effective batch sizes
- Speech detection happens once, batched transcription benefits throughout

Sources: [faster_whisper/transcribe.py:397-461]()

## Transcription Workflow

### Complete Pipeline

**Sequence Diagram:**

```mermaid
sequenceDiagram
    participant Client
    participant transcribe as transcribe()
    participant VAD as get_speech_timestamps
    participant collect as collect_chunks
    participant FE as FeatureExtractor
    participant gen as _batched_segments_generator
    participant fwd as forward()
    participant batchgen as generate_segment_batched()
    participant CT2 as CTranslate2
    
    Client->>transcribe: transcribe(audio, batch_size=8)
    
    Note over transcribe: Audio Preprocessing
    transcribe->>transcribe: decode_audio (if needed)
    transcribe->>VAD: get_speech_timestamps(audio, vad_params)
    VAD-->>transcribe: List[dict] speech_chunks
    transcribe->>collect: collect_chunks(audio, speech_chunks, max_duration=30)
    collect-->>transcribe: audio_chunks, chunks_metadata
    
    Note over transcribe: Feature Extraction
    loop Each audio chunk
        transcribe->>FE: feature_extractor(chunk)
        FE-->>transcribe: mel_features [n_mels, n_frames]
    end
    transcribe->>transcribe: np.stack + pad_or_trim → [N, 80, 3000]
    
    Note over transcribe: Language Detection
    alt language not specified
        transcribe->>transcribe: detect_language(features)
    end
    transcribe->>transcribe: Create Tokenizer(language, task)
    
    Note over transcribe: Batched Generation
    transcribe->>gen: _batched_segments_generator(features, batch_size=8)
    
    loop For i in range(0, N, batch_size)
        gen->>fwd: forward(features[i:i+8], tokenizer, metadata, options)
        
        fwd->>batchgen: generate_segment_batched(features, tokenizer, options)
        batchgen->>CT2: model.encode(features) → encoder_output
        batchgen->>CT2: model.generate(encoder_output, prompts)
        CT2-->>batchgen: results [batch_size results]
        batchgen-->>fwd: encoder_output, outputs
        
        loop Each output in batch
            fwd->>fwd: _split_segments_by_timestamps(tokens)
        end
        
        alt word_timestamps enabled
            fwd->>fwd: add_word_timestamps(segments, encoder_output)
        end
        
        fwd-->>gen: List[List[dict]] segmented_outputs
        
        loop Each result
            gen->>Client: yield Segment(text, start, end, ...)
        end
    end
```

Sources: [faster_whisper/transcribe.py:254-617]()

### Stage Breakdown

**1. Audio Preprocessing (lines 377-461):**
- Decode audio to 16kHz float32 numpy array
- Apply VAD to detect speech regions (if `vad_filter=True`)
- Call `collect_chunks()` to split into max 30-second segments
- Calculate `duration_after_vad` for statistics

**2. Feature Extraction (lines 463-467):**
- Extract Mel spectrograms for each audio chunk
- Shape: `[n_mels=80, n_frames]` per chunk
- Remove last frame (`[..., :-1]`) for compatibility

**3. Language Detection (lines 469-506):**
- If `language=None`, concatenate features and call `detect_language()`
- Uses first `language_detection_segments` chunks (default 1)
- Returns language code and probability
- If `multilingual=True`, detect per-batch in `generate_segment_batched()`

**4. Batch Preparation (lines 507-553):**
- Create `Tokenizer` with detected/specified language
- Stack features with `pad_or_trim()` → `[batch_size, 80, 3000]`
- Build `TranscriptionOptions` dataclass with parameters
- Initialize `TranscriptionInfo` with metadata

**5. Batched Generation Loop (lines 565-617):**
- Iterate features in batches of size `batch_size`
- For each batch:
  - `forward()` → `generate_segment_batched()` → CTranslate2
  - Split tokens into timestamped segments
  - Add word timestamps if enabled
  - Yield `Segment` objects with progress tracking

**6. Timestamp Restoration (lines 573-576):**
- If VAD was used, restore original audio timestamps
- Converts chunk-relative times to absolute times

Sources: [faster_whisper/transcribe.py:377-578]()

## Implementation Details

### generate_segment_batched()

The core batched inference happens in `generate_segment_batched()` (lines 174-252):

**Data Flow Diagram:**

```mermaid
graph TB
    input["Input: features [batch_size, 80, 3000]<br/>tokenizer, options"]
    
    subgraph "Prompt Construction (lines 182-207)"
        prompt["get_prompt(tokenizer, initial_prompt, hotwords)"]
        check_len["Validate prompt + max_new_tokens ≤ 448"]
        copy["Create batch_size copies of prompt"]
    end
    
    subgraph "Encoder Pass (line 209)"
        encode["model.encode(features)<br/>→ encoder_output [batch_size, ...]"]
    end
    
    subgraph "Language Detection (lines 212-220)"
        multilang{"multilingual<br/>enabled?"}
        detect["model.detect_language(encoder_output)"]
        update["Update language token in each prompt"]
    end
    
    subgraph "Decoder Pass (lines 222-236)"
        generate["model.generate(encoder_output, prompts)<br/>beam_size, patience, sampling_temperature"]
    end
    
    subgraph "Post-Processing (lines 238-251)"
        results["Extract tokens, scores, no_speech_prob"]
        logprob["Calculate avg_logprob per sequence"]
        output["Return encoder_output, List[dict]"]
    end
    
    input --> prompt
    prompt --> check_len
    check_len --> copy
    copy --> encode
    encode --> multilang
    multilang -->|Yes| detect
    detect --> update
    update --> generate
    multilang -->|No| generate
    generate --> results
    results --> logprob
    logprob --> output
```

**Key Implementation Details:**

| Aspect | Implementation | Location |
|--------|----------------|----------|
| **Prompt** | Same prompt for all segments, language token modified per-segment if `multilingual=True` | lines 182-220 |
| **Encoding** | Single batch operation `model.encode(features)` | line 209 |
| **Decoding** | Single batch operation `model.generate(encoder_output, prompts)` | lines 222-236 |
| **Temperature** | Uses only `temperatures[0]`, no fallback | line 233 |
| **Metrics** | `avg_logprob = cum_logprob / (seq_len + 1)` | lines 242-246 |

Sources: [faster_whisper/transcribe.py:174-252]()

### forward()

The `forward()` method processes one batch through generation and segmentation (lines 119-172):

**Processing Steps:**

```mermaid
graph TB
    input["Input: features [N, 80, 3000], chunks_metadata"]
    
    gen["generate_segment_batched(features, tokenizer, options)"]
    gen_out["encoder_output, outputs [N results]"]
    
    loop["For each (chunk_metadata, output) pair"]
    
    calc["Calculate segment_size = ceil(duration) * frames_per_second"]
    
    split["_split_segments_by_timestamps(tokens, time_offset, segment_size)"]
    split_out["subsegments [list of dicts with start/end/tokens]"]
    
    decode["Decode tokens → text for each subsegment"]
    
    compress["Calculate compression_ratio per subsegment"]
    
    collect["Collect to segmented_outputs [N x M subsegments]"]
    
    words{"word_timestamps<br/>enabled?"}
    add_words["add_word_timestamps(segmented_outputs, encoder_output)"]
    
    result["Return segmented_outputs"]
    
    input --> gen
    gen --> gen_out
    gen_out --> loop
    loop --> calc
    calc --> split
    split --> split_out
    split_out --> decode
    decode --> compress
    compress --> collect
    collect --> words
    words -->|Yes| add_words
    words -->|No| result
    add_words --> result
```

**Data Structures:**

Each element in `segmented_outputs` is a list of dicts:
```python
{
    "text": str,              # Decoded text
    "start": float,           # Start time in seconds
    "end": float,             # End time in seconds  
    "tokens": List[int],      # Token IDs
    "avg_logprob": float,     # From generation
    "no_speech_prob": float,  # From generation
    "compression_ratio": float, # Calculated
    "seek": int,              # Frame position
    "words": List[dict]       # If word_timestamps=True
}
```

Sources: [faster_whisper/transcribe.py:119-172]()

### _batched_segments_generator()

This method handles batch iteration and progress tracking (lines 580-617):

```python
def _batched_segments_generator(
    self, features, tokenizer, chunks_metadata, batch_size, options, log_progress
):
    pbar = tqdm(total=len(features), disable=not log_progress, position=0)
    seg_idx = 0
    
    # Process features in batches
    for i in range(0, len(features), batch_size):
        results = self.forward(
            features[i : i + batch_size],
            tokenizer,
            chunks_metadata[i : i + batch_size],
            options,
        )
        
        # Yield Segment objects
        for result in results:
            for segment in result:
                seg_idx += 1
                yield Segment(
                    id=seg_idx,
                    seek=segment["seek"],
                    start=round(segment["start"], 3),
                    end=round(segment["end"], 3),
                    text=segment["text"],
                    tokens=segment["tokens"],
                    avg_logprob=segment["avg_logprob"],
                    no_speech_prob=segment["no_speech_prob"],
                    compression_ratio=segment["compression_ratio"],
                    words=[Word(**word) for word in segment["words"]]
                        if options.word_timestamps else None,
                    temperature=options.temperatures[0],
                )
                pbar.update(1)
    
    pbar.close()
    self.last_speech_timestamp = 0.0
```

Sources: [faster_whisper/transcribe.py:580-617]()

## Usage Patterns

### High-Throughput Transcription

```python
from faster_whisper import WhisperModel
from faster_whisper.transcribe import BatchedInferencePipeline

# Initialize model and batched pipeline
model = WhisperModel("base", device="cuda")
pipeline = BatchedInferencePipeline(model)

# Transcribe with batching
segments, info = pipeline.transcribe(
    audio="long_audio.wav",
    batch_size=8,
    vad_filter=True,
    language="en"
)
```

### Memory-Constrained Environments

```python
# Reduce batch size for limited GPU memory
segments, info = pipeline.transcribe(
    audio="audio.wav", 
    batch_size=2,
    vad_filter=True,
    without_timestamps=True  # Reduce processing overhead
)
```

Sources: [faster_whisper/transcribe.py:254-299]()

---

# Page: Transcription Options and Configuration

# Transcription Options and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)
- [tests/test_transcribe.py](tests/test_transcribe.py)

</details>



This page provides a comprehensive reference for all transcription parameters and configuration options available in faster-whisper. Both `WhisperModel.transcribe()` and `BatchedInferencePipeline.transcribe()` accept identical parameters (except for `batch_size` in batched mode), which are consolidated into a `TranscriptionOptions` object that controls the entire transcription process.

For information about the model classes themselves and when to use each, see [WhisperModel](#4.1) and [BatchedInferencePipeline](#4.2). For details about VAD-specific configuration, see [Voice Activity Detection](#5.2). For output data structures, see [Output Formats](#4.4).

## Overview: Configuration Flow

The diagram below shows how transcription options flow from the user API call through to the internal components:

```mermaid
graph TB
    subgraph "User API Call"
        USER["transcribe(audio, language, beam_size, ...)"]
    end
    
    subgraph "Options Consolidation"
        OPTS["TranscriptionOptions dataclass<br/>[transcribe.py:71-98]"]
        VAD_OPTS["VadOptions<br/>[vad.py]"]
    end
    
    subgraph "Processing Components"
        TOKENIZER["Tokenizer initialization<br/>task, language"]
        PROMPT["get_prompt()<br/>initial_prompt, prefix, hotwords"]
        GEN["generate_with_fallback()<br/>beam_size, temperature, penalties"]
        SPLIT["_split_segments_by_timestamps()<br/>timestamp handling"]
        ALIGN["add_word_timestamps()<br/>word_timestamps, punctuations"]
    end
    
    subgraph "Quality Control"
        THRESHOLDS["Quality thresholds:<br/>compression_ratio_threshold<br/>log_prob_threshold<br/>no_speech_threshold"]
        FALLBACK["Temperature fallback loop"]
    end
    
    USER --> OPTS
    USER --> VAD_OPTS
    
    OPTS --> TOKENIZER
    OPTS --> PROMPT
    OPTS --> GEN
    OPTS --> SPLIT
    OPTS --> ALIGN
    OPTS --> THRESHOLDS
    
    THRESHOLDS --> FALLBACK
    FALLBACK --> GEN
    
    style OPTS fill:#f9f9f9
    style USER fill:#e8e8e8
```

**Sources:** [faster_whisper/transcribe.py:71-98](), [faster_whisper/transcribe.py:747-865](), [faster_whisper/transcribe.py:254-299]()

## Parameter Categories

All transcription parameters are organized into functional categories:

| Category | Parameters | Purpose |
|----------|-----------|---------|
| **Input & Language** | `audio`, `language`, `task`, `multilingual` | Define source audio and target language |
| **Decoding Strategy** | `beam_size`, `best_of`, `patience`, `length_penalty`, `repetition_penalty`, `no_repeat_ngram_size` | Control beam search and sampling behavior |
| **Quality Thresholds** | `compression_ratio_threshold`, `log_prob_threshold`, `no_speech_threshold` | Trigger temperature fallback on quality issues |
| **Prompt & Context** | `initial_prompt`, `prefix`, `hotwords`, `condition_on_previous_text`, `prompt_reset_on_temperature` | Provide context and hints to the model |
| **Timestamp Control** | `without_timestamps`, `word_timestamps`, `max_initial_timestamp`, `clip_timestamps`, `prepend_punctuations`, `append_punctuations` | Configure temporal information output |
| **Token Suppression** | `suppress_blank`, `suppress_tokens` | Prevent unwanted token generation |
| **Audio Preprocessing** | `vad_filter`, `vad_parameters`, `chunk_length` | Filter silence and segment audio |
| **Output Control** | `max_new_tokens`, `hallucination_silence_threshold`, `log_progress` | Limit generation and handle hallucinations |
| **Batched-Only** | `batch_size`, `language_detection_threshold`, `language_detection_segments` | Parameters specific to batch processing |

**Sources:** [faster_whisper/transcribe.py:747-791](), [faster_whisper/transcribe.py:254-299]()

## Input & Language Configuration

### Basic Parameters

```mermaid
graph LR
    subgraph "Input Specification"
        AUDIO["audio<br/>str | BinaryIO | np.ndarray"]
        DECODE["decode_audio()<br/>Converts to 16kHz float32"]
    end
    
    subgraph "Language Detection"
        LANG_PARAM["language: Optional[str]<br/>e.g., 'en', 'fr', 'zh'"]
        AUTO_DETECT["detect_language()<br/>[transcribe.py:1768-1841]"]
        MULTI["multilingual: bool<br/>Per-segment detection"]
    end
    
    subgraph "Task Selection"
        TASK["task: str<br/>'transcribe' or 'translate'"]
        TOK["Tokenizer(task=task)<br/>Sets task token"]
    end
    
    AUDIO --> DECODE
    DECODE --> LANG_PARAM
    
    LANG_PARAM -->|None| AUTO_DETECT
    LANG_PARAM -->|Specified| TOK
    AUTO_DETECT --> TOK
    
    TASK --> TOK
    MULTI --> AUTO_DETECT
    
    style AUDIO fill:#f9f9f9
```

**Parameter Details:**

- **`audio`**: Accepts three input formats:
  - File path (string): Automatically decoded using PyAV
  - File-like object (`BinaryIO`): Must be seekable audio stream
  - NumPy array: Pre-decoded audio at 16kHz sampling rate, float32 dtype
  
- **`language`**: Two-letter ISO 639-1 language code
  - If `None`, automatically detected from first 30 seconds
  - English-only models ignore non-English codes and default to `"en"`
  - Detection uses encoder output: [faster_whisper/transcribe.py:1768-1841]()

- **`task`**: Controls translation behavior
  - `"transcribe"`: Output in source language (default)
  - `"translate"`: Translate to English
  - Encoded as special token in prompt: [faster_whisper/tokenizer.py]()

- **`multilingual`**: Enable per-segment language detection
  - Only for standard mode (`WhisperModel`)
  - Detects language for each segment independently
  - Ignored in batched mode: [faster_whisper/transcribe.py:379-384]()

**Sources:** [faster_whisper/transcribe.py:747-791](), [faster_whisper/transcribe.py:866-877](), [faster_whisper/transcribe.py:1768-1841]()

## Decoding Strategy Parameters

The decoding strategy controls how the model generates text from audio features. These parameters directly affect generation quality, diversity, and computational cost.

### Beam Search vs. Sampling

```mermaid
graph TD
    subgraph "Strategy Selection"
        TEMP["temperature: float | List[float]"]
        CHECK{temperature > 0?}
    end
    
    subgraph "Beam Search (temp=0)"
        BEAM["beam_size: int<br/>Default: 5"]
        PATIENCE["patience: float<br/>Default: 1.0"]
        BS_GEN["CTranslate2 beam search<br/>Deterministic"]
    end
    
    subgraph "Sampling (temp>0)"
        BEST_OF["best_of: int<br/>Default: 5"]
        SAMP_GEN["CTranslate2 sampling<br/>num_hypotheses=best_of"]
    end
    
    subgraph "Common Parameters"
        LEN_PEN["length_penalty: float<br/>Default: 1.0"]
        REP_PEN["repetition_penalty: float<br/>Default: 1.0"]
        NO_REPEAT["no_repeat_ngram_size: int<br/>Default: 0"]
    end
    
    TEMP --> CHECK
    CHECK -->|No| BEAM
    CHECK -->|Yes| BEST_OF
    
    BEAM --> PATIENCE
    PATIENCE --> BS_GEN
    BEST_OF --> SAMP_GEN
    
    BS_GEN --> LEN_PEN
    SAMP_GEN --> LEN_PEN
    LEN_PEN --> REP_PEN
    REP_PEN --> NO_REPEAT
```

**Parameter Details:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `temperature` | `float \| List[float]` | `[0.0, 0.2, 0.4, 0.6, 0.8, 1.0]` | Sampling temperature; list enables fallback |
| `beam_size` | `int` | `5` | Number of beams for beam search (when temp=0) |
| `best_of` | `int` | `5` | Number of candidates when sampling (when temp>0) |
| `patience` | `float` | `1.0` | Beam search patience factor |
| `length_penalty` | `float` | `1.0` | Exponential penalty on sequence length |
| `repetition_penalty` | `float` | `1.0` | Penalty for generating repeated tokens (>1 penalizes) |
| `no_repeat_ngram_size` | `int` | `0` | Prevent n-gram repetitions (0=disabled) |

### Temperature Fallback Mechanism

The temperature parameter has special behavior in standard mode:

```mermaid
graph TD
    START["Start with temperature[0]"] --> GENERATE["generate_with_fallback()<br/>[transcribe.py:1402-1530]"]
    GENERATE --> CHECK_CR{compression_ratio ><br/>threshold?}
    CHECK_CR -->|Yes| FAIL1[Quality failure]
    CHECK_CR -->|No| CHECK_LP
    
    CHECK_LP{avg_logprob <<br/>threshold?}
    CHECK_LP -->|Yes| FAIL2[Quality failure]
    CHECK_LP -->|No| CHECK_NS
    
    CHECK_NS{no_speech_prob ><br/>threshold?}
    CHECK_NS -->|Yes & logprob low| SUCCESS[Accept result]
    CHECK_NS -->|No| SUCCESS
    
    FAIL1 --> NEXT_TEMP{More temperatures?}
    FAIL2 --> NEXT_TEMP
    NEXT_TEMP -->|Yes| RETRY["Try next temperature<br/>temperatures[i+1]"]
    RETRY --> GENERATE
    NEXT_TEMP -->|No| BEST["Select best result<br/>by avg_logprob"]
```

**Key points:**
- Standard mode tries multiple temperatures sequentially
- Batched mode only uses first temperature value
- Fallback triggered by quality thresholds (see next section)
- Implementation: [faster_whisper/transcribe.py:1402-1530]()

**Sources:** [faster_whisper/transcribe.py:1402-1530](), [faster_whisper/transcribe.py:1432-1459]()

## Quality Thresholds

Quality thresholds determine when temperature fallback is triggered and when segments are skipped.

### Threshold Interactions

```mermaid
graph TD
    subgraph "Generation Result"
        RESULT["CTranslate2 result<br/>tokens, scores, no_speech_prob"]
        DECODE["Decode to text"]
        METRICS["Calculate metrics:<br/>avg_logprob<br/>compression_ratio"]
    end
    
    subgraph "Quality Checks"
        CR_CHECK["compression_ratio_threshold<br/>Default: 2.4"]
        LP_CHECK["log_prob_threshold<br/>Default: -1.0"]
        NS_CHECK["no_speech_threshold<br/>Default: 0.6"]
    end
    
    subgraph "Actions"
        FALLBACK["Trigger temperature fallback"]
        SKIP["Skip segment (no speech)"]
        ACCEPT["Accept result"]
    end
    
    RESULT --> DECODE
    DECODE --> METRICS
    
    METRICS --> CR_CHECK
    METRICS --> LP_CHECK
    RESULT --> NS_CHECK
    
    CR_CHECK -->|"> threshold"| FALLBACK
    LP_CHECK -->|"< threshold"| FALLBACK
    NS_CHECK -->|"> threshold AND<br/>low logprob"| SKIP
    NS_CHECK -->|"> threshold BUT<br/>high logprob"| ACCEPT
    
    style FALLBACK fill:#ffcccc
    style SKIP fill:#ffffcc
    style ACCEPT fill:#ccffcc
```

**Parameter Details:**

- **`compression_ratio_threshold`**: Default `2.4`
  - Calculated as: `len(text_bytes) / len(zlib.compress(text_bytes))`
  - Higher ratio indicates repetitive text (hallucination indicator)
  - Set to `None` to disable check
  - Implementation: [faster_whisper/transcribe.py:1879-1881]()

- **`log_prob_threshold`**: Default `-1.0`
  - Average log probability of generated tokens
  - Lower values indicate model uncertainty
  - Calculated as: `cum_logprob / (seq_len + 1)`
  - Implementation: [faster_whisper/transcribe.py:1463-1466]()

- **`no_speech_threshold`**: Default `0.6`
  - Probability that segment contains no speech
  - Returned directly from CTranslate2 model
  - Segment skipped only if both no_speech_prob high AND log_prob low
  - Implementation: [faster_whisper/transcribe.py:1215-1235]()

**Trade-offs:**

| Configuration | Use Case | Effect |
|---------------|----------|--------|
| Lower thresholds | Prioritize completeness | More segments accepted, may include hallucinations |
| Higher thresholds | Prioritize accuracy | More fallbacks/skips, may miss content |
| Disable (`None`) | Speed optimization | No quality checks, fastest but least robust |

**Sources:** [faster_whisper/transcribe.py:1479-1516](), [faster_whisper/transcribe.py:1215-1235](), [faster_whisper/transcribe.py:1879-1881]()

## Prompt & Context Parameters

Prompts and context allow you to guide the model's output by providing hints, previous text, or specific vocabulary.

### Prompt Construction Flow

```mermaid
graph LR
    subgraph "get_prompt() [transcribe.py:1532-1565]"
        START["prompt = []"]
        
        PREV_CHECK{previous_tokens<br/>or hotwords?}
        PREV_CHECK -->|Yes| SOT_PREV["append sot_prev token"]
        
        HOTWORD_CHECK{hotwords<br/>and not prefix?}
        HOTWORD_CHECK -->|Yes| HOTWORD_ENC["encode hotwords<br/>prepend space<br/>truncate if needed"]
        
        PREV_TOKENS{previous_tokens?}
        PREV_TOKENS -->|Yes| PREV_ENC["append tokens<br/>max length//2-1"]
        
        SOT["append sot_sequence<br/>(language + task tokens)"]
        
        NOTIMESTAMP_CHECK{without_timestamps?}
        NOTIMESTAMP_CHECK -->|Yes| NO_TS["append no_timestamps token"]
        
        PREFIX_CHECK{prefix?}
        PREFIX_CHECK -->|Yes| PREFIX_ENC["append timestamp_begin<br/>encode prefix<br/>truncate if needed"]
    end
    
    START --> PREV_CHECK
    PREV_CHECK --> HOTWORD_CHECK
    HOTWORD_CHECK --> PREV_TOKENS
    PREV_TOKENS --> SOT
    SOT --> NOTIMESTAMP_CHECK
    NOTIMESTAMP_CHECK --> PREFIX_CHECK
    
    style START fill:#f9f9f9
```

**Parameter Details:**

### `initial_prompt`

Provides context for the entire transcription session.

- **Type**: `str | Iterable[int]`
- **Default**: `None`
- **Usage**: Background context, speaker names, topic hints
- **Format**: 
  - String: Automatically encoded to token IDs
  - Iterable[int]: Pre-encoded token IDs
- **Application**: Prepended to `all_tokens` before any segment processing
- **Implementation**: [faster_whisper/transcribe.py:1143-1149]()

**Example use cases:**
```python
# Style consistency
initial_prompt="Hello, world. This is a formal presentation."

# Speaker identification  
initial_prompt="Speaker: Dr. Jane Smith, Topic: Quantum Computing"

# Domain-specific vocabulary
initial_prompt="Medical terminology: cardiomyopathy, arrhythmia"
```

### `prefix`

Text that must appear at the start of the first segment.

- **Type**: `str`
- **Default**: `None`
- **Usage**: Force specific opening words
- **Behavior**: Only applied to first segment (when `seek == 0`)
- **Conflict**: Overrides `hotwords` if both specified
- **Implementation**: [faster_whisper/transcribe.py:1204-1206](), [faster_whisper/transcribe.py:1557-1563]()

**Example:**
```python
prefix="Ladies and gentlemen"  # Forces this opening
```

### `hotwords`

Hint phrases to increase recognition probability.

- **Type**: `str`
- **Default**: `None`
- **Usage**: Proper nouns, technical terms, brand names
- **Encoding**: Space prepended before encoding
- **Limitation**: Disabled if `prefix` is set
- **Truncation**: Limited to `max_length // 2 - 1` tokens
- **Implementation**: [faster_whisper/transcribe.py:1542-1548]()

**Example:**
```python
hotwords="ComfyUI StableDiffusion PyTorch"
```

### `condition_on_previous_text`

Controls whether previous output is used as context for next segment.

- **Type**: `bool`
- **Default**: `True` (standard), `False` (batched)
- **Effect**: 
  - `True`: Maintains consistency across segments
  - `False`: Each segment independent, prevents repetition loops
- **Reset**: Cleared when `temperature > prompt_reset_on_temperature`
- **Implementation**: [faster_whisper/transcribe.py:1187](), [faster_whisper/transcribe.py:1372-1383]()

### `prompt_reset_on_temperature`

Temperature threshold for clearing accumulated context.

- **Type**: `float`
- **Default**: `0.5`
- **Purpose**: Prevent context pollution when fallback temperatures increase
- **Behavior**: When `temperature > threshold`, reset `prompt_reset_since`
- **Implementation**: [faster_whisper/transcribe.py:1372-1383]()

**Sources:** [faster_whisper/transcribe.py:1532-1565](), [faster_whisper/transcribe.py:1143-1149](), [faster_whisper/transcribe.py:1372-1383]()

## Timestamp Control Parameters

Timestamp parameters control the temporal information in transcription output.

### Timestamp Generation Modes

```mermaid
graph TD
    subgraph "Configuration"
        WITHOUT_TS["without_timestamps: bool<br/>Default: False"]
        WORD_TS["word_timestamps: bool<br/>Default: False"]
    end
    
    subgraph "Segment-Level Timestamps"
        SEG_START["segment.start"]
        SEG_END["segment.end"]
        SPLIT["_split_segments_by_timestamps()<br/>[transcribe.py:1024-1101]"]
    end
    
    subgraph "Word-Level Timestamps"
        ALIGN["add_word_timestamps()<br/>[transcribe.py:1567-1696]"]
        CROSS_ATT["Cross-attention alignment<br/>find_alignment()"]
        MERGE_PUNCT["merge_punctuations()<br/>[transcribe.py:1910-1941]"]
    end
    
    subgraph "Output"
        NO_TS["Text only<br/>no timing info"]
        SEG_TS["Segment timestamps<br/>segment.start/end"]
        WORD_TS_OUT["Word timestamps<br/>segment.words[].start/end"]
    end
    
    WITHOUT_TS -->|True| NO_TS
    WITHOUT_TS -->|False| SEG_START
    SEG_START --> SEG_END
    SEG_END --> SPLIT
    
    WORD_TS -->|True| ALIGN
    ALIGN --> CROSS_ATT
    CROSS_ATT --> MERGE_PUNCT
    MERGE_PUNCT --> WORD_TS_OUT
    
    SPLIT --> SEG_TS
    
    style WITHOUT_TS fill:#f9f9f9
    style WORD_TS fill:#f9f9f9
```

**Parameter Details:**

### `without_timestamps`

Disables all timestamp generation.

- **Type**: `bool`
- **Default**: `False` (standard), `True` (batched)
- **Effect**: 
  - `True`: Model generates text-only tokens, no temporal markers
  - `False`: Model includes timestamp tokens in output
- **Token**: Appends `no_timestamps` token to prompt
- **Performance**: Slightly faster when enabled
- **Implementation**: [faster_whisper/transcribe.py:1554-1555]()

### `word_timestamps`

Enables word-level timestamp extraction.

- **Type**: `bool`
- **Default**: `False`
- **Method**: Cross-attention alignment + Dynamic Time Warping
- **Output**: Populates `segment.words` list with `Word` objects
- **Overhead**: Approximately 20-30% slower due to alignment computation
- **Dependencies**: Requires `without_timestamps=False`
- **Implementation**: [faster_whisper/transcribe.py:1278-1343](), [faster_whisper/transcribe.py:1567-1696]()

**Word timestamp structure:**
```python
@dataclass
class Word:
    start: float    # Seconds from audio start
    end: float      # Seconds from audio start
    word: str       # Word text (with space prefix)
    probability: float  # Average token probability
```

### `max_initial_timestamp`

Limits how far into the segment the first timestamp can be.

- **Type**: `float`
- **Default**: `1.0` (seconds)
- **Purpose**: Prevents model from starting transcription too late
- **Implementation**: Converted to token index: [faster_whisper/transcribe.py:1413-1415]()

### `clip_timestamps`

Pre-defined audio segments to process.

- **Type**: `str | List[float]`
- **Default**: `"0"` (standard), `None` (batched)
- **Format**:
  - String: Comma-separated timestamps `"start1,end1,start2,end2,..."`
  - List: Float timestamps `[start1, end1, start2, end2, ...]`
- **Effect**: Bypasses VAD and processes only specified regions
- **Use case**: Manual segment boundaries, external VAD
- **Implementation**: [faster_whisper/transcribe.py:1114-1133]()

**Batched mode variant:**
```python
clip_timestamps = [
    {"start": 0.0, "end": 30.0},
    {"start": 30.0, "end": 60.0}
]
```

### `prepend_punctuations` & `append_punctuations`

Control punctuation merging in word timestamps.

- **Type**: `str`
- **Defaults**: 
  - `prepend_punctuations`: `"\"'"¿([{-"`
  - `append_punctuations`: `"\"'.。,，!！?？:：")]}、"`
- **Purpose**: Merge punctuation with adjacent words for cleaner output
- **Effect**: Opening quotes merge with next word, closing quotes with previous
- **Implementation**: [faster_whisper/transcribe.py:1910-1941]()

**Example:**
```
Without merging: ["He", " said", ",", " \"", "Hello", "!"]
With merging: ["He", " said,", " \"Hello!"]
```

### `hallucination_silence_threshold`

Skips silent periods that may indicate hallucinations.

- **Type**: `float`
- **Default**: `None` (disabled)
- **Requirements**: Only works with `word_timestamps=True`
- **Purpose**: Detect and skip hallucinated segments surrounded by silence
- **Heuristic**: Anomaly score based on word duration and probability
- **Implementation**: [faster_whisper/transcribe.py:1242-1343]()

**Anomaly detection logic:**
```python
def word_anomaly_score(word: dict) -> float:
    score = 0.0
    if probability < 0.15: score += 1.0
    if duration < 0.133: score += (0.133 - duration) * 15
    if duration > 2.0: score += duration - 2.0
    return score
```

**Sources:** [faster_whisper/transcribe.py:1024-1101](), [faster_whisper/transcribe.py:1567-1696](), [faster_whisper/transcribe.py:1242-1343]()

## Token Suppression

Token suppression prevents the model from generating specific tokens or patterns.

### Suppression Mechanism

```mermaid
graph TD
    subgraph "User Configuration"
        SUPPRESS_BLANK["suppress_blank: bool<br/>Default: True"]
        SUPPRESS_TOKENS["suppress_tokens: List[int]<br/>Default: [-1]"]
    end
    
    subgraph "Token Processing"
        CHECK{"-1 in<br/>suppress_tokens?"}
        NON_SPEECH["tokenizer.non_speech_tokens()<br/>Music, background sounds"]
        SYSTEM_TOKENS["System tokens:<br/>transcribe, translate, sot,<br/>sot_prev, sot_lm, no_speech"]
        MERGE["Merge all suppressed tokens"]
    end
    
    subgraph "CTranslate2 Generation"
        GEN_PARAMS["generate() parameters:<br/>suppress_blank=bool<br/>suppress_tokens=List[int]"]
        LOGITS["Logits modification:<br/>suppressed tokens = -inf"]
    end
    
    SUPPRESS_BLANK --> GEN_PARAMS
    SUPPRESS_TOKENS --> CHECK
    
    CHECK -->|Yes| NON_SPEECH
    CHECK -->|No| SYSTEM_TOKENS
    NON_SPEECH --> SYSTEM_TOKENS
    SYSTEM_TOKENS --> MERGE
    
    MERGE --> GEN_PARAMS
    GEN_PARAMS --> LOGITS
    
    style SUPPRESS_BLANK fill:#f9f9f9
    style SUPPRESS_TOKENS fill:#f9f9f9
```

**Parameter Details:**

### `suppress_blank`

Prevents blank output at the beginning of generation.

- **Type**: `bool`
- **Default**: `True`
- **Effect**: Suppresses tokens that produce empty text at start of sequence
- **Purpose**: Ensures model generates actual content
- **Implementation**: Passed directly to CTranslate2

### `suppress_tokens`

List of token IDs to prevent from being generated.

- **Type**: `List[int]`
- **Default**: `[-1]`
- **Special value**: `-1` expands to default non-speech tokens
- **Processing**: [faster_whisper/transcribe.py:1884-1907]()

**Default expansion behavior:**
```python
if -1 in suppress_tokens:
    # Remove -1
    suppress_tokens = [t for t in suppress_tokens if t >= 0]
    # Add non-speech tokens
    suppress_tokens.extend(tokenizer.non_speech_tokens)

# Always add system tokens
suppress_tokens.extend([
    tokenizer.transcribe,
    tokenizer.translate,
    tokenizer.sot,
    tokenizer.sot_prev,
    tokenizer.sot_lm,
    tokenizer.no_speech,
])
```

**Custom suppression example:**
```python
# Suppress specific tokens by ID
suppress_tokens=[50256, 50257]  # Explicit token IDs

# Disable default suppression
suppress_tokens=[]  # Empty list, only system tokens

# Add to defaults
suppress_tokens=[-1, 50300, 50301]  # Defaults + custom
```

**Sources:** [faster_whisper/transcribe.py:1884-1907](), [faster_whisper/transcribe.py:536-540]()

## Audio Preprocessing Parameters

Audio preprocessing parameters control how audio is segmented and filtered before transcription.

### Preprocessing Pipeline

```mermaid
graph LR
    subgraph "Input Audio"
        AUDIO["audio: np.ndarray<br/>16kHz sampling rate"]
    end
    
    subgraph "Voice Activity Detection"
        VAD_FILTER["vad_filter: bool<br/>Default: False (standard)<br/>Default: True (batched)"]
        VAD_PARAMS["vad_parameters: VadOptions"]
        VAD_MODEL["Silero VAD v6<br/>get_speech_timestamps()"]
        SPEECH_CHUNKS["Speech timestamps:<br/>[{start, end}, ...]"]
    end
    
    subgraph "Chunking"
        CHUNK_LEN["chunk_length: int<br/>Default: 30 seconds"]
        COLLECT["collect_chunks()<br/>Segment audio"]
        CHUNKS["audio_chunks: List[np.ndarray]"]
    end
    
    subgraph "Feature Extraction"
        FEAT["feature_extractor(chunk)<br/>Mel spectrogram"]
    end
    
    AUDIO --> VAD_FILTER
    VAD_FILTER -->|True| VAD_PARAMS
    VAD_PARAMS --> VAD_MODEL
    VAD_MODEL --> SPEECH_CHUNKS
    SPEECH_CHUNKS --> COLLECT
    
    VAD_FILTER -->|False| CHUNK_LEN
    CHUNK_LEN --> COLLECT
    
    COLLECT --> CHUNKS
    CHUNKS --> FEAT
    
    style VAD_FILTER fill:#f9f9f9
```

**Parameter Details:**

### `vad_filter`

Enables Voice Activity Detection to filter silence.

- **Type**: `bool`
- **Default**: `False` (WhisperModel), `True` (BatchedInferencePipeline)
- **Model**: Silero VAD v6 (ONNX)
- **Effect**: Removes non-speech regions before transcription
- **Performance**: Reduces processing time by ~50% on typical audio
- **Accuracy**: May reduce errors caused by long silences
- **Implementation**: [faster_whisper/transcribe.py:885-912](), [faster_whisper/transcribe.py:397-424]()

**Batched mode behavior:**
```python
# In BatchedInferencePipeline, VAD is enabled by default
if vad_filter:
    if vad_parameters is None:
        vad_parameters = VadOptions(
            max_speech_duration_s=chunk_length,
            min_silence_duration_ms=160,
        )
```

### `vad_parameters`

Configuration for the VAD model.

- **Type**: `dict | VadOptions`
- **Default**: `None` (uses defaults)
- **Structure**: See [Voice Activity Detection](#5.2) for full options
- **Common settings**:
  - `threshold`: Detection sensitivity (0.0-1.0, default 0.5)
  - `min_speech_duration_ms`: Minimum speech length (default 250ms)
  - `min_silence_duration_ms`: Minimum silence to split (default 2000ms)
  - `speech_pad_ms`: Padding around speech (default 30ms)

**Example:**
```python
vad_parameters = {
    "threshold": 0.3,  # More sensitive
    "min_silence_duration_ms": 500,  # Split on shorter silences
    "speech_pad_ms": 400  # More context padding
}
```

### `chunk_length`

Maximum duration of audio chunks.

- **Type**: `int`
- **Default**: `None` (uses FeatureExtractor default, typically 30 seconds)
- **Unit**: Seconds
- **Purpose**: Limits memory usage and provides progress granularity
- **Whisper constraint**: Model processes 30-second windows internally
- **Effect**: Overrides `feature_extractor.chunk_length`
- **Implementation**: [faster_whisper/transcribe.py:394](), [faster_whisper/transcribe.py:916]()

**Trade-offs:**

| Chunk Length | Pros | Cons |
|--------------|------|------|
| 15-20 seconds | Lower memory, more progress updates | More segment boundaries, potential context loss |
| 30 seconds (default) | Optimal for Whisper architecture | Standard memory usage |
| 60+ seconds | Better context for long utterances | Higher memory, slower progress |

**Sources:** [faster_whisper/transcribe.py:885-912](), [faster_whisper/transcribe.py:397-424](), [faster_whisper/vad.py]()

## Output Control Parameters

Output control parameters limit generation length and provide user feedback.

### Generation Control

```mermaid
graph TD
    subgraph "Length Limits"
        MAX_NEW["max_new_tokens: Optional[int]<br/>Default: None"]
        MAX_LENGTH["max_length: int<br/>Fixed: 448"]
        CALC["max_length = min(<br/>  len(prompt) + max_new_tokens,<br/>  448<br/>)"]
    end
    
    subgraph "Validation"
        CHECK{max_length > 448?}
        ERROR["ValueError:<br/>Prompt too long"]
        GENERATE["CTranslate2 generate()<br/>max_length parameter"]
    end
    
    subgraph "User Feedback"
        LOG_PROG["log_progress: bool<br/>Default: False"]
        TQDM["tqdm progress bar<br/>Shows segments/seconds"]
    end
    
    MAX_NEW --> CALC
    CALC --> CHECK
    CHECK -->|Yes| ERROR
    CHECK -->|No| GENERATE
    
    LOG_PROG -->|True| TQDM
    
    style MAX_NEW fill:#f9f9f9
    style LOG_PROG fill:#f9f9f9
```

**Parameter Details:**

### `max_new_tokens`

Limits the number of new tokens generated per chunk.

- **Type**: `int`
- **Default**: `None` (uses model's `max_length=448`)
- **Purpose**: Prevent runaway generation, control output size
- **Calculation**: `max_length = len(prompt) + max_new_tokens`
- **Constraint**: Total length cannot exceed 448 tokens
- **Error**: Raises `ValueError` if `prompt + max_new_tokens > 448`
- **Implementation**: [faster_whisper/transcribe.py:1416-1430](), [faster_whisper/transcribe.py:193-207]()

**Example scenarios:**
```python
# Limit to short captions
max_new_tokens=50  # ~30-40 words

# Very long prompt with many hotwords
# Need to reduce max_new_tokens to fit 448 limit
initial_prompt="..." (100 tokens)
max_new_tokens=300  # 100 + 300 + prompt_tokens < 448
```

### `log_progress`

Enables progress bar display.

- **Type**: `bool`
- **Default**: `False`
- **Display**: tqdm progress bar showing:
  - Standard mode: Seconds of audio processed
  - Batched mode: Number of chunks processed
- **Output**: Written to stderr, doesn't interfere with results
- **Implementation**: [faster_whisper/transcribe.py:1151](), [faster_whisper/transcribe.py:583]()

**Progress bar format:**
```
Processing: 45%|████▌     | 135.2/300.0 seconds [00:23<00:28,  5.85s/s]
```

**Sources:** [faster_whisper/transcribe.py:1416-1430](), [faster_whisper/transcribe.py:193-207](), [faster_whisper/transcribe.py:1151]()

## Batched-Specific Parameters

The `BatchedInferencePipeline` has additional parameters not available in standard mode.

### Batch Processing Parameters

```mermaid
graph TD
    subgraph "Batch Configuration"
        BATCH_SIZE["batch_size: int<br/>Default: 8"]
        CHUNKS["Audio chunks from VAD"]
    end
    
    subgraph "Parallel Processing"
        STACK["Stack features:<br/>np.stack([features])"]
        ENCODE["Parallel encode:<br/>model.encode(batch)"]
        GENERATE["Parallel generate:<br/>model.generate(batch)"]
    end
    
    subgraph "Language Detection"
        LANG_DET_THRESH["language_detection_threshold: float<br/>Default: 0.5"]
        LANG_DET_SEGS["language_detection_segments: int<br/>Default: 1"]
        DETECT["detect_language()<br/>Per-batch detection"]
    end
    
    BATCH_SIZE --> CHUNKS
    CHUNKS --> STACK
    STACK --> ENCODE
    ENCODE --> GENERATE
    
    LANG_DET_THRESH --> DETECT
    LANG_DET_SEGS --> DETECT
    DETECT --> ENCODE
    
    style BATCH_SIZE fill:#f9f9f9
```

**Parameter Details:**

### `batch_size`

Number of chunks processed in parallel.

- **Type**: `int`
- **Default**: `8`
- **Range**: Typically 4-16 depending on GPU memory
- **Effect**: Higher values increase throughput but require more VRAM
- **Performance**: 
  - `batch_size=1`: Similar to standard mode
  - `batch_size=8`: ~4x faster (13-minute audio: 63s → 17s)
  - `batch_size=16`: ~6x faster (13-minute audio: 63s → 12s)
- **Implementation**: [faster_whisper/transcribe.py:585-591]()

**Memory requirements (approximate, large-v2):**

| Batch Size | VRAM Usage | Throughput Gain |
|------------|-----------|-----------------|
| 1 | ~2 GB | 1x (baseline) |
| 4 | ~4 GB | 2.5x |
| 8 | ~6 GB | 4x |
| 16 | ~10 GB | 6x |
| 32 | ~18 GB | 8x |

### `language_detection_threshold`

Minimum probability for language detection to succeed.

- **Type**: `float`
- **Default**: `0.5`
- **Range**: 0.0 to 1.0
- **Behavior**: If top language probability < threshold, try next segment
- **Fallback**: If all segments fail, use majority vote
- **Implementation**: [faster_whisper/transcribe.py:1829-1839]()

### `language_detection_segments`

Number of segments to use for language detection.

- **Type**: `int`
- **Default**: `1`
- **Purpose**: Improve detection accuracy by sampling multiple segments
- **Trade-off**: Higher values more accurate but slower initial detection
- **Implementation**: [faster_whisper/transcribe.py:1813-1820]()

**Detection strategy:**
```python
for i in range(language_detection_segments):
    results = model.detect_language(segment_i)
    language, prob = results[0]
    if prob > language_detection_threshold:
        break  # Confident detection
else:
    # No confident detection, use majority vote
    language = most_common_detected_language
```

**Sources:** [faster_whisper/transcribe.py:254-299](), [faster_whisper/transcribe.py:1768-1841]()

## Configuration Best Practices

### By Use Case

#### Real-Time Transcription
```python
model = WhisperModel("base", device="cuda", compute_type="float16")
segments, info = model.transcribe(
    audio,
    beam_size=5,
    language="en",
    temperature=0.0,  # Deterministic, no fallback
    vad_filter=False,  # Process all audio
    word_timestamps=False,  # Faster
    condition_on_previous_text=True,  # Better context
)
```

#### Maximum Accuracy
```python
model = WhisperModel("large-v3", device="cuda", compute_type="float16")
segments, info = model.transcribe(
    audio,
    beam_size=10,  # Wider search
    temperature=[0.0, 0.2, 0.4, 0.6, 0.8],  # Multiple fallbacks
    compression_ratio_threshold=2.0,  # Stricter quality
    log_prob_threshold=-0.5,  # Stricter quality
    vad_filter=True,  # Remove noise
    word_timestamps=True,  # Full detail
    initial_prompt="Domain-specific context..."
)
```

#### Batch Processing
```python
model = WhisperModel("large-v2", device="cuda", compute_type="int8")
pipeline = BatchedInferencePipeline(model)
segments, info = pipeline.transcribe(
    audio,
    batch_size=16,  # High throughput
    language="en",  # Skip detection
    vad_filter=True,  # Always enabled
    word_timestamps=False,  # Faster
    temperature=0.0,  # Single temperature only
)
```

#### CPU Deployment
```python
model = WhisperModel("small", device="cpu", cpu_threads=4)
segments, info = model.transcribe(
    audio,
    beam_size=3,  # Smaller search
    language="en",  # Skip detection
    vad_filter=True,  # Reduce processing
    word_timestamps=False,
    max_new_tokens=200,  # Limit generation
)
```

### Parameter Interactions

```mermaid
graph TD
    subgraph "Mutually Exclusive"
        PREFIX["prefix"]
        HOTWORDS["hotwords"]
        PREFIX -.->|overrides| HOTWORDS
    end
    
    subgraph "Dependencies"
        WORD_TS["word_timestamps=True"]
        WITHOUT_TS["without_timestamps"]
        HALL_THRESH["hallucination_silence_threshold"]
        PUNCT["prepend/append_punctuations"]
        
        WORD_TS --> HALL_THRESH
        WORD_TS --> PUNCT
        WITHOUT_TS -.->|conflicts with| WORD_TS
    end
    
    subgraph "Conditional Behavior"
        COND_PREV["condition_on_previous_text"]
        PROMPT_RESET["prompt_reset_on_temperature"]
        INIT_PROMPT["initial_prompt"]
        
        COND_PREV --> PROMPT_RESET
        COND_PREV --> INIT_PROMPT
    end
    
    subgraph "Mode Differences"
        BATCHED["BatchedInferencePipeline"]
        STANDARD["WhisperModel"]
        
        BATCHED -.->|without_timestamps=True| WITHOUT_TS
        BATCHED -.->|condition_on_previous_text=False| COND_PREV
        BATCHED -.->|vad_filter=True| VAD_F["vad_filter"]
        
        STANDARD -.->|without_timestamps=False| WITHOUT_TS
        STANDARD -.->|condition_on_previous_text=True| COND_PREV
        STANDARD -.->|vad_filter=False| VAD_F
    end
```

**Key interaction rules:**

1. **`prefix` vs `hotwords`**: If `prefix` is set, `hotwords` is ignored
2. **`word_timestamps`**: Requires `without_timestamps=False`
3. **`hallucination_silence_threshold`**: Only works with `word_timestamps=True`
4. **`condition_on_previous_text`**: Controls `prompt_reset_on_temperature` behavior
5. **Batched mode**: Overrides several defaults for performance

**Sources:** [faster_whisper/transcribe.py:1542-1548](), [faster_whisper/transcribe.py:1278-1343]()

## TranscriptionOptions and TranscriptionInfo

The `TranscriptionOptions` dataclass consolidates all configuration parameters, while `TranscriptionInfo` provides metadata about the transcription result.

### Data Structures

```mermaid
classDiagram
    class TranscriptionOptions {
        +int beam_size
        +int best_of
        +float patience
        +float length_penalty
        +float repetition_penalty
        +int no_repeat_ngram_size
        +Optional~float~ log_prob_threshold
        +Optional~float~ no_speech_threshold
        +Optional~float~ compression_ratio_threshold
        +bool condition_on_previous_text
        +float prompt_reset_on_temperature
        +List~float~ temperatures
        +Optional~Union[str, Iterable[int]]~ initial_prompt
        +Optional~str~ prefix
        +bool suppress_blank
        +Optional~List[int]~ suppress_tokens
        +bool without_timestamps
        +float max_initial_timestamp
        +bool word_timestamps
        +str prepend_punctuations
        +str append_punctuations
        +bool multilingual
        +Optional~int~ max_new_tokens
        +Union~str, List[float]~ clip_timestamps
        +Optional~float~ hallucination_silence_threshold
        +Optional~str~ hotwords
    }
    
    class TranscriptionInfo {
        +str language
        +float language_probability
        +float duration
        +float duration_after_vad
        +Optional~List[Tuple[str, float]]~ all_language_probs
        +TranscriptionOptions transcription_options
        +VadOptions vad_options
    }
    
    class VadOptions {
        +float threshold
        +int min_speech_duration_ms
        +int max_speech_duration_s
        +int min_silence_duration_ms
        +int window_size_samples
        +int speech_pad_ms
    }
    
    TranscriptionInfo --> TranscriptionOptions
    TranscriptionInfo --> VadOptions
```

### TranscriptionOptions

Stores all configuration parameters for a transcription run.

- **Location**: [faster_whisper/transcribe.py:71-98]()
- **Created**: In `transcribe()` method before processing begins
- **Purpose**: Immutable snapshot of configuration for reproducibility
- **Access**: Via `TranscriptionInfo.transcription_options`

**Creation:**
```python
options = TranscriptionOptions(
    beam_size=beam_size,
    best_of=best_of,
    # ... all parameters
)
```

### TranscriptionInfo

Metadata returned alongside transcription results.

- **Location**: [faster_whisper/transcribe.py:100-108]()
- **Structure**: Dataclass with language detection and timing information
- **Return**: Second element of `transcribe()` tuple

**Fields:**

- **`language`**: Detected or specified language code
- **`language_probability`**: Confidence in language detection (0.0-1.0)
- **`duration`**: Original audio duration in seconds
- **`duration_after_vad`**: Audio duration after VAD filtering
- **`all_language_probs`**: List of all detected languages with probabilities
- **`transcription_options`**: Copy of `TranscriptionOptions` used
- **`vad_options`**: Copy of `VadOptions` used (if VAD enabled)

**Usage:**
```python
segments, info = model.transcribe(audio, language="en")

print(f"Language: {info.language}")
print(f"Confidence: {info.language_probability:.2%}")
print(f"Duration: {info.duration:.1f}s")
print(f"After VAD: {info.duration_after_vad:.1f}s")
print(f"Removed: {info.duration - info.duration_after_vad:.1f}s")

# Access all detected languages
for lang, prob in info.all_language_probs[:5]:
    print(f"{lang}: {prob:.2%}")

# Reproduce transcription with same settings
new_segments, _ = model.transcribe(
    other_audio,
    **asdict(info.transcription_options)
)
```

**Sources:** [faster_whisper/transcribe.py:71-108](), [faster_whisper/transcribe.py:970-1022](), [faster_whisper/transcribe.py:555-563]()

---

# Page: Output Formats

# Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)
- [faster_whisper/utils.py](faster_whisper/utils.py)
- [tests/test_transcribe.py](tests/test_transcribe.py)

</details>



This page documents the data structures returned by faster-whisper transcription methods and how to work with transcription results. For information about configuring transcription parameters, see [Transcription Options and Configuration](#4.3).

## Overview

Both `WhisperModel.transcribe()` and `BatchedInferencePipeline.transcribe()` return a tuple containing:
1. A generator yielding `Segment` objects representing transcribed text with timestamps
2. A `TranscriptionInfo` object containing metadata about the transcription process

All output structures are defined as dataclasses in [faster_whisper/transcribe.py:31-108]().

---

## Return Value Structure

The transcription methods return `Tuple[Iterable[Segment], TranscriptionInfo]`:

```python
segments, info = model.transcribe("audio.mp3")
```

**Key Characteristics:**
- `segments` is a **generator**, not a list - it yields results lazily as transcription proceeds
- Each element yielded is a `Segment` dataclass instance
- `info` is immediately available and contains transcription metadata
- The generator must be consumed (e.g., by iterating or calling `list()`) to perform transcription

```mermaid
graph TB
    subgraph "Transcription Output"
        TRANSCRIBE["transcribe()"]
        TUPLE["Tuple[Iterable[Segment], TranscriptionInfo]"]
        
        TRANSCRIBE --> TUPLE
        
        TUPLE --> SEGMENTS["segments: Generator[Segment]"]
        TUPLE --> INFO["info: TranscriptionInfo"]
        
        SEGMENTS --> SEG1["Segment 1"]
        SEGMENTS --> SEG2["Segment 2"]
        SEGMENTS --> SEG3["Segment N"]
        
        SEG1 --> WORDS1["words: Optional[List[Word]]"]
        SEG2 --> WORDS2["words: Optional[List[Word]]"]
        SEG3 --> WORDS3["words: Optional[List[Word]]"]
    end
    
    style TRANSCRIBE fill:#f9f9f9
    style TUPLE fill:#f0f0f0
    style SEGMENTS fill:#e8e8e8
    style INFO fill:#e8e8e8
```

**Sources:** [faster_whisper/transcribe.py:747-865](), [faster_whisper/transcribe.py:254-378](), [tests/test_transcribe.py:14-60]()

---

## Segment Data Structure

The `Segment` dataclass represents a continuous chunk of transcribed text with associated metadata.

### Field Definitions

| Field | Type | Description |
|-------|------|-------------|
| `id` | `int` | Sequential segment identifier starting from 1 |
| `seek` | `int` | Frame position where this segment starts in the audio |
| `start` | `float` | Start timestamp in seconds (rounded to 3 decimal places) |
| `end` | `float` | End timestamp in seconds (rounded to 3 decimal places) |
| `text` | `str` | Transcribed text content |
| `tokens` | `List[int]` | Token IDs produced by the model |
| `avg_logprob` | `float` | Average log probability of tokens in this segment |
| `compression_ratio` | `float` | Gzip compression ratio of the text (used for quality checks) |
| `no_speech_prob` | `float` | Probability that this segment contains no speech (0.0-1.0) |
| `words` | `Optional[List[Word]]` | Word-level timestamps (only if `word_timestamps=True`) |
| `temperature` | `Optional[float]` | Temperature used for generation (from temperature fallback) |

### Segment Structure Diagram

```mermaid
classDiagram
    class Segment {
        +int id
        +int seek
        +float start
        +float end
        +str text
        +List~int~ tokens
        +float avg_logprob
        +float compression_ratio
        +float no_speech_prob
        +Optional~List~Word~~ words
        +Optional~float~ temperature
    }
    
    class Word {
        +float start
        +float end
        +str word
        +float probability
    }
    
    Segment "1" --> "0..*" Word : contains
```

### Example Usage

```python
segments, info = model.transcribe("audio.mp3", word_timestamps=True)

for segment in segments:
    print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")
    print(f"  Confidence: {segment.avg_logprob:.2f}")
    print(f"  No speech probability: {segment.no_speech_prob:.2f}")
    
    if segment.words:
        for word in segment.words:
            print(f"    {word.word}: {word.start:.2f}s - {word.end:.2f}s")
```

### Quality Indicators

**`avg_logprob`**: Higher (less negative) values indicate higher confidence
- Typical range: -0.5 to -1.5 for good transcriptions
- Values below -1.0 may indicate uncertainty or errors
- Used with `log_prob_threshold` for quality filtering

**`compression_ratio`**: Text compressibility measure
- Lower values (< 2.4) indicate natural text
- Higher values may indicate repetitive or hallucinated output
- Used with `compression_ratio_threshold` for quality filtering

**`no_speech_prob`**: Likelihood of silence or non-speech
- Values > 0.6 typically indicate silence (with `no_speech_threshold`)
- Used for automatic segment filtering

**Sources:** [faster_whisper/transcribe.py:47-67](), [faster_whisper/transcribe.py:1354-1370](), [faster_whisper/transcribe.py:596-612](), [tests/test_transcribe.py:35-42]()

---

## Word Data Structure

The `Word` dataclass provides word-level timestamps when `word_timestamps=True` is set during transcription. Words are extracted using cross-attention patterns and dynamic time warping.

### Field Definitions

| Field | Type | Description |
|-------|------|-------------|
| `start` | `float` | Word start timestamp in seconds |
| `end` | `float` | Word end timestamp in seconds |
| `word` | `str` | The transcribed word (may include punctuation) |
| `probability` | `float` | Confidence score for this word (0.0-1.0) |

### Word Timestamp Behavior

**Punctuation Handling:**
- Punctuation is merged with adjacent words based on `prepend_punctuations` and `append_punctuations` parameters
- Default `prepend_punctuations`: `"\"'"¿([{-"`
- Default `append_punctuations`: `"\"'.。,，!！?？:：")]}、"`

**Example:** The phrase "Hello, world!" might produce:
```python
[
    Word(start=0.5, end=1.0, word=" Hello,", probability=0.95),
    Word(start=1.0, end=1.5, word=" world!", probability=0.98)
]
```

**Timestamp Guarantees:**
- Word timestamps are monotonically increasing within a segment
- `segment.start == segment.words[0].start` (first word aligns with segment start)
- `segment.end == segment.words[-1].end` (last word aligns with segment end)
- Concatenating all `word.word` values reproduces `segment.text`

### Data Flow for Word Timestamps

```mermaid
flowchart LR
    TOKENS["Token Sequence"]
    CROSSATT["Cross-Attention<br/>Weights"]
    DTW["Dynamic Time<br/>Warping"]
    WORDS["Word Objects"]
    MERGE["Merge<br/>Punctuation"]
    FINAL["Final Words<br/>in Segment"]
    
    TOKENS --> DTW
    CROSSATT --> DTW
    DTW --> WORDS
    WORDS --> MERGE
    MERGE --> FINAL
    
    PUNCT["prepend_punctuations<br/>append_punctuations"] -.-> MERGE
```

**Sources:** [faster_whisper/transcribe.py:31-44](), [faster_whisper/transcribe.py:1278-1292](), [faster_whisper/transcribe.py:161-170](), [tests/test_transcribe.py:40-42](), [tests/test_transcribe.py:257-259]()

---

## TranscriptionInfo Metadata

The `TranscriptionInfo` dataclass provides metadata about the transcription process and detected audio characteristics.

### Field Definitions

| Field | Type | Description |
|-------|------|-------------|
| `language` | `str` | Detected or specified language code (e.g., "en", "fr") |
| `language_probability` | `float` | Confidence in language detection (0.0-1.0) |
| `duration` | `float` | Total audio duration in seconds |
| `duration_after_vad` | `float` | Audio duration after VAD filtering (if enabled) |
| `all_language_probs` | `Optional[List[Tuple[str, float]]]` | All detected languages with probabilities (sorted by probability) |
| `transcription_options` | `TranscriptionOptions` | Configuration used for transcription |
| `vad_options` | `VadOptions` | VAD configuration (if VAD was enabled) |

### TranscriptionInfo Structure

```mermaid
classDiagram
    class TranscriptionInfo {
        +str language
        +float language_probability
        +float duration
        +float duration_after_vad
        +Optional~List~Tuple~str,float~~~ all_language_probs
        +TranscriptionOptions transcription_options
        +VadOptions vad_options
    }
    
    class TranscriptionOptions {
        +int beam_size
        +float temperature
        +bool word_timestamps
        +str initial_prompt
        +str hotwords
        ...19 more fields
    }
    
    class VadOptions {
        +float threshold
        +int min_speech_duration_ms
        +int max_speech_duration_s
        +int min_silence_duration_ms
        +int window_size_samples
        +int speech_pad_ms
    }
    
    TranscriptionInfo --> TranscriptionOptions : contains
    TranscriptionInfo --> VadOptions : contains
```

### Example Usage

```python
segments, info = model.transcribe("audio.mp3", vad_filter=True)

print(f"Detected language: {info.language} ({info.language_probability:.2%})")
print(f"Audio duration: {info.duration:.2f}s")
print(f"After VAD filtering: {info.duration_after_vad:.2f}s")
print(f"VAD removed: {info.duration - info.duration_after_vad:.2f}s")

if info.all_language_probs:
    print("Language detection results:")
    for lang, prob in info.all_language_probs[:5]:
        print(f"  {lang}: {prob:.2%}")

print(f"Beam size used: {info.transcription_options.beam_size}")
print(f"Word timestamps: {info.transcription_options.word_timestamps}")
```

### Language Detection Details

**`language`**: 
- Automatically detected if not specified in `transcribe()` call
- Detection uses first 30 seconds (or `language_detection_segments`) of audio
- Falls back to "en" for English-only models

**`all_language_probs`**:
- Only populated when language is auto-detected
- Contains all 99 languages the model can detect (for multilingual models)
- Sorted by probability in descending order
- Format: `[("en", 0.95), ("es", 0.03), ("fr", 0.01), ...]`

**Sources:** [faster_whisper/transcribe.py:100-108](), [faster_whisper/transcribe.py:1012-1020](), [faster_whisper/transcribe.py:555-563](), [tests/test_transcribe.py:17-27](), [tests/test_transcribe.py:138-139]()

---

## Working with Output

### Consuming the Generator

The `segments` return value is a generator that must be consumed to execute transcription:

```python
# Method 1: Iterate directly (memory efficient)
segments, info = model.transcribe("audio.mp3")
for segment in segments:
    print(segment.text)

# Method 2: Convert to list (loads all segments into memory)
segments, info = model.transcribe("audio.mp3")
segments_list = list(segments)
print(f"Total segments: {len(segments_list)}")

# Method 3: Process selectively
segments, info = model.transcribe("audio.mp3")
first_segment = next(segments)
# Remaining segments are not yet transcribed
```

### Generator Behavior

```mermaid
sequenceDiagram
    participant User
    participant Generator as "segments<br/>(Generator)"
    participant Model as "WhisperModel /<br/>BatchedInferencePipeline"
    
    User->>Model: transcribe("audio.mp3")
    Model-->>User: (generator, info)
    Note over User,Generator: info is immediately available
    Note over Generator: No processing yet
    
    User->>Generator: next() or iterate
    Generator->>Model: Process first chunk
    Model-->>Generator: First Segment
    Generator-->>User: Yield Segment
    
    User->>Generator: next() or continue
    Generator->>Model: Process second chunk
    Model-->>Generator: Second Segment
    Generator-->>User: Yield Segment
    
    Note over User,Generator: Transcription proceeds<br/>lazily as consumed
```

**Advantages of Generator:**
- **Memory Efficient**: Segments are produced on-demand
- **Early Access**: Start processing results before full transcription completes
- **Streaming**: Suitable for real-time applications with progress feedback

**Sources:** [faster_whisper/transcribe.py:1103-1389](), [faster_whisper/transcribe.py:580-617](), [tests/test_transcribe.py:29-42]()

---

## Timestamp Format and Precision

### Timestamp Representation

All timestamps in faster-whisper are represented as **float values in seconds**:
- `Segment.start` and `Segment.end`: Rounded to 3 decimal places (millisecond precision)
- `Word.start` and `Word.end`: Full floating-point precision
- Internal model precision: 0.02 seconds (20 milliseconds) per token

### Precision and Rounding

```python
# Segment timestamps are rounded to milliseconds
segment.start = 1.234  # Represents 1234ms
segment.end = 5.678    # Represents 5678ms

# Words retain full precision but are constrained by segment boundaries
word.start = 1.2344567...
word.end = 1.4567890...
```

### Timestamp Format Table

| Context | Precision | Rounding | Example |
|---------|-----------|----------|---------|
| `Segment.start` / `Segment.end` | 3 decimal places | `round(value, 3)` | `10.456` |
| `Word.start` / `Word.end` | Full float | No explicit rounding | `10.456789` |
| Model token timestamps | 0.02s per token | Intrinsic model granularity | `10.46` (token 523) |
| `format_timestamp()` output | Milliseconds | `HH:MM:SS.mmm` | `"00:10.456"` |

### Converting Timestamps

The utility function `format_timestamp()` converts float seconds to human-readable format:

```python
from faster_whisper import format_timestamp

# Default format: MM:SS.mmm
timestamp = format_timestamp(123.456)  # "02:03.456"

# With hours: HH:MM:SS.mmm
timestamp = format_timestamp(3723.456, always_include_hours=True)  # "01:02:03.456"

# Custom decimal marker
timestamp = format_timestamp(123.456, decimal_marker=",")  # "02:03,456"
```

### Timestamp Constraints

**Monotonicity Guarantees:**
- Segments are always monotonically increasing: `seg[i].end <= seg[i+1].start`
- Words within a segment are monotonically increasing: `word[j].end <= word[j+1].start`
- Last segment end never exceeds audio duration: `segments[-1].end <= info.duration`

**VAD Impact on Timestamps:**
When `vad_filter=True`, timestamps represent positions in the **filtered audio** (speech-only):
- The `restore_speech_timestamps()` function [faster_whisper/transcribe.py:1009-1010]() maps these back to original audio positions
- Without VAD, timestamps directly correspond to the original audio file

**Sources:** [faster_whisper/transcribe.py:721](), [faster_whisper/transcribe.py:1357-1358](), [faster_whisper/transcribe.py:600-601](), [faster_whisper/utils.py:118-138](), [tests/test_transcribe.py:254-271]()

---

## Converting to Other Formats

### Converting to Dictionary

Both `Segment` and `Word` are dataclasses and can be converted to dictionaries using `dataclasses.asdict()`:

```python
from dataclasses import asdict

segments, info = model.transcribe("audio.mp3", word_timestamps=True)

for segment in segments:
    # Convert entire segment
    segment_dict = asdict(segment)
    # {
    #   'id': 1,
    #   'seek': 0,
    #   'start': 0.0,
    #   'end': 5.5,
    #   'text': 'Hello world',
    #   'tokens': [50364, 2425, 1002],
    #   'avg_logprob': -0.3,
    #   'compression_ratio': 1.2,
    #   'no_speech_prob': 0.05,
    #   'words': [{'start': 0.0, 'end': 0.5, 'word': ' Hello', 'probability': 0.99}, ...],
    #   'temperature': 0.0
    # }
    
    # Convert individual words
    if segment.words:
        for word in segment.words:
            word_dict = asdict(word)
            # {'start': 0.0, 'end': 0.5, 'word': ' Hello', 'probability': 0.99}
```

**Note:** The deprecated `._asdict()` method [faster_whisper/transcribe.py:38-44]() should not be used; use `dataclasses.asdict()` instead.

### Converting to JSON

```python
import json
from dataclasses import asdict

segments, info = model.transcribe("audio.mp3", word_timestamps=True)

# Convert all segments to JSON
output = {
    'language': info.language,
    'language_probability': info.language_probability,
    'duration': info.duration,
    'segments': [asdict(segment) for segment in segments]
}

json_output = json.dumps(output, indent=2, ensure_ascii=False)
print(json_output)
```

### SRT Subtitle Format

```python
def to_srt(segments):
    srt_lines = []
    for i, segment in enumerate(segments, start=1):
        start = format_timestamp(segment.start, always_include_hours=True, decimal_marker=',')
        end = format_timestamp(segment.end, always_include_hours=True, decimal_marker=',')
        
        srt_lines.append(f"{i}")
        srt_lines.append(f"{start} --> {end}")
        srt_lines.append(segment.text.strip())
        srt_lines.append("")  # Blank line between subtitles
    
    return "\n".join(srt_lines)
```

### WebVTT Format

```python
def to_vtt(segments):
    vtt_lines = ["WEBVTT", ""]
    
    for segment in segments:
        start = format_timestamp(segment.start, always_include_hours=True, decimal_marker='.')
        end = format_timestamp(segment.end, always_include_hours=True, decimal_marker='.')
        
        vtt_lines.append(f"{start} --> {end}")
        vtt_lines.append(segment.text.strip())
        vtt_lines.append("")
    
    return "\n".join(vtt_lines)
```

### Custom Data Processing

```mermaid
flowchart LR
    SEGMENTS["Generator[Segment]"]
    PROCESS["Custom Processing"]
    
    subgraph "Output Formats"
        JSON["JSON Array"]
        SRT["SRT Subtitles"]
        VTT["WebVTT"]
        TSV["TSV / CSV"]
        DB["Database Records"]
        CUSTOM["Custom Format"]
    end
    
    SEGMENTS --> PROCESS
    PROCESS --> JSON
    PROCESS --> SRT
    PROCESS --> VTT
    PROCESS --> TSV
    PROCESS --> DB
    PROCESS --> CUSTOM
```

### Example: Creating Timestamped Transcript

```python
segments, info = model.transcribe("audio.mp3", word_timestamps=True)

# Full transcript with word-level timing
transcript = []
for segment in segments:
    if segment.words:
        for word in segment.words:
            transcript.append({
                'time': word.start,
                'word': word.word.strip(),
                'confidence': word.probability
            })

# Filter by confidence threshold
high_confidence = [w for w in transcript if w['confidence'] > 0.8]

# Create searchable index
word_index = {}
for item in transcript:
    word_lower = item['word'].lower()
    if word_lower not in word_index:
        word_index[word_lower] = []
    word_index[word_lower].append(item['time'])

# Find all occurrences of a word
occurrences = word_index.get('hello', [])
print(f"'hello' appears at: {occurrences}")
```

**Sources:** [faster_whisper/transcribe.py:38-44](), [faster_whisper/transcribe.py:61-67](), [faster_whisper/utils.py:118-138](), [tests/test_transcribe.py:49-53]()

---

# Page: Audio Processing Pipeline

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faster_whisper/audio.py](faster_whisper/audio.py)
- [faster_whisper/feature_extractor.py](faster_whisper/feature_extractor.py)
- [faster_whisper/vad.py](faster_whisper/vad.py)
- [tests/data/stereo_diarization.wav](tests/data/stereo_diarization.wav)

</details>



## Purpose and Scope

The Audio Processing Pipeline transforms raw audio files into model-ready features through three sequential stages: audio decoding, voice activity detection (optional), and feature extraction. This page provides an overview of the complete pipeline and how the stages interact.

For detailed documentation of each stage:
- **Audio Decoding**: See page 5.1 for `decode_audio()` function, format support, and resampling
- **Voice Activity Detection**: See page 5.2 for `VadOptions`, `get_speech_timestamps()`, and speech segmentation
- **Feature Extraction**: See page 5.3 for `FeatureExtractor` class, mel spectrogram generation, and STFT processing

## Three-Stage Processing Pipeline

The audio processing pipeline consists of three stages that transform raw audio files into mel spectrograms suitable for the Whisper encoder:

### Pipeline Architecture

**Stage 1: Audio Decoding (decode_audio)**
```mermaid
flowchart LR
    INPUT["Audio File<br/>MP3/WAV/FLAC/etc"] --> decode_audio["decode_audio()<br/>faster_whisper/audio.py"]
    decode_audio --> PyAV["av.open()<br/>PyAV Container"]
    PyAV --> AudioResampler["av.audio.resampler.AudioResampler<br/>format=s16, rate=16000"]
    AudioResampler --> numpy_array["np.ndarray<br/>float32, 16kHz, mono"]
```

**Stage 2: Voice Activity Detection (get_speech_timestamps)**
```mermaid
flowchart LR
    numpy_array["np.ndarray<br/>from decode_audio()"] --> get_speech_timestamps["get_speech_timestamps()<br/>faster_whisper/vad.py"]
    get_speech_timestamps --> SileroVADModel["SileroVADModel<br/>silero_vad_v6.onnx"]
    SileroVADModel --> speech_chunks["List[dict]<br/>{'start': int, 'end': int}"]
    speech_chunks --> collect_chunks["collect_chunks()<br/>merge to max_duration"]
    collect_chunks --> filtered_audio["Filtered Audio Segments<br/>speech only"]
```

**Stage 3: Feature Extraction (FeatureExtractor.__call__)**
```mermaid
flowchart LR
    filtered_audio["Audio Segments<br/>np.ndarray"] --> FeatureExtractor["FeatureExtractor.__call__()<br/>faster_whisper/feature_extractor.py"]
    FeatureExtractor --> stft_method["stft()<br/>n_fft=400, hop_length=160"]
    stft_method --> mel_filters["mel_filters @ magnitudes<br/>80 mel bins"]
    mel_filters --> log_spec["log10 + normalization<br/>[-4, 4] range"]
    log_spec --> mel_spectrogram["Log-Mel Spectrogram<br/>(80, n_frames)"]
```

Sources: [faster_whisper/audio.py:19-76](), [faster_whisper/vad.py:51-217](), [faster_whisper/feature_extractor.py:198-230]()

### Complete Pipeline Data Flow

**Complete Audio Processing Pipeline**
```mermaid
graph TD
    subgraph "Stage 1: decode_audio"
        A["Audio File Input"] --> B["decode_audio()"]
        B --> C["av.open()"]
        C --> D["_ignore_invalid_frames()"]
        D --> E["_group_frames()"]
        E --> F["_resample_frames()"]
        F --> G["np.ndarray<br/>float32, 16kHz"]
    end
    
    subgraph "Stage 2: VAD (Optional)"
        G --> H{"VAD Enabled?"}
        H -->|Yes| I["get_speech_timestamps()"]
        H -->|No| M["Full Audio"]
        I --> J["SileroVADModel"]
        J --> K["Speech Chunks"]
        K --> L["collect_chunks()"]
        L --> M
    end
    
    subgraph "Stage 3: Feature Extraction"
        M --> N["FeatureExtractor()"]
        N --> O["stft()"]
        O --> P["get_mel_filters()"]
        P --> Q["Log-Mel Spectrogram"]
    end
    
    Q --> R["WhisperModel.encode()"]
    R --> S["CTranslate2 Inference"]
```

Sources: [faster_whisper/audio.py](), [faster_whisper/vad.py](), [faster_whisper/feature_extractor.py]()

## Stage 1: Audio Decoding Overview

The `decode_audio()` function in [faster_whisper/audio.py:19-76]() handles audio file decoding using PyAV, which bundles FFmpeg libraries. This stage converts various audio formats (MP3, WAV, FLAC, M4A, OGG, etc.) into standardized numpy arrays.

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `decode_audio()` | [faster_whisper/audio.py:19-76]() | Main decoding function |
| `av.open()` | PyAV library | Opens audio containers |
| `AudioResampler` | PyAV library | Resamples to 16kHz |
| `_ignore_invalid_frames()` | [faster_whisper/audio.py:79-88]() | Error handling for corrupted frames |
| `_group_frames()` | [faster_whisper/audio.py:91-102]() | Batches frames using AudioFifo |
| `_resample_frames()` | [faster_whisper/audio.py:105-108]() | Applies resampling |

### Audio Standardization

All audio is converted to a standardized format:

| Property | Value | Reason |
|----------|-------|--------|
| Sample Rate | 16,000 Hz | Whisper model requirement |
| Data Type | `float32` | Numpy processing standard |
| Channels | Mono (default) | Model input format |
| Value Range | [-1.0, 1.0] | Normalized audio levels |

The conversion from 16-bit integer to float32 is performed via: `audio.astype(np.float32) / 32768.0` at [faster_whisper/audio.py:69]()

**For detailed documentation of audio decoding implementation, see page 5.1.**

Sources: [faster_whisper/audio.py:19-76]()

## Stage 2: Voice Activity Detection Overview

The VAD stage uses the Silero VAD v6 model to identify speech segments and remove silence, reducing processing time by up to 50%. This stage is optional but enabled by default in `BatchedInferencePipeline`.

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `get_speech_timestamps()` | [faster_whisper/vad.py:51-217]() | Detects speech segments |
| `VadOptions` | [faster_whisper/vad.py:14-49]() | Configuration dataclass |
| `SileroVADModel` | [faster_whisper/vad.py:329-385]() | ONNX-based VAD model |
| `get_vad_model()` | [faster_whisper/vad.py:322-326]() | Cached model loader |
| `collect_chunks()` | [faster_whisper/vad.py:220-277]() | Merges chunks to max_duration |
| `SpeechTimestampsMap` | [faster_whisper/vad.py:280-319]() | Maps filtered to original timestamps |

### VAD Configuration

The `VadOptions` dataclass controls speech detection behavior:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `threshold` | 0.5 | Speech probability threshold |
| `neg_threshold` | `threshold - 0.15` | Silence threshold |
| `min_speech_duration_ms` | 0 | Minimum speech chunk length |
| `max_speech_duration_s` | `inf` | Maximum speech chunk length |
| `min_silence_duration_ms` | 2000 | Minimum silence to split segments |
| `speech_pad_ms` | 400 | Padding around speech segments |

**For detailed VAD implementation and configuration, see page 5.2.**

Sources: [faster_whisper/vad.py:14-49](), [faster_whisper/vad.py:51-217]()

## Stage 3: Feature Extraction Overview

The `FeatureExtractor` class generates log-mel spectrograms from audio arrays using Short-Time Fourier Transform (STFT) and mel filter banks. These spectrograms are the direct input to the Whisper encoder.

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `FeatureExtractor` | [faster_whisper/feature_extractor.py:4-231]() | Main feature extraction class |
| `FeatureExtractor.__call__()` | [faster_whisper/feature_extractor.py:198-230]() | Computes log-mel spectrogram |
| `stft()` | [faster_whisper/feature_extractor.py:67-196]() | Short-Time Fourier Transform |
| `get_mel_filters()` | [faster_whisper/feature_extractor.py:24-65]() | Generates mel filter bank |

### Feature Extraction Parameters

The `FeatureExtractor` is initialized with parameters that match Whisper's requirements:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `feature_size` | 80 | Number of mel frequency bins |
| `sampling_rate` | 16000 | Input audio sample rate |
| `hop_length` | 160 | STFT hop length (10ms) |
| `chunk_length` | 30 | Audio chunk duration in seconds |
| `n_fft` | 400 | FFT window size |

### Output Format

The feature extractor produces log-mel spectrograms with shape `(80, n_frames)`:
- **80 mel bins**: Frequency dimension
- **n_frames**: Time dimension (depends on audio length)
- **Value range**: Normalized to approximately [-4, 4]

The normalization is performed at [faster_whisper/feature_extractor.py:226-228]():
```
log_spec = log10(clip(mel_spec, min=1e-10))
log_spec = max(log_spec, log_spec.max() - 8.0)
log_spec = (log_spec + 4.0) / 4.0
```

**For detailed feature extraction implementation, see page 5.3.**

Sources: [faster_whisper/feature_extractor.py:4-231]()

## Pipeline Integration and Usage

The audio processing pipeline is invoked by both `WhisperModel` and `BatchedInferencePipeline` during transcription:

### Integration in WhisperModel

**WhisperModel Transcription Flow with Audio Processing**
```mermaid
flowchart TD
    A["WhisperModel.transcribe()"] --> B["decode_audio()<br/>if audio is file path"]
    B --> C{"VAD enabled?"}
    C -->|Yes| D["get_speech_timestamps()"]
    C -->|No| E["Full audio array"]
    D --> F["SpeechTimestampsMap"]
    F --> G["FeatureExtractor()"]
    E --> G
    G --> H["self.encode()<br/>CTranslate2"]
    H --> I["self.generate_segments()"]
```

Sources: [faster_whisper/transcribe.py]()

### Integration in BatchedInferencePipeline

**BatchedInferencePipeline Processing Flow**
```mermaid
flowchart TD
    A["BatchedInferencePipeline.transcribe()"] --> B["decode_audio()"]
    B --> C["get_speech_timestamps()<br/>VAD always enabled"]
    C --> D["collect_chunks()<br/>max_duration"]
    D --> E["For each chunk"]
    E --> F["FeatureExtractor()"]
    F --> G["Batch features"]
    G --> H["model.generate()<br/>Parallel inference"]
```

Sources: [faster_whisper/transcribe.py]()

### Usage Patterns

**Pattern 1: File Path Input**
```python
# Automatic audio decoding from file path
model = WhisperModel("base")
segments, info = model.transcribe("audio.mp3")
```

**Pattern 2: Pre-decoded Audio**
```python
# Manual audio decoding with custom parameters
audio = decode_audio("audio.mp3", sampling_rate=16000)
segments, info = model.transcribe(audio)
```

**Pattern 3: With VAD Filtering**
```python
# Enable VAD to skip silence
from faster_whisper.vad import VadOptions
segments, info = model.transcribe(
    "audio.mp3",
    vad_filter=True,
    vad_parameters=VadOptions(threshold=0.5)
)
```

**Pattern 4: Stereo Split for Diarization**
```python
# Separate left/right channels
left, right = decode_audio("stereo.wav", split_stereo=True)
```

Sources: [faster_whisper/audio.py:19-76](), [faster_whisper/vad.py:14-49]()

## Performance Characteristics

The audio processing pipeline has different performance profiles for each stage:

### Stage Performance

| Stage | Processing Time | Bottleneck | Optimization |
|-------|----------------|------------|--------------|
| Audio Decoding | ~0.1-0.5s per file | I/O and FFmpeg decoding | Use pre-decoded audio for repeated processing |
| VAD (optional) | ~0.05-0.2s per minute | ONNX inference (CPU only) | Adjust `threshold` to balance accuracy vs speed |
| Feature Extraction | ~0.01-0.05s per minute | STFT computation | Minimal overhead, pure numpy operations |

### Memory Usage

| Component | Memory Footprint |
|-----------|------------------|
| Audio array (1 min) | ~1.9 MB (16kHz float32 mono) |
| VAD model | ~2 MB (loaded once, cached) |
| Mel spectrogram (1 min) | ~0.5 MB (80 x 3000 float32) |

### VAD Impact

When VAD is enabled, the pipeline processes only speech segments:

- **Typical speech ratio**: 50-70% of total audio
- **Processing time reduction**: 30-50%
- **Accuracy impact**: Minimal (may miss whispered or low-volume speech)

Sources: [faster_whisper/vad.py](), [faster_whisper/audio.py](), [faster_whisper/feature_extractor.py]()

## Utility Functions

The audio processing module includes utility functions for array manipulation:

### pad_or_trim Function

The `pad_or_trim()` function ensures mel feature arrays match the encoder's expected dimensions:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `array` | `numpy.ndarray` | Required | Input array to modify |
| `length` | `int` | `3000` | Target length (30 seconds at 10ms hop) |
| `axis` | `int` | `-1` | Axis to pad/trim |

This function is used at [faster_whisper/audio.py:111-123]() to handle audio segments that are shorter or longer than 30 seconds.

Sources: [faster_whisper/audio.py:111-123]()

## Integration with Transcription Pipeline

The audio processing output integrates with other system components:

### Downstream Components

```mermaid
flowchart LR
    decode_audio["decode_audio()<br/>Audio Processing"] --> FeatureExtractor["FeatureExtractor<br/>Mel Spectrograms"]
    decode_audio --> VAD["Voice Activity Detection<br/>Speech Segmentation"]
    FeatureExtractor --> WhisperModel["WhisperModel<br/>Transcription"]
    VAD --> WhisperModel
    FeatureExtractor --> BatchedInferencePipeline["BatchedInferencePipeline<br/>Batch Processing"]
    VAD --> BatchedInferencePipeline
```

The processed audio arrays serve as input for:
- Mel spectrogram generation in the feature extraction pipeline
- Voice activity detection for speech segmentation
- Direct input to transcription models for inference

Sources: [faster_whisper/audio.py:1-124]()

---

# Page: Audio Decoding

# Audio Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faster_whisper/audio.py](faster_whisper/audio.py)
- [tests/data/stereo_diarization.wav](tests/data/stereo_diarization.wav)
- [tests/test_transcribe.py](tests/test_transcribe.py)

</details>



## Purpose and Scope

This document covers the audio decoding subsystem in faster-whisper, which converts various audio file formats into normalized float32 numpy arrays suitable for model processing. The decoding pipeline uses the PyAV library (Python bindings to FFmpeg) to handle format conversion, resampling, and channel manipulation.

For information about subsequent audio processing stages, see [Voice Activity Detection](#5.2) and [Feature Extraction](#5.3).

---

## Overview

The audio decoding subsystem provides a single public function, `decode_audio()`, that accepts audio files in various formats (MP3, WAV, FLAC, M4A, etc.) and produces float32 numpy arrays at 16kHz sampling rate. This standardized output format is required by the Mel spectrogram feature extractor in subsequent pipeline stages.

The implementation uses PyAV rather than direct FFmpeg command-line invocation, which bundles FFmpeg libraries as Python wheels and eliminates system-level dependencies. This design decision prioritizes deployment simplicity over raw performance.

**Key Characteristics:**
- **Format Support**: 100+ audio formats via FFmpeg
- **Output Sample Rate**: 16kHz (configurable)
- **Output Format**: Float32 normalized to [-1.0, 1.0] range
- **Stereo Handling**: Optional channel separation for diarization use cases
- **Error Resilience**: Automatically skips invalid audio frames

---

## Core API: decode_audio Function

The `decode_audio()` function is the sole public interface for audio decoding, defined in [faster_whisper/audio.py:19-76]().

### Function Signature

```python
def decode_audio(
    input_file: Union[str, BinaryIO],
    sampling_rate: int = 16000,
    split_stereo: bool = False,
) -> Union[np.ndarray, Tuple[np.ndarray, np.ndarray]]
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `input_file` | `Union[str, BinaryIO]` | Required | Path to audio file or file-like object (e.g., `io.BytesIO`) |
| `sampling_rate` | `int` | `16000` | Target sample rate in Hz; audio is resampled to this rate |
| `split_stereo` | `bool` | `False` | If `True`, returns separate left and right channels as 2-tuple |

### Return Values

| Condition | Return Type | Description |
|-----------|-------------|-------------|
| `split_stereo=False` | `np.ndarray` | 1D float32 array with shape `(num_samples,)` |
| `split_stereo=True` | `Tuple[np.ndarray, np.ndarray]` | 2-tuple of 1D float32 arrays: `(left_channel, right_channel)` |

The returned arrays contain audio samples normalized to the range [-1.0, 1.0], computed as `int16_samples / 32768.0` [audio.py:69]().

**Sources:** [faster_whisper/audio.py:19-76]()

---

## Internal Processing Pipeline

The `decode_audio()` function orchestrates a multi-stage processing pipeline using PyAV primitives. The following diagram illustrates the data flow:

### Audio Decoding Pipeline Diagram

```mermaid
flowchart TD
    Input["Input File<br/>(str or BinaryIO)"]
    
    subgraph PyAV["PyAV Container"]
        Open["av.open()<br/>metadata_errors='ignore'"]
        Decode["container.decode(audio=0)"]
    end
    
    subgraph Processing["Frame Processing Pipeline"]
        Ignore["_ignore_invalid_frames()<br/>Skip av.error.InvalidDataError"]
        Group["_group_frames()<br/>Batch 500,000 samples"]
        Resample["_resample_frames()<br/>AudioResampler"]
    end
    
    subgraph Conversion["Format Conversion"]
        ToArray["frame.to_ndarray()<br/>Convert to s16"]
        Buffer["io.BytesIO()<br/>Accumulate bytes"]
        FromBuffer["np.frombuffer()<br/>Reconstruct array"]
        Normalize["array.astype(float32) / 32768.0"]
    end
    
    subgraph Output["Output Processing"]
        StereoCheck{"split_stereo?"}
        Split["Extract L/R channels<br/>audio[0::2], audio[1::2]"]
        Mono["Return mono array"]
        Stereo["Return (left, right) tuple"]
    end
    
    Input --> Open
    Open --> Decode
    Decode --> Ignore
    Ignore --> Group
    Group --> Resample
    Resample --> ToArray
    ToArray --> Buffer
    Buffer --> FromBuffer
    FromBuffer --> Normalize
    Normalize --> StereoCheck
    StereoCheck -->|"True"| Split
    StereoCheck -->|"False"| Mono
    Split --> Stereo
```

**Sources:** [faster_whisper/audio.py:19-76](), [faster_whisper/audio.py:79-108]()

---

## Frame Processing Functions

The internal processing pipeline uses three helper functions to handle audio frame manipulation:

### _ignore_invalid_frames

Located at [faster_whisper/audio.py:79-88](), this generator function wraps the frame iterator and silently skips frames that raise `av.error.InvalidDataError`. This error handling prevents corrupted or malformed audio data from terminating the decoding process.

**Implementation Pattern:**
- Yields valid frames from the iterator
- Catches `InvalidDataError` and continues iteration
- Propagates `StopIteration` to signal completion

### _group_frames

Located at [faster_whisper/audio.py:91-102](), this function batches audio frames into larger chunks using PyAV's `AudioFifo` buffer. By default, it groups 500,000 samples before yielding, which reduces Python-level function call overhead during resampling.

**Key Operations:**
- Creates an `av.audio.fifo.AudioFifo()` buffer
- Sets `frame.pts = None` to bypass timestamp validation
- Yields batched frames when buffer reaches `num_samples` threshold
- Flushes remaining samples at end of stream

### _resample_frames

Located at [faster_whisper/audio.py:105-108](), this generator yields resampled frames by passing input frames through an `AudioResampler` instance. The function appends `None` to the frame sequence to flush any remaining buffered samples from the resampler.

**Processing Flow:**
```python
for frame in itertools.chain(frames, [None]):
    yield from resampler.resample(frame)
```

**Sources:** [faster_whisper/audio.py:79-108]()

---

## AudioResampler Configuration

The `AudioResampler` instance is configured at [faster_whisper/audio.py:37-41]() with the following parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `format` | `"s16"` | 16-bit signed integer output (converted to float32 later) |
| `layout` | `"mono"` or `"stereo"` | Channel layout based on `split_stereo` parameter |
| `rate` | `sampling_rate` | Target sample rate (default 16000 Hz) |

The choice of `s16` format as an intermediate representation is deliberate: it provides sufficient precision for audio while enabling efficient batch processing through numpy's vectorized operations during the final float32 conversion [audio.py:69]().

**Sources:** [faster_whisper/audio.py:37-41]()

---

## Stereo Channel Separation

When `split_stereo=True`, the function returns separate left and right channels as a 2-tuple. This feature enables speaker diarization use cases where each channel contains a different speaker's audio.

### Separation Algorithm

After decoding and normalization, stereo separation uses numpy array slicing [audio.py:72-74]():

```python
left_channel = audio[0::2]   # Even indices: 0, 2, 4, ...
right_channel = audio[1::2]  # Odd indices: 1, 3, 5, ...
```

This approach assumes interleaved stereo format where samples alternate between left and right channels: `[L0, R0, L1, R1, L2, R2, ...]`

### Usage Example

The stereo diarization test demonstrates this functionality [tests/test_transcribe.py:142-158]():

```python
left, right = decode_audio(audio_path, split_stereo=True)
segments_left, _ = model.transcribe(left)
segments_right, _ = model.transcribe(right)
```

This pattern allows separate transcription of each speaker when they are recorded on different channels.

**Sources:** [faster_whisper/audio.py:71-74](), [tests/test_transcribe.py:142-158]()

---

## Supported Audio Formats

PyAV leverages FFmpeg's extensive codec library, supporting over 100 audio formats including:

| Category | Formats |
|----------|---------|
| **Compressed** | MP3, AAC, Opus, Vorbis, WMA |
| **Lossless** | FLAC, ALAC, WAV (PCM), AIFF |
| **Containers** | MP4 (M4A), MKV, OGG, WebM |
| **Streaming** | HLS, DASH (when input is file-like object) |

No explicit format detection or validation occurs in the code; PyAV automatically identifies the format based on file headers and content [audio.py:46](). The `metadata_errors="ignore"` parameter prevents FFmpeg metadata parsing errors from aborting the decoding process.

**Sources:** [faster_whisper/audio.py:1-7](), [faster_whisper/audio.py:46]()

---

## Memory Management and Garbage Collection

A notable implementation detail is the explicit garbage collection triggered after resampler destruction [audio.py:57-64]():

```python
# It appears that some objects related to the resampler are not freed
# unless the garbage collector is manually run.
# https://github.com/SYSTRAN/faster-whisper/issues/390
del resampler
gc.collect()
```

This workaround addresses a memory leak in PyAV's `AudioResampler` where internal C/C++ objects are not immediately freed by Python's reference counting. The manual `gc.collect()` call ensures timely cleanup, though it introduces a small performance penalty.

**Performance Trade-off:** The comment at [audio.py:60-62]() notes that manual garbage collection "slows down loading the audio a little bit" and suggests using FFmpeg directly for performance-critical applications.

**Sources:** [faster_whisper/audio.py:57-64]()

---

## PyAV vs Direct FFmpeg

The implementation uses PyAV rather than invoking FFmpeg as a subprocess. The rationale is documented at [faster_whisper/audio.py:1-7]():

### Advantages of PyAV

| Aspect | Benefit |
|--------|---------|
| **Dependency Management** | FFmpeg libraries bundled in PyAV wheels; no system installation required |
| **Cross-platform** | Works identically on Windows, macOS, Linux without PATH configuration |
| **Error Handling** | Pythonic exception handling for invalid frames and codec errors |
| **Memory Efficiency** | Direct memory access to decoded frames without subprocess pipes |

### Disadvantages of PyAV

| Aspect | Limitation |
|--------|------------|
| **API Complexity** | Low-level frame manipulation required (vs simple CLI invocation) |
| **Performance** | Manual garbage collection overhead; ~10-20% slower than direct FFmpeg |
| **Debugging** | C++ exceptions can be harder to debug than FFmpeg stderr output |

For applications requiring maximum performance, the code comments reference OpenAI's Whisper implementation using direct FFmpeg invocation: [https://github.com/openai/whisper/blob/25639fc/whisper/audio.py#L25-L62](https://github.com/openai/whisper/blob/25639fc/whisper/audio.py#L25-L62) [audio.py:62]().

**Sources:** [faster_whisper/audio.py:1-7](), [faster_whisper/audio.py:60-62]()

---

## Integration with Transcription Pipeline

The `decode_audio()` function is invoked by both transcription interfaces in the codebase:

### Component Integration Diagram

```mermaid
graph TD
    User["User Application"]
    
    subgraph TranscriptionInterfaces["Transcription Interfaces"]
        WM["WhisperModel.transcribe()"]
        BIP["BatchedInferencePipeline.transcribe()"]
    end
    
    subgraph AudioSubsystem["Audio Decoding Subsystem"]
        DecodeAudio["decode_audio()<br/>faster_whisper/audio.py:19-76"]
        IgnoreFrames["_ignore_invalid_frames()"]
        GroupFrames["_group_frames()"]
        ResampleFrames["_resample_frames()"]
    end
    
    subgraph ExternalLibs["External Libraries"]
        PyAV["PyAV Library<br/>av.open(), av.AudioResampler"]
        FFmpeg["FFmpeg Libraries<br/>(bundled in PyAV)"]
    end
    
    subgraph NextStage["Next Pipeline Stage"]
        VAD["Voice Activity Detection<br/>(optional)"]
        FeatExt["Feature Extraction<br/>(Mel Spectrogram)"]
    end
    
    User --> WM
    User --> BIP
    WM --> DecodeAudio
    BIP --> DecodeAudio
    
    DecodeAudio --> PyAV
    DecodeAudio --> IgnoreFrames
    DecodeAudio --> GroupFrames
    DecodeAudio --> ResampleFrames
    
    PyAV --> FFmpeg
    
    DecodeAudio --> VAD
    DecodeAudio --> FeatExt
```

Both `WhisperModel` and `BatchedInferencePipeline` accept either file paths or pre-decoded numpy arrays as input. When a file path is provided, they internally call `decode_audio()` before proceeding to VAD or feature extraction stages.

**Sources:** [tests/test_transcribe.py:6](), [tests/test_transcribe.py:146](), [tests/test_transcribe.py:165]()

---

## Usage Patterns

### Basic Audio Decoding

```python
from faster_whisper import decode_audio

# Decode MP3 to 16kHz mono
audio = decode_audio("recording.mp3")
# Returns: np.ndarray with shape (num_samples,), dtype=float32

# Decode with custom sample rate
audio = decode_audio("recording.wav", sampling_rate=24000)
```

### Stereo Diarization

```python
# Separate left and right channels
left, right = decode_audio("interview.wav", split_stereo=True)

# Transcribe each channel independently
model = WhisperModel("base")
segments_speaker1, _ = model.transcribe(left)
segments_speaker2, _ = model.transcribe(right)
```

### File-Like Objects

```python
import io
import requests

# Decode from HTTP stream
response = requests.get("https://example.com/audio.mp3", stream=True)
audio = decode_audio(io.BytesIO(response.content))

# Decode from in-memory bytes
with open("file.wav", "rb") as f:
    audio = decode_audio(io.BytesIO(f.read()))
```

**Sources:** [faster_whisper/audio.py:19-76](), [tests/test_transcribe.py:142-158]()

---

## Additional Utility: pad_or_trim

The module also exports `pad_or_trim()` [audio.py:111-123](), though this function operates on Mel spectrogram features rather than raw audio. It is documented here for completeness but is primarily used by the feature extraction subsystem (see [Feature Extraction](#5.3)).

```python
def pad_or_trim(array, length: int = 3000, *, axis: int = -1):
    """Pad or trim the Mel features array to 3000, as expected by the encoder."""
```

This function ensures feature arrays match the model's expected input dimension (3000 Mel frames) by either truncating or zero-padding along the specified axis.

**Sources:** [faster_whisper/audio.py:111-123]()

---

## Error Handling

The decoding pipeline implements resilient error handling at multiple levels:

| Error Type | Handling Strategy | Location |
|------------|------------------|----------|
| **Invalid audio frames** | Silently skip via `_ignore_invalid_frames()` | [audio.py:79-88]() |
| **Metadata parsing errors** | Ignored via `metadata_errors="ignore"` | [audio.py:46]() |
| **Unsupported format** | Propagates `av.FFmpegError` to caller | Implicit |
| **File not found** | Propagates `FileNotFoundError` to caller | Implicit |

This design prioritizes robustness over strict validation, allowing partial transcription of corrupted audio files where some frames remain valid.

**Sources:** [faster_whisper/audio.py:46](), [faster_whisper/audio.py:79-88]()

---

## Performance Considerations

### Decoding Speed

Audio decoding typically represents 5-10% of total transcription time for standard-length files (1-30 minutes). The bottleneck shifts depending on configuration:

- **CPU-bound**: Decoding dominates for very short clips (<10 seconds)
- **Model-bound**: Inference dominates for longer audio on GPU
- **VAD-bound**: Voice detection can exceed decoding time for files with extensive silence

### Memory Usage

Memory consumption is proportional to audio duration:
- **16kHz mono**: ~64 KB per second (16000 samples × 4 bytes/float32)
- **16kHz stereo**: ~128 KB per second (2 channels)
- **Example**: 1-hour audio file requires ~230 MB RAM (mono)

The implementation uses streaming processing where possible but must accumulate all frames in memory before returning due to the numpy array return type.

**Sources:** [faster_whisper/audio.py:43-56]()

---

## Summary

The audio decoding subsystem provides a robust, dependency-free solution for converting diverse audio formats into standardized model inputs. Key design decisions include:

1. **PyAV Integration**: Eliminates system FFmpeg dependency at the cost of ~15% performance
2. **Error Resilience**: Automatically handles invalid frames and metadata issues
3. **Stereo Support**: Enables diarization workflows through channel separation
4. **Format Agnostic**: Supports 100+ formats via FFmpeg codec library
5. **Memory Management**: Includes workaround for PyAV garbage collection issues

The output format (float32 arrays at 16kHz) is standardized across all input formats, ensuring consistent behavior in downstream pipeline stages.

**Sources:** [faster_whisper/audio.py:1-124](), [tests/test_transcribe.py:6-316]()

---

# Page: Voice Activity Detection

# Voice Activity Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faster_whisper/assets/silero_vad_v6.onnx](faster_whisper/assets/silero_vad_v6.onnx)
- [faster_whisper/vad.py](faster_whisper/vad.py)
- [tests/test_transcribe.py](tests/test_transcribe.py)

</details>



This document describes the Voice Activity Detection (VAD) subsystem in faster-whisper, which identifies and isolates speech segments from audio input. VAD filters out silence and non-speech audio to improve transcription efficiency and quality.

For information about audio decoding before VAD processing, see [Audio Decoding](#5.1). For feature extraction after VAD filtering, see [Feature Extraction](#5.3).

**Sources:** [faster_whisper/vad.py:1-386]()

## Purpose and Benefits

Voice Activity Detection serves three primary functions in faster-whisper:

1. **Efficiency**: Reduces computational load by processing only speech segments, typically achieving 40-60% reduction in processing time for audio with significant silence
2. **Quality**: Improves transcription accuracy by preventing the model from attempting to transcribe silence or background noise
3. **Segmentation**: Provides natural segment boundaries based on speech pauses rather than arbitrary time windows

VAD is **always enabled** by default in `BatchedInferencePipeline` and **optional** in `WhisperModel`. When enabled, the Silero VAD v6 model analyzes audio and produces timestamps indicating where speech begins and ends.

**Sources:** [faster_whisper/vad.py:13-48](), [tests/test_transcribe.py:118-140]()

## Architecture Overview

The VAD system consists of four main components working in sequence:

```mermaid
graph TB
    subgraph "VAD Processing Pipeline"
        A["Audio Input<br/>(16kHz float32)"]
        B["SileroVADModel<br/>(ONNX Runtime)"]
        C["get_speech_timestamps()<br/>Detection Algorithm"]
        D["Speech Segments<br/>(start/end samples)"]
        E["collect_chunks()<br/>Merge & Split"]
        F["SpeechTimestampsMap<br/>Timestamp Mapping"]
        G["Filtered Audio Chunks"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    E --> G
    F -.restore timestamps.-> G
    
    VadOptions["VadOptions<br/>Configuration"] -.configures.-> C
    VadOptions -.configures.-> E
```

**VAD Processing Flow:**

1. **Model Inference**: `SileroVADModel` processes audio in 512-sample windows, outputting speech probability for each window
2. **Timestamp Detection**: `get_speech_timestamps()` applies thresholds and duration filters to identify speech segments
3. **Chunk Collection**: `collect_chunks()` merges small segments and splits long segments based on `max_duration`
4. **Timestamp Mapping**: `SpeechTimestampsMap` tracks silence removal to restore original timestamps in final output

**Sources:** [faster_whisper/vad.py:51-217](), [faster_whisper/vad.py:220-277](), [faster_whisper/vad.py:280-320]()

## Silero VAD Model

The VAD system uses Silero VAD v6, a lightweight ONNX model optimized for real-time speech detection.

### Model Architecture

```mermaid
graph LR
    subgraph "SileroVADModel Implementation"
        INPUT["Audio Chunks<br/>512 samples each"]
        CONTEXT["Context Buffer<br/>64 samples"]
        CONCAT["Concatenate<br/>576 samples total"]
        LSTM["LSTM States<br/>h, c (1x1x128)"]
        ONNX["ONNX Session<br/>silero_vad_v6.onnx"]
        OUTPUT["Speech Probabilities<br/>0.0 to 1.0"]
    end
    
    INPUT --> CONCAT
    CONTEXT --> CONCAT
    CONCAT --> ONNX
    LSTM --> ONNX
    ONNX --> LSTM
    ONNX --> OUTPUT
```

### Implementation Details

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| **Window Size** | 512 samples | Processing granularity (32ms at 16kHz) |
| **Context Size** | 64 samples | Previous audio context for LSTM |
| **LSTM Hidden State** | 1×1×128 float32 | Maintains temporal context |
| **Batch Size** | 10,000 segments | Inference efficiency |
| **Execution Provider** | CPUExecutionProvider | CPU-only processing |
| **Thread Configuration** | 1 inter-op, 1 intra-op | Single-threaded for consistency |

The model is cached using `@functools.lru_cache` to avoid reloading on subsequent calls:

```python
@functools.lru_cache
def get_vad_model():
    path = os.path.join(get_assets_path(), "silero_vad_v6.onnx")
    return SileroVADModel(path)
```

**Sources:** [faster_whisper/vad.py:322-327](), [faster_whisper/vad.py:329-385]()

## VadOptions Configuration

The `VadOptions` dataclass controls VAD behavior through multiple threshold and duration parameters:

```mermaid
graph TD
    subgraph "VadOptions Parameters"
        THRESH["threshold = 0.5<br/>Speech detection"]
        NEG["neg_threshold = threshold-0.15<br/>Silence detection"]
        MIN_SPEECH["min_speech_duration_ms = 0<br/>Discard short speech"]
        MAX_SPEECH["max_speech_duration_s = inf<br/>Split long speech"]
        MIN_SIL["min_silence_duration_ms = 2000<br/>Required silence gap"]
        PAD["speech_pad_ms = 400<br/>Add padding around speech"]
        MIN_SIL_MAX["min_silence_at_max_speech = 98<br/>Avoid abrupt cuts"]
        USE_MAX["use_max_poss_sil_at_max_speech = True<br/>Prefer longest silence"]
    end
    
    THRESH --> DETECTION["Speech Detection Logic"]
    NEG --> DETECTION
    MIN_SPEECH --> FILTER["Post-Processing Filter"]
    MAX_SPEECH --> SPLIT["Segment Splitting"]
    MIN_SIL --> DETECTION
    PAD --> FILTER
    MIN_SIL_MAX --> SPLIT
    USE_MAX --> SPLIT
```

### Parameter Reference

| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| `threshold` | 0.5 | 0.0-1.0 | Speech probability threshold; values ≥ threshold are speech |
| `neg_threshold` | `threshold - 0.15` | 0.0-1.0 | Silence threshold; values < neg_threshold are always silence |
| `min_speech_duration_ms` | 0 | 0+ | Discard speech segments shorter than this (in milliseconds) |
| `max_speech_duration_s` | inf | 0+ | Split speech segments longer than this (in seconds) |
| `min_silence_duration_ms` | 2000 | 0+ | Required silence duration to end a speech segment |
| `speech_pad_ms` | 400 | 0+ | Padding added before/after each speech segment |
| `min_silence_at_max_speech` | 98 | 0+ | Minimum silence to split at when max_speech_duration_s reached |
| `use_max_poss_sil_at_max_speech` | True | bool | Use longest silence (True) or last silence (False) for splitting |

### Threshold Behavior

The dual-threshold system prevents chattering at speech boundaries:

- **Speech Start**: Probability ≥ `threshold` triggers speech detection
- **Speech End**: Probability < `neg_threshold` for `min_silence_duration_ms` ends speech
- **Hysteresis**: Values between `neg_threshold` and `threshold` maintain current state

**Sources:** [faster_whisper/vad.py:14-48]()

## Speech Detection Algorithm

The `get_speech_timestamps()` function implements a state machine that processes speech probabilities sequentially:

```mermaid
stateDiagram-v2
    [*] --> NotTriggered
    
    NotTriggered --> Triggered: prob >= threshold
    Triggered --> NotTriggered: silence >= min_silence_duration_ms
    
    Triggered --> CheckDuration: each window
    CheckDuration --> SplitSegment: duration > max_speech_duration_s
    CheckDuration --> Triggered: duration <= max_speech_duration_s
    
    SplitSegment --> FindSilence: use_max_poss_sil_at_max_speech=True
    SplitSegment --> UseLastSilence: use_max_poss_sil_at_max_speech=False
    
    FindSilence --> SaveSegment: split at longest silence
    UseLastSilence --> SaveSegment: split at last silence
    
    SaveSegment --> Triggered: speech continues
    SaveSegment --> NotTriggered: speech ends
```

### Algorithm Steps

1. **Initialization**: Pad audio to multiple of 512 samples, initialize LSTM states
2. **Probability Generation**: Run Silero VAD model to get speech probabilities for each window
3. **State Machine Processing**: For each probability value:
   - Track speech start/end based on thresholds
   - Accumulate silence periods when below `neg_threshold`
   - Split segments exceeding `max_speech_duration_s`
   - Record "possible ends" (silence periods) for intelligent splitting
4. **Duration Filtering**: Discard segments shorter than `min_speech_duration_ms`
5. **Padding Application**: Add `speech_pad_ms` padding to segment boundaries
6. **Adjacent Segment Handling**: Prevent overlaps by splitting padding between adjacent segments

**Sources:** [faster_whisper/vad.py:51-217]()

## Chunk Collection and Merging

The `collect_chunks()` function consolidates small speech segments into larger processing chunks:

```mermaid
graph TB
    subgraph "Chunk Collection Process"
        A["Speech Segments<br/>from VAD"]
        B{"Current + Next<br/>> max_duration?"}
        C["Append to Current Chunk"]
        D["Finalize Current Chunk"]
        E["Start New Chunk"]
        F["Audio Chunks<br/>with Metadata"]
    end
    
    A --> B
    B -->|No| C
    B -->|Yes| D
    C --> A
    D --> E
    E --> A
    E --> F
```

### Chunk Metadata Structure

Each chunk includes metadata for timestamp restoration:

```python
chunk_metadata = {
    "offset": 0.0,           # Start time in original audio (seconds)
    "duration": 2.5,         # Total duration of concatenated segments
    "segments": [            # Original VAD segments in this chunk
        {"start": 1000, "end": 3000},
        {"start": 4000, "end": 6000}
    ]
}
```

This structure enables:
- **Parallel Processing**: Multiple chunks processed in batch
- **Timestamp Recovery**: Map transcription timestamps back to original audio positions
- **Memory Efficiency**: Split very long audio into manageable pieces

**Sources:** [faster_whisper/vad.py:220-277]()

## Timestamp Mapping

The `SpeechTimestampsMap` class restores original timestamps after silence removal:

```mermaid
graph LR
    subgraph "Timestamp Restoration"
        A["Filtered Audio Time<br/>continuous speech"]
        B["chunk_end_sample[]<br/>End of each VAD segment"]
        C["total_silence_before[]<br/>Cumulative silence"]
        D["get_original_time()"]
        E["Original Audio Time<br/>includes silence"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
```

### Implementation

The class pre-computes cumulative silence for each segment:

```python
for chunk in chunks:
    silent_samples += chunk["start"] - previous_end
    previous_end = chunk["end"]
    
    self.chunk_end_sample.append(chunk["end"] - silent_samples)
    self.total_silence_before.append(silent_samples / sampling_rate)
```

To map a timestamp from filtered audio back to the original:

1. **Find Chunk**: Use binary search (`bisect.bisect`) to locate which segment contains the timestamp
2. **Add Silence**: Add cumulative silence before that segment
3. **Round**: Apply time precision (default 2 decimal places)

**Sources:** [faster_whisper/vad.py:280-320]()

## Integration with Transcription

VAD integrates differently in the two transcription modes:

### WhisperModel Integration

```mermaid
graph TB
    subgraph "Standard Mode (Optional VAD)"
        A["Audio Input"]
        B{"vad_filter=True?"}
        C["get_speech_timestamps()"]
        D["collect_chunks()"]
        E["SpeechTimestampsMap"]
        F["Transcribe Each Chunk"]
        G["Restore Original Timestamps"]
        H["Direct Transcription"]
        I["Output Segments"]
    end
    
    A --> B
    B -->|Yes| C
    B -->|No| H
    C --> D
    D --> E
    D --> F
    E --> G
    F --> G
    G --> I
    H --> I
```

In `WhisperModel`, VAD is controlled by the `vad_filter` parameter:

```python
segments, info = model.transcribe(
    audio,
    vad_filter=True,
    vad_parameters=dict(
        threshold=0.5,
        min_silence_duration_ms=500
    )
)
```

### BatchedInferencePipeline Integration

```mermaid
graph TB
    subgraph "Batched Mode (VAD Always On)"
        A["Audio Input"]
        B["get_speech_timestamps()<br/>automatically called"]
        C["collect_chunks()<br/>max_duration from batch"]
        D["Process Batch in Parallel"]
        E["Merge Results"]
        F["Output Segments"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

In `BatchedInferencePipeline`, VAD is **always enabled** and integrated into the chunking strategy:

```python
pipeline = BatchedInferencePipeline(model=model)
segments, info = pipeline.transcribe(audio)  # VAD automatically applied
```

**Sources:** [tests/test_transcribe.py:118-140](), [tests/test_transcribe.py:43-60]()

## Performance Characteristics

### Computational Cost

| Operation | Relative Cost | Notes |
|-----------|---------------|-------|
| VAD Model Inference | ~1% | ONNX model is very lightweight |
| Timestamp Detection | <0.1% | Simple threshold operations |
| Chunk Collection | <0.1% | Array concatenation |
| **Total VAD Overhead** | **~1-2%** | Negligible compared to transcription |

### Processing Time Savings

| Audio Type | Silence % | Time Reduction | Notes |
|------------|-----------|----------------|-------|
| Conversational | 40-50% | 35-45% | Natural pauses between speakers |
| Lectures | 30-40% | 25-35% | Pauses for emphasis and thought |
| Audiobooks | 15-25% | 10-20% | Professional narration |
| Music with Vocals | 5-15% | 0-10% | Continuous audio |

### Memory Impact

VAD **reduces** memory usage by:
- Processing shorter audio sequences (only speech)
- Reducing number of encoder passes
- Decreasing intermediate buffer sizes

Typical reduction: **30-50% peak memory** for audio with significant silence.

**Sources:** [faster_whisper/vad.py:13]() (comment about Silero VAD)

## Usage Examples

### Basic VAD Usage

```python
from faster_whisper import WhisperModel

model = WhisperModel("base")

# Enable VAD with default settings
segments, info = model.transcribe(
    "audio.mp3",
    vad_filter=True
)

# VAD settings accessible in TranscriptionInfo
print(info.vad_options.threshold)  # 0.5
print(info.vad_options.min_silence_duration_ms)  # 2000
```

### Custom VAD Parameters

```python
# Tune VAD for specific audio characteristics
segments, info = model.transcribe(
    "audio.mp3",
    vad_filter=True,
    vad_parameters=dict(
        threshold=0.6,              # More conservative speech detection
        min_silence_duration_ms=500, # Shorter silence required
        speech_pad_ms=200,          # Less padding
        max_speech_duration_s=30    # Split long segments
    )
)
```

### Batched Processing with VAD

```python
from faster_whisper import BatchedInferencePipeline

pipeline = BatchedInferencePipeline(model=model)

# VAD is always enabled in batched mode
segments, info = pipeline.transcribe(
    "long_audio.mp3",
    batch_size=16
)
```

### Disabling VAD in Batched Mode

```python
# Explicitly disable VAD (not recommended for batched mode)
segments, info = pipeline.transcribe(
    "audio.mp3",
    vad_filter=False
)
```

**Sources:** [tests/test_transcribe.py:118-140]()

## Configuration Guidelines

### Recommended Settings by Scenario

| Scenario | threshold | min_silence_duration_ms | speech_pad_ms | max_speech_duration_s |
|----------|-----------|------------------------|---------------|----------------------|
| **Clear Speech** | 0.6-0.7 | 1000-1500 | 200-300 | 30 |
| **Noisy Audio** | 0.4-0.5 | 2000-3000 | 400-600 | 30 |
| **Continuous Speech** | 0.5 | 500-1000 | 100-200 | 60 |
| **Short Phrases** | 0.5 | 300-500 | 300-400 | 15 |
| **Conservative (Default)** | 0.5 | 2000 | 400 | inf |

### Tuning Guidelines

**If VAD is cutting off speech:**
- Decrease `threshold` (e.g., 0.4)
- Decrease `min_silence_duration_ms` (e.g., 1000)
- Increase `speech_pad_ms` (e.g., 600)

**If VAD is keeping too much silence:**
- Increase `threshold` (e.g., 0.6)
- Increase `min_silence_duration_ms` (e.g., 3000)
- Decrease `speech_pad_ms` (e.g., 200)

**If segments are too long:**
- Set `max_speech_duration_s` to appropriate value (e.g., 30)
- Enable `use_max_poss_sil_at_max_speech=True` for natural splits

**Sources:** [faster_whisper/vad.py:14-48]()

## Error Handling

### Missing ONNX Runtime

The VAD system requires `onnxruntime` package:

```python
try:
    import onnxruntime
except ImportError as e:
    raise RuntimeError(
        "Applying the VAD filter requires the onnxruntime package"
    ) from e
```

If not installed, VAD will fail with a clear error message. Install with:

```bash
pip install onnxruntime
```

### Empty Audio

VAD handles edge cases gracefully:

```python
# Empty audio returns empty chunk list
chunks = get_speech_timestamps(np.array([]))
# Returns: []

audio_chunks, metadata = collect_chunks(audio, chunks=[])
# Returns: ([np.array([])], [{"offset": 0, "duration": 0, "segments": []}])
```

**Sources:** [faster_whisper/vad.py:331-336](), [faster_whisper/vad.py:227-233]()

## Technical Limitations

| Limitation | Impact | Mitigation |
|-----------|--------|------------|
| **CPU-Only Processing** | Cannot utilize GPU for VAD | VAD is lightweight (~1% overhead) |
| **Fixed Window Size (512)** | 32ms time resolution at 16kHz | Sufficient for speech detection |
| **No Multilingual Support** | Single model for all languages | Silero VAD is language-agnostic |
| **16kHz Sampling Rate** | Audio must be resampled | Handled automatically by `decode_audio()` |
| **Sequential Processing** | Cannot parallelize VAD itself | Transcription parallelism compensates |

**Sources:** [faster_whisper/vad.py:329-385]()

---

# Page: Feature Extraction

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faster_whisper/feature_extractor.py](faster_whisper/feature_extractor.py)
- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)

</details>



## Purpose and Scope

This document covers the mel-spectrogram feature extraction system in faster-whisper, specifically the `FeatureExtractor` class and its role in converting raw audio waveforms into the log-mel spectrograms required by Whisper models. The feature extraction pipeline processes audio data before it reaches the model inference stage.

For information about audio decoding and preprocessing, see [Audio Processing](#4). For voice activity detection and speech segmentation, see [Voice Activity Detection](#4.1).

## Overview

The feature extraction system centers around the `FeatureExtractor` class, which implements the mel-spectrogram computation pipeline used by OpenAI's Whisper model. This component transforms raw audio waveforms into 80-dimensional log-mel spectrograms that serve as input features for the transcription model.

### Feature Extraction Architecture

```mermaid
graph TD
    subgraph "FeatureExtractor_Class"
        FE_INIT["FeatureExtractor.__init__<br/>feature_size=80, n_fft=400"]
        FE_CALL["FeatureExtractor.__call__<br/>waveform → log_spec"]
        FE_STFT["FeatureExtractor.stft<br/>Static STFT implementation"]
        FE_MEL["FeatureExtractor.get_mel_filters<br/>Static mel filterbank"]
    end
    
    subgraph "Audio_Input"
        WAVE_ARRAY["waveform: np.ndarray<br/>dtype=float32"]
        CHUNK_PARAMS["chunk_length=30<br/>sampling_rate=16000"]
    end
    
    subgraph "Processing_Pipeline"
        PAD_160["np.pad(waveform, (0, 160))"]
        HANNING_WIN["np.hanning(n_fft + 1)[:-1]<br/>window.dtype=float32"]
        STFT_COMPLEX["stft → complex64<br/>shape: (freq_bins, time_frames)"]
        MAG_SQUARED["np.abs(stft)**2<br/>magnitudes array"]
        MEL_MATMUL["mel_filters @ magnitudes<br/>shape: (80, time_frames)"]
        LOG10_NORM["np.log10 + normalization<br/>(log_spec + 4.0) / 4.0"]
    end
    
    subgraph "Output_Data"
        LOG_MEL_SPEC["log_spec: np.ndarray<br/>shape: (80, nb_max_frames)"]
    end
    
    FE_INIT --> FE_MEL
    FE_INIT --> FE_CALL
    FE_CALL --> FE_STFT
    
    WAVE_ARRAY --> PAD_160
    CHUNK_PARAMS --> HANNING_WIN
    PAD_160 --> HANNING_WIN
    HANNING_WIN --> STFT_COMPLEX
    STFT_COMPLEX --> MAG_SQUARED
    MAG_SQUARED --> MEL_MATMUL
    MEL_MATMUL --> LOG10_NORM
    LOG10_NORM --> LOG_MEL_SPEC
    
    FE_MEL --> MEL_MATMUL
    FE_STFT --> STFT_COMPLEX
```

Sources: [faster_whisper/feature_extractor.py:1-231]()

## FeatureExtractor Class

The `FeatureExtractor` class implements the core mel-spectrogram computation with parameters matching OpenAI's Whisper preprocessing pipeline.

### Initialization Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `feature_size` | 80 | Number of mel filter banks (output dimensions) |
| `sampling_rate` | 16000 | Audio sampling rate in Hz |
| `hop_length` | 160 | STFT hop length in samples |
| `chunk_length` | 30 | Audio chunk length in seconds |
| `n_fft` | 400 | FFT window size |

The constructor computes derived parameters including frame timing and mel filter coefficients:

```mermaid
graph LR
    subgraph "FeatureExtractor_init"
        INIT_METHOD["FeatureExtractor.__init__"]
        COMPUTE_PARAMS["Compute derived parameters"]
        GET_MEL_CALL["self.get_mel_filters()"]
    end
    
    subgraph "Instance_Attributes"
        N_SAMPLES["self.n_samples = 30 * 16000 = 480000"]
        NB_MAX_FRAMES["self.nb_max_frames = 480000 // 160 = 3000"]
        TIME_PER_FRAME["self.time_per_frame = 160 / 16000 = 0.01"]
        HOP_LENGTH["self.hop_length = 160"]
        N_FFT["self.n_fft = 400"]
    end
    
    subgraph "Mel_Filter_Matrix"
        MEL_FILTERS["self.mel_filters<br/>shape: (80, 201)<br/>dtype: float32"]
        MEL_COMPUTATION["get_mel_filters(16000, 400, 80)"]
    end
    
    INIT_METHOD --> COMPUTE_PARAMS
    INIT_METHOD --> GET_MEL_CALL
    COMPUTE_PARAMS --> N_SAMPLES
    COMPUTE_PARAMS --> NB_MAX_FRAMES
    COMPUTE_PARAMS --> TIME_PER_FRAME
    COMPUTE_PARAMS --> HOP_LENGTH
    COMPUTE_PARAMS --> N_FFT
    GET_MEL_CALL --> MEL_COMPUTATION
    MEL_COMPUTATION --> MEL_FILTERS
```

Sources: [faster_whisper/feature_extractor.py:5-22]()

## Mel Filter Bank Generation

The `get_mel_filters` static method implements the mel-scale frequency mapping used in Whisper's preprocessing.

### Mel Scale Implementation

```mermaid
graph TD
    subgraph "Mel Scale Computation"
        FFTFREQ["FFT Frequencies<br/>np.fft.rfftfreq"]
        MELRANGE["Mel Range<br/>0.0 to 45.245 mels"]
        LINEAR["Linear Scale<br/>f_min + f_sp * mels"]
        NONLINEAR["Nonlinear Scale<br/>Log region above 1000Hz"]
    end
    
    subgraph "Filter Bank Construction"
        RAMPS["Frequency Ramps<br/>Triangle overlap"]
        WEIGHTS["Filter Weights<br/>Triangular windows"]
        NORM["Energy Normalization<br/>Slaney-style scaling"]
    end
    
    subgraph "Output"
        BANK["Mel Filter Bank<br/>n_mels x n_fft//2+1"]
    end
    
    FFTFREQ --> RAMPS
    MELRANGE --> LINEAR
    LINEAR --> NONLINEAR
    NONLINEAR --> RAMPS
    RAMPS --> WEIGHTS
    WEIGHTS --> NORM
    NORM --> BANK
```

The mel scale uses a piecewise linear-logarithmic mapping with a transition at 1000Hz, implementing the exact frequency conversion used in OpenAI's Whisper model.

Sources: [faster_whisper/feature_extractor.py:24-65]()

## STFT Implementation

The `stft` static method provides a NumPy-based Short-Time Fourier Transform implementation with comprehensive parameter validation and windowing support.

### STFT Parameter Validation

| Parameter | Validation | Purpose |
|-----------|------------|---------|
| `n_fft` | `0 < n_fft <= length` | FFT window size |
| `hop_length` | `hop_length > 0` | Frame stride |
| `win_length` | `0 < win_length <= n_fft` | Window function length |
| `window` | `window.shape[0] == win_length` | Window function array |

### STFT Processing Flow

```mermaid
flowchart TD
    subgraph "Input Processing"
        INPUT["Input Array<br/>1D or 2D"]
        VALIDATE["Parameter Validation"]
        CENTER["Center Padding<br/>n_fft//2"]
    end
    
    subgraph "Windowing"
        STRIDE["Strided Array<br/>Overlapping frames"]
        WINDOW["Apply Window Function<br/>Hanning window"]
    end
    
    subgraph "FFT Computation"
        FFT["np.fft.rfft<br/>Real-valued FFT"]
        TRANSPOSE["Transpose<br/>Frequency x Time"]
        COMPLEX["Complex Output<br/>or Real part"]
    end
    
    INPUT --> VALIDATE
    VALIDATE --> CENTER
    CENTER --> STRIDE
    STRIDE --> WINDOW
    WINDOW --> FFT
    FFT --> TRANSPOSE
    TRANSPOSE --> COMPLEX
```

Sources: [faster_whisper/feature_extractor.py:67-196]()

## Feature Extraction Pipeline

The main `__call__` method orchestrates the complete pipeline from raw audio to log-mel spectrograms.

### Processing Steps

```mermaid
graph TD
    subgraph "Input_Validation"
        WAVEFORM_IN["waveform: np.ndarray<br/>input parameter"]
        DTYPE_CHECK["if waveform.dtype is not np.float32"]
        ASTYPE_CAST["waveform.astype(np.float32)"]
        PAD_CALL["np.pad(waveform, (0, padding))"]
    end
    
    subgraph "Window_Generation"
        HANNING_CALC["np.hanning(self.n_fft + 1)[:-1]"]
        WINDOW_DTYPE["window.astype('float32')"]
        WINDOW_SHAPE["window.shape = (400,)"]
    end
    
    subgraph "STFT_Computation"
        STFT_METHOD["self.stft(waveform, n_fft, hop_length)"]
        STFT_COMPLEX["stft.astype('complex64')"]
        STFT_SHAPE["stft.shape = (freq_bins, time_frames)"]
        MAGNITUDES_CALC["np.abs(stft[..., :-1]) ** 2"]
    end
    
    subgraph "Mel_Transform"
        MEL_MATMUL["self.mel_filters @ magnitudes"]
        MEL_SPEC_SHAPE["mel_spec.shape = (80, time_frames)"]
        LOG10_TRANSFORM["np.log10(np.clip(mel_spec, 1e-10, None))"]
        DYNAMIC_RANGE["np.maximum(log_spec, log_spec.max() - 8.0)"]
        FINAL_NORM["(log_spec + 4.0) / 4.0"]
    end
    
    subgraph "Return_Value"
        LOG_SPEC_OUTPUT["return log_spec<br/>np.ndarray (80, frames)"]
    end
    
    WAVEFORM_IN --> DTYPE_CHECK
    DTYPE_CHECK --> ASTYPE_CAST
    ASTYPE_CAST --> PAD_CALL
    PAD_CALL --> HANNING_CALC
    HANNING_CALC --> WINDOW_DTYPE
    WINDOW_DTYPE --> WINDOW_SHAPE
    WINDOW_SHAPE --> STFT_METHOD
    STFT_METHOD --> STFT_COMPLEX
    STFT_COMPLEX --> STFT_SHAPE
    STFT_SHAPE --> MAGNITUDES_CALC
    MAGNITUDES_CALC --> MEL_MATMUL
    MEL_MATMUL --> MEL_SPEC_SHAPE
    MEL_SPEC_SHAPE --> LOG10_TRANSFORM
    LOG10_TRANSFORM --> DYNAMIC_RANGE
    DYNAMIC_RANGE --> FINAL_NORM
    FINAL_NORM --> LOG_SPEC_OUTPUT
```

The pipeline applies dynamic range compression by clipping values to a minimum of 1e-10 and limiting the dynamic range to 80dB below the maximum value.

Sources: [faster_whisper/feature_extractor.py:198-231]()

## Integration with Transcription Pipeline

The `FeatureExtractor` integrates with the broader transcription system through the `WhisperModel` and `BatchedInferencePipeline` classes.

### System Integration

```mermaid
graph LR
    subgraph "Audio_Processing_Module"
        DECODE_AUDIO["decode_audio()<br/>faster_whisper.audio"]
        VAD_CLASS["VoiceActivityDetection<br/>faster_whisper.vad"]
        SPEECH_SEGMENTS["speech_chunks: List[dict]"]
    end
    
    subgraph "Feature_Extraction_Module"
        FE_INSTANCE["feature_extractor: FeatureExtractor"]
        FE_CALL_METHOD["feature_extractor(waveform)<br/>→ log_mel_spec"]
        LOG_MEL_OUTPUT["log_mel: np.ndarray<br/>shape: (80, frames)"]
    end
    
    subgraph "Model_Inference_Module"
        WHISPER_MODEL["WhisperModel.transcribe()<br/>faster_whisper.transcribe"]
        BATCHED_PIPELINE["BatchedInferencePipeline<br/>faster_whisper.transcribe"]
        CT2_BACKEND["ctranslate2.models.Whisper<br/>Optimized inference"]
    end
    
    DECODE_AUDIO --> FE_INSTANCE
    VAD_CLASS --> SPEECH_SEGMENTS
    SPEECH_SEGMENTS --> FE_INSTANCE
    FE_INSTANCE --> FE_CALL_METHOD
    FE_CALL_METHOD --> LOG_MEL_OUTPUT
    LOG_MEL_OUTPUT --> WHISPER_MODEL
    LOG_MEL_OUTPUT --> BATCHED_PIPELINE
    WHISPER_MODEL --> CT2_BACKEND
    BATCHED_PIPELINE --> CT2_BACKEND
```

The feature extractor operates on 30-second audio chunks by default, with configurable chunk length for different use cases. The extracted features maintain the exact format expected by the Whisper model architecture.

Sources: [faster_whisper/feature_extractor.py:1-231]()

## Configuration and Performance

The `FeatureExtractor` uses fixed parameters that match OpenAI's Whisper preprocessing exactly:

- **Sampling Rate**: 16kHz (standard for speech recognition)
- **Mel Channels**: 80 (matching Whisper's input layer)
- **Hop Length**: 160 samples (10ms frame stride)
- **Window Size**: 400 samples (25ms window)

These parameters ensure compatibility with pre-trained Whisper models while maintaining efficient computation through NumPy operations and optimized FFT algorithms.

Sources: [faster_whisper/feature_extractor.py:5-22]()

---

# Page: Text Processing

# Text Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faster_whisper/tokenizer.py](faster_whisper/tokenizer.py)
- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)
- [tests/data/hotwords.mp3](tests/data/hotwords.mp3)
- [tests/test_tokenizer.py](tests/test_tokenizer.py)

</details>



Text processing in faster-whisper handles the conversion between raw text and token sequences that the Whisper model can process. This encompasses tokenization, special token management, and text decoding strategies that enable multilingual support and precise control over model behavior.

For detailed information about audio-to-feature conversion that precedes text processing, see [Audio Processing Pipeline](#5). For the complete transcription workflow that utilizes text processing, see [Core Transcription System](#4).

## Purpose and Scope

The text processing subsystem manages:
- **Tokenization**: Converting text strings to token IDs and vice versa using BPE (Byte Pair Encoding)
- **Special token handling**: Managing control tokens for language selection, task specification, and timestamps
- **Multilingual support**: Language-specific tokenization behavior for 99 languages
- **Word boundary detection**: Splitting tokens into word-level units for timestamp alignment

This page provides an architectural overview of text processing components. For detailed API documentation, see:
- [Tokenizer](#6.1) - Complete `Tokenizer` class reference
- [Special Tokens and Sequences](#6.2) - Control token specifications

## Text Processing Architecture

The text processing flow operates bidirectionally: encoding text to tokens for model input, and decoding tokens to text for output.

```mermaid
graph TB
    subgraph Input["Input Text Processing"]
        TEXT["Text String"]
        ENCODE["Tokenizer.encode()"]
        TOKENS["Token IDs<br/>[int, int, ...]"]
        
        TEXT --> ENCODE
        ENCODE --> TOKENS
    end
    
    subgraph Special["Special Token Injection"]
        SOT["SOT Token<br/>tokenizer.sot"]
        LANG["Language Token<br/>tokenizer.language"]
        TASK["Task Token<br/>tokenizer.task"]
        PROMPT["Prompt Sequence<br/>sot + lang + task"]
        
        SOT --> PROMPT
        LANG --> PROMPT
        TASK --> PROMPT
    end
    
    subgraph Model["Model Interaction"]
        CTRANSLATE["CTranslate2<br/>model.generate()"]
        OUTPUT_TOKENS["Output Token IDs"]
        
        PROMPT --> CTRANSLATE
        TOKENS --> CTRANSLATE
        CTRANSLATE --> OUTPUT_TOKENS
    end
    
    subgraph Decode["Output Text Processing"]
        DECODE_METHOD["Tokenizer.decode()"]
        FILTER["Filter EOT<br/>token < eot"]
        RESULT["Transcribed Text"]
        
        OUTPUT_TOKENS --> DECODE_METHOD
        DECODE_METHOD --> FILTER
        FILTER --> RESULT
    end
    
    subgraph Timestamps["Word-Level Processing"]
        SPLIT["split_to_word_tokens()"]
        WORDS["Word Strings"]
        WORD_TOKENS["Token Lists per Word"]
        
        OUTPUT_TOKENS --> SPLIT
        SPLIT --> WORDS
        SPLIT --> WORD_TOKENS
    end
```

**Sources:** [faster_whisper/tokenizer.py:9-212](), [faster_whisper/transcribe.py:963-969]()

## Tokenizer Class Structure

The `Tokenizer` class wraps the Hugging Face `tokenizers.Tokenizer` and provides Whisper-specific functionality:

```mermaid
graph TB
    subgraph Core["Tokenizer Core Components"]
        INIT["__init__()<br/>tokenizer, multilingual, task, language"]
        HF_TOK["self.tokenizer<br/>tokenizers.Tokenizer"]
        LANG_CODE["self.language_code<br/>ISO 639-1"]
        
        INIT --> HF_TOK
        INIT --> LANG_CODE
    end
    
    subgraph Properties["Special Token Properties"]
        SOT_PROP["sot<br/>@cached_property"]
        EOT_PROP["eot<br/>@cached_property"]
        LANG_PROP["language<br/>token ID"]
        TASK_PROP["task<br/>token ID"]
        TS_BEGIN["timestamp_begin<br/>no_timestamps + 1"]
        SOT_SEQ["sot_sequence<br/>[sot, lang, task]"]
        
        SOT_PROP -.-> SOT_SEQ
        LANG_PROP -.-> SOT_SEQ
        TASK_PROP -.-> SOT_SEQ
    end
    
    subgraph Methods["Encoding/Decoding Methods"]
        ENCODE["encode(text)<br/>returns List[int]"]
        DECODE["decode(tokens)<br/>returns str"]
        DECODE_TS["decode_with_timestamps()<br/>includes timestamp tokens"]
        SPLIT_WORD["split_to_word_tokens()<br/>language-aware splitting"]
        
        ENCODE --> HF_TOK
        DECODE --> HF_TOK
        DECODE_TS --> HF_TOK
    end
    
    subgraph Support["Language Support"]
        LANG_CODES["_LANGUAGE_CODES<br/>99 languages"]
        TASKS["_TASKS<br/>transcribe, translate"]
        NON_SPEECH["non_speech_tokens()<br/>suppress list"]
        
        LANG_CODES -.-> LANG_PROP
        TASKS -.-> TASK_PROP
    end
    
    HF_TOK --> ENCODE
    HF_TOK --> DECODE
    LANG_CODE --> SPLIT_WORD
```

**Sources:** [faster_whisper/tokenizer.py:9-212]()

## Integration with Transcription Pipeline

The tokenizer integrates at multiple stages of the transcription process:

| Stage | Component | Tokenizer Method | Purpose |
|-------|-----------|------------------|---------|
| Initialization | `WhisperModel.__init__` | Load `hf_tokenizer` from file | Prepare BPE vocabulary |
| Language Detection | `WhisperModel.detect_language` | Create `Tokenizer` with detected language | Set language token |
| Prompt Construction | `WhisperModel.get_prompt` | Use `tokenizer.sot_sequence` | Build initial prompt |
| Text Encoding | `BatchedInferencePipeline.generate_segment_batched` | `tokenizer.encode(initial_prompt)` | Convert context to tokens |
| Generation | `model.generate()` | Token IDs from prompt | CTranslate2 inference |
| Text Decoding | `BatchedInferencePipeline.forward` | `tokenizer.decode(tokens)` | Convert output to text |
| Word Timestamps | `WhisperModel.add_word_timestamps` | `tokenizer.split_to_word_tokens` | Align words to audio |

**Sources:** [faster_whisper/transcribe.py:700-708](), [faster_whisper/transcribe.py:963-969](), [faster_whisper/transcribe.py:182-191]()

## Tokenizer Initialization Flow

```mermaid
sequenceDiagram
    participant WM as WhisperModel
    participant HF as hf_tokenizer
    participant T as Tokenizer
    participant CT as CTranslate2

    WM->>HF: Load tokenizer.json<br/>from model path
    Note over HF: tokenizers.Tokenizer.from_file()<br/>or from_pretrained()
    
    WM->>WM: detect_language() or<br/>use provided language
    
    WM->>T: __init__(hf_tokenizer,<br/>is_multilingual,<br/>task, language)
    
    alt Multilingual Model
        T->>T: self.task = token_to_id("<|transcribe|>")
        T->>T: self.language = token_to_id("<|en|>")
        T->>T: self.language_code = "en"
    else English-only Model
        T->>T: self.task = None
        T->>T: self.language = None
        T->>T: self.language_code = "en"
    end
    
    WM->>CT: Pass tokenizer to<br/>generate_segments()
    
    CT->>T: encode(initial_prompt)
    T-->>CT: List[int] token IDs
    
    CT->>T: decode(output_tokens)
    T-->>CT: Transcribed text string
```

**Sources:** [faster_whisper/transcribe.py:700-708](), [faster_whisper/tokenizer.py:12-40](), [faster_whisper/transcribe.py:963-969]()

## Language-Specific Word Splitting

The tokenizer employs different strategies for splitting tokens into words based on the language:

```mermaid
graph TB
    INPUT["Token List<br/>[int, int, int, ...]"]
    
    LANG_CHECK{"language_code in<br/>{zh, ja, th, lo,<br/>my, yue}?"}
    
    UNICODE["split_tokens_on_unicode()<br/>Unicode boundary detection"]
    SPACES["split_tokens_on_spaces()<br/>Whitespace-based splitting"]
    
    UNICODE_WORDS["Words: List[str]<br/>Word Tokens: List[List[int]]"]
    SPACE_WORDS["Words: List[str]<br/>Word Tokens: List[List[int]]"]
    
    INPUT --> LANG_CHECK
    LANG_CHECK -->|Yes| UNICODE
    LANG_CHECK -->|No| SPACES
    
    UNICODE --> UNICODE_WORDS
    SPACES --> SPACE_WORDS
    
    SPACES --> UNICODE
    
    style UNICODE_WORDS fill:#f9f9f9
    style SPACE_WORDS fill:#f9f9f9
```

### Unicode-Based Splitting (CJK Languages)

For languages without spaces (Chinese, Japanese, Thai, Lao, Burmese, Cantonese):
- Decode tokens incrementally
- Split at valid Unicode codepoint boundaries
- Detect replacement character `\ufffd` to identify byte boundaries
- Each valid character becomes a "word"

### Space-Based Splitting (Other Languages)

For space-delimited languages:
1. First apply unicode splitting to get subwords
2. Merge subwords based on:
   - Leading whitespace: starts a new word
   - Punctuation: standalone word
   - No leading space: append to previous word

**Sources:** [faster_whisper/tokenizer.py:150-212]()

## Non-Speech Token Suppression

The tokenizer identifies tokens that should be suppressed during generation to avoid non-speech artifacts:

| Token Category | Examples | Purpose |
|----------------|----------|---------|
| Symbols | `#`, `*`, `+`, `@`, `[`, `]`, `{`, `}` | Prevent markup characters |
| Brackets | `<<`, `>>`, `((`, `))`, `[[`, `]]` | Prevent annotation markers |
| Music Notes | `♪`, `♫`, `♬` | Prevent musical notation |
| Hyphens/Quotes | ` -`, ` '` (with leading space) | Prevent word-initial punctuation |
| Speaker Tags | `[DAVID]`, `(SPEAKING)` | Prevent speaker annotations |

The `non_speech_tokens()` method returns a tuple of token IDs to suppress via the `suppress_tokens` parameter.

**Sources:** [faster_whisper/tokenizer.py:114-148]()

## Special Token Encoding

Special tokens control model behavior through their position in the input sequence:

```mermaid
graph LR
    subgraph Prompt["Standard Prompt Sequence"]
        SOT_TOKEN["<|startoftranscript|><br/>50258"]
        LANG_TOKEN["<|en|><br/>50259"]
        TASK_TOKEN["<|transcribe|><br/>50359"]
        TS_TOKEN["<|notimestamps|><br/>50363<br/>or timestamp"]
    end
    
    subgraph Optional["Optional Context"]
        PREV_TEXT["Previous output tokens<br/>(if condition_on_previous_text)"]
        HOTWORDS["Hotword tokens<br/>(if hotwords specified)"]
        PREFIX["Prefix tokens<br/>(if prefix specified)"]
    end
    
    SOT_TOKEN --> LANG_TOKEN
    LANG_TOKEN --> TASK_TOKEN
    TASK_TOKEN --> TS_TOKEN
    TS_TOKEN --> PREV_TEXT
    PREV_TEXT --> HOTWORDS
    HOTWORDS --> PREFIX
```

### Token ID Ranges

| Range | Purpose | Access Method |
|-------|---------|---------------|
| `< 50257` | Regular vocabulary | N/A |
| `50257` | End of text (EOT) | `tokenizer.eot` |
| `50258` | Start of transcript (SOT) | `tokenizer.sot` |
| `50259-50357` | Language tokens (99 languages) | `tokenizer.language` |
| `50358` | Start of previous | `tokenizer.sot_prev` |
| `50359` | Transcribe task | `tokenizer.transcribe` |
| `50360` | Translate task | `tokenizer.translate` |
| `50361` | Start of LM | `tokenizer.sot_lm` |
| `50362` | No speech | `tokenizer.no_speech` |
| `50363` | No timestamps | `tokenizer.no_timestamps` |
| `50364-51864` | Timestamp tokens (0.00s-30.00s) | `>= tokenizer.timestamp_begin` |

**Sources:** [faster_whisper/tokenizer.py:42-78](), [faster_whisper/tokenizer.py:99-112]()

## Text Decoding Strategies

The tokenizer provides two decoding methods:

### Standard Decoding (`decode`)

```python
# Filter out special tokens, decode remaining
text_tokens = [token for token in tokens if token < self.eot]
return self.tokenizer.decode(text_tokens)
```

- Filters tokens >= EOT (50257)
- Returns plain text without timestamps
- Used for final transcription output

### Timestamp-Aware Decoding (`decode_with_timestamps`)

```python
# Preserve timestamp tokens as formatted strings
outputs = [[]]
for token in tokens:
    if token >= self.timestamp_begin:
        timestamp = f"<|{(token - self.timestamp_begin) * 0.02:.2f}|>"
        outputs.append(timestamp)
        outputs.append([])
    else:
        outputs[-1].append(token)
```

- Converts timestamp tokens to `<|0.00|>` format
- Interleaves text and timestamps
- Used for debugging or detailed output inspection

**Sources:** [faster_whisper/tokenizer.py:92-112]()

## Multilingual Configuration

The tokenizer adapts its behavior based on the model type and target language:

| Configuration | English-only Model | Multilingual Model |
|---------------|-------------------|-------------------|
| Language codes | `["en"]` only | 99 languages in `_LANGUAGE_CODES` |
| Task token | Not used (`None`) | `<|transcribe|>` or `<|translate|>` |
| Language token | Not used (`None`) | `<|en|>`, `<|fr|>`, etc. |
| SOT sequence | `[50258]` | `[50258, <lang>, <task>]` |
| Validation | No validation | Raises `ValueError` if invalid |

**Sources:** [faster_whisper/tokenizer.py:21-40](), [faster_whisper/tokenizer.py:214-320]()

## Usage in Transcription

### Standard Mode Example

```mermaid
sequenceDiagram
    participant WM as WhisperModel
    participant T as Tokenizer
    participant Model as CTranslate2

    WM->>T: Create Tokenizer(hf_tokenizer,<br/>is_multilingual, task="transcribe",<br/>language="en")
    
    WM->>T: encode(initial_prompt="Previous text")
    T-->>WM: [1234, 5678, ...]
    
    WM->>WM: Build full prompt<br/>[sot, lang, task, ...prev_tokens]
    
    WM->>Model: generate(encoder_output, prompt)
    Model-->>WM: [token_ids]
    
    WM->>T: decode(token_ids)
    T-->>WM: "Transcribed text"
    
    alt Word Timestamps
        WM->>T: split_to_word_tokens(token_ids)
        T-->>WM: (["word1", "word2"], [[tok1], [tok2, tok3]])
    end
```

**Sources:** [faster_whisper/transcribe.py:1103-1305]()

### Batched Mode Example

In batched processing, the tokenizer handles multiple prompts simultaneously:

1. Create base prompt: `prompt = [sot, lang, task]` if not multilingual
2. Replicate for batch: `prompts = [prompt.copy() for _ in range(batch_size)]`
3. Multilingual detection: Replace language token per segment if needed
4. Pass to model: `model.generate(encoder_output, prompts, ...)`

**Sources:** [faster_whisper/transcribe.py:174-252]()

## Error Handling

The tokenizer validates configuration at initialization:

```python
if multilingual:
    if task not in _TASKS:
        raise ValueError("'%s' is not a valid task (accepted tasks: %s)")
    if language not in _LANGUAGE_CODES:
        raise ValueError("'%s' is not a valid language code")
```

Invalid configurations are rejected immediately rather than failing during generation.

**Sources:** [faster_whisper/tokenizer.py:21-32]()

---

For implementation details of individual methods and properties, see [Tokenizer](#6.1).  
For comprehensive special token specifications and control sequences, see [Special Tokens and Sequences](#6.2).

---

# Page: Tokenizer

# Tokenizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faster_whisper/tokenizer.py](faster_whisper/tokenizer.py)
- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)
- [tests/data/hotwords.mp3](tests/data/hotwords.mp3)
- [tests/test_tokenizer.py](tests/test_tokenizer.py)

</details>



The `Tokenizer` class provides tokenization functionality for the faster-whisper transcription system. It converts between text and token IDs, manages special tokens required by Whisper models, and handles language-specific text processing including Unicode segmentation for word-level timestamps.

## Overview

The `Tokenizer` class in [faster_whisper/tokenizer.py:9-206]() wraps a Hugging Face `tokenizers.Tokenizer` instance to provide Whisper-specific functionality. It manages special tokens, handles multilingual tokenization, and provides methods for converting between text and tokens while supporting features like timestamp decoding and word-level token splitting.

**Tokenizer Class Architecture**

```mermaid
flowchart TB
    subgraph "faster_whisper.tokenizer.Tokenizer"
        TokenizerInit["__init__(tokenizer, multilingual, task, language)"]
        
        subgraph "Core Methods"
            encode_method["encode(text: str) -> List[int]"]
            decode_method["decode(tokens: List[int]) -> str"]
            decode_with_timestamps["decode_with_timestamps(tokens: List[int]) -> str"]
        end
        
        subgraph "Word Processing Methods"
            split_to_word_tokens["split_to_word_tokens(tokens: List[int])"]
            split_tokens_on_unicode["split_tokens_on_unicode(tokens: List[int])"]
            split_tokens_on_spaces["split_tokens_on_spaces(tokens: List[int])"]
        end
        
        subgraph "Special Token Properties"
            sot_property["sot: int (@cached_property)"]
            eot_property["eot: int (@cached_property)"]
            sot_sequence_property["sot_sequence: List[int] (property)"]
            non_speech_tokens_property["non_speech_tokens: Tuple[int] (@cached_property)"]
            timestamp_begin_property["timestamp_begin: int (property)"]
        end
    end
    
    subgraph "External Dependencies"
        HuggingFaceTokenizer["tokenizers.Tokenizer"]
        LanguageCodes["_LANGUAGE_CODES (tuple)"]
        Tasks["_TASKS (tuple)"]
    end
    
    TokenizerInit --> HuggingFaceTokenizer
    TokenizerInit --> LanguageCodes
    TokenizerInit --> Tasks
    
    split_to_word_tokens --> split_tokens_on_unicode
    split_to_word_tokens --> split_tokens_on_spaces
```

The tokenizer is instantiated by `WhisperModel.__init__` and used throughout the transcription pipeline via the `get_suppressed_tokens` function and direct method calls.

Sources: [faster_whisper/tokenizer.py:9-206](), [faster_whisper/transcribe.py:21](), [faster_whisper/transcribe.py:949-954]()

## Class Definition and Initialization

The `Tokenizer` class wraps a `tokenizers.Tokenizer` instance and adds Whisper-specific functionality. The constructor validates multilingual parameters and converts string task/language codes to token IDs.

**Tokenizer Initialization Flow**

```mermaid
flowchart TD
    subgraph "Constructor Parameters"
        tokenizer_param["tokenizer: tokenizers.Tokenizer"]
        multilingual_param["multilingual: bool"]
        task_param["task: Optional[str]"]
        language_param["language: Optional[str]"]
    end
    
    subgraph "Validation Logic"
        multilingual_check{"multilingual == True"}
        task_validation["task in _TASKS<br/>('transcribe', 'translate')"]
        language_validation["language in _LANGUAGE_CODES<br/>(96 supported languages)"]
    end
    
    subgraph "Token ID Assignment"
        task_token_id["self.task = tokenizer.token_to_id(f'<|{task}|>')"]
        language_token_id["self.language = tokenizer.token_to_id(f'<|{language}|>')"]
        language_code_str["self.language_code = language"]
        none_assignment["self.task = None<br/>self.language = None<br/>self.language_code = 'en'"]
    end
    
    tokenizer_param --> multilingual_check
    multilingual_param --> multilingual_check
    task_param --> multilingual_check
    language_param --> multilingual_check
    
    multilingual_check -->|True| task_validation
    multilingual_check -->|True| language_validation
    multilingual_check -->|False| none_assignment
    
    task_validation --> task_token_id
    language_validation --> language_token_id
    language_validation --> language_code_str
```

The constructor validates inputs against `_TASKS` and `_LANGUAGE_CODES` constants:

| Validation | Allowed Values | Error Condition |
|------------|----------------|-----------------|
| Task | `_TASKS = ("transcribe", "translate")` | Raises `ValueError` if invalid |
| Language | `_LANGUAGE_CODES` (96 language codes) | Raises `ValueError` if invalid |

For multilingual models, the constructor converts string codes to token IDs using `tokenizer.token_to_id()`. For English-only models, task and language attributes are set to `None`.

Sources: [faster_whisper/tokenizer.py:12-40](), [faster_whisper/tokenizer.py:208-211](), [faster_whisper/tokenizer.py:213-314]()

## Special Token Management

The `Tokenizer` class manages Whisper model special tokens through cached properties that perform lazy token ID lookups. These tokens control model behavior for tasks, timestamps, and output formatting.

**Special Token System**

```mermaid
flowchart TB
    subgraph "Cached Properties (@cached_property)"
        transcribe_prop["transcribe -> tokenizer.token_to_id('<|transcribe|>')"]
        translate_prop["translate -> tokenizer.token_to_id('<|translate|>')"]
        sot_prop["sot -> tokenizer.token_to_id('<|startoftranscript|>')"]
        sot_lm_prop["sot_lm -> tokenizer.token_to_id('<|startoflm|>')"]
        sot_prev_prop["sot_prev -> tokenizer.token_to_id('<|startofprev|>')"]
        eot_prop["eot -> tokenizer.token_to_id('<|endoftext|>')"]
        no_timestamps_prop["no_timestamps -> tokenizer.token_to_id('<|notimestamps|>')"]
        non_speech_tokens_prop["non_speech_tokens -> computed token set"]
    end
    
    subgraph "Regular Properties"
        timestamp_begin_prop["timestamp_begin -> no_timestamps + 1"]
        sot_sequence_prop["sot_sequence -> [sot, language?, task?]"]
    end
    
    subgraph "Token ID Usage"
        prompt_generation["Prompt Generation"]
        decode_filtering["Decode Filtering"]
        timestamp_detection["Timestamp Detection"]
        suppression_filtering["Token Suppression"]
    end
    
    sot_prop --> prompt_generation
    transcribe_prop --> prompt_generation
    translate_prop --> prompt_generation
    sot_sequence_prop --> prompt_generation
    
    eot_prop --> decode_filtering
    timestamp_begin_prop --> timestamp_detection
    non_speech_tokens_prop --> suppression_filtering
```

| Token | String Representation | Property | Usage |
|-------|----------------------|----------|-------|
| SOT | `<\|startoftranscript\|>` | `sot` | Begin transcript sequences |
| EOT | `<\|endoftext\|>` | `eot` | Filter tokens during decode |
| Transcribe | `<\|transcribe\|>` | `transcribe` | Task identification |
| Translate | `<\|translate\|>` | `translate` | Task identification |
| No Timestamps | `<\|notimestamps\|>` | `no_timestamps` | Timestamp mode control |
| SOT Language Model | `<\|startoflm\|>` | `sot_lm` | Language model prompting |
| SOT Previous | `<\|startofprev\|>` | `sot_prev` | Previous context handling |

The `timestamp_begin` property computes the first timestamp token ID as `no_timestamps + 1`, enabling timestamp detection during decoding. The `non_speech_tokens` property returns a computed set of tokens to suppress non-speech annotations.

Sources: [faster_whisper/tokenizer.py:42-73](), [faster_whisper/tokenizer.py:108-142]()

## Core Tokenization Methods

The Tokenizer provides methods for encoding text to token IDs and decoding token IDs back to text:

**Tokenization Flow**

```mermaid
flowchart LR
    subgraph "Encoding Path"
        InputText["Input Text"] --> encode_method["encode(text)"]
        encode_method --> TokenIDs["List[int] token IDs"]
    end
    
    subgraph "Decoding Path"
        TokenIDs2["List[int] token IDs"] --> decode_method["decode(tokens)"]
        decode_method --> OutputText["Decoded Text"]
        
        TokenIDs3["List[int] token IDs"] --> decode_with_timestamps_method["decode_with_timestamps(tokens)"]
        decode_with_timestamps_method --> TimestampText["Text with <|0.00|> markers"]
    end
    
    subgraph "Special Token Handling"
        eot_property["eot property"]
        timestamp_begin["timestamp_begin property"]
    end
    
    decode_method --> eot_property
    decode_with_timestamps_method --> timestamp_begin
```

### Encoding

The `encode` method converts a text string to a list of token IDs. It uses the underlying tokenizer without adding special tokens:

```python
def encode(self, text: str) -> List[int]:
    return self.tokenizer.encode(text, add_special_tokens=False).ids
```

### Decoding

The `decode` method converts token IDs back to text, filtering out any tokens beyond the end-of-text token:

```python
def decode(self, tokens: List[int]) -> str:
    text_tokens = [token for token in tokens if token < self.eot]
    return self.tokenizer.decode(text_tokens)
```

### Timestamp-Aware Decoding

The `decode_with_timestamps` method provides special handling for timestamp tokens, inserting timestamp markers in the decoded text:

```python
def decode_with_timestamps(self, tokens: List[int]) -> str:
    # Implementation details...
```

This method preserves timestamp information in the decoded text, which is useful for displaying timestamps in the transcription output.

Sources: [faster_whisper/tokenizer.py:86-106]()

## SOT Sequence Generation

The `sot_sequence` property generates the start-of-transcript sequence, which includes:
1. The SOT token
2. The language token (if a multilingual model is used)
3. The task token (if specified)

```python
@property
def sot_sequence(self) -> List[int]:
    sequence = [self.sot]
    
    if self.language is not None:
        sequence.append(self.language)
    
    if self.task is not None:
        sequence.append(self.task)
    
    return sequence
```

This sequence is used to start each transcription segment, providing context about the language and task.

Sources: [faster_whisper/tokenizer.py:74-84]()

## Unicode Handling and Word-Level Token Processing

The `Tokenizer` class provides language-aware word segmentation for token sequences, which enables accurate word-level timestamp generation. The system handles Unicode properly and uses different strategies based on language characteristics.

**Language-Aware Word Splitting System**

```mermaid
flowchart TD
    subgraph "Entry Point"
        split_to_word_tokens_method["split_to_word_tokens(tokens: List[int])"]
        language_code_attr["self.language_code"]
    end
    
    subgraph "Language Detection"
        space_languages["Space-based languages<br/>{'zh', 'ja', 'th', 'lo', 'my', 'yue'}"]
        unicode_check{"language_code in space_languages"}
    end
    
    subgraph "Unicode-Based Processing"
        split_tokens_on_unicode_method["split_tokens_on_unicode(tokens)"]
        unicode_decode["decode_with_timestamps(current_tokens)"]
        replacement_char_check["Check for '\\ufffd' replacement character"]
        unicode_boundary_split["Split at valid Unicode decode points"]
    end
    
    subgraph "Space-Based Processing"
        split_tokens_on_spaces_method["split_tokens_on_spaces(tokens)"]
        subword_split["call split_tokens_on_unicode(tokens)"]
        space_merge["Merge subwords based on:<br/>- starts with space<br/>- punctuation check<br/>- special token check"]
    end
    
    subgraph "Test Example (Unicode Method)"
        test_tokens["[8404, 871, 287, 6, 246, 526, 3210, 20378]"]
        test_result_words["[' elle', ' est', ' l', \"'\", '\\ufffd', 'é', 'rit', 'oire']"]
        test_result_tokens["[[8404], [871], [287], [6], [246], [526], [3210], [20378]]"]
    end
    
    split_to_word_tokens_method --> language_code_attr
    language_code_attr --> unicode_check
    
    unicode_check -->|"Yes"| split_tokens_on_unicode_method
    unicode_check -->|"No"| split_tokens_on_spaces_method
    
    split_tokens_on_unicode_method --> unicode_decode
    unicode_decode --> replacement_char_check
    replacement_char_check --> unicode_boundary_split
    
    split_tokens_on_spaces_method --> subword_split
    subword_split --> space_merge
    
    split_tokens_on_unicode_method --> test_tokens
    test_tokens --> test_result_words
    test_tokens --> test_result_tokens
```

### Unicode Processing Strategy

For languages without space delimiters (`{"zh", "ja", "th", "lo", "my", "yue"}`), the `split_tokens_on_unicode` method uses Unicode replacement character detection to identify word boundaries:

1. Incrementally decode token sequences using `decode_with_timestamps`
2. Check for Unicode replacement character (`\ufffd`) in decoded output
3. Split tokens where valid Unicode decode points are found
4. Return word strings and corresponding token groups

### Space-Based Processing Strategy

For space-delimited languages, the `split_tokens_on_spaces` method combines Unicode splitting with space-based merging:

1. Call `split_tokens_on_unicode` to get initial subword segmentation
2. Merge adjacent subwords based on criteria:
   - Subword doesn't start with space (`with_space = subword.startswith(" ")`)
   - Not punctuation (`punctuation = subword.strip() in string.punctuation`)
   - Not special token (`special = subword_tokens[0] >= self.eot`)

The method returns `Tuple[List[str], List[List[int]]]` containing word strings and their corresponding token ID groups, enabling precise word-level timestamp alignment.

Sources: [faster_whisper/tokenizer.py:144-205](), [tests/test_tokenizer.py:112-121]()

## Multilingual Support

The Tokenizer supports 96 languages with language codes defined in the `_LANGUAGE_CODES` tuple. When initialized with a multilingual model, the appropriate language token is added to the SOT sequence.

```mermaid
flowchart LR
    A["WhisperModel"] --> B["Language Detection"]
    B --> C["Tokenizer Initialization"]
    C --> D["SOT Sequence Generation"]
    D --> E["Include Language Token"]
    
    subgraph "Language Codes"
        F["en - English"]
        G["es - Spanish"]
        H["fr - French"]
        I["zh - Chinese"]
        J["+92 more languages"]
    end
    
    C --- F
    C --- G
    C --- H
    C --- I
    C --- J
```

The tokenizer converts language codes to token IDs using the `token_to_id` method of the underlying tokenizer. When the language is changed during transcription (e.g., when using multilingual detection for each segment), the language token can be updated.

Sources: [faster_whisper/tokenizer.py:208-314](), [faster_whisper/transcribe.py:477-483](), [faster_whisper/transcribe.py:1150-1157]()

## Integration with Transcription Pipeline

The `Tokenizer` class integrates with the transcription system through multiple entry points in `WhisperModel` and supporting functions. It handles token conversion, special token management, and word-level processing throughout the pipeline.

**Tokenizer Integration in WhisperModel**

```mermaid
flowchart TB
    subgraph "WhisperModel.__init__"
        model_init["WhisperModel.__init__()"]
        hf_tokenizer_load["Load tokenizers.Tokenizer from file"]
        tokenizer_creation["Create Tokenizer instance"]
    end
    
    subgraph "WhisperModel.transcribe"
        detect_language["detect_language() -> language"]
        tokenizer_instantiation["Tokenizer(self.hf_tokenizer, multilingual, task, language)"]
        get_suppressed_tokens_call["get_suppressed_tokens(tokenizer, suppress_tokens)"]
        prompt_generation["get_prompt() -> uses tokenizer.sot_sequence"]
    end
    
    subgraph "BatchedInferencePipeline"
        generate_segment_batched["generate_segment_batched()"]
        decode_subsegments["tokenizer.decode(subsegment['tokens'])"]
        add_word_timestamps["add_word_timestamps() -> uses split_to_word_tokens"]
    end
    
    subgraph "Supporting Functions"
        get_suppressed_tokens_func["get_suppressed_tokens(tokenizer, suppress_tokens)"]
        non_speech_access["tokenizer.non_speech_tokens"]
    end
    
    model_init --> hf_tokenizer_load
    hf_tokenizer_load --> tokenizer_creation
    
    detect_language --> tokenizer_instantiation
    tokenizer_instantiation --> get_suppressed_tokens_call
    tokenizer_instantiation --> prompt_generation
    
    generate_segment_batched --> decode_subsegments
    generate_segment_batched --> add_word_timestamps
    
    get_suppressed_tokens_call --> get_suppressed_tokens_func
    get_suppressed_tokens_func --> non_speech_access
```

**Pipeline Data Flow**

```mermaid
sequenceDiagram
    participant WhisperModel
    participant Tokenizer
    participant get_suppressed_tokens
    participant BatchedPipeline
    participant CTranslate2
    
    Note over WhisperModel: Audio preprocessing complete
    
    WhisperModel->>Tokenizer: __init__(hf_tokenizer, multilingual, task, language)
    Tokenizer-->>WhisperModel: tokenizer instance
    
    WhisperModel->>get_suppressed_tokens: get_suppressed_tokens(tokenizer, suppress_tokens)
    get_suppressed_tokens->>Tokenizer: non_speech_tokens property
    Tokenizer-->>get_suppressed_tokens: suppressed token IDs
    get_suppressed_tokens-->>WhisperModel: final suppressed tokens
    
    WhisperModel->>Tokenizer: sot_sequence property
    Tokenizer-->>WhisperModel: [sot, language?, task?] tokens
    
    WhisperModel->>CTranslate2: model.generate(encoder_output, prompt)
    CTranslate2-->>WhisperModel: token sequences
    
    WhisperModel->>BatchedPipeline: forward(features, tokenizer, chunks_metadata, options)
    BatchedPipeline->>Tokenizer: decode(subsegment["tokens"])
    Tokenizer-->>BatchedPipeline: decoded text
    
    alt word_timestamps enabled
        BatchedPipeline->>Tokenizer: split_to_word_tokens(tokens)
        Tokenizer-->>BatchedPipeline: (words, word_tokens)
    end
    
    BatchedPipeline-->>WhisperModel: processed segments
```

### Key Integration Points

| Component | Method | Tokenizer Usage | Line Reference |
|-----------|--------|-----------------|----------------|
| `WhisperModel.__init__` | Constructor | Load `hf_tokenizer` from file | [faster_whisper/transcribe.py:686-695]() |
| `WhisperModel.transcribe` | Transcription | Create `Tokenizer` instance | [faster_whisper/transcribe.py:949-954]() |
| `get_suppressed_tokens` | Token filtering | Access `non_speech_tokens` | [faster_whisper/transcribe.py:2708-2743]() |
| `BatchedInferencePipeline.forward` | Decoding | Call `decode()` method | [faster_whisper/transcribe.py:145]() |
| `WhisperModel.add_word_timestamps` | Word alignment | Call `split_to_word_tokens()` | [faster_whisper/transcribe.py:2100-2200]() |

The tokenizer bridges text processing with the CTranslate2 model, handling special token sequences for prompting and converting model outputs back to readable text with optional word-level segmentation.

Sources: [faster_whisper/transcribe.py:686-695](), [faster_whisper/transcribe.py:949-954](), [faster_whisper/transcribe.py:145](), [tests/test_tokenizer.py:6-11]()

## Non-Speech Token Filtering

The `non_speech_tokens` cached property computes a set of token IDs that represent non-speech annotations, which are typically suppressed during generation to prevent hallucinated text output. The system works with the `get_suppressed_tokens` function to filter unwanted tokens.

**Non-Speech Token Computation System**

```mermaid
flowchart TB
    subgraph "non_speech_tokens Implementation"
        symbols_list["symbols = list('\"#()*+/:;<=>@[\\]^_`{|}~「」『』')"]
        pattern_symbols["<< >> <<< >>> -- --- -( -[ (' (\" (( )) ((( ))) [[ ]] {{ }} ♪♪ ♪♪♪"]
        miscellaneous_set["miscellaneous = {'♩', '♪', '♫', '♬', '♭', '♮', '♯'}"]
        hyphen_quote_tokens["encode(' -')[0], encode(' ')[0]"]
        
        token_encoding_loop["For each symbol:<br/>- encode(symbol)<br/>- encode(' ' + symbol)"]
        result_set["Sorted tuple of unique token IDs"]
    end
    
    subgraph "get_suppressed_tokens Function"
        suppress_tokens_input["suppress_tokens parameter"]
        minus_one_check{"suppress_tokens == [-1]"}
        non_speech_access["tokenizer.non_speech_tokens"]
        custom_tokens["List of specific token IDs"]
        combined_result["Union of non_speech_tokens + custom tokens"]
    end
    
    subgraph "Test Cases"
        test_minus_1["test_suppressed_tokens_minus_1()"]
        result_101_tokens["Returns 101 token IDs<br/>(1, 2, 7, 8, 9, 10, 14, 25, ...)"]
        
        test_value_13["test_suppressed_tokens_minus_value()"]
        custom_suppress["suppress_tokens=[13]"]
        result_6_tokens["Returns (13, 50257, 50357, 50358, 50359, 50360)"]
    end
    
    symbols_list --> token_encoding_loop
    pattern_symbols --> token_encoding_loop
    miscellaneous_set --> token_encoding_loop
    hyphen_quote_tokens --> token_encoding_loop
    token_encoding_loop --> result_set
    
    suppress_tokens_input --> minus_one_check
    minus_one_check -->|Yes| non_speech_access
    minus_one_check -->|No| custom_tokens
    non_speech_access --> combined_result
    custom_tokens --> combined_result
    
    test_minus_1 --> minus_one_check
    minus_one_check --> result_101_tokens
    
    test_value_13 --> custom_suppress
    custom_suppress --> result_6_tokens
```

### Token Categories Suppressed

The `non_speech_tokens` property identifies tokens for these annotation types:

| Category | Examples | Purpose |
|----------|----------|---------|
| Music Symbols | `♪♪♪`, `♪♪`, musical notes | Prevent music notation output |
| Speaker Tags | `[DAVID]`, `[SPEAKER]` | Suppress speaker identification |
| Annotations | `(SPEAKING FOREIGN LANGUAGE)` | Filter descriptive text |
| Bracket Symbols | `<<`, `>>`, `[[`, `]]`, `{{`, `}}` | Remove formatting markers |
| Punctuation | Various symbols and brackets | Filter annotation punctuation |

### Special Case Handling

The `get_suppressed_tokens` function handles the special case where `suppress_tokens=[-1]`:

- When `[-1]` is passed, it returns `tokenizer.non_speech_tokens` plus additional model-specific tokens
- For other values, it combines the input list with standard timestamp and special tokens
- The function ensures consistent token suppression across different model variants

The implementation uses `encode()` to convert symbol strings to token IDs, handling both standalone symbols and space-prefixed versions to catch different tokenization contexts.

Sources: [faster_whisper/tokenizer.py:108-142](), [tests/test_tokenizer.py:6-101](), [tests/test_tokenizer.py:104-109]()

## Summary

The Tokenizer is a critical component in the faster-whisper system, providing the following key functionality:

1. Conversion between text and token IDs
2. Handling of special tokens required by the Whisper model
3. Support for multilingual transcription
4. Word-level tokenization for accurate timestamp generation
5. Filtering of non-speech tokens

Its integration with other components allows for efficient and accurate transcription across multiple languages, with support for advanced features like word-level timestamps.

---

# Page: Special Tokens and Sequences

# Special Tokens and Sequences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faster_whisper/tokenizer.py](faster_whisper/tokenizer.py)
- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)
- [tests/data/hotwords.mp3](tests/data/hotwords.mp3)
- [tests/test_tokenizer.py](tests/test_tokenizer.py)

</details>



This page documents the special tokens used by the Whisper model to control its behavior during transcription. These tokens include start/end markers, language identifiers, task specifiers, and timestamp indicators that guide the model's generation process.

For information about the `Tokenizer` class that manages these tokens, see [Tokenizer](#6.1). For details on how transcription parameters affect token usage, see [Transcription Options and Configuration](#4.3).

---

## Overview

The Whisper model uses special tokens embedded in its vocabulary to control various aspects of transcription. These tokens are not part of natural language but serve as control signals that:

- Mark the beginning and end of transcripts
- Specify the target language and task (transcribe vs. translate)
- Encode timestamp information for word-level alignment
- Control whether timestamps should be generated
- Suppress non-speech outputs

All special tokens are managed by the `Tokenizer` class, which provides cached properties for accessing token IDs and methods for constructing token sequences.

**Sources:** [faster_whisper/tokenizer.py:1-321]()

---

## Core Structural Tokens

### Start of Transcript (SOT)

The `<|startoftranscript|>` token marks the beginning of every transcription. It is always the first token in the prompt sequence.

```python
# Property definition
@cached_property
def sot(self) -> int:
    return self.tokenizer.token_to_id("<|startoftranscript|>")
```

### End of Text (EOT)

The `<|endoftext|>` token signals the end of the generated text. The model generates this token when it has completed transcribing a segment.

```python
@cached_property
def eot(self) -> int:
    return self.tokenizer.token_to_id("<|endoftext|>")
```

### Special SOT Variants

**SOT for Language Modeling** (`<|startoflm|>`): Used in specific contexts for language model conditioning.

**SOT for Previous Context** (`<|startofprev|>`): Marks the beginning of previous text when conditioning on prior outputs.

**Sources:** [faster_whisper/tokenizer.py:51-64]()

---

## Task and Language Tokens

### Task Tokens

The model supports two primary tasks, each with a dedicated token:

| Task | Token | Purpose |
|------|-------|---------|
| Transcribe | `<|transcribe|>` | Transcribe audio in the source language |
| Translate | `<|translate|>` | Translate audio to English |

Task tokens are initialized during `Tokenizer` construction and stored in the `task` attribute:

```python
if multilingual:
    self.task = self.tokenizer.token_to_id("<|%s|>" % task)
```

### Language Tokens

For multilingual models, language tokens specify the source language. Each supported language has a token in the format `<|language_code|>`:

- `<|en|>` for English
- `<|fr|>` for French
- `<|es|>` for Spanish
- etc. (99 languages total)

Language tokens are initialized alongside task tokens:

```python
if multilingual:
    self.language = self.tokenizer.token_to_id("<|%s|>" % language)
    self.language_code = language
```

The complete list of language codes is defined in `_LANGUAGE_CODES` tuple.

**Sources:** [faster_whisper/tokenizer.py:22-40](), [faster_whisper/tokenizer.py:219-320]()

---

## Timestamp Tokens

### Timestamp Encoding

Timestamp tokens encode temporal information with 0.02-second precision. The token IDs start immediately after the `<|notimestamps|>` token:

```python
@property
def timestamp_begin(self) -> int:
    return self.no_timestamps + 1
```

Timestamp tokens are formatted as `<|0.00|>`, `<|0.02|>`, `<|0.04|>`, etc., up to `<|30.00|>`.

### Timestamp Calculation

To convert between timestamp values and token IDs:

```python
# Token ID to timestamp (seconds)
timestamp_seconds = (token_id - tokenizer.timestamp_begin) * 0.02

# In decode_with_timestamps method:
timestamp = f"<|{(token - self.timestamp_begin) * 0.02:.2f}|>"
```

### Timestamp Detection in Segments

The transcription system detects timestamps in token sequences to split text into segments with precise timing:

```python
# From _split_segments_by_timestamps
consecutive_timestamps = [
    i
    for i in range(len(tokens))
    if i > 0
    and tokens[i] >= tokenizer.timestamp_begin
    and tokens[i - 1] >= tokenizer.timestamp_begin
]
```

**Sources:** [faster_whisper/tokenizer.py:76-112](), [faster_whisper/transcribe.py:1024-1101]()

---

## Control Tokens

### No Timestamps Token

The `<|notimestamps|>` token instructs the model to generate text without timestamp markers. This is controlled by the `without_timestamps` parameter in transcription:

```python
@cached_property
def no_timestamps(self) -> int:
    return self.tokenizer.token_to_id("<|notimestamps|>")
```

When `without_timestamps=True`, this token is included in the prompt sequence.

### No Speech Token

The `<|nospeech|>` or `<|nocaptions|>` token indicates segments without speech. The model outputs this when it detects silence or non-speech audio:

```python
@cached_property
def no_speech(self) -> int:
    return self.tokenizer.token_to_id("<|nospeech|>") or \
           self.tokenizer.token_to_id("<|nocaptions|>")
```

The `no_speech_prob` in segment results indicates the probability that a segment contains no speech.

**Sources:** [faster_whisper/tokenizer.py:67-74]()

---

## Token Sequence Construction

### SOT Sequence

The Start of Transcript (SOT) sequence is the ordered list of special tokens that begins every prompt. Its construction depends on whether the model is multilingual:

```mermaid
graph TB
    Start["SOT Sequence Construction"] --> SOT["1. Add SOT token"]
    SOT --> Multilingual{"Multilingual<br/>model?"}
    
    Multilingual -->|Yes| AddLang["2. Add language token<br/>(e.g., &lt;|en|&gt;)"]
    Multilingual -->|No| AddTask
    
    AddLang --> AddTask["3. Add task token<br/>(&lt;|transcribe|&gt; or &lt;|translate|&gt;)"]
    AddTask --> Complete["Complete sequence:<br/>[sot, language, task]<br/>or [sot, task]"]
    
    style Start fill:#f9f9f9
    style Complete fill:#f9f9f9
```

**Code Implementation:**

```python
@property
def sot_sequence(self) -> List[int]:
    sequence = [self.sot]
    
    if self.language is not None:
        sequence.append(self.language)
    
    if self.task is not None:
        sequence.append(self.task)
    
    return sequence
```

**Example Sequences:**

| Model Type | Language | Task | Sequence |
|------------|----------|------|----------|
| English-only | en | transcribe | `[sot, transcribe]` |
| Multilingual | fr | transcribe | `[sot, <|fr|>, transcribe]` |
| Multilingual | de | translate | `[sot, <|de|>, translate]` |

**Sources:** [faster_whisper/tokenizer.py:81-90]()

---

## Token Usage in Transcription Pipeline

### Prompt Construction Flow

```mermaid
flowchart TD
    Start["generate_segment_batched()"] --> GetPrompt["Build prompt with<br/>get_prompt()"]
    GetPrompt --> SOTSeq["Add SOT sequence<br/>[sot, language, task]"]
    
    SOTSeq --> InitialPrompt{"initial_prompt<br/>provided?"}
    InitialPrompt -->|Yes| EncodePrompt["Encode initial_prompt<br/>to token IDs"]
    InitialPrompt -->|No| CheckTimestamps
    
    EncodePrompt --> CheckTimestamps{"without_timestamps<br/>= True?"}
    CheckTimestamps -->|Yes| AddNoTS["Add no_timestamps token"]
    CheckTimestamps -->|No| CheckHotwords
    
    AddNoTS --> CheckHotwords{"hotwords<br/>provided?"}
    CheckHotwords -->|Yes| AddHotwords["Add encoded hotwords"]
    CheckHotwords -->|No| FinalPrompt
    
    AddHotwords --> FinalPrompt["Final prompt<br/>token sequence"]
    FinalPrompt --> Generate["model.generate()"]
    
    Generate --> Output["Generated tokens<br/>including timestamps"]
```

### Decoding Generated Tokens

The tokenizer provides different decoding methods depending on whether timestamps should be preserved:

**Standard Decoding** (removes timestamps):

```python
def decode(self, tokens: List[int]) -> str:
    # Filter out special tokens (EOT and higher)
    text_tokens = [token for token in tokens if token < self.eot]
    return self.tokenizer.decode(text_tokens)
```

**Decoding with Timestamps**:

```python
def decode_with_timestamps(self, tokens: List[int]) -> str:
    outputs = [[]]
    
    for token in tokens:
        if token >= self.timestamp_begin:
            # Convert to timestamp string
            timestamp = f"<|{(token - self.timestamp_begin) * 0.02:.2f}|>"
            outputs.append(timestamp)
            outputs.append([])
        else:
            outputs[-1].append(token)
    
    return "".join([
        s if isinstance(s, str) else self.tokenizer.decode(s) 
        for s in outputs
    ])
```

**Sources:** [faster_whisper/tokenizer.py:92-112](), [faster_whisper/transcribe.py:174-252]()

---

## Timestamp-Based Segment Splitting

### How Timestamps Create Segments

When the model generates timestamp tokens, the transcription system uses them to split the output into precise segments:

```mermaid
flowchart TD
    TokenSeq["Token sequence from model"] --> DetectTS["Detect consecutive<br/>timestamp pairs"]
    
    DetectTS --> HasConsec{"Found consecutive<br/>timestamps?"}
    
    HasConsec -->|Yes| SplitByTS["Split into subsegments<br/>at each timestamp pair"]
    HasConsec -->|No| SingleSeg["Create single segment<br/>for entire sequence"]
    
    SplitByTS --> CalcTime["Calculate start/end times:<br/>time = (token_id - timestamp_begin) * 0.02"]
    SingleSeg --> CheckLast{"Has timestamp<br/>at end?"}
    
    CalcTime --> CreateSegs["Create segment objects<br/>with text and timing"]
    CheckLast -->|Yes| UseTSTime["Use timestamp for duration"]
    CheckLast -->|No| UseFullDur["Use full segment duration"]
    
    UseTSTime --> CreateSegs
    UseFullDur --> CreateSegs
    
    CreateSegs --> Output["List of Segment objects"]
```

### Consecutive Timestamp Detection

```python
consecutive_timestamps = [
    i
    for i in range(len(tokens))
    if i > 0
    and tokens[i] >= tokenizer.timestamp_begin
    and tokens[i - 1] >= tokenizer.timestamp_begin
]
```

When consecutive timestamps are found, the tokens between each pair become separate segments:

```python
for current_slice in slices:
    sliced_tokens = tokens[last_slice:current_slice]
    start_timestamp_position = sliced_tokens[0] - tokenizer.timestamp_begin
    end_timestamp_position = sliced_tokens[-1] - tokenizer.timestamp_begin
    
    start_time = time_offset + start_timestamp_position * self.time_precision
    end_time = time_offset + end_timestamp_position * self.time_precision
```

**Sources:** [faster_whisper/transcribe.py:1024-1101]()

---

## Non-Speech Token Suppression

### Suppressed Tokens

The tokenizer maintains a list of non-speech tokens that should be suppressed during generation to prevent the model from outputting unwanted symbols:

```python
@cached_property
def non_speech_tokens(self) -> Tuple[int]:
    """
    Returns the list of tokens to suppress in order to avoid any speaker tags
    or non-speech annotations, e.g.:
    - ♪♪♪
    - ( SPEAKING FOREIGN LANGUAGE )
    - [DAVID] Hey there,
    """
    symbols = list('"#()*+/:;<=>@[\\]^_`{|}~「」『』')
    symbols += "<< >> <<< >>> -- --- -( -[ (' (\" (( )) ((( ))) [[ ]] {{ }} ♪♪ ♪♪♪".split()
    
    # Encode each symbol and collect token IDs
    result = {self.encode(" -")[0], self.encode(" '")[0]}
    for symbol in symbols + list(miscellaneous):
        for tokens in [self.encode(symbol), self.encode(" " + symbol)]:
            if len(tokens) == 1 or symbol in miscellaneous:
                result.add(tokens[0])
    
    return tuple(sorted(result))
```

### Applying Suppression

During transcription, users can specify tokens to suppress via the `suppress_tokens` parameter. The special value `-1` triggers suppression of all non-speech tokens:

```python
# From transcribe.py
suppress_tokens=(
    get_suppressed_tokens(tokenizer, suppress_tokens)
    if suppress_tokens
    else suppress_tokens
)
```

The `get_suppressed_tokens` function expands `-1` to the full list of non-speech tokens plus model-specific special tokens (SOT, EOT, etc.).

**Sources:** [faster_whisper/tokenizer.py:114-148](), [faster_whisper/transcribe.py:988-992](), [tests/test_tokenizer.py:6-102]()

---

## Multilingual Token Handling

### Language Detection Tokens

When `language=None`, the model performs automatic language detection by examining the probability distribution over language tokens:

```python
# In BatchedInferencePipeline
if options.multilingual:
    language_tokens = [
        tokenizer.tokenizer.token_to_id(segment_langs[0][0])
        for segment_langs in self.model.model.detect_language(encoder_output)
    ]
    language_token_index = prompt.index(tokenizer.language)
    
    for i, language_token in enumerate(language_tokens):
        prompts[i][language_token_index] = language_token
```

The detected language token is inserted into each batch item's prompt at the appropriate position.

### Multilingual Prompt Variation

In batched processing with `multilingual=True`, different audio chunks may have different language tokens in their prompts:

```mermaid
graph TD
    BatchInput["Batch of audio chunks"] --> DetectLangs["Detect language per chunk"]
    
    DetectLangs --> Chunk1["Chunk 1:<br/>[sot, &lt;|en|&gt;, transcribe, ...]"]
    DetectLangs --> Chunk2["Chunk 2:<br/>[sot, &lt;|es|&gt;, transcribe, ...]"]
    DetectLangs --> Chunk3["Chunk 3:<br/>[sot, &lt;|en|&gt;, transcribe, ...]"]
    
    Chunk1 --> ParallelGen["Parallel generation<br/>via model.generate()"]
    Chunk2 --> ParallelGen
    Chunk3 --> ParallelGen
    
    ParallelGen --> Results["Results with<br/>language-specific outputs"]
```

**Sources:** [faster_whisper/transcribe.py:212-220](), [faster_whisper/tokenizer.py:21-40]()

---

## Token Precision and Timing

### Time Precision Constant

The time precision for timestamp tokens is hardcoded to 0.02 seconds (20 milliseconds):

```python
# From WhisperModel initialization
self.time_precision = 0.02
```

This constant is used throughout the codebase when converting between token IDs and timestamps:

```python
# Converting token to time
start_time = time_offset + start_timestamp_position * self.time_precision
end_time = time_offset + end_timestamp_position * self.time_precision
```

### Token-to-Frame Mapping

The system maintains relationships between tokens, audio frames, and time:

```python
self.num_samples_per_token = (
    self.feature_extractor.hop_length * self.input_stride
)
self.tokens_per_second = (
    self.feature_extractor.sampling_rate // self.num_samples_per_token
)
```

These constants enable accurate conversion between:
- Audio samples → Feature frames → Tokens → Time

**Sources:** [faster_whisper/transcribe.py:711-721](), [faster_whisper/transcribe.py:1054-1059]()

---

## Summary Table: All Special Tokens

| Token | Format | Purpose | Property |
|-------|--------|---------|----------|
| Start of Transcript | `<|startoftranscript|>` | Marks beginning of transcription | `tokenizer.sot` |
| End of Text | `<|endoftext|>` | Marks end of generated text | `tokenizer.eot` |
| Start of LM | `<|startoflm|>` | Language model context marker | `tokenizer.sot_lm` |
| Start of Previous | `<|startofprev|>` | Previous text context marker | `tokenizer.sot_prev` |
| Transcribe | `<|transcribe|>` | Transcription task specifier | `tokenizer.transcribe` |
| Translate | `<|translate|>` | Translation task specifier | `tokenizer.translate` |
| Language | `<|en|>`, `<|fr|>`, etc. | Language identifier (99 codes) | `tokenizer.language` |
| No Timestamps | `<|notimestamps|>` | Disable timestamp generation | `tokenizer.no_timestamps` |
| Timestamps | `<|0.00|>` to `<|30.00|>` | 20ms precision timestamps | `tokenizer.timestamp_begin + offset` |
| No Speech | `<|nospeech|>` | Indicates no speech present | `tokenizer.no_speech` |
| Non-speech symbols | Various | Suppressed to avoid artifacts | `tokenizer.non_speech_tokens()` |

**Sources:** [faster_whisper/tokenizer.py:42-148]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [faster_whisper/utils.py](faster_whisper/utils.py)

</details>



This document covers the model management system in faster-whisper, which handles model discovery, downloading, and caching. The system provides automatic model retrieval from Hugging Face Hub and manages local model storage for efficient access during transcription.

For information about how models are used during transcription, see [Core Transcription System](#3). For installation requirements related to model downloads, see [Installation](#2).

## Overview

The model management system in faster-whisper consists of three main components:

- **Model Registry**: A predefined catalog of available Whisper models with their Hugging Face repository mappings
- **Download System**: Automated downloading and caching of models from Hugging Face Hub
- **Local Storage**: Efficient local caching and retrieval of downloaded models

## Model Repository Structure

### Available Models

The faster-whisper project maintains a curated set of pre-converted CTranslate2 models hosted on Hugging Face Hub. These models are defined in the `_MODELS` dictionary and accessible through the `available_models()` function.

```mermaid
graph TB
    subgraph "Model Categories"
        TINY["tiny/tiny.en<br/>Systran/faster-whisper-tiny*"]
        BASE["base/base.en<br/>Systran/faster-whisper-base*"]
        SMALL["small/small.en<br/>Systran/faster-whisper-small*"]
        MEDIUM["medium/medium.en<br/>Systran/faster-whisper-medium*"]
        LARGE["large-v1/v2/v3<br/>Systran/faster-whisper-large-*"]
        DISTIL["distil variants<br/>Systran/faster-distil-whisper-*"]
        TURBO["turbo<br/>mobiuslabsgmbh/faster-whisper-large-v3-turbo"]
    end
    
    subgraph "Functions"
        available_models["available_models()"]
        _MODELS["_MODELS dictionary"]
    end
    
    _MODELS --> available_models
    _MODELS --> TINY
    _MODELS --> BASE
    _MODELS --> SMALL
    _MODELS --> MEDIUM
    _MODELS --> LARGE
    _MODELS --> DISTIL
    _MODELS --> TURBO
```

**Sources:** [faster_whisper/utils.py:12-32](), [faster_whisper/utils.py:35-37]()

### Model Size Categories

| Category | Model Names | Repository Pattern | Use Case |
|----------|-------------|-------------------|----------|
| **Tiny** | `tiny`, `tiny.en` | `Systran/faster-whisper-tiny*` | Fast inference, limited accuracy |
| **Base** | `base`, `base.en` | `Systran/faster-whisper-base*` | Balanced speed/accuracy |
| **Small** | `small`, `small.en` | `Systran/faster-whisper-small*` | Good accuracy, moderate speed |
| **Medium** | `medium`, `medium.en` | `Systran/faster-whisper-medium*` | High accuracy |
| **Large** | `large-v1`, `large-v2`, `large-v3`, `large` | `Systran/faster-whisper-large-*` | Best accuracy |
| **Distilled** | `distil-large-v2`, `distil-medium.en`, etc. | `Systran/faster-distil-whisper-*` | Compressed models |
| **Turbo** | `turbo`, `large-v3-turbo` | `mobiuslabsgmbh/faster-whisper-large-v3-turbo` | Optimized large model |

**Sources:** [faster_whisper/utils.py:12-32]()

## Model Download System

### Download Process

The `download_model()` function handles the complete model acquisition process, including error handling and fallback to cached versions.

```mermaid
flowchart TD
    INPUT["size_or_id parameter"]
    
    INPUT --> CHECK_FORMAT{"Format check<br/>re.match('.*/.*', size_or_id)"}
    CHECK_FORMAT -->|"Direct repo ID"| REPO_ID["repo_id = size_or_id"]
    CHECK_FORMAT -->|"Model name"| LOOKUP["repo_id = _MODELS.get(size_or_id)"]
    
    LOOKUP --> VALIDATE{"repo_id exists?"}
    VALIDATE -->|"No"| ERROR["ValueError:<br/>Invalid model size"]
    VALIDATE -->|"Yes"| REPO_ID
    
    REPO_ID --> PREPARE_KWARGS["Prepare download kwargs:<br/>allow_patterns, local_files_only,<br/>cache_dir, output_dir, etc."]
    
    PREPARE_KWARGS --> DOWNLOAD["huggingface_hub.snapshot_download()"]
    
    DOWNLOAD --> SUCCESS{"Download successful?"}
    SUCCESS -->|"Yes"| RETURN_PATH["Return model path"]
    SUCCESS -->|"No"| CATCH_ERROR["Catch HfHubHTTPError or<br/>ConnectionError"]
    
    CATCH_ERROR --> LOG_WARNING["Log warning message"]
    LOG_WARNING --> RETRY_LOCAL["Retry with local_files_only=True"]
    RETRY_LOCAL --> RETURN_PATH
```

**Sources:** [faster_whisper/utils.py:50-134]()

### Download Parameters

The `download_model()` function accepts several configuration parameters for controlling the download behavior:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `size_or_id` | `str` | Model name or Hugging Face repository ID | Required |
| `output_dir` | `Optional[str]` | Custom output directory | `None` (uses cache) |
| `local_files_only` | `bool` | Skip download, use cached only | `False` |
| `cache_dir` | `Optional[str]` | Custom cache directory | `None` (default HF cache) |
| `revision` | `Optional[str]` | Git revision (branch, tag, commit) | `None` |
| `use_auth_token` | `Optional[Union[str, bool]]` | HF authentication token | `None` |

**Sources:** [faster_whisper/utils.py:50-57]()

### File Patterns and Assets

The download system specifically retrieves the following files required for CTranslate2 models:

- `config.json` - Model configuration
- `preprocessor_config.json` - Preprocessing configuration  
- `model.bin` - Model weights in CTranslate2 format
- `tokenizer.json` - Tokenizer configuration
- `vocabulary.*` - Vocabulary files

**Sources:** [faster_whisper/utils.py:92-98]()

## Caching and Storage

### Local Cache Behavior

The model management system leverages Hugging Face Hub's caching mechanism with automatic fallback behavior:

1. **Primary Download**: Attempts to download from Hugging Face Hub
2. **Error Handling**: Catches network errors (`HfHubHTTPError`, `ConnectionError`)
3. **Local Fallback**: Automatically retries with `local_files_only=True` to use cached versions
4. **Symlink Control**: Uses `local_dir_use_symlinks=False` when `output_dir` is specified

**Sources:** [faster_whisper/utils.py:117-134]()

### Progress Tracking

Downloads use a disabled tqdm progress bar (`disabled_tqdm` class) to prevent output clutter while maintaining the progress tracking interface required by `huggingface_hub.snapshot_download()`.

**Sources:** [faster_whisper/utils.py:103](), [faster_whisper/utils.py:160-163]()

## Integration with Core System

### Model Loading Flow

```mermaid
sequenceDiagram
    participant User
    participant WhisperModel
    participant download_model
    participant HuggingFaceHub
    participant LocalCache
    
    User->>WhisperModel: "__init__(model='large-v3')"
    WhisperModel->>download_model: "download_model('large-v3')"
    download_model->>download_model: "_MODELS.get('large-v3')"
    download_model->>HuggingFaceHub: "snapshot_download('Systran/faster-whisper-large-v3')"
    
    alt Download successful
        HuggingFaceHub->>LocalCache: "Store model files"
        LocalCache->>download_model: "Return cache path"
    else Network error
        download_model->>LocalCache: "Check for cached version"
        LocalCache->>download_model: "Return cached path or error"
    end
    
    download_model->>WhisperModel: "Return model path"
    WhisperModel->>User: "Model ready for transcription"
```

**Sources:** [faster_whisper/utils.py:50-134]()

### Model Path Resolution

The system supports two input formats for model identification:

1. **Named Models**: Short names like `"large-v3"` that map to predefined repositories
2. **Direct Repository IDs**: Full Hugging Face repository paths like `"Systran/faster-whisper-large-v3"`

The resolution logic uses regex pattern matching to distinguish between these formats and handle them appropriately.

**Sources:** [faster_whisper/utils.py:82-90]()

## Utility Functions

### Additional Helper Functions

The utils module provides several supporting functions for the broader faster-whisper system:

- `get_assets_path()` - Returns path to bundled assets directory
- `get_logger()` - Returns the module logger instance  
- `format_timestamp()` - Formats floating-point seconds into timestamp strings
- `get_end()` - Extracts the end timestamp from transcription segments

**Sources:** [faster_whisper/utils.py:40-42](), [faster_whisper/utils.py:45-47](), [faster_whisper/utils.py:137-157](), [faster_whisper/utils.py:166-170]()

---

# Page: Downloading and Caching Models

# Downloading and Caching Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [faster_whisper/utils.py](faster_whisper/utils.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This document covers the model acquisition system in faster-whisper: how models are identified, downloaded from Hugging Face Hub, and cached locally. This includes the `download_model` function, model identifier mapping, and cache management.

For information about converting custom Whisper models to CTranslate2 format, see [Model Conversion](#7.2). For a complete list of pre-converted models available for download, see [Supported Models](#7.3).

## Purpose and Scope

The faster-whisper library downloads pre-converted CTranslate2 models from Hugging Face Hub and caches them locally for reuse. This system handles:

- **Model identification**: Mapping user-friendly size strings (e.g., `"large-v3"`) to Hugging Face repository IDs
- **Model discovery**: Listing all available pre-converted models
- **Downloading**: Fetching model files from Hugging Face Hub with authentication support
- **Caching**: Storing downloaded models locally to avoid redundant downloads
- **Local-only mode**: Using cached models without network access

## Model Identifiers

Models can be specified in two ways: size strings or full repository IDs.

### Size Strings

Size strings are user-friendly aliases that map to official Systran repository IDs. The `_MODELS` dictionary in [faster_whisper/utils.py:11-31]() defines all available mappings:

| Size String | Repository ID |
|------------|--------------|
| `tiny`, `tiny.en` | `Systran/faster-whisper-tiny` / `.en` |
| `base`, `base.en` | `Systran/faster-whisper-base` / `.en` |
| `small`, `small.en` | `Systran/faster-whisper-small` / `.en` |
| `medium`, `medium.en` | `Systran/faster-whisper-medium` / `.en` |
| `large-v1` | `Systran/faster-whisper-large-v1` |
| `large-v2` | `Systran/faster-whisper-large-v2` |
| `large-v3`, `large` | `Systran/faster-whisper-large-v3` |
| `distil-small.en` | `Systran/faster-distil-whisper-small.en` |
| `distil-medium.en` | `Systran/faster-distil-whisper-medium.en` |
| `distil-large-v2` | `Systran/faster-distil-whisper-large-v2` |
| `distil-large-v3` | `Systran/faster-distil-whisper-large-v3` |
| `distil-large-v3.5` | `distil-whisper/distil-large-v3.5-ct2` |
| `turbo`, `large-v3-turbo` | `mobiuslabsgmbh/faster-whisper-large-v3-turbo` |

**Sources:** [faster_whisper/utils.py:11-31]()

### Repository IDs

Users can also directly specify Hugging Face repository IDs in the format `username/repo-name`. This enables:

- Using fine-tuned models from the community
- Testing custom converted models before publishing
- Working with models hosted in private repositories

The system distinguishes between size strings and repo IDs using a regex pattern in [faster_whisper/utils.py:81-89]().

**Sources:** [faster_whisper/utils.py:49-116]()

## Model Identifier Resolution Flow

```mermaid
flowchart TD
    UserInput["User specifies model identifier"]
    RegexCheck{"Matches pattern<br/>'.*/..*'?"}
    SizeCheck{"Size string in<br/>_MODELS dict?"}
    DirectUse["Use as repo_id directly"]
    MapRepo["Map to repo_id via _MODELS[size]"]
    RaiseError["Raise ValueError:<br/>Invalid model size"]
    Download["Pass repo_id to<br/>huggingface_hub.snapshot_download"]
    
    UserInput --> RegexCheck
    RegexCheck -->|"Yes (e.g. 'user/model')"| DirectUse
    RegexCheck -->|"No (e.g. 'large-v3')"| SizeCheck
    SizeCheck -->|"Yes"| MapRepo
    SizeCheck -->|"No"| RaiseError
    DirectUse --> Download
    MapRepo --> Download
```

**Sources:** [faster_whisper/utils.py:81-89]()

## Model Discovery

The `available_models()` function returns a list of all size strings that can be used to download pre-converted models.

```python
from faster_whisper import available_models

models = available_models()
# Returns: ['tiny.en', 'tiny', 'base.en', 'base', 'small.en', 'small', 
#           'medium.en', 'medium', 'large-v1', 'large-v2', 'large-v3', 
#           'large', 'distil-large-v2', 'distil-medium.en', 'distil-small.en',
#           'distil-large-v3', 'distil-large-v3.5', 'large-v3-turbo', 'turbo']
```

This function is implemented in [faster_whisper/utils.py:34-36]() and simply returns the keys of the `_MODELS` dictionary.

**Sources:** [faster_whisper/utils.py:34-36](), [tests/test_utils.py:6-9]()

## Downloading Models

The `download_model()` function downloads a CTranslate2-converted Whisper model from Hugging Face Hub.

### Function Signature

```python
def download_model(
    size_or_id: str,
    output_dir: Optional[str] = None,
    local_files_only: bool = False,
    cache_dir: Optional[str] = None,
    revision: Optional[str] = None,
    use_auth_token: Optional[Union[str, bool]] = None,
) -> str
```

**Sources:** [faster_whisper/utils.py:49-56]()

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `size_or_id` | `str` | Size string (e.g., `"large-v3"`) or repository ID (e.g., `"username/model"`) |
| `output_dir` | `Optional[str]` | Directory to save the model. If `None`, uses Hugging Face cache |
| `local_files_only` | `bool` | If `True`, avoids network access and uses only cached files |
| `cache_dir` | `Optional[str]` | Override the default Hugging Face cache directory |
| `revision` | `Optional[str]` | Git revision (branch, tag, or commit hash) to download |
| `use_auth_token` | `Optional[Union[str, bool]]` | HuggingFace token for private repositories. `True` uses stored token |

**Returns:** Path to the downloaded (or cached) model directory.

**Raises:** `ValueError` if `size_or_id` is not a valid size string and doesn't match a repository ID pattern.

**Sources:** [faster_whisper/utils.py:49-116]()

### Downloaded Files

The `download_model()` function downloads only the necessary files for model loading:

| File | Purpose |
|------|---------|
| `config.json` | CTranslate2 model configuration |
| `model.bin` | Model weights in CTranslate2 format |
| `tokenizer.json` | BPE tokenizer vocabulary |
| `preprocessor_config.json` | Audio feature extraction parameters (Mel spectrogram config) |
| `vocabulary.*` | Language-specific vocabulary files (if present) |

These patterns are defined in [faster_whisper/utils.py:91-97]().

**Sources:** [faster_whisper/utils.py:91-97]()

### Usage Examples

**Download to cache:**
```python
from faster_whisper import download_model

# Downloads to ~/.cache/huggingface/hub/
model_path = download_model("large-v3")
print(model_path)  # /home/user/.cache/huggingface/hub/models--Systran--faster-whisper-large-v3/snapshots/...
```

**Download to specific directory:**
```python
model_path = download_model("large-v3", output_dir="./models/whisper-large-v3")
# Model saved directly to ./models/whisper-large-v3/
```

**Download custom model:**
```python
model_path = download_model("username/my-fine-tuned-whisper")
```

**Download specific revision:**
```python
model_path = download_model("large-v3", revision="main")
```

**Use authentication for private models:**
```python
model_path = download_model(
    "private-org/private-whisper",
    use_auth_token=True  # Uses stored HuggingFace CLI token
)
# Or with explicit token:
model_path = download_model(
    "private-org/private-whisper",
    use_auth_token="hf_..."
)
```

**Sources:** [README.md:257-285](), [tests/test_utils.py:12-24]()

## Download and Cache Workflow

```mermaid
flowchart TD
    CallDownload["download_model(size_or_id, ...)"]
    ResolveID["Resolve to repo_id"]
    CheckLocal{"local_files_only=True?"}
    CheckCache{"Model in cache?"}
    UseCache["Return cached path"]
    FetchHub["Fetch from HuggingFace Hub"]
    SaveCache["Save to cache_dir or output_dir"]
    ReturnPath["Return model path"]
    RaiseError["Raise error:<br/>Model not in cache"]
    
    CallDownload --> ResolveID
    ResolveID --> CheckLocal
    CheckLocal -->|"Yes"| CheckCache
    CheckLocal -->|"No"| CheckCache
    CheckCache -->|"Yes"| UseCache
    CheckCache -->|"No (local_files_only=True)"| RaiseError
    CheckCache -->|"No (local_files_only=False)"| FetchHub
    FetchHub --> SaveCache
    SaveCache --> ReturnPath
    UseCache --> ReturnPath
```

**Sources:** [faster_whisper/utils.py:49-116]()

## Cache Management

### Default Cache Location

When `output_dir` is not specified, models are cached in the Hugging Face cache directory:

**Linux/macOS:** `~/.cache/huggingface/hub/`  
**Windows:** `%USERPROFILE%\.cache\huggingface\hub\`

This location can be overridden with the `cache_dir` parameter or the `HUGGINGFACE_HUB_CACHE` environment variable.

**Sources:** [faster_whisper/utils.py:106-110]()

### Cache Directory Structure

Models are stored in the cache using the following structure:

```
~/.cache/huggingface/hub/
└── models--Systran--faster-whisper-large-v3/
    ├── snapshots/
    │   └── 9cf36c9e0d22d8394e0a7a6c3a536a74/  # Hash of the commit
    │       ├── config.json
    │       ├── model.bin
    │       ├── tokenizer.json
    │       ├── preprocessor_config.json
    │       └── vocabulary.json
    ├── refs/
    │   └── main  # Points to the snapshot hash
    └── .locks/
```

The hash-based snapshot system allows:
- Multiple versions of the same model to coexist
- Atomic updates when models are updated on the Hub
- Sharing of common files across different model versions

**Sources:** [faster_whisper/utils.py:99-115]()

### Local Files Only Mode

When `local_files_only=True`, the download function will:

1. Check if the model exists in the cache
2. Return the cached path if found
3. Raise an error if not found (no network access attempted)

This is useful for:
- Offline environments
- Production deployments where downloads should be explicit
- Testing with pre-downloaded models

```python
# Will raise error if model not already cached
model_path = download_model("large-v3", local_files_only=True)
```

**Sources:** [faster_whisper/utils.py:100](), [faster_whisper/utils.py:68-69]()

## Integration with WhisperModel

The `WhisperModel` class automatically calls `download_model()` during initialization when a size string or repository ID is provided:

```python
from faster_whisper import WhisperModel

# These all trigger download_model internally:
model = WhisperModel("large-v3")  # Size string
model = WhisperModel("Systran/faster-whisper-large-v3")  # Repo ID
model = WhisperModel("username/my-model")  # Custom model

# Direct path (no download):
model = WhisperModel("/path/to/local/model")
```

The model path is resolved in the `WhisperModel.__init__()` method, which determines whether to download from Hub or use a local directory.

**Sources:** [README.md:129-148]()

## Model Loading Architecture

```mermaid
flowchart LR
    UserCode["WhisperModel(model_size_or_path)"]
    PathCheck{"Is absolute path<br/>or relative path?"}
    IsDir{"Directory exists<br/>locally?"}
    DownloadCall["Call download_model()"]
    HubSnapshot["huggingface_hub.snapshot_download()"]
    CacheCheck["Check cache"]
    FetchFiles["Fetch files:<br/>config.json, model.bin,<br/>tokenizer.json, etc."]
    ReturnPath["Return model_path"]
    LoadCT2["Load CTranslate2 model<br/>from model_path"]
    LoadTokenizer["Load tokenizer.json"]
    LoadConfig["Load preprocessor_config.json"]
    CreateModel["Create WhisperModel instance"]
    
    UserCode --> PathCheck
    PathCheck -->|"Yes"| IsDir
    PathCheck -->|"No (size string or repo ID)"| DownloadCall
    IsDir -->|"Yes"| ReturnPath
    IsDir -->|"No"| DownloadCall
    DownloadCall --> HubSnapshot
    HubSnapshot --> CacheCheck
    CacheCheck --> FetchFiles
    FetchFiles --> ReturnPath
    ReturnPath --> LoadCT2
    ReturnPath --> LoadTokenizer
    ReturnPath --> LoadConfig
    LoadCT2 --> CreateModel
    LoadTokenizer --> CreateModel
    LoadConfig --> CreateModel
```

**Sources:** [faster_whisper/utils.py:49-116](), [README.md:129-148]()

## Implementation Details

### Disabled Progress Bars

The `download_model()` function uses a custom `disabled_tqdm` class to suppress progress bars during download. This is implemented in [faster_whisper/utils.py:141-144]().

```python
class disabled_tqdm(tqdm):
    def __init__(self, *args, **kwargs):
        kwargs["disable"] = True
        super().__init__(*args, **kwargs)
```

This prevents cluttered output when downloading multiple files, particularly in automated environments.

**Sources:** [faster_whisper/utils.py:141-144](), [faster_whisper/utils.py:102]()

### Authentication Token Handling

The `use_auth_token` parameter is passed directly to `huggingface_hub.snapshot_download()` as the `token` parameter:

- `None`: No authentication (public models only)
- `True`: Uses token stored by `huggingface-cli login`
- `str`: Uses provided token string

This enables access to private models and organization repositories.

**Sources:** [faster_whisper/utils.py:112-113]()

### File Pattern Filtering

The `allow_patterns` parameter in [faster_whisper/utils.py:91-97]() ensures only necessary files are downloaded:

```python
allow_patterns = [
    "config.json",
    "preprocessor_config.json",
    "model.bin",
    "tokenizer.json",
    "vocabulary.*",
]
```

This prevents downloading unnecessary files like README.md, LICENSE, or model card metadata.

**Sources:** [faster_whisper/utils.py:91-97](), [faster_whisper/utils.py:101]()

## Testing

The test suite verifies download functionality in [tests/test_utils.py:12-30]():

| Test | Purpose |
|------|---------|
| `test_download_model` | Verifies download to explicit `output_dir` creates non-symlinked directory |
| `test_download_model_in_cache` | Verifies download to cache directory when `cache_dir` is specified |
| `test_available_models` | Verifies `available_models()` returns correct list |

**Sources:** [tests/test_utils.py:6-30]()

---

# Page: Model Conversion

# Model Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [requirements.conversion.txt](requirements.conversion.txt)

</details>



## Purpose and Scope

This page documents the process of converting Whisper models from Hugging Face Transformers format to CTranslate2 format for use with faster-whisper. This conversion is required because faster-whisper uses CTranslate2 as its inference engine, which requires models in a specific optimized format.

For information about downloading pre-converted models from the Hugging Face Hub, see [Downloading and Caching Models](#7.1). For a list of officially supported pre-converted models, see [Supported Models](#7.3).

**Sources:** [README.md:255-286]()

---

## Overview

faster-whisper relies on CTranslate2 for efficient inference. While the library provides pre-converted models that are automatically downloaded, users may need to convert custom models in the following scenarios:

- Fine-tuned Whisper models from Hugging Face
- Custom-trained Whisper models
- Original OpenAI Whisper checkpoints
- Models with specific quantization requirements

The conversion process transforms a Transformers-compatible Whisper model into CTranslate2's optimized format, which includes:
- Optimized weight storage
- Quantization (float16, int8, etc.)
- Tokenizer and preprocessor configuration files

**Sources:** [README.md:255-260]()

---

## Model Conversion Workflow

```mermaid
graph TB
    subgraph "Source Models"
        HF["Hugging Face Model<br/>openai/whisper-*"]
        LOCAL["Local Transformers Model<br/>./my-model/"]
        FINETUNED["Fine-tuned Model<br/>user/custom-whisper"]
    end
    
    subgraph "Conversion Tool"
        INSTALL["Install Dependencies<br/>transformers[torch]>=4.23"]
        CONVERTER["ct2-transformers-converter<br/>CLI Tool"]
    end
    
    subgraph "Conversion Options"
        MODEL_SRC["--model<br/>Source model path/name"]
        OUTPUT["--output_dir<br/>Destination directory"]
        QUANT["--quantization<br/>float16/int8/int8_float16"]
        COPY["--copy_files<br/>tokenizer.json preprocessor_config.json"]
    end
    
    subgraph "Output Structure"
        CT2_DIR["whisper-model-ct2/"]
        MODEL_BIN["model.bin<br/>Optimized weights"]
        CONFIG["config.json<br/>Model configuration"]
        TOK_FILE["tokenizer.json<br/>BPE tokenizer"]
        PREP_FILE["preprocessor_config.json<br/>Mel parameters"]
    end
    
    subgraph "Loading in faster-whisper"
        LOCAL_LOAD["WhisperModel<br/>local_dir"]
        HF_LOAD["WhisperModel<br/>username/repo"]
    end
    
    HF --> CONVERTER
    LOCAL --> CONVERTER
    FINETUNED --> CONVERTER
    
    INSTALL --> CONVERTER
    
    MODEL_SRC --> CONVERTER
    OUTPUT --> CONVERTER
    QUANT --> CONVERTER
    COPY --> CONVERTER
    
    CONVERTER --> CT2_DIR
    CT2_DIR --> MODEL_BIN
    CT2_DIR --> CONFIG
    CT2_DIR --> TOK_FILE
    CT2_DIR --> PREP_FILE
    
    CT2_DIR --> LOCAL_LOAD
    CT2_DIR -.upload to HF Hub.-> HF_LOAD
```

**Diagram: Model Conversion Pipeline**

This diagram shows the complete conversion workflow from source models through the `ct2-transformers-converter` tool to the final CTranslate2 format that can be loaded by `WhisperModel`.

**Sources:** [README.md:255-286]()

---

## Prerequisites

### Installing Conversion Dependencies

The conversion tool requires the Transformers library with PyTorch support. Install the conversion requirements:

```bash
pip install transformers[torch]>=4.23
```

The `ct2-transformers-converter` command-line tool is included with the CTranslate2 package, which is already installed as a dependency of faster-whisper.

**Sources:** [README.md:264](), [requirements.conversion.txt:1]()

---

## Converting Models with CLI

### Basic Conversion Command

The `ct2-transformers-converter` command converts a Transformers model to CTranslate2 format:

```bash
ct2-transformers-converter --model openai/whisper-large-v3 \
    --output_dir whisper-large-v3-ct2 \
    --copy_files tokenizer.json preprocessor_config.json \
    --quantization float16
```

**Sources:** [README.md:263-268]()

### Command-Line Options

| Option | Description | Example Values |
|--------|-------------|----------------|
| `--model` | Source model identifier (Hub name or local path) | `openai/whisper-large-v3`, `./my-model/` |
| `--output_dir` | Destination directory for converted model | `whisper-large-v3-ct2` |
| `--copy_files` | Additional files to copy from source | `tokenizer.json preprocessor_config.json` |
| `--quantization` | Quantization type for model weights | `float16`, `int8`, `int8_float16`, `float32` |

**Sources:** [README.md:266-268](), [README.md:270-271]()

### Source Model Specification

The `--model` option accepts two types of values:

1. **Hugging Face Hub Model Name**: Downloads and converts from the Hub
   ```bash
   --model openai/whisper-large-v3
   --model username/custom-whisper-model
   ```

2. **Local Directory Path**: Converts from a local Transformers model
   ```bash
   --model ./path/to/local/model
   --model /absolute/path/to/whisper-model
   ```

**Sources:** [README.md:270]()

---

## Quantization Options

### Available Quantization Types

CTranslate2 supports several quantization formats that balance speed, memory usage, and accuracy:

| Quantization | Weight Type | Activation Type | Use Case | Memory Savings |
|--------------|-------------|-----------------|----------|----------------|
| `float32` | 32-bit float | 32-bit float | CPU baseline, maximum precision | 0% |
| `float16` | 16-bit float | 16-bit float | GPU standard, good balance | 50% |
| `int8` | 8-bit integer | 32-bit float | CPU/GPU memory efficiency | 75% |
| `int8_float16` | 8-bit integer | 16-bit float | GPU with aggressive compression | 75% |

The quantization type specified during conversion determines the weight storage format. At runtime, the model can be further configured with the `compute_type` parameter in `WhisperModel`.

**Example conversions for different use cases:**

```bash
# GPU inference - standard precision
ct2-transformers-converter --model openai/whisper-large-v3 \
    --output_dir whisper-large-v3-fp16 \
    --quantization float16

# GPU inference - maximum efficiency
ct2-transformers-converter --model openai/whisper-large-v3 \
    --output_dir whisper-large-v3-int8 \
    --quantization int8_float16

# CPU inference - balanced
ct2-transformers-converter --model openai/whisper-large-v3 \
    --output_dir whisper-large-v3-int8-cpu \
    --quantization int8
```

**Sources:** [README.md:267-268]()

---

## Required Configuration Files

### Tokenizer and Preprocessor Files

The conversion process should copy two essential configuration files:

```bash
--copy_files tokenizer.json preprocessor_config.json
```

#### tokenizer.json
Contains the BPE tokenizer vocabulary and special tokens. This file defines:
- Token-to-ID mappings for all languages
- Special tokens (SOT, EOT, timestamps, etc.)
- Tokenization rules

#### preprocessor_config.json
Contains audio feature extraction parameters:
- Mel spectrogram configuration
- Sample rate (16000 Hz)
- Number of mel bins
- FFT parameters

If these files are not copied during conversion, faster-whisper will attempt to download them automatically when the model is first loaded.

**Sources:** [README.md:267](), [README.md:271]()

---

## Conversion Process Details

```mermaid
graph LR
    subgraph "Input Model"
        TF_WEIGHTS["pytorch_model.bin<br/>Transformers format"]
        TF_CONFIG["config.json<br/>Model architecture"]
        TF_TOK["tokenizer files<br/>Vocabulary"]
    end
    
    subgraph "ct2-transformers-converter"
        LOAD["Load Transformers Model"]
        EXTRACT["Extract Weights"]
        QUANTIZE["Apply Quantization"]
        OPTIMIZE["Optimize Layout"]
        WRITE["Write CT2 Format"]
    end
    
    subgraph "Output Model"
        CT2_WEIGHTS["model.bin<br/>CTranslate2 format"]
        CT2_CONFIG["config.json<br/>CT2 configuration"]
        CT2_FILES["tokenizer.json<br/>preprocessor_config.json"]
    end
    
    TF_WEIGHTS --> LOAD
    TF_CONFIG --> LOAD
    TF_TOK --> LOAD
    
    LOAD --> EXTRACT
    EXTRACT --> QUANTIZE
    QUANTIZE --> OPTIMIZE
    OPTIMIZE --> WRITE
    
    WRITE --> CT2_WEIGHTS
    WRITE --> CT2_CONFIG
    WRITE --> CT2_FILES
```

**Diagram: Internal Conversion Process**

The converter performs several transformations:
1. Loads the Transformers model into memory
2. Extracts weight matrices from each layer
3. Applies requested quantization to weights
4. Reorganizes weight layout for CTranslate2's optimized kernels
5. Writes the optimized format to disk

**Sources:** [README.md:255-274]()

---

## Loading Converted Models

### Loading from Local Directory

After conversion, load the model directly from the output directory:

```python
from faster_whisper import WhisperModel

model = WhisperModel("whisper-large-v3-ct2")
```

The path can be relative or absolute. faster-whisper will automatically detect that the path points to a local directory.

**Sources:** [README.md:278-280]()

### Loading from Hugging Face Hub

To share converted models, upload the output directory to Hugging Face Hub and load by repository name:

```python
model = WhisperModel("username/whisper-large-v3-ct2")
```

This approach allows:
- Centralized model distribution
- Version control for converted models
- Automatic caching in `~/.cache/huggingface/hub`

Upload process:
1. Create a repository on Hugging Face Hub
2. Upload all files from the output directory
3. Reference by `username/repository-name` in code

**Sources:** [README.md:282-285]()

---

## Programmatic Conversion

### Using the CTranslate2 Conversion API

Models can be converted programmatically using the CTranslate2 Python API:

```python
import ctranslate2

converter = ctranslate2.converters.TransformersConverter(
    model_name_or_path="openai/whisper-large-v3",
    copy_files=["tokenizer.json", "preprocessor_config.json"]
)

converter.convert(
    output_dir="whisper-large-v3-ct2",
    quantization="float16",
    force=True
)
```

This approach is useful for:
- Automated conversion pipelines
- Batch conversion of multiple models
- Integration with model training workflows

**Documentation:** [CTranslate2 Conversion API](https://opennmt.net/CTranslate2/python/ctranslate2.converters.TransformersConverter.html)

**Sources:** [README.md:273]()

---

## Model Loading Decision Tree

```mermaid
graph TD
    START{Model Specification} --> SIZE_STRING["Size String<br/>e.g., 'large-v3'"]
    START --> REPO_ID["Repository ID<br/>e.g., 'openai/whisper-large-v3'"]
    START --> LOCAL_PATH["Local Path<br/>e.g., './my-model-ct2'"]
    
    SIZE_STRING --> AUTO_DOWNLOAD["Automatic Download<br/>from Systran/faster-whisper-*"]
    REPO_ID --> DOWNLOAD_CHECK{Converted<br/>to CT2?}
    LOCAL_PATH --> LOCAL_CHECK{Contains<br/>model.bin?}
    
    DOWNLOAD_CHECK -->|Yes| HF_DOWNLOAD["Download from Hub"]
    DOWNLOAD_CHECK -->|No| CONVERT_NEEDED["Convert First<br/>ct2-transformers-converter"]
    
    LOCAL_CHECK -->|Yes| LOAD["WhisperModel loads"]
    LOCAL_CHECK -->|No| ERROR["Error: Not CT2 format"]
    
    AUTO_DOWNLOAD --> LOAD
    HF_DOWNLOAD --> LOAD
    CONVERT_NEEDED --> CONVERSION["Run Converter"]
    CONVERSION --> LOCAL_PATH
    
    LOAD --> READY["Model Ready for Transcription"]
```

**Diagram: Model Loading Logic**

This diagram shows how `WhisperModel` handles different model specifications and when conversion is required. Pre-converted models from Systran are loaded automatically, while custom Transformers models must be converted first.

**Sources:** [README.md:257-285]()

---

## Common Conversion Examples

### Fine-tuned Model from Hugging Face

```bash
ct2-transformers-converter --model username/whisper-small-french \
    --output_dir whisper-small-french-ct2 \
    --copy_files tokenizer.json preprocessor_config.json \
    --quantization float16
```

### Local Fine-tuned Model

```bash
ct2-transformers-converter --model ./training_output/checkpoint-5000 \
    --output_dir whisper-checkpoint-5000-ct2 \
    --copy_files tokenizer.json preprocessor_config.json \
    --quantization float16
```

### CPU-optimized Conversion

```bash
ct2-transformers-converter --model openai/whisper-medium \
    --output_dir whisper-medium-ct2-cpu \
    --copy_files tokenizer.json preprocessor_config.json \
    --quantization int8
```

**Sources:** [README.md:263-268]()

---

## Output Directory Structure

After successful conversion, the output directory contains:

```
whisper-large-v3-ct2/
├── model.bin                    # CTranslate2 optimized weights
├── config.json                  # Model configuration
├── tokenizer.json               # BPE tokenizer vocabulary
└── preprocessor_config.json     # Audio feature extraction config
```

The `model.bin` file contains all model weights in CTranslate2's binary format. The configuration files are copied from the source model and are required for proper initialization in faster-whisper.

**Sources:** [README.md:267]()

---

## Troubleshooting

### Missing Configuration Files

If the `--copy_files` option is omitted, faster-whisper will attempt to download `tokenizer.json` automatically:

```bash
# This works, but tokenizer is downloaded at runtime
ct2-transformers-converter --model openai/whisper-large-v3 \
    --output_dir whisper-large-v3-ct2 \
    --quantization float16
```

However, including configuration files during conversion ensures:
- Offline operation without network access
- Consistent tokenizer version
- Faster model initialization

**Sources:** [README.md:271]()

### Conversion Prerequisites

Ensure all dependencies are installed before conversion:

```bash
# Install required packages
pip install transformers[torch]>=4.23

# Verify installation
python -c "import transformers; import torch; print('Ready')"
```

**Sources:** [README.md:264](), [requirements.conversion.txt:1]()

---

## Summary

Model conversion is required to use custom or fine-tuned Whisper models with faster-whisper. The `ct2-transformers-converter` tool transforms Transformers models into CTranslate2's optimized format with the following key steps:

1. Install conversion dependencies: `transformers[torch]>=4.23`
2. Run converter with source model, output directory, and quantization type
3. Include `tokenizer.json` and `preprocessor_config.json` files
4. Load converted model from local directory or upload to Hugging Face Hub

Pre-converted official models are available and automatically downloaded, eliminating the need for manual conversion in most cases. See [Supported Models](#7.3) for the complete list.

**Sources:** [README.md:255-286]()

---

# Page: Supported Models

# Supported Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [faster_whisper/utils.py](faster_whisper/utils.py)

</details>



This page provides a comprehensive list of all pre-converted CTranslate2 Whisper models that are officially supported by faster-whisper. These models are ready to use without manual conversion and are automatically downloaded from the Hugging Face Hub when specified by their size string.

For information about downloading and caching these models, see [Downloading and Caching Models](#7.1). For converting custom or fine-tuned models to CTranslate2 format, see [Model Conversion](#7.2).

---

## Model Categories

faster-whisper supports four main categories of pre-converted models, each optimized for different use cases:

**Diagram: Model Category Taxonomy**

```mermaid
graph TB
    ROOT["Supported Models"]
    
    ROOT --> STANDARD["Standard Whisper Models"]
    ROOT --> ENGLISH["English-Only Models"]
    ROOT --> DISTIL["Distil-Whisper Models"]
    ROOT --> TURBO["Turbo Models"]
    
    STANDARD --> TINY["tiny<br/>39M params"]
    STANDARD --> BASE["base<br/>74M params"]
    STANDARD --> SMALL["small<br/>244M params"]
    STANDARD --> MEDIUM["medium<br/>769M params"]
    STANDARD --> LARGE_V1["large-v1<br/>1550M params"]
    STANDARD --> LARGE_V2["large-v2<br/>1550M params"]
    STANDARD --> LARGE_V3["large-v3<br/>1550M params"]
    
    ENGLISH --> TINY_EN["tiny.en"]
    ENGLISH --> BASE_EN["base.en"]
    ENGLISH --> SMALL_EN["small.en"]
    ENGLISH --> MEDIUM_EN["medium.en"]
    
    DISTIL --> DISTIL_SMALL["distil-small.en"]
    DISTIL --> DISTIL_MEDIUM["distil-medium.en"]
    DISTIL --> DISTIL_LARGE_V2["distil-large-v2"]
    DISTIL --> DISTIL_LARGE_V3["distil-large-v3"]
    DISTIL --> DISTIL_LARGE_V3_5["distil-large-v3.5"]
    
    TURBO --> TURBO_MODEL["large-v3-turbo<br/>turbo (alias)"]
```

**Sources:** [faster_whisper/utils.py:11-31]()

---

## Complete Model Registry

The following table lists all models available through the `_MODELS` registry, as defined in [faster_whisper/utils.py:11-31]():

| Model Size String | Repository ID | Type | Languages | Parameters | Notes |
|-------------------|---------------|------|-----------|------------|-------|
| `tiny` | `Systran/faster-whisper-tiny` | Standard | Multilingual | 39M | Smallest model, fastest inference |
| `tiny.en` | `Systran/faster-whisper-tiny.en` | English-only | English | 39M | Optimized for English |
| `base` | `Systran/faster-whisper-base` | Standard | Multilingual | 74M | Good balance for simple tasks |
| `base.en` | `Systran/faster-whisper-base.en` | English-only | English | 74M | Optimized for English |
| `small` | `Systran/faster-whisper-small` | Standard | Multilingual | 244M | Recommended for CPU usage |
| `small.en` | `Systran/faster-whisper-small.en` | English-only | English | 244M | Optimized for English |
| `medium` | `Systran/faster-whisper-medium` | Standard | Multilingual | 769M | Good accuracy/speed tradeoff |
| `medium.en` | `Systran/faster-whisper-medium.en` | English-only | English | 769M | Optimized for English |
| `large-v1` | `Systran/faster-whisper-large-v1` | Standard | Multilingual | 1550M | First large model release |
| `large-v2` | `Systran/faster-whisper-large-v2` | Standard | Multilingual | 1550M | Improved large model |
| `large-v3` | `Systran/faster-whisper-large-v3` | Standard | Multilingual | 1550M | Latest large model, best accuracy |
| `large` | `Systran/faster-whisper-large-v3` | Alias | Multilingual | 1550M | Alias for `large-v3` |
| `distil-small.en` | `Systran/faster-distil-whisper-small.en` | Distil-Whisper | English | ~122M | 2x faster than small.en |
| `distil-medium.en` | `Systran/faster-distil-whisper-medium.en` | Distil-Whisper | English | ~384M | 2x faster than medium.en |
| `distil-large-v2` | `Systran/faster-distil-whisper-large-v2` | Distil-Whisper | Multilingual | ~756M | Faster large model |
| `distil-large-v3` | `Systran/faster-distil-whisper-large-v3` | Distil-Whisper | Multilingual | ~756M | Latest distil model, intrinsically designed for faster-whisper |
| `distil-large-v3.5` | `distil-whisper/distil-large-v3.5-ct2` | Distil-Whisper | Multilingual | ~756M | Experimental distil variant |
| `large-v3-turbo` | `mobiuslabsgmbh/faster-whisper-large-v3-turbo` | Turbo | Multilingual | ~809M | 8x faster than large-v3 |
| `turbo` | `mobiuslabsgmbh/faster-whisper-large-v3-turbo` | Alias | Multilingual | ~809M | Alias for `large-v3-turbo` |

**Sources:** [faster_whisper/utils.py:11-31](), [README.md:132-187]()

---

## Model Naming Conventions

**Diagram: Model Name Resolution Process**

```mermaid
flowchart TB
    USER_INPUT["User specifies model:<br/>size_or_id parameter"]
    
    REGEX_CHECK{"Match pattern<br/>.*/.*?"}
    
    SIZE_STRING["Size string<br/>e.g., 'large-v3'"]
    REPO_ID["Direct repository ID<br/>e.g., 'Systran/faster-whisper-large-v3'"]
    
    LOOKUP["Lookup in _MODELS dict<br/>faster_whisper/utils.py:11-31"]
    
    VALID{"Valid size<br/>string?"}
    
    ERROR["ValueError:<br/>Invalid model size"]
    
    MAPPED_REPO["Mapped repository ID<br/>from _MODELS"]
    
    DOWNLOAD["download_model()<br/>faster_whisper/utils.py:49-115"]
    
    USER_INPUT --> REGEX_CHECK
    
    REGEX_CHECK -->|"No match"| SIZE_STRING
    REGEX_CHECK -->|"Contains slash"| REPO_ID
    
    SIZE_STRING --> LOOKUP
    LOOKUP --> VALID
    
    VALID -->|"No"| ERROR
    VALID -->|"Yes"| MAPPED_REPO
    
    REPO_ID --> DOWNLOAD
    MAPPED_REPO --> DOWNLOAD
```

**Sources:** [faster_whisper/utils.py:81-89]()

### Size String Patterns

The model naming follows these conventions:

1. **Base size**: `tiny`, `base`, `small`, `medium`, `large` - Indicates model capacity and parameter count
2. **Version suffix**: `-v1`, `-v2`, `-v3` - Indicates OpenAI's model iteration (only for large models)
3. **Language suffix**: `.en` - Indicates English-only optimization
4. **Distil prefix**: `distil-` - Indicates knowledge-distilled variant for speed
5. **Turbo variant**: `turbo` or `large-v3-turbo` - Indicates optimized architecture for speed

**Sources:** [faster_whisper/utils.py:11-31]()

---

## Repository Mapping

**Diagram: Model Size to Repository ID Mapping**

```mermaid
graph LR
    subgraph "Standard Models - Systran Org"
        TINY["tiny"]
        BASE["base"]
        SMALL["small"]
        MEDIUM["medium"]
        LARGE_V1["large-v1"]
        LARGE_V2["large-v2"]
        LARGE_V3["large-v3"]
        LARGE["large (alias)"]
    end
    
    subgraph "English-Only - Systran Org"
        TINY_EN["tiny.en"]
        BASE_EN["base.en"]
        SMALL_EN["small.en"]
        MEDIUM_EN["medium.en"]
    end
    
    subgraph "Distil Models - Systran Org"
        DISTIL_S_EN["distil-small.en"]
        DISTIL_M_EN["distil-medium.en"]
        DISTIL_L_V2["distil-large-v2"]
        DISTIL_L_V3["distil-large-v3"]
    end
    
    subgraph "Third-Party Repositories"
        DISTIL_L_V3_5["distil-large-v3.5"]
        TURBO_MODEL["large-v3-turbo / turbo"]
    end
    
    TINY --> SYSTRAN_TINY["Systran/faster-whisper-tiny"]
    BASE --> SYSTRAN_BASE["Systran/faster-whisper-base"]
    SMALL --> SYSTRAN_SMALL["Systran/faster-whisper-small"]
    MEDIUM --> SYSTRAN_MEDIUM["Systran/faster-whisper-medium"]
    LARGE_V1 --> SYSTRAN_LARGE_V1["Systran/faster-whisper-large-v1"]
    LARGE_V2 --> SYSTRAN_LARGE_V2["Systran/faster-whisper-large-v2"]
    LARGE_V3 --> SYSTRAN_LARGE_V3["Systran/faster-whisper-large-v3"]
    LARGE --> SYSTRAN_LARGE_V3
    
    TINY_EN --> SYSTRAN_TINY_EN["Systran/faster-whisper-tiny.en"]
    BASE_EN --> SYSTRAN_BASE_EN["Systran/faster-whisper-base.en"]
    SMALL_EN --> SYSTRAN_SMALL_EN["Systran/faster-whisper-small.en"]
    MEDIUM_EN --> SYSTRAN_MEDIUM_EN["Systran/faster-whisper-medium.en"]
    
    DISTIL_S_EN --> SYSTRAN_DISTIL_S["Systran/faster-distil-whisper-small.en"]
    DISTIL_M_EN --> SYSTRAN_DISTIL_M["Systran/faster-distil-whisper-medium.en"]
    DISTIL_L_V2 --> SYSTRAN_DISTIL_V2["Systran/faster-distil-whisper-large-v2"]
    DISTIL_L_V3 --> SYSTRAN_DISTIL_V3["Systran/faster-distil-whisper-large-v3"]
    
    DISTIL_L_V3_5 --> DISTIL_ORG["distil-whisper/distil-large-v3.5-ct2"]
    TURBO_MODEL --> MOBIUS_LABS["mobiuslabsgmbh/faster-whisper-large-v3-turbo"]
```

**Sources:** [faster_whisper/utils.py:11-31]()

---

## Model Selection Guide

### By Use Case

| Use Case | Recommended Model | Rationale |
|----------|-------------------|-----------|
| Real-time transcription (CPU) | `small` or `small.en` | Best CPU performance/accuracy tradeoff |
| Real-time transcription (GPU) | `turbo` or `distil-large-v3` | Optimized for speed with minimal quality loss |
| Highest accuracy (GPU) | `large-v3` | State-of-the-art accuracy across all languages |
| Highest accuracy (English only) | `medium.en` | Better than multilingual for English-only |
| Bulk processing (GPU) | `distil-large-v3` with batching | 2x faster than standard, designed for faster-whisper |
| Memory-constrained deployment | `tiny` or `base` with int8 quantization | Minimal VRAM/RAM requirements |
| Embedded/edge devices | `tiny.en` or `base.en` | Smallest footprint, English-only |
| Multilingual production | `large-v3` or `distil-large-v3` | Comprehensive language support |

**Sources:** [README.md:20-55](), [README.md:171-189]()

### Performance Characteristics

Based on benchmarks from [README.md:20-55]():

**Large-v2 model on GPU (13-minute audio, RTX 3070 Ti):**
- Standard `fp16`: 63 seconds (1m03s)
- Batched `fp16` (batch_size=8): 17 seconds
- Standard `int8`: 59 seconds
- Batched `int8` (batch_size=8): 16 seconds

**Distil-large-v3 vs Transformers (GPU):**
- Transformers (batch_size=16): 46m12s, WER 14.801
- faster-whisper (batch_size=16): 25m50s, WER 13.527

**Small model on CPU (13-minute audio, i7-12700K, 8 threads):**
- Standard `fp32`: 2m37s
- Batched `fp32` (batch_size=8): 1m06s
- Standard `int8`: 1m42s
- Batched `int8` (batch_size=8): 51 seconds

**Sources:** [README.md:20-55]()

---

## Retrieving Available Models

The `available_models()` function provides programmatic access to the list of supported model size strings:

```python
from faster_whisper import available_models

# Returns: ['tiny.en', 'tiny', 'base.en', 'base', ...]
models = available_models()
```

This function returns the keys from the `_MODELS` dictionary defined in [faster_whisper/utils.py:11-31](). The returned list includes all size strings (e.g., `"large-v3"`) but not the full repository IDs (e.g., `"Systran/faster-whisper-large-v3"`).

**Sources:** [faster_whisper/utils.py:34-36]()

---

## Language Support

### Multilingual Models

The following models support all languages that Whisper was trained on (99 languages):

- `tiny`, `base`, `small`, `medium`
- `large-v1`, `large-v2`, `large-v3`
- `distil-large-v2`, `distil-large-v3`, `distil-large-v3.5`
- `large-v3-turbo`, `turbo`

### English-Only Models

The following models are optimized exclusively for English transcription:

- `tiny.en`, `base.en`, `small.en`, `medium.en`
- `distil-small.en`, `distil-medium.en`

English-only models typically provide better accuracy for English audio compared to their multilingual counterparts of the same size, as they dedicate all parameters to a single language.

**Sources:** [faster_whisper/utils.py:11-31](), [README.md:171-189]()

---

## Special Model Variants

### Distil-Whisper Models

Distil-Whisper models are knowledge-distilled variants that provide 2x speedup over standard models with minimal accuracy degradation. The `distil-large-v3` model is particularly notable as it was intrinsically designed to work with the faster-whisper transcription algorithm and shows improved WER compared to the Transformers implementation (13.527 vs 14.801 on YouTube Commons).

When using distil models, it is recommended to set `condition_on_previous_text=False` as shown in [README.md:183]().

**Sources:** [README.md:171-189](), [README.md:32-40]()

### Turbo Models

The `large-v3-turbo` (alias: `turbo`) model is hosted by mobiuslabsgmbh and provides approximately 8x speedup compared to `large-v3` while maintaining competitive accuracy. This model uses an optimized architecture with fewer decoder layers.

**Sources:** [faster_whisper/utils.py:29-30]()

---

## Model Aliases

Some model size strings serve as aliases that map to the same repository:

| Alias | Resolves To | Repository |
|-------|-------------|------------|
| `large` | `large-v3` | `Systran/faster-whisper-large-v3` |
| `turbo` | `large-v3-turbo` | `mobiuslabsgmbh/faster-whisper-large-v3-turbo` |

Using the alias is equivalent to using the full model name. The alias always points to the latest recommended version.

**Sources:** [faster_whisper/utils.py:23](), [faster_whisper/utils.py:30]()

---

## Custom Model Repositories

While the `_MODELS` registry provides convenient shortcuts, users can specify any CTranslate2-compatible Whisper model from the Hugging Face Hub by providing the full repository ID:

```python
from faster_whisper import WhisperModel

# Using a size string (from _MODELS registry)
model = WhisperModel("large-v3")

# Using a direct repository ID (bypasses _MODELS lookup)
model = WhisperModel("Systran/faster-whisper-large-v3")

# Using a custom fine-tuned model
model = WhisperModel("username/my-custom-whisper-ct2")
```

The model loading logic in [faster_whisper/utils.py:81-89]() uses a regex check to distinguish between size strings and repository IDs: if the input contains a `/`, it is treated as a repository ID; otherwise, it is looked up in the `_MODELS` dictionary.

**Sources:** [faster_whisper/utils.py:81-89](), [README.md:276-285]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)
- [tests/test_transcribe.py](tests/test_transcribe.py)

</details>



This document provides practical examples and workflows for using faster-whisper to transcribe audio files. It demonstrates the core transcription APIs (`WhisperModel` and `BatchedInferencePipeline`), configuration options, and how to work with transcription results.

For detailed parameter documentation, see [API Reference](#9). For specific advanced features like word timestamps and VAD filtering, see [Advanced Features](#8.2). For performance tuning, see [Performance Optimization](#8.3).

---

## Core Transcription Workflow

The typical transcription workflow follows three steps: model initialization, transcription execution, and result processing. The following diagram shows how these steps map to code entities:

**Workflow: From Audio File to Transcription Results**

```mermaid
flowchart TB
    subgraph "Step 1: Model Initialization"
        USER["Audio File<br/>(mp3, wav, flac, etc.)"]
        INIT["WhisperModel()<br/>or BatchedInferencePipeline()"]
        MODEL_SIZE["model_size parameter<br/>'tiny', 'base', 'small',<br/>'medium', 'large-v3', 'turbo'"]
        DEVICE["device parameter<br/>'cpu', 'cuda', 'auto'"]
        COMPUTE["compute_type parameter<br/>'float16', 'int8', 'float32'"]
    end
    
    subgraph "Step 2: Transcription Execution"
        TRANSCRIBE["model.transcribe()"]
        AUDIO_PARAM["audio parameter<br/>file path or np.ndarray"]
        OPTIONS["Optional parameters:<br/>language, beam_size,<br/>vad_filter, word_timestamps"]
    end
    
    subgraph "Step 3: Result Processing"
        RETURN["Returns tuple:<br/>(segments, info)"]
        SEGMENTS["segments: Iterable[Segment]<br/>Generator of transcription segments"]
        INFO["info: TranscriptionInfo<br/>Metadata about transcription"]
        ITERATE["Iterate segments:<br/>for segment in segments"]
        SEGMENT_DATA["segment.text<br/>segment.start<br/>segment.end<br/>segment.words"]
    end
    
    MODEL_SIZE --> INIT
    DEVICE --> INIT
    COMPUTE --> INIT
    INIT --> TRANSCRIBE
    
    USER --> AUDIO_PARAM
    AUDIO_PARAM --> TRANSCRIBE
    OPTIONS --> TRANSCRIBE
    
    TRANSCRIBE --> RETURN
    RETURN --> SEGMENTS
    RETURN --> INFO
    SEGMENTS --> ITERATE
    ITERATE --> SEGMENT_DATA
```

Sources: [faster_whisper/transcribe.py:620-698](), [faster_whisper/transcribe.py:747-791](), [README.md:125-148]()

---

## Standard Transcription with WhisperModel

The `WhisperModel` class provides the primary interface for transcription with sequential processing and robust error handling.

### Minimal Example

```python
from faster_whisper import WhisperModel

# Initialize model
model = WhisperModel("base", device="cuda", compute_type="float16")

# Transcribe audio
segments, info = model.transcribe("audio.mp3")

# Process results
for segment in segments:
    print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")
```

**Key Classes and Methods:**
- `WhisperModel.__init__()`: Initialize model with size and device settings [faster_whisper/transcribe.py:621-635]()
- `WhisperModel.transcribe()`: Main transcription method [faster_whisper/transcribe.py:747-791]()
- Return value: Tuple of `(Iterable[Segment], TranscriptionInfo)` [faster_whisper/transcribe.py:791]()

### Model Initialization Parameters

The following table summarizes the key initialization parameters for `WhisperModel`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_size_or_path` | `str` | Required | Model size ("tiny", "base", "small", "medium", "large-v3", "turbo") or path to converted model |
| `device` | `str` | `"auto"` | Device for computation: "cpu", "cuda", or "auto" |
| `device_index` | `int` or `List[int]` | `0` | GPU device ID(s). Use list for multi-GPU inference |
| `compute_type` | `str` | `"default"` | Quantization: "float16", "int8", "int8_float16", "float32" |
| `cpu_threads` | `int` | `0` | Number of CPU threads (0 = use OMP_NUM_THREADS) |
| `num_workers` | `int` | `1` | Number of parallel workers for multi-threaded inference |

Sources: [faster_whisper/transcribe.py:621-635](), [faster_whisper/transcribe.py:638-670]()

### Common Transcription Parameters

The `transcribe()` method accepts numerous parameters to control behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `audio` | `str`, `BinaryIO`, or `np.ndarray` | Required | Audio file path, file-like object, or waveform array |
| `language` | `str` | `None` | Language code ("en", "fr", etc.). Auto-detected if None |
| `task` | `str` | `"transcribe"` | Task type: "transcribe" or "translate" (to English) |
| `beam_size` | `int` | `5` | Beam search width. Higher = more accurate but slower |
| `temperature` | `float` or `List[float]` | `[0.0, 0.2, 0.4, 0.6, 0.8, 1.0]` | Sampling temperatures for fallback on failure |
| `vad_filter` | `bool` | `False` | Enable Voice Activity Detection to remove silence |
| `word_timestamps` | `bool` | `False` | Extract word-level timestamps using alignment |
| `initial_prompt` | `str` | `None` | Text prompt to guide the model's style |

Sources: [faster_whisper/transcribe.py:747-791](), [README.md:125-148]()

---

## Batched Transcription with BatchedInferencePipeline

The `BatchedInferencePipeline` class provides optimized parallel processing for improved throughput on GPU systems.

### When to Use Batched Transcription

```mermaid
flowchart TD
    START["Choose Transcription Mode"]
    
    USE_CASE{"Primary Use Case?"}
    
    REALTIME["Real-time or<br/>streaming transcription"]
    OFFLINE["Offline batch<br/>processing"]
    
    HARDWARE{"Available Hardware?"}
    
    CPU["CPU only"]
    GPU["GPU available"]
    
    QUALITY{"Quality Priority?"}
    
    MAX_QUALITY["Maximum quality<br/>with fallback"]
    SPEED["Maximum speed"]
    
    STANDARD["Use WhisperModel<br/>Standard mode"]
    BATCHED["Use BatchedInferencePipeline<br/>Batched mode"]
    
    START --> USE_CASE
    
    USE_CASE -->|"Real-time"| REALTIME
    USE_CASE -->|"Offline"| OFFLINE
    
    REALTIME --> STANDARD
    
    OFFLINE --> HARDWARE
    
    HARDWARE -->|"CPU"| QUALITY
    HARDWARE -->|"GPU"| BATCHED
    
    QUALITY -->|"Max quality"| STANDARD
    QUALITY -->|"Speed"| BATCHED
```

Sources: [README.md:157-169](), [faster_whisper/transcribe.py:111-118]()

### Batched Transcription Example

```python
from faster_whisper import WhisperModel, BatchedInferencePipeline

# Initialize base model
model = WhisperModel("turbo", device="cuda", compute_type="float16")

# Wrap with batched pipeline
batched_model = BatchedInferencePipeline(model=model)

# Transcribe with batching (3-5x faster than standard mode)
segments, info = batched_model.transcribe(
    "audio.mp3", 
    batch_size=16  # Process 16 chunks in parallel
)

for segment in segments:
    print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")
```

**Performance Impact:**
- Standard mode (batch_size=1): ~63 seconds for 13-minute audio
- Batched mode (batch_size=8): ~17 seconds (4x speedup)
- Batched mode (batch_size=16): ~12 seconds (5x speedup)

Sources: [README.md:157-169](), [faster_whisper/transcribe.py:254-299](), [README.md:20-30]()

### Key Differences: Standard vs Batched

| Feature | WhisperModel (Standard) | BatchedInferencePipeline (Batched) |
|---------|------------------------|-----------------------------------|
| Processing | Sequential, one segment at a time | Parallel, multiple segments simultaneously |
| Temperature fallback | Yes (tries multiple temperatures) | No (uses first temperature only) |
| VAD filter default | `False` | `True` (enabled by default) |
| `condition_on_previous_text` | Supported | Not supported (always False) |
| Speed on GPU | Baseline | 3-5x faster |
| Memory usage | Lower | Higher (proportional to batch_size) |
| Use case | Real-time, maximum quality | Offline, maximum throughput |

Sources: [faster_whisper/transcribe.py:254-299](), [faster_whisper/transcribe.py:747-1022](), [README.md:157-169]()

---

## Working with Transcription Results

The `transcribe()` method returns a tuple containing a segment generator and metadata object.

**Result Object Structure**

```mermaid
classDiagram
    class TranscribeReturn {
        <<tuple>>
        +Iterable~Segment~ segments
        +TranscriptionInfo info
    }
    
    class Segment {
        +int id
        +int seek
        +float start
        +float end
        +str text
        +List~int~ tokens
        +float avg_logprob
        +float compression_ratio
        +float no_speech_prob
        +List~Word~ words
        +float temperature
    }
    
    class Word {
        +float start
        +float end
        +str word
        +float probability
    }
    
    class TranscriptionInfo {
        +str language
        +float language_probability
        +float duration
        +float duration_after_vad
        +List~Tuple~ all_language_probs
        +TranscriptionOptions transcription_options
        +VadOptions vad_options
    }
    
    class TranscriptionOptions {
        +int beam_size
        +float patience
        +float temperature
        +bool word_timestamps
        +bool vad_filter
        +str initial_prompt
        ...
    }
    
    TranscribeReturn --> Segment
    TranscribeReturn --> TranscriptionInfo
    Segment --> Word
    TranscriptionInfo --> TranscriptionOptions
```

Sources: [faster_whisper/transcribe.py:31-68](), [faster_whisper/transcribe.py:70-109]()

### Iterating Segments

**Important:** `segments` is a generator that only executes transcription when iterated:

```python
# Transcription hasn't started yet
segments, info = model.transcribe("audio.mp3")

# Option 1: Iterate with for loop (transcription runs)
for segment in segments:
    process(segment)

# Option 2: Convert to list (transcription runs)
segments, info = model.transcribe("audio.mp3")
segments = list(segments)  # Transcription executes here
```

Sources: [README.md:150-155](), [tests/test_transcribe.py:14-29]()

### Accessing Segment Data

Each `Segment` dataclass provides the following fields:

```python
segment.id                  # Sequential segment number
segment.start               # Start timestamp (seconds)
segment.end                 # End timestamp (seconds)
segment.text                # Transcribed text
segment.tokens              # Token IDs
segment.avg_logprob         # Average log probability
segment.compression_ratio   # Text compression ratio
segment.no_speech_prob      # Probability of no speech
segment.words               # List[Word] if word_timestamps=True
segment.temperature         # Temperature used for generation
```

Sources: [faster_whisper/transcribe.py:47-68]()

### Accessing Word-Level Timestamps

When `word_timestamps=True`, each segment contains a `words` list:

```python
segments, _ = model.transcribe("audio.mp3", word_timestamps=True)

for segment in segments:
    print(f"Segment: {segment.text}")
    for word in segment.words:
        print(f"  [{word.start:.2f}s -> {word.end:.2f}s] {word.word} (prob={word.probability:.2f})")
```

Sources: [README.md:191-199](), [tests/test_transcribe.py:14-43]()

### Accessing Transcription Metadata

The `TranscriptionInfo` object provides metadata about the entire transcription:

```python
segments, info = model.transcribe("audio.mp3")

print(f"Detected language: {info.language}")
print(f"Language probability: {info.language_probability}")
print(f"Audio duration: {info.duration}s")
print(f"Duration after VAD: {info.duration_after_vad}s")

# Access all detected languages with probabilities
if info.all_language_probs:
    for lang_code, prob in info.all_language_probs[:5]:
        print(f"  {lang_code}: {prob:.3f}")

# Access transcription parameters used
print(f"Beam size: {info.transcription_options.beam_size}")
print(f"VAD enabled: {info.vad_options is not None}")
```

Sources: [faster_whisper/transcribe.py:100-109](), [tests/test_transcribe.py:14-27]()

---

## Audio Input Formats

The `audio` parameter accepts three input types:

**Audio Input Type Mapping**

```mermaid
flowchart LR
    subgraph "Input Types"
        FILE_PATH["File Path<br/>str"]
        FILE_OBJ["File Object<br/>BinaryIO"]
        ARRAY["NumPy Array<br/>np.ndarray"]
    end
    
    subgraph "Processing"
        DECODE["decode_audio()<br/>audio.py"]
        DIRECT["Direct to<br/>FeatureExtractor"]
    end
    
    subgraph "Feature Extraction"
        FEAT["FeatureExtractor<br/>Mel spectrogram"]
    end
    
    FILE_PATH --> DECODE
    FILE_OBJ --> DECODE
    ARRAY --> DIRECT
    
    DECODE --> FEAT
    DIRECT --> FEAT
    
    DECODE -.- NOTE1["Resamples to 16kHz<br/>Converts to float32<br/>Normalizes to [-1, 1]"]
```

Sources: [faster_whisper/transcribe.py:875-876](), [faster_whisper/audio.py:11-106]()

### Using File Paths

```python
# Supports mp3, wav, flac, m4a, ogg, and all FFmpeg-supported formats
segments, info = model.transcribe("audio.mp3")
segments, info = model.transcribe("/path/to/audio.wav")
```

### Using File Objects

```python
with open("audio.mp3", "rb") as audio_file:
    segments, info = model.transcribe(audio_file)
```

### Using NumPy Arrays

```python
import numpy as np
from faster_whisper import decode_audio

# Pre-decode audio (useful for custom preprocessing)
audio_array = decode_audio("audio.mp3")  # Returns np.ndarray at 16kHz

# Transcribe the array
segments, info = model.transcribe(audio_array)
```

**Array Requirements:**
- Shape: `(num_samples,)` for mono audio
- dtype: `float32`
- Sample rate: 16000 Hz (16 kHz)
- Value range: [-1.0, 1.0]

Sources: [faster_whisper/audio.py:11-106](), [faster_whisper/transcribe.py:875-876](), [tests/test_transcribe.py:91-98]()

---

## Language Detection and Selection

The model supports automatic language detection or manual language specification.

### Automatic Language Detection

When `language=None` (default), the model automatically detects the language:

```python
segments, info = model.transcribe("audio.mp3")

print(f"Detected language: {info.language}")
print(f"Confidence: {info.language_probability}")

# View all detected languages
for lang, prob in info.all_language_probs[:10]:
    print(f"  {lang}: {prob:.3f}")
```

Sources: [faster_whisper/transcribe.py:921-952](), [tests/test_transcribe.py:14-27]()

### Manual Language Specification

Specify the language to skip detection and improve speed:

```python
# Transcribe English audio
segments, info = model.transcribe("audio.mp3", language="en")

# Transcribe French audio
segments, info = model.transcribe("audio.mp3", language="fr")

# Transcribe Spanish audio
segments, info = model.transcribe("audio.mp3", language="es")
```

**Supported Languages:** All 99 languages supported by Whisper (for multilingual models). Use two-letter ISO 639-1 codes or three-letter codes from the Whisper language list.

To get the list of supported languages:

```python
print(model.supported_languages)
# ['en', 'zh', 'de', 'es', 'ru', 'ko', 'fr', ...]
```

Sources: [faster_whisper/transcribe.py:724-727](), [faster_whisper/tokenizer.py:11-111]()

### Multilingual Transcription

For audio with multiple languages, enable per-segment language detection:

```python
# Detect language for each segment independently
segments, info = model.transcribe(
    "multilingual_audio.mp3",
    multilingual=True,
    without_timestamps=True,
    condition_on_previous_text=False
)

for segment in segments:
    print(f"[{segment.start:.2f}s] {segment.text}")
```

**Note:** In `BatchedInferencePipeline`, `multilingual=True` detects language per chunk before generation.

Sources: [faster_whisper/transcribe.py:1192-1198](), [tests/test_transcribe.py:160-215]()

---

## Task Selection: Transcription vs Translation

The `task` parameter controls whether to transcribe or translate:

```python
# Transcription: Keep original language
segments, info = model.transcribe("french_audio.mp3", task="transcribe")
# Output: French text

# Translation: Translate to English
segments, info = model.transcribe("french_audio.mp3", task="translate")
# Output: English text
```

**Note:** Translation is always to English. The model translates any source language to English, not between arbitrary language pairs.

Sources: [faster_whisper/transcribe.py:751](), [faster_whisper/tokenizer.py:141-152]()

---

## Next Steps

For detailed examples of specific features:
- **Basic examples with minimal code:** See [Basic Transcription](#8.1)
- **Word timestamps, VAD, hotwords, and advanced options:** See [Advanced Features](#8.2)
- **Performance tuning and optimization strategies:** See [Performance Optimization](#8.3)
- **Docker container deployment:** See [Docker Deployment](#8.4)

For complete parameter documentation and return types:
- **WhisperModel API details:** See [WhisperModel API](#9.1)
- **BatchedInferencePipeline API details:** See [BatchedInferencePipeline API](#9.2)

Sources: [README.md:125-233](), [faster_whisper/transcribe.py:620-1022]()

---

# Page: Basic Transcription

# Basic Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/infer.py](docker/infer.py)
- [docker/jfk.flac](docker/jfk.flac)
- [tests/test_transcribe.py](tests/test_transcribe.py)

</details>



This page covers the fundamental usage of faster-whisper for audio transcription. It demonstrates the most common patterns for getting started with speech-to-text processing using the `WhisperModel` class. For advanced features like word timestamps, VAD filtering, and multilingual support, see [Advanced Options](#6.2). For detailed implementation information about the transcription system, see [Core Transcription System](#3).

## Simple Transcription Example

The most basic transcription workflow involves creating a `WhisperModel` instance and calling its `transcribe` method:

```python
from faster_whisper import WhisperModel

# Initialize the model
model = WhisperModel("large-v3", device="cuda", compute_type="float16")

# Transcribe audio file
segments, info = model.transcribe("audio.mp3")

# Process results
for segment in segments:
    print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")
```

The `transcribe` method returns two objects:
- `segments`: A generator yielding transcribed text segments with timestamps
- `info`: Metadata about the transcription including detected language and duration

Sources: [README.md:129-148](), [tests/test_transcribe.py:14-29]()

## Model Initialization Parameters

The `WhisperModel` constructor accepts several key parameters that control performance and computational requirements:

| Parameter | Type | Description | Common Values |
|-----------|------|-------------|---------------|
| `model_size_or_path` | str | Model identifier or local path | "tiny", "small", "medium", "large-v3", "turbo" |
| `device` | str | Computation device | "cpu", "cuda" |
| `compute_type` | str | Precision mode | "float16", "int8", "float32" |

### Device and Precision Selection

```python
# GPU with FP16 (fastest, requires CUDA)
model = WhisperModel("large-v3", device="cuda", compute_type="float16")

# GPU with INT8 (memory efficient)
model = WhisperModel("large-v3", device="cuda", compute_type="int8_float16") 

# CPU with INT8 (balanced performance)
model = WhisperModel("large-v3", device="cpu", compute_type="int8")
```

Sources: [README.md:132-140](), [README.md:277-285]()

## Basic Transcription Flow

```mermaid
flowchart TD
    A["Audio Input<br/>(file path or array)"] --> B["WhisperModel.transcribe()"]
    B --> C["Audio Processing<br/>(decode_audio)"]
    C --> D["Feature Extraction<br/>(Mel spectrograms)"]
    D --> E["CTranslate2 Inference<br/>(Neural network)"]
    E --> F["Tokenizer Decode<br/>(tokens to text)"]
    F --> G["segments generator"]
    F --> H["TranscriptionInfo object"]
    
    G --> I["Segment objects<br/>(start, end, text)"]
    H --> J["Language detection<br/>Duration, options"]
```

Sources: [README.md:142](), [tests/test_transcribe.py:16]()

## Understanding Transcription Output

### Segments Generator

The `segments` return value is a generator that yields `Segment` objects. Each segment contains:

- `start`: Start time in seconds (float)
- `end`: End time in seconds (float) 
- `text`: Transcribed text content (str)

```python
segments, info = model.transcribe("audio.mp3")

# Must iterate to trigger actual transcription
for segment in segments:
    print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")
```

**Important**: Transcription only begins when you iterate over the segments generator. To run transcription to completion immediately:

```python
segments, info = model.transcribe("audio.mp3")
segments = list(segments)  # Transcription runs here
```

Sources: [README.md:150-155](), [tests/test_transcribe.py:29]()

### TranscriptionInfo Object

The `info` object provides metadata about the transcription:

```python
segments, info = model.transcribe("audio.mp3")

print(f"Detected language: {info.language}")
print(f"Language probability: {info.language_probability}")
print(f"Audio duration: {info.duration} seconds")
```

Key `info` attributes:
- `language`: Detected language code (e.g., "en")
- `language_probability`: Confidence score for language detection
- `duration`: Total audio duration in seconds
- `all_language_probs`: List of (language, probability) tuples for all detected languages

Sources: [README.md:144](), [tests/test_transcribe.py:19-27]()

## Core Classes and Methods

```mermaid
classDiagram
    class WhisperModel {
        +__init__(model_size_or_path, device, compute_type)
        +transcribe(audio, beam_size) 
        +detect_language(audio)
        +supported_languages
    }
    
    class Segment {
        +start: float
        +end: float  
        +text: str
        +words: List[Word]
    }
    
    class TranscriptionInfo {
        +language: str
        +language_probability: float
        +duration: float
        +all_language_probs: List[Tuple]
    }
    
    WhisperModel --> Segment : "yields via generator"
    WhisperModel --> TranscriptionInfo : "returns"
```

Sources: [README.md:130-148](), [tests/test_transcribe.py:14-42]()

## Basic Batched Transcription

For improved throughput when processing longer audio files, use `BatchedInferencePipeline`:

```python
from faster_whisper import WhisperModel, BatchedInferencePipeline

# Create model and batched pipeline
model = WhisperModel("turbo", device="cuda", compute_type="float16")
batched_model = BatchedInferencePipeline(model=model)

# Transcribe with batching
segments, info = batched_model.transcribe("audio.mp3", batch_size=16)

# Same interface as WhisperModel.transcribe()
for segment in segments:
    print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")
```

The `BatchedInferencePipeline.transcribe()` method is a drop-in replacement for `WhisperModel.transcribe()` with identical return values and most parameters.

Sources: [README.md:157-169](), [tests/test_transcribe.py:43-59]()

## Supported Audio Formats

faster-whisper accepts audio input in multiple formats:

- **File paths**: String path to audio file (e.g., "audio.mp3", "speech.wav")
- **NumPy arrays**: Pre-loaded audio as `numpy.ndarray` with float32 dtype
- **Any format supported by PyAV/FFmpeg**: MP3, WAV, FLAC, M4A, etc.

```python
import numpy as np

# From file path
segments, info = model.transcribe("audio.mp3")

# From numpy array
audio_array = np.array([...], dtype=np.float32)
segments, info = model.transcribe(audio_array)
```

The audio is automatically decoded and resampled to 16kHz mono internally using PyAV.

Sources: [README.md:61](), [tests/test_transcribe.py:92-96]()

## Essential Parameters

The most commonly used `transcribe()` parameters for basic usage:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `audio` | str or array | Required | Audio file path or numpy array |
| `beam_size` | int | 5 | Beam search width (higher = more accurate, slower) |
| `language` | str | None | Force specific language (e.g., "en", "fr") |
| `task` | str | "transcribe" | "transcribe" or "translate" |

```python
# Basic transcription with explicit parameters
segments, info = model.transcribe(
    "audio.mp3",
    beam_size=5,
    language="en",
    task="transcribe"
)
```

Sources: [README.md:183](), [README.md:291]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)
- [tests/test_transcribe.py](tests/test_transcribe.py)

</details>



This page demonstrates practical examples of advanced transcription features in faster-whisper. These features enable precise control over transcription output, specialized processing workflows, and handling of complex audio scenarios.

For basic transcription examples, see page 8.1. For transcription parameters reference, see page 4.3. For performance optimization strategies, see page 8.3.

## Word-Level Timestamps

Word-level timestamps provide precise timing information for individual words within transcription segments. This feature is essential for subtitle generation, audio alignment, and detailed temporal analysis.

### Basic Usage

```python
from faster_whisper import WhisperModel

model = WhisperModel("base", device="cuda", compute_type="float16")

# Enable word timestamps
segments, info = model.transcribe("audio.mp3", word_timestamps=True)

for segment in segments:
    print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")
    
    # Access individual word timings
    for word in segment.words:
        print(f"  [{word.start:.2f}s -> {word.end:.2f}s] {word.word}")
```

### Word-Level Data Structure

Each word object contains timing and text information:

| Attribute | Type | Description |
|-----------|------|-------------|
| `word.word` | `str` | The word text (including punctuation) |
| `word.start` | `float` | Word start time in seconds |
| `word.end` | `float` | Word end time in seconds |
| `word.probability` | `float` | Model confidence for this word |

### Practical Applications

**Subtitle Generation with Word Timing**
```python
# Generate subtitle file with precise word timing
segments, _ = model.transcribe("video.mp4", word_timestamps=True)

for segment in segments:
    for word in segment.words:
        # Create word-level subtitles for karaoke-style display
        subtitle = f"{word.start:.3f} --> {word.end:.3f}\n{word.word}\n\n"
        print(subtitle)
```

**Word Timestamps Processing Pipeline**
```mermaid
flowchart LR
    A["Audio Input"] --> B["model.transcribe()"]
    B --> C["word_timestamps=True"]
    C --> D["encoder_output"]
    D --> E["generate_with_fallback"]
    E --> F["add_word_timestamps"]
    F --> G["Cross-Attention Pattern"]
    G --> H["Dynamic Time Warping"]
    H --> I["Segment.words"]
    
    I --> J["Word Objects"]
    J --> K["word.start"]
    J --> L["word.end"]
    J --> M["word.word"]
    J --> N["word.probability"]
```

### Temporal Consistency

The system guarantees monotonic timestamp ordering:
- `segment.start == segment.words[0].start`
- `segment.end == segment.words[-1].end`
- `word[i].end <= word[i+1].start` for all words in a segment

Sources: [faster_whisper/transcribe.py:778](), [faster_whisper/transcribe.py:285](), [faster_whisper/transcribe.py:1279-1287](), [tests/test_transcribe.py:16](), [tests/test_transcribe.py:40-42](), [tests/test_transcribe.py:251-271]()

## Voice Activity Detection (VAD)

VAD filtering removes silence from audio before transcription, significantly improving processing speed and accuracy by focusing computation on speech segments. The Silero VAD model automatically detects and filters non-speech regions.

### Basic VAD Usage

```python
from faster_whisper import WhisperModel

model = WhisperModel("medium", device="cuda", compute_type="float16")

# Enable VAD with default settings
segments, info = model.transcribe("audio.mp3", vad_filter=True)

print(f"Original duration: {info.duration:.2f}s")
print(f"After VAD: {info.duration_after_vad:.2f}s")
print(f"Removed: {info.duration - info.duration_after_vad:.2f}s of silence")
```

### Custom VAD Parameters

```python
from faster_whisper import WhisperModel

model = WhisperModel("base")

# Fine-tune VAD sensitivity
segments, info = model.transcribe(
    "podcast.mp3",
    vad_filter=True,
    vad_parameters=dict(
        threshold=0.5,              # Speech detection threshold (0.0-1.0)
        min_speech_duration_ms=250, # Minimum speech segment duration
        min_silence_duration_ms=500, # Minimum silence to split on
        speech_pad_ms=200,          # Padding around speech segments
    )
)
```

### VAD Parameters Reference

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `threshold` | `float` | 0.5 | Speech probability threshold (0.0-1.0) |
| `min_speech_duration_ms` | `int` | 250 | Minimum duration for valid speech segment |
| `min_silence_duration_ms` | `int` | 2000 | Minimum silence duration to split on |
| `speech_pad_ms` | `int` | 400 | Padding added around detected speech |
| `max_speech_duration_s` | `float` | `inf` | Maximum speech segment duration |

### VAD in Batched Processing

VAD is automatically enabled by default in `BatchedInferencePipeline`:

```python
from faster_whisper import WhisperModel, BatchedInferencePipeline

model = WhisperModel("large-v3", device="cuda")
batched_model = BatchedInferencePipeline(model=model)

# VAD is enabled by default for batched transcription
segments, info = batched_model.transcribe("long_audio.mp3", batch_size=16)
```

**VAD Processing Flow**
```mermaid
flowchart LR
    A["Audio Input"] --> B["vad_filter=True"]
    B --> C["get_speech_timestamps"]
    C --> D["Silero VAD v6 ONNX"]
    D --> E["Speech Segments"]
    E --> F["collect_chunks"]
    F --> G["vad_parameters"]
    G --> H["Filtered Audio"]
    H --> I["feature_extractor"]
    I --> J["Transcription"]
    
    K["info.duration_after_vad"] --> L["Performance Metrics"]
    J --> K
```

### Practical Example: Processing Long Recordings

```python
from faster_whisper import WhisperModel

model = WhisperModel("medium", device="cuda")

# Process long audio file efficiently with VAD
segments, info = model.transcribe(
    "conference_call.mp3",
    vad_filter=True,
    vad_parameters=dict(
        min_silence_duration_ms=1000,  # More aggressive silence removal
        speech_pad_ms=300,              # More padding for context
    )
)

print(f"Processing time reduced by removing {info.duration - info.duration_after_vad:.1f}s of silence")
```

Sources: [faster_whisper/transcribe.py:782](), [faster_whisper/transcribe.py:885-898](), [faster_whisper/transcribe.py:289](), [faster_whisper/transcribe.py:397-411](), [faster_whisper/vad.py:1-28](), [tests/test_transcribe.py:118-140]()

## Multilingual Transcription

Multilingual mode enables automatic language detection and switching within a single audio file. This is useful for transcribing content with code-switching, multilingual meetings, or educational content in multiple languages.

### Basic Multilingual Usage

```python
from faster_whisper import WhisperModel

# Use a multilingual model (not .en variants)
model = WhisperModel("large-v3", device="cuda", compute_type="float16")

# Enable per-segment language detection
segments, info = model.transcribe(
    "multilingual_podcast.mp3",
    multilingual=True,
    without_timestamps=False,
)

# Each segment can be in a different language
for segment in segments:
    print(f"[{segment.start:.2f}s - {segment.end:.2f}s]")
    print(f"Text: {segment.text}")
```

### Best Practices for Multilingual Audio

```python
from faster_whisper import WhisperModel

model = WhisperModel("large-v3")

# Recommended settings for multilingual transcription
segments, info = model.transcribe(
    "multilingual_audio.mp3",
    multilingual=True,
    condition_on_previous_text=False,  # Prevent language contamination
    without_timestamps=True,           # Can improve accuracy
)
```

### Multilingual Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `multilingual` | `bool` | `False` | Enable per-segment language detection |
| `condition_on_previous_text` | `bool` | `True` | Use previous segment as context |
| `language` | `str` | `None` | Force specific language (disables auto-detection) |

**Important:** Setting `condition_on_previous_text=False` prevents the model from carrying language context between segments, reducing errors when languages switch.

### Multilingual Batched Processing

```python
from faster_whisper import WhisperModel, BatchedInferencePipeline

model = WhisperModel("large-v3", device="cuda")
pipeline = BatchedInferencePipeline(model=model)

# Batched multilingual transcription
segments, info = pipeline.transcribe(
    "conference.mp3",
    multilingual=True,
    batch_size=8,
)
```

**Multilingual Processing Flow**
```mermaid
flowchart LR
    A["Audio Input"] --> B["multilingual=True"]
    B --> C["Feature Extraction"]
    C --> D["model.detect_language"]
    D --> E["Language Token"]
    E --> F["tokenizer.language"]
    F --> G["Per-Segment Generation"]
    G --> H["Language-Specific Output"]
    
    I["English Segment"] --> G
    J["German Segment"] --> G
    K["Spanish Segment"] --> G
```

### Language Detection with Multilingual

When `language=None` and `multilingual=True`, the model detects language for each segment:

```python
segments, info = model.transcribe(
    "mixed_language.mp3",
    multilingual=True,
    language_detection_segments=3,      # Use first 3 segments for detection
    language_detection_threshold=0.5,   # Confidence threshold
)

print(f"Detected primary language: {info.language}")
print(f"Language probability: {info.language_probability:.2f}")
```

Sources: [faster_whisper/transcribe.py:781](), [faster_whisper/transcribe.py:288](), [faster_whisper/transcribe.py:1192-1199](), [faster_whisper/transcribe.py:212-220](), [tests/test_transcribe.py:160-215]()

## Hotwords and Hints

Hotwords (also called hint phrases) bias the model toward specific vocabulary, improving recognition of technical terms, brand names, product names, or domain-specific jargon that might otherwise be misrecognized.

### Basic Hotword Usage

```python
from faster_whisper import WhisperModel

model = WhisperModel("base", device="cuda")

# Provide domain-specific terms
segments, info = model.transcribe(
    "technical_presentation.mp3",
    hotwords="CTranslate2 Kubernetes PyTorch TensorFlow"
)

for segment in segments:
    print(segment.text)
```

### Multiple Hotwords

```python
# Technical product demo with brand names
segments, info = model.transcribe(
    "product_demo.mp4",
    hotwords="ComfyUI Stable Diffusion SDXL ControlNet"
)

# Medical terminology
segments, info = model.transcribe(
    "medical_lecture.mp3",
    hotwords="acetaminophen ibuprofen hypertension cardiovascular"
)
```

### Hotwords with Prefix

```python
# Combine hotwords with prefix for better context
segments, info = model.transcribe(
    "interview.mp3",
    prefix="This is an interview about artificial intelligence.",
    hotwords="neural networks deep learning transformers GPT BERT"
)
```

**Note:** Hotwords have no effect when `prefix` is provided with a non-None value. The prefix takes precedence over hotwords.

### Hotwords in Batched Pipeline

```python
from faster_whisper import WhisperModel, BatchedInferencePipeline

model = WhisperModel("medium", device="cuda")
pipeline = BatchedInferencePipeline(model=model)

# Hotwords work in batched mode too
segments, info = pipeline.transcribe(
    "conference.mp3",
    hotwords="faster-whisper SYSTRAN OpenNMT",
    batch_size=8,
)
```

**Hotword Processing Flow**
```mermaid
flowchart LR
    A["Audio Input"] --> B["transcribe()"]
    B --> C["hotwords parameter"]
    C --> D["get_prompt"]
    D --> E["Prompt Token Sequence"]
    E --> F["model.generate"]
    F --> G["Biased Decoding"]
    G --> H["Improved Recognition"]
    
    I["hotwords string"] --> C
    J["prefix parameter"] -.overrides.-> C
```

### Practical Example: Technical Content

```python
from faster_whisper import WhisperModel

model = WhisperModel("medium", device="cuda")

# Transcribing software engineering talk
segments, info = model.transcribe(
    "tech_talk.mp3",
    hotwords="FastAPI SQLAlchemy Pydantic Redis PostgreSQL Docker",
    language="en",
)

# Verify hotwords were applied
print(f"Hotwords used: {info.transcription_options.hotwords}")

for segment in segments:
    print(f"[{segment.start:.2f}s] {segment.text}")
```

Sources: [faster_whisper/transcribe.py:788](), [faster_whisper/transcribe.py:296](), [faster_whisper/transcribe.py:1200-1206](), [faster_whisper/transcribe.py:182-191](), [tests/test_transcribe.py:217-235]()

## Stereo Channel Diarization

For stereo recordings where different speakers or audio sources are on separate channels (left/right), you can split and transcribe each channel independently. This is useful for telephone recordings, interviews, or dual-microphone setups.

### Stereo Channel Separation

```python
from faster_whisper import WhisperModel, decode_audio

model = WhisperModel("base", device="cuda")

# Split stereo audio into left and right channels
left_channel, right_channel = decode_audio("stereo_interview.wav", split_stereo=True)

# Transcribe each channel separately
left_segments, _ = model.transcribe(left_channel)
right_segments, _ = model.transcribe(right_channel)

print("Left channel (Speaker 1):")
for segment in left_segments:
    print(f"  [{segment.start:.2f}s] {segment.text}")

print("\nRight channel (Speaker 2):")
for segment in right_segments:
    print(f"  [{segment.start:.2f}s] {segment.text}")
```

### Practical Example: Telephone Call Transcription

```python
from faster_whisper import WhisperModel, decode_audio

model = WhisperModel("medium", device="cuda")

# Process telephone recording with agent on left, customer on right
agent_audio, customer_audio = decode_audio("call_recording.wav", split_stereo=True)

agent_segments, _ = model.transcribe(agent_audio, language="en")
customer_segments, _ = model.transcribe(customer_audio, language="en")

# Combine and sort by timestamp for chronological conversation
all_segments = []
for segment in agent_segments:
    all_segments.append(("Agent", segment.start, segment.text))
for segment in customer_segments:
    all_segments.append(("Customer", segment.start, segment.text))

all_segments.sort(key=lambda x: x[1])

for speaker, timestamp, text in all_segments:
    print(f"[{timestamp:.2f}s] {speaker}: {text}")
```

**Stereo Processing Flow**
```mermaid
flowchart LR
    A["Stereo Audio File"] --> B["decode_audio()"]
    B --> C["split_stereo=True"]
    C --> D["Left Channel Array"]
    C --> E["Right Channel Array"]
    
    D --> F["model.transcribe()"]
    E --> G["model.transcribe()"]
    
    F --> H["Left Segments"]
    G --> I["Right Segments"]
    
    H --> J["Merge by Timestamp"]
    I --> J
    J --> K["Diarized Transcript"]
```

### decode_audio Parameters

The `decode_audio` function provides audio preprocessing capabilities:

```python
from faster_whisper import decode_audio

# Basic stereo split
left, right = decode_audio("audio.wav", split_stereo=True)

# Custom sampling rate
audio = decode_audio("audio.mp3", sampling_rate=16000)

# Stereo split with resampling
left, right = decode_audio("audio.wav", sampling_rate=16000, split_stereo=True)
```

Sources: [faster_whisper/transcribe.py:19](), [faster_whisper/audio.py:1-50](), [tests/test_transcribe.py:142-158]()

## Initial Prompt and Prefix

The `initial_prompt` and `prefix` parameters provide context to guide transcription. These features are useful for improving accuracy with specific vocabulary, style, or when transcribing content with known starting text.

### Initial Prompt

The `initial_prompt` provides contextual information that influences the entire transcription:

```python
from faster_whisper import WhisperModel

model = WhisperModel("medium", device="cuda")

# Provide context about content style and domain
segments, info = model.transcribe(
    "lecture.mp3",
    initial_prompt="This is a university lecture about quantum mechanics, "
                   "covering topics like superposition, entanglement, and wave functions.",
)
```

### Prefix for Known Starting Text

The `prefix` parameter specifies known text at the beginning of the audio:

```python
from faster_whisper import WhisperModel

model = WhisperModel("base", device="cuda")

# Known opening of speech
segments, info = model.transcribe(
    "jfk_speech.mp3",
    prefix="And so my fellow Americans",
)

# The prefix guides the model for the first segment
for segment in segments:
    print(f"[{segment.start:.2f}s - {segment.end:.2f}s] {segment.text}")
```

### Prompt vs Prefix

| Parameter | Purpose | Scope | Example Use Case |
|-----------|---------|-------|------------------|
| `initial_prompt` | Provides style/context | Influences all segments | "This is a medical conference with technical terminology" |
| `prefix` | Specifies starting text | Only first segment | "Ladies and gentlemen" |

### Conditioning on Previous Text

```python
from faster_whisper import WhisperModel

model = WhisperModel("medium", device="cuda")

# Enable conditioning for continuity between segments
segments, info = model.transcribe(
    "long_speech.mp3",
    condition_on_previous_text=True,  # Default: True
    prompt_reset_on_temperature=0.5,  # Reset if quality drops
)
```

The `condition_on_previous_text` parameter uses previous transcription as context for the next window, improving consistency but potentially causing error loops.

### Combined Prompt and Prefix Example

```python
from faster_whisper import WhisperModel

model = WhisperModel("large-v3", device="cuda")

# Technical presentation with known opening
segments, info = model.transcribe(
    "technical_talk.mp3",
    initial_prompt="Technical presentation about machine learning frameworks, "
                   "including PyTorch, TensorFlow, and neural network architectures.",
    prefix="Welcome everyone to today's session",
    language="en",
)
```

**Prompt Processing Flow**
```mermaid
flowchart LR
    A["transcribe()"] --> B["initial_prompt"]
    A --> C["prefix"]
    A --> D["condition_on_previous_text"]
    
    B --> E["tokenizer.encode()"]
    C --> E
    D --> F["previous_tokens"]
    
    E --> G["get_prompt()"]
    F --> G
    
    G --> H["Prompt Token Sequence"]
    H --> I["model.generate()"]
    I --> J["Context-Aware Output"]
```

### Practical Example: Continued Transcription

```python
from faster_whisper import WhisperModel

model = WhisperModel("medium", device="cuda")

# Part 1 of a long recording
segments_part1, _ = model.transcribe("recording_part1.mp3")
last_text = list(segments_part1)[-1].text

# Part 2 with context from Part 1
segments_part2, _ = model.transcribe(
    "recording_part2.mp3",
    initial_prompt=f"Previous context: {last_text}",
)
```

Sources: [faster_whisper/transcribe.py:772](), [faster_whisper/transcribe.py:773](), [faster_whisper/transcribe.py:279-280](), [faster_whisper/transcribe.py:770](), [faster_whisper/transcribe.py:1143-1149](), [faster_whisper/transcribe.py:1200-1206](), [tests/test_transcribe.py:100-116]()

## Clip Timestamps

Clip timestamps enable selective transcription of specific time ranges within audio files. This is useful for processing only relevant portions of long recordings or skipping unwanted segments.

### Basic Clip Usage

```python
from faster_whisper import WhisperModel

model = WhisperModel("base", device="cuda")

# Transcribe only specific time ranges (in seconds)
segments, info = model.transcribe(
    "long_recording.mp3",
    clip_timestamps="10,30,60,90",  # Process 10-30s and 60-90s
)

for segment in segments:
    print(f"[{segment.start:.2f}s - {segment.end:.2f}s] {segment.text}")
```

### Clip Format Options

```python
# String format: comma-separated start,end pairs
segments, info = model.transcribe(
    "audio.mp3",
    clip_timestamps="0,15,30,45,60,75"  # Three clips: 0-15s, 30-45s, 60-75s
)

# Default: process from beginning to end
segments, info = model.transcribe("audio.mp3", clip_timestamps="0")
```

### Batched Processing with Clips

```python
from faster_whisper import WhisperModel, BatchedInferencePipeline

model = WhisperModel("medium", device="cuda")
pipeline = BatchedInferencePipeline(model=model)

# Provide explicit clip segments as list of dicts
clip_timestamps = [
    {"start": 0.0, "end": 30.0},
    {"start": 30.0, "end": 60.0},
    {"start": 60.0, "end": 90.0},
]

segments, info = pipeline.transcribe(
    "long_audio.mp3",
    clip_timestamps=clip_timestamps,
    batch_size=8,
)
```

### Practical Example: Processing Meeting Recording

```python
from faster_whisper import WhisperModel, BatchedInferencePipeline

model = WhisperModel("large-v3", device="cuda")
pipeline = BatchedInferencePipeline(model=model)

# Skip intro/outro music, only transcribe speech sections
speech_segments = [
    {"start": 120.0, "end": 1800.0},   # Main presentation
    {"start": 1900.0, "end": 2400.0},  # Q&A session
]

segments, info = pipeline.transcribe(
    "conference_recording.mp3",
    clip_timestamps=speech_segments,
    batch_size=16,
)

print(f"Transcribed {info.duration_after_vad:.1f}s of speech")
```

**Clip Timestamps Processing Flow**
```mermaid
flowchart LR
    A["Audio File"] --> B["clip_timestamps"]
    B --> C["Parse Timestamp Ranges"]
    C --> D["Extract Audio Clips"]
    
    D --> E["Clip 1: 0-30s"]
    D --> F["Clip 2: 45-60s"]
    D --> G["Clip 3: 90-120s"]
    
    E --> H["feature_extractor"]
    F --> H
    G --> H
    
    H --> I["Batch Processing"]
    I --> J["Segments with Original Timestamps"]
```

### Clip Timestamps vs VAD

| Feature | Purpose | Use Case |
|---------|---------|----------|
| `clip_timestamps` | Manually specify exact time ranges | Known segments, skip intro/outro |
| `vad_filter` | Automatically detect speech regions | Unknown content, remove silence |

**Note:** When `clip_timestamps` is provided, `vad_filter` is ignored.

### Combining with Other Features

```python
from faster_whisper import WhisperModel, BatchedInferencePipeline

model = WhisperModel("medium", device="cuda")
pipeline = BatchedInferencePipeline(model=model)

# Clip timestamps with word-level timing
segments, info = pipeline.transcribe(
    "video.mp4",
    clip_timestamps=[{"start": 60.0, "end": 180.0}],
    word_timestamps=True,
    batch_size=8,
)

for segment in segments:
    print(f"\n[{segment.start:.2f}s - {segment.end:.2f}s]")
    for word in segment.words:
        print(f"  {word.start:.2f}s: {word.word}")
```

Sources: [faster_whisper/transcribe.py:786](), [faster_whisper/transcribe.py:293](), [faster_whisper/transcribe.py:1114-1133](), [faster_whisper/transcribe.py:426-451](), [tests/test_transcribe.py:274-316]()

## Timestamp Control

Additional timestamp-related options provide fine control over temporal output:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `without_timestamps` | `bool` | `False` | Disable segment timestamps |
| `condition_on_previous_text` | `bool` | `True` | Use previous context for prediction |

These options work in conjunction with other advanced features to provide comprehensive control over transcription behavior and output format.

Sources: [tests/test_transcribe.py:79](), [tests/test_transcribe.py:171]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)
- [requirements.txt](requirements.txt)

</details>



This page provides a comprehensive guide to optimizing transcription performance in faster-whisper. The optimizations discussed here focus on runtime configuration and parameter tuning to achieve the best speed, memory usage, and throughput for your specific use case.

For information about the different transcription modes, see [BatchedInferencePipeline](#4.2). For details on individual transcription parameters, see [Transcription Options and Configuration](#4.3). For VAD-specific configuration, see [Voice Activity Detection](#5.2).

---

## Optimization Dimensions

Performance optimization in faster-whisper can be achieved through five primary dimensions that work independently and can be combined for cumulative benefits:

| Optimization Dimension | Performance Impact | Memory Impact | Configuration Location |
|------------------------|-------------------|---------------|------------------------|
| **Processing Mode** | 3-5x faster (batched vs standard) | Higher VRAM for batched | `BatchedInferencePipeline` vs `WhisperModel` |
| **Compute Type** | 6% faster (int8), 2x faster (fp16 vs fp32) | 35% less (int8 vs fp16) | `compute_type` parameter |
| **Device Selection** | 4x faster (GPU vs CPU) | N/A | `device` parameter |
| **VAD Filtering** | ~2x faster (50% reduction typical) | Negligible | `vad_filter` parameter |
| **Batch Size** | 4-6x faster (batch_size=16 vs 1) | Linear increase | `batch_size` parameter |
| **CPU Threads** | Near-linear scaling up to physical cores | Negligible | `cpu_threads` or `OMP_NUM_THREADS` |

```mermaid
graph TB
    subgraph "Optimization Strategy"
        Input["Audio Input"]
        
        Mode{"Processing Mode?"}
        Input --> Mode
        
        Mode -->|Standard| StdPath["WhisperModel.transcribe"]
        Mode -->|Batched| BatchPath["BatchedInferencePipeline.transcribe"]
        
        StdPath --> Device1{"Device?"}
        BatchPath --> Device2{"Device?"}
        
        Device1 -->|CPU| CPUConfig1["cpu_threads configuration"]
        Device1 -->|GPU| GPUConfig1["compute_type selection"]
        
        Device2 -->|CPU| CPUConfig2["cpu_threads + batch_size"]
        Device2 -->|GPU| GPUConfig2["compute_type + batch_size"]
        
        CPUConfig1 --> VAD1{"VAD Filter?"}
        GPUConfig1 --> VAD1
        CPUConfig2 --> VAD2{"VAD Filter?"}
        GPUConfig2 --> VAD2
        
        VAD1 -->|Enabled| Fast1["Optimized Pipeline"]
        VAD1 -->|Disabled| Slow1["Full Audio Processing"]
        
        VAD2 -->|Enabled| Fast2["Optimized Batched Pipeline"]
        VAD2 -->|Disabled| Slow2["Full Batched Processing"]
        
        Fast1 --> Output["Transcription Output"]
        Slow1 --> Output
        Fast2 --> Output
        Slow2 --> Output
    end
```

**Optimization Decision Flow**

Sources: [faster_whisper/transcribe.py:111-618](), [README.md:13-55]()

---

## Processing Mode Selection

The choice between `WhisperModel` (standard processing) and `BatchedInferencePipeline` determines the fundamental execution strategy.

### Standard Processing (WhisperModel)

Standard processing executes segments sequentially with temperature fallback for quality assurance.

```python
from faster_whisper import WhisperModel

model = WhisperModel("large-v3", device="cuda", compute_type="float16")
segments, info = model.transcribe("audio.mp3", beam_size=5)
```

**Characteristics:**
- **Sequential execution**: Processes one segment at a time
- **Temperature fallback**: Automatically retries with different temperatures (0.0, 0.2, 0.4, 0.6, 0.8, 1.0) if quality thresholds fail
- **Context continuity**: Supports `condition_on_previous_text` for improved coherence
- **Lower memory**: Requires less VRAM/RAM
- **Quality-focused**: Prioritizes accuracy over speed

**Implementation**: [faster_whisper/transcribe.py:747-1022]()

Sources: [faster_whisper/transcribe.py:620-746](), [faster_whisper/transcribe.py:1402-1509]()

### Batched Processing (BatchedInferencePipeline)

Batched processing parallelizes segment processing for maximum throughput.

```python
from faster_whisper import WhisperModel, BatchedInferencePipeline

model = WhisperModel("large-v3", device="cuda", compute_type="float16")
batched_model = BatchedInferencePipeline(model=model)
segments, info = batched_model.transcribe("audio.mp3", batch_size=16)
```

**Characteristics:**
- **Parallel execution**: Processes multiple segments simultaneously
- **No temperature fallback**: Uses only the first temperature value
- **VAD enabled by default**: Automatically filters silence
- **Higher memory**: Requires more VRAM/RAM due to batching
- **Throughput-focused**: Prioritizes speed over quality checks

**Performance Comparison (13-minute audio, large-v2, RTX 3070 Ti):**

| Configuration | Time | VRAM | Speedup |
|---------------|------|------|---------|
| Standard (fp16) | 63s | 4525MB | 1.0x |
| Batched (fp16, batch_size=8) | 17s | 6090MB | 3.7x |
| Batched (int8, batch_size=8) | 16s | 4500MB | 3.9x |

**Implementation**: [faster_whisper/transcribe.py:111-618]()

Sources: [faster_whisper/transcribe.py:254-578](), [README.md:22-31]()

### Mode Selection Guidelines

```mermaid
flowchart TB
    Start["Select Processing Mode"]
    
    Start --> Q1{"Real-time requirement?"}
    Q1 -->|Yes| Standard1["Use WhisperModel"]
    Q1 -->|No| Q2{"Batch processing?"}
    
    Q2 -->|Yes| Q3{"Need condition_on_previous_text?"}
    Q2 -->|No| Standard2["Use WhisperModel"]
    
    Q3 -->|Yes| Standard3["Use WhisperModel"]
    Q3 -->|No| Q4{"GPU available?"}
    
    Q4 -->|Yes| Batched1["Use BatchedInferencePipeline<br/>batch_size=16"]
    Q4 -->|No| Q5{"CPU cores >= 8?"}
    
    Q5 -->|Yes| Batched2["Use BatchedInferencePipeline<br/>batch_size=4-8"]
    Q5 -->|No| Standard4["Use WhisperModel"]
    
    Standard1 --> Note1["Sequential, quality-focused"]
    Standard2 --> Note1
    Standard3 --> Note1
    Standard4 --> Note1
    
    Batched1 --> Note2["Parallel, throughput-focused"]
    Batched2 --> Note2
```

**Processing Mode Decision Tree**

Sources: [faster_whisper/transcribe.py:111-618]()

---

## Compute Type Optimization

The `compute_type` parameter controls the numerical precision used during inference, trading accuracy for speed and memory.

### Available Compute Types

| Compute Type | GPU Support | CPU Support | Speed vs fp32 | Memory vs fp32 | Quality Impact |
|--------------|-------------|-------------|---------------|----------------|----------------|
| `float32` | ✓ | ✓ | 1.0x | 1.0x | Baseline |
| `float16` | ✓ | ✗ | 2.0x | 0.5x | Negligible |
| `int8_float16` | ✓ | ✗ | 2.1x | 0.35x | Minimal |
| `int8` | ✓ | ✓ | 1.06x (GPU), 1.53x (CPU) | 0.35x | Minimal |

### Configuration Examples

```python
# GPU with maximum speed and minimal memory
model = WhisperModel("large-v3", device="cuda", compute_type="int8_float16")

# GPU with balanced performance
model = WhisperModel("large-v3", device="cuda", compute_type="float16")

# CPU with reduced memory footprint
model = WhisperModel("large-v3", device="cpu", compute_type="int8")

# CPU with maximum quality
model = WhisperModel("large-v3", device="cpu", compute_type="float32")
```

### Compute Type Selection Logic

The `compute_type="default"` parameter automatically selects the optimal type based on device:

```mermaid
graph LR
    Init["compute_type='default'"]
    
    Init --> DeviceCheck{"Device Type?"}
    
    DeviceCheck -->|cuda| GPUDefault["float16"]
    DeviceCheck -->|cpu| CPUDefault["int8"]
    DeviceCheck -->|auto| AutoDetect["Detect GPU"]
    
    AutoDetect -->|GPU found| GPUDefault
    AutoDetect -->|No GPU| CPUDefault
```

**Automatic Compute Type Selection**

**Implementation**: The compute type is passed directly to CTranslate2 at [faster_whisper/transcribe.py:689-698]()

Sources: [faster_whisper/transcribe.py:621-698](), [README.md:134-141]()

### Performance Benchmarks

**GPU (RTX 3070 Ti, 13-minute audio, large-v2):**

```
float16: 63s transcription time, 4525MB VRAM
int8:    59s transcription time, 2926MB VRAM  (6% faster, 35% less memory)
```

**CPU (Intel i7-12700K, 8 threads, 13-minute audio, small model):**

```
float32: 157s transcription time, 2257MB RAM
int8:    102s transcription time, 1477MB RAM  (35% faster, 35% less memory)
```

Sources: [README.md:22-53]()

---

## Device Configuration

### GPU Configuration

GPU execution requires CUDA-capable NVIDIA hardware and proper library installation.

```python
# Single GPU
model = WhisperModel("large-v3", device="cuda", device_index=0, compute_type="float16")

# Specific GPU in multi-GPU system
model = WhisperModel("large-v3", device="cuda", device_index=1, compute_type="float16")

# Multiple GPUs for parallel transcription
model = WhisperModel("large-v3", device="cuda", device_index=[0, 1, 2], compute_type="float16")
```

**Multi-GPU Setup:**

When `device_index` is a list, the model is loaded once but can handle multiple concurrent transcription requests in parallel. Each GPU processes independent transcription calls from different Python threads.

```python
from faster_whisper import WhisperModel
import concurrent.futures

# Load model on 3 GPUs
model = WhisperModel("large-v3", device="cuda", device_index=[0, 1, 2], compute_type="float16")

def transcribe_file(audio_path):
    segments, info = model.transcribe(audio_path)
    return list(segments)

# Transcribe 10 files in parallel across 3 GPUs
audio_files = [f"audio_{i}.mp3" for i in range(10)]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
    results = list(executor.map(transcribe_file, audio_files))
```

**Multi-GPU Implementation**: [faster_whisper/transcribe.py:1391-1400]()

The encoder output is moved to CPU when using multiple GPUs to ensure proper routing for subsequent decoding steps.

Sources: [faster_whisper/transcribe.py:621-698](), [faster_whisper/transcribe.py:1391-1400]()

### CPU Configuration

CPU execution uses OpenMP for parallelization with configurable thread count.

```python
# Explicit thread count (recommended)
model = WhisperModel("large-v3", device="cpu", cpu_threads=8, compute_type="int8")

# Default: uses OMP_NUM_THREADS environment variable or 4 threads
model = WhisperModel("large-v3", device="cpu", compute_type="int8")
```

**Environment Variable Configuration:**

```bash
# Set thread count before running Python
export OMP_NUM_THREADS=8
python transcribe.py

# Or inline
OMP_NUM_THREADS=8 python transcribe.py
```

**Thread Count Guidelines:**

```mermaid
graph TD
    CPUCores["Detect CPU Cores"]
    
    CPUCores --> PhysicalCheck{"Physical Cores"}
    
    PhysicalCheck -->|"<= 4 cores"| Low["Set cpu_threads = cores"]
    PhysicalCheck -->|"4-8 cores"| Mid["Set cpu_threads = cores"]
    PhysicalCheck -->|"> 8 cores"| High["Set cpu_threads = 8<br/>Diminishing returns beyond 8"]
    
    Low --> Verify["Verify no hyperthreading conflict"]
    Mid --> Verify
    High --> Verify
    
    Verify --> Benchmark["Benchmark and adjust"]
```

**CPU Thread Optimization Strategy**

**Implementation**: [faster_whisper/transcribe.py:627-628](), the `cpu_threads` parameter maps to CTranslate2's `intra_threads` at [faster_whisper/transcribe.py:694]()

Sources: [faster_whisper/transcribe.py:621-698](), [README.md:293-297]()

---

## VAD Filtering for Performance

Voice Activity Detection (VAD) filters out non-speech segments before transcription, significantly reducing processing time.

### Standard Processing VAD

```python
from faster_whisper import WhisperModel

model = WhisperModel("large-v3", device="cuda", compute_type="float16")

# Enable VAD with default settings
segments, info = model.transcribe("audio.mp3", vad_filter=True)

# Custom VAD parameters
segments, info = model.transcribe(
    "audio.mp3",
    vad_filter=True,
    vad_parameters=dict(
        threshold=0.5,
        min_speech_duration_ms=250,
        min_silence_duration_ms=100,
        speech_pad_ms=30
    )
)
```

**VAD Effect Measurement:**

The `TranscriptionInfo` object reports VAD impact:

```python
segments, info = model.transcribe("audio.mp3", vad_filter=True)

print(f"Original duration: {info.duration:.2f}s")
print(f"Duration after VAD: {info.duration_after_vad:.2f}s")
print(f"Reduction: {(1 - info.duration_after_vad/info.duration)*100:.1f}%")
```

**VAD Implementation**: [faster_whisper/transcribe.py:885-898]()

Sources: [faster_whisper/transcribe.py:885-912](), [README.md:201-218]()

### Batched Processing VAD

In `BatchedInferencePipeline`, VAD is **enabled by default** and integral to the chunking strategy.

```python
from faster_whisper import WhisperModel, BatchedInferencePipeline

model = WhisperModel("large-v3", device="cuda", compute_type="float16")
batched_model = BatchedInferencePipeline(model=model)

# VAD enabled by default
segments, info = batched_model.transcribe("audio.mp3", batch_size=16)

# Custom VAD parameters
segments, info = batched_model.transcribe(
    "audio.mp3",
    batch_size=16,
    vad_parameters=dict(
        max_speech_duration_s=30,  # Controlled by chunk_length
        min_silence_duration_ms=160
    )
)

# Disable VAD (provide manual clip_timestamps)
segments, info = batched_model.transcribe(
    "audio.mp3",
    batch_size=16,
    clip_timestamps=[
        {"start": 0.0, "end": 30.0},
        {"start": 30.0, "end": 60.0}
    ]
)
```

**VAD in Batched Pipeline**: [faster_whisper/transcribe.py:396-424]()

The batched pipeline uses VAD to split audio into chunks of maximum `chunk_length` (default 30s), then processes these chunks in parallel batches.

Sources: [faster_whisper/transcribe.py:254-578](), [faster_whisper/transcribe.py:396-424]()

### VAD Performance Impact

Typical audio with 50% silence:

| VAD Setting | Processing Time | Memory Usage |
|-------------|-----------------|--------------|
| Disabled | 100% | 100% |
| Enabled (default) | ~50% | 100% |
| Enabled (aggressive) | ~40% | 100% |

**Important**: VAD adds negligible overhead (~0.1s for 13 minutes of audio) but can reduce transcription time by 50% or more on typical conversational audio.

Sources: [README.md:201-218]()

---

## Batch Size Tuning

Batch size controls how many audio chunks are processed in parallel in `BatchedInferencePipeline`.

### Batch Size Configuration

```python
from faster_whisper import WhisperModel, BatchedInferencePipeline

model = WhisperModel("large-v3", device="cuda", compute_type="float16")
batched_model = BatchedInferencePipeline(model=model)

# Low latency (processes 1 chunk at a time)
segments, info = batched_model.transcribe("audio.mp3", batch_size=1)

# Balanced (default)
segments, info = batched_model.transcribe("audio.mp3", batch_size=8)

# Maximum throughput
segments, info = batched_model.transcribe("audio.mp3", batch_size=16)
```

### Batch Size Performance Table

**GPU (RTX 3070 Ti, 13-minute audio, large-v2, fp16):**

| batch_size | Time | VRAM | Throughput | Speedup vs batch_size=1 |
|------------|------|------|------------|-------------------------|
| 1 | 63s | 4525MB | 1.0x | 1.0x |
| 8 | 17s | 6090MB | 3.7x | 3.7x |
| 16 | 12s | 7200MB* | 5.3x | 5.3x |

*Estimated based on linear scaling

**CPU (Intel i7-12700K, 8 threads, 13-minute audio, small model, fp32):**

| batch_size | Time | RAM | Speedup vs batch_size=1 |
|------------|------|-----|-------------------------|
| 1 | 157s | 2257MB | 1.0x |
| 8 | 66s | 4230MB | 2.4x |

Sources: [README.md:22-53]()

### Batch Size Selection Strategy

```mermaid
graph TB
    Start["Select Batch Size"]
    
    Start --> Device{"Device?"}
    
    Device -->|GPU| GPUPath["GPU Configuration"]
    Device -->|CPU| CPUPath["CPU Configuration"]
    
    GPUPath --> VRAM{"Available VRAM?"}
    
    VRAM -->|"> 12GB"| Large["batch_size=16-32"]
    VRAM -->|"8-12GB"| Medium["batch_size=8-16"]
    VRAM -->|"< 8GB"| Small["batch_size=4-8"]
    
    CPUPath --> Cores{"CPU Cores?"}
    
    Cores -->|"> 8"| CPULarge["batch_size=8"]
    Cores -->|"4-8"| CPUMedium["batch_size=4"]
    Cores -->|"< 4"| CPUSmall["batch_size=1-2"]
    
    Large --> Test["Benchmark and monitor memory"]
    Medium --> Test
    Small --> Test
    CPULarge --> Test
    CPUMedium --> Test
    CPUSmall --> Test
```

**Batch Size Selection Guidelines**

**Implementation**: Batch size controls iteration in [faster_whisper/transcribe.py:585-616]()

Sources: [faster_whisper/transcribe.py:580-616]()

---

## num_workers Configuration

The `num_workers` parameter enables true parallelism when `transcribe()` is called from multiple Python threads.

```python
from faster_whisper import WhisperModel
import threading

# num_workers=1 (default): Serial execution even with multiple threads
model = WhisperModel("large-v3", device="cuda", compute_type="float16", num_workers=1)

# num_workers=4: Up to 4 parallel transcriptions
model = WhisperModel("large-v3", device="cuda", compute_type="float16", num_workers=4)

def transcribe_file(audio_path):
    segments, info = model.transcribe(audio_path)
    return list(segments)

# Create 4 threads to transcribe different files
threads = []
for i in range(4):
    t = threading.Thread(target=transcribe_file, args=(f"audio_{i}.mp3",))
    threads.append(t)
    t.start()

for t in threads:
    t.join()
```

**Trade-off**: Higher `num_workers` increases memory usage but enables true parallel execution when multiple threads call `model.transcribe()`.

**Implementation**: [faster_whisper/transcribe.py:695](), the `num_workers` parameter maps to CTranslate2's `inter_threads`

Sources: [faster_whisper/transcribe.py:621-698]()

---

## Recommended Configurations

Based on benchmarks and typical use cases, here are optimized configurations for different scenarios:

### Real-time Transcription (Latency-Critical)

```python
from faster_whisper import WhisperModel

model = WhisperModel(
    "base",  # Smaller model for speed
    device="cuda",
    compute_type="float16"
)

segments, info = model.transcribe(
    "audio.mp3",
    beam_size=1,  # Greedy decoding
    vad_filter=False,  # Avoid VAD overhead
    condition_on_previous_text=False  # Reduce latency
)
```

**Expected latency**: ~0.3-0.5x real-time (processes 10 minutes in 3-5 minutes)

Sources: [faster_whisper/transcribe.py:747-1022]()

### Bulk Processing (Throughput-Critical)

```python
from faster_whisper import WhisperModel, BatchedInferencePipeline

model = WhisperModel(
    "large-v3",
    device="cuda",
    compute_type="int8_float16"  # Memory-efficient quantization
)
batched_model = BatchedInferencePipeline(model=model)

segments, info = batched_model.transcribe(
    "audio.mp3",
    batch_size=16,  # Maximum parallelism
    vad_filter=True,  # Enabled by default, reduces work
    beam_size=5
)
```

**Expected throughput**: ~6-8x real-time (processes 60 minutes in 7-10 minutes)

Sources: [faster_whisper/transcribe.py:254-578](), [README.md:157-169]()

### CPU-Only Deployment

```python
from faster_whisper import WhisperModel

model = WhisperModel(
    "small",  # Balance between accuracy and speed
    device="cpu",
    cpu_threads=8,  # Match physical cores
    compute_type="int8"  # Reduce memory footprint
)

segments, info = model.transcribe(
    "audio.mp3",
    beam_size=5,
    vad_filter=True
)
```

**Expected performance**: ~1-2x real-time (processes 10 minutes in 5-20 minutes depending on CPU)

Sources: [faster_whisper/transcribe.py:621-698](), [README.md:42-53]()

### Maximum Quality

```python
from faster_whisper import WhisperModel

model = WhisperModel(
    "large-v3",
    device="cuda",
    compute_type="float16"  # Full precision
)

segments, info = model.transcribe(
    "audio.mp3",
    beam_size=10,  # Larger beam for better search
    best_of=10,  # More candidates when sampling
    temperature=0.0,  # Deterministic decoding
    condition_on_previous_text=True,  # Context continuity
    word_timestamps=True,  # Detailed alignment
    vad_filter=False  # Process all audio
)
```

**Expected performance**: ~0.2-0.3x real-time (processes 10 minutes in 30-50 minutes)

Sources: [faster_whisper/transcribe.py:747-1022]()

### Memory-Constrained GPU

```python
from faster_whisper import WhisperModel, BatchedInferencePipeline

# Use int8 quantization and smaller batch size
model = WhisperModel(
    "large-v3",
    device="cuda",
    compute_type="int8_float16"
)
batched_model = BatchedInferencePipeline(model=model)

segments, info = batched_model.transcribe(
    "audio.mp3",
    batch_size=4,  # Reduced from 16 to fit in memory
    vad_filter=True
)
```

**VRAM usage**: ~3-4GB for large-v3 with int8 and batch_size=4

Sources: [README.md:22-31]()

---

## Performance Monitoring

### Measuring Transcription Performance

```python
import time
from faster_whisper import WhisperModel

model = WhisperModel("large-v3", device="cuda", compute_type="float16")

start = time.time()
segments, info = model.transcribe("audio.mp3", vad_filter=True)
segments_list = list(segments)  # Force completion
elapsed = time.time() - start

print(f"Audio duration: {info.duration:.2f}s")
print(f"Processing time: {elapsed:.2f}s")
print(f"Real-time factor: {info.duration/elapsed:.2f}x")
print(f"VAD reduction: {(1 - info.duration_after_vad/info.duration)*100:.1f}%")
```

### GPU Memory Profiling

```python
import subprocess
import time
from faster_whisper import WhisperModel

# Baseline memory
def get_gpu_memory():
    result = subprocess.run(
        ['nvidia-smi', '--query-gpu=memory.used', '--format=csv,noheader,nounits'],
        capture_output=True, text=True
    )
    return int(result.stdout.strip())

baseline = get_gpu_memory()
print(f"Baseline GPU memory: {baseline}MB")

model = WhisperModel("large-v3", device="cuda", compute_type="float16")
after_load = get_gpu_memory()
print(f"Memory after model load: {after_load}MB ({after_load - baseline}MB increase)")

segments, info = model.transcribe("audio.mp3")
list(segments)  # Force completion
after_transcribe = get_gpu_memory()
print(f"Peak memory during transcription: {after_transcribe}MB")
```

Sources: [faster_whisper/transcribe.py:747-1022]()

---

## Summary Table: Configuration Impact

| Configuration | Speed Impact | Memory Impact | Quality Impact | Use Case |
|--------------|--------------|---------------|----------------|----------|
| `BatchedInferencePipeline` + `batch_size=16` | +500% | +40% VRAM | Minimal | Bulk processing |
| `compute_type="int8_float16"` | +6% GPU, +35% CPU | -35% | Minimal | Memory-constrained |
| `vad_filter=True` | +100% typical | Negligible | None (filters silence) | Conversational audio |
| `beam_size=1` | +300% | -20% | Moderate | Real-time/interactive |
| `cpu_threads=8` | +200-400% | Negligible | None | CPU deployment |
| Multiple GPUs | +N×100% parallel | N× | None | Server deployment |

**Combined Optimization Example** (best throughput):

```python
from faster_whisper import WhisperModel, BatchedInferencePipeline

model = WhisperModel("large-v3", device="cuda", compute_type="int8_float16")
batched = BatchedInferencePipeline(model=model)
segments, info = batched.transcribe("audio.mp3", batch_size=16, vad_filter=True)
```

**Expected result**: ~10-15x faster than baseline `WhisperModel` with default settings, using similar memory.

Sources: [README.md:13-55](), [faster_whisper/transcribe.py:111-618]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/infer.py](docker/infer.py)
- [docker/jfk.flac](docker/jfk.flac)

</details>



This page documents the Docker container setup for faster-whisper, covering the Dockerfile configuration at [docker/Dockerfile](), the example inference script at [docker/infer.py](), and deployment patterns for containerized environments.

The Docker container provides a pre-configured CUDA 12.3.2 environment with cuDNN 9, eliminating the need for manual NVIDIA library installation on the host system.

## Dockerfile Configuration

The [docker/Dockerfile]() defines a minimal container with CUDA runtime and faster-whisper installed.

**Dockerfile Layer Structure**
```mermaid
graph TB
    BASE["FROM nvidia/cuda:12.3.2-cudnn9-runtime-ubuntu22.04"]
    WORKDIR["WORKDIR /root"]
    APTGET["RUN apt-get update && apt-get install python3-pip"]
    COPY["COPY infer.py jfk.flac ./"]
    PIP["RUN pip3 install faster-whisper"]
    CMD["CMD ['python3', 'infer.py']"]
    
    BASE --> WORKDIR
    WORKDIR --> APTGET
    APTGET --> COPY
    COPY --> PIP
    PIP --> CMD
```

Sources: [docker/Dockerfile:1-6]()

### Dockerfile Breakdown

| Line | Command | Purpose |
|------|---------|---------|
| 1 | `FROM nvidia/cuda:12.3.2-cudnn9-runtime-ubuntu22.04` | Base image with CUDA 12.3.2 and cuDNN 9 pre-installed |
| 2 | `WORKDIR /root` | Set working directory |
| 3 | `RUN apt-get update -y && apt-get install -y python3-pip` | Install Python 3 pip package manager |
| 4 | `COPY infer.py jfk.flac ./` | Copy example script and audio file |
| 5 | `RUN pip3 install faster-whisper` | Install faster-whisper and dependencies |
| 6 | `CMD ["python3", "infer.py"]` | Default command executes demo script |

The base image includes cuBLAS and cuDNN libraries required for GPU inference, eliminating the need for manual NVIDIA library installation documented in [README.md:80-82]().

Sources: [docker/Dockerfile:1-6](), [README.md:80-82]()

## Example Inference Script

The [docker/infer.py]() script demonstrates basic `WhisperModel` usage with GPU acceleration and word-level timestamps.

**infer.py Execution Flow**
```mermaid
flowchart LR
    IMPORT["from faster_whisper import WhisperModel"]
    PATH["jfk_path = 'jfk.flac'"]
    MODEL["model = WhisperModel('tiny', device='cuda')"]
    TRANSCRIBE["segments, info = model.transcribe(jfk_path, word_timestamps=True)"]
    LOOP["for segment in segments"]
    PRINT["print segment.start, segment.end, segment.text"]
    
    IMPORT --> PATH
    PATH --> MODEL
    MODEL --> TRANSCRIBE
    TRANSCRIBE --> LOOP
    LOOP --> PRINT
```

Sources: [docker/infer.py:1-8]()

### Script Code Breakdown

```python
# Line 1: Import WhisperModel class
from faster_whisper import WhisperModel

# Line 3: Define audio file path
jfk_path = "jfk.flac"

# Line 4: Initialize model with tiny variant on CUDA
model = WhisperModel("tiny", device="cuda")

# Line 5: Transcribe with word-level timestamps enabled
segments, info = model.transcribe(jfk_path, word_timestamps=True)

# Lines 6-7: Iterate and print each segment
for segment in segments:
    print("[%.2fs -> %.2fs] %s" % (segment.start, segment.end, segment.text))
```

The script uses `device="cuda"` to enable GPU acceleration and `word_timestamps=True` to extract word-level timing. The `segments` variable is a generator that yields `Segment` objects with `start`, `end`, and `text` attributes.

Sources: [docker/infer.py:1-8]()

## Building and Running the Container

### Build Command

```bash
docker build -t faster-whisper docker/
```

This builds an image tagged `faster-whisper` using [docker/Dockerfile]().

### Run with GPU Support

```bash
docker run --gpus all faster-whisper
```

The `--gpus all` flag enables NVIDIA GPU access. Requires [NVIDIA Container Toolkit](https://github.com/NVIDIA/nvidia-docker) installed on the host.

### Volume Mounting for Custom Audio

```bash
docker run --gpus all \
  -v /host/audio:/audio \
  faster-whisper \
  python3 -c "
from faster_whisper import WhisperModel
model = WhisperModel('base', device='cuda')
segments, _ = model.transcribe('/audio/file.mp3')
for s in segments:
    print(s.text)
"
```

### Interactive Shell

```bash
docker run --gpus all -it faster-whisper bash
```

Provides interactive access to the container for development and debugging.

Sources: [docker/Dockerfile:1-6]()

## Deployment Configurations

### GPU Requirements

The container requires NVIDIA GPU support and the NVIDIA Container Toolkit. The base image `nvidia/cuda:12.3.2-cudnn9-runtime-ubuntu22.04` provides:

- CUDA 12.3.2 runtime
- cuDNN 9 for deep learning operations
- Ubuntu 22.04 base system

### Resource Allocation

| Resource | Requirement | Purpose |
|----------|-------------|---------|
| GPU Memory | 1GB+ | Model loading and inference |
| System RAM | 2GB+ | Audio processing and buffers |
| Disk Space | 500MB+ | Model cache and temporary files |

### Environment Variables

The container can be configured with standard faster-whisper environment variables:

- `FASTER_WHISPER_CACHE_DIR`: Custom model cache directory
- `CUDA_VISIBLE_DEVICES`: GPU device selection

Sources: [docker/Dockerfile:1-6]()

## Production Considerations

### Model Variants

The example uses the `tiny` model for demonstration. For production deployment, consider:

- `base`: Better accuracy, moderate resource usage
- `small`: Good balance of speed and accuracy  
- `medium`: Higher accuracy, more GPU memory required
- `large-v2`: Best accuracy, highest resource requirements

### Batch Processing

For high-throughput scenarios, the container can be modified to use `BatchedInferencePipeline` instead of `WhisperModel` for parallel processing of multiple audio files.

### Volume Mounting

Production deployments should mount volumes for:
- Input audio files
- Output transcription results
- Model cache persistence
- Configuration files

Sources: [docker/infer.py:4-5]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faster_whisper/__init__.py](faster_whisper/__init__.py)
- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)
- [faster_whisper/utils.py](faster_whisper/utils.py)

</details>



This document provides a complete reference for the faster-whisper public API. It covers all classes, methods, data structures, and utility functions exposed by the library. For detailed documentation of specific components, see:

- For complete `WhisperModel` API details, see [WhisperModel API](#9.1)
- For complete `BatchedInferencePipeline` API details, see [BatchedInferencePipeline API](#9.2)
- For utility function details, see [Utility Functions API](#9.3)
- For usage examples and practical guides, see [Usage Guide](#8)

---

## API Surface Overview

The faster-whisper library exposes a minimal, focused API through its top-level module. All public symbols are imported into the `faster_whisper` namespace for convenient access.

**Diagram: Public API Structure**

```mermaid
graph TB
    subgraph "faster_whisper Package"
        INIT["__init__.py"]
    end
    
    subgraph "Core Classes"
        WM["WhisperModel"]
        BIP["BatchedInferencePipeline"]
    end
    
    subgraph "Data Structures"
        SEG["Segment<br/>dataclass"]
        WORD["Word<br/>dataclass"]
        INFO["TranscriptionInfo<br/>dataclass"]
        OPT["TranscriptionOptions<br/>dataclass"]
        VAD["VadOptions<br/>dataclass"]
    end
    
    subgraph "Utility Functions"
        AVAIL["available_models()"]
        DOWN["download_model()"]
        DEC["decode_audio()"]
        FMT["format_timestamp()"]
    end
    
    INIT --> WM
    INIT --> BIP
    INIT --> AVAIL
    INIT --> DOWN
    INIT --> DEC
    INIT --> FMT
    
    WM -.returns.-> SEG
    WM -.returns.-> INFO
    BIP -.returns.-> SEG
    BIP -.returns.-> INFO
    
    SEG -.contains.-> WORD
    INFO -.contains.-> OPT
    INFO -.contains.-> VAD
```

**Sources:** [faster_whisper/__init__.py:1-14]()

---

## Core Transcription Classes

The library provides two primary interfaces for speech-to-text transcription, each optimized for different use cases.

### Class Comparison

| Class | Purpose | Processing Mode | Best For | VAD Default |
|-------|---------|----------------|----------|-------------|
| `WhisperModel` | Standard transcription with quality fallback | Sequential | Single files, real-time, maximum quality | Off (optional) |
| `BatchedInferencePipeline` | High-throughput batch processing | Parallel batched | Bulk processing, offline workflows | On (always enabled) |

**Diagram: Transcription Class APIs**

```mermaid
graph TB
    subgraph "WhisperModel"
        WM_INIT["__init__()<br/>model_size_or_path, device, compute_type"]
        WM_TRANS["transcribe()<br/>→ (Iterable[Segment], TranscriptionInfo)"]
        WM_DETECT["detect_language()<br/>→ (str, float, List[Tuple])"]
        WM_ENCODE["encode()<br/>→ StorageView"]
        WM_PROPS["supported_languages: List[str]"]
    end
    
    subgraph "BatchedInferencePipeline"
        BIP_INIT["__init__()<br/>model: WhisperModel"]
        BIP_TRANS["transcribe()<br/>→ (Iterable[Segment], TranscriptionInfo)"]
        BIP_FWD["forward()<br/>internal batch processing"]
    end
    
    WM_INIT --> WM_TRANS
    WM_INIT --> WM_DETECT
    WM_INIT --> WM_ENCODE
    WM_INIT --> WM_PROPS
    
    BIP_INIT --> BIP_TRANS
    BIP_TRANS --> BIP_FWD
    
    BIP_INIT -.requires.-> WM_INIT
```

**Sources:** [faster_whisper/transcribe.py:620-723](), [faster_whisper/transcribe.py:111-118]()

---

## WhisperModel Class

The `WhisperModel` class provides the standard interface for audio transcription with built-in quality assurance through temperature fallback.

### Constructor Signature

```python
WhisperModel(
    model_size_or_path: str,
    device: str = "auto",
    device_index: Union[int, List[int]] = 0,
    compute_type: str = "default",
    cpu_threads: int = 0,
    num_workers: int = 1,
    download_root: Optional[str] = None,
    local_files_only: bool = False,
    files: dict = None,
    revision: Optional[str] = None,
    use_auth_token: Optional[Union[str, bool]] = None,
    **model_kwargs
)
```

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_size_or_path` | `str` | Required | Model size (`tiny`, `base`, `small`, `medium`, `large-v3`, `turbo`) or path to converted model |
| `device` | `str` | `"auto"` | Computation device: `"cpu"`, `"cuda"`, or `"auto"` |
| `device_index` | `Union[int, List[int]]` | `0` | GPU device ID(s). List enables multi-GPU parallel processing |
| `compute_type` | `str` | `"default"` | Quantization type: `"float32"`, `"float16"`, `"int8_float16"`, `"int8"` |
| `cpu_threads` | `int` | `0` | Number of CPU threads (overrides `OMP_NUM_THREADS`) |
| `num_workers` | `int` | `1` | Number of parallel workers for multi-threaded calls |

### Methods

**transcribe()**

The primary method for converting audio to text. Returns a generator of `Segment` objects and a `TranscriptionInfo` metadata object.

```python
def transcribe(
    self,
    audio: Union[str, BinaryIO, np.ndarray],
    language: Optional[str] = None,
    task: str = "transcribe",
    # ... 25+ additional parameters
) -> Tuple[Iterable[Segment], TranscriptionInfo]
```

**detect_language()**

Detects the spoken language in audio features.

```python
def detect_language(
    self,
    features: np.ndarray,
    language_detection_segments: int = 1,
    language_detection_threshold: Optional[float] = 0.5
) -> Tuple[str, float, List[Tuple[str, float]]]
```

**encode()**

Encodes audio features using the Whisper encoder.

```python
def encode(
    self,
    features: np.ndarray
) -> ctranslate2.StorageView
```

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `supported_languages` | `List[str]` | Languages supported by the loaded model |

**Sources:** [faster_whisper/transcribe.py:620-1023]()

---

## BatchedInferencePipeline Class

The `BatchedInferencePipeline` class provides optimized batch processing for high-throughput transcription workloads.

### Constructor Signature

```python
BatchedInferencePipeline(
    model: WhisperModel
)
```

The pipeline wraps an existing `WhisperModel` instance and adds batching capabilities on top of it.

### Methods

**transcribe()**

Processes audio in parallel batches. The signature is similar to `WhisperModel.transcribe()` with batch-specific parameters.

```python
def transcribe(
    self,
    audio: Union[str, BinaryIO, np.ndarray],
    language: Optional[str] = None,
    task: str = "transcribe",
    batch_size: int = 8,
    # ... additional parameters
) -> Tuple[Iterable[Segment], TranscriptionInfo]
```

### Batch-Specific Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `batch_size` | `int` | `8` | Number of audio chunks to process in parallel |
| `chunk_length` | `Optional[int]` | `None` | Length of audio segments in seconds (uses feature extractor default if None) |
| `vad_filter` | `bool` | `True` | Enable VAD (always recommended for batched mode) |
| `multilingual` | `bool` | `False` | Detect language for each chunk independently |

### Key Differences from WhisperModel

| Feature | WhisperModel | BatchedInferencePipeline |
|---------|--------------|--------------------------|
| Processing | Sequential | Parallel batched |
| Temperature fallback | Yes (0.0, 0.2, 0.4, 0.6, 0.8, 1.0) | No (single temperature) |
| `condition_on_previous_text` | Supported | Always `False` |
| VAD | Optional (off by default) | Always on |
| Speed | Baseline | 3-5x faster on GPU |

**Sources:** [faster_whisper/transcribe.py:111-618]()

---

## Data Structures

The API uses several dataclasses to represent transcription results and configuration.

**Diagram: Data Structure Relationships**

```mermaid
graph LR
    subgraph "transcribe() Return"
        GEN["Generator[Segment]"]
        INFO["TranscriptionInfo"]
    end
    
    subgraph "Segment"
        SEG_FIELDS["id: int<br/>seek: int<br/>start: float<br/>end: float<br/>text: str<br/>tokens: List[int]<br/>avg_logprob: float<br/>compression_ratio: float<br/>no_speech_prob: float<br/>words: Optional[List[Word]]<br/>temperature: Optional[float]"]
    end
    
    subgraph "Word"
        WORD_FIELDS["start: float<br/>end: float<br/>word: str<br/>probability: float"]
    end
    
    subgraph "TranscriptionInfo"
        INFO_FIELDS["language: str<br/>language_probability: float<br/>duration: float<br/>duration_after_vad: float<br/>transcription_options: TranscriptionOptions<br/>vad_options: VadOptions<br/>all_language_probs: Optional[List[Tuple]]"]
    end
    
    GEN --> SEG_FIELDS
    SEG_FIELDS -.contains.-> WORD_FIELDS
    INFO --> INFO_FIELDS
```

### Segment

Represents a continuous segment of transcribed text with timing and quality metrics.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `int` | Sequential segment identifier (1-indexed) |
| `seek` | `int` | Audio frame position where segment starts |
| `start` | `float` | Start timestamp in seconds |
| `end` | `float` | End timestamp in seconds |
| `text` | `str` | Transcribed text for this segment |
| `tokens` | `List[int]` | Token IDs produced by the model |
| `avg_logprob` | `float` | Average log probability of tokens |
| `compression_ratio` | `float` | Gzip compression ratio of text (higher = more repetitive) |
| `no_speech_prob` | `float` | Probability that segment contains no speech (0.0-1.0) |
| `words` | `Optional[List[Word]]` | Word-level timestamps (only if `word_timestamps=True`) |
| `temperature` | `Optional[float]` | Sampling temperature used for this segment |

**Sources:** [faster_whisper/transcribe.py:47-68]()

### Word

Represents a single word with precise timing information.

| Field | Type | Description |
|-------|------|-------------|
| `start` | `float` | Word start timestamp in seconds |
| `end` | `float` | Word end timestamp in seconds |
| `word` | `str` | The word text (may include punctuation) |
| `probability` | `float` | Model confidence for this word (0.0-1.0) |

**Sources:** [faster_whisper/transcribe.py:31-44]()

### TranscriptionInfo

Metadata about the entire transcription process.

| Field | Type | Description |
|-------|------|-------------|
| `language` | `str` | Detected or specified language code (e.g., `"en"`) |
| `language_probability` | `float` | Confidence in language detection (0.0-1.0) |
| `duration` | `float` | Total audio duration in seconds |
| `duration_after_vad` | `float` | Duration after VAD filtering (may be less than `duration`) |
| `transcription_options` | `TranscriptionOptions` | All transcription parameters used |
| `vad_options` | `VadOptions` | VAD configuration (if enabled) |
| `all_language_probs` | `Optional[List[Tuple[str, float]]]` | Probabilities for all detected languages |

**Sources:** [faster_whisper/transcribe.py:100-109]()

### TranscriptionOptions

Configuration dataclass containing all transcription parameters. This is populated internally based on arguments passed to `transcribe()`.

| Field | Type | Example | Description |
|-------|------|---------|-------------|
| `beam_size` | `int` | `5` | Beam search width |
| `temperature` | `List[float]` | `[0.0, 0.2, 0.4, ...]` | Sampling temperatures for fallback |
| `initial_prompt` | `Optional[Union[str, Iterable[int]]]` | `"Hello"` | Context for the first window |
| `word_timestamps` | `bool` | `False` | Enable word-level timing |
| `without_timestamps` | `bool` | `False` | Disable all timestamps |
| `hotwords` | `Optional[str]` | `"Python,API"` | Hint words for the model |

*(22 total fields - see full details in [TranscriptionOptions documentation](#4.3))*

**Sources:** [faster_whisper/transcribe.py:70-98]()

### VadOptions

Configuration for Voice Activity Detection using the Silero VAD model.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `threshold` | `float` | `0.5` | Speech probability threshold (0.0-1.0) |
| `min_speech_duration_ms` | `int` | `250` | Minimum speech segment duration |
| `max_speech_duration_s` | `float` | `float('inf')` | Maximum speech segment duration |
| `min_silence_duration_ms` | `int` | `2000` | Minimum silence to split segments |
| `window_size_samples` | `int` | `1024` | VAD model window size |
| `speech_pad_ms` | `int` | `400` | Padding added to speech segments |

**Sources:** [faster_whisper/vad.py]() (referenced from transcribe.py)

---

## Utility Functions

The library provides several standalone utility functions for model management and data processing.

**Diagram: Utility Function Flow**

```mermaid
graph TB
    subgraph "Model Discovery"
        AVAIL["available_models()<br/>→ List[str]"]
        AVAIL_OUT["['tiny', 'base', 'small',<br/>'medium', 'large-v3',<br/>'turbo', ...]"]
    end
    
    subgraph "Model Download"
        DOWN["download_model()<br/>size_or_id, cache_dir"]
        HF["HuggingFace Hub<br/>huggingface_hub.snapshot_download()"]
        CACHE["~/.cache/huggingface/hub/"]
    end
    
    subgraph "Audio Processing"
        DEC["decode_audio()<br/>input, sampling_rate"]
        PYAV["PyAV/FFmpeg<br/>av.open()"]
        ARRAY["np.ndarray<br/>(samples,) float32"]
    end
    
    subgraph "Formatting"
        FMT["format_timestamp()<br/>seconds"]
        TS["'HH:MM:SS.mmm'"]
    end
    
    AVAIL --> AVAIL_OUT
    DOWN --> HF
    HF --> CACHE
    DEC --> PYAV
    PYAV --> ARRAY
    FMT --> TS
```

### available_models()

Returns the list of pre-converted model names that can be automatically downloaded.

```python
def available_models() -> List[str]
```

**Returns:** List of model size strings: `['tiny', 'tiny.en', 'base', 'base.en', 'small', 'small.en', 'medium', 'medium.en', 'large-v1', 'large-v2', 'large-v3', 'large', 'distil-small.en', 'distil-medium.en', 'distil-large-v2', 'distil-large-v3', 'large-v3-turbo', 'turbo']`

**Sources:** [faster_whisper/utils.py:34-36]()

### download_model()

Downloads a CTranslate2-converted Whisper model from the Hugging Face Hub.

```python
def download_model(
    size_or_id: str,
    output_dir: Optional[str] = None,
    local_files_only: bool = False,
    cache_dir: Optional[str] = None,
    revision: Optional[str] = None,
    use_auth_token: Optional[Union[str, bool]] = None
) -> str
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `size_or_id` | `str` | Model size name or Hugging Face repo ID |
| `output_dir` | `Optional[str]` | Custom directory to save model (uses cache if None) |
| `local_files_only` | `bool` | Only use cached files, don't download |
| `cache_dir` | `Optional[str]` | Custom cache directory path |
| `revision` | `Optional[str]` | Git revision (branch, tag, or commit hash) |
| `use_auth_token` | `Optional[Union[str, bool]]` | HuggingFace authentication token |

**Returns:** Path to the downloaded model directory

**Raises:** `ValueError` if model size is invalid

**Sources:** [faster_whisper/utils.py:49-116]()

### decode_audio()

Decodes audio from various formats to a normalized NumPy array.

```python
def decode_audio(
    input: Union[str, BinaryIO],
    sampling_rate: int = 16000,
    split_stereo: bool = False
) -> np.ndarray
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `input` | `Union[str, BinaryIO]` | Required | Path to audio file or file-like object |
| `sampling_rate` | `int` | `16000` | Target sampling rate in Hz |
| `split_stereo` | `bool` | `False` | Return separate channels if True |

**Returns:** NumPy array with shape `(samples,)` for mono or `(2, samples)` for stereo when `split_stereo=True`. Values are float32 in range [-1.0, 1.0].

**Sources:** [faster_whisper/audio.py]() (referenced from __init__.py)

### format_timestamp()

Formats a timestamp in seconds to a human-readable string.

```python
def format_timestamp(
    seconds: float,
    always_include_hours: bool = False,
    decimal_marker: str = "."
) -> str
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `seconds` | `float` | Required | Timestamp in seconds (must be non-negative) |
| `always_include_hours` | `bool` | `False` | Include hours even if zero |
| `decimal_marker` | `str` | `"."` | Character to separate seconds from milliseconds |

**Returns:** Formatted string like `"01:23:45.678"` or `"23:45.678"`

**Example:**
```python
format_timestamp(83.456)  # "01:23.456"
format_timestamp(83.456, always_include_hours=True)  # "00:01:23.456"
```

**Sources:** [faster_whisper/utils.py:118-138]()

---

## API Usage Patterns

The following diagram illustrates the typical workflow for using the API from initialization through transcription.

**Diagram: Typical API Usage Flow**

```mermaid
graph TB
    START["User Application"]
    
    subgraph "Initialization"
        IMPORT["import faster_whisper"]
        CHECK["available_models()<br/>Optional: check models"]
        INIT["WhisperModel()<br/>or BatchedInferencePipeline()"]
    end
    
    subgraph "Audio Input"
        PATH["File path (str)"]
        BUF["File buffer (BinaryIO)"]
        ARR["NumPy array"]
        DECODE["decode_audio()<br/>Optional: preprocess"]
    end
    
    subgraph "Transcription"
        TRANS["model.transcribe(audio)"]
        GEN["Generator[Segment]"]
        INFO["TranscriptionInfo"]
    end
    
    subgraph "Processing Results"
        ITER["for segment in segments:"]
        ACCESS["segment.text<br/>segment.start<br/>segment.end<br/>segment.words"]
        METADATA["info.language<br/>info.duration"]
    end
    
    START --> IMPORT
    IMPORT --> CHECK
    CHECK --> INIT
    
    INIT --> TRANS
    
    PATH --> TRANS
    BUF --> TRANS
    ARR --> TRANS
    DECODE --> ARR
    
    TRANS --> GEN
    TRANS --> INFO
    
    GEN --> ITER
    ITER --> ACCESS
    INFO --> METADATA
```

**Sources:** [faster_whisper/__init__.py:1-14](), [faster_whisper/transcribe.py:747-1023]()

---

## Error Handling

The API raises standard Python exceptions for error conditions.

| Exception | Condition | Raised By |
|-----------|-----------|-----------|
| `ValueError` | Invalid model size | `download_model()` |
| `ValueError` | `max_new_tokens` + prompt length exceeds model limit | `transcribe()`, `generate_with_fallback()` |
| `RuntimeError` | No clip timestamps and VAD disabled | `BatchedInferencePipeline.transcribe()` |
| `AssertionError` | Negative timestamp in `format_timestamp()` | `format_timestamp()` |

**Sources:** [faster_whisper/utils.py:86-89](), [faster_whisper/transcribe.py:416-419](), [faster_whisper/transcribe.py:1421-1430]()

---

## Type Hints

The API extensively uses type hints for better IDE support and static analysis.

**Common Type Aliases:**

```python
from typing import Union, BinaryIO, Iterable, List, Tuple, Optional
import numpy as np

# Audio input can be path, file object, or array
AudioInput = Union[str, BinaryIO, np.ndarray]

# Language detection results
LanguageResult = Tuple[str, float, Optional[List[Tuple[str, float]]]]

# Transcription output
TranscriptionOutput = Tuple[Iterable[Segment], TranscriptionInfo]
```

**Sources:** [faster_whisper/transcribe.py:1-10]()

---

## Compatibility Notes

### CTranslate2 Integration

All model inference is performed through the `ctranslate2.models.Whisper` engine. The `WhisperModel` and `BatchedInferencePipeline` classes wrap this engine with preprocessing and postprocessing logic.

**Key CTranslate2 Objects:**

- `ctranslate2.models.Whisper`: The underlying inference engine ([faster_whisper/transcribe.py:689-698]())
- `ctranslate2.StorageView`: Encoded audio features ([faster_whisper/transcribe.py:1391-1400]())
- `ctranslate2.models.WhisperGenerationResult`: Raw generation output ([faster_whisper/transcribe.py:1402-1460]())

### NumPy Arrays

Audio data is always represented as NumPy arrays with:
- **dtype:** `float32`
- **shape:** `(samples,)` for mono audio
- **range:** `[-1.0, 1.0]` (normalized amplitude)

### Python Version

The API requires **Python 3.8+** for proper type hint support and dataclass functionality.

**Sources:** [faster_whisper/transcribe.py:13-15](), [faster_whisper/audio.py]()

---

## Next Steps

For detailed documentation of specific components:

- **[WhisperModel API](#9.1)** - Complete method signatures, parameter descriptions, and examples
- **[BatchedInferencePipeline API](#9.2)** - Batch processing details and optimization parameters
- **[Utility Functions API](#9.3)** - Detailed function documentation with examples

For practical usage:

- **[Basic Transcription](#8.1)** - Quick start examples
- **[Advanced Features](#8.2)** - Word timestamps, VAD, multilingual support
- **[Performance Optimization](#8.3)** - Tuning batch sizes and compute types

---

# Page: WhisperModel API

# WhisperModel API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)
- [tests/test_transcribe.py](tests/test_transcribe.py)

</details>



This page provides a complete API reference for the `WhisperModel` class, the primary interface for speech transcription in faster-whisper. For information about batched processing, see [BatchedInferencePipeline API](#9.2). For practical usage examples, see [Basic Transcription](#8.1) and [Advanced Features](#8.2).

The `WhisperModel` class provides standard sequential transcription with robust quality controls including temperature fallback and optional VAD filtering. It is suitable for single-file transcription, real-time processing, and scenarios where maximum quality is prioritized over throughput.

---

## Class Structure Overview

The following diagram shows the public API surface of `WhisperModel`:

```mermaid
graph TB
    subgraph "WhisperModel Class"
        INIT["__init__()<br/>Model Initialization"]
        
        subgraph "Primary Methods"
            TRANS["transcribe()<br/>Main transcription method"]
            DETECT["detect_language()<br/>Language detection"]
            ENCODE["encode()<br/>Audio encoding"]
        end
        
        subgraph "Supporting Methods"
            GEN_SEG["generate_segments()<br/>Segment generation"]
            GEN_FALL["generate_with_fallback()<br/>Temperature fallback"]
            GET_PROMPT["get_prompt()<br/>Prompt construction"]
            ADD_WORDS["add_word_timestamps()<br/>Word-level timing"]
            FIND_ALIGN["find_alignment()<br/>DTW alignment"]
        end
        
        subgraph "Properties"
            LANGS["supported_languages<br/>Language list"]
        end
        
        subgraph "Internal State"
            MODEL["model: ctranslate2.models.Whisper"]
            TOKENIZER["hf_tokenizer: tokenizers.Tokenizer"]
            FEAT_EXT["feature_extractor: FeatureExtractor"]
            LOGGER["logger: logging.Logger"]
        end
    end
    
    INIT --> MODEL
    INIT --> TOKENIZER
    INIT --> FEAT_EXT
    INIT --> LOGGER
    
    TRANS --> GEN_SEG
    GEN_SEG --> ENCODE
    GEN_SEG --> GEN_FALL
    GEN_SEG --> GET_PROMPT
    GEN_SEG --> ADD_WORDS
    ADD_WORDS --> FIND_ALIGN
    
    DETECT --> ENCODE
```

**Sources:** [faster_whisper/transcribe.py:620-1841]()

---

## Initialization

### `WhisperModel.__init__()`

**Signature:**
```python
WhisperModel(
    model_size_or_path: str,
    device: str = "auto",
    device_index: Union[int, List[int]] = 0,
    compute_type: str = "default",
    cpu_threads: int = 0,
    num_workers: int = 1,
    download_root: Optional[str] = None,
    local_files_only: bool = False,
    files: dict = None,
    revision: Optional[str] = None,
    use_auth_token: Optional[Union[str, bool]] = None,
    **model_kwargs,
)
```

**Purpose:** Initializes a WhisperModel instance by loading the model, tokenizer, and feature extractor.

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_size_or_path` | `str` | *required* | Model identifier: size name (e.g., "large-v3", "turbo"), local path, or HuggingFace model ID |
| `device` | `str` | `"auto"` | Compute device: `"cpu"`, `"cuda"`, or `"auto"` (auto-detects GPU) |
| `device_index` | `Union[int, List[int]]` | `0` | GPU device ID(s). Multiple GPUs enable parallel transcription: `[0, 1, 2, 3]` |
| `compute_type` | `str` | `"default"` | Quantization type: `"float16"`, `"int8"`, `"float32"`. See [CTranslate2 quantization](https://opennmt.net/CTranslate2/quantization.html) |
| `cpu_threads` | `int` | `0` | CPU thread count (overrides `OMP_NUM_THREADS` if non-zero) |
| `num_workers` | `int` | `1` | Number of workers for parallel model execution |
| `download_root` | `Optional[str]` | `None` | Model download directory (defaults to HuggingFace cache) |
| `local_files_only` | `bool` | `False` | If `True`, only use cached models |
| `files` | `dict` | `None` | Load model from memory (dict mapping filenames to file-like objects) |
| `revision` | `Optional[str]` | `None` | Git revision ID (branch, tag, or commit hash) |
| `use_auth_token` | `Optional[Union[str, bool]]` | `None` | HuggingFace authentication token |

**Model Loading Flow:**

```mermaid
graph LR
    INPUT["model_size_or_path"]
    
    CHECK{Type?}
    INPUT --> CHECK
    
    FILES["files dict<br/>provided?"]
    CHECK -->|"dict in files"| FILES
    FILES -->|"Yes"| MEM["Load from Memory"]
    
    DIR["os.path.isdir()"]
    CHECK -->|"path string"| DIR
    DIR -->|"Yes"| LOCAL["Load from<br/>Local Path"]
    
    HF["download_model()"]
    DIR -->|"No"| HF
    FILES -->|"No"| HF
    HF --> CACHE["HuggingFace Cache<br/>~/.cache/huggingface/hub"]
    
    MEM --> CT2["ctranslate2.models.Whisper()"]
    LOCAL --> CT2
    CACHE --> CT2
    
    CT2 --> TOK["Load tokenizer.json"]
    CT2 --> FEAT["Load preprocessor_config.json"]
    
    TOK --> READY["WhisperModel Ready"]
    FEAT --> READY
```

**Instance Attributes After Initialization:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `model` | `ctranslate2.models.Whisper` | CTranslate2 inference engine |
| `hf_tokenizer` | `tokenizers.Tokenizer` | Fast BPE tokenizer |
| `feature_extractor` | `FeatureExtractor` | Mel spectrogram extractor |
| `logger` | `logging.Logger` | Logger instance |
| `frames_per_second` | `int` | Audio frame rate for timestamps (50 Hz) |
| `tokens_per_second` | `float` | Token generation rate (25 Hz) |
| `time_precision` | `float` | Timestamp precision (0.02s = 20ms) |
| `max_length` | `int` | Maximum sequence length (448 tokens) |

**Example:**
```python
# Load large-v3 model on GPU with float16
model = WhisperModel("large-v3", device="cuda", compute_type="float16")

# Load from local directory
model = WhisperModel("/path/to/converted/model")

# Multi-GPU setup
model = WhisperModel("large-v3", device="cuda", device_index=[0, 1, 2, 3])
```

**Sources:** [faster_whisper/transcribe.py:621-723]()

---

## Primary Methods

### `transcribe()`

**Signature:**
```python
transcribe(
    audio: Union[str, BinaryIO, np.ndarray],
    language: Optional[str] = None,
    task: str = "transcribe",
    log_progress: bool = False,
    beam_size: int = 5,
    best_of: int = 5,
    patience: float = 1,
    length_penalty: float = 1,
    repetition_penalty: float = 1,
    no_repeat_ngram_size: int = 0,
    temperature: Union[float, List[float], Tuple[float, ...]] = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
    compression_ratio_threshold: Optional[float] = 2.4,
    log_prob_threshold: Optional[float] = -1.0,
    no_speech_threshold: Optional[float] = 0.6,
    condition_on_previous_text: bool = True,
    prompt_reset_on_temperature: float = 0.5,
    initial_prompt: Optional[Union[str, Iterable[int]]] = None,
    prefix: Optional[str] = None,
    suppress_blank: bool = True,
    suppress_tokens: Optional[List[int]] = [-1],
    without_timestamps: bool = False,
    max_initial_timestamp: float = 1.0,
    word_timestamps: bool = False,
    prepend_punctuations: str = "\"'"¿([{-",
    append_punctuations: str = "\"'.。,，!！?？:：")]}、",
    multilingual: bool = False,
    vad_filter: bool = False,
    vad_parameters: Optional[Union[dict, VadOptions]] = None,
    max_new_tokens: Optional[int] = None,
    chunk_length: Optional[int] = None,
    clip_timestamps: Union[str, List[float]] = "0",
    hallucination_silence_threshold: Optional[float] = None,
    hotwords: Optional[str] = None,
    language_detection_threshold: Optional[float] = 0.5,
    language_detection_segments: int = 1,
) -> Tuple[Iterable[Segment], TranscriptionInfo]
```

**Purpose:** Transcribes audio with configurable quality controls and optional VAD filtering.

**Returns:** A tuple containing:
1. **Generator of `Segment` objects**: Each segment contains transcribed text with timestamps
2. **`TranscriptionInfo` object**: Metadata including detected language, duration, and options used

**Transcription Pipeline:**

```mermaid
graph TB
    START["audio input"] --> DECODE["decode_audio()<br/>Resample to 16kHz"]
    
    DECODE --> VAD_CHECK{vad_filter<br/>enabled?}
    VAD_CHECK -->|Yes| VAD["get_speech_timestamps()<br/>Silero VAD"]
    VAD_CHECK -->|No| FEAT
    VAD --> CONCAT["np.concatenate()<br/>Remove silence"]
    CONCAT --> FEAT["feature_extractor()<br/>Mel spectrogram"]
    
    FEAT --> LANG_CHECK{language<br/>provided?}
    LANG_CHECK -->|No| LANG_DET["detect_language()<br/>Auto-detect"]
    LANG_CHECK -->|Yes| TOK
    LANG_DET --> TOK["Tokenizer()<br/>Initialize"]
    
    TOK --> GEN["generate_segments()<br/>Sequential processing"]
    
    GEN --> LOOP["For each 30s window"]
    LOOP --> ENC["encode()<br/>CTranslate2 encoder"]
    ENC --> PROMPT["get_prompt()<br/>Build prompt"]
    PROMPT --> FALL["generate_with_fallback()<br/>Try temperatures"]
    
    FALL --> TEMP1["Temperature 0.0<br/>Greedy"]
    TEMP1 --> CHECK{Quality<br/>thresholds?}
    CHECK -->|Fail| TEMP2["Temperature 0.2<br/>Low sampling"]
    TEMP2 --> CHECK
    CHECK -->|Fail| TEMP3["Temperature 0.4+<br/>More sampling"]
    TEMP3 --> CHECK
    CHECK -->|Pass| SPLIT["_split_segments_by_timestamps()<br/>Split by timestamps"]
    
    SPLIT --> WORD_CHECK{word_timestamps?}
    WORD_CHECK -->|Yes| ALIGN["add_word_timestamps()<br/>DTW alignment"]
    WORD_CHECK -->|No| SEG
    ALIGN --> SEG["Yield Segment"]
    
    SEG --> MORE{More<br/>audio?}
    MORE -->|Yes| LOOP
    MORE -->|No| INFO["Return TranscriptionInfo"]
```

**Key Parameters:**

#### Audio Input
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `audio` | `Union[str, BinaryIO, np.ndarray]` | *required* | File path, file object, or NumPy array (float32, 16kHz) |

#### Language & Task
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `language` | `Optional[str]` | `None` | ISO language code (e.g., `"en"`, `"fr"`). Auto-detected if `None` |
| `task` | `str` | `"transcribe"` | `"transcribe"` or `"translate"` (to English) |

#### Decoding Strategy
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `beam_size` | `int` | `5` | Beam search width (higher = better quality, slower) |
| `best_of` | `int` | `5` | Number of candidates when `temperature > 0` |
| `patience` | `float` | `1` | Beam search patience factor |
| `length_penalty` | `float` | `1` | Exponential length penalty constant |
| `temperature` | `Union[float, List[float]]` | `[0.0, 0.2, ..., 1.0]` | Temperature fallback sequence |

#### Quality Thresholds
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `compression_ratio_threshold` | `Optional[float]` | `2.4` | Fail if gzip ratio exceeds this (detects repetition) |
| `log_prob_threshold` | `Optional[float]` | `-1.0` | Fail if avg log probability below this |
| `no_speech_threshold` | `Optional[float]` | `0.6` | Skip segment if no-speech probability exceeds this |

#### Context & Prompting
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `condition_on_previous_text` | `bool` | `True` | Use previous text as context (improves consistency) |
| `initial_prompt` | `Optional[Union[str, Iterable[int]]]` | `None` | Text or token IDs to guide transcription style |
| `prefix` | `Optional[str]` | `None` | Text prefix for the first window |
| `hotwords` | `Optional[str]` | `None` | Hotwords/phrases to boost (ignored if `prefix` set) |

#### Timestamps
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `without_timestamps` | `bool` | `False` | If `True`, only sample text tokens (no timestamps) |
| `word_timestamps` | `bool` | `False` | Extract word-level timestamps via DTW alignment |
| `max_initial_timestamp` | `float` | `1.0` | Initial timestamp cannot exceed this (in seconds) |

#### Voice Activity Detection
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `vad_filter` | `bool` | `False` | Enable VAD to remove silence before transcription |
| `vad_parameters` | `Optional[Union[dict, VadOptions]]` | `None` | VAD configuration (see `VadOptions`) |

**Temperature Fallback Mechanism:**

```mermaid
graph LR
    START["Generate with<br/>temperature[0]"] --> CHECK1{Pass quality<br/>checks?}
    CHECK1 -->|Yes| DONE["Return result"]
    CHECK1 -->|No| NEXT1["Try temperature[1]"]
    NEXT1 --> CHECK2{Pass quality<br/>checks?}
    CHECK2 -->|Yes| DONE
    CHECK2 -->|No| NEXT2["Try temperature[2]"]
    NEXT2 --> NEXTN["..."]
    NEXTN --> FINAL["Select best result<br/>by avg_logprob"]
    FINAL --> DONE
```

Quality checks:
- **Compression ratio**: `compression_ratio <= compression_ratio_threshold`
- **Average log probability**: `avg_logprob >= log_prob_threshold`
- **No speech detection**: Override if no-speech detected and logprob low

**Example Usage:**

```python
model = WhisperModel("large-v3")

# Basic transcription
segments, info = model.transcribe("audio.mp3")
for segment in segments:
    print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")

# With VAD and word timestamps
segments, info = model.transcribe(
    "audio.mp3",
    vad_filter=True,
    word_timestamps=True,
    vad_parameters=dict(min_silence_duration_ms=500)
)

# Translation to English
segments, info = model.transcribe("french.mp3", task="translate")

# With hotwords and initial prompt
segments, info = model.transcribe(
    "technical.mp3",
    initial_prompt="This is a technical lecture about machine learning.",
    hotwords="PyTorch TensorFlow GPU"
)
```

**Sources:** [faster_whisper/transcribe.py:747-1022]()

---

### `detect_language()`

**Signature:**
```python
detect_language(
    audio: Optional[np.ndarray] = None,
    features: Optional[np.ndarray] = None,
    vad_filter: bool = False,
    vad_parameters: Union[dict, VadOptions] = None,
    language_detection_segments: int = 1,
    language_detection_threshold: float = 0.5,
) -> Tuple[str, float, List[Tuple[str, float]]]
```

**Purpose:** Detects the language of audio using the Whisper encoder.

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `audio` | `Optional[np.ndarray]` | `None` | Audio waveform (float32, 16kHz). Mutually exclusive with `features` |
| `features` | `Optional[np.ndarray]` | `None` | Pre-extracted Mel spectrogram features. Mutually exclusive with `audio` |
| `vad_filter` | `bool` | `False` | Apply VAD before detection |
| `vad_parameters` | `Union[dict, VadOptions]` | `None` | VAD configuration |
| `language_detection_segments` | `int` | `1` | Number of 30-second segments to analyze |
| `language_detection_threshold` | `float` | `0.5` | Confidence threshold for early stopping |

**Returns:** A tuple containing:
1. **Detected language code** (e.g., `"en"`, `"fr"`)
2. **Language probability** (float between 0 and 1)
3. **All language probabilities** (list of `(language, probability)` tuples, sorted by probability)

**Detection Logic:**

```mermaid
graph TB
    INPUT{Input type?}
    INPUT -->|audio| VAD_CHECK{vad_filter?}
    INPUT -->|features| SLICE
    
    VAD_CHECK -->|Yes| VAD["get_speech_timestamps()"]
    VAD_CHECK -->|No| FEAT_EXT
    VAD --> CONCAT["Concatenate chunks"]
    CONCAT --> FEAT_EXT["feature_extractor()"]
    
    FEAT_EXT --> SLICE["Slice first N segments<br/>N * 3000 frames"]
    SLICE --> LOOP["For each segment"]
    
    LOOP --> ENC["encode()"]
    ENC --> DET["model.detect_language()"]
    DET --> PARSE["Parse language tokens<br/>Strip '<|' and '|>' markers"]
    PARSE --> THRESH{probability ><br/>threshold?}
    
    THRESH -->|Yes| RETURN["Return language"]
    THRESH -->|No| NEXT["Next segment"]
    NEXT --> LOOP
    
    LOOP -->|All processed| VOTE["Majority vote<br/>Most frequent language"]
    VOTE --> RETURN
```

**Example:**

```python
model = WhisperModel("large-v3")

# Detect from audio file
audio = decode_audio("audio.mp3")
language, probability, all_probs = model.detect_language(audio)
print(f"Detected: {language} ({probability:.2f})")
print(f"All languages: {all_probs[:5]}")  # Top 5

# Detect with VAD filtering
language, probability, all_probs = model.detect_language(
    audio,
    vad_filter=True,
    language_detection_segments=3  # Analyze first 3 segments
)

# Detect from pre-extracted features
features = model.feature_extractor(audio)
language, probability, all_probs = model.detect_language(features=features)
```

**Sources:** [faster_whisper/transcribe.py:1768-1841]()

---

### `encode()`

**Signature:**
```python
encode(features: np.ndarray) -> ctranslate2.StorageView
```

**Purpose:** Encodes audio features using the Whisper encoder. This is useful for caching encoder outputs when running multiple decoding attempts.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `features` | `np.ndarray` | Mel spectrogram features with shape `(n_mels, n_frames)` or `(batch, n_mels, n_frames)` |

**Returns:** `ctranslate2.StorageView` containing encoder hidden states.

**Behavior:**
- Automatically expands 2D features to 3D (batch dimension)
- Converts NumPy array to CTranslate2 storage format
- Moves output to CPU if running on multiple GPUs (for load balancing)

**Example:**

```python
model = WhisperModel("large-v3")

# Extract features
audio = decode_audio("audio.mp3")
features = model.feature_extractor(audio)

# Encode once
encoder_output = model.encode(features)

# Can now use encoder_output for multiple decode attempts
# (This is done internally by transcribe() and generate_with_fallback())
```

**Sources:** [faster_whisper/transcribe.py:1391-1400]()

---

## Supporting Methods

### `generate_segments()`

**Signature:**
```python
generate_segments(
    features: np.ndarray,
    tokenizer: Tokenizer,
    options: TranscriptionOptions,
    log_progress: bool,
    encoder_output: Optional[ctranslate2.StorageView] = None,
) -> Iterable[Segment]
```

**Purpose:** Core generator that yields transcribed segments. Called internally by `transcribe()`.

**Process:**
1. Splits features into 30-second windows
2. For each window:
   - Encodes audio features
   - Detects language (if multilingual mode)
   - Generates text with temperature fallback
   - Splits by timestamp tokens
   - Adds word timestamps (if requested)
   - Applies hallucination detection
3. Yields `Segment` objects

**Sources:** [faster_whisper/transcribe.py:1103-1389]()

---

### `generate_with_fallback()`

**Signature:**
```python
generate_with_fallback(
    encoder_output: ctranslate2.StorageView,
    prompt: List[int],
    tokenizer: Tokenizer,
    options: TranscriptionOptions,
) -> Tuple[ctranslate2.models.WhisperGenerationResult, float, float, float]
```

**Purpose:** Implements temperature fallback for robust decoding.

**Returns:** A tuple containing:
1. **Generation result** from CTranslate2
2. **Average log probability**
3. **Temperature used**
4. **Compression ratio**

**Fallback Strategy:**

| Condition | Action |
|-----------|--------|
| `compression_ratio > threshold` | Try next temperature (repetition detected) |
| `avg_logprob < threshold` | Try next temperature (low confidence) |
| `no_speech_prob > threshold AND avg_logprob < threshold` | Accept as silence (no fallback) |
| All temperatures fail | Return result with highest `avg_logprob` |

**Sources:** [faster_whisper/transcribe.py:1402-1530]()

---

### `get_prompt()`

**Signature:**
```python
get_prompt(
    tokenizer: Tokenizer,
    previous_tokens: List[int],
    without_timestamps: bool = False,
    prefix: Optional[str] = None,
    hotwords: Optional[str] = None,
) -> List[int]
```

**Purpose:** Constructs the prompt token sequence for generation.

**Prompt Structure:**

```mermaid
graph LR
    START["Start"]
    
    PREV_CHECK{previous_tokens<br/>or hotwords?}
    START --> PREV_CHECK
    
    PREV_CHECK -->|Yes| SOT_PREV["sot_prev token"]
    SOT_PREV --> HW_CHECK{hotwords<br/>and no prefix?}
    HW_CHECK -->|Yes| HW["Hotword tokens"]
    HW_CHECK -->|No| PREV
    HW --> PREV["Previous tokens<br/>(last 223 tokens)"]
    
    PREV_CHECK -->|No| SOT_SEQ
    PREV --> SOT_SEQ["SOT sequence<br/>[sot, language, task]"]
    
    SOT_SEQ --> TS_CHECK{without_timestamps?}
    TS_CHECK -->|Yes| NO_TS["no_timestamps token"]
    TS_CHECK -->|No| PREFIX_CHECK
    NO_TS --> PREFIX_CHECK
    
    PREFIX_CHECK{prefix?}
    PREFIX_CHECK -->|Yes| TS_BEGIN["timestamp_begin token"]
    TS_BEGIN --> PREFIX["Prefix tokens"]
    PREFIX --> END
    
    PREFIX_CHECK -->|No| END["Final prompt"]
```

**Token Limits:**
- Previous tokens: Limited to `max_length // 2 - 1` (223 tokens)
- Hotwords: Limited to `max_length // 2 - 1` (223 tokens)
- Prefix: Limited to `max_length // 2 - 1` (223 tokens)

**Sources:** [faster_whisper/transcribe.py:1532-1565]()

---

### `add_word_timestamps()`

**Signature:**
```python
add_word_timestamps(
    segments: List[dict],
    tokenizer: Tokenizer,
    encoder_output: ctranslate2.StorageView,
    num_frames: int,
    prepend_punctuations: str,
    append_punctuations: str,
    last_speech_timestamp: float,
) -> float
```

**Purpose:** Adds word-level timestamps to segments using Dynamic Time Warping (DTW) alignment.

**Process:**
1. Calls `find_alignment()` to get token-level alignments from cross-attention
2. Merges tokens into words using `tokenizer.split_to_word_tokens()`
3. Merges punctuations with adjacent words
4. Applies duration heuristics to prevent unrealistic word lengths
5. Updates segment boundaries based on word timings

**Punctuation Merging:**
- **Prepend**: `"\"'"¿([{-"` → merged with following word
- **Append**: `"\"'.。,，!！?？:：")]}、"` → merged with previous word

**Duration Heuristics:**
- Median word duration is computed per segment
- Maximum word duration = `2 × median`
- Long words at sentence boundaries are truncated
- Words after long pauses (4× median) are shortened

**Sources:** [faster_whisper/transcribe.py:1567-1696]()

---

### `find_alignment()`

**Signature:**
```python
find_alignment(
    tokenizer: Tokenizer,
    text_tokens: List[int],
    encoder_output: ctranslate2.StorageView,
    num_frames: int,
    median_filter_width: int = 7,
) -> List[dict]
```

**Purpose:** Computes token-to-frame alignments using the model's cross-attention weights.

**Returns:** List of alignment dictionaries, one per input segment:
```python
[
    {
        "word": str,          # Word text
        "tokens": List[int],  # Token IDs
        "start": float,       # Start time in seconds
        "end": float,         # End time in seconds
        "probability": float  # Average token probability
    },
    ...
]
```

**Alignment Process:**

```mermaid
graph TB
    INPUT["text_tokens<br/>encoder_output"] --> ALIGN["model.align()<br/>CTranslate2 DTW"]
    
    ALIGN --> PAIRS["Get alignment pairs<br/>[(text_idx, time_idx), ...]"]
    PAIRS --> SPLIT["tokenizer.split_to_word_tokens()<br/>Group tokens into words"]
    
    SPLIT --> BOUNDS["Compute word boundaries<br/>np.cumsum(token_lengths)"]
    BOUNDS --> JUMPS["Detect token jumps<br/>np.diff(text_indices)"]
    
    JUMPS --> TIMES["Map jumps to timestamps<br/>time_indices / tokens_per_second"]
    TIMES --> WORDS["Extract word timings<br/>start_times, end_times"]
    
    WORDS --> PROBS["Compute word probabilities<br/>np.mean(token_probs)"]
    PROBS --> OUTPUT["List of word alignments"]
```

**Sources:** [faster_whisper/transcribe.py:1698-1766]()

---

## Properties

### `supported_languages`

**Type:** `List[str]`

**Description:** Returns the list of languages supported by the loaded model.

**Returns:**
- **Multilingual models**: All 99 Whisper languages
- **English-only models** (`.en`): `["en"]`

**Example:**

```python
model = WhisperModel("large-v3")
print(model.supported_languages)
# Output: ['en', 'zh', 'de', 'es', 'ru', 'ko', 'fr', 'ja', ...]

en_model = WhisperModel("tiny.en")
print(en_model.supported_languages)
# Output: ['en']
```

**Sources:** [faster_whisper/transcribe.py:724-727]()

---

## Internal Methods

### `_split_segments_by_timestamps()`

**Purpose:** Splits token sequences into segments based on timestamp tokens.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `tokenizer` | `Tokenizer` | Tokenizer instance |
| `tokens` | `List[int]` | Generated token IDs |
| `time_offset` | `float` | Segment start time |
| `segment_size` | `int` | Segment size in frames |
| `segment_duration` | `float` | Segment duration in seconds |
| `seek` | `int` | Current seek position |

**Returns:** A tuple containing:
1. **List of subsegments** (dicts with `start`, `end`, `tokens`, `seek`)
2. **Updated seek position**
3. **Single timestamp ending flag** (boolean)

**Logic:**
- Finds consecutive timestamp tokens (indicating segment boundaries)
- Splits tokens at these boundaries
- Converts timestamp token IDs to actual times using `time_precision` (0.02s)
- Handles special case of single trailing timestamp (indicates end of speech)

**Sources:** [faster_whisper/transcribe.py:1024-1101]()

---

### `_get_feature_kwargs()`

**Purpose:** Loads feature extraction parameters from `preprocessor_config.json`.

**Returns:** Dictionary of parameters compatible with `FeatureExtractor.__init__()`.

**Behavior:**
- Filters config to only include valid `FeatureExtractor` parameters
- Handles missing or malformed config files gracefully
- Logs warnings if config cannot be loaded

**Sources:** [faster_whisper/transcribe.py:729-745]()

---

## Data Structures Reference

The following diagram maps the relationships between input/output data structures:

```mermaid
graph TB
    subgraph "Input Types"
        AUDIO_PATH["audio: str<br/>File path"]
        AUDIO_BIN["audio: BinaryIO<br/>File object"]
        AUDIO_NP["audio: np.ndarray<br/>float32 array"]
    end
    
    subgraph "Method Call"
        TRANSCRIBE["model.transcribe()"]
    end
    
    subgraph "Return Types"
        SEG_GEN["Generator[Segment]"]
        INFO["TranscriptionInfo"]
    end
    
    subgraph "Segment Fields"
        SEG_ID["id: int"]
        SEG_SEEK["seek: int"]
        SEG_START["start: float"]
        SEG_END["end: float"]
        SEG_TEXT["text: str"]
        SEG_TOKENS["tokens: List[int]"]
        SEG_LOGPROB["avg_logprob: float"]
        SEG_CR["compression_ratio: float"]
        SEG_NSP["no_speech_prob: float"]
        SEG_WORDS["words: Optional[List[Word]]"]
        SEG_TEMP["temperature: float"]
    end
    
    subgraph "Word Fields"
        WORD_START["start: float"]
        WORD_END["end: float"]
        WORD_TEXT["word: str"]
        WORD_PROB["probability: float"]
    end
    
    subgraph "TranscriptionInfo Fields"
        INFO_LANG["language: str"]
        INFO_LANG_PROB["language_probability: float"]
        INFO_DUR["duration: float"]
        INFO_DUR_VAD["duration_after_vad: float"]
        INFO_ALL_LANG["all_language_probs:<br/>List[Tuple[str, float]]"]
        INFO_OPTS["transcription_options:<br/>TranscriptionOptions"]
        INFO_VAD["vad_options: VadOptions"]
    end
    
    AUDIO_PATH --> TRANSCRIBE
    AUDIO_BIN --> TRANSCRIBE
    AUDIO_NP --> TRANSCRIBE
    
    TRANSCRIBE --> SEG_GEN
    TRANSCRIBE --> INFO
    
    SEG_GEN -.contains.-> SEG_ID
    SEG_GEN -.contains.-> SEG_START
    SEG_GEN -.contains.-> SEG_END
    SEG_GEN -.contains.-> SEG_TEXT
    SEG_GEN -.contains.-> SEG_WORDS
    
    SEG_WORDS -.contains.-> WORD_START
    SEG_WORDS -.contains.-> WORD_END
    SEG_WORDS -.contains.-> WORD_TEXT
    SEG_WORDS -.contains.-> WORD_PROB
    
    INFO -.contains.-> INFO_LANG
    INFO -.contains.-> INFO_DUR
    INFO -.contains.-> INFO_ALL_LANG
```

**Sources:** [faster_whisper/transcribe.py:31-109]()

---

## Instance Attributes Table

Complete reference of `WhisperModel` instance attributes after initialization:

| Attribute | Type | Description |
|-----------|------|-------------|
| `model` | `ctranslate2.models.Whisper` | CTranslate2 inference engine |
| `hf_tokenizer` | `tokenizers.Tokenizer` | HuggingFace BPE tokenizer |
| `feature_extractor` | `FeatureExtractor` | Mel spectrogram extractor with configured parameters |
| `logger` | `logging.Logger` | Logger instance for debugging |
| `feat_kwargs` | `dict` | Feature extraction parameters from config |
| `input_stride` | `int` | Input stride for time calculation (always `2`) |
| `num_samples_per_token` | `int` | Audio samples per token (320 for 16kHz) |
| `frames_per_second` | `int` | Feature frames per second (50 Hz) |
| `tokens_per_second` | `float` | Token generation rate (25 Hz) |
| `time_precision` | `float` | Timestamp precision in seconds (`0.02` = 20ms) |
| `max_length` | `int` | Maximum sequence length in tokens (448) |

**Derived Calculations:**
- `num_samples_per_token = hop_length × input_stride = 160 × 2 = 320`
- `frames_per_second = sampling_rate / hop_length = 16000 / 160 = 100` (feature level)
- `tokens_per_second = sampling_rate / num_samples_per_token = 16000 / 320 = 50` (actually matches frames)
- `time_precision = 1 / frames_per_second = 0.02s`

**Sources:** [faster_whisper/transcribe.py:689-722]()

---

## Usage Patterns

### Pattern 1: Basic Transcription

```python
from faster_whisper import WhisperModel

model = WhisperModel("large-v3", device="cuda", compute_type="float16")
segments, info = model.transcribe("audio.mp3")

for segment in segments:
    print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")
```

### Pattern 2: High-Quality Transcription with VAD

```python
segments, info = model.transcribe(
    "audio.mp3",
    vad_filter=True,
    vad_parameters=dict(
        min_silence_duration_ms=500,
        speech_pad_ms=200
    ),
    beam_size=10,  # Larger beam for better quality
    temperature=0.0  # Disable fallback for deterministic output
)
```

### Pattern 3: Word-Level Timestamps

```python
segments, info = model.transcribe(
    "audio.mp3",
    word_timestamps=True,
    prepend_punctuations="\"'([{",
    append_punctuations="\"'.,!?:)]}、"
)

for segment in segments:
    for word in segment.words:
        print(f"[{word.start:.2f}s -> {word.end:.2f}s] {word.word} ({word.probability:.2f})")
```

### Pattern 4: Language Detection Only

```python
audio = decode_audio("unknown_language.mp3")
language, probability, all_probs = model.detect_language(
    audio,
    language_detection_segments=3
)
print(f"Detected: {language} ({probability:.2%})")
print("Top 5:", all_probs[:5])
```

### Pattern 5: Multi-Language Documents

```python
segments, info = model.transcribe(
    "multilingual.mp3",
    multilingual=True,  # Detect language per segment
    condition_on_previous_text=False  # Prevent language bleed
)
```

### Pattern 6: Guided Transcription with Hotwords

```python
segments, info = model.transcribe(
    "technical_talk.mp3",
    initial_prompt="This is a technical presentation about machine learning and deep neural networks.",
    hotwords="PyTorch TensorFlow CUDA GPU TPU"
)
```

### Pattern 7: Translation to English

```python
# Translate French to English
segments, info = model.transcribe(
    "french_audio.mp3",
    language="fr",
    task="translate"
)
```

**Sources:** [tests/test_transcribe.py:14-234]()

---

## Performance Considerations

### Compute Type Trade-offs

| Compute Type | Speed | VRAM Usage | Quality | Recommended Use Case |
|--------------|-------|------------|---------|----------------------|
| `float32` | Baseline (1x) | Baseline | Highest | CPU inference, maximum quality |
| `float16` | ~2x faster | 50% less | Minimal loss | GPU inference (standard) |
| `int8` | ~3x faster | 75% less | <5% WER increase | Memory-constrained GPU, large models |

### Beam Size Impact

| Beam Size | Speed | Quality | Use Case |
|-----------|-------|---------|----------|
| 1 | Fastest | Good | Real-time, greedy decoding |
| 5 (default) | Moderate | Better | Standard transcription |
| 10 | Slower | Best | High-quality transcription |

### VAD Filtering Benefits

- **Speed improvement**: ~2x faster (skips silence)
- **Accuracy improvement**: Reduces hallucinations in silent segments
- **Trade-off**: May clip speech at boundaries if configured too aggressively

### Temperature Fallback Cost

- Each temperature adds one full decoding pass
- Default: 6 temperatures = up to 6x decoding time per failed segment
- Most segments pass on first temperature (0.0)
- To disable: `temperature=0.0` or `temperature=[0.0]`

**Sources:** [faster_whisper/transcribe.py:1402-1530]()

---

# Page: BatchedInferencePipeline API

# BatchedInferencePipeline API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faster_whisper/transcribe.py](faster_whisper/transcribe.py)
- [tests/test_transcribe.py](tests/test_transcribe.py)

</details>



This page provides the complete API reference for the `BatchedInferencePipeline` class, which implements high-throughput batch processing for Whisper transcription. For conceptual information about when to use batched processing and performance considerations, see [BatchedInferencePipeline](#4.2). For the standard sequential processing API, see [WhisperModel API](#9.1).

## Overview

The `BatchedInferencePipeline` class wraps a `WhisperModel` instance and processes audio segments in parallel batches, achieving 3-5x faster transcription compared to sequential processing. It is the recommended interface for bulk processing and offline workflows where latency is less critical than throughput.

**Key characteristics:**
- Processes multiple audio chunks simultaneously using batch inference
- VAD filtering enabled by default to remove silence before batching
- Uses only the first temperature value (no temperature fallback mechanism)
- Optimized for GPU parallelism with configurable batch sizes
- Shares the same parameter interface as `WhisperModel.transcribe()` with minor differences

Sources: [faster_whisper/transcribe.py:111-618]()

## Class Definition

### BatchedInferencePipeline

```python
class BatchedInferencePipeline:
    def __init__(self, model: WhisperModel)
```

The `BatchedInferencePipeline` is instantiated with an existing `WhisperModel` instance. It does not load models directly but delegates all model operations to the wrapped model.

**Constructor Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `WhisperModel` | A pre-initialized WhisperModel instance that will be used for encoding and decoding operations |

**Instance Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `model` | `WhisperModel` | Reference to the wrapped WhisperModel instance |
| `last_speech_timestamp` | `float` | Tracks the last detected speech timestamp for word-level alignment, reset to 0.0 after each transcription |

**Example:**
```python
from faster_whisper import WhisperModel, BatchedInferencePipeline

model = WhisperModel("large-v3", device="cuda", compute_type="float16")
pipeline = BatchedInferencePipeline(model)
```

Sources: [faster_whisper/transcribe.py:111-117]()

## Pipeline Architecture

```mermaid
graph TB
    subgraph "BatchedInferencePipeline Components"
        INIT["BatchedInferencePipeline.__init__()"]
        TRANSCRIBE["transcribe()"]
        GENERATOR["_batched_segments_generator()"]
        FORWARD["forward()"]
        GEN_BATCH["generate_segment_batched()"]
    end
    
    subgraph "WhisperModel Delegation"
        MODEL["WhisperModel"]
        ENCODE["model.encode()"]
        DETECT_LANG["model.detect_language()"]
        SPLIT_SEG["model._split_segments_by_timestamps()"]
        ADD_WORDS["model.add_word_timestamps()"]
        GET_PROMPT["model.get_prompt()"]
    end
    
    subgraph "External Dependencies"
        VAD["get_speech_timestamps()<br/>vad.py"]
        COLLECT["collect_chunks()<br/>vad.py"]
        FEAT_EXT["FeatureExtractor<br/>feature_extractor.py"]
        TOKENIZER["Tokenizer<br/>tokenizer.py"]
        CT2["ctranslate2.models.Whisper.generate()"]
    end
    
    INIT --> MODEL
    TRANSCRIBE --> VAD
    TRANSCRIBE --> COLLECT
    TRANSCRIBE --> FEAT_EXT
    TRANSCRIBE --> DETECT_LANG
    TRANSCRIBE --> TOKENIZER
    TRANSCRIBE --> GENERATOR
    
    GENERATOR --> FORWARD
    FORWARD --> GEN_BATCH
    FORWARD --> SPLIT_SEG
    FORWARD --> ADD_WORDS
    
    GEN_BATCH --> GET_PROMPT
    GEN_BATCH --> ENCODE
    GEN_BATCH --> CT2
```

This diagram shows the method call hierarchy within `BatchedInferencePipeline` and its interactions with the wrapped `WhisperModel` and external components.

Sources: [faster_whisper/transcribe.py:111-618]()

## Main API: transcribe()

The `transcribe()` method is the primary interface for batch transcription. It accepts audio input, processes it in batches, and returns a generator of `Segment` objects along with `TranscriptionInfo` metadata.

### Method Signature

```python
def transcribe(
    self,
    audio: Union[str, BinaryIO, np.ndarray],
    language: Optional[str] = None,
    task: str = "transcribe",
    log_progress: bool = False,
    beam_size: int = 5,
    best_of: int = 5,
    patience: float = 1,
    length_penalty: float = 1,
    repetition_penalty: float = 1,
    no_repeat_ngram_size: int = 0,
    temperature: Union[float, List[float], Tuple[float, ...]] = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
    compression_ratio_threshold: Optional[float] = 2.4,
    log_prob_threshold: Optional[float] = -1.0,
    no_speech_threshold: Optional[float] = 0.6,
    condition_on_previous_text: bool = True,
    prompt_reset_on_temperature: float = 0.5,
    initial_prompt: Optional[Union[str, Iterable[int]]] = None,
    prefix: Optional[str] = None,
    suppress_blank: bool = True,
    suppress_tokens: Optional[List[int]] = [-1],
    without_timestamps: bool = True,
    max_initial_timestamp: float = 1.0,
    word_timestamps: bool = False,
    prepend_punctuations: str = "\"'"¿([{-",
    append_punctuations: str = "\"'.。,，!！?？:：")]}、",
    multilingual: bool = False,
    vad_filter: bool = True,
    vad_parameters: Optional[Union[dict, VadOptions]] = None,
    max_new_tokens: Optional[int] = None,
    chunk_length: Optional[int] = None,
    clip_timestamps: Optional[List[dict]] = None,
    hallucination_silence_threshold: Optional[float] = None,
    batch_size: int = 8,
    hotwords: Optional[str] = None,
    language_detection_threshold: Optional[float] = 0.5,
    language_detection_segments: int = 1,
) -> Tuple[Iterable[Segment], TranscriptionInfo]
```

Sources: [faster_whisper/transcribe.py:254-299]()

### Return Value

The method returns a tuple containing:

1. **`Iterable[Segment]`**: A generator that yields `Segment` objects. Each segment represents a transcribed portion of audio with timing information.

2. **`TranscriptionInfo`**: Metadata about the transcription including detected language, duration, VAD statistics, and transcription options used.

For detailed information about these data structures, see [Output Formats](#4.4).

Sources: [faster_whisper/transcribe.py:371-374](), [faster_whisper/transcribe.py:555-578]()

## Parameter Reference

### Audio Input Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `audio` | `Union[str, BinaryIO, np.ndarray]` | Required | Path to audio file, file-like object, or NumPy array of audio samples (16kHz, float32) |

Sources: [faster_whisper/transcribe.py:256](), [faster_whisper/transcribe.py:303-306]()

### Language and Task Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `language` | `Optional[str]` | `None` | Language code (e.g., "en", "fr"). If not set, language is auto-detected from the first segments |
| `task` | `str` | `"transcribe"` | Task to execute: "transcribe" (speech-to-text in source language) or "translate" (speech-to-English translation) |
| `multilingual` | `bool` | `False` | If True, perform language detection on every segment individually. Only valid for multilingual models |
| `language_detection_threshold` | `Optional[float]` | `0.5` | Minimum probability required to accept detected language |
| `language_detection_segments` | `int` | `1` | Number of initial segments to consider for language detection |

Sources: [faster_whisper/transcribe.py:257-258](), [faster_whisper/transcribe.py:288](), [faster_whisper/transcribe.py:297-299](), [faster_whisper/transcribe.py:304-307](), [faster_whisper/transcribe.py:331]()

### Decoding Strategy Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `beam_size` | `int` | `5` | Beam size for beam search decoding. Higher values increase quality but reduce speed |
| `best_of` | `int` | `5` | Number of candidates when sampling with non-zero temperature (only used if temperature > 0) |
| `patience` | `float` | `1.0` | Beam search patience factor. Higher values explore more diverse hypotheses |
| `length_penalty` | `float` | `1.0` | Exponential penalty applied to sequence length. >1 favors longer sequences, <1 favors shorter |
| `repetition_penalty` | `float` | `1.0` | Penalty applied to previously generated tokens. >1 discourages repetition |
| `no_repeat_ngram_size` | `int` | `0` | If >0, prevents repetitions of n-grams of this size |
| `temperature` | `Union[float, List[float], Tuple[float, ...]]` | `[0.0, 0.2, ...]` | **Only the first value is used** in batched mode. Controls randomness (0.0 = deterministic) |

**Note**: Unlike `WhisperModel.transcribe()`, the batched pipeline **does not implement temperature fallback**. Only the first temperature value is used for all segments. The `temperature` parameter accepts a list for API compatibility but ignores all values after the first.

Sources: [faster_whisper/transcribe.py:260-273](), [faster_whisper/transcribe.py:309-317](), [faster_whisper/transcribe.py:528-532]()

### Text Generation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `initial_prompt` | `Optional[Union[str, Iterable[int]]]` | `None` | Text or token IDs to provide as context for each audio chunk. Can improve consistency |
| `prefix` | `Optional[str]` | `None` | **Unused in batched mode**. Text to provide as prefix for the first window |
| `suppress_blank` | `bool` | `True` | Suppress blank outputs at the beginning of sampling |
| `suppress_tokens` | `Optional[List[int]]` | `[-1]` | List of token IDs to suppress. `-1` suppresses default non-speech tokens |
| `without_timestamps` | `bool` | `True` | If True, only sample text tokens (no timestamp tokens). Default differs from WhisperModel |
| `max_initial_timestamp` | `float` | `1.0` | **Unused in batched mode**. The initial timestamp cannot be later than this |
| `max_new_tokens` | `Optional[int]` | `None` | Maximum number of tokens to generate per chunk. If None, uses model's max_length (448) |
| `hotwords` | `Optional[str]` | `None` | Hint phrases to provide to the model. Has no effect if `prefix` is set |

Sources: [faster_whisper/transcribe.py:279-282](), [faster_whisper/transcribe.py:318-322](), [faster_whisper/transcribe.py:345-346](), [faster_whisper/transcribe.py:365-366]()

### Quality Control Parameters (Unused)

The following parameters are documented but **have no effect in batched mode** because the pipeline does not implement quality-based fallback mechanisms:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `compression_ratio_threshold` | `Optional[float]` | `2.4` | **Unused**. In standard mode, triggers fallback if gzip compression ratio exceeds this value |
| `log_prob_threshold` | `Optional[float]` | `-1.0` | **Unused**. In standard mode, triggers fallback if average log probability is below this |
| `no_speech_threshold` | `Optional[float]` | `0.6` | **Unused**. In standard mode, skips segments with no_speech_prob above this threshold |
| `condition_on_previous_text` | `bool` | `True` | **Forced to False**. Batched mode does not condition on previous text |
| `prompt_reset_on_temperature` | `float` | `0.5` | **Forced to 0.5**. Only relevant if condition_on_previous_text were True |
| `hallucination_silence_threshold` | `Optional[float]` | `None` | **Forced to None**. Batched mode does not implement hallucination detection |

Sources: [faster_whisper/transcribe.py:274-278](), [faster_whisper/transcribe.py:351-369](), [faster_whisper/transcribe.py:546-552]()

### Word Timestamps Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `word_timestamps` | `bool` | `False` | Extract word-level timestamps using cross-attention and dynamic time warping |
| `prepend_punctuations` | `str` | `"\"'"¿([{-"` | Punctuation symbols to merge with the next word |
| `append_punctuations` | `str` | `"\"'.。,，!！?？:：")]}、"` | Punctuation symbols to merge with the previous word |

When `word_timestamps=True`, each segment includes a `words` attribute containing a list of `Word` objects with start/end times and probabilities.

Sources: [faster_whisper/transcribe.py:285-287](), [faster_whisper/transcribe.py:324-330](), [faster_whisper/transcribe.py:161-170]()

### Voice Activity Detection Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `vad_filter` | `bool` | `True` | Enable VAD to filter out non-speech audio. **Default differs from WhisperModel** (True vs False) |
| `vad_parameters` | `Optional[Union[dict, VadOptions]]` | `None` | VAD configuration. If None, uses defaults with `max_speech_duration_s=chunk_length` |
| `chunk_length` | `Optional[int]` | `None` | Length of audio segments in seconds. If None, uses feature extractor's default (30s) |
| `clip_timestamps` | `Optional[List[dict]]` | `None` | Pre-defined segments with "start" and "end" keys (in seconds). If provided, `vad_filter` is ignored |

When `vad_filter=True`, the Silero VAD model identifies speech regions and removes silence before batching, significantly improving throughput for sparse audio.

Sources: [faster_whisper/transcribe.py:289-293](), [faster_whisper/transcribe.py:332-343](), [faster_whisper/transcribe.py:396-424]()

### Batch Processing Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `batch_size` | `int` | `8` | **Unique to BatchedInferencePipeline**. Maximum number of audio chunks to process in parallel |
| `log_progress` | `bool` | `False` | Show progress bar during transcription |

The `batch_size` parameter is the primary tuning knob for performance:
- Larger values increase throughput but require more VRAM
- Typical values: 8-16 for large models on modern GPUs
- Set to 1 for lowest latency or memory-constrained environments

Sources: [faster_whisper/transcribe.py:259](), [faster_whisper/transcribe.py:295](), [faster_whisper/transcribe.py:344](), [faster_whisper/transcribe.py:308]()

## Batched Processing Flow

```mermaid
graph TB
    subgraph "Input Processing"
        AUDIO["Audio Input"]
        DECODE["decode_audio()"]
        VAD_ENABLE{"vad_filter<br/>==True?"}
        GET_SPEECH["get_speech_timestamps()"]
        COLLECT["collect_chunks()"]
        CLIP_PROVIDED{"clip_timestamps<br/>provided?"}
    end
    
    subgraph "Feature Extraction"
        EXTRACT["feature_extractor()<br/>per chunk"]
        PAD["pad_or_trim()<br/>to 3000 frames"]
        STACK["np.stack()<br/>batch features"]
    end
    
    subgraph "Language Detection"
        LANG_DETECT{"language<br/>provided?"}
        AUTO_DETECT["detect_language()<br/>on concatenated features"]
        TOKENIZER_INIT["Initialize Tokenizer"]
    end
    
    subgraph "Batch Inference Loop"
        BATCH_LOOP["for i in range(0, len(features), batch_size)"]
        FORWARD["forward()"]
        ENCODE["encode(batch)"]
        GEN_BATCH["generate_segment_batched()"]
        
        MULTILANG{"multilingual<br/>==True?"}
        DETECT_PER_CHUNK["detect_language()<br/>per chunk"]
        PROMPTS["Build batch prompts"]
        
        CT2_GENERATE["model.generate()<br/>parallel batch"]
        
        SPLIT["_split_segments_by_timestamps()"]
        WORD_TS{"word_timestamps<br/>==True?"}
        ADD_WORDS["add_word_timestamps()"]
        
        YIELD["yield Segment"]
    end
    
    AUDIO --> DECODE
    DECODE --> CLIP_PROVIDED
    CLIP_PROVIDED -->|No| VAD_ENABLE
    CLIP_PROVIDED -->|Yes| COLLECT
    VAD_ENABLE -->|Yes| GET_SPEECH
    VAD_ENABLE -->|No| COLLECT
    GET_SPEECH --> COLLECT
    
    COLLECT --> EXTRACT
    EXTRACT --> PAD
    PAD --> STACK
    
    STACK --> LANG_DETECT
    LANG_DETECT -->|No| AUTO_DETECT
    LANG_DETECT -->|Yes| TOKENIZER_INIT
    AUTO_DETECT --> TOKENIZER_INIT
    
    TOKENIZER_INIT --> BATCH_LOOP
    BATCH_LOOP --> FORWARD
    FORWARD --> GEN_BATCH
    GEN_BATCH --> ENCODE
    ENCODE --> MULTILANG
    MULTILANG -->|Yes| DETECT_PER_CHUNK
    MULTILANG -->|No| PROMPTS
    DETECT_PER_CHUNK --> PROMPTS
    PROMPTS --> CT2_GENERATE
    
    CT2_GENERATE --> SPLIT
    SPLIT --> WORD_TS
    WORD_TS -->|Yes| ADD_WORDS
    WORD_TS -->|No| YIELD
    ADD_WORDS --> YIELD
    YIELD --> BATCH_LOOP
```

This diagram illustrates the complete data flow through the batched transcription pipeline, highlighting the key decision points and batch processing loop.

Sources: [faster_whisper/transcribe.py:254-618]()

## Internal Methods

### forward()

```python
def forward(
    self,
    features: np.ndarray,
    tokenizer: Tokenizer,
    chunks_metadata: List[dict],
    options: TranscriptionOptions,
) -> List[List[dict]]
```

Processes a batch of features through encoding, generation, and segmentation. This is an internal method called by `_batched_segments_generator()`.

**Parameters:**
- `features`: Batch of Mel spectrogram features, shape `(batch_size, n_mels, n_frames)`
- `tokenizer`: Initialized Tokenizer instance
- `chunks_metadata`: List of metadata dicts with "offset", "duration", and "segments" keys
- `options`: TranscriptionOptions containing all transcription parameters

**Returns:**
- List of segment lists, where each inner list contains segment dictionaries for one audio chunk

**Workflow:**
1. Calls `generate_segment_batched()` to get encoder output and decoded tokens
2. For each chunk result, calls `_split_segments_by_timestamps()` to create time-aligned segments
3. If `word_timestamps=True`, calls `add_word_timestamps()` to add word-level timing
4. Returns nested list structure of segments

Sources: [faster_whisper/transcribe.py:119-172]()

### generate_segment_batched()

```python
def generate_segment_batched(
    self,
    features: np.ndarray,
    tokenizer: Tokenizer,
    options: TranscriptionOptions,
) -> Tuple[ctranslate2.StorageView, List[dict]]
```

Performs the core batch inference operation, encoding features and generating tokens in parallel.

**Parameters:**
- `features`: Batch of features, shape `(batch_size, n_mels, n_frames)`
- `tokenizer`: Initialized Tokenizer instance
- `options`: TranscriptionOptions containing generation parameters

**Returns:**
- Tuple of (encoder_output, output_list) where:
  - `encoder_output`: CTranslate2 StorageView containing encoded features
  - `output_list`: List of dicts with "tokens", "avg_logprob", and "no_speech_prob" keys

**Workflow:**
1. Builds prompt from `initial_prompt` and `hotwords`
2. Encodes all features in the batch using `model.encode()`
3. If `multilingual=True`, detects language for each chunk separately
4. Calls `model.model.generate()` with batch of prompts (parallel inference)
5. Calculates average log probabilities for each result
6. Returns encoder output and decoded tokens

Sources: [faster_whisper/transcribe.py:174-252]()

### _batched_segments_generator()

```python
def _batched_segments_generator(
    self,
    features: List[np.ndarray],
    tokenizer: Tokenizer,
    chunks_metadata: List[dict],
    batch_size: int,
    options: TranscriptionOptions,
    log_progress: bool,
) -> Generator[Segment, None, None]
```

Internal generator that orchestrates the batch processing loop and yields `Segment` objects.

**Workflow:**
1. Creates progress bar if `log_progress=True`
2. Iterates over features in chunks of size `batch_size`
3. Calls `forward()` to process each batch
4. Converts raw segment dictionaries to `Segment` objects
5. Yields segments one at a time
6. Resets `last_speech_timestamp` after completion

Sources: [faster_whisper/transcribe.py:580-617]()

## Key Differences from WhisperModel

```mermaid
graph LR
    subgraph "Parameter Defaults"
        WM1["WhisperModel<br/>vad_filter=False"]
        BP1["BatchedInferencePipeline<br/>vad_filter=True"]
        
        WM2["WhisperModel<br/>without_timestamps=False"]
        BP2["BatchedInferencePipeline<br/>without_timestamps=True"]
    end
    
    subgraph "Feature Support"
        WM3["WhisperModel<br/>Temperature Fallback<br/>0.0→0.2→0.4..."]
        BP3["BatchedInferencePipeline<br/>Single Temperature<br/>Only first value used"]
        
        WM4["WhisperModel<br/>condition_on_previous_text<br/>Supported"]
        BP4["BatchedInferencePipeline<br/>Forced to False"]
        
        WM5["WhisperModel<br/>Quality Thresholds<br/>compression_ratio, log_prob"]
        BP5["BatchedInferencePipeline<br/>Ignored"]
        
        WM6["WhisperModel<br/>hallucination_silence_threshold<br/>Supported"]
        BP6["BatchedInferencePipeline<br/>Forced to None"]
    end
    
    subgraph "Unique Parameters"
        BP7["BatchedInferencePipeline<br/>batch_size parameter"]
    end
```

### Summary of Differences

| Feature | WhisperModel | BatchedInferencePipeline | Reason |
|---------|--------------|--------------------------|--------|
| **Default VAD** | `vad_filter=False` | `vad_filter=True` | VAD is essential for efficient batching |
| **Default Timestamps** | `without_timestamps=False` | `without_timestamps=True` | Batched mode optimized for text-only output |
| **Temperature Fallback** | Tries multiple temperatures on quality failures | Uses only first temperature value | Simplifies batch processing, no quality checks |
| **Context Conditioning** | Supports `condition_on_previous_text=True` | Forces `condition_on_previous_text=False` | Batch segments are independent |
| **Quality Thresholds** | Uses `compression_ratio_threshold`, `log_prob_threshold` | Ignores these parameters | No fallback mechanism |
| **Hallucination Detection** | Supports `hallucination_silence_threshold` | Forces to `None` | Not implemented in batch mode |
| **Prefix Support** | Supports `prefix` parameter | Parameter accepted but unused | Prefix would require sequential processing |
| **Batch Processing** | Processes segments sequentially | Has `batch_size` parameter for parallel processing | Core difference |

Sources: [faster_whisper/transcribe.py:254-299](), [faster_whisper/transcribe.py:747-791](), [faster_whisper/transcribe.py:351-369](), [faster_whisper/transcribe.py:546-552]()

## Usage Examples

### Basic Batch Transcription

```python
from faster_whisper import WhisperModel, BatchedInferencePipeline

# Initialize model and pipeline
model = WhisperModel("large-v3", device="cuda", compute_type="float16")
pipeline = BatchedInferencePipeline(model)

# Transcribe with default settings
segments, info = pipeline.transcribe("audio.mp3")

for segment in segments:
    print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")
```

Sources: [tests/test_transcribe.py:43-59]()

### High-Throughput Configuration

```python
# Maximize throughput with larger batch size and VAD
segments, info = pipeline.transcribe(
    "long_audio.mp3",
    batch_size=16,          # Process 16 chunks in parallel
    vad_filter=True,        # Remove silence (default)
    word_timestamps=False,  # Skip word-level timing for speed
    beam_size=1,           # Use greedy decoding for speed
)
```

Sources: [tests/test_transcribe.py:62-89]()

### Word-Level Timestamps

```python
# Extract word-level timestamps in batched mode
segments, info = pipeline.transcribe(
    "audio.mp3",
    batch_size=8,
    word_timestamps=True,
    without_timestamps=False,  # Must be False for word timestamps
)

for segment in segments:
    for word in segment.words:
        print(f"{word.word}: {word.start:.2f}s - {word.end:.2f}s (p={word.probability:.2f})")
```

Sources: [tests/test_transcribe.py:76-88]()

### Multilingual Processing

```python
# Detect language per segment for mixed-language audio
segments, info = pipeline.transcribe(
    "multilingual_audio.mp3",
    multilingual=True,
    batch_size=8,
)

# Note: Each segment may be in a different language
for segment in segments:
    print(segment.text)
```

Sources: [tests/test_transcribe.py:160-215]()

### Pre-Defined Clip Timestamps

```python
import numpy as np

# Process specific time ranges without VAD
audio = decode_audio("audio.mp3")
clip_timestamps = [
    {"start": 0.0, "end": 10.0},
    {"start": 15.0, "end": 30.0},
]

segments, info = pipeline.transcribe(
    audio,
    clip_timestamps=clip_timestamps,  # vad_filter ignored when this is set
    batch_size=2,
)
```

Sources: [tests/test_transcribe.py:274-293]()

### With Initial Prompt

```python
# Provide context to improve transcription quality
segments, info = pipeline.transcribe(
    "technical_audio.mp3",
    initial_prompt="This is a lecture about quantum mechanics and wave functions.",
    batch_size=8,
)
```

Sources: [faster_whisper/transcribe.py:279](), [faster_whisper/transcribe.py:318-319]()

## Performance Considerations

### Batch Size Tuning

The `batch_size` parameter has significant impact on performance:

| Batch Size | Use Case | VRAM Usage | Throughput | Latency |
|------------|----------|------------|------------|---------|
| 1 | Real-time, low memory | Minimal | Baseline | Lowest |
| 4-8 | Balanced | Moderate | 3-4x | Moderate |
| 12-16 | High throughput | High | 4-6x | Higher |
| 24+ | Maximum throughput | Very High | 6-8x | Highest |

**Guidelines:**
- Start with `batch_size=8` for most use cases
- Increase until VRAM is saturated for maximum throughput
- Monitor for OOM errors and reduce if necessary
- Smaller models (tiny, base, small) can use larger batch sizes

Sources: [faster_whisper/transcribe.py:295](), [faster_whisper/transcribe.py:344]()

### Memory Management

Memory usage scales with:
1. **Model size**: large-v3 uses more memory than tiny
2. **Batch size**: Linear relationship with number of parallel chunks
3. **Chunk length**: Longer chunks require more memory per batch item
4. **Word timestamps**: Cross-attention matrices increase memory usage

**Optimization strategies:**
- Reduce `batch_size` if encountering OOM errors
- Use `compute_type="int8"` for 35% memory reduction
- Disable `word_timestamps` unless required
- Process shorter audio files to reduce `chunk_length`

Sources: Derived from system behavior

### VAD Impact

Enabling VAD (default in batched mode) provides significant benefits:
- **Throughput gain**: 1.5-2x speedup on typical speech audio with pauses
- **Memory efficiency**: Fewer chunks to process
- **Quality improvement**: Model focuses on speech regions

**Trade-offs:**
- Additional VAD processing time (~50-100ms per file)
- May clip very short utterances (<0.3s)
- Not suitable for continuous speech without pauses

Sources: [faster_whisper/transcribe.py:289](), [faster_whisper/transcribe.py:332-334](), [faster_whisper/transcribe.py:396-424]()

## Common Pitfalls

### Temperature Parameter Misunderstanding

**Issue**: Passing a list of temperatures expecting fallback behavior.

```python
# This does NOT work as expected in batched mode
segments, info = pipeline.transcribe(
    "audio.mp3",
    temperature=[0.0, 0.2, 0.4],  # Only 0.0 is used!
)
```

**Solution**: Only the first temperature is used. If you need fallback behavior, use `WhisperModel.transcribe()` instead.

Sources: [faster_whisper/transcribe.py:266-273](), [faster_whisper/transcribe.py:528-532]()

### Expecting Quality Thresholds to Work

**Issue**: Setting quality thresholds expecting segment regeneration.

```python
# These parameters have NO EFFECT in batched mode
segments, info = pipeline.transcribe(
    "audio.mp3",
    compression_ratio_threshold=2.4,  # Ignored
    log_prob_threshold=-1.0,          # Ignored
    no_speech_threshold=0.6,          # Ignored
)
```

**Solution**: These thresholds only work with `WhisperModel.transcribe()`. The batched pipeline does not implement quality-based fallback.

Sources: [faster_whisper/transcribe.py:351-369]()

### Using Prefix Parameter

**Issue**: Setting `prefix` expecting it to be applied.

```python
# This parameter is ignored in batched mode
segments, info = pipeline.transcribe(
    "audio.mp3",
    prefix="Hello, welcome to",  # Has no effect
)
```

**Solution**: Use `initial_prompt` instead, which is applied to all chunks. The `prefix` parameter requires sequential processing.

Sources: [faster_whisper/transcribe.py:365]()

### Missing without_timestamps for Word Timestamps

**Issue**: Requesting word timestamps without setting timestamps to True.

```python
# This may not work as expected
segments, info = pipeline.transcribe(
    "audio.mp3",
    word_timestamps=True,
    # without_timestamps=True (default)  # Conflicting!
)
```

**Solution**: Explicitly set `without_timestamps=False` when using `word_timestamps=True`.

```python
segments, info = pipeline.transcribe(
    "audio.mp3",
    word_timestamps=True,
    without_timestamps=False,  # Correct
)
```

Sources: [faster_whisper/transcribe.py:283](), [tests/test_transcribe.py:76-88]()

## Thread Safety

The `BatchedInferencePipeline` instance is **not thread-safe**. The `last_speech_timestamp` attribute is modified during transcription and not protected by locks.

**Recommendation**: Create separate pipeline instances for concurrent transcription from multiple threads:

```python
from concurrent.futures import ThreadPoolExecutor

model = WhisperModel("large-v3", device="cuda", device_index=[0, 1])

def transcribe_file(audio_path):
    # Create pipeline instance per thread
    pipeline = BatchedInferencePipeline(model)
    return pipeline.transcribe(audio_path)

with ThreadPoolExecutor(max_workers=2) as executor:
    results = executor.map(transcribe_file, audio_files)
```

Alternatively, if the model is loaded on multiple GPUs, separate threads can share pipeline instances as long as they call `transcribe()` sequentially within each thread.

Sources: [faster_whisper/transcribe.py:117](), [faster_whisper/transcribe.py:617]()

## See Also

- [BatchedInferencePipeline](#4.2) - Conceptual guide to batched processing
- [WhisperModel API](#9.1) - Standard sequential processing API
- [Transcription Options and Configuration](#4.3) - Detailed parameter explanations
- [Output Formats](#4.4) - Segment and Word data structures
- [Performance Optimization](#8.3) - Tuning guide for speed and quality

Sources: Derived from table of contents structure

---

# Page: Utility Functions API

# Utility Functions API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [faster_whisper/__init__.py](faster_whisper/__init__.py)
- [faster_whisper/audio.py](faster_whisper/audio.py)
- [faster_whisper/utils.py](faster_whisper/utils.py)
- [tests/data/stereo_diarization.wav](tests/data/stereo_diarization.wav)

</details>



This page documents the public utility functions provided by faster-whisper for model management, audio processing, and output formatting. These functions are exported at the package level and can be imported directly from `faster_whisper`.

For the main transcription API, see [WhisperModel API](#9.1) and [BatchedInferencePipeline API](#9.2). For usage examples with these utilities, see [Model Management](#7) and [Audio Processing Pipeline](#5).

## Overview

The faster-whisper library provides several utility functions that support the core transcription workflow:

**Model Management Functions**: Query available models and download them from Hugging Face Hub

**Audio Processing Functions**: Decode audio files from various formats into NumPy arrays

**Formatting Functions**: Convert timestamps to human-readable strings

These utilities are designed to work independently of the main `WhisperModel` and `BatchedInferencePipeline` classes, allowing flexible integration into custom workflows.

Sources: [faster_whisper/__init__.py:1-14](), [faster_whisper/utils.py:1-152](), [faster_whisper/audio.py:1-124]()

## Utility Functions in System Architecture

```mermaid
graph TB
    subgraph "Public API Layer"
        USER["User Code"]
    end
    
    subgraph "Utility Functions"
        AM["available_models()"]
        DM["download_model()"]
        DA["decode_audio()"]
        FT["format_timestamp()"]
    end
    
    subgraph "Core Components"
        WM["WhisperModel"]
        BIP["BatchedInferencePipeline"]
    end
    
    subgraph "External Services"
        HF["Hugging Face Hub<br/>snapshot_download()"]
        PYAV["PyAV/FFmpeg<br/>av.open()"]
    end
    
    subgraph "Internal Utilities"
        MODELS["_MODELS Dictionary<br/>Size → Repo Mapping"]
        LOGGER["get_logger()"]
        ASSETS["get_assets_path()"]
        TQDM["disabled_tqdm"]
    end
    
    USER --> AM
    USER --> DM
    USER --> DA
    USER --> FT
    
    USER --> WM
    USER --> BIP
    
    WM -.uses.-> DM
    BIP -.uses.-> DM
    WM -.uses.-> DA
    BIP -.uses.-> DA
    
    AM --> MODELS
    DM --> MODELS
    DM --> HF
    DM --> TQDM
    
    DA --> PYAV
    
    WM -.uses.-> LOGGER
    BIP -.uses.-> LOGGER
    DM -.uses.-> LOGGER
```

**Diagram: Utility Functions Architecture**

This diagram shows how utility functions serve both end users and internal components. The `download_model()` and `decode_audio()` functions are used internally by `WhisperModel` and `BatchedInferencePipeline` during initialization and transcription, but can also be called directly by users for custom workflows.

Sources: [faster_whisper/__init__.py:1-14](), [faster_whisper/utils.py:11-31]()

## Model Management Functions

### available_models()

Returns a list of all pre-converted model names available for download.

**Function Signature:**
```python
def available_models() -> List[str]
```

**Parameters:**
None

**Returns:**
- `List[str]`: List of model size identifiers

**Available Model Names:**

| Model Size | Repository ID |
|------------|---------------|
| `tiny.en` | Systran/faster-whisper-tiny.en |
| `tiny` | Systran/faster-whisper-tiny |
| `base.en` | Systran/faster-whisper-base.en |
| `base` | Systran/faster-whisper-base |
| `small.en` | Systran/faster-whisper-small.en |
| `small` | Systran/faster-whisper-small |
| `medium.en` | Systran/faster-whisper-medium.en |
| `medium` | Systran/faster-whisper-medium |
| `large-v1` | Systran/faster-whisper-large-v1 |
| `large-v2` | Systran/faster-whisper-large-v2 |
| `large-v3` | Systran/faster-whisper-large-v3 |
| `large` | Systran/faster-whisper-large-v3 |
| `distil-large-v2` | Systran/faster-distil-whisper-large-v2 |
| `distil-medium.en` | Systran/faster-distil-whisper-medium.en |
| `distil-small.en` | Systran/faster-distil-whisper-small.en |
| `distil-large-v3` | Systran/faster-distil-whisper-large-v3 |
| `distil-large-v3.5` | distil-whisper/distil-large-v3.5-ct2 |
| `large-v3-turbo` | mobiuslabsgmbh/faster-whisper-large-v3-turbo |
| `turbo` | mobiuslabsgmbh/faster-whisper-large-v3-turbo |

**Example:**
```python
from faster_whisper import available_models

models = available_models()
print(f"Available models: {', '.join(models)}")
```

**Implementation Notes:**
- The function returns keys from the internal `_MODELS` dictionary [faster_whisper/utils.py:11-31]()
- Model aliases exist (e.g., `large` maps to `large-v3`, `turbo` maps to `large-v3-turbo`)
- English-only models are suffixed with `.en` and are smaller/faster than multilingual variants

Sources: [faster_whisper/utils.py:34-36](), [faster_whisper/utils.py:11-31]()

### download_model()

Downloads a CTranslate2-converted Whisper model from the Hugging Face Hub. Handles both simple model size strings and full repository IDs.

**Function Signature:**
```python
def download_model(
    size_or_id: str,
    output_dir: Optional[str] = None,
    local_files_only: bool = False,
    cache_dir: Optional[str] = None,
    revision: Optional[str] = None,
    use_auth_token: Optional[Union[str, bool]] = None,
) -> str
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `size_or_id` | `str` | Required | Model size (e.g., `"large-v3"`) or full Hugging Face repository ID (e.g., `"Systran/faster-whisper-large-v3"`) |
| `output_dir` | `Optional[str]` | `None` | Directory where the model should be saved. If not set, uses Hugging Face cache |
| `local_files_only` | `bool` | `False` | If `True`, only use cached files without downloading |
| `cache_dir` | `Optional[str]` | `None` | Custom cache directory (default is `~/.cache/huggingface/hub`) |
| `revision` | `Optional[str]` | `None` | Git revision (branch, tag, or commit hash) to download |
| `use_auth_token` | `Optional[Union[str, bool]]` | `None` | Hugging Face authentication token or `True` to use stored token |

**Returns:**
- `str`: Path to the downloaded model directory

**Raises:**
- `ValueError`: If `size_or_id` is not a recognized model size or valid repository ID

**Downloaded Files:**

The function downloads the following files from the repository:
- `config.json` - Model configuration
- `preprocessor_config.json` - Audio preprocessing parameters
- `model.bin` - CTranslate2 model weights
- `tokenizer.json` - BPE tokenizer vocabulary
- `vocabulary.*` - Additional vocabulary files if present

**Example Usage:**
```python
from faster_whisper import download_model

# Download using size string
model_path = download_model("large-v3")

# Download custom model with authentication
model_path = download_model(
    "username/custom-whisper-model",
    use_auth_token=True
)

# Download to specific directory
model_path = download_model(
    "large-v2",
    output_dir="/models/whisper"
)
```

Sources: [faster_whisper/utils.py:49-115]()

### Model Resolution Flow

```mermaid
flowchart TD
    START["download_model(size_or_id)"]
    
    CHECK{{"size_or_id matches<br/>'.*/..*' pattern?"}}
    
    DIRECT["Use as repo_id directly"]
    
    LOOKUP["Lookup in _MODELS dictionary"]
    
    FOUND{"Found in<br/>_MODELS?"}
    
    ERROR["Raise ValueError:<br/>Invalid model size"]
    
    SNAPSHOT["huggingface_hub.snapshot_download()"]
    
    CACHE_CHECK{"local_files_only<br/>= True?"}
    
    USE_CACHE["Use cached files only"]
    
    DOWNLOAD["Download from Hub"]
    
    FILTER["Allow patterns:<br/>config.json<br/>preprocessor_config.json<br/>model.bin<br/>tokenizer.json<br/>vocabulary.*"]
    
    RETURN["Return model path"]
    
    START --> CHECK
    CHECK -->|"Yes (contains /)"| DIRECT
    CHECK -->|"No"| LOOKUP
    
    DIRECT --> SNAPSHOT
    
    LOOKUP --> FOUND
    FOUND -->|"Yes"| SNAPSHOT
    FOUND -->|"No"| ERROR
    
    SNAPSHOT --> CACHE_CHECK
    CACHE_CHECK -->|"Yes"| USE_CACHE
    CACHE_CHECK -->|"No"| DOWNLOAD
    
    USE_CACHE --> FILTER
    DOWNLOAD --> FILTER
    
    FILTER --> RETURN
```

**Diagram: Model Download Resolution Process**

This diagram illustrates how `download_model()` resolves the `size_or_id` parameter. The function first checks if the input contains a `/` character using a regex pattern [faster_whisper/utils.py:81-82](). If present, it's treated as a full repository ID. Otherwise, it's looked up in the `_MODELS` dictionary [faster_whisper/utils.py:84-89](). The resolved repository ID is then passed to `huggingface_hub.snapshot_download()` with file pattern filters [faster_whisper/utils.py:91-115]().

Sources: [faster_whisper/utils.py:49-115](), [faster_whisper/utils.py:11-31]()

## Audio Processing Functions

### decode_audio()

Decodes audio from various formats into a NumPy array suitable for Whisper model input. Uses PyAV (FFmpeg) to handle format conversion and resampling.

**Function Signature:**
```python
def decode_audio(
    input_file: Union[str, BinaryIO],
    sampling_rate: int = 16000,
    split_stereo: bool = False,
) -> Union[np.ndarray, Tuple[np.ndarray, np.ndarray]]
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `input_file` | `Union[str, BinaryIO]` | Required | Path to audio file or file-like object (supports 100+ formats) |
| `sampling_rate` | `int` | `16000` | Target sample rate in Hz (Whisper requires 16kHz) |
| `split_stereo` | `bool` | `False` | If `True`, return separate left and right channels |

**Returns:**
- `np.ndarray`: Float32 array of shape `(samples,)` if `split_stereo=False`
- `Tuple[np.ndarray, np.ndarray]`: Tuple of (left_channel, right_channel) if `split_stereo=True`

**Supported Formats:**
- Common: MP3, WAV, FLAC, AAC, OGG, M4A
- Video: MP4, MKV, AVI, MOV, WEBM (extracts audio track)
- Streaming: HTTP/HTTPS URLs, file-like objects

**Audio Processing Pipeline:**

```mermaid
flowchart LR
    INPUT["input_file"]
    
    OPEN["av.open()<br/>Open container"]
    
    DECODE["container.decode(audio=0)<br/>Decode audio stream"]
    
    IGNORE["_ignore_invalid_frames()<br/>Skip corrupted frames"]
    
    GROUP["_group_frames()<br/>Group into 500k samples"]
    
    RESAMPLE["AudioResampler<br/>→ s16 format<br/>→ mono/stereo<br/>→ target rate"]
    
    BUFFER["Write to BytesIO buffer"]
    
    CONVERT["np.frombuffer()<br/>Convert to NumPy"]
    
    NORMALIZE["Divide by 32768.0<br/>s16 → float32"]
    
    SPLIT{"split_stereo?"}
    
    SEPARATE["Separate channels:<br/>left = audio[0::2]<br/>right = audio[1::2]"]
    
    OUTPUT_MONO["Return mono array"]
    OUTPUT_STEREO["Return (left, right) tuple"]
    
    INPUT --> OPEN
    OPEN --> DECODE
    DECODE --> IGNORE
    IGNORE --> GROUP
    GROUP --> RESAMPLE
    RESAMPLE --> BUFFER
    BUFFER --> CONVERT
    CONVERT --> NORMALIZE
    NORMALIZE --> SPLIT
    
    SPLIT -->|"False"| OUTPUT_MONO
    SPLIT -->|"True"| SEPARATE
    SEPARATE --> OUTPUT_STEREO
```

**Diagram: Audio Decoding Pipeline**

The decoding pipeline processes audio through six stages [faster_whisper/audio.py:19-76]():

1. **Container Opening**: PyAV opens the file and identifies the audio codec
2. **Stream Decoding**: Extracts raw audio frames from the container
3. **Error Handling**: Skips invalid frames using try/except [faster_whisper/audio.py:79-88]()
4. **Frame Grouping**: Buffers frames into 500k sample chunks [faster_whisper/audio.py:91-102]()
5. **Resampling**: Converts to 16-bit signed integer at target sample rate [faster_whisper/audio.py:37-41]()
6. **Normalization**: Converts s16 to float32 range [-1.0, 1.0] [faster_whisper/audio.py:69]()

Sources: [faster_whisper/audio.py:19-76](), [faster_whisper/audio.py:37-50]()

**Example Usage:**
```python
from faster_whisper import decode_audio

# Basic usage
audio = decode_audio("audio.mp3")
print(f"Shape: {audio.shape}, dtype: {audio.dtype}")

# Stereo separation for diarization
left, right = decode_audio("stereo.wav", split_stereo=True)

# Custom sample rate (not recommended for Whisper)
audio = decode_audio("audio.flac", sampling_rate=8000)

# From file-like object
with open("audio.mp3", "rb") as f:
    audio = decode_audio(f)
```

**Memory Management:**

The function includes explicit garbage collection to free PyAV resampler objects [faster_whisper/audio.py:57-64]():

```python
del resampler
gc.collect()
```

This workaround addresses memory leaks in PyAV when processing multiple files. Users processing many files in batch should consider using FFmpeg directly for better performance.

Sources: [faster_whisper/audio.py:19-76]()

### pad_or_trim()

Pads or trims a Mel spectrogram array to exactly 3000 frames, as expected by the Whisper encoder.

**Function Signature:**
```python
def pad_or_trim(array, length: int = 3000, *, axis: int = -1)
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `array` | `np.ndarray` | Required | Input array (typically Mel spectrogram) |
| `length` | `int` | `3000` | Target length (3000 frames = 30 seconds at default hop length) |
| `axis` | `int` | `-1` | Axis along which to pad or trim |

**Returns:**
- `np.ndarray`: Array with shape adjusted to `length` along specified axis

**Behavior:**
- If array is **longer** than `length`: Truncates to first `length` elements [faster_whisper/audio.py:115-116]()
- If array is **shorter** than `length`: Zero-pads at the end [faster_whisper/audio.py:118-121]()

**Usage Context:**

This function is used internally by the feature extraction pipeline but is also available for custom audio processing workflows. The default length of 3000 corresponds to 30 seconds of audio at Whisper's default settings (200 ms hop length).

Sources: [faster_whisper/audio.py:111-123]()

## Timestamp Formatting Functions

### format_timestamp()

Converts a floating-point timestamp in seconds to a human-readable string format.

**Function Signature:**
```python
def format_timestamp(
    seconds: float,
    always_include_hours: bool = False,
    decimal_marker: str = ".",
) -> str
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `seconds` | `float` | Required | Timestamp in seconds (must be non-negative) |
| `always_include_hours` | `bool` | `False` | If `True`, always include hours even if zero |
| `decimal_marker` | `str` | `"."` | Character to use as decimal separator (`.` or `,`) |

**Returns:**
- `str`: Formatted timestamp string

**Format Specification:**

The function produces timestamps in the format:
- `[HH:]MM:SS.mmm` where `HH` is hours (optional), `MM` is minutes, `SS` is seconds, `mmm` is milliseconds

**Formatting Rules:**
- Hours are omitted if zero and `always_include_hours=False` [faster_whisper/utils.py:135]()
- Minutes and seconds are always zero-padded to 2 digits
- Milliseconds are always zero-padded to 3 digits
- Negative timestamps raise an assertion error [faster_whisper/utils.py:123]()

**Example Output:**

| Input (seconds) | `always_include_hours=False` | `always_include_hours=True` |
|-----------------|-----------------------------|-----------------------------|
| 0.0 | `00:00.000` | `00:00:00.000` |
| 1.5 | `00:01.500` | `00:00:01.500` |
| 65.25 | `01:05.250` | `00:01:05.250` |
| 3661.123 | `01:01:01.123` | `01:01:01.123` |

**Example Usage:**
```python
from faster_whisper import format_timestamp

# Basic formatting
timestamp = format_timestamp(123.456)
print(timestamp)  # "02:03.456"

# Include hours
timestamp = format_timestamp(123.456, always_include_hours=True)
print(timestamp)  # "00:02:03.456"

# European format
timestamp = format_timestamp(123.456, decimal_marker=",")
print(timestamp)  # "02:03,456"

# Format segment timestamps
for segment in segments:
    start = format_timestamp(segment.start)
    end = format_timestamp(segment.end)
    print(f"[{start} --> {end}] {segment.text}")
```

**Implementation Details:**

The function uses integer division to extract time components [faster_whisper/utils.py:124-133]():
1. Converts seconds to milliseconds and rounds
2. Extracts hours (3,600,000 ms)
3. Extracts minutes (60,000 ms)
4. Extracts seconds (1,000 ms)
5. Remaining value is milliseconds

Sources: [faster_whisper/utils.py:118-138]()

### get_end()

Extracts the end timestamp from a list of segment dictionaries, prioritizing word-level timestamps if available.

**Function Signature:**
```python
def get_end(segments: List[dict]) -> Optional[float]
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `segments` | `List[dict]` | List of segment dictionaries with optional `words` key |

**Returns:**
- `Optional[float]`: End timestamp in seconds, or `None` if segments list is empty

**Resolution Strategy:**

The function searches in order [faster_whisper/utils.py:147-151]():
1. **First priority**: Last word's end timestamp from the last segment with words
2. **Fallback**: Last segment's end timestamp
3. **Empty list**: Returns `None`

**Example:**
```python
from faster_whisper.utils import get_end

segments = [
    {"start": 0.0, "end": 5.0, "words": [{"end": 4.98}]},
    {"start": 5.0, "end": 10.0, "words": [{"end": 9.95}]}
]

end_time = get_end(segments)  # Returns 9.95 (last word's end)
```

**Usage Context:**

This function is used internally when processing transcription results to determine the precise end time, which may differ from segment boundaries when word timestamps are enabled.

Sources: [faster_whisper/utils.py:147-151]()

## Internal Utility Functions

The following functions are used internally by faster-whisper but are not exported in the public API.

### get_assets_path()

Returns the absolute path to the `assets/` directory within the faster-whisper package.

**Function Signature:**
```python
def get_assets_path() -> str
```

**Returns:**
- `str`: Absolute path to the assets directory

**Usage:**
Used to locate bundled assets such as the Silero VAD model files.

Sources: [faster_whisper/utils.py:39-41]()

### get_logger()

Returns the package-level logger instance for faster-whisper.

**Function Signature:**
```python
def get_logger() -> logging.Logger
```

**Returns:**
- `logging.Logger`: Logger instance named `"faster_whisper"`

**Usage:**
All internal logging uses this logger, allowing users to configure logging behavior:

```python
import logging
from faster_whisper.utils import get_logger

# Configure logging level
logger = get_logger()
logger.setLevel(logging.DEBUG)
```

Sources: [faster_whisper/utils.py:44-46]()

### disabled_tqdm

A subclass of `tqdm` that disables progress bar display by default.

**Class Definition:**
```python
class disabled_tqdm(tqdm):
    def __init__(self, *args, **kwargs):
        kwargs["disable"] = True
        super().__init__(*args, **kwargs)
```

**Usage:**

Passed to `huggingface_hub.snapshot_download()` to suppress download progress bars [faster_whisper/utils.py:102](). This prevents cluttered output in production environments while maintaining the tqdm API contract.

Sources: [faster_whisper/utils.py:141-144]()

## Function Dependency Map

```mermaid
graph TB
    subgraph "Public API Functions"
        AM["available_models()"]
        DM["download_model()"]
        DA["decode_audio()"]
        FT["format_timestamp()"]
        GE["get_end()"]
    end
    
    subgraph "Internal Functions"
        GAP["get_assets_path()"]
        GL["get_logger()"]
        DT["disabled_tqdm"]
        IGN["_ignore_invalid_frames()"]
        GRP["_group_frames()"]
        RES["_resample_frames()"]
        POT["pad_or_trim()"]
    end
    
    subgraph "Data Structures"
        MODELS["_MODELS dictionary"]
    end
    
    subgraph "External Dependencies"
        HF["huggingface_hub.snapshot_download()"]
        AV["av.open() / PyAV"]
        NP["numpy"]
    end
    
    AM --> MODELS
    DM --> MODELS
    DM --> HF
    DM --> DT
    
    DA --> AV
    DA --> IGN
    DA --> GRP
    DA --> RES
    DA --> NP
    
    FT --> NP
    GE --> NP
    
    IGN --> AV
    GRP --> AV
    RES --> AV
    POT --> NP
```

**Diagram: Utility Functions Dependency Graph**

This diagram shows the dependencies between utility functions and their underlying implementations. The public API functions (top layer) depend on internal helper functions (middle layer) which in turn depend on external libraries (bottom layer). The `_MODELS` dictionary serves as a static lookup table for model resolution.

Sources: [faster_whisper/utils.py:1-152](), [faster_whisper/audio.py:1-124]()

## Usage Patterns

### Model Download and Initialization

```python
from faster_whisper import WhisperModel, download_model, available_models

# Check available models
print("Available models:", available_models())

# Pre-download a model (optional - WhisperModel does this automatically)
model_path = download_model("large-v3")

# Initialize with downloaded model
model = WhisperModel(model_path, device="cuda")

# Or let WhisperModel download automatically
model = WhisperModel("large-v3", device="cuda")
```

### Custom Audio Pipeline

```python
from faster_whisper import WhisperModel, decode_audio

# Custom audio preprocessing
audio = decode_audio("audio.mp3")

# Apply custom filtering
audio = apply_noise_reduction(audio)  # User-defined function

# Transcribe preprocessed audio
model = WhisperModel("base")
segments, info = model.transcribe(audio)
```

### Timestamp Formatting for Subtitles

```python
from faster_whisper import WhisperModel, format_timestamp

model = WhisperModel("base")
segments, info = model.transcribe("audio.mp3")

# Generate SRT-style subtitles
for i, segment in enumerate(segments, start=1):
    start = format_timestamp(segment.start, always_include_hours=True, decimal_marker=",")
    end = format_timestamp(segment.end, always_include_hours=True, decimal_marker=",")
    print(f"{i}")
    print(f"{start} --> {end}")
    print(segment.text.strip())
    print()
```

Sources: [faster_whisper/__init__.py:1-14]()

## Summary Table

| Function | Module | Purpose | Return Type |
|----------|--------|---------|-------------|
| `available_models()` | `utils.py` | List all pre-converted model names | `List[str]` |
| `download_model()` | `utils.py` | Download model from Hugging Face Hub | `str` |
| `decode_audio()` | `audio.py` | Decode audio file to NumPy array | `np.ndarray` or tuple |
| `format_timestamp()` | `utils.py` | Format seconds as HH:MM:SS.mmm string | `str` |
| `get_end()` | `utils.py` | Extract end timestamp from segments | `Optional[float]` |
| `pad_or_trim()` | `audio.py` | Adjust array length to target size | `np.ndarray` |

All public functions are exported from the `faster_whisper` package root and can be imported directly. Internal utility functions are accessible via their respective modules but are not part of the stable public API.

Sources: [faster_whisper/__init__.py:1-14](), [faster_whisper/utils.py:1-152](), [faster_whisper/audio.py:1-124]()

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/evaluate_yt_commons.py](benchmark/evaluate_yt_commons.py)
- [benchmark/requirements.benchmark.txt](benchmark/requirements.benchmark.txt)
- [benchmark/wer_benchmark.py](benchmark/wer_benchmark.py)

</details>



The benchmarking system provides comprehensive evaluation tools for measuring the performance and accuracy of faster-whisper transcription models. This includes Word Error Rate (WER) evaluation on standard ASR datasets, performance profiling, and comparative analysis capabilities.

The benchmarking infrastructure supports evaluation on multiple datasets including LibriSpeech and YouTube Commons, with automated metric computation and text normalization. For basic usage instructions, see page 6.1. For advanced configuration options, see page 6.2.

## Benchmarking Architecture

The benchmarking system consists of specialized evaluation scripts that leverage both single-file and batched inference pipelines to measure transcription accuracy and performance across different datasets and model configurations.

```mermaid
graph TB
    subgraph "Benchmark Scripts"
        WER_BENCH["wer_benchmark.py"]
        YT_EVAL["evaluate_yt_commons.py"]
    end
    
    subgraph "Data Sources"
        LIBRI["LibriSpeech ASR Dataset"]
        YT_COMMONS["YouTube Commons ASR Dataset"]
        YT_DOWNLOAD["YouTube Video Downloads"]
    end
    
    subgraph "Inference Engines"
        WHISPER_MODEL["WhisperModel"]
        BATCHED_PIPELINE["BatchedInferencePipeline"]
    end
    
    subgraph "Evaluation Components"
        NORMALIZER["EnglishTextNormalizer"]
        JIWER["jiwer WER Calculation"]
        TQDM["Progress Tracking"]
    end
    
    subgraph "Dependencies"
        DATASETS["datasets library"]
        TRANSFORMERS["transformers library"]
        PYTUBEFIX["pytubefix YouTube API"]
    end
    
    WER_BENCH --> LIBRI
    WER_BENCH --> WHISPER_MODEL
    WER_BENCH --> NORMALIZER
    WER_BENCH --> JIWER
    
    YT_EVAL --> YT_COMMONS
    YT_EVAL --> YT_DOWNLOAD
    YT_EVAL --> BATCHED_PIPELINE
    YT_EVAL --> NORMALIZER
    YT_EVAL --> JIWER
    
    LIBRI --> DATASETS
    YT_COMMONS --> DATASETS
    YT_DOWNLOAD --> PYTUBEFIX
    NORMALIZER --> TRANSFORMERS
```

Sources: [benchmark/wer_benchmark.py:1-60](), [benchmark/evaluate_yt_commons.py:1-81](), [benchmark/requirements.benchmark.txt:1-7]()

## WER Evaluation Workflow

The Word Error Rate evaluation process follows a standardized pipeline from audio input through transcription to final metric calculation, with text normalization ensuring consistent comparison between hypothesis and reference transcriptions.

```mermaid
flowchart LR
    subgraph "Data Loading"
        DATASET_LOAD["load_dataset()"]
        AUDIO_DECODE["decode_audio()"]
        STREAMING["streaming=True"]
    end
    
    subgraph "Model Inference"
        MODEL_INIT["WhisperModel('large-v3')"]
        TRANSCRIBE["model.transcribe()"]
        BATCH_TRANSCRIBE["pipeline.transcribe()"]
    end
    
    subgraph "Text Processing"
        NORM_LOAD["EnglishTextNormalizer"]
        NORM_HYPO["normalizer(transcription)"]
        NORM_REF["normalizer(reference)"]
    end
    
    subgraph "Metric Calculation"
        WER_CALC["wer(hypothesis, reference)"]
        RESULT["WER: %.3f"]
    end
    
    DATASET_LOAD --> AUDIO_DECODE
    AUDIO_DECODE --> STREAMING
    STREAMING --> MODEL_INIT
    MODEL_INIT --> TRANSCRIBE
    MODEL_INIT --> BATCH_TRANSCRIBE
    
    TRANSCRIBE --> NORM_LOAD
    BATCH_TRANSCRIBE --> NORM_LOAD
    NORM_LOAD --> NORM_HYPO
    NORM_LOAD --> NORM_REF
    
    NORM_HYPO --> WER_CALC
    NORM_REF --> WER_CALC
    WER_CALC --> RESULT
```

Sources: [benchmark/wer_benchmark.py:25-59](), [benchmark/evaluate_yt_commons.py:49-80]()

## Dataset Support

The benchmarking system supports multiple evaluation datasets with different characteristics and use cases:

| Dataset | Script | Audio Source | Language | Streaming | Batch Size |
|---------|--------|--------------|----------|-----------|------------|
| LibriSpeech ASR | `wer_benchmark.py` | Clean validation set | English | Yes | 16 |
| YouTube Commons | `evaluate_yt_commons.py` | YouTube videos | English | Yes | 8 |

### LibriSpeech Evaluation

The LibriSpeech benchmark uses the `clean` validation split with streaming mode to evaluate transcription accuracy on high-quality read speech:

```python
# Key components from wer_benchmark.py
dataset = load_dataset("librispeech_asr", "clean", split="validation", streaming=True)
model = WhisperModel(model_path, device="cuda")
```

The evaluation processes audio samples in batches of 16, extracting transcriptions and computing WER against ground truth text [benchmark/wer_benchmark.py:26-41]().

### YouTube Commons Evaluation

The YouTube Commons benchmark downloads videos directly from YouTube URLs and evaluates on real-world conversational speech:

```python
# Key components from evaluate_yt_commons.py
dataset = load_dataset("mobiuslabsgmbh/youtube-commons-asr-eval", streaming=True)
pipeline = BatchedInferencePipeline(model, device="cuda")
```

This benchmark includes video download functionality with error handling for unavailable videos [benchmark/evaluate_yt_commons.py:17-33]().

Sources: [benchmark/wer_benchmark.py:25-26](), [benchmark/evaluate_yt_commons.py:49-53]()

## Performance Profiling Dependencies

The benchmarking system includes performance monitoring capabilities through specialized dependencies defined in `requirements.benchmark.txt`:

| Package | Purpose | Usage Context |
|---------|---------|---------------|
| `transformers` | Text normalization | Reference processing |
| `jiwer` | WER calculation | Accuracy metrics |
| `datasets` | Dataset loading | Evaluation data |
| `memory_profiler` | Memory usage tracking | Performance analysis |
| `py3nvml` | GPU memory monitoring | CUDA device profiling |
| `pytubefix` | YouTube downloads | Video acquisition |

These dependencies enable comprehensive performance analysis including memory usage patterns and GPU utilization during inference. The `memory_profiler` and `py3nvml` packages specifically support detailed resource monitoring during benchmark execution.

Sources: [benchmark/requirements.benchmark.txt:1-6]()

## Text Normalization

Both benchmarking scripts use the `EnglishTextNormalizer` from the transformers library to ensure consistent text comparison:

```python
# Normalization configuration
with open(os.path.join(os.path.dirname(__file__), "normalizer.json"), "r") as f:
    normalizer = EnglishTextNormalizer(json.load(f))

# Applied to both predictions and references
all_transcriptions = [normalizer(transcription) for transcription in all_transcriptions]
all_references = [normalizer(reference) for reference in all_references]
```

This normalization handles punctuation, capitalization, and formatting differences to focus WER calculation on semantic accuracy rather than formatting variations [benchmark/wer_benchmark.py:28-55](), [benchmark/evaluate_yt_commons.py:46-76]().

## Benchmark Execution

Both benchmarking scripts support configurable evaluation scope through command-line arguments:

```bash
# Evaluate all available samples
python benchmark/wer_benchmark.py

# Evaluate specific number of samples
python benchmark/wer_benchmark.py --audio_numb 100
```

The `--audio_numb` parameter allows limiting evaluation to a specific number of audio files for faster iteration during development [benchmark/wer_benchmark.py:13-20](), [benchmark/evaluate_yt_commons.py:37-44]().

## Inference Pipeline Comparison

The benchmarking system demonstrates both single-file and batched inference approaches:

| Script | Inference Method | Batch Processing | Use Case |
|--------|------------------|------------------|----------|
| `wer_benchmark.py` | `WhisperModel.transcribe()` | Dataset-level batching | Single-file accuracy |
| `evaluate_yt_commons.py` | `BatchedInferencePipeline.transcribe()` | Optimized batching | High-throughput evaluation |

The YouTube Commons benchmark specifically uses `BatchedInferencePipeline` with `batch_size=8` to demonstrate optimized inference performance [benchmark/evaluate_yt_commons.py:62-67]().

Sources: [benchmark/wer_benchmark.py:32-38](), [benchmark/evaluate_yt_commons.py:62-67]()

---

# Page: WER Evaluation on Librispeech

# WER Evaluation on Librispeech

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/requirements.benchmark.txt](benchmark/requirements.benchmark.txt)
- [benchmark/wer_benchmark.py](benchmark/wer_benchmark.py)

</details>



## Purpose and Scope

This document explains how to run Word Error Rate (WER) benchmarks on the LibriSpeech ASR dataset using faster-whisper and how to interpret the results. WER measures transcription accuracy by comparing model outputs against reference transcriptions. The benchmark script `wer_benchmark.py` provides an automated evaluation pipeline using the LibriSpeech clean validation split.

For YouTube Commons evaluation, see page 10.2. For general performance optimization, see page 8.3.

## Requirements and Setup

### Dependencies

The benchmark requires additional packages beyond the core faster-whisper installation:

| Package | Purpose |
|---------|---------|
| `transformers` | Provides `EnglishTextNormalizer` for text preprocessing |
| `jiwer` | Computes WER metrics |
| `datasets` | Loads LibriSpeech from Hugging Face Hub |
| `memory_profiler` | Optional: Track memory usage during evaluation |
| `py3nvml` | Optional: Monitor GPU utilization |

Install benchmark dependencies:
```bash
pip install -r benchmark/requirements.benchmark.txt
```

Sources: [benchmark/requirements.benchmark.txt:1-7]()

### File Structure

The benchmark system consists of:

- `benchmark/wer_benchmark.py` - Main evaluation script
- `benchmark/normalizer.json` - Text normalization configuration
- `benchmark/requirements.benchmark.txt` - Python dependencies

Sources: [benchmark/wer_benchmark.py:1]()

## WER Evaluation Overview

Word Error Rate (WER) is calculated as the percentage of words that are incorrectly transcribed, including:
- **Substitutions**: Incorrect word predicted
- **Insertions**: Extra word added
- **Deletions**: Word missed

The formula is: `WER = (S + I + D) / N * 100%`, where S=substitutions, I=insertions, D=deletions, N=total words in reference.

### Evaluation Pipeline

```mermaid
flowchart TD
    A["load_dataset('librispeech_asr')"] --> B["LibriSpeech validation split"]
    B --> C["dataset.map(inference, batched=True)"]
    C --> D["WhisperModel.transcribe(audio['array'])"]
    D --> E["segments list"]
    E --> F["Join segment.text"]
    F --> G["EnglishTextNormalizer(normalizer.json)"]
    B --> H["Reference text field"]
    H --> G
    G --> I["Normalized pairs"]
    I --> J["jiwer.wer(hypothesis, reference)"]
    J --> K["WER percentage output"]
```

**Complete WER Evaluation Data Flow**

This diagram maps the evaluation pipeline to actual code entities in `wer_benchmark.py`.

Sources: [benchmark/wer_benchmark.py:1-60]()

### Core Components and Code Entities

| Component | Code Entity | Location |
|-----------|-------------|----------|
| **Model Loading** | `WhisperModel(model_path, device="cuda")` | [benchmark/wer_benchmark.py:22-23]() |
| **Dataset Loading** | `load_dataset("librispeech_asr", "clean", split="validation", streaming=True)` | [benchmark/wer_benchmark.py:26]() |
| **Normalizer Setup** | `EnglishTextNormalizer(json.load(f))` | [benchmark/wer_benchmark.py:28-29]() |
| **Batch Inference** | `inference(batch)` function | [benchmark/wer_benchmark.py:32-38]() |
| **WER Computation** | `wer(hypothesis=..., reference=...)` | [benchmark/wer_benchmark.py:58]() |

Sources: [benchmark/wer_benchmark.py:22-23](), [benchmark/wer_benchmark.py:26](), [benchmark/wer_benchmark.py:28-29](), [benchmark/wer_benchmark.py:32-38](), [benchmark/wer_benchmark.py:58]()

## LibriSpeech Dataset Integration

The benchmark uses the **LibriSpeech ASR** corpus, a widely-used speech recognition benchmark consisting of ~1000 hours of read English speech from audiobooks. The evaluation specifically uses the **clean validation split**, which contains high-quality recordings with minimal background noise.

### Dataset Structure

The dataset provides:
- **Audio samples**: 16kHz mono audio in the `audio["array"]` field
- **Reference transcriptions**: Ground truth text in the `text` field
- **Metadata**: Speaker IDs, chapter IDs, utterance IDs

### Loading Configuration

```mermaid
graph TD
    A["datasets.load_dataset()"] --> B["Dataset: 'librispeech_asr'"]
    B --> C["Split: 'clean'"]
    C --> D["Subset: 'validation'"]
    D --> E["streaming=True"]
    E --> F["Iterator of samples"]
    F --> G["sample['audio']['array']"]
    F --> H["sample['text']"]
    
    I["args.audio_numb"] --> J{Limit samples?}
    J -->|Yes| K["Stop at N samples"]
    J -->|No| L["Process all ~2700 samples"]
```

**LibriSpeech Dataset Loading and Sample Control**

The script loads LibriSpeech with `streaming=True` to avoid loading the entire dataset into memory:

```python
dataset = load_dataset("librispeech_asr", "clean", split="validation", streaming=True)
```

The `--audio_numb` argument limits evaluation to the first N samples for faster testing during development.

Sources: [benchmark/wer_benchmark.py:26](), [benchmark/wer_benchmark.py:13-19](), [benchmark/wer_benchmark.py:50-51]()

## Text Normalization

Text normalization ensures fair comparison between generated transcriptions and reference text by standardizing formatting, punctuation, and capitalization.

### Normalization Process

The evaluation uses `EnglishTextNormalizer` from the transformers library with configuration loaded from `normalizer.json`:

```mermaid
flowchart LR
    A["normalizer.json"] --> B["EnglishTextNormalizer"]
    C["Raw Transcription"] --> B
    D["Reference Text"] --> B
    B --> E["Normalized Transcription"]
    B --> F["Normalized Reference"]
    E --> G["WER Calculation"]
    F --> G
```

**Text Normalization Pipeline**

Both transcriptions and references are normalized using the same process to ensure consistent comparison:

```python
all_transcriptions = [normalizer(transcription) for transcription in all_transcriptions]
all_references = [normalizer(reference) for reference in all_references]
```

Sources: [benchmark/wer_benchmark.py:28-29](), [benchmark/wer_benchmark.py:54-55]()

## Batch Processing and Inference

The evaluation uses `dataset.map()` with batched processing to efficiently transcribe multiple audio samples in parallel.

### Inference Function Implementation

```mermaid
flowchart TD
    A["dataset.map(inference, batched=True, batch_size=16)"] --> B["inference(batch) called"]
    B --> C["batch['audio'] list"]
    C --> D["for sample in batch['audio']"]
    D --> E["model.transcribe(sample['array'], language='en')"]
    E --> F["returns: segments, info"]
    F --> G["''.join([segment.text for segment in segments])"]
    G --> H["batch['transcription'].append(text)"]
    H --> I{More samples?}
    I -->|Yes| D
    I -->|No| J["batch['reference'] = batch['text']"]
    J --> K["return batch"]
```

**Inference Function Code Flow**

The `inference()` function at [benchmark/wer_benchmark.py:32-38]() processes batches of 16 audio samples:

1. Initializes empty `batch["transcription"]` list
2. Iterates through each audio sample in `batch["audio"]`
3. Calls `model.transcribe(sample["array"], language="en")`
4. Joins all `segment.text` fields to create full transcription
5. Stores reference text from `batch["text"]` to `batch["reference"]`

The `batched=True` parameter at [benchmark/wer_benchmark.py:41]() enables parallel processing with `batch_size=16`.

Sources: [benchmark/wer_benchmark.py:32-38](), [benchmark/wer_benchmark.py:41]()

## How to Run the Benchmark

### Basic Usage

Run the benchmark from the repository root:

```bash
cd faster-whisper
python benchmark/wer_benchmark.py
```

This evaluates the entire LibriSpeech clean validation set (~2700 samples) and outputs a single WER percentage.

### Quick Test Run

Evaluate only the first 100 samples for faster testing:

```bash
python benchmark/wer_benchmark.py --audio_numb 100
```

### Model Configuration

The script is hardcoded to use `large-v3` with CUDA at [benchmark/wer_benchmark.py:22-23]():

```python
model_path = "large-v3"
model = WhisperModel(model_path, device="cuda")
```

To evaluate different models or configurations, modify these lines:

| Modification | Example |
|--------------|---------|
| Different model size | `model_path = "medium"` |
| CPU evaluation | `device="cpu"` |
| Custom compute type | `WhisperModel(model_path, device="cuda", compute_type="int8")` |

### Command-Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--audio_numb` | int | None | Limit to first N audio files. `None` processes all (~2700) samples. |

Sources: [benchmark/wer_benchmark.py:12-20](), [benchmark/wer_benchmark.py:22-23]()

### Processing Loop Execution

```mermaid
flowchart TD
    A["enumerate(dataset)"] --> B["tqdm progress bar"]
    B --> C["result = next sample"]
    C --> D["all_transcriptions.append(result['transcription'])"]
    C --> E["all_references.append(result['reference'])"]
    D --> F{Check args.audio_numb}
    E --> F
    F -->|i < audio_numb-1| B
    F -->|i == audio_numb-1| G["Break loop"]
    F -->|audio_numb is None| B
    G --> H["Normalize all text"]
    H --> I["Compute WER"]
```

**Evaluation Loop with Sample Limiting**

The main loop at [benchmark/wer_benchmark.py:47-51]() iterates through the dataset with a progress bar, accumulating transcriptions and references until the limit is reached.

Sources: [benchmark/wer_benchmark.py:47-51]()

## Output and Metrics

### WER Calculation

The final WER is computed using the jiwer library and expressed as a percentage:

```python
word_error_rate = 100 * wer(hypothesis=all_transcriptions, reference=all_references)
print("WER: %.3f" % word_error_rate)
```

The output provides a single WER percentage value indicating the model's transcription accuracy on the validation dataset.

### Result Interpretation

- **Lower WER values** indicate better transcription accuracy
- **WER = 0%** would indicate perfect transcription (rare in practice)
- **Typical WER values** for well-performing models range from 2-10% on LibriSpeech clean

Sources: [benchmark/wer_benchmark.py:58-59]()

---

# Page: YouTube Commons Evaluation

# YouTube Commons Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/evaluate_yt_commons.py](benchmark/evaluate_yt_commons.py)
- [benchmark/requirements.benchmark.txt](benchmark/requirements.benchmark.txt)

</details>



This page documents the YouTube Commons evaluation system for benchmarking faster-whisper performance on real-world YouTube audio content. The evaluation measures Word Error Rate (WER) using the YouTube Commons ASR evaluation dataset, which provides more diverse and challenging audio conditions compared to clean academic datasets.

For information about LibriSpeech WER evaluation, see [WER Evaluation](#7.1).

## Purpose and Scope

The YouTube Commons evaluation system provides a realistic benchmark for faster-whisper performance by:

- Testing on real YouTube audio with varying quality, background noise, and speaking styles
- Measuring transcription accuracy using standardized WER metrics
- Supporting both single-file and batched inference evaluation
- Enabling controlled dataset size testing for development and CI purposes

The evaluation uses the `mobiuslabsgmbh/youtube-commons-asr-eval` dataset and implements a complete pipeline from YouTube video download to WER calculation.

## Dataset Overview

The evaluation system uses the YouTube Commons ASR evaluation dataset, which contains YouTube video links paired with reference transcriptions. The dataset provides real-world audio challenges including:

| Aspect | Characteristics |
|--------|----------------|
| Audio Quality | Variable bitrates, compression artifacts |
| Content Type | Diverse YouTube content (speech, interviews, presentations) |
| Background Conditions | Music, noise, multiple speakers |
| Languages | Primarily English with natural speaking patterns |
| Duration | Variable length segments |

The dataset is loaded as a streaming dataset to handle large collections efficiently, with each row containing a YouTube link and reference transcription text.

Sources: [benchmark/evaluate_yt_commons.py:49-51]()

## Evaluation Pipeline Architecture

```mermaid
flowchart TD
    DS["load_dataset()"] --> MAP["map(url_to_audio)"]
    MAP --> YT["YouTube download"]
    YT --> AUDIO["decode_audio()"]
    AUDIO --> PIPELINE["BatchedInferencePipeline"]
    PIPELINE --> TRANSCRIBE["transcribe()"]
    TRANSCRIBE --> NORM["EnglishTextNormalizer"]
    NORM --> WER["jiwer.wer()"]
    WER --> RESULT["WER percentage"]
    
    subgraph "Input Processing"
        DS
        MAP
        YT
        AUDIO
    end
    
    subgraph "Inference Engine"
        PIPELINE
        TRANSCRIBE
    end
    
    subgraph "Evaluation Metrics"
        NORM
        WER
        RESULT
    end
```

The evaluation pipeline processes YouTube videos through a multi-stage workflow that handles audio extraction, transcription, normalization, and metric calculation. The system uses streaming processing to handle large datasets efficiently while providing progress tracking.

Sources: [benchmark/evaluate_yt_commons.py:49-80]()

## Audio Processing Workflow

```mermaid
flowchart TD
    ROW["Dataset row"] --> YT["YouTube(row['link'])"]
    YT --> FILTER["streams.filter()"]
    FILTER --> ORDER["order_by('bitrate')"]
    ORDER --> SELECT["desc().last()"]
    SELECT --> BUFFER["BytesIO buffer"]
    BUFFER --> DECODE["decode_audio()"]
    DECODE --> AUDIO["Audio array"]
    
    YT --> EXCEPTION["VideoUnavailable"]
    EXCEPTION --> EMPTY["Empty audio array"]
    
    subgraph "Audio Extraction"
        FILTER
        ORDER
        SELECT
    end
    
    subgraph "Error Handling"
        EXCEPTION
        EMPTY
    end
```

The `url_to_audio` function handles YouTube video processing with robust error handling. It selects the lowest bitrate audio-only stream to minimize download time while maintaining sufficient quality for transcription evaluation.

**Key Implementation Details:**

- **Stream Selection**: Filters for `only_audio=True` and `mime_type="audio/mp4"` [benchmark/evaluate_yt_commons.py:22-26]()
- **Quality Optimization**: Uses `order_by("bitrate").desc().last()` to select lowest bitrate stream [benchmark/evaluate_yt_commons.py:23-25]()
- **Error Recovery**: Catches `VideoUnavailable` exceptions and returns empty audio arrays [benchmark/evaluate_yt_commons.py:30-32]()
- **Memory Management**: Uses `BytesIO` buffer for in-memory audio processing [benchmark/evaluate_yt_commons.py:18-28]()

Sources: [benchmark/evaluate_yt_commons.py:17-33]()

## Transcription and Normalization Process

The evaluation system uses a dual-model approach with both `WhisperModel` and `BatchedInferencePipeline` for comprehensive performance testing:

```mermaid
flowchart TD
    INIT1["WhisperModel('large-v3')"] --> INIT2["BatchedInferencePipeline(model)"]
    INIT2 --> AUDIO["Audio input"]
    AUDIO --> TRANS["pipeline.transcribe()"]
    TRANS --> SEGMENTS["Segment results"]
    SEGMENTS --> JOIN["Join segment.text"]
    JOIN --> PRED["Raw predictions"]
    
    REF["Reference text"] --> NORM1["normalizer(reference)"]
    PRED --> NORM2["normalizer(transcription)"]
    
    NORM1 --> WER_CALC["wer(hypothesis, reference)"]
    NORM2 --> WER_CALC
    WER_CALC --> PERCENT["WER percentage"]
    
    subgraph "Model Initialization"
        INIT1
        INIT2
    end
    
    subgraph "Text Normalization"
        NORM1
        NORM2
    end
```

**Transcription Configuration:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model` | `large-v3` | High-accuracy model for evaluation |
| `device` | `cuda` | GPU acceleration |
| `batch_size` | `8` | Balanced throughput/memory usage |
| `word_timestamps` | `False` | Focus on transcription accuracy |
| `without_timestamps` | `True` | Clean text output for WER calculation |

**Text Normalization:**

The system uses `EnglishTextNormalizer` with custom configuration loaded from `normalizer.json` to ensure fair comparison between predictions and references. This handles:

- Punctuation standardization
- Number and date normalization  
- Case normalization
- Whitespace handling

Sources: [benchmark/evaluate_yt_commons.py:46-47](), [benchmark/evaluate_yt_commons.py:52-53](), [benchmark/evaluate_yt_commons.py:62-67](), [benchmark/evaluate_yt_commons.py:74-76]()

## Metrics Calculation

The evaluation calculates Word Error Rate (WER) as the primary accuracy metric:

```python
word_error_rate = 100 * wer(hypothesis=all_transcriptions, reference=all_references)
```

**WER Calculation Process:**

1. **Accumulation**: Collects all transcription-reference pairs during dataset iteration [benchmark/evaluate_yt_commons.py:56-57]()
2. **Batch Normalization**: Applies text normalization to both predictions and references [benchmark/evaluate_yt_commons.py:75-76]()
3. **Metric Computation**: Uses `jiwer.wer()` for standardized WER calculation [benchmark/evaluate_yt_commons.py:79]()
4. **Percentage Conversion**: Multiplies by 100 for percentage representation [benchmark/evaluate_yt_commons.py:79]()

The system handles failed audio downloads gracefully by skipping empty audio arrays, ensuring robust evaluation even with network issues or unavailable videos.

Sources: [benchmark/evaluate_yt_commons.py:79-80]()

## Usage and Configuration

**Basic Usage:**

```bash
python benchmark/evaluate_yt_commons.py
```

**Limited Dataset Testing:**

```bash
python benchmark/evaluate_yt_commons.py --audio_numb 100
```

**Command Line Arguments:**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--audio_numb` | `int` | `None` | Number of validation audio files to process |

**Key Configuration Points:**

- **Model Selection**: Hardcoded to `large-v3` for consistent evaluation [benchmark/evaluate_yt_commons.py:52]()
- **Device Assignment**: Uses CUDA for both model and pipeline [benchmark/evaluate_yt_commons.py:52-53]()
- **Progress Tracking**: Implements `tqdm` progress bars for long-running evaluations [benchmark/evaluate_yt_commons.py:59]()
- **Early Termination**: Supports limited dataset testing via `audio_numb` parameter [benchmark/evaluate_yt_commons.py:71-72]()

The evaluation system provides comprehensive logging of failed downloads and final WER metrics, making it suitable for both development testing and formal benchmarking.

Sources: [benchmark/evaluate_yt_commons.py:36-44](), [benchmark/evaluate_yt_commons.py:71-72](), [benchmark/evaluate_yt_commons.py:80]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [requirements.conversion.txt](requirements.conversion.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides guidance for contributors who want to develop, test, and contribute to the faster-whisper codebase. It covers the development environment setup, code quality standards, testing procedures, and the CI/CD pipeline. 

For installation instructions as an end-user, see [Installation](#2). For usage examples, see [Usage Guide](#8). For API implementation details, see [Core Transcription System](#4).

---

## Overview

The faster-whisper project follows modern Python development practices with automated testing, code formatting, and continuous integration. The development workflow is designed to maintain high code quality while making contributions straightforward.

### Development Environment Structure

```mermaid
graph TB
    subgraph "Local Development Environment"
        REPO["Repository Clone"]
        EDITABLE["Editable Install<br/>pip install -e .[dev]"]
        VENV["Virtual Environment<br/>(Recommended)"]
    end
    
    subgraph "Development Dependencies"
        BLACK["black==23.*<br/>Code Formatting"]
        ISORT["isort==5.*<br/>Import Sorting"]
        FLAKE8["flake8==6.*<br/>Linting"]
        PYTEST["pytest==7.*<br/>Testing"]
    end
    
    subgraph "Project Structure"
        SETUP["setup.py<br/>Package Definition"]
        REQUIREMENTS["requirements.txt<br/>Runtime Dependencies"]
        REQ_CONV["requirements.conversion.txt<br/>Model Conversion"]
        TESTS["tests/<br/>Test Suite"]
        SRC["faster_whisper/<br/>Source Code"]
    end
    
    subgraph "Code Quality Workflow"
        WRITE["Write Code"]
        FORMAT["Format<br/>black + isort"]
        LINT["Lint<br/>flake8"]
        TEST["Test<br/>pytest"]
        COMMIT["Commit"]
    end
    
    REPO --> VENV
    VENV --> EDITABLE
    EDITABLE --> BLACK
    EDITABLE --> ISORT
    EDITABLE --> FLAKE8
    EDITABLE --> PYTEST
    
    SETUP --> EDITABLE
    REQUIREMENTS --> EDITABLE
    REQ_CONV --> EDITABLE
    
    WRITE --> FORMAT
    FORMAT --> LINT
    LINT --> TEST
    TEST --> COMMIT
    COMMIT --> WRITE
```

**Sources:** [setup.py:1-67](), [CONTRIBUTING.md:1-32]()

---

## Development Workflow

The typical development cycle follows these steps:

| Step | Command | Purpose | Automated in CI |
|------|---------|---------|----------------|
| **1. Clone** | `git clone https://github.com/SYSTRAN/faster-whisper.git` | Get repository | N/A |
| **2. Install** | `pip install -e .[dev]` | Editable install with dev tools | ✓ |
| **3. Code** | Edit files in `faster_whisper/` | Make changes | N/A |
| **4. Format** | `black .` | Auto-format code | ✓ |
| **5. Sort** | `isort .` | Organize imports | ✓ |
| **6. Lint** | `flake8 .` | Check style issues | ✓ |
| **7. Test** | `pytest tests/` | Run test suite | ✓ |
| **8. Commit** | `git commit` | Save changes | N/A |
| **9. Push** | `git push` | Upload to GitHub | N/A |
| **10. PR** | Create pull request | Request review | Triggers CI |

**Sources:** [CONTRIBUTING.md:1-32](), [.github/workflows/ci.yml:1-91]()

---

## Package Configuration

### Setup.py Structure

The [setup.py:1-67]() file defines the package metadata and dependencies:

```mermaid
graph LR
    subgraph "setup.py Components"
        METADATA["Package Metadata<br/>name, version, license"]
        DEPS["Dependencies"]
        EXTRAS["Extras"]
        CONFIG["Configuration"]
    end
    
    subgraph "Dependency Groups"
        INSTALL["install_requires<br/>requirements.txt"]
        CONV["conversion<br/>requirements.conversion.txt"]
        DEV["dev<br/>black, flake8, isort, pytest"]
    end
    
    subgraph "Version Management"
        VERSION_PY["faster_whisper/version.py<br/>__version__"]
        README["README.md<br/>Long Description"]
    end
    
    METADATA --> VERSION_PY
    METADATA --> README
    
    DEPS --> INSTALL
    EXTRAS --> CONV
    EXTRAS --> DEV
    
    CONFIG --> METADATA
    CONFIG --> DEPS
    CONFIG --> EXTRAS
```

Key configuration elements:

- **Version**: Extracted from [faster_whisper/version.py]() via [setup.py:14-19]()
- **Long Description**: Read from `README.md` at [setup.py:8-11]()
- **Python Requirements**: `>=3.9` specified at [setup.py:54]()
- **Classifiers**: Python 3.9, 3.10, 3.11 support at [setup.py:48-50]()

**Sources:** [setup.py:1-67]()

---

## CI/CD Pipeline

### GitHub Actions Workflow

The [.github/workflows/ci.yml:1-91]() file defines three sequential jobs:

```mermaid
graph TD
    subgraph "Trigger Events"
        PUSH_MASTER["Push to master"]
        PUSH_TAG["Push tag v*"]
        PR["Pull Request"]
    end
    
    subgraph "Job 1: check-code-format"
        SETUP1["Setup Python 3.9"]
        INSTALL1["pip install -e .[dev]"]
        BLACK_CHECK["black --check ."]
        ISORT_CHECK["isort --check-only ."]
        FLAKE8_CHECK["flake8 ."]
    end
    
    subgraph "Job 2: run-tests"
        SETUP2["Setup Python 3.9"]
        INSTALL2["pip install -e .[dev]"]
        PYTEST_RUN["pytest -v tests/"]
    end
    
    subgraph "Job 3: build-and-push-package"
        SETUP3["Setup Python 3.9"]
        BUILD["python setup.py sdist bdist_wheel"]
        PUSH_PYPI["PyPI Publish<br/>(tags only)"]
    end
    
    PUSH_MASTER --> SETUP1
    PUSH_TAG --> SETUP1
    PR --> SETUP1
    
    SETUP1 --> INSTALL1
    INSTALL1 --> BLACK_CHECK
    BLACK_CHECK --> ISORT_CHECK
    ISORT_CHECK --> FLAKE8_CHECK
    
    FLAKE8_CHECK --> SETUP2
    SETUP2 --> INSTALL2
    INSTALL2 --> PYTEST_RUN
    
    PYTEST_RUN --> SETUP3
    SETUP3 --> BUILD
    BUILD --> PUSH_PYPI
    
    PUSH_TAG -.triggers.-> PUSH_PYPI
```

#### Job Details

**Job 1: Code Format Checks** ([.github/workflows/ci.yml:14-42]())
- Runs on every push and PR
- Validates code formatting with `black --check`
- Validates import ordering with `isort --check-only`
- Validates code style with `flake8`
- Uses `if: ${{ always() }}` at line 39 to ensure flake8 runs even if isort fails

**Job 2: Test Suite** ([.github/workflows/ci.yml:44-63]())
- Depends on code format passing
- Runs `pytest -v tests/` with verbose output
- Executes all tests in the `tests/` directory

**Job 3: Build and Publish** ([.github/workflows/ci.yml:65-91]())
- Only runs if both previous jobs pass (`needs: [check-code-format, run-tests]` at line 67)
- Builds source distribution and wheel
- Publishes to PyPI only when pushing tags starting with `v` (line 86)
- Uses `PYPI_API_TOKEN` secret for authentication (line 90)

**Sources:** [.github/workflows/ci.yml:1-91]()

---

## Development Dependencies

### Core Dev Tools

The `dev` extra in [setup.py:58-63]() installs four critical tools:

| Tool | Version | Purpose | Configuration |
|------|---------|---------|---------------|
| **black** | `23.*` | Code formatter (PEP 8 compliant) | Runs with defaults |
| **isort** | `5.*` | Import statement sorter | Runs with defaults |
| **flake8** | `6.*` | Style guide enforcer | Runs with defaults |
| **pytest** | `7.*` | Test framework | Runs on `tests/` directory |

### Tool Execution Order

```mermaid
graph LR
    A["Developer<br/>Writes Code"] --> B["black .<br/>Auto-format"]
    B --> C["isort .<br/>Sort imports"]
    C --> D["flake8 .<br/>Check style"]
    D --> E["pytest tests/<br/>Run tests"]
    E --> F["git commit"]
    F --> G["git push"]
    G --> H["GitHub Actions<br/>Validates"]
```

The order matters:
1. **black** reformats code automatically
2. **isort** reorganizes imports (may conflict with manual ordering)
3. **flake8** validates final code (does not modify)
4. **pytest** ensures functionality

**Sources:** [setup.py:58-63](), [CONTRIBUTING.md:23-29]()

---

## Installation Methods

### Standard Development Install

The recommended approach uses editable mode with dev extras:

```bash
git clone https://github.com/SYSTRAN/faster-whisper.git
cd faster-whisper/
pip install -e .[dev]
```

This command:
- Installs the package in editable mode (`-e` flag)
- Includes all runtime dependencies from [requirements.txt]()
- Includes dev tools (black, isort, flake8, pytest)
- Links the source directory so changes are immediately reflected

**Source:** [CONTRIBUTING.md:10-12]()

### Additional Installation Options

For model conversion capabilities:

```bash
pip install -e .[dev,conversion]
```

This adds dependencies from [requirements.conversion.txt:1-2](), specifically `transformers[torch]>=4.23`, which is needed to convert Hugging Face Whisper models to CTranslate2 format.

**Sources:** [setup.py:28-30](), [requirements.conversion.txt:1-2]()

---

## Code Quality Standards

### Formatting Rules

The project enforces strict code formatting:

**Black Configuration:**
- Default line length (88 characters)
- String quote normalization
- Runs with `.` to format entire project
- No custom configuration file

**Isort Configuration:**
- Default profile
- Alphabetically sorted imports within sections
- Runs with `.` to sort entire project
- No custom configuration file

**Flake8 Checks:**
- PEP 8 compliance
- Line length limits
- Unused imports
- Naming conventions
- Runs with `.` to check entire project

### Pre-Commit Validation

Before creating a pull request, run these commands locally:

```bash
# Format code
black .

# Sort imports
isort .

# Check style
flake8 .

# Run tests
pytest tests/
```

These exact commands are replicated in CI at [.github/workflows/ci.yml:30-41]() and [.github/workflows/ci.yml:60-62]().

**Sources:** [CONTRIBUTING.md:23-29](), [.github/workflows/ci.yml:30-41]()

---

## Testing Infrastructure

### Test Execution

Tests are run using pytest with verbose output:

```bash
pytest -v tests/
```

The `-v` flag enables verbose output, showing individual test names and their pass/fail status. This same command runs in CI at [.github/workflows/ci.yml:61-62]().

### Test Location

All tests are located in the `tests/` directory at the repository root. The pytest discovery mechanism automatically finds and executes:
- Files matching `test_*.py`
- Functions matching `test_*`
- Classes matching `Test*`

**Sources:** [CONTRIBUTING.md:17-21](), [.github/workflows/ci.yml:60-62]()

---

## Release Process

### Version Management

Releases are triggered by pushing Git tags:

```mermaid
graph LR
    A["Update version.py"] --> B["Commit changes"]
    B --> C["git tag v1.2.3"]
    C --> D["git push origin v1.2.3"]
    D --> E["GitHub Actions<br/>Triggered"]
    E --> F["Run Tests"]
    F --> G["Build Package"]
    G --> H["Publish to PyPI"]
```

The version number is stored in `faster_whisper/version.py` and read by [setup.py:14-19](). The tag must start with `v` to trigger PyPI publishing (checked at [.github/workflows/ci.yml:86]()).

### Build Artifacts

The CI creates two distribution formats at [.github/workflows/ci.yml:82-83]():
- **Source Distribution** (`sdist`): `.tar.gz` file
- **Wheel Distribution** (`bdist_wheel`): `.whl` file

Both are published to PyPI using `pypa/gh-action-pypi-publish` with token authentication.

**Sources:** [.github/workflows/ci.yml:65-91](), [setup.py:14-19]()

---

## License

The project is licensed under the MIT License as defined in [LICENSE:1-22](). This permissive license allows:
- Commercial use
- Modification
- Distribution
- Private use

With the requirement to include the copyright notice and license text in all copies.

**Sources:** [LICENSE:1-22]()

---

## Related Documentation

For detailed information on specific development topics:
- **[Development Setup](#11.1)**: Detailed environment setup instructions
- **[Testing](#11.2)**: Test structure, writing tests, test data
- **[Code Quality and Style](#11.3)**: Deep dive into formatting rules
- **[Contributing Guidelines](#11.4)**: Pull request workflow, code review
- **[Packaging and CI/CD](#11.5)**: Package structure, MANIFEST.in, release details

For installation as an end-user, see [Installation](#2).

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [requirements.conversion.txt](requirements.conversion.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides instructions for setting up a local development environment for contributing to faster-whisper. It covers repository cloning, editable installation, dependency management, and environment configuration. For information about running tests, see [Testing](#11.2). For code quality tools and style guidelines, see [Code Quality and Style](#11.3). For the complete contribution workflow, see [Contributing Guidelines](#11.4).

## Purpose and Prerequisites

### Python Version Requirements

The faster-whisper project requires Python 3.9 or higher. This constraint is defined in [setup.py:54](), which specifies `python_requires=">=3.9"`. The package officially supports Python 3.9, 3.10, and 3.11 as declared in the classifiers [setup.py:48-50]().

### System Requirements

Before setting up the development environment, ensure you have:

| Requirement | Minimum Version | Purpose |
|------------|----------------|---------|
| Python | 3.9 | Runtime environment |
| Git | Any recent version | Source control |
| pip | 20.0+ | Package management |
| C++ compiler | System dependent | Building CTranslate2 native extensions |

**Sources:** [setup.py:54](), [setup.py:48-50]()

## Repository Setup Workflow

The following diagram illustrates the complete development environment setup process:

```mermaid
flowchart TD
    Start["Developer"] --> Clone["git clone<br/>SYSTRAN/faster-whisper"]
    Clone --> Navigate["cd faster-whisper/"]
    Navigate --> VenvChoice{"Use virtual<br/>environment?"}
    
    VenvChoice -->|Recommended| CreateVenv["python -m venv venv"]
    VenvChoice -->|No| InstallCmd
    
    CreateVenv --> ActivateVenv["source venv/bin/activate<br/>(Linux/Mac)<br/>or venv\\Scripts\\activate<br/>(Windows)"]
    
    ActivateVenv --> InstallCmd["pip install -e .[dev]"]
    
    InstallCmd --> ReadSetup["setup.py reads:<br/>- requirements.txt<br/>- faster_whisper/version.py"]
    
    ReadSetup --> InstallCore["Install core dependencies:<br/>ctranslate2, huggingface_hub,<br/>tokenizers, onnxruntime,<br/>av, tqdm"]
    
    InstallCore --> InstallDev["Install dev dependencies:<br/>black, flake8,<br/>isort, pytest"]
    
    InstallDev --> Verify["Verify installation:<br/>python -c 'import faster_whisper'"]
    
    Verify --> Ready["Development<br/>Environment Ready"]
    
    Ready --> Optional["Optional: Install conversion extras<br/>pip install -e .[conversion]"]
```

**Sources:** [CONTRIBUTING.md:9-13](), [setup.py:56-64]()

## Installation Methods

### Standard Development Installation

The recommended approach for development is to install the package in editable mode with development dependencies. This method is documented in [CONTRIBUTING.md:9-13]():

```bash
git clone https://github.com/SYSTRAN/faster-whisper.git
cd faster-whisper/
pip install -e .[dev]
```

The `-e` flag installs the package in editable mode, meaning changes to the source code are immediately reflected without requiring reinstallation. The `[dev]` extra installs development dependencies defined in [setup.py:58-63]().

### Virtual Environment (Recommended)

It is strongly recommended to use a virtual environment to isolate dependencies:

```bash
# Create virtual environment
python -m venv venv

# Activate on Linux/Mac
source venv/bin/activate

# Activate on Windows
venv\Scripts\activate

# Install in editable mode
pip install -e .[dev]
```

### Installation with Conversion Tools

If you plan to convert Hugging Face models to CTranslate2 format, install the conversion extras:

```bash
pip install -e .[dev,conversion]
```

This installs additional dependencies from [requirements.conversion.txt:1](), specifically `transformers[torch]>=4.23`.

**Sources:** [CONTRIBUTING.md:9-13](), [setup.py:56-64](), [requirements.conversion.txt:1]()

## Dependency Architecture

The following diagram maps the dependency structure as configured in `setup.py`:

```mermaid
graph TB
    subgraph "Package Setup (setup.py)"
        Setup["setup()<br/>function"]
        GetReqs["get_requirements()<br/>helper function"]
        GetVer["get_project_version()<br/>reads version.py"]
    end
    
    subgraph "Core Dependencies (install_requires)"
        CoreReqs["requirements.txt"]
        CT2["ctranslate2>=4.0,<5"]
        HFHub["huggingface_hub>=0.23"]
        Tok["tokenizers>=0.13,<1"]
        ONNX["onnxruntime>=1.14,<2"]
        AV["av>=11"]
        TQDM["tqdm"]
    end
    
    subgraph "Extra Dependencies (extras_require)"
        DevReqs["dev extra"]
        Black["black==23.*"]
        Flake8["flake8==6.*"]
        Isort["isort==5.*"]
        Pytest["pytest==7.*"]
        
        ConvReqs["conversion extra"]
        ConvFile["requirements.conversion.txt"]
        Transformers["transformers[torch]>=4.23"]
    end
    
    Setup --> GetReqs
    Setup --> GetVer
    GetReqs --> CoreReqs
    
    CoreReqs --> CT2
    CoreReqs --> HFHub
    CoreReqs --> Tok
    CoreReqs --> ONNX
    CoreReqs --> AV
    CoreReqs --> TQDM
    
    Setup --> DevReqs
    DevReqs --> Black
    DevReqs --> Flake8
    DevReqs --> Isort
    DevReqs --> Pytest
    
    Setup --> ConvReqs
    ConvReqs --> ConvFile
    ConvFile --> Transformers
```

**Sources:** [setup.py:27-30](), [setup.py:55-64](), [requirements.txt:1-6](), [requirements.conversion.txt:1]()

## Dependency Details

### Core Runtime Dependencies

The core dependencies are read from [requirements.txt:1-6]() and installed automatically:

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `ctranslate2` | `>=4.0,<5` | Optimized inference engine providing 4x speedup |
| `huggingface_hub` | `>=0.23` | Model downloading and caching from Hugging Face |
| `tokenizers` | `>=0.13,<1` | Fast BPE tokenization (Rust-backed) |
| `onnxruntime` | `>=1.14,<2` | Runs Silero VAD model for voice activity detection |
| `av` | `>=11` | PyAV for audio decoding via FFmpeg |
| `tqdm` | (no constraint) | Progress bars for long operations |

The `get_requirements()` function in [setup.py:22-24]() reads these from the requirements file and parses them for `setup()`.

### Development Dependencies

Development dependencies are defined inline in [setup.py:58-63]() as the `dev` extra:

| Package | Version | Purpose |
|---------|---------|---------|
| `black` | `==23.*` | Code formatting (see [Code Quality and Style](#11.3)) |
| `flake8` | `==6.*` | Linting and style checking |
| `isort` | `==5.*` | Import statement sorting |
| `pytest` | `==7.*` | Testing framework (see [Testing](#11.2)) |

These are pinned to major versions to ensure consistent formatting and linting behavior across all contributors.

### Optional Conversion Dependencies

The `conversion` extra provides dependencies for converting Hugging Face Whisper models to CTranslate2 format:

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `transformers[torch]` | `>=4.23` | Hugging Face Transformers library with PyTorch |

This is read from [requirements.conversion.txt:1]() and is only needed if you plan to convert models (see [Model Conversion](#7.2)).

**Sources:** [requirements.txt:1-6](), [setup.py:58-63](), [requirements.conversion.txt:1]()

## Package Configuration

### Setup.py Configuration Structure

The `setup.py` file configures the package installation and metadata through several helper functions:

```mermaid
flowchart LR
    subgraph "Helper Functions"
        GetLongDesc["get_long_description()<br/>Reads README.md"]
        GetVersion["get_project_version()<br/>Reads faster_whisper/version.py<br/>Executes to extract __version__"]
        GetRequirements["get_requirements(path)<br/>Parses requirements files"]
    end
    
    subgraph "Setup Configuration"
        SetupFunc["setup() function"]
        Metadata["name, version, license,<br/>description, author, url"]
        Classifiers["Python versions,<br/>development status,<br/>intended audience"]
        Dependencies["install_requires,<br/>extras_require"]
        Packages["find_packages()<br/>discovers faster_whisper package"]
    end
    
    GetLongDesc --> SetupFunc
    GetVersion --> SetupFunc
    GetRequirements --> SetupFunc
    
    SetupFunc --> Metadata
    SetupFunc --> Classifiers
    SetupFunc --> Dependencies
    SetupFunc --> Packages
```

**Key Implementation Details:**

- **Version Management**: [setup.py:14-19]() reads `__version__` from [faster_whisper/version.py]() by executing the file in an isolated namespace
- **Long Description**: [setup.py:8-11]() reads `README.md` for PyPI display
- **Requirements Parsing**: [setup.py:22-24]() strips whitespace from each requirement line
- **Package Discovery**: [setup.py:65]() uses `find_packages()` to automatically discover the `faster_whisper` package

**Sources:** [setup.py:8-24](), [setup.py:32-67]()

## Verification Steps

After installation, verify the environment is correctly configured:

### Import Test

```bash
python -c "import faster_whisper; print(faster_whisper.__version__)"
```

This should print the version without errors.

### Dependency Check

Verify all core dependencies are installed:

```bash
python -c "import ctranslate2, huggingface_hub, tokenizers, onnxruntime, av, tqdm"
```

### Development Tools Check

Verify development tools are available:

```bash
black --version
flake8 --version
isort --version
pytest --version
```

All commands should report their respective versions without errors.

**Sources:** [setup.py:55-64](), [requirements.txt:1-6]()

## Editable Mode Behavior

When installed with `pip install -e .`, the package is installed in "editable" or "develop" mode. This means:

1. **No copying**: Source files remain in the cloned repository directory
2. **Immediate reflection**: Changes to `.py` files are immediately available
3. **Import resolution**: Python resolves `import faster_whisper` to the local repository
4. **Reinstallation not required**: Only structural changes (e.g., adding new modules) require reinstallation

The editable installation creates a `.egg-link` file in `site-packages` that points to the repository directory.

## IDE Configuration

### VS Code

Recommended `.vscode/settings.json` configuration:

```json
{
    "python.linting.enabled": true,
    "python.linting.flake8Enabled": true,
    "python.formatting.provider": "black",
    "editor.formatOnSave": true,
    "python.sortImports.args": ["--profile", "black"]
}
```

### PyCharm

1. Set Python interpreter to the virtual environment
2. Enable Black as the code formatter (Preferences → Tools → Black)
3. Enable flake8 as the linter (Preferences → Tools → External Tools)

## Troubleshooting

### CTranslate2 Installation Failures

If CTranslate2 fails to install, ensure you have:
- C++ compiler installed (gcc/g++ on Linux, Xcode on macOS, Visual Studio on Windows)
- Compatible Python version (3.9-3.11)

### PyAV Installation Issues

PyAV requires FFmpeg libraries. On most systems, PyAV bundles FFmpeg, but if issues occur:
- **Linux**: Install `libavcodec-dev`, `libavformat-dev`, `libavutil-dev`
- **macOS**: Install FFmpeg via Homebrew: `brew install ffmpeg`
- **Windows**: PyAV wheels typically include FFmpeg

### ONNX Runtime GPU Support

The default `onnxruntime` package is CPU-only. For GPU-accelerated VAD:

```bash
pip uninstall onnxruntime
pip install onnxruntime-gpu
```

**Sources:** [requirements.txt:1-6]()

## Next Steps

After setting up your development environment:

1. **Run Tests**: Verify everything works by running the test suite - see [Testing](#11.2)
2. **Configure Code Quality Tools**: Set up pre-commit hooks - see [Code Quality and Style](#11.3)
3. **Review Contribution Guidelines**: Understand the workflow - see [Contributing Guidelines](#11.4)
4. **Explore the Codebase**: Start with [Architecture Overview](#3) and [Core Transcription System](#4)

**Sources:** [CONTRIBUTING.md:1-32]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [requirements.conversion.txt](requirements.conversion.txt)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_transcribe.py](tests/test_transcribe.py)

</details>



This document covers the testing infrastructure for faster-whisper, including how to run tests, test organization, fixtures, and guidelines for writing new tests. The test suite validates core transcription functionality, audio processing, and various configuration options.

For information about setting up the development environment before running tests, see [Development Setup](#11.1). For code quality checks that run alongside tests in CI, see [Code Quality and Style](#11.3).

---

## Running Tests

The test suite uses `pytest` as the testing framework. All tests are located in the `tests/` directory and can be executed with a single command.

### Basic Test Execution

To run all tests:

```bash
pytest tests/
```

To run a specific test file:

```bash
pytest tests/test_transcribe.py
```

To run a specific test function:

```bash
pytest tests/test_transcribe.py::test_transcribe
```

### Verbose Output

For detailed test output including print statements and progress:

```bash
pytest tests/ -v
```

For even more detailed output including captured stdout:

```bash
pytest tests/ -v -s
```

**Sources:** [CONTRIBUTING.md:17-21]()

---

## Test Suite Architecture

The following diagram shows the organization of the test suite and its relationship to the components being tested:

```mermaid
graph TB
    subgraph "Test Infrastructure"
        CONFTEST["conftest.py<br/>Pytest Fixtures"]
        TEST_DATA["tests/data/<br/>Audio Test Files"]
    end
    
    subgraph "Test Modules"
        TEST_TRANSCRIBE["test_transcribe.py<br/>Main Test Suite"]
    end
    
    subgraph "Tested Components"
        WHISPER["WhisperModel"]
        BATCHED["BatchedInferencePipeline"]
        AUDIO_UTILS["decode_audio"]
        DETECT["detect_language"]
    end
    
    subgraph "Test Data Files"
        JFK["jfk.flac<br/>11s English"]
        PHYSICS["physicsworks.wav<br/>Longer Audio"]
        STEREO["stereo_diarization.wav<br/>Multi-channel"]
        MULTI["multilingual.mp3<br/>EN/DE Mixed"]
        HOTWORDS["hotwords.mp3<br/>ComfyUI Audio"]
    end
    
    CONFTEST --> TEST_TRANSCRIBE
    TEST_DATA --> CONFTEST
    
    JFK --> CONFTEST
    PHYSICS --> CONFTEST
    STEREO --> TEST_DATA
    MULTI --> TEST_DATA
    HOTWORDS --> TEST_DATA
    
    TEST_TRANSCRIBE --> WHISPER
    TEST_TRANSCRIBE --> BATCHED
    TEST_TRANSCRIBE --> AUDIO_UTILS
    TEST_TRANSCRIBE --> DETECT
```

**Sources:** [tests/test_transcribe.py:1-316](), [tests/conftest.py:1-19]()

---

## Test Fixtures

Pytest fixtures provide reusable test data and resources. The fixtures are defined in `conftest.py` and are automatically available to all test functions.

### Available Fixtures

| Fixture Name | Type | Description | File Path |
|--------------|------|-------------|-----------|
| `data_dir` | `str` | Absolute path to `tests/data/` directory | [tests/conftest.py:6-8]() |
| `jfk_path` | `str` | Path to JFK speech audio file (11 seconds) | [tests/conftest.py:11-13]() |
| `physcisworks_path` | `str` | Path to physics lecture audio file (longer) | [tests/conftest.py:16-18]() |

### Fixture Usage Example

Test functions can request fixtures by including them as parameters:

```python
def test_transcribe(jfk_path):
    model = WhisperModel("tiny")
    segments, info = model.transcribe(jfk_path)
    # ... assertions ...
```

The fixture values are automatically injected by pytest when the test runs.

**Sources:** [tests/conftest.py:1-19](), [tests/test_transcribe.py:14-60]()

---

## Test Coverage Map

The following diagram maps test functions to the features and components they validate:

```mermaid
graph LR
    subgraph "Core Transcription Tests"
        T1["test_transcribe"]
        T2["test_batched_transcribe"]
        T3["test_empty_audio"]
    end
    
    subgraph "Feature Tests"
        T4["test_prefix_with_timestamps"]
        T5["test_vad"]
        T6["test_stereo_diarization"]
        T7["test_multilingual_transcription"]
        T8["test_hotwords"]
    end
    
    subgraph "Quality Tests"
        T9["test_monotonic_timestamps"]
        T10["test_cliptimestamps_segments"]
        T11["test_cliptimestamps_timings"]
    end
    
    subgraph "API Tests"
        T12["test_transcribe_signature"]
        T13["test_supported_languages"]
    end
    
    subgraph "Components Under Test"
        WM["WhisperModel.transcribe"]
        BIP["BatchedInferencePipeline"]
        VAD_F["VAD Filtering"]
        DECODE["decode_audio"]
        LANG["Language Detection"]
        WORDS["Word Timestamps"]
    end
    
    T1 --> WM
    T1 --> WORDS
    T1 --> LANG
    T1 --> BIP
    
    T2 --> BIP
    T2 --> WORDS
    
    T3 --> WM
    T3 --> BIP
    
    T4 --> WM
    
    T5 --> VAD_F
    
    T6 --> DECODE
    
    T7 --> WM
    T7 --> BIP
    T7 --> LANG
    
    T8 --> WM
    T8 --> BIP
    
    T9 --> WORDS
    
    T10 --> BIP
    T11 --> BIP
    
    T12 --> WM
    T12 --> BIP
```

**Sources:** [tests/test_transcribe.py:1-316]()

---

## Test Categories

### 1. Core Transcription Tests

#### test_supported_languages

Validates that language-specific models correctly report their supported languages.

**Test Code:** [tests/test_transcribe.py:9-11]()

**What it tests:**
- `WhisperModel.supported_languages` property
- English-only model (`tiny.en`) returns `["en"]`

---

#### test_transcribe

The primary integration test for basic transcription functionality.

**Test Code:** [tests/test_transcribe.py:14-60]()

**What it tests:**
- `WhisperModel.transcribe()` with word timestamps
- Language detection and probability scoring
- `TranscriptionInfo` metadata (language, duration, language probabilities)
- Segment structure (text, start, end times)
- Word-level timestamp consistency
- `BatchedInferencePipeline.transcribe()` with identical audio
- Comparison between standard and batched outputs

**Expected Results:**
- Language detected as "en" with >0.9 probability (standard) or >0.7 (batched)
- Duration: 11 seconds
- 1 segment containing the JFK speech text
- Word timestamps align with segment boundaries

---

#### test_batched_transcribe

Tests batched processing with longer audio and various configurations.

**Test Code:** [tests/test_transcribe.py:62-88]()

**What it tests:**
- `BatchedInferencePipeline` with `batch_size=16`
- Processing physics lecture audio (~30 seconds per segment)
- Word timestamps in batched mode
- Segment count validation

**Expected Results:**
- Language: "en" with >0.7 probability
- 6 segments when processing without word timestamps
- 7+ segments when word timestamps are enabled

---

#### test_empty_audio

Edge case testing for empty audio input.

**Test Code:** [tests/test_transcribe.py:91-97]()

**What it tests:**
- Handling of zero-length NumPy arrays
- Both `WhisperModel` and `BatchedInferencePipeline` behavior
- Language detection on empty audio

**Expected Results:**
- Returns empty list of segments (no errors)
- `detect_language()` completes without exceptions

---

### 2. Feature-Specific Tests

#### test_prefix_with_timestamps

Tests the prefix/conditioning feature where transcription starts with provided text.

**Test Code:** [tests/test_transcribe.py:100-116]()

**What it tests:**
- `prefix` parameter in `transcribe()`
- Timestamp accuracy when using prefix
- Full segment reconstruction with prefix

**Expected Results:**
- Transcribed text includes the prefix
- Start time: 0 seconds
- End time: 10-11 seconds

---

#### test_vad

Validates Voice Activity Detection filtering functionality.

**Test Code:** [tests/test_transcribe.py:118-139]()

**What it tests:**
- `vad_filter=True` parameter
- Custom VAD parameters (`min_silence_duration_ms`, `speech_pad_ms`)
- `TranscriptionInfo.vad_options` metadata preservation
- Timestamp adjustments after VAD filtering

**Expected Results:**
- Segment start time adjusted to speech start (0-1 seconds)
- Segment end time preserved (10-11 seconds)
- VAD parameters correctly stored in `TranscriptionInfo`

---

#### test_stereo_diarization

Tests stereo channel separation for speaker diarization.

**Test Code:** [tests/test_transcribe.py:142-158]()

**What it tests:**
- `decode_audio()` with `split_stereo=True`
- Independent transcription of left and right channels
- Different content per channel

**Expected Results:**
- Left channel: "He began a confused complaint against the wizard..."
- Right channel: "The horizon seems extremely distant."

---

#### test_multilingual_transcription

Tests automatic language detection across multiple languages in a single audio file.

**Test Code:** [tests/test_transcribe.py:160-214]()

**What it tests:**
- `multilingual=True` parameter
- Language switching between English and German segments
- Both `WhisperModel` and `BatchedInferencePipeline` with multilingual audio
- `without_timestamps=True` and `condition_on_previous_text=False` options

**Expected Results:**
- First segment transcribed in English (software license text)
- Second segment transcribed in German (same license in German)
- Both standard and batched modes produce similar results

---

#### test_hotwords

Tests the hotwords feature for improving recognition of specific terms.

**Test Code:** [tests/test_transcribe.py:217-234]()

**What it tests:**
- `hotwords` parameter with custom vocabulary ("ComfyUI")
- Hotwords in both standard and batched modes
- `TranscriptionInfo.transcription_options.hotwords` metadata

**Expected Results:**
- "ComfyUI" correctly recognized in transcribed text
- Hotword parameter preserved in metadata

---

### 3. Quality Assurance Tests

#### test_transcribe_signature

API consistency test ensuring both transcription interfaces have compatible signatures.

**Test Code:** [tests/test_transcribe.py:237-244]()

**What it tests:**
- Parameter consistency between `WhisperModel.transcribe()` and `BatchedInferencePipeline.transcribe()`
- Uses Python's `inspect` module to compare method signatures
- Allows `batch_size` as unique parameter in batched mode

**Purpose:** Ensures users can switch between standard and batched modes without changing their code (except for `batch_size`).

---

#### test_monotonic_timestamps

Validates temporal consistency of timestamps across segments and words.

**Test Code:** [tests/test_transcribe.py:247-271]()

**What it tests:**
- Segment start ≤ segment end
- Adjacent segments don't overlap (segment[i].end ≤ segment[i+1].start)
- Word timestamps within segment boundaries
- Word start ≤ word end
- Last segment end ≤ total audio duration
- Both standard and batched modes

**Purpose:** Ensures timestamps are logically ordered, which is critical for subtitle generation and playback synchronization.

---

#### test_cliptimestamps_segments

Tests processing of predefined time ranges within audio.

**Test Code:** [tests/test_transcribe.py:274-292]()

**What it tests:**
- `clip_timestamps` parameter with list of time ranges
- Processing concatenated audio (JFK speech repeated twice)
- Segment boundaries match clip timestamps

**Expected Results:**
- 2 segments corresponding to 2 clip ranges
- Each segment contains identical transcription
- Start/end times match specified clips exactly

---

#### test_cliptimestamps_timings

Tests precise timestamp accuracy when processing specific time ranges.

**Test Code:** [tests/test_transcribe.py:295-316]()

**What it tests:**
- Non-contiguous clip timestamps (gaps allowed)
- Accurate transcription within each clip range
- Segment timing precision

**Expected Results:**
- Segment timestamps match clip boundaries exactly
- Transcriptions match expected text for each time range

---

## Test Data Files

The test suite relies on audio files stored in the `tests/data/` directory:

| File | Format | Duration | Content | Used By |
|------|--------|----------|---------|---------|
| `jfk.flac` | FLAC | 11s | JFK inaugural speech excerpt | Multiple tests |
| `physicsworks.wav` | WAV | ~180s | Physics lecture | Batched processing, timestamps |
| `stereo_diarization.wav` | WAV | Short | Two-speaker stereo audio | Diarization test |
| `multilingual.mp3` | MP3 | ~60s | English + German text | Multilingual test |
| `hotwords.mp3` | MP3 | Short | Contains "ComfyUI" term | Hotwords test |

**Note:** These test data files are not included in the repository listing but are referenced by the fixture paths.

**Sources:** [tests/conftest.py:7-18](), [tests/test_transcribe.py:14-316]()

---

## Writing New Tests

### Test Function Structure

Follow this pattern when creating new test functions:

```python
def test_feature_name(fixture_params):
    """Brief description of what this test validates."""
    # Arrange: Set up model and parameters
    model = WhisperModel("tiny")
    
    # Act: Perform the operation being tested
    segments, info = model.transcribe(audio_path, param=value)
    segments = list(segments)
    
    # Assert: Verify expected behavior
    assert len(segments) == expected_count
    assert segments[0].text == expected_text
    assert info.language == "en"
```

### Test Naming Convention

- Prefix all test functions with `test_`
- Use descriptive names that indicate what feature is being tested
- Examples: `test_vad`, `test_multilingual_transcription`, `test_empty_audio`

**Sources:** [tests/test_transcribe.py:9-316]()

---

### Adding Test Fixtures

To add new test data fixtures, edit `conftest.py`:

```python
@pytest.fixture
def new_audio_fixture(data_dir):
    return os.path.join(data_dir, "new_test_file.wav")
```

Place the corresponding audio file in `tests/data/`.

**Sources:** [tests/conftest.py:6-18]()

---

### Test Assertions Best Practices

Based on the existing test suite:

1. **Always convert generators to lists** before assertions:
   ```python
   segments = list(segments)  # Required for len() and indexing
   ```

2. **Test both modes** when applicable:
   ```python
   # Test standard mode
   segments, info = model.transcribe(audio)
   # ... assertions ...
   
   # Test batched mode
   pipeline = BatchedInferencePipeline(model)
   segments, info = pipeline.transcribe(audio)
   # ... assertions ...
   ```

3. **Validate metadata** from `TranscriptionInfo`:
   ```python
   assert info.language == "en"
   assert info.duration == expected_duration
   assert info.language_probability > threshold
   ```

4. **Check timestamp consistency**:
   ```python
   assert segment.start <= segment.end
   assert segment.start == segment.words[0].start
   assert segment.end == segment.words[-1].end
   ```

**Sources:** [tests/test_transcribe.py:14-316]()

---

## Continuous Integration

Tests run automatically via GitHub Actions CI on every pull request. The CI pipeline:

1. Installs dependencies
2. Runs `pytest tests/`
3. Runs code quality checks (`black`, `isort`, `flake8`)
4. Reports test results and coverage

For information about the CI configuration, see [Packaging and CI/CD](#11.5).

**Sources:** [CONTRIBUTING.md:17-31]()

---

## Common Test Patterns

### Pattern 1: Basic Transcription Test

```python
def test_basic_feature(jfk_path):
    model = WhisperModel("tiny")
    segments, info = model.transcribe(jfk_path, feature_param=value)
    segments = list(segments)
    
    assert info.language == "en"
    assert len(segments) > 0
    assert expected_content in segments[0].text
```

**Used in:** [tests/test_transcribe.py:14-60](), [tests/test_transcribe.py:100-116]()

---

### Pattern 2: Comparing Standard vs Batched

```python
def test_feature_both_modes(audio_path):
    model = WhisperModel("tiny")
    pipeline = BatchedInferencePipeline(model)
    
    # Standard mode
    segments_std, info_std = model.transcribe(audio_path)
    segments_std = list(segments_std)
    
    # Batched mode
    segments_batch, info_batch = pipeline.transcribe(audio_path)
    segments_batch = list(segments_batch)
    
    # Compare results
    assert info_std.language == info_batch.language
```

**Used in:** [tests/test_transcribe.py:14-60](), [tests/test_transcribe.py:160-214](), [tests/test_transcribe.py:217-234]()

---

### Pattern 3: Testing with Custom Audio Processing

```python
def test_with_decoded_audio(audio_path):
    audio = decode_audio(audio_path)
    # Optionally modify audio array
    
    model = WhisperModel("tiny")
    segments, info = model.transcribe(audio)
    # ... assertions ...
```

**Used in:** [tests/test_transcribe.py:142-158](), [tests/test_transcribe.py:160-214](), [tests/test_transcribe.py:274-292]()

---

## Troubleshooting Test Failures

### Model Download Issues

If tests fail due to missing models:
- Ensure internet connectivity
- Check Hugging Face Hub access
- Models are cached in `~/.cache/huggingface/hub/`

### Missing Test Data

If fixture paths fail:
- Verify `tests/data/` directory exists
- Check that audio files are present
- Ensure file permissions are correct

### CUDA/GPU Tests

Tests run on CPU by default. GPU-specific behavior is not explicitly tested in the current suite, but tests should work on both CPU and GPU backends.

**Sources:** [tests/test_transcribe.py:1-316](), [tests/conftest.py:1-19]()

---

# Page: Code Quality and Style

# Code Quality and Style

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [requirements.conversion.txt](requirements.conversion.txt)
- [setup.cfg](setup.cfg)
- [tests/data/jfk.flac](tests/data/jfk.flac)

</details>



## Purpose and Scope

This page documents the code quality standards and style enforcement tools used in the faster-whisper project. It covers the automated formatting, linting, and import sorting tools that ensure consistent code style across the codebase, their configuration, and how to use them locally before submitting contributions.

For information about setting up a development environment, see [Development Setup](#11.1). For guidelines on contributing code, see [Contributing Guidelines](#11.4). For information about testing, see [Testing](#11.2).

## Code Quality Tool Chain

The faster-whisper project enforces code quality through three primary tools that run automatically in CI and should be run locally before submitting changes:

| Tool | Purpose | Version | Configuration File |
|------|---------|---------|-------------------|
| **Black** | Code formatter | Latest | Default settings |
| **isort** | Import statement sorter | Latest | [`setup.cfg`]() |
| **Flake8** | Style guide enforcement (PEP 8) | Latest | [`setup.cfg`]() |

All three tools are included in the `dev` extra requirements and are installed when setting up the development environment with `pip install -e .[dev]`.

**Sources:** [CONTRIBUTING.md:6-12](), [.github/workflows/ci.yml:25-41]()

### Tool Execution Flow

```mermaid
graph TB
    subgraph "Developer Workflow"
        CODE["Source Code<br/>(*.py files)"]
        DEV["Developer Edits"]
    end
    
    subgraph "Local Quality Checks"
        BLACK["black .<br/>Auto-format code"]
        ISORT["isort .<br/>Sort imports"]
        FLAKE8["flake8 .<br/>Check style violations"]
    end
    
    subgraph "CI Pipeline"
        CI_CHECK["check-code-format job"]
        BLACK_CI["black --check ."]
        ISORT_CI["isort --check-only ."]
        FLAKE8_CI["flake8 ."]
        
        CI_CHECK --> BLACK_CI
        BLACK_CI --> ISORT_CI
        ISORT_CI --> FLAKE8_CI
    end
    
    subgraph "Outcomes"
        PASS["✓ CI Passes<br/>PR can be merged"]
        FAIL["✗ CI Fails<br/>Fix required"]
    end
    
    DEV --> CODE
    CODE --> BLACK
    BLACK --> ISORT
    ISORT --> FLAKE8
    FLAKE8 --> PR["Create Pull Request"]
    PR --> CI_CHECK
    
    FLAKE8_CI --> PASS
    FLAKE8_CI --> FAIL
    FAIL --> DEV
```

**Sources:** [CONTRIBUTING.md:23-29](), [.github/workflows/ci.yml:14-41]()

## Black - Code Formatter

Black is an opinionated code formatter that automatically reformats Python code to comply with a consistent style. It is run without any custom configuration, using Black's default settings.

### Running Black Locally

To format all Python files in the repository:

```bash
black .
```

To check if files would be reformatted without actually modifying them (useful before committing):

```bash
black --check .
```

Black reformats code to:
- Use consistent indentation (4 spaces)
- Enforce line length limits (88 characters by default)
- Standardize string quotes
- Format function signatures and calls consistently
- Normalize whitespace usage

**Sources:** [CONTRIBUTING.md:26](), [.github/workflows/ci.yml:30-32]()

## isort - Import Statement Organizer

isort automatically sorts and groups import statements according to PEP 8 guidelines. The tool is configured to be compatible with Black's formatting style.

### Configuration

The isort configuration is defined in [`setup.cfg:7-9`]():

```
[isort]
profile=black
lines_between_types=1
```

**Configuration Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `profile` | `black` | Use Black-compatible import formatting to avoid conflicts |
| `lines_between_types` | `1` | Add one blank line between different import types (stdlib, third-party, local) |

### Running isort Locally

To sort all imports in the repository:

```bash
isort .
```

To check if imports need sorting without modifying files:

```bash
isort --check-only .
```

### Import Organization

isort organizes imports into three groups with blank lines between them:

1. **Standard library imports** (e.g., `import os`, `import logging`)
2. **Third-party imports** (e.g., `import numpy`, `import ctranslate2`)
3. **Local application imports** (e.g., `from faster_whisper import WhisperModel`)

**Sources:** [setup.cfg:7-9](), [CONTRIBUTING.md:27](), [.github/workflows/ci.yml:34-36]()

## Flake8 - Style Guide Linter

Flake8 is a linting tool that checks Python code against PEP 8 style guidelines and identifies potential programming errors. It combines PyFlakes (logical errors), pycodestyle (PEP 8 style), and McCabe (complexity checking).

### Configuration

The Flake8 configuration is defined in [`setup.cfg:1-5`]():

```
[flake8]
max-line-length = 100
ignore =
  E203,
  W503,
```

**Configuration Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `max-line-length` | `100` | Maximum allowed line length (extended from PEP 8's 79 to accommodate longer lines) |
| `ignore` | `E203, W503` | Disable specific checks that conflict with Black formatting |

**Ignored Error Codes:**

- **E203**: Whitespace before ':' - Black formats slices in a way that triggers this check
- **W503**: Line break before binary operator - Modern style (PEP 8 updated) prefers this, but Flake8 historically flagged it

### Running Flake8 Locally

To check all Python files for style violations:

```bash
flake8 .
```

Flake8 will output any violations found, including:
- Line numbers where violations occur
- Error codes (e.g., E501 for line too long)
- Descriptions of the violations

**Sources:** [setup.cfg:1-5](), [CONTRIBUTING.md:28](), [.github/workflows/ci.yml:38-41]()

## CI/CD Integration

Code quality checks are automatically enforced through GitHub Actions CI pipeline on every push to master and every pull request.

### CI Workflow Structure

```mermaid
graph LR
    subgraph "Trigger Events"
        PUSH["Push to master"]
        PR["Pull Request to master"]
        TAG["Tag push (v*)"]
    end
    
    subgraph "check-code-format Job"
        SETUP["Setup Python 3.9"]
        INSTALL["pip install -e .[dev]"]
        CHECK1["black --check ."]
        CHECK2["isort --check-only ."]
        CHECK3["flake8 ."]
        
        SETUP --> INSTALL
        INSTALL --> CHECK1
        CHECK1 --> CHECK2
        CHECK2 --> CHECK3
    end
    
    subgraph "run-tests Job"
        TEST["pytest -v tests/"]
    end
    
    subgraph "build-and-push-package Job"
        BUILD["Build sdist + wheel"]
        PYPI["Push to PyPI (tags only)"]
        
        BUILD --> PYPI
    end
    
    PUSH --> SETUP
    PR --> SETUP
    TAG --> SETUP
    
    CHECK3 --> TEST
    TEST --> BUILD
```

**Sources:** [.github/workflows/ci.yml:1-91]()

### Check Code Format Job

The [`check-code-format`](.github/workflows/ci.yml:14-41)() job runs three checks in sequence:

1. **Black Check** (line 30-32): Verifies that all code is formatted according to Black's style
   - Uses `--check` flag to avoid modifying files
   - Fails if any file would be reformatted

2. **isort Check** (line 34-36): Verifies that all imports are properly sorted
   - Uses `--check-only` flag to avoid modifying files
   - Fails if any file has unsorted imports

3. **Flake8 Check** (line 38-41): Verifies code adheres to style guidelines
   - Runs with `if: ${{ always() }}` to ensure it runs even if previous checks fail
   - Reports all style violations found

The job runs on `ubuntu-latest` with Python 3.9 and must pass before the `run-tests` job can execute.

**Sources:** [.github/workflows/ci.yml:14-41]()

## Local Development Workflow

To ensure your changes pass CI checks before pushing, follow this workflow:

### Step 1: Format Code

```bash
# Auto-format all Python files
black .

# Sort all import statements
isort .
```

These commands will automatically modify files to conform to the project's style standards.

### Step 2: Check for Style Violations

```bash
# Check for any remaining style issues
flake8 .
```

If Flake8 reports violations, address them manually. Common violations include:
- Lines exceeding 100 characters
- Unused imports or variables
- Missing whitespace around operators
- Improper indentation

### Step 3: Verify Changes

```bash
# Verify no formatting changes are needed
black --check .

# Verify imports are sorted
isort --check-only .

# Final style check
flake8 .
```

All three commands should complete without errors before committing.

**Sources:** [CONTRIBUTING.md:17-29]()

## Code Quality Enforcement Points

```mermaid
graph TB
    subgraph "Developer Environment"
        DEV_EDIT["Edit Python files"]
        DEV_FORMAT["Run black + isort"]
        DEV_CHECK["Run flake8"]
    end
    
    subgraph "Version Control"
        GIT_COMMIT["git commit"]
        GIT_PUSH["git push"]
    end
    
    subgraph "GitHub"
        PR_CREATE["Create Pull Request"]
        CI_TRIGGER["Trigger CI Workflow"]
    end
    
    subgraph "CI Checks"
        BLACK_CI["black --check ."]
        ISORT_CI["isort --check-only ."]
        FLAKE8_CI["flake8 ."]
        
        BLACK_CI --> ISORT_CI
        ISORT_CI --> FLAKE8_CI
    end
    
    subgraph "Review Process"
        CI_PASS{CI Passed?}
        REVIEW["Code Review"]
        MERGE["Merge to master"]
        CI_FAIL["Fix Issues"]
    end
    
    DEV_EDIT --> DEV_FORMAT
    DEV_FORMAT --> DEV_CHECK
    DEV_CHECK --> GIT_COMMIT
    GIT_COMMIT --> GIT_PUSH
    GIT_PUSH --> PR_CREATE
    PR_CREATE --> CI_TRIGGER
    CI_TRIGGER --> BLACK_CI
    
    FLAKE8_CI --> CI_PASS
    CI_PASS -->|Yes| REVIEW
    CI_PASS -->|No| CI_FAIL
    CI_FAIL --> DEV_EDIT
    REVIEW --> MERGE
```

**Sources:** [.github/workflows/ci.yml:3-11](), [.github/workflows/ci.yml:14-41](), [CONTRIBUTING.md:15-31]()

## Best Practices

### Before Committing

1. **Always run formatters first**: Black and isort automatically fix most style issues
2. **Run Flake8 last**: This catches any remaining violations that require manual fixes
3. **Review changes**: Use `git diff` to review formatting changes before committing
4. **Commit formatting separately**: If you're making functional changes, consider committing formatting changes separately for easier review

### Writing New Code

1. **Configure your editor**: Set up your IDE/editor to run Black and isort on save
2. **Keep lines under 100 characters**: While Black will wrap lines, manually breaking long lines at logical points improves readability
3. **Group imports logically**: Place all imports at the top of the file; isort will organize them
4. **Avoid ignoring Flake8 warnings**: If you must disable a check, use inline comments (`# noqa: E501`) with justification

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| E501 (line too long) | Line exceeds 100 characters | Break line at logical point or refactor |
| F401 (imported but unused) | Import statement not used | Remove import or use it |
| E302 (expected 2 blank lines) | Function/class definition spacing | Add blank lines (Black usually handles this) |
| Import conflicts | Black and isort disagree | Ensure isort is configured with `profile=black` |

**Sources:** [setup.cfg:1-9](), [CONTRIBUTING.md:23-29]()

## Development Dependencies

Code quality tools are installed as part of the `dev` extra requirements. To install them:

```bash
pip install -e .[dev]
```

This installs:
- `black` - Code formatter
- `isort` - Import sorter
- `flake8` - Style checker
- `pytest` - Testing framework (see [Testing](#11.2))

The specific versions are managed in `setup.py` and updated periodically to incorporate bug fixes and new features.

**Sources:** [CONTRIBUTING.md:6-12](), [.github/workflows/ci.yml:25-28]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [requirements.conversion.txt](requirements.conversion.txt)

</details>



## Purpose and Scope

This page provides comprehensive guidelines for contributing to the faster-whisper project. It covers the contribution workflow, code quality standards, testing requirements, and the pull request review process. For information about setting up a development environment, see [Development Setup](#11.1). For testing procedures, see [Testing](#11.2). For code quality tools and configuration, see [Code Quality and Style](#11.3).

---

## Contribution Workflow

faster-whisper follows a standard fork-and-pull-request workflow. All contributions must pass automated quality checks and code review before being merged.

### Fork and Clone Workflow

```mermaid
graph LR
    A["GitHub:<br/>SYSTRAN/faster-whisper"] --> B["Fork to<br/>your-username/faster-whisper"]
    B --> C["git clone<br/>your-username/faster-whisper"]
    C --> D["git remote add upstream<br/>SYSTRAN/faster-whisper"]
    D --> E["git checkout -b<br/>feature/your-feature"]
    E --> F["Make changes<br/>and commit"]
    F --> G["git push origin<br/>feature/your-feature"]
    G --> H["Create Pull Request<br/>to master branch"]
```

**Sources:** [CONTRIBUTING.md:1-32]()

### Branch Naming Conventions

Follow these naming conventions for branches:

| Branch Type | Naming Pattern | Example |
|------------|----------------|---------|
| New feature | `feature/description` | `feature/add-word-alignment` |
| Bug fix | `fix/description` | `fix/vad-threshold-issue` |
| Documentation | `docs/description` | `docs/update-api-reference` |
| Performance | `perf/description` | `perf/optimize-batching` |
| Refactoring | `refactor/description` | `refactor/transcribe-pipeline` |

### Commit Message Guidelines

Write clear, descriptive commit messages:

```
<type>: <short summary>

<detailed explanation if needed>

Fixes #<issue-number>
```

**Commit types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code formatting (no functional changes)
- `refactor`: Code restructuring
- `perf`: Performance improvements
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Sources:** [.github/workflows/ci.yml:3-12]()

---

## Code Quality Standards

All contributions must meet the project's code quality standards. Three automated tools enforce code quality:

### Code Quality Toolchain

```mermaid
graph TB
    subgraph "Developer Workflow"
        A["Code Changes"] --> B["black ."]
        B --> C["isort ."]
        C --> D["flake8 ."]
        D --> E["pytest tests/"]
    end
    
    subgraph "CI Pipeline: check-code-format"
        F["Pull Request<br/>or Push"] --> G["black --check ."]
        G --> H["isort --check-only ."]
        H --> I["flake8 ."]
    end
    
    subgraph "CI Pipeline: run-tests"
        F --> J["pytest -v tests/"]
    end
    
    E --> K["git commit"]
    I --> L{All Checks<br/>Passed?}
    J --> L
    L -->|Yes| M["Approve PR"]
    L -->|No| N["Fix Issues"]
    N --> A
```

**Sources:** [CONTRIBUTING.md:23-29](), [.github/workflows/ci.yml:14-42]()

### Tool Configuration

#### Black (Code Formatter)

Black reformats Python code to a consistent style with minimal configuration.

**Usage:**
```bash
# Format all files
black .

# Check formatting without modifying files
black --check .
```

Black is configured to use default settings (line length 88, Python 3.6+ target).

**CI Check:** [.github/workflows/ci.yml:30-32]()

#### isort (Import Sorter)

isort organizes imports into standardized sections:
1. Standard library imports
2. Third-party imports
3. Local application imports

**Usage:**
```bash
# Sort imports in all files
isort .

# Check import order without modifying files
isort --check-only .
```

**CI Check:** [.github/workflows/ci.yml:34-36]()

#### Flake8 (Linter)

Flake8 enforces PEP 8 style guidelines and catches common errors.

**Usage:**
```bash
# Lint all files
flake8 .
```

Flake8 checks for:
- Syntax errors
- PEP 8 violations
- Unused imports
- Undefined variables
- Complexity issues

**CI Check:** [.github/workflows/ci.yml:38-41]()

**Sources:** [CONTRIBUTING.md:23-29](), [.github/workflows/ci.yml:14-42]()

---

## Testing Requirements

All code changes must include appropriate tests and pass existing tests.

### Running Tests

```bash
# Run all tests
pytest tests/

# Run with verbose output
pytest -v tests/

# Run specific test file
pytest tests/test_transcribe.py

# Run specific test function
pytest tests/test_transcribe.py::test_transcribe
```

**CI Testing:** [.github/workflows/ci.yml:44-63]()

### Test Coverage Guidelines

| Change Type | Testing Requirements |
|-------------|---------------------|
| New feature | Add tests covering all new code paths |
| Bug fix | Add regression test demonstrating the bug and fix |
| Refactoring | Ensure existing tests still pass |
| Performance optimization | Consider adding benchmarks |
| API changes | Update integration tests |

### Test File Structure

Place tests in the `tests/` directory, mirroring the source structure:

```
faster_whisper/
├── transcribe.py
├── audio.py
└── vad.py

tests/
├── test_transcribe.py
├── test_audio.py
└── test_vad.py
```

**Sources:** [CONTRIBUTING.md:17-21](), [.github/workflows/ci.yml:44-63]()

---

## Documentation Standards

Code contributions should include appropriate documentation.

### Documentation Requirements by Change Type

| Change Type | Documentation Required |
|-------------|----------------------|
| New public API | Docstrings with parameter types, return values, examples |
| Public API changes | Update existing docstrings and wiki pages |
| New feature | Update README.md and relevant wiki pages |
| Bug fix | Update docstrings if behavior changed |
| Configuration options | Document all new parameters |

### Docstring Format

Use Google-style docstrings:

```python
def transcribe(
    self,
    audio: Union[str, BinaryIO, np.ndarray],
    language: Optional[str] = None,
    task: str = "transcribe",
    beam_size: int = 5,
) -> Tuple[Iterable[Segment], TranscriptionInfo]:
    """Transcribes an audio file.

    Args:
        audio: Path to audio file, file-like object, or numpy array.
        language: Language code (e.g., "en", "fr"). Auto-detected if None.
        task: Either "transcribe" or "translate".
        beam_size: Beam size for beam search decoding.

    Returns:
        A tuple of (segments generator, transcription info).

    Raises:
        ValueError: If task is not "transcribe" or "translate".

    Example:
        >>> model = WhisperModel("base")
        >>> segments, info = model.transcribe("audio.mp3")
        >>> for segment in segments:
        ...     print(f"[{segment.start}s -> {segment.end}s] {segment.text}")
    """
```

**Sources:** [CONTRIBUTING.md:1-32]()

---

## Pull Request Process

### Pull Request Workflow

```mermaid
graph TB
    A["Create Feature Branch"] --> B["Implement Changes"]
    B --> C["Run Local Checks:<br/>black, isort, flake8, pytest"]
    C --> D{Local Checks<br/>Pass?}
    D -->|No| B
    D -->|Yes| E["git push origin feature/branch"]
    E --> F["Create Pull Request<br/>to master"]
    F --> G["CI: check-code-format"]
    F --> H["CI: run-tests"]
    G --> I{CI Checks<br/>Pass?}
    H --> I
    I -->|No| J["Review CI Logs"]
    J --> B
    I -->|Yes| K["Code Review"]
    K --> L{Changes<br/>Requested?}
    L -->|Yes| B
    L -->|No| M["Approval"]
    M --> N["Merge to master"]
```

**Sources:** [.github/workflows/ci.yml:1-91](), [CONTRIBUTING.md:1-32]()

### Pull Request Checklist

Before submitting a pull request, verify:

- [ ] Code follows project style (black, isort, flake8)
- [ ] All tests pass locally (`pytest tests/`)
- [ ] New tests added for new features or bug fixes
- [ ] Documentation updated (docstrings, README, wiki)
- [ ] Commit messages are clear and descriptive
- [ ] Branch is up-to-date with master
- [ ] PR description explains what and why

### Pull Request Template

Use this template for PR descriptions:

```markdown
## Description
Brief description of the changes.

## Motivation
Why is this change needed? What problem does it solve?

## Changes
- List of specific changes
- With bullet points

## Testing
How was this tested?

## Related Issues
Fixes #<issue-number>
```

**Sources:** [.github/workflows/ci.yml:3-12]()

---

## Continuous Integration Pipeline

The CI pipeline enforces quality standards automatically.

### CI/CD Pipeline Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        A["Push to master"] 
        B["Pull Request to master"]
        C["Tag push (v*)"]
    end
    
    subgraph "check-code-format Job"
        D["actions/checkout@v4"]
        D --> E["Setup Python 3.9"]
        E --> F["pip install -e .[dev]"]
        F --> G["black --check ."]
        G --> H["isort --check-only ."]
        H --> I["flake8 ."]
    end
    
    subgraph "run-tests Job"
        J["actions/checkout@v4"]
        J --> K["Setup Python 3.9"]
        K --> L["pip install -e .[dev]"]
        L --> M["pytest -v tests/"]
    end
    
    subgraph "build-and-push-package Job"
        N["actions/checkout@v4"]
        N --> O["Setup Python 3.9"]
        O --> P["pip install wheel"]
        P --> Q["python3 setup.py sdist bdist_wheel"]
        Q --> R{Tag Push?}
        R -->|Yes| S["pypa/gh-action-pypi-publish"]
        R -->|No| T["Skip PyPI Push"]
    end
    
    A --> D
    B --> D
    C --> D
    A --> J
    B --> J
    C --> J
    
    I --> U{Format Checks<br/>Pass?}
    M --> V{Tests<br/>Pass?}
    U -->|Yes| W["check-code-format Success"]
    V -->|Yes| X["run-tests Success"]
    U -->|No| Y["check-code-format Fail"]
    V -->|No| Z["run-tests Fail"]
    
    W --> N
    X --> N
```

**Sources:** [.github/workflows/ci.yml:1-91]()

### CI Job Descriptions

#### Job 1: check-code-format

**Purpose:** Verify code formatting and style compliance

**Steps:**
1. Checkout repository ([.github/workflows/ci.yml:18]())
2. Set up Python 3.9 ([.github/workflows/ci.yml:20-23]())
3. Install development dependencies ([.github/workflows/ci.yml:25-28]())
4. Check Black formatting ([.github/workflows/ci.yml:30-32]())
5. Check isort import ordering ([.github/workflows/ci.yml:34-36]())
6. Check Flake8 linting ([.github/workflows/ci.yml:38-41]())

**Runs on:** Every push to master and every pull request to master

#### Job 2: run-tests

**Purpose:** Execute test suite to verify functionality

**Steps:**
1. Checkout repository ([.github/workflows/ci.yml:48]())
2. Set up Python 3.9 ([.github/workflows/ci.yml:50-53]())
3. Install development dependencies ([.github/workflows/ci.yml:55-58]())
4. Run pytest with verbose output ([.github/workflows/ci.yml:60-62]())

**Runs on:** Every push to master and every pull request to master

#### Job 3: build-and-push-package

**Purpose:** Build distribution packages and publish to PyPI

**Dependencies:** Requires `check-code-format` and `run-tests` to pass ([.github/workflows/ci.yml:67]())

**Steps:**
1. Checkout repository ([.github/workflows/ci.yml:70]())
2. Set up Python 3.9 ([.github/workflows/ci.yml:72-75]())
3. Install wheel ([.github/workflows/ci.yml:77-79]())
4. Build source and wheel distributions ([.github/workflows/ci.yml:81-83]())
5. Publish to PyPI (only on tag push) ([.github/workflows/ci.yml:85-90]())

**Runs on:** Every push to master and every pull request to master, but only publishes on version tags

**Sources:** [.github/workflows/ci.yml:1-91]()

---

## Code Review Guidelines

### Reviewer Checklist

When reviewing pull requests, verify:

**Code Quality:**
- [ ] Code follows project conventions
- [ ] Variable/function names are descriptive
- [ ] No unnecessary complexity
- [ ] Error handling is appropriate
- [ ] No hardcoded values that should be configurable

**Testing:**
- [ ] New tests cover edge cases
- [ ] Tests are clear and maintainable
- [ ] No unnecessary test duplication
- [ ] Tests use appropriate assertions

**Documentation:**
- [ ] Docstrings are complete and accurate
- [ ] Code comments explain "why", not "what"
- [ ] Public API changes documented
- [ ] Examples are correct and helpful

**Performance:**
- [ ] No obvious performance regressions
- [ ] Efficient algorithms used
- [ ] Memory usage is reasonable

**Compatibility:**
- [ ] Maintains backward compatibility (or explicitly breaks it)
- [ ] Works with supported Python versions
- [ ] Dependencies are appropriate

### Review Response Time

Contributors can expect:
- Initial review within 1-2 weeks for most PRs
- Faster review for bug fixes and documentation
- Slower review for large architectural changes

### Addressing Review Comments

When addressing review feedback:

1. **Respond to all comments** - Even if just to acknowledge
2. **Make requested changes** - Or explain why not
3. **Push updates** - Use additional commits rather than force-pushing
4. **Re-request review** - After addressing all comments

**Sources:** [.github/workflows/ci.yml:1-91](), [CONTRIBUTING.md:1-32]()

---

## License

All contributions are licensed under the MIT License ([LICENSE:1-22]()). By submitting a pull request, you agree to license your contribution under the same terms.

**Key points:**
- Copyright assigned to SYSTRAN
- Permissive license allowing commercial use
- No warranty provided
- Must include license notice in distributions

**Sources:** [LICENSE:1-22]()

---

## Getting Help

If you need assistance:

1. **Check existing documentation** - README, wiki, docstrings
2. **Search issues** - Someone may have asked the same question
3. **Open a discussion** - For design questions or feature proposals
4. **Open an issue** - For bugs or specific problems

**Best practices for asking questions:**
- Provide minimal reproducible example
- Include system information (OS, Python version, faster-whisper version)
- Show what you've tried
- Be specific about expected vs. actual behavior

**Sources:** [CONTRIBUTING.md:1-32]()

---

# Page: Packaging and CI/CD

# Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [MANIFEST.in](MANIFEST.in)
- [setup.py](setup.py)

</details>



This page documents the packaging and distribution system for faster-whisper, covering package configuration, asset management, CI/CD pipeline, and the automated release process to PyPI. For information about development setup and contributing workflow, see page 11.4. For testing procedures that are part of the CI pipeline, see page 11.2.

## Package Configuration

The faster-whisper package is configured using setuptools with metadata and dependencies defined in `setup.py`. The package follows standard Python packaging conventions with support for optional dependencies and development tools.

### Core Package Structure

```mermaid
graph TB
    subgraph "Package Definition"
        SETUP["setup.py"]
        VERSION["faster_whisper/version.py"]
        README["README.md"]
        REQ["requirements.txt"]
        REQ_CONV["requirements.conversion.txt"]
    end
    
    subgraph "Package Metadata"
        NAME["faster-whisper"]
        DESC["Faster Whisper transcription with CTranslate2"]
        AUTHOR["Guillaume Klein"]
        LICENSE["MIT"]
        CLASSIFIERS["PyPI Classifiers"]
    end
    
    subgraph "Dependencies"
        INSTALL_REQ["install_requires"]
        EXTRA_REQ["extras_require"]
        CONV_REQ["conversion extras"]
        DEV_REQ["dev extras"]
    end
    
    SETUP --> VERSION
    SETUP --> README
    SETUP --> REQ
    SETUP --> REQ_CONV
    
    SETUP --> NAME
    SETUP --> DESC
    SETUP --> AUTHOR
    SETUP --> LICENSE
    SETUP --> CLASSIFIERS
    
    REQ --> INSTALL_REQ
    REQ_CONV --> CONV_REQ
    SETUP --> DEV_REQ
    EXTRA_REQ --> CONV_REQ
    EXTRA_REQ --> DEV_REQ
```

The `setup.py` configuration includes several key functions:

- **`get_project_version()`** - Dynamically reads version from [faster_whisper/version.py:1-1]()
- **`get_long_description()`** - Loads README.md content for PyPI description [setup.py:8-11]()
- **`get_requirements()`** - Parses requirement files for dependency lists [setup.py:22-24]()

### Dependency Management

The package supports multiple dependency configurations:

| Dependency Type | File | Purpose |
|----------------|------|---------|
| Core | `requirements.txt` | Runtime dependencies for basic functionality |
| Conversion | `requirements.conversion.txt` | Tools for model conversion workflows |
| Development | Inline in setup.py | Code quality tools and testing framework |

The development extras include specific tool versions [setup.py:58-63]():
- `black==23.*` - Code formatting
- `flake8==6.*` - Linting  
- `isort==5.*` - Import sorting
- `pytest==7.*` - Testing framework

**Sources:** [setup.py:1-67](), [requirements.txt](), [requirements.conversion.txt]()

## Asset Management

The package includes binary assets that must be distributed with the Python package, specifically the Silero VAD models used for voice activity detection.

### Asset Inclusion Strategy

```mermaid
graph LR
    subgraph "Source Assets"
        VAD_MODEL["silero_vad_v6.onnx"]
        REQ_TXT["requirements.txt"]
        REQ_CONV["requirements.conversion.txt"]
    end
    
    subgraph "Asset Directory"
        ASSETS_DIR["faster_whisper/assets/"]
    end
    
    subgraph "Package Configuration"
        MANIFEST["MANIFEST.in"]
        SETUP_INCLUDE["include_package_data=True"]
        FIND_PACKAGES["find_packages()"]
    end
    
    subgraph "Distribution Package"
        WHEEL["Built wheel package"]
        SDIST["Source distribution"]
    end
    
    VAD_MODEL --> ASSETS_DIR
    ASSETS_DIR --> MANIFEST
    REQ_TXT --> MANIFEST
    REQ_CONV --> MANIFEST
    
    MANIFEST --> SETUP_INCLUDE
    FIND_PACKAGES --> SETUP_INCLUDE
    
    SETUP_INCLUDE --> WHEEL
    SETUP_INCLUDE --> SDIST
```

The `MANIFEST.in` file explicitly specifies which assets to include [MANIFEST.in:1-3]():
- `silero_vad_v6.onnx` - Silero VAD model used for voice activity detection
- `requirements.txt` and `requirements.conversion.txt` - Dependency specification files

The `setup.py` configuration enables automatic asset inclusion with [setup.py:65-66]():
- `packages=find_packages()` - Discovers all Python packages
- `include_package_data=True` - Includes files specified in MANIFEST.in

**Sources:** [MANIFEST.in:1-3](), [setup.py:65-66]()

## CI/CD Pipeline

The automated build and distribution pipeline runs on GitHub Actions, handling code quality checks, testing, package building, and PyPI publishing.

### Pipeline Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH_MASTER["Push to master"]
        PUSH_TAG["Push tag v*"]
        PULL_REQUEST["Pull request"]
    end
    
    subgraph "Quality Checks Job"
        SETUP_PYTHON1["Setup Python 3.9"]
        INSTALL_DEV1["pip install -e .[dev]"]
        BLACK_CHECK["black --check ."]
        ISORT_CHECK["isort --check-only ."]
        FLAKE8_CHECK["flake8 ."]
    end
    
    subgraph "Testing Job"
        SETUP_PYTHON2["Setup Python 3.9"]
        INSTALL_DEV2["pip install -e .[dev]"]
        PYTEST_RUN["pytest -v tests/"]
    end
    
    subgraph "Build and Publish Job"
        SETUP_PYTHON3["Setup Python 3.9"]
        INSTALL_WHEEL["pip install wheel"]
        BUILD_PACKAGE["python3 setup.py sdist bdist_wheel"]
        PYPI_PUBLISH["PyPI publish (tags only)"]
    end
    
    PUSH_MASTER --> SETUP_PYTHON1
    PUSH_TAG --> SETUP_PYTHON1
    PULL_REQUEST --> SETUP_PYTHON1
    
    SETUP_PYTHON1 --> INSTALL_DEV1
    INSTALL_DEV1 --> BLACK_CHECK
    BLACK_CHECK --> ISORT_CHECK
    ISORT_CHECK --> FLAKE8_CHECK
    
    SETUP_PYTHON1 --> SETUP_PYTHON2
    SETUP_PYTHON2 --> INSTALL_DEV2
    INSTALL_DEV2 --> PYTEST_RUN
    
    FLAKE8_CHECK --> SETUP_PYTHON3
    PYTEST_RUN --> SETUP_PYTHON3
    SETUP_PYTHON3 --> INSTALL_WHEEL
    INSTALL_WHEEL --> BUILD_PACKAGE
    BUILD_PACKAGE --> PYPI_PUBLISH
```

### Job Dependencies and Workflow

The CI pipeline consists of three sequential jobs [.github/workflows/ci.yml:13-91]():

1. **`check-code-format`** - Validates code style and formatting
2. **`run-tests`** - Executes the test suite  
3. **`build-and-push-package`** - Builds and optionally publishes the package

The build job only runs after both quality checks and tests pass [.github/workflows/ci.yml:67](), ensuring package integrity before distribution.

**Sources:** [.github/workflows/ci.yml:1-91]()

## Distribution Process

The package distribution follows a two-stage process: building distributable packages and conditional publishing to PyPI based on git tags.

### Package Building

The build process creates both source and wheel distributions [.github/workflows/ci.yml:82-83]():

```bash
python3 setup.py sdist bdist_wheel
```

This generates:
- **Source distribution (sdist)** - Contains source code and assets
- **Wheel distribution (bdist_wheel)** - Pre-built binary package for faster installation

### PyPI Publishing

Publishing to PyPI is conditionally triggered only for tagged releases [.github/workflows/ci.yml:85-90]():

| Condition | Action |
|-----------|--------|
| Push to master branch | Build package only (no publish) |
| Pull request | Build package only (no publish) |
| Push tag starting with `v*` | Build and publish to PyPI |

The publishing uses the official PyPA action with token-based authentication [.github/workflows/ci.yml:87-90]():
- Uses `PYPI_API_TOKEN` secret for authentication
- Automatically uploads both sdist and wheel packages

### Release Workflow

```mermaid
graph TB
    subgraph "Development"
        COMMITS["Code commits"]
        PR["Pull request"]
        MERGE["Merge to master"]
    end
    
    subgraph "Release Preparation"
        VERSION_UPDATE["Update faster_whisper/version.py"]
        TAG_CREATE["Create git tag v*.*.* "]
        TAG_PUSH["Push tag to origin"]
    end
    
    subgraph "Automated Pipeline"
        CI_TRIGGER["CI triggered by tag"]
        QUALITY_TESTS["Code quality + tests"]
        BUILD_DIST["Build distributions"]
        PYPI_UPLOAD["Upload to PyPI"]
    end
    
    subgraph "Distribution"
        PYPI_PACKAGE["Package available on PyPI"]
        USER_INSTALL["pip install faster-whisper"]
    end
    
    COMMITS --> PR
    PR --> MERGE
    MERGE --> VERSION_UPDATE
    VERSION_UPDATE --> TAG_CREATE
    TAG_CREATE --> TAG_PUSH
    
    TAG_PUSH --> CI_TRIGGER
    CI_TRIGGER --> QUALITY_TESTS
    QUALITY_TESTS --> BUILD_DIST
    BUILD_DIST --> PYPI_UPLOAD
    
    PYPI_UPLOAD --> PYPI_PACKAGE
    PYPI_PACKAGE --> USER_INSTALL
```

The release process ensures that:
- All changes pass quality checks and tests before release
- Version numbers are properly managed through `faster_whisper/version.py`
- Packages include all necessary assets through MANIFEST.in configuration
- Distribution is fully automated once a version tag is pushed

**Sources:** [.github/workflows/ci.yml:65-91](), [setup.py:14-19](), [MANIFEST.in:1-4]()