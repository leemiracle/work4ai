<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-ASR · page 2 Installation · fetched 2026-11-18 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the installation of the `qwen-asr` Python package, including core dependencies, optional performance components, and Docker deployment. For detailed environment setup including Python version and CUDA requirements, see [Environment Setup](#2.1). For Docker-based installation, see [Docker Installation](#2.2).

## Purpose and Scope

This page guides you through installing the Qwen3-ASR system for local use. Installation options include:
- PyPI package installation (recommended for most users)
- Source installation for development
- Optional vLLM backend for high-throughput inference
- Optional FlashAttention for memory optimization
- Docker image for containerized deployment

After installation, proceed to [Quick Start](#3) for basic usage examples, or [CLI Tools](#6) for launching web demos and API servers.

---

## Installation Methods Overview

The Qwen3-ASR system can be installed through multiple pathways depending on your use case. The following diagram illustrates the available installation methods and their relationships:

```mermaid
graph TB
    USER["User"]
    
    subgraph "Installation Paths"
        PYPI["PyPI Installation<br/>pip install qwen-asr"]
        SOURCE["Source Installation<br/>git clone + pip install -e"]
        DOCKER["Docker Pull<br/>qwenllm/qwen3-asr:latest"]
    end
    
    subgraph "Backend Selection"
        TRANS["Transformers Backend<br/>Default, no extra deps"]
        VLLM["vLLM Backend<br/>pip install qwen-asr[vllm]"]
    end
    
    subgraph "Optional Optimizations"
        FLASH["FlashAttention 2<br/>pip install flash-attn"]
        NONE["None<br/>Standard inference"]
    end
    
    subgraph "Installed Components"
        PKG["qwen_asr package"]
        CLI_DEMO["qwen-asr-demo CLI"]
        CLI_STREAM["qwen-asr-demo-streaming CLI"]
        CLI_SERVE["qwen-asr-serve CLI"]
    end
    
    USER --> PYPI
    USER --> SOURCE
    USER --> DOCKER
    
    PYPI --> TRANS
    PYPI --> VLLM
    SOURCE --> TRANS
    SOURCE --> VLLM
    DOCKER --> VLLM
    
    TRANS --> FLASH
    TRANS --> NONE
    VLLM --> FLASH
    VLLM --> NONE
    
    FLASH --> PKG
    NONE --> PKG
    
    PKG --> CLI_DEMO
    PKG --> CLI_STREAM
    PKG --> CLI_SERVE
```

**Sources:** [README.md:99-143](), [pyproject.toml:1-55]()

---

## Base Installation via PyPI

The simplest installation method uses PyPI to install the `qwen-asr` package with the transformers backend:

```bash
pip install -U qwen-asr
```

This command installs:
- Core package `qwen_asr` with `Qwen3ASRModel` and `Qwen3ForcedAligner` classes
- All required dependencies from [pyproject.toml:22-34]()
- Three CLI entry points: `qwen-asr-demo`, `qwen-asr-demo-streaming`, `qwen-asr-serve`

**Recommended Environment:** Create an isolated Python environment to avoid dependency conflicts:

```bash
conda create -n qwen3-asr python=3.12 -y
conda activate qwen3-asr
pip install -U qwen-asr
```

The package supports Python versions 3.9 through 3.13 as specified in [pyproject.toml:10-17]().

**Sources:** [README.md:108-112](), [pyproject.toml:5-18](), [pyproject.toml:22-34]()

---

## Installation from Source

For development, customization, or contributing to the codebase, install from source in editable mode:

```bash
git clone https://github.com/QwenLM/Qwen3-ASR.git
cd Qwen3-ASR
pip install -e .
```

The `-e` flag creates an editable installation where changes to the source code immediately affect the installed package without reinstallation. The package structure is defined in [pyproject.toml:50-55](), which includes all Python modules under the `qwen_asr` namespace.

Source files included in the distribution are controlled by [MANIFEST.in:1-13](), which:
- Includes all `.py`, `.pyi`, and `.dict` files from `qwen_asr/`
- Excludes `assets/`, `examples/`, `finetuning/`, and build artifacts

**Sources:** [README.md:120-128](), [pyproject.toml:50-55](), [MANIFEST.in:1-13]()

---

## Optional: vLLM Backend Installation

The vLLM backend provides significantly higher throughput for production deployments. According to performance data in [README.md:59](), the 0.6B model achieves 2000× throughput improvement at 128 concurrency compared to standard inference.

### Installing vLLM Support

```bash
# If installing from PyPI
pip install -U qwen-asr[vllm]

# If installing from source
pip install -e ".[vllm]"
```

This installs the optional dependency `vllm==0.14.0` defined in [pyproject.toml:36-39](). The vLLM backend integration is implemented in [qwen_asr/core/vllm_backend/]() and provides:
- `Qwen3ASRForConditionalGeneration` model class for vLLM
- Streaming inference support
- High-throughput batch processing

### Usage with vLLM Backend

The vLLM backend is accessed via `Qwen3ASRModel.LLM(...)` instead of `Qwen3ASRModel.from_pretrained(...)`:

```python
from qwen_asr import Qwen3ASRModel

model = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-1.7B",
    gpu_memory_utilization=0.7,
)
```

For detailed usage, see [vLLM Backend](#5.2).

**Sources:** [README.md:115-118](), [README.md:208-241](), [pyproject.toml:36-39]()

---

## Optional: FlashAttention Installation

FlashAttention 2 is an optional optimization that reduces GPU memory usage and accelerates inference, particularly for long audio inputs and large batch sizes. It is compatible with both transformers and vLLM backends.

### Installation Command

```bash
pip install -U flash-attn --no-build-isolation
```

### Hardware and Memory Requirements

FlashAttention 2 requires:
- GPU compatible with FlashAttention 2 (see [FlashAttention repository](https://github.com/Dao-AILab/flash-attention) for compatibility)
- Model loaded in `torch.float16` or `torch.bfloat16` (not `torch.float32`)
- Sufficient RAM for compilation (96GB+ recommended for full CPU utilization)

For machines with limited RAM (<96GB) and many CPU cores, limit compilation parallelism:

```bash
MAX_JOBS=4 pip install -U flash-attn --no-build-isolation
```

The `MAX_JOBS` environment variable restricts the number of parallel compilation jobs, preventing out-of-memory errors during installation.

### Enabling FlashAttention

Pass `attn_implementation="flash_attention_2"` when loading models:

```python
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",
)
```

**Sources:** [README.md:130-142]()

---

## Dependency Structure

The `qwen-asr` package has a layered dependency structure. Core dependencies are always installed, while optional dependencies enable additional features.

### Core Dependencies

The following table lists required dependencies from [pyproject.toml:22-34]():

| Dependency | Version | Purpose |
|------------|---------|---------|
| `transformers` | 4.57.6 | Model loading, tokenization, inference backend |
| `accelerate` | 1.12.0 | Distributed training, device mapping |
| `torch` | (auto) | Deep learning framework (installed by transformers) |
| `librosa` | (latest) | Audio analysis and feature extraction |
| `soundfile` | (latest) | Audio I/O operations |
| `sox` | (latest) | Audio processing utilities |
| `nagisa` | 0.2.11 | Japanese text tokenization for ForcedAligner |
| `soynlp` | 0.0.493 | Korean NLP processing for ForcedAligner |
| `qwen-omni-utils` | (latest) | Shared utilities for Qwen multimodal models |
| `gradio` | (latest) | Web UI framework for `qwen-asr-demo` |
| `flask` | (latest) | Streaming demo server for `qwen-asr-demo-streaming` |
| `pytz` | (latest) | Timezone support for demos |

### Optional Dependencies

| Dependency | Version | Install Method | Purpose |
|------------|---------|----------------|---------|
| `vllm` | 0.14.0 | `pip install qwen-asr[vllm]` | High-performance inference backend, streaming support |
| `flash-attn` | (latest) | `pip install flash-attn --no-build-isolation` | Memory-efficient attention mechanism |

### Dependency Resolution Diagram

```mermaid
graph TB
    subgraph "qwen_asr Package"
        INIT["qwen_asr/__init__.py<br/>Qwen3ASRModel<br/>Qwen3ForcedAligner"]
        CLI_DEMO["qwen_asr/cli/demo.py<br/>qwen-asr-demo"]
        CLI_STREAM["qwen_asr/cli/demo_streaming.py<br/>qwen-asr-demo-streaming"]
        CLI_SERVE["qwen_asr/cli/serve.py<br/>qwen-asr-serve"]
        VLLM_BACKEND["qwen_asr/core/vllm_backend/<br/>Qwen3ASRForConditionalGeneration"]
    end
    
    subgraph "Core Dependencies"
        TRANSFORMERS["transformers 4.57.6"]
        ACCELERATE["accelerate 1.12.0"]
        LIBROSA["librosa"]
        SOUNDFILE["soundfile"]
        SOX["sox"]
        NAGISA["nagisa 0.2.11"]
        SOYNLP["soynlp 0.0.493"]
        QWEN_UTILS["qwen-omni-utils"]
    end
    
    subgraph "UI Dependencies"
        GRADIO["gradio"]
        FLASK["flask"]
        PYTZ["pytz"]
    end
    
    subgraph "Optional Dependencies"
        VLLM["vllm 0.14.0<br/>[vllm extra]"]
        FLASH["flash-attn<br/>[manual install]"]
    end
    
    INIT --> TRANSFORMERS
    INIT --> ACCELERATE
    INIT --> LIBROSA
    INIT --> SOUNDFILE
    INIT --> SOX
    INIT --> NAGISA
    INIT --> SOYNLP
    INIT --> QWEN_UTILS
    
    CLI_DEMO --> GRADIO
    CLI_DEMO --> PYTZ
    CLI_STREAM --> FLASK
    CLI_SERVE --> VLLM
    
    VLLM_BACKEND --> VLLM
    
    INIT -.optional.-> VLLM
    INIT -.optional.-> FLASH
```

**Sources:** [pyproject.toml:22-39](), [README.md:99-143]()

---

## Model Download Methods

Qwen3-ASR models are automatically downloaded from Hugging Face or ModelScope during first use. The package supports three model checkpoints:

| Model Checkpoint | Size | Languages | Use Case |
|------------------|------|-----------|----------|
| `Qwen/Qwen3-ASR-1.7B` | 1.7B params | 52 (30 languages + 22 dialects) | High-accuracy ASR |
| `Qwen/Qwen3-ASR-0.6B` | 0.6B params | 52 (30 languages + 22 dialects) | Fast, efficient ASR |
| `Qwen/Qwen3-ForcedAligner-0.6B` | 0.6B params | 11 languages | Timestamp generation |

### Automatic Download (Default)

Models download automatically on first use:

```python
from qwen_asr import Qwen3ASRModel

# Automatically downloads from Hugging Face
model = Qwen3ASRModel.from_pretrained("Qwen/Qwen3-ASR-1.7B")
```

### Manual Download (Offline Environments)

For environments without internet access during execution, pre-download models using `modelscope` or `huggingface-cli`:

**Using ModelScope (recommended for users in Mainland China):**

```bash
pip install -U modelscope
modelscope download --model Qwen/Qwen3-ASR-1.7B --local_dir ./Qwen3-ASR-1.7B
modelscope download --model Qwen/Qwen3-ASR-0.6B --local_dir ./Qwen3-ASR-0.6B
modelscope download --model Qwen/Qwen3-ForcedAligner-0.6B --local_dir ./Qwen3-ForcedAligner-0.6B
```

**Using Hugging Face CLI:**

```bash
pip install -U "huggingface_hub[cli]"
huggingface-cli download Qwen/Qwen3-ASR-1.7B --local-dir ./Qwen3-ASR-1.7B
huggingface-cli download Qwen/Qwen3-ASR-0.6B --local-dir ./Qwen3-ASR-0.6B
huggingface-cli download Qwen/Qwen3-ForcedAligner-0.6B --local-dir ./Qwen3-ForcedAligner-0.6B
```

Then load from local path:

```python
model = Qwen3ASRModel.from_pretrained("./Qwen3-ASR-1.7B")
```

**Sources:** [README.md:81-94]()

---

## Package Entry Points

The installation creates three CLI commands defined in [pyproject.toml:45-48]():

### CLI Command Mapping

```mermaid
graph LR
    subgraph "Installed CLI Commands"
        CMD_DEMO["qwen-asr-demo"]
        CMD_STREAM["qwen-asr-demo-streaming"]
        CMD_SERVE["qwen-asr-serve"]
    end
    
    subgraph "Python Entry Points"
        DEMO_MAIN["qwen_asr.cli.demo:main"]
        STREAM_MAIN["qwen_asr.cli.demo_streaming:main"]
        SERVE_MAIN["qwen_asr.cli.serve:main"]
    end
    
    subgraph "Source Files"
        DEMO_PY["qwen_asr/cli/demo.py"]
        STREAM_PY["qwen_asr/cli/demo_streaming.py"]
        SERVE_PY["qwen_asr/cli/serve.py"]
    end
    
    CMD_DEMO --> DEMO_MAIN
    CMD_STREAM --> STREAM_MAIN
    CMD_SERVE --> SERVE_MAIN
    
    DEMO_MAIN --> DEMO_PY
    STREAM_MAIN --> STREAM_PY
    SERVE_MAIN --> SERVE_PY
```

| CLI Command | Module Entry Point | Description | Documentation |
|-------------|-------------------|-------------|---------------|
| `qwen-asr-demo` | `qwen_asr.cli.demo:main` | Gradio web UI for interactive transcription | [Web Demo](#6.1) |
| `qwen-asr-demo-streaming` | `qwen_asr.cli.demo_streaming:main` | Flask-based streaming transcription UI | [Streaming Demo](#6.2) |
| `qwen-asr-serve` | `qwen_asr.cli.serve:main` | vLLM API server (wrapper for `vllm serve`) | [API Server](#6.3) |

**Verification:** After installation, verify CLI availability:

```bash
qwen-asr-demo --help
qwen-asr-demo-streaming --help
qwen-asr-serve --help
```

**Sources:** [pyproject.toml:45-48]()

---

## Installation Verification

After completing installation, verify the setup with the following checks:

### 1. Package Import Test

```python
# Verify core package imports
from qwen_asr import Qwen3ASRModel, Qwen3ForcedAligner, parse_asr_output

# Verify CLI modules are accessible
from qwen_asr.cli import demo, demo_streaming, serve

print("✓ qwen-asr package successfully installed")
```

### 2. Backend Availability Check

```python
import importlib.util

# Check transformers backend (always available)
assert importlib.util.find_spec("transformers") is not None
print("✓ Transformers backend available")

# Check vLLM backend (optional)
if importlib.util.find_spec("vllm") is not None:
    print("✓ vLLM backend available")
else:
    print("✗ vLLM backend not installed (use: pip install qwen-asr[vllm])")

# Check FlashAttention (optional)
try:
    import flash_attn
    print("✓ FlashAttention available")
except ImportError:
    print("✗ FlashAttention not installed (use: pip install flash-attn --no-build-isolation)")
```

### 3. GPU and CUDA Check

```python
import torch

print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"CUDA version: {torch.version.cuda}")
    print(f"GPU count: {torch.cuda.device_count()}")
    print(f"GPU 0: {torch.cuda.get_device_name(0)}")
```

### 4. Quick Inference Test

Minimal working example to verify end-to-end functionality:

```python
import torch
from qwen_asr import Qwen3ASRModel

model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-0.6B",  # Use smaller model for quick test
    dtype=torch.bfloat16,
    device_map="cuda:0",
)

results = model.transcribe(
    audio="https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav"
)

print(f"Language: {results[0].language}")
print(f"Text: {results[0].text}")
print("✓ Inference successful")
```

If this test runs without errors and produces transcription output, the installation is complete and functional.

**Sources:** [README.md:144-170]()

---

## Next Steps

After successful installation:

1. **Try basic usage:** See [Quick Start](#3) for minimal working examples
2. **Explore backends:** Compare [Transformers Backend](#5.1) vs [vLLM Backend](#5.2)
3. **Launch demos:** Run [Web Demo](#6.1) or [Streaming Demo](#6.2) for interactive testing
4. **Deploy production:** Set up [API Server](#6.3) for OpenAI-compatible endpoints
5. **Docker alternative:** For containerized deployment, see [Docker Installation](#2.2)

For troubleshooting installation issues, refer to [Troubleshooting](#12).

---

