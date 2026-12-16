<!-- source: DeepWiki mcp.deepwiki.com · repo m-bain/whisperX · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document guides you through installing WhisperX and configuring your environment for GPU or CPU deployment. It covers system requirements, package installation methods, dependency management, and initial configuration including model downloads and authentication tokens.

For information about using the CLI after installation, see [Command Line Interface](#5.1). For details on the Python API, see [Python API](#5.2). For troubleshooting installation issues, see [Testing](#7.2).

## System Requirements

WhisperX requires specific hardware and software dependencies to function properly. The system is designed to run on both CPU and GPU, with GPU acceleration strongly recommended for production use.

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| **GPU** | None (CPU fallback) | NVIDIA GPU with CUDA 12.8 support |
| **GPU Memory** | N/A | 8GB+ for large-v3 model |
| **RAM** | 8GB | 16GB+ |
| **Storage** | 5GB | 10GB+ (for models) |

### Software Requirements

| Requirement | Version | Notes |
|-------------|---------|-------|
| **Python** | 3.10 - 3.13 | Defined in [pyproject.toml:8]() |
| **CUDA Toolkit** | 12.8 | Required for GPU acceleration (cu128) |
| **ffmpeg** | Latest | Required for audio decoding |
| **Operating System** | Linux, macOS, Windows | Platform-specific PyTorch variants |

Sources: [pyproject.toml:8](), [README.md:66-72]()

## Installation Methods Overview

WhisperX provides three installation pathways depending on your use case: simple installation for users, GitHub installation for testing latest features, and developer installation for contributors.

```mermaid
graph TD
    START["User Decision"]
    
    START --> USECASE{"Use Case?"}
    
    USECASE -->|"Production/Basic Use"| SIMPLE["Simple Installation"]
    USECASE -->|"Testing Latest Features"| GITHUB["GitHub Installation"]
    USECASE -->|"Development/Contributing"| DEV["Developer Installation"]
    
    SIMPLE --> PIP["pip install whisperx"]
    SIMPLE --> UVX["uvx whisperx"]
    
    GITHUB --> GITINST["uvx git+https://github.com/m-bain/whisperX.git"]
    
    DEV --> CLONE["git clone https://github.com/m-bain/whisperX.git"]
    CLONE --> SYNC["cd whisperX<br/>uv sync --all-extras --dev"]
    
    PIP --> VERIFY["Verification"]
    UVX --> VERIFY
    GITINST --> VERIFY
    SYNC --> VERIFY
```

**Diagram: Installation Decision Tree**

Sources: [README.md:74-108](), [pyproject.toml:33]()

## CUDA Installation (GPU Acceleration)

GPU acceleration requires the CUDA toolkit to be installed before WhisperX. The project currently targets CUDA 12.8 as specified in the PyTorch download index [pyproject.toml:72]().

### Linux CUDA Setup
The CUDA toolkit 12.8 must be installed following NVIDIA's official guides. On Linux x86_64, the system also requires `triton` [pyproject.toml:25]().

### macOS (CPU Only)
macOS does not support CUDA. The system will automatically install CPU-only PyTorch variants on Darwin platforms through the platform-specific dependency resolution defined in [pyproject.toml:57-62]().

For detailed instructions on GPU vs. CPU specific installations, see [GPU vs CPU Installation](#2.1).

Sources: [README.md:66-72](), [pyproject.toml:25](), [pyproject.toml:55-78]()

## Simple Installation

The recommended installation method for most users. This installs WhisperX from the stable PyPI release.

### Using pip
```bash
pip install whisperx
```
This installs the package and core dependencies like `faster-whisper` [pyproject.toml:13](), `ctranslate2` [pyproject.toml:12](), and `pyannote-audio` [pyproject.toml:18]().

### Using uvx
```bash
uvx whisperx
```
The `uvx` tool manages isolated environments. This method utilizes the CLI entry point defined in the project metadata [pyproject.toml:33]().

### Package Entry Point

```mermaid
graph LR
    PYPI["PyPI Registry<br/>whisperx package"]
    INSTALL["pip/uvx install"]
    SCRIPT["CLI Entry Point"]
    MAIN["whisperx.__main__:cli"]
    
    PYPI --> INSTALL
    INSTALL --> SCRIPT
    SCRIPT --> MAIN
    
    note1["Defined in<br/>pyproject.toml:33"] -.-> SCRIPT
```

**Diagram: Package Installation Flow**

Sources: [README.md:76-86](), [pyproject.toml:11-26](), [pyproject.toml:33]()

## Developer Installation

For contributors who need to modify the code or run tests. This method includes development dependencies and uses editable installation.

```bash
# Clone the repository
git clone https://github.com/m-bain/whisperX.git
cd whisperX

# Install with all extras and dev dependencies using uv
uv sync --all-extras --dev
```

The `uv sync` command:
- Installs all dependencies from [pyproject.toml:11-26]()
- Resolves platform-specific variants using `tool.uv.sources` [pyproject.toml:55-68]()
- Creates/updates the lockfile (if `uv.lock` is not present)
- Installs `pytest` for development [pyproject.toml:30]()

Sources: [README.md:100-108](), [pyproject.toml:30](), [pyproject.toml:55-78]()

## Dependency Resolution Strategy

WhisperX uses a sophisticated dependency resolution strategy via `uv` to handle platform-specific requirements, particularly for PyTorch variants and `torchcodec`.

```mermaid
graph TD
    INSTALL["Installation Triggered"]
    
    INSTALL --> PLATFORM{"Platform Detection"}
    
    PLATFORM -->|"sys_platform == 'darwin'"| MACOS["macOS"]
    PLATFORM -->|"x86_64 Linux/Windows"| X86["x86_64 Desktop"]
    PLATFORM -->|"Linux aarch64"| LARM["Linux ARM64"]
    
    MACOS --> CPUIDX["pytorch-cpu index"]
    X86 --> CUDAIDX["pytorch index (cu128)"]
    LARM --> CPUIDX
    
    CPUIDX --> TORCH_CPU["torch~=2.8.0 (CPU)"]
    CUDAIDX --> TORCH_CUDA["torch~=2.8.0+cu128"]
    
    TORCH_CPU --> CODEC{"torchcodec Support?"}
    TORCH_CUDA --> CODEC
    
    CODEC -->|"Yes (x86_64/Darwin/Win)"| TCODEC["torchcodec>=0.6.0,<0.8.0"]
    CODEC -->|"No (Linux aarch64)"| NOCODEC["Skip torchcodec"]
    
    TCODEC --> DEPS["Core Dependencies"]
    NOCODEC --> DEPS
```

**Diagram: Platform-Specific Dependency Resolution**

### PyTorch Index Configuration
The [pyproject.toml:70-78]() defines custom PyPI indexes for PyTorch:

| Index Name | URL | Platforms |
|------------|-----|-----------|
| `pytorch` | https://download.pytorch.org/whl/cu128 | x86_64 Linux/Windows [pyproject.toml:59]() |
| `pytorch-cpu` | https://download.pytorch.org/whl/cpu | macOS, ARM [pyproject.toml:57-58]() |

### Platform-Specific Constraints
- **torchcodec**: Excluded for Linux aarch64 because no wheels are available [pyproject.toml:45-50]().
- **triton**: Only installed on x86_64 Linux [pyproject.toml:25]().
- **Python Versions**: Supports 3.10 up to 3.13 [pyproject.toml:8]().

For a deeper dive into the specifics of GPU and CPU installation, including PyTorch index selection and platform markers, see [GPU vs CPU Installation](#2.1).

Sources: [pyproject.toml:8](), [pyproject.toml:23-25](), [pyproject.toml:45-50](), [pyproject.toml:55-78]()

## Post-Installation Configuration

### Speaker Diarization Setup
WhisperX uses `pyannote-audio` [pyproject.toml:18]() for diarization. This requires a Hugging Face token.

1.  **Generate Token**: Create a token at Hugging Face settings.
2.  **Accept Agreements**: Visit Hugging Face for `pyannote/segmentation-3.0` and `pyannote/speaker-diarization-3.1`.
3.  **Environment**: The token is typically passed via the `--hf_token` CLI argument or `use_auth_token` in the API.

### Model Downloads
Models are downloaded automatically upon first execution.
- **ASR Models**: Downloaded via `faster-whisper` [pyproject.toml:13]().
- **Alignment Models**: Downloaded via `transformers` [pyproject.toml:24]().
- **Diarization Models**: Downloaded via `huggingface-hub` [pyproject.toml:19]().

For comprehensive details on acquiring and configuring Whisper, alignment, and diarization models, including Hugging Face token requirements and caching, see [Models and Hugging Face Tokens](#2.2).

Sources: [README.md:114-117](), [pyproject.toml:11-26]()

## Verification

### Command Line Verification
```bash
# Check if the entry point is registered
whisperx --help
```

### Python API Verification
```python
import whisperx
import torch

# Verify CUDA visibility
print(f"CUDA available: {torch.cuda.is_available()}")

# Test model loading
model = whisperx.load_model("tiny", device="cpu", compute_type="int8")
print("WhisperX core loaded.")
```

Sources: [pyproject.toml:33](), [pyproject.toml:11-26]()

---

