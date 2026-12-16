<!-- source: DeepWiki mcp.deepwiki.com · repo pnnbao97/VieNeu-TTS · page 2 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Makefile
- README.md
- docs/makefile_usage.md
- docs/makefile_usage.vi.md
- pyproject.toml

</details>



This page provides an overview of the initial setup and first usage of VieNeu-TTS. It covers the essential concepts, system requirements, and workflow needed to begin generating Vietnamese speech with instant voice cloning and emotion cues.

For detailed installation instructions, see [Installation](#2.1). For hands-on examples, see [Quick Start Guide](#2.2). For system configuration details, see [Configuration](#2.3).

## Overview

VieNeu-TTS is a state-of-the-art Vietnamese Text-to-Speech system. The project has evolved through three generations, with the latest **v3 Turbo** providing a high-fidelity, torch-free experience on CPU.

- **Multiple Backend Engines**: ONNX Runtime (CPU), PyTorch (GPU), LMDeploy (Fast GPU), and GGUF (Streaming).
- **Flexible Deployment**: Minimal torch-free installs for CPU or full GPU stacks for production.
- **Instant Voice Cloning**: Zero-shot cloning from 3-5s of reference audio.
- **v3 Turbo Features**: 48 kHz audio, built-in speaker tokens, and experimental emotion cues like `[cười]` or `[thở dài]`. [README.md:15-24]()

The unified entry point for the SDK is the `Vieneu` factory function defined in [src/vieneu/__init__.py:11-63]().

**Sources**: [README.md:1-40](), [src/vieneu/__init__.py:11-63]()

## System Requirements

### Minimum Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Python | ≥ 3.10 | Python 3.12 recommended [pyproject.toml:65]() |
| eSpeak-NG | Latest stable | Required for phonemization [Makefile:67-77]() |
| OS | Win/Linux/macOS | Platform-specific wheels provided [pyproject.toml:7-11]() |
| Environment | `uv` | Recommended for dependency management [README.md:57-65]() |

### Optional Components

| Component | Purpose | When Needed |
|-----------|---------|-------------|
| NVIDIA GPU | CUDA Acceleration | For `gpu` extra or LMDeploy backend [pyproject.toml:93-104]() |
| Intel Arc GPU | XPU Acceleration | For Intel-specific inference [src/vieneu/core_xpu.py:1]() |
| Apple Silicon | MPS Support | For macOS GPU acceleration [pyproject.toml:169]() |

**Sources**: [README.md:73-89](), [pyproject.toml:7-11](), [pyproject.toml:65-80]()

## Getting Started Workflow

The following diagram illustrates the path from installation to first synthesis.

```mermaid
graph TB
    Start["Start"]
    
    subgraph Prerequisites["Prerequisites"]
        InstallPython["Install Python >= 3.10"]
        InstallEspeak["Install eSpeak-NG"]
        InstallUV["Install uv"]
    end
    
    subgraph Setup["Initial Setup"]
        CloneRepo["Clone Repository"]
        SyncDeps["uv sync --group gpu<br/>(or just 'uv sync' for CPU)"]
    end
    
    subgraph Configuration["Configuration"]
        EnvFile["Create .env from .env.example"]
        CheckToolchain["make check"]
    end
    
    subgraph Execution["First Run"]
        RunWeb["make run<br/>(Gradio UI)"]
        RunSDK["Vieneu SDK<br/>(Python Script)"]
    end
    
    Start --> InstallPython
    InstallPython --> InstallEspeak
    InstallEspeak --> InstallUV
    InstallUV --> CloneRepo
    CloneRepo --> SyncDeps
    SyncDeps --> EnvFile
    EnvFile --> CheckToolchain
    CheckToolchain --> RunWeb
    CheckToolchain --> RunSDK
```

**Sources**: [README.md:55-95](), [Makefile:108-114](), [docs/makefile_usage.md:47-80]()

## Key Concepts

### Model Generations and Backends

The `Vieneu()` factory abstracts away the complexity of choosing backends. [src/vieneu/__init__.py:11-63]()

| Mode | Engine Class | Target | Best For |
|------|--------------|--------|----------|
| `v3turbo` | `V3TurboVieNeuTTS` | CPU (ONNX) / GPU | High fidelity (48kHz), default [src/vieneu/v3_turbo.py:1]() |
| `standard` | `VieNeuTTS` | CPU (GGUF) / GPU | Stability, v2 compatibility [src/vieneu/standard.py:1]() |
| `fast` | `FastVieNeuTTS` | NVIDIA GPU | High-throughput production [src/vieneu/fast.py:1]() |
| `turbo` | `TurboVieNeuTTS` | CPU / GPU | Balanced speed/quality v2 [src/vieneu/turbo.py:1]() |
| `remote` | `RemoteVieNeuTTS` | API Client | Cloud-based inference [src/vieneu/remote.py:1]() |

### Code Entity Mapping

This diagram maps system names used in documentation to the actual classes and entry points in the code.

```mermaid
graph LR
    subgraph "Natural Language Space"
        WebUI["Web Interface"]
        StreamServer["Streaming Server"]
        SDK["Python SDK"]
        Phonemizer["Text Processor"]
    end

    subgraph "Code Entity Space"
        WebUI --> GradioMain["apps.gradio_main:main"]
        StreamServer --> WebStream["apps.web_stream:main"]
        SDK --> VieneuFactory["vieneu:Vieneu"]
        Phonemizer --> SeaG2P["sea-g2p (Rust crate)"]
        Phonemizer --> PuncNorm["vieneu_utils.phonemize_text:PuncNormalizer"]
    end

    VieneuFactory --> V3Turbo["vieneu.v3_turbo:V3TurboVieNeuTTS"]
    VieneuFactory --> Standard["vieneu.standard:VieNeuTTS"]
    GradioMain --> VieneuFactory
```

**Sources**: [pyproject.toml:135-137](), [src/vieneu/__init__.py:11-63](), [src/vieneu_utils/phonemize_text.py:1]()

### The `uv` Environment Management

The project uses `uv` to manage distinct dependency groups:
- **Core (Default)**: Torch-free. Installs only `onnxruntime` and minimal utilities for v3 Turbo on CPU. [pyproject.toml:69-80]()
- **GPU Extra**: Installs `torch`, `lmdeploy`, and `neucodec` for full hardware acceleration. [pyproject.toml:93-104]()
- **Dev Group**: Includes testing tools like `pytest`. [pyproject.toml:107-116]()

**Sources**: [pyproject.toml:5-17](), [pyproject.toml:69-116]()

## Model Initialization Pattern

The `Vieneu` factory automatically detects the best engine for your environment.

```mermaid
sequenceDiagram
    participant App as User Script
    participant Factory as Vieneu()
    participant Detector as Device Detector
    participant Engine as V3TurboVieNeuTTS

    App->>Factory: Vieneu(mode="v3turbo")
    Factory->>Detector: Check for CUDA/XPU
    Detector-->>Factory: Return "cpu" or "cuda"
    
    alt is CPU
        Factory->>Engine: Load OnnxV3LiteEngine
    else is GPU
        Factory->>Engine: Load VieNeuTTSv3Turbo (PyTorch)
    end
    
    Engine-->>Factory: Instance Ready
    Factory-->>App: Return Engine
```

**Sources**: [src/vieneu/__init__.py:11-63](), [src/vieneu/v3_turbo.py:35-85]()

## First-Time Setup Checklist

- [ ] **Python**: Ensure `python --version` returns 3.10+.
- [ ] **eSpeak-NG**: Run `make check` to verify system binaries. [Makefile:140-177]()
- [ ] **Environment**: Run `uv sync` (CPU) or `uv sync --group gpu` (GPU). [README.md:73-89]()
- [ ] **Configuration**: Copy `.env.example` to `.env` and adjust `PHONEMIZER_ESPEAK_LIBRARY` if necessary. [Makefile:124-130]()
- [ ] **Verification**: Run `make run` to launch the Gradio UI. [Makefile:115-119]()

## Typical Usage Pattern

```python
from vieneu import Vieneu

# Initialize - defaults to v3 Turbo
# Automatically uses ONNX on CPU or PyTorch on GPU
tts = Vieneu()

# Simple inference with emotion tags
text = "[cười] Chào bạn, mình là VieNeu-TTS!"
audio = tts.infer(text, voice="Bình An")

# Save output
tts.save(audio, "output.wav")
```

**Key SDK Methods**:
- `Vieneu.infer()`: Primary synthesis method. [src/vieneu/v3_turbo.py:108-164]()
- `Vieneu.list_preset_voices()`: Returns available speakers. [src/vieneu/v3_turbo.py:192-194]()
- `Vieneu.save()`: Utility to write waveform to disk. [src/vieneu/base.py:228-232]()

**Sources**: [README.md:109-136](), [src/vieneu/base.py:228-232]()

## Next Steps

1. **[Installation](#2.1)**: Platform-specific details for Windows, Linux, and macOS.
2. **[Quick Start Guide](#2.2)**: Explore the Web UI and advanced SDK features.
3. **[Configuration](#2.3)**: Fine-tune your environment and deployment settings.

For architectural depth:
- **[Core Architecture](#3)**: Understand the phoneme-to-token pipeline.
- **[Backend Engines](#4)**: Deep dive into GGUF, LMDeploy, and ONNX implementations.

---

