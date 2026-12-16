# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README.vi.md
- README_PYPI.md
- src/vieneu/__init__.py
- src/vieneu/factory.py

</details>



VieNeu-TTS is an advanced on-device Vietnamese Text-to-Speech (TTS) system featuring **bilingual (Vietnamese-English) code-switching**, **instant zero-shot voice cloning**, and **emotion/non-verbal cues**. The system is designed for high-fidelity audio generation (up to 48 kHz) and supports a wide range of hardware, from CPU-only environments to high-performance GPU clusters.

The project is built around the `Vieneu` SDK factory, providing a unified interface for multiple model generations (v1, v2, and the latest v3 Turbo) and diverse inference backends including ONNX, PyTorch, LMDeploy, and GGUF.

**Sources:** [README.md:1-40](), [README_PYPI.md:1-15]()

---

## Key Capabilities

*   **Bilingual (En-Vi) Code-switching**: Powered by `sea-g2p` for high-fidelity pronunciation and seamless transitions between Vietnamese and English within a single sentence [README.md:34-35]().
*   **Zero-Shot Voice Cloning**: Clone any voice with just 3-5 seconds of reference audio across all model variants [README.md:30-31]().
*   **v3 Turbo (48 kHz)**: A brand-new architecture featuring high-fidelity 48 kHz audio, built-in stable voices via speaker tokens, and experimental emotion cues [README.md:15-24]().
*   **Emotion & Non-verbal Cues**: Support for experimental tags like `[cười]` (laugh), `[thở dài]` (sigh), and `[hắng giọng]` (throat clearing) directly in the text [README.md:19-20]().
*   **Multi-speaker Conversation**: A dedicated mode for podcast and dialogue generation with automatic character detection and batched processing [README.md:29-30]().
*   **Unified SDK**: A single `Vieneu()` factory function that handles backend selection, model loading, and inference logic [src/vieneu/factory.py:3-43]().

---

## Model Generations

VieNeu-TTS has evolved through three primary generations, each optimized for different performance and quality targets.

| Generation | Sample Rate | Core Features | Backend Targets |
| :--- | :--- | :--- | :--- |
| **v3 Turbo** | 48 kHz | Default voices, emotion cues, batched generation, torch-free CPU | ONNX (CPU), PyTorch (GPU) |
| **v2 (Standard)** | 24 kHz | 10,000+ hours data, Podcast mode, high bilingual naturalness | PyTorch, GGUF, LMDeploy |
| **v1 (Legacy)** | 24 kHz | Stable Vietnamese synthesis, baseline cloning | PyTorch |

**Sources:** [README.md:15-32](), [README_PYPI.md:70-77]()

---

## The Vieneu SDK Factory

The system utilizes a factory pattern via the `Vieneu()` function to instantiate the appropriate engine based on the desired `mode`. This allows users to switch between local CPU inference, GPU-optimized paths, and remote API calls with a single line of code.

### SDK Implementation Map

```mermaid
graph TD
    User["User Code"] -- "Vieneu(mode='...')" --> Factory["Vieneu Factory<br/>(src/vieneu/factory.py)"]
    
    subgraph "Engine Implementations"
        Factory -- "mode='v3turbo'" --> V3T["V3TurboVieNeuTTS<br/>(src/vieneu/v3turbo.py)"]
        Factory -- "mode='standard'" --> STD["VieNeuTTS<br/>(src/vieneu/standard.py)"]
        Factory -- "mode='fast'" --> FST["FastVieNeuTTS<br/>(src/vieneu/fast.py)"]
        Factory -- "mode='turbo'" --> TRB["TurboVieNeuTTS<br/>(src/vieneu/turbo.py)"]
        Factory -- "mode='remote'" --> RMT["RemoteVieNeuTTS<br/>(src/vieneu/remote.py)"]
        Factory -- "mode='xpu'" --> XPU["XPUVieNeuTTS<br/>(src/vieneu/core_xpu.py)"]
    end

    subgraph "Backends"
        V3T --> ONNX["ONNX Runtime (CPU)"]
        V3T --> PT["PyTorch (GPU)"]
        STD --> GGUF["llama-cpp-python"]
        FST --> LMD["LMDeploy (TurboMind)"]
    end
```

**Sources:** [src/vieneu/factory.py:3-43](), [src/vieneu/__init__.py:1-4]()

---

## Data Flow: Text to Speech

The VieNeu-TTS pipeline follows a "Speech-as-Tokens" architecture. The unified `BaseVieneuTTS` abstraction manages the flow from raw text to normalized phonemes, then to discrete speech tokens, and finally to a waveform via a neural codec.

### Pipeline Architecture

```mermaid
graph LR
    subgraph "Text Processing"
        T1["Raw Text"] --> P1["sea-g2p / PuncNormalizer"]
        P1 --> P2["Phoneme Sequence"]
    end

    subgraph "Inference Backbone"
        P2 --> LLM["LLM Backbone<br/>(Qwen/Custom)"]
        REF["Reference Voice<br/>(3-5s Audio)"] --> ENC["Speaker Encoder / Codec"]
        ENC --> LLM
        LLM --> TOK["Speech Tokens"]
    end

    subgraph "Audio Synthesis"
        TOK --> DEC["Neural Codec Decoder<br/>(NeuCodec / MOSS-Audio)"]
        DEC --> WAVE["48kHz/24kHz Waveform"]
    end

    style T1 fill:none
    style WAVE fill:none
```

**Sources:** [README.md:15-24](), [README_PYPI.md:8-14](), [src/vieneu/factory.py:3-12]()

---

## Next Steps

To dive deeper into specific areas of the VieNeu-TTS ecosystem, refer to the following pages:

*   **Getting Started**: Installation via `uv`, platform-specific setup (eSpeak NG), and first steps with the Gradio UI or SDK.
*   **Core Architecture**: Deep dive into the `BaseVieneuTTS` class, the text processing pipeline, and the neural codec layer.
*   **Backend Engines**: Detailed technical specifications for the v3 Turbo, Fast (LMDeploy), and Standard (GGUF) engines.
*   **Deployment**: Instructions for Docker-based production deployments and environment configuration.
*   **Voice Cloning and Preset Voices**: How to use the zero-shot cloning system and manage the preset voice library.

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- Makefile
- docs/makefile_usage.md
- docs/makefile_usage.vi.md
- pyproject.toml
- requirements_xpu.txt
- setup_xpu_uv.bat
- uv.lock

</details>



This page provides technical details for installing VieNeu-TTS. It covers platform-specific requirements, the `uv` environment management system, and hardware-specific dependency groups.

---

## Prerequisites

VieNeu-TTS requires specific system-level tools before the Python environment can be initialized.

### 1. Python 3.12
The codebase is optimized for Python 3.12. While versions 3.10 through 3.13 are supported in the project metadata, 3.12 is the recommended version used for deterministic builds and pre-compiled wheels.
Sources: [pyproject.toml:45-48](), [uv.lock:3-20](), [Makefile:152-157]()

### 2. eSpeak NG
`eSpeak NG` is a critical system dependency used for phonemization (text-to-IPA conversion). It must be accessible in the system `PATH` or configured via environment variables.
*   **Windows**: Install via `winget install -e --id eSpeak-NG.eSpeak-NG` or manual installer.
*   **macOS**: Install via `brew install espeak`.
*   **Linux**: Install via `sudo apt install espeak-ng` or `sudo pacman -S espeak-ng`.
Sources: [Makefile:87-106](), [Makefile:167-176]()

### 3. uv Environment Manager
The project uses `uv` for high-performance dependency resolution and environment isolation.
Sources: [pyproject.toml:5-17](), [Makefile:79-85]()

---

## Installation Flow

The following diagram illustrates the transition from system prerequisites to a functional code environment, mapping installation steps to the project's automation logic.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Req["System Requirements"]
        Setup["Environment Setup"]
        Verify["Verification"]
    end

    subgraph "Code Entity Space"
        MK_check["make check"]
        MK_setup["make setup"]
        UV_sync["uv sync"]
        UV_lock["uv.lock"]
        PyProj["pyproject.toml"]
        V3_Engine["V3TurboVieNeuTTS"]
        Standard_Engine["VieNeuTTS"]
    end

    Req --> MK_check
    MK_check --> Setup
    Setup --> MK_setup
    MK_setup --> UV_sync
    UV_sync -- "reads" --> PyProj
    UV_sync -- "locks" --> UV_lock
    UV_lock -- "installs" --> V3_Engine
    UV_lock -- "installs" --> Standard_Engine
    Verify --> MK_check
```
**Diagram: Installation and Environment Flow**
Sources: [Makefile:7-12](), [Makefile:140-185](), [pyproject.toml:69-80](), [uv.lock:1-25]()

---

## Environment Management with `uv`

VieNeu-TTS leverages `uv` to manage complex dependency trees, particularly for handling different hardware backends (CPU, NVIDIA GPU, Intel XPU, Apple Silicon).

### Dependency Groups
The project defines two main tiers of dependencies in `pyproject.toml`:

1.  **Core (Torch-Free)**: The default `dependencies` group. This includes `onnxruntime`, `sea-g2p`, and `tokenizers`. It is sufficient to run the **v3 Turbo** engine on CPU.
2.  **GPU Extra**: Defined under `[project.optional-dependencies] gpu`. This includes `torch`, `torchaudio`, `transformers`, `lmdeploy`, and `llama-cpp-python`.

### Platform-Specific Wheels
To simplify installation on Windows and Linux, the project uses `tool.uv.sources` to point to pre-compiled wheels for complex libraries like `llama-cpp-python` and `lmdeploy` with CUDA 12.8 support.

| Platform | Library | Source / Index |
| :--- | :--- | :--- |
| Windows | `llama-cpp-python` | GitHub Release Wheel (v0.3.16) |
| macOS | `llama-cpp-python` | `llama-cpp-metal` index |
| Linux | `nvidia-nccl-cu12` | Overridden for Linux only |
| Windows/Linux | `torch` | `https://download.pytorch.org/whl/cu128` |

Sources: [pyproject.toml:12-14](), [pyproject.toml:19-33](), [pyproject.toml:161-171]()

---

## Automated Setup (`Makefile`)

The `Makefile` provides a unified interface for installation across platforms.

### 1. System Check
Run `make check` to audit the local environment. It verifies Python version, `uv` presence, `eSpeak NG` installation, and GPU availability.
Sources: [Makefile:140-185]()

### 2. Environment Synchronization
*   **Standard Setup (CPU/V3 Turbo)**:
    ```bash
    make setup
    ```
    This executes `uv sync`. Since `default-groups` is set to `[]` in `pyproject.toml`, it installs only the minimal torch-free core.
*   **GPU Setup**:
    ```bash
    uv sync --extra gpu
    ```
    This installs the full stack required for `FastVieNeuTTS` (LMDeploy) and `VieNeuTTS` (GGUF/PyTorch).
*   **CPU-Only (No Extras)**:
    ```bash
    make setup-cpu
    ```
    Executes `uv sync --no-default-groups`.

Sources: [pyproject.toml:17](), [Makefile:108-114]()

---

## Specialized Hardware: Intel Arc (XPU)

For Intel GPU users, a specialized installation path is provided via `requirements_xpu.txt` and a Windows batch script.

1.  **Environment Creation**: `setup_xpu_uv.bat` creates a dedicated `.xpu_venv`.
2.  **PyTorch Nightly**: It installs the XPU-specific PyTorch nightly builds from `https://download.pytorch.org/whl/nightly/xpu`.
3.  **Verification**: The script runs a generated `check_xpu.py` to confirm `torch.xpu.is_available()`.

Sources: [requirements_xpu.txt:1-162](), [setup_xpu_uv.bat:28-65]()

---

## Implementation Mapping

The following diagram bridges the installation commands to the internal project structure and dependency resolution logic.

```mermaid
graph LR
    subgraph "CLI Commands"
        CMD_setup["make setup"]
        CMD_gpu["uv sync --extra gpu"]
        CMD_xpu["setup_xpu_uv.bat"]
    end

    subgraph "Logic & Config"
        UV_config["pyproject.toml [tool.uv]"]
        UV_sources["tool.uv.sources"]
        DEP_core["project.dependencies"]
        DEP_gpu["project.optional-dependencies.gpu"]
        XPU_req["requirements_xpu.txt"]
    end

    subgraph "Runtime Entities"
        V3_ONNX["OnnxV3LiteEngine (CPU)"]
        FAST_GPU["FastVieNeuTTS (LMDeploy)"]
        XPU_CORE["XPUVieNeuTTS (Intel)"]
    end

    CMD_setup --> UV_config
    UV_config --> DEP_core
    DEP_core --> V3_ONNX

    CMD_gpu --> DEP_gpu
    DEP_gpu --> UV_sources
    UV_sources --> FAST_GPU

    CMD_xpu --> XPU_req
    XPU_req --> XPU_CORE
```
**Diagram: Installation Logic to Code Entity Mapping**
Sources: [pyproject.toml:5-17](), [pyproject.toml:69-80](), [pyproject.toml:93-104](), [pyproject.toml:149-171](), [requirements_xpu.txt:141-146]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- examples/audio_ref/example.txt
- examples/audio_ref/example.wav
- examples/audio_ref/example_2.txt
- examples/audio_ref/example_2.wav
- examples/audio_ref/example_3.txt
- examples/audio_ref/example_3.wav
- examples/audio_ref/example_4.txt
- examples/audio_ref/example_4.wav
- examples/main.py

</details>



This guide walks through the first steps of using VieNeu-TTS, covering the Gradio web interface, the streaming server, and basic SDK usage. VieNeu-TTS v3 Turbo is the default engine, offering 48 kHz high-fidelity audio and built-in speaker tokens for stable, consistent voice generation.

---

## 1. Launching the Gradio Web UI

The Gradio interface is the primary tool for interactive experimentation, supporting single-speaker synthesis, multi-speaker conversations, and instant voice cloning.

### Execution
You can launch the web UI using the `vieneu-web` entrypoint or the provided Makefile command:

```bash
# Using the CLI entrypoint
uv run vieneu-web

# Using Makefile
make run
```

### UI Implementation Logic
The web UI is implemented in `apps/gradio_main.py`. It uses a factory pattern to load the model and manages state across tabs for different synthesis modes.

```mermaid
graph TD
    subgraph "UI_Layer [apps/gradio_main.py]"
        UI["Gradio Blocks"]
        LoadBtn["'Load Model' Button"]
        SynthBtn["'Synthesize' Button"]
    end

    subgraph "Logic_Layer"
        LoadModel["load_model() [Line 64]"]
        Factory["Vieneu() Factory"]
        Synthesize["synthesize_speech() [Line 253]"]
    end

    subgraph "Engine_Layer"
        Engine["V3TurboVieNeuTTS / VieNeuTTS"]
    end

    UI --> LoadBtn
    LoadBtn --> LoadModel
    LoadModel --> Factory
    Factory --> Engine
    
    UI --> SynthBtn
    SynthBtn --> Synthesize
    Synthesize --> Engine
    Engine --> Audio["Audio Output"]
```

**Sources:** [README.md:90-94](), [apps/gradio_main.py:64-100](), [apps/gradio_main.py:253-300]()

---

## 2. Running the Streaming Web Server

For real-time applications requiring low latency, VieNeu-TTS provides a dedicated streaming server using FastAPI and Server-Sent Events (SSE).

### Starting the Server
```bash
uv run vieneu-stream
```
By default, this launches a FastAPI server on `http://127.0.0.1:8000`. You can access the built-in client by opening `client/client.html` in a browser.

### Streaming Data Flow
The streaming server (`apps/web_stream.py`) utilizes GGUF models on the CPU to provide high-speed chunked audio delivery.

```mermaid
sequenceDiagram
    participant Client as "Browser (client.html)"
    participant Server as "FastAPI (web_stream.py)"
    participant TTS as "VieNeuTTS (standard.py)"

    Client->>Server: GET /stream?text=...&voice=...
    Server->>TTS: infer_stream(text, ref_codes)
    loop Every Audio Chunk
        TTS-->>Server: yield audio_chunk
        Server-->>Client: SSE (base64 encoded wav)
    end
    Client->>Client: Audio Context Playback
```

**Sources:** [apps/web_stream.py:1-100](), [apps/web_stream.py:166-213]()

---

## 3. Basic SDK Usage

The `Vieneu` factory is the unified entry point for programmatic usage. It automatically detects your hardware (CPU vs. GPU) and selects the optimal engine (ONNX vs. PyTorch).

### Simple Synthesis
```python
from vieneu import Vieneu

# Initialize (defaults to v3 Turbo)
tts = Vieneu()

# Generate audio (48 kHz)
audio = tts.infer("Chào bạn, mình là Bình An.")

# Save to file
tts.save(audio, "output.wav")
```

### Listing and Using Preset Voices
The SDK provides access to built-in voices defined in `voices_v3_turbo.json` (for v3) and `voices.json` (for v2).

```python
# List all available presets
for label, voice_id in tts.list_preset_voices():
    print(f"Voice: {label} (ID: {voice_id})")

# Use a specific voice by name
audio = tts.infer("Xin chào Việt Nam!", voice="Ngọc Linh")
```

**Sources:** [README.md:109-132](), [examples/main_v3turbo.py:1-50]()

---

## 4. The Voice Sample System

VieNeu-TTS supports two ways to define a voice: **Preset Voices** and **Zero-Shot Cloning**.

### Voice Resolution Logic
When you call `infer()`, the system resolves the reference voice through `_resolve_ref_voice`.

| Method | Description | Implementation |
| :--- | :--- | :--- |
| **Preset** | Uses pre-defined speaker tokens (v3) or pre-encoded `.pt` files (v2). | `get_preset_voice(name)` |
| **Zero-Shot** | Encodes a 3-5s `.wav` file into `ref_codes` on the fly. | `encode_reference(audio_path)` |

### Entity Mapping: SDK to Voice Data
The following diagram bridges the SDK calls to the underlying data structures.

```mermaid
graph LR
    subgraph "SDK_Interface [vieneu_utils/factory.py]"
        V["Vieneu()"]
        Infer["infer(text, voice, ref_audio)"]
    end

    subgraph "Voice_Data_Space"
        V3_JSON["voices_v3_turbo.json [Line 1]"]
        V2_JSON["voices.json [Line 1]"]
        Samples["sample/ directory"]
    end

    subgraph "Internal_Methods [core/base.py]"
        Resolve["_resolve_ref_voice()"]
        Encode["encode_reference()"]
    end

    V --> V3_JSON
    Infer --> Resolve
    Resolve --> V3_JSON
    Resolve --> V2_JSON
    Resolve --> Encode
    Encode --> Samples
```

**Sources:** [examples/main.py:28-55](), [apps/gradio_main.py:31-40](), [README.md:137-142]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .env.example
- .github/workflows/ci.yml
- config.yaml
- docker/Dockerfile.gpu
- examples/main_v3turbo.py
- src/vieneu/_v3_turbo_engine/__init__.py

</details>



This page documents the configuration system for VieNeu-TTS, which utilizes a combination of environment variables (`.env`), a YAML configuration file (`config.yaml`), and Docker-specific settings to manage runtime behavior, model selection, and deployment environments.

## Runtime Settings (.env)

The system uses environment variables for low-level runtime configuration, such as file paths for external libraries, Hugging Face caching, and Gradio server parameters. A template is provided in `.env.example`.

### Key Environment Variables

| Variable | Purpose | Default / Example |
|:---|:---|:---|
| `HF_HOME` | Directory for caching Hugging Face models and datasets. | `/root/.cache/huggingface` |
| `PHONEMIZER_ESPEAK_LIBRARY` | Absolute path to the `espeak-ng` shared library. | `/usr/lib/x86_64-linux-gnu/libespeak-ng.so.1` |
| `GRADIO_SERVER_NAME` | Hostname for the Gradio web interface. | `0.0.0.0` |
| `GRADIO_SERVER_PORT` | Port for the Gradio web interface. | `7860` |
| `GRADIO_SHARE` | Whether to generate a public `gradio.live` URL. | `0` (False) |
| `PYTHONUNBUFFERED` | Ensures python output is sent straight to terminal. | `1` |

**Sources:** [.env.example:1-26](), [docker/Dockerfile.gpu:3-9]()

## Model and Codec Configuration (config.yaml)

The `config.yaml` file defines the available model backends and audio codecs. This file is the primary source of truth for the Gradio UI and factory initialization.

### Configuration Structure

```mermaid
graph TD
    subgraph "config.yaml Structure"
        ROOT["Root Configuration"]
        TS["text_settings"]
        BC["backbone_configs"]
        CC["codec_configs"]
    end

    ROOT --> TS
    ROOT --> BC
    ROOT --> CC

    TS --> MC["max_chars_per_chunk: 256"]
    TS --> MS["max_total_chars_streaming: 3000"]

    BC --> V3["VieNeu-TTS-v3-Turbo"]
    BC --> V2["VieNeu-TTS-v2 (GPU)"]
    BC --> V1["VieNeu-TTS (GPU)"]

    CC --> NC["NeuCodec (Distill)"]
    CC --> VC["VieNeu-Codec (ONNX)"]

    style V3 stroke-dasharray: 5 5
```
**Diagram: YAML Configuration Hierarchy**

**Sources:** [config.yaml:1-30]()

### Backbone Models
The `backbone_configs` section maps user-friendly names to Hugging Face repositories. The **v3 Turbo** model is the current default, supporting both CPU (via ONNX) and GPU (via PyTorch) execution.

| Model Variant | Repo ID | Streaming | Notes |
|:---|:---|:---|:---|
| `v3-Turbo` | `pnnbao-ump/VieNeu-TTS-v3-Turbo` | False | Default; 48kHz; Speaker tokens support. |
| `v2 (GPU)` | `pnnbao-ump/VieNeu-TTS-v2` | False | Bilingual English-Vietnamese. |
| `v1 (GPU)` | `pnnbao-ump/VieNeu-TTS` | False | High-quality stable release. |

**Sources:** [config.yaml:5-20](), [examples/main_v3turbo.py:4-5]()

### Audio Codecs
The `codec_configs` define the neural audio decoders. `NeuCodec (Distill)` is the default for GPU models, while `VieNeu-Codec` is optimized for v2 Turbo ONNX setups.

**Sources:** [config.yaml:21-30]()

## Docker and Deployment Configuration

Configuration in Docker environments is handled through the `Dockerfile` and `docker-compose.yml`, which inject environment variables into the container at runtime.

### Environment Flow in Docker

```mermaid
graph LR
    subgraph "Host Environment"
        ENV_FILE[".env file"]
    end

    subgraph "Docker Engine"
        DC["docker-compose.yml"]
    end

    subgraph "Container Space"
        DF["Dockerfile.gpu"]
        RUN["Runtime Environment"]
    end

    ENV_FILE --> DC
    DC --> RUN
    DF -- "Default ENV" --> RUN
    
    RUN --> APP["Gradio Main (apps/gradio_main.py)"]
    RUN --> PHON["Phonemizer (sea-g2p)"]
```
**Diagram: Environment Variable Propagation**

### Implementation Details
1.  **Library Paths**: The `Dockerfile.gpu` explicitly sets `PHONEMIZER_ESPEAK_LIBRARY` to match the Debian installation path of `libespeak-ng1` [docker/Dockerfile.gpu:7-19]().
2.  **Gradio Binding**: `GRADIO_SERVER_NAME` is set to `0.0.0.0` to allow external access through the Docker bridge network [docker/Dockerfile.gpu:51-53]().
3.  **Hugging Face Cache**: `HF_HOME` is defined to ensure models are persisted if a volume is mounted to the container's cache directory [docker/Dockerfile.gpu:6]().

**Sources:** [docker/Dockerfile.gpu:1-54](), [.env.example:20-26]()

## CI/CD Configuration

The project uses GitHub Actions (`ci.yml`) for automated testing. The configuration ensures compatibility across Python 3.11 and 3.12.

### Test Environment Setup
The CI workflow uses `astral-sh/setup-uv` to manage dependencies. It installs the `dev` group and forces a CPU-only version of PyTorch for testing efficiency:
```bash
uv sync --group dev
uv pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
```

**Sources:** [.github/workflows/ci.yml:9-32]()

## Lazy Loading and Engine Exports

The internal engine configuration uses a lazy-loading pattern via `__getattr__` (PEP 562). This allows the system to export lightweight components like `OnnxV3LiteEngine` without pulling in heavy dependencies like `torch` or `transformers` until they are specifically requested for GPU paths.

**Sources:** [src/vieneu/_v3_turbo_engine/__init__.py:1-30]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/vieneu/__init__.py
- src/vieneu/base.py
- src/vieneu/factory.py

</details>



This page describes the internal architecture of VieNeu-TTS, centered around the `Vieneu` factory pattern and the `BaseVieneuTTS` abstraction. It details the speech-as-tokens pipeline and how multiple backends (v3 Turbo, Standard, Fast, Remote, XPU) integrate into a unified interface.

---

## Overview

VieNeu-TTS implements a **two-stage neural TTS architecture** that treats speech as a sequence of discrete tokens, similar to how Large Language Models (LLMs) treat text. The system follows a modular design where a high-level factory function instantiates specialized engine classes based on the desired performance profile and hardware target.

### Unified Factory Pattern
The entry point for the SDK is the `Vieneu()` factory function [src/vieneu/factory.py:3-43](). It routes requests to specific implementations based on the `mode` parameter:
*   **v3turbo** (Default): High-fidelity 48 kHz generation with ONNX/PyTorch support.
*   **standard**: GGUF-based CPU inference or standard PyTorch v2.
*   **fast**: GPU-optimized inference via LMDeploy.
*   **remote**: Client-side interface for API-based generation.
*   **xpu**: Specialized backend for Intel Arc GPUs.

**Sources:** [src/vieneu/factory.py:3-43](), [src/vieneu/__init__.py:1-4]()

---

## The Speech-as-Tokens Pipeline

The system converts natural language into audio through a multi-stage pipeline where text and audio are unified into a single token space.

### Pipeline Data Flow

```mermaid
graph LR
    subgraph "Text Space"
        RawText["Raw Text"]
        Norm["PuncNormalizer<br/>sea-g2p"]
        Phonemes["Phonemes<br/>eSpeak / Dict"]
    end
    
    subgraph "Voice Space"
        RefAudio["Ref Audio"]
        Encoder["Codec Encoder<br/>NeuCodec / MOSS"]
        RefCodes["Ref Speech Tokens"]
    end
    
    subgraph "LLM Backbone"
        Prompt["_format_prompt()"]
        Backbone["LLM Engine<br/>Qwen / Llama / ONNX"]
        GenTokens["Generated Speech Tokens"]
    end
    
    subgraph "Audio Space"
        Decoder["Codec Decoder<br/>NeuCodecOnnx / DistillNeuCodec"]
        Waveform["Waveform<br/>24kHz / 48kHz"]
    end
    
    RawText --> Norm
    Norm --> Phonemes
    RefAudio --> Encoder
    Encoder --> RefCodes
    
    Phonemes --> Prompt
    RefCodes --> Prompt
    Prompt --> Backbone
    Backbone --> GenTokens
    GenTokens --> Decoder
    Decoder --> Waveform
```

**Figure 1: Conceptual Pipeline from Text to Waveform**

1.  **Text Processing**: Raw text is normalized and converted to phonemes using `PuncNormalizer` and `sea-g2p` [src/vieneu/base.py:9-57](). For details, see [Text Processing Pipeline](#3.2).
2.  **Voice Conditioning**: Reference audio is converted into "Ref Speech Tokens" (also called `ref_codes`) using a neural codec encoder.
3.  **Backbone Inference**: An LLM backbone (the "Backbone Model") predicts the next sequence of speech tokens conditioned on the phonemes and reference codes.
4.  **Audio Synthesis**: A neural codec decoder (e.g., `NeuCodecOnnx`) converts the discrete tokens back into a continuous audio waveform [src/vieneu/base.py:67-115](). For details, see [Audio Codecs](#3.4).

**Sources:** [src/vieneu/base.py:36-65](), [src/vieneu/base.py:67-115]()

---

## Core Abstractions

The architecture relies on `BaseVieneuTTS` to provide a consistent interface across vastly different backends, from local ONNX runtimes to remote API servers.

### Class Hierarchy and Code Entities

```mermaid
classDiagram
    class BaseVieneuTTS {
        <<abstract>>
        +sample_rate: int
        +hop_length: int
        +_load_codec(repo, device)
        +_resolve_ref_voice(voice, ref_audio)
        +_format_prompt(phonemes, ref_codes)
        +infer(text, voice)*
        +infer_stream(text, voice)*
    }

    class V3TurboVieNeuTTS {
        +OnnxV3LiteEngine engine
        +_v3_turbo_engine
    }

    class VieNeuTTS {
        +Llama gguf_model
        +AutoModel torch_model
    }

    class FastVieNeuTTS {
        +TurbomindEngine engine
        +_warmup_model()
    }

    BaseVieneuTTS <|-- V3TurboVieNeuTTS
    BaseVieneuTTS <|-- VieNeuTTS
    BaseVieneuTTS <|-- FastVieNeuTTS
    BaseVieneuTTS <|-- RemoteVieNeuTTS
    BaseVieneuTTS <|-- XPUVieNeuTTS

    BaseVieneuTTS ..> NeuCodecOnnx : uses
    BaseVieneuTTS ..> PuncNormalizer : uses
    BaseVieneuTTS ..> PerthImplicitWatermarker : optional
```

**Figure 2: Association of System Names with Code Entities**

### Key Base Features
*   **Codec Loading Strategy**: `BaseVieneuTTS` implements a universal `_load_codec` method that automatically selects between `NeuCodecOnnx` (for CPU/lightweight) and PyTorch-based `NeuCodec` or `DistillNeuCodec` [src/vieneu/base.py:67-115]().
*   **Streaming Configuration**: The base class defines constants like `streaming_frames_per_chunk` and `hop_length` that govern how audio is yielded in real-time scenarios [src/vieneu/base.py:45-52]().
*   **Watermarking**: Built-in support for `PerthImplicitWatermarker` allows for invisible audio watermarking during the synthesis process [src/vieneu/base.py:61-62](), [src/vieneu/base.py:118-126]().
*   **Voice Management**: A unified `_load_voices` method handles voice discovery from local `voices.json` files or remote HuggingFace repositories [src/vieneu/base.py:127-157]().

**Sources:** [src/vieneu/base.py:36-157]()

---

## Sub-System Navigation

The architecture is further detailed in the following child pages:

*   **[BaseVieneuTTS and the Inference Pipeline](#3.1)**: Deep dive into the abstract base class, prompt construction, voice resolution, and the logic behind streaming chunks.
*   **[Text Processing Pipeline](#3.2)**: Detailed breakdown of Vietnamese normalization, phonemization via `sea-g2p`, and emotion token preservation.
*   **[Model Variants and the Factory](#3.3)**: Comprehensive matrix of available models (v2 vs v3 Turbo), quantization levels (GGUF Q4/Q8), and backend selection logic.
*   **[Audio Codecs](#3.4)**: Documentation of the neural codec layer, including ONNX int8 decoders, Triton JIT acceleration, and 48 kHz MOSS-Audio support.

**Sources:** [src/vieneu/factory.py:3-43](), [src/vieneu/base.py:36-157]()

---

# Page: BaseVieneuTTS and the Inference Pipeline

# BaseVieneuTTS and the Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/release.yml
- src/vieneu/base.py
- src/vieneu_utils/core_utils.py

</details>



## Purpose and Scope

The `BaseVieneuTTS` abstract base class serves as the foundation for all VieNeu-TTS engine implementations. It provides a unified interface for voice resolution, prompt construction, and audio post-processing. This architecture ensures consistency across different backends (Standard, Fast, Turbo, XPU, and Remote) while handling core tasks such as codec management, watermarking, and streaming configuration.

**Sources:** [src/vieneu/base.py:36-40](), [src/vieneu/base.py:42-65]()

---

## Architecture and Initialization

`BaseVieneuTTS` initializes common parameters used across the inference pipeline, including sample rates and streaming constants. It also manages the lifecycle of the audio codec and the optional watermarking system.

### Initialization Constants
The following constants are defined during initialization and govern the temporal resolution of the speech tokens and streaming behavior:

| Constant | Value | Description |
| :--- | :--- | :--- |
| `sample_rate` | 24,000 | Output audio sample rate in Hz. |
| `hop_length` | 480 | Samples per codec frame (20ms at 24kHz). |
| `streaming_frames_per_chunk` | 50 | Number of codec frames per streaming yield. |
| `streaming_lookforward` | 5 | Future context frames required for stable decoding. |
| `streaming_overlap_frames` | 1 | Frames used for crossfading between chunks. |

**Sources:** [src/vieneu/base.py:43-52]()

### Codec Loading Strategy
The `_load_codec` method implements a fallback strategy to ensure inference can run on various hardware configurations. It prioritizes ONNX for CPU-only environments and PyTorch for GPU acceleration.

```mermaid
graph TD
    subgraph "Codec Loading Pipeline (_load_codec)"
        Start["Call _load_codec(repo, device)"] --> CheckONNX{"Repo contains 'onnx'?"}
        CheckONNX -- "Yes" --> LoadONNX["Load NeuCodecOnnx<br/>(CPU only)"]
        CheckONNX -- "No" --> CheckTorch{"PyTorch Available?"}
        
        LoadONNX --> SetONNXFlag["_is_onnx_codec = True"]
        
        CheckTorch -- "Yes" --> LoadTorch["Load NeuCodec / DistillNeuCodec"]
        CheckTorch -- "No" --> RaiseError["Raise ImportError"]
        
        LoadTorch --> MoveDevice["Move to device (cuda/mps/cpu)"]
        MoveDevice --> SetTorchFlag["_is_onnx_codec = False"]
    end

    subgraph "Entity Mapping"
        NeuCodecOnnx["NeuCodecOnnx (src/vieneu/utils.py)"]
        NeuCodec["neucodec.NeuCodec"]
        DistillNeuCodec["neucodec.DistillNeuCodec"]
    end

    LoadONNX -.-> NeuCodecOnnx
    LoadTorch -.-> NeuCodec
    LoadTorch -.-> DistillNeuCodec
```

**Sources:** [src/vieneu/base.py:67-115]()

---

## Voice and Prompt Management

### Voice Resolution
The pipeline resolves reference voices through `_resolve_ref_voice`. This method handles three scenarios:
1.  **Preset Voices:** Matching a string key against the `_preset_voices` dictionary loaded from `voices.json`.
2.  **Local Files:** Loading a `.pt` file (pre-encoded codes) or a `.wav` file (raw audio).
3.  **HuggingFace Hub:** Downloading voice assets from a remote repository.

If a raw audio file is provided, `_load_ref_mono` is used to resample the audio to 16kHz mono before encoding.

**Sources:** [src/vieneu/base.py:15-34](), [src/vieneu/base.py:127-157](), [src/vieneu/base.py:228-267]()

### Prompt Construction
The `_format_prompt` method transforms phonemized text and reference codes into a structured string for the LLM backbone.

**Template Structure:**
- **Text Section:** Delimited by `<|TEXT_PROMPT_START|>` and `<|TEXT_PROMPT_END|>`. It contains the phonemes of the reference audio followed by the target text.
- **Speech Section:** Starts with `<|SPEECH_GENERATION_START|>`. It contains the reference speech tokens (e.g., `<|speech_123|>`) to prime the model for zero-shot cloning.

**Sources:** [src/vieneu/base.py:313-333]()

---

## Inference and Decoding Pipeline

The inference pipeline bridges the gap between the Natural Language Space (text/phonemes) and the Code Entity Space (speech tokens/waveforms).

```mermaid
graph LR
    subgraph "Natural Language Space"
        Text["Input Text"]
        Phones["IPA Phonemes"]
    end

    subgraph "Inference Pipeline (BaseVieneuTTS)"
        Format["_format_prompt()"]
        LLM["Backbone Engine<br/>(Standard/Fast/Turbo)"]
        Extract["_decode() Regex Extraction"]
    end

    subgraph "Code Entity Space"
        Tokens["Speech Tokens<br/>(e.g., <|speech_42|>)"]
        Codec["Codec Decoder<br/>(NeuCodecOnnx/NeuCodec)"]
        Waveform["Final Audio (np.ndarray)"]
    end

    Text --> Phones
    Phones --> Format
    Format --> LLM
    LLM --> Tokens
    Tokens --> Extract
    Extract --> Codec
    Codec --> Waveform
```

### Speech Token Decoding
The `_decode` method performs the final conversion from LLM string output to audio:
1.  **Extraction:** Uses regex `r"<\|speech_(\d+)\|>` to find all speech token IDs in the text.
2.  **Tensor Conversion:** Converts IDs to a NumPy array (for ONNX) or a Torch tensor (for PyTorch).
3.  **Waveform Generation:** Calls `self.codec.decode_code()` to produce the raw PCM data.

**Sources:** [src/vieneu/base.py:291-311]()

---

## Audio Post-Processing

### Watermarking
VieNeu-TTS integrates an optional implicit watermarking layer via the `perth` library.
- **Initialization:** `_init_watermarker` attempts to load `PerthImplicitWatermarker`.
- **Application:** If available, the watermarker is applied to the final generated waveform to embed a non-audible signature.

**Sources:** [src/vieneu/base.py:61-62](), [src/vieneu/base.py:118-126]()

### Streaming and Overlap-Add
For streaming inference, `BaseVieneuTTS` provides the logic for smooth audio chunking.
- **Chunking:** Audio is generated in segments defined by `streaming_frames_per_chunk`.
- **Crossfading:** To prevent "clicks" at chunk boundaries, a linear overlap-add mechanism (implemented in `join_audio_chunks` or internal streaming logic) uses `streaming_overlap_frames` to blend the end of one chunk with the start of the next.

**Sources:** [src/vieneu/base.py:48-52](), [src/vieneu_utils/core_utils.py:45-77]()

---

## Summary of Key Methods

| Method | Role | Source |
| :--- | :--- | :--- |
| `_load_codec` | Universal loader for ONNX and PyTorch decoders. | [src/vieneu/base.py:67-115]() |
| `_resolve_ref_voice` | Resolves voice names/paths to speech token tensors. | [src/vieneu/base.py:228-267]() |
| `_format_prompt` | Constructs the prompt string for the LLM. | [src/vieneu/base.py:313-333]() |
| `_decode` | Extracts tokens from text and runs the codec decoder. | [src/vieneu/base.py:291-311]() |
| `_init_watermarker` | Sets up the `PerthImplicitWatermarker`. | [src/vieneu/base.py:118-126]() |

**Sources:** [src/vieneu/base.py:1-333](), [src/vieneu_utils/core_utils.py:1-77]()

---

# Page: Text Processing Pipeline

# Text Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/release.yml
- src/vieneu_utils/__init__.py
- src/vieneu_utils/core_utils.py
- src/vieneu_utils/phonemize_text.py

</details>



## Purpose and Scope

The Text Processing Pipeline in VieNeu-TTS is responsible for transforming raw Vietnamese or bilingual (VI/EN) text into a sequence of phonemes and special tokens (emotion cues) optimized for speech synthesis. Unlike earlier versions that relied on manual regex-heavy normalization, the current pipeline leverages the `sea-g2p` library for robust Vietnamese normalization and G2P logic, while providing custom extensions for emotion tag preservation and advanced chunking strategies.

The pipeline is implemented primarily in `src/vieneu_utils/phonemize_text.py` and `src/vieneu_utils/core_utils.py`.

---

## Pipeline Architecture

The pipeline follows a "normalization-first" design principle, ensuring text is cleaned and standardized before reaching the G2P (Grapheme-to-Phoneme) or chunking stages.

### Data Flow Overview

```mermaid
graph TB
    Input["Raw Text<br/>(VI, EN, or Tags)"]
    
    subgraph Stage1["Stage 1: Normalization"]
        PuncNorm["PuncNormalizer<br/>(sea_g2p.Normalizer wrapper)"]
        ENProtect["EN Tag Protection<br/>&lt;en&gt;...&lt;/en&gt;"]
    end
    
    subgraph Stage2["Stage 2: Phonemization"]
        direction TB
        EmoDetect["Emotion Tag Detection<br/>[chuckle], [sigh], etc."]
        Pipeline["SEAPipeline.run()<br/>(sea-g2p)"]
        CachedPh["_phonemize_cached<br/>(LRU Cache)"]
        BatchPh["phonemize_batch<br/>(Multi-text)"]
    end
    
    subgraph Stage3["Stage 3: Chunking"]
        ChunkV3["normalize_to_chunks_v3<br/>(Sentence-aware)"]
        SplitKeepEN["_tokenize_keep_en<br/>(Regex Tokenizer)"]
    end
    
    Input --> PuncNorm
    PuncNorm --> EmoDetect
    EmoDetect --> CachedPh
    CachedPh --> Pipeline
    Pipeline --> ChunkV3
    ChunkV3 --> SplitKeepEN
    SplitKeepEN --> Output["Phoneme Chunks<br/>(PhoneChunk objects)"]
```

**Sources:** [src/vieneu_utils/phonemize_text.py:1-13](), [src/vieneu_utils/core_utils.py:1-20]()

---

## Normalization and G2P

VieNeu-TTS delegates core Vietnamese linguistic processing to the `sea-g2p` library.

### PuncNormalizer
The `PuncNormalizer` class is a wrapper around `sea_g2p.Normalizer` that enforces consistent punctuation behavior across the entire SDK.
- **Rules:** It ensures short sentences (< 5 words) end with a period `.` and long sentences without ending punctuation are automatically closed with a period.
- **Implementation:** [src/vieneu_utils/phonemize_text.py:63-74]()

### Emotion Token Preservation
The v3 Turbo models support non-verbal cues. The `phonemize_text_with_emotions` function ensures these are not "spelled out" as text but converted into specific tokens that the model understands.

| Text Tag | Vietnamese Alias | Token ID |
| :--- | :--- | :--- |
| `[chuckle]` | `[cười]` | `<|emotion_1|>` |
| `[sigh]` | `[thở dài]` | `<|emotion_2|>` |
| `[clear throat]` | `[hắng giọng]` | `<|emotion_3|>` |

**Logic:**
1. The text is split using `_EMOTION_SPLIT_RE` [src/vieneu_utils/phonemize_text.py:37]().
2. Recognized tags are mapped via `_emotion_tag_token` [src/vieneu_utils/phonemize_text.py:43-54]().
3. Fragments between tags are phonemized with `punc_norm=False` to prevent mid-sentence period injection [src/vieneu_utils/phonemize_text.py:142-143]().
4. Punctuation following an emotion tag is attached directly (e.g., `<|emotion_1|>.`) to match training data distributions [src/vieneu_utils/phonemize_text.py:148-149]().

**Sources:** [src/vieneu_utils/phonemize_text.py:20-55](), [src/vieneu_utils/phonemize_text.py:122-153]()

---

## Text Chunking Strategies

VieNeu-TTS employs different chunking strategies depending on the model generation (v1/v2 vs v3 Turbo).

### 1. v1/v2 Chunking (`split_text_into_chunks`)
This strategy splits raw text based on character limits (default 256). It prioritizes splitting at newlines, then sentence boundaries, and finally minor punctuation (commas, colons).
- **Function:** `split_text_into_chunks` [src/vieneu_utils/core_utils.py:81-137]()
- **EN Tag Protection:** It uses `_tokenize_keep_en` to ensure `<en>...</en>` tags are never split across chunks [src/vieneu_utils/core_utils.py:19-21]().

### 2. v3 Turbo Chunking (`normalize_to_chunks_v3`)
This is a more sophisticated, sentence-aware strategy used by the latest models. It processes the entire text through the normalizer first to ensure context-aware expansion of numbers and dates before splitting.

```mermaid
graph LR
    subgraph CodeEntities["Code Entity Space"]
        V3["normalize_to_chunks_v3"]
        KeepEN["_tokenize_keep_en"]
        SFind["RE_SENTENCE_FINDALL"]
    end

    subgraph Logic["Processing Logic"]
        Step1["Split by Newlines"]
        Step2["Normalize Paragraphs"]
        Step3["Find Sentence Boundaries"]
        Step4["Group into Max Chars"]
    end

    V3 --> Step1
    Step1 --> Step2
    Step2 --> SFind
    SFind --> Step3
    Step3 --> KeepEN
    KeepEN --> Step4
```

**Key Characteristics:**
- **Sentence Preservation:** It uses `RE_SENTENCE_FINDALL` [src/vieneu_utils/core_utils.py:11]() to identify boundaries like `.`, `!`, `?`.
- **Smart Splitting:** If a sentence is too long, it falls back to `_smart_split_body`, which searches for the "best split" point (commas first, then spaces) near the middle of the chunk to avoid abrupt cuts [src/vieneu_utils/core_utils.py:152-172]().
- **Metadata:** Returns `PhoneChunk` objects [src/vieneu_utils/core_utils.py:38-41]() which track whether a chunk is a natural sentence end or an artificial cut.

**Sources:** [src/vieneu_utils/core_utils.py:152-243]()

---

## Phonemization with Dictionary

While `sea-g2p` provides the G2P engine, VieNeu-TTS implements an additional layer of dictionary-based overrides and caching.

### `phonemize_batch`
This function processes multiple text strings efficiently.
- **Caching:** Uses `_phonemize_cached` with an LRU cache (size 1024) to avoid re-processing identical strings [src/vieneu_utils/phonemize_text.py:105-108]().
- **Dictionary Override:** Accepts an optional `phoneme_dict` to force specific pronunciations for technical terms or names [src/vieneu_utils/phonemize_text.py:156-160]().
- **Bilingual Support:** If `<en>` tags are present, it handles them by calling the underlying G2P engine's bilingual mode [src/vieneu_utils/phonemize_text.py:176-180]().

### `phonemize_to_chunks`
A high-level utility that combines chunking and phonemization. It first normalizes and splits the text into chunks, then phonemizes each chunk individually. This is the primary entry point for the `Vieneu` SDK's inference methods.

**Sources:** [src/vieneu_utils/phonemize_text.py:156-200](), [src/vieneu_utils/phonemize_text.py:215-240]()

---

## Technical Reference

### Key Regular Expressions
| Name | Pattern | Purpose |
| :--- | :--- | :--- |
| `RE_NEWLINE` | `[\r\n]+` | Paragraph splitting. |
| `RE_TOKEN_KEEP_EN` | `<en>.*?</en>\|\S+` | Tokenizes text while keeping English tags atomic. |
| `RE_SENTENCE_FINDALL` | `[^.!?]+[.!?]*\|[.!?]+` | Identifies sentence boundaries for chunking. |
| `_EMOTION_SPLIT_RE` | `(\[[^\]]+\]\|<\|emotion_\d+\|>)` | Detects emotion tags in raw text. |

**Sources:** [src/vieneu_utils/core_utils.py:10-16](), [src/vieneu_utils/phonemize_text.py:37]()

### Implementation Summary
- **Language Support:** Vietnamese (native), English (via `<en>` tags).
- **Backend:** `sea-g2p` (SEAPipeline, G2P, Normalizer).
- **Thread Safety:** Singletons for the pipeline and normalizer are initialized lazily and protected by the Python GIL [src/vieneu_utils/phonemize_text.py:79-99]().
- **Cache:** LRU Cache for single-string phonemization [src/vieneu_utils/phonemize_text.py:105]().

**Sources:** [src/vieneu_utils/phonemize_text.py:1-113]()

---

# Page: Model Variants and the Factory

# Model Variants and the Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/vieneu/factory.py
- src/vieneu/fast.py
- src/vieneu/standard.py
- src/vieneu/turbo.py
- src/vieneu/v3turbo.py

</details>



This page documents the `Vieneu()` factory function and the model selection matrix available in the VieNeu-TTS SDK. It explains how the system abstracts multiple backend engines (v3 Turbo, Standard, Fast, Remote, XPU) into a unified interface, allowing developers to switch between hardware-optimized implementations by changing a single parameter.

---

## The Vieneu Factory

The `Vieneu()` function is the primary entry point for the SDK. It implements a factory pattern to instantiate the appropriate `BaseVieneuTTS` subclass based on the requested `mode`.

### Factory Implementation

The factory logic resides in `src/vieneu/factory.py`. It uses a `match` statement to route the initialization to specific engine classes.

```mermaid
graph TD
    User["User Code: Vieneu(mode='...')"] --> Factory["Vieneu() Factory<br/>src/vieneu/factory.py"]
    
    subgraph "Engine Resolution"
        Factory -- "v3turbo (Default)" --> V3["V3TurboVieNeuTTS<br/>src/vieneu/v3turbo.py"]
        Factory -- "standard" --> STD["VieNeuTTS<br/>src/vieneu/standard.py"]
        Factory -- "fast / gpu" --> FAST["FastVieNeuTTS<br/>src/vieneu/fast.py"]
        Factory -- "turbo / turbo_gpu" --> TURBO["TurboGPUVieNeuTTS<br/>src/vieneu/turbo.py"]
        Factory -- "remote / api" --> REM["RemoteVieNeuTTS<br/>src/vieneu/remote.py"]
        Factory -- "xpu" --> XPU["XPUVieNeuTTS<br/>src/vieneu/core_xpu.py"]
    end
    
    V3 -.-> Base["BaseVieneuTTS<br/>src/vieneu/base.py"]
    STD -.-> Base
    FAST -.-> Base
    TURBO -.-> Base
    REM -.-> Base
    XPU -.-> Base
```

**Sources:** [src/vieneu/factory.py:3-43]()

---

## Model Selection Matrix

VieNeu-TTS supports three generations of models (v1, v2, v3) across various formats.

| Mode | Generation | Hardware Target | Backend Engine | Codec |
| :--- | :--- | :--- | :--- | :--- |
| `v3turbo` | v3 | CPU (ONNX) / GPU (Torch) | `OnnxV3LiteEngine` / `VieNeuTTSv3Turbo` | MOSS-Audio-Nano (48kHz) |
| `standard` | v2 | CPU (GGUF) / GPU (Torch) | `llama-cpp-python` / `transformers` | NeuCodec (24kHz) |
| `fast` | v2 | NVIDIA GPU | `LMDeploy` (Turbomind) | DistillNeuCodec (24kHz) |
| `turbo_gpu`| v2 Turbo | NVIDIA GPU | `LMDeploy` / `Standard` | NeuCodec (24kHz) |
| `xpu` | v2 | Intel Arc GPU | `torch.xpu` | NeuCodec (24kHz) |
| `remote` | N/A | Cloud API | OpenAI-compatible Client | Streamed MP3/WAV |

### v3 Turbo: The Modern Default
The `v3turbo` mode is the default and most advanced. It uses the `pnnbao-ump/VieNeu-TTS-v3-Turbo` backbone and the `MOSS-Audio-Tokenizer-Nano` codec at 48 kHz. 
- **CPU Path:** If `device="cpu"`, it uses `OnnxV3LiteEngine`, which is a torch-free implementation utilizing `onnxruntime` for high-speed, lightweight inference.
- **GPU Path:** If a GPU is detected, it uses `VieNeuTTSv3Turbo` (PyTorch).

**Sources:** [src/vieneu/v3turbo.py:25-75](), [src/vieneu/factory.py:19-21]()

---

## Backend Engine Details

### 1. Standard Engine (v2)
Implemented in `VieNeuTTS`, this backend handles GGUF quantized models for CPU and standard PyTorch models for GPU.
- **GGUF Support:** Detects `.gguf` in the repo name and uses `llama_cpp.Llama`. Supports **Q4** (balanced) and **Q8** (high quality) quantization.
- **LoRA Support:** Supports loading PEFT adapters via `load_lora_adapter()` for non-quantized models.
- **Streaming:** Implements `_infer_stream_ggml` for real-time GGUF inference.

**Sources:** [src/vieneu/standard.py:15-19](), [src/vieneu/standard.py:95-142](), [src/vieneu/standard.py:146-172]()

### 2. Fast Engine (LMDeploy)
The `FastVieNeuTTS` class is strictly for NVIDIA GPUs. It leverages LMDeploy's TurbomindEngine for state-of-the-art performance.
- **Optimizations:** Supports `quant_policy` (KV cache quantization), `enable_prefix_caching`, and Triton JIT compilation for the codec.
- **Batching:** Optimized for `infer_batch` processing.

**Sources:** [src/vieneu/fast.py:15-33](), [src/vieneu/fast.py:64-89](), [src/vieneu/fast.py:91-95]()

### 3. Turbo Engine (v2 Turbo)
`TurboGPUVieNeuTTS` (and its base `BaseTurboVieNeuTTS`) targets the v2 Turbo architecture.
- **Architecture:** Uses a 128-dimensional speaker embedding system.
- **Dual Backend:** Can run via LMDeploy (default on GPU) or Standard PyTorch fallback.
- **Speaker Encoder:** Includes an ONNX-based speaker encoder (`vieneu_encoder.onnx`) to extract embeddings from reference audio.

**Sources:** [src/vieneu/turbo.py:16-23](), [src/vieneu/turbo.py:117-140](), [src/vieneu/turbo.py:141-166]()

---

## Data Flow: From Factory to Audio

The following diagram bridges the Natural Language concepts to the specific Code Entities used during the initialization and inference process.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Request["'I want fast GPU speech'"]
        RefVoice["'Use this reference voice'"]
    end

    subgraph "Code Entity Space"
        Factory["Vieneu(mode='fast')"]
        Engine["FastVieNeuTTS"]
        Resolve["_resolve_ref_voice()"]
        Codec["_load_codec()"]
        Infer["infer()"]
    end

    Request --> Factory
    Factory --> Engine
    RefVoice --> Resolve
    Engine --> Codec
    Codec --> Infer
    Resolve --> Infer
```

**Sources:** [src/vieneu/factory.py:25-27](), [src/vieneu/fast.py:127-129](), [src/vieneu/base.py:110-128]()

---

## Model Naming and HF Repositories

VieNeu-TTS models follow a specific naming convention on HuggingFace:

- **v3 Turbo:** `pnnbao-ump/VieNeu-TTS-v3-Turbo` (48kHz)
- **v2 Standard:** `pnnbao-ump/VieNeu-TTS-v2` (24kHz)
- **v2 Turbo:** `pnnbao-ump/VieNeu-TTS-v2-Turbo` (24kHz)
- **Quantized GGUF:** `pnnbao-ump/VieNeu-TTS-v2-Q4-K-M.gguf`

### Quality vs. Speed Trade-offs

| Model Variant | Quantization | Quality | Latency (RTF) | Recommendation |
| :--- | :--- | :--- | :--- | :--- |
| **v3 Turbo (ONNX)** | Int8/Float32 | ⭐⭐⭐⭐⭐ | High (0.1 - 0.3) | Production CPU/GPU |
| **v2 Fast (LMDeploy)** | BF16/KV-Int4 | ⭐⭐⭐⭐ | Ultra (0.05 - 0.1) | GPU High-Throughput |
| **v2 GGUF Q8** | 8-bit | ⭐⭐⭐⭐ | Medium (0.5 - 0.8) | High-quality CPU |
| **v2 GGUF Q4** | 4-bit | ⭐⭐⭐ | Low (0.3 - 0.5) | Low-resource CPU |

**Sources:** [src/vieneu/v3turbo.py:27-31](), [src/vieneu/standard.py:23-28](), [src/vieneu/fast.py:22-29]()

---

# Page: Audio Codecs

# Audio Codecs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/release.yml
- src/vieneu/base.py
- src/vieneu/fast.py
- src/vieneu_utils/core_utils.py

</details>



This document describes the audio codec layer of VieNeu-TTS, which handles the conversion between discrete speech tokens and high-fidelity audio waveforms. The system supports multiple codec implementations optimized for different hardware targets, including a 48 kHz variant for v3 Turbo models.

## Overview

VieNeu-TTS uses a multi-layered codec architecture to support CPU-optimized ONNX inference, GPU-accelerated PyTorch inference with Triton, and high-fidelity 48 kHz generation.

| Codec | Implementation | Target | Sample Rate | Use Case |
|-------|----------------|--------|-------------|----------|
| **NeuCodecOnnx** | ONNX Runtime (int8) | CPU | 24 kHz | v1/v2 CPU Inference |
| **NeuCodec** | PyTorch | GPU/CPU | 24 kHz | v1/v2 Standard GPU |
| **DistillNeuCodec** | PyTorch | GPU/CPU | 24 kHz | v1/v2 Distilled GPU |
| **MOSS-Audio-Tokenizer-Nano** | PyTorch / ONNX | GPU/CPU | 48 kHz | v3 Turbo (High Fidelity) |

**Sources:** [src/vieneu/base.py:43-53](), [src/vieneu/base.py:67-90](), [src/vieneu/v3_turbo_serve/engine.py:28-40]()

## Codec Architecture and Loading

The `BaseVieneuTTS` class implements a universal codec loader `_load_codec` that determines the appropriate engine based on the repository name and hardware availability.

**Diagram: Codec Selection and Initialization Flow**

```mermaid
graph TD
    subgraph "BaseVieneuTTS._load_codec"
        Start["Load Codec Request"] --> RepoCheck{"Repo Name?"}
        
        RepoCheck -- "Contains 'onnx' or 'int8'" --> ONNXPath["NeuCodecOnnx (CPU)"]
        RepoCheck -- "neuphonic/neucodec" --> PyTorchPath["NeuCodec (PyTorch)"]
        RepoCheck -- "distill-neucodec" --> DistillPath["DistillNeuCodec (PyTorch)"]
        
        ONNXPath --> ONNXInit["NeuCodecOnnx.from_pretrained()"]
        PyTorchPath --> DeviceCheck{"Device?"}
        
        DeviceCheck -- "cuda" --> GPUInit["codec.to('cuda')"]
        DeviceCheck -- "mps/cpu" --> CPUInit["codec.to('cpu')"]
        
        GPUInit --> TritonCheck{"enable_triton?"}
        TritonCheck -- "True" --> TritonJIT["_compile_codec_with_triton()"]
    end

    subgraph "V3 Turbo Specific"
        V3Start["V3TurboVieNeuTTS"] --> V3Codec["MOSS-Audio-Tokenizer-Nano"]
    end

    ONNXInit --> Final["self.codec"]
    CPUInit --> Final
    TritonJIT --> Final
    V3Codec --> Final
```

**Sources:** [src/vieneu/base.py:67-115](), [src/vieneu/fast.py:91-95](), [src/vieneu/v3_turbo_serve/engine.py:108-112]()

## Implementation Details

### NeuCodecOnnx (CPU Optimized)
`NeuCodecOnnx` is an int8 quantized decoder designed for low-latency CPU inference. It is used when the codec repository contains "onnx" or specifically matches `neuphonic/neucodec-onnx-decoder-int8`.
- **Constraint**: Only supports CPU execution. If a GPU device is requested, it logs a warning and falls back to CPU [src/vieneu/base.py:72-73]().
- **Dependency**: Requires `onnxruntime` [src/vieneu/base.py:87-90]().

### NeuCodec and DistillNeuCodec (GPU)
These are PyTorch-based implementations used for standard and distilled model variants.
- **Initialization**: Loaded via `NeuCodec.from_pretrained` or `DistillNeuCodec.from_pretrained` [src/vieneu/base.py:102-105]().
- **Precision**: Typically runs in `bfloat16` or `float32` depending on the backbone [src/vieneu/fast.py:81]().

### MOSS-Audio-Tokenizer-Nano (v3 Turbo)
The v3 Turbo engine uses a specialized 48 kHz tokenizer.
- **Implementation**: Managed within the `_v3_turbo_engine` package [src/vieneu/v3_turbo_serve/engine.py:28]().
- **Sample Rate**: Operates at 48,000 Hz, doubling the temporal resolution of previous versions [src/vieneu/v3_turbo_serve/engine.py:40]().

## Performance Optimizations

### Triton JIT Compilation
For GPU-based codecs, VieNeu-TTS utilizes Triton to compile the decoder kernels, significantly reducing overhead.
- **Function**: `_compile_codec_with_triton(self.codec)` [src/vieneu/fast.py:95]().
- **Activation**: Triggered during `FastVieNeuTTS` initialization if `enable_triton=True` [src/vieneu/fast.py:57]().

### Audio Chunking and Overlap-Add
To support long-form synthesis and streaming, the system utilizes overlap-add utilities to join audio segments without audible clicks.

**Key Utility: `join_audio_chunks`**
- **Location**: `vieneu_utils.core_utils.join_audio_chunks` [src/vieneu_utils/core_utils.py:45]().
- **Parameters**: 
    - `silence_p`: Injects silence between chunks [src/vieneu_utils/core_utils.py:62]().
    - `crossfade_p`: Performs linear crossfading between chunks [src/vieneu_utils/core_utils.py:65]().
- **Logic**: If `crossfade_p > 0`, it calculates a `blended` region using `np.linspace` to create fade-in/fade-out masks [src/vieneu_utils/core_utils.py:68-70]().

**Sources:** [src/vieneu/fast.py:9-11](), [src/vieneu_utils/core_utils.py:45-77]()

## Data Flow: Token to Waveform

The decoding process transforms discrete speech IDs extracted from the LLM backbone into a continuous audio array.

**Diagram: Decoding Data Flow**

```mermaid
sequenceDiagram
    participant B as LLM Backbone
    participant U as utils.extract_speech_ids
    participant C as self.codec (NeuCodec/ONNX)
    participant P as Post-Processing

    B->>U: String: "<|speech_12|><|speech_5|>"
    U->>U: Regex Extraction
    U-->>C: speech_ids: [12, 5]
    
    alt is_onnx_codec
        C->>C: np.array(ids, dtype=int32)
        C-->>P: recon (numpy)
    else PyTorch Codec
        C->>C: torch.tensor(ids).to(device)
        C->>C: codec.decode_code(codes)
        C-->>P: recon.cpu().numpy()
    end
    
    P->>P: join_audio_chunks()
    P-->>User: Final Waveform (24k/48k)
```

**Sources:** [src/vieneu/fast.py:107-124](), [src/vieneu/v3_turbo_serve/engine.py:165-185]()

## Reference Management

### Reference Audio Loading
Reference clips for voice cloning are loaded as mono float32 arrays resampled to the target sample rate.
- **Function**: `_load_ref_mono` [src/vieneu/base.py:15]().
- **Fallback Logic**: Prefers `librosa` but falls back to `soundfile` + `soxr` if `librosa` is unavailable (to support torch-free CPU environments) [src/vieneu/base.py:22-34]().

### Reference Code Resolution
Before inference, the engine resolves reference codes from either a provided audio file, raw tensors, or a preset voice.
- **Method**: `_resolve_ref_voice` [src/vieneu/base.py:189]().
- **Caching**: Encoded codes are cached in `_ref_cache` to avoid redundant encoding of the same reference audio [src/vieneu/fast.py:48]().

**Sources:** [src/vieneu/base.py:15-35](), [src/vieneu/base.py:189-215](), [src/vieneu/fast.py:129]()

---

# Page: Backend Engines

# Backend Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/vieneu/base.py
- src/vieneu/factory.py

</details>



VieNeu-TTS implements a multi-backend architecture to support a wide range of hardware targets—from high-end NVIDIA GPUs to resource-constrained CPUs and Intel Arc accelerators. The system uses a factory pattern via the `Vieneu()` function to instantiate the appropriate engine based on performance requirements and available hardware.

For implementation details of specific engines, see the child pages: [v3 Turbo Engine (Default)](#4.1), [Standard Engine (v2, GGUF/PyTorch)](#4.2), [Fast Engine (LMDeploy GPU)](#4.3), [Turbo Engine (v2 Turbo, GGUF/LMDeploy)](#4.4), [Remote Engine and Server](#4.5), and [XPU Engine (Intel Arc GPU)](#4.6).

## Engine Selection Matrix

The following table summarizes the five primary backend implementations and their intended use cases:

| Mode | Class | Hardware | Primary Optimization | Output |
| :--- | :--- | :--- | :--- | :--- |
| `v3turbo` | `V3TurboVieNeuTTS` | CPU / GPU | ONNX Runtime / CUDA Graphs | 48 kHz |
| `standard`| `VieNeuTTS` | CPU / GPU | GGUF / `torch.compile` | 24 kHz |
| `fast` | `FastVieNeuTTS` | NVIDIA GPU | LMDeploy / TurboMind | 24 kHz |
| `turbo` | `TurboVieNeuTTS` | CPU / GPU | v2 Turbo + llama.cpp | 24 kHz |
| `xpu` | `XPUVieNeuTTS` | Intel GPU | `torch.xpu` / IPEX | 24 kHz |
| `remote` | `RemoteVieNeuTTS` | Network | OpenAI-compatible API | Varies |

**Sources:** [src/vieneu/factory.py:3-43](), [src/vieneu/base.py:42-45]()

## Backend Architecture Overview

The backend system is built upon the `BaseVieneuTTS` abstract base class, which provides unified logic for voice management, codec loading, and text normalization.

```mermaid
graph TD
    subgraph "Factory Layer"
        Factory["Vieneu(mode, **kwargs)"]
    end

    subgraph "Inference Engines"
        V3T["V3TurboVieNeuTTS<br/>(v3turbo)"]
        Std["VieNeuTTS<br/>(standard)"]
        Fast["FastVieNeuTTS<br/>(fast)"]
        Remote["RemoteVieNeuTTS<br/>(remote)"]
        XPU["XPUVieNeuTTS<br/>(xpu)"]
    end

    subgraph "Shared Components"
        Base["BaseVieneuTTS<br/>src/vieneu/base.py"]
        Normalizer["PuncNormalizer<br/>vieneu_utils/phonemize_text.py"]
        CodecLoader["_load_codec()<br/>Universal Loader"]
    end

    Factory -->|"match mode"| V3T
    Factory -->|"match mode"| Std
    Factory -->|"match mode"| Fast
    Factory -->|"match mode"| Remote
    Factory -->|"match mode"| XPU

    V3T --|> Base
    Std --|> Base
    Fast --|> Base
    Remote --|> Base
    XPU --|> Base

    Base --> Normalizer
    Base --> CodecLoader
```

**Sources:** [src/vieneu/factory.py:18-42](), [src/vieneu/base.py:36-67]()

## Core Backend Logic

### The Vieneu Factory
The `Vieneu` function acts as the primary entry point for the SDK. It dynamically imports and returns the requested engine implementation. The default mode is `v3turbo`, which provides the best balance of quality (48 kHz) and compatibility (torch-free CPU support).

**Sources:** [src/vieneu/factory.py:3-17]()

### Codec Loading Strategy
All engines (except `v3turbo` which uses its own 48 kHz codec) utilize the universal `_load_codec` method in `BaseVieneuTTS`. This method handles:
- **ONNX Fallback**: Automatically selects `NeuCodecOnnx` for CPU-only environments.
- **PyTorch/GPU**: Loads `NeuCodec` or `DistillNeuCodec` for accelerated decoding.
- **Device Management**: Ensures the codec is moved to the correct hardware (CUDA, MPS, or XPU).

**Sources:** [src/vieneu/base.py:67-115]()

### Inference Pipeline
The backend engines translate high-level requests into audio through a structured pipeline:
1. **Text Normalization**: Cleaning and chunking text via `sea-g2p`.
2. **Voice Resolution**: Loading preset speaker codes or encoding custom reference audio.
3. **LLM Backbone Inference**: Generating speech tokens (GGUF, PyTorch, or LMDeploy).
4. **Codec Decoding**: Converting tokens into a raw waveform.
5. **Post-processing**: Optional watermarking via `PerthImplicitWatermarker`.

```mermaid
graph LR
    subgraph "Data Space"
        InputText["Raw Text"]
        RefAudio["Reference Audio"]
    end

    subgraph "Logic Space (Code Entities)"
        Norm["PuncNormalizer<br/>_format_prompt()"]
        Enc["_load_ref_mono()<br/>encode_reference()"]
        LLM["backbone.infer()<br/>(llama-cpp / turbomind)"]
        Dec["codec.decode()<br/>(NeuCodec / ONNX)"]
    end

    subgraph "Output Space"
        Wave["WAV Waveform"]
    end

    InputText --> Norm
    RefAudio --> Enc
    Norm --> LLM
    Enc --> LLM
    LLM --> Dec
    Dec --> Wave
```

**Sources:** [src/vieneu/base.py:57-62](), [src/vieneu/base.py:15-34](), [src/vieneu/base.py:118-126]()

## Engine Summaries

### v3 Turbo (Default)
The flagship engine for VieNeu-TTS v3. It supports 48 kHz audio and features a dual-path implementation: `OnnxV3LiteEngine` for torch-free CPU usage and `VieNeuTTSv3Turbo` for high-performance GPU inference.
For details, see [v3 Turbo Engine (Default)](#4.1).

### Standard Engine
The v2 implementation using GGUF for CPU quantization or standard PyTorch weights. It supports LoRA adapters via PEFT and is the primary choice for users running on Apple Silicon (MPS) or standard Linux/Windows CPU setups.
For details, see [Standard Engine (v2, GGUF/PyTorch)](#4.2).

### Fast Engine (LMDeploy)
The highest performance GPU backend. It utilizes the LMDeploy `TurbomindEngine` for extreme throughput, supporting features like prefix caching, KV quantization, and Triton-accelerated codec kernels.
For details, see [Fast Engine (LMDeploy GPU)](#4.3).

### Remote Engine
A lightweight client that connects to a `vieneu-serve` instance. It follows the OpenAI Chat Completions API format, allowing for distributed TTS where the heavy lifting is done on a remote server.
For details, see [Remote Engine and Server](#4.5).

### XPU Engine
Specialized backend for Intel Arc and Data Center GPUs. It utilizes the `intel_extension_for_pytorch` to enable bfloat16 inference on Intel hardware.
For details, see [XPU Engine (Intel Arc GPU)](#4.6).

**Sources:** [src/vieneu/factory.py:18-42](), [src/vieneu/base.py:42-53]()

---

# Page: v3 Turbo Engine (Default)

# v3 Turbo Engine (Default)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config.yaml
- examples/main_v3turbo.py
- src/vieneu/_v3_turbo_engine/__init__.py
- src/vieneu/_v3_turbo_engine/configuration_v3_turbo.py
- src/vieneu/_v3_turbo_engine/hub_load_v3_turbo.py
- src/vieneu/_v3_turbo_engine/inference_v3_turbo.py
- src/vieneu/_v3_turbo_engine/modeling_v3_turbo.py
- src/vieneu/_v3_turbo_engine/onnx_runtime_lite.py
- src/vieneu/_v3_turbo_engine/prompt_v3_turbo.py
- src/vieneu/v3_turbo_serve/batched_acoustic.py
- src/vieneu/v3_turbo_serve/engine.py
- src/vieneu/v3turbo.py

</details>



The **v3 Turbo Engine** is the current flagship inference backend for VieNeu-TTS. It is designed for high-fidelity 48 kHz Vietnamese speech synthesis with a focus on speed and versatility. The engine supports a "torch-free" ONNX execution path for CPU and a high-performance PyTorch path for GPU, both featuring instant zero-shot voice cloning and experimental emotion cue support.

---

## Engine Architecture

The v3 Turbo architecture consists of a semantic backbone (Qwen3-based) followed by a specialized acoustic decoder. Unlike previous versions that used 24 kHz NeuCodec, v3 Turbo utilizes the **MOSS-Audio-Tokenizer-Nano** codec for 48 kHz output.

### System Data Flow

```mermaid
graph TD
    subgraph "Input Processing"
        Text["Input Text"] --> Phonemizer["phonemize_text_with_emotions"]
        RefAudio["Reference Audio"] --> Encoder["Audio Encoder (MOSS)"]
        Phonemizer --> PromptBuilder["_build_prompt_2d"]
        Encoder --> PromptBuilder
    end

    subgraph "Inference Core (V3TurboVieNeuTTS)"
        PromptBuilder --> BackendSwitch{"Backend Selection"}
        BackendSwitch -->|CPU| ONNX["OnnxV3LiteEngine (ONNX Runtime)"]
        BackendSwitch -->|GPU| Torch["VieNeuTTSv3Turbo (PyTorch)"]
    end

    subgraph "Model Components"
        ONNX --> BackboneONNX["Qwen3 Backbone (Prefill/Decode)"]
        Torch --> BackboneTorch["VieNeuV3TurboForTTS"]
        BackboneTorch --> Acoustic["AcousticDecoder (16-codebook AR)"]
    end

    subgraph "Audio Synthesis"
        Acoustic --> Codec["MOSS-Audio-Tokenizer-Nano"]
        Codec --> Waveform["48 kHz Waveform"]
    end
```

**Sources:** [src/vieneu/v3turbo.py:22-75](), [src/vieneu/_v3_turbo_engine/inference_v3_turbo.py:45-78](), [src/vieneu/_v3_turbo_engine/modeling_v3_turbo.py:126-145]()

---

## Implementation Details

### V3TurboVieNeuTTS (Factory Wrapper)
The `V3TurboVieNeuTTS` class acts as a unified interface that abstracts the choice of backend. It overrides the base sample rate to 48,000 Hz and manages the loading of built-in speaker tokens.

*   **Backend Auto-Selection**: By default (`backend="auto"`), the engine selects `OnnxV3LiteEngine` if no CUDA device is detected, or `VieNeuTTSv3Turbo` if a GPU is available. [src/vieneu/v3turbo.py:44-75]()
*   **Speaker Tokens**: Built-in voices use "reserved tokens" (IDs 13-42) to trigger specific speaker identities in the emotion-aware model. [src/vieneu/v3turbo.py:77-84]()
*   **Reference Resolution**: It resolves voice prompts with a priority of: `ref_codes` > `ref_audio` > `voice` (preset name). [src/vieneu/v3turbo.py:139-158]()

### OnnxV3LiteEngine (Torch-free CPU)
The `OnnxV3LiteEngine` provides a high-performance CPU path using **ONNX Runtime**. It is designed to run without a PyTorch installation, using NumPy for embeddings and sampling logic.

*   **Components**: Uses separate ONNX graphs for prefill (`vieneu_prefill.onnx`), incremental decoding (`vieneu_decode_step.onnx`), and the acoustic decoder (`vieneu_acoustic_cached.onnx`). [src/vieneu/_v3_turbo_engine/onnx_runtime_lite.py:108-115]()
*   **Codec**: Runs the MOSS decoder via `moss_audio_tokenizer_decode_full.onnx`. [src/vieneu/_v3_turbo_engine/onnx_runtime_lite.py:116-117]()

### VieNeuTTSv3Turbo (PyTorch GPU)
The standard GPU engine utilizes `torch.compile` to optimize the acoustic decoder's hot path.

*   **Acoustic Optimization**: The `cached_step` of the `AcousticDecoder` is compiled to reduce overhead during the 16-step autoregressive codebook generation. [src/vieneu/_v3_turbo_engine/inference_v3_turbo.py:80-97]()
*   **Precision**: Supports `bfloat16` on CUDA devices for faster inference and lower memory footprint. [src/vieneu/_v3_turbo_engine/hub_load_v3_turbo.py:10-16]()

**Sources:** [src/vieneu/v3turbo.py:22-105](), [src/vieneu/_v3_turbo_engine/onnx_runtime_lite.py:4-17](), [src/vieneu/_v3_turbo_engine/inference_v3_turbo.py:56-97]()

---

## Batched Serving Engine

For high-throughput requirements, the `V3TurboBatchEngine` implements static batching (up to 32 requests) for the v3 Turbo model.

### Batch Processing Logic
The engine advances $B$ sequences simultaneously through both the backbone and the acoustic decoder.

1.  **Prefill**: Processes all prompts in the batch to initialize KV caches. [src/vieneu/v3_turbo_serve/engine.py:102]()
2.  **Acoustic Loop**: Generates 16 codebooks for every sequence in the batch using `generate_frame_batched`. [src/vieneu/v3_turbo_serve/batched_acoustic.py:59-115]()
3.  **Backbone Step**: Feeds the generated codes back into the `BatchedBackbone` to predict the next frame. [src/vieneu/v3_turbo_serve/engine.py:124-128]()

### CUDA Graph Optimization
The engine supports `CudaGraphedFrame` to capture the acoustic step. This eliminates CPU-launch overhead for the many small kernels in the acoustic decoder, though it is incompatible with dynamic repetition penalties. [src/vieneu/v3_turbo_serve/engine.py:79-82]()

```mermaid
sequenceDiagram
    participant App as V3TurboBatchEngine
    participant BB as BatchedBackbone
    participant AC as generate_frame_batched
    participant Graph as CudaGraphedFrame

    App->>BB: prefill(List[Embeds])
    loop Max New Frames
        alt use_cudagraph=True
            App->>Graph: run(h)
        else Standard
            App->>AC: generate_frame_batched(h)
        end
        AC-->>App: (Codes, EOS_Flags)
        App->>BB: decode_step(Codes)
        Note over App: Check if all finished
    end
```

**Sources:** [src/vieneu/v3_turbo_serve/engine.py:25-137](), [src/vieneu/v3_turbo_serve/batched_acoustic.py:59-115]()

---

## Features and Configuration

### Emotion and Non-verbal Cues
v3 Turbo supports experimental inline cues like `[cười]` (laugh), `[thở dài]` (sigh), and `[hắng giọng]` (throat clearing). These are mapped to specific emotion tokens (`<|emotion_1|>` through `<|emotion_3|>`) during phonemization. [src/vieneu/_v3_turbo_engine/inference_v3_turbo.py:38-43]()

### Built-in Voices
Preset voices are defined in `voices_v3_turbo.json`. Each entry contains:
*   **reserved_id**: The speaker token ID (13-42).
*   **codes**: Pre-encoded MOSS reference frames for the speaker.

| Voice Name | Regional Accent | Type |
| :--- | :--- | :--- |
| Ngọc Lan | Northern (Bắc) | Default Female |
| Xuân Vĩnh | Southern (Nam) | Default Male |

**Sources:** [src/vieneu/v3turbo.py:86-105](), [src/vieneu/_v3_turbo_engine/inference_v3_turbo.py:107-110](), [examples/main_v3turbo.py:10-19]()

### Technical Parameters

| Parameter | Value | Description |
| :--- | :--- | :--- |
| **Sample Rate** | 48,000 Hz | High-fidelity output. |
| **Codebooks (n_vq)** | 16 | Residual Vector Quantization levels. |
| **Frame Rate** | 12.5 Hz | 1 frame = 80ms of audio. |
| **Backbone** | Qwen3 | Transformer-based semantic model. |
| **Codec** | MOSS-Audio-Tokenizer-Nano | 48 kHz neural audio codec. |

**Sources:** [src/vieneu/v3turbo.py:39](), [src/vieneu/_v3_turbo_engine/inference_v3_turbo.py:125](), [src/vieneu/_v3_turbo_engine/configuration_v3_turbo.py:8]()

---

# Page: Standard Engine (v2, GGUF/PyTorch)

# Standard Engine (v2, GGUF/PyTorch)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/vieneu/standard.py

</details>



## Purpose and Scope

The Standard Engine, implemented via the `VieNeuTTS` class in `src/vieneu/standard.py`, serves as the core inference engine for VieNeu-TTS v2 models. It provides a flexible backend supporting both full-precision PyTorch/Transformers models and quantized GGUF models via `llama-cpp-python`. This engine handles the high-level orchestration of text phonemization, backbone LLM inference (speech token generation), and codec decoding into waveforms. It is the primary engine for CPU-bound inference, LoRA adapter usage, and streaming audio generation.

**Sources:** [src/vieneu/standard.py:15-19](), [src/vieneu/standard.py:21-56]()

---

## Class Architecture and Initialization

The `VieNeuTTS` class inherits from `BaseVieneuTTS` and manages three primary components: a tokenizer, a backbone LLM, and an audio codec.

```mermaid
graph TD
    subgraph VieNeuTTS_Entity ["VieNeuTTS (standard.py)"]
        Init["__init__()"]
        BB["_load_backbone()"]
        CD["_load_codec()"]
        WM["_warmup_model()"]
        INF["infer() / infer_stream()"]
    end

    Init --> BB
    Init --> CD
    BB -->|"GGUF Path"| LlamaCPP["llama_cpp.Llama"]
    BB -->|"PyTorch Path"| Trans["transformers.AutoModelForCausalLM"]
    CD -->|"ONNX"| NeuOnnx["NeuCodecOnnx"]
    CD -->|"PyTorch"| NeuPy["NeuCodec"]
    INF --> BB
    INF --> CD
```
**Standard Engine Component Map**: Illustrates how `VieNeuTTS` orchestrates the backbone and codec entities based on configuration.

**Sources:** [src/vieneu/standard.py:15-56](), [src/vieneu/standard.py:95-142]()

### Backbone Selection Logic
The engine determines the model format during `_load_backbone` based on the `gguf_filename` parameter or the presence of "gguf" in the `backbone_repo` string:
- **GGUF Mode**: Sets `_is_quantized_model = True` and initializes `llama_cpp.Llama`. It forces `n_gpu_layers=-1` to offload all layers to GPU if a GPU device is specified, and enables `flash_attn` for supported hardware. [src/vieneu/standard.py:99-118]()
- **PyTorch Mode**: Initializes `transformers.AutoModelForCausalLM`. It configures the tokenizer with `padding_side = "left"` for batching compatibility. [src/vieneu/standard.py:119-133]()

### Performance Optimizations
- **Warmup**: The `_warmup_model` method executes a dummy inference (2-character text) upon initialization to initialize CUDA/XPU kernels and the KV cache. [src/vieneu/standard.py:58-71]()
- **torch.compile**: On Linux systems, if the `VIENEU_COMPILE` environment variable is set to `"1"`, the PyTorch backbone is optimized using `torch.compile(mode="reduce-overhead")`. [src/vieneu/standard.py:136-142]()

---

## Inference Methods

`VieNeuTTS` provides three primary interfaces for speech generation, all following the pattern of `Text + Reference -> Speech Tokens -> Waveform`.

### 1. Synchronous Inference (`infer`)
Processes a single string. It handles text normalization into chunks using `normalize_to_chunks` to manage the LLM's context window. [src/vieneu/standard.py:216-255]()

### 2. Batch Inference (`infer_batch`)
Optimized for processing multiple sentences simultaneously. It uses the tokenizer's batch encoding and the backbone's batch generation capabilities. [src/vieneu/standard.py:257-308]()

### 3. Streaming Inference (`infer_stream`)
Provides a generator yielding audio chunks. It uses a specialized internal method `_infer_stream_ggml` for GGUF models or a standard token-streaming loop for PyTorch. [src/vieneu/standard.py:310-344]()

```mermaid
sequenceDiagram
    participant User
    participant V as VieNeuTTS
    participant P as Phonemizer
    participant BB as Backbone (LLM)
    participant C as Codec

    User->>V: infer(text, ref_codes)
    V->>P: normalize_to_chunks(text)
    P-->>V: List[text_chunks]
    loop For each chunk
        V->>V: _format_prompt(chunk, ref_codes)
        V->>BB: generate(prompt_ids)
        BB-->>V: speech_tokens
        V->>C: decode(speech_tokens)
        C-->>V: audio_array
    end
    V-->>User: Final Audio
```
**Inference Data Flow**: The progression from raw text to phonemes, speech tokens, and finally audio.

**Sources:** [src/vieneu/standard.py:216-255](), [src/vieneu/standard.py:381-426]()

---

## LoRA Adapter Management

The Standard Engine supports dynamic loading and unloading of LoRA (Low-Rank Adaptation) adapters using the `PEFT` library. This is only available for PyTorch backends; GGUF models do not support LoRA injection at runtime.

- **Loading**: `load_lora_adapter` wraps the existing backbone in a `PeftModel`. It also refreshes the speaker voice list by calling `_load_voices` on the LoRA repository to discover adapter-specific presets. [src/vieneu/standard.py:146-173]()
- **Unloading**: `unload_lora_adapter` returns the backbone to its base state using `self.backbone.unload()` and reverts the voice list to the original base model's presets. [src/vieneu/standard.py:175-194]()

**Sources:** [src/vieneu/standard.py:146-194]()

---

## Streaming Mechanics: Overlap-Add

To prevent audible "clicks" or artifacts between streamed chunks, `VieNeuTTS` implements a streaming protocol using `streaming_frames_per_chunk` and `streaming_lookforward`.

### Streaming Constants
| Constant | Value | Role |
|----------|-------|------|
| `streaming_frames_per_chunk` | 25 | Number of codec frames to process per yield. |
| `streaming_lookforward` | 10 | Frames held back to ensure smooth transitions. |
| `streaming_overlap_frames` | 1 | Number of frames used for linear cross-fading. |

**Sources:** [src/vieneu/standard.py:33-38]()

### The `_infer_stream_ggml` Implementation
For GGUF models, the engine iterates through the `Llama` generator. It accumulates tokens until enough are present to form a codec chunk. It uses `_linear_overlap_add` from `utils.py` to blend the end of one chunk with the start of the next. [src/vieneu/standard.py:346-379]()

---

## Prompt Construction

The engine supports two prompt formats controlled by the `use_chat_format` flag.

- **Legacy Format**: A simple concatenation of reference text and target text phonemes.
- **Chat Format**: Used for `pnnbao-ump/VieNeu-TTS` (v2), wrapping the input in `<|im_start|>user` and `<|im_start|>assistant` tags. [src/vieneu/standard.py:46-47](), [src/vieneu/standard.py:381-426]()

The `_format_prompt` method injects:
1. Reference codes (as tokens).
2. Reference text phonemes.
3. Target text phonemes.
4. Emotion tags (e.g., `<|emotion_0|>`). [src/vieneu/standard.py:381-426]()

**Sources:** [src/vieneu/standard.py:381-426](), [src/vieneu/standard.py:46-50]()

---

# Page: Fast Engine (LMDeploy GPU)

# Fast Engine (LMDeploy GPU)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/vieneu/fast.py

</details>



The `FastVieNeuTTS` engine provides a high-performance GPU inference backend powered by [LMDeploy](https://github.com/InternLM/lmdeploy). It is designed for production environments requiring high throughput, low latency, and efficient memory management through features like KV cache quantization and prefix caching.

## Overview and Initialization

`FastVieNeuTTS` inherits from `BaseVieneuTTS` and wraps the LMDeploy `TurbomindEngine`. It targets NVIDIA GPUs and requires CUDA-compatible environments.

### Implementation Details
- **Backbone**: Uses LMDeploy's `pipeline` to load models in `bfloat16` precision by default [[src/vieneu/fast.py:77-84]]().
- **Codec Acceleration**: If Triton is available and enabled, the engine compiles the NeuCodec decoder into a Triton kernel for faster waveform reconstruction [[src/vieneu/fast.py:91-95]]().
- **Warmup**: Performs a dummy inference during initialization to initialize CUDA kernels and the KV cache [[src/vieneu/fast.py:97-105]]().

### Configuration Parameters
The constructor [[src/vieneu/fast.py:20-33]]() accepts several optimization flags:
- `memory_util`: Controls the fraction of GPU memory allocated for the KV cache (`cache_max_entry_count`) [[src/vieneu/fast.py:78]]().
- `tp`: Tensor Parallelism degree for multi-GPU setups [[src/vieneu/fast.py:79]]().
- `enable_prefix_caching`: Enables caching of common prompt prefixes (e.g., reference voice tokens) to reduce redundant computation [[src/vieneu/fast.py:80]]().
- `quant_policy`: Enables KV cache quantization (e.g., 4-bit or 8-bit) to save memory [[src/vieneu/fast.py:82]]().

**Sources:** [[src/vieneu/fast.py:15-62]](), [[src/vieneu/fast.py:77-90]]()

## Architecture and Data Flow

The diagram below illustrates how `FastVieNeuTTS` maps Natural Language requests to the LMDeploy-specific entities.

```mermaid
graph TD
    User["User Text/Voice"]
    FastTTS["FastVieNeuTTS (fast.py)"]
    
    subgraph "LMDeploy Space"
        Pipe["lmdeploy.pipeline"]
        TM["TurbomindEngineConfig"]
        GenConf["GenerationConfig"]
    end
    
    subgraph "Processing Space"
        Norm["normalize_to_chunks"]
        Codec["NeuCodec (with Triton)"]
    end

    User -->|infer| FastTTS
    FastTTS -->|config| TM
    FastTTS -->|generation_params| GenConf
    FastTTS -->|text_split| Norm
    Norm -->|prompts| Pipe
    Pipe -->|speech_tokens| Codec
    Codec -->|waveform| User
```

**Sources:** [[src/vieneu/fast.py:15-124]](), [[src/vieneu/fast.py:135-144]]()

## Inference Methods

### Single Inference (`infer`)
The `infer` method handles text normalization and automatically switches between single-chunk generation and batched processing if the text exceeds `max_chars` [[src/vieneu/fast.py:127-153]]().
1. **Voice Resolution**: Resolves reference audio/codes via `_resolve_ref_voice` [[src/vieneu/fast.py:129]]().
2. **Chunking**: Uses `normalize_to_chunks` to split text into manageable segments [[src/vieneu/fast.py:135]]().
3. **Execution**: If single chunk, calls the backbone directly. If multiple, delegates to `infer_batch` and joins results using `join_audio_chunks` [[src/vieneu/fast.py:143-149]]().

### Batch Inference (`infer_batch`)
Batching in LMDeploy is highly efficient. The engine processes a list of chunks in parallel using the underlying Turbomind engine [[src/vieneu/fast.py:155-177]]().
- It groups chunks into batches of `max_batch_size` [[src/vieneu/fast.py:180-184]]().
- Each batch is formatted into prompts and sent to the backbone [[src/vieneu/fast.py:188-190]]().
- Results are decoded back to waveforms and flattened into a single list [[src/vieneu/fast.py:192-196]]().

### Streaming Inference (`infer_stream`)
Streaming provides low-latency audio by yielding chunks as they are generated.
- **Windowed Processing**: Uses `streaming_frames_per_chunk` (default 50) to determine when to yield a segment [[src/vieneu/fast.py:42]]().
- **Overlap-Add**: Implements `_linear_overlap_add` to ensure smooth transitions between yielded audio segments [[src/vieneu/fast.py:9]]().
- **Token Accumulation**: The engine collects tokens from the LMDeploy generator until the lookahead threshold is met [[src/vieneu/fast.py:218-235]]().

**Sources:** [[src/vieneu/fast.py:127-240]]()

## Optimization and Memory Management

### Triton Codec Compilation
When `enable_triton=True`, the engine calls `_compile_codec_with_triton` [[src/vieneu/fast.py:95]](). This optimizes the NeuCodec `decode_code` function, significantly reducing the overhead of converting speech tokens to waveforms on the GPU.

### Memory Management
The engine explicitly manages GPU memory to prevent fragmentation and OOM (Out of Memory) errors:
- **`close()` method**: Shuts down the LMDeploy pipeline, deletes the backbone/codec objects, and triggers `torch.cuda.empty_cache()` and Python garbage collection [[src/vieneu/fast.py:265-273]]().
- **`get_optimization_stats()`**: Returns a dictionary containing the status of Triton acceleration and the specific hardware device being used [[src/vieneu/fast.py:255-263]]().

```mermaid
sequenceDiagram
    participant App as Application
    participant Fast as FastVieNeuTTS
    participant LM as LMDeploy Pipeline
    participant GPU as CUDA Memory

    App->>Fast: infer(text)
    Fast->>LM: pipeline([prompt])
    LM->>GPU: Allocate KV Cache
    GPU-->>LM: Tokens Generated
    LM-->>Fast: response.text
    Fast->>Fast: _decode(speech_tokens)
    Fast-->>App: waveform
    
    Note over App, GPU: On Application Shutdown
    App->>Fast: close()
    Fast->>LM: __del__()
    Fast->>GPU: torch.cuda.empty_cache()
    GPU-->>Fast: Memory Freed
```

**Sources:** [[src/vieneu/fast.py:91-95]](), [[src/vieneu/fast.py:255-273]](), [[src/vieneu/utils.py:9]]()

## Error Handling: bfloat16 Support
The engine includes specific error handling for older GPUs (e.g., NVIDIA T4, RTX 20-series) that do not natively support `bfloat16` [[src/vieneu/fast.py:112-114]](). If `extract_speech_ids` fails to find valid tokens, the engine raises a `ValueError` suggesting the user switch to the 0.3B model or disable LMDeploy optimizations.

**Sources:** [[src/vieneu/fast.py:107-115]]()

---

# Page: Turbo Engine (v2 Turbo, GGUF/LMDeploy)

# Turbo Engine (v2 Turbo, GGUF/LMDeploy)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/vieneu/turbo.py

</details>



The Turbo Engine represents the second generation (v2) of the VieNeu-TTS architecture, optimized for low-latency inference on both CPU and GPU. It utilizes an ONNX-based speaker encoder and decoder pipeline combined with a quantized LLM backbone. This engine supports two primary execution paths: **GGUF** (via `llama-cpp-python`) for CPU-heavy environments and **LMDeploy** (TurbomindEngine) for high-performance NVIDIA GPU acceleration.

## Core Architecture

The Turbo engine is implemented through a hierarchy of classes in `src/vieneu/turbo.py`. The `BaseTurboVieNeuTTS` class provides shared logic for ONNX session management and prompt formatting, while specialized subclasses handle the specific LLM backends.

### System Entity Map

The following diagram maps the high-level system components to their specific code implementations and file locations.

**Turbo Engine Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Speaker Encoder"]
        B["LLM Backbone"]
        C["Neural Decoder"]
        D["Inference Interface"]
    end

    subgraph "Code Entity Space"
        A1["encoder_sess (ONNX)"]
        B1["llama_cpp.Llama (GGUF)"]
        B2["lmdeploy.pipeline (TurboMind)"]
        C1["decoder_sess (ONNX)"]
        D1["TurboVieNeuTTS.infer()"]
        D2["TurboGPUVieNeuTTS.infer()"]
    end

    A --- A1
    B --- B1
    B --- B2
    C --- C1
    D --- D1
    D --- D2

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
    style B2 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
```
**Sources:** [src/vieneu/turbo.py:16-23](), [src/vieneu/turbo.py:117-135](), [src/vieneu/turbo.py:228-245]()

## Class Hierarchy and Initialization

The engine is built on an abstract base that enforces ONNX-first processing for auxiliary models (encoder/decoder) to ensure cross-platform compatibility.

| Class | Purpose | Backend |
| :--- | :--- | :--- |
| `BaseTurboVieNeuTTS` | Abstract base for Turbo variants. Manages ONNX sessions. | N/A |
| `TurboVieNeuTTS` | CPU-optimized engine using GGUF format. | `llama-cpp-python` |
| `TurboGPUVieNeuTTS` | GPU-optimized engine with fallback logic. | `lmdeploy` or `transformers` |

### Speaker Encoding (128-dim)
Unlike the standard v2 engine which may use larger embeddings, the Turbo engine utilizes a specific ONNX speaker encoder that produces **128-dimensional embeddings** [src/vieneu/turbo.py:76-78](). This embedding is passed directly to the ONNX decoder session during the `_decode` phase [src/vieneu/turbo.py:104-107]().

**Sources:** [src/vieneu/turbo.py:16-115](), [src/vieneu/turbo.py:117-129](), [src/vieneu/turbo.py:228-235]()

## Data Flow: Text to Waveform

The inference pipeline follows a strict sequence of text normalization, token generation, and neural decoding.

**Turbo Inference Data Flow**
```mermaid
sequenceDiagram
    participant U as User/SDK
    participant P as phonemize_to_chunks
    participant B as LLM Backbone (GGUF/LMDeploy)
    participant D as ONNX Decoder
    
    U->>P: Input Text (VN/EN)
    P->>P: Normalize & Phonemize
    P->>U: Phoneme Chunks
    U->>B: _format_turbo_prompt(phonemes)
    Note over B: Template: <|speaker_16|><|TEXT_...
    B->>B: Generate Speech Tokens
    B->>D: _decode(tokens, voice_embedding)
    D->>U: Float32 Waveform
```
**Sources:** [src/vieneu/turbo.py:62-67](), [src/vieneu/turbo.py:97-114](), [src/vieneu/turbo.py:8-9]()

### Prompt Template
The Turbo engine uses a specific prompt template designed to trigger the speech generation mode of the v2 Turbo models. It injects a hardcoded speaker token `<|speaker_16|>` followed by phoneme delimiters [src/vieneu/turbo.py:62-67]():

```text
<|speaker_16|><|TEXT_PROMPT_START|>{phonemes}<|TEXT_PROMPT_END|><|SPEECH_GENERATION_START|>
```

## Backend Implementations

### 1. LMDeploy (TurboGPUVieNeuTTS)
When `backend="lmdeploy"` is requested, the engine initializes a `TurbomindEngineConfig`. Key optimizations include:
* **Prefix Caching:** Enabled by default to speed up multi-turn or repetitive generation [src/vieneu/turbo.py:153-153]().
* **Quantization:** Supports `quant_policy` for KV cache quantization [src/vieneu/turbo.py:155-155]().
* **Tensor Parallelism:** Configurable via the `tp` parameter for multi-GPU setups [src/vieneu/turbo.py:152-152]().

If LMDeploy is unavailable or the device is not CUDA, the engine automatically falls back to the `standard` Transformers-based backend [src/vieneu/turbo.py:143-145]().

### 2. GGUF (TurboVieNeuTTS)
The CPU implementation utilizes `llama-cpp-python` to load GGUF quantized models.
* **Quantization Levels:** Typically used with Q4_K_M or Q8_0 GGUF files.
* **Context Handling:** Manages the context window and token generation through the `llama_cpp.Llama` interface [src/vieneu/turbo.py:255-265]().

**Sources:** [src/vieneu/turbo.py:142-167](), [src/vieneu/turbo.py:247-265]()

## Key Interfaces

### Inference Methods
All Turbo variants implement the standard `BaseVieneuTTS` interface:

*   **`infer`**: Synchronous generation of full audio for a given text [src/vieneu/turbo.py:183-183]().
*   **`infer_batch`**: Processes multiple text inputs. It uses `phonemize_batch` for efficiency and iterates through chunks [src/vieneu/turbo.py:202-210]().
*   **`infer_stream`**: Provides a generator yielding audio chunks. It utilizes `split_into_chunks_v2` to manage text segments [src/vieneu/turbo.py:212-226]().

### Voice Cloning
The `encode_reference` method allows for zero-shot voice cloning by processing a reference audio file (3-5 seconds) through the ONNX speaker encoder [src/vieneu/turbo.py:80-95]().
1.  Audio is resampled to 24kHz using `librosa` [src/vieneu/turbo.py:86-86]().
2.  The waveform is passed to `encoder_sess` [src/vieneu/turbo.py:93-94]().
3.  The resulting 128-dim embedding is used as the `voice_embedding` for the decoder [src/vieneu/turbo.py:106-107]().

**Sources:** [src/vieneu/turbo.py:80-115](), [src/vieneu/turbo.py:183-226]()

---

# Page: Remote Engine and Server

# Remote Engine and Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docker/Dockerfile.serve
- docker/docker-compose.yml
- examples/main_remote.py
- src/vieneu/remote.py
- src/vieneu/serve.py

</details>



The Remote Engine and Server components enable a client-server architecture for VieNeu-TTS. This setup allows for lightweight clients (CPU-only or mobile) to offload the heavy LLM backbone inference to a powerful remote GPU server while maintaining local control over audio encoding/decoding via the `RemoteVieNeuTTS` client.

## Remote Engine (`RemoteVieNeuTTS`)

The `RemoteVieNeuTTS` class, defined in `src/vieneu/remote.py`, acts as an OpenAI-compatible client. It implements the `BaseVieneuTTS` interface, allowing it to be used interchangeably with local engines while communicating with an LMDeploy-backed API server [src/vieneu/remote.py:15-18]().

### Key Features
- **Lightweight Initialization**: Unlike local engines, it does not load the 0.3B/0.5B LLM backbone. It only initializes the `NeuCodec` (or `DistillNeuCodec`) for local audio processing [src/vieneu/remote.py:48-49]().
- **Synchronous and Async Inference**: Supports standard `infer` [src/vieneu/remote.py:52-52](), `infer_async` [src/vieneu/remote.py:168-168](), and high-throughput `infer_batch_async` [src/vieneu/remote.py:214-214]().
- **Streaming Support**: Implements `infer_stream` using Server-Sent Events (SSE) parsing to yield audio chunks in real-time [src/vieneu/remote.py:100-107]().
- **Concurrency Control**: Uses `asyncio.Semaphore` to limit the number of simultaneous requests to the remote server [src/vieneu/remote.py:214-220]().

### Remote Inference Data Flow
The following diagram illustrates how a request travels from the client to the remote server and back.

**Diagram: Remote Inference Sequence**
```mermaid
sequenceDiagram
    participant User
    participant RemoteClient [RemoteVieNeuTTS]
    participant Codec [NeuCodec]
    participant Server [LMDeploy API Server]

    User->>RemoteClient: infer(text, ref_audio)
    RemoteClient->>Codec: encode_reference(ref_audio)
    Codec-->>RemoteClient: return ref_codes
    RemoteClient->>RemoteClient: _format_prompt(ref_codes, text)
    RemoteClient->>Server: POST /v1/chat/completions (JSON Payload)
    Note over Server: LMDeploy Inference
    Server-->>RemoteClient: return SSE stream or JSON response
    RemoteClient->>Codec: _decode(output_str)
    Codec-->>RemoteClient: return waveform (np.ndarray)
    RemoteClient->>User: return audio
```
Sources: [src/vieneu/remote.py:52-87](), [src/vieneu/remote.py:100-124](), [src/vieneu/remote.py:168-208]()

---

## Remote Server (`serve.py`)

The server component is managed by `src/vieneu/serve.py`, which provides the `vieneu-serve` CLI. It wraps `lmdeploy serve api_server` to launch a production-ready TTS API [src/vieneu/serve.py:33-41]().

### Configuration Parameters
The server can be configured via CLI arguments or environment variables:
- `--model`: HuggingFace model ID or local path (Default: `pnnbao-ump/VieNeu-TTS-v2`) [src/vieneu/serve.py:95-95]().
- `--tp`: Tensor Parallelism size for multi-GPU setups [src/vieneu/serve.py:98-98]().
- `--memory-util`: GPU memory utilization fraction (Default: 0.3) [src/vieneu/serve.py:99-99]().
- `--quant-policy`: KV cache quantization (0, 4, or 8 bits) [src/vieneu/serve.py:100-100]().
- `--tunnel`: Optional flag to expose the server to the public internet using `bore` [src/vieneu/serve.py:101-101]().

### Public Access with Bore
If the `--tunnel` flag is provided, the server attempts to launch a `bore` subprocess. `bore` creates a TCP tunnel to `bore.pub`, providing a public URL for the local API port [src/vieneu/serve.py:58-71]().

**Diagram: Server Infrastructure and Code Entities**
```mermaid
graph TD
    subgraph "Server Environment"
        CLI["serve.py (main)"] --> Runner["run_server()"]
        Runner --> LMDeploy["lmdeploy serve api_server"]
        Runner --> Tunnel["bore local (Optional)"]
    end

    subgraph "Client SDK"
        VFactory["Vieneu(mode='remote')"] --> RClient["RemoteVieNeuTTS"]
    end

    RClient -- "HTTP POST /v1/chat/completions" --> LMDeploy
    Tunnel -- "Exposes" --> LMDeploy
```
Sources: [src/vieneu/serve.py:26-49](), [src/vieneu/serve.py:58-71](), [src/vieneu/remote.py:22-30]()

---

## Implementation Details

### SSE Streaming Parsing
In `_infer_stream_chunk`, the client processes chunks of tokens from the server's response stream. It maintains a `token_cache` and triggers the local `_decode` method once enough tokens (defined by `streaming_frames_per_chunk`) have been accumulated [src/vieneu/remote.py:128-150]().

### Batch Processing
The `infer_batch_async` method allows for efficient processing of multiple text inputs:
1. It uses `normalize_to_chunks` to split long texts into manageable segments [src/vieneu/remote.py:225-225]().
2. It wraps each chunk in an `infer_async` coroutine [src/vieneu/remote.py:231-231]().
3. It utilizes an `asyncio.Semaphore` to prevent overwhelming the remote server with too many concurrent HTTP connections [src/vieneu/remote.py:214-220]().
4. It finally joins the resulting audio segments using `join_audio_chunks` [src/vieneu/remote.py:236-236]().

### Docker Deployment
The `docker/Dockerfile.serve` is optimized for deploying the remote server. It:
- Uses `nvidia/cuda:12.8.0-runtime-ubuntu24.04` as the base image [docker/Dockerfile.serve:1-1]().
- Installs `bore` for optional tunneling [docker/Dockerfile.serve:23-23]().
- Uses `uv` to manage a deterministic environment with the `gpu` dependency group [docker/Dockerfile.serve:34-40]().
- Sets `src/vieneu/serve.py` as the entry point [docker/Dockerfile.serve:46-46]().

Sources: [src/vieneu/remote.py:128-150](), [src/vieneu/remote.py:214-236](), [docker/Dockerfile.serve:1-49]()

---

## Usage Example

### Launching the Server
```bash
# Launch with default model and public tunnel
vieneu-serve --model pnnbao-ump/VieNeu-TTS-v2 --tunnel
```
Sources: [src/vieneu/serve.py:93-115]()

### Connecting with the SDK
```python
from vieneu import Vieneu

# Initialize remote client
tts = Vieneu(
    mode='remote', 
    api_base='http://your-server-ip:23333/v1',
    model_name='pnnbao-ump/VieNeu-TTS-v2'
)

# Remote inference
audio = tts.infer("Chào bạn, đây là chế độ remote.")
tts.save(audio, "remote_output.wav")
```
Sources: [examples/main_remote.py:29-35](), [examples/main_remote.py:76-84]()

---

# Page: XPU Engine (Intel Arc GPU)

# XPU Engine (Intel Arc GPU)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- apps/gradio_xpu.py
- requirements_xpu.txt
- run_xpu.bat
- setup_xpu_uv.bat
- src/vieneu/core_xpu.py
- src/vieneu/utils.py

</details>



The XPU Engine provides dedicated support for Intel Arc GPUs through the native PyTorch `torch.xpu` backend. It implements specialized loading strategies for `bfloat16` precision and optimized inference paths for Intel hardware.

## Overview

The XPU implementation is centered around the `XPUVieNeuTTS` class, which extends the standard engine to handle Intel-specific device initialization and memory management. This engine is designed for users on Windows or Linux with Intel discrete or integrated graphics that support Intel Extension for PyTorch (IPEX).

### Key Features
*   **Native XPU Support**: Uses `torch.xpu` for both backbone LLM and codec operations [src/vieneu/core_xpu.py:15-19]().
*   **BFloat16 Optimization**: Backbones are loaded in `bfloat16` to leverage Intel Arc's hardware acceleration [src/vieneu/core_xpu.py:58-63]().
*   **Forced Device Validation**: Strict checks ensure that models are pinned to XPU, preventing accidental CPU fallbacks [src/vieneu/core_xpu.py:29-34]().
*   **Specialized Web UI**: A dedicated Gradio interface (`gradio_xpu.py`) handles Intel-specific DLL paths and environment requirements [apps/gradio_xpu.py:5-11]().

Sources: [src/vieneu/core_xpu.py:1-65](), [apps/gradio_xpu.py:1-11]()

---

## Technical Implementation

### XPUVieNeuTTS Architecture
`XPUVieNeuTTS` inherits from `VieNeuTTS` but overrides the model loading and inference methods to utilize XPU-specific features like `torch.autocast`.

#### Logic Flow: Model Initialization
The initialization process enforces the `xpu` device and verifies hardware availability before loading heavy weights into memory.

```mermaid
graph TD
    A["XPUVieNeuTTS.__init__"] --> B["Force backbone_device='xpu'"]
    B --> C["Force codec_device='xpu'"]
    C --> D["_load_backbone"]
    D --> E{"torch.xpu.is_available()?"}
    E -- "No" --> F["Raise RuntimeError"]
    E -- "Yes" --> G["Load AutoModelForCausalLM (dtype=bfloat16)"]
    G --> H["Move to 'xpu' device"]
    H --> I["_load_codec"]
    I --> J["Load NeuCodec/DistillNeuCodec"]
    J --> K["Move to 'xpu' (dtype=float32)"]
```
Sources: [src/vieneu/core_xpu.py:21-86]()

### Inference and Memory Management
Inference on XPU utilizes `torch.autocast` to maintain performance while ensuring numerical stability. Because XPU memory management can differ from CUDA, the engine explicitly synchronizes and clears the cache after generation.

| Feature | Implementation Detail | Code Reference |
| :--- | :--- | :--- |
| **Precision** | `torch.autocast(device_type="xpu", dtype=torch.bfloat16)` | [src/vieneu/core_xpu.py:97]() |
| **Generation** | `self.backbone.generate` with `use_cache=True` | [src/vieneu/core_xpu.py:98-107]() |
| **Sync** | `torch.xpu.synchronize()` after generation | [src/vieneu/core_xpu.py:115]() |
| **Cleanup** | `torch.xpu.empty_cache()` in `close()` and `_infer_torch` | [src/vieneu/core_xpu.py:116, 135-136]() |

Sources: [src/vieneu/core_xpu.py:90-138]()

---

## Web Interface: `gradio_xpu.py`

The XPU variant of the web UI includes specific logic for Windows environments to locate Intel DLLs within the Python environment's `Library\bin` directory [apps/gradio_xpu.py:5-11]().

### Automatic Fallback
If the script is launched on a system without a detected Intel GPU, it automatically redirects the user to the standard `gradio_main.py` to attempt CPU or CUDA execution [apps/gradio_xpu.py:46-52]().

### UI Integration
The UI reports the specific backend as "🚀 Intel XPU (BFloat16 native)" and identifies if the codec is running on CPU (for ONNX) or XPU (for PyTorch) [apps/gradio_xpu.py:99-109]().

Sources: [apps/gradio_xpu.py:5-52, 90-110]()

---

## Installation and Setup

XPU support requires a specific environment setup using the `uv` package manager and specialized Windows batch scripts.

### Dependency Management
*   **`requirements_xpu.txt`**: Contains the full dependency tree, including `intel-extension-for-pytorch` (IPEX) requirements and specific versions of `torch` [requirements_xpu.txt:1-162]().
*   **`.xpu_venv`**: The default virtual environment name used for Intel GPU setups to avoid conflicts with standard CUDA environments [.gitignore:12]().

### Setup Process
The `setup_xpu_uv.bat` script automates the installation of the PyTorch Nightly XPU wheels:
1.  Creates a Python 3.12 environment via `uv venv` [setup_xpu_uv.bat:29-30]().
2.  Installs base requirements [setup_xpu_uv.bat:35]().
3.  Uninstalls standard torch versions to prevent conflicts [setup_xpu_uv.bat:38]().
4.  Installs PyTorch Nightly from the Intel XPU index: `https://download.pytorch.org/whl/nightly/xpu` [setup_xpu_uv.bat:41-43]().
5.  Runs a verification check to confirm `torch.xpu.is_available()` [setup_xpu_uv.bat:50-61]().

### Execution
To run the XPU-optimized UI, users use `run_xpu.bat`, which targets the specific `.xpu_venv` and launches `apps/gradio_xpu.py` [run_xpu.bat:1-3]().

Sources: [setup_xpu_uv.bat:1-65](), [run_xpu.bat:1-5](), [requirements_xpu.txt:1-162]()

---

## Data Flow: Speech Synthesis on XPU

The following diagram illustrates the path from text input to audio waveform within the XPU-specific entities.

```mermaid
sequenceDiagram
    participant UI as "gradio_xpu.py"
    participant Core as "XPUVieNeuTTS"
    participant XPU as "Intel GPU (torch.xpu)"
    
    UI->>Core: infer_batch(texts, voice)
    Core->>Core: _resolve_ref_voice()
    Core->>Core: phonemize_batch()
    Core->>Core: _apply_chat_template()
    
    Note over Core, XPU: Begin Generation
    Core->>XPU: Move input_ids to "xpu"
    Core->>XPU: backbone.generate (autocast bfloat16)
    XPU-->>Core: output_tokens
    
    Note over Core, XPU: Audio Decoding
    Core->>XPU: codec.decode_code (float32)
    XPU-->>Core: waveform
    
    Core->>XPU: torch.xpu.empty_cache()
    Core-->>UI: list[np.ndarray]
```
Sources: [src/vieneu/core_xpu.py:140-185](), [apps/gradio_xpu.py:189-200]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/gradio_main.py
- apps/ui_constants.py
- apps/ui_utils.py
- apps/web_stream.py
- client/client.html
- src/vieneu/assets/voices_v3_turbo.json
- src/vieneu_utils/url_extract.py

</details>



VieNeu-TTS provides three primary interfaces designed for different technical needs: an interactive **Gradio Web UI** for experimentation and multi-speaker conversation, a **Streaming Web Server** for real-time GGUF inference on CPUs, and a **Python SDK** for programmatic integration.

For detailed documentation on each interface, see the child pages:
- [Gradio Web UI](#5.1) — Interactive features, voice cloning, and multi-speaker conversation mode.
- [Streaming Web Server](#5.2) — FastAPI-based SSE streaming for GGUF models.
- [Python SDK Usage](#5.3) — Programmatic usage via the `Vieneu` factory.

## Interface Overview

| Interface | Primary File | Backend Target | Primary Use Case |
| :--- | :--- | :--- | :--- |
| **Gradio Web UI** | `apps/gradio_main.py` | GPU / CPU / XPU | Interactive testing, voice cloning, podcasting. |
| **Streaming Server** | `apps/web_stream.py` | GGUF (CPU) | Real-time web applications, low-latency CPU inference. |
| **Python SDK** | `src/vieneu/factory.py` | All Backends | Programmatic integration, batch scripts, automation. |

**Sources:** [apps/gradio_main.py:12-46](), [apps/web_stream.py:17-37](), [src/vieneu/factory.py:7-12]()

## Interface Architecture

The following diagram bridges the **Natural Language Space** (User Inputs) to the **Code Entity Space** (Classes and Functions) across the three interfaces.

```mermaid
graph TB
    subgraph "User Interaction Space"
        WebUI["Gradio Web UI<br/>(apps/gradio_main.py)"]
        StreamServer["FastAPI Stream Server<br/>(apps/web_stream.py)"]
        SDK["Python SDK<br/>(Vieneu Factory)"]
    end

    subgraph "Interface Logic (Code Entities)"
        SynthesizeSpeech["synthesize_speech()<br/>(gradio_main.py)"]
        SynthesizeConv["synthesize_conversation()<br/>(gradio_main.py)"]
        AudioGen["audio_generator()<br/>(web_stream.py)"]
        SDKInfer["Vieneu.infer()<br/>(factory.py)"]
    end

    subgraph "Core Backend (Code Entities)"
        V3Turbo["V3TurboVieNeuTTS<br/>(v3_turbo.py)"]
        Standard["VieNeuTTS<br/>(standard.py)"]
        Fast["FastVieNeuTTS<br/>(fast.py)"]
        GGUF["GGUF Inference<br/>(standard.py)"]
    end

    WebUI --> SynthesizeSpeech
    WebUI --> SynthesizeConv
    StreamServer --> AudioGen
    SDK --> SDKInfer

    SynthesizeSpeech --> V3Turbo
    SynthesizeSpeech --> Fast
    AudioGen --> GGUF
    SDKInfer --> Standard
    SDKInfer --> V3Turbo
```

**Sources:** [apps/gradio_main.py:122-132](), [apps/web_stream.py:187-209](), [src/vieneu/factory.py:15-88]()

## Gradio Web UI

The Gradio interface serves as the primary tool for end-users and researchers. It provides a unified dashboard to switch between model generations (v1, v2, v3 Turbo) and execution devices (CPU, CUDA, MPS, XPU) [apps/gradio_main.py:67-92]().

Key capabilities include:
- **Voice Cloning**: Instant cloning from 3-5s audio samples [apps/ui_utils.py:122-134]().
- **Conversation Mode**: Script-based multi-speaker synthesis for podcast or dialogue generation [apps/gradio_main.py:128-129]().
- **Emotion Support**: Experimental support for emotion tags like `[cười]` or `[thở dài]` in v3 Turbo [apps/gradio_main.py:72-76]().
- **Dynamic Optimization**: Toggle for LMDeploy (GPU) or ONNX (CPU) acceleration [apps/gradio_main.py:191-200]().

For details, see [Gradio Web UI](#5.1).

**Sources:** [apps/gradio_main.py:72-111](), [apps/ui_utils.py:122-134]()

## Streaming Web Server

The streaming server is a lightweight FastAPI application optimized for GGUF models running on consumer CPUs [apps/web_stream.py:17-37](). It utilizes Server-Sent Events (SSE) to deliver audio chunks as they are generated.

Key components:
- **GGUF Selection**: Pre-configured support for Q4 and Q8 quantized models [apps/web_stream.py:17-33]().
- **HTML Client**: A standalone `client.html` providing a modern interface for URL text extraction and real-time playback [client/client.html:1-120]().
- **URL Extraction**: Integrated `extract_text_from_url` utility to pull content from news articles for synthesis [src/vieneu_utils/url_extract.py:8-59]().

For details, see [Streaming Web Server](#5.2).

**Sources:** [apps/web_stream.py:6-13](), [apps/web_stream.py:187-209](), [src/vieneu_utils/url_extract.py:8-59]()

## Python SDK

The SDK is the programmatic foundation of the project, exposed via the `Vieneu` factory function. It allows developers to integrate VieNeu-TTS into their own applications with minimal boilerplate.

```mermaid
graph LR
    subgraph "SDK Methods (factory.py)"
        Infer["infer()<br/>Full Audio"]
        InferStream["infer_stream()<br/>Generator"]
        InferBatch["infer_batch()<br/>Parallel"]
        VoiceOps["list_preset_voices()<br/>get_preset_voice()"]
    end

    subgraph "Usage Patterns"
        Script["Simple Scripts"]
        App["Custom Apps"]
        Worker["Background Workers"]
    end

    Script --> Infer
    App --> InferStream
    Worker --> InferBatch
```

**Sources:** [src/vieneu/factory.py:15-88](), [apps/web_stream.py:151-183]()

Key SDK features:
- **Unified API**: Identical method signatures regardless of whether the backend is ONNX, PyTorch, GGUF, or Remote API [src/vieneu/factory.py:15-88]().
- **Voice Management**: APIs for resolving preset voices from `voices.json` or `voices_v3_turbo.json` [src/vieneu/assets/voices_v3_turbo.json:1-16]().
- **Batch Processing**: Native support for processing multiple sentences in parallel on GPU backends.

For details, see [Python SDK Usage](#5.3).

**Sources:** [src/vieneu/factory.py:15-88](), [src/vieneu/assets/voices_v3_turbo.json:1-16]()

---

# Page: Gradio Web UI

# Gradio Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/__init__.py
- apps/gradio_main.py
- apps/ui_constants.py
- apps/ui_utils.py
- examples/__init__.py
- src/vieneu/assets/voices_v3_turbo.json

</details>



The Gradio Web UI provides an interactive browser-based interface for Vietnamese text-to-speech synthesis, instant voice cloning, and multi-speaker conversation modeling. This page documents the implementation of `apps/gradio_main.py`, which serves as the primary user interface for VieNeu-TTS, supporting model selection (v1/v2/v3 Turbo), emotion cues, and optimized inference backends.

---

## Architecture Overview

The Gradio application implements a stateful web interface that manages the model lifecycle, configuration, and audio generation workflows. It bridges the high-level UI components to the underlying `Vieneu` factory and specialized TTS engines.

### System Flow: Text to Audio

The following diagram maps UI interactions to internal code entities and data flow.

**Diagram: UI to Engine Mapping**
```mermaid
graph TB
    subgraph "Gradio UI (apps/gradio_main.py)"
        Input["text_input (Textbox)"]
        VoiceTab["tabs (Tabs)"]
        GenBtn["btn_generate (Button)"]
        ConvScript["script_input (Textbox)"]
    end
    
    subgraph "State Management"
        TTS_Instance["tts (Global Variable)"]
        StopEvent["_STOP_EVENT (threading.Event)"]
    end
    
    subgraph "Core Synthesis Logic"
        SynthSpeech["synthesize_speech()"]
        SynthConv["synthesize_conversation()"]
        ExtractSpk["extract_speakers_from_script()"]
    end
    
    subgraph "Vieneu SDK Interface"
        VieneuFactory["Vieneu() Factory"]
        BaseTTS["BaseVieneuTTS (Abstract)"]
    end

    Input --> SynthSpeech
    VoiceTab --> SynthSpeech
    GenBtn --> SynthSpeech
    ConvScript --> ExtractSpk
    ExtractSpk --> SynthConv
    
    SynthSpeech --> TTS_Instance
    SynthConv --> TTS_Instance
    
    TTS_Instance -- "Load via" --> VieneuFactory
    VieneuFactory -- "Implements" --> BaseTTS
    
    StopEvent -- "Interrupts" --> SynthSpeech
    StopEvent -- "Interrupts" --> SynthConv
```
**Sources:** [apps/gradio_main.py:121-132](), [apps/gradio_main.py:464-620](), [apps/gradio_main.py:657-789]()

---

## Model Loading Lifecycle

The application uses a factory pattern to load models based on user selection in the UI.

### The `load_model` Factory
The `load_model` function [apps/gradio_main.py:228-392]() manages the transition between different model versions (v1, v2, v3 Turbo) and backends (Standard, LMDeploy, ONNX).

1.  **Cleanup**: Before loading, it calls `cleanup_gpu_memory()` [apps/ui_utils.py:96-109]() and deletes the existing `tts` instance to free VRAM.
2.  **Initialization**: It calls the `Vieneu()` factory with specific parameters:
    *   `v3turbo`: Loads `V3TurboVieNeuTTS`.
    *   `force_lmdeploy`: Loads `FastVieNeuTTS`.
    *   `Standard`: Loads `VieNeuTTS`.
3.  **Optimization**: If `use_lmdeploy` is active, it enables Triton JIT and prefix caching [apps/gradio_main.py:276-292]().
4.  **Voice Caching**: For v3 Turbo, it pre-loads voices from `src/vieneu/assets/voices_v3_turbo.json` [src/vieneu/assets/voices_v3_turbo.json:1-16]().

**Sources:** [apps/gradio_main.py:228-392](), [apps/ui_utils.py:96-109]()

---

## Synthesis Modes

### Single-Speaker Synthesis (`synthesize_speech`)
This function handles the standard TTS workflow. It supports two voice modes:
*   **Preset Mode**: Uses built-in voices. For v3 Turbo, these use `reserved_id` speaker tokens (IDs 13-42) for maximum stability [src/vieneu/assets/voices_v3_turbo.json:13-18]().
*   **Custom Mode**: Enables zero-shot cloning by encoding user-uploaded audio.

**Data Flow in `synthesize_speech`:**
1.  **Stop Check**: Checks `_STOP_EVENT.is_set()` to allow user cancellation [apps/gradio_main.py:469]().
2.  **Text Chunking**: Uses `normalize_to_chunks_v3` for v3 models to preserve emotion tags like `[cười]` [apps/gradio_main.py:488-490]().
3.  **Inference**: Calls `tts.infer()` or `tts.infer_batch()` [apps/gradio_main.py:539-556]().
4.  **Post-processing**: Concatenates audio chunks with silence padding via `join_audio_chunks` [apps/gradio_main.py:575-580]().

**Sources:** [apps/gradio_main.py:464-620](), [apps/gradio_main.py:23-26]()

### Multi-Speaker Conversation (`synthesize_conversation`)
This mode simulates a podcast or dialogue. It relies on `extract_speakers_from_script` to parse text formatted as `Speaker: Text`.

**Diagram: Conversation Synthesis Pipeline**
```mermaid
sequenceDiagram
    participant UI as Gradio Script Box
    participant Parser as extract_speakers_from_script()
    participant Synth as synthesize_conversation()
    participant Engine as V3TurboVieNeuTTS / VieNeuTTS
    
    UI->>Parser: "Nam: Chào bạn. \n Lan: Chào Nam."
    Parser->>Synth: List of (Speaker, Text)
    
    loop For each Line
        Synth->>Engine: infer(text, speaker_cfg)
        Engine-->>Synth: audio_chunk
        Synth->>Synth: Append to Buffer
    end
    
    Synth-->>UI: Final Concatenated Audio
```
**Sources:** [apps/gradio_main.py:657-789](), [apps/gradio_main.py:623-655]()

---

## UI Constants and Utilities

The interface's visual identity and helper logic are separated into dedicated modules.

### UI Theming (`ui_constants.py`)
*   **Theme**: Uses `gr.themes.Soft` with an `indigo`/`cyan` color palette [apps/ui_constants.py:3-11]().
*   **CSS**: Defines custom classes for the header (`.header-box`), gradient text (`.gradient-text`), and status indicators [apps/ui_constants.py:13-142]().
*   **Default Texts**: Provides sample Vietnamese text for different model versions, including emotion-tagged text for v3 [apps/ui_constants.py:148-157]().

### UI Utilities (`ui_utils.py`)
*   **`wrap_with_estimate`**: A decorator that wraps synthesis functions to calculate and display "Time Remaining" based on processed chunks [apps/ui_utils.py:63-94]().
*   **`cleanup_gpu_memory`**: Forcefully clears CUDA, MPS, and XPU caches and triggers Python garbage collection [apps/ui_utils.py:96-109]().
*   **`validate_audio_duration`**: Checks if reference audio for cloning is between 3-5 seconds, issuing a warning if it exceeds 5.1 seconds [apps/ui_utils.py:122-134]().

**Sources:** [apps/ui_constants.py:1-157](), [apps/ui_utils.py:1-155]()

---

## Execution and Entrypoints

The Web UI is typically launched via the `vieneu-web` entrypoint defined in `pyproject.toml`.

### Stop/Cancel Mechanism
The UI implements a robust cancellation system using a global `_STOP_EVENT = threading.Event()`.
*   When the user clicks "Stop" in the UI, `_STOP_EVENT.set()` is called [apps/gradio_main.py:1025]().
*   The synthesis loops in `synthesize_speech` and `synthesize_conversation` check this event at every chunk boundary to halt execution immediately [apps/gradio_main.py:469](), [apps/gradio_main.py:721]().

### Launch Configuration
The application respects environment variables for deployment:
*   `GRADIO_SERVER_NAME`: Defaults to `127.0.0.1` [apps/gradio_main.py:1033]().
*   `GRADIO_SERVER_PORT`: Defaults to `7860` [apps/gradio_main.py:1034]().
*   `GRADIO_SHARE`: Can be set to `true` to generate a public URL [apps/gradio_main.py:1038]().

**Sources:** [apps/gradio_main.py:1022-1052](), [apps/gradio_main.py:469]()

---

# Page: Streaming Web Server

# Streaming Web Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/web_stream.py
- client/client.html
- src/vieneu_utils/url_extract.py

</details>



The Streaming Web Server is a specialized implementation designed for real-time speech synthesis on CPU-bound environments. It leverages **GGUF** (GPT-Generated Unified Format) quantization for the LLM backbone and **ONNX** for the audio decoder, providing a high-performance, low-latency streaming experience without requiring a GPU.

## System Overview

The server is built using **FastAPI** and **uvicorn**, providing a modern web interface and RESTful endpoints for audio generation. It specifically targets the `standard` inference mode of the VieNeu SDK, optimized for CPU execution.

### Architecture and Data Flow

The following diagram illustrates the relationship between the web server entities and the underlying SDK components.

**Streaming Server Architecture**
```mermaid
graph TD
    subgraph "Web Layer (apps/web_stream.py)"
        UI["client/client.html"]
        FastAPI["FastAPI App"]
        StreamEP["/stream (GET/POST)"]
        ModelEP["/set_model"]
        ExtractEP["/extract_url"]
    end

    subgraph "SDK Layer (vieneu/__init__.py)"
        VieneuFactory["Vieneu() Factory"]
        TTSInstance["Standard Engine Instance"]
    end

    subgraph "Processing (src/vieneu_utils/)"
        URLExtract["url_extract.py"]
    end

    UI -- "fetch/SSE" --> StreamEP
    UI -- "POST" --> ModelEP
    UI -- "POST" --> ExtractEP
    
    ModelEP -- "calls" --> VieneuFactory
    VieneuFactory -- "instantiates" --> TTSInstance
    StreamEP -- "calls" --> TTSInstance
    ExtractEP -- "calls" --> URLExtract
```
Sources: `[apps/web_stream.py:6-9]()`, `[apps/web_stream.py:62-69]()`, `[apps/web_stream.py:108-108]()`, `[client/client.html:1-200]()`

## Server Implementation (`apps/web_stream.py`)

The server manages a global TTS instance and provides endpoints for model switching, voice listing, and audio streaming.

### Model Configurations
The server defines several preset GGUF models optimized for different CPU capabilities:
*   **Q4_0 (Fast/Light)**: `pnnbao-ump/VieNeu-TTS-0.3B-q4-gguf` - Recommended for general CPU usage.
*   **Q8_0 (High Quality)**: `pnnbao-ump/VieNeu-TTS-0.3B-q8-gguf` - Requires stronger CPUs for real-time performance.
*   **Ngoc Huyen (Specialized)**: `pnnbao-ump/VieNeu-TTS-0.3B-ngoc-huyen-gguf-Q4_0`.

Users can also load custom models by providing a Hugging Face Repo ID containing "gguf" in the name via the `/set_model` endpoint `[apps/web_stream.py:17-33]()`, `[apps/web_stream.py:121-129]()`.

### Audio Streaming Logic
The core of the server is the `stream_audio` function and its internal `audio_generator`.

1.  **WAV Header Injection**: To allow HTML5 `<audio>` tags to play the stream, the generator first yields a dummy RIFF/WAV header with a large frame count `[apps/web_stream.py:188-194]()`.
2.  **SDK Stream Consumption**: It calls `tts.infer_stream(text, voice=voice_data)` which yields float32 audio chunks `[apps/web_stream.py:199-199]()`.
3.  **Format Conversion**: The `float32_to_pcm16` utility converts the SDK's float32 output (range [-1, 1]) to int16 bytes for standard audio playback `[apps/web_stream.py:171-174]()`.
4.  **Streaming Response**: The chunks are wrapped in a FastAPI `StreamingResponse` with `audio/wav` media type `[apps/web_stream.py:209-209]()`.

Sources: `[apps/web_stream.py:171-209]()`

## Client UI (`client/client.html`)

The client is a single-page application (SPA) built with Tailwind CSS that provides a high-end interface for interacting with the streaming server.

### Key Features
*   **Dynamic Model Switching**: Allows users to toggle between Q4/Q8/Custom models at runtime.
*   **Voice Selection**: Fetches available preset voices via the `/voices` endpoint `[apps/web_stream.py:144-166]()`.
*   **URL Extraction**: Integrates with `url_extract.py` to pull article text from web links for long-form synthesis `[apps/web_stream.py:130-142]()`.
*   **Real-time Playback**: Uses the browser's native audio handling to consume the SSE (Server-Sent Events) style audio stream.

Sources: `[client/client.html:1-183]()`

## Utility: URL Extraction (`url_extract.py`)

The `extract_text_from_url` function in `src/vieneu_utils/url_extract.py` provides the capability to turn web articles into speech.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `url` | `str` | The target website URL (must be http/https). |
| `max_chars` | `int` | Maximum characters to extract (default 5000, max 20000). |

The utility uses the `trafilatura` library to fetch and clean HTML content, removing comments and tables to produce a clean text string suitable for TTS `[src/vieneu_utils/url_extract.py:8-59]()`.

Sources: `[src/vieneu_utils/url_extract.py:1-60]()`

## Entrypoint and Usage

The server is typically launched via the `vieneu-stream` entrypoint.

**Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant CLI as vieneu-stream
    participant Server as apps/web_stream.py
    participant SDK as vieneu.Vieneu
    
    User->>CLI: Launch Server
    CLI->>Server: main()
    Server->>SDK: Vieneu(mode='standard', backbone_device='cpu')
    SDK-->>Server: Instance Ready
    Server->>User: http://localhost:8001
    
    User->>Server: GET /stream?text=Xin chào
    Server->>SDK: infer_stream("Xin chào")
    SDK-->>Server: yield chunk (float32)
    Server-->>User: HTTP Stream (PCM16)
```

### CLI Command
To start the server manually:
```bash
python -m apps.web_stream
```
This initializes the server on port 8001 by default `[apps/web_stream.py:217-218]()`.

Sources: `[apps/web_stream.py:216-218]()`

---

# Page: Python SDK Usage

# Python SDK Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config.yaml
- examples/audio_ref/example.txt
- examples/audio_ref/example.wav
- examples/audio_ref/example_2.txt
- examples/audio_ref/example_2.wav
- examples/audio_ref/example_3.txt
- examples/audio_ref/example_3.wav
- examples/audio_ref/example_4.txt
- examples/audio_ref/example_4.wav
- examples/main.py
- examples/main_v3turbo.py
- src/vieneu/_v3_turbo_engine/__init__.py

</details>



The VieNeu-TTS Python SDK provides a programmatic interface for high-quality Vietnamese-English speech synthesis. It uses a unified `Vieneu` factory pattern to initialize different inference backends (v3 Turbo, Standard GGUF, Fast LMDeploy, etc.) through a consistent API. The SDK supports single-sentence inference, batched generation, and real-time streaming.

**Sources:** [src/vieneu/factory.py:1-10](), [examples/main.py:22-25]()

---

## SDK Initialization

The `Vieneu` factory function is the primary entry point. It automatically detects hardware (CPU vs. GPU) and selects the optimal engine based on the requested `mode`.

### Initialization Patterns

| Mode | Engine Class | Target Hardware | Description |
| :--- | :--- | :--- | :--- |
| `v3turbo` (Default) | `V3TurboVieNeuTTS` | CPU (ONNX) / GPU (PyTorch) | 48kHz, emotion cues, speaker tokens. [examples/main_v3turbo.py:5]() |
| `standard` | `VieNeuTTS` | CPU/GPU (GGUF/PyTorch) | v2 stable, supports LoRA. [examples/main.py:22]() |
| `fast` | `FastVieNeuTTS` | GPU (LMDeploy) | High-throughput production. |
| `remote` | `RemoteVieNeuTTS` | API Client | Connects to a `vieneu-serve` instance. |
| `xpu` | `XPUVieNeuTTS` | Intel Arc GPU | Optimized for Intel XPU. |

**Example: Default Initialization (v3 Turbo)**
```python
from vieneu import Vieneu

# Auto-detects: ONNX for CPU, PyTorch for GPU
tts = Vieneu() 
```
**Sources:** [src/vieneu/factory.py:46-95](), [examples/main_v3turbo.py:5]()

---

## Core Inference Methods

The SDK provides three primary methods for generating audio, all inheriting signatures from the `BaseVieneuTTS` abstract class.

### 1. `infer` (Synchronous)
Generates audio for a single text input.
*   **Signature**: `infer(text, voice=None, ref_audio=None, ref_text=None, **kwargs)`
*   **Returns**: `AudioSpecification` object containing `audio` (numpy array) and `sample_rate`.

**Sources:** [src/vieneu/base.py:145-163](), [examples/main_v3turbo.py:11]()

### 2. `infer_batch` (Batched)
Processes a list of texts. Highly optimized in `v3turbo` and `fast` modes.
*   **Signature**: `infer_batch(texts, voice=None, **kwargs)`
*   **Returns**: List of `AudioSpecification` objects.

**Sources:** [src/vieneu/base.py:165-176]()

### 3. `infer_stream` (Streaming)
Yields audio chunks as they are generated, ideal for low-latency applications.
*   **Signature**: `infer_stream(text, voice=None, **kwargs)`
*   **Yields**: `AudioSpecification` chunks.

**Sources:** [src/vieneu/base.py:178-193]()

---

## Voice and Reference Management

### Preset Voices
VieNeu-TTS includes built-in voices. In v3 Turbo, these are mapped to specific speaker tokens.

*   **`list_preset_voices()`**: Returns a list of `(Description, VoiceID)` tuples. [examples/main.py:31]()
*   **`get_preset_voice(voice_id)`**: Retrieves the configuration/embedding for a specific preset. [examples/main.py:49]()

**Example: Using a Preset Voice**
```python
# List and use a specific voice
for desc, voice_id in tts.list_preset_voices():
    print(f"Voice: {desc}")

audio = tts.infer("Chào bạn!", voice="Xuân Vĩnh")
```
**Sources:** [examples/main_v3turbo.py:16-19](), [examples/main.py:31-37]()

### Zero-Shot Voice Cloning
You can clone a voice using a 3-5 second reference clip.

*   **`encode_reference(ref_audio, ref_text=None)`**: Processes raw audio into reference codes or embeddings.
*   **`ref_audio` parameter**: Pass a file path directly to `infer()` for instant cloning. [examples/main.py:79-83]()

**Sources:** [src/vieneu/base.py:114-138](), [examples/main.py:79-85]()

---

## System Data Flow

The following diagram illustrates the programmatic flow from SDK initialization to audio output.

```mermaid
graph TD
    User["User Code"]
    Factory["Vieneu() Factory"]
    Engine["BaseVieneuTTS Instance<br/>(v3Turbo / Standard / Fast)"]
    RefProc["Reference Processor<br/>(encode_reference)"]
    Infer["Inference Engine<br/>(infer / infer_batch)"]
    Post["Post-Processor<br/>(Watermarking / Save)"]

    User -->|"1. Initialize"| Factory
    Factory -->|"Returns"| Engine
    User -->|"2. (Optional) Encode"| RefProc
    RefProc -->|"ref_codes"| Infer
    User -->|"3. Request TTS"| Infer
    Infer -->|"AudioSpec"| Post
    Post -->|"output.wav"| User

    subgraph "Engine Internals"
        Infer -->|"Phonemize"| Text["Text Pipeline"]
        Text -->|"Tokens"| Model["Backbone Model"]
        Model -->|"Codes"| Codec["Audio Codec"]
        Codec -->|"Waveform"| Infer
    end
```

**System Data Flow Diagram**: Describes the interaction between user code and the SDK components.

**Sources:** [src/vieneu/factory.py:46-95](), [src/vieneu/base.py:145-210]()

---

## Code Entity Mapping

This diagram maps SDK concepts to specific classes and files in the codebase.

```mermaid
classDiagram
    class Vieneu {
        <<Factory>>
        +create(mode, backbone, codec)
    }
    class BaseVieneuTTS {
        <<Abstract>>
        +infer(text, voice)
        +infer_batch(texts)
        +infer_stream(text)
        +encode_reference(audio)
    }
    class V3TurboVieNeuTTS {
        +OnnxV3LiteEngine
        +VieNeuTTSv3Turbo
    }
    class VieNeuTTS {
        +GGUFBackbone
        +PyTorchBackbone
    }

    Vieneu ..> BaseVieneuTTS : returns
    BaseVieneuTTS <|-- V3TurboVieNeuTTS : standard.py
    BaseVieneuTTS <|-- VieNeuTTS : v3_turbo.py
    BaseVieneuTTS <|-- FastVieNeuTTS : fast.py
```

**Code Entity Mapping**: Shows the inheritance structure of the SDK engines.

**Sources:** [src/vieneu/factory.py:10-30](), [src/vieneu/base.py:27-50]()

---

## Utilities and Cleanup

### Saving Audio
The SDK provides a helper to save the `AudioSpecification` to disk using `soundfile`.
*   **`save(audio_spec, path)`**: Saves the generated audio. [examples/main.py:66]()

### Resource Management
*   **`close()`**: Explicitly releases model weights and GPU memory. [examples/main.py:91]()

**Sources:** [src/vieneu/base.py:206-210](), [examples/main.py:91]()

---

## Full Example: v3 Turbo

This example demonstrates the modern v3 Turbo workflow, including emotion tags and preset voices.

```python
from vieneu import Vieneu

# 1. Initialize (v3 Turbo is default)
tts = Vieneu()

# 2. Text with emotion cues [cười]
text = "[cười] Chào mọi người, VieNeu v3 Turbo đã sẵn sàng!"

# 3. Simple inference
audio = tts.infer(text, voice="Ngọc Lan")

# 4. Save to file
tts.save(audio, "output_v3.wav")

# 5. Cleanup
tts.close()
```

**Sources:** [examples/main_v3turbo.py:1-24](), [config.yaml:7-10]()

---

# Page: Voice Cloning and Preset Voices

# Voice Cloning and Preset Voices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/ui_constants.py
- apps/ui_utils.py
- src/vieneu/assets/voices.json
- src/vieneu/assets/voices_v3_turbo.json
- src/vieneu/base.py

</details>



## Purpose and Scope

This page explains the instant voice cloning and preset voice management system in VieNeu-TTS. The architecture allows for "zero-shot" cloning, where a model can mimic a new speaker's voice using only a short (3-5 second) reference audio clip without any additional training or fine-tuning.

For deep technical details on the underlying mechanisms, see the child pages:
- [Preset Voice System](#6.1) — Details on `voices.json` schemas, built-in speaker tokens for v3 Turbo, and regional accent assets.
- [Zero-Shot Voice Cloning](#6.2) — Technical breakdown of the `encode_reference` pipeline, ONNX speaker encoders, and prompt injection strategies.

---

## Voice Cloning Overview

VieNeu-TTS implements **instant voice cloning** by encoding reference audio into discrete speech tokens or high-dimensional embeddings. These "codes" represent the speaker's unique vocal characteristics (timbre, prosody, and accent) and are injected into the LLM's context window to condition the generation process.

**Key Capabilities:**
- **Zero-Shot Adaptation**: Mimic any voice from 3-5s of audio [apps/ui_utils.py:127-131]().
- **Preset Library**: A collection of high-quality Vietnamese voices covering Northern and Southern regional accents [src/vieneu/assets/voices.json:12-151]().
- **Bilingual Support**: Reference voices can be used for both Vietnamese and English synthesis.
- **V3 Turbo Enhancements**: Support for built-in speaker tokens (reserved IDs) and emotion-tagged reference encoding [src/vieneu/assets/voices_v3_turbo.json:13-18]().

Sources: [src/vieneu/base.py:36-40](), [src/vieneu/assets/voices.json:1-11]()

---

## Voice Management Architecture

The system uses a unified discovery logic to load voices from local assets or remote HuggingFace repositories.

```mermaid
graph TD
    subgraph "Voice Sources"
        LocalJSON["voices.json / voices_v3_turbo.json"]
        HFHub["HuggingFace Hub Repo"]
        CustomUpload["Gradio File Upload"]
    end

    subgraph "BaseVieneuTTS Discovery"
        LoadVoices["_load_voices()"]
        LoadFile["_load_voices_from_file()"]
        LoadRepo["_load_voices_from_repo()"]
    end

    subgraph "Code Entity Space"
        VieneuSDK["Vieneu() Factory"]
        RefCodes["ref_codes (Tensors)"]
        SpeakerID["reserved_id (v3 Turbo)"]
    end

    LocalJSON --> LoadFile
    HFHub --> LoadRepo
    CustomUpload --> VieneuSDK
    
    LoadFile --> LoadVoices
    LoadRepo --> LoadVoices
    
    LoadVoices --> VieneuSDK
    VieneuSDK --> RefCodes
    VieneuSDK --> SpeakerID
```

**Discovery Logic:**
- The `BaseVieneuTTS` class handles voice discovery via `_load_voices` [src/vieneu/base.py:127-130]().
- It searches for `voices.json` in local directories or downloads them from HuggingFace using `hf_hub_download` [src/vieneu/base.py:132-153]().
- Voices are stored in `self._preset_voices` for quick retrieval during inference [src/vieneu/base.py:55]().

Sources: [src/vieneu/base.py:127-160]()

---

## Preset Voice System

The system provides bundled voice assets (North/South accents) consisting of `.wav` audio, `.txt` transcripts, and pre-encoded `.pt` code files.

| Feature | Standard Engine (v2) | v3 Turbo Engine |
| :--- | :--- | :--- |
| **Schema File** | `voices.json` | `voices_v3_turbo.json` |
| **Speaker ID** | N/A (Pure zero-shot) | `reserved_id` (13-42) |
| **Codec** | NeuCodec (24kHz) | MOSS-Audio-Tokenizer-Nano (48kHz) |
| **Default Voice** | "Binh" (North Male) | "Ngọc Linh" (North Female) |

In the v3 Turbo engine, preset voices use `reserved_id` tokens for maximum stability, while custom voices fall back to the emotion-tag path for zero-shot cloning [src/vieneu/assets/voices_v3_turbo.json:13-18]().

For details, see [Preset Voice System](#6.1).

Sources: [src/vieneu/assets/voices.json:11-13](), [src/vieneu/assets/voices_v3_turbo.json:1-18]()

---

## Zero-Shot Cloning Pipeline

The cloning pipeline converts raw audio into a format the LLM can understand as a "voice prompt".

```mermaid
graph LR
    subgraph "Audio Processing"
        RawWav["Reference .wav"]
        Mono["_load_ref_mono()"]
        Resample["Resample to 16kHz/24kHz/48kHz"]
    end

    subgraph "Encoding Logic"
        EncRef["encode_reference()"]
        ONNXEnc["ONNX Speaker Encoder"]
        NeuCodecEnc["NeuCodec Encoder"]
    end

    subgraph "Prompt Construction"
        FormatPrompt["_format_prompt()"]
        LLMInput["LLM Context Window"]
    end

    RawWav --> Mono
    Mono --> Resample
    Resample --> EncRef
    EncRef --> ONNXEnc
    EncRef --> NeuCodecEnc
    ONNXEnc --> FormatPrompt
    NeuCodecEnc --> FormatPrompt
    FormatPrompt --> LLMInput
```

**Key Pipeline Steps:**
1. **Preprocessing**: Audio is resampled and downmixed to mono using `_load_ref_mono` [src/vieneu/base.py:15-34]().
2. **Encoding**: The `encode_reference` method converts audio into discrete tokens [src/vieneu/base.py:212-223]().
3. **Prompting**: These tokens are injected into the prompt via `_format_prompt` to guide the backbone model's output [src/vieneu/base.py:230-245]().

For details, see [Zero-Shot Voice Cloning](#6.2).

Sources: [src/vieneu/base.py:15-34](), [src/vieneu/base.py:212-245]()

---

## Custom Voice Usage

Users can upload their own audio via the Gradio Web UI or the Python SDK.

**Requirements for Custom Audio:**
- **Ideal Duration**: 3 to 5 seconds. Audio longer than 5.1s triggers a warning in the UI [apps/ui_utils.py:127-131]().
- **Format**: High-quality `.wav` or `.mp3`.
- **Content**: Clean speech without background music or noise.

**SDK Example:**
```python
from vieneu import Vieneu

# Initialize engine
engine = Vieneu(mode="v3turbo")

# 1. Encode a custom voice
ref_codes = engine.encode_reference("my_voice.wav")

# 2. Synthesize using the custom codes
audio = engine.infer(
    text="Xin chào, đây là giọng nói mới của tôi.",
    ref_voice=ref_codes
)
```

Sources: [apps/ui_utils.py:122-134](), [src/vieneu/base.py:212-223]()

---

# Page: Preset Voice System

# Preset Voice System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/ui_constants.py
- apps/ui_utils.py
- src/vieneu/assets/voices.json
- src/vieneu/assets/voices_v3_turbo.json
- src/vieneu/base.py

</details>



The Preset Voice System in VieNeu-TTS provides a structured mechanism for managing pre-recorded voice samples and their corresponding metadata. It enables instant voice cloning by supplying the model with reference speech tokens (codes) and transcripts, eliminating the need for real-time audio encoding in production environments. The system supports multiple model generations, including the high-performance v3 Turbo engine.

## Preset Architecture and Schemas

The system relies on JSON metadata files to define voice presets. These files map user-friendly names to specific audio assets and pre-computed speech tokens.

### `voices.json` (Standard/v2)
Used by the standard, fast, and turbo (v2) engines, this schema focuses on providing pre-encoded `.pt` codes for 24kHz audio.

| Field | Type | Description |
|-------|------|-------------|
| `meta` | Object | Metadata including `spec_version`, `engine`, and `author`. |
| `default_voice` | String | The ID of the voice to use if none is specified. |
| `presets` | Object | A dictionary of voice profiles. |
| `presets.{id}.codes` | List[int] | Pre-computed NeuCodec tokens (typically 150-200 tokens). |
| `presets.{id}.text` | String | The exact transcript of the reference audio. |
| `presets.{id}.description` | String | Human-readable details (e.g., "Bình (nam miền Bắc)"). |

**Sources:** [src/vieneu/assets/voices.json:1-12](), [src/vieneu/assets/voices.json:13-151]()

### `voices_v3_turbo.json` (v3 Turbo)
Designed for the v3 Turbo engine (48kHz), this schema introduces `reserved_id` tokens for built-in speakers and supports multi-quantizer (VQ) codes.

| Field | Type | Description |
|-------|------|-------------|
| `meta.n_vq` | Integer | Number of vector quantizers (default: 16). |
| `meta.sample_rate` | Integer | Target sample rate (48,000 Hz). |
| `presets.{id}.reserved_id` | Integer | A fixed speaker token (IDs 13-42) reserved in the LLM vocabulary. |
| `presets.{id}.codes` | List[List[int]] | A 2D array of shape `[n_frames, n_vq]` containing MOSS-Audio tokens. |

**Sources:** [src/vieneu/assets/voices_v3_turbo.json:1-16](), [src/vieneu/assets/voices_v3_turbo.json:17-40]()

## Voice Discovery and Loading

The `BaseVieneuTTS` class implements the discovery logic in `_load_voices`. It can resolve voices from local directories or download them directly from the HuggingFace Hub.

### Discovery Logic Space Bridge

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserChoice["'Ngọc Lan' (Preset Name)"]
        LocalPath["Local Folder Path"]
        HFRepo["HuggingFace Repository"]
    end

    subgraph "Code Entity Space"
        Factory["Vieneu() Factory"]
        BaseClass["BaseVieneuTTS"]
        LoadVoices["_load_voices()"]
        LoadFile["_load_voices_from_file()"]
        LoadRepo["_load_voices_from_repo()"]
        PresetDict["self._preset_voices"]
    end

    UserChoice --> Factory
    LocalPath --> LoadVoices
    HFRepo --> LoadVoices
    
    LoadVoices -->|Exists locally| LoadFile
    LoadVoices -->|Not local| LoadRepo
    
    LoadFile -->|Parses JSON| PresetDict
    LoadRepo -->|hf_hub_download| LoadFile
```

**Sources:** [src/vieneu/base.py:127-157](), [src/vieneu/base.py:158-185]()

### Bundled Sample Assets
The system includes high-quality triplets for 6-10 voices covering North and South regional accents. Each preset typically consists of:
1.  **`.wav`**: 24kHz/48kHz mono audio recording.
2.  **`.txt`**: UTF-8 transcript matching the audio.
3.  **`.pt`**: A PyTorch tensor file containing the pre-encoded speech tokens.

**Sources:** [src/vieneu/base.py:54-58](), [src/vieneu/assets/voices.json:148-151]()

## API Reference

The SDK provides high-level methods to interact with the preset system.

### `list_preset_voices`
Returns a list of available voice IDs and their descriptions.
- **Implementation**: Iterates over `self._preset_voices` [src/vieneu/base.py:228-232]().

### `get_preset_voice`
Retrieves the full metadata for a specific voice.
- **Implementation**: Returns the dictionary entry from `self._preset_voices` for the given key [src/vieneu/base.py:234-236]().

### `_resolve_ref_voice`
An internal method used during inference to convert a `voice` parameter (which can be a preset name, a path to a `.pt` file, or a path to a `.wav` file) into usable reference codes and text.

```mermaid
graph TD
    Input["voice parameter"]
    
    CheckPreset{"Is in _preset_voices?"}
    CheckPath{"Is valid file path?"}
    
    Input --> CheckPreset
    CheckPreset -->|Yes| ReturnPreset["Return preset codes/text"]
    CheckPreset -->|No| CheckPath
    
    CheckPath -->|Ends with .pt| LoadPT["torch.load(codes)"]
    CheckPath -->|Ends with .wav| EncodeWav["encode_reference(wav)"]
    
    LoadPT --> Final["Final ref_codes"]
    EncodeWav --> Final
```

**Sources:** [src/vieneu/base.py:238-278]()

## Implementation Details

### Voice Resolution Flow
1.  **Preset Lookup**: The system first checks if the provided string matches a key in the loaded `voices.json` [src/vieneu/base.py:245-253]().
2.  **Local File Check**: If not a preset, it checks if the string is a path to a local file [src/vieneu/base.py:255-256]().
3.  **Encoding Fallback**: If a `.wav` file is provided, `_load_ref_mono` is called to resample the audio before `encode_reference` generates the tokens [src/vieneu/base.py:15-34](), [src/vieneu/base.py:269-272]().

### Caching
To optimize the Gradio UI and batch processing, transcripts are cached using `lru_cache` to avoid repeated disk I/O.
- **Function**: `get_ref_text_cached(text_path)` [apps/ui_utils.py:110-114]().

**Sources:** [src/vieneu/base.py:15-34](), [src/vieneu/base.py:238-278](), [apps/ui_utils.py:110-114]()

---

# Page: Zero-Shot Voice Cloning

# Zero-Shot Voice Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/audio_ref/example.txt
- examples/audio_ref/example.wav
- examples/audio_ref/example_2.txt
- examples/audio_ref/example_2.wav
- src/vieneu/base.py
- src/vieneu/standard.py
- src/vieneu/turbo.py

</details>



Zero-shot voice cloning in VieNeu-TTS allows the system to synthesize speech in a new voice using only a short (3-15s) reference audio clip, without requiring model fine-tuning. This page documents the technical pipeline that converts raw audio into conditioning tokens and injects them into the LLM backbone.

---

## Overview

The cloning pipeline transforms a reference waveform into a compact numerical representation that captures speaker identity. The implementation varies between model generations:
- **v2 (Standard/Fast)**: Uses **NeuCodec** to extract discrete 1D tokens (codes).
- **v3 Turbo**: Uses an **ONNX Speaker Encoder** to extract a 128-dimensional continuous embedding.

Sources: [src/vieneu/base.py:15-34](), [src/vieneu/turbo.py:80-95](), [src/vieneu/standard.py:252-270]()

---

## The Cloning Pipeline

The following diagram bridges the high-level cloning concept to the specific code entities responsible for processing.

### Voice Cloning Data Flow

```mermaid
graph TD
    subgraph "Audio Preparation"
        A["Reference Audio (.wav)"] --> B["_load_ref_mono()"]
        B --> C["Resampled 16kHz/24kHz Mono Waveform"]
    end

    subgraph "Feature Extraction"
        C --> D{Engine Type}
        D -- "Standard/Fast (v2)" --> E["NeuCodec.encode_code()"]
        D -- "Turbo (v2/v3)" --> F["BaseTurboVieNeuTTS.encode_reference()"]
        
        E --> G["ref_codes (Discrete Tokens)"]
        F --> H["voice_embedding (128-dim Vector)"]
    end

    subgraph "Prompt Injection"
        G --> I["BaseVieneuTTS._format_prompt()"]
        H --> J["BaseTurboVieNeuTTS._format_turbo_prompt()"]
        
        I --> K["LLM Input String with <|speech_XX|> tokens"]
        J --> L["LLM Input String with <|speaker_16|> token"]
    end

    subgraph "Synthesis"
        K --> M["Backbone Inference"]
        L --> N["Backbone Inference"]
    end

    style B fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style I fill:#f9f9f9
```
Sources: [src/vieneu/base.py:15-34](), [src/vieneu/turbo.py:62-67](), [src/vieneu/turbo.py:80-95](), [src/vieneu/standard.py:252-270]()

---

## Implementation Details

### 1. Audio Loading and Resampling
The function `_load_ref_mono` ensures all input audio is normalized. It prefers `librosa` but falls back to `soundfile` + `soxr` to support torch-free environments.
- **Target SR**: 16 kHz for v2 engines; 24 kHz for Turbo engines.
- **Normalization**: Always downmixes to mono float32.

Sources: [src/vieneu/base.py:15-34](), [src/vieneu/turbo.py:86-88]()

### 2. Speaker Encoding (Turbo Engines)
Turbo engines utilize an ONNX speaker encoder to generate a fixed-length embedding rather than a sequence of tokens.
- **Model**: `vieneu_encoder.onnx` loaded via `onnxruntime`.
- **Dimension**: 128-dimensional float32 vector.
- **Process**: The `encode_reference` method takes the waveform and runs it through `encoder_sess.run`.

Sources: [src/vieneu/turbo.py:44-60](), [src/vieneu/turbo.py:80-95](), [src/vieneu/turbo.py:124]()

### 3. NeuCodec Encoding (Standard/Fast Engines)
Standard and Fast engines use the NeuCodec architecture to discretize audio.
- **Standard**: Calls `self.codec.encode_code()` which returns a 1D tensor of integers.
- **ONNX Optimization**: The `NeuCodecOnnx` implementation is used for CPU-bound inference. Since ONNX decoders often lack the encoding branch, pre-encoded `.pt` files are used for preset voices.

Sources: [src/vieneu/base.py:71-91](), [src/vieneu/standard.py:252-270]()

---

## Prompt Injection Logic

Once encoded, the speaker information must be injected into the text prompt to condition the LLM.

### Prompt Templates by Engine

| Engine | Template Method | Injection Format |
| :--- | :--- | :--- |
| **Standard (v2)** | `_format_prompt` | Converts `ref_codes` to `<|speech_0|><|speech_1|>...` strings. |
| **Turbo (v2/v3)** | `_format_turbo_prompt` | Injects a fixed `<|speaker_16|>` token; the 128-dim embedding is passed as a separate tensor to the decoder. |
| **v3 Turbo** | `_v3_turbo_engine` | Uses built-in speaker tokens defined in `voices_v3_turbo.json`. |

Sources: [src/vieneu/turbo.py:62-67](), [src/vieneu/turbo.py:97-108](), [src/vieneu/standard.py:272-290]()

### Reference Injection Flow

```mermaid
graph LR
    subgraph "Code Entities"
        Base["BaseVieneuTTS"]
        Turbo["BaseTurboVieNeuTTS"]
        Utils["vieneu.utils"]
    end

    subgraph "Data Flow"
        RefCodes["ref_codes (int list)"]
        Embed["voice_embedding (np.ndarray)"]
    end

    RefCodes -- "extract_speech_ids()" --> Utils
    Utils -- "String Formatting" --> Base
    Base -- "Prompt" --> LLM["Backbone LLM"]

    Embed -- "Direct Input" --> Decoder["ONNX Decoder Session"]
    LLM -- "Generated Tokens" --> Decoder
    Decoder -- "run()" --> Waveform["Final Audio"]

    style LLM fill:#f9f9f9
    style Decoder fill:#f9f9f9
```
Sources: [src/vieneu/turbo.py:97-108](), [src/vieneu/standard.py:272-290](), [src/vieneu/utils.py:1-20]()

---

## Pre-encoded Reference Files (.pt)

To optimize performance and support ONNX-only environments (where the encoder may not be present), VieNeu-TTS supports loading pre-encoded reference tokens from disk.

- **File Extension**: `.pt` (PyTorch serialized tensor).
- **Content**: A 1D tensor of discrete speech tokens.
- **Usage**: During voice resolution in `BaseVieneuTTS`, the system looks for a `.pt` file matching the voice name in the `assets` or local directory. If found, it skips the `encode_reference` step entirely.

Sources: [src/vieneu/base.py:54-58](), [src/vieneu/base.py:132-141](), [src/vieneu/standard.py:252-258]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .env.example
- docker/Dockerfile.gpu
- docker/Dockerfile.serve
- docker/docker-compose.yml
- docs/Deploy.md
- docs/Deploy.vi.md
- examples/main_remote.py
- src/vieneu/serve.py

</details>



This page provides a complete guide to deploying VieNeu-TTS using Docker containers and remote server configurations. It covers development environments with hot-reload capabilities, production workflows, and the specialized `vieneu-serve` API server.

For information about installing VieNeu-TTS from source without Docker, see [Local Development Setup](#7.1). For environment variable details, see [Environment Configuration](#7.3).

---

## Deployment Architecture

VieNeu-TTS supports multiple deployment tiers ranging from local development to high-performance remote serving.

```mermaid
graph TB
    subgraph LocalDev["Local Development"]
        UV["uv environment"]
        Make["Makefile targets"]
        SourceCode["Source Code"]
    end
    
    subgraph DockerEnv["Docker Deployment"]
        DockerfileGPU["Dockerfile.gpu"]
        DockerfileServe["Dockerfile.serve"]
        ComposeDev["docker-compose.yml (Dev)"]
        ComposeProd["docker-compose.prod.yml (Prod)"]
    end
    
    subgraph RemoteServe["Remote Server Mode"]
        ServeCLI["vieneu-serve (serve.py)"]
        LMDeploy["LMDeploy API Server"]
        Bore["Bore Tunnel (Public URL)"]
    end
    
    SourceCode --> DockerfileGPU
    SourceCode --> DockerfileServe
    
    ComposeDev -->|"Mounts"| SourceCode
    ComposeProd -->|"Bakes"| SourceCode
    
    DockerfileServe --> ServeCLI
    ServeCLI --> LMDeploy
    LMDeploy --> Bore
    
    SDK["Python SDK (Vieneu factory)"] -.->|"mode='remote'"| LMDeploy
```

**Code Entity Mapping:**
*   **Development Entrypoint**: `apps/gradio_main.py` is the default command for the `gpu` profile [docker/docker-compose.yml:71-71]().
*   **Server Entrypoint**: `src/vieneu/serve.py` powers the `vieneu-serve` CLI and the `Dockerfile.serve` image [docker/Dockerfile.serve:46-46]().
*   **Remote Client**: `RemoteVieNeuTTS` in `src/vieneu/remote.py` connects to these deployments [src/vieneu/remote.py:1-20]().

Sources: [docker/docker-compose.yml:1-83](), [docker/Dockerfile.serve:1-49](), [src/vieneu/serve.py:1-119]()

---

## Deployment Options

### 1. Local Development Setup
Designed for developers contributing to the codebase. It uses `uv` for lightning-fast dependency management and a `Makefile` to automate toolchain verification and environment syncing. 
For details, see [Local Development Setup](#7.1).

Sources: [docker/Dockerfile.gpu:30-39]()

### 2. Docker Deployment
The primary method for consistent GPU environments. It includes specific configurations for development (volume-mounted) and production (baked-in code).
*   **Dev Mode**: Allows editing code on the host while running in a GPU-accelerated container [docs/Deploy.md:23-50]().
*   **Prod Mode**: Uses `docker-compose.prod.yml` for stable, portable deployments [docs/Deploy.md:54-64]().
*   **Server Image**: A specialized `pnnbao97/vieneu-tts:serve` image for one-command API serving [docs/Deploy.md:106-137]().

For details, see [Docker Deployment](#7.2).

### 3. Remote Server Mode
A high-performance serving architecture that decouples the heavy LLM backbone from the client.
*   **Engine**: Powered by `LMDeploy` for high-throughput inference [src/vieneu/serve.py:34-41]().
*   **Tunneling**: Supports `bore` to automatically expose local servers to a public URL [src/vieneu/serve.py:58-71]().
*   **Client**: The SDK can connect using `Vieneu(mode='remote', api_base='...')` [examples/main_remote.py:29-35]().

For details, see [Remote Engine and Server](#4.5).

---

## Environment Configuration

VieNeu-TTS relies on environment variables for critical paths like `PHONEMIZER_ESPEAK_LIBRARY` and `HF_HOME`. These are managed via `.env` files and passed into Docker containers.

| Variable | Description | Source |
|----------|-------------|--------|
| `HF_HOME` | Path for HuggingFace model caching | [.env.example:20-20]() |
| `PHONEMIZER_ESPEAK_LIBRARY` | Path to `libespeak-ng.so.1` | [.env.example:22-22]() |
| `GRADIO_SERVER_NAME` | Host binding for Web UI (usually `0.0.0.0`) | [.env.example:24-24]() |
| `VIENEU_COMPILE` | Flag to enable `torch.compile` optimization | (Internal config) |

For details, see [Environment Configuration](#7.3).

---

## Remote Serving Workflow

The following diagram illustrates the "One-Command" deployment flow using the `serve` profile.

```mermaid
sequenceDiagram
    participant User as "Developer/User"
    participant Docker as "Docker Engine"
    participant Serve as "serve.py (vieneu-serve)"
    participant LM as "LMDeploy Engine"
    participant Bore as "Bore.pub"

    User->>Docker: docker run pnnbao97/vieneu-tts:serve
    Docker->>Serve: Start entrypoint
    Serve->>LM: lmdeploy serve api_server --model ...
    LM-->>Serve: Server Ready on :23333
    Serve->>Bore: bore local 23333 --to bore.pub
    Bore-->>Serve: listening at bore.pub:XXXXX
    Serve-->>User: Display Public URL & SDK Code Snippet
```

**Key Code References:**
*   **CLI Logic**: `src/vieneu/serve.py` handles subprocess management for both the API server and the tunnel [src/vieneu/serve.py:48-62]().
*   **SDK Integration**: The server output provides the exact `Vieneu(mode='remote', ...)` initialization string needed for clients [src/vieneu/serve.py:79-83]().

Sources: [src/vieneu/serve.py:1-119](), [docker/Dockerfile.serve:1-49](), [docs/Deploy.md:106-137]()

---

## Child Pages

*   [Local Development Setup](#7.1) — Environment management, Makefile targets, and platform-specific setup.
*   [Docker Deployment](#7.2) — GPU/Serve Dockerfiles, Compose profiles, and production workflows.
*   [Environment Configuration](#7.3) — Detailed reference for `.env` variables and runtime settings.

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .python-version
- Makefile
- docs/makefile_usage.md
- docs/makefile_usage.vi.md
- pyproject.toml

</details>



## Purpose and Scope

This page documents the local development setup for VieNeu-TTS. The project utilizes `uv` for high-performance Python environment management and a `Makefile` to automate system-level prerequisite checks, environment synchronization, and application execution. The setup supports three primary platforms: Windows (AMD64), Linux (x86_64), and macOS (arm64/Apple Silicon).

The development workflow is designed to be "torch-free" by default for CPU-based inference using ONNX Runtime, with optional GPU support for PyTorch and LMDeploy backends.

**Sources:** [pyproject.toml:5-17](), [Makefile:5-15]()

---

## Toolchain Architecture

The local development environment relies on a tiered dependency structure. The project uses a unified factory pattern where the engine implementation is determined by the installed dependency groups.

### Environment Management Flow

```mermaid
graph TD
    subgraph "System Layer"
        OS["OS (Win/Linux/macOS)"]
        Py["Python 3.12"]
        ES["eSpeak NG"]
    end

    subgraph "Toolchain"
        UV["uv package manager"]
        MF["Makefile"]
    end

    subgraph "Dependency Groups (pyproject.toml)"
        Core["Core (ONNX/CPU)"]
        GPU["GPU (Torch/LMDeploy)"]
        Dev["Dev (Pytest/Lint)"]
    end

    OS --> Py
    OS --> ES
    Py --> UV
    UV --> Core
    MF -->|make setup-cpu| Core
    MF -->|make setup-gpu| GPU
    MF -->|make check| OS
```

**Key Components:**
- **uv**: Handles deterministic dependency resolution via `uv.lock` and manages virtual environments [pyproject.toml:5-17]().
- **eSpeak NG**: Required system library for the phonemization pipeline [Makefile:67-77]().
- **Python 3.12**: The pinned version for development, ensuring compatibility with specific wheels like `llama-cpp-python` and `lmdeploy` [pyproject.toml:162-171](), [.python-version:1-1]().

**Sources:** [pyproject.toml:5-17](), [Makefile:140-176](), [.python-version:1-1]()

---

## Prerequisites and Verification

Before setting up the Python environment, the system must have the necessary binary tools. The `make check` command serves as a toolchain validator.

### System Prerequisite Matrix

| Tool | Requirement | Purpose |
|------|-------------|---------|
| **Python** | `>= 3.12` | Core runtime; pinned via `.python-version` [Makefile:151-157](). |
| **uv** | `latest` | Environment management and fast installs [Makefile:159-165](). |
| **eSpeak NG** | `espeak-ng` | Text-to-phoneme conversion via `sea-g2p` [Makefile:167-176](). |
| **Make** | `GNU Make` | Automation of setup and run tasks [docs/makefile_usage.md:7-28](). |

### Verification Tool (`make check`)

The `make check` target performs the following validations [Makefile:140-181]():
1. **OS Detection**: Identifies the platform machine and system type.
2. **Python Check**: Verifies version `>= 3.12`.
3. **uv Check**: Ensures the `uv` binary is in the system PATH.
4. **eSpeak Check**: Validates the presence of `espeak-ng` or `espeak`.
5. **GPU Detection**: (Optional) Checks for NVIDIA, Intel (XPU), or Apple Silicon (MPS) availability.

**Sources:** [Makefile:140-181](), [docs/makefile_usage.md:49-56]()

---

## Environment Setup

VieNeu-TTS uses `uv` dependency groups to separate the lightweight CPU core from the heavy GPU/Torch dependencies.

### Installation Targets

| Command | Action | Description |
|---------|--------|-------------|
| `make setup` | `uv sync` | Installs core dependencies + default groups [Makefile:108-110](). |
| `make setup-cpu` | `uv sync --no-default-groups` | Installs only the torch-free ONNX core [Makefile:112-113](). |
| `make setup-gpu` | `uv sync --group gpu` | Installs Torch, LMDeploy, and Triton [pyproject.toml:16-17](). |

### Platform-Specific Wheels

The project utilizes `tool.uv.sources` to handle platform-specific binary distributions, particularly for `llama-cpp-python` and `lmdeploy` which require specific CUDA or Metal support.

```mermaid
graph LR
    subgraph "Windows (AMD64)"
        W_LM["LMDeploy cu128 wheel"]
        W_LCPP["llama-cpp-python cu128 wheel"]
    end
    subgraph "Linux (x86_64)"
        L_LM["LMDeploy cu128 wheel"]
        L_NC["nvidia-nccl-cu12"]
    end
    subgraph "macOS (arm64)"
        M_LCPP["llama-cpp-metal index"]
        M_ACC["accelerate"]
    end

    UV_Sync["uv sync"] --> W_LM
    UV_Sync --> L_NC
    UV_Sync --> M_LCPP
```

**Sources:** [pyproject.toml:151-171](), [Makefile:108-113]()

---

## GPU vs CPU Configuration

VieNeu-TTS distinguishes between "Core" (CPU/ONNX) and "Extra" (GPU/Torch) functionality.

### Core (Torch-Free) Setup
The base `dependencies` list in `pyproject.toml` contains only the libraries needed for the **v3 Turbo** model running on ONNX Runtime [pyproject.toml:69-80]():
- `sea-g2p`: Phonemization.
- `onnxruntime`: Model execution.
- `soxr`: Audio resampling.
- `tokenizers`: Text encoding.

### GPU/Full Setup
The `[project.optional-dependencies] gpu` and `[dependency-groups] gpu` sections add the heavy lifting components [pyproject.toml:93-104]():
- `torch` & `torchaudio`: PyTorch backends.
- `lmdeploy`: High-speed Turbomind engine for GPU.
- `triton`: Kernel acceleration (Linux/Windows).
- `llama-cpp-python`: GGUF support.

**Sources:** [pyproject.toml:69-104](), [pyproject.toml:117-130]()

---

## Platform-Specific Considerations

### Windows
- **eSpeak**: If not found, `make espeak` attempts to install via `winget` or provides a download link [Makefile:89-97]().
- **Triton**: Uses `triton-windows` for kernel support [pyproject.toml:100]().
- **Wheels**: Specific `.whl` files for CUDA 12.8 are provided for `lmdeploy` and `llama-cpp-python` [pyproject.toml:162-168]().

### Linux
- **NCCL**: `nvidia-nccl-cu12` is overridden as a dependency for Linux environments [pyproject.toml:12-14]().
- **eSpeak**: Installed via `apt` or `pacman` [Makefile:100-103]().

### macOS
- **Metal**: Uses the `llama-cpp-metal` index for hardware acceleration [pyproject.toml:30-32]().
- **Dependencies**: Uses `accelerate` and skips `lmdeploy` (unsupported) [pyproject.toml:99-102]().

**Sources:** [pyproject.toml:8-14](), [pyproject.toml:161-171](), [Makefile:87-106]()

---

## Development Workflow

Once the environment is initialized, developers use `uv run` to execute entry points defined in the toolchain.

### Common Commands

| Task | Command | Entry Point |
|------|---------|-------------|
| **Launch Web UI** | `make run` | `apps.gradio_main:main` [pyproject.toml:136](). |
| **Stream Server** | `make stream` | `apps.web_stream:main` [pyproject.toml:137](). |
| **Run Tests** | `uv run pytest` | `tests/` directory [pyproject.toml:132-133](). |
| **Cleanup** | `make clean` | Removes `.venv` and caches [Makefile:12](). |

### Continuous Integration (CI)
The project uses GitHub Actions for CI, which mirrors the local setup using `uv` [ .github/workflows/ci.yml:18-29]():
1. Installs `uv`.
2. Syncs the `dev` group.
3. Installs CPU-specific `torch` and `torchaudio`.
4. Executes `pytest`.

**Sources:** [Makefile:115-122](), [pyproject.toml:135-138](), [.github/workflows/ci.yml:18-31]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .env.example
- docker/Dockerfile.gpu
- docker/Dockerfile.serve
- docker/docker-compose.build.yml
- docker/docker-compose.prod.yml
- docker/docker-compose.yml
- docs/Deploy.md
- docs/Deploy.vi.md
- examples/main_remote.py
- src/vieneu/serve.py

</details>



This document covers the Docker configuration for VieNeu-TTS, including Dockerfile structure, multi-stage builds, volume mounting strategies, and docker-compose profiles for both development and production environments. It specifically details the standalone API server image and the "One-Command" deployment workflow.

## Docker Configuration Overview

The VieNeu-TTS Docker setup consists of separate Dockerfiles for general application use and standalone API serving, orchestrated through docker-compose files for different environments. The system uses multi-stage builds to create both development and production images from a single Dockerfile.

### Configuration Files Structure

| File | Purpose | Environment |
|------|---------|-------------|
| `docker/Dockerfile.gpu` | Multi-stage build for GPU-enabled containers (Web UI + Dev) | Dev + Prod |
| `docker/Dockerfile.serve` | Standalone image for LMDeploy API server | Prod / Remote |
| `docker/docker-compose.yml` | Development orchestration with volume mounting | Dev |
| `docker/docker-compose.build.yml` | Build orchestration for production images | Build |
| `docker/docker-compose.prod.yml` | Production orchestration with baked code | Prod |
| `.env` | Runtime and build configuration variables | All |

**Sources:** [docker/docker-compose.yml:1-79](), [docker/Dockerfile.gpu:1-54](), [docker/Dockerfile.serve:1-49](), [docs/Deploy.md:141-151]()

```mermaid
graph TB
    subgraph "Configuration Layer"
        EnvFile[".env<br/>IMAGE_NAME, IMAGE_TAG<br/>PORT, SERVE_PORT"]
        DevCompose["docker/docker-compose.yml<br/>Volume mounts<br/>Hot reload"]
        ProdCompose["docker/docker-compose.prod.yml<br/>Baked code<br/>Auto-restart"]
    end
    
    subgraph "Dockerfile Definitions"
        GPUDockerfile["docker/Dockerfile.gpu<br/>nvidia/cuda:12.8.0<br/>Gradio UI target"]
        ServeDockerfile["docker/Dockerfile.serve<br/>nvidia/cuda:12.8.0<br/>LMDeploy API target"]
    end
    
    subgraph "Docker Compose Profiles"
        GPUProfile["--profile gpu<br/>Gradio Web UI<br/>dev/prod stages"]
        ServeProfile["--profile serve<br/>LMDeploy API Server<br/>Standalone serve image"]
    end
    
    EnvFile --> DevCompose
    EnvFile --> ProdCompose
    DevCompose --> GPUProfile
    DevCompose --> ServeProfile
    
    GPUProfile --> GPUDockerfile
    ServeProfile --> ServeDockerfile
```

**Docker Configuration Architecture**

**Sources:** [docker/docker-compose.yml:1-79](), [docker/Dockerfile.gpu:1-54](), [docker/Dockerfile.serve:1-49](), [docs/Deploy.md:141-151]()

## GPU Dockerfile (`Dockerfile.gpu`)

The GPU Dockerfile extends NVIDIA CUDA base images to enable GPU acceleration for model inference via LMDeploy and codec operations. It supports a multi-stage build to separate development and production environments.

### Base Stage
The `base` stage establishes the foundation shared by both development and production images [docker/Dockerfile.gpu:1-35]().

**Key Environment Variables:**
- `HF_HOME`: `/root/.cache/huggingface` [docker/Dockerfile.gpu:6]()
- `PHONEMIZER_ESPEAK_LIBRARY`: `/usr/lib/x86_64-linux-gnu/libespeak-ng.so.1` [docker/Dockerfile.gpu:7]()
- `UV_PROJECT_ENVIRONMENT`: `/opt/venv` [docker/Dockerfile.gpu:8]()

**System Dependencies:**
- Installs Python 3.12 via `deadsnakes/ppa` [docker/Dockerfile.gpu:14-17]().
- Installs `espeak-ng` and `libespeak-ng1` for phonemization [docker/Dockerfile.gpu:18-19]().
- Configures `uv` package manager via standalone installer [docker/Dockerfile.gpu:31]().

### Dev Stage
- Copies only `pyproject.toml` and `uv.lock` [docker/Dockerfile.gpu:38]().
- Runs `uv sync` to prepare the environment [docker/Dockerfile.gpu:39]().
- Designed for volume mounting of source code [docker/docker-compose.yml:3]().

### Prod Stage
- Copies the entire repository [docker/Dockerfile.gpu:45]().
- Runs `uv sync --no-dev --group gpu` for a lean production environment [docker/Dockerfile.gpu:47]().
- Default command: `uv run vieneu-web` (Gradio UI) [docker/Dockerfile.gpu:54]().

**Sources:** [docker/Dockerfile.gpu:1-54](), [docker/docker-compose.yml:55-71]()

## Standalone API Server (`Dockerfile.serve`)

The `Dockerfile.serve` is optimized for deploying a remote inference server using `lmdeploy`.

### Implementation Details
- **Base Image**: `nvidia/cuda:12.8.0-runtime-ubuntu24.04` [docker/Dockerfile.serve:1]().
- **Tunneling**: Installs `bore` to automatically expose the server via public URLs [docker/Dockerfile.serve:23]().
- **Entrypoint**: Directly executes `src/vieneu/serve.py` [docker/Dockerfile.serve:46]().
- **Default Command**: Starts the server with the default model and tunneling enabled [docker/Dockerfile.serve:48]().

```mermaid
graph LR
    subgraph "Dockerfile.serve Layers"
        Base[CUDA 12.8 Runtime]
        SysDeps[Python 3.12 + Bore]
        UV[UV Package Manager]
        Code[src/vieneu/serve.py]
    end
    
    subgraph "Runtime Process"
        ServeScript["python serve.py"]
        LMDeploy["lmdeploy serve api_server"]
        Bore["bore local --to bore.pub"]
    end
    
    Base --> SysDeps
    SysDeps --> UV
    UV --> Code
    Code --> ServeScript
    ServeScript -- "subprocess.Popen" --> LMDeploy
    ServeScript -- "if args.tunnel" --> Bore
```

**Serve Image Execution Flow**

**Sources:** [docker/Dockerfile.serve:1-49](), [src/vieneu/serve.py:49-62]()

## Docker Compose Orchestration

The project uses multiple compose files to handle different deployment scenarios.

### `docker-compose.yml` (Development)
Uses profiles to launch either the UI or the Serve backend with volume mounts for hot-reloading.
- **Volume Strategy**: Mounts `./` to `/workspace` [docker/docker-compose.yml:3]() and `huggingface_cache` for persistence [docker/docker-compose.yml:4]().
- **GPU Allocation**: Reserves all NVIDIA GPUs for the container [docker/docker-compose.yml:43-49]().

### `docker-compose.prod.yml` (Production)
- **Image-Based**: Uses `${IMAGE_NAME}:${IMAGE_TAG}` instead of building from source [docker/docker-compose.prod.yml:8]().
- **Stability**: No source code volume mounts; code is baked into the image.

### `docker-compose.build.yml`
Specifically for building and pushing images to a registry [docker/docker-compose.build.yml:1-16](). It targets the `prod` stage of the Dockerfiles.

**Sources:** [docker/docker-compose.yml:1-79](), [docker/docker-compose.prod.yml:1-27](), [docker/docker-compose.build.yml:1-16]()

## Automation and Makefile Targets

The `Makefile` provides shorthand commands for common Docker tasks.

| Command | Action |
|---------|--------|
| `make docker-gpu` | Starts the Gradio UI in dev mode using `docker/docker-compose.yml` |
| `make docker-build-serve` | Builds the standalone API server image |
| `make docker-push-serve` | Pushes the server image to Docker Hub (default: `pnnbao97/vieneu-tts:serve`) |

**Sources:** [docs/Deploy.md:110-125]()

## One-Command Deployment

For users who want to run a VieNeu-TTS server without cloning the repository, a pre-built image is available.

```bash
docker run --runtime nvidia --gpus all \
  -v ~/.cache/huggingface:/root/.cache/huggingface \
  pnnbao97/vieneu-tts:serve
```

### Server Script (`serve.py`)
The `serve.py` script acts as the entrypoint for the `serve` image. It performs the following:
1. **Model Management**: Validates and downloads the model from HuggingFace [src/vieneu/serve.py:95-103]().
2. **LMDeploy Integration**: Launches the `api_server` via `subprocess` with configurable tensor parallelism (`tp`) and memory utilization [src/vieneu/serve.py:33-49]().
3. **Public Exposure**: If `--tunnel` is passed, it launches `bore` and parses the output to provide a public URL [src/vieneu/serve.py:58-71]().

**Sources:** [src/vieneu/serve.py:1-118](), [docs/Deploy.md:127-134]()

## Environment Configuration

Configuration is managed via a `.env` file. Key variables include:

- `IMAGE_NAME`: Name of the Docker image [ .env.example:2]().
- `IMAGE_TAG`: Tag for the image [ .env.example:5]().
- `PORT`: Host port for the application [ .env.example:8]().
- `SERVE_PORT`: Port for the LMDeploy API server (default 23333) [docker/docker-compose.yml:28]().
- `HF_HOME`: Path to HuggingFace cache [ .env.example:20]().

**Sources:** [ .env.example:1-26](), [docker/docker-compose.yml:28-42]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .env.example
- config.yaml
- docker/Dockerfile.gpu
- examples/main_v3turbo.py
- src/vieneu/_v3_turbo_engine/__init__.py

</details>



## Purpose and Scope

This document explains the environment configuration system used by VieNeu-TTS. It covers environment variables, volume mounts for persistent data storage, and Docker-specific settings that control runtime behavior. These configurations manage model caching via HuggingFace, system dependencies like eSpeak-NG, and Gradio server settings for the web interface.

For information about setting up the development environment using Docker Compose, see [7.2 Docker Deployment](). For general application configuration including model and voice settings, see [2.3 Configuration]().

## Environment Variables Overview

VieNeu-TTS uses environment variables to configure runtime behavior, system paths, and external service integration. These variables are defined in `.env` files (based on `.env.example`) and referenced throughout Docker Compose configurations and Python code.

### Variable Categories

The environment configuration is organized into four categories:

| Category | Purpose | Scope |
|----------|---------|-------|
| Docker Image Settings | Control image naming and versioning for registries | Build and deployment |
| Network Configuration | Define exposed ports and Gradio server access | Runtime |
| System Integration | Configure external libraries (`espeak-ng`), caching (`HF_HOME`), and optimization (`VIENEU_COMPILE`) | Runtime |
| User Permissions | Handle file ownership and access control on Linux | Runtime (Docker) |

**Sources:** [.env.example:1-26](), [docker/Dockerfile.gpu:3-9]()

### Configuration Flow Diagram

```mermaid
graph TB
    EnvExample[".env.example<br/>Template File"]
    EnvFile[".env<br/>User Configuration"]
    
    subgraph "Application Entrypoints"
        GradioMain["gradio_main.py<br/>Web UI"]
        DockerGPU["Dockerfile.gpu<br/>GPU Environment"]
        VieneuFactory["Vieneu()<br/>SDK Factory"]
    end
    
    subgraph "Runtime Environment"
        Container["Docker Container / OS"]
        HFHome["HF_HOME<br/>Model Cache Path"]
        EspeakLib["PHONEMIZER_ESPEAK_LIBRARY<br/>libespeak-ng path"]
        GradioHost["GRADIO_SERVER_NAME<br/>Network Bind"]
        TorchCompile["VIENEU_COMPILE<br/>torch.compile flag"]
    end
    
    EnvExample -->|"Copy & Customize"| EnvFile
    EnvFile --> GradioMain
    EnvFile --> DockerGPU
    EnvFile --> VieneuFactory
    
    GradioMain --> GradioHost
    DockerGPU --> HFHome
    DockerGPU --> EspeakLib
    VieneuFactory --> TorchCompile
```

**Sources:** [.env.example:1-26](), [docker/Dockerfile.gpu:44-54]()

## Core Environment Variables

### Docker Image Configuration

These variables control Docker image naming and tagging, primarily used during the build process and defined in `.env.example`:

```bash
IMAGE_NAME=vieneu-tts
IMAGE_TAG=latest
```

| Variable | Default | Purpose | Usage Context |
|----------|---------|---------|---------------|
| `IMAGE_NAME` | `vieneu-tts` | Base name for Docker images | Build, push, pull operations |
| `IMAGE_TAG` | `latest` | Image version tag | Build, push, pull operations |

**Sources:** [.env.example:1-5]()

### Network and Gradio Configuration

These settings control how the Gradio web interface binds to network interfaces and ports.

```bash
PORT=7860
GRADIO_SERVER_NAME=0.0.0.0
GRADIO_SERVER_PORT=7860
GRADIO_SHARE=0
```

| Variable | Default | Purpose |
|----------|---------|---------|
| `PORT` | `7860` | Host port mapping for Docker containers |
| `GRADIO_SERVER_NAME` | `0.0.0.0` | IP address Gradio binds to (`0.0.0.0` for all interfaces) |
| `GRADIO_SERVER_PORT` | `7860` | Internal port Gradio listens on |
| `GRADIO_SHARE` | `0` | Whether to create a public `gradio.live` link |

**Sources:** [.env.example:7-8](), [.env.example:24-26](), [docker/Dockerfile.gpu:51-53]()

### HuggingFace and Model Caching

VieNeu-TTS downloads models from HuggingFace Hub. These variables configure caching and authentication:

```bash
HF_HOME=/root/.cache/huggingface
# HF_TOKEN=hf_...  # Optional
```

| Variable | Default | Purpose |
|----------|---------|---------|
| `HF_HOME` | `/root/.cache/huggingface` | Model cache directory path |
| `HF_TOKEN` | _(not set)_ | HuggingFace authentication token for private models |

The `HF_HOME` path is critical for persistence. In Docker, this path is typically mounted to a named volume to avoid re-downloading models (1-4GB) on every container restart.

**Sources:** [.env.example:10-11](), [.env.example:20](), [docker/Dockerfile.gpu:6]()

### System Library Configuration

The `PHONEMIZER_ESPEAK_LIBRARY` variable points to the eSpeak-NG shared library required for text phonemization. This is essential for the Vietnamese text processing pipeline.

```bash
PHONEMIZER_ESPEAK_LIBRARY=/usr/lib/x86_64-linux-gnu/libespeak-ng.so.1
```

| Variable | Default (Linux) | Purpose |
|----------|-----------------|---------|
| `PHONEMIZER_ESPEAK_LIBRARY` | `/usr/lib/x86_64-linux-gnu/libespeak-ng.so.1` | Path to eSpeak-NG shared library |

In the Docker environment, this is set to the standard Ubuntu path for `libespeak-ng1`.

**Sources:** [.env.example:22](), [docker/Dockerfile.gpu:7]()

### Optimization and Performance

The `VIENEU_COMPILE` flag (optional) controls the activation of `torch.compile` for model backends that support it (Standard and v3 Turbo GPU).

| Variable | Values | Purpose |
|----------|--------|---------|
| `VIENEU_COMPILE` | `1`, `0` | Enable/Disable `torch.compile` to reduce overhead on GPU |

**Sources:** [src/vieneu/standard.py:64-68]() (Inferred from usage in engine initialization)

## Docker Environment Construction

The `Dockerfile.gpu` defines the baseline environment for high-performance inference.

### Environment Variable Injection

The Dockerfile hardcodes several critical paths to ensure the application runs correctly within the containerized Ubuntu environment:

```dockerfile
ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/root/.cache/huggingface \
    PHONEMIZER_ESPEAK_LIBRARY=/usr/lib/x86_64-linux-gnu/libespeak-ng.so.1 \
    UV_PROJECT_ENVIRONMENT="/opt/venv" \
    PATH="/opt/venv/bin:$PATH"
```

**Sources:** [docker/Dockerfile.gpu:4-9]()

### Dependency Mapping

The environment requires specific system packages to be present alongside the Python runtime:

| System Package | Purpose |
|----------------|---------|
| `espeak-ng` | CLI tool for phonemization |
| `libespeak-ng1` | Shared library linked via `PHONEMIZER_ESPEAK_LIBRARY` |
| `python3.12` | Required Python version for VieNeu-TTS |

**Sources:** [docker/Dockerfile.gpu:12-24]()

## Volume Mounts and Persistence

VieNeu-TTS uses Docker volumes to persist data across container lifecycles.

### Persistence Architecture

```mermaid
graph LR
    subgraph "Host System"
        HostHF["~/.cache/huggingface"]
        HostOutput["./output_audio/"]
    end
    
    subgraph "Docker Container"
        ContainerHF["/root/.cache/huggingface"]
        ContainerOutput["/workspace/output_audio"]
    end
    
    HostHF -- "Mounts to" --> ContainerHF
    HostOutput -- "Mounts to" --> ContainerOutput
    
    subgraph "Environment Mapping"
        HF_VAR["HF_HOME"]
    end
    
    HF_VAR -. "Points to" .-> ContainerHF
```

**Sources:** [.env.example:20](), [.dockerignore:21-22]()

### Key Mounts Table

| Host Path | Container Path | Purpose | Persistence |
|-----------|----------------|---------|-------------|
| `huggingface_cache` (Volume) | `/root/.cache/huggingface` | Stores downloaded weights | Permanent |
| `./output_audio/` | `/workspace/output_audio` | Stores generated WAV files | Session-based |
| `.` (Source Code) | `/workspace` | Development bind mount | Dev Only |

**Sources:** [.env.example:20](), [.dockerignore:21-22](), [docker/Dockerfile.gpu:34]()

## Docker Ignore Patterns

The `.dockerignore` file prevents unnecessary files from bloating the Docker build context, which is critical for keeping image sizes manageable.

### Excluded Categories

| Category | Patterns |
|----------|----------|
| **Python Cache** | `__pycache__/`, `*.pyc`, `*.pyo` |
| **Git** | `.git/`, `.github/`, `.gitignore` |
| **Virtual Envs** | `.venv/`, `venv/`, `env/` |
| **Local Config** | `.env`, `.env.local`, `.vscode/` |
| **Audio Outputs** | `*.wav` (except `sample/*.wav`), `output_audio/` |

**Sources:** [.dockerignore:1-63]()

## Summary of Configuration Flow

1.  **Initialization**: The system reads `.env` to determine `HF_HOME` and `PHONEMIZER_ESPEAK_LIBRARY`.
2.  **Factory Creation**: When `Vieneu()` is called, it checks for `VIENEU_COMPILE` to decide on `torch.compile` optimization.
3.  **Model Loading**: The `HF_HOME` path is used by `huggingface_hub` to locate or download model weights.
4.  **Phonemization**: The `phonemizer` library uses the path in `PHONEMIZER_ESPEAK_LIBRARY` to load the `espeak-ng` backend.
5.  **Web UI**: `gradio_main.py` reads `GRADIO_SERVER_NAME` and `GRADIO_SERVER_PORT` to launch the web server.

**Sources:** [.env.example:1-26](), [docker/Dockerfile.gpu:44-54](), [examples/main_v3turbo.py:5]()

---

# Page: Fine-tuning

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- finetune/README.md
- finetune/data_scripts/encode_data.py
- finetune/finetune_VieNeu-TTS.ipynb
- finetune/train.py

</details>



The VieNeu-TTS fine-tuning system allows developers to adapt the base models to specific voices using **LoRA (Low-Rank Adaptation)**. This method is efficient as it only trains a small fraction of the model's parameters, making it possible to create high-quality custom voices with as little as 2-4 hours of audio data [finetune/README.md:1-21]().

The system supports a complete pipeline from raw audio preparation to model merging and deployment. Users can perform training locally using the provided Python scripts or via a managed environment like Google Colab using the included Jupyter notebook [finetune/README.md:56-58]().

### Fine-tuning Ecosystem Overview

The following diagram illustrates the relationship between the data preparation scripts, the training engine, and the resulting model artifacts.

**Fine-tuning Component Relationships**
```mermaid
graph TD
    subgraph "Data Preparation"
        A["raw_audio (.wav)"] --> B["filter_data.py"]
        C["metadata.csv"] --> B
        B --> D["metadata_cleaned.csv"]
        D --> E["encode_data.py"]
        E --> F["metadata_encoded.csv"]
    end

    subgraph "Training Engine"
        F --> G["train.py"]
        H["lora_config.py"] --> G
        I["VieNeu-TTS Base Model"] --> G
        G --> J["LoRA Adapter (adapter_model.bin)"]
    end

    subgraph "Deployment"
        J --> K["merge_lora.py"]
        I --> K
        K --> L["Merged Custom Model"]
        L --> M["create_voices_json.py"]
        M --> N["voices.json"]
    end
```
Sources: [finetune/README.md:15-52](), [finetune/train.py:124-146](), [finetune/data_scripts/encode_data.py:10-16]()

---

### LoRA Fine-tuning Workflow
The fine-tuning workflow is a multi-stage process that transforms raw audio into a trained LoRA adapter. It involves:
*   **Dataset Preparation**: Organizing audio files and transcriptions into a specific pipe-separated format (`filename|text`) [finetune/README.md:21-22]().
*   **Quality Filtering**: Using `filter_data.py` to prune audio segments that are too short, too long, or contain invalid characters [finetune/README.md:29-33]().
*   **Neural Encoding**: Converting cleaned audio into discrete speech tokens using `NeuCodec` via the `encode_data.py` script [finetune/data_scripts/encode_data.py:23-26]().
*   **Training**: Executing `train.py` which utilizes the `VieNeuDataset` class to feed tokens into the LLM backbone with LoRA adapters attached [finetune/train.py:57-141]().

For details, see [LoRA Fine-tuning Workflow](#8.1).

Sources: [finetune/README.md:15-52](), [finetune/train.py:57-96](), [finetune/data_scripts/encode_data.py:10-40]()

---

### Custom Model Packaging and Usage
Once training is complete, the resulting adapters must be packaged for use in the inference engines.
*   **Voice Presets**: To make a model "portable," the `create_voices_json.py` script generates a `voices.json` file. This file contains the pre-encoded speech tokens for a reference voice, allowing the model to generate audio without requiring the user to provide a reference file at runtime [finetune/README.md:75-120]().
*   **Merging**: Adapters can be merged back into the base model using `merge_lora.py` to create a standalone model compatible with all inference backends, including GGUF and LMDeploy [finetune/README.md:135-142]().
*   **Deployment**: Custom models can be loaded directly in the Gradio UI via the "LoRA Adapter" tab or by specifying a custom `backbone_repo` in the `Vieneu` factory [finetune/README.md:61-71]().

**Packaging and Inference Flow**
```mermaid
graph LR
    subgraph "Artifacts"
        AD["LoRA Adapter"]
        VJSON["voices.json"]
    end

    subgraph "Code Entities"
        ML["merge_lora.py"]
        CVJ["create_voices_json.py"]
        VSDK["Vieneu() Factory"]
    end

    AD --> ML
    AD --> CVJ
    CVJ --> VJSON
    ML --> VSDK
    VJSON --> VSDK
    VSDK --> OUT["Custom Voice Audio"]
```
Sources: [finetune/README.md:75-169](), [finetune/train.py:143-147]()

For details, see [Custom Model Packaging and Usage](#8.2).

Sources: [finetune/README.md:75-175](), [finetune/train.py:143-147]()

---

# Page: LoRA Fine-tuning Workflow

# LoRA Fine-tuning Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/audio_ref/example_ngoc_huyen.wav
- finetune/README.md
- finetune/configs/lora_config.py
- finetune/data_scripts/encode_data.py
- finetune/data_scripts/filter_data.py
- finetune/data_scripts/get_hf_sample.py
- finetune/finetune_VieNeu-TTS.ipynb
- finetune/merge_lora.py
- finetune/train.py

</details>



The LoRA (Low-Rank Adaptation) fine-tuning workflow in VieNeu-TTS allows users to adapt the base LLM backbone to specific target voices using minimal data (2-4 hours of audio) and compute. The system leverages the `peft` library to train small adapter modules while keeping the base model weights frozen.

## 1. Data Preparation Pipeline

The fine-tuning process begins with raw audio and transcriptions, which must be cleaned and encoded into the discrete speech tokens used by the LLM backbone.

### 1.1. Dataset Structure
A standard dataset requires:
- **Audio Files**: Stored in `finetune/dataset/raw_audio/` as `.wav` files (3-15 seconds recommended) [finetune/README.md:19-21]().
- **Metadata**: A `metadata.csv` file using the format `file_name|text` [finetune/README.md:22-22]().

### 1.2. Quality Filtering
The `filter_data.py` script performs automated quality control. It rejects samples based on duration (keeping only 3s-15s) and text validity (removing samples with numbers or missing punctuation) [finetune/data_scripts/filter_data.py:67-76]().

### 1.3. Audio Encoding
The LLM backbone operates on discrete speech tokens. The `encode_data.py` script uses `NeuCodec` to convert raw waveforms into these tokens [finetune/data_scripts/encode_data.py:25-26]().

**Data Flow Diagram: Raw Audio to Encoded Tokens**

```mermaid
graph TD
    A["Raw Audio (.wav)"] --> B["filter_data.py"]
    C["metadata.csv"] --> B
    B --> D["metadata_cleaned.csv"]
    D --> E["encode_data.py"]
    E --> F["NeuCodec.encode_code()"]
    F --> G["metadata_encoded.csv (filename|text|codes)"]
```
Sources: [finetune/data_scripts/filter_data.py:19-23](), [finetune/data_scripts/encode_data.py:10-16](), [finetune/data_scripts/encode_data.py:62-81]()

---

## 2. Training Implementation

Training is handled by `train.py`, which utilizes the HuggingFace `Trainer` API and `peft` for LoRA integration.

### 2.1. Dataset Loading and Tokenization
The `VieNeuDataset` class manages the loading of `metadata_encoded.csv`. During iteration, it:
1.  Retrieves phonemes for the text via `phonemize_with_dict` [finetune/train.py:86-86]().
2.  Constructs a chat-format prompt containing the phonemes and the VQ codes [finetune/train.py:31-31]().
3.  Calculates labels such that the loss is only computed on the speech tokens (masking the text prompt) [finetune/train.py:42-47]().

### 2.2. LoRA Configuration
The `lora_config.py` file defines the target modules for adaptation. By default, it targets the attention and MLP projections: `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, and `down_proj` [finetune/configs/lora_config.py:9-12]().

**Entity Association: Training Components**

```mermaid
classDiagram
    class VieNeuDataset {
        +samples: list
        +tokenizer: AutoTokenizer
        +__getitem__(idx)
    }
    class TrainingConfig {
        +model: "VieNeu-TTS-0.3B"
        +max_steps: 5000
        +learning_rate: 2e-4
    }
    class Trainer {
        +model: PeftModel
        +args: TrainingArguments
        +train()
    }
    VieNeuDataset --> Trainer : "provides data"
    TrainingConfig --> Trainer : "configures"
    PeftModel --|> Trainer : "wrapped model"
```
Sources: [finetune/train.py:57-61](), [finetune/configs/lora_config.py:19-37](), [finetune/train.py:132-138]()

---

## 3. Execution and Notebook Usage

Users can execute the training pipeline via CLI or the provided Jupyter Notebook.

### 3.1. CLI Workflow
1.  **Setup**: `uv sync` [finetune/README.md:12-12]().
2.  **Filter**: `uv run python finetune/data_scripts/filter_data.py` [finetune/README.md:31-31]().
3.  **Encode**: `uv run python finetune/data_scripts/encode_data.py` [finetune/README.md:37-37]().
4.  **Train**: `uv run python finetune/train.py` [finetune/README.md:50-50]().

### 3.2. Colab / Notebook Workflow
The `finetune_VieNeu-TTS.ipynb` notebook provides a consolidated environment for:
- Installing dependencies (`transformers`, `peft`, `neucodec`) [finetune/finetune_VieNeu-TTS.ipynb:37-38]().
- Setting up the `sea-g2p` text engine [finetune/finetune_VieNeu-TTS.ipynb:71-87]().
- Downloading sample datasets from HuggingFace (e.g., `ngochuyen_voice`) [finetune/finetune_VieNeu-TTS.ipynb:138-175]().

Sources: [finetune/README.md:15-52](), [finetune/finetune_VieNeu-TTS.ipynb:1-121]()

---

## 4. Post-Training: Merging and Packaging

After training, the LoRA adapters must be merged into the base model for optimal inference performance or exported as standalone adapters.

### 4.1. Merging Weights
The `merge_lora.py` script combines the LoRA weights into the base model's architecture. This is recommended for production to avoid the overhead of loading adapters separately [finetune/README.md:135-144]().

**Function: `merge_lora`**
- Loads the base model in `float16` [finetune/merge_lora.py:9-14]().
- Attaches the adapter via `PeftModel.from_pretrained` [finetune/merge_lora.py:18-18]().
- Executes `model.merge_and_unload()` to bake weights [finetune/merge_lora.py:21-21]().

### 4.2. Voice Packaging (`voices.json`)
To make the fine-tuned model "portable," users should generate a `voices.json` file. This allows the `Vieneu` SDK to use the model without requiring the user to provide an external reference audio file [finetune/README.md:79-84]().

The `create_voices_json.py` script encodes a representative audio sample from the fine-tuned voice and stores its VQ codes and text in the JSON schema [finetune/README.md:99-105]().

**Workflow: Model Deployment**

```mermaid
graph LR
    A["LoRA Adapter"] --> B["merge_lora.py"]
    C["Base Model"] --> B
    B --> D["Merged Model"]
    E["Ref Audio"] --> F["create_voices_json.py"]
    F --> G["voices.json"]
    D --> H["HuggingFace Upload"]
    G --> H
```
Sources: [finetune/merge_lora.py:7-26](), [finetune/README.md:135-153]()

---

# Page: Custom Model Packaging and Usage

# Custom Model Packaging and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/gradio_main.py
- docs/CUSTOM_MODEL_USAGE.md
- finetune/create_voices_json.py
- src/vieneu/standard.py

</details>



This page provides technical documentation on packaging, uploading, and deploying custom fine-tuned models within the VieNeu-TTS ecosystem. It covers the transition from raw fine-tuning outputs to production-ready assets, including voice preset generation, HuggingFace integration, and UI-based loading with LMDeploy optimization.

## 1. Voice Preset Packaging

To make a custom model user-friendly, reference audio must be converted into speech tokens (codes) and stored in a `voices.json` file. This allows the system to load the voice without re-encoding the audio at every initialization.

### create_voices_json.py Implementation
The script `finetune/create_voices_json.py` automates the creation of these presets. It utilizes `DistillNeuCodec` to encode a reference `.wav` file into a list of integers that the LLM backbone understands.

**Key Logic:**
1.  **Codec Initialization**: Loads `DistillNeuCodec` from `neuphonic/distill-neucodec` [finetune/create_voices_json.py:56-59]().
2.  **Audio Processing**: Resamples audio to 16kHz mono using `librosa` [finetune/create_voices_json.py:63-64]().
3.  **Encoding**: The `codec.encode_code` method generates the reference tokens [finetune/create_voices_json.py:66-67]().
4.  **Serialization**: The tokens are flattened and stored in a JSON structure alongside the exact transcript [finetune/create_voices_json.py:70-85]().

**Sources:** [finetune/create_voices_json.py:1-112]()

---

## 2. Model Loading and Optimization Flow

VieNeu-TTS supports three primary custom model types: LoRA Adapters, Full Finetunes, and GGUF Quantized models [docs/CUSTOM_MODEL_USAGE.md:5-9](). The Gradio UI (`apps/gradio_main.py`) manages the lifecycle of these models, including a sophisticated merging and caching mechanism for LoRA adapters.

### LoRA Merging and LMDeploy Cache
When a user provides a LoRA adapter ID, the system performs an on-the-fly merge to enable high-speed inference via LMDeploy, which typically does not support dynamic LoRA loading for TTS backbones in the same way it does for text LLMs.

| Component | Entity/Function | Description |
| :--- | :--- | :--- |
| **Merge Manager** | `merged_models_cache/` | Local directory storing merged weights to avoid redundant computation [docs/CUSTOM_MODEL_USAGE.md:41-43](). |
| **Optimization** | `Optimize with LMDeploy` | A UI toggle that triggers the `FastVieNeuTTS` backend for custom models [docs/CUSTOM_MODEL_USAGE.md:34-35](). |
| **PEFT Integration** | `load_lora_adapter` | Standard engine method to apply LoRA weights to a PyTorch backbone [src/vieneu/standard.py:146-173](). |

### Data Flow: Custom Model Initialization
The following diagram illustrates how a Custom Model ID is processed from the UI to the inference engine.

**Custom Model Resolution Logic**
```mermaid
graph TD
    UI["Gradio UI (Custom Model Tab)"] -- "Input Repo ID" --> Factory["Vieneu() Factory"]
    Factory -- "Detect 'gguf' in ID" --> GGUF["Standard Engine (llama-cpp)"]
    Factory -- "Detect LoRA/Full" --> CheckCache{"Is Merged in Cache?"}
    
    CheckCache -- "Yes" --> LMDeploy["Fast Engine (LMDeploy)"]
    CheckCache -- "No" --> Merge["Merge LoRA + Base"]
    
    Merge --> SaveCache["Save to merged_models_cache/"]
    SaveCache --> LMDeploy
    
    subgraph Engines
        GGUF
        LMDeploy
    end
```
**Sources:** [apps/gradio_main.py:122-126](), [src/vieneu/standard.py:99-118](), [docs/CUSTOM_MODEL_USAGE.md:26-43]()

---

## 3. Deployment and Usage

### HuggingFace Integration
Custom models are typically hosted on HuggingFace. The system requires:
1.  **Model Weights**: `adapter_model.bin` (LoRA) or `model.safetensors` (Full).
2.  **Config Files**: `config.json`, `generation_config.json`, and `tokenizer.json`.
3.  **HF Token**: Required for Private Repositories, passed through the `hf_token` parameter in the `Vieneu` factory [docs/CUSTOM_MODEL_USAGE.md:31-32]().

### GGUF Custom Models
For CPU-bound environments, users can package their models in GGUF format. The `VieNeuTTS` class in `standard.py` automatically detects GGUF files and initializes the `llama_cpp.Llama` backend [src/vieneu/standard.py:99-118]().

**System Mapping: Natural Language to Code Entities**
| Natural Language Concept | Code Entity / Implementation |
| :--- | :--- |
| **Custom Model Loading** | `BaseVieneuTTS._load_backbone` [src/vieneu/standard.py:95]() |
| **LoRA Application** | `peft.PeftModel.from_pretrained` [src/vieneu/standard.py:165]() |
| **Reference Text Cache** | `apps.ui_utils.get_ref_text_cached` [apps/gradio_main.py:34]() |
| **Voice Resolution** | `BaseVieneuTTS._resolve_ref_voice` |

**Sources:** [src/vieneu/standard.py:95-173](), [docs/CUSTOM_MODEL_USAGE.md:54-64]()

---

## 4. Troubleshooting Custom Models

Common issues encountered when packaging or using custom models:

*   **LMDeploy Initialization Error**: Often caused by missing tokenizer files in the merged output. The recommended fix is deleting the specific folder in `merged_models_cache/` and re-attempting the load [docs/CUSTOM_MODEL_USAGE.md:68-72]().
*   **Audio Quality Mismatch**: If the generated voice is distorted, ensure the `Audio Reference` and `Text Reference` provided in the UI exactly match the audio used for the prompt [docs/CUSTOM_MODEL_USAGE.md:74-77]().
*   **Version Mismatch**: A LoRA trained on the 0.3B base model cannot be loaded onto the 0.5B base model [docs/CUSTOM_MODEL_USAGE.md:76-77]().

**Sources:** [docs/CUSTOM_MODEL_USAGE.md:66-88]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/vieneu/fast.py
- src/vieneu/standard.py
- src/vieneu/v3_turbo_serve/engine.py

</details>



This page covers advanced optimization techniques, streaming inference capabilities, and GPU acceleration configuration for VieNeu-TTS. These topics are essential for achieving maximum performance in production deployments or enabling real-time speech synthesis applications.

**Scope**: This document provides an overview of the three main advanced capabilities:
- **Performance Optimization** (see [Performance Optimization](#9.1)): Backend selection, caching strategies, and batch processing.
- **Streaming Inference** (see [Streaming Inference](#9.2)): Real-time audio generation with chunk-based processing.
- **GPU Acceleration** (see [GPU Acceleration](#9.3)): CUDA setup, Intel XPU, and backend-specific configurations.

For basic usage and model selection, see [Getting Started](#2). For deployment configuration, see [Deployment](#7).

---

## Optimization Architecture Overview

VieNeu-TTS provides multiple execution paths with different optimization strategies depending on the engine selected via the `Vieneu` factory.

### Standard and v3 Turbo Paths

The `VieNeuTTS` and `V3TurboVieNeuTTS` classes provide flexible implementations. `VieNeuTTS` supports both PyTorch and GGUF backends [src/vieneu/standard.py:15-19](). `V3TurboVieNeuTTS` focuses on the latest generation with support for ONNX (CPU) and PyTorch (GPU) [src/vieneu/v3_turbo.py:17-21]().

**Key characteristics**:
- **v3 Turbo**: Uses `V3TurboBatchEngine` for static batching and CUDA graph optimization [src/vieneu/v3_turbo_serve/engine.py:25-31]().
- **Standard**: Supports GGUF quantization via `llama-cpp-python` [src/vieneu/standard.py:99-118]().
- **Compilation**: Supports `torch.compile(mode='reduce-overhead')` when `VIENEU_COMPILE=1` is set [src/vieneu/standard.py:136-141]().

### Optimized GPU Path (FastVieNeuTTS)

The `FastVieNeuTTS` class uses LMDeploy's TurbomindEngine for GPU-accelerated inference. It implements advanced optimizations including prefix caching and KV quantization [src/vieneu/fast.py:15-33]().

**Key characteristics**:
- **LMDeploy**: Uses `TurbomindEngineConfig` for `tp` (tensor parallelism) and `quant_policy` [src/vieneu/fast.py:77-83]().
- **Triton**: JIT compilation for codec decoders via `_compile_codec_with_triton` [src/vieneu/fast.py:94-95]().
- **Batching**: Dynamic batching support up to `max_batch_size` [src/vieneu/fast.py:47]().

```mermaid
graph TB
    subgraph Standard_v3["Standard & v3 Turbo Paths"]
        VNT[VieNeuTTS<br/>standard.py]
        V3T[V3TurboVieNeuTTS<br/>v3_turbo.py]
        BatchEng["V3TurboBatchEngine<br/>v3_turbo_serve/engine.py"]
        CudaGraph["CudaGraphedFrame<br/>v3_turbo_serve/cudagraph.py"]
    end
    
    subgraph Optimized["FastVieNeuTTS (LMDeploy)"]
        FVNT[FastVieNeuTTS<br/>fast.py]
        LMDBackbone["TurbomindEngineConfig<br/>fast.py:77-83"]
        OptCodec["Triton-Compiled Codec<br/>_compile_codec_with_triton<br/>fast.py:94-95"]
    end
    
    subgraph Devices["Device Support"]
        CPU["CPU<br/>ONNX / GGUF"]
        GPU["NVIDIA GPU<br/>CUDA / Triton"]
        XPU["Intel GPU<br/>IPEX / torch.xpu"]
    end
    
    V3T --> BatchEng
    BatchEng --> CudaGraph
    FVNT --> LMDBackbone
    FVNT --> OptCodec
    
    VNT -.runs on.-> CPU
    V3T -.runs on.-> GPU
    FVNT -.requires.-> GPU
    
    style FVNT fill:#f9f9f9
    style V3T fill:#f9f9f9
```

**Diagram: Advanced Optimization Paths**

Sources: [src/vieneu/standard.py:15-141](), [src/vieneu/fast.py:15-95](), [src/vieneu/v3_turbo_serve/engine.py:25-41]().

---

## Key Optimization Concepts

### 1. CUDA Graph Optimization
In the v3 Turbo engine, `CudaGraphedFrame` captures the acoustic generation step into a static graph. This significantly reduces CPU overhead during the auto-regressive decoding loop [src/vieneu/v3_turbo_serve/engine.py:79-83](). It is automatically used when `use_cudagraph=True` and no repetition penalty is applied [src/vieneu/v3_turbo_serve/engine.py:98-100]().

### 2. Prefix Caching and KV Quantization
The Fast engine leverages LMDeploy to cache common prompt prefixes (like the system instruction) and quantize the KV cache (int4/int8) to save VRAM [src/vieneu/fast.py:77-83]().

### 3. Triton JIT Compilation
Codec decoding is accelerated by compiling PyTorch kernels into Triton kernels at runtime via `_compile_codec_with_triton` [src/vieneu/fast.py:9-11]().

### 4. Warmup Strategies
All engines implement a `_warmup_model()` method to initialize CUDA kernels and memory pools before the first user request, preventing "first-run latency" [src/vieneu/standard.py:58-70](), [src/vieneu/fast.py:97-105]().

Sources: [src/vieneu/v3_turbo_serve/engine.py:79-100](), [src/vieneu/fast.py:77-105](), [src/vieneu/standard.py:58-70]().

---

## Streaming Inference Mechanics

Streaming is implemented across backends using a chunk-based generation strategy.

- **Token Accumulation**: The system accumulates tokens in a `token_cache` until a meaningful chunk can be decoded [src/vieneu/fast.py:785-790]().
- **Chunk Thresholds**: Triggered by `streaming_frames_per_chunk` and `streaming_lookforward` parameters [src/vieneu/fast.py:42-43]().
- **Smooth Concatenation**: Uses `_linear_overlap_add` to prevent "pops" or "clicks" between streamed audio chunks [src/vieneu/fast.py:824-830]().

```mermaid
graph LR
    subgraph Pipeline["Streaming Pipeline"]
        Text["Text Chunks"]
        Tokens["Token Generator<br/>backbone.generate"]
        Cache["token_cache<br/>fast.py:785"]
        Threshold{"Threshold Met?<br/>frames > chunk + lookforward"}
        Decode["_decode<br/>Codec Decoder"]
        Overlap["_linear_overlap_add<br/>utils.py"]
    end
    
    Text --> Tokens --> Cache --> Threshold
    Threshold -->|Yes| Decode --> Overlap
    Threshold -->|No| Tokens
```

**Diagram: Streaming Token Flow**

Sources: [src/vieneu/fast.py:42-45, 785-830](), [src/vieneu/standard.py:34-38]().

---

## Detailed Topics

For in-depth information about specific optimization areas, refer to the following child pages:

- **[Performance Optimization](#9.1)**: Detail optimization strategies: LMDeploy prefix caching, KV quantization, Triton JIT compilation, CUDA graphs, `torch.compile`, and batch processing strategies.
- **[Streaming Inference](#9.2)**: Explain implementation across engines: token accumulation, chunk triggering thresholds, `_linear_overlap_add` for smooth concatenation, and the producer-consumer pattern.
- **[GPU Acceleration](#9.3)**: Document GPU setup: CUDA requirements, NVIDIA vs. Intel Arc XPU support, Apple Silicon MPS, and tensor parallelism (`tp`) settings.

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/vieneu/_v3_turbo_engine/modeling_v3_turbo.py
- src/vieneu/fast.py
- src/vieneu/v3_turbo_serve/batched_acoustic.py
- src/vieneu/v3_turbo_serve/batched_backbone.py
- src/vieneu/v3_turbo_serve/cudagraph.py
- src/vieneu/v3_turbo_serve/engine.py

</details>



## Purpose and Scope

This document details performance optimization strategies for VieNeu-TTS to maximize inference throughput and minimize latency across GPU and CPU hardware. It focuses on configuration options for the `FastVieNeuTTS` class (LMDeploy backend), the `V3TurboBatchEngine` (v3 Turbo), and system-wide optimizations including Triton compilation, CUDA graphs, KV cache quantization, and batch processing strategies.

---

## Optimization Architecture Overview

VieNeu-TTS provides several engines with distinct optimization capabilities tailored to specific hardware targets:

```mermaid
graph TB
    subgraph "V3TurboBatchEngine (v3 Turbo)"
        V3_BB["BatchedBackbone<br/>(Qwen3)"]
        V3_CG["CudaGraphedFrame<br/>(Acoustic Step)"]
        V3_AC["Batched Acoustic<br/>Autoregression"]
        V3_BB --> V3_AC
        V3_AC --> V3_CG
    end
    
    subgraph "FastVieNeuTTS (v2 Fast)"
        LMDP["LMDeploy Backend<br/>TurbomindEngine"]
        TRITON["Triton-Compiled Codec"]
        CACHE["KV Prefix Caching"]
        LMDP --> CACHE
        TRITON --> LMDP
    end
    
    subgraph "Optimization Layers"
        L1["Layer 1: Engine Optimization<br/>(LMDeploy / CUDA Graphs)"]
        L2["Layer 2: Codec Acceleration<br/>(Triton / ONNX)"]
        L3["Layer 3: Memory Optimization<br/>(KV Quantization)"]
        L4["Layer 4: Throughput Optimization<br/>(Static/Dynamic Batching)"]
        L5["Layer 5: Runtime Optimization<br/>(torch.compile / Warmup)"]
    end
    
    V3TurboBatchEngine --> L1
    FastVieNeuTTS --> L1
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
```

**Sources:** [src/vieneu/fast.py:15-63](), [src/vieneu/v3_turbo_serve/engine.py:25-32](), [src/vieneu/v3_turbo_serve/cudagraph.py:20-53]()

---

## LMDeploy and KV Quantization

The `FastVieNeuTTS` class utilizes LMDeploy's `TurbomindEngine` for GPU acceleration, offering advanced KV cache management.

### TurbomindEngine Configuration
The engine is initialized with specific performance flags in `_load_backbone_lmdeploy`:
- **`cache_max_entry_count`**: Controls the fraction of GPU VRAM allocated for the KV cache (default 0.3) [src/vieneu/fast.py:78]().
- **`quant_policy`**: Enables KV cache compression. `quant_policy=8` uses 8-bit quantization to reduce memory footprint by ~40% with minimal quality loss [src/vieneu/fast.py:82]().
- **`enable_prefix_caching`**: Reuses KV cache for common prompt prefixes (e.g., reference voice tokens), significantly speeding up multi-turn generation [src/vieneu/fast.py:80]().

### Configuration Mapping

| Parameter | Code Entity | Role |
|-----------|-------------|------|
| Memory Utility | `memory_util` | VRAM allocation for KV cache [src/vieneu/fast.py:78]() |
| Tensor Parallel | `tp` | Multi-GPU distribution [src/vieneu/fast.py:79]() |
| Quantization | `quant_policy` | 0=FP16, 8=Int8 KV cache [src/vieneu/fast.py:82]() |

**Sources:** [src/vieneu/fast.py:64-90]()

---

## v3 Turbo: CUDA Graphs and Batched Serving

The v3 Turbo engine introduces `V3TurboBatchEngine` for high-throughput static batching.

### CUDA Graph Optimization
In `v3_turbo_serve/cudagraph.py`, the per-frame acoustic step is captured as a `torch.cuda.CUDAGraph`. This eliminates the Python dispatch overhead of the ~16 autoregressive steps required per audio frame.

- **Implementation**: `CudaGraphedFrame` captures the `generate_frame_batched` kernel [src/vieneu/v3_turbo_serve/cudagraph.py:20-53]().
- **Usage**: The graph is replayed via `graph.replay()` in the main generation loop, advancing $B$ sequences simultaneously with a single kernel launch [src/vieneu/v3_turbo_serve/cudagraph.py:59]().
- **Constraint**: CUDA graphs are incompatible with dynamic `repetition_penalty` (penalty > 1.0) because the penalty requires dynamic history tracking that cannot be baked into a static graph [src/vieneu/v3_turbo_serve/engine.py:98-100]().

### Batched Backbone
The `BatchedBackbone` class manages the Qwen3 semantic backbone for the batch. It uses left-padding to right-align tokens, ensuring RoPE (Rotary Positional Embeddings) are correctly applied to the last generated token across varying prompt lengths [src/vieneu/v3_turbo_serve/batched_backbone.py:32-49]().

**Sources:** [src/vieneu/v3_turbo_serve/engine.py:71-100](), [src/vieneu/v3_turbo_serve/cudagraph.py:1-61](), [src/vieneu/v3_turbo_serve/batched_backbone.py:20-65]()

---

## Codec Acceleration: Triton and JIT

### Triton JIT Compilation
For GPU-based codecs (`NeuCodec`, `DistillNeuCodec`), the `_compile_codec_with_triton` utility applies `torch.compile(mode='reduce-overhead')` to the decoder's residual blocks.

```python
# src/vieneu/fast.py:94-95
if enable_triton and not getattr(self, "_is_onnx_codec", False) and codec_device != "cpu":
    self._triton_enabled = _compile_codec_with_triton(self.codec)
```

This compilation reduces the overhead of small kernel launches within the convolutional layers of the codec [src/vieneu/fast.py:94-95]().

### `VIENEU_COMPILE`
System-wide `torch.compile` can be activated via the `VIENEU_COMPILE` environment variable. When set, the engine applies `torch.compile` to the backbone models to fuse kernels and optimize the compute graph for the specific GPU architecture.

**Sources:** [src/vieneu/fast.py:91-95](), [src/vieneu/utils.py:1-10]() (referenced utility)

---

## Model Warmup and Batch Strategies

### `_warmup_model`
To prevent "first-request latency," both `FastVieNeuTTS` and standard engines implement a warmup phase. This pre-runs a dummy inference to:
1. Initialize CUDA contexts.
2. Trigger JIT compilation (Triton/Torch).
3. Populate the LMDeploy KV cache [src/vieneu/fast.py:97-106]().

### Batch Processing Pipeline
The `FastVieNeuTTS.infer_batch` method implements dynamic batching with memory safety:

```mermaid
graph LR
    Texts["Input Texts"] --> Split["Chunking<br/>(normalize_to_chunks)"]
    Split --> BatchLoop["Mini-Batch Loop<br/>(max_batch_size)"]
    BatchLoop --> LMDeploy["TurbomindEngine<br/>Parallel Gen"]
    LMDeploy --> ParallelDecode["_decode_batch<br/>(ThreadPoolExecutor)"]
    ParallelDecode --> Final["Concatenated Audio"]
```

- **Mini-Batching**: Chunks are processed in groups of `max_batch_size` to prevent VRAM overflow [src/vieneu/fast.py:148-150]().
- **Parallel Decoding**: Decoded audio tokens are converted to waveforms using a `ThreadPoolExecutor` to parallelize the codec decoding across CPU cores or GPU streams [src/vieneu/fast.py:633-661]() (referenced logic).

**Sources:** [src/vieneu/fast.py:97-106](), [src/vieneu/fast.py:148-153]()

---

## Optimization Monitoring

The `get_optimization_stats` method provides visibility into the active optimization layers:

| Stat | Description |
|------|-------------|
| `triton_enabled` | Boolean indicating if Triton kernels are active [src/vieneu/fast.py:856-869](). |
| `kv_quant` | The active quantization policy (0, 4, or 8) [src/vieneu/fast.py:856-869](). |
| `cached_references` | Number of pre-encoded voice prompts in memory [src/vieneu/fast.py:856-869](). |

**Sources:** [src/vieneu/fast.py:856-869]()

---

# Page: Streaming Inference

# Streaming Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/gradio_main.py
- apps/web_stream.py
- client/client.html
- src/vieneu/fast.py
- src/vieneu/remote.py
- src/vieneu/standard.py
- src/vieneu_utils/url_extract.py

</details>



## Purpose and Scope

Streaming inference in VieNeu-TTS enables real-time audio generation with low latency by yielding audio chunks progressively as text is processed. This avoids the "wait-until-finished" delay typical of batch synthesis.

This document details the implementation of streaming across the various backends, including token accumulation strategies, overlap-add mechanics for smooth concatenation, and the producer-consumer pattern used in the Gradio UI and FastAPI server.

---

## Streaming Architecture

The system utilizes a chunk-based processing pipeline where speech tokens are generated by the backbone (LLM) and accumulated in a `token_cache`. Once a threshold is reached, a window of tokens is sent to the codec for decoding.

```mermaid
graph TB
    subgraph "Input & Prompt"
        Text["Input Text"]
        RefCodes["ref_codes"]
        Format["_format_prompt()"]
    end
    
    subgraph "Token Streaming Engine"
        Backbone["Backbone Engine<br/>(GGUF / LMDeploy / V3 Turbo)"]
        TokenCache["token_cache[]"]
        Threshold["Trigger Threshold:<br/>frames_per_chunk + lookforward"]
    end
    
    subgraph "Audio Synthesis"
        Window["Token Window Extraction<br/>(lookback + chunk + lookforward)"]
        Codec["_decode()<br/>(NeuCodec / ONNX)"]
        AudioCache["audio_cache[]"]
    end
    
    subgraph "Smoothing & Output"
        OLA["_linear_overlap_add()"]
        Yield["yield audio_chunk"]
    end
    
    Text --> Format
    RefCodes --> Format
    Format --> Backbone
    Backbone -->|"Stream tokens"| TokenCache
    TokenCache --> Threshold
    Threshold -->|"Threshold met"| Window
    Window --> Codec
    Codec --> AudioCache
    AudioCache --> OLA
    OLA --> Yield
    Yield -.->|"Next iteration"| Threshold
```

**Diagram: Streaming pipeline from text to progressive audio chunks.**

**Sources:** [src/vieneu/standard.py:331-417](), [src/vieneu/fast.py:749-836]()

---

## Chunking Parameters and Thresholds

Each engine defines specific constants to control the streaming behavior. These parameters balance the trade-off between latency (time to first sound) and audio quality (context for the codec).

| Parameter | Standard (GGUF) | Fast (LMDeploy) | Remote (SSE) | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `streaming_frames_per_chunk` | 25 | 50 | 10 | Frames decoded per yielded chunk |
| `streaming_lookforward` | 10 | 5 | 5 | Future frames used for context |
| `streaming_lookback` | 100 | 50 | 50 | Past frames used for context |
| `streaming_overlap_frames` | 1 | 1 | 1 | Frames used for blending |
| `hop_length` | 480 | 480 | 480 | Samples per frame (24kHz / 50fps) |

The trigger condition for decoding a new chunk is typically:
`len(token_cache) >= streaming_frames_per_chunk + streaming_lookforward`.

**Sources:** [src/vieneu/standard.py:34-38](), [src/vieneu/fast.py:41-45](), [src/vieneu/remote.py:37-38]()

---

## Smooth Concatenation: Linear Overlap-Add

To prevent audible "clicks" or discontinuities between chunks, the system uses `_linear_overlap_add`. This utility blends overlapping audio segments using a triangular weighting window.

### Implementation Logic
1. **Weighted Accumulation**: Each audio frame is multiplied by a triangular weight (peaking at the center).
2. **Buffer Striding**: Frames are placed in a global buffer at intervals defined by `streaming_stride_samples`.
3. **Normalization**: The accumulated audio is divided by the accumulated weights to ensure consistent volume.

```python
# Conceptual logic from src/vieneu/utils.py
# out: accumulated audio, sum_weight: accumulated weights
# stride: streaming_frames_per_chunk * hop_length
for i, frame in enumerate(frames):
    offset = i * stride
    weight = np.linspace(0, 1, len(frame)) # Simplified triangular logic
    out[offset:offset+len(frame)] += frame * weight
    sum_weight[offset:offset+len(frame)] += weight
return out / sum_weight
```

**Sources:** [src/vieneu/utils.py:17-41](), [src/vieneu/standard.py:38-39]()

---

## Gradio UI Streaming (Producer-Consumer)

The Gradio interface in `apps/gradio_main.py` uses a multi-threaded approach to ensure the UI remains responsive while audio is generated and buffered.

### Data Flow
1. **Producer Thread**: Runs `tts.infer_stream()`. It pushes generated audio chunks into an `audio_queue`.
2. **Consumer (Main Thread)**: Monitors the `audio_queue`.
3. **Pre-buffering**: The consumer waits until 3 chunks are available before yielding to the UI to prevent stuttering.
4. **Crossfading**: The `producer_thread` applies a 30ms crossfade between chunks generated from different text segments.

```mermaid
sequenceDiagram
    participant UI as Gradio UI
    participant Q as audio_queue
    participant P as producer_thread
    participant TTS as Engine.infer_stream()

    UI->>P: Start Thread
    loop Text Chunks
        P->>TTS: Request Stream
        TTS-->>P: Audio Chunk
        P->>P: Apply Crossfade
        P->>Q: put(audio_chunk)
    end
    Note over UI,Q: Wait for PRE_BUFFER_SIZE (3)
    Q-->>UI: yield (SR, Audio)
```

**Diagram: Gradio Producer-Consumer synchronization.**

**Sources:** [apps/gradio_main.py:477-588](), [apps/gradio_main.py:544-555]()

---

## Web and Remote Streaming

### SSE Streaming (`web_stream.py`)
The `vieneu-stream` server utilizes FastAPI's `StreamingResponse` to deliver audio over HTTP. It wraps the `tts.infer_stream` generator, converting `float32` audio to `pcm16` bytes on the fly.

**Sources:** [apps/web_stream.py:176-209](), [apps/web_stream.py:171-174]()

### Remote SSE Parsing (`remote.py`)
The `RemoteVieNeuTTS` engine acts as a client to an OpenAI-compatible API. It parses Server-Sent Events (SSE) to reconstruct the token stream:
1. It connects to the `/chat/completions` endpoint with `stream=True`.
2. It iterates over lines starting with `data: `.
3. It accumulates tokens and triggers the same window-based decoding logic used in local engines.

**Sources:** [src/vieneu/remote.py:100-150](), [src/vieneu/remote.py:134-145]()

### URL Extraction to Stream
The web server includes a utility to extract text from URLs (via `trafilatura`) and immediately pipe it into the streaming inference engine, allowing users to "listen" to web articles in real-time.

**Sources:** [src/vieneu_utils/url_extract.py:8-59](), [apps/web_stream.py:130-142]()

---

# Page: GPU Acceleration

# GPU Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/gradio_xpu.py
- pyproject.toml
- run_xpu.bat
- src/vieneu/core_xpu.py
- src/vieneu/fast.py
- src/vieneu/utils.py

</details>



## Purpose and Scope

This page documents GPU acceleration capabilities in VieNeu-TTS, covering hardware requirements, software setup, backend-specific implementations (CUDA, XPU, MPS), and optimization techniques. GPU acceleration is essential for high-throughput batch generation and low-latency streaming, particularly when using the `FastVieNeuTTS` engine with LMDeploy or the `XPUVieNeuTTS` engine for Intel hardware.

---

## Hardware and Driver Requirements

### NVIDIA GPUs (CUDA)
VieNeu-TTS GPU acceleration is optimized for NVIDIA GPUs with CUDA compute capability 7.0+.

| GPU Series | Compute Capability | Recommended | Notes |
|------------|-------------------|-------------|-------|
| RTX 40xx/50xx | 8.9 / 10.0 | ✅ Excellent | Optimal bfloat16 performance |
| RTX 30xx | 8.6 | ✅ Good | Requires CUDA 12.8 drivers |
| RTX 20xx | 7.5 | ⚠️ Limited | Basic acceleration, no bfloat16 optimization |

**Requirements:**
- **CUDA Toolkit:** Version **12.8** is required for the LMDeploy backend [pyproject.toml:21]().
- **VRAM:** 4GB minimum (v3 Turbo / 0.3B Q4), 8GB+ recommended for 0.5B models and batching.

### Intel Arc GPUs (XPU)
Supported via the `XPUVieNeuTTS` backend using native PyTorch `torch.xpu` [src/vieneu/core_xpu.py:15-19](). Requires Intel oneAPI Base Toolkit and compatible drivers.

### Apple Silicon (MPS)
Supported via the `Standard` engine using `torch.backends.mps`. The system automatically detects MPS availability when the device is set to `mps` [src/vieneu/utils.py:21-22]().

**Sources:** [pyproject.toml:13-22](), [src/vieneu/utils.py:12-25](), [src/vieneu/core_xpu.py:48-50]()

---

## GPU-Accelerated Architecture

The following diagram maps the high-level GPU acceleration concepts to specific code entities and backends.

### Acceleration Logic Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq["Inference Request"]
    end

    subgraph "Code Entity Space (Backends)"
        FastTTS["FastVieNeuTTS (LMDeploy)"]
        XPUTTS["XPUVieNeuTTS (Intel)"]
        StandardTTS["VieNeuTTS (PyTorch/CUDA/MPS)"]
    end

    subgraph "GPU Optimization Entities"
        LMDeploy["TurbomindEngine<br/>(lmdeploy.pipeline)"]
        TritonJIT["_compile_codec_with_triton"]
        XPUAutocast["torch.xpu.autocast<br/>(bfloat16)"]
        PrefixCache["_ref_cache<br/>(Prefix Caching)"]
    end

    UserReq --> FastTTS
    UserReq --> XPUTTS
    UserReq --> StandardTTS

    FastTTS --> LMDeploy
    FastTTS --> TritonJIT
    FastTTS --> PrefixCache
    XPUTTS --> XPUAutocast
    StandardTTS --> TritonJIT
```
**Sources:** [src/vieneu/fast.py:15-18](), [src/vieneu/core_xpu.py:15-19](), [src/vieneu/utils.py:75-78]()

---

## Backend Implementations

### Fast Engine (LMDeploy & CUDA)
`FastVieNeuTTS` leverages LMDeploy's `TurbomindEngine` for state-of-the-art inference speed on NVIDIA hardware [src/vieneu/fast.py:17-18]().

*   **Tensor Parallelism (`tp`):** Allows splitting the model across multiple GPUs [src/vieneu/fast.py:27]().
*   **KV Cache Quantization (`quant_policy`):** Supports `int8` (policy 8) or `int4` (policy 4) to reduce VRAM usage [src/vieneu/fast.py:29]().
*   **Prefix Caching:** Enabled via `enable_prefix_caching` to reuse KV caches for speaker prompts [src/vieneu/fast.py:28]().
*   **Precision:** Uses `bfloat16` by default for the backbone [src/vieneu/fast.py:81]().

### XPU Engine (Intel Arc)
`XPUVieNeuTTS` is a specialized implementation for Intel GPUs [src/vieneu/core_xpu.py:15-19]().

*   **Native XPU:** Uses `torch.xpu` for all operations [src/vieneu/core_xpu.py:63]().
*   **BFloat16 Optimization:** Specifically loads the backbone in `torch.bfloat16` and uses `torch.xpu.autocast` during inference for peak performance [src/vieneu/core_xpu.py:59-63](), [src/vieneu/core_xpu.py:97]().
*   **Memory Management:** Explicitly calls `torch.xpu.synchronize()` and `torch.xpu.empty_cache()` after generation to prevent fragmentation [src/vieneu/core_xpu.py:114-116]().

### Triton Codec Acceleration
For PyTorch-based codecs (`NeuCodec`, `DistillNeuCodec`), VieNeu-TTS uses Triton JIT to compile residual blocks, significantly reducing decoding latency [src/vieneu/utils.py:75-78]().

*   **Target:** `codec.dec.resblocks[2].forward` [src/vieneu/utils.py:89-96]().
*   **Mode:** `reduce-overhead` with `dynamic=True` [src/vieneu/utils.py:94-95]().

**Sources:** [src/vieneu/fast.py:64-89](), [src/vieneu/core_xpu.py:90-118](), [src/vieneu/utils.py:75-106]()

---

## Configuration and Setup

### Windows XPU Setup
Intel GPU users must follow a specific installation path using provided scripts:
1.  **Dependencies:** `requirements_xpu.txt` (contains Intel-specific torch/ipex).
2.  **Environment:** `setup_xpu_uv.bat` creates the `.xpu_venv`.
3.  **Execution:** `run_xpu.bat` launches the UI with the necessary Intel DLL paths [run_xpu.bat:1-5](), [apps/gradio_xpu.py:5-11]().

### CUDA Dependency Management
The `pyproject.toml` defines specific indices for CUDA 12.8 wheels to ensure compatibility with LMDeploy [pyproject.toml:19-23]().

```toml
[[tool.uv.index]]
name = "pytorch"
url = "https://download.pytorch.org/whl/cu128"
explicit = true
```
**Sources:** [pyproject.toml:19-23](), [apps/gradio_xpu.py:5-13]()

---

## Memory and Performance Tuning

### Memory Utilization
In the Fast engine, `memory_util` (default `0.3`) dictates the percentage of VRAM allocated for the KV cache [src/vieneu/fast.py:26](). Higher values allow for longer context and larger batches but increase the risk of OOM.

### GPU Data Flow
The following diagram illustrates how data moves through GPU memory during a typical inference cycle.

```mermaid
sequenceDiagram
    participant CPU as "Host (CPU)"
    participant VRAM as "Device (VRAM)"
    participant Engine as "Inference Engine"

    CPU->>VRAM: Load Weights (bfloat16)
    CPU->>VRAM: Upload Phoneme IDs
    VRAM->>Engine: Generate Tokens (Autocast)
    Engine->>VRAM: Extract Speech Tokens
    VRAM->>VRAM: Codec Decode (Triton/CUDA)
    VRAM->>CPU: Download Waveform (numpy)
    VRAM->>VRAM: torch.cuda.empty_cache()
```
**Sources:** [src/vieneu/fast.py:107-124](), [src/vieneu/core_xpu.py:90-118](), [src/vieneu/utils.py:75-97]()

### Summary Table: Optimization Settings

| Setting | Backend | Effect |
|---------|---------|--------|
| `tp` | Fast | Tensor Parallelism (multi-GPU) |
| `memory_util` | Fast | KV Cache VRAM allocation ratio |
| `quant_policy` | Fast | KV Cache quantization (0=none, 4=int4, 8=int8) |
| `enable_triton` | Fast/Standard | Compiles Codec layers for speed |
| `autocast` | XPU | Native Intel bfloat16 acceleration |

**Sources:** [src/vieneu/fast.py:20-33](), [src/vieneu/core_xpu.py:97-98]()

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- tests/test_engine_fast.py
- tests/test_engine_remote.py
- tests/test_engine_standard.py
- tests/test_engine_turbo.py
- tests/test_factory.py
- tests/test_utils.py

</details>



This page documents the testing infrastructure and Continuous Integration (CI) pipelines for VieNeu-TTS. The project employs a comprehensive test suite covering all inference engines, utility functions, and factory patterns to ensure reliability across different hardware backends.

For details on individual test implementations, see [Test Suite](#10.1).
For details on automated workflows and package publishing, see [CI/CD and Release](#10.2).

---

## Testing Infrastructure Overview

VieNeu-TTS uses `pytest` as its primary testing framework, integrated with the `uv` package manager for deterministic environment execution. The test suite is designed to validate the core TTS pipeline, from text normalization to audio waveform generation, across multiple engine variants.

### Test Architecture and Code Entities

The following diagram bridges the testing logic to the specific code entities and engine implementations they validate.

**Testing to Code Mapping**

```mermaid
graph TD
    subgraph "Test Suite (tests/)"
        T_Factory["test_factory.py"]
        T_Remote["test_engine_remote.py"]
        T_Standard["test_engine_standard.py"]
        T_Turbo["test_engine_turbo.py"]
        T_Fast["test_engine_fast.py"]
        T_Utils["test_utils.py"]
    end

    subgraph "Engine Implementations (vieneu/)"
        Factory["factory.py: Vieneu()"]
        Remote["remote.py: RemoteVieNeuTTS"]
        Standard["standard.py: VieNeuTTS"]
        Turbo["turbo.py: TurboVieNeuTTS"]
        Fast["fast.py: FastVieNeuTTS"]
    end

    subgraph "Utility Layer (vieneu_utils/)"
        CUtils["core_utils.py"]
        PUtils["phonemize_text.py"]
    end

    T_Factory --> Factory
    T_Remote --> Remote
    T_Standard --> Standard
    T_Turbo --> Turbo
    T_Fast --> Fast
    T_Utils --> CUtils
    T_Utils --> PUtils

    Standard -.inherits.-> Base["base.py: BaseVieneuTTS"]
    Remote -.inherits.-> Base
```

Sources: [tests/test_factory.py:18-49](), [tests/test_engine_remote.py:6-14](), [tests/test_engine_standard.py:6-56](), [tests/test_engine_turbo.py:16-37]()

---

## Test Suite

The test suite is located in the `tests/` directory and covers functional testing, unit testing for utilities, and mock-based testing for heavy model components. Because the models require significant VRAM/RAM, tests frequently use `unittest.mock` to simulate model outputs and codec behavior without loading multi-gigabyte weights.

### Key Test Components

| Test File | Target Component | Coverage Description |
|-----------|------------------|----------------------|
| `test_factory.py` | `Vieneu()` factory | Validates that the factory returns the correct class instance for each `mode` (turbo, fast, remote, etc.). |
| `test_engine_standard.py` | `VieNeuTTS` | Tests GGUF/PyTorch initialization, inference, and LoRA adapter loading/unloading. |
| `test_engine_remote.py` | `RemoteVieNeuTTS` | Validates API prompt formatting and asynchronous chunk inference via `aiohttp`. |
| `test_engine_turbo.py` | `TurboVieNeuTTS` | Tests ONNX session management, voice cloning encoding, and GGUF backbone integration. |
| `test_utils.py` | `vieneu.utils` | Validates audio processing logic like `_linear_overlap_add` and text chunking. |

For details, see [Test Suite](#10.1).

Sources: [tests/test_factory.py:20-53](), [tests/test_engine_standard.py:61-96](), [tests/test_engine_remote.py:21-66](), [tests/test_engine_turbo.py:36-131](), [tests/test_utils.py:24-82]()

---

## CI/CD and Release

The project uses GitHub Actions to automate testing and deployment. The CI pipeline ensures that every push or pull request to the `main` branch maintains code quality across supported Python versions.

### CI Workflow Pipeline

The `ci.yml` workflow manages the automated testing lifecycle.

**CI Pipeline Flow**

```mermaid
graph LR
    Push["Push / PR to main"] --> SetupUV["setup-uv (Actions)"]
    SetupUV --> Matrix["Matrix: Python 3.11, 3.12"]
    Matrix --> Sync["uv sync --group dev"]
    Sync --> InstallTorch["Install CPU PyTorch"]
    InstallTorch --> Pytest["uv run pytest -v"]
    Pytest --> Status["CI Status Result"]
```

### Automation Components

- **Automated Testing**: Triggered on every push to `main` and pull requests. It runs the full suite using CPU-only dependencies to minimize runner overhead.
- **Dependency Management**: Uses `uv.lock` to ensure deterministic builds in the CI environment.
- **Release Management**: A dedicated `release.yml` handles the publishing of the `vieneu` package to PyPI when a new release is tagged.

For details, see [CI/CD and Release](#10.2).

Sources: [.github/workflows/ci.yml:3-32]()

---

## Benchmarking

Beyond functional testing, the repository includes infrastructure for measuring Real-Time Factor (RTF) and latency. This is primarily handled via `benchmark.py` (referenced in the test guides), which evaluates the performance of different backends (Standard vs. Fast vs. Turbo) on specific hardware targets.

### Performance Metrics
- **RTF (Real-Time Factor)**: Ratio of processing time to the duration of generated audio.
- **First Token Latency**: Time from text input to the first audio chunk generated (critical for streaming).
- **Memory Footprint**: Peak VRAM/RAM usage during batched inference.

Sources: [tests/test_engine_fast.py:35-42](), [tests/test_engine_standard.py:77-84]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tests/README.md
- tests/test_base_utils.py
- tests/test_engine_fast.py
- tests/test_engine_remote.py
- tests/test_engine_standard.py
- tests/test_engine_turbo.py
- tests/test_factory.py
- tests/test_utils.py

</details>



The VieNeu-TTS test suite provides a comprehensive infrastructure for verifying the integrity of the inference engines, text processing utilities, and audio post-processing pipelines. It utilizes `pytest` as the primary test runner and includes specialized benchmarking tools for performance measurement.

## Test Infrastructure

The testing environment is managed via `uv`, ensuring deterministic dependency resolution and consistent execution across different platforms.

### Execution
To run the full test suite, execute the following command from the project root:
```bash
uv run pytest
```
This command triggers automatic discovery of all files matching the `test_*.py` pattern within the `tests/` directory [tests/README.md:9-13]().

### Test Suite Organization
The test directory is organized into specialized suites targeting specific layers of the SDK:

| Test File | Target Component | Key Verification |
|:---|:---|:---|
| `test_factory.py` | `Vieneu()` factory | Mode-to-class mapping and invalid mode handling. |
| `test_engine_standard.py` | `VieNeuTTS` | GGUF/Torch loading, LoRA adapters, and batch inference. |
| `test_engine_turbo.py` | `TurboVieNeuTTS` | ONNX sessions, Llama-cpp integration, and voice cloning. |
| `test_engine_fast.py` | `FastVieNeuTTS` | LMDeploy pipeline integration and batched generation. |
| `test_engine_remote.py` | `RemoteVieNeuTTS` | API client formatting, SSE parsing, and async requests. |
| `test_utils.py` | Core Utilities | Text chunking, overlap-add (OLA), and speech token extraction. |
| `test_base_utils.py` | `BaseVieneuTTS` | Device normalization and data type conversion (Tensor/NumPy). |

**Sources:** [tests/README.md:17-27](), [tests/test_factory.py:1-54]()

---

## Engine Test Implementation

Inference engines are tested using a combination of `unittest.mock` and `pytest` fixtures to simulate heavy dependencies (like `torch`, `lmdeploy`, or `llama-cpp-python`) without requiring a GPU or large model weights in the CI environment.

### Standard and Turbo Engines
The `test_engine_standard.py` and `test_engine_turbo.py` suites focus on the pipeline that transforms text into speech tokens and subsequently into waveforms.

**Key Logic Verified:**
1.  **Initialization:** Ensures the correct backbone (GGUF vs PyTorch) is loaded based on the `gguf_filename` parameter [tests/test_engine_standard.py:61-64, 100-107]().
2.  **Prompt Formatting:** Verifies that `<|TEXT_PROMPT_START|>` and `<|SPEECH_GENERATION_START|>` tags are correctly injected [tests/test_engine_remote.py:21-32]().
3.  **Voice Cloning:** Tests the `encode_reference` method to ensure audio is correctly processed into 128-dim embeddings (Turbo) or NeuCodec codes (Standard) [tests/test_engine_turbo.py:121-131](), [tests/test_engine_standard.py:108-115]().
4.  **LoRA Management:** Validates the loading and unloading of PEFT adapters [tests/test_engine_standard.py:85-96]().

### Remote Engine
The `RemoteVieNeuTTS` tests simulate the OpenAI-compatible API interaction using `AsyncMock` for `aiohttp` sessions.

**Data Flow Verification:**
1.  **Async Inference:** Mocks the `async with session.post` pattern to verify that the client correctly parses the JSON response containing `<|speech_xx|>` tokens [tests/test_engine_remote.py:46-66]().
2.  **Phoneme Resolution:** Ensures the client resolves reference phonemes locally before sending the request to the remote server [tests/test_engine_remote.py:21-32]().

**Sources:** [tests/test_engine_standard.py:9-40](), [tests/test_engine_turbo.py:18-32](), [tests/test_engine_remote.py:8-19]()

---

## Utilities and Base Classes

The system relies on robust utilities for handling audio continuity and text normalization.

### Audio Post-Processing
Tests in `test_utils.py` verify the mathematical correctness of audio merging techniques:
-   **Linear Overlap-Add (OLA):** Verifies that `_linear_overlap_add` produces the correct output length: `stride * (len(frames) - 1) + frame_len` [tests/test_utils.py:24-39]().
-   **Crossfading:** Ensures that `join_audio_chunks` correctly applies crossfades between chunks to prevent audible clicks, specifically checking that the mid-point of a crossfade results in a 0.5 amplitude gain [tests/test_utils.py:58-69]().

### Text Chunking
The `split_text_into_chunks` function is tested against various edge cases, including:
-   **Character Limits:** Ensuring chunks do not exceed `max_chars` [tests/test_utils.py:8-14]().
-   **Paragraph Preservation:** Ensuring double-newlines act as hard boundaries for chunking [tests/test_utils.py:15-21]().

### System-to-Code Entity Mapping

The following diagram bridges the high-level testing concepts to the specific code entities responsible for them.

**Testing Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Test Runner"]
        B["Mocking Layer"]
        C["Inference Test"]
        D["Utility Test"]
    end

    subgraph "Code Entity Space"
        A -->|"executes"| E["uv run pytest"]
        B -->|"implements"| F["unittest.mock.patch"]
        B -->|"implements"| G["pytest.fixture"]
        C -->|"validates"| H["BaseVieneuTTS._format_prompt"]
        C -->|"validates"| I["BaseVieneuTTS._decode"]
        D -->|"validates"| J["_linear_overlap_add"]
        D -->|"validates"| K["split_text_into_chunks"]
    end
```
**Sources:** [tests/README.md:1-28](), [tests/test_utils.py:1-82](), [tests/test_base_utils.py:11-18]()

---

## Benchmarking

Beyond functional testing, the repository includes `tests/benchmark.py` for measuring the efficiency of the inference engines.

### Key Metrics
1.  **RTF (Real-Time Factor):** Calculated as `Total Audio Duration / Inference Time`. An RTF > 1.0 indicates faster-than-real-time performance.
2.  **First Token Latency:** The time elapsed between the inference call and the generation of the first audio chunk (critical for streaming applications).

### Data Flow for RTF Measurement
```mermaid
sequenceDiagram
    participant B as benchmark.py
    participant F as Vieneu Factory
    participant E as Engine (e.g., FastVieNeuTTS)
    
    B->>F: Vieneu(mode="fast")
    F->>E: Initialize Engine
    B->>E: infer(text="benchmark text")
    Note over E: Start Timer
    E->>E: _format_prompt()
    E->>E: generate_tokens()
    E->>E: _decode()
    Note over E: End Timer
    E-->>B: audio (numpy array)
    B->>B: Calculate RTF (len(audio)/sr) / time
```
**Sources:** [tests/README.md:27](), [tests/test_engine_fast.py:28-33](), [tests/test_utils.py:43-49]()

## Test Configuration and Device Normalization

The `test_base_utils.py` suite ensures that the SDK correctly identifies and maps hardware strings to backend-compatible identifiers.

-   **Device Mapping:** Maps "GPU" or "cuda:0" to "cuda", and validates "mps" (Apple Silicon) or "xpu" (Intel Arc) [tests/test_base_utils.py:21-33]().
-   **Type Safety:** The `to_list` helper in `BaseVieneuTTS` is tested to ensure it can flatten and convert `torch.Tensor`, `numpy.ndarray`, and standard Python lists into a uniform format for the tokenizer [tests/test_base_utils.py:34-51]().

**Sources:** [tests/test_base_utils.py:1-60]()

---

# Page: CI/CD and Release

# CI/CD and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/FUNDING.yml
- .github/workflows/ci.yml
- .github/workflows/release.yml
- src/vieneu_utils/core_utils.py

</details>



This page documents the automated infrastructure supporting the VieNeu-TTS lifecycle, including continuous integration for code quality, deterministic dependency management, automated package distribution to PyPI, and project sponsorship configuration.

## Continuous Integration (CI)

The project utilizes GitHub Actions to ensure code stability across different Python environments. The `ci.yml` workflow is triggered on every push or pull request to the `main` branch `[.github/workflows/ci.yml:3-7]()`.

### Test Environment Execution
The CI pipeline executes tests on `ubuntu-latest` for both Python 3.11 and 3.12 `[.github/workflows/ci.yml:11-14]()`. It leverages `uv` for high-performance dependency resolution and environment synchronization.

1.  **Dependency Synchronization**: The workflow uses `uv sync --group dev` to install development dependencies `[.github/workflows/ci.yml:27]()`.
2.  **CPU-Specific Fallback**: Since CI environments typically lack GPUs, the workflow explicitly installs CPU versions of `torch` and `torchaudio` from the PyTorch CPU index `[.github/workflows/ci.yml:28]()`.
3.  **Automated Testing**: Tests are executed via `uv run pytest -v --tb=short` to validate engine logic and utility functions `[.github/workflows/ci.yml:31]()`.

### CI Data Flow
The following diagram illustrates how code changes flow through the automated testing pipeline.

**Automated Testing Pipeline**
```mermaid
graph TD
    subgraph "GitHub Actions Runner"
        A["git push / PR"] --> B["checkout@v4"]
        B --> C["setup-uv"]
        C --> D["uv sync --group dev"]
        D --> E["uv pip install torch (CPU)"]
        E --> F["uv run pytest"]
        F --> G{"Tests Pass?"}
        G -- "Yes" --> H["Status: Success"]
        G -- "No" --> I["Status: Failure"]
    end
```
Sources: `[.github/workflows/ci.yml:1-32]()`

## Automated Release and Distribution

VieNeu-TTS uses a dedicated `release.yml` workflow to automate the publication of the SDK to the Python Package Index (PyPI). This workflow is strictly gated by version tags `[.github/workflows/release.yml:3-6]()`.

### Build and Publish Workflow
When a tag matching `v*` (e.g., `v2.0.0`) is pushed, the following steps occur:
1.  **Environment Setup**: Initializes a Python 3.11 environment and installs standard build tools (`build`, `twine`) `[.github/workflows/release.yml:17-25]()`.
2.  **Artifact Generation**: Runs `python -m build` to create both Source Distributions (`sdist`) and Wheels (`bdist_wheel`) `[.github/workflows/release.yml:28]()`.
3.  **Integrity Check**: Uses `twine check` to verify that the generated distribution files meet PyPI metadata requirements `[.github/workflows/release.yml:31]()`.
4.  **PyPI Upload**: Publishes the artifacts using the official `pypa/gh-action-pypi-publish` action, authenticated via a `PYPI_API_TOKEN` secret `[.github/workflows/release.yml:33-37]()`.

**Release and Distribution Logic**
```mermaid
graph LR
    subgraph "Code Entity Space"
        TAG["git tag v*"]
        BLD["python -m build"]
        TWN["twine check"]
        PUB["pypa/gh-action-pypi-publish"]
    end

    subgraph "Artifact Space"
        WHL["*.whl (Wheel)"]
        SRC["*.tar.gz (Source)"]
    end

    TAG --> BLD
    BLD --> WHL
    BLD --> SRC
    WHL --> TWN
    SRC --> TWN
    TWN --> PUB
    PUB --> PYPI["PyPI Registry"]
```
Sources: `[.github/workflows/release.yml:1-39]()`

## Dependency Resolution

VieNeu-TTS relies on `uv` for deterministic builds. While the `pyproject.toml` defines abstract dependencies, the project maintains a `uv.lock` file (referenced in CI) to ensure that every installation—whether in CI, Docker, or local development—uses the exact same versions of transitive dependencies.

*   **Core Group**: Minimal dependencies for ONNX-based CPU inference.
*   **GPU Group**: Includes heavy-weight dependencies like `torch`, `lmdeploy`, and `neucodec`.
*   **Dev Group**: Includes `pytest` and linting tools used in the `ci.yml` workflow `[.github/workflows/ci.yml:27]()`.

## Funding and Sponsorship

The project includes a `.github/FUNDING.yml` configuration to facilitate community support. It currently points to the author's "Buy Me a Coffee" profile.

| Platform | Identifier |
| :--- | :--- |
| **Buy Me a Coffee** | `pnnbao` |

Sources: `[.github/FUNDING.yml:1-16]()`

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- pyproject.toml
- src/vieneu/base.py

</details>



This section provides comprehensive technical reference documentation for developers working with VieNeu-TTS. It serves as a detailed specification of the system's APIs, configuration schemas, text processing rules, and dependencies.

**Purpose:** This page introduces the reference documentation structure and high-level relationships between components. For detailed API specifications, see [API Reference](#11.1). For configuration file formats, see [Configuration Schema](#11.2). For dependency specifications, see [Dependencies](#11.3).

## Overview

The VieNeu-TTS reference documentation covers three primary areas:

| Reference Area | Code Location | Purpose |
|----------------|---------------|---------|
| **API Reference** | [src/vieneu/factory.py](), [src/vieneu/base.py]() | Class interfaces, methods, parameters, and return types. |
| **Configuration Schema** | [src/vieneu/assets/voices.json](), [pyproject.toml]() | Voice presets, speaker tokens, and dependency groups. |
| **Dependencies** | [pyproject.toml](), [uv.lock]() | External libraries, platform-specific wheels, and optional extras. |

## Reference Documentation Structure

The following diagram shows how reference documentation maps to code entities in the repository:

```mermaid
graph TB
    subgraph "API Reference [11.1]"
        VieneuFactory["Vieneu() factory<br/>src/vieneu/factory.py"]
        BaseVieneu["BaseVieneuTTS class<br/>src/vieneu/base.py"]
        V3TurboAPI["V3TurboVieNeuTTS class<br/>src/vieneu/_v3_turbo_engine/"]
        StandardAPI["VieNeuTTS class<br/>src/vieneu/standard.py"]
        FastAPI["FastVieNeuTTS class<br/>src/vieneu/fast.py"]
    end
    
    subgraph "Configuration Schema [11.2]"
        VoicesJSON["voices.json / voices_v3_turbo.json"]
        EnvVar[".env.example"]
        LoraConfig["lora_config.py"]
    end
    
    subgraph "Dependencies [11.3]"
        PyProject["pyproject.toml"]
        UVLock["uv.lock"]
        CoreDeps["sea-g2p, onnxruntime, soxr"]
        GPUDeps["torch, torchaudio, lmdeploy"]
        Watermark["perth (optional)"]
    end
    
    VieneuFactory --> BaseVieneu
    BaseVieneu --> V3TurboAPI
    BaseVieneu --> StandardAPI
    
    VoicesJSON --> V3TurboAPI
    VoicesJSON --> StandardAPI
    
    PyProject --> CoreDeps
    PyProject --> GPUDeps
    PyProject --> UVLock
```

**Sources:** [src/vieneu/factory.py:1-10](), [src/vieneu/base.py:36-40](), [pyproject.toml:69-104](), [src/vieneu/assets/voices.json]()

## Core Classes and Methods

The primary public API is accessed via the `Vieneu()` factory, which returns a specialized engine based on the `mode` parameter. All engines inherit from `BaseVieneuTTS`.

```mermaid
graph TB
    subgraph "Factory Pattern"
        Vieneu["Vieneu(mode, **kwargs)"]
    end
    
    subgraph "Engine Implementations"
        V3Turbo["V3TurboVieNeuTTS<br/>(Default / ONNX)"]
        Standard["VieNeuTTS<br/>(GGUF / PyTorch)"]
        Fast["FastVieNeuTTS<br/>(LMDeploy GPU)"]
        Remote["RemoteVieNeuTTS<br/>(API Client)"]
    end
    
    subgraph "Common Methods (BaseVieneuTTS)"
        BInit["_load_codec()"]
        BResolve["_resolve_ref_voice()"]
        BWatermark["_init_watermarker()"]
        BVoices["_load_voices()"]
    end
    
    Vieneu --> V3Turbo
    Vieneu --> Standard
    Vieneu --> Fast
    Vieneu --> Remote
    
    V3Turbo -- inherits --> BInit
    Standard -- inherits --> BInit
```

**Sources:** [src/vieneu/factory.py:15-80](), [src/vieneu/base.py:36-126]()

### Engine Selection Matrix

The following table maps use cases to the appropriate engine mode. For details, see [API Reference](#11.1).

| Mode | Engine Class | Target Hardware | Notes |
|------|--------------|-----------------|-------|
| `v3turbo` | `V3TurboVieNeuTTS` | CPU (ONNX) / GPU | Default. Best speed/quality balance. 48kHz. |
| `standard` | `VieNeuTTS` | CPU (GGUF) / GPU | Legacy v2 support. Supports LoRA. |
| `fast` | `FastVieNeuTTS` | NVIDIA GPU | LMDeploy optimized. Best for high throughput. |
| `remote` | `RemoteVieNeuTTS` | Any | Connects to a `vieneu-serve` instance. |
| `xpu` | `XPUVieNeuTTS` | Intel Arc GPU | Specifically for Intel hardware via `torch.xpu`. |

**Sources:** [src/vieneu/factory.py:28-76](), [pyproject.toml:66-80]()

## Configuration Reference Structure

VieNeu-TTS uses a multi-layered configuration system. For details, see [Configuration Schema](#11.2).

*   **Voice Presets:** `voices.json` (Standard) and `voices_v3_turbo.json` (V3) define available voices, their regional accents, and speaker tokens [src/vieneu/base.py:127-146]().
*   **Runtime Environment:** `.env` manages sensitive paths like `PHONEMIZER_ESPEAK_LIBRARY` and `HF_HOME`.
*   **Dependency Groups:** `pyproject.toml` defines `core` (torch-free ONNX), `[gpu]` (PyTorch/LMDeploy), and `dev` groups [pyproject.toml:90-116]().

## Dependency Management

The project uses `uv` for deterministic dependency resolution. The core installation is deliberately "torch-free" to support lightweight CPU inference via ONNX Runtime.

| Category | Key Dependencies | Purpose |
|----------|------------------|---------|
| **Core (Minimal)** | `sea-g2p`, `onnxruntime`, `soxr`, `tokenizers` | Text normalization, CPU inference, resampling. |
| **GPU Extra** | `torch`, `torchaudio`, `lmdeploy`, `triton` | GPU acceleration and high-performance backends. |
| **Watermarking** | `perth` | Optional implicit audio watermarking. |
| **Platform Specific** | `llama-cpp-metal` (macOS), `triton-windows` | Optimized kernels for specific OS/Hardware. |

For a complete breakdown of version requirements and platform wheels, see [Dependencies](#11.3).

**Sources:** [pyproject.toml:69-104](), [src/vieneu/base.py:15-34](), [src/vieneu/base.py:118-126]()

## Quick Reference: Finding Specific Information

| Question | Reference Section | Code Location |
|----------|-------------------|---------------|
| How do I initialize the SDK? | [API Reference](#11.1) | [src/vieneu/factory.py]() |
| Where are speaker tokens defined? | [Configuration Schema](#11.2) | [src/vieneu/assets/voices_v3_turbo.json]() |
| How do I install GPU support? | [Dependencies](#11.3) | [pyproject.toml:93-104]() |
| What are the streaming constants? | [API Reference](#11.1) | [src/vieneu/base.py:43-52]() |
| How does the codec load? | [API Reference](#11.1) | [src/vieneu/base.py:67-115]() |

**Sources:** [src/vieneu/factory.py](), [src/vieneu/base.py](), [pyproject.toml]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/vieneu/base.py
- src/vieneu/factory.py
- src/vieneu/fast.py
- src/vieneu/remote.py
- src/vieneu/standard.py
- src/vieneu/v3turbo.py

</details>



This document provides complete API documentation for the VieNeu-TTS Python interface. It covers the unified `Vieneu` factory, the `BaseVieneuTTS` abstraction, and specific implementations for various hardware backends.

---

## Overview

VieNeu-TTS provides a unified interface for multiple generations of Vietnamese-English speech synthesis. The primary entry point is the `Vieneu` factory function, which returns an instance of a specialized engine based on the requested `mode`.

- **v3 Turbo (Default)**: 48 kHz high-fidelity synthesis with built-in emotion and speaker tokens.
- **Standard (v2)**: Support for GGUF quantization and PyTorch transformers.
- **Fast (v2)**: GPU-optimized via LMDeploy for high throughput.
- **Remote**: Client-server architecture for API-based synthesis.
- **XPU**: Optimized for Intel Arc GPUs.

---

## Factory and Hierarchy

### The Vieneu Factory

```python
def Vieneu(mode="v3turbo", **kwargs) -> BaseVieneuTTS
```
The central entry point for initializing the library. [src/vieneu/factory.py:3-43]()

#### Parameters
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mode` | `str` | `"v3turbo"` | Engine type: `"v3turbo"`, `"standard"`, `"fast"`, `"turbo"`, `"remote"`, `"xpu"`. |
| `**kwargs` | `dict` | - | Arguments passed to the specific engine constructor. |

**Sources:** [src/vieneu/factory.py:3-43]()

### Class Relationships

```mermaid
graph TD
    subgraph "Unified Entry"
        Factory["Vieneu(mode, **kwargs)"]
    end
    
    subgraph "Core Abstraction"
        Base["BaseVieneuTTS<br/>(Abstract Base Class)"]
    end
    
    subgraph "Implementations"
        V3T["V3TurboVieNeuTTS<br/>(v3 48kHz)"]
        Std["VieNeuTTS<br/>(v2 Standard)"]
        Fast["FastVieNeuTTS<br/>(v2 LMDeploy)"]
        Rem["RemoteVieNeuTTS<br/>(v2 API)"]
        XPU["XPUVieNeuTTS<br/>(Intel GPU)"]
    end

    Factory --> V3T
    Factory --> Std
    Factory --> Fast
    Factory --> Rem
    Factory --> XPU

    V3T -- inherits --> Base
    Std -- inherits --> Base
    Fast -- inherits --> Base
    Rem -- inherits --> Base
    XPU -- inherits --> Base
```
**Sources:** [src/vieneu/base.py:36-40](), [src/vieneu/factory.py:18-42]()

---

## BaseVieneuTTS (Abstract Class)

All engines inherit from `BaseVieneuTTS`, which provides shared logic for voice management, codec loading, and watermarking. [src/vieneu/base.py:36-40]()

### Core Methods

| Method | Description |
|--------|-------------|
| `_load_codec(repo, device)` | Universal loader for ONNX (CPU) or PyTorch (GPU) codecs. [src/vieneu/base.py:67-115]() |
| `_resolve_ref_voice(...)` | Resolves reference audio/codes from presets or files. [src/vieneu/base.py:223-255]() |
| `_apply_watermark(wav)` | Applies `PerthImplicitWatermarker` if the `perth` library is installed. [src/vieneu/base.py:257-264]() |
| `save(wav, path)` | Utility to save `np.ndarray` to WAV using `soundfile`. [src/vieneu/base.py:266-268]() |

**Sources:** [src/vieneu/base.py:36-268]()

---

## V3 Turbo Engine (Default)

The `V3TurboVieNeuTTS` class implements the v3 architecture. It automatically switches between a torch-free ONNX engine for CPU and a PyTorch engine for GPU. [src/vieneu/v3turbo.py:22-75]()

### Constructor
```python
V3TurboVieNeuTTS(
    backbone_repo="pnnbao-ump/VieNeu-TTS-v3-Turbo",
    device="auto",
    backend="auto", # "onnx" or "pytorch"
    **kwargs
)
```

### Key Methods
- **`infer(...)`**: Synthesizes text. Supports `emotion_tag` (e.g., `<|emotion_1|>`). [src/vieneu/v3turbo.py:168-198]()
- **`infer_stream(...)`**: Yields audio chunks using a generator. [src/vieneu/v3turbo.py:214-230]()
- **`list_preset_voices()`**: Returns built-in voices from `assets/voices_v3_turbo.json`. [src/vieneu/v3turbo.py:107-114]()

**Sources:** [src/vieneu/v3turbo.py:22-230]()

---

## Standard Engine (v2)

`VieNeuTTS` supports standard PyTorch models and GGUF quantization. [src/vieneu/standard.py:15-19]()

### Model Loading Logic
```mermaid
graph LR
    Start["_load_backbone"]
    CheckGGUF{"Is GGUF?"}
    LoadLlama["Llama-cpp-python<br/>(Quantized)"]
    LoadTrans["Transformers<br/>(Full Precision)"]
    
    Start --> CheckGGUF
    CheckGGUF -->|Yes| LoadLlama
    CheckGGUF -->|No| LoadTrans
```
**Sources:** [src/vieneu/standard.py:95-142]()

### Public API
- **`load_lora_adapter(repo_id)`**: Dynamically loads PEFT adapters (PyTorch mode only). [src/vieneu/standard.py:146-173]()
- **`infer_stream(...)`**: Implements streaming with linear overlap-add for smooth transitions. [src/vieneu/standard.py:228-261]()

**Sources:** [src/vieneu/standard.py:15-261]()

---

## Fast Engine (v2 LMDeploy)

`FastVieNeuTTS` uses LMDeploy's TurbomindEngine for high-speed GPU inference. [src/vieneu/fast.py:15-18]()

### Constructor Parameters
| Parameter | Default | Description |
|-----------|---------|-------------|
| `memory_util` | `0.3` | GPU VRAM fraction for KV cache. [src/vieneu/fast.py:26]() |
| `tp` | `1` | Tensor Parallelism degree. [src/vieneu/fast.py:27]() |
| `quant_policy` | `0` | KV cache quantization (4=int4, 8=int8). [src/vieneu/fast.py:29]() |

### Optimized Methods
- **`infer_batch(texts, ...)`**: Processes multiple sentences in parallel. [src/vieneu/fast.py:156-193]()
- **`get_optimization_stats()`**: Returns status of Triton compilation and cache usage. [src/vieneu/fast.py:257-266]()

**Sources:** [src/vieneu/fast.py:15-266]()

---

## Remote Engine (API Client)

`RemoteVieNeuTTS` acts as a client for a VieNeu-TTS server (LMDeploy-compatible). [src/vieneu/remote.py:15-18]()

### Capabilities
- **`infer_async(...)`**: Uses `aiohttp` for non-blocking parallel chunk synthesis. [src/vieneu/remote.py:164-205]()
- **`infer_stream(...)`**: Parses Server-Sent Events (SSE) to yield audio chunks in real-time. [src/vieneu/remote.py:100-162]()

**Sources:** [src/vieneu/remote.py:15-205]()

---

## Data Flow: Text to Waveform

```mermaid
graph LR
    subgraph "Text Processing"
        Raw["Raw Text"]
        Norm["PuncNormalizer"]
        Phon["sea-g2p Phonemizer"]
    end
    
    subgraph "Neural Inference"
        Prompt["Prompt Template"]
        LLM["Backbone LLM"]
        Tokens["Speech Tokens"]
    end
    
    subgraph "Audio Synthesis"
        Codec["NeuCodec / MOSS"]
        Wave["Waveform (np.ndarray)"]
    end
    
    Raw --> Norm --> Phon --> Prompt --> LLM --> Tokens --> Codec --> Wave
```
**Sources:** [src/vieneu/base.py:57](), [src/vieneu/standard.py:188-216](), [src/vieneu/v3turbo.py:16-17]()

---

## Parameter Reference

### Inference Common Parameters
| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | `str` | Input Vietnamese/English text. |
| `ref_audio` | `str/Path` | Path to reference WAV for zero-shot cloning. |
| `ref_codes` | `ndarray` | Pre-encoded speech tokens (bypasses audio encoding). |
| `voice` | `str/dict` | Preset name or voice dictionary. |
| `temperature` | `float` | Randomness (typically 0.1 - 1.0). |
| `apply_watermark`| `bool` | Whether to inject Perth watermarking. |

**Sources:** [src/vieneu/base.py:223-255](), [src/vieneu/standard.py:188-193](), [src/vieneu/v3turbo.py:168-177]()

---

# Page: Configuration Schema

# Configuration Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/ui_constants.py
- apps/ui_utils.py
- config.yaml
- examples/audio_ref/example_ngoc_huyen.wav
- examples/main_v3turbo.py
- finetune/configs/lora_config.py
- pyproject.toml
- src/vieneu/_v3_turbo_engine/__init__.py
- src/vieneu/assets/voices.json
- src/vieneu/assets/voices_v3_turbo.json

</details>



## Purpose and Scope

This document provides detailed schema documentation for the configuration files and environment variables that define VieNeu-TTS runtime behavior. The system utilizes a multi-layered configuration approach: `voices.json` for standard engine presets, `voices_v3_turbo.json` for v3-specific speaker tokens, `.env` for runtime environment settings, `pyproject.toml` for dependency management, and `lora_config.py` for training parameters.

**Sources:** [src/vieneu/assets/voices.json:1-10](), [src/vieneu/assets/voices_v3_turbo.json:1-14](), [pyproject.toml:66-80](), [finetune/configs/lora_config.py:19-37]()

---

## Preset Voice Schemas

VieNeu-TTS uses JSON-based schemas to define preset voices. The structure differs between the Standard/Turbo (v2) engines and the V3 Turbo engine due to the latter's support for reserved speaker tokens.

### Standard Engine Schema (`voices.json`)

The `voices.json` file defines reference audio codes for zero-shot cloning in v1 and v2 engines.

| Field | Type | Description |
|-------|------|-------------|
| `meta` | object | Metadata including `spec_version`, `engine`, and `license`. |
| `default_voice` | string | The key of the preset to use by default. |
| `presets` | object | Map of voice names to their reference data. |
| `presets.{name}.codes` | list[int] | Flattened NeuCodec tokens extracted from a 3-5s sample. |
| `presets.{name}.text` | string | Transcript of the reference audio sample. |
| `presets.{name}.description` | string | Human-readable label (e.g., "Bình (nam miền Bắc)"). |

**Sources:** [src/vieneu/assets/voices.json:1-151]()

### V3 Turbo Engine Schema (`voices_v3_turbo.json`)

The V3 engine introduces `reserved_id` tokens, allowing high-quality synthesis without needing long reference code sequences in the prompt.

```mermaid
classDiagram
    class VoiceV3Schema {
        +meta: MetaV3
        +default_voice: String
        +presets: Map~String, PresetV3~
    }
    class MetaV3 {
        +spec: String
        +engine: String
        +n_vq: int
        +sample_rate: int
    }
    class PresetV3 {
        +reserved_id: int
        +description: String
        +gender: String
        +n_frames: int
        +codes: List~List~int~~
    }
    VoiceV3Schema *-- MetaV3
    VoiceV3Schema *-- PresetV3
```

| Field | Type | Description |
|-------|------|-------------|
| `reserved_id` | integer | A specific token ID (13-42) mapped to a pre-trained speaker identity. |
| `codes` | list[list[int]] | MOSS-Audio-Tokenizer-Nano tokens (shape: `[n_frames, n_vq]`). |
| `n_vq` | integer | Number of vector quantization layers (typically 16 for v3). |

**Sources:** [src/vieneu/assets/voices_v3_turbo.json:1-22](), [src/vieneu/assets/voices_v3_turbo.json:22-40]()

---

## Runtime Environment (`.env`)

The `.env` file (based on `.env.example`) manages local paths and server configurations.

| Variable | Default | Purpose |
|----------|---------|---------|
| `HF_HOME` | `~/.cache/huggingface` | Directory for caching downloaded models. |
| `PHONEMIZER_ESPEAK_LIBRARY` | System dependent | Path to `libespeak-ng.so` or `libespeak-ng.dll`. |
| `GRADIO_SERVER_NAME` | `0.0.0.0` | Network interface for the Web UI. |
| `GRADIO_SERVER_PORT` | `7860` | Port for the Web UI. |
| `VIENEU_COMPILE` | `false` | If `true`, enables `torch.compile` for supported engines. |

---

## Dependency Groups (`pyproject.toml`)

The project uses `uv` dependency groups to separate the lightweight ONNX-based core from heavy GPU/Training requirements.

```mermaid
graph TD
    subgraph "pyproject.toml"
        Core["[project.dependencies]<br/>ONNX Runtime, sea-g2p, soundfile"]
        GPU["[optional-dependencies] gpu<br/>torch, torchaudio, lmdeploy, triton"]
        Dev["[dependency-groups] dev<br/>pytest, transformers, librosa"]
    end

    Core --> V3Lite["OnnxV3LiteEngine<br/>(CPU Inference)"]
    GPU --> V3Full["VieNeuTTSv3Turbo<br/>(GPU/PyTorch)"]
    GPU --> Fast["FastVieNeuTTS<br/>(LMDeploy)"]
    Dev --> TestSuite["Unit Tests"]
```

**Key Groups:**
- **Core:** Minimal, torch-free dependencies for running v3 Turbo on CPU via ONNX Runtime [pyproject.toml:69-80]().
- **GPU Extra:** Includes `torch`, `lmdeploy`, and `neucodec` for high-performance GPU backends [pyproject.toml:93-104]().
- **Dev Group:** Includes testing frameworks like `pytest` and `transformers` for evaluation [pyproject.toml:107-116]().

**Sources:** [pyproject.toml:69-130]()

---

## Training Configuration (`lora_config.py`)

LoRA fine-tuning parameters are defined in `finetune/configs/lora_config.py`, targeting the 0.3B backbone.

### LoRA Parameters
- **Rank (`r`):** 16 [finetune/configs/lora_config.py:7]()
- **Alpha:** 32 [finetune/configs/lora_config.py:8]()
- **Target Modules:** `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj` [finetune/configs/lora_config.py:9-12]()

### Training Hyperparameters
| Parameter | Value | Description |
|-----------|-------|-------------|
| `model` | `pnnbao-ump/VieNeu-TTS-0.3B` | Base model for fine-tuning. |
| `learning_rate` | `2e-4` | Peak learning rate. |
| `max_steps` | `5000` | Total training iterations. |
| `bf16` | `True` | Use BFloat16 precision for training. |
| `per_device_train_batch_size` | `2` | Batch size per GPU. |

**Sources:** [finetune/configs/lora_config.py:19-37]()

---

## Legacy Config (`config.yaml`)

Used primarily by the Gradio Web UI and legacy `VieNeuTTS` (v1/v2) instances to define model repositories and text chunking limits.

| Section | Field | Description |
|---------|-------|-------------|
| `text_settings` | `max_chars_per_chunk` | Threshold for splitting long text (default: 256). |
| `backbone_configs` | `repo` | Hugging Face repository ID. |
| `codec_configs` | `use_preencoded` | Flag for whether the codec uses pre-encoded tokens. |

**Sources:** [config.yaml:1-30]()

---

## Configuration Loading Flow

The `Vieneu` factory and UI components resolve configurations through the following logic:

```mermaid
sequenceDiagram
    participant User as SDK/Web UI
    participant Factory as Vieneu() Factory
    participant Asset as assets/*.json
    participant Engine as TTS Engine

    User->>Factory: Vieneu(mode='v3turbo')
    Factory->>Asset: Load voices_v3_turbo.json
    Asset-->>Factory: Metadata & Presets
    Factory->>Engine: Initialize(model_repo, codec_repo)
    Engine->>Engine: _load_voices()
    Note over Engine: Resolves local assets/ or HF Hub
    User->>Engine: infer(text, voice="Ngọc Lan")
    Engine->>Asset: Lookup "Ngọc Lan" reserved_id
    Asset-->>Engine: ID: 13
    Engine->>Engine: Generate Audio
```

**Sources:** [src/vieneu/_v3_turbo_engine/__init__.py:16-29](), [examples/main_v3turbo.py:5-19](), [apps/ui_utils.py:110-114]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- pyproject.toml
- uv.lock

</details>



This page provides a comprehensive reference for all dependencies used in VieNeu-TTS, their versions, purposes, and relationships to system components. Dependencies are managed via [pyproject.toml:34-130]() and locked in [uv.lock:1-end]().

## Overview

VieNeu-TTS uses the `uv` package manager for dependency management. The project is designed with a **torch-free core** [pyproject.toml:66-69](). This allows the default installation to run the v3 Turbo model on CPU using ONNX Runtime without the overhead of PyTorch. Heavier backends (PyTorch, GGUF, LMDeploy) are available via the `[gpu]` extra [pyproject.toml:90-104]().

**Sources:** [pyproject.toml:65-80](), [pyproject.toml:90-104]()

## Dependency Architecture

The following diagram shows how dependencies map to VieNeu-TTS system components and backend engines:

```mermaid
graph TB
    subgraph "Text Processing Pipeline"
        sea_g2p_norm["sea-g2p (PuncNormalizer)"]
        tokenizers_dep["tokenizers"]
    end
    
    subgraph "Vieneu Factory Backends"
        V3Turbo["V3TurboVieNeuTTS (Default)"]
        Standard["VieNeuTTS (v2)"]
        Fast["FastVieNeuTTS (LMDeploy)"]
        Turbo["TurboVieNeuTTS (GGUF)"]
    end
    
    subgraph "Model Backends"
        ONNX_RT["onnxruntime (CPU/v3)"]
        PyTorch_RT["torch (GPU/v2/v3)"]
        LMDeploy_RT["lmdeploy (TurboMind)"]
        LlamaCpp_RT["llama-cpp-python (GGUF)"]
    end
    
    subgraph "Audio Codecs"
        NeuCodecONNX["NeuCodecOnnx (v3)"]
        NeuCodecPT["NeuCodec (v2)"]
    end
    
    subgraph "Core Dependencies (Torch-Free)"
        seag2p["sea-g2p>=0.7.14"]
        ort["onnxruntime>=1.20.0"]
        tok["tokenizers>=0.20"]
        sf["soundfile"]
        soxr["soxr"]
    end
    
    subgraph "Optional [gpu] Dependencies"
        torch["torch==2.8.0"]
        lmd["lmdeploy"]
        lcpp["llama-cpp-python"]
        triton["triton/triton-windows"]
    end

    sea_g2p_norm --> seag2p
    tokenizers_dep --> tok
    
    V3Turbo --> ort
    V3Turbo --> NeuCodecONNX
    
    Standard --> torch
    Standard --> NeuCodecPT
    
    Fast --> lmd
    Fast --> triton
    
    Turbo --> lcpp
    
    NeuCodecONNX --> ort
    NeuCodecPT --> torch
```

**Sources:** [pyproject.toml:69-80](), [pyproject.toml:93-104](), [src/vieneu/factory.py:10-85]()

## Core Dependencies (Torch-Free)

The following table lists the minimal dependencies required to run `Vieneu(mode="v3turbo")` on CPU [pyproject.toml:66-69]():

| Dependency | Version | Purpose | Used By |
|------------|---------|---------|---------|
| `sea-g2p` | `>=0.7.14` | Vietnamese normalization and G2P (Rust-based) | `PuncNormalizer`, `sea_g2p` |
| `onnxruntime` | `>=1.20.0` | CPU inference for v3 Turbo and NeuCodec ONNX | `OnnxV3LiteEngine`, `NeuCodecOnnx` |
| `tokenizers` | `>=0.20` | Fast phoneme tokenization | `PhonemizeBatch` |
| `soxr` | *Latest* | High-quality resampling for voice cloning | `_load_ref_mono` |
| `soundfile` | *Latest* | Audio I/O | `save`, `_load_ref_mono` |
| `gradio` | `>=5.49.1` | Web UI framework | `apps/gradio_main.py` |
| `perth` | `>=0.2.0` | **Optional** Implicit audio watermarking | `PerthImplicitWatermarker` |

**Sources:** [pyproject.toml:69-80](), [src/vieneu/v3_turbo_engine/onnx_engine.py:1-20]()

## GPU and Optional Extras

The `[gpu]` extra group enables hardware acceleration and older model backends [pyproject.toml:93-104]():

### PyTorch & Transformers
Used for v2 models, v3 Turbo on GPU, and standard NeuCodec [pyproject.toml:94-96]().
- `torch==2.8.0`: Primary ML framework for GPU.
- `torchaudio==2.8.0`: Audio processing for PyTorch backends.
- `transformers`: Backbone for v2/v3 PyTorch models.

### LMDeploy (Fast Engine)
Optimized inference for NVIDIA GPUs [pyproject.toml:99]().
- `lmdeploy`: Uses TurboMind engine for high-throughput inference.
- `triton` / `triton-windows`: JIT kernel compilation for codecs [pyproject.toml:100-101]().

### Llama-cpp-python (Turbo/Standard Engine)
Provides GGUF support for quantized models [pyproject.toml:103]().
- On **macOS**, it uses the `llama-cpp-metal` index for Apple Silicon acceleration [pyproject.toml:30-32]().
- On **Windows**, a pre-compiled wheel is fetched from the repository releases [pyproject.toml:168]().

**Sources:** [pyproject.toml:93-104](), [pyproject.toml:161-171]()

## Platform-Specific Wheels and Resolution

VieNeu-TTS uses `uv`'s index strategy to ensure the correct hardware-accelerated binaries are installed [pyproject.toml:5-14]().

### PyTorch Index Configuration
VieNeu-TTS targets **CUDA 12.8** for Windows and Linux [pyproject.toml:21]():

```toml
[[tool.uv.index]]
name = "pytorch"
url = "https://download.pytorch.org/whl/cu128"
explicit = true
```

### Dependency Resolution Logic
The system enforces specific environments for stability [pyproject.toml:7-11]():
- **Windows**: `win32` + `AMD64`
- **Linux**: `linux` + `x86_64`
- **macOS**: `darwin` + `arm64` (Apple Silicon)

```mermaid
graph LR
    subgraph "Platform Detection"
        OS{OS Type}
    end
    
    OS -- "Windows/Linux" --> CUDA["CUDA 12.8 Index"]
    OS -- "macOS" --> Metal["llama-cpp-metal Index"]
    
    CUDA --> LMD["LMDeploy + Triton"]
    Metal --> ACC["Accelerate + Metal"]
```

**Sources:** [pyproject.toml:5-32](), [pyproject.toml:151-171]()

## Watermarking Dependency (`perth`)

The `perth` library is an optional dependency used for audio watermarking [pyproject.toml:79](). 

- **Implementation**: It is used in `BaseVieneuTTS` to apply an implicit watermark to generated audio [src/vieneu/base.py:280-295]().
- **Graceful Fallback**: If `perth` is not installed, the system skips watermarking without raising an error [src/vieneu/base.py:285-290]().
- **Configuration**: Controlled via `watermark_text` and `watermark_strength` parameters in the inference methods.

**Sources:** [src/vieneu/base.py:280-300](), [pyproject.toml:79]()

## Deterministic Resolution (`uv.lock`)

The `uv.lock` file ensures that every installation uses the exact same versions of all 200+ transitive dependencies [uv.lock:1-25]().

- **Resolution Markers**: The lock file contains markers for Python 3.10 through 3.14 [uv.lock:4-20]().
- **Integrity**: Every package includes a content hash (SHA256) for security [uv.lock:46-49]().
- **Overrides**: Specific overrides like `nvidia-nccl-cu12` are forced for Linux environments to prevent version conflicts [uv.lock:28]().

**Sources:** [uv.lock:1-30]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .env.example
- Makefile
- README.md
- docker/Dockerfile.gpu
- docs/CUSTOM_MODEL_USAGE.md
- docs/Deploy.md
- docs/Deploy.vi.md
- docs/makefile_usage.md
- docs/makefile_usage.vi.md

</details>



This page provides technical solutions for common issues encountered when installing, configuring, and running VieNeu-TTS. It covers runtime errors, dependency failures, hardware compatibility problems, and performance bottlenecks across all supported backends (v3 Turbo, Standard, Fast, and XPU).

**Scope**: This guide focuses on identifying and resolving issues within the `Vieneu` factory initialization, backend engines, and deployment environments.

---

## Common Issues Overview

The following diagram maps common error messages to their root causes and the specific code entities responsible for handling or generating them.

### Error-to-Code Mapping
```mermaid
graph TB
    subgraph "Error Categories"
        DependencyErrors["Dependency Errors<br/>Missing tools or libraries"]
        HardwareErrors["Hardware Errors<br/>GPU/CUDA/XPU issues"]
        RuntimeErrors["Runtime Errors<br/>During synthesis"]
        DockerErrors["Containerization Errors<br/>Environment isolation"]
    end
    
    subgraph "Specific Issues"
        EspeakError["eSpeak library not found<br/>PHONEMIZER_ESPEAK_LIBRARY"]
        CudaPathError["CUDA_PATH not found<br/>LMDeploy requirement"]
        OOMError["CUDA Out of Memory<br/>Batch size too large"]
        XPUError["XPU device not available<br/>Intel GPU driver"]
        LoRACacheError["LoRA merge failed<br/>Cache corruption"]
        DockerGPUError["GPU not detected<br/>nvidia-container-toolkit"]
    end
    
    subgraph "Code Entities"
        PhonemizeText["vieneu_utils/phonemize_text.py<br/>phonemize_batch()"]
        FastVieNeuTTS["vieneu/fast.py<br/>FastVieNeuTTS.__init__"]
        V3TurboBatch["_v3_turbo_engine/batch_engine.py<br/>V3TurboBatchEngine"]
        XPUVieNeuTTS["vieneu/core_xpu.py<br/>XPUVieNeuTTS"]
        CustomModelUI["apps/gradio_main.py<br/>load_model() / merged_models_cache"]
        DockerfileGPU["docker/Dockerfile.gpu<br/>ENV PHONEMIZER_ESPEAK_LIBRARY"]
    end
    
    DependencyErrors --> EspeakError
    HardwareErrors --> CudaPathError
    HardwareErrors --> OOMError
    HardwareErrors --> XPUError
    RuntimeErrors --> LoRACacheError
    DockerErrors --> DockerGPUError
    
    EspeakError --> PhonemizeText
    CudaPathError --> FastVieNeuTTS
    OOMError --> V3TurboBatch
    XPUError --> XPUVieNeuTTS
    LoRACacheError --> CustomModelUI
    DockerGPUError --> DockerfileGPU
```
**Sources**: [vieneu/fast.py:1-50](), [vieneu/core_xpu.py:1-40](), [apps/gradio_main.py:101-293](), [docker/Dockerfile.gpu:1-24]()

---

## Troubleshooting Decision Tree

Use this logic flow to diagnose the system state based on observed behavior.

### Diagnostic Flow
```mermaid
graph TD
    Start["Issue Type?"]
    Start --> Install["Installation/Setup"]
    Start --> Running["Application Start/Load"]
    Start --> Performance["Speed/Latency"]
    
    Install --> CheckPython["Python >= 3.12?"]
    CheckPython -->|No| FixPython["Install Python 3.12<br/>(Makefile:151-157)"]
    CheckPython -->|Yes| CheckEspeak["eSpeak NG installed?"]
    CheckEspeak -->|No| FixEspeak["Run: make espeak<br/>(Makefile:87-106)"]
    
    Running --> Backend["Backend Type?"]
    Backend --> V3Turbo["v3 Turbo"]
    Backend --> Fast["Fast (LMDeploy)"]
    Backend --> XPU["XPU (Intel)"]
    
    V3Turbo -->|ONNX Fail| CheckONNX["Check onnxruntime-gpu<br/>vs onnxruntime"]
    Fast -->|Init Fail| CheckCUDA["Check CUDA_PATH<br/>(FastVieNeuTTS fallback)"]
    XPU -->|Not Found| CheckIntel["Check torch.xpu<br/>(core_xpu.py)"]
    
    Performance -->|Slow| CheckBatch["Using Batching?"]
    CheckBatch -->|No| EnableBatch["Use infer_batch<br/>(V3TurboBatchEngine)"]
    CheckBatch -->|Yes| CheckQuant["Check Quantization<br/>(GGUF Q4 vs Q8)"]
```
**Sources**: [Makefile:1-157](), [vieneu/core_xpu.py:1-30](), [vieneu/fast.py:60-90]()

---

## eSpeak NG Library Not Found

### Symptom
`RuntimeError: espeak-ng not found` or `OSError: cannot load library 'libespeak-ng.so'`.

### Implementation Detail
The `phonemizer` library, utilized in `vieneu_utils/phonemize_text.py`, requires the `eSpeak NG` system binary. The project looks for the library path in the `PHONEMIZER_ESPEAK_LIBRARY` environment variable.

### Solutions
1. **Automated Setup**: Run `make espeak` [Makefile:87-106](). This detects the OS (Msys, Darwin, Apt, Pacman) and installs the appropriate version.
2. **Docker Environment**: The `Dockerfile.gpu` explicitly sets `ENV PHONEMIZER_ESPEAK_LIBRARY=/usr/lib/x86_64-linux-gnu/libespeak-ng.so.1` [docker/Dockerfile.gpu:7-7](). Ensure your local `.env` matches your system path if not using Docker.
3. **Manual Config**: Update your `.env` file based on the example [.env.example:22-22]().

**Sources**: [Makefile:87-106](), [docker/Dockerfile.gpu:7-7](), [.env.example:22-22]()

---

## CUDA Path and LMDeploy Fallback

### Symptom
`FastVieNeuTTS` fails to initialize, or the system logs show a fallback to the standard backend.

### Implementation Detail
`FastVieNeuTTS` relies on `lmdeploy`'s `TurbomindEngine`. If `lmdeploy` cannot find the CUDA toolkit or if there is a version mismatch, the `Vieneu` factory may fall back to `VieNeuTTS` (Standard Engine).

### Solutions
1. **Environment Variable**: Ensure `CUDA_PATH` is set and points to a valid NVIDIA Toolkit installation (v12.8 recommended for `Dockerfile.gpu` compatibility [docker/Dockerfile.gpu:1-1]()).
2. **LMDeploy Initialization**: Verify the `TurbomindEngine` configuration in `FastVieNeuTTS`. If using custom models, ensure the `model_path` contains the required `config.json` and `tokenizer.model` files.
3. **Manual Fallback Check**: If `vieneu-web` starts but performance is slow, check if the UI is using the "Standard" backbone instead of "Fast (LMDeploy)".

**Sources**: [vieneu/fast.py:1-60](), [docker/Dockerfile.gpu:1-1](), [apps/gradio_main.py:101-160]()

---

## OOM Errors during Batch Processing

### Symptom
`torch.cuda.OutOfMemoryError` during long text synthesis or multi-speaker conversation.

### Implementation Detail
`V3TurboBatchEngine` and `FastVieNeuTTS` utilize batch processing to increase throughput. Memory consumption scales with `batch_size` and the `cache_max_entry_count` (in LMDeploy).

### Solutions
1. **Reduce Batch Size**: In `apps/gradio_main.py`, the `synthesize_speech` and `synthesize_conversation` functions allow adjusting the batching strategy. For v3 Turbo, the maximum recommended batch is 32 [README.md:21-21]().
2. **LMDeploy Memory Policy**: Adjust `quant_policy` (e.g., to `4` or `8` for KV cache quantization) and `cache_max_entry_count` in the `FastVieNeuTTS` constructor.
3. **Text Chunking**: The system uses `normalize_to_chunks` to split long text. If a single chunk is too large, it may cause OOM. Check the chunking logic in `vieneu_utils/phonemize_text.py`.

**Sources**: [README.md:21-21](), [vieneu/fast.py:30-50](), [apps/gradio_main.py:330-400]()

---

## Docker GPU Not Detected

### Symptom
`docker compose --profile gpu up` starts the container, but the application reports "CPU mode" or fails to find `cuda`.

### Implementation Detail
The `docker-compose.yml` uses the `nvidia` driver capability. This requires the `nvidia-container-toolkit` to be installed on the host.

### Solutions
1. **Verify Toolkit**: Run `docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi` as described in the deployment guide [docs/Deploy.md:163-169]().
2. **Compose Profile**: Ensure you are using the `--profile gpu` flag [Makefile:130-130]().
3. **Runtime Configuration**: The `Dockerfile.gpu` uses `nvidia/cuda:12.8.0-runtime-ubuntu24.04` as a base [docker/Dockerfile.gpu:1-1](). Ensure your host drivers support CUDA 12.8.

**Sources**: [docs/Deploy.md:163-169](), [Makefile:130-130](), [docker/Dockerfile.gpu:1-1]()

---

## LoRA Merge and Cache Issues

### Symptom
Custom LoRA models fail to load, or the synthesized voice does not match the reference.

### Implementation Detail
The Gradio UI provides a mechanism to merge LoRA adapters with base models, storing the result in `merged_models_cache/` [docs/CUSTOM_MODEL_USAGE.md:41-41]().

### Solutions
1. **Clear Cache**: If a merge was interrupted, the files in `merged_models_cache/` might be corrupted. Delete the specific model folder and retry [docs/CUSTOM_MODEL_USAGE.md:68-73]().
2. **Base Model Mismatch**: Ensure the `Base Model` selected in the UI matches the architecture the LoRA was trained on (e.g., 0.3B LoRA cannot be merged with 0.5B base) [docs/CUSTOM_MODEL_USAGE.md:76-77]().
3. **Private Repos**: If using a private HuggingFace repo, ensure the `HF_TOKEN` is correctly provided in the UI or environment [docs/CUSTOM_MODEL_USAGE.md:78-80]().

**Sources**: [docs/CUSTOM_MODEL_USAGE.md:41-80]()

---

## XPU Device Not Available

### Symptom
`XPUVieNeuTTS` fails to initialize on Intel Arc GPUs.

### Implementation Detail
`XPUVieNeuTTS` in `vieneu/core_xpu.py` explicitly checks for `torch.xpu.is_available()`.

### Solutions
1. **Environment Check**: Run `make check` to see if the Intel GPU is detected [Makefile:140-150]().
2. **Drivers/Extensions**: Ensure `intel-extension-for-pytorch` is installed. Use the provided `setup_xpu_uv.bat` for Windows environments.
3. **Device Validation**: The engine forces `self.device = "xpu"` [vieneu/core_xpu.py:20-25](). If this fails, the system will not fall back to CPU automatically to prevent silent performance degradation.

**Sources**: [vieneu/core_xpu.py:1-30](), [Makefile:140-150]()

---

## Model Download Failures

### Symptom
`huggingface_hub.utils._errors.RepositoryNotFoundError` or slow downloads.

### Solutions
1. **Cache Path**: The system uses `HF_HOME` for caching. Ensure the directory is writable. In Docker, this is mapped to `/root/.cache/huggingface` [docker/Dockerfile.gpu:6-6]().
2. **Connectivity**: If the HuggingFace Hub is unreachable, you can manually download models and point the `backbone_repo` or `Custom Model ID` to the local folder path [docs/CUSTOM_MODEL_USAGE.md:29-30]().
3. **Incomplete Downloads**: If a download is interrupted, `uv` or `huggingface-cli` might leave partial files. Clear the specific blob in the HF cache.

**Sources**: [docker/Dockerfile.gpu:6-6](), [docs/CUSTOM_MODEL_USAGE.md:29-30]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- pyproject.toml
- src/vieneu/base.py
- src/vieneu/factory.py
- src/vieneu/fast.py
- src/vieneu/turbo.py
- src/vieneu_utils/phonemize_text.py

</details>



This glossary defines technical terms, architectural components, and domain-specific jargon used within the VieNeu-TTS codebase. It serves as a reference for engineers to understand the relationships between the high-level synthesis concepts and their low-level implementations.

## Core System Entities

### Vieneu (Factory)
The entry point for the SDK. It is a factory function that returns an instance of a `BaseVieneuTTS` subclass based on the requested `mode` (e.g., `v3turbo`, `fast`, `standard`).
*   **Implementation:** [src/vieneu/factory.py:3-43]()
*   **Modes:** Defaults to `v3turbo` which automatically selects between ONNX (CPU) and PyTorch (GPU) backends.

### BaseVieneuTTS
The abstract base class defining the standard interface for all TTS engines. It handles shared logic such as voice management, codec loading, and watermarking.
*   **Implementation:** [src/vieneu/base.py:36-40]()
*   **Key Methods:** `_load_codec`, `_resolve_ref_voice`, `_apply_watermark`.

### Model Backends
The codebase implements several backend engines targeting different hardware and performance profiles:

| Class Name | Mode String | Description |
| :--- | :--- | :--- |
| `V3TurboVieNeuTTS` | `v3turbo` | The default v3 engine. 48 kHz output. Uses ONNX for CPU (torch-free) and PyTorch for GPU. [src/vieneu/factory.py:19-21]() |
| `FastVieNeuTTS` | `fast` | GPU-optimized v2 engine using **LMDeploy** and **TurbomindEngine** for high-throughput inference. [src/vieneu/fast.py:15-18]() |
| `VieNeuTTS` | `standard` | The standard v2 engine supporting GGUF (via llama-cpp) or PyTorch backbones. [src/vieneu/factory.py:40-42]() |
| `TurboVieNeuTTS` | `turbo` | v2 Turbo engine for CPU (GGUF). [src/vieneu/factory.py:28-30]() |
| `RemoteVieNeuTTS` | `remote` | API client that connects to a `vieneu-serve` instance. [src/vieneu/factory.py:22-24]() |
| `XPUVieNeuTTS` | `xpu` | Specialized backend for Intel Arc GPUs using `torch.xpu`. [src/vieneu/factory.py:34-39]() |

### Code Entity Mapping: Factory to Engines

The following diagram bridges the natural language "Mode" selection to the specific code entities instantiated by the factory.

**VieNeu Factory Resolution Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMode["User selects 'mode'"]
    end

    subgraph "Code Entity Space: src/vieneu/factory.py"
        Factory["Vieneu() function"]
        V3T["V3TurboVieNeuTTS"]
        FAST["FastVieNeuTTS"]
        STD["VieNeuTTS"]
        REMOTE["RemoteVieNeuTTS"]
        XPU["XPUVieNeuTTS"]
    end

    UserMode -->|"mode='v3turbo'"| V3T
    UserMode -->|"mode='fast'"| FAST
    UserMode -->|"mode='standard'"| STD
    UserMode -->|"mode='remote'"| REMOTE
    UserMode -->|"mode='xpu'"| XPU

    V3T -.->|"Inherits"| Base["BaseVieneuTTS"]
    FAST -.->|"Inherits"| Base
    STD -.->|"Inherits"| Base
```
Sources: [src/vieneu/factory.py:3-43](), [src/vieneu/base.py:36-40]()

---

## Audio and Modeling Concepts

### Backbone
The Large Language Model (LLM) or Transformer that predicts speech tokens from text/phonemes.
*   **Formats:** PyTorch (`.safetensors`), GGUF (quantized for CPU), or ONNX.

### Codec
The neural audio compression component that converts discrete **speech tokens** into a continuous waveform.
*   **NeuCodec / DistillNeuCodec:** PyTorch implementations used in v1/v2 for 24 kHz audio. [src/vieneu/base.py:95-105]()
*   **NeuCodecOnnx:** An int8-quantized ONNX version of the decoder for torch-free CPU inference. [src/vieneu/base.py:75-85]()
*   **MOSS-Audio-Tokenizer-Nano:** The high-fidelity 48 kHz codec used in v3 Turbo. [README.md:17-18]()

### Speech Tokens
The discrete units generated by the backbone. These are integer IDs (indices) in the codec's codebook.
*   **ref_codes:** Tokens extracted from a reference audio clip to guide the voice characteristics during zero-shot cloning. [src/vieneu/fast.py:129-130]()

### G2P and Phonemization
**G2P (Grapheme-to-Phoneme)** is the process of converting text into phonetic representations.
*   **sea-g2p:** The underlying Rust-based library used for Vietnamese and English phonemization. [src/vieneu_utils/phonemize_text.py:11-12]()
*   **PuncNormalizer:** A wrapper around `sea-g2p.Normalizer` that ensures consistent punctuation (e.g., adding trailing periods) to improve synthesis stability. [src/vieneu_utils/phonemize_text.py:63-70]()
*   **phonemize:** The action of converting normalized text into the phoneme stream expected by the backbone.

### Voice Management
*   **voices.json:** A configuration file defining **preset voices**. It maps a name (e.g., "Bình An") to its reference tokens or speaker IDs. [src/vieneu/base.py:136-141]()
*   **Zero-shot Cloning:** Synthesizing speech in a new voice using only a 3-5s reference audio clip without fine-tuning. This is achieved by passing `ref_codes` to the model. [README.md:37-37]()
*   **Voice Embedding:** A 128-dimensional vector used in Turbo v2 models to represent speaker characteristics. [src/vieneu/turbo.py:69-78]()

---

## Technical Infrastructure

### LMDeploy & TurbomindEngine
A high-performance inference framework used by `FastVieNeuTTS`. It utilizes the **TurbomindEngine** for features like:
*   **KV Cache Quantization:** Managed via `quant_policy`. [src/vieneu/fast.py:29-29]()
*   **Prefix Caching:** Reusing computations for common prefixes (like speaker prompts). [src/vieneu/fast.py:28-28]()

### Streaming Internals
*   **overlap-add:** A technique to join audio chunks generated in a stream by cross-fading the edges to prevent audible "clicks". [src/vieneu/fast.py:9-11]()
*   **streaming_frames_per_chunk:** The number of codec frames generated before yielding audio to the user. [src/vieneu/base.py:49-49]()
*   **hop_length:** The number of audio samples between successive codec frames (typically 480 for 24 kHz). [src/vieneu/base.py:45-45]()

### Deployment and Tools
*   **uv:** The primary dependency manager and environment runner used for the project. [pyproject.toml:5-11]()
*   **eSpeak NG:** An external library required for phonemization of certain languages/symbols; its path is often configured via `PHONEMIZER_ESPEAK_LIBRARY`.
*   **bore tunnel:** A tool used in `serve.py` to create public URLs for local servers, enabling remote access to the TTS API.
*   **perth:** The library used for **Implicit Watermarking**, which embeds a non-audible identifier into the generated audio. [src/vieneu/base.py:121-123]()

### Data Flow: Text to Waveform

The following diagram maps the logical data flow to the code modules and functions responsible for each transformation.

**Synthesis Pipeline Data Flow**
```mermaid
graph LR
    subgraph "Input Processing"
        Text["Raw Text"]
        Norm["PuncNormalizer.normalize"]
        Phoneme["phonemize_text"]
    end

    subgraph "Inference Engine"
        Backbone["Backbone (LLM)"]
        Tokens["Speech Tokens (IDs)"]
    end

    subgraph "Audio Synthesis"
        Codec["NeuCodec.decode_code"]
        Watermark["PerthImplicitWatermarker"]
        Wav["Final .wav"]
    end

    Text --> Norm
    Norm --> Phoneme
    Phoneme --> Backbone
    Backbone --> Tokens
    Tokens --> Codec
    Codec --> Watermark
    Watermark --> Wav

    style Norm stroke-dasharray: 5 5
    style Codec stroke-dasharray: 5 5
```
Sources: [src/vieneu_utils/phonemize_text.py:63-70](), [src/vieneu/base.py:121-123](), [src/vieneu/fast.py:107-124]()

---

## Abbreviations Summary

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **GGUF** | GPT-Generated Unified Format | Quantized model format for CPU inference via llama.cpp. |
| **LoRA** | Low-Rank Adaptation | Fine-tuning technique used to add new voices with minimal data. |
| **PEFT** | Parameter-Efficient Fine-Tuning | The library used to manage LoRA adapters. |
| **ONNX** | Open Neural Network Exchange | Format used for torch-free inference on CPU/macOS. |
| **RTF** | Real-Time Factor | Performance metric (audio duration / generation time). |

Sources: [pyproject.toml:69-80](), [src/vieneu/base.py:15-34](), [src/vieneu/turbo.py:30-43](), [README.md:100-108]()