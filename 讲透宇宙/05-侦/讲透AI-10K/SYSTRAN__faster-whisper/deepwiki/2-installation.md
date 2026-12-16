<!-- source: DeepWiki mcp.deepwiki.com · repo SYSTRAN/faster-whisper · page 2 Installation · fetched 2026-11-19 -->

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

