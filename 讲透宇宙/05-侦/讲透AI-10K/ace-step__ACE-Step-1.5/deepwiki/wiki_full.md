# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [acestep/acestep_v15_pipeline.py](acestep/acestep_v15_pipeline.py)
- [acestep/api_server.py](acestep/api_server.py)
- [acestep/core/generation/handler/__init__.py](acestep/core/generation/handler/__init__.py)
- [acestep/core/generation/handler/training_preset.py](acestep/core/generation/handler/training_preset.py)
- [acestep/core/generation/handler/training_preset_test.py](acestep/core/generation/handler/training_preset_test.py)
- [acestep/handler.py](acestep/handler.py)
- [acestep/llm_backend_compat.py](acestep/llm_backend_compat.py)
- [acestep/llm_backend_compat_test.py](acestep/llm_backend_compat_test.py)
- [acestep/llm_inference.py](acestep/llm_inference.py)
- [acestep/llm_inference_cfg_fixes_test.py](acestep/llm_inference_cfg_fixes_test.py)
- [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py](acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py)
- [acestep/third_parts/nano-vllm/pyproject.toml](acestep/third_parts/nano-vllm/pyproject.toml)
- [acestep/ui/gradio/api/api_routes.py](acestep/ui/gradio/api/api_routes.py)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/en/INSTALL.md](docs/en/INSTALL.md)
- [docs/en/UI_SUPPORT.md](docs/en/UI_SUPPORT.md)
- [docs/ja/INSTALL.md](docs/ja/INSTALL.md)
- [docs/zh/INSTALL.md](docs/zh/INSTALL.md)
- [pyproject.toml](pyproject.toml)
- [requirements-rocm-linux.txt](requirements-rocm-linux.txt)
- [requirements-rocm.txt](requirements-rocm.txt)
- [requirements-xpu.txt](requirements-xpu.txt)
- [requirements.txt](requirements.txt)
- [start_api_server_rocm.bat](start_api_server_rocm.bat)
- [start_gradio_ui_rocm.bat](start_gradio_ui_rocm.bat)
- [uv.lock](uv.lock)

</details>



This document introduces ACE-Step 1.5, its hybrid LM-DiT architecture, key components, and high-level system organization. ACE-Step 1.5 is an open-source music foundation model that combines a Language Model (LM) as a planner with a Diffusion Transformer (DiT) for audio synthesis.

---

## What is ACE-Step 1.5?

ACE-Step 1.5 achieves commercial-grade music generation on consumer hardware with minimal VRAM requirements (≥4GB for DiT-only mode, ≥6GB for LLM+DiT mode) [docs/en/INSTALL.md:26-34](). It is designed for high efficiency, capable of generating a full song in under 10 seconds on an RTX 3090 [README.md:41-42]().

**Key Characteristics**:
- **Hybrid Architecture**: A novel two-stage pipeline where the Language Model (LM) functions as an omni-capable planner—transforming user queries into song blueprints via Chain-of-Thought—while the Diffusion Transformer (DiT) performs the actual synthesis [README.md:43-45]().
- **Multi-Platform**: Native support for NVIDIA CUDA, AMD ROCm, Apple MLX (Apple Silicon), Intel XPU, and CPU-only inference [docs/en/INSTALL.md:26-34]().
- **Flexible Duration**: Supports generation from 10 seconds up to 10 minutes (600s) [acestep/llm_inference.py:27]().
- **Reinforcement Learning**: Alignment is achieved through intrinsic reinforcement learning, eliminating biases from external reward models [README.md:43-44]().
- **XL Series**: Includes a 4B-parameter DiT decoder variant for higher audio quality [README.md:26-26]().

**Sources**: [README.md:1-45](), [acestep/handler.py:62-176](), [acestep/llm_inference.py:48-82](), [docs/en/INSTALL.md:26-34]()

---

## System Entry Points

ACE-Step 1.5 provides multiple user-facing interfaces that route through standardized core handlers. The primary entry point for launching these services is `acestep_v15_pipeline.py` [acestep/acestep_v15_pipeline.py:144-182]().

**Interface to Code Entity Mapping**:

```mermaid
graph TB
    subgraph "User_Interfaces"
        GradioUI["Gradio Web UI<br/>acestep_v15_pipeline.py<br/>create_demo()"]
        RestAPI["REST API Server<br/>api_server.py<br/>create_app()"]
        OpenRouter["OpenRouter API<br/>openrouter_api_server.py"]
    end
    
    subgraph "Core_Orchestration"
        Handler["AceStepHandler<br/>acestep/handler.py"]
        LLMHandler["LLMHandler<br/>acestep/llm_inference.py"]
    end
    
    subgraph "Inference_API"
        GenMusic["generate_music()<br/>acestep/inference.py"]
        CreateSample["create_sample()<br/>acestep/inference.py"]
        FormatSample["format_sample()<br/>acestep/inference.py"]
    end
    
    GradioUI --> Handler
    GradioUI --> LLMHandler
    RestAPI --> Handler
    RestAPI --> LLMHandler
    OpenRouter --> LLMHandler
    
    Handler --> GenMusic
    LLMHandler --> GenMusic
    GenMusic --> CreateSample
    GenMusic --> FormatSample
```

**Key Entry Points**:

| Interface | File Path | Default Port | Primary Use Case |
|-----------|-----------|--------------|------------------|
| **Gradio Web UI** | [acestep/acestep_v15_pipeline.py:87-127]() | 7860 | Interactive generation, LoRA training, and dataset management. |
| **REST API** | [acestep/api_server.py:187-254]() | 8001 | FastAPI-based service for programmatic integration and job queuing. |
| **OpenRouter API** | `openrouter/openrouter_api_server.py` | 8002 | OpenAI-compatible Chat Completions API for music generation. |

**Sources**: [acestep/acestep_v15_pipeline.py:87-127](), [acestep/api_server.py:1-14](), [docs/en/INSTALL.md:57-79](), [pyproject.toml:96-101]()

---

## Core Architecture Components

### 1. AceStepHandler (The Synthesis Orchestrator)
The `AceStepHandler` class in [acestep/handler.py:62-100]() is the central business logic hub. It uses a heavy mixin architecture to encapsulate specialized behaviors:
- **Diffusion Control**: `DiffusionMixin` manages the iterative denoising process [acestep/handler.py:63]().
- **Audio Codecs**: `VaeEncodeMixin` and `VaeDecodeMixin` handle audio-to-latent and latent-to-audio conversions [acestep/handler.py:94-96]().
- **LoRA Management**: `LoraManagerMixin` provides runtime loading and merging of adapters [acestep/handler.py:80]().
- **Acceleration**: `MlxDitInitMixin` and `MlxVaeInitMixin` provide native Apple Silicon support [acestep/handler.py:83-86]().

### 2. LLMHandler (The Planner)
The `LLMHandler` in [acestep/llm_inference.py:48-82]() manages the 5Hz Language Model. It is responsible for:
- **Chain-of-Thought**: Expanding simple user prompts into detailed musical blueprints via `<think>` tags [acestep/llm_inference.py:51]().
- **Audio Code Generation**: Producing semantic audio codes (5Hz) that guide the DiT synthesis [acestep/llm_inference.py:49]().
- **Constrained Decoding**: Using `MetadataConstrainedLogitsProcessor` to ensure generated metadata (BPM, key, etc.) follows strict schemas [acestep/llm_inference.py:74]().

### 3. Inference Backends
The system supports multiple backends for the Language Model:
- **nano-vllm**: A lightweight vLLM implementation for high-speed CUDA inference [pyproject.toml:82](), [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:109-173]().
- **PyTorch (pt)**: Standard fallback for broad compatibility [acestep/llm_backend_compat.py:1-36]().
- **MLX**: Native acceleration for Apple Silicon [acestep/llm_inference.py:81-83]().

**Sources**: [acestep/handler.py:62-100](), [acestep/llm_inference.py:48-82](), [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:109-173]()

---

## Hybrid LM+DiT Generation Flow

The system operates in a two-phase "Plan-then-Synthesize" workflow.

**Natural Language to Code Entity Space Bridge**:

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Prompt["User Prompt<br/>'Epic Orchestral'"]
        Lyrics["Lyrics Prompt<br/>'[Verse] ...'"]
        CoT["LLMHandler.generate()<br/>acestep/llm_inference.py"]
    end
    
    subgraph "Latent_Code_Space"
        Codes["Audio Codes<br/>(5Hz semantic tokens)"]
        Metadata["Music Metadata<br/>(BPM, Key, Time Sig)"]
        Latents["DiT Latents<br/>(64-channel tensors)"]
        Diffusion["DiffusionMixin.diffusion_loop()<br/>acestep/handler.py"]
    end
    
    subgraph "Audio_Space"
        Decode["VaeDecodeMixin.vae_decode()<br/>acestep/handler.py"]
        Output["48kHz Stereo Audio"]
    end
    
    Prompt --> CoT
    Lyrics --> CoT
    CoT --> Codes
    CoT --> Metadata
    Codes --> Diffusion
    Metadata --> Diffusion
    Diffusion --> Latents
    Latents --> Decode
    Decode --> Output
```

1.  **Planning Phase**: The `LLMHandler` processes text inputs to generate structured metadata (BPM, key, time signature) and high-level audio codes via Chain-of-Thought reasoning [acestep/llm_inference.py:48-82]().
2.  **Synthesis Phase**: The `AceStepHandler` takes these codes and metadata as conditioning. The `DiffusionMixin` performs iterative denoising to create audio latents [acestep/handler.py:63]().
3.  **Decoding Phase**: The `VaeDecodeMixin` transforms the 64-channel latents back into a high-fidelity 48kHz stereo waveform [acestep/handler.py:94]().

**Sources**: [acestep/handler.py:62-100](), [acestep/llm_inference.py:48-82](), [README.md:43-45]()

---

## Key System Features

| Feature | Implementation | Description |
|:---|:---|:---|
| **Text-to-Music** | `task_type="text2music"` | Standard generation from caption and lyrics. |
| **Cover Generation** | `task_type="cover"` | Style transfer using reference audio tracks [README.md:69](). |
| **Repaint & Edit** | `task_type="repaint"` | Selective local audio editing and regeneration [README.md:70](). |
| **Multi-Track (Lego)** | `task_type="lego"` | Layered generation similar to DAW "Add Layer" features [README.md:72](). |
| **LoRA Training** | `LoraManagerMixin` | Efficient fine-tuning on consumer GPUs (12GB VRAM) [acestep/handler.py:80](), [README.md:79](). |
| **MLX Acceleration** | `mlx_decoder` | Native Apple Silicon acceleration for DiT and VAE [acestep/handler.py:165-176](). |
| **Quality Scoring** | `LyricScoreMixin` | Automatic quality assessment for generated audio [acestep/handler.py:78](). |

**Sources**: [acestep/handler.py:62-100](), [README.md:48-81]()

---

## Platform-Specific Optimization

ACE-Step 1.5 dynamically configures itself based on detected hardware via `get_gpu_config` [acestep/acestep_v15_pipeline.py:149-150]().

-   **NVIDIA CUDA**: Supports `nano-vllm` for high-speed LM inference and quantization (INT8/FP8/w8a8) [acestep/handler.py:152-154](), [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:109-173]().
-   **Apple Silicon (MLX)**: Uses the `mlx` backend for native acceleration on M-series chips, including unified memory optimizations and chunked VAE decoding [acestep/handler.py:165-176](), [pyproject.toml:45-46]().
-   **AMD ROCm**: Utilizes PyTorch (`pt`) backend with ROCm-specific environment variables for optimization [docs/en/INSTALL.md:116]().
-   **Intel XPU**: Supports Intel Arc/Data Center GPUs via the PyTorch backend [docs/en/INSTALL.md:31]().

**Sources**: [acestep/handler.py:165-176](), [acestep/acestep_v15_pipeline.py:149-182](), [docs/en/INSTALL.md:26-34](), [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:127-130]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [README.md](README.md)
- [acestep/launcher_compat_test.py](acestep/launcher_compat_test.py)
- [acestep/launcher_legacy_torch_fix_test.py](acestep/launcher_legacy_torch_fix_test.py)
- [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py](acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py)
- [acestep/third_parts/nano-vllm/pyproject.toml](acestep/third_parts/nano-vllm/pyproject.toml)
- [acestep/ui/gradio/api/api_routes.py](acestep/ui/gradio/api/api_routes.py)
- [acestep/ui/gradio/events/generation/service_init.py](acestep/ui/gradio/events/generation/service_init.py)
- [acestep/ui/gradio/events/generation/service_init_test.py](acestep/ui/gradio/events/generation/service_init_test.py)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/en/INSTALL.md](docs/en/INSTALL.md)
- [docs/en/UI_SUPPORT.md](docs/en/UI_SUPPORT.md)
- [docs/ja/INSTALL.md](docs/ja/INSTALL.md)
- [docs/zh/INSTALL.md](docs/zh/INSTALL.md)
- [pyproject.toml](pyproject.toml)
- [requirements-rocm-linux.txt](requirements-rocm-linux.txt)
- [requirements-rocm.txt](requirements-rocm.txt)
- [requirements-xpu.txt](requirements-xpu.txt)
- [requirements.txt](requirements.txt)
- [start_api_server.bat](start_api_server.bat)
- [start_api_server.sh](start_api_server.sh)
- [start_api_server_macos.sh](start_api_server_macos.sh)
- [start_api_server_rocm.bat](start_api_server_rocm.bat)
- [start_gradio_ui.bat](start_gradio_ui.bat)
- [start_gradio_ui.sh](start_gradio_ui.sh)
- [start_gradio_ui_macos.sh](start_gradio_ui_macos.sh)
- [start_gradio_ui_rocm.bat](start_gradio_ui_rocm.bat)

</details>



This page provides an overview of initial setup and first usage of ACE-Step 1.5. It covers system requirements, installation options, main entry points, and the first-run workflow. For detailed instructions, see the child pages: [Installation & Dependencies](#2.1), [Model Management](#2.2), and [Quick Start Guide](#2.3).

## Prerequisites

ACE-Step 1.5 requires Python 3.11-3.12 and supports multiple hardware platforms. The system automatically adapts to available resources.

| Requirement | Specification |
|-------------|--------------|
| Python | 3.11-3.12 (stable release, not pre-release) [[pyproject.toml:6-6]()] |
| GPU | CUDA GPU recommended; also supports MPS, ROCm, Intel XPU, CPU [[docs/en/INSTALL.md:31-31]()] |
| VRAM | ≥4GB for DiT-only mode; ≥6GB for LLM+DiT [[docs/en/INSTALL.md:32-32]()] |
| Disk Space | ~10GB for core models [[docs/en/INSTALL.md:33-33]()] |
| OS | Windows, Linux, macOS [[docs/en/INSTALL.md:89-98]()] |

**Platform-specific notes:**
- **Windows ROCm**: Requires Python 3.12 (AMD officially provides 3.12 wheels only) [[README.md:102-102]()] [[docs/en/INSTALL.md:30-30]()].
- **macOS Apple Silicon**: Uses the `mlx` backend for native acceleration via `mlx` and `mlx-lm` libraries [[start_gradio_ui_macos.sh:75-75]()] [[pyproject.toml:45-46]()].
- **Linux**: Requires `git` installed via system package manager for update checks [[docs/en/INSTALL.md:131-131]()].

Sources: [docs/en/INSTALL.md:26-34](), [README.md:100-102](), [pyproject.toml:6-46](), [start_gradio_ui_macos.sh:75-75]()

## Installation Methods

Three primary installation methods are available, each suited to different use cases:

Title: ACE-Step Installation Flow
```mermaid
graph TB
    subgraph "Installation Methods"
        [UV_Node] -- "uv Package Manager<br/>(Recommended)" --> UV
        [Port_Node] -- "Portable Packages<br/>(Windows/macOS)" --> Portable
        [Man_Node] -- "Manual Installation<br/>(pip + venv)" --> Manual
    end
    
    UV --> UV_Steps["1. Install uv<br/>2. Clone repo<br/>3. uv sync<br/>4. uv run acestep"]
    Portable --> Port_Steps["1. Download .7z/.zip<br/>2. Extract<br/>3. Run start_gradio_ui script"]
    Manual --> Man_Steps["1. Create venv<br/>2. Install PyTorch<br/>3. pip install -e .<br/>4. python acestep/acestep_v15_pipeline.py"]
    
    UV_Steps --> Models["Models auto-download<br/>on first run"]
    Port_Steps --> Models
    Man_Steps --> Models
    
    Models --> FirstRun["Open localhost:7860<br/>(Gradio UI)"]
```

**uv method** (cross-platform):
- Automated dependency management via `uv sync` which handles complex platform-specific wheels for `torch`, `torchvision`, and `torchaudio` [[pyproject.toml:8-24]()] [[pyproject.toml:112-112]()].
- Commands: `uv sync`, `uv run acestep` [[README.md:112-115]()].
- See [Installation & Dependencies](#2.1) for detailed steps.

**Portable packages**:
- **Windows**: Pre-configured with `python_embedded` and CUDA 12.8 [[docs/en/INSTALL.md:280-287]()].
- **macOS**: Pre-configured with MLX backend; script handles quarantine removal and ad-hoc signing for macOS Sequoia [[start_api_server_macos.sh:143-154]()].
- Includes launch scripts like `start_gradio_ui.bat` [[start_gradio_ui.bat:3-4]()].

**Manual installation**:
- For custom environments (Conda, venv, system Python).
- Direct control over PyTorch version and dependencies via `requirements.txt` [[requirements.txt:1-59]()].

Sources: [README.md:104-119](), [docs/en/INSTALL.md:37-80](), [pyproject.toml:8-24](), [start_api_server_macos.sh:143-154]()

## System Entry Points

ACE-Step provides multiple interfaces. All entry points share core logic for model orchestration and inference.

Title: Bridge: Natural Language Space to Code Entity Space
```mermaid
graph TB
    subgraph "Launch Commands"
        [L_UV_Run] -- "uv run acestep" --> UV_Run
        [L_UV_API] -- "uv run acestep-api" --> UV_API
        [L_Script_UI] -- "start_gradio_ui.bat/.sh" --> Script_UI
        [L_Script_API] -- "start_api_server.bat/.sh" --> Script_API
    end
    
    subgraph "Entry Point Scripts"
        [EP_Pipeline] -- "acestep_v15_pipeline.py" --> Pipeline
        [EP_APIServer] -- "api_server.py" --> APIServer
        [EP_OpenRouter] -- "openrouter_api_server.py" --> OpenRouter
    end
    
    subgraph "Core Orchestration"
        [AceStepH_Node] -- "AceStepHandler<br/>(acestep/handler.py)" --> AceStepH
        [LLMH_Node] -- "LLMHandler<br/>(acestep/llm_inference.py)" --> LLMH
        [Runner_Node] -- "ModelRunner<br/>(nanovllm/engine/model_runner.py)" --> Runner
    end
    
    subgraph "User Interfaces"
        [UI_Gradio] -- "Gradio Web UI<br/>(acestep/ui/gradio)" --> Gradio
        [UI_RestAPI] -- "FastAPI REST Server<br/>(acestep/api_server.py)" --> RestAPI
        [UI_ORAPI] -- "OpenRouter API<br/>(openrouter/openrouter_api_server.py)" --> ORAPI
    end
    
    UV_Run --> Pipeline
    Script_UI --> Pipeline
    
    UV_API --> APIServer
    Script_API --> APIServer
    
    Pipeline --> AceStepH
    Pipeline --> LLMH
    APIServer --> AceStepH
    APIServer --> LLMH
    LLMH --> Runner
    
    Pipeline --> Gradio
    APIServer --> RestAPI
    OpenRouter --> ORAPI
```

**Gradio Web UI**:
- Interactive browser-based interface. Entry point: `acestep/acestep_v15_pipeline.py` [[pyproject.toml:97-97]()].
- Default port: 7860 [[start_gradio_ui.bat:16-16]()].

**REST API Server**:
- Asynchronous HTTP endpoints. Entry point: `acestep/api_server.py` [[pyproject.toml:98-98]()].
- Default port: 8001 [[start_api_server_macos.sh:21-21]()].
- Supports task-based generation with results stored in `diskcache` [[acestep/ui/gradio/api/api_routes.py:102-106]()].

**OpenRouter API**:
- OpenAI Chat Completions-compatible server. Entry point: `openrouter/openrouter_api_server.py` [[pyproject.toml:100-100]()].

Sources: [pyproject.toml:96-100](), [docs/en/INSTALL.md:57-78](), [acestep/ui/gradio/api/api_routes.py:102-106]()

## First Run Workflow

On first launch, ACE-Step performs automatic initialization including hardware detection and model downloading.

Title: Initialization Sequence
```mermaid
sequenceDiagram
    participant User
    participant App as "Application Entry<br/>(acestep_v15_pipeline.py)"
    participant DL as "model_downloader.py"
    participant LLM as "LLMHandler"
    participant Runner as "ModelRunner"

    User->>App: Launch (e.g., start_gradio_ui.bat)
    Note over App: Detect Hardware (CUDA/MPS/CPU)
    
    App->>DL: main() / ensure_models_present()
    alt Models Missing
        DL->>DL: Download from HuggingFace/ModelScope
    end
    
    App->>LLM: initialize_llm()
    Note over LLM: Select Backend (vllm/pt/mlx)
    
    opt vLLM Backend
        LLM->>Runner: __init__(config)
        Runner->>Runner: Detect Compute Capability
        Note over Runner: Set dtype (bfloat16/float16)
    end
    
    App-->>User: Interface Ready
```

**GPU Detection & Precision**:
- `ModelRunner` detects GPU compute capability. Bfloat16 is enabled for Ampere (8.0) or newer [[acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:134-140]()].
- If bfloat16 is requested but unsupported, it falls back to float16 [[acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:165-168]()].

**Model Download**:
- Automatic download is handled by `acestep-download` (aliased to `acestep.model_downloader:main`) [[pyproject.toml:99-99]()].
- Supports preferred sources: `huggingface` or `modelscope` [[start_gradio_ui.bat:43-45]()].

Sources: [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:134-171](), [pyproject.toml:99-99](), [start_gradio_ui.bat:43-45]()

## Configuration System

ACE-Step uses a layered configuration system combining environment variables, `.env` files, and CLI arguments.

**Key configuration parameters**:

| Parameter | Env Variable / Script Variable | Purpose |
|-----------|--------------------------------|---------|
| DiT Model | `CONFIG_PATH` | Selects DiT variant (e.g., `acestep-v15-turbo`) [[start_gradio_ui.bat:29-29]()] |
| LM Model | `LM_MODEL_PATH` | Selects Language Model (0.6B, 1.7B, 4B) [[start_gradio_ui.bat:30-30]()] |
| LM Backend | `ACESTEP_LM_BACKEND` | `vllm`, `pt`, or `mlx` [[start_gradio_ui_macos.sh:75-75]()] |
| LLM Init | `INIT_LLM` | Force enable/disable LLM features (`auto`, `true`, `false`) [[start_gradio_ui.bat:38-40]()] |
| Update Check | `CHECK_UPDATE` | Enable/disable git pull on startup [[start_gradio_ui.bat:49-49]()] |

Sources: [start_gradio_ui.bat:16-61](), [start_gradio_ui_macos.sh:11-69](), [docs/en/INSTALL.md:247-260]()

## Quick Start Paths

### Path 1: Gradio Web UI (Standard)
```bash
# Clone and launch
git clone https://github.com/ACE-Step/ACE-Step-1.5.git
cd ACE-Step-1.5
uv sync
uv run acestep
```
Open [http://localhost:7860](http://localhost:7860) [[README.md:121-121]()].

### Path 2: REST API (Integrations)
```bash
uv run acestep-api
```
Open [http://localhost:8001/docs](http://localhost:8001/docs) for the Swagger UI [[start_api_server_macos.sh:138-138]()].

### Path 3: Launch Scripts (One-Click)
Use `start_gradio_ui.bat` (Windows) or `./start_gradio_ui.sh` (Linux/macOS) to handle environment setup and update checks automatically [[docs/en/INSTALL.md:83-98]()].

## Next Steps

- **[Installation & Dependencies](#2.1)** — Platform-specific requirements for CUDA, ROCm, and Apple Silicon.
- **[Model Management](#2.2)** — Details on model variants (Turbo vs SFT) and XL series.
- **[Quick Start Guide](#2.3)** — Walkthrough of first generation and UI parameters.

Sources: [README.md:26-38](), [docs/en/INSTALL.md:1-22]()

---

# Page: Installation & Dependencies

# Installation & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/acestep-docs/SKILL.md](.claude/skills/acestep-docs/SKILL.md)
- [.claude/skills/acestep-docs/getting-started/README.md](.claude/skills/acestep-docs/getting-started/README.md)
- [.claude/skills/acestep-docs/guides/ENVIRONMENT_SETUP.md](.claude/skills/acestep-docs/guides/ENVIRONMENT_SETUP.md)
- [.claude/skills/acestep-docs/guides/SCRIPT_CONFIGURATION.md](.claude/skills/acestep-docs/guides/SCRIPT_CONFIGURATION.md)
- [.claude/skills/acestep-docs/guides/UPDATE_AND_BACKUP.md](.claude/skills/acestep-docs/guides/UPDATE_AND_BACKUP.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [acestep/launcher_compat_test.py](acestep/launcher_compat_test.py)
- [acestep/launcher_legacy_torch_fix_test.py](acestep/launcher_legacy_torch_fix_test.py)
- [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py](acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py)
- [acestep/third_parts/nano-vllm/pyproject.toml](acestep/third_parts/nano-vllm/pyproject.toml)
- [acestep/ui/gradio/events/generation/service_init.py](acestep/ui/gradio/events/generation/service_init.py)
- [acestep/ui/gradio/events/generation/service_init_test.py](acestep/ui/gradio/events/generation/service_init_test.py)
- [check_update.bat](check_update.bat)
- [check_update.sh](check_update.sh)
- [install_uv.bat](install_uv.bat)
- [install_uv.sh](install_uv.sh)
- [merge_config.bat](merge_config.bat)
- [merge_config.sh](merge_config.sh)
- [proxy_config.txt.example](proxy_config.txt.example)
- [pyproject.toml](pyproject.toml)
- [quick_test.bat](quick_test.bat)
- [quick_test.sh](quick_test.sh)
- [requirements-rocm-linux.txt](requirements-rocm-linux.txt)
- [requirements-rocm.txt](requirements-rocm.txt)
- [requirements-xpu.txt](requirements-xpu.txt)
- [requirements.txt](requirements.txt)
- [start_api_server.bat](start_api_server.bat)
- [start_api_server.sh](start_api_server.sh)
- [start_api_server_macos.sh](start_api_server_macos.sh)
- [start_api_server_rocm.sh](start_api_server_rocm.sh)
- [start_gradio_ui.bat](start_gradio_ui.bat)
- [start_gradio_ui.sh](start_gradio_ui.sh)
- [start_gradio_ui_macos.sh](start_gradio_ui_macos.sh)
- [start_gradio_ui_macos_manual.sh](start_gradio_ui_macos_manual.sh)
- [start_gradio_ui_manual.sh](start_gradio_ui_manual.sh)
- [start_gradio_ui_rocm.bat](start_gradio_ui_rocm.bat)
- [start_gradio_ui_rocm.sh](start_gradio_ui_rocm.sh)
- [start_gradio_ui_rocm_manual.bat](start_gradio_ui_rocm_manual.bat)
- [start_gradio_ui_rocm_manual.sh](start_gradio_ui_rocm_manual.sh)
- [test_env_detection.bat](test_env_detection.bat)
- [test_git_update.bat](test_git_update.bat)

</details>



This page covers system requirements, installation procedures, dependency management, and platform-specific setup for ACE-Step v1.5. It documents how to install the project using `uv` or `pip`, configure platform-specific backends (CUDA/ROCm/XPU/MPS), and handle initialization logic across different hardware tiers.

## System Requirements

ACE-Step v1.5 installation requirements vary by platform and hardware capability. The system employs a tier-based logic to enable or disable heavy components like the Language Model (LM) based on available resources.

| Component | Requirement | Technical Details |
|-----------|-------------|-------------------|
| **Python** | 3.11-3.12 | Requires `requires-python = ">=3.11,<3.13"` [pyproject.toml:6-6](). ROCm on Windows specifically requires 3.12 [start_gradio_ui_rocm.bat:5-5](). |
| **Operating System** | Windows, Linux, macOS ARM64 | Platform markers in `tool.uv` control environment resolution [pyproject.toml:74-79](). |
| **GPU** | CUDA GPU recommended | Supports NVIDIA CUDA, AMD ROCm [start_gradio_ui_rocm.bat:3-3](), Intel XPU [requirements-xpu.txt:1-5](), and Apple Silicon MLX [start_gradio_ui_macos.sh:2-4](). |
| **VRAM** | 4GB minimum, 6GB+ recommended | LLM is auto-enabled/disabled based on VRAM: <=6GB VRAM disables LLM by default [start_gradio_ui.bat:34-36](). |
| **Disk Space** | ~10GB for core models | Models are managed via `acestep-download` [pyproject.toml:99-99](). |

Sources: [pyproject.toml:6-24](), [start_gradio_ui_rocm.bat:1-7](), [start_gradio_ui.bat:33-40](), [requirements-xpu.txt:1-5]()

---

## Installation Methods

ACE-Step v1.5 supports multiple installation methods. All methods ultimately invoke entry points defined in `[project.scripts]` [pyproject.toml:96-101]().

### Dependency Resolution Flow (uv Method)

Title: "Platform-Specific Dependency Resolution"
```mermaid
graph TB
    UVSync["uv sync"]
    ReadPyProject["Read pyproject.toml"]
    PlatformDetect["Platform Detection"]
    
    subgraph "PyTorch Selection"
        WinCUDA["Windows CUDA 12.8<br/>torch==2.7.1+cu128"]
        LinuxX64["Linux x86_64 CUDA 12.8<br/>torch==2.10.0+cu128"]
        LinuxARM["Linux aarch64 CUDA 13.0<br/>torch==2.10.0+cu130"]
        MacOS["macOS arm64 MPS<br/>torch>=2.9.1"]
    end
    
    InstallCore["Install Core Dependencies<br/>transformers, diffusers,<br/>gradio, accelerate"]
    
    subgraph "Platform Backends"
        MLX["macOS arm64:<br/>mlx, mlx-lm"]
        NanoVLLM["Non-macOS:<br/>nano-vllm, triton, flash-attn"]
    end
    
    UVSync --> ReadPyProject --> PlatformDetect
    
    PlatformDetect -->|"sys_platform == 'win32'"| WinCUDA
    PlatformDetect -->|"linux & x86_64"| LinuxX64
    PlatformDetect -->|"linux & aarch64"| LinuxARM
    PlatformDetect -->|"darwin & arm64"| MacOS
    
    WinCUDA --> InstallCore
    LinuxX64 --> InstallCore
    LinuxARM --> InstallCore
    MacOS --> InstallCore
    
    InstallCore --> MLX
    InstallCore --> NanoVLLM
```
Sources: [pyproject.toml:8-61](), [pyproject.toml:81-94]()

---

## uv Installation (Recommended)

The `uv` package manager is the recommended tool for fast dependency resolution and virtual environment management.

### Syncing Dependencies
The `uv sync` command uses index definitions [pyproject.toml:63-72]() and source mappings [pyproject.toml:81-94]() to install the correct PyTorch build based on the environment marker.

```toml
[[tool.uv.index]]
name = "pytorch-cu128"
url = "https://download.pytorch.org/whl/cu128"
explicit = true

[tool.uv.sources]
torch = [
    { index = "pytorch-cu128", marker = "sys_platform == 'win32' or (sys_platform == 'linux' and platform_machine == 'x86_64')" },
    { index = "pytorch-cu130", marker = "sys_platform == 'linux' and platform_machine == 'aarch64'" }
]
```

### Local Package Installation
The `nano-vllm` package is installed as a local path dependency [pyproject.toml:82-82]() from `acestep/third_parts/nano-vllm`. It includes its own build requirements [acestep/third_parts/nano-vllm/pyproject.toml:1-3]() and specific platform dependencies like `triton-windows` [acestep/third_parts/nano-vllm/pyproject.toml:16-16]() and `flash-attn` wheels [acestep/third_parts/nano-vllm/pyproject.toml:19-20]().

Sources: [pyproject.toml:63-94](), [acestep/third_parts/nano-vllm/pyproject.toml:1-22]()

---

## Platform-Specific Setup

### Windows (NVIDIA CUDA)
Uses `torch==2.7.1+cu128` [pyproject.toml:10-12](). The `start_gradio_ui.bat` script auto-detects `python_embedded` or `uv` environments [start_gradio_ui.bat:141-163]().

### Windows (AMD ROCm)
Requires Python 3.12 [start_gradio_ui_rocm.bat:5-5](). It forces the PyTorch (`pt`) LM backend to bypass `nano-vllm` dependencies [start_gradio_ui_rocm.bat:14-14]() and sets critical environment variables:
- `HSA_OVERRIDE_GFX_VERSION=11.0.0` for RDNA3 architecture [start_gradio_ui_rocm.bat:19-19]().
- `MIOPEN_FIND_MODE=FAST` to optimize MIOpen kernel selection [start_gradio_ui_rocm.bat:26-26]().

### macOS (Apple Silicon)
Uses the `mlx` backend for native acceleration [start_gradio_ui_macos.sh:75-75](). The `start_gradio_ui_macos.sh` script verifies the `arm64` architecture [start_gradio_ui_macos.sh:153-161]() and performs a one-time fix for MLX package compatibility if `mlx.core` fails to import [start_gradio_ui_macos.sh:165-177]().

### Linux (CUDA)
Supports `x86_64` (CUDA 12.8) [pyproject.toml:14-16]() and `aarch64` (CUDA 13.0) [pyproject.toml:18-20](). Distributed inference uses the `nccl` backend on Linux [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:128-129]().

Sources: [pyproject.toml:10-20](), [start_gradio_ui_rocm.bat:14-26](), [start_gradio_ui_macos.sh:75-177](), [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:128-129]()

---

## Dependency Architecture

ACE-Step manages dependencies through several files tailored for hardware backends.

### Core Dependencies
Shared across all platforms [pyproject.toml:26-39]():
- `transformers`: `>=4.51.0,<4.58.0`
- `gradio`: `==6.2.0`
- `fastapi`: `>=0.110.0`
- `vector-quantize-pytorch`: `>=1.27.15`
- `torchao`: used for quantization optimizations [pyproject.toml:41-42]().

### Specialized Requirements
- **ROCm Linux**: Excludes `torchcodec` as it is not supported [requirements-rocm-linux.txt:16-16]().
- **Intel XPU**: Uses the `xpu` index [requirements-xpu.txt:2-2]() and `torchao<0.16.0` [requirements-xpu.txt:22-22]().
- **nano-vllm**: Requires `triton` and `flash-attn` for CUDA platforms [acestep/third_parts/nano-vllm/pyproject.toml:16-20]().

Title: "Code Entity to System Mapping"
```mermaid
graph LR
    subgraph "Natural Language Space"
        GenUI["Gradio Web UI"]
        RestAPI["REST API Server"]
        LLMBackend["LLM Inference Engine"]
        ServiceInit["Service Initialization"]
    end

    subgraph "Code Entity Space"
        Entry1["acestep/acestep_v15_pipeline.py"]
        Entry2["acestep/api_server.py"]
        Runner["nanovllm/engine/model_runner.py"]
        InitWrap["acestep/ui/gradio/events/generation/service_init.py:init_service_wrapper"]
    end

    GenUI -.-> Entry1
    RestAPI -.-> Entry2
    LLMBackend -.-> Runner
    ServiceInit -.-> InitWrap
```
Sources: [pyproject.toml:97-98](), [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:109-111](), [acestep/ui/gradio/events/generation/service_init.py:55-55]()

---

## Entry Points & Runtime Initialization

### Console Scripts
The following console scripts are available after installation via `uv` or `pip install -e .`:

| Command | Entry Point | Purpose |
|---------|-------------|---------|
| `acestep` | `acestep.acestep_v15_pipeline:main` | Launch Gradio Web UI [pyproject.toml:97-97]() |
| `acestep-api` | `acestep.api_server:main` | Launch FastAPI REST Server [pyproject.toml:98-98]() |
| `acestep-download` | `acestep.model_downloader:main` | Model management CLI [pyproject.toml:99-99]() |
| `acestep-openrouter`| `openrouter.openrouter_api_server:main` | OpenAI-compatible API [pyproject.toml:100-100]() |

### Service Initialization Flow
The `init_service_wrapper` function orchestrates the initialization of both the DiT and LLM handlers [acestep/ui/gradio/events/generation/service_init.py:55-70](). It handles:
1. **Quantization Selection**: Automatically selects `w8a8_dynamic` for pre-Ampere CUDA devices or `int8_weight_only` for newer ones [acestep/ui/gradio/events/generation/service_init.py:21-46]().
2. **Backend Resolution**: Validates and resolves the LM backend (e.g., `mlx` for macOS, `vllm` for CUDA) based on the hardware tier [acestep/ui/gradio/events/generation/service_init.py:110-117]().
3. **VRAM Constraints**: Warns users if they attempt to load an XL model on GPUs with less than 16GB VRAM [acestep/ui/gradio/events/generation/service_init.py:168-174]().

### ModelRunner (nano-vllm)
The `ModelRunner` in `nano-vllm` initializes the LLM backend. It detects GPU compute capability to determine `bfloat16` support [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:134-140]() and sets the default device to `cuda` [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:172-172](). For multi-GPU setups, it finds available ports for distributed initialization using `gloo` (Windows) or `nccl` (Linux) [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:124-130]().

Sources: [pyproject.toml:96-101](), [acestep/ui/gradio/events/generation/service_init.py:21-182](), [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:109-173]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [acestep/audio_utils.py](acestep/audio_utils.py)
- [acestep/audio_utils_test.py](acestep/audio_utils_test.py)
- [acestep/core/generation/handler/init_service.py](acestep/core/generation/handler/init_service.py)
- [acestep/core/generation/handler/init_service_catalog.py](acestep/core/generation/handler/init_service_catalog.py)
- [acestep/core/generation/handler/init_service_downloads.py](acestep/core/generation/handler/init_service_downloads.py)
- [acestep/core/generation/handler/init_service_loader.py](acestep/core/generation/handler/init_service_loader.py)
- [acestep/core/generation/handler/init_service_loader_components.py](acestep/core/generation/handler/init_service_loader_components.py)
- [acestep/core/generation/handler/init_service_memory_basic.py](acestep/core/generation/handler/init_service_memory_basic.py)
- [acestep/core/generation/handler/init_service_memory_transfer.py](acestep/core/generation/handler/init_service_memory_transfer.py)
- [acestep/core/generation/handler/init_service_offload_context.py](acestep/core/generation/handler/init_service_offload_context.py)
- [acestep/core/generation/handler/init_service_orchestrator.py](acestep/core/generation/handler/init_service_orchestrator.py)
- [acestep/core/generation/handler/init_service_setup.py](acestep/core/generation/handler/init_service_setup.py)
- [acestep/core/generation/handler/init_service_test.py](acestep/core/generation/handler/init_service_test.py)
- [acestep/launcher_compat.py](acestep/launcher_compat.py)
- [acestep/model_downloader.py](acestep/model_downloader.py)
- [acestep/model_downloader_test.py](acestep/model_downloader_test.py)
- [acestep/ui/gradio/interfaces/generation_service_config.py](acestep/ui/gradio/interfaces/generation_service_config.py)
- [acestep/ui/gradio/interfaces/generation_service_config_rows.py](acestep/ui/gradio/interfaces/generation_service_config_rows.py)
- [cli.py](cli.py)
- [docs/en/ALT_VAE.md](docs/en/ALT_VAE.md)
- [docs/en/CLI.md](docs/en/CLI.md)

</details>



This page covers the model artifacts used by ACE-Step 1.5, including checkpoint organization, model variants, downloading procedures, and hardware-based model selection. For initial installation and dependency setup, see [Installation & Dependencies](). For launching the system after models are ready, see [Quick Start Guide]().

---

## Model Architecture Overview

ACE-Step 1.5 uses a hybrid architecture with four primary model components that work together during generation. The system state is managed by the `AceStepHandler` class, which uses a mixin-based architecture for initialization and runtime operations.

**Natural Language Space to Code Entity Space: Model Components**

```mermaid
graph TB
    subgraph "Core Model Components"
        DiT["DiT Decoder<br/>(Diffusion Transformer)<br/>acestep-v15-turbo/base/sft"]
        VAE["VAE Oobleck<br/>(Audio Codec)<br/>64-channel latents"]
        TextEnc["Text Encoder<br/>Qwen3-Embedding-0.6B"]
        LM["5Hz Language Model<br/>acestep-5Hz-lm-0.6B/1.7B/4B<br/>Chain-of-Thought planner"]
    end
    
    subgraph "AceStepHandler (Runtime State)"
        model["self.model<br/>(DiT decoder)"]
        vae["self.vae<br/>(audio encoder/decoder)"]
        text_encoder["self.text_encoder"]
        text_tokenizer["self.text_tokenizer"]
    end
    
    subgraph "Checkpoint Storage (Local Disk)"
        ckpt_dit["checkpoints/acestep-v15-turbo/"]
        ckpt_vae["checkpoints/vae/"]
        ckpt_text["checkpoints/Qwen3-Embedding-0.6B/"]
        ckpt_lm["checkpoints/acestep-5Hz-lm-1.7B/"]
    end
    
    ckpt_dit --> DiT
    ckpt_vae --> VAE
    ckpt_text --> TextEnc
    ckpt_lm --> LM
    
    DiT --> model
    VAE --> vae
    TextEnc --> text_encoder
    TextEnc --> text_tokenizer
```

**Model Component Responsibilities:**

| Component | Purpose | Checkpoint Location | Handler Attribute |
|-----------|---------|---------------------|-------------------|
| **DiT Decoder** | Diffusion-based audio synthesis (8–50 steps) | `checkpoints/acestep-v15-*` | `self.model` |
| **VAE Oobleck** | Encode/decode audio ↔ latent space (64 channels) | `checkpoints/vae/` | `self.vae` |
| **Text Encoder** | Text → embeddings for conditioning | `checkpoints/Qwen3-Embedding-0.6B/` | `self.text_encoder`, `self.text_tokenizer` |
| **Language Model** | CoT reasoning, metadata generation | `checkpoints/acestep-5Hz-lm-*` | Managed by `LLMHandler` |

**Sources:** [acestep/core/generation/handler/init_service_orchestrator.py:155-172](), [acestep/core/generation/handler/init_service_loader_components.py:49-60](), [acestep/core/generation/handler/init_service_loader_components.py:90-102]()

---

## Checkpoint Directory Structure

Models are organized under a `checkpoints/` directory. The path is resolved by `get_checkpoints_dir()`, which respects environment variables and project structure.

**Path Resolution Logic:**
1.  `ACESTEP_CHECKPOINTS_DIR`: Direct pointer to a shared directory. [acestep/model_downloader_test.py:91-98]()
2.  `ACESTEP_PROJECT_ROOT/checkpoints`: Appends `checkpoints` to the defined project root. [acestep/model_downloader_test.py:84-89]()
3.  `<cwd>/checkpoints`: Fallback to current working directory. [acestep/model_downloader_test.py:71-76]()

The `InitServiceCatalogMixin` provides methods to discover available checkpoints:
- `get_available_acestep_v15_models()`: Scans the checkpoint directory for folders starting with `acestep-v15-`. [acestep/core/generation/handler/init_service_catalog.py:34-46]()

**Sources:** [acestep/model_downloader.py:25-43](), [acestep/model_downloader_test.py:64-121]()

---

## Model Downloading

### Smart Download System

ACE-Step implements a `_smart_download` function that automatically detects the network environment. It probes for Google access to determine if it should prefer HuggingFace or ModelScope. [acestep/model_downloader.py:140-160]()

**Download Flow in `initialize_service`:**

```mermaid
sequenceDiagram
    participant User as CLI/UI
    participant Handler as AceStepHandler
    participant Orch as InitServiceOrchestratorMixin
    participant DL as InitServiceDownloadsMixin
    participant Tool as model_downloader
    
    User->>Handler: initialize_service(config_path)
    Handler->>Orch: initialize_service()
    Orch->>DL: _ensure_models_present()
    
    DL->>Tool: check_main_model_exists()
    alt Missing Core Components
        DL->>Tool: ensure_main_model(prefer_source)
        Tool->>Tool: _smart_download(VAE, TextEncoder, Turbo, LM)
    end
    
    DL->>Tool: check_model_exists(config_path)
    alt Missing Specific DiT
        DL->>Tool: ensure_dit_model(config_path)
        Tool->>Tool: _smart_download(DiT variant)
    end
    
    Orch->>DL: _sync_model_code_if_needed()
    DL->>Tool: _sync_model_code_files()
```

### Model Code Synchronization
To prevent version drift between the installed library and the downloaded checkpoints, the system uses `_sync_model_code_files`. This copies `.py` files from `acestep/models/{variant}/` into the checkpoint directory, overwriting the versions downloaded from the hub. [acestep/model_downloader.py:96-133]()

**Sources:** [acestep/model_downloader.py:214-225](), [acestep/core/generation/handler/init_service_orchestrator.py:138-153](), [acestep/model_downloader.py:25-43]()

---

## Model Variants

### DiT (Diffusion Transformer) Variants
The system identifies the model type from its path using `get_dit_type_from_path` to apply correct VRAM estimates and inference logic. [acestep/gpu_config.py:193-210]()

| DiT Variant | Type Key | VRAM (bf16) | Inference VRAM | Steps | Use Case |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `acestep-v15-turbo` | `turbo` | 4.7 GB | 0.3 GB/batch | 8 | **Default**: High speed, high quality |
| `acestep-v15-base` | `base` | 4.7 GB | 0.6 GB/batch | 50 | Diversity, Fine-tuning, Multi-task |
| `acestep-v15-xl-turbo` | `xl_turbo` | 9.0 GB | 0.5 GB/batch | 8 | Large-scale fast generation |
| `acestep-v15-xl-base` | `xl_base` | 9.0 GB | 1.0 GB/batch | 50 | Highest quality composition |

**Sources:** [acestep/gpu_config.py:148-152](), [acestep/gpu_config.py:173-178](), [acestep/model_downloader.py:25-43]()

### Language Model (LM) Variants
LM selection is critical for Chain-of-Thought reasoning. Automatic selection is performed by `find_best_lm_model_on_disk`. [acestep/ui/gradio/interfaces/generation_service_config_rows.py:8-12]()

| Model Size | Weights (GB) | KV Cache (4k) | Recommended VRAM |
| :--- | :--- | :--- | :--- |
| `0.6B` | 1.2 | 0.6 GB | 8-12 GB |
| `1.7B` | 3.4 | 1.0 GB | 12-24 GB |
| `4B` | 8.0 | 1.6 GB | 24 GB+ |

---

## Hardware-Based Model Selection

The system uses a tiered approach to VRAM management, defined in `acestep/gpu_config.py`.

### VRAM Guard & Auto-Offload
If VRAM is below `VRAM_AUTO_OFFLOAD_THRESHOLD_GB` (20.0 GB), `auto_offload` is enabled. [acestep/gpu_config.py:36]()

The `MemoryUtilsMixin` provides `_vram_guard_reduce_batch` which dynamically reduces the requested batch size if free VRAM is tight. [acestep/core/generation/handler/init_service_test.py:142-165]()

### Device Support Matrix
Initialization logic in `InitServiceOrchestratorMixin` selects the optimal `dtype` based on the detected platform. [acestep/core/generation/handler/init_service_orchestrator.py:84-102]()

| Platform | Resolved Device | Model Dtype | Attention |
| :--- | :--- | :--- | :--- |
| **NVIDIA (Ampere+)** | `cuda` | `torch.bfloat16` | FlashAttention / SDPA |
| **NVIDIA (Pre-Ampere)** | `cuda` | `torch.float16` | Eager (for stability) |
| **AMD ROCm** | `cuda` | `torch.float32`* | SDPA |
| **Apple Silicon** | `mps` | `torch.float32` | MLX Native |
| **Intel XPU** | `xpu` | `torch.bfloat16` | SDPA |

*\*ROCm defaults to float32 to avoid segfaults, overridable via `ACESTEP_ROCM_DTYPE`. [acestep/core/generation/handler/init_service_orchestrator.py:25-42]*

---

## Initialization Orchestration

The `initialize_service` method is the central entry point for model management. It handles repeated calls, allowing hot-swapping of models. [acestep/core/generation/handler/init_service_orchestrator.py:48-64]()

**Natural Language Space to Code Entity Space: Initialization Mixins**

```mermaid
graph LR
    Handler[AceStepHandler] --> InitMixin["InitServiceMixin (init_service.py)"]
    
    subgraph "Mixin Decomposition"
        InitMixin --> Catalog["InitServiceCatalogMixin<br/>(init_service_catalog.py)"]
        InitMixin --> Setup["InitServiceSetupMixin<br/>(init_service_setup.py)"]
        InitMixin --> Loader["InitServiceLoaderMixin<br/>(init_service_loader.py)"]
        InitMixin --> Orch["InitServiceOrchestratorMixin<br/>(init_service_orchestrator.py)"]
        InitMixin --> Mem["InitServiceMemoryBasicMixin<br/>(init_service_memory_basic.py)"]
    end
    
    Orch -- "calls" --> Setup
    Orch -- "calls" --> Loader
    Loader -- "calls" --> Quant["_apply_dit_quantization<br/>torchao"]
```

### Quantization Support
ACE-Step supports `torchao` quantization for DiT linear layers. Supported modes include:
- `int8_weight_only`
- `fp8_weight_only`
- `w8a8_dynamic`

The `_apply_dit_quantization` function specifically filters for decoder linear layers while excluding tokenizers/detokenizers to maintain audio quality. [acestep/core/generation/handler/init_service_loader.py:79-114]()

### CUDA Stability Workarounds
On certain hardware, the system applies patches such as the `_apply_cuda_bool_argsort_workaround` to handle lack of native `bool` tensor support in CUDA kernels, ensuring model reliability across different driver versions. [acestep/core/generation/handler/init_service_loader.py:35-76]()

**Sources:** [acestep/core/generation/handler/init_service.py:13-23](), [acestep/core/generation/handler/init_service_loader.py:115-163](), [acestep/core/generation/handler/init_service_orchestrator.py:48-185](), [acestep/core/generation/handler/init_service_loader_components.py:19-66]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [acestep/core/generation/handler/init_service.py](acestep/core/generation/handler/init_service.py)
- [acestep/core/generation/handler/init_service_catalog.py](acestep/core/generation/handler/init_service_catalog.py)
- [acestep/core/generation/handler/init_service_loader.py](acestep/core/generation/handler/init_service_loader.py)
- [acestep/core/generation/handler/init_service_memory_basic.py](acestep/core/generation/handler/init_service_memory_basic.py)
- [acestep/core/generation/handler/init_service_memory_transfer.py](acestep/core/generation/handler/init_service_memory_transfer.py)
- [acestep/core/generation/handler/init_service_offload_context.py](acestep/core/generation/handler/init_service_offload_context.py)
- [acestep/core/generation/handler/init_service_orchestrator.py](acestep/core/generation/handler/init_service_orchestrator.py)
- [acestep/core/generation/handler/init_service_setup.py](acestep/core/generation/handler/init_service_setup.py)
- [acestep/core/generation/handler/init_service_test.py](acestep/core/generation/handler/init_service_test.py)
- [acestep/launcher_compat.py](acestep/launcher_compat.py)
- [acestep/ui/gradio/api/api_routes.py](acestep/ui/gradio/api/api_routes.py)
- [acestep/ui/gradio/events/results/generation_task_type.py](acestep/ui/gradio/events/results/generation_task_type.py)
- [acestep/ui/gradio/events/results/generation_task_type_test.py](acestep/ui/gradio/events/results/generation_task_type_test.py)
- [cli.py](cli.py)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/en/API.md](docs/en/API.md)
- [docs/en/CLI.md](docs/en/CLI.md)
- [docs/en/GRADIO_GUIDE.md](docs/en/GRADIO_GUIDE.md)
- [docs/en/INFERENCE.md](docs/en/INFERENCE.md)
- [docs/en/INSTALL.md](docs/en/INSTALL.md)
- [docs/en/UI_SUPPORT.md](docs/en/UI_SUPPORT.md)
- [docs/en/ace_step_musicians_guide.md](docs/en/ace_step_musicians_guide.md)
- [docs/ja/API.md](docs/ja/API.md)
- [docs/ja/GRADIO_GUIDE.md](docs/ja/GRADIO_GUIDE.md)
- [docs/ja/INFERENCE.md](docs/ja/INFERENCE.md)
- [docs/ja/INSTALL.md](docs/ja/INSTALL.md)
- [docs/zh/API.md](docs/zh/API.md)
- [docs/zh/GRADIO_GUIDE.md](docs/zh/GRADIO_GUIDE.md)
- [docs/zh/INFERENCE.md](docs/zh/INFERENCE.md)
- [docs/zh/INSTALL.md](docs/zh/INSTALL.md)
- [start_api_server_rocm.bat](start_api_server_rocm.bat)

</details>



## Purpose and Scope

This guide walks you through launching ACE-Step v1.5 for the first time, initializing the service, and making your first music generation. ACE-Step 1.5 uses a hybrid architecture where a Language Model (LM) acts as a planner for a Diffusion Transformer (DiT). This guide covers the standard Gradio Web UI, the interactive CLI wizard, and the REST API.

---

## Launching the Application

ACE-Step v1.5 provides multiple entry points. The system automatically detects hardware capabilities (GPU VRAM, compute capability) to assign a performance tier at startup.

### Using Launch Scripts (Recommended)

Platform-specific scripts handle environment detection and dependency management via `uv`.

**Windows (NVIDIA CUDA):**
```bash
start_gradio_ui.bat
```

**Windows (AMD ROCm):**
```bash
start_gradio_ui_rocm.bat
```

**Linux:**
```bash
chmod +x start_gradio_ui.sh
./start_gradio_ui.sh
```

**macOS (Apple Silicon / MLX):**
```bash
chmod +x start_gradio_ui_macos.sh
./start_gradio_ui_macos.sh
```

**Sources:** [docs/en/INSTALL.md:83-149](), [README.md:105-119]()

### Using uv Directly

For more control, you can use the `uv` package manager to run the pre-defined entry points:

```bash
# Launch Gradio Web UI
uv run acestep

# Launch REST API Server
uv run acestep-api
```

**Sources:** [docs/en/INSTALL.md:57-69](), [README.md:115-119]()

### CLI Wizard

For a terminal-based interactive experience without a web browser, use `cli.py`. This script provides a `main` entry point that loads environment variables from `.env` [cli.py:11-23]() and provides a step-by-step wizard for tasks like Text-to-Music, Remix, and Repaint.

---

## Application Startup Flow

The following diagram illustrates the data flow from launch to the UI being ready.

### Startup & Environment Detection
```mermaid
graph TD
    "Entry[acestep_v15_pipeline.py]" --> "GPUDetect[gpu_config.py:get_gpu_config]"
    "GPUDetect" --> "TierAssign[Assign Tier 1-Unlimited]"
    "TierAssign" --> "PathResolve[model_downloader.py:get_checkpoints_dir]"
    "PathResolve" --> "UICreate[acestep/ui/gradio/interfaces/generation.py]"
    "UICreate" --> "Ready[Gradio Port 7860]"

    subgraph "Logic: Environment Setup"
        "GPUDetect"
        "TierAssign"
    end

    subgraph "Logic: File Integrity"
        "PathResolve"
    end
```

**Key Implementation Details:**
*   **Tier Assignment**: The system categorizes hardware into Tiers based on VRAM. Tier 1-2 (≤6GB) disables the LM by default [docs/en/GRADIO_GUIDE.md:66-68]().
*   **Checkpoint Resolution**: The `get_checkpoints_dir` function resolves the storage path based on `ACESTEP_CHECKPOINTS_DIR`, `ACESTEP_PROJECT_ROOT`, or the current working directory [cli.py:93-101]().
*   **Proxy Clearing**: At startup, `cli.py` clears proxy environment variables (`http_proxy`, `https_proxy`, etc.) to ensure local connectivity [cli.py:27-29]().

**Sources:** [docs/en/GRADIO_GUIDE.md:62-80](), [docs/en/INSTALL.md:26-33](), [cli.py:11-101]()

---

## Service Initialization

Before generation, the models must be loaded. This is orchestrated by the `initialize_service` method within the `AceStepHandler`.

### Initialization Orchestration
The initialization process handles the sequence of loading the DiT, VAE, and LM.

```mermaid
graph LR
    "UI[Initialize Button]" --> "Orch[AceStepHandler:initialize_service]"
    "Orch" --> "DevResolve[_resolve_initialize_device]"
    "Orch" --> "DiTLoad[_load_main_model_from_checkpoint]"
    "Orch" --> "VAELoad[_load_vae_model]"
    "Orch" --> "LMLoad[LLMHandler:initialize]"
    
    subgraph "acestep.core.generation.handler.init_service_orchestrator.InitServiceOrchestratorMixin"
        "Orch"
    end

    subgraph "acestep.core.generation.handler.init_service_loader.InitServiceLoaderMixin"
        "DiTLoad"
        "VAELoad"
    end
    
    subgraph "acestep.llm_inference.LLMHandler"
        "LMLoad"
    end
```

**Technical Parameters:**
*   **Backend Selection**: The LM can use `vllm` (recommended for NVIDIA ≥8GB), `pt` (PyTorch universal), or `mlx` (Apple Silicon) [docs/en/GRADIO_GUIDE.md:65]().
*   **Quantization**: `_apply_dit_quantization` uses `torchao` to apply `int8_weight_only`, `fp8_weight_only`, or `w8a8_dynamic` configs to the DiT decoder linear layers [acestep/core/generation/handler/init_service_loader.py:79-113]().
*   **Offloading**: `offload_to_cpu` and `offload_dit_to_cpu` parameters in `initialize_service` control memory management for lower VRAM devices [acestep/core/generation/handler/init_service_orchestrator.py:76-77]().

**Sources:** [acestep/core/generation/handler/init_service_orchestrator.py:48-185](), [acestep/core/generation/handler/init_service_loader.py:79-170](), [docs/en/GRADIO_GUIDE.md:50-101]()

---

## Your First Generation

ACE-Step 1.5 supports multiple modes. The "Simple Mode" is the fastest way to start.

### Simple Mode Workflow
1.  **Input**: Enter a natural language description in the "Song Description" field [docs/en/GRADIO_GUIDE.md:113-114]().
2.  **Sample Creation**: Click **Create Sample**. This calls `create_sample` in `acestep/inference.py`, using the LM to generate a detailed caption, lyrics, and metadata [docs/en/INFERENCE.md:113-127]().
3.  **Music Synthesis**: Click **Generate Music**. This triggers `generate_music`, which coordinates the `AceStepHandler` (DiT) and `LLMHandler` (LM) [docs/en/INFERENCE.md:81-91]().

### Generation Parameters
The system uses `GenerationParams` and `GenerationConfig` dataclasses to manage settings [docs/en/INFERENCE.md:155-234]().

| Parameter | Description | Code Reference |
| :--- | :--- | :--- |
| `thinking` | Uses 5Hz LM to generate audio codes (CoT) for higher quality. | [docs/en/INFERENCE.md:200]() |
| `inference_steps` | Turbo: 8 steps; Base: 32-64 steps. | [docs/en/API.md:201]() |
| `audio_format` | Output format: `flac`, `mp3`, `opus`, `aac`, `wav`. | [docs/en/API.md:144]() |
| `guidance_scale` | Strength of adherence to the text prompt (default 7.0). | [docs/en/INFERENCE.md:186]() |

**Sources:** [docs/en/GRADIO_GUIDE.md:108-128](), [docs/en/INFERENCE.md:81-234](), [docs/en/API.md:132-205]()

---

## Accessing the API

The REST API server runs on port `8001` by default. It supports an asynchronous task pattern and an OpenAI-compatible interface.

### API Task Flow
```mermaid
sequenceDiagram
    participant Client
    participant Server as api_server.py
    participant Worker as GenerationWorker

    Client->>Server: POST /release_task (prompt, duration)
    Server-->>Client: 200 OK (task_id)
    loop Polling
        Client->>Server: POST /query_result (task_id)
        Server-->>Client: status (0: queued/running, 1: succeeded, 2: failed)
    end
    Client->>Server: GET /v1/audio?path=...
    Server-->>Client: Audio File (MP3/FLAC)
```

**Key Endpoints:**
*   `POST /release_task`: Submit generation parameters. Supports `thinking=true` for LM-enhanced generation [docs/en/API.md:111-168]().
*   `POST /query_result`: Batch query task status and retrieve result URLs [docs/en/API.md:222-240]().
*   `GET /v1/models`: List available DiT model configurations via `api_routes.py` [acestep/ui/gradio/api/api_routes.py:203-221]().
*   `POST /format_input`: Use the LM to enhance user-provided captions and lyrics [docs/en/API.md:241-255]().

**Sources:** [docs/en/API.md:7-240](), [acestep/ui/gradio/api/api_routes.py:190-221]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [acestep/acestep_v15_pipeline.py](acestep/acestep_v15_pipeline.py)
- [acestep/api_server.py](acestep/api_server.py)
- [acestep/core/generation/handler/__init__.py](acestep/core/generation/handler/__init__.py)
- [acestep/core/generation/handler/generate_music.py](acestep/core/generation/handler/generate_music.py)
- [acestep/core/generation/handler/generate_music_execute.py](acestep/core/generation/handler/generate_music_execute.py)
- [acestep/core/generation/handler/generate_music_execute_test.py](acestep/core/generation/handler/generate_music_execute_test.py)
- [acestep/core/generation/handler/generate_music_request.py](acestep/core/generation/handler/generate_music_request.py)
- [acestep/core/generation/handler/generate_music_request_test.py](acestep/core/generation/handler/generate_music_request_test.py)
- [acestep/core/generation/handler/service_generate.py](acestep/core/generation/handler/service_generate.py)
- [acestep/core/generation/handler/service_generate_execute.py](acestep/core/generation/handler/service_generate_execute.py)
- [acestep/core/generation/handler/training_preset.py](acestep/core/generation/handler/training_preset.py)
- [acestep/core/generation/handler/training_preset_test.py](acestep/core/generation/handler/training_preset_test.py)
- [acestep/handler.py](acestep/handler.py)
- [acestep/inference.py](acestep/inference.py)
- [acestep/llm_backend_compat.py](acestep/llm_backend_compat.py)
- [acestep/llm_backend_compat_test.py](acestep/llm_backend_compat_test.py)
- [acestep/llm_inference.py](acestep/llm_inference.py)
- [acestep/llm_inference_cfg_fixes_test.py](acestep/llm_inference_cfg_fixes_test.py)
- [acestep/models/base/modeling_acestep_v15_base.py](acestep/models/base/modeling_acestep_v15_base.py)
- [acestep/models/sft/modeling_acestep_v15_base.py](acestep/models/sft/modeling_acestep_v15_base.py)
- [acestep/models/turbo/modeling_acestep_v15_turbo.py](acestep/models/turbo/modeling_acestep_v15_turbo.py)
- [acestep/models/xl_base/modeling_acestep_v15_xl_base.py](acestep/models/xl_base/modeling_acestep_v15_xl_base.py)
- [acestep/models/xl_sft/modeling_acestep_v15_xl_base.py](acestep/models/xl_sft/modeling_acestep_v15_xl_base.py)
- [acestep/models/xl_turbo/modeling_acestep_v15_xl_turbo.py](acestep/models/xl_turbo/modeling_acestep_v15_xl_turbo.py)
- [uv.lock](uv.lock)

</details>



This document provides an overview of ACE-Step 1.5's core architecture, explaining the main components, their relationships, and the design principles that govern the system. It covers the handler classes, model management, and orchestration flow at a structural level.

For detailed information about specific subsystems, see:
- Hybrid LM+DiT design and two-phase generation: [Hybrid LM+DiT Design](#3.1)
- AceStepHandler - DiT Operations: [AceStepHandler - DiT Operations](#3.2)
- LLMHandler - Language Model: [LLMHandler - Language Model](#3.3)
- Generation Pipeline: [Generation Pipeline](#3.4)
- Inference Backends: [Inference Backends](#3.5)
- Service Initialization: [Service Initialization](#3.6)

---

## System Overview

ACE-Step 1.5 implements a hybrid architecture that combines a Language Model (LM) and a Diffusion Transformer (DiT) for music generation. The system is organized into three primary layers:

1.  **Handler Layer**: Business logic orchestration (`AceStepHandler`, `LLMHandler`)
2.  **Inference Layer**: High-level generation APIs (`inference.py`)
3.  **Model Layer**: Neural network components (DiT, VAE, Text Encoder, LM)

### Component Relationship Diagram

The following diagram bridges the high-level system names with the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["cli.py / Gradio UI / api_server.py"]
    end
    
    subgraph "Inference Layer (acestep/inference.py)"
        InferenceAPI["generate_music()<br/>understand_music()<br/>create_sample()"]
    end
    
    subgraph "Handler Layer"
        AceStepHandler["AceStepHandler<br/>(acestep/handler.py)<br/>DiT Orchestration"]
        LLMHandler["LLMHandler<br/>(acestep/llm_inference.py)<br/>LM Operations"]
    end
    
    subgraph "Model Layer"
        DiT["DiT Decoder<br/>(acestep/models/base/modeling_acestep_v15_base.py)"]
        VAE["VAE Oobleck<br/>(acestep/audio_utils.py)"]
        TextEnc["Text Encoder<br/>(Qwen3-Embedding)"]
        LM["5Hz Language Model<br/>(CoT Reasoning)"]
    end
    
    subgraph "Initialization"
        InitService["initialize_service<br/>(acestep/core/generation/handler/init_service.py)"]
    end
    
    CLI --> InferenceAPI
    InferenceAPI --> AceStepHandler
    InferenceAPI --> LLMHandler
    
    AceStepHandler --> DiT
    AceStepHandler --> VAE
    AceStepHandler --> TextEnc
    
    LLMHandler --> LM
    
    InitService --> AceStepHandler
    InitService --> LLMHandler
```

**Architecture: Layered Component Structure**

Sources: [acestep/handler.py:1-176](), [acestep/llm_inference.py:48-155](), [acestep/inference.py:4-24](), [acestep/models/base/modeling_acestep_v15_base.py:1-56]()

---

## Core Components

### AceStepHandler

`AceStepHandler` is the central business logic handler for DiT-based music generation. It is implemented using a mixin architecture where each mixin provides a focused set of capabilities.

**Key Responsibilities:**
*   DiT model management and inference orchestration [acestep/handler.py:63-68]()
*   VAE encoding/decoding for audio ↔ latents [acestep/handler.py:93-96]()
*   Text conditioning and prompt preparation [acestep/handler.py:72-75]()
*   LoRA adapter management [acestep/handler.py:80]()
*   Memory and device management [acestep/handler.py:81]()
*   MLX acceleration support for macOS [acestep/handler.py:165-176]()

**Mixin Architecture Overview:**

The handler uses 38+ mixins to separate concerns. Major categories include:

| Category | Key Mixins | Purpose |
| :--- | :--- | :--- |
| **Generation** | `GenerateMusicMixin`, `ServiceGenerateMixin` | Orchestrate music generation workflow |
| **Diffusion** | `DiffusionMixin` | Implement diffusion sampling loop |
| **Conditioning** | `ConditioningTextMixin`, `ConditioningMaskMixin` | Prepare conditioning inputs |
| **VAE** | `VaeEncodeMixin`, `VaeDecodeMixin` | Audio ↔ latent conversion |
| **LoRA** | `LoraManagerMixin` | Adapter loading and management |
| **Acceleration** | `MlxDitInitMixin`, `MlxVaeInitMixin` | Apple Silicon (MPS) acceleration |

Sources: [acestep/handler.py:62-100](), [acestep/core/generation/handler/generate_music.py:51-56](), [acestep/core/generation/handler/service_generate_execute.py:10-11]()

---

### LLMHandler

`LLMHandler` manages the 5Hz Language Model for Chain-of-Thought (CoT) reasoning and audio code generation. It abstracts the underlying inference backend (vLLM, PyTorch, or MLX) from the rest of the system.

**Key Responsibilities:**
*   LM initialization and backend selection [acestep/llm_inference.py:56-89]()
*   Chain-of-Thought reasoning via `STOP_REASONING_TAG` [acestep/llm_inference.py:51]()
*   Constrained decoding with FSM validation [acestep/llm_inference.py:73-74]()
*   Memory management and accelerator cache clearing [acestep/llm_inference.py:91-123]()

**Backend Selection Logic:**

```mermaid
graph TB
    LLMHandler["LLMHandler<br/>(acestep/llm_inference.py)"]
    
    BackendSelection{Backend Selection<br/>resolve_lm_backend()}
    
    NanoVLLM["nano-vllm<br/>(KV cache + CUDA graphs)<br/>NVIDIA GPUs"]
    PyTorchBackend["PyTorch (pt)<br/>(AutoModelForCausalLM)<br/>Generic/Fallback"]
    MLXBackend["MLX Backend<br/>(mlx-lm)<br/>Apple Silicon"]
    
    LLMHandler --> BackendSelection
    BackendSelection -->|"CUDA + vLLM available"| NanoVLLM
    BackendSelection -->|"Generic Hardware"| PyTorchBackend
    BackendSelection -->|"macOS (MPS)"| MLXBackend
    
    ConstrainedProcessor["MetadataConstrainedLogitsProcessor<br/>(acestep/constrained_logits_processor.py)"]
    
    LLMHandler --> ConstrainedProcessor
```

Sources: [acestep/llm_inference.py:125-155](), [acestep/gpu_config.py:130-143](), [acestep/acestep_v15_pipeline.py:130-141]()

---

### Inference API

The `inference.py` module provides the primary high-level API for music generation, designed for third-party integration. It defines the `GenerationParams` dataclass which encapsulates all user-controllable settings.

**API Components:**

*   **`GenerationParams`**: Dataclass for all inputs including task types (`text2music`, `cover`, `repaint`, etc.), metadata (BPM, keyscale), and diffusion settings [acestep/inference.py:55-153]().
*   **`generate_music()`**: The main entry point that coordinates the LM and DiT phases, handling task resolution and batch orchestration [acestep/inference.py:317-634]().
*   **`AudioSaver`**: Utility class for saving audio results with metadata and normalization [acestep/audio_utils.py:23]().

Sources: [acestep/inference.py:55-153](), [acestep/inference.py:317-634]()

---

## Component Interaction

The two handler classes interact through a delegation pattern managed by the inference layer. The handlers themselves remain decoupled.

```mermaid
sequenceDiagram
    participant API as inference.generate_music()
    participant LLM as LLMHandler
    participant DiT_H as AceStepHandler
    participant Model as DiT/VAE Models
    
    API->>LLM: generate_with_stop_condition()
    Note over LLM: Phase 1: CoT + Audio Codes
    LLM-->>API: metadata, audio_codes
    
    API->>DiT_H: generate_music()
    Note over DiT_H: Phase 2: Diffusion Synthesis
    DiT_H->>Model: _execute_service_generate_diffusion()
    Model-->>DiT_H: latents
    DiT_H->>Model: vae_decode()
    Model-->>DiT_H: waveform
    DiT_H-->>API: audio tensors
```

**Interaction Flow**

Sources: [acestep/inference.py:394-634](), [acestep/core/generation/handler/service_generate_execute.py:146-161]()

---

## Memory Management Strategy

The system implements adaptive configuration based on detected hardware capabilities via `gpu_config.py`.

*   **VRAM Pre-flight Check**: Verification of available VRAM before starting diffusion to prevent OOM [acestep/core/generation/handler/generate_music.py:105-179]().
*   **Adaptive Batching**: Dynamic reduction of batch size based on available VRAM and requested audio duration [acestep/acestep_v15_pipeline.py:178-179]().
*   **CPU Offloading**: Automatic offloading of DiT or LM components to system RAM when VRAM is constrained [acestep/acestep_v15_pipeline.py:159-163]().
*   **Quantization Support**: Native tracking of quantization states including `int8_weight_only` and `fp8_weight_only` [acestep/handler.py:152-154]().

Sources: [acestep/gpu_config.py:149-182](), [acestep/acestep_v15_pipeline.py:159-163](), [acestep/core/generation/handler/generate_music.py:105-179]()

---

## Design Principles

### Mixin-Based Composition
`AceStepHandler` uses a mixin architecture to prevent "God Class" bloat. Each mixin (e.g., `DiffusionMixin`, `LoraManagerMixin`) handles a single, specific responsibility. This allows for easier testing and maintenance of discrete features like MLX acceleration or LoRA management. [acestep/handler.py:62-100]()

### Two-Phase Synthesis
The system separates semantic planning (Language Model) from acoustic synthesis (Diffusion Transformer). This "Chain-of-Thought" approach allows the model to "think" about music metadata and semantic codes before generating the actual audio waveform. [acestep/inference.py:99-109]()

### Hardware-Aware Optimization
The architecture dynamically adjusts its behavior (backend selection, offloading, chunking) based on the detected platform, providing specialized paths for NVIDIA (vLLM), Apple Silicon (MLX), and CPU/Generic (PyTorch). [acestep/acestep_v15_pipeline.py:149-182]()

Sources: [acestep/handler.py:62-100](), [acestep/inference.py:99-109](), [acestep/acestep_v15_pipeline.py:149-182]()

---

# Page: Hybrid LM+DiT Design

# Hybrid LM+DiT Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [acestep/acestep_v15_pipeline.py](acestep/acestep_v15_pipeline.py)
- [acestep/api_server.py](acestep/api_server.py)
- [acestep/constants.py](acestep/constants.py)
- [acestep/constrained_logits_processor.py](acestep/constrained_logits_processor.py)
- [acestep/core/generation/handler/__init__.py](acestep/core/generation/handler/__init__.py)
- [acestep/core/generation/handler/_flow_edit_dispatch_test_support.py](acestep/core/generation/handler/_flow_edit_dispatch_test_support.py)
- [acestep/core/generation/handler/service_generate_flow_edit.py](acestep/core/generation/handler/service_generate_flow_edit.py)
- [acestep/core/generation/handler/service_generate_flow_edit_test.py](acestep/core/generation/handler/service_generate_flow_edit_test.py)
- [acestep/core/generation/handler/training_preset.py](acestep/core/generation/handler/training_preset.py)
- [acestep/core/generation/handler/training_preset_test.py](acestep/core/generation/handler/training_preset_test.py)
- [acestep/dataset_handler.py](acestep/dataset_handler.py)
- [acestep/handler.py](acestep/handler.py)
- [acestep/llm_backend_compat.py](acestep/llm_backend_compat.py)
- [acestep/llm_backend_compat_test.py](acestep/llm_backend_compat_test.py)
- [acestep/llm_inference.py](acestep/llm_inference.py)
- [acestep/llm_inference_cfg_fixes_test.py](acestep/llm_inference_cfg_fixes_test.py)
- [acestep/models/base/modeling_acestep_v15_base.py](acestep/models/base/modeling_acestep_v15_base.py)
- [acestep/models/sft/modeling_acestep_v15_base.py](acestep/models/sft/modeling_acestep_v15_base.py)
- [acestep/models/turbo/modeling_acestep_v15_turbo.py](acestep/models/turbo/modeling_acestep_v15_turbo.py)
- [acestep/models/xl_base/modeling_acestep_v15_xl_base.py](acestep/models/xl_base/modeling_acestep_v15_xl_base.py)
- [acestep/models/xl_sft/modeling_acestep_v15_xl_base.py](acestep/models/xl_sft/modeling_acestep_v15_xl_base.py)
- [acestep/models/xl_turbo/modeling_acestep_v15_xl_turbo.py](acestep/models/xl_turbo/modeling_acestep_v15_xl_turbo.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document describes ACE-Step v1.5's core architectural innovation: a **two-phase hybrid system** that separates music generation into planning (Language Model) and synthesis (Diffusion Transformer). The LM acts as an "omni-capable planner" generating audio codes and metadata via Chain-of-Thought (CoT) reasoning, while the DiT acts as a synthesizer producing high-quality audio conditioned on those codes.

For implementation details of each handler, see [3.2 AceStepHandler - DiT Operations]() and [3.3 LLMHandler - Language Model](). For the end-to-end generation flow, see [3.4 Generation Pipeline]().

---

## Architecture Overview

ACE-Step v1.5 uses a **hybrid LM+DiT architecture** that decouples semantic planning from acoustic synthesis. This design allows the system to leverage the reasoning capabilities of language models for music understanding while using diffusion models for high-fidelity audio generation.

### Two-Phase Generation Flow

Title: ACE-Step 1.5 Hybrid Pipeline Flow
```mermaid
graph TB
    subgraph Input["User Input"]
        Caption["Caption/Prompt"]
        Lyrics["Lyrics"]
        Metadata["Metadata<br/>(BPM, Key, etc)"]
    end
    
    subgraph Phase1["Phase 1: LM Planning (Optional)"]
        LLMHandler["LLMHandler<br/>acestep/llm_inference.py"]
        
        subgraph LMOutputs["LM Outputs"]
            Codes5Hz["5Hz Audio Codes<br/>(semantic tokens)"]
            MetasGen["Generated Metadata<br/>(BPM, key, duration, etc)"]
            CaptionEnhanced["Enhanced Caption"]
        end
    end
    
    subgraph Phase2["Phase 2: DiT Synthesis (Required)"]
        AceStepH["AceStepHandler<br/>acestep/handler.py"]
        
        subgraph DiTInputs["DiT Inputs"]
            Latents25Hz["25Hz Latents<br/>(from 5Hz codes)"]
            TextEmb["Text Embeddings<br/>(Qwen3)"]
            CondLatents["Context Latents<br/>(reference audio)"]
        end
        
        DiTDiffusion["Diffusion Process<br/>(flow matching)"]
        VAEDecode["VAE Decode"]
    end
    
    subgraph Output["Output"]
        Audio["Generated Audio<br/>(48kHz waveform)"]
    end
    
    Caption --> LLMHandler
    Lyrics --> LLMHandler
    Metadata --> LLMHandler
    
    LLMHandler --> Codes5Hz
    LLMHandler --> MetasGen
    LLMHandler --> CaptionEnhanced
    
    Codes5Hz --> Latents25Hz
    CaptionEnhanced --> TextEmb
    MetasGen --> AceStepH
    
    Latents25Hz --> DiTDiffusion
    TextEmb --> DiTDiffusion
    CondLatents --> DiTDiffusion
    
    DiTDiffusion --> VAEDecode
    VAEDecode --> Audio
    
    Caption -.skip LM.-> TextEmb
    Metadata -.skip LM.-> AceStepH
```

**Key Characteristics:**
- **Phase 1 is optional**: LM can be skipped for tasks using reference audio (cover, repaint) `[acestep/inference.py:379-401]()`.
- **Phase 2 is required**: DiT always generates the final audio `[acestep/handler.py:62-101]()`.
- **5Hz → 25Hz conversion**: LM codes are upsampled to match DiT's latent frame rate in `AudioCodesMixin` `[acestep/core/generation/handler/audio_codes.py:1-20]()`.
- **Loose coupling**: Phases communicate via audio codes and metadata, enabling independent optimization.

**Sources:** `[acestep/inference.py:302-641]()`, `[acestep/handler.py:62-101]()`, `[acestep/llm_inference.py:643-869]()`

---

## Phase 1: Language Model as Planner

The **5Hz Language Model** acts as a planning module that generates semantic representations of music. It operates at 5 frames per second (one token per 0.2s of audio) and produces discrete audio codes along with structured metadata.

### LM Capabilities

Title: LLMHandler Internal Processing Logic
```mermaid
graph LR
    subgraph Input["LM Input"]
        UserCaption["caption"]
        UserLyrics["lyrics"]
        UserMeta["user_metadata<br/>(optional)"]
    end
    
    subgraph LMProcessing["LLMHandler Processing"]
        CoTPhase1["Phase 1 CoT:<br/>Metadata Reasoning"]
        CoTPhase2["Phase 2 CoT:<br/>Code Generation"]
        
        subgraph Constraints["Constrained Decoding"]
            FSM["MetadataConstrainedLogitsProcessor<br/>FSM state machine"]
            DurationCtrl["Duration control"]
            FormatValid["Format validation"]
        end
    end
    
    subgraph Output["LM Output"]
        GenMeta["metadata:<br/>{bpm, keyscale,<br/>timesignature,<br/>duration, language,<br/>caption, lyrics}"]
        AudioCodes["audio_codes:<br/>'0 1 2 3 ...'<br/>(5Hz sequence)"]
    end
    
    UserCaption --> CoTPhase1
    UserLyrics --> CoTPhase1
    UserMeta --> CoTPhase1
    
    CoTPhase1 --> FSM
    FSM --> GenMeta
    
    GenMeta --> CoTPhase2
    CoTPhase2 --> DurationCtrl
    DurationCtrl --> AudioCodes
```

**Chain-of-Thought Reasoning:**

The LM uses multi-phase Chain-of-Thought (CoT) reasoning to generate both metadata and codes. The `MetadataConstrainedLogitsProcessor` enforces valid musical ranges, such as BPM 30-300 and Duration 10-600s `[acestep/constrained_logits_processor.py:30-41]()`. The generation logic supports stopping after the reasoning tag `</think>` `[acestep/llm_inference.py:51-51]()`.

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `use_cot_metas` | Generate/complete music metadata (BPM, key, etc) | `True` |
| `use_cot_caption` | Enhance or rewrite caption | `True` |
| `use_cot_language` | Detect vocal language | `True` |
| `thinking` | Generate audio codes via LM | `True` |

**Sources:** `[acestep/llm_inference.py:377-590]()`, `[acestep/inference.py:379-558]()`, `[acestep/constrained_logits_processor.py:81-164]()`

### 5Hz Audio Codes

The LM generates **5Hz audio codes** - a sequence of discrete tokens representing semantic audio features. The codebook size is 64,000, with a maximum valid value of 63,999 `[acestep/constrained_logits_processor.py:47-47]()`.

**Code Generation Process:**

Title: LLMHandler Autoregressive Generation Loop
```mermaid
graph TB
    subgraph Prompting["Prompt Construction"]
        BuildPrompt["build_formatted_prompt_with_cot"]
        Template["SFT_GEN_PROMPT template"]
        CondText["<caption>...</caption>"]
    end
    
    subgraph Generation["Autoregressive Generation"]
        InitSeq["Initial tokens"]
        LoopGen["Token-by-token generation"]
        ConstrainedProc["MetadataConstrainedLogitsProcessor<br/>enforce duration/format"]
        StopCond["Stop at EOS or max length"]
    end
    
    subgraph Output["Code Output"]
        RawCodes["Raw codes: '0 1 2 3...'"]
        ParseCodes["Extract from <codes>...</codes>"]
        CleanCodes["Clean and validate"]
    end
    
    BuildPrompt --> Template
    Template --> CondText
    CondText --> InitSeq
    
    InitSeq --> LoopGen
    LoopGen --> ConstrainedProc
    ConstrainedProc --> LoopGen
    LoopGen --> StopCond
    
    StopCond --> RawCodes
    RawCodes --> ParseCodes
    ParseCodes --> CleanCodes
```

**Sources:** `[acestep/llm_inference.py:643-869]()`, `[acestep/constants.py:160-168]()`

### When LM is Skipped

The LM phase is **skipped** for certain task types where audio codes are not needed or are provided by external audio `[acestep/inference.py:379-401]()`:

| Task Type | LM Used? | Reason |
|-----------|----------|--------|
| `text2music` | ✅ Yes | Generates codes from text |
| `cover` | ❌ No | Uses reference audio directly |
| `repaint` | ❌ No | Edits existing audio |
| `extract` | ❌ No | Separates existing audio |
| `lego` | ✅ Yes | Multi-track composition needs codes |

**Sources:** `[acestep/inference.py:379-401]()`, `[acestep/constants.py:76-90]()`

---

## Phase 2: Diffusion Transformer as Synthesizer

The **DiT (Diffusion Transformer)** is a flow matching model that generates high-quality audio latents. It is implemented across several variants including `modeling_acestep_v15_base.py` `[acestep/models/base/modeling_acestep_v15_base.py:1-50]()` and `modeling_acestep_v15_turbo.py` `[acestep/models/turbo/modeling_acestep_v15_turbo.py:1-50]()`.

### DiT Architecture Components

Title: AceStepHandler DiT Operations
```mermaid
graph TB
    subgraph Conditioning["Conditioning Inputs"]
        TextCond["encoder_hidden_states<br/>(Qwen3 text encoder)"]
        CodeHints["code_hints_latents<br/>(from 5Hz codes)"]
        CtxLatents["context_latents<br/>(from reference audio)"]
    end
    
    subgraph Diffusion["Diffusion Process"]
        InitNoise["src_latents<br/>(random noise or<br/>encoded src_audio)"]
        FlowMatch["Flow Matching Loop"]
        AdaptiveSteps["Adaptive timesteps"]
        CFG["Classifier-Free Guidance"]
    end
    
    subgraph DiTModel["DiT Transformer"]
        AttentionLayers["Multi-head attention"]
        SelfAttention["Self-attention"]
        FFN["Feed-forward layers"]
    end
    
    subgraph Output["Output"]
        TargetLatents["target_latents"]
        VAEDec["VAE decode<br/>(48000Hz audio)"]
        AudioOut["audio_tensor"]
    end
    
    TextCond --> DiTModel
    CodeHints --> InitNoise
    CtxLatents --> InitNoise
    
    InitNoise --> FlowMatch
    FlowMatch --> AdaptiveSteps
    AdaptiveSteps --> CFG
    CFG --> DiTModel
    
    DiTModel --> AttentionLayers
    DiTModel --> SelfAttention
    DiTModel --> FFN
    
    FlowMatch --> TargetLatents
    TargetLatents --> VAEDec
    VAEDec --> AudioOut
```

**Sources:** `[acestep/models/base/modeling_acestep_v15_base.py:1-200]()`, `[acestep/handler.py:62-101]()`

### How 5Hz Codes Become 25Hz Latents

The LM generates codes at **5Hz**, but the DiT operates at **25Hz**. The conversion is managed by the `AudioCodesMixin` which is inherited by `AceStepHandler` `[acestep/handler.py:69-69]()`. The `AceStepHandler` orchestrates the VAE and DiT initialization via `InitServiceMixin` `[acestep/handler.py:77-77]()`.

---

## Communication Between Phases

The two phases communicate through a well-defined interface consisting of audio codes and metadata dictionaries.

### Data Flow Interface

Title: LM to DiT Interface Mapping
```mermaid
graph TB
    subgraph LMOutput["LM Output"]
        MetaDict["metadata: Dict[str, Any]"]
        CodesStr["audio_codes: str"]
    end
    
    subgraph Interface["Interface Layer"]
        ParseMeta["_update_metadata_from_lm<br/>acestep/inference.py"]
        ParseCodes["Parse codes to tensor"]
        UpdateParams["Update GenerationParams"]
    end
    
    subgraph DiTInput["DiT Input"]
        DiTParams["Updated GenerationParams"]
        CodesTensor["audio_code_string"]
    end
    
    MetaDict --> ParseMeta
    CodesStr --> ParseCodes
    
    ParseMeta --> UpdateParams
    ParseCodes --> CodesTensor
    
    UpdateParams --> DiTParams
    CodesTensor --> DiTParams
```

**Sources:** `[acestep/inference.py:255-299]()`, `[acestep/inference.py:519-558]()`

---

## Code-Level Architecture

### Key Classes and Methods

| Class | Primary Responsibility | Key Methods |
|-------|-------------------------|-------------|
| `LLMHandler` | LM Planning & CoT | `unload()`, `generate_with_stop_condition()` `[acestep/llm_inference.py:48-125]()` |
| `AceStepHandler` | DiT Synthesis & VAE | `__init__()`, `initialize_service()` `[acestep/handler.py:62-103]()` |
| `MetadataConstrainedLogitsProcessor` | FSM Decoding | `__init__()`, `__call__()` `[acestep/constrained_logits_processor.py:81-164]()` |

**Sources:** `[acestep/llm_inference.py:48-1445]()`, `[acestep/handler.py:62-176]()`, `[acestep/constrained_logits_processor.py:81-164]()`

### Primary Entry Point

The `generate_music()` function in `acestep/inference.py` orchestrates the entire hybrid pipeline:

1.  **Parse inputs**: Extract parameters and configuration `[acestep/inference.py:302-378]()`.
2.  **LM phase (optional)**: Generate codes and metadata reasoning `[acestep/inference.py:379-558]()`.
3.  **Metadata update**: Merge LM metadata with user inputs `[acestep/inference.py:519-558]()`.
4.  **DiT phase (required)**: Synthesize audio using the DiT handler `[acestep/inference.py:567-595]()`.
5.  **Post-process**: Save audio and apply final formatting `[acestep/inference.py:596-641]()`.

**Sources:** `[acestep/inference.py:302-641]()`

---

# Page: AceStepHandler - DiT Operations

# AceStepHandler - DiT Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [acestep/acestep_v15_pipeline.py](acestep/acestep_v15_pipeline.py)
- [acestep/api_server.py](acestep/api_server.py)
- [acestep/core/generation/handler/__init__.py](acestep/core/generation/handler/__init__.py)
- [acestep/core/generation/handler/generate_music.py](acestep/core/generation/handler/generate_music.py)
- [acestep/core/generation/handler/generate_music_decode.py](acestep/core/generation/handler/generate_music_decode.py)
- [acestep/core/generation/handler/generate_music_decode_test.py](acestep/core/generation/handler/generate_music_decode_test.py)
- [acestep/core/generation/handler/generate_music_execute.py](acestep/core/generation/handler/generate_music_execute.py)
- [acestep/core/generation/handler/generate_music_execute_test.py](acestep/core/generation/handler/generate_music_execute_test.py)
- [acestep/core/generation/handler/generate_music_payload.py](acestep/core/generation/handler/generate_music_payload.py)
- [acestep/core/generation/handler/generate_music_payload_test.py](acestep/core/generation/handler/generate_music_payload_test.py)
- [acestep/core/generation/handler/generate_music_request.py](acestep/core/generation/handler/generate_music_request.py)
- [acestep/core/generation/handler/generate_music_request_test.py](acestep/core/generation/handler/generate_music_request_test.py)
- [acestep/core/generation/handler/generate_music_test.py](acestep/core/generation/handler/generate_music_test.py)
- [acestep/core/generation/handler/retake_test.py](acestep/core/generation/handler/retake_test.py)
- [acestep/core/generation/handler/service_generate.py](acestep/core/generation/handler/service_generate.py)
- [acestep/core/generation/handler/service_generate_execute.py](acestep/core/generation/handler/service_generate_execute.py)
- [acestep/core/generation/handler/training_preset.py](acestep/core/generation/handler/training_preset.py)
- [acestep/core/generation/handler/training_preset_test.py](acestep/core/generation/handler/training_preset_test.py)
- [acestep/handler.py](acestep/handler.py)
- [acestep/inference.py](acestep/inference.py)
- [acestep/llm_backend_compat.py](acestep/llm_backend_compat.py)
- [acestep/llm_backend_compat_test.py](acestep/llm_backend_compat_test.py)
- [acestep/llm_inference.py](acestep/llm_inference.py)
- [acestep/llm_inference_cfg_fixes_test.py](acestep/llm_inference_cfg_fixes_test.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document covers the `AceStepHandler` class, which encapsulates all DiT (Diffusion Transformer) model operations in ACE-Step. The handler manages model lifecycle, coordinates the diffusion process, performs VAE encoding/decoding, constructs conditioning inputs, and orchestrates task-specific generation workflows. [acestep/handler.py:1-4]()

For Language Model operations, see [LLMHandler - Language Model](3.3). For the complete end-to-end generation pipeline including LM+DiT coordination, see [Generation Pipeline](3.4). For service initialization details, see [Service Initialization](3.6).

## Class Architecture

### AceStepHandler Composition

`AceStepHandler` implements a mixin-based architecture where specialized operations are partitioned across 38+ mixins, each providing a focused subset of functionality. [acestep/handler.py:62-100]() The class itself contains no method definitions—all behavior comes from its mixin base classes. [acestep/handler.py:103-176]()

**AceStepHandler Mixin Hierarchy**
```mermaid
graph TB
    AceStepHandler["AceStepHandler<br/>(acestep/handler.py:62-100)"]
    
    subgraph "Orchestration Mixins"
        GenerateMusicMixin["GenerateMusicMixin<br/>(acestep/core/generation/handler/generate_music.py:51)"]
        ServiceGenerateMixin["ServiceGenerateMixin<br/>(acestep/core/generation/handler/service_generate.py:13)"]
        InitServiceMixin["InitServiceMixin"]
    end
    
    subgraph "Diffusion & Generation"
        DiffusionMixin["DiffusionMixin"]
        GenerateMusicExecute["GenerateMusicExecuteMixin<br/>(acestep/core/generation/handler/generate_music_execute.py:15)"]
        ServiceGenerateExecute["ServiceGenerateExecuteMixin<br/>(acestep/core/generation/handler/service_generate_execute.py:10)"]
    end
    
    subgraph "VAE Operations"
        VaeEncode["VaeEncodeMixin"]
        VaeDecode["VaeDecodeMixin"]
        VaeEncodeChunks["VaeEncodeChunksMixin"]
        VaeDecodeChunks["VaeDecodeChunksMixin"]
        MlxVaeEncode["MlxVaeEncodeNativeMixin"]
        MlxVaeDecode["MlxVaeDecodeNativeMixin"]
    end
    
    subgraph "Conditioning System"
        ConditioningText["ConditioningTextMixin"]
        ConditioningEmbed["ConditioningEmbedMixin"]
        ConditioningMask["ConditioningMaskMixin"]
        ConditioningTarget["ConditioningTargetMixin"]
        ConditioningBatch["ConditioningBatchMixin"]
    end
    
    subgraph "Task-Specific"
        AudioCodes["AudioCodesMixin"]
        Metadata["MetadataMixin"]
        Padding["PaddingMixin"]
        TaskUtils["TaskUtilsMixin"]
    end
    
    subgraph "Support Systems"
        LoraManager["LoraManagerMixin"]
        MemoryUtils["MemoryUtilsMixin"]
        Progress["ProgressMixin"]
        IoAudio["IoAudioMixin"]
    end
    
    AceStepHandler --> GenerateMusicMixin
    AceStepHandler --> ServiceGenerateMixin
    AceStepHandler --> InitServiceMixin
    AceStepHandler --> DiffusionMixin
    AceStepHandler --> VaeEncode
    AceStepHandler --> VaeDecode
    AceStepHandler --> ConditioningText
    AceStepHandler --> LoraManager
    AceStepHandler --> MemoryUtils
    
    GenerateMusicMixin --> GenerateMusicExecute
    ServiceGenerateMixin --> ServiceGenerateExecute
```
**Sources:** [acestep/handler.py:62-100](), [acestep/core/generation/handler/generate_music.py:51-56](), [acestep/core/generation/handler/__init__.py:3-79](), [acestep/core/generation/handler/service_generate_execute.py:10-11]()

### Core State Attributes

The handler maintains runtime state for all loaded models, device configuration, feature flags, and generation parameters. [acestep/handler.py:103-176]()

| Attribute | Type | Purpose |
|-----------|------|---------|
| `model` | `nn.Module` | DiT transformer decoder, loaded from checkpoint [acestep/handler.py:105]() |
| `device` | `str` | Runtime device (`"cuda"`, `"cpu"`, `"mps"`, `"xpu"`) [acestep/handler.py:107]() |
| `dtype` | `torch.dtype` | Inference precision (`float32`, `float16`, `bfloat16`) [acestep/handler.py:108]() |
| `vae` | `nn.Module` | 64-channel VAE for audio encoding/decoding [acestep/handler.py:111]() |
| `text_encoder` | `nn.Module` | Text embedding model (e.g., Qwen3-Embedding) [acestep/handler.py:114]() |
| `sample_rate` | `int` | Audio sample rate (default 48000) [acestep/handler.py:121]() |
| `offload_to_cpu` | `bool` | Whether models should be kept on CPU [acestep/handler.py:134]() |
| `quantization` | `str` | Quantization mode (int8, fp8, or w8a8) [acestep/handler.py:154]() |
| `lora_loaded` | `bool` | Whether a LoRA adapter is currently active [acestep/handler.py:157]() |
| `use_mlx_dit` | `bool` | Whether MLX-accelerated DiT is active (macOS) [acestep/handler.py:167]() |
| `mlx_vae_chunk_size` | `int` | VAE decode chunk size for MLX [acestep/handler.py:175]() |

**Sources:** [acestep/handler.py:103-176]()

## Generation Orchestration

### generate_music Entry Point

`generate_music()` is the primary public API for audio generation. It orchestrates the full generation workflow through validation, runtime setup, service execution, and decoding. [acestep/core/generation/handler/generate_music.py:51-56]()

**Generation Logic Flow**
```mermaid
graph TB
    Start["generate_music() Entry<br/>(acestep/core/generation/handler/generate_music.py)"]
    
    subgraph "Validation & Setup"
        Readiness["_validate_generate_music_readiness()<br/>(acestep/core/generation/handler/generate_music_request.py:29)"]
        TaskResolve["_resolve_generate_music_task()<br/>(acestep/core/generation/handler/generate_music_request.py:47)"]
        PrepRuntime["_prepare_generate_music_runtime()<br/>(acestep/core/generation/handler/generate_music_request.py:58)"]
    end
    
    subgraph "Execution"
        VRAMCheck["_vram_preflight_check()<br/>(acestep/core/generation/handler/generate_music.py:105)"]
        ServiceRun["_run_generate_music_with_progress()<br/>(acestep/core/generation/handler/generate_music_execute.py:18)"]
        ServiceGen["service_generate()<br/>(acestep/core/generation/handler/service_generate.py:21)"]
    end
    
    subgraph "Post-Processing"
        DecodeLatents["_decode_generate_music_pred_latents()"]
        WavSplice["apply_repaint_waveform_splice()<br/>(acestep/core/generation/handler/repaint_waveform_splice.py:15)"]
    end
    
    Start --> Readiness
    Readiness --> TaskResolve
    TaskResolve --> PrepRuntime
    PrepRuntime --> VRAMCheck
    VRAMCheck --> ServiceRun
    ServiceRun --> ServiceGen
    ServiceGen --> DecodeLatents
    DecodeLatents --> WavSplice
```
**Sources:** [acestep/core/generation/handler/generate_music.py:51-180](), [acestep/core/generation/handler/generate_music_request.py:29-109](), [acestep/core/generation/handler/generate_music_execute.py:15-68](), [acestep/core/generation/handler/service_generate.py:21-87]()

### VRAM Preflight Check

Before entering the diffusion loop, `_vram_preflight_check()` estimates activation memory requirements and blocks generation if VRAM is insufficient. [acestep/core/generation/handler/generate_music.py:105-178]()

**Estimation Formula:**
- `needed_gb = per_batch_gb * batch_size * (duration / 60.0) + VRAM_SAFETY_MARGIN_GB` [acestep/core/generation/handler/generate_music.py:153]()
- `per_batch_gb` varies by model type (XL vs standard) and CFG mode (Turbo vs Base). [acestep/core/generation/handler/generate_music.py:143-150]()
- `VRAM_SAFETY_MARGIN_GB` is added to ensure stable execution. [acestep/core/generation/handler/generate_music.py:153]()

**Sources:** [acestep/core/generation/handler/generate_music.py:105-178]()

### Service Execution Flow

`service_generate()` coordinates request normalization, batch preparation, and diffusion execution. [acestep/core/generation/handler/service_generate.py:21-164]()

1. **Input Normalization**: `_normalize_service_generate_inputs()` ensures all lists (captions, lyrics, etc.) are of consistent length. [acestep/core/generation/handler/service_generate.py:88-101]()
2. **Batch Preparation**: `_prepare_batch()` and `preprocess_batch()` construct the tensor payloads for conditioning. [acestep/core/generation/handler/service_generate.py:102-121]()
3. **Diffusion Execution**: `_execute_service_generate_diffusion()` triggers the iterative denoising process. [acestep/core/generation/handler/service_generate_execute.py:146-160]()

**Sources:** [acestep/core/generation/handler/service_generate.py:21-164](), [acestep/core/generation/handler/service_generate_execute.py:1-160]()

## Diffusion Process

### Execution Mixin Implementation

The `ServiceGenerateExecuteMixin` handles the conversion of preprocessed batch data into a diffusion-ready payload. [acestep/core/generation/handler/service_generate_execute.py:10-156]()

- **Payload Unpacking**: `_unpack_service_processed_data` maps the batch tuple to a dictionary containing `text_hidden_states`, `lyric_hidden_states`, and `refer_audio_acoustic_hidden_states`. [acestep/core/generation/handler/service_generate_execute.py:13-56]()
- **Kwargs Construction**: `_build_service_generate_kwargs` aggregates diffusion parameters including `infer_steps`, `guidance_scale`, `repaint_mask`, and `dcw_enabled`. [acestep/core/generation/handler/service_generate_execute.py:72-144]()
- **DCW Logic**: `_resolve_service_dcw_enabled` determines if Dual Guidance should be active, defaulting to `True` for Turbo models. [acestep/core/generation/handler/service_generate_execute.py:64-70]()

**Sources:** [acestep/core/generation/handler/service_generate_execute.py:1-160]()

### Repaint Mode Configuration

Repaint tasks support three preset modes controlling how aggressively the model repaints vs. preserves source material. [acestep/core/generation/handler/generate_music.py:26-49]()

| Mode | `injection_ratio` | `crossfade_frames` | `wav_crossfade_sec` | Description |
|------|-------------------|--------------------|---------------------|-------------|
| `"aggressive"` | 0.0 | 0 | 0.0 | Pure diffusion, no source preservation. [acestep/core/generation/handler/generate_music.py:43-44]() |
| `"conservative"` | 1.0 | 25 | 0.05 | Maximum source preservation. [acestep/core/generation/handler/generate_music.py:45-46]() |
| `"balanced"` | `1.0 - strength` | `round(25 * inv)` | `0.05 * inv` | Interpolates between modes based on strength. [acestep/core/generation/handler/generate_music.py:47-48]() |

**Sources:** [acestep/core/generation/handler/generate_music.py:26-49]()

## Memory and Device Management

The handler implements several memory optimization strategies during generation.

- **LoRA Sanity Check**: `_verify_decoder_device_dtype()` ensures all decoder parameters (including PEFT adapters) are on the correct device and in the correct dtype before diffusion. [acestep/core/generation/handler/generate_music.py:58-103]()
- **Progress Tracking**: `_run_generate_music_service_with_progress()` wraps the synchronous diffusion call in a monitored thread with a configurable timeout (default 600s) to prevent UI freezes. [acestep/core/generation/handler/generate_music_execute.py:18-156]()
- **Device Offloading**: Tracks `offload_to_cpu` and `offload_dit_to_cpu` flags to manage memory-constrained environments. [acestep/handler.py:134-135]()

**Sources:** [acestep/core/generation/handler/generate_music.py:58-103](), [acestep/core/generation/handler/generate_music_execute.py:15-156](), [acestep/handler.py:103-176]()

## Success Payload Construction

Once diffusion and decoding are complete, the `GenerateMusicPayloadMixin` assembles the final result. [acestep/core/generation/handler/__init__.py:14]()

- **Audio Assembly**: Decoded waveforms are processed, potentially applying fades or normalization. [acestep/inference.py:135-142]()
- **Metadata Integration**: Results include `bpm`, `keyscale`, `vocal_language`, and `lrc` lyrics if requested. [acestep/inference.py:59-109]()
- **Task Specifics**: For tasks like `repaint`, the handler applies waveform splicing to smoothly integrate generated regions with original audio. [acestep/core/generation/handler/generate_music.py:320-330]()

**Sources:** [acestep/core/generation/handler/generate_music.py:300-354](), [acestep/inference.py:56-156](), [acestep/core/generation/handler/__init__.py:41-79]()

---

# Page: LLMHandler - Language Model

# LLMHandler - Language Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [acestep/acestep_v15_pipeline.py](acestep/acestep_v15_pipeline.py)
- [acestep/api_server.py](acestep/api_server.py)
- [acestep/constants.py](acestep/constants.py)
- [acestep/constrained_logits_processor.py](acestep/constrained_logits_processor.py)
- [acestep/core/generation/handler/__init__.py](acestep/core/generation/handler/__init__.py)
- [acestep/core/generation/handler/_flow_edit_dispatch_test_support.py](acestep/core/generation/handler/_flow_edit_dispatch_test_support.py)
- [acestep/core/generation/handler/memory_utils.py](acestep/core/generation/handler/memory_utils.py)
- [acestep/core/generation/handler/service_generate_flow_edit.py](acestep/core/generation/handler/service_generate_flow_edit.py)
- [acestep/core/generation/handler/service_generate_flow_edit_test.py](acestep/core/generation/handler/service_generate_flow_edit_test.py)
- [acestep/core/generation/handler/training_preset.py](acestep/core/generation/handler/training_preset.py)
- [acestep/core/generation/handler/training_preset_test.py](acestep/core/generation/handler/training_preset_test.py)
- [acestep/dataset_handler.py](acestep/dataset_handler.py)
- [acestep/gpu_config.py](acestep/gpu_config.py)
- [acestep/handler.py](acestep/handler.py)
- [acestep/llm_backend_compat.py](acestep/llm_backend_compat.py)
- [acestep/llm_backend_compat_test.py](acestep/llm_backend_compat_test.py)
- [acestep/llm_inference.py](acestep/llm_inference.py)
- [acestep/llm_inference_cfg_fixes_test.py](acestep/llm_inference_cfg_fixes_test.py)
- [uv.lock](uv.lock)

</details>



The `LLMHandler` class manages all operations related to the 5Hz Language Model (LM), which serves as the "omni-capable planner" in ACE-Step's hybrid architecture. This handler is responsible for initializing LM models, generating audio codes and metadata through Chain-of-Thought (CoT) reasoning, and providing multiple generation modes (standard, understanding, inspiration, format).

**Scope**: This page covers the `LLMHandler` class architecture, initialization, generation workflows, backend management, and API methods.

---

## Handler Architecture

The `LLMHandler` acts as an abstraction layer between user interfaces and multiple inference backends, providing a unified API for LM operations while managing backend-specific details like memory allocation, device placement, and generation parameters.

### System to Code Mapping
The following diagram maps high-level system components to their specific code implementations within the `LLMHandler` ecosystem.

```mermaid
graph TB
    subgraph "User Interfaces & Entry"
        GradioUI["Gradio UI (acestep/ui/gradio)"]
        RestAPI["REST API (acestep/api_server.py)"]
    end
    
    subgraph "LLMHandler Class [acestep/llm_inference.py]"
        Init["initialize()"]
        GenStop["generate_with_stop_condition()"]
        Understand["understand_audio_from_codes()"]
        CreateSample["create_sample_from_query()"]
        FormatSample["format_sample_from_input()"]
        
        subgraph "Logic & State"
            Tokenizer["llm_tokenizer (AutoTokenizer)"]
            Backend["llm_backend (vllm|pt|mlx)"]
            Processor["constrained_processor (MetadataConstrainedLogitsProcessor)"]
        end
        
        subgraph "Internal Routers"
            RunVLLM["_run_vllm()"]
            RunPT["_run_pt()"]
            RunMLX["_run_mlx()"]
        end
    end
    
    subgraph "Inference Backends"
        VLLM["nano-vllm (acestep/third_parts/nano-vllm)"]
        PyTorch["Transformers (AutoModelForCausalLM)"]
        MLX["MLX (native Apple Silicon)"]
    end
    
    GradioUI --> GenStop
    RestAPI --> CreateSample
    RestAPI --> FormatSample
    
    GenStop --> RunVLLM
    GenStop --> RunPT
    GenStop --> RunMLX
    
    RunVLLM --> VLLM
    RunPT --> PyTorch
    RunMLX --> MLX
    
    Init --> Tokenizer
    Init --> Processor
```

**Sources**: [acestep/llm_inference.py:48-84](), [acestep/api_server.py:88-97]()

---

## Initialization and Model Loading

### Backend Selection Logic

The `initialize()` method automatically selects the optimal backend based on hardware availability and platform constraints. It handles directory resolution via a shared resolver and ensures required models are downloaded [acestep/llm_inference.py:377-400]().

```mermaid
graph TD
    Start["initialize(backend, device)"]
    
    CheckPlatform["Check Platform (sys.platform)"]
    CheckTriton["Check Triton (acestep/llm_backend_compat.py)"]
    
    VLLM_Check{"Backend == 'vllm'?"}
    WinGuard{"Windows + CUDA?"}
    TritonGuard{"Triton Missing?"}
    
    LoadVLLM["_initialize_5hz_lm_vllm()"]
    LoadPT["_load_pytorch_model()"]
    LoadMLX["_load_mlx_model()"]
    
    Start --> VLLM_Check
    VLLM_Check -->|Yes| WinGuard
    WinGuard -->|Yes| TritonGuard
    TritonGuard -->|Yes| LoadPT
    TritonGuard -->|No| LoadVLLM
    WinGuard -->|No| LoadVLLM
    
    VLLM_Check -->|No| MLX_Check{"Backend == 'mlx'?"}
    MLX_Check -->|Yes| LoadMLX
    MLX_Check -->|No| LoadPT
```

**Key Safeguards**:
- **Windows Triton Guard**: On Windows, the `vllm` backend requires Triton. If missing, it falls back to `pt` [acestep/llm_backend_compat_test.py:28-40]().
- **Pre-release Python Warning**: Linux users are warned about pre-release Python versions causing segfaults with vLLM [acestep/llm_inference.py:36-45]().
- **VRAM Check**: A minimum of 2.0 GB free VRAM is checked before attempting vLLM allocation [acestep/llm_inference.py:30-33]().

**Sources**: [acestep/llm_inference.py:377-590](), [acestep/llm_backend_compat.py:1-36]()

---

## Two-Phase Generation Process

The standard generation workflow (`generate_with_stop_condition`) implements a two-phase architecture that separates metadata planning from audio code generation.

### Phase 1: CoT Metadata Generation
Generates structured metadata using Chain-of-Thought (CoT) reasoning. The generation stops at the `</think>` tag.
- **Input**: User caption and lyrics.
- **Output**: BPM, duration, keyscale, and language.
- **Logic**: Uses `MetadataConstrainedLogitsProcessor` to ensure valid formatting [acestep/llm_inference.py:1100-1120]().

### Phase 2: Audio Codes Generation
Uses the generated metadata to produce discrete audio codes.
- **Input**: Phase 1 output concatenated as the assistant's previous response.
- **Output**: Discrete tokens (0-63999) representing audio features.
- **Constraint**: Enforces `MAX_AUDIO_CODE` of 63999 [acestep/constrained_logits_processor.py:47]().

**Sources**: [acestep/llm_inference.py:1058-1420](), [acestep/constrained_logits_processor.py:47-80]()

---

## Constrained Decoding System

The `LLMHandler` integrates a finite state machine (FSM) based constrained decoder, `MetadataConstrainedLogitsProcessor`, to enforce structural validity.

### FSM State Logic
The processor masks invalid tokens at each step to ensure the model follows the expected schema.

| FSM State | Logic / Constraints | Code Reference |
|-----------|---------------------|----------------|
| `BPM_VALUE` | Allows digits forming 30-300 | [acestep/constrained_logits_processor.py:58]() |
| `DURATION_VALUE` | Allows digits forming 10-600 | [acestep/constrained_logits_processor.py:63]() |
| `KEYSCALE_VALUE` | Matches `VALID_KEYSCALES` (e.g., "C major") | [acestep/constrained_logits_processor.py:69]() |
| `LANGUAGE_VALUE` | Matches `VALID_LANGUAGES` (e.g., "en", "zh") | [acestep/constrained_logits_processor.py:72]() |
| `CODES_GENERATION` | Allows tokens in range 0-63999 | [acestep/constrained_logits_processor.py:77]() |

**Sources**: [acestep/constrained_logits_processor.py:53-80](), [acestep/constants.py:13-66]()

---

## Memory and Cache Management

### Accelerator Cache Cleanup
The `LLMHandler` implements backend-aware memory clearing to prevent OOM (Out of Memory) errors during long generation tasks.

```mermaid
graph LR
    subgraph "LLMHandler._clear_accelerator_cache() [acestep/llm_inference.py]"
        Sync["torch.cuda.synchronize() / mps.synchronize()"]
        Clear["torch.cuda.empty_cache() / mps.empty_cache()"]
    end
    
    Sync --> Clear
```

**Implementation Details**:
- **CUDA**: Synchronizes the device before releasing cached blocks [acestep/llm_inference.py:113-115]().
- **XPU/MPS**: Supports Intel and Apple Silicon specific synchronization calls [acestep/llm_inference.py:116-124]().

### Model Unloading
The `unload()` method releases LM weights, tokenizers, and resets MLX/vLLM references to free memory. It also cleans up torch distributed process groups if vLLM was used [acestep/llm_inference.py:125-156]().

**Sources**: [acestep/llm_inference.py:91-156]()

---

## Key API Methods

| Method | Purpose |
|--------|---------|
| `generate_with_stop_condition()` | Primary method for text-to-music LM planning [acestep/llm_inference.py:1058](). |
| `understand_audio_from_codes()` | Reverse-engineers metadata from existing audio codes [acestep/llm_inference.py:1580](). |
| `create_sample_from_query()` | Generates a full music prompt (caption/lyrics/metas) from a simple query [acestep/llm_inference.py:1772](). |
| `format_sample_from_input()` | Refines raw user input into detailed musical descriptions [acestep/llm_inference.py:1946](). |

**Sources**: [acestep/llm_inference.py:1058-2090]()

---

# Page: Generation Pipeline

# Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/core/generation/handler/audio_codes.py](acestep/core/generation/handler/audio_codes.py)
- [acestep/core/generation/handler/batch_prep.py](acestep/core/generation/handler/batch_prep.py)
- [acestep/core/generation/handler/conditioning_batch.py](acestep/core/generation/handler/conditioning_batch.py)
- [acestep/core/generation/handler/conditioning_batch_test.py](acestep/core/generation/handler/conditioning_batch_test.py)
- [acestep/core/generation/handler/conditioning_embed.py](acestep/core/generation/handler/conditioning_embed.py)
- [acestep/core/generation/handler/conditioning_embed_test.py](acestep/core/generation/handler/conditioning_embed_test.py)
- [acestep/core/generation/handler/conditioning_masks.py](acestep/core/generation/handler/conditioning_masks.py)
- [acestep/core/generation/handler/conditioning_masks_test.py](acestep/core/generation/handler/conditioning_masks_test.py)
- [acestep/core/generation/handler/cover_noise_strength_forwarding_test.py](acestep/core/generation/handler/cover_noise_strength_forwarding_test.py)
- [acestep/core/generation/handler/diffusion.py](acestep/core/generation/handler/diffusion.py)
- [acestep/core/generation/handler/diffusion_test.py](acestep/core/generation/handler/diffusion_test.py)
- [acestep/core/generation/handler/generate_music.py](acestep/core/generation/handler/generate_music.py)
- [acestep/core/generation/handler/generate_music_execute.py](acestep/core/generation/handler/generate_music_execute.py)
- [acestep/core/generation/handler/generate_music_execute_test.py](acestep/core/generation/handler/generate_music_execute_test.py)
- [acestep/core/generation/handler/generate_music_request.py](acestep/core/generation/handler/generate_music_request.py)
- [acestep/core/generation/handler/generate_music_request_test.py](acestep/core/generation/handler/generate_music_request_test.py)
- [acestep/core/generation/handler/io_audio.py](acestep/core/generation/handler/io_audio.py)
- [acestep/core/generation/handler/io_audio_test.py](acestep/core/generation/handler/io_audio_test.py)
- [acestep/core/generation/handler/metadata_utils.py](acestep/core/generation/handler/metadata_utils.py)
- [acestep/core/generation/handler/padding_utils.py](acestep/core/generation/handler/padding_utils.py)
- [acestep/core/generation/handler/prompt_utils.py](acestep/core/generation/handler/prompt_utils.py)
- [acestep/core/generation/handler/reference_audio_validation_test.py](acestep/core/generation/handler/reference_audio_validation_test.py)
- [acestep/core/generation/handler/repaint_step_injection.py](acestep/core/generation/handler/repaint_step_injection.py)
- [acestep/core/generation/handler/repaint_step_injection_test.py](acestep/core/generation/handler/repaint_step_injection_test.py)
- [acestep/core/generation/handler/service_generate.py](acestep/core/generation/handler/service_generate.py)
- [acestep/core/generation/handler/service_generate_execute.py](acestep/core/generation/handler/service_generate_execute.py)
- [acestep/core/generation/handler/task_utils.py](acestep/core/generation/handler/task_utils.py)
- [acestep/core/generation/handler/task_utils_test.py](acestep/core/generation/handler/task_utils_test.py)
- [acestep/inference.py](acestep/inference.py)
- [acestep/models/mlx/dcw_correction_mlx.py](acestep/models/mlx/dcw_correction_mlx.py)
- [acestep/models/mlx/dcw_correction_mlx_test.py](acestep/models/mlx/dcw_correction_mlx_test.py)
- [acestep/models/mlx/dit_generate.py](acestep/models/mlx/dit_generate.py)

</details>



## Purpose and Scope

This page documents the end-to-end music generation pipeline in ACE-Step 1.5, tracing data flow from user input through LM reasoning, DiT synthesis, VAE decoding, and post-processing to final audio output. The pipeline orchestrates the hybrid LM+DiT architecture to transform text prompts, lyrics, and optional reference audio into generated music.

For details on the architectural design principles of the two-phase LM+DiT system, see **3.1 Hybrid LM+DiT Design**. For implementation details of the handler classes, see **3.2 AceStepHandler** and **3.3 LLMHandler**. For specific generation task types and features, see **5. Generation Features**.

## Pipeline Entry Points

The generation pipeline can be invoked through multiple interfaces, all of which converge on a common execution path within the `AceStepHandler` mixin architecture.

### Code Entity Space: Entry Point Orchestration

The following diagram bridges the high-level system names with the specific code entities that handle the generation flow.

```mermaid
graph TB
    subgraph "Interface Layer"
        GradioUI["Gradio UI<br/>(acestep_v15_pipeline.py)"]
        RestAPI["REST API<br/>(api_server.py)"]
        DirectCall["Direct API Call"]
    end
    
    subgraph "Inference API Space"
        InfGen["inference.generate_music()<br/>[acestep/inference.py:318-802]"]
        GenParams["GenerationParams<br/>[acestep/inference.py:56-109]"]
    end
    
    subgraph "Core Handler Space"
        HandlerGen["AceStepHandler.generate_music()<br/>[acestep/core/generation/handler/generate_music.py:180-355]"]
        ServiceGen["AceStepHandler.service_generate()<br/>[acestep/core/generation/handler/service_generate.py:21-168]"]
    end
    
    GradioUI --> InfGen
    RestAPI --> InfGen
    DirectCall --> InfGen
    
    InfGen --> GenParams
    InfGen --> HandlerGen
    HandlerGen --> ServiceGen
```

**Sources:** [acestep/inference.py:56-109](), [acestep/inference.py:318-802](), [acestep/core/generation/handler/generate_music.py:180-355](), [acestep/core/generation/handler/service_generate.py:21-168]()

## End-to-End Pipeline Flow

The generation pipeline executes in four sequential phases, coordinated by `GenerateMusicMixin` and `ServiceGenerateMixin`.

```mermaid
graph TB
    subgraph "Phase 0: Request Preparation"
        ParamAssembly["[acestep/inference.py]<br/>GenerationParams Assembly"]
        SeedPrep["[acestep/core/generation/handler/task_utils.py]<br/>prepare_seeds()"]
        AudioLoad["[acestep/core/generation/handler/generate_music_request.py]<br/>_prepare_reference_and_source_audio()"]
    end
    
    subgraph "Phase 1: LM Chain-of-Thought (Optional)"
        LMCheck{"LM Enabled?"}
        CoTGen["[acestep/inference.py]<br/>LLMHandler.generate_with_stop_condition()"]
        MetaUpdate["[acestep/inference.py]<br/>_update_metadata_from_lm()"]
    end
    
    subgraph "Phase 2: DiT Synthesis"
        BatchPrep["[acestep/core/generation/handler/conditioning_batch.py]<br/>_prepare_batch()"]
        VRAMCheck["[acestep/core/generation/handler/generate_music.py]<br/>_vram_preflight_check()"]
        Diffusion["[acestep/core/generation/handler/service_generate_execute.py]<br/>_execute_service_generate_diffusion()"]
    end
    
    subgraph "Phase 3: VAE Decoding"
        LatentPost["[acestep/core/generation/handler/generate_music.py]<br/>Latent Shift/Rescale"]
        VAEDecode["[acestep/core/generation/handler/vae_decode_chunks.py]<br/>vae_decode_chunks()"]
        RepaintSplice["[acestep/core/generation/handler/repaint_waveform_splice.py]<br/>apply_repaint_waveform_splice()"]
    end
    
    subgraph "Phase 4: Post-Processing"
        Normalize["[acestep/audio_utils.py]<br/>normalize_audio()"]
        Fade["[acestep/audio_utils.py]<br/>apply_fade()"]
        Save["[acestep/audio_utils.py]<br/>AudioSaver.save_audio()"]
    end
    
    ParamAssembly --> SeedPrep
    SeedPrep --> AudioLoad
    AudioLoad --> LMCheck
    
    LMCheck -->|Yes| CoTGen
    CoTGen --> MetaUpdate
    MetaUpdate --> BatchPrep
    
    LMCheck -->|No| BatchPrep
    
    BatchPrep --> VRAMCheck
    VRAMCheck --> Diffusion
    Diffusion --> LatentPost
    
    LatentPost --> VAEDecode
    VAEDecode --> RepaintCheck{"Repaint Task?"}
    RepaintCheck -->|Yes| RepaintSplice
    RepaintCheck -->|No| Normalize
    RepaintSplice --> Normalize
    
    Normalize --> Fade
    Fade --> Save
```

**Sources:** [acestep/inference.py:318-802](), [acestep/core/generation/handler/generate_music.py:180-355](), [acestep/core/generation/handler/service_generate.py:21-168](), [acestep/core/generation/handler/conditioning_batch.py:21-159]()

## Phase 0: Request Preparation

### Audio Loading and Normalization
Reference and source audio files are loaded and validated using `IoAudioMixin`. Reference audio is processed into 30-second stereo tensors sampled from the front, middle, and back of the file [acestep/core/generation/handler/io_audio.py:117-176](). Target audio (for repainting) is normalized to 48kHz stereo [acestep/core/generation/handler/io_audio.py:97-115]().

### Seed and Task Resolution
Seeds are prepared for reproducibility, handling both single integers and comma-separated lists for batch generation [acestep/core/generation/handler/task_utils.py:19-63](). The pipeline automatically switches `text2music` tasks to `cover` tasks if audio codes are provided [acestep/core/generation/handler/generate_music_request.py:47-56]().

**Sources:** [acestep/core/generation/handler/io_audio.py:59-196](), [acestep/core/generation/handler/task_utils.py:19-63](), [acestep/core/generation/handler/generate_music_request.py:101-175]()

## Phase 1: LM Chain-of-Thought (Optional)

The pipeline enables LM processing when `params.thinking` is True. The LM is responsible for generating semantic audio codes (5Hz) and enhancing music metadata.

### Duration and Token Caps
If no target duration is provided, the LM automatically calculates one based on lyrics length. The `LLMHandler` enforces a token cap derived from `DURATION_MAX` to prevent infinite generation loops [acestep/inference.py:71-71]().

**Sources:** [acestep/inference.py:399-418](), [acestep/inference.py:454-497](), [acestep/constants.py:26-26]()

## Phase 2: DiT Synthesis

### Orchestration: `generate_music()`
The `GenerateMusicMixin` orchestrates the DiT synthesis. Key steps include:
1. **Readiness Check**: Ensures VAE, Text Encoder, and DiT models are loaded [acestep/core/generation/handler/generate_music_request.py:29-39]().
2. **VRAM Pre-flight**: Estimates memory usage based on batch size, duration, and CFG mode (Base vs. Turbo) [acestep/core/generation/handler/generate_music.py:105-179]().
3. **LoRA Sanity Check**: Ensures all decoder parameters are on the correct device and dtype to prevent NaN/Inf during the forward pass [acestep/core/generation/handler/generate_music.py:58-103]().

### Diffusion Execution
The `service_generate` method coordinates the actual diffusion loop. It supports multiple backends:
- **PyTorch**: Standard CUDA/CPU execution via `self.model.prepare_condition` and `self.model.generate` [acestep/core/generation/handler/service_generate_execute.py:164-178]().
- **MLX**: For Apple Silicon, diffusion is handled by `mlx_generate_diffusion` [acestep/core/generation/handler/diffusion.py:170-170]().
- **DCW (Differential Correction in Wavelet domain)**: Mitigates SNR-t bias via per-band wavelet-domain correction at each sampler step [acestep/inference.py:145-148]().

**Sources:** [acestep/core/generation/handler/generate_music.py:180-355](), [acestep/core/generation/handler/service_generate_execute.py:138-178](), [acestep/core/generation/handler/service_generate.py:21-168](), [acestep/core/generation/handler/diffusion.py:170-170]()

## Phase 3: VAE Decoding

### Latent Post-Processing
Before decoding, the pipeline applies optional `latent_shift` and `latent_rescale` to the generated DiT latents. This allows for fine-tuning the energy and character of the output audio [acestep/inference.py:141-142]().

### Repaint Masking and Splicing
For `repaint` and `lego` tasks, the system builds a boolean `repaint_mask` [acestep/core/generation/handler/conditioning_masks.py:98-106](). After synthesis, `apply_repaint_waveform_splice()` blends the new audio with the original source audio using crossfades at the boundaries [acestep/core/generation/handler/generate_music.py:308-321]().

**Sources:** [acestep/core/generation/handler/conditioning_masks.py:7-107](), [acestep/inference.py:141-142](), [acestep/core/generation/handler/generate_music.py:308-321]()

## Phase 4: Post-Processing

The final phase transforms the raw waveform into a shareable audio file.

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **Normalization** | `normalize_audio` | Peak normalization to a target dBFS (default -1.0) [acestep/inference.py:136-136](). |
| **Fades** | `apply_fade` | Linear fade-in and fade-out to prevent clicks [acestep/inference.py:137-138](). |
| **Saving** | `AudioSaver.save_audio` | Supports FLAC, WAV, and MP3 (via ffmpeg) [acestep/audio_utils.py:193-247](). |

### Result Assembly
The pipeline returns a `GenerationResult` object containing audio paths, tensors, and a unique UUID generated from the input parameters via `generate_uuid_from_params()` [acestep/audio_utils.py:19]().

**Sources:** [acestep/inference.py:206-229](), [acestep/inference.py:694-751](), [acestep/audio_utils.py:19](), [acestep/audio_utils.py:193-247]()

---

# Page: Inference Backends

# Inference Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [acestep/__init__.py](acestep/__init__.py)
- [acestep/core/generation/handler/memory_utils.py](acestep/core/generation/handler/memory_utils.py)
- [acestep/gpu_config.py](acestep/gpu_config.py)
- [acestep/third_parts/nano-vllm/nanovllm/config.py](acestep/third_parts/nano-vllm/nanovllm/config.py)
- [acestep/third_parts/nano-vllm/nanovllm/engine/block_manager.py](acestep/third_parts/nano-vllm/nanovllm/engine/block_manager.py)
- [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py](acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py)
- [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py](acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py)
- [acestep/third_parts/nano-vllm/nanovllm/engine/scheduler.py](acestep/third_parts/nano-vllm/nanovllm/engine/scheduler.py)
- [acestep/third_parts/nano-vllm/nanovllm/layers/attention.py](acestep/third_parts/nano-vllm/nanovllm/layers/attention.py)
- [acestep/third_parts/nano-vllm/nanovllm/utils/context.py](acestep/third_parts/nano-vllm/nanovllm/utils/context.py)
- [acestep/third_parts/nano-vllm/pyproject.toml](acestep/third_parts/nano-vllm/pyproject.toml)
- [close_api_server.sh](close_api_server.sh)
- [pyproject.toml](pyproject.toml)
- [requirements-rocm-linux.txt](requirements-rocm-linux.txt)
- [requirements-rocm.txt](requirements-rocm.txt)
- [requirements-xpu.txt](requirements-xpu.txt)
- [requirements.txt](requirements.txt)
- [run_api_server.sh](run_api_server.sh)
- [start_gradio_ui_rocm.bat](start_gradio_ui_rocm.bat)

</details>



This document provides an overview of the three inference backends available for the 5Hz Language Model in ACE-Step v1.5: **nano-vllm**, **PyTorch**, and **MLX**. It covers their selection logic, platform restrictions, and performance characteristics.

---

## Overview

The 5Hz Language Model (used for audio code generation and metadata extraction) supports three inference backends, each optimized for different hardware platforms and performance requirements. The `LLMHandler` class manages backend initialization and automatically selects the most appropriate backend based on available hardware [acestep/llm_inference.py:48-89]().

| Backend | Platform Support | Key Features | Use Case |
|---------|-----------------|--------------|----------|
| **nano-vllm** | CUDA only (Windows/Linux) | KV cache, CUDA graphs, Flash Attention 2 | High-performance inference on NVIDIA GPUs |
| **PyTorch** | All platforms (CUDA/ROCm/XPU/MPS/CPU) | Universal compatibility, HF transformers | Fallback for non-CUDA platforms, ROCm/XPU support |
| **MLX** | macOS arm64 only | Native Metal acceleration, optimized for Apple Silicon | Apple M1/M2/M3/M4 GPU acceleration |

**Sources:** [acestep/llm_inference.py:48-89](), [pyproject.toml:8-61](), [requirements.txt:1-59](), [acestep/gpu_config.py:41]()

---

## Backend Selection Logic

The backend is selected during `LLMHandler.initialize()` based on the requested `backend` parameter and available hardware [acestep/llm_inference.py:377-590](). For AMD platforms, the system defaults to the PyTorch backend to avoid `flash_attn` dependencies [start_gradio_ui_rocm.bat:13-14]().

### Logic Flow: Natural Language to Code Entity Space

The following diagram maps the decision logic to specific functions and variables within the `LLMHandler` and `gpu_config` modules.

```mermaid
graph TD
    [Start] --> [Check_Backend_Param]
    [Check_Backend_Param] -- "backend == 'mlx'" --> [Check_MLX_Avail]
    [Check_Backend_Param] -- "backend == 'vllm'" --> [Check_CUDA_Avail]
    [Check_Backend_Param] -- "backend == 'pt'" --> [Load_PyTorch]

    [Check_MLX_Avail] -- "is_mps_platform()" --> [Load_MLX]
    [Check_MLX_Avail] -- "False" --> [Load_PyTorch]

    [Check_CUDA_Avail] -- "is_cuda_available()" --> [Check_VRAM_Safety]
    [Check_CUDA_Avail] -- "False" --> [Load_PyTorch]

    [Check_VRAM_Safety] -- "VRAM_SAFE_FREE_GB >= 2.0" --> [Init_VLLM]
    [Check_VRAM_Safety] -- "Insufficient" --> [Load_PyTorch]

    [Init_VLLM] -- "Success" --> [Backend_Set]
    [Init_VLLM] -- "Failure / Triton Missing" --> [Load_PyTorch]
    [Load_MLX] --> [Backend_Set]
    [Load_PyTorch] --> [Backend_Set]

    style [Start] stroke-dasharray: 5 5
    subgraph "acestep/llm_inference.py"
        [Check_Backend_Param]
        [Init_VLLM]
        [Load_PyTorch]
        [Load_MLX]
    end
    subgraph "acestep/gpu_config.py"
        [Check_MLX_Avail]
        [Check_CUDA_Avail]
        [Check_VRAM_Safety]
    end
```

**Sources:** [acestep/llm_inference.py:377-590](), [acestep/gpu_config.py:44-69](), [acestep/llm_inference.py:30-33](), [start_gradio_ui_rocm.bat:13-14]()

---

## Backend Characteristics

### nano-vllm Backend
For details, see [nano-vllm Architecture](#3.5.1).

nano-vllm is a lightweight vLLM implementation optimized for CUDA. It provides significant performance improvements through advanced memory management and compute optimization. It utilizes a `threading.Lock` to ensure thread-safety during concurrent generation requests [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:32]().

**Key Components:**
- **`ModelRunner`**: Main execution engine [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:109-122]().
- **KV Cache**: Block-based key-value cache with dynamic allocation [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:215-291]().
- **CUDA Graphs**: Captured computation graphs for decode phase [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:113]().
- **Distributed Support**: Multi-GPU inference via `torch.distributed` [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:124-130]().

**Platform Restrictions:**
- **Required:** CUDA-capable GPU.
- **Excluded:** macOS arm64 (uses MLX instead) [pyproject.toml:54]().
- **Windows Support:** Requires `triton-windows` for kernel execution [requirements.txt:52]().

**Sources:** [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:1-291](), [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:32](), [pyproject.toml:54](), [requirements.txt:51-59]()

### PyTorch Backend
The PyTorch backend uses HuggingFace Transformers' `AutoModelForCausalLM` for universal platform compatibility. It serves as the fallback when vLLM or MLX are unavailable [acestep/llm_inference.py:282](). It is the primary backend for AMD ROCm and Intel XPU platforms [requirements-rocm-linux.txt:27-28](), [requirements-xpu.txt:8-23]().

**Memory Management:**
- **CPU Offloading**: Supports moving the LM to system RAM when not in use via `offload_to_cpu` [acestep/llm_inference.py:283-286]().
- **VRAM Guard**: Automatically reduces batch size if VRAM is tight [acestep/core/generation/handler/memory_utils.py:138-195]().

**Platform Support:**
- **CUDA/ROCm**: Uses `bfloat16` if supported [acestep/gpu_config.py:111-122]().
- **MPS (macOS)**: Uses `float32` to avoid numerical instability (NaN/Inf) [acestep/llm_inference.py:444-461]().

**Sources:** [acestep/llm_inference.py:279-294](), [acestep/core/generation/handler/memory_utils.py:138-195](), [acestep/gpu_config.py:111-122](), [requirements-rocm-linux.txt:27-28](), [requirements-xpu.txt:8-23]()

### MLX Backend
The MLX backend provides native Metal acceleration for Apple Silicon GPUs using the `mlx-lm` library [requirements.txt:48-49]().

**Key Features:**
- **Native Metal API**: Significantly faster than PyTorch MPS on M-series chips.
- **Limitations**: Does not support Classifier-Free Guidance (CFG) or constrained decoding FSMs in some configurations [acestep/llm_inference.py:1182-1342]().

**Sources:** [acestep/llm_inference.py:1182-1355](), [requirements.txt:48-49]()

---

## Backend Configuration Reference

For details on tuning these backends, see [Backend Selection & Configuration](#3.5.2).

### Architectural Mapping

This diagram connects system-level components to the specific code entities responsible for managing backend-specific inference.

```mermaid
graph LR
    subgraph "[acestep/llm_inference.py]"
        [LLMHandler]
    end
    
    subgraph "[acestep/core/generation/handler/memory_utils.py]"
        [MemoryUtilsMixin]
    end
    
    subgraph "[acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py]"
        [ModelRunner]
    end
    
    subgraph "External_Libraries"
        [transformers.AutoModelForCausalLM]
        [mlx_lm.load]
    end
    
    [LLMHandler] -- "Initializes_VLLM" --> [ModelRunner]
    [LLMHandler] -- "Fallback_to_PT" --> [transformers.AutoModelForCausalLM]
    [LLMHandler] -- "Initializes_MLX" --> [mlx_lm.load]
    [MemoryUtilsMixin] -- "_vram_guard_reduce_batch" --> [LLMHandler]
    [ModelRunner] -- "Captures_Graphs" --> [torch._dynamo.config]
```

**Sources:** [acestep/llm_inference.py:48-115](), [acestep/core/generation/handler/memory_utils.py:45-50](), [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:109-122]()

---

# Page: nano-vllm Architecture

# nano-vllm Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/codeql-config.yml](.github/codeql-config.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [acestep/__init__.py](acestep/__init__.py)
- [acestep/llm_inference_enforce_eager_test.py](acestep/llm_inference_enforce_eager_test.py)
- [acestep/third_parts/nano-vllm/nanovllm/config.py](acestep/third_parts/nano-vllm/nanovllm/config.py)
- [acestep/third_parts/nano-vllm/nanovllm/distributed.py](acestep/third_parts/nano-vllm/nanovllm/distributed.py)
- [acestep/third_parts/nano-vllm/nanovllm/engine/block_manager.py](acestep/third_parts/nano-vllm/nanovllm/engine/block_manager.py)
- [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py](acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py)
- [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py](acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py)
- [acestep/third_parts/nano-vllm/nanovllm/engine/scheduler.py](acestep/third_parts/nano-vllm/nanovllm/engine/scheduler.py)
- [acestep/third_parts/nano-vllm/nanovllm/layers/activation.py](acestep/third_parts/nano-vllm/nanovllm/layers/activation.py)
- [acestep/third_parts/nano-vllm/nanovllm/layers/attention.py](acestep/third_parts/nano-vllm/nanovllm/layers/attention.py)
- [acestep/third_parts/nano-vllm/nanovllm/layers/embed_head.py](acestep/third_parts/nano-vllm/nanovllm/layers/embed_head.py)
- [acestep/third_parts/nano-vllm/nanovllm/layers/layernorm.py](acestep/third_parts/nano-vllm/nanovllm/layers/layernorm.py)
- [acestep/third_parts/nano-vllm/nanovllm/layers/linear.py](acestep/third_parts/nano-vllm/nanovllm/layers/linear.py)
- [acestep/third_parts/nano-vllm/nanovllm/layers/rotary_embedding.py](acestep/third_parts/nano-vllm/nanovllm/layers/rotary_embedding.py)
- [acestep/third_parts/nano-vllm/nanovllm/layers/sampler.py](acestep/third_parts/nano-vllm/nanovllm/layers/sampler.py)
- [acestep/third_parts/nano-vllm/nanovllm/models/qwen3.py](acestep/third_parts/nano-vllm/nanovllm/models/qwen3.py)
- [acestep/third_parts/nano-vllm/nanovllm/utils/compat.py](acestep/third_parts/nano-vllm/nanovllm/utils/compat.py)
- [acestep/third_parts/nano-vllm/nanovllm/utils/compat_test.py](acestep/third_parts/nano-vllm/nanovllm/utils/compat_test.py)
- [acestep/third_parts/nano-vllm/nanovllm/utils/context.py](acestep/third_parts/nano-vllm/nanovllm/utils/context.py)
- [acestep/third_parts/nano-vllm/nanovllm/utils/loader.py](acestep/third_parts/nano-vllm/nanovllm/utils/loader.py)
- [acestep/third_parts/nano-vllm/pyproject.toml](acestep/third_parts/nano-vllm/pyproject.toml)
- [close_api_server.sh](close_api_server.sh)
- [pyproject.toml](pyproject.toml)
- [requirements-rocm-linux.txt](requirements-rocm-linux.txt)
- [requirements-rocm.txt](requirements-rocm.txt)
- [requirements-xpu.txt](requirements-xpu.txt)
- [requirements.txt](requirements.txt)
- [run_api_server.sh](run_api_server.sh)
- [start_gradio_ui_rocm.bat](start_gradio_ui_rocm.bat)

</details>



This page provides a technical deep dive into the nano-vllm inference backend architecture, covering its core components, memory management strategies, and integration with ACE-Step's LM inference system. nano-vllm is a lightweight vLLM implementation built from scratch that provides optimized language model inference on CUDA GPUs.

For backend selection logic and compatibility checks, see [Backend Selection & Configuration](#3.5.2). For the broader LM inference system that uses nano-vllm, see [LLMHandler - Language Model](#3.3).

**Sources:** [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:1-745](), [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:1-150]()

## Overview

nano-vllm is an optional inference backend for the 5Hz Language Model (LM) that provides significant performance improvements over the PyTorch baseline through:

- **Paged KV Cache**: Efficient memory management using block-based key-value caching.
- **CUDA Graph Capture**: Eliminates kernel launch overhead during autoregressive decode.
- **Flash Attention 2**: Hardware-optimized attention kernels for Ampere+ GPUs.
- **Distributed Inference**: Tensor parallelism support for multi-GPU setups using Gloo (Windows) or NCCL (Linux).

nano-vllm is automatically selected when a CUDA device is available, Flash Attention 2 is installed (requires compute capability ≥ 8.0), and sufficient free VRAM is detected. When these conditions are not met, the system falls back to the PyTorch backend.

**Sources:** [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:124-140](), [acestep/third_parts/nano-vllm/nanovllm/utils/compat.py:24-70](), [pyproject.toml:53-54]()

## System Architecture

```mermaid
graph TB
    subgraph "Engine Layer"
        LLMEngine["LLMEngine"]
        Scheduler["Scheduler"]
        BlockManager["BlockManager"]
    end
    
    subgraph "Execution Layer"
        ModelRunner["ModelRunner (Rank 0)"]
        WorkerProcess["Worker Process (Rank N)"]
        ModelRunnerN["ModelRunner (Rank N)"]
    end
    
    subgraph "Model & Layers"
        Qwen3["Qwen3ForCausalLM"]
        Attention["PagedAttention / FlashAttention"]
        Sampler["Sampler"]
    end
    
    subgraph "Memory & Buffers"
        KVCache["KV Cache (Paged)"]
        CUDAGraphs["CUDA Graph Pool"]
        SharedMem["Shared Memory IPC"]
    end
    
    LLMEngine --> Scheduler
    Scheduler --> BlockManager
    LLMEngine --> ModelRunner
    LLMEngine -- "spawn" --> WorkerProcess
    WorkerProcess --> ModelRunnerN
    
    ModelRunner --> Qwen3
    ModelRunner --> Sampler
    ModelRunner --> CUDAGraphs
    
    Qwen3 --> Attention
    Attention --> KVCache
    
    ModelRunner -- "IPC" --> SharedMem
    SharedMem -- "IPC" --> ModelRunnerN
```

**nano-vllm Core Architecture and Process Model**

**Sources:** [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:16-49](), [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:109-180]()

## Core Components

### LLMEngine

The `LLMEngine` is the primary entry point for the nano-vllm backend. It manages the lifecycle of the scheduler and model runners.

**Key Features:**
- **Thread Safety**: Implements a `_generate_lock` to prevent concurrent corruption of scheduler state and CUDA graph buffers during API or Gradio serving [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:24-32]().
- **Process Management**: Spawns worker processes for tensor parallelism using the `spawn` context [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:33-39]().
- **State Recovery**: Includes a `reset()` method to deallocate blocks and clear prefix caches if an exception occurs during generation [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:97-116]().

### ModelRunner

`ModelRunner` orchestrates the actual GPU execution. Each rank (GPU) in a distributed setup runs its own instance.

| Feature | Implementation Detail |
| :--- | :--- |
| **Precision** | Automatically detects `bfloat16` support based on GPU compute capability (>= 8.0); falls back to `float16` [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:134-168](). |
| **Graph Capture** | Captures scalar outputs via `torch._dynamo.config.capture_scalar_outputs` to avoid graph breaks [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:112-113](). |
| **Distributed** | Uses `gloo` backend on Windows and `nccl` on Linux [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:127-129](). |

**Sources:** [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:109-173](), [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:33-40]()

## Memory & KV Cache Management

nano-vllm implements a paged KV cache system to maximize memory efficiency.

### Block-Based Allocation
Memory is divided into fixed-size blocks (defined by `kvcache_block_size`). The `BlockManager` tracks physical block availability and maps them to logical sequences.

### Distributed IPC
For multi-GPU inference, nano-vllm uses a custom Shared Memory (SHM) transport mechanism instead of standard pickle to avoid arbitrary code execution and reduce latency.

```mermaid
graph LR
    subgraph "IPC Mechanism"
        Encoder["_encode_for_shm (JSON)"]
        Decoder["_decode_from_shm (JSON)"]
        SHM["SharedMemory Buffer"]
    end

    Rank0["Rank 0 (Master)"] -- "method_name, *args" --> Encoder
    Encoder --> SHM
    SHM --> Decoder
    Decoder -- "Reconstructed Sequence" --> RankN["Rank N (Worker)"]
```

**Shared Memory IPC Flow**

**Sources:** [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:29-81](), [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:124-130]()

## Execution Optimization

### CUDA Graph Capture
To eliminate CPU-side overhead during the decode phase, nano-vllm captures the model execution into CUDA Graphs. 
- It captures graphs for various batch sizes.
- It uses pre-allocated buffers to feed data into the captured graphs without re-allocating tensors.

### Conditional Generation (CFG)
The engine supports Classifier-Free Guidance (CFG) by pairing conditional and unconditional sequences.
- If `cfg_scale > 1.0`, the `LLMEngine` creates a `paired_seq` link between the prompt and the unconditional prompt [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:59-79]().
- The scheduler ensures both sequences are processed together to compute the guided logits.

**Sources:** [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:56-82](), [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:112-113]()

## Platform Compatibility

The architecture includes a compatibility layer to handle environment-specific limitations.

| Platform | Optimization Strategy |
| :--- | :--- |
| **Windows (NVIDIA)** | Uses `triton-windows` for kernel fusion and `gloo` for distributed [acestep/third_parts/nano-vllm/pyproject.toml:16](). |
| **Linux (NVIDIA)** | Uses `nccl` for distributed and standard `triton` [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:128](). |
| **AMD ROCm** | Bypasses `nano-vllm` optimizations by forcing the PyTorch (`pt`) backend [start_gradio_ui_rocm.bat:14](). |
| **macOS (Apple)** | Uses `MLX` instead of `nano-vllm` [pyproject.toml:45-46](). |

### `maybe_compile` Decorator
The system uses a `maybe_compile` utility that only applies `torch.compile` if the Triton backend is available, ensuring the code remains runnable even without kernel-fusion speedups [acestep/third_parts/nano-vllm/nanovllm/utils/compat.py:24-70]().

**Sources:** [acestep/third_parts/nano-vllm/nanovllm/utils/compat.py:1-70](), [start_gradio_ui_rocm.bat:14](), [pyproject.toml:53-54]()

## Data Flow: Request to Token

```mermaid
sequenceDiagram
    participant API as LLMHandler
    participant Engine as LLMEngine
    participant Sched as Scheduler
    participant Runner as ModelRunner
    
    API->>Engine: generate(prompts, sampling_params)
    Note over Engine: Acquire _generate_lock
    Engine->>Sched: add_request(prompt)
    loop until finished
        Engine->>Sched: schedule()
        Sched-->>Engine: batch_sequences, is_prefill
        Engine->>Runner: call("run", seqs, is_prefill)
        Runner->>Runner: execute (Graph or Eager)
        Runner-->>Engine: token_ids
        Engine->>Sched: postprocess(token_ids)
    end
    Note over Engine: Release _generate_lock
    Engine-->>API: list[str] (generated text)
```

**Inference Loop and Thread Synchronization**

**Sources:** [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:84-92](), [acestep/third_parts/nano-vllm/nanovllm/engine/llm_engine.py:118-130]()

---

# Page: Backend Selection & Configuration

# Backend Selection & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/core/generation/handler/memory_utils.py](acestep/core/generation/handler/memory_utils.py)
- [acestep/core/generation/handler/mlx_dit_init.py](acestep/core/generation/handler/mlx_dit_init.py)
- [acestep/core/generation/handler/mlx_dit_init_test.py](acestep/core/generation/handler/mlx_dit_init_test.py)
- [acestep/core/generation/handler/mlx_vae_decode_native.py](acestep/core/generation/handler/mlx_vae_decode_native.py)
- [acestep/core/generation/handler/mlx_vae_encode_native.py](acestep/core/generation/handler/mlx_vae_encode_native.py)
- [acestep/core/generation/handler/mlx_vae_init.py](acestep/core/generation/handler/mlx_vae_init.py)
- [acestep/core/generation/handler/mlx_vae_init_test.py](acestep/core/generation/handler/mlx_vae_init_test.py)
- [acestep/core/generation/handler/mlx_vae_native_test.py](acestep/core/generation/handler/mlx_vae_native_test.py)
- [acestep/gpu_config.py](acestep/gpu_config.py)
- [acestep/launcher_compat_test.py](acestep/launcher_compat_test.py)
- [acestep/launcher_legacy_torch_fix_test.py](acestep/launcher_legacy_torch_fix_test.py)
- [acestep/models/mlx/__init__.py](acestep/models/mlx/__init__.py)
- [acestep/models/mlx/dit_convert.py](acestep/models/mlx/dit_convert.py)
- [acestep/models/mlx/dit_model.py](acestep/models/mlx/dit_model.py)
- [acestep/models/mlx/dit_model_static_buffers_test.py](acestep/models/mlx/dit_model_static_buffers_test.py)
- [acestep/models/mlx/vae_convert.py](acestep/models/mlx/vae_convert.py)
- [acestep/models/mlx/vae_model.py](acestep/models/mlx/vae_model.py)
- [acestep/ui/gradio/events/generation/service_init.py](acestep/ui/gradio/events/generation/service_init.py)
- [acestep/ui/gradio/events/generation/service_init_test.py](acestep/ui/gradio/events/generation/service_init_test.py)
- [start_api_server.bat](start_api_server.bat)
- [start_api_server.sh](start_api_server.sh)
- [start_api_server_macos.sh](start_api_server_macos.sh)
- [start_gradio_ui.bat](start_gradio_ui.bat)
- [start_gradio_ui.sh](start_gradio_ui.sh)
- [start_gradio_ui_macos.sh](start_gradio_ui_macos.sh)

</details>



## Purpose and Scope

This page documents how ACE-Step v1.5 selects and configures inference backends for both the Language Model (5Hz LM) and DiT model components. The system supports a hybrid architecture where the LM acts as a planner and the DiT performs audio synthesis. Backend selection is performed dynamically during service initialization based on hardware platform, available VRAM, and user-specified parameters.

For detailed information about the nano-vllm backend architecture, see [nano-vllm Architecture (3.5.1)](). For general inference system overview, see [Inference Backends (3.5)]().

---

## Backend Types

ACE-Step v1.5 provides three distinct inference backends for the Language Model and two execution paths for the DiT model:

### Language Model Backends

| Backend | Name | Platform Support | Key Features |
|---------|------|-----------------|--------------|
| `vllm` | nano-vllm | CUDA, ROCm | Paged KV cache, CUDA graphs, high throughput |
| `pt` | PyTorch | All platforms | Universal fallback, standard autoregressive generation |
| `mlx` | MLX | Apple Silicon (MPS) | Native Metal acceleration, unified memory |

**Sources:** [acestep/gpu_config.py:41-41]()

### DiT Model Execution Paths

| Path | Platform Support | Implementation |
|------|-----------------|----------------|
| PyTorch | All platforms | Standard `torch.nn.Module` with optional `torch.compile` |
| MLX DiT | Apple Silicon (MPS/CPU) | Native MLX acceleration via `MlxDitInitMixin` |

**Sources:** [acestep/ui/gradio/events/generation/service_init.py:127-133](), [acestep/core/generation/handler/mlx_dit_init.py:40-40]()

---

## Backend Selection Logic

### Language Model Backend Selection

The `LLMHandler.initialize` method orchestrates backend selection. It uses a priority-based fallback chain that prioritizes hardware-specific acceleration (vLLM for NVIDIA/AMD, MLX for Apple) before falling back to standard PyTorch.

**Natural Language Space to Code Entity Space: LM Selection**

```mermaid
graph TD
    "User_Request" -- "backend_param" --> "LLMHandler.initialize()"
    "LLMHandler.initialize()" -- "Check_Platform" --> "gpu_config.resolve_lm_backend()"
    
    subgraph "Backend_Resolution_Logic"
        "resolve_lm_backend()" -- "is_mps_platform()" --> "MLX_Path"
        "resolve_lm_backend()" -- "is_cuda_available()" --> "VLLM_Path"
        "VLLM_Path" -- "VRAM_Check" --> "VRAM_SAFE_FREE_GB"
    end

    "MLX_Path" --> "LLMHandler._initialize_5hz_lm_mlx()"
    "VLLM_Path" --> "LLMHandler._initialize_5hz_lm_vllm()"
    "VRAM_Check" -- "Fail" --> "LLMHandler._load_pytorch_model()"
    "LLMHandler._initialize_5hz_lm_vllm()" -- "Triton_Error" --> "LLMHandler._load_pytorch_model()"
```

**Selection Rules:**

1.  **Explicit MLX request** (`backend="mlx"`): Forced via environment variables like `ACESTEP_LM_BACKEND="mlx"` on macOS launchers [start_gradio_ui_macos.sh:75-75]().
2.  **CUDA with vLLM** (`backend="vllm"`):
    *   Checks for minimum free VRAM. If VRAM is below `VRAM_AUTO_OFFLOAD_THRESHOLD_GB` (20.0 GB), auto-offload is considered [acestep/gpu_config.py:36-36]().
    *   Pre-Volta CUDA GPUs (Compute Capability < 7) are identified to avoid vLLM defaults [acestep/gpu_config.py:136-139]().
3.  **Automatic Fallback**: The `init_service_wrapper` resolves the backend using `resolve_lm_backend(backend, gpu_config)` [acestep/ui/gradio/events/generation/service_init.py:110-110](). If the requested backend is unsupported for the detected `gpu_config.tier`, it falls back to a supported one [acestep/ui/gradio/events/generation/service_init.py:111-116]().

**Sources:** [acestep/ui/gradio/events/generation/service_init.py:92-117](), [acestep/gpu_config.py:136-139](), [acestep/gpu_config.py:36-36]()

### DiT Model Execution Path Selection

The DiT model execution is managed by `AceStepHandler`. While it primarily uses PyTorch, it can hot-swap to an MLX implementation on Apple Silicon via `MlxDitInitMixin`.

**Natural Language Space to Code Entity Space: DiT Selection**

```mermaid
graph TD
    "Initialization" -- "use_mlx_dit" --> "AceStepHandler.initialize_service()"
    "AceStepHandler.initialize_service()" -- "Platform_Check" --> "is_mps_platform()"
    "AceStepHandler.initialize_service()" -- "Compile_Check" --> "compile_model"
    
    "is_mps_platform()" -- "True" --> "AceStepHandler.MlxDitInitMixin"
    "AceStepHandler.MlxDitInitMixin" -- "Import_MLX" --> "acestep.models.mlx"
    
    "MLX_Success" --> "AceStepHandler.use_mlx_dit = True"
    "MLX_Fail" --> "AceStepHandler.use_mlx_dit = False"
```

**Selection Criteria:**
- `use_mlx_dit`: User-controlled flag passed to `initialize_service` [acestep/ui/gradio/events/generation/service_init.py:131-131]().
- `is_mps_platform()`: The canonical check used to apply Mac-specific overrides like `mlx` backend and disabling `torch.compile` [acestep/gpu_config.py:44-50]().

**Sources:** [acestep/ui/gradio/events/generation/service_init.py:78-88](), [acestep/gpu_config.py:44-50]()

---

## Platform Compatibility Matrix

### Language Model Backend Compatibility

| Platform | vllm | PyTorch | MLX | Default Backend |
|----------|------|---------|-----|----------------|
| CUDA (NVIDIA) | ✅ | ✅ | ❌ | `vllm` |
| ROCm (AMD) | ✅ | ✅ | ❌ | `vllm` |
| XPU (Intel) | ❌ | ✅ | ❌ | `pt` |
| MPS (Apple Silicon) | ❌ | ✅ | ✅ | `mlx` |
| CPU | ❌ | ✅ | ❌ | `pt` |

**Sources:** [acestep/gpu_config.py:41-41](), [acestep/gpu_config.py:61-108]()

---

## Backend-Specific Configuration

### nano-vllm Backend Configuration (CUDA/ROCm)

The `vllm` backend utilizes paged attention and CUDA graphs where supported.

**Key Parameters:**
- **VRAM Utilization**: Calibrated based on `LM_VRAM` estimates for 0.6B, 1.7B, and 4B models, including KV cache overhead [acestep/gpu_config.py:160-164]().
- **ROCm Support**: `is_rocm_available()` detects AMD hardware by checking `torch.version.hip` [acestep/gpu_config.py:91-108]().
- **Legacy GPU Handling**: `is_legacy_cuda_gpu()` identifies older hardware that should avoid certain vLLM optimizations [acestep/gpu_config.py:136-141]().

**Sources:** [acestep/gpu_config.py:160-164](), [acestep/gpu_config.py:91-108](), [acestep/gpu_config.py:136-141]()

### PyTorch Backend Configuration

The universal fallback backend (`pt`) uses standard `torch` operations.

**Configuration Details:**
- **Precision**: Supports `bfloat16` if `cuda_supports_bfloat16()` returns true (Compute Capability >= 8) [acestep/gpu_config.py:111-121]().
- **Quantization**: On CUDA, the UI selects `int8_weight_only` or `w8a8_dynamic` for pre-Ampere GPUs to maintain stability [acestep/ui/gradio/events/generation/service_init.py:21-46]().

**Sources:** [acestep/gpu_config.py:111-121](), [acestep/ui/gradio/events/generation/service_init.py:21-46]()

### MLX Backend Configuration (Apple Silicon)

Native acceleration for macOS users via the `mlx` library.

**Configuration Details:**
- **Native Implementation**: Uses `MLXDiTDecoder` and `MLXRotaryEmbedding` for performance [acestep/models/mlx/dit_model.py:62-80]().
- **Static Buffers**: RoPE tables are materialized via `materialize_static_buffers()` to ensure they are ready before inference [acestep/models/mlx/dit_model.py:86-92]().
- **Unified Memory**: `_get_effective_mps_memory_gb()` estimates available memory as 75% of system RAM or via `torch.mps.recommended_max_memory()` [acestep/core/generation/handler/memory_utils.py:67-77]().

**Sources:** [acestep/models/mlx/dit_model.py:62-92](), [acestep/core/generation/handler/memory_utils.py:67-77]()

---

## Memory Management & VRAM Guards

The `MemoryUtilsMixin` provides logic to prevent OOMs by dynamically scaling batch sizes and chunking VAE operations.

**VRAM Guard Logic:**
- **`_vram_guard_reduce_batch`**: Reduces `batch_size` based on `get_effective_free_vram_gb()`. It estimates `per_sample_gb` based on model type (e.g., XL models use 1.7x more activations) and duration [acestep/core/generation/handler/memory_utils.py:138-193]().
- **`_get_auto_decode_chunk_size`**: Adjusts VAE decoding chunks. On CUDA, it scales from 128 (low VRAM) to 512 (24GB+ VRAM). On MPS, it scales up to 1536 for 48GB+ devices [acestep/core/generation/handler/memory_utils.py:81-116]().
- **Offloading**: `_should_offload_wav_to_cpu()` decides whether to move decoded waveforms to CPU memory based on a 24GB VRAM threshold [acestep/core/generation/handler/memory_utils.py:118-136]().

**Sources:** [acestep/core/generation/handler/memory_utils.py:81-193](), [acestep/gpu_config.py:36-36]()

---

## Service Initialization Flow

The `init_service_wrapper` coordinates the setup of both DiT and LLM handlers, ensuring project paths and device settings are consistent.

```mermaid
sequenceDiagram
    participant UI as Gradio UI
    participant Wrap as init_service_wrapper
    participant DIT as AceStepHandler
    participant LLM as LLMHandler
    participant GPU as gpu_config.py

    UI->>Wrap: init_service_wrapper(params)
    Wrap->>GPU: get_global_gpu_config()
    Wrap->>GPU: resolve_lm_backend(backend, gpu_config)
    Wrap->>DIT: initialize_service(project_root, config_path, device, ...)
    Note over DIT: project_root is derived from __file__
    Wrap->>LLM: initialize(checkpoint_dir, lm_model_path, backend, device, ...)
    LLM-->>Wrap: lm_status, lm_success
    DIT-->>Wrap: status, enable
    Wrap-->>UI: status updates & UI limits
```

**Sources:** [acestep/ui/gradio/events/generation/service_init.py:55-163](), [acestep/ui/gradio/events/generation/service_init_test.py:19-79]()

---

# Page: Service Initialization

# Service Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [acestep/audio_utils.py](acestep/audio_utils.py)
- [acestep/audio_utils_test.py](acestep/audio_utils_test.py)
- [acestep/core/generation/handler/init_service.py](acestep/core/generation/handler/init_service.py)
- [acestep/core/generation/handler/init_service_catalog.py](acestep/core/generation/handler/init_service_catalog.py)
- [acestep/core/generation/handler/init_service_downloads.py](acestep/core/generation/handler/init_service_downloads.py)
- [acestep/core/generation/handler/init_service_loader.py](acestep/core/generation/handler/init_service_loader.py)
- [acestep/core/generation/handler/init_service_loader_components.py](acestep/core/generation/handler/init_service_loader_components.py)
- [acestep/core/generation/handler/init_service_memory_basic.py](acestep/core/generation/handler/init_service_memory_basic.py)
- [acestep/core/generation/handler/init_service_memory_transfer.py](acestep/core/generation/handler/init_service_memory_transfer.py)
- [acestep/core/generation/handler/init_service_offload_context.py](acestep/core/generation/handler/init_service_offload_context.py)
- [acestep/core/generation/handler/init_service_orchestrator.py](acestep/core/generation/handler/init_service_orchestrator.py)
- [acestep/core/generation/handler/init_service_setup.py](acestep/core/generation/handler/init_service_setup.py)
- [acestep/core/generation/handler/init_service_test.py](acestep/core/generation/handler/init_service_test.py)
- [acestep/launcher_compat.py](acestep/launcher_compat.py)
- [acestep/model_downloader.py](acestep/model_downloader.py)
- [acestep/model_downloader_test.py](acestep/model_downloader_test.py)
- [acestep/ui/gradio/interfaces/generation_service_config.py](acestep/ui/gradio/interfaces/generation_service_config.py)
- [acestep/ui/gradio/interfaces/generation_service_config_rows.py](acestep/ui/gradio/interfaces/generation_service_config_rows.py)
- [cli.py](cli.py)
- [docs/en/ALT_VAE.md](docs/en/ALT_VAE.md)
- [docs/en/CLI.md](docs/en/CLI.md)

</details>



Service initialization is the process of loading model checkpoints, configuring runtime backends, and preparing the ACE-Step system for music generation. This includes device resolution, model loading, memory management, and platform-specific optimizations. Initialization is orchestrated through the `initialize_service` method on `AceStepHandler` and follows a decomposed mixin architecture for modularity and testability.

For information about the handler's generation operations after initialization, see [AceStepHandler - DiT Operations](3.2). For LLM initialization, see [LLMHandler - Language Model](3.3).

---

## Initialization Entry Point

The `initialize_service` method is the primary entry point for preparing the system. It accepts configuration parameters and returns a status message indicating success or failure.

### Method Signature

```python
def initialize_service(
    self,
    project_root: str,
    config_path: str,
    device: str = "auto",
    use_flash_attention: bool = False,
    compile_model: bool = False,
    offload_to_cpu: bool = False,
    offload_dit_to_cpu: bool = False,
    quantization: Optional[str] = None,
    prefer_source: Optional[str] = None,
    use_mlx_dit: bool = True,
    vae_checkpoint: Optional[str] = None,
) -> Tuple[str, bool]
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `project_root` | `str` | Base directory containing the `checkpoints/` folder |
| `config_path` | `str` | Model variant name (e.g., `"acestep-v15-turbo"`, `"acestep-v15-base"`) |
| `device` | `str` | Target device: `"auto"`, `"cuda"`, `"mps"`, `"xpu"`, or `"cpu"` |
| `use_flash_attention` | `bool` | Enable FlashAttention 2 on compatible CUDA devices (sm_80+) |
| `compile_model` | `bool` | Enable `torch.compile` for DiT/VAE (CUDA only, redirected to `mx.compile` on MPS) |
| `offload_to_cpu` | `bool` | Offload VAE to CPU when not in use to save VRAM |
| `offload_dit_to_cpu` | `bool` | Offload DiT decoder to CPU when not in use (extreme low-VRAM mode) |
| `quantization` | `Optional[str]` | Quantization method: `"int8_weight_only"`, `"fp8_weight_only"`, or `"w8a8_dynamic"` |
| `prefer_source` | `Optional[str]` | Download source preference: `"hf"` (Hugging Face) or `"ms"` (ModelScope) |
| `use_mlx_dit` | `bool` | Enable native MLX acceleration for DiT on Apple Silicon |
| `vae_checkpoint` | `Optional[str]` | Explicit VAE variant selection (e.g., `"scragvae"`) |

**Returns:**
- `Tuple[str, bool]`: Status message and success flag

**State Mutations:**

The method populates handler attributes with loaded models and configuration:

```python
self.model          # DiT decoder model (transformers AutoModel)
self.vae            # VAE audio codec (AutoencoderOobleck)
self.text_encoder   # Text embedding model (Qwen3-Embedding-0.6B)
self.text_tokenizer # Text tokenizer
self.config         # DiT model configuration
self.device         # Resolved device string (e.g. "cuda:0")
self.dtype          # Model precision (float32, float16, bfloat16)
self.compiled       # Compilation status
self.quantization   # Active quantization method
self.mlx_decoder    # MLX DiT backend (macOS only)
self.mlx_vae        # MLX VAE backend (macOS only)
```

**Sources:** [acestep/core/generation/handler/init_service_orchestrator.py:48-61](), [acestep/core/generation/handler/init_service_orchestrator.py:145-151](), [acestep/core/generation/handler/init_service_test.py:52-75]()

---

## Mixin Architecture

Service initialization logic is decomposed into focused mixins, each handling a specific aspect of the initialization workflow. This design improves testability, readability, and separation of concerns.

### Code Entity Relationship Diagram

```mermaid
graph TB
    subgraph "Natural Language Space"
        Facade["Service Initialization Facade"]
        Orch["Initialization Orchestrator"]
        Res["Resource Loader"]
    end

    subgraph "Code Entity Space"
        InitServiceMixin["InitServiceMixin<br/>(acestep/core/generation/handler/init_service.py)"]
        
        Catalog["InitServiceCatalogMixin<br/>(init_service_catalog.py)"]
        Setup["InitServiceSetupMixin<br/>(init_service_setup.py)"]
        Downloads["InitServiceDownloadsMixin<br/>(init_service_downloads.py)"]
        Loader["InitServiceLoaderMixin<br/>(init_service_loader.py)"]
        Orchestrator["InitServiceOrchestratorMixin<br/>(init_service_orchestrator.py)"]
        MemBasic["InitServiceMemoryBasicMixin<br/>(init_service_memory_basic.py)"]
        MemTransfer["InitServiceMemoryTransferMixin<br/>(init_service_memory_transfer.py)"]
        OffloadCtx["InitServiceOffloadContextMixin<br/>(init_service_offload_context.py)"]
    end
    
    Facade --- InitServiceMixin
    Orch --- Orchestrator
    Res --- Loader

    InitServiceMixin --> Catalog
    InitServiceMixin --> Setup
    InitServiceMixin --> Downloads
    InitServiceMixin --> Loader
    InitServiceMixin --> Orchestrator
    InitServiceMixin --> MemBasic
    InitServiceMixin --> MemTransfer
    InitServiceMixin --> OffloadCtx
```

### Mixin Responsibilities

| Mixin | Purpose | Key Methods |
|-------|---------|-------------|
| `InitServiceCatalogMixin` | Checkpoint enumeration, backend capability detection | `get_available_checkpoints()`, `is_flash_attention_available()`, `is_turbo_model()` |
| `InitServiceSetupMixin` | Device resolution, runtime constraint application | `_resolve_initialize_device()`, `_configure_initialize_runtime()`, `_initialize_mlx_backends()` |
| `InitServiceDownloadsMixin` | Model precheck and auto-download orchestration | `_ensure_models_present()`, `_sync_model_code_if_needed()` |
| `InitServiceLoaderMixin` | Model checkpoint loading, attention/quantization setup | `_load_main_model_from_checkpoint()`, `_load_vae_model()`, `_load_text_encoder_and_tokenizer()` |
| `InitServiceOrchestratorMixin` | Top-level initialization workflow, exception handling | `initialize_service()` |
| `InitServiceMemoryBasicMixin` | Device/dtype utilities, tensor inspection | `_is_on_target_device()`, `_is_quantized_tensor()`, `_get_vae_dtype()` |
| `InitServiceMemoryTransferMixin` | Recursive parameter migration across devices | `_move_module_recursive()`, `_move_quantized_param()` |
| `InitServiceOffloadContextMixin` | Context managers for temporary model offloading | `_temporary_offload_context()`, `_vae_decode_context()` |

**Sources:** [acestep/core/generation/handler/init_service.py:13-23](), [acestep/core/generation/handler/init_service_orchestrator.py:45-46](), [acestep/core/generation/handler/init_service_catalog.py:10-11]()

---

## Device Resolution and Fallback

Device selection follows a priority-based mechanism when the requested backend is unavailable. The `_resolve_initialize_device` method (inherited from `InitServiceSetupMixin`) implements this logic.

### Device Selection Logic

```mermaid
graph TD
    subgraph "System Capabilities"
        CudaAvail["is_cuda_available()"]
        MpsAvail["is_mps_available()"]
        XpuAvail["is_xpu_available()"]
    end

    subgraph "Logic Flow"
        Start["initialize_service(device=...)"] --> Resolve["_resolve_initialize_device()"]
        Resolve --> CheckAuto{"device == 'auto'?"}
        
        CheckAuto -->|Yes| Priority["Check Priority:<br/>1. CUDA<br/>2. MPS<br/>3. XPU<br/>4. CPU"]
        CheckAuto -->|No| Specific["Check Specific Availability"]
        
        Priority --> Final["Set self.device"]
        Specific --> Final
    end

    CudaAvail -.-> Priority
    MpsAvail -.-> Priority
    XpuAvail -.-> Priority
```

### Platform-Specific Constraints

| Device | Constraints | Dtype Selection | Attention Options |
|--------|-------------|-----------------|-------------------|
| CUDA | Requires `torch.cuda.is_available()` | `bfloat16` (Ampere+), `float16` (pre-Ampere) | `flash_attn` (sm_80+), `sdpa`, `eager` |
| CUDA (ROCm) | Requires ROCm environment | `float32` (default), override with `ACESTEP_ROCM_DTYPE` | `sdpa`, `eager` |
| MPS | macOS with Apple Silicon | `float32` | `sdpa`, `eager` |
| XPU | Intel Arc/Iris Xe | `bfloat16` | `sdpa`, `eager` |
| CPU | Universal fallback | `float32` | `eager` |

**ROCm-Specific Dtype Resolution:**
ROCm defaults to `float32` to avoid segfaults on GPUs with incomplete `bfloat16` kernel support (e.g. AMD iGPUs). This is controlled by the `ACESTEP_ROCM_DTYPE` environment variable [acestep/core/generation/handler/init_service_orchestrator.py:25-42]().

**Sources:** [acestep/core/generation/handler/init_service_orchestrator.py:74-101](), [acestep/core/generation/handler/init_service_catalog.py:48-67](), [acestep/gpu_config.py:69-70]()

---

## Initialization Workflow

The initialization process follows a structured sequence of validation, loading, and configuration steps.

### Initialization Sequence

1.  **Device Resolution**: Resolves `"auto"` to a concrete backend and determines the appropriate `torch.dtype` [acestep/core/generation/handler/init_service_orchestrator.py:74-101]().
2.  **Quantization Validation**: Checks if `torchao` is available when quantization is requested [acestep/core/generation/handler/init_service_orchestrator.py:103-116]().
3.  **Model Precheck and Download**: Verifies presence of main model (VAE, text encoder) and the specific DiT checkpoint via `_ensure_models_present` [acestep/core/generation/handler/init_service_orchestrator.py:138-151]().
4.  **Code Synchronization**: Syncs model-side Python files from the library source to the checkpoint directory to ensure architecture compatibility [acestep/core/generation/handler/init_service_orchestrator.py:153]().
5.  **Model Loading**:
    *   **DiT Decoder**: Loaded via `AutoModel.from_pretrained`. Attention mechanism is selected based on hardware (e.g., `flash_attention_2` for Ampere+ CUDA) [acestep/core/generation/handler/init_service_loader.py:125-162]().
    *   **VAE**: Loaded from `oobleck.safetensors`. Offloaded to CPU if `offload_to_cpu` is active [acestep/core/generation/handler/init_service_loader_components.py:19-66]().
    *   **Text Encoder**: Loaded from `Qwen3-Embedding-0.6B` [acestep/core/generation/handler/init_service_loader_components.py:68-102]().
6.  **MLX Backend Initialization**: On macOS, initializes native MLX versions of DiT and VAE for acceleration [acestep/core/generation/handler/init_service_orchestrator.py:174-178]().

**Sources:** [acestep/core/generation/handler/init_service_orchestrator.py:67-188](), [acestep/core/generation/handler/init_service_loader.py:115-123]()

---

## Model Synchronization and Download

The `model_downloader` module ensures that the local environment has the necessary weights and that the model architecture code matches the current version of the library.

### Model Code Sync

Because DiT models are loaded with `trust_remote_code=True`, ACE-Step synchronizes the `.py` files in the checkpoint directory with the library's `acestep/models/` source. This prevents "stale code" errors when the library is updated but the downloaded checkpoint contains older architecture files.

| Function | Role |
|----------|------|
| `_check_code_mismatch` | Compares SHA-256 hashes of `.py` files between source and checkpoint [acestep/model_downloader.py:60-93](). |
| `_sync_model_code_files` | Copies authoritative source code into the checkpoint folder [acestep/model_downloader.py:96-133](). |

### Smart Download

The `_smart_download` function detects the network environment (e.g. via `_can_access_google`) and chooses between HuggingFace Hub and ModelScope (optimized for users in China) [acestep/model_downloader.py:140-160](), [acestep/model_downloader.py:214-220]().

**Sources:** [acestep/model_downloader.py:25-43](), [acestep/model_downloader.py:96-133](), [acestep/model_downloader.py:140-160]()

---

## Usage Examples

### CLI Initialization
The CLI wizard (`cli.py`) interacts with the initialization service by resolving the project root and checkpoint directories before calling the handler.

```python
# From cli.py
from acestep.handler import AceStepHandler
from acestep.model_downloader import get_checkpoints_dir

handler = AceStepHandler()
checkpoint_dir = get_checkpoints_dir() # Resolves ACESTEP_CHECKPOINTS_DIR env var
handler.initialize_service(
    project_root=os.getcwd(),
    config_path="acestep-v15-turbo",
    device="cuda"
)
```

**Sources:** [cli.py:65-70](), [cli.py:93-102](), [acestep/core/generation/handler/init_service_orchestrator.py:48-60]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [acestep/ui/gradio/api/api_routes.py](acestep/ui/gradio/api/api_routes.py)
- [acestep/ui/gradio/events/generation/mode_ui.py](acestep/ui/gradio/events/generation/mode_ui.py)
- [acestep/ui/gradio/events/generation/mode_ui_test.py](acestep/ui/gradio/events/generation/mode_ui_test.py)
- [acestep/ui/gradio/events/results/batch_management_background.py](acestep/ui/gradio/events/results/batch_management_background.py)
- [acestep/ui/gradio/events/results/batch_management_background_test.py](acestep/ui/gradio/events/results/batch_management_background_test.py)
- [acestep/ui/gradio/events/results/batch_management_helpers.py](acestep/ui/gradio/events/results/batch_management_helpers.py)
- [acestep/ui/gradio/events/results/batch_management_helpers_test.py](acestep/ui/gradio/events/results/batch_management_helpers_test.py)
- [acestep/ui/gradio/events/results/batch_management_test.py](acestep/ui/gradio/events/results/batch_management_test.py)
- [acestep/ui/gradio/events/results/batch_management_wrapper.py](acestep/ui/gradio/events/results/batch_management_wrapper.py)
- [acestep/ui/gradio/events/results/batch_queue.py](acestep/ui/gradio/events/results/batch_queue.py)
- [acestep/ui/gradio/events/results/generation_progress.py](acestep/ui/gradio/events/results/generation_progress.py)
- [acestep/ui/gradio/events/results/generation_task_type.py](acestep/ui/gradio/events/results/generation_task_type.py)
- [acestep/ui/gradio/events/results/generation_task_type_test.py](acestep/ui/gradio/events/results/generation_task_type_test.py)
- [acestep/ui/gradio/events/wiring/generation_batch_navigation_wiring.py](acestep/ui/gradio/events/wiring/generation_batch_navigation_wiring.py)
- [acestep/ui/gradio/events/wiring/generation_run_wiring.py](acestep/ui/gradio/events/wiring/generation_run_wiring.py)
- [acestep/ui/gradio/events/wiring/results_display_wiring.py](acestep/ui/gradio/events/wiring/results_display_wiring.py)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/en/API.md](docs/en/API.md)
- [docs/en/GRADIO_GUIDE.md](docs/en/GRADIO_GUIDE.md)
- [docs/en/INFERENCE.md](docs/en/INFERENCE.md)
- [docs/en/INSTALL.md](docs/en/INSTALL.md)
- [docs/en/UI_SUPPORT.md](docs/en/UI_SUPPORT.md)
- [docs/en/ace_step_musicians_guide.md](docs/en/ace_step_musicians_guide.md)
- [docs/ja/API.md](docs/ja/API.md)
- [docs/ja/GRADIO_GUIDE.md](docs/ja/GRADIO_GUIDE.md)
- [docs/ja/INFERENCE.md](docs/ja/INFERENCE.md)
- [docs/ja/INSTALL.md](docs/ja/INSTALL.md)
- [docs/zh/API.md](docs/zh/API.md)
- [docs/zh/GRADIO_GUIDE.md](docs/zh/GRADIO_GUIDE.md)
- [docs/zh/INFERENCE.md](docs/zh/INFERENCE.md)
- [docs/zh/INSTALL.md](docs/zh/INSTALL.md)
- [start_api_server_rocm.bat](start_api_server_rocm.bat)

</details>



## Purpose and Scope

This page provides an overview of the user-facing interfaces in ACE-Step v1.5: the Gradio Web UI, the REST API Server, and the CLI tools. It explains how these interfaces interact with the core system components, their authentication mechanisms, and common deployment patterns.

For detailed information about specific interface components:
- [Gradio Web UI](#4.1) — Comprehensive guide to the Gradio web interface, its features, and usage patterns.
- [REST API Server](#4.2) — Guide to the FastAPI-based REST API server, its architecture, and integration capabilities.
- [OpenRouter API](#4.3) — Document the OpenAI Chat Completions-compatible OpenRouter API server, its endpoints, authentication, and usage for programmatic music generation.
- [CLI Wizard](#4.4) — Document the interactive CLI wizard (`cli.py`) for task selection, model configuration, and generation without the web UI.
- [Streamlit UI & Studio HTML](#4.5) — Document the alternative Streamlit-based ACE Studio UI and the experimental HTML Studio interface for DAW-like music generation workflows.

For information about the core handlers these interfaces invoke:
- DiT model operations: see [AceStepHandler - DiT Operations](#3.2)
- Language model operations: see [LLMHandler - Language Model](#3.3)
- Generation pipeline: see [Generation Pipeline](#3.4)

---

## Interface Overview

ACE-Step v1.5 provides multiple distinct interfaces for music generation, each optimized for different use cases:

| Interface | Primary Use Case | Port | Entry Point |
|-----------|------------------|------|----------------|
| **Gradio Web UI** | Interactive experimentation, dataset management, LoRA training | 7860 | `acestep/acestep_v15_pipeline.py` |
| **REST API Server** | Programmatic access, service integration, batch processing | 8001 | `acestep/api_server.py` |
| **CLI Wizard** | Task selection, model configuration, generation without UI | N/A | `cli.py` (Interactive) |

All interfaces interact with the same core handler classes:
- **`AceStepHandler`**: Orchestrates DiT model operations and diffusion process [acestep/handler.py:32-32]().
- **`LLMHandler`**: Manages Language Model operations for metadata and thinking mode [acestep/llm_inference.py:28-28]().

Sources: [docs/en/INSTALL.md:57-79](), [docs/en/GRADIO_GUIDE.md:37-47]()

---

## System Architecture

```mermaid
graph TB
    subgraph "User Interfaces Layer"
        GradioUI["Gradio Web UI<br/>acestep_v15_pipeline.py<br/>Port 7860"]
        RestAPI["REST API Server<br/>api_server.py<br/>Port 8001"]
        CLIWizard["CLI Wizard<br/>cli.py"]
    end
    
    subgraph "Interface Logic & State"
        GradioEvents["Gradio Event Handlers<br/>acestep/ui/gradio/events/"]
        BatchMgmt["batch_management_wrapper.py<br/>batch_queue.py"]
        APIRoutes["FastAPI APIRouter<br/>acestep/ui/gradio/api/api_routes.py"]
    end
    
    subgraph "Core Handler Layer"
        AceHandler["AceStepHandler<br/>handler.py<br/>DiT Operations"]
        LLMHandler["LLMHandler<br/>llm_inference.py<br/>LM Operations"]
    end
    
    subgraph "Authentication"
        APIKey["API Key<br/>ACESTEP_API_KEY<br/>ai_token / Authorization"]
    end
    
    subgraph "Shared Infrastructure"
        GPUConfig["GPU Configuration<br/>gpu_config.py<br/>Tier Detection"]
        ModelDL["Model Downloader<br/>model_downloader.py"]
    end
    
    GradioUI --> GradioEvents
    GradioEvents --> BatchMgmt
    BatchMgmt --> AceHandler
    BatchMgmt --> LLMHandler
    
    RestAPI --> AceHandler
    RestAPI --> LLMHandler
    RestAPI --> APIKey
    RestAPI --> APIRoutes
    
    CLIWizard --> AceHandler
    CLIWizard --> LLMHandler
    
    AceHandler --> GPUConfig
    LLMHandler --> GPUConfig
    
    style GradioUI stroke-dasharray: 5 5
    style RestAPI stroke-dasharray: 5 5
    style CLIWizard stroke-dasharray: 5 5
```

**Diagram: User Interface Architecture**

Sources: [acestep/ui/gradio/api/api_routes.py:1-4](), [docs/en/API.md:63-71](), [acestep/ui/gradio/events/results/batch_management_wrapper.py:25-68]()

---

## Interface Comparison

### Gradio Web UI
The primary interactive interface for ACE-Step. It is organized into sections: Settings, Generation, Results, and Training [docs/en/GRADIO_GUIDE.md:39-47]().

**Key Features:**
- **Generation Modes**: Supports Simple, Custom, Remix (Cover), and Repaint. Base models additionally support Extract, Lego, and Complete [acestep/ui/gradio/events/generation/mode_ui.py:16-27]().
- **Batch Management**: Includes a batch queue system for navigating between multiple generated songs and an "AutoGen" feature for background generation [acestep/ui/gradio/events/results/batch_queue.py:14-28]().
- **Adaptive Defaults**: Automatically configures LM backend and offloading based on the detected GPU VRAM tier [docs/en/GRADIO_GUIDE.md:68-69]().
- **Internationalization**: Support for `en`, `zh`, `he`, and `ja` UI languages via the `t()` function [acestep/ui/gradio/i18n.py]().

Sources: [docs/en/GRADIO_GUIDE.md:1-102](), [acestep/ui/gradio/events/results/batch_management_wrapper.py:69-128]()

### REST API Server
A FastAPI-based server providing asynchronous music generation capabilities [docs/en/API.md:7-12]().

**Key Features:**
- **Asynchronous Workflow**: Tasks are submitted via `/release_task` to receive a `task_id`, then polled via `/query_result` [docs/en/API.md:9-12]().
- **Flexible Parameters**: Supports both `snake_case` and `camelCase` naming conventions for request parameters [docs/en/API.md:121-127]().
- **Authentication**: Supports `ai_token` in the request body or `Authorization: Bearer` header [docs/en/API.md:38-60]().

Sources: [docs/en/API.md:1-110](), [acestep/ui/gradio/api/api_routes.py:1-4]()

---

## Data Flow: Natural Language to Code Entity

```mermaid
graph LR
    subgraph "Input Space"
        UserDesc["'Song Description'<br/>Simple Mode Input"]
        UserLyrics["'Lyrics Input'<br/>Custom Mode Input"]
    end

    subgraph "Interface Logic"
        GenProgress["generate_with_progress()<br/>results/generation_progress.py"]
        BatchWrapper["generate_with_batch_management()<br/>results/batch_management_wrapper.py"]
    end

    subgraph "LLM Logic (The Songwriter)"
        CreateSample["create_sample()<br/>acestep/inference.py"]
        LLMGen["LLMHandler.generate()<br/>acestep/llm_inference.py"]
    end

    subgraph "DiT Logic (The Engineer)"
        GenMusic["generate_music()<br/>acestep/inference.py"]
        AceStep["AceStepHandler.generate_music()<br/>acestep/handler.py"]
    end

    subgraph "Output Space"
        FinalAudio["Audio File<br/>.mp3 / .flac / .wav"]
    end

    UserDesc --> CreateSample
    CreateSample --> LLMGen
    LLMGen --> BatchWrapper
    UserLyrics --> BatchWrapper
    BatchWrapper --> GenProgress
    GenProgress --> GenMusic
    GenMusic --> AceStep
    AceStep --> FinalAudio
```

**Diagram: Generation Data Flow from Interface to Audio**

Sources: [acestep/ui/gradio/events/results/generation_progress.py:42-78](), [acestep/ui/gradio/events/results/batch_management_wrapper.py:25-68](), [docs/en/INFERENCE.md:81-130]()

---

## Authentication Systems

### REST API Authentication
The API server uses an optional key configured via `ACESTEP_API_KEY` [docs/en/API.md:67-67](). Authentication is verified by checking for a valid `ai_token` or `Authorization` header [docs/en/API.md:34-60]().

### Gradio Authentication
Gradio supports basic authentication via `--auth-username` and `--auth-password` command-line arguments to protect the web interface [docs/en/INSTALL.md:251-251]().

Sources: [docs/en/API.md:34-60](), [docs/en/INSTALL.md:247-257]()

---

## Queue and Concurrency Management

### Batch Queue
The Gradio UI manages an in-memory `batch_queue` dictionary that stores generation results, parameters, and metadata for navigation [acestep/ui/gradio/events/results/batch_queue.py:14-28](). To prevent memory exhaustion, large tensors from older generations are automatically offloaded to CPU or deleted [acestep/ui/gradio/events/results/batch_queue.py:49-66]().

### REST API Task Status
The API server tracks task lifecycle through integer status codes:
- `0`: queued/running
- `1`: succeeded
- `2`: failed

Sources: [acestep/ui/gradio/events/results/batch_queue.py:1-82](), [docs/en/API.md:99-108]()

---

# Page: Gradio Web UI

# Gradio Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/ui/gradio/events/generation/mode_ui.py](acestep/ui/gradio/events/generation/mode_ui.py)
- [acestep/ui/gradio/events/generation/mode_ui_test.py](acestep/ui/gradio/events/generation/mode_ui_test.py)
- [acestep/ui/gradio/events/results/batch_management_background.py](acestep/ui/gradio/events/results/batch_management_background.py)
- [acestep/ui/gradio/events/results/batch_management_background_test.py](acestep/ui/gradio/events/results/batch_management_background_test.py)
- [acestep/ui/gradio/events/results/batch_management_helpers.py](acestep/ui/gradio/events/results/batch_management_helpers.py)
- [acestep/ui/gradio/events/results/batch_management_helpers_test.py](acestep/ui/gradio/events/results/batch_management_helpers_test.py)
- [acestep/ui/gradio/events/results/batch_management_test.py](acestep/ui/gradio/events/results/batch_management_test.py)
- [acestep/ui/gradio/events/results/batch_management_wrapper.py](acestep/ui/gradio/events/results/batch_management_wrapper.py)
- [acestep/ui/gradio/events/results/batch_queue.py](acestep/ui/gradio/events/results/batch_queue.py)
- [acestep/ui/gradio/events/results/generation_progress.py](acestep/ui/gradio/events/results/generation_progress.py)
- [acestep/ui/gradio/events/results/generation_task_type.py](acestep/ui/gradio/events/results/generation_task_type.py)
- [acestep/ui/gradio/events/results/generation_task_type_test.py](acestep/ui/gradio/events/results/generation_task_type_test.py)
- [acestep/ui/gradio/events/wiring/generation_batch_navigation_wiring.py](acestep/ui/gradio/events/wiring/generation_batch_navigation_wiring.py)
- [acestep/ui/gradio/events/wiring/generation_run_wiring.py](acestep/ui/gradio/events/wiring/generation_run_wiring.py)
- [acestep/ui/gradio/events/wiring/results_display_wiring.py](acestep/ui/gradio/events/wiring/results_display_wiring.py)
- [acestep/ui/gradio/interfaces/__init__.py](acestep/ui/gradio/interfaces/__init__.py)
- [acestep/ui/gradio/interfaces/user_preferences.js](acestep/ui/gradio/interfaces/user_preferences.js)
- [acestep/ui/gradio/interfaces/user_preferences.py](acestep/ui/gradio/interfaces/user_preferences.py)
- [acestep/ui/gradio/interfaces/user_preferences_test.py](acestep/ui/gradio/interfaces/user_preferences_test.py)
- [docs/en/API.md](docs/en/API.md)
- [docs/en/GRADIO_GUIDE.md](docs/en/GRADIO_GUIDE.md)
- [docs/en/INFERENCE.md](docs/en/INFERENCE.md)
- [docs/en/ace_step_musicians_guide.md](docs/en/ace_step_musicians_guide.md)
- [docs/ja/API.md](docs/ja/API.md)
- [docs/ja/GRADIO_GUIDE.md](docs/ja/GRADIO_GUIDE.md)
- [docs/ja/INFERENCE.md](docs/ja/INFERENCE.md)
- [docs/zh/API.md](docs/zh/API.md)
- [docs/zh/GRADIO_GUIDE.md](docs/zh/GRADIO_GUIDE.md)
- [docs/zh/INFERENCE.md](docs/zh/INFERENCE.md)

</details>



The Gradio Web UI is the primary web-based interface for ACE-Step 1.5, providing an interactive environment for music generation, LoRA training, and dataset management. It runs on `localhost:7860` by default and serves as the main user-facing entry point to the system.

This page provides an overview of the Gradio UI architecture, initialization process, and core components. For detailed information about specific subsystems, see:
- UI layout and component organization: [UI Structure & Sections](#4.1.1)
- Event registration and handler wiring: [Event Handling System](#4.1.2)
- Batch queue and navigation: [Results Management & Batch Navigation](#4.1.3)
- Generation parameter inputs: [Generation Interface](#4.1.4)
- Multi-language support: [Internationalization](#4.1.5)

For the REST API server (an alternative interface), see [REST API Server](#4.2).

---

## System Architecture

The Gradio UI operates as a presentation layer that delegates business logic to backend handlers. It is organized into several major UI sections mapping to functional areas, connected through an event wiring system.

### High-Level Component Diagram

```mermaid
graph TB
    subgraph "Gradio UI Layer [acestep/ui/gradio/interfaces/]"
        CreateDemo["create_gradio_interface()"]
        
        subgraph "UI Sections"
            GenSection["create_generation_tab_section()"]
            ResSection["create_results_section()"]
            TrainSection["create_training_section()"]
            DatasetSection["create_dataset_section()"]
            SettingsSection["create_advanced_settings_section()"]
        end
        
        EventSetup["setup_event_handlers()"]
    end
    
    subgraph "Backend Handlers [acestep/]"
        DiTHandler["AceStepHandler"]
        LLMHandler["LLMHandler"]
        DatasetHandler["DatasetHandler"]
    end
    
    subgraph "Event Wiring [acestep/ui/gradio/events/]"
        WiringContext["GenerationWiringContext"]
        GenHandlers["generation_handlers.py"]
        ResHandlers["results_handlers.py"]
        TrainHandlers["training_handlers.py"]
    end
    
    CreateDemo --> GenSection
    CreateDemo --> ResSection
    CreateDemo --> TrainSection
    CreateDemo --> DatasetSection
    CreateDemo --> SettingsSection
    CreateDemo --> EventSetup
    
    EventSetup --> WiringContext
    WiringContext --> GenHandlers
    WiringContext --> ResHandlers
    WiringContext --> TrainHandlers
    
    GenHandlers --> DiTHandler
    GenHandlers --> LLMHandler
    TrainHandlers --> DatasetHandler
```

**Sources:** [acestep/ui/gradio/interfaces/__init__.py:24-42](), [acestep/ui/gradio/interfaces/__init__.py:44-58]()

---

## User Preferences & Persistence

The Gradio UI includes a robust preference persistence system that saves user settings (such as audio format, normalization, and LM parameters) to the browser's `localStorage`. This ensures that settings remain consistent across page refreshes without server-side database requirements.

### Preference Sync Logic

```mermaid
sequenceDiagram
    participant Browser as "Browser LocalStorage"
    participant JS as "user_preferences.js"
    participant Gradio as "Gradio Blocks (Frontend)"
    participant Python as "user_preferences.py (Backend)"

    Note over Gradio, Python: On Page Load
    Gradio->>JS: Trigger demo.load()
    JS->>Browser: Read "acestep.ui.user_preferences"
    Browser-->>JS: JSON Prefs (Version 1)
    JS-->>Gradio: Array of values (or null)
    Gradio->>Python: wire_preference_restore()
    Python-->>Gradio: gr.update() for each component
    
    Note over Gradio, JS: On User Change
    Gradio->>JS: DOM Mutation observed
    JS->>JS: Debounce (250ms)
    JS->>Browser: Write updated JSON
```

**Sources:** [acestep/ui/gradio/interfaces/user_preferences.py:1-12](), [acestep/ui/gradio/interfaces/user_preferences.py:34-37](), [acestep/ui/gradio/interfaces/user_preferences.py:113-164]()

### Persisted Keys
The system tracks critical parameters defined in `PREF_KEYS`:
- **Audio Output**: `audio_format`, `mp3_bitrate`, `mp3_sample_rate`.
- **Post-Processing**: `enable_normalization`, `normalization_db`, `fade_in_duration`, `fade_out_duration`.
- **Model Tuning**: `latent_shift`, `latent_rescale`, `lm_batch_chunk_size`.

**Sources:** [acestep/ui/gradio/interfaces/user_preferences.py:28-40](), [acestep/ui/gradio/interfaces/user_preferences.py:44-56]()

---

## UI Sections and Component Mapping

The Gradio UI organizes components into section dictionaries. This structure enables event handlers to access components by semantic name.

### Component Sections

| Section | Purpose | Key Components |
|---------|---------|----------------|
| **Generation** | Music generation inputs | `generation_mode`, `caption`, `lyrics`, `bpm`, `keyscale`, `think_checkbox`, `src_audio`, `reference_audio` |
| **Results** | Audio outputs and batch management | `generated_audio_1..8`, `batch_queue`, `current_batch_index`, `prev_batch_btn`, `next_batch_btn` |
| **Training** | LoRA training controls | `train_btn`, `stop_train_btn`, `training_progress`, `preprocess_btn` |
| **Settings** | Service and model configuration | `init_llm_checkbox`, `offload_to_cpu_checkbox`, `quantization_checkbox`, `compile_model_checkbox` |

**Sources:** [acestep/ui/gradio/interfaces/__init__.py:5-22](), [docs/en/GRADIO_GUIDE.md:37-47](), [acestep/ui/gradio/events/wiring/generation_run_wiring.py:63-140]()

---

## Adaptive Service Configuration

The UI dynamically adjusts its defaults and limits based on the detected hardware. The initialization process determines `max_duration` and `max_batch_size` based on the GPU VRAM tier.

- **Tier-Aware Defaults**: Options like `offload_to_cpu` and `quantization` are automatically enabled for GPUs with less than 20GB VRAM. [docs/en/GRADIO_GUIDE.md:71-80]()
- **LM Restrictions**: On GPUs with less than 8GB VRAM, the `vllm` backend is restricted in favor of `pt` (PyTorch) to save memory. [docs/en/GRADIO_GUIDE.md:65-66]()
- **Dynamic Sliders**: After model initialization, the UI sliders for duration and batch size are updated to reflect the specific hardware limits of the loaded configuration. [docs/en/GRADIO_GUIDE.md:93-101]()

**Sources:** [docs/en/GRADIO_GUIDE.md:50-102]()

---

## Generation Modes

The UI provides different workflows based on the selected `mode`. Turbo models support a subset of these, while Base models support the full suite including multi-track operations. The `compute_mode_ui_updates` function orchestrates the visibility and interactivity of 51 different UI elements during mode switches.

### Generation Workflow Mapping

```mermaid
graph LR
    subgraph "UI Selection [mode_ui.py]"
        ModeRadio["Generation Mode Radio"]
        ModeRadio -- "Simple" --> SimpleTask["task_type: text2music"]
        ModeRadio -- "Custom" --> CustomTask["task_type: text2music"]
        ModeRadio -- "Remix" --> RemixTask["task_type: cover"]
        ModeRadio -- "Repaint" --> RepaintTask["task_type: repaint"]
    end

    subgraph "Inference Pipeline [generation_progress.py]"
        SimpleTask --> GenProgress["generate_with_progress()"]
        CustomTask --> GenProgress
        RemixTask --> GenProgress
        RepaintTask --> GenProgress
    end

    GenProgress --> AceStepHandler["AceStepHandler.generate()"]
```

**Sources:** [acestep/ui/gradio/events/generation/mode_ui.py:16-18](), [acestep/ui/gradio/events/generation/mode_ui_test.py:27-36](), [acestep/ui/gradio/events/results/generation_progress.py:122-137]()

### Mode Definitions

| Mode | Internal Task Type | Description |
|------|-----------|-------------|
| **Simple** | `text2music` | Natural language prompt to full song via LM planning. [docs/en/GRADIO_GUIDE.md:108-127]() |
| **Custom** | `text2music` | Manual control over caption, lyrics, and metadata. [docs/en/GRADIO_GUIDE.md:129-141]() |
| **Remix** | `cover` | Style transfer using source audio and target caption. [docs/en/GRADIO_GUIDE.md:142-155]() |
| **Repaint** | `repaint` | Selective editing of a specific time range in audio. [docs/en/GRADIO_GUIDE.md:156-168]() |
| **Extract** | `extract` | (Base Only) Isolate specific instruments from a mix. [docs/en/GRADIO_GUIDE.md:169-178]() |
| **Lego** | `lego` | (Base Only) Add instrument layers to a backing track. [acestep/ui/gradio/events/generation/mode_ui.py:78-78]() |

**Sources:** [acestep/ui/gradio/events/generation/mode_ui.py:16-26](), [acestep/ui/gradio/events/generation/mode_ui.py:72-80]()

---

## Batch Management & AutoGen

The UI supports a sophisticated batch management system that allows users to navigate through generation history and trigger background generations.

- **Foreground Generation**: Handled by `generate_with_batch_management`, which wraps the inference process with UI state updates. [acestep/ui/gradio/events/results/batch_management_wrapper.py:25-68]()
- **Background AutoGen**: When enabled, `generate_next_batch_background` automatically starts the next generation task in the background after the current one completes, storing results in the `batch_queue`. [acestep/ui/gradio/events/results/batch_management_background.py:20-31]()
- **Batch Queue**: Stores audio paths, seeds, and the `GenerationParams` snapshot for every batch generated in the current session. [acestep/ui/gradio/events/results/batch_queue.py:14-48]()

**Sources:** [acestep/ui/gradio/events/results/batch_management_wrapper.py:1-23](), [acestep/ui/gradio/events/results/batch_management_background.py:1-17](), [acestep/ui/gradio/events/results/batch_queue.py:1-5]()

---

## Internationalization (i18n)

The interface supports English (`en`), Chinese (`zh`), and Japanese (`ja`). The system uses a thread-safe i18n context to manage translations across all UI components.

- **Language Selection**: Updated during interface creation via `get_i18n(language)`. [acestep/ui/gradio/interfaces/__init__.py:59-60]()
- **Translation Helper**: The `t()` function is used extensively to fetch localized strings for labels, tooltips, and informational text. [acestep/ui/gradio/events/generation/mode_ui.py:7-7]()

**Sources:** [acestep/ui/gradio/interfaces/__init__.py:25-25](), [acestep/ui/gradio/events/generation/mode_ui.py:72-80]()

---

# Page: UI Structure & Sections

# UI Structure & Sections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/ui/gradio/events/results/audio_playback_updates.py](acestep/ui/gradio/events/results/audio_playback_updates.py)
- [acestep/ui/gradio/events/results/audio_playback_updates_test.py](acestep/ui/gradio/events/results/audio_playback_updates_test.py)
- [acestep/ui/gradio/events/results/batch_navigation.py](acestep/ui/gradio/events/results/batch_navigation.py)
- [acestep/ui/gradio/events/results/generation_info.py](acestep/ui/gradio/events/results/generation_info.py)
- [acestep/ui/gradio/events/results/generation_info_test.py](acestep/ui/gradio/events/results/generation_info_test.py)
- [acestep/ui/gradio/events/wiring/context.py](acestep/ui/gradio/events/wiring/context.py)
- [acestep/ui/gradio/events/wiring/context_test.py](acestep/ui/gradio/events/wiring/context_test.py)
- [acestep/ui/gradio/interfaces/audio_player_preferences.py](acestep/ui/gradio/interfaces/audio_player_preferences.py)
- [acestep/ui/gradio/interfaces/audio_player_preferences_test.py](acestep/ui/gradio/interfaces/audio_player_preferences_test.py)
- [acestep/ui/gradio/interfaces/generation.py](acestep/ui/gradio/interfaces/generation.py)
- [acestep/ui/gradio/interfaces/generation_decomposition_contract_test.py](acestep/ui/gradio/interfaces/generation_decomposition_contract_test.py)
- [acestep/ui/gradio/interfaces/generation_defaults.py](acestep/ui/gradio/interfaces/generation_defaults.py)
- [acestep/ui/gradio/interfaces/generation_service_config_toggles.py](acestep/ui/gradio/interfaces/generation_service_config_toggles.py)
- [acestep/ui/gradio/interfaces/generation_tab_generate_controls.py](acestep/ui/gradio/interfaces/generation_tab_generate_controls.py)
- [acestep/ui/gradio/interfaces/generation_tab_primary_controls.py](acestep/ui/gradio/interfaces/generation_tab_primary_controls.py)
- [acestep/ui/gradio/interfaces/generation_tab_runtime_controls.py](acestep/ui/gradio/interfaces/generation_tab_runtime_controls.py)
- [acestep/ui/gradio/interfaces/generation_tab_secondary_controls.py](acestep/ui/gradio/interfaces/generation_tab_secondary_controls.py)
- [acestep/ui/gradio/interfaces/generation_tab_section.py](acestep/ui/gradio/interfaces/generation_tab_section.py)
- [acestep/ui/gradio/interfaces/generation_tab_simple_controls.py](acestep/ui/gradio/interfaces/generation_tab_simple_controls.py)
- [acestep/ui/gradio/interfaces/generation_tab_source_controls.py](acestep/ui/gradio/interfaces/generation_tab_source_controls.py)
- [acestep/ui/gradio/interfaces/training.py](acestep/ui/gradio/interfaces/training.py)
- [acestep/ui/gradio/interfaces/training_contract_ast_utils.py](acestep/ui/gradio/interfaces/training_contract_ast_utils.py)
- [acestep/ui/gradio/interfaces/training_dataset_builder_tab.py](acestep/ui/gradio/interfaces/training_dataset_builder_tab.py)
- [acestep/ui/gradio/interfaces/training_dataset_tab_label_preview.py](acestep/ui/gradio/interfaces/training_dataset_tab_label_preview.py)
- [acestep/ui/gradio/interfaces/training_dataset_tab_save_preprocess.py](acestep/ui/gradio/interfaces/training_dataset_tab_save_preprocess.py)
- [acestep/ui/gradio/interfaces/training_dataset_tab_scan_settings.py](acestep/ui/gradio/interfaces/training_dataset_tab_scan_settings.py)
- [acestep/ui/gradio/interfaces/training_decomposition_contract_test.py](acestep/ui/gradio/interfaces/training_decomposition_contract_test.py)

</details>



## Purpose and Scope

This document describes the structural organization of the Gradio Web UI, explaining the main sections that comprise the interface, their components, and how they are assembled. This covers the visual layout and component organization, but not the business logic execution. For event handling and UI-to-backend wiring, see [Event Handling System](4.1.2). For batch management and navigation features, see [Results Management & Batch Navigation](4.1.3).

## Overall UI Architecture

The Gradio Web UI is constructed as a single `gr.Blocks` instance. The layout follows a specific vertical stack: Header, Dataset Explorer (hidden by default), Settings Accordion, and a Tabbed interface containing Generation and Training sections.

The UI components are orchestrated through specialized builder functions that return `ComponentMap` dictionaries [acestep/ui/gradio/events/wiring/context.py:12](). This design allows the `GenerationWiringContext` to centralize component references for event registration [acestep/ui/gradio/events/wiring/context.py:91-101]().

### UI Component Orchestration
The diagram below maps the relationship between the UI construction logic and the code entities defined in the `interfaces` sub-package.

```mermaid
graph TB
    subgraph "acestep.ui.gradio.interfaces"
        ROOT["create_gradio_interface()"]
        
        subgraph "Generation Section"
            GEN_ORCH["generation_tab_section.py<br/>create_generation_tab_section()"]
            SIMPLE["generation_tab_simple_controls.py"]
            SECONDARY["generation_tab_secondary_controls.py"]
            SOURCE["generation_tab_source_controls.py"]
            GEN_BTN["generation_tab_generate_controls.py"]
            MORPH["generation_tab_variation_morph_controls.py"]
        end
        
        subgraph "Training Section"
            TRAIN_ROOT["training.py<br/>create_training_section()"]
            BUILDER["training_dataset_builder_tab.py"]
        end
    end
    
    ROOT --> GEN_ORCH
    ROOT --> TRAIN_ROOT
    
    GEN_ORCH --> SIMPLE
    GEN_ORCH --> SECONDARY
    GEN_ORCH --> SOURCE
    GEN_ORCH --> GEN_BTN
    GEN_ORCH --> MORPH
    
    TRAIN_ROOT --> BUILDER
```

**Sources:** [acestep/ui/gradio/interfaces/generation_tab_section.py:34-50](), [acestep/ui/gradio/interfaces/training.py:50-68](), [acestep/ui/gradio/events/wiring/context.py:91-111]()

## Generation Tab Structure

The Generation Tab is the primary interface for music synthesis. It is orchestrated by `create_generation_tab_section`, which computes defaults based on the hardware profile (via `GPUConfig`) and the active model type [acestep/ui/gradio/interfaces/generation_tab_section.py:53-66]().

### 1. Mode Selection & Primary Controls
The UI dynamically adjusts based on whether a "Base" or "Turbo" model is loaded [acestep/ui/gradio/interfaces/generation_tab_section.py:61-66]().
*   **Mode Selector:** A `gr.Radio` component for choosing between `Simple`, `Custom`, `Remix`, `Repaint`, etc. [acestep/ui/gradio/interfaces/generation_tab_primary_controls.py:25-32]().
*   **Metadata Loading:** A `gr.UploadButton` for importing generation parameters from JSON files [acestep/ui/gradio/interfaces/generation_tab_primary_controls.py:34-40]().

### 2. Specialized Input Groups
Depending on the selected mode, different control groups are made visible:
*   **Custom Mode:** Provides `gr.Textbox` inputs for `captions` and `lyrics`, along with a `reference_audio` slot [acestep/ui/gradio/interfaces/generation_tab_secondary_controls.py:66-108]().
*   **Source Audio & Analysis:** Used for `remix`, `repaint`, and `extract` tasks. Includes an `analyze_btn` to extract musical properties from uploaded files [acestep/ui/gradio/interfaces/generation_tab_source_controls.py:22-38]().
*   **Repainting:** Controls for `repainting_start` and `repainting_end` (in seconds), plus a `repaint_mode` dropdown (conservative, balanced, aggressive) [acestep/ui/gradio/interfaces/generation_tab_secondary_controls.py:133-172]().
*   **LM Code Hints:** An accordion for providing manual audio codes or transcribing reference audio into codes [acestep/ui/gradio/interfaces/generation_tab_source_controls.py:85-117]().
*   **Variation & Morphing:** Located under the LM codes hints, providing knobs for `retake_variance` and `retake_seed` to adjust generation diversity [acestep/ui/gradio/interfaces/generation_tab_section.py:73-75]().

### 3. Execution Row
The bottom of the generation section contains the execution controls:
*   **Generate Button:** The primary trigger, identified as `acestep-generate-btn` [acestep/ui/gradio/interfaces/generation_tab_generate_controls.py:96-102]().
*   **Runtime Toggles:** Includes `think_checkbox` (enables LLM reasoning), `auto_score` (quality assessment), `autogen_checkbox` (continuous generation), and `auto_lrc` (lyric timestamping) [acestep/ui/gradio/interfaces/generation_tab_generate_controls.py:11-67]().

**Sources:** [acestep/ui/gradio/interfaces/generation_tab_section.py:68-90](), [acestep/ui/gradio/interfaces/generation_tab_secondary_controls.py:11-172](), [acestep/ui/gradio/interfaces/generation_tab_source_controls.py:12-154](), [acestep/ui/gradio/interfaces/generation_tab_generate_controls.py:70-111]()

## Training & Dataset Sections

The training interface is split into data preparation and model fine-tuning.

*   **Dataset Builder:** Managed by `training_dataset_builder_tab.py`, it includes settings for scanning local directories, filtering by duration, and performing offline preprocessing into tensor files [acestep/ui/gradio/interfaces/training_dataset_tab_scan_settings.py:1-20]().
*   **Training Tabs:** Separate sub-sections for LoRA and LoKr training, providing hyperparameter inputs for rank, alpha, and learning rate [acestep/ui/gradio/interfaces/training.py:8-24]().

**Sources:** [acestep/ui/gradio/interfaces/training.py:24-40](), [acestep/ui/gradio/interfaces/training_dataset_builder_tab.py:1-29]()

## Results & Playback UI

The results section displays generated content and metadata. A key feature is the **Audio Player Persistence** system.

### Audio Player Preferences
To prevent browser-side volume resets when Gradio remounts components, ACE-Step injects a custom JavaScript payload (`audio_player_preferences.js`) into the page `head` [acestep/ui/gradio/interfaces/audio_player_preferences.py:19-27]().
*   **Volume Sync:** Uses a `MutationObserver` to find all audio components and synchronize their volume to a value stored in `localStorage` [acestep/ui/gradio/interfaces/audio_player_preferences_test.py:32-50]().
*   **Smart Refresh:** When new audio is generated, the system calls `clear_audio_outputs_for_new_generation`, which returns `gr.update(playback_position=0)` for all players instead of clearing their values, avoiding a full component remount [acestep/ui/gradio/events/results/generation_info.py:25-41]().

### Generation Metadata Display
After synthesis, a summary string is built by `_build_generation_info` [acestep/ui/gradio/events/results/generation_info.py:43-50](). It displays:
*   **Generation Time:** Breakdown of LM phase vs. DiT phase [acestep/ui/gradio/events/results/generation_info.py:71-83]().
*   **Processing Time:** Costs for audio format conversion, quality scoring, and LRC detection [acestep/ui/gradio/events/results/generation_info.py:86-100]().

```mermaid
graph LR
    subgraph "Audio Playback Flow"
        GEN_FINISH["Generation Finished"]
        INFO_BUILD["_build_generation_info()"]
        UI_UPD["clear_audio_outputs_for_new_generation()"]
        
        subgraph "Browser Side (JS)"
            LS["localStorage<br/>'preferredVolume'"]
            SYNC["syncAllVolumeControlsToPreferred()"]
        end
    end
    
    GEN_FINISH --> INFO_BUILD
    GEN_FINISH --> UI_UPD
    UI_UPD --"playback_position=0"--> SYNC
    LS --> SYNC
```

**Sources:** [acestep/ui/gradio/interfaces/audio_player_preferences.py:9-27](), [acestep/ui/gradio/events/results/generation_info.py:25-102](), [acestep/ui/gradio/events/results/generation_info_test.py:66-95]()

## UI Defaults & Hardware Adaptation

The UI uses `compute_init_defaults` to tailor the interface to the user's environment [acestep/ui/gradio/interfaces/generation_defaults.py:10-22]().

| Feature | Logic | Source |
| :--- | :--- | :--- |
| **Max Duration** | Derived from `GPUConfig` based on whether LLM is initialized | [acestep/ui/gradio/interfaces/generation_defaults.py:33-37]() |
| **Batch Size** | Capped by `max_batch_size_with_lm` or `max_batch_size_without_lm` | [acestep/ui/gradio/interfaces/generation_defaults.py:38-48]() |
| **Offloading** | Defaults to `True` except on XPU (Intel) or specialized hardware | [acestep/ui/gradio/interfaces/generation_defaults.py:51-62]() |
| **Compilation** | Disabled by default on `darwin` (macOS) | [acestep/ui/gradio/interfaces/generation_defaults.py:65-67]() |
| **LM Backends** | Restricts available choices (vLLM, PT, MLX) based on `gpu_config.lm_backend_restriction` | [acestep/ui/gradio/interfaces/generation_defaults.py:69-77]() |

**Sources:** [acestep/ui/gradio/interfaces/generation_defaults.py:10-96](), [acestep/ui/gradio/gpu_config.py:6-30]()

---

# Page: Event Handling System

# Event Handling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/ui/gradio/events/__init__.py](acestep/ui/gradio/events/__init__.py)
- [acestep/ui/gradio/events/dcw_defaults.py](acestep/ui/gradio/events/dcw_defaults.py)
- [acestep/ui/gradio/events/generation/__init__.py](acestep/ui/gradio/events/generation/__init__.py)
- [acestep/ui/gradio/events/generation/model_config.py](acestep/ui/gradio/events/generation/model_config.py)
- [acestep/ui/gradio/events/generation/model_config_test.py](acestep/ui/gradio/events/generation/model_config_test.py)
- [acestep/ui/gradio/events/generation/ui_helpers.py](acestep/ui/gradio/events/generation/ui_helpers.py)
- [acestep/ui/gradio/events/generation/ui_helpers_test.py](acestep/ui/gradio/events/generation/ui_helpers_test.py)
- [acestep/ui/gradio/events/generation_handlers.py](acestep/ui/gradio/events/generation_handlers.py)
- [acestep/ui/gradio/events/generation_handlers_test.py](acestep/ui/gradio/events/generation_handlers_test.py)
- [acestep/ui/gradio/events/wiring/__init__.py](acestep/ui/gradio/events/wiring/__init__.py)
- [acestep/ui/gradio/events/wiring/ast_test_utils.py](acestep/ui/gradio/events/wiring/ast_test_utils.py)
- [acestep/ui/gradio/events/wiring/decomposition_contract_generation_test.py](acestep/ui/gradio/events/wiring/decomposition_contract_generation_test.py)
- [acestep/ui/gradio/events/wiring/decomposition_contract_helpers.py](acestep/ui/gradio/events/wiring/decomposition_contract_helpers.py)
- [acestep/ui/gradio/events/wiring/decomposition_contract_training_test.py](acestep/ui/gradio/events/wiring/decomposition_contract_training_test.py)
- [acestep/ui/gradio/events/wiring/docstring_coverage_test.py](acestep/ui/gradio/events/wiring/docstring_coverage_test.py)
- [acestep/ui/gradio/events/wiring/generation_mode_wiring.py](acestep/ui/gradio/events/wiring/generation_mode_wiring.py)
- [acestep/ui/gradio/events/wiring/generation_service_wiring.py](acestep/ui/gradio/events/wiring/generation_service_wiring.py)
- [acestep/ui/gradio/events/wiring/results_aux_wiring.py](acestep/ui/gradio/events/wiring/results_aux_wiring.py)
- [acestep/ui/gradio/events/wiring/training_dataset_builder_wiring.py](acestep/ui/gradio/events/wiring/training_dataset_builder_wiring.py)
- [acestep/ui/gradio/events/wiring/training_dataset_preprocess_wiring.py](acestep/ui/gradio/events/wiring/training_dataset_preprocess_wiring.py)
- [acestep/ui/gradio/events/wiring/training_lokr_wiring.py](acestep/ui/gradio/events/wiring/training_lokr_wiring.py)
- [acestep/ui/gradio/events/wiring/training_run_wiring.py](acestep/ui/gradio/events/wiring/training_run_wiring.py)
- [acestep/ui/gradio/interfaces/generation_advanced_dit_controls.py](acestep/ui/gradio/interfaces/generation_advanced_dit_controls.py)
- [acestep/ui/gradio/interfaces/generation_advanced_settings.py](acestep/ui/gradio/interfaces/generation_advanced_settings.py)

</details>



## Overview

The event handling system in ACE-Step 1.5's Gradio Web UI bridges user interactions with backend services through a modular wiring architecture. This system manages the complex data flow between UI components, backend handlers, and persistent state.

Key features include:
- **Modular Event Wiring**: Organization via `GenerationWiringContext` and specialized registration functions to keep the main entry point clean.
- **Service Injection**: Explicit passing of `AceStepHandler` and `LLMHandler` instances to handlers via the context objects.
- **Model-Aware UI Configuration**: Dynamic adjustment of UI limits and visibility based on the loaded model type (Turbo, SFT, or Base).
- **State Synchronization**: Orchestration of Gradio `State` components for batch queues and generation parameters.

## Architecture Overview

### Modular Wiring System

The event system is organized into a three-layer architecture to maintain a clean separation between UI definitions and business logic. The main entry point is `setup_event_handlers`, which initializes the wiring context and delegates to specialized registration modules.

**Diagram: Three-Layer Event Architecture**

```mermaid
graph TB
    subgraph EntryPoint["Entry Point Layer"]
        SETUP["setup_event_handlers()<br/>acestep/ui/gradio/events/__init__.py"]
        TRAIN_SETUP["setup_training_event_handlers()<br/>acestep/ui/gradio/events/__init__.py"]
    end
    
    subgraph WiringLayer["Wiring Layer (acestep/ui/gradio/events/wiring/)"]
        CTX_GEN["GenerationWiringContext"]
        CTX_TRAIN["TrainingWiringContext"]
        REG_SERVICE["register_generation_service_handlers()"]
        REG_MODE["register_generation_mode_handlers()"]
        REG_META["register_generation_metadata_handlers()"]
        REG_RUN["register_generation_run_handlers()"]
        REG_NAV["register_generation_batch_navigation_handlers()"]
        REG_AUX["register_results_aux_handlers()"]
        REG_TRAIN_DS_BUILDER["register_training_dataset_builder_handlers()"]
        REG_TRAIN_DS_LOAD["register_training_dataset_load_handler()"]
        REG_TRAIN_PREPROCESS["register_training_preprocess_handler()"]
        REG_TRAIN_RUN["register_training_run_handlers()"]
    end
    
    subgraph HandlerLayer["Handler Layer"]
        GEN_H["generation_handlers.py"]
        RES_H["results_handlers.py"]
        TRAIN_H["training_handlers.py"]
    end
    
    subgraph BackendServices["Backend Services"]
        DIT_H["dit_handler<br/>AceStepHandler"]
        LLM_H["llm_handler<br/>LLMHandler"]
        DS_H["dataset_handler<br/>DatasetHandler"]
    end
    
    SETUP -->|"Creates context"| CTX_GEN
    CTX_GEN -->|"Passed to"| REG_SERVICE
    CTX_GEN -->|"Passed to"| REG_MODE
    CTX_GEN -->|"Passed to"| REG_RUN
    CTX_GEN -->|"Passed to"| REG_NAV
    CTX_GEN -->|"Passed to"| REG_AUX
    CTX_GEN -->|"Passed to"| REG_META

    TRAIN_SETUP -->|"Creates context"| CTX_TRAIN
    CTX_TRAIN -->|"Passed to"| REG_TRAIN_DS_BUILDER
    CTX_TRAIN -->|"Passed to"| REG_TRAIN_DS_LOAD
    CTX_TRAIN -->|"Passed to"| REG_TRAIN_PREPROCESS
    CTX_TRAIN -->|"Passed to"| REG_TRAIN_RUN
    
    REG_RUN -->|"Wires to"| RES_H
    REG_MODE -->|"Wires to"| GEN_H
    REG_SERVICE -->|"Wires to"| GEN_H
    REG_AUX -->|"Wires to"| RES_H
    REG_TRAIN_DS_BUILDER -->|"Wires to"| TRAIN_H
    REG_TRAIN_DS_LOAD -->|"Wires to"| TRAIN_H
    REG_TRAIN_PREPROCESS -->|"Wires to"| TRAIN_H
    REG_TRAIN_RUN -->|"Wires to"| TRAIN_H
    
    RES_H -->|"Calls"| DIT_H
    GEN_H -->|"Calls"| LLM_H
    TRAIN_H -->|"Calls"| DIT_H
    TRAIN_H -->|"Calls"| LLM_H
    REG_SERVICE -->|"Calls"| DS_H
```

**Sources:** [acestep/ui/gradio/events/__init__.py:26-95](), [acestep/ui/gradio/events/__init__.py:98-132](), [acestep/ui/gradio/events/wiring/__init__.py:1-51]()

### Wiring Context Classes

The wiring layer uses typed context classes to encapsulate UI component maps and backend service instances. This prevents global variable reliance and enables clean dependency injection across the modular wiring helpers.

| Class | Purpose | Key Members |
| :--- | :--- | :--- |
| `GenerationWiringContext` | Shared context for generation and results tabs. | `demo`, `dit_handler`, `llm_handler`, `dataset_handler`, `dataset_section`, `generation_section`, `results_section` |
| `TrainingWiringContext` | Shared context for the LoRA training tab. | `demo`, `dit_handler`, `llm_handler`, `training_section` |

**Sources:** [acestep/ui/gradio/events/wiring/context.py:85-105](), [acestep/ui/gradio/events/__init__.py:56-64](), [acestep/ui/gradio/events/__init__.py:100-105]()

## Event Wiring Patterns

### Component-to-Handler Binding

Wiring functions bind UI components to handlers using Gradio methods. The `GenerationWiringContext` provides the necessary component mappings and backend references.

**Diagram: Natural Language to Code Entity Mapping**

```mermaid
graph LR
    subgraph UI_Space["Natural Language / UI Space"]
        BTN_LABEL["'Generate' Button"]
        CAPTION_INPUT["'Captions' Textbox"]
        MODE_SELECT["'Generation Mode' Dropdown"]
        INIT_BTN_LABEL["'Initialize Service' Button"]
        CHECKPOINT_DROPDOWN["'Checkpoint' Dropdown"]
    end

    subgraph Code_Space["Code Entity Space"]
        BTN_ENTITY["generation_section['generate_btn']"]
        CAP_ENTITY["generation_section['captions']"]
        MODE_ENTITY["generation_section['generation_mode']"]
        INIT_BTN_ENTITY["generation_section['init_btn']"]
        CHECKPOINT_ENTITY["generation_section['checkpoint_dropdown']"]
        HANDLER_GENERATE["res_h.generate_with_batch_management"]
        HANDLER_INIT["gen_h.init_service_wrapper"]
    end

    BTN_LABEL -.-> BTN_ENTITY
    CAPTION_INPUT -.-> CAP_ENTITY
    MODE_SELECT -.-> MODE_ENTITY
    INIT_BTN_LABEL -.-> INIT_BTN_ENTITY
    CHECKPOINT_DROPDOWN -.-> CHECKPOINT_ENTITY
    
    BTN_ENTITY --".click(fn=HANDLER_GENERATE)"--> HANDLER_GENERATE
    INIT_BTN_ENTITY --".click(fn=HANDLER_INIT)"--> HANDLER_INIT
    CHECKPOINT_ENTITY --".change(fn=gen_h.update_model_type_settings)"--> gen_h.update_model_type_settings
```

**Sources:** [acestep/ui/gradio/events/wiring/generation_run_wiring.py:11-46](), [acestep/ui/gradio/events/wiring/generation_mode_wiring.py:68-72](), [acestep/ui/gradio/events/wiring/generation_service_wiring.py:60-75](), [acestep/ui/gradio/events/wiring/generation_service_wiring.py:95-113]()

### Service Initialization and Model Config

The `init_service_wrapper` function handles the complex logic of initializing both DiT and LLM services. It updates the UI based on the detected model type (e.g., setting inference steps to 8 for Turbo or 50 for SFT).

- **Model Detection**: `is_pure_base_model`, `is_sft_model`, and `_has_token("turbo", ...)` (used internally by `get_ui_control_config`) use word-boundary matching to identify model variants from paths. [acestep/ui/gradio/events/generation/model_config.py:20-92]()
- **UI Scaling**: `get_ui_control_config` returns different defaults (inference steps, visibility of guidance scale) based on these flags. [acestep/ui/gradio/events/generation/model_config.py:94-145]()
- **GPU Tiering**: `on_tier_change` adjusts VRAM-heavy settings like model compilation and quantization based on the detected hardware tier. [acestep/ui/gradio/events/generation/service_init.py:76-93]()
- **Batch Size Preservation**: `init_service_wrapper` ensures that if a `current_batch_size` is provided, it is preserved and clamped to the maximum allowed by the GPU configuration, rather than being reset to a default. [acestep/ui/gradio/events/generation_handlers_test.py:98-153]()

**Sources:** [acestep/ui/gradio/events/generation/service_init.py:55-185](), [acestep/ui/gradio/events/wiring/generation_service_wiring.py:95-141](), [acestep/ui/gradio/events/generation/model_config.py:20-92](), [acestep/ui/gradio/events/generation/model_config.py:94-145](), [acestep/ui/gradio/events/generation_handlers_test.py:98-153]()

### Mode Switching and UI State

`register_generation_mode_handlers` manages the visibility and interactivity of components based on the selected generation mode.

- **Initial Load**: Gradio does not fire `.change()` for initial values, so a `.load()` event is used to synchronize mode-dependent UI state on first render. [acestep/ui/gradio/events/wiring/generation_mode_wiring.py:83-87]()
- **Think Mode Defaults**: Switching "Think" mode triggers `update_dcw_defaults_for_think` to apply optimized DCW (Decomposition-Contract-Generation) settings. [acestep/ui/gradio/events/wiring/generation_mode_wiring.py:88-98]()
- **Extract/Lego Sync**: Auto-fills `audio_duration` when a source audio file is uploaded in specific modes. [acestep/ui/gradio/events/wiring/generation_mode_wiring.py:118-125]()
- **Repaint Mode Logic**: The `_on_repaint_mode_change` and `_on_repaint_strength_change` functions dynamically adjust the repaint strength slider and mode dropdown based on user interaction, ensuring consistency between the strength value and the selected repaint mode (conservative, balanced, aggressive). [acestep/ui/gradio/events/wiring/generation_mode_wiring.py:16-35]()

**Sources:** [acestep/ui/gradio/events/wiring/generation_mode_wiring.py:38-125](), [acestep/ui/gradio/events/wiring/generation_mode_wiring.py:16-35]()

## Results and Batch Management

### Per-Sample Actions

The `register_results_aux_handlers` function wires individual actions for the 8 result slots, such as scoring, LRC generation, and sending to remix/repaint.

| Action | Logic | Implementation |
| :--- | :--- | :--- |
| **Send to Remix** | Transfers audio and metadata back to the generation tab. | [acestep/ui/gradio/events/wiring/results_aux_wiring.py:43-63]() |
| **Score Calculation** | Triggers multi-dimensional quality scoring for a specific slot. | [acestep/ui/gradio/events/wiring/results_aux_wiring.py:108-120]() |
| **LRC Generation** | Generates timestamps and lyrics for the selected sample. | [acestep/ui/gradio/events/wiring/results_aux_wiring.py:142-155]() |
| **Convert to Codes** | Converts the generated audio result into audio codes for display. | [acestep/ui/gradio/events/wiring/results_aux_wiring.py:158-166]() |
| **Save LRC** | Saves the generated LRC lyrics to a file. | [acestep/ui/gradio/events/wiring/results_aux_wiring.py:169-174]()

**Sources:** [acestep/ui/gradio/events/wiring/results_aux_wiring.py:13-174]()

### Metadata Synchronization

The system synchronizes "Auto" checkboxes with metadata fields. If a user manually edits a field like BPM, the corresponding "Auto" checkbox is automatically unchecked.

- **Auto-Checkbox Mapping**: Defined in `register_generation_service_handlers` using an `auto_field_map`. [acestep/ui/gradio/events/wiring/generation_service_wiring.py:180-210]()
- **Field Population**: When metadata is loaded from a file or created via a sample, `uncheck_auto_for_populated_fields` ensures the manual values are preserved. [acestep/ui/gradio/events/wiring/generation_mode_wiring.py:174-178]()

**Sources:** [acestep/ui/gradio/events/wiring/generation_service_wiring.py:179-220]()

## Training Event Handling

Training events are managed via `TrainingWiringContext` and cover dataset building, preprocessing, and the training loop.

- **Dataset Builder**: `register_training_dataset_builder_handlers` connects the `DatasetBuilder` logic for scanning and labeling. [acestep/ui/gradio/events/wiring/training_dataset_builder_wiring.py]()
- **Preprocessing**: `register_training_preprocess_handler` handles the conversion of audio datasets into VAE latents. [acestep/ui/gradio/events/wiring/training_dataset_preprocess_wiring.py:31]()
- **Training Run**: `register_training_run_handlers` orchestrates the LoRA/LoKr training loop with real-time UI updates. [acestep/ui/gradio/events/wiring/training_run_wiring.py:30]()
- **Dataset Loading**: `register_training_dataset_load_handler` handles loading existing dataset JSON files for both the dataset builder and preprocessing sections. [acestep/ui/gradio/events/__init__.py:108-115](), [acestep/ui/gradio/events/__init__.py:121-128]()

**Sources:** [acestep/ui/gradio/events/__init__.py:98-132]()

---

# Page: Results Management & Batch Navigation

# Results Management & Batch Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/core/generation/handler/conditioning_target_test.py](acestep/core/generation/handler/conditioning_target_test.py)
- [acestep/inference_repaint_cache_test.py](acestep/inference_repaint_cache_test.py)
- [acestep/ui/gradio/events/generation/mode_ui.py](acestep/ui/gradio/events/generation/mode_ui.py)
- [acestep/ui/gradio/events/generation/mode_ui_test.py](acestep/ui/gradio/events/generation/mode_ui_test.py)
- [acestep/ui/gradio/events/results/audio_playback_updates.py](acestep/ui/gradio/events/results/audio_playback_updates.py)
- [acestep/ui/gradio/events/results/audio_playback_updates_test.py](acestep/ui/gradio/events/results/audio_playback_updates_test.py)
- [acestep/ui/gradio/events/results/audio_transfer.py](acestep/ui/gradio/events/results/audio_transfer.py)
- [acestep/ui/gradio/events/results/audio_transfer_test.py](acestep/ui/gradio/events/results/audio_transfer_test.py)
- [acestep/ui/gradio/events/results/batch_management_background.py](acestep/ui/gradio/events/results/batch_management_background.py)
- [acestep/ui/gradio/events/results/batch_management_background_test.py](acestep/ui/gradio/events/results/batch_management_background_test.py)
- [acestep/ui/gradio/events/results/batch_management_helpers.py](acestep/ui/gradio/events/results/batch_management_helpers.py)
- [acestep/ui/gradio/events/results/batch_management_helpers_test.py](acestep/ui/gradio/events/results/batch_management_helpers_test.py)
- [acestep/ui/gradio/events/results/batch_management_test.py](acestep/ui/gradio/events/results/batch_management_test.py)
- [acestep/ui/gradio/events/results/batch_management_wrapper.py](acestep/ui/gradio/events/results/batch_management_wrapper.py)
- [acestep/ui/gradio/events/results/batch_navigation.py](acestep/ui/gradio/events/results/batch_navigation.py)
- [acestep/ui/gradio/events/results/batch_queue.py](acestep/ui/gradio/events/results/batch_queue.py)
- [acestep/ui/gradio/events/results/batch_queue_test.py](acestep/ui/gradio/events/results/batch_queue_test.py)
- [acestep/ui/gradio/events/results/generation_info.py](acestep/ui/gradio/events/results/generation_info.py)
- [acestep/ui/gradio/events/results/generation_info_test.py](acestep/ui/gradio/events/results/generation_info_test.py)
- [acestep/ui/gradio/events/results/generation_progress.py](acestep/ui/gradio/events/results/generation_progress.py)
- [acestep/ui/gradio/events/results/generation_progress_repaint_cache_test.py](acestep/ui/gradio/events/results/generation_progress_repaint_cache_test.py)
- [acestep/ui/gradio/events/results/lrc_utils.py](acestep/ui/gradio/events/results/lrc_utils.py)
- [acestep/ui/gradio/events/results/session_artifacts.py](acestep/ui/gradio/events/results/session_artifacts.py)
- [acestep/ui/gradio/events/results/session_artifacts_test.py](acestep/ui/gradio/events/results/session_artifacts_test.py)
- [acestep/ui/gradio/events/results/session_artifacts_usage_test.py](acestep/ui/gradio/events/results/session_artifacts_usage_test.py)
- [acestep/ui/gradio/events/wiring/generation_batch_navigation_wiring.py](acestep/ui/gradio/events/wiring/generation_batch_navigation_wiring.py)
- [acestep/ui/gradio/events/wiring/generation_run_wiring.py](acestep/ui/gradio/events/wiring/generation_run_wiring.py)
- [acestep/ui/gradio/events/wiring/results_display_wiring.py](acestep/ui/gradio/events/wiring/results_display_wiring.py)
- [acestep/ui/gradio/interfaces/audio_player_preferences.py](acestep/ui/gradio/interfaces/audio_player_preferences.py)
- [acestep/ui/gradio/interfaces/audio_player_preferences_test.py](acestep/ui/gradio/interfaces/audio_player_preferences_test.py)
- [acestep/ui/gradio/interfaces/generation_tab_generate_controls.py](acestep/ui/gradio/interfaces/generation_tab_generate_controls.py)

</details>



## Purpose & Scope

This page documents the results management system in the ACE-Step 1.5 Gradio UI. The system provides a sophisticated batch queue for navigating historical generations, restoring parameters from past results, and orchestrating background generation (AutoGen). It ensures that users can iteratively refine music by comparing variations and maintaining a persistent state of the creative session.

**Key Features:**
- **Batch Queue**: An in-memory store of all generation results, parameters, and metadata.
- **Navigation Controls**: UI elements for moving between historical batches with automatic interactive state management.
- **Parameter Restoration**: One-click restoration of all settings (captions, lyrics, BPM, etc.) from a historical batch back into the input UI.
- **AutoGen**: A background orchestration system that generates the next batch of audio while the user is reviewing the current one.
- **Memory Management**: Automatic offloading of large tensors to CPU and cleanup of old batch data to prevent VRAM/RAM exhaustion.
- **Session Artifacts**: Persistence of intermediate tensors (latents, hidden states) alongside audio files for post-generation tasks like scoring or LRC alignment.

---

## Batch Queue Architecture

The batch queue is the central state object for results management. It is implemented as a dictionary mapping integer indices to batch data objects.

### Core Data Flow

The following diagram illustrates how generation results flow into the queue and how the navigation system retrieves them to update the UI.

**Batch Result and Navigation Flow**
```mermaid
graph TB
    subgraph "Generation Process"
        WRAP["batch_management_wrapper.py<br/>generate_with_batch_management"]
        PROG["generation_progress.py<br/>generate_with_progress"]
        WRAP -- "calls" --> PROG
    end

    subgraph "Queue Management"
        BQ_CRUD["batch_queue.py<br/>store_batch_in_queue"]
        B_STATE[("batch_queue<br/>(Dict State)")]
    end

    subgraph "UI Interaction"
        NAV_WIRING["generation_batch_navigation_wiring.py"]
        RESTORE["batch_queue.py<br/>restore_batch_parameters"]
        UI_OUT["Gradio Results Components<br/>(Audio, Scores, LRC)"]
        UI_IN["Gradio Input Components<br/>(Captions, BPM, etc.)"]
    end

    PROG -- "yields result tuple" --> WRAP
    WRAP -- "processes & calls" --> BQ_CRUD
    BQ_CRUD -- "updates" --> B_STATE
    B_STATE -- "read by" --> NAV_WIRING
    B_STATE -- "read by" --> RESTORE
    NAV_WIRING -- "updates" --> UI_OUT
    RESTORE -- "updates" --> UI_IN
```
Sources: [acestep/ui/gradio/events/results/batch_management_wrapper.py:25-68](), [acestep/ui/gradio/events/results/batch_queue.py:14-48](), [acestep/ui/gradio/events/results/batch_queue.py:184-186](), [acestep/ui/gradio/events/wiring/generation_batch_navigation_wiring.py:13-88]()

### Batch Data Structure
Each entry in the `batch_queue` dictionary contains the following schema:

| Key | Type | Description |
| :--- | :--- | :--- |
| `status` | `str` | Current status (e.g., `"completed"`, `"generating"`). |
| `audio_paths` | `List[str]` | Paths to the generated audio files on disk. |
| `generation_info` | `str` | Formatted Markdown string with timing and model info. |
| `seeds` | `Union[int, List[int]]` | The seed(s) used for the generation. |
| `codes` | `Union[str, List[str]]` | Audio codes (string for single, list for batch). |
| `scores` | `List[str]` | List of 8 score strings for the UI display. |
| `generation_params` | `Dict` | Snapshot of all input parameters used for this batch. |
| `extra_outputs` | `Dict[str, Tensor]` | Tensors used for LRC generation or post-processing. |
| `timestamp` | `str` | ISO format timestamp of the generation. |

Sources: [acestep/ui/gradio/events/results/batch_queue.py:68-81]()

---

## Batch Management & Memory Optimization

The `generate_with_batch_management` function wraps the core generation logic to handle UI state and resource cleanup.

### Resource Lifecycle
Because each generation can produce 4-8 GB of intermediate tensors (latents, hidden states), the system implements aggressive memory management:
1. **GPU Cache Clearing**: Calls `torch.cuda.empty_cache()` and `torch.mps.empty_cache()` before and after generation [acestep/ui/gradio/events/results/batch_management_wrapper.py:72-76]().
2. **Tensor Offloading**: When a new batch is stored, tensors from the previous batch are moved to CPU to free VRAM [acestep/ui/gradio/events/results/batch_queue.py:49-55]().
3. **Old Batch Cleanup**: Tensors from batches older than the previous one (index < current - 1) are deleted entirely to prevent RAM accumulation [acestep/ui/gradio/events/results/batch_queue.py:61-66]().

### Platform-Specific Streaming
The wrapper handles streaming updates differently based on the OS:
- **Non-Windows**: Yields partial results to provide real-time UI updates [acestep/ui/gradio/events/results/batch_management_wrapper.py:105-110]().
- **Windows**: Skips intermediate yields and only emits the final result to avoid Gradio event queue congestion issues [acestep/ui/gradio/events/results/batch_management_wrapper.py:105-105]().

Sources: [acestep/ui/gradio/events/results/batch_management_wrapper.py:71-115](), [acestep/ui/gradio/events/results/batch_queue.py:49-67]()

---

## AutoGen: Background Generation

AutoGen allows the system to generate the "next" variation of music while the user is still listening to the current batch.

**AutoGen Logic Space**
```mermaid
graph TD
    subgraph "Natural Language / User Space"
        USER["User enables 'AutoGen' Checkbox"]
        VIEW["User views Batch N"]
    end

    subgraph "Code Entity Space"
        WRAP["batch_management_wrapper.py<br/>generate_with_batch_management"]
        BG_GEN["batch_management_background.py<br/>generate_next_batch_background"]
        PARAMS["batch_queue.py<br/>capture_current_params"]
        PROG["generation_progress.py<br/>generate_with_progress"]
    end

    USER -- "triggers .then() chain" --> WRAP
    WRAP -- "calls capture" --> PARAMS
    PARAMS -- "passes dict to" --> BG_GEN
    VIEW -- "triggers if N is latest" --> BG_GEN
    BG_GEN -- "clears codes & forces random seed" --> PROG
    PROG -- "stores in" --> B_QUEUE[("batch_queue")]
```
Sources: [acestep/ui/gradio/events/results/batch_management_background.py:20-31](), [acestep/ui/gradio/events/results/batch_queue.py:99-122](), [acestep/ui/gradio/events/results/batch_management_wrapper.py:25-68]()

### Key AutoGen Behaviors
- **Code Clearing**: When capturing parameters for background generation, the system clears the `text2music_audio_code_string` to ensure the next batch generates fresh content rather than repeating the same audio [acestep/ui/gradio/events/results/batch_queue.py:137]().
- **Random Seeding**: `random_seed_checkbox` is forced to `True` for background batches to maximize variety [acestep/ui/gradio/events/results/batch_queue.py:131]().
- **Interactive Updates**: Once the background batch is ready, the "Next" button in the UI is automatically enabled [acestep/ui/gradio/events/results/batch_management_background.py:42]().

Sources: [acestep/ui/gradio/events/results/batch_management_background.py:32-46](), [acestep/ui/gradio/events/results/batch_queue.py:99-181]()

---

## Session Artifacts Persistence

The system persists intermediate tensors as `.session.npz` files beside the generated audio JSON sidecars. This allows for features like post-generation scoring or LRC alignment even after the batch queue has been cleared from memory.

### Persistence Logic
- **Storage**: Tensors such as `pred_latents`, `encoder_hidden_states`, and `lyric_token_ids` are converted to NumPy and saved using `np.savez` [acestep/ui/gradio/events/results/session_artifacts.py:44-55]().
- **Linking**: The JSON sidecar for the audio file is updated with `session_artifact_file` and `session_artifact_kind` fields to reference the NPZ file [acestep/ui/gradio/events/results/session_artifacts.py:60-61]().
- **Restoration**: The `load_session_artifacts` function resolves these references to load CPU tensors for further processing [acestep/ui/gradio/events/results/session_artifacts.py:64-99]().

Sources: [acestep/ui/gradio/events/results/session_artifacts.py:16-99]()

---

## Batch Navigation UI Logic

Navigation between batches is handled by updating the `current_batch_index` and refreshing the UI components.

| Action | Function | Implementation Details |
| :--- | :--- | :--- |
| **Indicator Update** | `update_batch_indicator` | Returns localized text like "Batch 2 / 5" [acestep/ui/gradio/events/results/batch_queue.py:85-87](). |
| **Button State** | `update_navigation_buttons` | Disables "Previous" at index 0 and "Next" at the last index [acestep/ui/gradio/events/results/batch_queue.py:90-96](). |
| **Parameter Restore** | `restore_batch_parameters` | Maps the `generation_params` dict from the queue back to Gradio updates for input fields [acestep/ui/gradio/events/results/batch_queue.py:184-188](). |
| **Task Type Safety** | `resolve_no_fsq_task_type` | Ensures that "Remix" mode correctly switches between `cover` and `text2music` task types based on the `no_fsq` flag [acestep/ui/gradio/events/results/generation_task_type.py:32-32](). |

Sources: [acestep/ui/gradio/events/results/batch_queue.py:85-188](), [acestep/ui/gradio/events/results/generation_progress.py:122-122]()

---

# Page: Generation Interface

# Generation Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/ui/gradio/events/generation/llm_action_params.py](acestep/ui/gradio/events/generation/llm_action_params.py)
- [acestep/ui/gradio/events/generation/llm_actions.py](acestep/ui/gradio/events/generation/llm_actions.py)
- [acestep/ui/gradio/events/generation/llm_analysis_actions.py](acestep/ui/gradio/events/generation/llm_analysis_actions.py)
- [acestep/ui/gradio/events/generation/llm_format_actions.py](acestep/ui/gradio/events/generation/llm_format_actions.py)
- [acestep/ui/gradio/events/generation/mode_ui.py](acestep/ui/gradio/events/generation/mode_ui.py)
- [acestep/ui/gradio/events/generation/mode_ui_helpers.py](acestep/ui/gradio/events/generation/mode_ui_helpers.py)
- [acestep/ui/gradio/events/generation/mode_ui_test.py](acestep/ui/gradio/events/generation/mode_ui_test.py)
- [acestep/ui/gradio/events/results/batch_management_background.py](acestep/ui/gradio/events/results/batch_management_background.py)
- [acestep/ui/gradio/events/results/batch_management_background_test.py](acestep/ui/gradio/events/results/batch_management_background_test.py)
- [acestep/ui/gradio/events/results/batch_management_helpers.py](acestep/ui/gradio/events/results/batch_management_helpers.py)
- [acestep/ui/gradio/events/results/batch_management_helpers_test.py](acestep/ui/gradio/events/results/batch_management_helpers_test.py)
- [acestep/ui/gradio/events/results/batch_management_test.py](acestep/ui/gradio/events/results/batch_management_test.py)
- [acestep/ui/gradio/events/results/batch_management_wrapper.py](acestep/ui/gradio/events/results/batch_management_wrapper.py)
- [acestep/ui/gradio/events/results/batch_queue.py](acestep/ui/gradio/events/results/batch_queue.py)
- [acestep/ui/gradio/events/results/generation_progress.py](acestep/ui/gradio/events/results/generation_progress.py)
- [acestep/ui/gradio/events/wiring/generation_batch_navigation_wiring.py](acestep/ui/gradio/events/wiring/generation_batch_navigation_wiring.py)
- [acestep/ui/gradio/events/wiring/generation_run_wiring.py](acestep/ui/gradio/events/wiring/generation_run_wiring.py)
- [acestep/ui/gradio/events/wiring/results_display_wiring.py](acestep/ui/gradio/events/wiring/results_display_wiring.py)
- [acestep/ui/gradio/help_content.py](acestep/ui/gradio/help_content.py)
- [acestep/ui/gradio/help_content_i18n_test.py](acestep/ui/gradio/help_content_i18n_test.py)
- [acestep/ui/gradio/help_content_md_test.py](acestep/ui/gradio/help_content_md_test.py)
- [acestep/ui/gradio/help_content_misc_test.py](acestep/ui/gradio/help_content_misc_test.py)
- [acestep/ui/gradio/help_content_test.py](acestep/ui/gradio/help_content_test.py)
- [acestep/ui/gradio/help_content_test_helpers.py](acestep/ui/gradio/help_content_test_helpers.py)
- [acestep/ui/gradio/interfaces/generation_decomposition_contract_test.py](acestep/ui/gradio/interfaces/generation_decomposition_contract_test.py)
- [acestep/ui/gradio/interfaces/generation_defaults.py](acestep/ui/gradio/interfaces/generation_defaults.py)
- [acestep/ui/gradio/interfaces/generation_service_config_toggles.py](acestep/ui/gradio/interfaces/generation_service_config_toggles.py)
- [acestep/ui/gradio/interfaces/generation_tab_primary_controls.py](acestep/ui/gradio/interfaces/generation_tab_primary_controls.py)
- [acestep/ui/gradio/interfaces/generation_tab_runtime_controls.py](acestep/ui/gradio/interfaces/generation_tab_runtime_controls.py)
- [acestep/ui/gradio/interfaces/generation_tab_simple_controls.py](acestep/ui/gradio/interfaces/generation_tab_simple_controls.py)
- [acestep/ui/gradio/interfaces/generation_tab_source_controls.py](acestep/ui/gradio/interfaces/generation_tab_source_controls.py)

</details>



The Generation Interface is the primary user-facing tab in the Gradio UI where users configure and initiate music generation tasks. It provides multiple interface modes (Simple, Custom, Remix, Repaint, etc.), supports various task types, and exposes parameters defined in `GenerationParams` [[acestep/inference.py:38-173]()] and `GenerationConfig` [[acestep/inference.py:176-202]()].

---

## Generation Modes and Task Types

The interface dynamically adapts its layout based on the selected **Generation Mode**. While `Simple` and `Custom` represent interface styles, other modes like `Remix` or `Lego` map directly to specific underlying tasks via the `MODE_TO_TASK_TYPE` mapping [[acestep/constants.py:6]()] [[acestep/ui/gradio/events/generation/mode_ui.py:18]()].

### Interface & Task Mapping

| UI Mode | Task Type | Key Feature | Required Inputs |
|:---:|:---:|---|---|
| **Simple** | `text2music` | Natural language query; AI generates all metadata | `simple_query_input` [[acestep/ui/gradio/i18n/en.json:113]()] |
| **Custom** | `text2music` | Full manual control over captions, lyrics, and DiT parameters | `captions`, `lyrics` [[acestep/ui/gradio/i18n/en.json:119-126]()] |
| **Remix** | `cover` | Style transfer using reference audio | `reference_audio`, `captions` [[acestep/ui/gradio/i18n/en.json:106]()] |
| **Repaint** | `repaint` | Regenerate a specific time range of uploaded audio | `src_audio`, `repainting_start/end` [[acestep/ui/gradio/i18n/en.json:107]()] |
| **Extract** | `extract` | Isolate a single track (e.g., vocals, drums) | `src_audio`, `track_name` [[acestep/ui/gradio/i18n/en.json:108]()] |
| **Lego** | `lego` | Replace one track in existing audio | `src_audio`, `track_name`, `repainting_start/end` [[acestep/ui/gradio/i18n/en.json:109]()] |
| **Complete** | `complete` | Fill in missing tracks for an arrangement | `src_audio`, `track_classes` [[acestep/ui/gradio/i18n/en.json:110]()] |

**Sources:** [acestep/ui/gradio/events/generation/mode_ui.py:16-77](), [acestep/ui/gradio/i18n/en.json:102-110]()

---

## UI Visibility Orchestration

The function `compute_mode_ui_updates` manages the visibility and state of 51 UI components when a user switches modes [[acestep/ui/gradio/events/generation/mode_ui.py:16-187]()]. This function ensures that stale data (like audio codes from a previous Remix session) does not leak into a new Custom generation [[acestep/ui/gradio/events/generation/mode_ui_test.py:1-13]()].

### Logic Flow for Mode Switching

```mermaid
graph TB
    subgraph "Gradio_UI_Event"
        [generation_mode.change()]
    end
    
    subgraph "Orchestrator: mode_ui.py"
        ["compute_mode_ui_updates()"]
        ["mode_ui_helpers.py"]
    end
    
    subgraph "Component_Updates"
        [simple_mode_group] -- "Index 0"
        [custom_mode_group] -- "Index 1"
        [src_audio_row] -- "Index 6"
        [track_name] -- "Index 9"
        [think_checkbox] -- "Index 14"
        [text2music_audio_code_string] -- "Index 47"
    end
    
    [generation_mode.change()] --> ["compute_mode_ui_updates()"]
    ["compute_mode_ui_updates()"] --> ["mode_ui_helpers.py"]
    ["compute_mode_ui_updates()"] -->|"gr.update(visible=...)"| [simple_mode_group]
    ["compute_mode_ui_updates()"] -->|"gr.update(visible=...)"| [custom_mode_group]
    ["compute_mode_ui_updates()"] -->|"gr.update(visible=...)"| [src_audio_row]
    ["compute_mode_ui_updates()"] -->|"gr.update(visible=...)"| [track_name]
    ["compute_mode_ui_updates()"] -->|"gr.update(interactive=...)"| [think_checkbox]
    ["compute_mode_ui_updates()"] -->|"gr.update(value='')"| [text2music_audio_code_string]
```

**Sources:** [acestep/ui/gradio/events/generation/mode_ui.py:30-78](), [acestep/ui/gradio/events/generation/mode_ui_test.py:27-41]()

---

## Generation Parameters

The interface is divided into several logical sections for parameter input, primarily captured via `capture_current_params` [[acestep/ui/gradio/events/results/batch_queue.py:99-117]()].

### Required Inputs & Metadata
- **Captions & Lyrics:** Textual descriptions and song structure [[acestep/ui/gradio/i18n/en.json:119-126]()].
- **Music Properties:** BPM, Key/Scale, Time Signature, and Vocal Language. These feature "Auto" checkboxes that enable the LM to predict values if they are left blank [[acestep/ui/gradio/events/generation/mode_ui.py:108-120]()].
- **Audio Duration:** Length of generated audio in seconds. Clamped based on GPU VRAM limits and LM initialization state [[acestep/ui/gradio/events/results/generation_progress.py:93-100]()].

### DiT Diffusion Controls
Managed by `build_dit_controls`, these parameters dictate the synthesis process:
- **Inference Steps:** The `actual_inference_steps` are calculated based on provided custom timesteps [[acestep/ui/gradio/events/results/generation_progress.py:116-117]()].
- **Sampler Mode:** Selection between `euler` (standard) and `heun` (higher precision) [[acestep/ui/gradio/events/results/batch_management_background.py:91]()].
- **DCW (Dynamic Classifier Wrap):** Configurable mode (`double`), scaler, and wavelet type (`haar`) to control diffusion guidance [[acestep/ui/gradio/events/results/batch_management_helpers.py:129-133]()].

### LM Generation Parameters
Controls the reasoning phase (Think mode) [[acestep/ui/gradio/i18n/en.json:178-193]()]:
- **Temperature & Top-P/K:** Controls the randomness of the 5Hz semantic codes.
- **CoT Toggles:** `use_cot_metas`, `use_cot_caption`, and `use_cot_language` allow granular control over reasoning [[acestep/ui/gradio/events/results/generation_progress.py:109-114]()].

---

## Generation Workflow

The core logic for generation is handled by `generate_with_batch_management`, which wraps `generate_with_progress` to handle UI streaming and batch queue storage [[acestep/ui/gradio/events/results/batch_management_wrapper.py:25-68]()].

### Data Flow: UI to Audio Results

```mermaid
sequenceDiagram
    participant UI as "Gradio Interface"
    participant BatchMgr as "generate_with_batch_management<br/>(batch_management_wrapper.py)"
    participant Progress as "generate_with_progress<br/>(generation_progress.py)"
    participant Music as "generate_music<br/>(inference.py)"
    participant BQueue as "Batch Queue<br/>(batch_queue.py)"
    
    UI->>BatchMgr: Click "Generate"
    BatchMgr->>Progress: Start Streaming Generator
    
    rect loop [Inference Pass]
        Progress->>Music: Call inference pipeline
        Music-->>Progress: Partial Tensors / Audio
        Progress-->>BatchMgr: Yield UI Updates (46 core outputs)
        BatchMgr-->>UI: Update Playback/Waveforms
    end
    
    BatchMgr->>BQueue: store_batch_in_queue()
    Note over BatchMgr, BQueue: Stores seeds, audio_paths, and params
    BatchMgr-->>UI: Final Batch Navigation Update
```

**Sources:** [acestep/ui/gradio/events/results/batch_management_wrapper.py:103-146](), [acestep/ui/gradio/events/results/generation_progress.py:39-75](), [acestep/ui/gradio/events/results/batch_queue.py:14-28]()

---

## Results Management & Batching

The interface supports background generation via **AutoGen**. When enabled, the system automatically triggers `generate_next_batch_background` after a foreground task completes [[acestep/ui/gradio/events/results/batch_management_background.py:20-43]()].

### Batch Queue Features
- **Navigation:** Users can move between generated batches using `prev_batch_btn` and `next_batch_btn` [[acestep/ui/gradio/events/wiring/generation_batch_navigation_wiring.py:32-48]()].
- **Restore Parameters:** The `restore_params_btn` allows users to reload the exact settings used for a previous batch back into the input UI via `restore_batch_parameters` [[acestep/ui/gradio/events/wiring/results_display_wiring.py:98-139]()] [[acestep/ui/gradio/events/results/batch_queue.py:184-186]()].
- **Memory Management:** To prevent VRAM exhaustion, `store_batch_in_queue` offloads tensors to CPU and deletes tensors from batches older than the previous one [[acestep/ui/gradio/events/results/batch_queue.py:49-66]()].

### Result Actions
- **Audio Download:** A custom JavaScript handler `_DOWNLOAD_EXISTING_JS` manages downloading files from the batch list based on UUID keys [[acestep/ui/gradio/events/wiring/results_display_wiring.py:7-73]()].
- **LRC Sync:** Lyrics in LRC format can be synced to audio players via `update_audio_subtitles_from_lrc` [[acestep/ui/gradio/events/wiring/results_display_wiring.py:141-146]()].

**Sources:** [acestep/ui/gradio/events/results/batch_management_wrapper.py:153-180](), [acestep/ui/gradio/events/results/batch_queue.py:184-186](), [acestep/ui/gradio/events/wiring/generation_run_wiring.py:47-60]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/local_cache.py](acestep/local_cache.py)
- [acestep/local_cache_thread_safety_test.py](acestep/local_cache_thread_safety_test.py)
- [acestep/ui/gradio/__init__.py](acestep/ui/gradio/__init__.py)
- [acestep/ui/gradio/api/__init__.py](acestep/ui/gradio/api/__init__.py)
- [acestep/ui/gradio/api/api_routes_thread_safety_test.py](acestep/ui/gradio/api/api_routes_thread_safety_test.py)
- [acestep/ui/gradio/i18n/__init__.py](acestep/ui/gradio/i18n/__init__.py)
- [acestep/ui/gradio/i18n/en.json](acestep/ui/gradio/i18n/en.json)
- [acestep/ui/gradio/i18n/he.json](acestep/ui/gradio/i18n/he.json)
- [acestep/ui/gradio/i18n/i18n.py](acestep/ui/gradio/i18n/i18n.py)
- [acestep/ui/gradio/i18n/i18n_thread_safety_test.py](acestep/ui/gradio/i18n/i18n_thread_safety_test.py)
- [acestep/ui/gradio/i18n/ja.json](acestep/ui/gradio/i18n/ja.json)
- [acestep/ui/gradio/i18n/pt.json](acestep/ui/gradio/i18n/pt.json)
- [acestep/ui/gradio/i18n/zh.json](acestep/ui/gradio/i18n/zh.json)
- [acestep/ui/gradio/interfaces/generation_advanced_primary_controls.py](acestep/ui/gradio/interfaces/generation_advanced_primary_controls.py)

</details>



## Purpose and Scope

The internationalization (i18n) system in ACE-Step 1.5 provides a robust, thread-safe framework for localizing the Gradio Web UI and associated services. It manages multi-language support through JSON-based translation files, allowing for dynamic switching of UI labels, tooltips, and status messages. The system is specifically designed to handle concurrent user requests in a web environment by isolating language contexts using Python's `contextvars`, ensuring that the language preference of one user does not leak into the session of another.

---

## Core Architecture

The i18n system is centered around the `I18n` class, which acts as a central registry for all translations. It supports a singleton pattern via `get_i18n()` to ensure consistent state across the application.

### Key Components

| Entity | Role | Source |
|:---|:---|:---|
| `I18n` | Main handler class for loading JSON files and resolving keys. | [acestep/ui/gradio/i18n/i18n.py:21-143]() |
| `_current_language_var` | A `contextvars.ContextVar` that stores the language for the current execution thread. | [acestep/ui/gradio/i18n/i18n.py:16-18]() |
| `t()` | Global convenience function for translating keys based on current context. | [acestep/ui/gradio/i18n/i18n.py:199-211]() |
| `set_language_context` | Scopes the current thread/request to a specific language. | [acestep/ui/gradio/i18n/i18n.py:173-191]() |
| `_i18n_lock` | Threading lock used to protect the singleton initialization and instance-level state. | [acestep/ui/gradio/i18n/i18n.py:147-147]() |

### Data Flow and Translation Resolution

The following diagram illustrates how a translation request (Natural Language Space) is resolved through the code entities (Code Entity Space).

Title: Translation Resolution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Req["UI Request (e.g., 'Generate' button label)"]
        UserLang["User Preferred Language (e.g., 'zh')"]
    end

    subgraph "Code Entity Space"
        TFunc["t(key, **kwargs)"]
        CtxVar["_current_language_var (ContextVar)"]
        I18nInst["I18n Singleton Instance"]
        TransDict["self.translations (Dict)"]
        Lock["self._lock (threading.Lock)"]
        NestedVal["_get_nested_value()"]
    end

    Req --> TFunc
    UserLang --> CtxVar
    TFunc --> CtxVar
    
    CtxVar -- "1. Try Context Language" --> TransDict
    CtxVar -- "2. If None" --> Lock
    Lock --> I18nInst
    I18nInst -- "Fallback to Instance Default" --> TransDict
    
    TransDict --> NestedVal
    NestedVal -- "Resolution Chain" --> FinalStr["Localized String"]
    
    subgraph "Fallback Hierarchy"
        direction TB
        F1["Target Language"]
        F2["English ('en')"]
        F3["Raw Key String"]
        F1 --> F2 --> F3
    end
    FinalStr --- F1
```

**Sources:** [acestep/ui/gradio/i18n/i18n.py:74-107](), [acestep/ui/gradio/i18n/i18n.py:145-171](), [acestep/ui/gradio/i18n/i18n.py:109-129]()

---

## Thread-Safe Context Isolation

In a Gradio or FastAPI environment, multiple users may access the UI simultaneously with different language settings. ACE-Step 1.5 prevents "cross-talk" using `ContextVar` isolation.

### Isolation Mechanism

1.  **Global Singleton:** The `I18n` instance is shared across all threads but its `current_language` attribute is only used as a global fallback [acestep/ui/gradio/i18n/i18n.py:79-81]().
2.  **Per-Request Context:** When a request starts (e.g., a Gradio event or API call), `set_language_context(lang)` is invoked. This stores the language in a `ContextVar` that is local to the current execution context and propagates across asynchronous tasks [acestep/ui/gradio/i18n/i18n.py:173-191]().
3.  **Resolution Logic:** The `t()` function prioritizes the `ContextVar`. If the `ContextVar` is unset (`None`), it falls back to the instance-level `current_language` protected by `_lock` [acestep/ui/gradio/i18n/i18n.py:78-81]().

### Thread Safety Verification

The system includes dedicated tests to ensure that concurrent calls to `get_i18n()` return the same object and that language contexts do not interfere between threads.

Title: Thread Isolation Sequence
```mermaid
sequenceDiagram
    participant T1 as "Thread 1 (User A: zh)"
    participant T2 as "Thread 2 (User B: ja)"
    participant CV as "_current_language_var"
    participant I18n as "I18n Singleton"

    Note over T1, T2: Concurrent Execution
    T1->>CV: set_language_context('zh')
    T2->>CV: set_language_context('ja')
    
    T1->>I18n: t('app.title')
    I18n->>CV: get() -> 'zh'
    I18n-->>T1: Returns Chinese Title ("游乐场")
    
    T2->>I18n: t('app.title')
    I18n->>CV: get() -> 'ja'
    I18n-->>T2: Returns Japanese Title ("プレイグラウンド")
```

**Sources:** [acestep/ui/gradio/i18n/i18n_thread_safety_test.py:22-47](), [acestep/ui/gradio/i18n/i18n_thread_safety_test.py:110-142]()

---

## Translation Management

### File Loading and Supported Languages

Translations are stored as JSON files alongside the `i18n.py` module. Upon initialization, the `I18n` class scans the directory and populates the `translations` dictionary [acestep/ui/gradio/i18n/i18n.py:37-64](). Supported languages currently include:

*   **English (`en.json`)**: Default fallback [acestep/ui/gradio/i18n/en.json:1-11]().
*   **Chinese (`zh.json`)**: [acestep/ui/gradio/i18n/zh.json:1-11]().
*   **Japanese (`ja.json`)**: [acestep/ui/gradio/i18n/ja.json:1-11]().
*   **Portuguese (`pt.json`)**: [acestep/ui/gradio/i18n/pt.json:1-11]().
*   **Hebrew (`he.json`)**: [acestep/ui/gradio/i18n/he.json:1-11]().

### Key Resolution (Dot Notation)

The system supports hierarchical JSON structures. The `_get_nested_value` method allows retrieving deeply nested keys using dot notation, such as `generation.advanced_lm_section` [acestep/ui/gradio/i18n/i18n.py:109-129]().

### Language Metadata

Each translation file contains a `common.language_metadata` section providing metadata for UI selection:

| Key | Description | Example (en.json) |
|:---|:---|:---|
| `name` | English name of the language | "English" |
| `native_name` | Native name of the language | "English" |

**Sources:** [acestep/ui/gradio/i18n/en.json:7-10](), [acestep/ui/gradio/i18n/i18n.py:58-63]()

---

## Integration with UI Components

UI components utilize the `t()` function to dynamically render labels based on the active language context. This is prevalent in complex interface builders like LoRA and LM controls.

Title: UI Control Localization
```mermaid
graph LR
    subgraph "UI Construction (Code Entity Space)"
        BLC["build_lm_controls()"]
        BLR["build_lora_controls()"]
        T["t() function"]
    end

    subgraph "Gradio Components"
        Accordion["gr.Accordion"]
        Slider["gr.Slider"]
        Checkbox["gr.Checkbox"]
    end

    BLC --> T
    BLR --> T
    T -- "Returns localized 'generation.cot_metas_label'" --> Checkbox
    T -- "Returns localized 'generation.advanced_lm_section'" --> Accordion
```

**Sources:** [acestep/ui/gradio/interfaces/generation_advanced_primary_controls.py:20-73](), [acestep/ui/gradio/interfaces/generation_advanced_primary_controls.py:127-132]()

---

## Implementation Details

### Key Functions and Classes

| Function/Class | Description |
|:---|:---|
| `I18n.__init__` | Loads all `.json` files and populates `self.translations` and `self.languages_info`. |
| `I18n.t(key, **kwargs)` | Performs the translation with support for Python string formatting (e.g., `sample {n}`). |
| `get_available_languages_info` | Returns a list of tuples `(code, name, native_name)` for populating language dropdowns. |
| `reset_language_context(token)` | Restores the `ContextVar` to its previous state using the token from `set_language_context`. |

**Sources:** [acestep/ui/gradio/i18n/i18n.py:24-35](), [acestep/ui/gradio/i18n/i18n.py:101-105](), [acestep/ui/gradio/i18n/i18n.py:135-143](), [acestep/ui/gradio/i18n/i18n.py:194-196]()

### Performance and Persistence

While the i18n system resides in memory for high-speed access, it exists alongside the `LocalCache` system. `LocalCache` provides a Redis-compatible API using `diskcache` as a backend, supporting persistent storage and TTL expiration for session-related data that may interact with user preferences [acestep/local_cache.py:19-55]().

**Sources:** [acestep/local_cache.py:19-55](), [acestep/ui/gradio/i18n/i18n.py:34-35]()

---

# Page: REST API Server

# REST API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [acestep/acestep_v15_pipeline.py](acestep/acestep_v15_pipeline.py)
- [acestep/api/http/audio_route.py](acestep/api/http/audio_route.py)
- [acestep/api/http/audio_route_http_test.py](acestep/api/http/audio_route_http_test.py)
- [acestep/api/http/audio_route_test.py](acestep/api/http/audio_route_test.py)
- [acestep/api/http/sample_format_routes.py](acestep/api/http/sample_format_routes.py)
- [acestep/api/http/sample_format_routes_http_test.py](acestep/api/http/sample_format_routes_http_test.py)
- [acestep/api/http/sample_format_routes_test.py](acestep/api/http/sample_format_routes_test.py)
- [acestep/api/route_setup.py](acestep/api/route_setup.py)
- [acestep/api/route_setup_test.py](acestep/api/route_setup_test.py)
- [acestep/api_server.py](acestep/api_server.py)
- [acestep/core/generation/handler/__init__.py](acestep/core/generation/handler/__init__.py)
- [acestep/core/generation/handler/training_preset.py](acestep/core/generation/handler/training_preset.py)
- [acestep/core/generation/handler/training_preset_test.py](acestep/core/generation/handler/training_preset_test.py)
- [acestep/handler.py](acestep/handler.py)
- [acestep/llm_backend_compat.py](acestep/llm_backend_compat.py)
- [acestep/llm_backend_compat_test.py](acestep/llm_backend_compat_test.py)
- [acestep/llm_inference.py](acestep/llm_inference.py)
- [acestep/llm_inference_cfg_fixes_test.py](acestep/llm_inference_cfg_fixes_test.py)
- [acestep/ui/gradio/api/api_routes.py](acestep/ui/gradio/api/api_routes.py)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/en/INSTALL.md](docs/en/INSTALL.md)
- [docs/en/UI_SUPPORT.md](docs/en/UI_SUPPORT.md)
- [docs/ja/INSTALL.md](docs/ja/INSTALL.md)
- [docs/zh/INSTALL.md](docs/zh/INSTALL.md)
- [start_api_server_rocm.bat](start_api_server_rocm.bat)
- [uv.lock](uv.lock)

</details>



The REST API Server provides a FastAPI-based HTTP interface for programmatic access to ACE-Step v1.5's music generation capabilities. It implements an asynchronous task queue architecture to handle long-running generation requests, enabling integration with external applications, Discord bots, and web services.

This page provides a high-level overview of the server architecture, async processing model, and deployment patterns. For detailed endpoint documentation, see [Endpoints Reference](#4.2.2). For authentication mechanisms, see [API Overview & Authentication](#4.2.1). For job lifecycle management, see [Job Management & Queuing](#4.2.3).

---

## Architecture Overview

The REST API server is built on FastAPI and uses an in-memory async queue with a thread pool executor to process music generation tasks. This architecture separates request handling from generation execution, enabling responsive API responses even during intensive audio synthesis operations.

### System Components

**FastAPI Application Lifecycle Diagram**

```mermaid
graph TB
    subgraph "Application Startup (lifespan)"
        [Init] --> [EnvSetup]
        [EnvSetup] --> [HandlerInit]
        [HandlerInit] --> [QueueSetup]
        [QueueSetup] --> [CacheSetup]
        
        [Init]["@asynccontextmanager lifespan()"]
        [EnvSetup]["Environment Setup<br/>Clear proxies<br/>Set cache dirs"]
        [HandlerInit]["Initialize Handlers<br/>AceStepHandler<br/>LLMHandler"]
        [QueueSetup]["Queue Setup<br/>asyncio.Queue<br/>ThreadPoolExecutor<br/>_JobStore"]
        [CacheSetup]["Local Cache Setup<br/>diskcache.Cache"]
    end
    
    subgraph "Request Processing"
        [Endpoint] --> [Auth]
        [Auth] --> [CreateJob]
        [CreateJob] --> [QueueJob]
        [QueueJob] --> [Response]

        [Endpoint]["API Endpoint<br/>/release_task"]
        [Auth]["verify_token_from_request()<br/>Check ai_token or Authorization"]
        [CreateJob]["store.create()<br/>Generate job_id"]
        [QueueJob]["job_queue.put()<br/>(job_id, request)"]
        [Response]["Return CreateJobResponse<br/>task_id, status='queued'"]
    end
    
    subgraph "Worker Processing"
        [Worker] --> [Dequeue]
        [Dequeue] --> [Execute]
        [Execute] --> [GenMusic]
        [GenMusic] --> [UpdateStore]
        [UpdateStore] --> [UpdateCache]

        [Worker]["Worker Task<br/>_worker_loop()"]
        [Dequeue]["job_queue.get()<br/>Wait for job"]
        [Execute]["run_one_job_runtime()<br/>ThreadPoolExecutor"]
        [GenMusic]["generate_music()<br/>AceStepHandler + LLMHandler"]
        [UpdateStore]["store.mark_succeeded()<br/>or mark_failed()"]
        [UpdateCache]["update_terminal_job_cache()<br/>Result with 7-day TTL"]
    end
    
    subgraph "Result Query"
        [QueryEndpoint] --> [QueryAuth]
        [QueryAuth] --> [GetResult]
        [GetResult] --> [ReturnResult]

        [QueryEndpoint]["/query_result"]
        [QueryAuth]["verify_token_from_request()"]
        [GetResult]["get_result()<br/>RESULT_KEY_PREFIX + job_id"]
        [ReturnResult]["Return JobResponse<br/>status, result, audio paths"]
    end
    
    [QueueJob] -. "enqueues" .-> [Worker]
```
Sources: [acestep/api_server.py:24-85](), [acestep/api/worker_runtime.py:1-53](), [acestep/api/job_execution_runtime.py:1-43]()

### Core Data Structures

The API server uses several key classes to manage job state and processing:

| Class | Purpose | Location |
|-------|---------|----------|
| `_JobStore` | In-memory job state tracking with thread-safe operations | [acestep/api/jobs/store.py:1-127]() |
| `GenerateMusicRequest` | Pydantic model for request validation and aliasing | [acestep/api/http/release_task_models.py:1-70]() |
| `AceStepHandler` | Core DiT business logic handler (Mixins architecture) | [acestep/handler.py:62-100]() |
| `LLMHandler` | Handles 5Hz LM operations and CoT reasoning | [acestep/llm_inference.py:48-82]() |

**Job State Machine**

```mermaid
stateDiagram-v2
    [*] --> queued: "store.create()"
    queued --> running: "store.mark_running()"
    running --> succeeded: "store.mark_succeeded()"
    running --> failed: "store.mark_failed()"
    succeeded --> [*]: "cleanup after 24h"
    failed --> [*]: "cleanup after 24h"
    
    note right of queued
        Initial state
        Job in queue
    end note
    
    note right of running
        Worker processing
        Progress updates
    end note
    
    note right of succeeded
        Result cached
        Audio files ready
    end note
    
    note right of failed
        Error message stored
        Retry possible
    end note
```
Sources: [acestep/api/jobs/store.py:10-113](), [acestep/api_server.py:109-113]()

---

## Async Task Processing Model

The server uses a producer-consumer pattern with async coordination. API endpoints act as producers, enqueueing tasks immediately and returning job IDs. Background workers consume tasks from the queue, execute generation in a thread pool, and cache results.

### Worker Architecture

The worker loop manages the lifecycle of a generation job, including model selection and parameter assembly.

**Worker Execution Flow**

```mermaid
graph TB
    [Wait] --> [GetJob]
    [GetJob] --> [MarkRunning]
    [MarkRunning] --> [SelectHandler]
    [SelectHandler] --> [CallGenerate]
    [CallGenerate] --> [CheckResult]
    [CheckResult] --> [MarkSuccess]
    [CheckResult] --> [MarkFailed]

    [Wait]["await job_queue.get()"]
    [GetJob]["(job_id, request)"]
    [MarkRunning]["store.mark_running()"]
    [SelectHandler]["select_generation_handler()<br/>Choose DiT/LM instances"]
    [CallGenerate]["generate_music()<br/>Core inference pipeline"]
    [CheckResult]{"Success?"}
    [MarkSuccess]["store.mark_succeeded()"]
    [MarkFailed]["store.mark_failed()"]
```
Sources: [acestep/api/worker_runtime.py:10-40](), [acestep/api/job_execution_runtime.py:1-43](), [acestep/api/job_model_selection.py:1-44]()

### Concurrency Constraints

The API server has a critical constraint: **it must run with `workers=1`** due to in-memory state:

```python
# [acestep/api_server.py:12-14]
# NOTE:
# - In-memory queue and job store -> run uvicorn with workers=1.
```

| Component | Scope | Persistence |
|-----------|-------|-------------|
| `job_queue` | In-memory `asyncio.Queue` | Lost on restart |
| `_JobStore` | In-memory dict | Lost on restart |
| `diskcache` | Disk-based `Cache` | Survives restart (7 days) |
| Audio files | Disk in `gradio_outputs` | Survives restart |

Sources: [acestep/api_server.py:12-14](), [acestep/ui/gradio/api/api_routes.py:102-113]()

---

## Request Processing Pipeline

### Parameter Resolution

The API supports a wide range of task types (text2music, cover, complete, etc.). The request parser resolves parameters before passing them to the inference engine.

**Instruction Resolution Logic**
- **Prompt Logic**: Uses `DEFAULT_DIT_INSTRUCTION` and `TASK_INSTRUCTIONS` to guide the DiT model [acestep/api_server.py:89-92]().
- **Example Data**: Pre-loads example JSON files from `examples/simple_mode` and `examples/text2music` for random sample generation [acestep/api_server.py:135-158]().

Sources: [acestep/api_server.py:89-92](), [acestep/api_server.py:135-158]()

### Authentication Flow

**Dual-Source Token Verification**
The server validates access using either a body-level `ai_token` or a standard `Authorization: Bearer` header.

```mermaid
graph TB
    [Request] --> [CheckRequired]
    [CheckRequired] -->|No| [NoAuth]
    [CheckRequired] -->|Yes| [CheckBody]
    
    [CheckBody] -->|Yes| [ValidateBody]
    [ValidateBody] --> [ValidBody]
    [ValidBody] -->|Yes| [ReturnBody]
    [ValidBody] -->|No| [Error401]
    
    [CheckBody] -->|No| [CheckHeader]
    [CheckHeader] -->|Yes| [ParseHeader]
    [ParseHeader] --> [ValidateHeader]
    [ValidateHeader] --> [ValidHeader]
    [ValidHeader] -->|Yes| [ReturnHeader]
    [ValidHeader] -->|No| [Error401]
    
    [CheckHeader] -->|No| [Error401]

    [Request]["HTTP Request"]
    [CheckRequired]{"API key<br/>configured?"}
    [NoAuth]["No authentication<br/>allowed"]
    [CheckBody]{"ai_token<br/>in body?"}
    [ValidateBody]["Compare with _api_key"]
    [ValidBody]{"Valid?"}
    [ReturnBody]["Return token"]
    [CheckHeader]{"Authorization<br/>header?"}
    [ParseHeader]["Extract Bearer token"]
    [ValidateHeader]["Compare with _api_key"]
    [ValidHeader]{"Valid?"}
    [ReturnHeader]["Return token"]
    [Error401]["401 Unauthorized"]
```
Sources: [acestep/api/http/auth.py:1-75](), [acestep/ui/gradio/api/api_routes.py:52-80]()

---

## Model Management

### Auto-Download Integration
The API server ensures required models are present at startup via `ensure_model_downloaded`. If missing, it attempts to download from HuggingFace or ModelScope based on connectivity [acestep/api/model_download.py:1-85]().

### Multi-Model Support
The system can load multiple DiT checkpoints and select them per-request.
- **Handler Initialization**: Handlers are initialized during the lifespan context [acestep/api/lifespan_runtime.py:1-40]().
- **Model Selection**: The `select_generation_handler` logic determines which loaded instance to use based on request metadata [acestep/api/job_model_selection.py:1-44]().

Sources: [acestep/api/job_model_selection.py:1-44](), [acestep/api/startup_model_init.py:1-51]()

---

## Result Management

### Caching Strategy
Generation results are stored in a `diskcache` backend with a 7-day TTL (`RESULT_EXPIRE_SECONDS`) [acestep/ui/gradio/api/api_routes.py:112-113](). This allows clients to query results long after the job has left the active memory queue.

### Audio URL Generation
Local file paths are converted to downloadable relative URLs via `_path_to_audio_url` for client access [acestep/api_server.py:200-205]().

Sources: [acestep/api_server.py:200-205](), [acestep/ui/gradio/api/api_routes.py:166-179]()

---

## Deployment Configuration

### Key Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `ACESTEP_API_KEY` | None | API authentication key |
| `ACESTEP_QUEUE_MAXSIZE` | `200` | Max queued tasks |
| `ACESTEP_QUEUE_WORKERS` | `1` | Worker count (recommended 1 per GPU) |
| `ACESTEP_LM_BACKEND` | `"vllm"` | LM inference backend (vllm/pt/mlx) |

Sources: [acestep/api_server.py:191-198](), [acestep/acestep_v15_pipeline.py:130-141]()

### Launch Methods

**Standalone API Server**
```bash
uv run acestep-api
# or
python acestep/api_server.py
```
Sources: [docs/en/INSTALL.md:68-76](), [acestep/api/server_cli.py:1-40]()

**Gradio with API Routes**
The Gradio application also mounts compatible API routes, allowing the web UI to serve as an API provider [acestep/ui/gradio/api/api_routes.py:190-201]().

---

# Page: API Overview & Authentication

# API Overview & Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [acestep/api/http/auth.py](acestep/api/http/auth.py)
- [acestep/api/http/auth_test.py](acestep/api/http/auth_test.py)
- [acestep/ui/gradio/api/api_routes.py](acestep/ui/gradio/api/api_routes.py)
- [acestep/ui/gradio/events/results/generation_task_type.py](acestep/ui/gradio/events/results/generation_task_type.py)
- [acestep/ui/gradio/events/results/generation_task_type_test.py](acestep/ui/gradio/events/results/generation_task_type_test.py)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/en/API.md](docs/en/API.md)
- [docs/en/GRADIO_GUIDE.md](docs/en/GRADIO_GUIDE.md)
- [docs/en/INFERENCE.md](docs/en/INFERENCE.md)
- [docs/en/INSTALL.md](docs/en/INSTALL.md)
- [docs/en/UI_SUPPORT.md](docs/en/UI_SUPPORT.md)
- [docs/en/ace_step_musicians_guide.md](docs/en/ace_step_musicians_guide.md)
- [docs/ja/API.md](docs/ja/API.md)
- [docs/ja/GRADIO_GUIDE.md](docs/ja/GRADIO_GUIDE.md)
- [docs/ja/INFERENCE.md](docs/ja/INFERENCE.md)
- [docs/ja/INSTALL.md](docs/ja/INSTALL.md)
- [docs/zh/API.md](docs/zh/API.md)
- [docs/zh/GRADIO_GUIDE.md](docs/zh/GRADIO_GUIDE.md)
- [docs/zh/INFERENCE.md](docs/zh/INFERENCE.md)
- [docs/zh/INSTALL.md](docs/zh/INSTALL.md)
- [start_api_server_rocm.bat](start_api_server_rocm.bat)

</details>



## Purpose and Scope

This page documents the REST API server architecture, authentication mechanisms, and configuration system for ACE-Step 1.5. The system provides two primary REST interfaces: a standalone high-performance API server and a Gradio-mounted API for integrated deployments. These interfaces allow for programmatic music generation, metadata extraction, and audio analysis using the hybrid LM-DiT architecture.

For detailed endpoint specifications, see [Endpoints Reference](4.2.2). For job queue management, see [Job Management & Queuing](4.2.3).

---

## API Server Architecture

The ACE-Step 1.5 REST API is built on FastAPI and is designed to handle long-running music generation tasks asynchronously. It supports both NVIDIA CUDA (via `vllm` or `pt` backends) and Apple Silicon (via `mlx` backend).

### System Component Relationships

The following diagram bridges the natural language concepts to the specific code entities responsible for API execution, illustrating how a request flows from authentication to the inference handlers.

**Title: API Logic to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Request Handling"
        REQ["HTTP Request"] --> AUTH["verify_token_from_request<br/>(acestep/ui/gradio/api/api_routes.py)"]
        AUTH --> ROUTER["APIRouter<br/>(acestep/ui/gradio/api/api_routes.py)"]
    end

    subgraph "Logic Layer"
        ROUTER --> GEN["generate_music<br/>(docs/en/INFERENCE.md)"]
        ROUTER --> SAMPLE["create_sample<br/>(docs/en/INFERENCE.md)"]
        ROUTER --> FORMAT["format_sample<br/>(docs/en/INFERENCE.md)"]
        ROUTER --> UNDERSTAND["understand_music<br/>(docs/en/INFERENCE.md)"]
    end

    subgraph "Execution Runtime"
        GEN --> DIT["AceStepHandler<br/>(acestep/handler.py)"]
        GEN --> LM["LLMHandler<br/>(acestep/llm_inference.py)"]
        SAMPLE --> LM
        FORMAT --> LM
        UNDERSTAND --> LM
    end

    subgraph "Data Storage"
        DIT --> CACHE["diskcache / _result_cache<br/>(acestep/ui/gradio/api/api_routes.py)"]
    end
```
Sources: [acestep/ui/gradio/api/api_routes.py:14-15](), [acestep/ui/gradio/api/api_routes.py:52-79](), [docs/en/INFERENCE.md:81-150]()

### Server Initialization & Lifespan

The API server coordinates model loading and environment setup during the startup phase. In the Gradio-mounted version, the `AceStepHandler` and `LLMHandler` are typically shared with the UI state.

**Title: API Initialization Flow**
```mermaid
graph TD
    START["Launch Script<br/>(start_api_server.bat/sh)"] --> ENV["Load .env Config<br/>(.env.example)"]
    ENV --> BOOT["uv run acestep-api<br/>(README.md)"]
    
    subgraph "Service Setup"
        BOOT --> DIT_INIT["AceStepHandler.initialize_service()<br/>(docs/en/INFERENCE.md)"]
        BOOT --> LM_INIT["LLMHandler.initialize()<br/>(docs/en/INFERENCE.md)"]
    end
    
    LM_INIT --> BACKEND{"Backend Selection"}
    BACKEND --> VLLM["vllm (NVIDIA)"]
    BACKEND --> PT["pt (Universal)"]
    BACKEND --> MLX["mlx (Apple)"]
    
    VLLM --> READY["API Ready on Port 8001"]
    PT --> READY
    MLX --> READY
```
Sources: [README.md:118-121](), [docs/en/INSTALL.md:65-69](), [docs/en/INFERENCE.md:31-47](), [.env.example:23-24]()

---

## Authentication System

Authentication is optional and is managed via API keys. If the `ACESTEP_API_KEY` environment variable is defined, the server enforces token validation for all generation and management endpoints.

### Configuration
The API key can be set via environment variables or command-line arguments. If not set, the API operates in open mode.

*   **Environment Variable**: `ACESTEP_API_KEY=your-secret-key` [.env.example:65]()
*   **CLI Argument**: `--api-key your-secret-key` [docs/en/API.md:70]()

### Validation Methods
The system supports two concurrent authentication methods to accommodate different client types:

| Method | Field/Header | Description |
| :--- | :--- | :--- |
| **Request Body** | `ai_token` | The key is provided inside the JSON payload. Used primarily by `CustomAceStep` integrations. [acestep/ui/gradio/api/api_routes.py:62-66]() |
| **Auth Header** | `Authorization` | Supports `Bearer <key>` or raw string formats. [acestep/ui/gradio/api/api_routes.py:69-76]() |

**Title: API Key Verification Flow**
```mermaid
graph TD
    SUBMIT_REQ["API Request"] --> CHECK_KEY_DEFINED{"Is ACESTEP_API_KEY defined?"}
    CHECK_KEY_DEFINED -- No --> NO_AUTH["Proceed without Authentication"]
    CHECK_KEY_DEFINED -- Yes --> EXTRACT_TOKEN{"Extract Token from Request"}

    EXTRACT_TOKEN -- From Body (ai_token) --> VALIDATE_BODY["Validate ai_token"]
    EXTRACT_TOKEN -- From Header (Authorization) --> VALIDATE_HEADER["Validate Authorization Header"]

    VALIDATE_BODY -- Valid --> AUTH_SUCCESS["Authentication Success"]
    VALIDATE_BODY -- Invalid --> AUTH_FAIL["HTTP 401: Invalid ai_token"]

    VALIDATE_HEADER -- Valid --> AUTH_SUCCESS
    VALIDATE_HEADER -- Invalid --> AUTH_FAIL["HTTP 401: Invalid API key"]

    AUTH_SUCCESS --> PROCESS_REQ["Process Request"]
    AUTH_FAIL --> REJECT_REQ["Reject Request"]
```
Sources: [acestep/ui/gradio/api/api_routes.py:52-79](), [docs/en/API.md:34-60]()

---

## Usage Patterns & General Logic

### Asynchronous Workflow
The API follows a non-blocking pattern for music generation due to the high computational cost:
1.  **Submit**: Call `/release_task` with `GenerationParams` to get a `task_id`. [docs/en/API.md:10-11]()
2.  **Poll**: Call `/query_result` periodically to check the status. [docs/en/API.md:11]()
3.  **Retrieve**: Once `status` is `1` (succeeded), download the audio via the provided path. [docs/en/API.md:12]()

### The "Thinking" Mode (LM-DiT)
A core feature of the ACE-Step API is the `thinking` parameter.
*   **`thinking: true`**: The server uses the 5Hz LM (Songwriter brain) to generate Chain-of-Thought reasoning, metadata, and audio semantic codes before the DiT begins synthesis. [docs/en/API.md:165-167]()
*   **`thinking: false`**: The server bypasses the LM, running in pure DiT mode (text2music) which is faster but offers less structural planning. [docs/en/API.md:161-163]()

### Data Caching
Generation results are stored using `diskcache` by default, with a retention period defined by `RESULT_EXPIRE_SECONDS` (defaulting to 7 days). This allows clients to retrieve results even if the connection was interrupted during generation.

Sources: [acestep/ui/gradio/api/api_routes.py:102-113](), [docs/en/API.md:99-107]()

---

## Response Formatting

All API responses use a unified wrapper format to ensure consistent error handling across different client integrations.

**Standard JSON Envelope:**
```json
{
  "data": { ... },
  "code": 200,
  "error": null,
  "timestamp": 1700000000000,
  "extra": null
}
```

| Field | Type | Description |
| :--- | :--- | :--- |
| `data` | any | The actual payload (e.g., Task ID, Generation Result, or Model List). |
| `code` | int | Status code (200 for success, 401 for Auth error, etc.). |
| `error` | string | Detailed error message if `code` is not 200. |
| `timestamp` | int | Server-side epoch time in milliseconds. |

Sources: [acestep/ui/gradio/api/api_routes.py:41-49](), [docs/en/API.md:75-87]()

---

# Page: Endpoints Reference

# Endpoints Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [acestep/acestep_v15_pipeline.py](acestep/acestep_v15_pipeline.py)
- [acestep/api/http/audio_route.py](acestep/api/http/audio_route.py)
- [acestep/api/http/audio_route_http_test.py](acestep/api/http/audio_route_http_test.py)
- [acestep/api/http/audio_route_test.py](acestep/api/http/audio_route_test.py)
- [acestep/api/http/query_result_route.py](acestep/api/http/query_result_route.py)
- [acestep/api/http/query_result_route_http_test.py](acestep/api/http/query_result_route_http_test.py)
- [acestep/api/http/query_result_service.py](acestep/api/http/query_result_service.py)
- [acestep/api/http/release_task_audio_paths.py](acestep/api/http/release_task_audio_paths.py)
- [acestep/api/http/release_task_audio_paths_test.py](acestep/api/http/release_task_audio_paths_test.py)
- [acestep/api/http/release_task_models.py](acestep/api/http/release_task_models.py)
- [acestep/api/http/release_task_models_test.py](acestep/api/http/release_task_models_test.py)
- [acestep/api/http/release_task_param_parser.py](acestep/api/http/release_task_param_parser.py)
- [acestep/api/http/release_task_param_parser_test.py](acestep/api/http/release_task_param_parser_test.py)
- [acestep/api/http/release_task_request_builder.py](acestep/api/http/release_task_request_builder.py)
- [acestep/api/http/release_task_request_builder_test.py](acestep/api/http/release_task_request_builder_test.py)
- [acestep/api/http/sample_format_routes.py](acestep/api/http/sample_format_routes.py)
- [acestep/api/http/sample_format_routes_http_test.py](acestep/api/http/sample_format_routes_http_test.py)
- [acestep/api/http/sample_format_routes_test.py](acestep/api/http/sample_format_routes_test.py)
- [acestep/api/job_analysis_runtime.py](acestep/api/job_analysis_runtime.py)
- [acestep/api/job_analysis_runtime_test.py](acestep/api/job_analysis_runtime_test.py)
- [acestep/api/jobs/local_cache_updates.py](acestep/api/jobs/local_cache_updates.py)
- [acestep/api/jobs/local_cache_updates_test.py](acestep/api/jobs/local_cache_updates_test.py)
- [acestep/api/route_setup.py](acestep/api/route_setup.py)
- [acestep/api/route_setup_test.py](acestep/api/route_setup_test.py)
- [acestep/api_server.py](acestep/api_server.py)
- [acestep/core/generation/handler/__init__.py](acestep/core/generation/handler/__init__.py)
- [acestep/core/generation/handler/conditioning_text.py](acestep/core/generation/handler/conditioning_text.py)
- [acestep/core/generation/handler/training_preset.py](acestep/core/generation/handler/training_preset.py)
- [acestep/core/generation/handler/training_preset_test.py](acestep/core/generation/handler/training_preset_test.py)
- [acestep/handler.py](acestep/handler.py)
- [acestep/llm_backend_compat.py](acestep/llm_backend_compat.py)
- [acestep/llm_backend_compat_test.py](acestep/llm_backend_compat_test.py)
- [acestep/llm_inference.py](acestep/llm_inference.py)
- [acestep/llm_inference_cfg_fixes_test.py](acestep/llm_inference_cfg_fixes_test.py)
- [acestep/ui/gradio/api/api_routes_resource_test.py](acestep/ui/gradio/api/api_routes_resource_test.py)
- [uv.lock](uv.lock)

</details>



This page provides detailed documentation for all REST API endpoints in the ACE-Step API Server. For information about API architecture and authentication setup, see [API Overview & Authentication](#4.2.1). For details about asynchronous job processing and result caching, see [Job Management & Queuing](#4.2.3).

The API Server exposes primary endpoints for music generation, result querying, LLM utilities, model management, and health monitoring. All endpoints accept JSON or form-encoded requests and return responses in a standardized wrapper format.

---

## Endpoint Overview

The API server provides two categories of endpoints: synchronous utilities and asynchronous generation tasks. The server utilizes a singleton `_JobStore` for tracking task state and a worker system for execution.

Title: API Server Architecture and Flow
```mermaid
graph TB
    subgraph "HTTP Endpoints"
        HEALTH["/health<br/>GET<br/>Health Check"]
        MODELS["/v1/models<br/>GET<br/>List Models"]
        AUDIO["/v1/audio<br/>GET<br/>Download File"]
        SAMPLE["/create_random_sample<br/>POST<br/>Generate Sample Params"]
        FORMAT["/format_input<br/>POST<br/>Enhance Caption/Lyrics"]
        RELEASE["/release_task<br/>POST<br/>Submit Generation Job"]
        QUERY["/query_result<br/>POST<br/>Check Job Status"]
    end
    
    subgraph "Synchronous Responses"
        HEALTH
        MODELS
        AUDIO
        SAMPLE
        FORMAT
    end
    
    subgraph "Asynchronous Job Queue"
        RELEASE --> QUEUE["asyncio.Queue"]
        QUERY --> STORE["_JobStore"]
        QUEUE --> WORKERS["start_worker_tasks"]
        WORKERS --> STORE
    end
    
    subgraph "Authentication"
        AUTH["verify_token_from_request"]
        RELEASE --> AUTH
        QUERY --> AUTH
        SAMPLE --> AUTH
        FORMAT --> AUTH
        MODELS --> AUTH
        AUDIO --> AUTH
    end
    
    subgraph "Backends"
        SAMPLE --> LLM["LLMHandler"]
        FORMAT --> LLM
        RELEASE --> DIT["AceStepHandler"]
        RELEASE --> LLM
    end
```

**Sources:** [acestep/api_server.py:1-14](), [acestep/api/route_setup.py:39-40](), [acestep/api/worker_runtime.py:52-52]()

---

## Standard Response Format

All endpoints return responses wrapped in a consistent structure defined by `_wrap_response()`:

| Field | Type | Description |
|-------|------|-------------|
| `data` | Any | Response payload (endpoint-specific) |
| `code` | int | HTTP status code (200 = success) |
| `error` | string\|null | Error message if request failed |
| `timestamp` | int | Unix timestamp in milliseconds |
| `extra` | null | Reserved for future use |

**Sources:** [acestep/api_server.py:120-128]()

---

## POST /release_task

Submit a music generation task to the asynchronous job queue. Returns immediately with a `task_id` that can be used to query results via `/query_result`.

### Request Model and Parameter Parsing

The endpoint uses `RequestParser` to resolve parameters from the request body, nested `param_obj` JSON, or `metas` dictionaries. It supports extensive aliasing defined in `PARAM_ALIASES` to ensure compatibility with various frontend naming conventions.

Title: Request Parameter Resolution Space
```mermaid
graph LR
    subgraph "Code Entity Space"
        REQ_BODY["HTTP Body"]
        P_PARSER["RequestParser"]
        P_ALIASES["PARAM_ALIASES"]
        G_REQ["GenerateMusicRequest"]
    end

    subgraph "Natural Language Space"
        L_PROMPT["'prompt' / 'caption'"]
        L_DUR["'duration' / 'audio_duration'"]
        L_MODEL["'model' / 'dit_model'"]
    end

    REQ_BODY --> P_PARSER
    P_PARSER -- "looks up" --> P_ALIASES
    P_ALIASES -- "maps" --> L_PROMPT
    P_ALIASES -- "maps" --> L_DUR
    P_ALIASES -- "maps" --> L_MODEL
    P_PARSER -- "populates" --> G_REQ
```

**Sources:** [acestep/api/http/release_task_param_parser.py:9-46](), [acestep/api/http/release_task_request_builder.py:8-104]()

### Core Parameters

The `GenerateMusicRequest` model defines the schema for this endpoint. Note that `vocal_language` defaults to `"en"` and `inference_steps` defaults to `8`.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt` | string | `""` | Text description of music style. Aliases: `caption` |
| `lyrics` | string | `""` | Lyric text with structure tags |
| `thinking` | boolean | `false` | Use 5Hz LM to generate audio codes (planner mode) |
| `sample_mode` | boolean | `false` | Auto-generate all inputs via LLM |
| `task_type` | string | `"text2music"` | Task: `"text2music"`, `"cover"`, `"repaint"`, `"lego"`, etc. |
| `instruction` | string | `DEFAULT_DIT_INSTRUCTION` | Task instruction prompt. |
| `audio_duration` | float | `None` | Target length in seconds. |
| `lm_backend` | string | `"vllm"` | Backend for LM generation (`vllm`, `pt`, or `mlx`). |

**Sources:** [acestep/api/http/release_task_models.py:12-126](), [acestep/api/http/release_task_param_parser.py:9-46](), [acestep/api/http/release_task_request_builder.py:55-87]()

### Audio and Path Validation

For tasks involving reference audio (`reference_audio_path`) or source audio (`src_audio_path`), the server validates paths to prevent traversal attacks via `validate_audio_path`. Uploaded files are persisted to a temporary location using `save_upload_to_temp`.

**Sources:** [acestep/api/http/release_task_audio_paths.py:14-47](), [acestep/api/http/release_task_audio_paths.py:49-93]()

---

## POST /query_result

Batch query the status and results of multiple tasks.

### Response Structure

The response contains a list of job statuses. If a job is successful, the `result` field contains the final payload including generated audio metadata. The `_JobStore` manages the lifecycle and cleanup of these records based on `JOB_STORE_MAX_AGE_SECONDS`.

| Field | Type | Description |
|-------|------|-------------|
| `job_id` | string | Task identifier |
| `status` | string | `"queued"`, `"running"`, `"succeeded"`, `"failed"` |
| `queue_position` | int | Position in queue (0 = running) |
| `result` | dict\|null | Result payload including audio URLs |

**Sources:** [acestep/api_server.py:37-39](), [acestep/api/http/query_result_route.py:1-50](), [acestep/api_server.py:113-113]()

---

## POST /create_random_sample

Generates random music parameters (caption, lyrics, metadata) to help users explore styles.

- **Simple Mode:** Loads a random JSON from the `examples/simple_mode/` directory using `_load_all_examples`.
- **Custom Mode:** Uses the `LLMHandler` to generate a dynamic sample based on a `sample_query`.

**Sources:** [acestep/api_server.py:139-158](), [acestep/api/http/sample_format_routes.py:1-60]()

---

## POST /format_input

Uses the `LLMHandler` to enhance raw user inputs. It applies `format_sample` logic to expand descriptions, detect language, and suggest musical metadata (BPM, Key). During this phase, `LLMHandler` forces `cfg_scale` to `1.0` to ensure Chain-of-Thought reasoning is not distorted.

Title: Input Formatting Logic Flow
```mermaid
graph TB
    subgraph "LLMHandler Logic"
        LLM_H["LLMHandler"]
        CP["MetadataConstrainedLogitsProcessor"]
        FSM["FSM State Machine"]
    end

    subgraph "Processing Steps"
        COT["Chain-of-Thought Reasoning"]
        META["Metadata Inference (BPM/Key)"]
        LYRIC["Lyric Structure Enhancement"]
    end

    LLM_H --> COT
    COT -- "constrained by" --> CP
    CP -- "tracks" --> FSM
    COT --> META
    COT --> LYRIC
```

**Sources:** [acestep/llm_inference.py:48-74](), [acestep/inference.py:96-97](), [acestep/api/http/sample_format_routes.py:62-90](), [acestep/llm_inference_cfg_fixes_test.py:78-88]()

---

## GET /v1/models

Lists available DiT models. The server can be configured with multiple handlers to serve different model variants (e.g., Turbo vs Base). It returns names resolved by `_get_model_name`.

**Sources:** [acestep/api/job_model_selection.py:15-44](), [acestep/api_server.py:55-55]()

---

## GET /v1/audio

Downloads generated audio files.
- Validates that the requested path is within the allowed temporary audio directory via `validate_audio_path`.
- Returns the file with appropriate media headers using `_path_to_audio_url` logic for path mapping.

**Sources:** [acestep/api/http/audio_route.py:1-39](), [acestep/api_server.py:200-202]()

---

## Utility Endpoints

### GET /health
Returns basic service status and version information.

**Sources:** [acestep/api_server.py:10-10]()

### Training Preset Management
The API supports switching the runtime to a training-safe preset via `switch_to_training_preset`, which re-initializes the service with quantization disabled to ensure weight compatibility for LoRA/SFT training.

**Sources:** [acestep/core/generation/handler/training_preset.py:9-41]()

---

# Page: Job Management & Queuing

# Job Management & Queuing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/api/http/model_init_service.py](acestep/api/http/model_init_service.py)
- [acestep/api/http/model_init_service_test.py](acestep/api/http/model_init_service_test.py)
- [acestep/api/http/model_service_routes.py](acestep/api/http/model_service_routes.py)
- [acestep/api/http/model_service_routes_http_test.py](acestep/api/http/model_service_routes_http_test.py)
- [acestep/api/http/model_service_routes_test.py](acestep/api/http/model_service_routes_test.py)
- [acestep/api/http/reinitialize_route.py](acestep/api/http/reinitialize_route.py)
- [acestep/api/http/reinitialize_route_http_test.py](acestep/api/http/reinitialize_route_http_test.py)
- [acestep/api/http/reinitialize_route_test.py](acestep/api/http/reinitialize_route_test.py)
- [acestep/api/job_generation_setup.py](acestep/api/job_generation_setup.py)
- [acestep/api/job_generation_setup_test.py](acestep/api/job_generation_setup_test.py)
- [acestep/api/job_llm_preparation.py](acestep/api/job_llm_preparation.py)
- [acestep/api/job_llm_preparation_test.py](acestep/api/job_llm_preparation_test.py)
- [acestep/api/job_model_selection.py](acestep/api/job_model_selection.py)
- [acestep/api/job_model_selection_test.py](acestep/api/job_model_selection_test.py)
- [acestep/api/job_result_payload.py](acestep/api/job_result_payload.py)
- [acestep/api/job_result_payload_test.py](acestep/api/job_result_payload_test.py)
- [acestep/api/job_runtime_state.py](acestep/api/job_runtime_state.py)
- [acestep/api/job_runtime_state_test.py](acestep/api/job_runtime_state_test.py)
- [acestep/api/jobs/test_fakes.py](acestep/api/jobs/test_fakes.py)
- [acestep/api/jobs/worker_loops.py](acestep/api/jobs/worker_loops.py)
- [acestep/api/jobs/worker_loops_test.py](acestep/api/jobs/worker_loops_test.py)
- [acestep/api/lifespan_runtime.py](acestep/api/lifespan_runtime.py)
- [acestep/api/startup_model_init.py](acestep/api/startup_model_init.py)
- [acestep/api/startup_model_init_test.py](acestep/api/startup_model_init_test.py)
- [acestep/api/train_api_service_http_test.py](acestep/api/train_api_service_http_test.py)
- [acestep/core/generation/handler/conditioning_target.py](acestep/core/generation/handler/conditioning_target.py)
- [acestep/core/generation/handler/vae_decode_chunks.py](acestep/core/generation/handler/vae_decode_chunks.py)
- [acestep/null_duration_fixes_test.py](acestep/null_duration_fixes_test.py)

</details>



This page documents the asynchronous job queue system used by the REST API Server to handle music generation requests. The architecture enables non-blocking task submission, background processing, and result retrieval for concurrent clients.

**Scope**: This page covers the job store architecture, worker task lifecycles, job status transitions, and the async request handling flow. For endpoint-specific documentation, see page 4.2.2.

---

## Overview

The job management system is built around an asynchronous producer-consumer pattern. When a client submits a generation request, the server returns a unique `job_id` and queues the task. Dedicated worker loops then process these jobs in the background, updating a centralized job store and an optional persistent cache.

**Key Architectural Components**:
- **Job Store**: An in-memory repository (often referenced as `store` in the API routes) that tracks the live state, status, and result of every request [acestep/api/jobs/worker_loops.py:34-34]().
- **Worker Loops**: Async coroutines (`process_queue_item`) that pull tasks from the `job_queue` and manage their execution lifecycle [acestep/api/jobs/worker_loops.py:10-13]().
- **Generation Setup**: A dedicated assembly layer (`build_generation_setup`) that transforms raw API requests into structured `GenerationParams` and `GenerationConfig` objects [acestep/api/job_generation_setup.py:99-120]().
- **Result Payload Builder**: A normalization layer (`build_generation_success_response`) that prepares final outputs, handles metadata scrubbing, and generates user-facing URLs [acestep/api/job_result_payload.py:54-69]().
- **Lazy Initialization**: A safety mechanism (`ensure_models_initialized`) that ensures models are loaded on the first request without blocking the event loop [acestep/api/job_runtime_state.py:12-28]().

Sources: [acestep/api/jobs/worker_loops.py:10-13](), [acestep/api/job_generation_setup.py:99-120](), [acestep/api/job_result_payload.py:54-69](), [acestep/api/job_runtime_state.py:12-28]()

---

## Job Lifecycle & State Transitions

Jobs transition through a series of states from submission to completion. The system uses a `process_queue_item` helper to orchestrate these transitions and ensure cleanup.

### Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Queued: "POST /release_task"
    Queued --> Running: "Worker picks from asyncio.Queue"
    Running --> Succeeded: "Generation successful"
    Running --> Failed: "Runtime Error / Exception"
    Succeeded --> [*]: "Cleanup & Result Cached"
    Failed --> [*]: "Cleanup & Error Logged"

    note right of Running
        Status updated in store
        app_state.pending_ids updated
    end note

    note right of Succeeded
        store.mark_succeeded()
        update_terminal_job_cache()
        cleanup_job_temp_files()
    end note
```

**Key Transitions**:
1. **Queued**: The job is assigned a `job_id` and placed into the `job_queue`.
2. **Running**: The worker invokes `process_queue_item`, which marks the job as "running" in the store and executes the generation function [acestep/api/jobs/worker_loops_test.py:27-33]().
3. **Terminal States**: Upon completion, the worker sends a `{"type": "result"}` or `{"type": "error"}` message to the job's internal `progress_queue` [acestep/api/jobs/worker_loops_test.py:62-65]().
4. **Cleanup**: Temporary files (like uploaded reference audio) are deleted via `cleanup_job_temp_files` [acestep/api/job_runtime_state.py:73-82](). Completed jobs are eventually purged from memory by `run_job_store_cleanup_loop` [acestep/api/jobs/worker_loops.py:12-13]().

Sources: [acestep/api/jobs/worker_loops.py:10-13](), [acestep/api/job_runtime_state.py:73-88](), [acestep/api/jobs/worker_loops_test.py:19-71]()

---

## Core Implementation Entities

### Generation Setup Assembly
The `build_generation_setup` function is the primary entry point for converting API requests into engine-compatible parameters. It handles complex logic such as instruction templating for specific tasks like "complete" or "extract".

| Feature | Implementation Detail | Code Reference |
| :--- | :--- | :--- |
| **Instruction Resolution** | Injects `{TRACK_CLASSES}` or `{TRACK_NAME}` into prompts based on task type. | [acestep/api/job_generation_setup.py:25-67]() |
| **Auto-Duration** | Uses `_AUTO_DURATION_SENTINEL` (-1.0) to trigger LM auto-calculation. | [acestep/api/job_generation_setup.py:14-14]() |
| **Seed Resolution** | Parses comma-separated strings into `list[int]`, filtering invalid values. | [acestep/api/job_generation_setup.py:70-96]() |
| **Instrumental Detection** | Automatically sets the `instrumental` flag based on the presence of lyrics. | [acestep/api/job_generation_setup.py:163-163]() |

Sources: [acestep/api/job_generation_setup.py:99-152](), [acestep/api/job_generation_setup_test.py:48-81](), [acestep/api/job_generation_setup.py:14-14]()

### Worker & Cleanup Loops
The system maintains background loops to manage the queue and maintain system health.

**Component Association Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["User Generation Request"]
        STATUS["'What is my job status?'"]
        CLEAN["'Remove old results'"]
    end

    subgraph "Code Entity Space"
        SETUP["build_generation_setup()"]
        WORKER["process_queue_item()"]
        STORE["Job Store (store.py)"]
        CLEANUP["run_job_store_cleanup_loop()"]
        INIT["ensure_models_initialized()"]
    end

    REQ --> INIT
    INIT --> SETUP
    SETUP --> WORKER
    WORKER --> STORE
    STATUS --> STORE
    CLEAN --> CLEANUP
    CLEANUP --> STORE
```

- **`process_queue_item`**: Manages the execution of a single job, including success/failure notification and queue bookkeeping (`task_done`) [acestep/api/jobs/worker_loops_test.py:19-71]().
- **`run_job_store_cleanup_loop`**: Periodically purges old job records from memory to prevent leaks. It logs cleanup statistics and handles errors gracefully [acestep/api/jobs/worker_loops.py:12-13]().

Sources: [acestep/api/jobs/worker_loops_test.py:19-71](), [acestep/api/jobs/worker_loops_test.py:127-158](), [acestep/api/jobs/worker_loops.py:10-13]()

---

## Specialized Handling

### Auto-Duration Logic
To prevent crashes and enable flexible song lengths, the system implements a sentinel-based flow.
1. `build_generation_setup` detects `None` or `0` duration and sets it to `_AUTO_DURATION_SENTINEL` (-1.0) [acestep/api/job_generation_setup.py:168-168]().
2. The `LLMHandler` uses this sentinel in `_compute_max_new_tokens` to cap fallbacks at `DURATION_MAX` if no duration is predicted [acestep/null_duration_fixes_test.py:49-54]().
3. `normalize_metas` ensures these internal sentinels are scrubbed (replaced with "N/A") before returning the result to the user [acestep/api/job_result_payload.py:23-27]().

Sources: [acestep/api/job_generation_setup.py:168-168](), [acestep/api/job_result_payload.py:8-32](), [acestep/null_duration_fixes_test.py:49-54](), [acestep/api/job_generation_setup.py:14-14]()

### Model Initialization & Device Safety
The system uses an asynchronous lock and thread pool executor to handle model loading:
- **Lazy Loading**: If `ACESTEP_NO_INIT` is enabled, `ensure_models_initialized` loads models on the first request [acestep/api/job_runtime_state.py:12-28]().
- **Non-Blocking**: Initialization is offloaded to `app_state.executor` using `loop.run_in_executor` so the event loop doesn't freeze [acestep/api/job_runtime_state.py:67-70]().
- **Slot Management**: The API supports up to 3 DiT handler slots (`handler`, `handler2`, `handler3`) allowing different model configurations to coexist [acestep/api/http/model_init_service.py:15-52]().

Sources: [acestep/api/job_runtime_state.py:12-71](), [acestep/api/http/model_init_service.py:15-52]()

---

## Result Payload Construction

Successful jobs are processed through `build_generation_success_response` to create a standardized API response.

**Data Flow: Code Entities to Response**
```mermaid
graph LR
    subgraph "Internal GenerationResult"
        AUDIOS["result.audios (List)"]
        LM_META["result.extra_outputs['lm_metadata']"]
        TIME["result.extra_outputs['time_costs']"]
    end

    subgraph "Payload Helpers (job_result_payload.py)"
        NORM["normalize_metas()"]
        SUCCESS["build_generation_success_response()"]
    end

    subgraph "API Client Response"
        FINAL["JSON Payload"]
    end

    AUDIOS --> SUCCESS
    LM_META --> NORM
    NORM --> SUCCESS
    TIME --> SUCCESS
    SUCCESS --> FINAL
```

- **Metadata Normalization**: `normalize_metas` ensures keys like `keyscale` and `timesignature` are consistent and scrubs internal sentinels [acestep/api/job_result_payload.py:8-32]().
- **Generation Info**: The `build_generation_info` helper aggregates time costs, seed values, and model names into a descriptive block [acestep/api/job_result_payload.py:105-111]().
- **Audio URL Mapping**: Local filesystem paths are converted into downloadable URLs via a `path_to_audio_url` callback [acestep/api/job_result_payload.py:114-116]().

Sources: [acestep/api/job_result_payload.py:54-137](), [acestep/api/job_result_payload.py:8-32](), [acestep/api/job_result_payload.py:105-111]()

---

# Page: OpenRouter API

# OpenRouter API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/api/job_generation_runtime.py](acestep/api/job_generation_runtime.py)
- [acestep/api/llm_generation_inputs.py](acestep/api/llm_generation_inputs.py)
- [acestep/openrouter_adapter.py](acestep/openrouter_adapter.py)
- [acestep/openrouter_models.py](acestep/openrouter_models.py)
- [docs/en/Openrouter_API_DOC.md](docs/en/Openrouter_API_DOC.md)
- [docs/ja/Openrouter_API_DOC.md](docs/ja/Openrouter_API_DOC.md)
- [docs/ko/Openrouter_API_DOC.md](docs/ko/Openrouter_API_DOC.md)
- [docs/zh/Openrouter_API_DOC.md](docs/zh/Openrouter_API_DOC.md)
- [openrouter/__init__.py](openrouter/__init__.py)
- [openrouter/client_test.py](openrouter/client_test.py)
- [openrouter/openrouter_api_server.py](openrouter/openrouter_api_server.py)
- [openrouter/stress_test.py](openrouter/stress_test.py)
- [run_openrouter_api_server.sh](run_openrouter_api_server.sh)

</details>



The OpenRouter API provides an OpenAI Chat Completions-compatible interface for ACE-Step 1.5, allowing developers to integrate programmatic music generation into existing LLM-based workflows. This server wraps the core generation pipeline into a standard RESTful API that supports both streaming and non-streaming responses, multi-modal inputs (text + audio), and detailed musical metadata return.

## System Architecture

The OpenRouter API server is built on FastAPI and acts as a translation layer between OpenAI-style JSON requests and the internal ACE-Step `GenerationParams`. It utilizes a unified task queue to ensure thread-safe GPU scheduling alongside the main REST API and Gradio UI.

### Data Flow: Request to Audio

The following diagram illustrates how a Chat Completion request is parsed, processed by the internal handlers, and returned as audio data.

**OpenRouter Request Processing Flow**

```mermaid
graph TD
    User["Client (OpenRouter Protocol)"] -- "POST /v1/chat/completions" --> Server["openrouter_api_server.py"]
    Server -- "parse messages" --> Parser["_parse_messages (openrouter_adapter.py)"]
    
    subgraph ParsingLogic ["Message Parsing Logic"]
        Parser -- "extract base64" --> AudioExt["_materialize_audio_files"]
        Parser -- "regex tags" --> TagExt["_extract_tagged_content"]
    end

    AudioExt -- "Temp Files" --> GenParams["GenerationParams (acestep/inference.py)"]
    TagExt -- "Prompt/Lyrics" --> GenParams
    
    GenParams -- "Task Queue" --> Handler["AceStepHandler (acestep/handler.py)"]
    Handler -- "Inference" --> Result["GenerationResult"]
    
    Result -- "Format" --> Response["ChatCompletionResponse"]
    Response -- "Base64 Audio" --> User
```
Sources: `[openrouter/openrouter_api_server.py:1-12]()`, `[acestep/openrouter_adapter.py:1-12]()`, `[acestep/openrouter_adapter.py:149-168]()`, `[acestep/openrouter_adapter.py:179-201]()`

## API Endpoints

The server exposes standard endpoints required for OpenAI client compatibility.

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/v1/chat/completions` | `POST` | Primary generation endpoint. Supports text, audio input, and streaming. |
| `/v1/models` | `GET` | Returns available ACE-Step models and their capabilities. |
| `/health` | `GET` | Returns service status and version information. |

Sources: `[openrouter/openrouter_api_server.py:5-8]()`, `[docs/en/Openrouter_API_DOC.md:13-15]()`

## Authentication

If the `OPENROUTER_API_KEY` environment variable is set, the server enforces Bearer token authentication.

*   **Header:** `Authorization: Bearer <your-api-key>`
*   **Implementation:** The `verify_api_key` function in `openrouter_api_server.py` checks the `Authorization` header against the globally set `_api_key`.

Sources: `[openrouter/openrouter_api_server.py:78-94]()`, `[docs/en/Openrouter_API_DOC.md:24-32]()`

## Generation Modes & Logic

The API intelligently determines the generation task based on the content of the `messages` array or explicit flags in the `ChatCompletionRequest`.

### 1. Input Modes
*   **Tagged Mode:** Uses `<prompt>` and `<lyrics>` tags within the message content for explicit control. Parsed via `_extract_tagged_content` `[acestep/openrouter_adapter.py:179-201]()`.
*   **Sample Mode:** Triggered by `sample_mode: true`. The user message is treated as a high-level query, and the LLM generates the detailed prompt and lyrics automatically via `prepare_llm_generation_inputs` `[acestep/api/llm_generation_inputs.py:118-146]()`.
*   **Natural Language Mode:** If no tags are found and the text doesn't look like lyrics (checked via `_looks_like_lyrics` `[acestep/openrouter_adapter.py:203-224]()`), it is used directly as a music description.

### 2. Multi-modal Support
The API supports `input_audio` within the message content for tasks like **Cover** or **Repaint**. Audio data must be provided as a Base64-encoded string in the `AudioInputContent` model `[acestep/openrouter_models.py:17-21]()`.

**Code Entity Mapping: Request to Logic**

```mermaid
graph LR
    subgraph Request ["ChatCompletionRequest (acestep/openrouter_models.py)"]
        R_SM["sample_mode"]
        R_LY["lyrics"]
        R_TT["task_type"]
    end

    subgraph Adapter ["Adapter Logic (acestep/openrouter_adapter.py)"]
        F_LL["_looks_like_lyrics"]
        F_ETC["_extract_tagged_content"]
    end

    subgraph Internal ["Internal Handler (acestep/handler.py)"]
        H_GEN["generate_music"]
    end

    R_SM -->|True| H_GEN
    R_LY -->|Bypass Parsing| H_GEN
    F_ETC -->|Parsed Prompt| H_GEN
    F_LL -->|Heuristic Check| H_GEN
```
Sources: `[acestep/openrouter_models.py:58-111]()`, `[acestep/openrouter_adapter.py:179-201]()`, `[acestep/openrouter_adapter.py:203-224]()`, `[docs/en/Openrouter_API_DOC.md:80-84]()`

## Programmatic Usage

### Non-Streaming Usage (Python)
The response contains audio data in a Base64-encoded Data URL within the `audio` field of the message. The `save_audio` function in `client_test.py` demonstrates how to decode this.

```python
import base64
import requests

payload = {
    "model": "acemusic/acestep-v15-turbo",
    "messages": [{"role": "user", "content": "A high-energy techno track"}],
    "audio_config": {"duration": 30}
}

response = requests.post("http://localhost:8002/v1/chat/completions", json=payload).json()
audio_url = response["choices"][0]["message"]["audio"][0]["audio_url"]["url"]
b64_data = audio_url.split(",")[1]
with open("output.mp3", "wb") as f:
    f.write(base64.b64decode(b64_data))
```
Sources: `[docs/en/Openrouter_API_DOC.md:171-181]()`, `[openrouter/client_test.py:71-89]()`

### Server Deployment
The server is typically launched using `run_openrouter_api_server.sh`, which starts Uvicorn with `workers=1` to ensure memory queue integrity.

```bash
# Launching the server
./run_openrouter_api_server.sh
```
Sources: `[run_openrouter_api_server.sh:21-27]()`

## Technical Implementation Details

### Model Management
Available models are defined in the server constants. The default model is `acemusic/acestep-v15-turbo` `[openrouter/openrouter_api_server.py:56]()`. The `/v1/models` endpoint returns a `ModelsResponse` containing modality and pricing info `[acestep/openrouter_models.py:173-182]()`.

### Audio Conversion
The adapter handles the conversion of internal file paths to Base64 URLs using the `_audio_to_base64_url` helper in `acestep/openrouter_adapter.py`, which supports multiple MIME types including `audio/mpeg` and `audio/wav` `[acestep/openrouter_adapter.py:70-89]()`.

### Sequential Generation (MPS)
For Apple Silicon (MPS) devices, the server handles sequential generation for batches when performing `cover` tasks to manage memory constraints via `run_generation_with_optional_sequential_cover_mode` `[acestep/api/job_generation_runtime.py:8-42]()`.

Sources: `[openrouter/openrouter_api_server.py:56-64]()`, `[acestep/openrouter_adapter.py:70-89]()`, `[acestep/openrouter_models.py:153-170]()`, `[acestep/api/job_generation_runtime.py:44-52]()`

---

# Page: CLI Wizard

# CLI Wizard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [acestep/core/generation/handler/init_service.py](acestep/core/generation/handler/init_service.py)
- [acestep/core/generation/handler/init_service_catalog.py](acestep/core/generation/handler/init_service_catalog.py)
- [acestep/core/generation/handler/init_service_loader.py](acestep/core/generation/handler/init_service_loader.py)
- [acestep/core/generation/handler/init_service_memory_basic.py](acestep/core/generation/handler/init_service_memory_basic.py)
- [acestep/core/generation/handler/init_service_memory_transfer.py](acestep/core/generation/handler/init_service_memory_transfer.py)
- [acestep/core/generation/handler/init_service_offload_context.py](acestep/core/generation/handler/init_service_offload_context.py)
- [acestep/core/generation/handler/init_service_orchestrator.py](acestep/core/generation/handler/init_service_orchestrator.py)
- [acestep/core/generation/handler/init_service_setup.py](acestep/core/generation/handler/init_service_setup.py)
- [acestep/core/generation/handler/init_service_test.py](acestep/core/generation/handler/init_service_test.py)
- [acestep/launcher_compat.py](acestep/launcher_compat.py)
- [acestep/ui/gradio/api/api_routes.py](acestep/ui/gradio/api/api_routes.py)
- [cli.py](cli.py)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/en/CLI.md](docs/en/CLI.md)
- [docs/en/INSTALL.md](docs/en/INSTALL.md)
- [docs/en/UI_SUPPORT.md](docs/en/UI_SUPPORT.md)
- [docs/ja/INSTALL.md](docs/ja/INSTALL.md)
- [docs/zh/INSTALL.md](docs/zh/INSTALL.md)
- [start_api_server_rocm.bat](start_api_server_rocm.bat)

</details>



The CLI Wizard is an interactive command-line interface provided by `cli.py` that allows users to select tasks, configure models, and perform music generation without the Gradio web UI. It serves as a guided entry point for terminal-based operations, handling environment setup, model downloading, and generation parameters through a series of interactive prompts.

Sources: [cli.py:1-70]()

## Implementation Overview

The CLI Wizard acts as a wrapper around the `AceStepHandler` and `LLMHandler` classes. It manages the lifecycle of a generation session by:
1.  **Environment Initialization**: Loading `.env` files and clearing proxy settings that might interfere with model downloads [cli.py:11-29]().
2.  **Configuration**: Prompting the user for hardware settings (device, quantization, offloading) and model paths.
3.  **Task Selection**: Offering a menu of supported tasks (Text-to-Music, Cover, Repaint, etc.) [cli.py:198-216]().
4.  **Inference Execution**: Orchestrating the call to `generate_music` or specialized functions like `create_sample` [cli.py:67-67]().

### Key Functions and Classes

| Code Entity | Role |
|:---|:---|
| `cli.py` | Main entry point for the interactive wizard. |
| `_configure_logging` | Customizes `loguru` output to suppress verbose audio tokens and duplicate DiT prompts [cli.py:31-63](). |
| `_prompt_choice_from_list` | Utility for presenting numbered menus to the user [cli.py:188-216](). |
| `_parse_description_hints` | Extracts language codes and instrumental flags from natural language descriptions [cli.py:104-152](). |
| `AceStepHandler` | The core engine used for DiT synthesis and model management [acestep/core/generation/handler/init_service.py:13-23](). |
| `LLMHandler` | The language model backend used for Chain-of-Thought reasoning [cli.py:66-66](). |

Sources: [cli.py:31-67](), [cli.py:104-152](), [cli.py:188-216]()

## Data Flow: From Prompt to Audio

The following diagram illustrates how the CLI Wizard bridges user input in "Natural Language Space" to the "Code Entity Space" of the generation pipeline.

### CLI Wizard Data Flow
```mermaid
graph TD
    User["User (Terminal)"] -- "Input Strings" --> Wizard["cli.py"]
    
    subgraph "Natural Language Space"
        Wizard -- "Prompt for Task" --> Task["Task Selection"]
        Wizard -- "Prompt for Style" --> Desc["Natural Language Description"]
    end

    subgraph "Code Entity Space"
        Task -- "Maps to" --> GenParams["GenerationParams (acestep/inference.py)"]
        Desc -- "_parse_description_hints" --> Hints["Language/Instrumental Flags"]
        
        Wizard -- "initialize_service" --> Handler["AceStepHandler (acestep/core/generation/handler/init_service.py)"]
        Wizard -- "LLMHandler" --> LLM["LLMHandler (acestep/llm_inference.py)"]
        
        GenParams --> Pipeline["generate_music (acestep/inference.py)"]
        Handler --> Pipeline
        LLM --> Pipeline
        
        Pipeline -- "Audio Tensors" --> Saver["AudioSaver (acestep/audio_utils.py)"]
    end
    
    Saver -- ".wav / .mp3" --> User
```
Sources: [cli.py:65-67](), [cli.py:104-152](), [acestep/core/generation/handler/init_service_orchestrator.py:48-61]()

## Model and Hardware Configuration

The wizard performs an automated check for hardware compatibility before loading models. It leverages `gpu_config.py` to determine the appropriate "Tier" for the detected VRAM and suggests defaults for quantization and CPU offloading [cli.py:69-70]().

The `initialize_service` method in `InitServiceOrchestratorMixin` handles the actual loading, including device resolution, dtype selection (e.g., `bfloat16` for Ampere+ CUDA or `float32` for ROCm by default), and quantization application via `torchao` [acestep/core/generation/handler/init_service_orchestrator.py:48-180]().

### Initialization Logic
```mermaid
sequenceDiagram
    participant CLI as cli.py
    participant GPU as gpu_config.py
    participant Downloader as model_downloader.py
    participant Handler as AceStepHandler

    CLI->>GPU: get_gpu_config()
    GPU-->>CLI: returns VRAM Tier (1-Unlimited)
    CLI->>CLI: Suggest defaults (Quantization, Offload)
    CLI->>Downloader: get_checkpoints_dir()
    Downloader-->>CLI: returns Path
    CLI->>Handler: initialize_service(device, config_path, ...)
    Handler->>Handler: _resolve_initialize_device(device)
    Handler->>Downloader: _ensure_models_present(checkpoint_path, ...)
    Downloader-->>Handler: Weights verified/downloaded
    Handler->>Handler: _load_main_model_from_checkpoint(...)
    Handler-->>CLI: Service Ready
```
Sources: [cli.py:69-70](), [cli.py:101-101](), [acestep/core/generation/handler/init_service_orchestrator.py:48-180](), [acestep/core/generation/handler/init_service_setup.py:14-56]()

## Memory and Offload Management

The CLI Wizard supports aggressive memory management for low-VRAM environments. When `offload_to_cpu` is enabled, the `InitServiceOffloadContextMixin` provides a context manager `_load_model_context` that moves models to the target device only when needed and returns them to CPU immediately after [acestep/core/generation/handler/init_service_offload_context.py:13-86]().

| Feature | Implementation | Source |
|:---|:---|:---|
| **CPU Offloading** | `_move_module_recursive` handles manual parameter moves | [acestep/core/generation/handler/init_service_memory_transfer.py:69-138]() |
| **Quantization** | `_apply_dit_quantization` uses `torchao` linear filters | [acestep/core/generation/handler/init_service_loader.py:92-113]() |
| **OS Memory Trim** | `_apply_malloc_mmap_threshold` sets `M_MMAP_THRESHOLD` on Linux | [acestep/core/generation/handler/init_service_memory_basic.py:31-54]() |
| **RSS Monitoring** | `_get_rss_mb` probes system memory usage | [acestep/core/generation/handler/init_service_memory_basic.py:161-180]() |

Sources: [acestep/core/generation/handler/init_service_offload_context.py:13-86](), [acestep/core/generation/handler/init_service_memory_basic.py:31-54]()

## Task-Specific Prompting

The CLI Wizard dynamically adjusts its input requirements based on the selected task.

| Task | Required Inputs | Code Reference |
|:---|:---|:---|
| **Simple Mode** | Natural language description only | `cli.py` (Interactive prompts) |
| **Sample Mode** | Description, optional lyrics, duration | `create_sample` in `acestep/inference.py` |
| **Cover Mode** | Reference audio path, target description | `cli.py` (Interactive prompts) |
| **Repaint** | Source audio, start/end time, target prompt | `cli.py` (Interactive prompts) |

### Language Detection Logic
When a user provides a description, `_parse_description_hints` uses a mapping to detect the target language (e.g., "chinese" -> "zh") and whether the track should be instrumental. This is used to populate `GenerationParams` before they are sent to the `LLMHandler` for expansion [cli.py:104-152]().

Sources: [cli.py:104-152](), [cli.py:73-86]()

## Model Code Synchronization
A critical feature of the initialization process within the CLI (and the wider system) is the synchronization of model code. During `initialize_service`, the handler calls `_sync_model_code_if_needed` to ensure the local checkpoint directory contains the authoritative `.py` files from the repository, preventing version mismatch issues with HuggingFace downloads [acestep/core/generation/handler/init_service_orchestrator.py:153-153]().

Sources: [acestep/core/generation/handler/init_service_orchestrator.py:153-153]()

---

# Page: Streamlit UI & Studio HTML

# Streamlit UI & Studio HTML

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [acestep/ui/gradio/api/api_routes.py](acestep/ui/gradio/api/api_routes.py)
- [acestep/ui/gradio/events/results/generation_task_type.py](acestep/ui/gradio/events/results/generation_task_type.py)
- [acestep/ui/gradio/events/results/generation_task_type_test.py](acestep/ui/gradio/events/results/generation_task_type_test.py)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/en/API.md](docs/en/API.md)
- [docs/en/GRADIO_GUIDE.md](docs/en/GRADIO_GUIDE.md)
- [docs/en/INFERENCE.md](docs/en/INFERENCE.md)
- [docs/en/INSTALL.md](docs/en/INSTALL.md)
- [docs/en/UI_SUPPORT.md](docs/en/UI_SUPPORT.md)
- [docs/en/ace_step_musicians_guide.md](docs/en/ace_step_musicians_guide.md)
- [docs/ja/API.md](docs/ja/API.md)
- [docs/ja/GRADIO_GUIDE.md](docs/ja/GRADIO_GUIDE.md)
- [docs/ja/INFERENCE.md](docs/ja/INFERENCE.md)
- [docs/ja/INSTALL.md](docs/ja/INSTALL.md)
- [docs/zh/API.md](docs/zh/API.md)
- [docs/zh/GRADIO_GUIDE.md](docs/zh/GRADIO_GUIDE.md)
- [docs/zh/INFERENCE.md](docs/zh/INFERENCE.md)
- [docs/zh/INSTALL.md](docs/zh/INSTALL.md)
- [start_api_server_rocm.bat](start_api_server_rocm.bat)

</details>





ACE-Step 1.5 previously included experimental interfaces designed for users seeking a more structured, DAW-like experience or a lightweight frontend-only interaction model. As of the current version, the project has consolidated its UI surface area to focus on the **Gradio Web UI** as the primary product interface, while maintaining robust **REST API** support for custom frontends.

## Status of Alternative Interfaces

Based on the current support boundary, the experimental prototypes have been removed or deprecated to prevent duplication of product responsibilities (such as model caching and project storage) across multiple frontends.

| Surface | File Path | Status | Notes |
| :--- | :--- | :--- | :--- |
| **Gradio Web UI** | `acestep/acestep_v15_pipeline.py` | **Primary** | Main interactive surface for generation, editing, and training. |
| **Streamlit UI** | `acestep/ui/streamlit` | **Removed** | Prototype removed to consolidate UI logic and model management. |
| **Static Studio HTML**| `ui/studio.html` | **Removed** | Experimental frontend-only prototype removed. |
| **Gradio API** | [acestep/ui/gradio/api/api_routes.py:1-4]() | **Supported** | API routes hosted alongside Gradio for local integrations. |

Sources: [docs/en/UI_SUPPORT.md:9-19]()

---

## Integration Architecture

Although the specific Streamlit and HTML Studio files have been removed from the core distribution to simplify maintenance, the **REST API** remains the bridge for any alternative UI implementation. The data flow follows a specific lifecycle managed by the `api_routes.py` and `api_server.py`.

### Code Entity Data Flow
The following diagram illustrates how an external UI (like the former Streamlit or HTML Studio) bridges the "Natural Language Space" to the "Code Entity Space" via the FastAPI infrastructure.

"External UI to Code Entity Mapping"
```mermaid
graph TD
    subgraph "External_UI_Space"
        A["User_Prompt"] -- "Natural Language" --> B["JSON_Payload"]
    end

    subgraph "FastAPI_Interface [acestep/ui/gradio/api/api_routes.py]"
        B -- "POST" --> C["/release_task"]
        D["Polling_Loop"] -- "GET" --> E["/query_result"]
    end

    subgraph "Logic_Engine [acestep/inference.py]"
        C --> F["generate_music"]
        F --> G["AceStepHandler [acestep/handler.py]"]
        F --> H["LLMHandler [acestep/llm_inference.py]"]
        G --> I["GenerationResult"]
        I --> J["store_result"]
    end

    J --> E
    E --> D
```
Sources: [acestep/ui/gradio/api/api_routes.py:190-200](), [docs/en/INFERENCE.md:81-91](), [docs/en/API.md:9-13]()

---

## API-Based Interface Capabilities

Any alternative UI utilizing the ACE-Step backend relies on the unified response format and task management system.

### Task Management Lifecycle
1.  **Submission:** Call `POST /release_task` to submit `GenerationParams`. [docs/en/API.md:111-115]()
2.  **Processing:** The backend invokes `generate_music` which coordinates the `AceStepHandler` (DiT) and `LLMHandler` (LM). [docs/en/INFERENCE.md:84-91]()
3.  **Persistence:** Results are stored in a local cache (e.g., `diskcache`) keyed by a `task_id`. [acestep/ui/gradio/api/api_routes.py:101-110]()
4.  **Retrieval:** The UI polls `POST /query_result` until the status code changes from `0` (running) to `1` (succeeded). [docs/en/API.md:99-107]()

### Supported Task Types for Studio Workflows
Alternative interfaces can implement DAW-like features by leveraging specific task types:

| Task Type | Backend Entity | Use Case |
| :--- | :--- | :--- |
| `repaint` | `AceStepHandler` | Selective local audio editing/regeneration. |
| `remix` | `AceStepHandler` | Style transfer while keeping melodic structure. |
| `lego` | `AceStepHandler` | Multi-track layering (Base model only). |
| `complete` | `AceStepHandler` | Adding accompaniment to existing tracks. |

Sources: [docs/en/GRADIO_GUIDE.md:142-175](), [docs/en/ace_step_musicians_guide.md:77-91]()

---

## Technical Implementation Details

### Result Storage and Access
The API routes use a `diskcache` backend to ensure that generated assets are persistent across sessions, which is critical for Studio-style interfaces that manage "projects."

- **Cache Location:** `.cache/api_results` [acestep/ui/gradio/api/api_routes.py:104-105]()
- **Expiration:** 7 days [acestep/ui/gradio/api/api_routes.py:112]()
- **Storage Function:** `store_result(task_id, result, status)` [acestep/ui/gradio/api/api_routes.py:166-179]()

### Authentication
For interfaces acting as remote clients, the API supports two authentication methods:
1.  **Body Token:** Including `ai_token` in the JSON request. [docs/en/API.md:42-50]()
2.  **Header:** Using the `Authorization: Bearer <key>` header. [docs/en/API.md:52-59]()

Sources: [acestep/ui/gradio/api/api_routes.py:52-80](), [docs/en/API.md:34-60]()

---

# Page: Generation Features

# Generation Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/core/generation/handler/generate_music.py](acestep/core/generation/handler/generate_music.py)
- [acestep/core/generation/handler/generate_music_execute.py](acestep/core/generation/handler/generate_music_execute.py)
- [acestep/core/generation/handler/generate_music_execute_test.py](acestep/core/generation/handler/generate_music_execute_test.py)
- [acestep/core/generation/handler/generate_music_request.py](acestep/core/generation/handler/generate_music_request.py)
- [acestep/core/generation/handler/generate_music_request_test.py](acestep/core/generation/handler/generate_music_request_test.py)
- [acestep/core/generation/handler/service_generate.py](acestep/core/generation/handler/service_generate.py)
- [acestep/core/generation/handler/service_generate_execute.py](acestep/core/generation/handler/service_generate_execute.py)
- [acestep/inference.py](acestep/inference.py)
- [acestep/ui/gradio/events/results/generation_task_type.py](acestep/ui/gradio/events/results/generation_task_type.py)
- [acestep/ui/gradio/events/results/generation_task_type_test.py](acestep/ui/gradio/events/results/generation_task_type_test.py)
- [docs/en/API.md](docs/en/API.md)
- [docs/en/GRADIO_GUIDE.md](docs/en/GRADIO_GUIDE.md)
- [docs/en/INFERENCE.md](docs/en/INFERENCE.md)
- [docs/en/ace_step_musicians_guide.md](docs/en/ace_step_musicians_guide.md)
- [docs/ja/API.md](docs/ja/API.md)
- [docs/ja/GRADIO_GUIDE.md](docs/ja/GRADIO_GUIDE.md)
- [docs/ja/INFERENCE.md](docs/ja/INFERENCE.md)
- [docs/zh/API.md](docs/zh/API.md)
- [docs/zh/GRADIO_GUIDE.md](docs/zh/GRADIO_GUIDE.md)
- [docs/zh/INFERENCE.md](docs/zh/INFERENCE.md)

</details>



This page provides a comprehensive technical guide to the music generation tasks and features available in ACE-Step 1.5. It covers the different task types (`text2music`, `cover`, `repaint`, `lego`, `extract`, `complete`), their input parameters, control mechanisms, and quality assessment tools. For architectural details about the LM+DiT pipeline that powers these features, see [Core Architecture](#3). For practical usage examples via the Gradio UI, see [Gradio Web UI](#4.1). For API integration details, see [REST API Server](#4.2).

---

## Overview of Generation Tasks

ACE-Step 1.5 supports six distinct generation tasks, each with specific capabilities and model requirements. The system uses a set of `DIRECT_CONDITIONING_TASKS` which bypass the Language Model (LM) to condition directly on reference or source audio [acestep/inference.py:29-38]().

| Task Type | Description | Model Requirements | Primary Use Cases |
|-----------|-------------|-------------------|-------------------|
| `text2music` | Generate music from text descriptions | All models (turbo/sft/base) | Creating new compositions from scratch |
| `cover` | Maintain structure while changing style | All models (turbo/sft/base) | Style transfer, remixes, structural variations |
| `repaint` | Local editing within specific intervals | All models (turbo/sft/base) | Fixing sections, extending duration, lyric changes |
| `lego` | Add new tracks to existing audio | Base model only | Multi-track composition, layering instruments |
| `extract` | Separate stems from mixed audio | Base model only | Vocal isolation, instrument extraction |
| `complete` | Generate accompaniment for vocals | Base model only | Backing track generation, a cappella enhancement |

**Task Selection and Control Flow:**

```mermaid
graph TB
    subgraph "Natural Language Space"
        PROMPT["User Prompt / Song Description"]
        LYRICS["Lyrics Input"]
    end

    subgraph "Code Entity Space"
        PARAMS["GenerationParams<br/>acestep/inference.py"]
        REQ_MIXIN["GenerateMusicRequestMixin<br/>acestep/core/generation/handler/generate_music_request.py"]
        SERVICE["ServiceGenerateMixin<br/>acestep/core/generation/handler/service_generate.py"]
        EXEC["ServiceGenerateExecuteMixin<br/>acestep/core/generation/handler/service_generate_execute.py"]
        
        TASK_RESOLVE["_resolve_generate_music_task()"]
        AUDIO_PREP["_prepare_reference_and_source_audio()"]
        DIFFUSION["_execute_service_generate_diffusion()"]
    end

    PROMPT --> PARAMS
    LYRICS --> PARAMS
    PARAMS --> TASK_RESOLVE
    TASK_RESOLVE --> REQ_MIXIN
    REQ_MIXIN --> AUDIO_PREP
    AUDIO_PREP --> SERVICE
    SERVICE --> EXEC
    EXEC --> DIFFUSION
```

Sources: [acestep/inference.py:56-109](), [acestep/core/generation/handler/generate_music_request.py:47-56](), [acestep/core/generation/handler/service_generate.py:21-68](), [acestep/core/generation/handler/service_generate_execute.py:157-162]()

---

## Text-to-Music Generation

The `text2music` task generates music from textual descriptions. If `thinking` is enabled, the 5Hz Language Model acts as a planner to generate semantic codes and music metadata via Chain-of-Thought (CoT) reasoning [acestep/inference.py:99-108]().

### Input Parameters

Primary controls are defined in the `GenerationParams` dataclass [acestep/inference.py:56-109]():

| Parameter | Type | Description | Code Reference |
|-----------|------|-------------|----------------|
| `caption` | `str` | Main style/instrument description | [acestep/inference.py:61]() |
| `lyrics` | `str` | Song lyrics or [Instrumental] | [acestep/inference.py:62]() |
| `bpm` | `int` | Beats per minute (30-300) | [acestep/inference.py:66]() |
| `keyscale` | `str` | Musical key (e.g., "C Major") | [acestep/inference.py:67]() |
| `duration` | `float` | Target length in seconds | [acestep/inference.py:70]() |

For details, see [Text-to-Music Generation](#5.1).

Sources: [acestep/inference.py:56-109](), [acestep/inference.py:121-133]()

---

## Cover Generation

The `cover` task performs style transfer by maintaining the structural/melodic skeleton of a `reference_audio` file while applying new stylistic attributes from a `caption`. The system can auto-switch from `text2music` to `cover` if `audio_codes` are provided [acestep/core/generation/handler/generate_music_request.py:53-56]().

### Cover Parameters
- `audio_cover_strength`: Controls the influence of the reference audio (0.0–1.0) [acestep/inference.py:96]().
- `cover_noise_strength`: Adjusts noise injection for variety [acestep/core/generation/handler/service_generate.py:39]().

For details, see [Cover Generation](#5.2).

Sources: [acestep/inference.py:90-96](), [acestep/core/generation/handler/generate_music_request.py:53-56]()

---

## Repaint & Local Editing

The `repaint` task allows for selective audio editing by regenerating a specific time window while preserving the surrounding audio.

### Repaint Logic and Splicing
The system uses `_resolve_repaint_config` to determine the balance between source preservation and new generation [acestep/core/generation/handler/generate_music.py:26-48]().

| Mode | Injection Ratio | Crossfade Frames | Description |
|------|-----------------|------------------|-------------|
| `aggressive` | 0.0 | 0 | Pure diffusion, ignores source |
| `conservative` | 1.0 | 25 | Maximum source preservation |
| `balanced` | 1.0 - strength | 25 * inv | Interpolated based on `strength` |

The final audio is processed using `apply_repaint_waveform_splice` to ensure smooth transitions [acestep/core/generation/handler/generate_music.py:15-17]().

For details, see [Repaint & Local Editing](#5.3).

Sources: [acestep/core/generation/handler/generate_music.py:26-48](), [acestep/inference.py:94-95]()

---

## Advanced Tasks (Lego, Extract, Complete)

These tasks are specialized for the base model and handle multi-track or stem-based operations.

- **Lego**: Multi-track generation where new elements are added to a "backing" `src_audio`.
- **Extract**: Isolates specific components (e.g., vocals) from a mixed track.
- **Complete**: Automatically fills in missing musical elements (e.g., adding instruments to a solo vocal).

For details, see [Advanced Tasks (Lego, Extract, Complete)](#5.4).

Sources: [acestep/inference.py:90](), [acestep/constants.py:24]()

---

## Quality Scoring & Metadata

ACE-Step includes built-in systems for assessing output quality and managing metadata:

- **Quality Scoring**: A multi-dimensional system for ranking generated samples. For details, see [Quality Scoring System](#5.6).
- **LRC Lyrics**: Generation of synchronized `.lrc` files for vocal tracks. For details, see [LRC Lyrics & Timestamps](#5.5).
- **External LM**: Integration with providers like OpenAI/Anthropic to pre-process captions. For details, see [External LM Captioning](#5.7).

```mermaid
graph LR
    subgraph "Quality & Metadata System"
        GEN_RES["GenerationResult<br/>acestep/inference.py"]
        AUD_DICT["Audio Dictionary Structure"]
        SCORE["Quality Scoring<br/>(See 5.6)"]
        LRC["LRC Generator<br/>(See 5.5)"]
    end

    subgraph "Post-Processing Entities"
        SAVER["AudioSaver<br/>acestep/audio_utils.py"]
        NORM["normalize_audio()"]
        FADE["apply_fade()"]
    end

    GEN_RES --> AUD_DICT
    AUD_DICT --> SCORE
    AUD_DICT --> LRC
    AUD_DICT --> SAVER
    SAVER --> NORM
    SAVER --> FADE
```

Sources: [acestep/inference.py:56-109](), [acestep/audio_utils.py:23](), [acestep/inference.py:135-138]()

---

# Page: Text-to-Music Generation

# Text-to-Music Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/core/generation/handler/batch_prep.py](acestep/core/generation/handler/batch_prep.py)
- [acestep/core/generation/handler/conditioning_batch.py](acestep/core/generation/handler/conditioning_batch.py)
- [acestep/core/generation/handler/conditioning_batch_test.py](acestep/core/generation/handler/conditioning_batch_test.py)
- [acestep/core/generation/handler/conditioning_embed.py](acestep/core/generation/handler/conditioning_embed.py)
- [acestep/core/generation/handler/conditioning_embed_test.py](acestep/core/generation/handler/conditioning_embed_test.py)
- [acestep/core/generation/handler/conditioning_masks.py](acestep/core/generation/handler/conditioning_masks.py)
- [acestep/core/generation/handler/conditioning_masks_test.py](acestep/core/generation/handler/conditioning_masks_test.py)
- [acestep/core/generation/handler/generate_music.py](acestep/core/generation/handler/generate_music.py)
- [acestep/core/generation/handler/generate_music_execute.py](acestep/core/generation/handler/generate_music_execute.py)
- [acestep/core/generation/handler/generate_music_execute_test.py](acestep/core/generation/handler/generate_music_execute_test.py)
- [acestep/core/generation/handler/generate_music_request.py](acestep/core/generation/handler/generate_music_request.py)
- [acestep/core/generation/handler/generate_music_request_test.py](acestep/core/generation/handler/generate_music_request_test.py)
- [acestep/core/generation/handler/repaint_step_injection.py](acestep/core/generation/handler/repaint_step_injection.py)
- [acestep/core/generation/handler/repaint_step_injection_test.py](acestep/core/generation/handler/repaint_step_injection_test.py)
- [acestep/core/generation/handler/service_generate.py](acestep/core/generation/handler/service_generate.py)
- [acestep/core/generation/handler/service_generate_execute.py](acestep/core/generation/handler/service_generate_execute.py)
- [acestep/core/generation/handler/task_utils.py](acestep/core/generation/handler/task_utils.py)
- [acestep/core/generation/handler/task_utils_test.py](acestep/core/generation/handler/task_utils_test.py)
- [acestep/inference.py](acestep/inference.py)
- [acestep/ui/gradio/events/results/generation_task_type.py](acestep/ui/gradio/events/results/generation_task_type.py)
- [acestep/ui/gradio/events/results/generation_task_type_test.py](acestep/ui/gradio/events/results/generation_task_type_test.py)
- [docs/en/API.md](docs/en/API.md)
- [docs/en/GRADIO_GUIDE.md](docs/en/GRADIO_GUIDE.md)
- [docs/en/INFERENCE.md](docs/en/INFERENCE.md)
- [docs/en/ace_step_musicians_guide.md](docs/en/ace_step_musicians_guide.md)
- [docs/ja/API.md](docs/ja/API.md)
- [docs/ja/GRADIO_GUIDE.md](docs/ja/GRADIO_GUIDE.md)
- [docs/ja/INFERENCE.md](docs/ja/INFERENCE.md)
- [docs/zh/API.md](docs/zh/API.md)
- [docs/zh/GRADIO_GUIDE.md](docs/zh/GRADIO_GUIDE.md)
- [docs/zh/INFERENCE.md](docs/zh/INFERENCE.md)

</details>



## Overview

Text-to-music generation is the core generation mode in ACE-Step v1.5, where music is synthesized from natural language descriptions. Users provide a **caption** (short text prompt describing the music) and optionally **lyrics**, along with music **metadata** (BPM, key, duration, etc.). The system can operate in two modes:

1.  **Thinking Mode (LM + DiT)**: Uses the 5Hz Language Model for Chain-of-Thought (CoT) reasoning to generate metadata and audio codes, then synthesizes audio with the DiT model. [acestep/inference.py:99-109]()
2.  **Direct DiT Mode**: Bypasses the LM and uses the DiT model directly with user-provided metadata. [docs/en/API.md:161-169]()

This page covers the fundamental text-to-music workflow. For other generation tasks, see:
*   Cover generation: [5.2]()
*   Repaint & local editing: [5.3]()
*   Advanced tasks (lego, extract, complete): [5.4]()

---

## Input Parameters

Text-to-music generation accepts the following primary inputs via the `GenerationParams` dataclass:

| Parameter | Type | Description | Default |
| :--- | :--- | :--- | :--- |
| `caption` | `str` | Main text prompt describing the music (max ~512 chars). [acestep/inference.py:120-120]() | `""` |
| `lyrics` | `str` | Song lyrics or `"[Instrumental]"` for instrumental tracks. [acestep/inference.py:122-122]() | `""` |
| `instrumental` | `bool` | Force instrumental output (overrides lyrics). [acestep/inference.py:123-123]() | `False` |
| `bpm` | `int` | Beats per minute (30-300), `None` for auto-detection. [acestep/inference.py:129-129]() | `None` |
| `keyscale` | `str` | Musical key (e.g., "C Major", "Am"), empty for auto. [acestep/inference.py:130-130]() | `""` |
| `timesignature` | `str` | Time signature (2, 3, 4, 6), empty for auto. [acestep/inference.py:131-131]() | `""` |
| `duration` | `float` | Target duration in seconds (10-600), -1 for auto. [acestep/inference.py:132-132]() | `-1.0` |
| `vocal_language` | `str` | Language code ("en", "zh", "ja", "unknown"). [acestep/inference.py:128-128]() | `"unknown"` |

**Sources:**
*   [acestep/inference.py:56-109]()
*   [acestep/constants.py:24-24]()

---

## Generation Modes

### Thinking Mode (LM + DiT Hybrid)

When `thinking=True` (default), the system uses a two-phase hybrid architecture where the LM acts as a planner. [acestep/inference.py:99-99]()

**Natural Language to Code Entity Space: Thinking Mode Flow**

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrompt["'A heavy metal song with growling vocals'"]
        UserLyrics["'Darkness falls upon the land...'"]
    end
    
    subgraph "Inference Orchestration"
        Params["GenerationParams(thinking=True)"]
        InferAPI["inference.generate_music()"]
    end
    
    subgraph "Phase 1: LM Planning (Code Entities)"
        LLM["LLMHandler.generate_with_stop_condition()"]
        Constrained["MetadataConstrainedLogitsProcessor"]
        CoT["Chain-of-Thought Output"]
        
        subgraph "Extracted Logic"
            Codes["audio_code_string (5Hz tokens)"]
            Meta["bpm, keyscale, duration"]
        end
    end
    
    subgraph "Phase 2: DiT Synthesis (Code Entities)"
        Handler["AceStepHandler"]
        ServiceGen["ServiceGenerateMixin.service_generate()"]
        Exec["ServiceGenerateExecuteMixin._execute_service_generate_diffusion()"]
    end
    
    UserPrompt --> Params
    UserLyrics --> Params
    Params --> InferAPI
    InferAPI --> LLM
    LLM -- "Uses" --> Constrained
    LLM --> CoT
    CoT --> Codes
    CoT --> Meta
    
    Codes --> Handler
    Meta --> Handler
    Handler --> ServiceGen
    ServiceGen --> Exec
    Exec --> FinalAudio["Audio Output (48kHz)"]
```

**Phase 1: LM Chain-of-Thought Reasoning**
The 5Hz Language Model transforms user queries into comprehensive song blueprints. [acestep/inference.py:99-99]()
1.  **Fills missing metadata**: Estimates BPM/key/duration if not provided. [docs/en/INFERENCE.md:213-217]()
2.  **Enhances caption**: Optionally rewrites the input caption via CoT (if `use_cot_caption=True`). [acestep/inference.py:107-107]()
3.  **Generates audio codes**: Produces a 5Hz semantic token sequence representing the music structure. [acestep/inference.py:119-119]()

**Phase 2: DiT Diffusion Synthesis**
The Diffusion Transformer (DiT) performs the actual synthesis:
1.  **Encoding**: Caption + lyrics are encoded into text embeddings via `_prepare_text_conditioning_inputs`. [acestep/core/generation/handler/conditioning_batch.py:109-127]()
2.  **Denoising**: Iterative diffusion guided by text and code hints in `_execute_service_generate_diffusion`. [acestep/core/generation/handler/service_generate_execute.py:157-170]()
3.  **VAE Decoding**: Latents are converted to final audio using `self.vae.decode`. [acestep/core/generation/handler/generate_music.py:180-180]()

**Sources:**
*   [acestep/inference.py:99-109]()
*   [acestep/core/generation/handler/service_generate_execute.py:157-177]()
*   [acestep/core/generation/handler/conditioning_batch.py:21-159]()
*   [docs/en/INFERENCE.md:213-217]()

---

### Direct DiT Mode

When `thinking=False`, the LM is bypassed. The DiT model synthesizes directly from user inputs. This is useful for precise control or when VRAM is too low to load the LM. [docs/en/API.md:161-169]()

**Natural Language to Code Entity Space: Direct DiT Flow**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Caption["'Smooth Jazz'"]
        Metadata["BPM: 90, Key: C Major"]
    end
    
    subgraph "Core Handler Logic"
        Handler["AceStepHandler"]
        Request["GenerateMusicRequestMixin"]
        Execute["GenerateMusicExecuteMixin"]
        BatchPrep["ConditioningBatchMixin"]
    end
    
    Caption --> Request
    Metadata --> Request
    Request --> BatchPrep
    BatchPrep --> Execute
    Execute --> Result["Audio Result"]
```

**Sources:**
*   [docs/en/API.md:161-169]()
*   [acestep/core/generation/handler/generate_music_request.py:12-39]()

---

## Generation Pipeline Flow

The complete text-to-music pipeline, showing how parameters flow through the system:

```mermaid
graph TB
    subgraph "Entry Points"
        Gradio["Gradio Web UI"]
        API["REST API (/release_task)"]
    end
    
    subgraph "Parameter Handling"
        GenParams["GenerationParams"]
        GenConfig["GenerationConfig"]
    end
    
    subgraph "Orchestration"
        MainInfer["inference.generate_music()"]
        Decision{"thinking?"}
    end
    
    subgraph "LM Pipeline"
        LMH["LLMHandler"]
        LMCodes["Generate Audio Codes"]
        LMMeta["Generate Metadata"]
    end
    
    subgraph "DiT Pipeline"
        ASH["AceStepHandler"]
        Diff["Diffusion Process"]
        VAEDec["VAE Decoding"]
    end
    
    Gradio --> GenParams
    API --> GenParams
    GenParams --> MainInfer
    
    MainInfer --> Decision
    Decision -- "True" --> LMH
    LMH --> LMMeta
    LMMeta --> LMCodes
    LMCodes --> ASH
    
    Decision -- "False" --> ASH
    ASH --> Diff
    Diff --> VAEDec
    VAEDec --> Output["Audio File"]
```

**Sources:**
*   [acestep/inference.py:44-147]()
*   [acestep/core/generation/handler/generate_music.py:180-220]()
*   [docs/en/API.md:111-131]()

---

## Parameter Tuning & Metadata Control

### GPU Memory Limits
Duration and batch limits are adjusted dynamically based on the detected GPU VRAM tier. [docs/en/GRADIO_GUIDE.md:97-100]()

| Tier | VRAM | Max Duration (LM / No LM) | Max Batch |
| :--- | :--- | :--- | :--- |
| Tier 1 | ≤4GB | LM Disabled | 1 |
| Tier 4 | 8-12GB | 8 min / 10 min | 2-4 |
| Unlimited | ≥24GB | 10 min / 10 min | 8 |

**Sources:**
*   [docs/en/GRADIO_GUIDE.md:60-80]()
*   [acestep/core/generation/handler/generate_music.py:105-178]()

### Audio Post-Processing
ACE-Step provides several utilities for refining the output audio:
*   **Normalization**: Peak normalization to a target dB (default -1.0). [acestep/inference.py:135-135]()
*   **Fading**: Linear fade-in and fade-out. [acestep/inference.py:136-137]()
*   **Latent Processing**: Additive `latent_shift` and multiplicative `latent_rescale` applied before VAE decode. [acestep/inference.py:140-141]()

**Sources:**
*   [acestep/audio_utils.py:23-23]()
*   [acestep/inference.py:134-141]()

### DCW (Differential Correction in Wavelet domain)
Enabled by default to mitigate SNR-t bias via per-band wavelet-domain correction at each sampler step. [acestep/inference.py:145-148]()

**Sources:**
*   [acestep/inference.py:145-155]()
*   [acestep/core/generation/handler/service_generate_execute.py:83-87]()

---

## Code Summary Table

| Class/Mixin | Responsibility | Source |
| :--- | :--- | :--- |
| `AceStepHandler` | Main handler class inheriting orchestration mixins. | [acestep/core/generation/handler/generate_music.py:51-51]() |
| `GenerationParams` | Dataclass for all user-facing generation settings. | [acestep/inference.py:56-109]() |
| `ConditioningBatchMixin` | Prepares padded tensors and metadata for the DiT. | [acestep/core/generation/handler/conditioning_batch.py:10-20]() |
| `ServiceGenerateExecuteMixin` | Executes the diffusion forward pass and VAE decoding. | [acestep/core/generation/handler/service_generate_execute.py:10-11]() |
| `GenerateMusicMixin` | Top-level orchestration of request prep and execution. | [acestep/core/generation/handler/generate_music.py:51-56]() |

**Sources:**
*   [acestep/inference.py:56-109]()
*   [acestep/core/generation/handler/generate_music.py:51-220]()
*   [acestep/core/generation/handler/conditioning_batch.py:10-159]()

---

# Page: Cover Generation

# Cover Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/core/generation/handler/generate_music.py](acestep/core/generation/handler/generate_music.py)
- [acestep/core/generation/handler/generate_music_execute.py](acestep/core/generation/handler/generate_music_execute.py)
- [acestep/core/generation/handler/generate_music_execute_test.py](acestep/core/generation/handler/generate_music_execute_test.py)
- [acestep/core/generation/handler/generate_music_request.py](acestep/core/generation/handler/generate_music_request.py)
- [acestep/core/generation/handler/generate_music_request_test.py](acestep/core/generation/handler/generate_music_request_test.py)
- [acestep/core/generation/handler/service_generate.py](acestep/core/generation/handler/service_generate.py)
- [acestep/core/generation/handler/service_generate_execute.py](acestep/core/generation/handler/service_generate_execute.py)
- [acestep/inference.py](acestep/inference.py)
- [acestep/models/common/_flow_edit_test_support.py](acestep/models/common/_flow_edit_test_support.py)
- [acestep/models/common/flow_edit.py](acestep/models/common/flow_edit.py)
- [acestep/models/common/flow_edit_helpers.py](acestep/models/common/flow_edit_helpers.py)
- [acestep/models/common/flow_edit_helpers_test.py](acestep/models/common/flow_edit_helpers_test.py)
- [acestep/models/common/flow_edit_helpers_velocity_test.py](acestep/models/common/flow_edit_helpers_velocity_test.py)
- [acestep/models/common/flow_edit_pipeline.py](acestep/models/common/flow_edit_pipeline.py)
- [acestep/models/common/flow_edit_pipeline_test.py](acestep/models/common/flow_edit_pipeline_test.py)
- [acestep/models/common/flow_edit_test.py](acestep/models/common/flow_edit_test.py)

</details>



Cover generation enables style transfer by using a reference audio file to guide music synthesis. This mode generates new audio that preserves stylistic characteristics of the reference while allowing control through text prompts and metadata. For other generation modes, see [Text-to-Music Generation](#5.1), [Repaint & Local Editing](#5.3), and [Advanced Tasks (Lego, Extract, Complete)](#5.4).

**Sources:** [acestep/inference.py:44-150](), [acestep/core/generation/handler/generate_music.py:180-350]()

---

## Overview

Cover generation performs style transfer by conditioning the Diffusion Transformer (DiT) model on encoded latents from a reference audio file. Unlike text-to-music generation which starts from pure noise, cover generation injects reference audio characteristics into the diffusion process to guide stylistic output. The reference audio provides timbral, rhythmic, and structural guidance while text prompts control semantic content.

This task type skips the LLM Phase (Phase 1) entirely and proceeds directly to Phase 2 (DiT synthesis). The reference audio is VAE-encoded into latents which are then used to condition the diffusion process through the `audio_cover_strength` parameter.

**Sources:** [acestep/inference.py:79-81](), [acestep/inference.py:100-106](), [acestep/core/generation/handler/generate_music_request.py:47-56]()

---

## Task Type Configuration

Cover generation is activated by setting `task_type="cover"` in `GenerationParams`. This triggers several specialized behaviors throughout the generation pipeline:

| Parameter | Type | Purpose |
|--------------|-------|---------|
| `task_type` | `str` | Activates cover generation mode (`"cover"`) |
| `reference_audio` | `str` | Path to source audio file for style transfer |
| `audio_cover_strength` | `float` | Controls reference influence strength (0.0 to 1.0). Set smaller (e.g., 0.2) for style transfer tasks. |
| `cover_noise_strength` | `float` | Balances noise vs. reference in initialization (0.0 to 1.0) |
| `caption` | `str` | Describes desired output characteristics |
| `lyrics` | `str` | Controls lyrical content if vocals are present |

**Sources:** [acestep/inference.py:100-149](), [acestep/core/generation/handler/generate_music.py:180-210](), [acestep/inference.py:91]()

---

## Cover Generation Data Flow

The following diagram illustrates how reference audio flows through the system during cover generation, contrasting with standard text-to-music generation:

### System Data Flow: Reference to Waveform
```mermaid
graph TB
    subgraph "Input Preparation"
        RefAudio["reference_audio<br/>(audio file path)"]
        Caption["caption<br/>(text prompt)"]
        Params["task_type='cover'<br/>audio_cover_strength"]
    end
    
    subgraph "Logic Branching"
        Check{{"_resolve_generate_music_task"}}
        SkipLM["Skip LLM Phase<br/>(task_type='cover')"]
    end
    
    subgraph "Reference Audio Processing"
        LoadRef["_prepare_reference_and_source_audio"]
        VAEEncode["process_reference_audio<br/>(waveform → segments)"]
        RefLatents["refer_audios<br/>(encoded latents)"]
    end
    
    subgraph "Conditioning Preparation"
        TextEmbed["ConditioningTextMixin<br/>(caption + lyrics)"]
        CondBuild["_prepare_batch"]
        Context["encoder_hidden_states"]
    end
    
    subgraph "DiT Synthesis Phase"
        ServiceGen["service_generate"]
        Diffusion["_execute_service_generate_diffusion<br/>(Iterative Denoising)"]
        PredLatents["pred_latents"]
    end
    
    subgraph "Output Decoding"
        VAEDecode["VaeDecodeMixin<br/>(latents → waveform)"]
        PostProc["AudioSaver<br/>(normalize, fade)"]
        Output["Generated Audio"]
    end
    
    RefAudio --> LoadRef
    Params --> Check
    Check -->|"cover"| SkipLM
    SkipLM --> LoadRef
    
    LoadRef --> VAEEncode
    VAEEncode --> RefLatents
    
    Caption --> TextEmbed
    TextEmbed --> CondBuild
    CondBuild --> Context
    
    RefLatents --> ServiceGen
    Context --> ServiceGen
    ServiceGen --> Diffusion
    Diffusion --> PredLatents
    
    PredLatents --> VAEDecode
    VAEDecode --> PostProc
    PostProc --> Output
```

**Sources:** [acestep/inference.py:44-150](), [acestep/core/generation/handler/generate_music.py:180-350](), [acestep/core/generation/handler/generate_music_request.py:47-56](), [acestep/core/generation/handler/service_generate.py:21-68]()

---

## LLM Bypass for Cover Tasks

Cover generation explicitly skips the LLM phase (Language Model reasoning) because:

1.  **Reference audio provides structure**: The encoded latents already contain timing, key, BPM, and structural information.
2.  **No audio codes needed**: Cover mode uses continuous latent conditioning rather than discrete semantic codes generated by the LLM.
3.  **Direct style transfer**: The goal is preserving reference characteristics, not generating new semantic structure from scratch.

The skip is implemented by checking the `task_type`. When `task_type="cover"`, the system proceeds directly to Phase 2 (DiT synthesis) using user-provided caption and lyrics without Chain-of-Thought enhancement. The `_resolve_generate_music_task` method in `GenerateMusicRequestMixin` handles this logic, switching `text2music` to `cover` if `audio_code_string` is provided.

**Sources:** [acestep/inference.py:100-110](), [acestep/core/generation/handler/generate_music_request.py:47-56](), [acestep/core/generation/handler/service_generate.py:148-154](), [acestep/core/generation/handler/generate_music_request.py:53-56]()

---

## Reference Audio Processing Pipeline

### Audio Loading and Encoding

Reference audio undergoes a strict processing sequence to ensure compatibility with the VAE and DiT:

### Code Entity Space: Audio Pre-processing
```mermaid
graph LR
    File["reference_audio_path"]
    Load["_read_audio_file"]
    Process["process_reference_audio"]
    Tensor["Audio tensor<br/>[2, 30s*48k]"]
    
    VAEPrep["VaeEncodeMixin"]
    Encode["vae.encode<br/>(waveform → latents)"]
    Latents["refer_audios<br/>[B, T, C=64]"]
    
    File --> Load
    Load --> Process
    Process --> Tensor
    Tensor --> VAEPrep
    VAEPrep --> Encode
    Encode --> Latents
```

The `_prepare_reference_and_source_audio` method in `GenerateMusicRequestMixin` handles loading and validation. The reference audio is resampled to 48kHz, normalized to stereo, and sampled into three 10-second segments (front, middle, back) to create a 30-second conditioning profile.

**Sources:** [acestep/core/generation/handler/generate_music_request.py:111-128](), [acestep/core/generation/handler/io_audio.py:117-176](), [acestep/core/generation/handler/io_audio.py:66-88]()

---

## Cover Strength Parameters

### audio_cover_strength
Controls how strongly the reference latents influence the diffusion process:
-   **Range**: `0.0` to `1.0`
-   **Behavior**: Higher values enforce closer adherence to the reference structure.
-   **Recommended for style transfer**: `0.2` (allows the model to be more creative while retaining style).

### cover_noise_strength
Balances initialization between pure noise and reference latents:
-   **Range**: `0.0` to `1.0`
-   **Default**: `0.0` (start from pure Gaussian noise).
-   **Effect**: Increasing this value makes the starting point of diffusion closer to the source audio, resulting in more conservative generations.

**Sources:** [acestep/inference.py:85](), [acestep/core/generation/handler/service_generate.py:38-39](), [acestep/core/generation/handler/service_generate_execute.py:70-71](), [acestep/inference.py:91]()

---

## Flow-Edit Morph Overlay

ACE-Step 1.5 introduces `flow_edit_morph` (Smooth Morph) which can be layered on top of cover tasks. This integrates a `V_delta = V_tar - V_src` calculation over a sub-window of the diffusion schedule to smoothly transition from the source style to the target prompt. The `flowedit_sampling_loop` function [acestep/models/common/flow_edit.py:54-79]() performs the core flow-edit diffusion process.

### Code Entity Space: Flow-Edit Logic
```mermaid
graph TD
    A[("flow_edit_morph=True")] --> B{{"task_type in ('text2music', 'cover', 'cover-nofsq')"}}
    B --> |True| C[("flow_edit_ctx created")]
    C --> D[("dispatch_flow_edit_overlay")]
    D --> E[("flowedit_generate_audio")]
    E --> F[("flowedit_sampling_loop")]

    subgraph "flowedit_sampling_loop"
        F_start["Start Loop (infer_steps)"]
        F_n_min_check{{"step_idx < n_min_step"}}
        F_n_max_check{{"step_idx < n_max_step"}}
        F_avg_loop["For _ in range(n_avg)"]
        F_fwd_noise["draw_fwd_noise"]
        F_zt_src["zt_src = (1-t)*src_latents + t*fwd_noise"]
        F_zt_tar["zt_tar = zt_edit + zt_src - src_latents"]
        F_fwd_src["_fwd(zt_src, src_pack, t_curr, src_kv)"]
        F_fwd_tar["_fwd(zt_tar, tar_pack, t_curr, tar_kv)"]
        F_V_delta_avg["V_delta_avg += (1/n_avg) * (V_tar - V_src)"]
        F_zt_edit_update["zt_edit += dt * V_delta_avg"]
        F_post_window["xt_tar = zt_edit + xt_src - x_src"]
        F_end["Return target_latents"]

        F_start --> F_n_min_check
        F_n_min_check --> |True| F_start
        F_n_min_check --> |False| F_n_max_check
        F_n_max_check --> |True| F_avg_loop
        F_avg_loop --> F_fwd_noise
        F_fwd_noise --> F_zt_src
        F_zt_src --> F_zt_tar
        F_zt_tar --> F_fwd_src
        F_fwd_src --> F_fwd_tar
        F_fwd_tar --> F_V_delta_avg
        F_V_delta_avg --> F_zt_edit_update
        F_n_max_check --> |False| F_post_window
        F_zt_edit_update --> F_start
        F_post_window --> F_start
        F_start --> F_end
    end

    D[("dispatch_flow_edit_overlay")] --> F_start
```

The `flowedit_generate_audio` function [acestep/models/common/flow_edit_pipeline.py:77-129]() prepares the source and target conditions for the `flowedit_sampling_loop`. It also handles the conversion of `seed` and `retake_seed` into `torch.Generator` objects for reproducible noise generation [acestep/models/common/flow_edit_pipeline.py:22-46]().

**Sources:** [acestep/models/common/flow_edit.py:3-15](), [acestep/models/common/flow_edit_pipeline.py:126-160](), [acestep/core/generation/handler/service_generate_execute.py:151-157](), [acestep/models/common/flow_edit.py:54-79](), [acestep/models/common/flow_edit_pipeline.py:77-129](), [acestep/models/common/flow_edit_pipeline.py:22-46]()

---

## Padding and Duration Handling

Unlike "repaint" or "lego" tasks, cover generation does **not** apply padding to the reference audio by default. The source audio is used directly without left or right padding:

```python
if is_cover_task:
    # Cover task: Use src_audio directly without padding
    batch_target_wavs = processed_src_audio
    padding_info_batch.append({"left_padding_duration": 0.0, "right_padding_duration": 0.0})
```

The output duration matches the reference audio duration unless explicitly overridden by the `duration` parameter in `GenerationParams`.

**Sources:** [acestep/core/generation/handler/padding_utils.py:33-36]()

---

## Implementation Details

### Service Execution
When `generate_music` invokes the service layer via `_run_generate_music_service_with_progress` [acestep/core/generation/handler/generate_music_execute.py:56-124](), cover-specific parameters are passed to the `service_generate` method:

```python
_result["outputs"] = self.service_generate(
    # ...
    refer_audios=refer_audios,
    audio_cover_strength=audio_cover_strength,
    cover_noise_strength=cover_noise_strength,
    task_type=task_type,
    # ...
)
```
**Sources:** [acestep/core/generation/handler/generate_music_execute.py:79-124]()

### VRAM Pre-flight Check
Before generation, `_vram_preflight_check` [acestep/core/generation/handler/generate_music.py:105-179]() ensures sufficient memory for the DiT activations. For XL models, the system uses `xl_base` or `xl_turbo` profiles to estimate memory based on batch size and duration.

**Sources:** [acestep/core/generation/handler/generate_music.py:105-179]()

---

## Parameter Tuning Guide

| Goal | audio_cover_strength | cover_noise_strength | guidance_scale |
|------|---------------------|---------------------|----------------|
| **Close recreation** | `0.8 - 1.0` | `0.5 - 1.0` | `7.0` (base) |
| **Style transfer** | `0.2 - 0.4` | `0.0 - 0.2` | `7.0` (base) |
| **Creative variation** | `0.1 - 0.3` | `0.0` | `1.0` (turbo) |

**Best Practices:**
-   **Prompting**: Even in cover mode, the `caption` guides how the model interprets the style. Use descriptive terms like "acoustic version" or "heavy metal arrangement".
-   **Normalization**: Always keep `enable_normalization=True` to ensure consistent output levels when performing style transfer.
-   **Fading**: Use `fade_in_duration` and `fade_out_duration` (e.g., 0.5s) to avoid clicks at the start/end of the styled track.

**Sources:** [acestep/inference.py:124-128](), [acestep/audio_utils.py:23]()

---

# Page: Repaint & Local Editing

# Repaint & Local Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/core/generation/handler/conditioning_target_test.py](acestep/core/generation/handler/conditioning_target_test.py)
- [acestep/core/generation/handler/generate_music.py](acestep/core/generation/handler/generate_music.py)
- [acestep/core/generation/handler/generate_music_execute.py](acestep/core/generation/handler/generate_music_execute.py)
- [acestep/core/generation/handler/generate_music_execute_test.py](acestep/core/generation/handler/generate_music_execute_test.py)
- [acestep/core/generation/handler/generate_music_request.py](acestep/core/generation/handler/generate_music_request.py)
- [acestep/core/generation/handler/generate_music_request_test.py](acestep/core/generation/handler/generate_music_request_test.py)
- [acestep/core/generation/handler/repaint_waveform_splice.py](acestep/core/generation/handler/repaint_waveform_splice.py)
- [acestep/core/generation/handler/repaint_waveform_splice_test.py](acestep/core/generation/handler/repaint_waveform_splice_test.py)
- [acestep/core/generation/handler/resolve_repaint_config_test.py](acestep/core/generation/handler/resolve_repaint_config_test.py)
- [acestep/core/generation/handler/service_generate.py](acestep/core/generation/handler/service_generate.py)
- [acestep/core/generation/handler/service_generate_execute.py](acestep/core/generation/handler/service_generate_execute.py)
- [acestep/inference.py](acestep/inference.py)
- [acestep/inference_repaint_cache_test.py](acestep/inference_repaint_cache_test.py)
- [acestep/ui/gradio/events/results/audio_transfer.py](acestep/ui/gradio/events/results/audio_transfer.py)
- [acestep/ui/gradio/events/results/audio_transfer_test.py](acestep/ui/gradio/events/results/audio_transfer_test.py)
- [acestep/ui/gradio/events/results/batch_queue_test.py](acestep/ui/gradio/events/results/batch_queue_test.py)
- [acestep/ui/gradio/events/results/generation_progress_repaint_cache_test.py](acestep/ui/gradio/events/results/generation_progress_repaint_cache_test.py)
- [acestep/ui/gradio/events/results/lrc_utils.py](acestep/ui/gradio/events/results/lrc_utils.py)
- [acestep/ui/gradio/events/results/session_artifacts.py](acestep/ui/gradio/events/results/session_artifacts.py)
- [acestep/ui/gradio/events/results/session_artifacts_test.py](acestep/ui/gradio/events/results/session_artifacts_test.py)
- [acestep/ui/gradio/events/results/session_artifacts_usage_test.py](acestep/ui/gradio/events/results/session_artifacts_usage_test.py)

</details>



## Purpose and Scope

This page documents the **Repaint** task, which enables context-aware local editing of audio within specific time intervals. Repaint allows users to modify, replace, or extend portions of existing audio while maintaining coherence with surrounding context. The system achieves this through a combination of masked diffusion and specialized waveform splicing techniques.

For information about:
- Style transfer while maintaining structure, see Cover Generation ([5.2]())
- Generating audio from scratch, see Text-to-Music Generation ([5.1]())
- Advanced base model tasks (extract, lego, complete), see ([5.4]())

---

## Overview

**Repaint** is a diffusion-based audio editing technique that performs localized modifications to existing audio by leveraging surrounding context. Unlike Cover mode which transforms entire audio structure, Repaint operates on specific temporal regions, typically ranging from **3 seconds to 90 seconds**.

### Key Characteristics

| Aspect | Details |
|--------|---------|
| **Task Type** | `task_type="repaint"` [acestep/inference.py:111]() |
| **Input Requirements** | Source audio (`src_audio`) + target interval (`repainting_start`, `repainting_end`) [acestep/inference.py:116-141]() |
| **Context Usage** | Model references audio outside the repaint interval as context [acestep/core/generation/handler/service_generate_execute.py:100-101]() |
| **Injection Ratio** | Controls how much of the original latent is preserved during diffusion [acestep/core/generation/handler/generate_music.py:48-48]() |
| **Waveform Splicing** | Final stage post-processing to ensure sample-accurate transitions [acestep/core/generation/handler/repaint_waveform_splice.py:1-17]() |

### Repaint vs Other Tasks

```mermaid
graph TB
    subgraph "Task Comparison"
        T2M["text2music<br/>Generate from scratch<br/>Full audio creation"]
        COVER["cover<br/>Global structure transfer<br/>Full audio transformation"]
        REPAINT["repaint<br/>Local context-aware edit<br/>3-90s intervals"]
    end
    
    subgraph "Input Types"
        T2M --> NO_SRC["No source audio<br/>Uses silence latent"]
        COVER --> FULL_SRC["Full source audio<br/>Encoded to codes/latents"]
        REPAINT --> PARTIAL_SRC["Source audio as context<br/>Specific interval modified"]
    end
    
    subgraph "Code Entities"
        REPAINT --> PARAMS["GenerationParams<br/>repainting_start/end"]
        REPAINT --> SPLICE["apply_repaint_waveform_splice<br/>Final audio merging"]
    end
```

**Sources:** [acestep/inference.py:111-141](), [acestep/core/generation/handler/generate_music.py:37-48](), [acestep/core/generation/handler/repaint_waveform_splice.py:1-17]()

---

## Repaint Mechanism

### Context Completion and Injection

Repaint operates by masking the target region in the latent space. The degree of modification is controlled by the `repaint_injection_ratio` and `repaint_crossfade_frames` [acestep/core/generation/handler/service_generate_execute.py:129-130]() which are passed to the diffusion model.

The system provides three predefined modes for resolving these parameters via `_resolve_repaint_config` [acestep/core/generation/handler/generate_music.py:26-49]():
1.  **Aggressive**: `injection_ratio=0.0`. Pure diffusion, ignores original content in the region [acestep/core/generation/handler/generate_music.py:43-44]().
2.  **Conservative**: `injection_ratio=1.0`. Maximum preservation of source [acestep/core/generation/handler/generate_music.py:45-46]().
3.  **Balanced**: Linear interpolation based on `strength` [acestep/core/generation/handler/generate_music.py:47-48]().

### Audio Processing Pipeline

The source audio undergoes preprocessing and encoding before the diffusion model performs the repaint:

```mermaid
graph LR
    subgraph "Audio Preprocessing"
        INPUT["src_audio<br/>acestep/inference.py:116"]
        LOAD["process_src_audio<br/>acestep/core/generation/handler/generate_music_request.py:26"]
        NORM["normalize_audio<br/>acestep/audio_utils.py:23"]
    end
    
    subgraph "Encoding Phase"
        VAE_ENC["VaeEncodeMixin"]
        LATENTS["Latent Representation<br/>25Hz"]
    end
    
    subgraph "Diffusion & Splicing"
        DIT["service_generate<br/>acestep/core/generation/handler/service_generate.py:21"]
        SPLICE["apply_repaint_waveform_splice<br/>acestep/core/generation/handler/repaint_waveform_splice.py:16"]
    end
    
    INPUT --> LOAD
    LOAD --> NORM
    NORM --> VAE_ENC
    VAE_ENC --> LATENTS
    LATENTS --> DIT
    DIT --> SPLICE
```

**Sources:** [acestep/core/generation/handler/generate_music_request.py:101-156](), [acestep/core/generation/handler/generate_music.py:26-49](), [acestep/core/generation/handler/service_generate.py:21-68]()

---

## Input Parameters

### Required Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `task_type` | str | Must be `"repaint"` [acestep/inference.py:111]() |
| `src_audio` | str | Path to source audio file [acestep/inference.py:116]() |
| `repainting_start` | float | Start time in seconds [acestep/inference.py:105]() |
| `repainting_end` | float | End time in seconds (-1 for end) [acestep/inference.py:106]()

### Advanced Control Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `repaint_injection_ratio` | 0.5 | Ratio of original latent to inject into diffusion [acestep/core/generation/handler/service_generate.py:49]() |
| `repaint_crossfade_frames` | 10 | Latent-level crossfade length at boundaries [acestep/core/generation/handler/service_generate.py:48]() |
| `sampler_mode` | "euler" | Diffusion sampler mode (euler or heun) [acestep/inference.py:142]() |
| `audio_cover_strength` | 1.0 | Global influence of source audio/codes [acestep/inference.py:85]() |

**Sources:** [acestep/inference.py:55-154](), [acestep/core/generation/handler/service_generate_execute.py:100-141]()

---

## Waveform Splicing

After the DiT generates the repainted section and the VAE decodes it, the system applies `apply_repaint_waveform_splice` [acestep/core/generation/handler/repaint_waveform_splice.py:16-16]() to merge the new segment back into the original audio.

### Splicing Logic
1.  **Alignment**: The generated audio is aligned with the original `src_audio` based on the `repainting_start` and `repainting_end` timestamps [acestep/core/generation/handler/service_generate_execute.py:100-101]().
2.  **Crossfading**: A linear crossfade is applied at the splice points to prevent clicks and ensure phase coherence [acestep/core/generation/handler/generate_music.py:48]().
3.  **Preservation**: Regions outside the repaint interval are bit-perfect copies of the original source [acestep/core/generation/handler/repaint_waveform_splice.py:1-17]().

```mermaid
graph TB
    subgraph "Waveform Splicing (apply_repaint_waveform_splice)"
        ORIG["Original src_audio"]
        GEN["Generated Repaint"]
        
        S1["Prefix: 0 to start"]
        S2["Crossfade In"]
        S3["Repainted Region"]
        S4["Crossfade Out"]
        S5["Suffix: end to end_of_audio"]
        
        MERGE["Final Merged Audio"]
    end
    
    ORIG --> S1
    ORIG --> S2
    GEN --> S2
    GEN --> S3
    GEN --> S4
    ORIG --> S4
    ORIG --> S5
    
    S1 --> MERGE
    S2 --> MERGE
    S3 --> MERGE
    S4 --> MERGE
    S5 --> MERGE
```

**Sources:** [acestep/core/generation/handler/generate_music.py:37-48](), [acestep/core/generation/handler/repaint_waveform_splice.py:1-17]()

---

## Implementation Details

### Orchestration Flow

The `GenerateMusicMixin` coordinates the entire process, including VRAM pre-flight checks and device/dtype verification to prevent NaNs during diffusion [acestep/core/generation/handler/generate_music.py:51-104]().

### VRAM Guard
Before execution, `_vram_preflight_check` estimates the activation memory required for the diffusion pass based on batch size and audio duration [acestep/core/generation/handler/generate_music.py:105-178](). If insufficient VRAM is detected, it returns an error payload instead of allowing a CUDA OOM crash [acestep/core/generation/handler/generate_music.py:172-178]().

### Timeout Protection
Generation is wrapped in a monitored thread via `_run_generate_music_service_with_progress` [acestep/core/generation/handler/generate_music_execute.py:16-56]() with a default timeout (typically 600s) [acestep/core/generation/handler/generate_music_execute.py:12-12](). This prevents the UI from freezing if the diffusion loop stalls or the GPU hangs [acestep/core/generation/handler/generate_music_execute.py:145-156]().

### Constrained Metadata
If `thinking` is enabled, the `MetadataConstrainedLogitsProcessor` ensures the LLM generates valid metadata (BPM, keyscale) before the DiT synthesis phase.

**Sources:** [acestep/core/generation/handler/generate_music.py:26-49](), [acestep/core/generation/handler/generate_music.py:105-178](), [acestep/core/generation/handler/generate_music_execute.py:139-156]()

---

## Best Practices

1.  **Mode Selection**: Use `conservative` mode when you want to fix small artifacts while keeping the performance identical. Use `aggressive` mode to completely rewrite a section (e.g., changing a lyric) [acestep/core/generation/handler/generate_music.py:43-46]().
2.  **Duration**: Repaint intervals should ideally be between 3 and 90 seconds. Very short intervals may not provide enough context for the DiT to "blend" the new audio naturally.
3.  **Batching**: If VRAM is limited, reduce the batch size. The system will automatically attempt to reduce batch size via `_vram_guard_reduce_batch` [acestep/core/generation/handler/generate_music_request.py:72-72]() if it detects potential OOM.
4.  **Normalization**: Ensure `enable_normalization` is set to `True` (default) to maintain consistent volume between the original and repainted sections [acestep/inference.py:135-135]().

**Sources:** [acestep/inference.py:135-135](), [acestep/core/generation/handler/generate_music.py:26-49](), [acestep/core/generation/handler/generate_music_request.py:72-72]()

---

# Page: Advanced Tasks (Lego, Extract, Complete)

# Advanced Tasks (Lego, Extract, Complete)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/core/generation/handler/batch_prep.py](acestep/core/generation/handler/batch_prep.py)
- [acestep/core/generation/handler/conditioning_batch.py](acestep/core/generation/handler/conditioning_batch.py)
- [acestep/core/generation/handler/conditioning_batch_test.py](acestep/core/generation/handler/conditioning_batch_test.py)
- [acestep/core/generation/handler/conditioning_embed.py](acestep/core/generation/handler/conditioning_embed.py)
- [acestep/core/generation/handler/conditioning_embed_test.py](acestep/core/generation/handler/conditioning_embed_test.py)
- [acestep/core/generation/handler/conditioning_masks.py](acestep/core/generation/handler/conditioning_masks.py)
- [acestep/core/generation/handler/conditioning_masks_test.py](acestep/core/generation/handler/conditioning_masks_test.py)
- [acestep/core/generation/handler/generate_music.py](acestep/core/generation/handler/generate_music.py)
- [acestep/core/generation/handler/generate_music_execute.py](acestep/core/generation/handler/generate_music_execute.py)
- [acestep/core/generation/handler/generate_music_execute_test.py](acestep/core/generation/handler/generate_music_execute_test.py)
- [acestep/core/generation/handler/generate_music_request.py](acestep/core/generation/handler/generate_music_request.py)
- [acestep/core/generation/handler/generate_music_request_test.py](acestep/core/generation/handler/generate_music_request_test.py)
- [acestep/core/generation/handler/repaint_step_injection.py](acestep/core/generation/handler/repaint_step_injection.py)
- [acestep/core/generation/handler/repaint_step_injection_test.py](acestep/core/generation/handler/repaint_step_injection_test.py)
- [acestep/core/generation/handler/service_generate.py](acestep/core/generation/handler/service_generate.py)
- [acestep/core/generation/handler/service_generate_execute.py](acestep/core/generation/handler/service_generate_execute.py)
- [acestep/core/generation/handler/task_utils.py](acestep/core/generation/handler/task_utils.py)
- [acestep/core/generation/handler/task_utils_test.py](acestep/core/generation/handler/task_utils_test.py)
- [acestep/inference.py](acestep/inference.py)
- [acestep/ui/gradio/events/results/generation_task_type.py](acestep/ui/gradio/events/results/generation_task_type.py)
- [acestep/ui/gradio/events/results/generation_task_type_test.py](acestep/ui/gradio/events/results/generation_task_type_test.py)
- [docs/en/API.md](docs/en/API.md)
- [docs/en/GRADIO_GUIDE.md](docs/en/GRADIO_GUIDE.md)
- [docs/en/INFERENCE.md](docs/en/INFERENCE.md)
- [docs/en/ace_step_musicians_guide.md](docs/en/ace_step_musicians_guide.md)
- [docs/ja/API.md](docs/ja/API.md)
- [docs/ja/GRADIO_GUIDE.md](docs/ja/GRADIO_GUIDE.md)
- [docs/ja/INFERENCE.md](docs/ja/INFERENCE.md)
- [docs/zh/API.md](docs/zh/API.md)
- [docs/zh/GRADIO_GUIDE.md](docs/zh/GRADIO_GUIDE.md)
- [docs/zh/INFERENCE.md](docs/zh/INFERENCE.md)

</details>



## Purpose and Scope

This page documents ACE-Step v1.5's advanced multi-track generation capabilities, specifically the **Lego**, **Extract**, and **Complete** task types. These tasks enable sophisticated track-level control beyond basic text-to-music generation, allowing users to generate, isolate, or reconstruct individual musical components (vocals, bass, drums, etc.) within a full mix.

For basic music generation workflows, see [Text-to-Music Generation](5.1). For audio-to-audio transformation tasks, see [Cover Generation](5.2). For selective regeneration within a single audio file, see [Repaint & Local Editing](5.3).

---

## Overview of Multi-Track Tasks

ACE-Step v1.5 supports three advanced task types that operate at the track level rather than the full-mix level. These are defined in the `TASK_TYPES` constant: [acestep/constants.py:24-24]().

| Task Type | Purpose | Typical Use Case |
|-----------|---------|------------------|
| **Lego** | Generate a single isolated track | Create a clean vocal stem, bass line, or drum track separately |
| **Extract** | Extract a specific track from mixed audio | Isolate vocals from an existing song for remixing |
| **Complete** | Generate missing tracks given existing ones | Add drums and bass to an a cappella vocal recording |

These tasks are configured via the `task_type` attribute in the `GenerationParams` dataclass: [acestep/inference.py:110-110]().

**Sources:** [acestep/constants.py:24-24](), [acestep/inference.py:110-110]()

---

## Task-Specific Instructions System

### Instruction Templates

Each advanced task type has a predefined instruction template stored in `TASK_INSTRUCTIONS`: [acestep/constants.py:8-8](). When a user selects a task type, the system generates the appropriate instruction text to guide the Language Model and DiT. The `TaskUtilsMixin.generate_instruction` method handles this mapping dynamically based on `track_name` or `complete_track_classes`: [acestep/core/generation/handler/task_utils.py:65-99]().

**Natural Language Space to Code Entity Space: Instruction Flow**

Title: "Instruction Flow from UI to Handler"
```mermaid
graph TB
    subgraph "Natural Language Space (UI)"
        TaskDropdown["Task Type Dropdown<br/>(GenerationParams.task_type)"]
        TrackName["Track Name Input<br/>(e.g. 'vocals')"]
        TrackClasses["Track Classes Input<br/>(e.g. 'drums, bass')"]
        InstructionBox["Instruction Textbox<br/>(GenerationParams.instruction)"]
    end
    
    subgraph "Code Entity Space (Constants & Logic)"
        TaskInstructions["TASK_INSTRUCTIONS<br/>(acestep/constants.py)"]
        TaskUtilsMixin["TaskUtilsMixin.generate_instruction<br/>(acestep/core/generation/handler/task_utils.py)"]
        GenerationParams["GenerationParams<br/>(acestep/inference.py)"]
    end
    
    subgraph "Processing Layer"
        LLMHandler["LLMHandler.generate_music_cot<br/>(acestep/llm_inference.py)"]
        AceStepHandler["AceStepHandler.generate_music<br/>(acestep/core/generation/handler/generate_music.py)"]
    end
    
    TaskDropdown --> TaskUtilsMixin
    TrackName --> TaskUtilsMixin
    TrackClasses --> TaskUtilsMixin
    TaskInstructions --> TaskUtilsMixin
    
    TaskUtilsMixin --> GenerationParams
    GenerationParams --> LLMHandler
    LLMHandler --> AceStepHandler
```

**Instruction Construction Logic (in `TaskUtilsMixin`):**
- **Lego**: Formats `TASK_INSTRUCTIONS["lego"]` with the specific `TRACK_NAME`: [acestep/core/generation/handler/task_utils.py:86-91]().
- **Extract**: Formats `TASK_INSTRUCTIONS["extract"]` with the specific `TRACK_NAME`: [acestep/core/generation/handler/task_utils.py:80-85]().
- **Complete**: Formats `TASK_INSTRUCTIONS["complete"]` with joined `TRACK_CLASSES`: [acestep/core/generation/handler/task_utils.py:92-98]().

**Sources:** [acestep/constants.py:8-8](), [acestep/core/generation/handler/task_utils.py:65-99](), [acestep/inference.py:110-111]()

---

## Task Type Details

### 1. Lego Task

**Purpose:** Generate a single isolated track (stem) without mixing it with other elements.

**Key Characteristics:**
- Produces clean, isolated audio (e.g., pure vocals, pure drums).
- Often uses `global_caption` for song-level context in SFT-stems lego tasks: [acestep/inference.py:123-123]().
- Supported tracks include `"vocals"`, `"drums"`, `"bass"`, `"guitar"`, `"keyboard"`, etc. (as seen in CLI options for `lego` task).

**Sources:** [acestep/inference.py:123-123](), [acestep/core/generation/handler/task_utils.py:86-91]()

---

### 2. Extract Task

**Purpose:** Extract a specific track from a mixed audio source.

**Key Characteristics:**
- Requires `src_audio` input in `GenerationParams`: [acestep/inference.py:115-115]().
- The `GenerateMusicRequestMixin._prepare_reference_and_source_audio` method processes `src_audio` for extraction: [acestep/core/generation/handler/generate_music_request.py:101-109]().
- Uses `TASK_INSTRUCTIONS["extract"]`: [acestep/core/generation/handler/task_utils.py:80-85]().

**Sources:** [acestep/inference.py:115-115](), [acestep/core/generation/handler/generate_music_request.py:101-109](), [acestep/core/generation/handler/task_utils.py:80-85]()

---

### 3. Complete Task

**Purpose:** Generate missing tracks to complete a partial mix.

**Key Characteristics:**
- Takes existing audio in `src_audio` and generates complementary tracks.
- Uses `TASK_INSTRUCTIONS["complete"]` which allows specifying multiple track classes to be added: [acestep/core/generation/handler/task_utils.py:92-98]().
- The `ConditioningBatchMixin._build_chunk_masks_and_src_latents` method handles the blending of source latents and new generation: [acestep/core/generation/handler/conditioning_batch.py:93-105]().

**Sources:** [acestep/core/generation/handler/task_utils.py:92-98](), [acestep/core/generation/handler/conditioning_batch.py:93-105]()

---

## Technical Implementation & Data Flow

### Multi-Track Pipeline

The generation process for advanced tasks follows the standard hybrid LM-DiT pipeline but with specific conditioning for tracks via masks and instructions.

Title: "Multi-Track Data Flow: From Request to Execution"
```mermaid
graph LR
    subgraph "Input Processing"
        Params["GenerationParams<br/>(acestep/inference.py)"]
        ReqMixin["GenerateMusicRequestMixin<br/>(acestep/core/generation/handler/generate_music_request.py)"]
    end
    
    subgraph "Batch Preparation"
        CondBatch["ConditioningBatchMixin._prepare_batch<br/>(acestep/core/generation/handler/conditioning_batch.py)"]
        CondMasks["ConditioningMasksMixin._build_chunk_masks_and_src_latents<br/>(acestep/core/generation/handler/conditioning_masks.py)"]
    end
    
    subgraph "Execution"
        ServExec["ServiceGenerateExecuteMixin._execute_service_generate_diffusion<br/>(acestep/core/generation/handler/service_generate_execute.py)"]
        DiT["Model.diffusion_loop<br/>(PyTorch/MLX)"]
    end
    
    Params --> ReqMixin
    ReqMixin --> CondBatch
    CondBatch --> CondMasks
    CondMasks --> ServExec
    ServExec --> DiT
```

**Key Implementation Details:**
- **Task Logic Determination**: The `TaskUtilsMixin.determine_task_type` helper computes boolean flags (`is_lego_task`, `is_cover_task`, etc.) that control masking logic: [acestep/core/generation/handler/task_utils.py:101-115]().
- **Batch Preparation**: `ConditioningBatchMixin._prepare_batch` coordinates the assembly of text tokens, lyric tokens, and source latents: [acestep/core/generation/handler/conditioning_batch.py:21-159]().
- **Diffusion Execution**: `ServiceGenerateExecuteMixin._execute_service_generate_diffusion` dispatches the prepared conditioning to either the PyTorch or MLX DiT backend: [acestep/core/generation/handler/service_generate_execute.py:157-161]().
- **Repaint Parameters**: For Lego and Complete tasks, `_resolve_repaint_config` determines `injection_ratio` and `crossfade_frames` to ensure smooth transitions between source and generated audio: [acestep/core/generation/handler/generate_music.py:26-49]().

**Sources:** [acestep/core/generation/handler/task_utils.py:101-115](), [acestep/core/generation/handler/conditioning_batch.py:21-159](), [acestep/core/generation/handler/service_generate_execute.py:157-161](), [acestep/core/generation/handler/generate_music.py:26-49]()

---

### Key Parameters for Advanced Tasks

| Parameter | Task Relevance | Code Reference |
|-----------|----------------|----------------|
| `task_type` | Determines masking and instruction templates | [acestep/inference.py:110-110]() |
| `instruction` | Guides the semantic focus of the DiT | [acestep/inference.py:111-111]() |
| `src_audio` | Required for Extract and Complete | [acestep/inference.py:115-115]() |
| `audio_cover_strength` | Strength of reference audio/codes influence | [acestep/inference.py:85-85]() |
| `repaint_injection_ratio` | Controls how much of the source is preserved | [acestep/core/generation/handler/service_generate_execute.py:79-79]() |

**Sources:** [acestep/inference.py:85-115](), [acestep/core/generation/handler/service_generate_execute.py:79-79]()

---

### Audio Post-Processing for Stems

After the DiT generates the track latents, the `AceStepHandler` performs decoding and saving.

- **Normalization**: Applied via `normalize_audio` to ensure consistent stem levels: [acestep/audio_utils.py:72-110]().
- **Fading**: Linear fades can be applied to prevent clicks in extracted segments using `apply_fade`: [acestep/audio_utils.py:25-69]().
- **Waveform Splicing**: For tasks involving source audio (Extract/Complete), `apply_repaint_waveform_splice` ensures a seamless transition between original and generated waveforms: [acestep/core/generation/handler/repaint_waveform_splice.py:1-17]().

**Sources:** [acestep/audio_utils.py:25-110](), [acestep/core/generation/handler/repaint_waveform_splice.py:1-17]()

---

# Page: LRC Lyrics & Timestamps

# LRC Lyrics & Timestamps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/core/generation/handler/conditioning_target_test.py](acestep/core/generation/handler/conditioning_target_test.py)
- [acestep/core/generation/handler/lyric_alignment_test.py](acestep/core/generation/handler/lyric_alignment_test.py)
- [acestep/core/generation/handler/lyric_score.py](acestep/core/generation/handler/lyric_score.py)
- [acestep/core/generation/handler/lyric_timestamp.py](acestep/core/generation/handler/lyric_timestamp.py)
- [acestep/core/scoring/__init__.py](acestep/core/scoring/__init__.py)
- [acestep/core/scoring/_dtw.py](acestep/core/scoring/_dtw.py)
- [acestep/core/scoring/dit_alignment.py](acestep/core/scoring/dit_alignment.py)
- [acestep/core/scoring/dit_score.py](acestep/core/scoring/dit_score.py)
- [acestep/core/scoring/scoring_test.py](acestep/core/scoring/scoring_test.py)
- [acestep/inference_repaint_cache_test.py](acestep/inference_repaint_cache_test.py)
- [acestep/ui/gradio/events/results/audio_transfer.py](acestep/ui/gradio/events/results/audio_transfer.py)
- [acestep/ui/gradio/events/results/audio_transfer_test.py](acestep/ui/gradio/events/results/audio_transfer_test.py)
- [acestep/ui/gradio/events/results/batch_queue_test.py](acestep/ui/gradio/events/results/batch_queue_test.py)
- [acestep/ui/gradio/events/results/generation_progress_repaint_cache_test.py](acestep/ui/gradio/events/results/generation_progress_repaint_cache_test.py)
- [acestep/ui/gradio/events/results/lrc_utils.py](acestep/ui/gradio/events/results/lrc_utils.py)
- [acestep/ui/gradio/events/results/session_artifacts.py](acestep/ui/gradio/events/results/session_artifacts.py)
- [acestep/ui/gradio/events/results/session_artifacts_test.py](acestep/ui/gradio/events/results/session_artifacts_test.py)
- [acestep/ui/gradio/events/results/session_artifacts_usage_test.py](acestep/ui/gradio/events/results/session_artifacts_usage_test.py)

</details>



## Purpose and Scope

This document describes the LRC (Lyrics) lyrics timestamping system in ACE-Step 1.5, which automatically generates time-synchronized lyrics for generated audio. The system analyzes the DiT model's cross-attention patterns between audio latents and lyric tokens to determine when each lyric line is sung, producing industry-standard LRC and VTT subtitle formats.

For information about the underlying DiT model architecture that enables lyric alignment, see [AceStepHandler - DiT Operations](). For the quality scoring system that uses similar cross-attention analysis, see [Quality Scoring System]().

**Key Capabilities:**
- Automatic timestamp generation from DiT cross-attention patterns.
- Support for multiple languages (English, Chinese, Japanese, etc.) via tokenizer integration.
- Export to LRC and WebVTT formats.
- Real-time subtitle display in Gradio UI.
- Manual and automatic generation modes.

Sources: [acestep/core/generation/handler/lyric_timestamp.py:1-147]()

---

## LRC Format Overview

### Standard LRC Format

LRC (Lyrics) is a text-based format for time-synchronized lyrics. Each line contains a timestamp in `[mm:ss.xx]` or `[mm:ss.xxx]` format followed by the lyric text.

**Format Specifications:**
- **Timestamp**: `[minutes:seconds.centiseconds]` or `[minutes:seconds.milliseconds]`.
- **Multi-timestamp**: Multiple timestamps on one line indicate repetition.
- **Metadata**: Lines starting with `[tag:value]` (e.g., `[ar:Artist]`, `[ti:Title]`).
- **Empty lines**: Represent instrumental sections.

Sources: [acestep/ui/gradio/events/results/lrc_utils.py:22-68]()

---

## Generation Architecture

### LRC Generation Pipeline

The generation of LRC data relies on the `LyricAlignmentCommonMixin`, which provides shared data preparation helpers for alignment methods. It specifically handles the extraction of lyric segments from token IDs and manages the layer configuration used for alignment.

Title: LRC Generation Flow
```mermaid
graph TB
    subgraph "Input: Generation Artifacts"
        PRED["pred_latent<br/>[B, T, D]<br/>Generated audio latent"]
        ENC_H["encoder_hidden_states<br/>[B, L, D]<br/>Text embeddings"]
        ENC_M["encoder_attention_mask<br/>[B, L]<br/>Valid token mask"]
        CTX["context_latents<br/>[B, T, D]<br/>Reference latents"]
        LYR["lyric_token_ids<br/>[B, L]<br/>Tokenized lyrics"]
    end
    
    subgraph "Parameters"
        DUR["total_duration_seconds<br/>Audio length in seconds"]
        LANG["vocal_language<br/>Language code (en/zh/ja/...)"]
        STEPS["inference_steps<br/>Generation steps used"]
        SEED["seed<br/>Reproducibility seed"]
        CUSTOM_LAYERS["custom_layers_config<br/>Optional attention layer/head map"]
    end
    
    subgraph "Core Processing"
        HANDLER["LyricTimestampMixin.get_lyric_timestamp()"]
        MODEL_DECODER["self.model.decoder<br/>(DiT Decoder)"]
        ALIGNER["MusicStampsAligner<br/>Cross-attention analysis"]
        MAPPER["Latent → Time Mapping<br/>25 Hz → seconds"]
        FORMAT["LRC Formatter<br/>Generate timestamp lines"]
    end
    
    subgraph "Output Formats"
        LRC_TEXT["LRC Text<br/>[00:12.34]Line 1<br/>[00:15.67]Line 2"]
        VTT_FILE["VTT File<br/>WEBVTT<br/>00:00:12.340 --> 00:00:15.670<br/>Line 1"]
    end
    
    PRED --> HANDLER
    ENC_H --> HANDLER
    ENC_M --> HANDLER
    CTX --> HANDLER
    LYR --> HANDLER
    DUR --> HANDLER
    LANG --> HANDLER
    STEPS --> HANDLER
    SEED --> HANDLER
    CUSTOM_LAYERS --> HANDLER

    HANDLER -- "Calls with xt, t_tensor, encoder_hidden_states, etc." --> MODEL_DECODER
    MODEL_DECODER -- "Returns decoder_outputs[2] (cross-attentions)" --> HANDLER
    HANDLER -- "Extracts pure_lyric_matrix" --> ALIGNER
    ALIGNER -- "stamps_align_info" --> MAPPER
    MAPPER -- "get_timestamps_and_lrc" --> FORMAT
    FORMAT --> LRC_TEXT
    LRC_TEXT --> VTT_FILE
```

**Pipeline Stages:**

1.  **Input Gathering**: Extract cached tensors from generation outputs. If tensors were offloaded to CPU or disk, `load_session_artifacts` [acestep/ui/gradio/events/results/session_artifacts.py:64-99]() restores them.
2.  **Alignment Configuration**: `_resolve_custom_layers_config` [acestep/core/generation/handler/lyric_alignment_common.py:47-52]() loads layer indices and head indices from the model config (e.g., `lyric_alignment_layers_config`) or uses defaults.
3.  **DiT Decoder Inference**: The `self.model.decoder` [acestep/core/generation/handler/lyric_timestamp.py:78-91]() is called with the generated latent (`pred_latent`), conditioning states, and a specific timestep (`t_last_val`) to obtain cross-attention maps.
4.  **Cross-Attention Analysis**: The system analyzes DiT model's attention weights between audio latents and lyric tokens via `MusicStampsAligner` [acestep/core/generation/handler/lyric_timestamp.py:113-124]().
5.  **Timestamp Mapping**: Convert latent frame indices (25 Hz) to audio timestamps (seconds) [acestep/core/generation/handler/lyric_timestamp.py:130-134]().
6.  **LRC Formatting**: Generate LRC text with `[mm:ss.xx]` timestamps.

Sources: [acestep/core/generation/handler/lyric_timestamp.py:15-141](), [acestep/ui/gradio/events/results/session_artifacts.py:64-123](), [acestep/ui/gradio/events/results/lrc_utils.py:22-68]()

---

## Core Components

### Artifact Persistence & Session Management

To support post-generation LRC creation without keeping large tensors in VRAM, the system persists "Session Artifacts". These are stored as `.session.npz` files beside the audio output.

Title: Session Artifact Data Flow
```mermaid
graph LR
    subgraph "acestep.ui.gradio.events.results.session_artifacts"
        A["persist_sample_session_artifacts(extra_outputs, sample_idx, json_path, audio_params)"]
        B["load_session_artifacts(path)"]
        C["artifact_to_alignment_tensors(artifact)"]
        D["_sample_tensor_to_numpy(value, sample_idx)"]
        F["_find_json_sidecar(path)"]
        G["_load_json(path)"]
    end
    
    subgraph "Storage"
        JSON_SIDECAR["JSON Sidecar (.json)"]
        NPZ_ARTIFACT["NPZ Artifact (.session.npz)"]
    end

    A -- "Saves selected tensors (pred_latents, lyric_token_ids, etc.)" --> NPZ_ARTIFACT
    A -- "Updates audio_params with 'session_artifact_file' and 'session_artifact_kind'" --> JSON_SIDECAR
    F -- "Resolves audio/json path to .json" --> JSON_SIDECAR
    G -- "Loads JSON content" --> JSON_SIDECAR
    B -- "Reads 'session_artifact_file' from JSON" --> JSON_SIDECAR
    B -- "Loads tensors from .npz" --> NPZ_ARTIFACT
    D -- "Extracts single sample from batch tensor" --> A
    NPZ_ARTIFACT -- "Returns dict[str, torch.Tensor]" --> B
    B -- "Returns dict[str, torch.Tensor]" --> C
```

The artifacts include `pred_latents`, `encoder_hidden_states`, `encoder_attention_mask`, `context_latents`, and `lyric_token_ids` [acestep/ui/gradio/events/results/session_artifacts.py:17-23](). The `persist_sample_session_artifacts` function [acestep/ui/gradio/events/results/session_artifacts.py:27-62]() saves these tensors as a `.npz` file and updates the corresponding JSON sidecar with the artifact's filename and kind. `load_session_artifacts` [acestep/ui/gradio/events/results/session_artifacts.py:64-99]() is responsible for loading these artifacts back into memory as PyTorch tensors.

Sources: [acestep/ui/gradio/events/results/session_artifacts.py:1-62]()

### Lyric Alignment Logic

The alignment logic is governed by layer configurations. For the 2B DiT model, a default configuration is used, while XL (4B) models must provide a custom `lyric_alignment_layers_config` in their `config.json` because of the different layer and head counts [acestep/core/generation/handler/lyric_alignment_common.py:8-12](). The `_sync_alignment_config` method [acestep/core/generation/handler/lyric_alignment_test.py:63-163]() handles loading and validating these configurations, falling back to defaults if the configuration is missing or malformed.

#### Layer Configuration Default (2B Model)
| Layer Index | Head Indices |
|-------------|--------------|
| 2           | [6]          |
| 3           | [10, 11]     |
| 4           | [3]          |
| 5           | [8, 9]       |
| 6           | [8]          |

Sources: [acestep/core/generation/handler/lyric_alignment_common.py:12-12]()

---

## Technical Implementation

### Latent-to-Time Conversion

Audio latents in ACE-Step operate at **25 Hz** (25 frames per second). The alignment process maps the DiT attention peaks to these latent indices, which are then converted to seconds.

### VTT Conversion and Formatting

The `parse_lrc_to_subtitles` function [acestep/ui/gradio/events/results/lrc_utils.py:22-118]() converts LRC text into structured subtitle dictionaries. It includes a smart merging algorithm where lines with a gap smaller than `MIN_DISPLAY_DURATION` (2.0s) are combined to prevent rapid subtitle flickering [acestep/ui/gradio/events/results/lrc_utils.py:74-100](). The `lrc_to_vtt_file` function [acestep/ui/gradio/events/results/lrc_utils.py:130-167]() then takes these subtitles and generates a WebVTT file.

#### VTT Timestamp Formatting
The system formats seconds into the `HH:MM:SS.mmm` format required by WebVTT via `_format_vtt_timestamp` [acestep/ui/gradio/events/results/lrc_utils.py:121-127]().

Sources: [acestep/ui/gradio/events/results/lrc_utils.py:22-154]()

---

## Generation Methods

### Manual Generation (On-Demand)

Manual LRC generation is triggered via `generate_lrc_handler` [acestep/ui/gradio/events/results/lrc_utils.py:209-240](). It attempts to recover tensors from the batch queue; if missing (e.g., due to `save_memory_mode`), it loads them from disk artifacts using `load_batch_sample_session_tensors` [acestep/ui/gradio/events/results/lrc_utils.py:19-20](). This ensures that LRC generation can still occur even if the original tensors have been offloaded from VRAM.

### Metadata Transfer for Editing

When generated audio is sent back to **Remix** or **Repaint** modes, the `_extract_metadata_for_editing` helper [acestep/ui/gradio/events/results/audio_transfer.py:42-58]() ensures that the generated lyrics and captions are preserved and populated in the source fields, allowing the user to iterate on specific segments. This is used by `send_audio_to_remix` [acestep/ui/gradio/events/results/audio_transfer.py:61-95]() and `send_audio_to_repaint` [acestep/ui/gradio/events/results/audio_transfer.py:99-130]().

Sources: [acestep/ui/gradio/events/results/audio_transfer.py:61-95](), [acestep/ui/gradio/events/results/session_artifacts_usage_test.py:45-77]()

---

## Technical Considerations

### Memory Management and Device Transfer

During alignment, tensors must be moved to the runtime device. The `_move_alignment_inputs_to_runtime` helper [acestep/core/generation/handler/lyric_alignment_common.py:54-69]() ensures that `pred_latent`, `encoder_hidden_states`, `encoder_attention_mask`, and `context_latents` are on the correct device and use the correct `dtype`.

To free VRAM during long sessions, `store_batch_in_queue` [acestep/ui/gradio/events/results/batch_queue.py:108-132]() automatically offloads CUDA tensors from previous batches to CPU. This is demonstrated in `test_store_offloads_cuda_tensor_to_cpu` [acestep/ui/gradio/events/results/batch_queue_test.py:134-156]().

Sources: [acestep/core/generation/handler/lyric_alignment_common.py:54-69](), [acestep/ui/gradio/events/results/batch_queue_test.py:108-132]()

### Error Handling

Standard error payloads are defined for both timestamping and scoring failures:
*   **`_lyric_timestamp_error`**: Returns a dictionary with `success: False` and an error string [acestep/core/generation/handler/lyric_alignment_common.py:108-116]().
*   **`_lyric_score_error`**: Returns a dictionary with zeroed scores and `success: False` [acestep/core/generation/handler/lyric_alignment_common.py:118-125]().

Sources: [acestep/core/generation/handler/lyric_alignment_common.py:108-125]()

---

# Page: Quality Scoring System

# Quality Scoring System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/core/generation/handler/lyric_alignment_test.py](acestep/core/generation/handler/lyric_alignment_test.py)
- [acestep/core/generation/handler/lyric_score.py](acestep/core/generation/handler/lyric_score.py)
- [acestep/core/generation/handler/lyric_timestamp.py](acestep/core/generation/handler/lyric_timestamp.py)
- [acestep/core/scoring/__init__.py](acestep/core/scoring/__init__.py)
- [acestep/core/scoring/_dtw.py](acestep/core/scoring/_dtw.py)
- [acestep/core/scoring/dit_alignment.py](acestep/core/scoring/dit_alignment.py)
- [acestep/core/scoring/dit_score.py](acestep/core/scoring/dit_score.py)
- [acestep/core/scoring/lm_score.py](acestep/core/scoring/lm_score.py)
- [acestep/core/scoring/lm_score_test.py](acestep/core/scoring/lm_score_test.py)
- [acestep/core/scoring/scoring_test.py](acestep/core/scoring/scoring_test.py)
- [acestep/ui/gradio/events/results/scoring.py](acestep/ui/gradio/events/results/scoring.py)
- [acestep/ui/gradio/events/results/scoring_test.py](acestep/ui/gradio/events/results/scoring_test.py)

</details>



The Quality Scoring System in ACE-Step 1.5 provides a multi-dimensional automatic quality evaluation framework. It combines Language Model (LM) perplexity analysis, Pointwise Mutual Information (PMI), and Diffusion Transformer (DiT) cross-attention alignment to verify how well generated audio matches text prompts and lyrics.

---

## System Overview

The system evaluates generations through two primary lenses:
1.  **Semantic & Metadata Alignment (LM-based)**: Uses the LM to calculate how likely the generated audio codes are given the conditioning (PMI) and how well metadata (BPM, Key) matches the synthesized content.
2.  **Phonetic & Temporal Alignment (DiT-based)**: Analyzes the cross-attention maps between audio latents and lyric tokens to ensure vocals appear at the correct timestamps.

### Scoring Architecture and Data Flow

The following diagram illustrates the relationship between the generation handlers and the specialized scoring modules.

```mermaid
graph TD
    subgraph "Input Space"
        Prompt["Text Prompt / Lyrics"]
        Codes["Audio Codes (LM Tokens)"]
        Metadata["LM Metadata (BPM, Key, etc.)"]
        ExtraTensorData["Extra Tensors (pred_latent, encoder_hidden_states, etc.)"]
    end

    subgraph "Logic Layer: LLMHandler & AceStepHandler"
        LLMH["LLMHandler<br/>(llm_handler.py)"]
        DITH["AceStepHandler<br/>(handler/mixins)"]
        ScoringEvent["calculate_score_handler<br/>(scoring.py)"]
    end

    subgraph "Scoring Engines"
        PMIEngine["PMI Scoring<br/>(lm_score.py)"]
        DiTAlignmentEngine["DiT Alignment Scoring<br/>(lyric_score.py)"]
        MusicLyricScorer["MusicLyricScorer<br/>(dit_score.py)"]
        MusicStampsAligner["MusicStampsAligner<br/>(dit_alignment.py)"]
    end

    Prompt --> ScoringEvent
    Codes --> ScoringEvent
    Metadata --> ScoringEvent
    ExtraTensorData --> ScoringEvent

    ScoringEvent -->|calls| LLMH
    ScoringEvent -->|calls| DITH

    LLMH -->|provides HF model| PMIEngine
    DITH -->|extracts attention| DiTAlignmentEngine

    PMIEngine -->|PMI Scores, Global Score| ScoringEvent
    DiTAlignmentEngine -->|LM Score, DiT Score| ScoringEvent

    DiTAlignmentEngine -- uses --> MusicLyricScorer
    DITH -- uses --> MusicStampsAligner

    ScoringEvent -->|Formatted Report| Output["UI Display"]
```

Sources: [acestep/core/scoring/lm_score.py:1-12](), [acestep/ui/gradio/events/results/scoring.py:26-68](), [acestep/core/generation/handler/lyric_score.py:11-26](), [acestep/core/scoring/dit_score.py:1-11](), [acestep/core/scoring/dit_alignment.py:1-15]()

---

## LM-Based Scoring (PMI & Perplexity)

The system uses **Pointwise Mutual Information (PMI)** to remove bias from the conditioning. PMI measures how much the audio codes improve the model's ability to predict the conditioning text.

### Mathematical Implementation
-   **PMI Formula**: `log P(condition|codes) - log P(condition)` [acestep/core/scoring/lm_score.py:21-41](). This measures how much the codes improve the prediction of the condition.
-   **Normalization**: Scores are mapped to a `[0, 1]` range using a sigmoid function: `1 / (1 + exp(-PMI / scale))` [acestep/core/scoring/lm_score.py:44-69](). A `scale` parameter controls sensitivity.

### Memory Management for Scoring
Because scoring requires a standard HuggingFace (HF) model but inference often uses optimized backends (vLLM/MLX), the system implements sophisticated VRAM management:

-   **Context Management**: The `_load_scoring_model_context` [acestep/core/scoring/lm_score.py:72-117]() ensures the HF model is moved to the accelerator only during the scoring pass and offloaded to CPU immediately after. This is crucial for `vllm` and `mlx` backends which use a separate HF model for scoring.
-   **vLLM Unloading**: For `vllm` backends, the `_temporary_unload_interactive_lm_for_scoring` context manager [acestep/core/scoring/lm_score.py:154-195]() temporarily unloads the entire vLLM runtime to free VRAM for the HF scorer, then restores the LM state once scoring is complete. This prevents Out-of-Memory (OOM) errors.
-   **VRAM Safeguards**: Scoring is automatically skipped if free VRAM is below specific thresholds (e.g., 32GB for 4B models) unless the backend supports restorable offloading [acestep/ui/gradio/events/results/scoring.py:19-23](), [acestep/ui/gradio/events/results/scoring.py:89-91](). The `_pmi_vram_skip_reason` function [acestep/ui/gradio/events/results/scoring.py:176-200]() determines if PMI scoring should be skipped based on available VRAM and model size.

Sources: [acestep/core/scoring/lm_score.py:118-152](), [acestep/core/scoring/lm_score_test.py:40-75](), [acestep/ui/gradio/events/results/scoring.py:116-140](), [acestep/ui/gradio/events/results/scoring_test.py:17-53]()

---

## DiT-Based Alignment Scoring

When audio codes are unavailable (e.g., in Cover or Repaint modes) or when phonetic precision is required, the system falls back to DiT alignment scoring. This is handled by the `LyricScoreMixin` [acestep/core/generation/handler/lyric_score.py:11-167]().

### LyricScoreMixin
The `LyricScoreMixin` performs a dual-pass evaluation. It compares the model's cross-attention on pure noise (representing the LM's prior) versus the denoised latents (the actual synthesis) [acestep/core/generation/handler/lyric_score.py:15-160]().

**Sequence of Operation**:
1.  **Input Preparation**: The `get_lyric_score` method [acestep/core/generation/handler/lyric_score.py:26-167]() takes `pred_latent`, `encoder_hidden_states`, `context_latents`, and `lyric_token_ids` as input. It concatenates `pred_latent` with a pure noise latent (`x0`) to create a batch for a dual forward pass.
2.  **Noise Sampling**: Generates deterministic noise using `_sample_noise_like` [acestep/core/generation/handler/lyric_alignment_common.py:71-83]().
3.  **Forward Pass**: Runs the DiT decoder (`self.model.decoder`) with `output_attentions=True` and `enable_early_exit=True` to capture internal attention maps for both the pure noise and the denoised latent [acestep/core/generation/handler/lyric_score.py:97-110]().
4.  **Attention Extraction**: The captured attention layers are stacked and separated into `all_layers_matrix_lm` (for the noise input) and `all_layers_matrix_dit` (for the denoised latent) [acestep/core/generation/handler/lyric_score.py:115-129]().
5.  **Lyric Segment Extraction**: The `_extract_lyric_segment` method [acestep/core/generation/handler/lyric_alignment_common.py:85-106]() identifies the relevant portion of the attention matrix corresponding to the actual lyrics, excluding header tokens.
6.  **Scoring with `MusicLyricScorer`**: An instance of `MusicLyricScorer` [acestep/core/scoring/dit_score.py:15-20]() is used to calculate `lm_score` and `dit_score` based on the extracted attention matrices [acestep/core/generation/handler/lyric_score.py:143-154](). This scorer evaluates metrics like Coverage, Monotonicity, and Path Confidence using Dynamic Time Warping (DTW) [acestep/core/scoring/dit_score.py:117-193]() and median filtering [acestep/core/scoring/_dtw.py:90-110]().

```mermaid
sequenceDiagram
    participant UI as Gradio Scoring Handler
    participant DITH as AceStepHandler (LyricScoreMixin)
    participant DEC as DiT Decoder (Transformer)
    participant MLS as MusicLyricScorer

    UI->>DITH: get_lyric_score(pred_latent, encoder_hidden_states, ..., lyric_token_ids)
    DITH->>DITH: _resolve_custom_layers_config()
    DITH->>DITH: _move_alignment_inputs_to_runtime()
    DITH->>DITH: Sample noise (x0)
    DITH->>DITH: Concatenate inputs: xt_lm (x0), xt_dit (denoised)
    DITH->>DEC: forward(hidden_states=[xt_lm, xt_dit], output_attentions=True)
    DEC-->>DITH: Attention Matrices (for both xt_lm and xt_dit)
    DITH->>DITH: Stack and separate attention matrices
    DITH->>DITH: _extract_lyric_segment()
    DITH->>MLS: _calculate_single_lyric_score(matrix=pure_matrix_lm, ...)
    MLS-->>DITH: lm_score
    DITH->>MLS: _calculate_single_lyric_score(matrix=pure_matrix_dit, ...)
    MLS-->>DITH: dit_score
    DITH-->>UI: {lm_score, dit_score, success}
```

Sources: [acestep/core/generation/handler/lyric_score.py:65-121](), [acestep/ui/gradio/events/results/scoring.py:116-135](), [acestep/core/scoring/dit_score.py:1-11](), [acestep/core/scoring/_dtw.py:1-110]()

---

## Interpreting Results

The UI aggregates these metrics into a readable report via `calculate_score_handler` [acestep/ui/gradio/events/results/scoring.py:26-41]().

| Score Type | Method | Range | Interpretation |
| :--- | :--- | :--- | :--- |
| **Global Quality** | Composite PMI | 0.0 - 1.0 | Overall musicality and prompt adherence. |
| **Caption PMI** | Perplexity Delta | 0.0 - 1.0 | How well the audio matches the style description. |
| **Metadata Recall** | Top-k Recall | 0.0 - 1.0 | Accuracy of BPM, Key, and Time Signature. |
| **LLM Lyrics Alignment** | Cross-Attention (LM prior) | 0.0 - 1.0 | How well lyrics align with audio energy *before* DiT denoising. |
| **DiT Lyrics Alignment** | Cross-Attention (DiT output) | 0.0 - 1.0 | How well lyrics align with audio energy *after* DiT denoising. |

**Condition Logic for PMI**:
-   **Positive PMI**: The audio codes help the model predict the prompt (Good match) [acestep/core/scoring/lm_score.py:37-37]().
-   **Zero PMI**: No correlation between codes and prompt [acestep/core/scoring/lm_score.py:38-38]().
-   **Negative PMI**: The audio codes hurt prediction of the prompt (Poor match) [acestep/core/scoring/lm_score.py:39-39]().

The `calculate_score_handler` [acestep/ui/gradio/events/results/scoring.py:150-164]() formats the output, indicating if PMI was skipped due to VRAM constraints or if alignment scores are provided as a fallback.

Sources: [acestep/core/scoring/lm_score.py:57-68](), [acestep/ui/gradio/events/results/scoring.py:150-164](), [acestep/ui/gradio/events/results/scoring.py:116-135]()

---

## Configuration & Layers

The alignment system is sensitive to specific Transformer layers and attention heads within the DiT model. The system synchronizes these configurations via the `_sync_alignment_config` method in `LyricAlignmentCommonMixin` [acestep/core/generation/handler/lyric_alignment_common.py:18-45]().

-   **Default Configuration**: If no specific configuration is found in the model, a default mapping of layers to attention heads is used [acestep/core/generation/handler/lyric_alignment_common.py:12-12](). For example, layer 2 uses head 6, layer 3 uses heads 10 and 11, etc.
-   **Model-Specific Configuration**: The system attempts to load `lyric_alignment_layers_config` from the model's `config.json` [acestep/core/generation/handler/lyric_alignment_common.py:29-30](). This allows different DiT models (e.g., 2B vs. 4B) to specify optimal layers and heads for alignment. String keys in the config (e.g., `"3": [18, 27]`) are automatically converted to integers [acestep/core/generation/handler/lyric_alignment_test.py:73-79]().
-   **Dynamic Updates**: The configuration is dynamically updated when models are switched, ensuring the correct layers are used for the currently loaded model [acestep/core/generation/handler/lyric_alignment_test.py:112-127]().

Sources: [acestep/core/generation/handler/lyric_alignment_common.py:1-45](), [acestep/core/generation/handler/lyric_alignment_test.py:63-163]()

---

# Page: External LM Captioning

# External LM Captioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/text_tasks/__init__.py](acestep/text_tasks/__init__.py)
- [acestep/text_tasks/external_ai_json_parsing.py](acestep/text_tasks/external_ai_json_parsing.py)
- [acestep/text_tasks/external_ai_json_parsing_test.py](acestep/text_tasks/external_ai_json_parsing_test.py)
- [acestep/text_tasks/external_ai_protocols.py](acestep/text_tasks/external_ai_protocols.py)
- [acestep/text_tasks/external_ai_protocols_test.py](acestep/text_tasks/external_ai_protocols_test.py)
- [acestep/text_tasks/external_ai_request_helpers.py](acestep/text_tasks/external_ai_request_helpers.py)
- [acestep/text_tasks/external_ai_request_helpers_test.py](acestep/text_tasks/external_ai_request_helpers_test.py)
- [acestep/text_tasks/external_ai_response_parsing.py](acestep/text_tasks/external_ai_response_parsing.py)
- [acestep/text_tasks/external_ai_response_parsing_test.py](acestep/text_tasks/external_ai_response_parsing_test.py)
- [acestep/text_tasks/external_ai_types.py](acestep/text_tasks/external_ai_types.py)
- [acestep/text_tasks/external_ai_types_test.py](acestep/text_tasks/external_ai_types_test.py)
- [acestep/text_tasks/external_lm_captioning.py](acestep/text_tasks/external_lm_captioning.py)
- [acestep/text_tasks/external_lm_captioning_fallback_locale.py](acestep/text_tasks/external_lm_captioning_fallback_locale.py)
- [acestep/text_tasks/external_lm_captioning_test.py](acestep/text_tasks/external_lm_captioning_test.py)
- [acestep/text_tasks/external_lm_model_cache.py](acestep/text_tasks/external_lm_model_cache.py)
- [acestep/text_tasks/external_lm_model_cache_test.py](acestep/text_tasks/external_lm_model_cache_test.py)
- [acestep/text_tasks/external_lm_model_discovery.py](acestep/text_tasks/external_lm_model_discovery.py)
- [acestep/text_tasks/external_lm_model_discovery_test.py](acestep/text_tasks/external_lm_model_discovery_test.py)
- [acestep/text_tasks/external_lm_providers.py](acestep/text_tasks/external_lm_providers.py)
- [acestep/text_tasks/external_lm_providers_test.py](acestep/text_tasks/external_lm_providers_test.py)
- [acestep/text_tasks/external_lm_runtime_store.py](acestep/text_tasks/external_lm_runtime_store.py)
- [acestep/text_tasks/external_lm_runtime_store_persistence_test.py](acestep/text_tasks/external_lm_runtime_store_persistence_test.py)
- [acestep/text_tasks/external_lm_runtime_store_test.py](acestep/text_tasks/external_lm_runtime_store_test.py)
- [acestep/text_tasks/passphrase_store.py](acestep/text_tasks/passphrase_store.py)
- [acestep/text_tasks/passphrase_store_test.py](acestep/text_tasks/passphrase_store_test.py)
- [acestep/text_tasks/secure_secret_store.py](acestep/text_tasks/secure_secret_store.py)
- [acestep/text_tasks/secure_secret_store_test.py](acestep/text_tasks/secure_secret_store_test.py)

</details>



The External LM Captioning system allows ACE-Step 1.5 to leverage third-party Large Language Models (LLMs) such as OpenAI (GPT-4o), Anthropic (Claude), and local providers like Ollama to enhance user prompts and generate structured musical metadata. This system bridges the gap between brief user intents and the highly detailed narrative captions required by the DiT (Diffusion Transformer) for high-quality music synthesis.

## System Architecture

The external captioning flow operates as a pre-generation pipeline. It transforms raw user input into an `ExternalAIPlan`, which contains an enriched narrative caption, lyrics, and technical metadata (BPM, Key, Time Signature).

### Data Flow and Transformation
The following diagram illustrates the transition from a user's natural language intent to the structured code entities used by the generation engine.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    UserIntent["User Input (Prompt/Lyrics)"] --> RequestBuilder["build_planning_messages()"]
    RequestBuilder --> ProtocolHandler["build_request_for_protocol()"]
    
    subgraph "External Provider (OpenAI/Anthropic/Ollama)"
        ProtocolHandler --> API["HTTP POST Request"]
        API --> RawResponse["Raw JSON/Text Response"]
    end
    
    RawResponse --> Parser["load_plan_json_object()"]
    Parser --> Validator["ExternalAIPlan (Dataclass)"]
    
    Validator --> Override["apply_user_metadata_overrides()"]
    Override --> FinalPlan["Final Generation Parameters"]

    style Validator stroke-width:2px
    style FinalPlan stroke-width:2px
```
Sources: `acestep/text_tasks/external_ai_request_helpers.py:19-37`(), `acestep/text_tasks/external_ai_json_parsing.py:13-32`(), `acestep/text_tasks/external_lm_captioning.py:32-64`()

## Core Components

### 1. Request Orchestration
The system builds complex prompts that instruct the external LM to act as a "Music Producer."

*   **Task Guidance:** `build_task_focus_guidance` provides specific instructions based on whether the user wants a full generation plan or just a formatting enhancement of existing text [acestep/text_tasks/external_ai_request_helpers.py:19-37]().
*   **Intent Signaling:** `build_intent_specific_guidance` parses the user's prompt for keywords like "instrumental" or "no vocals" to inject strict constraints into the LLM prompt, ensuring the generated `instrumental` boolean in the JSON matches the user's intent [acestep/text_tasks/external_ai_request_helpers.py:40-65]().

### 2. Protocol & Provider Management
The system supports multiple API protocols through a normalized interface.

| Protocol | Description | Implementation |
| :--- | :--- | :--- |
| `openai_chat` | Standard OpenAI-compatible Chat Completions API | [acestep/text_tasks/external_ai_request_helpers.py:131-141]() |
| `anthropic_messages` | Anthropic's Messages API (Claude 3/3.5) | [acestep/text_tasks/external_ai_request_helpers.py:111-129]() |

**Model Discovery and Caching**
To avoid manual configuration of model lists, the system includes an automated discovery mechanism:
*   **Discovery:** `discover_external_models` probes provider endpoints (e.g., `/v1/models` or Ollama's `/api/tags`) to find available models [acestep/text_tasks/external_lm_model_discovery.py:15-66]().
*   **Caching:** Discovered models are stored in a local JSON cache at `~/.local/share/acestep/config/external_lm_model_cache.json` to speed up UI population [acestep/text_tasks/external_lm_model_cache.py:13-22](). The cache uses a TTL (Time To Live) configurable via `ACESTEP_EXTERNAL_MODEL_CACHE_TTL_SEC`, defaulting to 43,200 seconds (12 hours) [acestep/text_tasks/external_lm_model_cache.py:37-38]().

### 3. Robust Response Parsing
External LLMs often return "dirty" responses containing conversational filler or markdown fences. The system uses a multi-stage recovery logic to extract valid JSON.

**Parsing Pipeline**
```mermaid
graph LR
    Raw["Raw Text"] --> Clean["normalize_model_content()"]
    Clean --> Balanced["extract_balanced_json_objects()"]
    Balanced --> Repair["repair_json_candidate()"]
    Repair --> Success["json.loads()"]
    
    Clean -- "If JSON Fails" --> Labelled["extract_labelled_plan_fields()"]
    Labelled --> Success
```
Sources: `acestep/text_tasks/external_ai_json_parsing.py:35-50`(), `acestep/text_tasks/external_ai_json_parsing.py:131-168`()

*   **Balanced Extraction:** `extract_balanced_json_objects` tracks brace depth to find valid JSON structures even when surrounded by other text [acestep/text_tasks/external_ai_json_parsing.py:61-101]().
*   **Labelled Fallback:** If the model fails to output JSON, `extract_labelled_plan_fields` uses regex to parse key-value pairs from plain text (e.g., "BPM: 120") [acestep/text_tasks/external_ai_json_parsing.py:131-168](). It supports various aliases such as "Key Scale", "Key-Scale", and "KeyScale" [acestep/text_tasks/external_ai_response_parsing_test.py:35-44]().

## Localization and Fallbacks

If an external provider is unreachable or returns a low-quality response (e.g., simply echoing the prompt), the system triggers a local fallback.

### Quality Checks
The `caption_needs_retry` function determines if the generated caption is too short or lacks sufficient enhancement compared to the original input. A retry is triggered if the generated caption is an exact echo or contains fewer than 6 words (or fewer than the original count plus 3) [acestep/text_tasks/external_lm_captioning.py:20-29]().

### Local Template Generation
When external AI fails, `build_localized_fallback_caption` constructs a narrative caption using internal templates. This ensures the DiT always receives a structured production brief.

| Language | Feature | Source |
| :--- | :--- | :--- |
| **English (en)** | Default narrative template | [acestep/text_tasks/external_lm_captioning_fallback_locale.py:8-19]() |
| **Japanese (ja)** | Localized prose (e.g., "BPM前後") | [acestep/text_tasks/external_lm_captioning_fallback_locale.py:30-39]() |
| **Chinese (zh)** | Localized prose (e.g., "律动大致稳定") | [acestep/text_tasks/external_lm_captioning_fallback_locale.py:40-49]() |
| **Hebrew (he)** | RTL localized prose (e.g., "הגרוב נשאר מעוגן") | [acestep/text_tasks/external_lm_captioning_fallback_locale.py:20-29]() |

Sources: `acestep/text_tasks/external_lm_captioning_fallback_locale.py:53-73`(), `acestep/text_tasks/external_lm_captioning.py:67-75`()

## Metadata Handling

The `ExternalAIPlan` dataclass serves as the primary data structure for the resulting plan [acestep/text_tasks/external_ai_types.py:13-24]().

### User Overrides
A critical feature of the system is `apply_user_metadata_overrides`. This function ensures that if a user manually specified a BPM or Key in the UI, those values "win" over any values suggested by the external LLM, preventing "provider drift" from ignoring user constraints [acestep/text_tasks/external_lm_captioning.py:32-64]().

Key features of metadata normalization:
*   **BPM:** Rounded to the nearest integer if provided as a decimal string [acestep/text_tasks/external_ai_response_parsing.py:45-52]().
*   **Filtering:** Metadata values like "unknown", "none", or "n/a" are filtered out during request intent building to avoid confusing the provider [acestep/text_tasks/external_lm_captioning.py:11-12](), [acestep/text_tasks/external_lm_captioning.py:96-97]().

Sources: `acestep/text_tasks/external_lm_captioning.py:32-64`(), `acestep/text_tasks/external_ai_types.py:13-32`(), `acestep/text_tasks/external_ai_response_parsing.py:38-52`()

---

# Page: LoRA Training System

# LoRA Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [acestep/core/generation/handler/lora/controls_test.py](acestep/core/generation/handler/lora/controls_test.py)
- [acestep/training/__init__.py](acestep/training/__init__.py)
- [acestep/training/configs.py](acestep/training/configs.py)
- [acestep/training/data_module.py](acestep/training/data_module.py)
- [acestep/training/dataset_builder.py](acestep/training/dataset_builder.py)
- [acestep/training/lora_checkpoint.py](acestep/training/lora_checkpoint.py)
- [acestep/training/lora_injection.py](acestep/training/lora_injection.py)
- [acestep/training/lora_utils.py](acestep/training/lora_utils.py)
- [acestep/training/test_lora_utils.py](acestep/training/test_lora_utils.py)
- [acestep/training/trainer.py](acestep/training/trainer.py)
- [acestep/training_v2/__init__.py](acestep/training_v2/__init__.py)
- [acestep/training_v2/cli/args.py](acestep/training_v2/cli/args.py)
- [acestep/training_v2/cli/common.py](acestep/training_v2/cli/common.py)
- [acestep/training_v2/cli/config_builder.py](acestep/training_v2/cli/config_builder.py)
- [acestep/training_v2/cli/train_fixed.py](acestep/training_v2/cli/train_fixed.py)
- [acestep/training_v2/cli/train_fixed_standalone_test.py](acestep/training_v2/cli/train_fixed_standalone_test.py)
- [acestep/training_v2/cli/validation.py](acestep/training_v2/cli/validation.py)
- [acestep/training_v2/configs.py](acestep/training_v2/configs.py)
- [acestep/training_v2/estimate.py](acestep/training_v2/estimate.py)
- [acestep/training_v2/optim.py](acestep/training_v2/optim.py)
- [acestep/training_v2/tensorboard_utils.py](acestep/training_v2/tensorboard_utils.py)
- [docs/en/Large_Scale_SFT_Training_Guide.md](docs/en/Large_Scale_SFT_Training_Guide.md)
- [docs/en/LoRA_Training_Tutorial.md](docs/en/LoRA_Training_Tutorial.md)
- [docs/ja/LoRA_Training_Tutorial.md](docs/ja/LoRA_Training_Tutorial.md)
- [docs/ko/LoRA_Training_Tutorial.md](docs/ko/LoRA_Training_Tutorial.md)
- [docs/zh/LoRA_Training_Tutorial.md](docs/zh/LoRA_Training_Tutorial.md)

</details>



This document provides a comprehensive overview of the LoRA training system in ACE-Step 1.5, which enables custom model personalization through efficient adapter training. The system follows a modular, three-stage pipeline designed for memory efficiency and high-performance training on consumer hardware.

For information about the broader system architecture, see [Core Architecture](#3). For training-specific configurations, see [Training Configuration](#6.4). For execution details, see [Training Execution & Monitoring](#6.5).

---

## Purpose and Architecture

The LoRA training system allows users to create custom music generation models by training Low-Rank Adaptation (LoRA) or Low-Rank Kronecker (LoKr) adapters on their own audio datasets. Unlike full model fine-tuning, adapter training is memory-efficient and produces small weights (typically 100-500MB) that can be hot-swapped at inference time.

The system is built around a **three-stage pipeline** that separates heavy compute from iterative training:

1.  **Dataset Building** - Scan audio files, auto-label with AI, and manage metadata.
2.  **Preprocessing** - Pre-compute VAE latents and condition embeddings into `.pt` tensor files.
3.  **Training** - Train adapters using pre-computed tensors via a Lightning Fabric-accelerated loop.

For details, see [Training Overview & Workflow](#6.1).

**Sources:** [acestep/training/trainer.py:1-6](), [acestep/training/dataset_builder.py:1-14](), [acestep/training/data_module.py:1-6]()

---

## Three-Stage Pipeline Overview

```mermaid
graph LR
    subgraph "Stage 1: Dataset Building"
        A1["Scan Audio<br/>Directory"] --> A2["DatasetBuilder"]
        A2 --> A3["Auto-Label<br/>with LLM"]
        A4["dataset.json"]
        A3 --> A4
    end
    
    subgraph "Stage 2: Preprocessing"
        B1["Load dataset.json"] --> B2["preprocess_audio_files()"]
        B2 --> B3["VAE Encode<br/>Audio → Latents"]
        B2 --> B4["Text/Cond Encoder<br/>→ Hidden States"]
        B3 --> B6["Save .pt<br/>Tensor Files"]
        B4 --> B6
        B6 --> B7["manifest.json"]
    end
    
    subgraph "Stage 3: Training"
        C1["Load Tensors"] --> C2["PreprocessedDataModule"]
        C2 --> C3["FixedLoRATrainer / LoRATrainer"]
        C3 --> C4["Flow-Matching Loop<br/>Logit-Normal Sampling"]
        C4 --> C5["Save Checkpoints"]
        C5 --> C6["Export .safetensors"]
    end
    
    A4 --> B1
    B7 --> C1
```

**Key Benefits:**
- **Decoupled Compute:** Stage 2 (encoding) is run once. Stage 3 (training) consumes tensors directly, bypassing the need to load the VAE or Text Encoder into VRAM during training [acestep/training/data_module.py:35-46]().
- **VRAM Efficiency:** Supports training on 16GB-24GB GPUs by offloading non-essential modules and using 8-bit Adam via `bitsandbytes` [acestep/training/trainer.py:33-40]().
- **Turbo Optimized:** Training uses the specific discrete timestep schedule required for ACE-Step Turbo models [acestep/training/configs.py:104-105]().

**Sources:** [acestep/training/data_module.py:35-46](), [acestep/training/trainer.py:33-40](), [acestep/training/configs.py:104-105]()

---

## Core Components and Classes

### Dataset Building & Metadata

The `DatasetBuilder` facilitates the creation and management of training datasets. It handles scanning audio files, associating them with metadata, and preparing them for preprocessing. For details, see [Dataset Building](#6.2).

| Class | File | Purpose |
|-------|------|---------|
| `DatasetBuilder` | [acestep/training/dataset_builder.py:7]() | Main orchestrator for scanning audio and managing the `dataset.json` lifecycle. |
| `AudioSample` | [acestep/training/dataset_builder.py:7]() | Dataclass representing a single audio file with its caption, lyrics, BPM, and key. |
| `DatasetMetadata` | [acestep/training/dataset_builder.py:7]() | Global settings for the dataset, including custom activation tags. |

**Sources:** [acestep/training/dataset_builder.py:1-14]()

### Training & Model Injection

The system supports two primary adapter types: LoRA (via PEFT) and LoKr (via LyCORIS). These adapters are injected into the DiT decoder of the ACE-Step model.

```mermaid
graph TB
    subgraph "Code Entity Space: Model Injection"
        DIT["AceStepConditionGenerationModel.decoder"]
        INJECT_LORA["inject_lora_into_dit()"]
        INJECT_LOKR["inject_lokr_into_dit()"]
        UNWRAP["_unwrap_decoder()"]
        
        DIT --> UNWRAP
        UNWRAP --> INJECT_LORA
        UNWRAP --> INJECT_LOKR
    end
    
    subgraph "Natural Language Space: Training Targets"
        TARGETS["Target Modules"]
        Q["q_proj"]
        K["k_proj"]
        V["v_proj"]
        O["o_proj"]
        
        TARGETS --> Q
        TARGETS --> K
        TARGETS --> V
        TARGETS --> O
    end
    
    INJECT_LORA -.-> TARGETS
    INJECT_LOKR -.-> TARGETS
```

| Function | File | Description |
|----------|------|-------------|
| `inject_lora_into_dit` | [acestep/training/lora_injection.py:168-180]() | Injects PEFT LoRA layers into the DiT attention projections. |
| `_unwrap_decoder` | [acestep/training/lora_injection.py:77-113]() | Recursively strips Fabric/PEFT/Compile wrappers to find the base DiT module. |
| `freeze_non_lora_parameters` | [acestep/training/lora_injection.py:136-166]() | Ensures only adapter weights are updated during the backward pass. |
| `merge_lora_weights` | [acestep/training/lora_utils.py:25-43]() | Permanently integrates LoRA adaptations into base model weights. |

**Sources:** [acestep/training/lora_injection.py:77-180](), [acestep/training/lora_utils.py:25-43](), [acestep/training/configs.py:12-38]()

---

## Preprocessing & Data Loading

The `PreprocessedTensorDataset` is the standard for high-speed training. It avoids the overhead of real-time audio decoding and encoding by loading pre-computed tensors directly. For details, see [Preprocessing & Data Loading](#6.3).

```mermaid
graph TB
    subgraph "Code Entity Space: Data Loading"
        PDM["PreprocessedDataModule"]
        PTD["PreprocessedTensorDataset"]
        COLLATE["collate_preprocessed_batch"]
        
        PDM --> PTD
        PTD --> COLLATE
    end
    
    subgraph "Tensor Data Keys"
        TL["target_latents: [T, 64]"]
        EHS["encoder_hidden_states: [L, D]"]
        CL["context_latents: [T, 65]"]
        AM["attention_mask: [T]"]
    end
    
    PTD -- "loads" --> TL
    PTD -- "loads" --> EHS
    PTD -- "loads" --> CL
    PTD -- "loads" --> AM
```

- **Padding:** `collate_preprocessed_batch` handles variable-length audio by padding to the longest sample in the batch [acestep/training/data_module.py:152-163]().
- **Safety:** `safe_path` validation is used to ensure dataset paths do not escape the authorized root [acestep/training/data_module.py:57-60]().

**Sources:** [acestep/training/data_module.py:35-163]()

---

## Training Configuration

Training is governed by primary dataclasses that define adapter structure and training loops. For comprehensive details on configuring your training run, see [Training Configuration](#6.4).

1.  **LoRAConfig:** Defines parameters for LoRA adapters, including rank (`r`), `alpha`, `dropout`, and `target_modules` [acestep/training/configs.py:12-38]().
2.  **LoKRConfig:** Specifies parameters for LoKr adapters, such as `linear_dim`, `factor`, and `weight_decompose` for Kronecker adaptation [acestep/training/configs.py:42-75]().
3.  **TrainingConfig:** Contains global training parameters like `learning_rate`, `batch_size`, and the Turbo-specific `shift=3.0` [acestep/training/configs.py:79-132]().

**Turbo Timestep Schedule:**
The original trainer uses 8 discrete timesteps derived from the `shift=3.0` schedule: `[1.0, 0.9545, 0.9, 0.8333, 0.75, 0.6429, 0.5, 0.3]` [acestep/training/trainer.py:61-70](). The Side-Step training system (training_v2) addresses issues with this discrete sampling and introduces continuous timestep sampling.

**Sources:** [acestep/training/configs.py:1-162](), [acestep/training/trainer.py:60-70]()

---

## Side-Step Training System (training_v2)

The `acestep.training_v2` module introduces the "Side-Step" training system, which is a corrected and enhanced version of the original LoRA trainer. This system addresses critical issues found in the original trainer, specifically regarding continuous timestep sampling and classifier-free guidance (CFG) dropout. It provides a robust CLI, an interactive wizard, and preset management for easier configuration. For a detailed guide, see [Side-Step Training System (training_v2)](#6.6).

**Key Improvements:**
-   **Continuous Timestep Sampling:** Correctly samples timesteps from a continuous distribution, aligning with the original model's training.
-   **CFG Dropout:** Implements proper CFG dropout during training, which was missing in the original trainer.
-   **CLI and Wizard:** Offers a user-friendly command-line interface (`train.py`) with an interactive wizard for configuring training runs [acestep/training_v2/cli/args.py:69-152]().
-   **Presets:** Supports saving and loading training configurations via presets, including several built-in options [acestep/training_v2/cli/args.py:300-301]().

**Sources:** [acestep/training_v2/cli/args.py:44-46](), [acestep/training_v2/cli/args.py:69-152](), [acestep/training_v2/cli/args.py:300-301]()

---

## Child Pages

For detailed guides on specific parts of the training system, refer to the following:

-   **[Training Overview & Workflow](#6.1)** — High-level concepts, LoRA vs LoKr, and the end-to-end lifecycle.
-   **[Dataset Building](#6.2)** — How to use `DatasetBuilder` to annotate audio and manage lyrics.
-   **[Preprocessing & Data Loading](#6.3)** — Offline tensor generation and the `PreprocessedDataModule`.
-   **[Training Configuration](#6.4)** — Deep dive into hyperparameters and hardware-specific precision (BF16/FP16).
-   **[Training Execution & Monitoring](#6.5)** — Managing the training loop, checkpointing, and real-time loss tracking.
-   **[Side-Step Training System (training_v2)](#6.6)** — Guide to the corrected Side-Step training system, its CLI, wizard, and fixed training loop.

**Sources:** [acestep/training/trainer.py](), [acestep/training/data_module.py](), [acestep/training_v2/cli/args.py]()

---

# Page: Training Overview & Workflow

# Training Overview & Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [acestep/core/generation/handler/lora/controls_test.py](acestep/core/generation/handler/lora/controls_test.py)
- [acestep/training/__init__.py](acestep/training/__init__.py)
- [acestep/training/configs.py](acestep/training/configs.py)
- [acestep/training/data_module.py](acestep/training/data_module.py)
- [acestep/training/dataset_builder.py](acestep/training/dataset_builder.py)
- [acestep/training/lora_checkpoint.py](acestep/training/lora_checkpoint.py)
- [acestep/training/lora_injection.py](acestep/training/lora_injection.py)
- [acestep/training/lora_utils.py](acestep/training/lora_utils.py)
- [acestep/training/test_lora_utils.py](acestep/training/test_lora_utils.py)
- [acestep/training/trainer.py](acestep/training/trainer.py)
- [docs/en/LoRA_Training_Tutorial.md](docs/en/LoRA_Training_Tutorial.md)
- [docs/ja/LoRA_Training_Tutorial.md](docs/ja/LoRA_Training_Tutorial.md)
- [docs/ko/LoRA_Training_Tutorial.md](docs/ko/LoRA_Training_Tutorial.md)
- [docs/zh/LoRA_Training_Tutorial.md](docs/zh/LoRA_Training_Tutorial.md)

</details>





This page provides an overview of the ACE-Step LoRA/LoKr training system architecture and workflow. It covers the two-phase preprocessing-then-train pipeline, core training components, and how they interact to enable efficient fine-tuning of the DiT decoder.

For details on dataset preparation and audio file management, see [6.2 Dataset Building](). For preprocessing tensor generation, see [6.3 Preprocessing & Data Loading](). For configuration options and hyperparameter tuning, see [6.4 Training Configuration](). For training execution details, see [6.5 Training Execution & Monitoring]().

## Purpose and Scope

The ACE-Step training system enables fine-tuning of the DiT decoder using LoRA (Low-Rank Adaptation) or LoKr (Low-Rank Kronecker) adapters. This allows users to customize the model for specific musical styles, voices, or instruments without training the entire 1.5B parameter DiT model. The system uses a **preprocessing-then-train** workflow that separates expensive encoding operations (VAE, text encoder) from the training loop, achieving optimal performance on consumer hardware [acestep/training/trainer.py:1-6]().

**Key Design Features:**
- **Parameter efficiency**: Only trains a small fraction of model parameters (8-64M trainable params vs 1.5B frozen) [acestep/training/lora_injection.py:156-166]().
- **Memory efficiency**: Offline preprocessing eliminates VAE/text encoder from training memory footprint [acestep/training/data_module.py:35-46]().
- **Hardware adaptability**: Automatic device-aware mixed precision (bf16/fp16/fp32) [acestep/training/trainer.py:82-99]().
- **Production-ready**: Lightning Fabric integration for distributed training, mixed precision, and checkpointing [acestep/training/trainer.py:22-31]().

## LoRA and LoKr Concepts

### LoRA (Low-Rank Adaptation)

LoRA decomposes weight updates into low-rank matrices. During training, the base model weights remain frozen while only the injected adapter matrices are learned [acestep/training/lora_injection.py:136-154]().

**Implementation**: LoRA is injected into the DiT decoder's attention layers (`q_proj`, `k_proj`, `v_proj`, `o_proj`) using the PEFT library [acestep/training/lora_injection.py:116-133]().

**Configuration Parameters** ([acestep/training/configs.py:12-38]()):
- `r`: Rank (default: 8, determines adapter capacity).
- `alpha`: Scaling factor (default: 16).
- `dropout`: Dropout rate for regularization (default: 0.1).
- `target_modules`: Which layers to adapt (default: attention projections).

### LoKr (Low-Rank Kronecker)

LoKr uses Kronecker product factorization for more expressive adaptations, often representing weight updates with fewer parameters than standard LoRA while maintaining performance [acestep/training/configs.py:42-59]().

**Implementation**: LoKr is injected using the LyCORIS library [acestep/training/lokr_utils.py:50-55]().

**Configuration Parameters** ([acestep/training/configs.py:42-76]()):
- `linear_dim`: Dimension of low-rank matrices (default: 64).
- `linear_alpha`: Scaling factor (default: 128).
- `decompose_both`: Whether to decompose both factors.
- `use_tucker`: Enable Tucker decomposition.

Sources: [acestep/training/configs.py:11-76](), [acestep/training/lora_injection.py:116-133](), [acestep/training/lokr_utils.py:1-55]()

## Two-Phase Training Workflow

The system architecture enforces a strict separation between data preparation and the training loop to maximize VRAM efficiency.

```mermaid
graph TB
    subgraph "Phase 1: Offline Preprocessing"
        Audio["Audio Files<br/>(FLAC/WAV/MP3)"]
        Metadata["Dataset Metadata<br/>(JSON)"]
        Builder["DatasetBuilder<br/>acestep/training/dataset_builder.py"]
        
        VAE["VAE Encoder<br/>Oobleck codec"]
        TextEnc["Text Encoder<br/>T5-base or CLAP"]
        
        Tensors["Preprocessed Tensors<br/>(*.pt files)"]
        Manifest["manifest.json"]
        
        Audio --> Builder
        Metadata --> Builder
        Builder --> VAE
        Builder --> TextEnc
        VAE --> Tensors
        TextEnc --> Tensors
        Builder --> Manifest
    end
    
    subgraph "Phase 2: Training Loop"
        TensorDataset["PreprocessedTensorDataset<br/>acestep/training/data_module.py"]
        DataModule["PreprocessedDataModule<br/>Lightning DataModule"]
        
        Trainer["LoRATrainer<br/>acestep/training/trainer.py"]
        Module["PreprocessedLoRAModule<br/>acestep/training/trainer.py"]
        
        DiT["DiT Decoder<br/>(frozen base + LoRA)"]
        Fabric["Lightning Fabric<br/>Mixed precision + distributed"]
        
        Checkpoint["Checkpoints<br/>(SafeTensors)"]
        
        Tensors --> TensorDataset
        Manifest --> TensorDataset
        TensorDataset --> DataModule
        DataModule --> Trainer
        Trainer --> Module
        Module --> DiT
        Trainer --> Fabric
        Fabric --> Checkpoint
    end
    
    Checkpoint -.resume.-> Trainer
```
Title: Training Workflow Overview

**Phase 1: Offline Preprocessing**
1. User selects audio files and provides metadata using `DatasetBuilder` [acestep/training/dataset_builder.py:7-8]().
2. Audio is encoded to latents using the VAE codec, and text inputs are encoded to hidden states [acestep/training/data_module.py:35-46]().
3. Tensors are saved to `.pt` files with a `manifest.json` index [acestep/training/data_module.py:63-80]().

**Phase 2: Training Loop**
1. `PreprocessedTensorDataset` loads `.pt` files directly, eliminating VAE/text encoder overhead [acestep/training/data_module.py:133-150]().
2. `PreprocessedLoRAModule` or `PreprocessedLoKRModule` implements the training logic on the DiT decoder [acestep/training/trainer.py:41-47]().
3. Lightning Fabric handles device management and mixed precision [acestep/training/trainer.py:22-31]().

Sources: [acestep/training/data_module.py:35-150](), [acestep/training/trainer.py:1-70](), [acestep/training/dataset_builder.py:7-14]()

## Training System Architecture

This diagram bridges the conceptual training components with their implementation classes and functions.

```mermaid
graph TB
    subgraph "Configuration Space"
        LoRAConfig["LoRAConfig<br/>(acestep/training/configs.py:12)"]
        LoKRConfig["LoKRConfig<br/>(acestep/training/configs.py:42)"]
        TrainingConfig["TrainingConfig<br/>(acestep/training/configs.py:79)"]
    end
    
    subgraph "Trainer Logic"
        LoRATrainer["LoRATrainer<br/>(acestep/training/trainer.py)"]
        PreprocessedLoRAModule["PreprocessedLoRAModule<br/>(acestep/training/trainer.py)"]
        PreprocessedDataModule["PreprocessedDataModule<br/>(acestep/training/data_module.py)"]
    end
    
    subgraph "Model Space"
        DiTDecoder["DiT Decoder<br/>(nn.Module)"]
        PEFTInjection["inject_lora_into_dit<br/>(acestep/training/lora_injection.py)"]
        LyCORISInjection["inject_lokr_into_dit<br/>(acestep/training/lokr_utils.py)"]
    end
    
    LoRAConfig --> LoRATrainer
    LoKRConfig --> LoRATrainer
    TrainingConfig --> LoRATrainer
    
    LoRATrainer --> PreprocessedLoRAModule
    LoRATrainer --> PreprocessedDataModule
    
    PreprocessedLoRAModule --> PEFTInjection
    PreprocessedLoRAModule --> LyCORISInjection
    
    PEFTInjection --> DiTDecoder
    LyCORISInjection --> DiTDecoder
```
Title: Training System Architecture

**Component Responsibilities:**

| Component | File | Responsibility |
|-----------|------|----------------|
| `LoRAConfig` | [acestep/training/configs.py:12-38]() | LoRA adapter configuration (rank, alpha, dropout). |
| `TrainingConfig` | [acestep/training/configs.py:79-162]() | Training hyperparameters (lr, batch size, epochs). |
| `PreprocessedLoRAModule` | [acestep/training/trainer.py:44]() | Lightning module for LoRA training logic. |
| `PreprocessedDataModule` | [acestep/training/data_module.py:20-30]() | Lightning DataModule for tensor loading. |
| `inject_lora_into_dit()` | [acestep/training/lora_injection.py:168-213]() | PEFT-based LoRA adapter injection. |
| `save_lora_weights()` | [acestep/training/lora_checkpoint.py]() | Saving adapter-only weights. |

Sources: [acestep/training/configs.py:1-162](), [acestep/training/lora_injection.py:168-213](), [acestep/training/trainer.py:41-47]()

## Training Data Flow

The training flow utilizes discrete timesteps from the turbo schedule to match inference behavior.

```mermaid
sequenceDiagram
    participant User
    participant Trainer as "LoRATrainer"
    participant Data as "PreprocessedDataModule"
    participant Module as "PreprocessedLoRAModule"
    participant DiT as "DiT Decoder"
    
    User->>Trainer: train()
    Trainer->>Module: Initialize(model, adapter_config)
    Module->>Module: inject_lora_into_dit()
    Module->>Module: freeze_non_lora_parameters()
    
    Trainer->>Data: setup('fit')
    Data->>Data: Load manifest.json
    
    loop Each Epoch
        loop Each Batch
            Data->>Module: Batch (target_latents, encoder_hidden_states)
            Module->>Module: sample_timesteps() [TURBO_SHIFT3_TIMESTEPS]
            Module->>DiT: forward(x_t, t, cond)
            DiT-->>Module: loss
            Module-->>Trainer: step_result
            Trainer->>Trainer: Fabric.backward(loss)
            Trainer->>Trainer: optimizer.step()
        end
    end
```
Title: Training Data Flow

**Key Implementation Details:**

1.  **Discrete Timestep Sampling** ([acestep/training/trainer.py:61-70]()): Training uses fixed timesteps from the turbo shift=3.0 schedule (8 steps total: `[1.0, 0.9545, 0.9, 0.8333, 0.75, 0.6429, 0.5, 0.3]`).
2.  **Mixed Precision** ([acestep/training/trainer.py:82-99]()): Automatically selects `bf16-mixed` for CUDA/XPU and `16-mixed` for MPS.
3.  **Memory Optimization**: The system recommends at least 16GB VRAM, with 20GB+ preferred for full-length songs [docs/en/LoRA_Training_Tutorial.md:3-9]().
4.  **Trainable Param Protection** ([acestep/training/trainer.py:102-114]()): Trainable parameters are forced to `fp32` to maintain numerical stability during mixed-precision updates.

Sources: [acestep/training/trainer.py:61-114](), [docs/en/LoRA_Training_Tutorial.md:3-9](), [acestep/training/lora_injection.py:136-166]()

## Memory Optimization and Platform Support

ACE-Step 1.5 is optimized for various hardware backends using Lightning Fabric [acestep/training/trainer.py:22-31]().

| Feature | CUDA / XPU | MPS (Apple Silicon) | CPU |
|-----------|--------------|----------------------|-------|
| **Compute Dtype** | `bfloat16` | `float16` | `float32` |
| **Fabric Precision** | `bf16-mixed` | `16-mixed` | `32-true` |
| **8-bit Adam** | Supported (bnb) | Not Supported | Not Supported |

**Optimizer Selection** ([acestep/training/trainer.py:33-41]()): The trainer attempts to use 8-bit Adam from `bitsandbytes` to save VRAM on CUDA devices. If unavailable, it falls back to standard `AdamW`.

**Gradient Monitoring** ([acestep/training/trainer.py:117-129]()): The system includes utilities to count and detail non-finite gradients (`NaN`/`Inf`) to help debug training instability in mixed-precision environments [acestep/training/trainer.py:160-201]().

Sources: [acestep/training/trainer.py:22-129](), [acestep/training/trainer.py:160-201]()

---

# Page: Dataset Building

# Dataset Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [acestep/training/__init__.py](acestep/training/__init__.py)
- [acestep/training/configs.py](acestep/training/configs.py)
- [acestep/training/data_module.py](acestep/training/data_module.py)
- [acestep/training/dataset_builder.py](acestep/training/dataset_builder.py)
- [acestep/training/dataset_builder_modules/__init__.py](acestep/training/dataset_builder_modules/__init__.py)
- [acestep/training/dataset_builder_modules/audio_io.py](acestep/training/dataset_builder_modules/audio_io.py)
- [acestep/training/dataset_builder_modules/builder.py](acestep/training/dataset_builder_modules/builder.py)
- [acestep/training/dataset_builder_modules/core.py](acestep/training/dataset_builder_modules/core.py)
- [acestep/training/dataset_builder_modules/csv_metadata.py](acestep/training/dataset_builder_modules/csv_metadata.py)
- [acestep/training/dataset_builder_modules/dataframe.py](acestep/training/dataset_builder_modules/dataframe.py)
- [acestep/training/dataset_builder_modules/label_all.py](acestep/training/dataset_builder_modules/label_all.py)
- [acestep/training/dataset_builder_modules/label_single.py](acestep/training/dataset_builder_modules/label_single.py)
- [acestep/training/dataset_builder_modules/label_utils.py](acestep/training/dataset_builder_modules/label_utils.py)
- [acestep/training/dataset_builder_modules/metadata.py](acestep/training/dataset_builder_modules/metadata.py)
- [acestep/training/dataset_builder_modules/scan.py](acestep/training/dataset_builder_modules/scan.py)
- [acestep/training/dataset_builder_modules/serialization.py](acestep/training/dataset_builder_modules/serialization.py)
- [acestep/training/lora_checkpoint.py](acestep/training/lora_checkpoint.py)
- [acestep/training/lora_injection.py](acestep/training/lora_injection.py)
- [acestep/training/lora_utils.py](acestep/training/lora_utils.py)
- [acestep/training/test_lora_utils.py](acestep/training/test_lora_utils.py)
- [acestep/training/trainer.py](acestep/training/trainer.py)

</details>





## Purpose and Scope

Dataset Building is the foundational stage of the LoRA/LoKr training pipeline in ACE-Step 1.5. This stage involves scanning raw audio, generating or associating metadata, and performing offline preprocessing to convert media files into optimized tensor formats for training. By decoupling data preparation from the training loop, the system significantly reduces peak VRAM usage and improves training throughput.

This page covers:
- Scanning directories for audio files and sidecar metadata.
- Automated AI labeling via the `LLMHandler` and `AceStepHandler`.
- Dataset organization and manifest generation.
- The `PreprocessedTensorDataset` architecture for efficient training.

Sources: [acestep/training/dataset_builder.py:1-14](), [acestep/training/data_module.py:35-46]()

---

## Core Data Structures

### AudioSample
The `AudioSample` class (defined in the `dataset_builder_modules`) is the primary unit of data. It encapsulates file paths and musical metadata.

| Field | Type | Purpose |
|-------|------|---------|
| `audio_path` | `str` | Absolute path to the source audio file. |
| `caption` | `str` | Textual description of style, mood, and genre. |
| `lyrics` | `str` | The vocal text or `[Instrumental]` tag. |
| `bpm` | `int` | Beats per minute for rhythmic conditioning. |
| `keyscale` | `str` | Musical key (e.g., "C major"). |
| `duration` | `int` | Duration in seconds, calculated during scanning. |
| `labeled` | `bool` | Status flag for AI-assisted metadata generation. |

Sources: [acestep/training/dataset_builder_modules/scan.py:70-79]()

### PreprocessedTensorDataset
Unlike standard audio datasets that load and encode on-the-fly, the `PreprocessedTensorDataset` loads `.pt` files containing pre-computed latents. This removes the need for the VAE or Text Encoder to be active during the main training loop.

| Tensor Key | Shape | Description |
|------------|-------|-------------|
| `target_latents` | `[T, 64]` | VAE-encoded audio latents. |
| `encoder_hidden_states` | `[L, D]` | Condition encoder output (Text/Lyrics). |
| `context_latents` | `[T, 65]` | Source context for diffusion. |
| `attention_mask` | `[T]` | Mask for variable-length audio sequences. |

Sources: [acestep/training/data_module.py:35-46](), [acestep/training/data_module.py:133-149]()

---

## Directory Scanning and Metadata Discovery

The `DatasetBuilder` uses a recursive scanning mechanism to discover audio files and associate them with "sidecar" files.

### Metadata File Conventions
The system looks for files sharing the same base name as the audio:
- **Captions**: `<basename>.caption.txt` [acestep/training/dataset_builder_modules/audio_io.py:30-38]()
- **JSON Metadata**: `<basename>.json` (contains `bpm`, `keyscale`, `language`) [acestep/training/dataset_builder_modules/audio_io.py:41-69]()
- **Lyrics**: `<basename>.lyrics.txt` or fallback to `<basename>.txt` [acestep/training/dataset_builder_modules/audio_io.py:72-85]()

### Discovery Logic
```mermaid
graph TD
    subgraph "Code Entity Space"
        SCAN["ScanMixin.scan_directory()"]
        AIO["audio_io.py"]
        CSV["csv_metadata.py"]
        MODELS["models.py"]
    end

    subgraph "Natural Language / File Space"
        DIR["Audio Directory"]
        WAV[".wav / .mp3 / .flac"]
        TXT[".txt / .lyrics.txt"]
        JSON_FILE[".json metadata"]
        CSV_FILE["key_bpm.csv"]
    end

    DIR --> SCAN
    SCAN -->|"os.walk()"| WAV
    WAV -->|"get_audio_duration()"| AIO
    WAV -->|"load_caption_file()"| AIO
    WAV -->|"load_lyrics_file()"| AIO
    SCAN -->|"load_csv_metadata()"| CSV
    CSV_FILE -.-> CSV
    
    AIO -->|"Instantiate"| SAMPLE["AudioSample Object"]
    CSV -->|"Update Fields"| SAMPLE
    SAMPLE -->|"Collect"| LIST["self.samples"]
```
Sources: [acestep/training/dataset_builder_modules/scan.py:15-52](), [acestep/training/dataset_builder_modules/audio_io.py:30-85]()

---

## AI Auto-Labeling

The `LabelAllMixin` provides functionality to automatically populate missing metadata using the system's inference handlers. This process is essential for Supervised Fine-Tuning (SFT) quality.

### Labeling Workflow
1. **Filtering**: The system identifies samples requiring labeling based on the `only_unlabeled` flag [acestep/training/dataset_builder_modules/label_all.py:24-29]().
2. **Execution**: The `label_sample` method (called via `label_all_samples`) utilizes the `LLMHandler` to generate captions and the `AceStepHandler` to verify audio compatibility [acestep/training/dataset_builder_modules/label_all.py:42-50]().
3. **Persistence**: The API routes (`train_api_dataset_auto_label_sync_route.py`) ensure that as each sample is labeled, it is incrementally saved to a `manifest.json` and a `.jsonl` log to prevent data loss during long runs.

### Runtime Management
To save VRAM during labeling, the `RuntimeComponentManager` offloads the heavy DiT decoder to the CPU while the LLM is active, then restores it afterward.

Sources: [acestep/training/dataset_builder_modules/label_all.py:9-66]()

---

## Data Flow: From Audio to Tensors

The transition from raw media to training-ready tensors involves a collation process that handles variable-length audio sequences through padding.

```mermaid
sequenceDiagram
    participant DB as DatasetBuilder
    participant DM as PreprocessedDataModule
    participant DS as PreprocessedTensorDataset
    participant COL as collate_preprocessed_batch
    participant T as Trainer

    DB->>DS: Save .pt files to disk
    DM->>DS: Instantiate(tensor_dir)
    DS->>DS: Load manifest.json
    T->>DM: Request Batch
    DM->>DS: __getitem__(idx)
    DS-->>DM: Raw Tensors [T, 64]
    DM->>COL: Collate List[Dict]
    Note over COL: Find max_latent_len in batch
    COL->>COL: Pad target_latents to max_T
    COL->>COL: Pad attention_mask to max_T
    COL-->>T: Stacked Batch Tensor
```
Sources: [acestep/training/data_module.py:48-93](), [acestep/training/data_module.py:152-192]()

---

## Implementation Details

### Audio I/O and Duration
Duration detection is critical for sequence length management. The system prioritizes `torchcodec` (available in `torchaudio >= 2.9`) for high-performance metadata extraction, falling back to `soundfile` for compatibility on platforms like ROCm or Intel XPU [acestep/training/dataset_builder_modules/audio_io.py:91-108]().

### Path Safety
All dataset operations use the `safe_path` utility to prevent directory traversal attacks and ensure that relative paths in manifests are resolved correctly against the `tensor_dir` [acestep/training/data_module.py:57-60](), [acestep/training/data_module.py:108-114]().

### Batch Collation
The `collate_preprocessed_batch` function is responsible for:
- Padding `target_latents` (shape `[T, 64]`) and `context_latents` (shape `[T, 65]`) to the longest sequence in the batch [acestep/training/data_module.py:175-192]().
- Generating `attention_masks` to ensure the loss function ignores padded regions during training [acestep/training/data_module.py:183-187]().

Sources: [acestep/training/dataset_builder_modules/audio_io.py:88-108](), [acestep/training/data_module.py:152-205](), [acestep/training/path_safety.py:1-20]()

---

# Page: Preprocessing & Data Loading

# Preprocessing & Data Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [acestep/training/__init__.py](acestep/training/__init__.py)
- [acestep/training/configs.py](acestep/training/configs.py)
- [acestep/training/data_module.py](acestep/training/data_module.py)
- [acestep/training/data_module_test.py](acestep/training/data_module_test.py)
- [acestep/training/dataset_builder.py](acestep/training/dataset_builder.py)
- [acestep/training/dataset_builder_modules/preprocess.py](acestep/training/dataset_builder_modules/preprocess.py)
- [acestep/training/dataset_builder_modules/preprocess_context.py](acestep/training/dataset_builder_modules/preprocess_context.py)
- [acestep/training/dataset_builder_modules/preprocess_encoder.py](acestep/training/dataset_builder_modules/preprocess_encoder.py)
- [acestep/training/dataset_builder_modules/preprocess_lyrics.py](acestep/training/dataset_builder_modules/preprocess_lyrics.py)
- [acestep/training/dataset_builder_modules/preprocess_manifest.py](acestep/training/dataset_builder_modules/preprocess_manifest.py)
- [acestep/training/dataset_builder_modules/preprocess_vae.py](acestep/training/dataset_builder_modules/preprocess_vae.py)
- [acestep/training/lokr_utils.py](acestep/training/lokr_utils.py)
- [acestep/training/lora_checkpoint.py](acestep/training/lora_checkpoint.py)
- [acestep/training/lora_injection.py](acestep/training/lora_injection.py)
- [acestep/training/lora_utils.py](acestep/training/lora_utils.py)
- [acestep/training/test_lora_utils.py](acestep/training/test_lora_utils.py)
- [acestep/training/trainer.py](acestep/training/trainer.py)

</details>



## Purpose and Scope

This page documents the preprocessing pipeline and data loading infrastructure for LoRA/LoKr training in ACE-Step 1.5. Preprocessing separates expensive encoding operations—specifically VAE audio encoding and text embedding—from the training loop. This architecture enables significantly faster training iterations and lower VRAM utilization by ensuring only the DiT decoder resides on the GPU during the training phase [acestep/training/trainer.py:1-6]().

The preprocessing stage follows [Dataset Building](6.2) and precedes [Training Execution](6.5). For details on training parameters, see [Training Configuration](6.4).

**Key benefits of preprocessing:**
- VAE and text encoder only run once per sample (not every epoch) [acestep/training/data_module.py:35-46]().
- Training loop focuses exclusively on DiT decoder forward/backward passes [acestep/training/trainer.py:5-6]().
- Reduces VRAM requirements by offloading non-decoder models to CPU after preprocessing via context management [acestep/training/dataset_builder_modules/preprocess.py:58-62]().

---

## Preprocessing Pipeline Overview

The pipeline transforms raw audio and text labels into tensor files (`.pt`) containing all necessary embeddings for the DiT.

### Preprocessing Flow

```mermaid
graph TB
    Input["AudioSample List<br/>(DatasetBuilder)"]
    Handler["PreprocessMixin.preprocess_to_tensors()"]
    
    subgraph "Sequential Model Phases"
        VAEPhase["VAE Phase<br/>(tiled_vae_encode)"]
        TextPhase["Text Phase<br/>(encode_text)"]
        LyricPhase["Lyric Phase<br/>(encode_lyrics)"]
        CondPhase["Condition Phase<br/>(run_encoder)"]
        
        TargetLatents["target_latents<br/>[T, 64]"]
        EncHidden["encoder_hidden_states<br/>[L, D]"]
        ContextLatents["context_latents<br/>[T, 65]"]
    end
    
    TensorFile["{sample.id}.pt<br/>PyTorch Tensor File"]
    Manifest["manifest.json<br/>Sample Index"]
    
    Input --> Handler
    Handler --> VAEPhase
    VAEPhase --> TargetLatents
    Handler --> TextPhase
    TextPhase --> EncHidden
    Handler --> LyricPhase
    Handler --> CondPhase
    CondPhase --> ContextLatents
    
    TargetLatents --> TensorFile
    EncHidden --> TensorFile
    ContextLatents --> TensorFile
    
    TensorFile --> Manifest
```

**Sources:** [acestep/training/dataset_builder_modules/preprocess.py:49-74](), [acestep/training/dataset_builder_modules/preprocess.py:112-212](), [acestep/training/data_module.py:35-46]()

### Tensor Components

Each preprocessed sample contains five primary components:

| Tensor | Shape | Description |
|--------|-------|-------------|
| `target_latents` | `[T, 64]` | VAE-encoded audio latents (ground truth) [acestep/training/data_module.py:143-143](). |
| `attention_mask` | `[T]` | Audio latent mask (1=valid, 0=padding) [acestep/training/data_module.py:144-144](). |
| `encoder_hidden_states` | `[L, D]` | Text encoder output (embeddings) [acestep/training/data_module.py:145-145](). |
| `encoder_attention_mask` | `[L]` | Text token mask [acestep/training/data_module.py:146-146](). |
| `context_latents` | `[T, 65]` | Source context/conditioning latents [acestep/training/data_module.py:147-147](). |

**Sources:** [acestep/training/data_module.py:133-150](), [acestep/training/dataset_builder_modules/preprocess.py:149-162]()

---

## Preprocessed Data Loading

ACE-Step uses a custom `PreprocessedTensorDataset` and `PreprocessedDataModule` to handle efficient batching and padding.

### Dataset Architecture

```mermaid
graph LR
    TensorDir["tensor_dir"]
    Dataset["PreprocessedTensorDataset"]
    Manifest["manifest.json"]
    
    GetItem["__getitem__(idx)"]
    SafePath["safe_path()"]
    TorchLoad["torch.load(weights_only=True)"]
    Collate["collate_preprocessed_batch()"]
    
    TensorDir --> Dataset
    Manifest --> Dataset
    Dataset --> GetItem
    GetItem --> SafePath
    SafePath --> TorchLoad
    TorchLoad --> Collate
    Collate --> TrainingBatch["Batched Tensors"]
```

**Sources:** [acestep/training/data_module.py:35-94](), [acestep/training/data_module.py:152-162](), [acestep/training/data_module_test.py:56-82]()

### Batch Collation and Padding
Since audio samples vary in length, the `collate_preprocessed_batch` function dynamically pads tensors to the maximum length found in the current batch [acestep/training/data_module.py:152-162]().

1. **Find Max Lengths:** Calculates `max_latent_len` and `max_encoder_len` for the batch [acestep/training/data_module.py:164-165]().
2. **Zero Padding:** Appends zero-tensors to shorter samples [acestep/training/data_module.py:177-179]().
3. **Masking:** Ensures `attention_mask` correctly identifies real data vs. padding [acestep/training/data_module.py:183-185]().

**Sources:** [acestep/training/data_module.py:152-192]()

---

## Hardware-Specific Optimizations

The data loading system adapts to the host platform to maximize throughput:

- **Configurable Parallelism:** Uses `num_workers=4`, `pin_memory=True`, and `prefetch_factor=2` by default for high-speed transfer [acestep/training/configs.py:121-124]().
- **Precision Selection:** Training automatically selects `bf16-mixed` for CUDA/XPU and `16-mixed` for MPS to optimize memory usage [acestep/training/trainer.py:91-99]().

### Memory Management during Preprocessing
To prevent OOM (Out of Memory) errors on consumer GPUs, the `PreprocessMixin` uses a context manager `_load_model_context` to ensure only one model (VAE, Text Encoder, or DiT) is resident on the GPU at any given time [acestep/training/dataset_builder_modules/preprocess.py:60-62](). It also employs `tiled_vae_encode` to process long audio files in segments [acestep/training/dataset_builder_modules/preprocess.py:149-149]().

**Sources:** [acestep/training/dataset_builder_modules/preprocess.py:33-44](), [acestep/training/dataset_builder_modules/preprocess.py:138-154](), [acestep/training/trainer.py:82-99]()

---

## Summary of Key Classes

| Class | File | Responsibility |
|-------|------|----------------|
| `PreprocessedTensorDataset` | [acestep/training/data_module.py:35]() | Loads `.pt` files and resolves paths from `manifest.json` using `safe_path`. |
| `PreprocessedDataModule` | [acestep/training/data_module.py:213]() | Lightning wrapper for train/val splits and DataLoader creation. |
| `PreprocessMixin` | [acestep/training/dataset_builder_modules/preprocess.py:46]() | Orchestrates the multi-model encoding pipeline with CPU offloading. |
| `DatasetBuilder` | [acestep/training/dataset_builder.py:7]() | Facade for managing audio samples before preprocessing. |

**Sources:** [acestep/training/data_module.py:35-213](), [acestep/training/dataset_builder_modules/preprocess.py:46-74](), [acestep/training/dataset_builder.py:7-14]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [acestep/training/__init__.py](acestep/training/__init__.py)
- [acestep/training/configs.py](acestep/training/configs.py)
- [acestep/training/data_module.py](acestep/training/data_module.py)
- [acestep/training/dataset_builder.py](acestep/training/dataset_builder.py)
- [acestep/training/lora_checkpoint.py](acestep/training/lora_checkpoint.py)
- [acestep/training/lora_injection.py](acestep/training/lora_injection.py)
- [acestep/training/lora_utils.py](acestep/training/lora_utils.py)
- [acestep/training/test_lora_utils.py](acestep/training/test_lora_utils.py)
- [acestep/training/trainer.py](acestep/training/trainer.py)
- [acestep/training_v2/__init__.py](acestep/training_v2/__init__.py)
- [acestep/training_v2/cli/args.py](acestep/training_v2/cli/args.py)
- [acestep/training_v2/cli/common.py](acestep/training_v2/cli/common.py)
- [acestep/training_v2/cli/config_builder.py](acestep/training_v2/cli/config_builder.py)
- [acestep/training_v2/cli/train_fixed.py](acestep/training_v2/cli/train_fixed.py)
- [acestep/training_v2/cli/train_fixed_standalone_test.py](acestep/training_v2/cli/train_fixed_standalone_test.py)
- [acestep/training_v2/cli/validation.py](acestep/training_v2/cli/validation.py)
- [acestep/training_v2/configs.py](acestep/training_v2/configs.py)
- [acestep/training_v2/estimate.py](acestep/training_v2/estimate.py)
- [acestep/training_v2/optim.py](acestep/training_v2/optim.py)
- [acestep/training_v2/tensorboard_utils.py](acestep/training_v2/tensorboard_utils.py)
- [docs/en/Large_Scale_SFT_Training_Guide.md](docs/en/Large_Scale_SFT_Training_Guide.md)

</details>



This page documents the configuration dataclasses and CLI structures that control LoRA and LoKR training in ACE-Step 1.5. The system uses two generations of configuration: the original `v1` classes for basic LoRA and the `v2` classes for the "Fixed" training pipeline which includes continuous timesteps and CFG dropout.

## Configuration Class Overview

The training system uses dataclasses defined in `acestep/training/configs.py` (v1) and `acestep/training_v2/configs.py` (v2). These classes define adapter parameters, training hyperparameters, and system constraints.

**Configuration Flow Through Training System**

```mermaid
graph TB
    subgraph "Configuration Space"
        LoRAConfig["LoRAConfig / LoRAConfigV2<br/>r, alpha, dropout, target_modules"]
        LoKRConfig["LoKRConfig / LoKRConfigV2<br/>linear_dim, factor, decompose_both"]
        TrainingConfig["TrainingConfig / TrainingConfigV2<br/>lr, batch_size, epochs, precision"]
    end
    
    subgraph "CLI / UI Orchestration"
        CLI["train_fixed.py / train.py<br/>build_configs()"]
        Args["argparse.Namespace"]
    end
    
    subgraph "Injection & Setup"
        InjectLoRA["inject_lora_into_dit()<br/>acestep/training/lora_injection.py"]
        InjectLoKR["inject_lokr_into_dit()<br/>acestep/training/lokr_utils.py"]
        Fabric["lightning.fabric.Fabric<br/>precision setup"]
    end
    
    subgraph "Execution"
        Trainer["FixedLoRATrainer<br/>acestep/training_v2/trainer_fixed.py"]
        Module["FixedLoRAModule<br/>acestep/training_v2/fixed_lora_module.py"]
    end
    
    CLI --> Args
    Args --> LoRAConfig
    Args --> TrainingConfig
    
    TrainingConfig --> Trainer
    LoRAConfig --> Trainer
    
    Trainer --> Module
    Module --> InjectLoRA
    Module --> InjectLoKR
    Module --> Fabric
```

Sources: [acestep/training/configs.py:11-162](), [acestep/training_v2/cli/config_builder.py:48-180](), [acestep/training_v2/cli/train_fixed.py:105-111]()

## Adapter Configurations

ACE-Step supports two primary adapter types: **LoRA** (Low-Rank Adaptation) and **LoKR** (Low-Rank Kronecker Product).

### LoRAConfig
The `LoRAConfig` class [acestep/training/configs.py:12-39]() defines parameters for standard PEFT-based injection.

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `r` | `int` | `8` | LoRA rank (dimension of low-rank matrices) |
| `alpha` | `int` | `16` | Scaling factor (effective scale = alpha/r) |
| `dropout` | `float` | `0.1` | Dropout probability for LoRA layers |
| `target_modules` | `List[str]` | `["q_proj", "k_proj", "v_proj", "o_proj"]` | Linear layers to apply LoRA to |
| `bias` | `str` | `"none"` | Whether to train bias parameters ("none", "all", or "lora_only") |

### LoKRConfig
The `LoKRConfig` class [acestep/training/configs.py:42-75]() defines parameters for Kronecker-based adapters, which are often more parameter-efficient for large models.

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `linear_dim` | `int` | `64` | Rank for the linear decomposition |
| `linear_alpha` | `int` | `128` | Scaling factor for Kronecker matrices |
| `factor` | `int` | `-1` | Kronecker factorization factor |
| `decompose_both` | `bool` | `False` | Decompose both Kronecker matrices |
| `use_tucker` | `bool` | `False` | Whether to use Tucker decomposition for conv layers |
| `use_scalar` | `bool` | `False` | Whether to use scalar weights |
| `weight_decompose` | `bool` | `False` | Whether to decompose weights |
| `target_modules` | `List[str]` | `["q_proj", "k_proj", "v_proj", "o_proj"]` | Linear layers to apply LoKR to |
| `full_matrix` | `bool` | `False` | Whether to use full matrix for LoKR |
| `bypass_mode` | `bool` | `False` | Whether to bypass LoKR |
| `rs_lora` | `bool` | `False` | Whether to use RS-LoRA |
| `unbalanced_factorization` | `bool` | `False` | Whether to use unbalanced factorization |

Sources: [acestep/training/configs.py:12-75](), [acestep/training_v2/cli/config_builder.py:101-121]()

## TrainingConfig Dataclasses

The system distinguishes between "Vanilla" (v1) and "Fixed" (v2) training configurations.

### TrainingConfig (v1)
The `TrainingConfig` class [acestep/training/configs.py:79-162]() defines general training parameters for the original trainer.

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `shift` | `float` | `3.0` | Timestep shift factor (fixed for turbo model) |
| `num_inference_steps` | `int` | `8` | Number of inference steps (fixed for turbo) |
| `learning_rate` | `float` | `1e-4` | Initial learning rate |
| `batch_size` | `int` | `1` | Training batch size |
| `gradient_accumulation_steps` | `int` | `4` | Number of gradient accumulation steps |
| `max_epochs` | `int` | `100` | Maximum number of training epochs |
| `save_every_n_epochs` | `int` | `10` | Save checkpoint every N epochs |
| `warmup_steps` | `int` | `100` | Number of warmup steps for learning rate scheduler |
| `weight_decay` | `float` | `0.01` | Weight decay for optimizer |
| `max_grad_norm` | `float` | `1.0` | Maximum gradient norm for clipping |
| `mixed_precision` | `str` | `"bf16"` | Preferred precision mode for logging/config tracking |
| `use_fp8` | `bool` | `False` | Whether to use FP8 mixed precision |
| `gradient_checkpointing` | `bool` | `False` | Whether to use gradient checkpointing |
| `seed` | `int` | `42` | Random seed for reproducibility |
| `output_dir` | `str` | `"./lora_output"` | Directory to save checkpoints and logs |
| `num_workers` | `int` | `4` | Number of DataLoader workers |
| `pin_memory` | `bool` | `True` | Whether to pin memory for data loading |
| `prefetch_factor` | `int` | `2` | Number of batches to prefetch |
| `persistent_workers` | `bool` | `True` | Whether to keep DataLoader workers alive |
| `pin_memory_device` | `str` | `""` | Device for pinned memory |
| `log_every_n_steps` | `int` | `10` | Log every N training steps |
| `val_split` | `float` | `0.0` | Proportion of dataset to use for validation |

### Fixed Training Parameters (v2)
The `TrainingConfigV2` ([acestep/training_v2/configs.py]()) is used by `FixedLoRATrainer`. Unlike the v1 trainer which uses 8 discrete timesteps [acestep/training/trainer.py:61-70](), the v2 pipeline supports continuous logit-normal sampling.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `learning_rate` | `1e-4` | Initial LR for the optimizer |
| `batch_size` | `1` | Local batch size per device |
| `gradient_accumulation_steps` | `4` | Steps to accumulate before optimizer update |
| `cfg_ratio` | `0.15` | Probability of dropping condition for CFG training |
| `timestep_mu` | `-0.4` | Mean for logit-normal timestep sampling |
| `timestep_sigma` | `1.0` | Std dev for logit-normal timestep sampling |
| `optimizer_type` | `"adamw"` | Type of optimizer to use (e.g., "adamw", "8bit_adamw") |
| `scheduler_type` | `"cosine"` | Type of LR scheduler (e.g., "cosine", "linear") |
| `offload_encoder` | `False` | Whether to offload the encoder to CPU |
| `model_variant` | `None` | Model variant being trained |
| `checkpoint_dir` | `None` | Root directory for model checkpoints |
| `dataset_dir` | `None` | Directory containing preprocessed dataset |
| `device` | `None` | Device to train on (e.g., "cuda", "mps") |
| `precision` | `None` | Precision for training (e.g., "bf16", "fp16") |
| `num_devices` | `1` | Number of devices for distributed training |
| `strategy` | `"auto"` | Distributed training strategy (e.g., "ddp") |
| `resume_from` | `None` | Path to checkpoint to resume training from |
| `log_dir` | `None` | Directory for TensorBoard logs |
| `log_every` | `10` | Log basic metrics every N steps |
| `log_heavy_every` | `100` | Log detailed metrics every N steps |
| `sample_every_n_epochs` | `0` | Generate samples every N epochs |
| `estimate_batches` | `None` | Number of batches for gradient sensitivity estimation |
| `top_k` | `None` | For gradient sensitivity, top K modules to report |

Sources: [acestep/training/configs.py:79-162](), [acestep/training_v2/cli/config_builder.py:137-180](), [acestep/training_v2/cli/train_fixed.py:7-11]()

## CLI Configuration Logic

The `acestep.training_v2.cli` module handles the transformation of command-line arguments into valid configuration objects via the `build_configs` function [acestep/training_v2/cli/config_builder.py:48-180]().

**CLI Argument to Code Entity Mapping**

```mermaid
graph LR
    subgraph "CLI Arguments"
        ArgRank["--rank"]
        ArgLR["--learning-rate"]
        ArgVariant["--model-variant"]
        ArgDevice["--device"]
    end

    subgraph "Config Builder Logic"
        Builder["build_configs()<br/>acestep/training_v2/cli/config_builder.py"]
        Discovery["get_base_defaults()<br/>acestep/training_v2/model_discovery.py"]
    end

    subgraph "Code Entities"
        LoRAObj["LoRAConfigV2.r"]
        TrainObj["TrainingConfigV2.learning_rate"]
        TimeMu["TrainingConfigV2.timestep_mu"]
        GpuInfo["detect_gpu()"]
    end

    ArgRank --> Builder
    ArgLR --> Builder
    ArgVariant --> Builder
    Builder --> Discovery
    Discovery --> TimeMu
    Builder --> LoRAObj
    Builder --> TrainObj
    ArgDevice --> GpuInfo
```

Sources: [acestep/training_v2/cli/config_builder.py:48-180]()

### Model Discovery and Timestep Patching
When building configurations, the system reads the model's `config.json` to automatically set appropriate timestep sampling parameters [acestep/training_v2/cli/config_builder.py:62-94]():

1. It resolves the model path using `VARIANT_DIR_MAP` (e.g., mapping "turbo" to "acestep-v15-turbo") [acestep/training_v2/cli/args.py:18-22]().
2. It extracts `timestep_mu`, `timestep_sigma`, and `data_proportion` from the model's JSON config.
3. If the config is missing, it falls back to `get_base_defaults()` based on the `--base-model` flag [acestep/training_v2/cli/config_builder.py:83-89]().

Sources: [acestep/training_v2/cli/config_builder.py:25-94](), [acestep/training_v2/cli/args.py:18-22](), [acestep/training_v2/cli/validation.py:23-26]()

## Precision and Device Configuration

The system uses `detect_gpu` ([acestep/training_v2/gpu_utils.py]()) to resolve the hardware environment and set appropriate dtypes for `TrainingConfigV2`.

| Hardware | Recommended Precision | Logic |
|----------|-----------------------|-------|
| NVIDIA (CUDA) | `bf16-mixed` | Uses `torch.bfloat16` for compute [acestep/training/trainer.py:85]() |
| Apple (MPS) | `16-mixed` | Uses `torch.float16` for compute [acestep/training/trainer.py:87]() |
| Intel (XPU) | `bf16-mixed` | Uses `torch.bfloat16` for compute [acestep/training/trainer.py:85]() |
| CPU | `32-true` | Uses `torch.float32` [acestep/training/trainer.py:88]() |

### Weight Casting
To ensure numerical stability during mixed-precision training, the trainer forces all trainable parameters to `fp32` before the optimizer is initialized [acestep/training/trainer.py:102-114](). This prevents precision loss in the master weights. The `_ensure_optimizer_params_fp32` function performs a similar check for optimizer states [acestep/training/trainer.py:131-144]().

Sources: [acestep/training/trainer.py:73-99](), [acestep/training/trainer.py:102-114](), [acestep/training/trainer.py:131-144](), [acestep/training_v2/cli/config_builder.py:90-94]()

## Data Loading Configuration

The `PreprocessedTensorDataset` [acestep/training/data_module.py:35-150]() is the recommended source for training, as it avoids re-running VAE and text encoders.

| Attribute | Impact |
|-----------|--------|
| `num_workers` | Set to `0` on Windows to avoid spawn-based multiprocessing issues [acestep/training_v2/cli/args.py:15](). |
| `pin_memory` | Enabled by default to speed up host-to-device transfers [acestep/training/configs.py:122](). |
| `persistent_workers` | Keeps data loading processes alive between epochs to reduce overhead [acestep/training/configs.py:124](). |
| `prefetch_factor` | Controls how many batches are loaded in advance [acestep/training/configs.py:123](). |

Sources: [acestep/training/data_module.py:35-150](), [acestep/training_v2/cli/args.py:15](), [acestep/training/configs.py:121-126](), [acestep/training_v2/cli/config_builder.py:124-135]()

---

# Page: Training Execution & Monitoring

# Training Execution & Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [acestep/api/train_api_lokr_start_route.py](acestep/api/train_api_lokr_start_route.py)
- [acestep/api/train_api_lora_start_route.py](acestep/api/train_api_lora_start_route.py)
- [acestep/api/train_api_models.py](acestep/api/train_api_models.py)
- [acestep/api/train_api_runtime.py](acestep/api/train_api_runtime.py)
- [acestep/api/train_api_service.py](acestep/api/train_api_service.py)
- [acestep/core/generation/handler/lora/__init__.py](acestep/core/generation/handler/lora/__init__.py)
- [acestep/core/generation/handler/lora/adapter_discovery.py](acestep/core/generation/handler/lora/adapter_discovery.py)
- [acestep/core/generation/handler/lora/controls.py](acestep/core/generation/handler/lora/controls.py)
- [acestep/core/generation/handler/lora/lifecycle.py](acestep/core/generation/handler/lora/lifecycle.py)
- [acestep/core/generation/handler/lora/lifecycle_test.py](acestep/core/generation/handler/lora/lifecycle_test.py)
- [acestep/core/generation/handler/lora/registry_builder.py](acestep/core/generation/handler/lora/registry_builder.py)
- [acestep/core/generation/handler/lora/registry_state.py](acestep/core/generation/handler/lora/registry_state.py)
- [acestep/core/generation/handler/lora/scale_apply.py](acestep/core/generation/handler/lora/scale_apply.py)
- [acestep/core/generation/handler/lora_integration_test.py](acestep/core/generation/handler/lora_integration_test.py)
- [acestep/core/generation/handler/lora_manager.py](acestep/core/generation/handler/lora_manager.py)
- [acestep/core/lora/__init__.py](acestep/core/lora/__init__.py)
- [acestep/core/lora/introspection.py](acestep/core/lora/introspection.py)
- [acestep/training/__init__.py](acestep/training/__init__.py)
- [acestep/training/configs.py](acestep/training/configs.py)
- [acestep/training/data_module.py](acestep/training/data_module.py)
- [acestep/training/dataset_builder.py](acestep/training/dataset_builder.py)
- [acestep/training/lora_checkpoint.py](acestep/training/lora_checkpoint.py)
- [acestep/training/lora_injection.py](acestep/training/lora_injection.py)
- [acestep/training/lora_utils.py](acestep/training/lora_utils.py)
- [acestep/training/test_lora_utils.py](acestep/training/test_lora_utils.py)
- [acestep/training/trainer.py](acestep/training/trainer.py)

</details>





This page documents the execution of LoRA/LoKr training and the monitoring systems that track training progress in ACE-Step 1.5. It covers the training loop implementation, progress reporting, loss tracking, checkpoint management, and mixed-precision optimizations.

For dataset preparation, see [Dataset Building](#6.2) and [Preprocessing & Data Loading](#6.3). For configuration, see [Training Configuration](#6.4).

---

## Training Execution Architecture

### High-Level Flow

The training system uses a **generator-based progress reporting** pattern to stream updates to the UI or CLI while maintaining a decoupled execution loop.

```mermaid
graph TB
    subgraph "Interface Layer"
        UI["Gradio Training Tab"]
        CLI["train_v2.py CLI"]
    end
    
    subgraph "Orchestration Layer"
        Trainer["FixedLoRATrainer<br/>acestep/training_v2/trainer_fixed.py:71"]
        Module["FixedLoRAModule<br/>acestep/training_v2/fixed_lora_module.py:139"]
    end
    
    subgraph "Execution Layer"
        Fabric["Lightning Fabric Loop<br/>acestep/training_v2/trainer_fixed.py:165"]
        Basic["Basic Loop Fallback<br/>acestep/training_v2/trainer_basic_loop.py"]
    end
    
    subgraph "Data & Logic"
        Data["PreprocessedDataModule<br/>acestep/training/data_module.py:21"]
        Loss["Flow Matching Loss<br/>acestep/training_v2/fixed_lora_module.py:151"]
    end
    
    UI --> Trainer
    CLI --> Trainer
    Trainer --> Fabric
    Trainer --> Basic
    Fabric --> Module
    Basic --> Module
    Module --> Data
    Module --> Loss
    
    Fabric --"yields TrainingUpdate"--> UI
```

**Sources**: [acestep/training_v2/trainer_fixed.py:71-172](), [acestep/training_v2/fixed_lora_module.py:139-152](), [acestep/training/data_module.py:21-25]()

---

## Training Initialization

### Entry Point & Validation

Training is initiated through the `FixedLoRATrainer`. Before the loop starts, the system validates the environment:

| Check | Component | Action |
|-------|-----------|--------|
| **Dataset** | `PreprocessedDataModule` | Ensures `.pt` files and `manifest.json` exist [acestep/training/data_module.py:48-80](). |
| **Precision** | `_select_compute_dtype` | Picks `bfloat16` for CUDA/XPU, `float16` for MPS [acestep/training/trainer.py:82-87](). |
| **Adapter** | `inject_lora_into_dit` | Injects LoRA/LoKr layers into target modules (e.g., `q_proj`, `k_proj`) [acestep/training/lora_injection.py:168-214](). |
| **Platform** | `sys.platform` | On Windows, forces `num_workers=0` to avoid spawn-related multiprocessing issues [acestep/training_v2/trainer_fixed.py:142-145](). |

**Sources**: [acestep/training/data_module.py:48-80](), [acestep/training/trainer.py:82-87](), [acestep/training/lora_injection.py:168-214](), [acestep/training_v2/trainer_fixed.py:142-145]()

---

## Training Loop Implementation

### FixedLoRAModule

The `FixedLoRAModule` encapsulates the core training step. It is responsible for the diffusion flow-matching logic and CFG dropout.

```mermaid
graph TB
    subgraph "Per-Step Logic (FixedLoRAModule)"
        Load["Load target_latents (x0)<br/>acestep/training/data_module.py:133"]
        CFG["Apply CFG Dropout<br/>acestep/training_v2/timestep_sampling.py"]
        Noise["Sample x1 ~ N(0, I)"]
        Time["Sample t (Logit-Normal)<br/>acestep/training_v2/timestep_sampling.py"]
        Interp["xt = t * x1 + (1-t) * x0"]
        Forward["Decoder Forward Pass"]
        Loss["MSE(pred, x1 - x0)"]
    end
    
    Load --> CFG
    CFG --> Noise
    Noise --> Time
    Time --> Interp
    Interp --> Forward
    Forward --> Loss
```

**Sources**: [acestep/training_v2/fixed_lora_module.py:139-152](), [acestep/training/data_module.py:133-150](), [acestep/training_v2/timestep_sampling.py:1-10]()

### Discrete vs. Continuous Timestep Sampling

The system supports two sampling strategies:
1. **Discrete (Turbo)**: Samples from 8 fixed timesteps [1.0, 0.9545, 0.9, 0.8333, 0.75, 0.6429, 0.5, 0.3] defined by the `TURBO_SHIFT3_TIMESTEPS` constant [acestep/training/trainer.py:61-70]().
2. **Continuous (V2 Fixed)**: Uses log-normal sampling centered around `timestep_mu` for improved fine-tuning stability [acestep/training_v2/fixed_lora_module.py:200-202]().

**Sources**: [acestep/training/trainer.py:61-70](), [acestep/training_v2/fixed_lora_module.py:200-202]()

---

## Progress Monitoring System

### Generator-Based Progress Reporting

The `FixedLoRATrainer.train()` method is a generator that yields `TrainingUpdate` objects containing global step, loss, and status messages [acestep/training_v2/trainer_fixed.py:101-108](). This allows the UI to update in real-time without blocking the training thread.

### Logging & Metrics

The system uses `TrainingLogger` to record metrics for visualization in TensorBoard:
- **Loss**: Raw training loss and EMA-smoothed loss.
- **Throughput**: Calculated as steps per second [acestep/training_v2/trainer_fixed.py:180-186]().
- **Non-finite Gradients**: Monitors for NaNs/Infs in gradients using `_count_nonfinite_grads_detailed` [acestep/training/trainer.py:160-201]().

**Sources**: [acestep/training_v2/trainer_fixed.py:101-108](), [acestep/training/trainer.py:160-201](), [acestep/training_v2/tensorboard_utils.py:1-10]()

---

## Checkpoint Management

### Saving and Resumption

Checkpoints are managed via `lora_checkpoint.py` and `lokr_utils.py`. The system distinguishes between adapter-only weights and full training state.

| Function | Purpose | Path |
|----------|---------|------|
| `save_lora_weights` | Saves LoRA weights as `.safetensors` [acestep/training/lora_checkpoint.py:12-29](). |
| `save_lokr_weights` | Saves LoKr weights as `.safetensors` [acestep/training/lokr_utils.py:12-29](). |
| `save_training_checkpoint` | Saves full state (optimizer, scheduler, weights) for LoRA [acestep/training/lora_checkpoint.py:31-60](). |
| `save_lokr_training_checkpoint` | Saves full state (optimizer, scheduler, weights) for LoKr [acestep/training/lokr_utils.py:31-60](). |
| `load_training_checkpoint` | Restores model weights and optimizer state for LoRA [acestep/training/lora_checkpoint.py:62-100](). |

**Sources**: [acestep/training/lora_checkpoint.py:12-100](), [acestep/training/lokr_utils.py:12-60]()

---

## Mixed Precision & Optimization

### Hardware-Specific Precision

The trainer automatically selects the Lightning Fabric precision plugin based on the device:
- **CUDA/XPU**: `bf16-mixed` [acestep/training/trainer.py:93-94]().
- **MPS**: `16-mixed` (AMP) [acestep/training/trainer.py:95-98]().
- **CPU**: `32-true` [acestep/training/trainer.py:99]().

### Parameter Precision Handling

To ensure stability, the system forces trainable floating-point parameters and optimizer states to `fp32` before the training loop starts, even when using mixed-precision plugins [acestep/training/trainer.py:102-114](), [acestep/training/trainer.py:131-145]().

**Sources**: [acestep/training/trainer.py:91-145]()

---

## Error Handling

### Non-Finite Gradient Diagnosis

If gradients become unstable, `_count_nonfinite_grads_detailed` provides a detailed report including:
- Parameter names causing the issue [acestep/training/trainer.py:182]().
- NaN/Inf counts per tensor [acestep/training/trainer.py:184-185]().
- Maximum absolute finite value for scaling analysis [acestep/training/trainer.py:187-191]().

**Sources**: [acestep/training/trainer.py:160-201]()

---

# Page: Side-Step Training System (training_v2)

# Side-Step Training System (training_v2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/training_v2/__init__.py](acestep/training_v2/__init__.py)
- [acestep/training_v2/cli/args.py](acestep/training_v2/cli/args.py)
- [acestep/training_v2/cli/common.py](acestep/training_v2/cli/common.py)
- [acestep/training_v2/cli/config_builder.py](acestep/training_v2/cli/config_builder.py)
- [acestep/training_v2/cli/train_fixed.py](acestep/training_v2/cli/train_fixed.py)
- [acestep/training_v2/cli/train_fixed_standalone_test.py](acestep/training_v2/cli/train_fixed_standalone_test.py)
- [acestep/training_v2/cli/validation.py](acestep/training_v2/cli/validation.py)
- [acestep/training_v2/configs.py](acestep/training_v2/configs.py)
- [acestep/training_v2/estimate.py](acestep/training_v2/estimate.py)
- [acestep/training_v2/fixed_lora_module.py](acestep/training_v2/fixed_lora_module.py)
- [acestep/training_v2/fixed_lora_module_precision_test.py](acestep/training_v2/fixed_lora_module_precision_test.py)
- [acestep/training_v2/model_loader.py](acestep/training_v2/model_loader.py)
- [acestep/training_v2/optim.py](acestep/training_v2/optim.py)
- [acestep/training_v2/preprocess.py](acestep/training_v2/preprocess.py)
- [acestep/training_v2/tensorboard_utils.py](acestep/training_v2/tensorboard_utils.py)
- [acestep/training_v2/trainer_basic_loop.py](acestep/training_v2/trainer_basic_loop.py)
- [acestep/training_v2/trainer_fixed.py](acestep/training_v2/trainer_fixed.py)
- [acestep/training_v2/trainer_helpers.py](acestep/training_v2/trainer_helpers.py)
- [acestep/training_v2/trainer_helpers_test.py](acestep/training_v2/trainer_helpers_test.py)
- [acestep/training_v2/trainer_vanilla.py](acestep/training_v2/trainer_vanilla.py)
- [acestep/training_v2/ui/flows.py](acestep/training_v2/ui/flows.py)
- [acestep/training_v2/ui/wizard.py](acestep/training_v2/ui/wizard.py)
- [docs/en/Large_Scale_SFT_Training_Guide.md](docs/en/Large_Scale_SFT_Training_Guide.md)
- [train.py](train.py)

</details>



This page introduces the corrected Side-Step training system, referred to as `training_v2`, which addresses continuous timestep sampling and CFG dropout issues present in the original trainer. It provides a high-level overview of its command-line interface (CLI), interactive wizard, preset management, and the fixed training loop.

The `training_v2` system is designed to provide a more robust and accurate fine-tuning experience for ACE-Step models, supporting both LoRA and LoKR adapters.

## 6.6.1. Side-Step CLI & Wizard

The `training_v2` system offers a comprehensive command-line interface (`train.py`) and an interactive wizard for managing training workflows. The CLI supports various subcommands for different training scenarios, while the wizard provides a user-friendly guided experience.

### CLI Entry Point (`train.py`)
The main entry point for the `training_v2` system is `train.py`. It allows users to specify training parameters directly via command-line arguments. The CLI is built using `argparse` and supports Rich output for enhanced readability [acestep/training_v2/cli/args.py:79-81]().

### Subcommands
The `train.py` CLI provides three primary subcommands:
*   **`fixed`**: This is the recommended subcommand for corrected training. It implements continuous timestep sampling and CFG dropout, aligning the training process more closely with the inference mechanism [acestep/training_v2/cli/args.py:110-114]().
*   **`vanilla`**: This subcommand is provided for backward compatibility, reproducing the behavior of the original (bugged) training system [acestep/training_v2/cli/args.py:101-105]().
*   **`estimate`**: This subcommand performs a gradient sensitivity analysis without initiating a full training run. It's useful for understanding model behavior and resource estimation [acestep/training_v2/cli/args.py:118-122]().

### Interactive Wizard
When `train.py` is run without any subcommands, it launches an interactive wizard [acestep/training_v2/ui/wizard.py:10-12](). This wizard guides users through preprocessing, training, preset management, and experimental features. It supports both basic and advanced modes, allowing users to configure all training parameters interactively. The wizard also offers flow chaining, where after preprocessing, it can directly offer to train on the generated tensors [acestep/training_v2/ui/wizard.py:77-97]().

For detailed information on the CLI arguments and the interactive wizard, see [Side-Step CLI & Wizard](#6.6.1).

Sources: [acestep/training_v2/cli/args.py:79-122](), [acestep/training_v2/ui/wizard.py:10-97]()

## 6.6.2. Preset Management & Built-in Presets

The `training_v2` system includes a robust preset management system, allowing users to save, load, and share training configurations. This simplifies the process of reproducing experiments and quickly setting up common training scenarios.

### Preset System
Presets are JSON files that store all the parameters for a training run, including adapter configuration (`LoRAConfigV2` or `LoKRConfigV2`) and training parameters (`TrainingConfigV2`) [acestep/training_v2/cli/config_builder.py:100-121](). This allows users to define complex training setups once and reuse them.

### Built-in Presets
The system comes with several built-in presets designed for various use cases and hardware configurations. These include:
*   `recommended`
*   `high_quality`
*   `quick_test`
*   `vram_*gb` (e.g., `vram_8gb`, `vram_12gb`, `vram_24gb`)

These presets are stored in specific locations and can be loaded directly from the CLI or the interactive wizard.

### Custom Presets
Users can create their own custom presets by saving their current training configuration. This is particularly useful for fine-tuning specific models or experimenting with unique hyperparameter combinations. The wizard's "Manage presets" menu provides an interface for this [acestep/training_v2/ui/wizard.py:125-126]().

For a comprehensive guide on managing presets and details on the built-in options, see [Preset Management & Built-in Presets](#6.6.2).

Sources: [acestep/training_v2/cli/config_builder.py:100-121](), [acestep/training_v2/ui/wizard.py:125-126]()

## 6.6.3. Large-Scale SFT Training

The `training_v2` system is engineered to support large-scale supervised fine-tuning (SFT), particularly for datasets like Muse. It incorporates features for efficient multi-GPU training and full-parameter SFT workflows.

### Preprocessing for SFT
Large-scale SFT often begins with a two-pass preprocessing pipeline. This pipeline converts raw audio and text data into `.pt` tensor files, which are then consumed by the trainer. This offline step significantly reduces the memory footprint during actual training by pre-computing latent representations [acestep/training_v2/preprocess.py:8-10]().

### Multi-GPU Training
The system leverages Lightning Fabric for distributed training, enabling efficient scaling across multiple GPUs using Distributed Data Parallel (DDP) strategies [acestep/training_v2/trainer_fixed.py:58-65](). This is crucial for handling the computational demands of large models and datasets.

### Full-Parameter SFT
While the system primarily focuses on LoRA/LoKR adapter training, its architecture supports full-parameter SFT workflows. This involves training all parameters of the base model, which can lead to higher quality results but requires significantly more computational resources.

### Storage and Hardware Requirements
Large-scale SFT, especially with datasets like Muse, necessitates substantial storage for preprocessed data and powerful hardware (multiple GPUs with ample VRAM) for efficient training. The system provides tools and configurations to optimize resource usage, such as automatic precision selection (`bf16-mixed` for CUDA/XPU, `16-mixed` for MPS) [acestep/training_v2/fixed_lora_module.py:115-131]().

For an in-depth guide on conducting large-scale SFT, including hardware considerations and specific configurations, see [Large-Scale SFT Training](#6.6.3).

Sources: [acestep/training_v2/preprocess.py:8-10](), [acestep/training_v2/trainer_fixed.py:58-65](), [acestep/training_v2/fixed_lora_module.py:115-131]()

## Fixed Training Loop

The core of the `training_v2` system is its corrected training loop, implemented in `FixedLoRATrainer` and `FixedLoRAModule`. This loop addresses critical issues found in the original trainer, leading to more stable and effective fine-tuning.

### Corrected Timestep Sampling
The `FixedLoRAModule` implements continuous logit-normal timestep sampling via `sample_timesteps()` [acestep/training_v2/fixed_lora_module.py:140-152](). This ensures that timesteps are sampled from a continuous distribution, matching the behavior of the inference process and improving the model's ability to learn the diffusion process. The `timestep_mu` and `timestep_sigma` parameters, often read from the model's `config.json`, control this distribution [acestep/training_v2/cli/config_builder.py:66-67]().

### CFG Dropout
The corrected training loop also incorporates Classifier-Free Guidance (CFG) dropout. During training, `FixedLoRAModule` applies CFG dropout on `encoder_hidden_states`, using `model.null_condition_emb` to simulate unconditional generation [acestep/training_v2/fixed_lora_module.py:140-152](). This technique helps the model learn to generate both conditional and unconditional outputs, improving the effectiveness of CFG during inference. The `cfg_ratio` parameter controls the probability of applying this dropout [acestep/training_v2/cli/config_builder.py:160]().

### Training Orchestration
The `FixedLoRATrainer` orchestrates the entire training process. It initializes the `FixedLoRAModule`, sets up the data pipeline using `PreprocessedDataModule`, and dispatches the training to either Lightning Fabric for distributed training or a basic PyTorch loop for single-device setups [acestep/training_v2/trainer_fixed.py:164-168]().

### Precision Management
The trainer automatically selects the appropriate compute `dtype` and Fabric precision based on the device and requested precision, ensuring optimal performance and memory usage [acestep/training_v2/fixed_lora_module.py:115-131]().

```mermaid
graph TD
    A["FixedLoRATrainer"] --> B["FixedLoRAModule"]
    B --> C["sample_timesteps()"]
    B --> D["apply_cfg_dropout()"]
    C --> E["Logit-Normal Timestep Distribution"]
    D --> F["encoder_hidden_states (with null_condition_emb)"]
    E --> G["Flow Matching Loss Calculation"]
    F --> G
    G --> H["Optimizer Step"]
    H --> I["Adapter Weight Update"]

    subgraph "Data Flow"
        J["PreprocessedDataModule"] --> B
    end
```
**Title: Fixed Training Loop Data Flow**
Sources: [acestep/training_v2/trainer_fixed.py:71-96](), [acestep/training_v2/fixed_lora_module.py:140-152](), [acestep/training_v2/cli/config_builder.py:66-67](), [acestep/training_v2/cli/config_builder.py:160]()

---

# Page: Side-Step CLI & Wizard

# 6.6.1. Side-Step CLI & Wizard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/training_v2/__init__.py](acestep/training_v2/__init__.py)
- [acestep/training_v2/cli/__init__.py](acestep/training_v2/cli/__init__.py)
- [acestep/training_v2/cli/args.py](acestep/training_v2/cli/args.py)
- [acestep/training_v2/cli/common.py](acestep/training_v2/cli/common.py)
- [acestep/training_v2/cli/config_builder.py](acestep/training_v2/cli/config_builder.py)
- [acestep/training_v2/cli/train_fixed.py](acestep/training_v2/cli/train_fixed.py)
- [acestep/training_v2/cli/train_fixed_standalone_test.py](acestep/training_v2/cli/train_fixed_standalone_test.py)
- [acestep/training_v2/cli/train_vanilla.py](acestep/training_v2/cli/train_vanilla.py)
- [acestep/training_v2/cli/validation.py](acestep/training_v2/cli/validation.py)
- [acestep/training_v2/configs.py](acestep/training_v2/configs.py)
- [acestep/training_v2/estimate.py](acestep/training_v2/estimate.py)
- [acestep/training_v2/gpu_utils.py](acestep/training_v2/gpu_utils.py)
- [acestep/training_v2/make_test_fixtures.py](acestep/training_v2/make_test_fixtures.py)
- [acestep/training_v2/model_discovery.py](acestep/training_v2/model_discovery.py)
- [acestep/training_v2/model_loader.py](acestep/training_v2/model_loader.py)
- [acestep/training_v2/optim.py](acestep/training_v2/optim.py)
- [acestep/training_v2/preprocess.py](acestep/training_v2/preprocess.py)
- [acestep/training_v2/tensorboard_utils.py](acestep/training_v2/tensorboard_utils.py)
- [acestep/training_v2/trainer_vanilla.py](acestep/training_v2/trainer_vanilla.py)
- [acestep/training_v2/ui/flows.py](acestep/training_v2/ui/flows.py)
- [acestep/training_v2/ui/flows_estimate.py](acestep/training_v2/ui/flows_estimate.py)
- [acestep/training_v2/ui/wizard.py](acestep/training_v2/ui/wizard.py)
- [docs/en/Large_Scale_SFT_Training_Guide.md](docs/en/Large_Scale_SFT_Training_Guide.md)
- [train.py](train.py)

</details>



The Side-Step training system (located in `acestep/training_v2/` [acestep/training_v2/:1-1]()) provides a command-line interface (CLI) and an interactive wizard for fine-tuning ACE-Step models using LoRA/LoKR adapters. This page details the `train.py` CLI entry point, its subcommands, the interactive wizard, and a reference for all training parameters.

## CLI Entry Point: `train.py`

The primary entry point for the Side-Step training system is the `train.py` script [train.py:1-23](). It supports two main modes of operation:

1.  **Direct CLI Mode**: When invoked with a subcommand (e.g., `python train.py fixed ...`), it executes the specified subcommand and exits [train.py:121-125]().
2.  **Interactive Wizard Mode**: When invoked without any arguments (e.g., `python train.py`), it launches an interactive wizard session loop, allowing users to preprocess data, train models, and manage presets without restarting the script [train.py:127-139]().

The `train.py` script also handles logging setup, directing output to both the console and a `sidestep.log` file [train.py:35-55](). It includes a `_cleanup_gpu()` function to release GPU memory between operations, which is crucial for managing resources in the interactive session loop [train.py:68-76]().

### CLI Structure and Dispatch

The `_dispatch()` function [train.py:80-110]() is responsible for routing parsed command-line arguments to the appropriate subcommand runner. It first checks for a `--preprocess` flag [train.py:87-88]() (used in the wizard flow), then validates paths using `validate_paths()` [train.py:93-94](), and finally calls the specific runner function based on the `subcommand` argument.

```mermaid
graph TD
    A[train.py execution] --> B{Arguments provided?};
    B -- No arguments --> C[Interactive Wizard Mode];
    B -- Subcommand/Args --> D[Direct CLI Mode];

    C --> E[run_wizard_session()];
    E -- Yields argparse.Namespace --> F[Loop: _dispatch(args)];
    F -- Success --> G[Cleanup GPU];
    F -- Failure --> H[Log Error];
    G --> E;
    H --> E;

    D --> I[build_root_parser()];
    I --> J[parser.parse_args()];
    J --> K[_dispatch(args)];
    K -- Success --> L[Exit 0];
    K -- Failure --> M[Exit 1];

    subgraph _dispatch(args)
        N{args.preprocess?};
        N -- Yes --> O[_run_preprocess(args)];
        N -- No --> P{validate_paths(args)};
        P -- No --> Q[Return 1];
        P -- Yes --> R{args.subcommand};
        R -- "vanilla" --> S[run_vanilla(args)];
        R -- "fixed" --> T[run_fixed(args)];
        R -- "estimate" --> U[_run_estimate(args)];
        R -- Unknown --> V[Return 1];
    end
```
Sources: [train.py:1-23](), [train.py:35-55](), [train.py:68-76](), [train.py:80-110](), [train.py:121-125](), [train.py:127-139]()

## Interactive Wizard

The interactive wizard is launched when `train.py` is executed without any command-line arguments [train.py:127-139](). It provides a user-friendly, menu-driven interface for various training-related tasks. The wizard operates in a session loop, allowing users to perform multiple actions sequentially without restarting the script [acestep/training_v2/ui/wizard.py:44-97]().

The `run_wizard_session()` function [acestep/training_v2/ui/wizard.py:44-97]() manages this loop. It first displays a banner [acestep/training_v2/ui/wizard.py:53](), then ensures first-time setup is complete [acestep/training_v2/ui/wizard.py:56](), and then enters a loop presenting the main menu. Each user selection results in an `argparse.Namespace` object being yielded, which is then dispatched by `train.py`'s `_dispatch()` function [train.py:131-133]().

A key feature of the wizard is its ability to chain operations. For example, after preprocessing audio files, the wizard offers to directly proceed to training using the newly generated tensors [acestep/training_v2/ui/wizard.py:76-97]().

### Main Menu Options

The `_main_menu()` function [acestep/training_v2/ui/wizard.py:101-151]() presents the following options:

*   **Train a LoRA (PEFT)**: Initiates the LoRA training flow.
*   **Train a LoKR (LyCORIS)**: Initiates the LoKR training flow.
*   **Preprocess audio into tensors**: Starts the audio preprocessing pipeline.
*   **Manage presets**: Allows users to save, load, and delete training configurations.
*   **Settings**: Provides access to global settings like checkpoint paths and default modes.
*   **Experimental**: Access to beta features.
*   **Exit**: Terminates the wizard.

When selecting a training option (LoRA or LoKR), the wizard further prompts the user to choose between "Corrected (recommended)" or "Vanilla (original behavior)" training modes via `_training_mode_submenu()` [acestep/training_v2/ui/wizard.py:145-148]().

```mermaid
graph TD
    A[run_wizard_session()] --> B[show_banner()];
    B --> C[_ensure_first_run_done()];
    C --> D{Loop: _main_menu()};
    D -- "Exit" --> E[End Session];
    D -- "Manage presets" --> F[manage_presets_menu()];
    F --> D;
    D -- "Settings" --> G[_run_settings_editor()];
    G --> D;
    D -- "Experimental" --> H[experimental_menu()];
    H -- Result --> I[Yield argparse.Namespace];
    H -- "Back" --> D;
    D -- "Preprocess" --> J[wizard_preprocess()];
    J --> K[Yield argparse.Namespace];
    K --> L{is_preprocess and tensor_output?};
    L -- Yes --> M[Ask "Train on these tensors now?"];
    M -- Yes --> N[Choose adapter type (LoRA/LoKR)];
    N --> O[Choose training mode (fixed/vanilla)];
    O --> P[wizard_train()];
    P --> Q[Yield argparse.Namespace];
    Q --> D;
    N -- "Back" --> D;
    M -- No --> D;
    D -- "Train LoRA/LoKR" --> O;
    O --> P;
    P --> Q;
    Q --> D;
```
Sources: [train.py:127-139](), [train.py:131-133](), [acestep/training_v2/ui/wizard.py:44-97](), [acestep/training_v2/ui/wizard.py:53](), [acestep/training_v2/ui/wizard.py:56](), [acestep/training_v2/ui/wizard.py:76-97](), [acestep/training_v2/ui/wizard.py:101-151](), [acestep/training_v2/ui/wizard.py:145-148]()

## Subcommands

The `train.py` CLI supports three main subcommands: `fixed`, `vanilla`, and `estimate`. These are defined in `acestep/training_v2/cli/args.py` [acestep/training_v2/cli/args.py:99-151]() and handled by the `_dispatch()` function in `train.py` [train.py:96-105]().

### `fixed` Subcommand

The `fixed` subcommand initiates the corrected training process. This mode addresses issues present in the original training implementation, specifically regarding continuous timestep sampling and CFG dropout.

*   **Purpose**: Corrected training with continuous timesteps and CFG dropout [acestep/training_v2/cli/args.py:110-111]().
*   **Implementation**: Uses `FixedLoRATrainer` [acestep/training_v2/cli/train_fixed.py:35]() which implements:
    *   Continuous logit-normal timestep sampling via `sample_timesteps()`.
    *   CFG dropout (`cfg_ratio=0.15`) using `model.null_condition_emb`.
    *   `r = t` (`use_meanflow=False`).
    *   Reads `timestep_mu`, `timestep_sigma`, `data_proportion` from the model's `config.json` [acestep/training_v2/cli/train_fixed.py:1-12]().
*   **Entry Point**: `run_fixed()` in `acestep/training_v2/cli/train_fixed.py` [acestep/training_v2/cli/train_fixed.py:49-132]().
*   **Standalone Usage**: Can be invoked directly as `python -m acestep.training_v2.cli.train_fixed` [acestep/training_v2/cli/train_fixed.py:19-20]().

### `vanilla` Subcommand

The `vanilla` subcommand provides backward compatibility by reproducing the original (bugged) training behavior. This is useful for comparing results or continuing training from older checkpoints.

*   **Purpose**: Reproduce existing (bugged) training for backward compatibility [acestep/training_v2/cli/args.py:104-105]().
*   **Implementation**: Uses `VanillaTrainer` [acestep/training_v2/trainer_vanilla.py:82-83]() which wraps the original `LoRATrainer` [acestep/training_v2/trainer_vanilla.py:21]() and provides a shim for compatibility [acestep/training_v2/trainer_vanilla.py:60-79]().
*   **Entry Point**: `run_vanilla()` in `acestep/training_v2/cli/train_vanilla.py`.

### `estimate` Subcommand

The `estimate` subcommand performs a gradient sensitivity analysis without actually performing any training. This can be used to understand how different parameters affect the model's gradients.

*   **Purpose**: Gradient sensitivity analysis (no training) [acestep/training_v2/cli/args.py:120-121]().
*   **Implementation**: Loads the model and dataset, then performs forward passes to calculate and analyze gradients.
*   **Entry Point**: `_run_estimate()` in `train.py` [train.py:205-207]().

## Preprocessing (`--preprocess`)

Both the CLI and the wizard support a preprocessing step to convert raw audio files into `.pt` tensor files suitable for training. This is a two-pass pipeline designed to minimize peak VRAM usage [acestep/training_v2/preprocess.py:1-7]().

The `_run_preprocess()` function [train.py:148-203]() handles the preprocessing logic. It takes `audio_dir` (for scanning audio files) or `dataset_json` (for rich metadata) as input, along with an `output_dir` for the generated tensors [train.py:151-153]().

**Preprocessing Passes**:
1.  **Pass 1 (Light ~3 GB)**: Loads VAE and Text Encoder to generate intermediate `.tmp.pt` files [acestep/training_v2/preprocess.py:119-131]().
2.  **Pass 2 (Heavy ~6 GB)**: Loads the DiT encoder to process the intermediate files into final `.pt` tensors [acestep/training_v2/preprocess.py:134-143]().

The `preprocess_audio_files()` function in `acestep/training_v2/preprocess.py` [acestep/training_v2/preprocess.py:46-88]() orchestrates this process, including audio file discovery, metadata loading, and VAE/text encoding.

```mermaid
graph TD
    A[Start Preprocessing] --> B{Input: audio_dir or dataset_json?};
    B -- audio_dir --> C[Discover audio files from directory];
    B -- dataset_json --> D[Discover audio files from JSON];
    C --> E[Load sample metadata];
    D --> E;
    E --> F[Pass 1: VAE + Text Encoder];
    F --> G[Generate intermediate .tmp.pt files];
    G --> H[Unload VAE + Text Encoder];
    H --> I[Pass 2: DiT Encoder];
    I --> J[Generate final .pt files];
    J --> K[Unload DiT Encoder];
    K --> L[Preprocessing Complete];
```
Sources: [acestep/training_v2/preprocess.py:1-7](), [acestep/training_v2/preprocess.py:46-88](), [acestep/training_v2/preprocess.py:119-131](), [acestep/training_v2/preprocess.py:134-143](), [train.py:148-203]()

## Settings Wizard Reference

The wizard's "Settings" menu option allows users to configure global parameters. This is handled by `_run_settings_editor()` [acestep/training_v2/ui/wizard.py:184-190](), which uses `run_settings_editor()` from `acestep/training_v2/ui/flows_setup.py` to present an interactive editor. Any changes are saved via `save_settings()` [acestep/training_v2/ui/wizard.py:188]().

The settings typically include:

*   **Checkpoint Directory**: Path to the root directory containing ACE-Step model checkpoints.
*   **Default Model Variant**: The default model (e.g., `turbo`, `base`, `sft`) to use for training.
*   **Default Device**: The default computing device (`auto`, `cuda`, `cpu`, `mps`, `xpu`).
*   **Default Precision**: The default floating-point precision (`auto`, `bf16`, `fp16`, `fp32`).
*   **Vanilla Mode**: A boolean flag to enable/disable the original (bugged) training behavior by default.

These settings are persisted and loaded on subsequent runs, providing a consistent user experience.

## Training Parameters Reference

The following tables detail the various parameters available for configuring training, categorized by their function. These parameters can be set via command-line arguments or interactively through the wizard.

### Common Training Arguments (`_add_common_training_args`)

These arguments are shared across both `vanilla` and `fixed` training subcommands [acestep/training_v2/cli/args.py:221-300]().

| Argument | Type | Default | Description |
| :------- | :--- | :------ | :---------- |
| `--checkpoint-dir` | `str` | (required) | Path to checkpoints root directory. |
| `--model-variant` | `str` | `turbo` | Model variant or subfolder name (e.g., `turbo`, `base`, `sft`). |
| `--base-model` | `str` | `None` | Base model a fine-tune was trained from (e.g., `turbo`, `base`, `sft`). Used to condition timestep sampling. Auto-detected for official models. |
| `--dataset-dir` | `str` | (required) | Directory containing preprocessed `.pt` files. |
| `--output-dir` | `str` | `./lora_output` | Directory to save LoRA weights and logs. |
| `--log-dir` | `str` | `None` | Directory for TensorBoard logs (defaults to `output_dir/runs`). |
| `--resume-from` | `str` | `None` | Path to a LoRA checkpoint to resume training from. |
| `--rank` | `int` | `64` | LoRA rank (r). |
| `--alpha` | `int` | `128` | LoRA alpha. |
| `--dropout` | `float` | `0.0` | LoRA dropout. |
| `--bias` | `str` | `none` | LoRA bias type (`none`, `all`, `lora_only`). |
| `--target-modules` | `list[str]` | `all` | Comma-separated list of modules to target (e.g., `to_q,to_k`). `all` targets `to_q,to_k,to_v,to_out.0`. |
| `--attention-type` | `str` | `both` | Attention type to target (`self`, `cross`, `both`). |
| `--learning-rate` | `float` | `1e-4` | Learning rate. |
| `--batch-size` | `int` | `1` | Batch size per device. |
| `--gradient-accumulation` | `int` | `4` | Number of steps to accumulate gradients before updating. |
| `--epochs` | `int` | `100` | Number of training epochs. |
| `--warmup-steps` | `int` | `500` | Number of warmup steps for the scheduler. |
| `--weight-decay` | `float` | `0.01` | Weight decay. |
| `--max-grad-norm` | `float` | `1.0` | Max gradient norm for clipping. |
| `--seed` | `int` | `42` | Random seed. |
| `--save-every` | `int` | `10` | Save checkpoint every N epochs. |
| `--num-workers` | `int` | `4` | DataLoader workers (0 on Windows). |
| `--pin-memory` | `bool` | `True` | Pin CUDA memory for DataLoader. |
| `--prefetch-factor` | `int` | `2` | Number of batches to prefetch. |
| `--persistent-workers` | `bool` | `False` | Keep DataLoader workers alive between epochs. |
| `--log-every` | `int` | `10` | Log training metrics every N steps. |
| `--log-heavy-every` | `int` | `100` | Log heavy metrics (e.g., sample audio) every N steps. |
| `--sample-every-n-epochs` | `int` | `0` | Generate sample audio every N epochs (0 to disable). |

Sources: [acestep/training_v2/cli/args.py:221-300]()

### Device / Platform Arguments (`_add_device_args`)

These arguments control hardware and precision settings [acestep/training_v2/cli/args.py:190-218]().

| Argument | Type | Default | Description |
| :------- | :--- | :------ | :---------- |
| `--device` | `str` | `auto` | Device: `auto`, `cuda`, `cuda:0`, `mps`, `xpu`, `cpu`. |
| `--precision` | `str` | `auto` | Precision: `auto`, `bf16`, `fp16`, `fp32`. |
| `--num-devices` | `int` | `1` | Number of GPUs for DDP training. |
| `--strategy` | `str` | `auto` | Distributed strategy: `auto` or `ddp`. |

Sources: [acestep/training_v2/cli/args.py:190-218]()

### LoKR Specific Arguments (`_add_lokr_args`)

These arguments are specific to LoKR (LyCORIS) adapter training [acestep/training_v2/cli/args.py:303-319]().

| Argument | Type | Default | Description |
| :------- | :--- | :------ | :---------- |
| `--lokr-linear-dim` | `int` | `64` | LoKR linear dimension. |
| `--lokr-linear-alpha` | `int` | `128` | LoKR linear alpha. |
| `--lokr-factor` | `int` | `-1` | LoKR factor (-1 for auto). |
| `--lokr-decompose-both` | `bool` | `False` | Decompose both weight and bias. |
| `--lokr-use-tucker` | `bool` | `False` | Use Tucker decomposition. |
| `--lokr-use-scalar` | `bool` | `False` | Use scalar for LoKR. |
| `--lokr-weight-decompose` | `bool` | `False` | Decompose weights. |

Sources: [acestep/training_v2/cli/args.py:303-319]()

### Fixed Training Specific Arguments (`_add_fixed_args`)

These arguments are specific to the `fixed` (corrected) training subcommand [acestep/training_v2/cli/args.py:322-338]().

| Argument | Type | Default | Description |
| :------- | :--- | :------ | :---------- |
| `--cfg-ratio` | `float` | `0.15` | Classifier-free guidance dropout ratio. |
| `--optimizer-type` | `str` | `adamw` | Optimizer type (`adamw`, `lion`, `adafactor`). |
| `--scheduler-type` | `str` | `cosine` | Learning rate scheduler type (`cosine`, `linear`, `constant`). |
| `--gradient-checkpointing` | `bool` | `True` | Enable gradient checkpointing to save VRAM. |
| `--offload-encoder` | `bool` | `False` | Offload text encoder to CPU to save VRAM. |

Sources: [acestep/training_v2/cli/args.py:322-338]()

### Preprocessing Arguments (`_add_preprocess_args`)

These arguments are used when performing the preprocessing step [acestep/training_v2/cli/args.py:338]().

| Argument | Type | Default | Description |
| :------- | :--- | :------ | :---------- |
| `--preprocess` | `bool` | `False` | Run preprocessing instead of training. |
| `--audio-dir` | `str` | `None` | Directory containing raw audio files. |
| `--dataset-json` | `str` | `None` | Path to a dataset JSON file with metadata. |
| `--tensor-output` | `str` | `None` | Directory to save preprocessed `.pt` files. |
| `--max-duration` | `float` | `240.0` | Maximum audio duration in seconds. |

Sources: [acestep/training_v2/cli/args.py:338]()

### Estimation Arguments (`_add_estimation_args`)

These arguments are specific to the `estimate` subcommand [acestep/training_v2/cli/args.py:338]().

| Argument | Type | Default | Description |
| :------- | :--- | :------ | :---------- |
| `--estimate-batches` | `int` | `10` | Number of batches to use for estimation. |
| `--top-k` | `int` | `10` | Display top K most sensitive modules. |
| `--threshold` | `float` | `0.001` | Minimum gradient magnitude to consider. |

Sources: [acestep/training_v2/cli/args.py:338]()

### General CLI Arguments

These are general arguments available across the main `train.py` script [acestep/training_v2/cli/args.py:50-61](), [acestep/training_v2/cli/args.py:87-96]().

| Argument | Type | Default | Description |
| :------- | :--- | :------ | :---------- |
| `--plain` | `bool` | `False` | Disable Rich output; use plain text. |
| `--yes`, `-y` | `bool` | `False` | Skip the confirmation prompt and start immediately. |

Sources: [acestep/training_v2/cli/args.py:50-61](), [acestep/training_v2/cli/args.py:87-96]()

---

# Page: Preset Management & Built-in Presets

# Preset Management & Built-in Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/training_v2/__init__.py](acestep/training_v2/__init__.py)
- [acestep/training_v2/cli/args.py](acestep/training_v2/cli/args.py)
- [acestep/training_v2/cli/common.py](acestep/training_v2/cli/common.py)
- [acestep/training_v2/cli/config_builder.py](acestep/training_v2/cli/config_builder.py)
- [acestep/training_v2/cli/train_fixed.py](acestep/training_v2/cli/train_fixed.py)
- [acestep/training_v2/cli/train_fixed_standalone_test.py](acestep/training_v2/cli/train_fixed_standalone_test.py)
- [acestep/training_v2/cli/validation.py](acestep/training_v2/cli/validation.py)
- [acestep/training_v2/configs.py](acestep/training_v2/configs.py)
- [acestep/training_v2/estimate.py](acestep/training_v2/estimate.py)
- [acestep/training_v2/fixed_lora_module.py](acestep/training_v2/fixed_lora_module.py)
- [acestep/training_v2/fixed_lora_module_precision_test.py](acestep/training_v2/fixed_lora_module_precision_test.py)
- [acestep/training_v2/optim.py](acestep/training_v2/optim.py)
- [acestep/training_v2/tensorboard_utils.py](acestep/training_v2/tensorboard_utils.py)
- [acestep/training_v2/trainer_basic_loop.py](acestep/training_v2/trainer_basic_loop.py)
- [acestep/training_v2/trainer_fixed.py](acestep/training_v2/trainer_fixed.py)
- [acestep/training_v2/trainer_helpers.py](acestep/training_v2/trainer_helpers.py)
- [acestep/training_v2/trainer_helpers_test.py](acestep/training_v2/trainer_helpers_test.py)
- [docs/en/Large_Scale_SFT_Training_Guide.md](docs/en/Large_Scale_SFT_Training_Guide.md)

</details>



This section details the preset management system for the ACE-Step 1.5 training pipeline, focusing on how training configurations can be saved, loaded, and reused efficiently. It describes the seven built-in presets, their intended use cases, storage locations, and guidelines for creating custom presets.

---

## Purpose and Scope

The preset system in ACE-Step 1.5 allows users to save training configuration profiles and load them as needed. This system simplifies configuring the training of LoRA adapters by providing predefined recommended setups and quick tunings based on available VRAM or training objectives. Presets are represented as JSON files containing fine-tuning parameters for the Side-Step training system (also referred to as training V2).

This page covers the following:

- How presets are implemented and managed programmatically.
- The seven built-in presets (recommended, high_quality, quick_test, and VRAM-specific presets).
- Where presets are stored in the repository.
- How to create and integrate custom presets.

---

## 1. Preset System Overview

The ACE-Step 1.5 training system (Side-Step) uses presets to encapsulate training parameters such as learning rate, batch size, epochs, optimizer settings, and more. These presets enable different training modes optimized for distinct hardware scenarios or quality requirements.

### How Presets are Used

- Presets are JSON configuration files loaded by the training CLI before starting training.
- They provide default values for the extensive list of CLI parameters, allowing simpler command lines.
- The training CLI supports loading and merging these presets with user overrides.

---

## 2. Built-in Presets

There are **seven built-in presets** available in the ACE-Step repository:

| Preset Name    | Description                                     |
|----------------|------------------------------------------------|
| `recommended`  | Balanced settings suitable for most users.      |
| `high_quality` | Settings that favor training quality over speed.|
| `quick_test`   | Minimal settings for a fast training test run. |
| `vram_4gb`     | Suitable for 4 GB VRAM GPU configurations.      |
| `vram_6gb`     | Suitable for 6 GB VRAM GPU configurations.      |
| `vram_8gb`     | Suitable for 8 GB VRAM GPU configurations.      |
| `vram_12gb`    | Suitable for 12 GB VRAM GPU configurations.     |

These presets provide practical starting points and help users select the appropriate training configuration based on their hardware VRAM and desired tradeoffs between speed and quality.

---

## 3. Preset Storage Location

Presets are stored as JSON files under the repository directory:

```
acestep/training_v2/cli/presets/
```

Typical preset file names:

- `recommended.json`
- `high_quality.json`
- `quick_test.json`
- `vram_4gb.json`
- `vram_6gb.json`
- `vram_8gb.json`
- `vram_12gb.json`

Each file contains a serialized dictionary of CLI-parameter keys and values representing training config options.

---

## 4. Implementation Details

### 4.1 Loading and Applying Presets

- The training CLI (via `train.py` or module entrypoints) accepts a `--preset` argument that denotes which built-in or custom preset to load.
- Preset JSON content is read and parsed into a Python `dict` containing parameter names and values.
- These parameter mappings are merged with any CLI arguments, allowing command-line overrides.

The integration is handled in the CLI argument parsing and config construction stages. The core function `build_configs()` (defined in `acestep/training_v2/cli/config_builder.py`) builds the final adapter and training configuration objects by reading preset parameters, resolving target modules, and applying overrides.

### 4.2 Config Construction Flow

```mermaid
flowchart TD
    CLI_Args["CLI Arguments / CLI Parser"]
    Preset_JSON["Preset JSON File"]
    Config_Builder["build_configs()"]
    Adapter_Config["AdapterConfig (LoRAConfigV2 or LoKRConfigV2)"]
    Training_Config["TrainingConfigV2"]

    CLI_Args --contains preset flag--> Preset_JSON
    CLI_Args --> Config_Builder
    Preset_JSON --> Config_Builder
    Config_Builder --> Adapter_Config
    Config_Builder --> Training_Config
```

- CLI arguments and preset JSON values enter the config builder.
- The builder resolves model configuration files, GPU detection, and target modules.
- Outputs are dataclass instances used downstream for fine-tuning orchestration.

### 4.3 Key Classes for Configurations

- `LoRAConfigV2` and `LoKRConfigV2`
  - Represent LoRA and LoKR adapter training parameters such as rank, alpha, dropout rates, decomposition flags, etc.
  - Constructed from preset or CLI parameters.

- `TrainingConfigV2`
  - Contains hyperparameters and runtime training options like learning rate, batch size, epochs, device info, scheduler type, CFG dropout ratio, etc.
  - Injects model-specific parameters from `config.json` such as timestep statistics.

These classes reside in `acestep/training_v2/configs.py` and are constructed in the CLI via `build_configs()` [acestep/training_v2/cli/config_builder.py:48-175]().

---

## 5. Built-in Preset Example

An example snippet (hypothetical) of `recommended.json` might look like:

```json
{
  "learning_rate": 0.0003,
  "batch_size": 16,
  "epochs": 10,
  "save_every": 1,
  "cfg_ratio": 0.15,
  "optimizer_type": "adamw",
  "scheduler_type": "cosine",
  "gradient_checkpointing": true,
  "offload_encoder": false,
  "num_workers": 4
}
```

This preset balances training speed and quality with default advanced features enabled.

---

## 6. Creating Custom Presets

Users may create their own preset JSON files by following these guidelines:

- Copy an existing preset as a template from `acestep/training_v2/cli/presets/`.
- Modify key/value pairs to match desired training parameters.
- Ensure parameter names match CLI argument names and the `TrainingConfigV2` and adapter config fields.
- Save the JSON file in a suitable directory.

### Loading Custom Presets

To use a custom preset, specify the full path to the JSON file as the `--preset` flag in the training CLI:

```bash
python train.py fixed --preset /path/to/custom_preset.json
```

This loads the preset, which can then be overridden by additional CLI flags.

### Merging Configuration Hierarchy

```mermaid
flowchart LR
    A[Built-in Preset] --> C[Preset Parameters Dict]
    B[Custom Preset File] --> C
    C --> D{Merge Parameters}
    E[Command-Line Arguments] --> D
    D --> F[Final Training Configuration Objects]

    style D fill:#f9f9f9,stroke:#333,stroke-width:2px
```

- Built-in presets or custom presets generate the initial parameters.
- CLI flags (often user overrides) merge over them.
- Resulting config is passed to the trainer.

---

## 7. Code Illustration: Preset Loading in CLI

While no direct preset loading code snippet is shown, the function `build_configs()` incorporates the preset parameters. Presets reside as JSON dictionaries that the CLI parser reads and applies before validating and building final configs.

```python
# Pseudocode outline from build_configs()
def build_configs(args):
    # Read preset JSON if args.preset is set
    if args.preset:
        preset_params = load_json(args.preset)
        override_args_with_preset(preset_params)
    # Then read and resolve model config.json for timestep params
    # Detect GPU and device info
    # Resolve target modules for adapters
    # Build adapter config (LoRAConfigV2 or LoKRConfigV2)
    # Build TrainingConfigV2 with combined params
    return adapter_config, training_config
```

---

## 8. Summary Diagram: From Preset to Training Execution

```mermaid
graph TD
    subgraph Preset Management & Training Setup
        A[Preset JSON File (built-in or custom)]
        B[CLI Argument Parser]
        C[Config Builder: build_configs()]
        D[AdapterConfig (LoRAConfigV2 / LoKRConfigV2)]
        E[TrainingConfigV2]
        F[Load ACE-Step model checkpoint]
        G[Inject LoRA/LoKR adapters]
        H[Initialize FixedLoRATrainer]
        I[Run training loop (Fabric or basic)]
    end

    A --> B
    B --> C
    C --> D
    C --> E
    D --> H
    E --> H
    F --> H
    H --> I
```

**Flow Description:**

- User selects or provides a preset file (`A`).
- CLI parser reads arguments and preset (`B`).
- `build_configs()` consumes CLI args and preset params to build config objects (`C`).
- Adapter and training configs are constructed (`D` and `E`).
- Model checkpoint is loaded (`F`).
- Adapters are injected into the model (`G`).
- Trainer is initialized with configs and model (`H`).
- Training is executed (`I`).

---

## Sources

- `acestep/training_v2/cli/args.py` (preset-related CLI argument groups and parsers) [acestep/training_v2/cli/args.py:9-77]()
- `acestep/training_v2/cli/config_builder.py` (config construction and preset merging) [acestep/training_v2/cli/config_builder.py:8-178]()
- `acestep/training_v2/cli/validation.py` (path and module validation supporting config loading) [acestep/training_v2/cli/validation.py:1-98]()
- `acestep/training_v2/trainer_fixed.py` (trainer orchestration, config usage) [acestep/training_v2/trainer_fixed.py:70-180]()
- `acestep/training_v2/fixed_lora_module.py` (adapter injection and training config fields) [acestep/training_v2/fixed_lora_module.py:134-359]()

---

# End of section 6.6.2: Preset Management & Built-in Presets

---

# Page: Large-Scale SFT Training

# Large-Scale SFT Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/training_v2/__init__.py](acestep/training_v2/__init__.py)
- [acestep/training_v2/cli/args.py](acestep/training_v2/cli/args.py)
- [acestep/training_v2/cli/common.py](acestep/training_v2/cli/common.py)
- [acestep/training_v2/cli/config_builder.py](acestep/training_v2/cli/config_builder.py)
- [acestep/training_v2/cli/train_fixed.py](acestep/training_v2/cli/train_fixed.py)
- [acestep/training_v2/cli/train_fixed_standalone_test.py](acestep/training_v2/cli/train_fixed_standalone_test.py)
- [acestep/training_v2/cli/validation.py](acestep/training_v2/cli/validation.py)
- [acestep/training_v2/configs.py](acestep/training_v2/configs.py)
- [acestep/training_v2/estimate.py](acestep/training_v2/estimate.py)
- [acestep/training_v2/fixed_lora_module.py](acestep/training_v2/fixed_lora_module.py)
- [acestep/training_v2/fixed_lora_module_precision_test.py](acestep/training_v2/fixed_lora_module_precision_test.py)
- [acestep/training_v2/model_loader.py](acestep/training_v2/model_loader.py)
- [acestep/training_v2/optim.py](acestep/training_v2/optim.py)
- [acestep/training_v2/preprocess.py](acestep/training_v2/preprocess.py)
- [acestep/training_v2/tensorboard_utils.py](acestep/training_v2/tensorboard_utils.py)
- [acestep/training_v2/trainer_basic_loop.py](acestep/training_v2/trainer_basic_loop.py)
- [acestep/training_v2/trainer_fixed.py](acestep/training_v2/trainer_fixed.py)
- [acestep/training_v2/trainer_helpers.py](acestep/training_v2/trainer_helpers.py)
- [acestep/training_v2/trainer_helpers_test.py](acestep/training_v2/trainer_helpers_test.py)
- [acestep/training_v2/trainer_vanilla.py](acestep/training_v2/trainer_vanilla.py)
- [acestep/training_v2/ui/flows.py](acestep/training_v2/ui/flows.py)
- [acestep/training_v2/ui/wizard.py](acestep/training_v2/ui/wizard.py)
- [docs/en/Large_Scale_SFT_Training_Guide.md](docs/en/Large_Scale_SFT_Training_Guide.md)
- [train.py](train.py)

</details>



This section provides a comprehensive technical guide to performing large-scale supervised fine-tuning (SFT) on ACE-Step 1.5 models using the Muse dataset. It covers the end-to-end workflow including data preprocessing, model loading, multi-GPU distributed training, full-parameter fine-tuning (not just LoRA), and hardware/storage requirements to sustain large-scale SFT training.

---

## 1. Purpose and Scope

Large-scale supervised fine-tuning (SFT) is essential to improve ACE-Step's generation quality and adapt models to specific datasets or domains, such as the Muse music dataset. This guide explains how ACE-Step supports full fine-tuning of model parameters (including the entire decoder), leverages multi-GPU distributed data-parallel training, and structures data preprocessing and training at scale.

The training system has been designed with:

- Support for full-parameter supervised fine-tuning workflows (beyond adapter tuning).
- Efficient preprocessing pipeline converting raw audio to tensor datasets.
- Multi-GPU support via PyTorch Distributed Data Parallel (DDP), utilizing multiple GPUs and mixed precision training through Lightning Fabric or fallback loops.
- Careful VRAM and device precision management.
- CLI tools and interactive wizard for launching and monitoring training.
- Use of Muse dataset with rich metadata and text-conditioning pipelines.

---

## 2. Dataset Preparation: Muse Dataset and Preprocessing Pipeline

### Dataset Input

The training system expects dataset inputs in the form of preprocessed tensors. The Muse dataset is typically provided as raw audio files with associated captions, lyrics, and metadata stored in JSON files.

### Two-Pass Preprocessing Pipeline

Preprocessing converts raw audio plus metadata into tensor files (.pt) suitable for efficient training consumption.

- **Pass 1 (Light ~3 GB VRAM):** Loads only VAE and text encoders, encoding input audio into latent representations and tokenizing textual metadata. Produces intermediate `.tmp.pt` files.
- **Pass 2 (Heavy ~6 GB VRAM):** Loads full DIT encoder to generate final `.pt` training tensors from the intermediate files.

This sequential pass system is designed to minimize peak VRAM by loading only the necessary parts per pass.

### Key Functions and Flow

- Top-level entry: `preprocess_audio_files()` in `training_v2/preprocess.py` is called with:
  - Audio directory or dataset JSON path
  - Output directory for tensor files
  - Model checkpoint directory and variant (turbo/base/sft)
  - Device and precision settings
  - Progress and cancellation callbacks

- Internally, two private functions `_pass1_light()` and `_pass2_heavy()` implement the two stages sequentially.

- Audio discovery uses `_discover_audio_files()` scanning directories or parsing JSON entries.

- Metadata extraction and prompt building from textual captions and other dataset metadata enhance text conditioning.

- Model loading for the components used in each pass is handled by `loading_vae()`, `loading_text_encoder()` etc.

```mermaid
flowchart TD
  A[Start: Audio files (Muse Dataset)] --> B[Pass 1 - VAE + Text Encode (Light VRAM ~3GB)]
  B --> C[Intermediate ".tmp.pt" files]
  C --> D[Pass 2 - DIT Encoder (Heavy VRAM ~6GB)]
  D --> E[Final ".pt" tensors for training]
  E --> F[Training Dataset]
```

Sources: `training_v2/preprocess.py:47-159`(), `training_v2/preprocess_vae.py`(), `training_v2/preprocess_prompt.py`()

---

## 3. Model Loading for Training

Large-scale full-parameter fine-tuning requires loading the entire condition generation model, including the DiT decoder.

### Function: `load_decoder_for_training`

- Located in `training_v2/model_loader.py` lines 118-184.
- Loads the ACE-Step conditional generation model (`AceStepConditionGenerationModel`) from checkpoint directories using HuggingFace Transformers `AutoModel.from_pretrained()`.
- Supports selection among attention implementations, preferring Flash Attention 2 if available.
- Loads model into user-selected device (CPU/GPU) and precision (bf16/fp16/fp32).
- Freezes all parameters; gradients are enabled selectively by the trainer on parameters being tuned.
- Provides error handling and fallback scans for model variant folder names.

Usage example:

```python
model = load_decoder_for_training(
    checkpoint_dir="checkpoints",
    variant="sft",
    device="cuda",
    precision="bf16",
)
```

This function is the starting point for training, ensuring the full model is correctly instantiated with the right device/precision.

Sources: `training_v2/model_loader.py:118-184`()

---

## 4. Training Execution System

### Overview

The training pipeline supports:

- Full-parameter supervised fine-tuning (not limited to LoRA adapters).
- Multi-GPU distributed training using PyTorch DDP and Lightning Fabric.
- Mixed precision training with automatic selection based on hardware and user preferences.
- Continuous timestep sampling and CFG dropout as corrected training logic ("Fixed" trainer).
- CLI and wizard frontends for ease of launching and monitoring training.

### 4.1 Trainer Class: `FixedLoRATrainer`

- Found in `training_v2/trainer_fixed.py` (lines 71-377 approx.).
- Orchestrates the training process supporting both LoRA (PEFT) and LoKR (LyCORIS) adapters, with ability to do full fine-tuning.
- Uses `FixedLoRAModule` for the core per-step logic including corrected timestep sampling and CFG dropout.
- Decides automatically whether to use Lightning Fabric (preferred) for accelerator support or fallback to a basic PyTorch loop.
- Responsible for device configuration, seeding, dataset loading, checkpoint management, and progress reporting.

Typical usage pattern:

```python
trainer = FixedLoRATrainer(model, adapter_config, training_config)
for step, loss, message in trainer.train():
    print(f"Step {step}: Loss={loss} Message={message}")
```

### 4.2 Data Loading: `PreprocessedDataModule`

- Located at `training/data_module.py`, imported and used by `FixedLoRATrainer`.
- Loads preprocessed `.pt` tensors from dataset directories.
- Supports multi-worker batch loading with pin memory for efficiency.
- Configured dynamically based on CPU/GPU, num_workers, prefetch_factor, pin_memory, etc.

### 4.3 Training Configurations and Precision

- Training configuration parameters provided by `TrainingConfigV2` dataclass (defined in `training_v2/configs.py`).
- Parameters include learning rate, batch size, epochs, optimizer type, scheduler, gradient accumulation, precision, device, multi-gpu DDP strategy, etc.
- Precision selection logic is carefully designed for multi-device, mixed precision (bf16/fp16) working smoothly with automatic fallback.
- Compute dtype selection helpers (`_select_compute_dtype`) ensure hardware-optimal tensor precision.

### 4.4 Distributed Training Support

- Trainer supports multi-GPU training with the `--num-devices` argument.
- Strategy flag for "auto" or explicit "ddp" launches a distributed data parallel training session.
- Lightning Fabric simplifies distributed wrapping and scaling.
- In the absence of Lightning Fabric, falls back to basic synchronous loop.

### 4.5 Training CLI Entry Point

- The training run is typically launched via the CLI in `training_v2/cli/train_fixed.py`.
- The CLI uses the `FixedLoRATrainer`, configuring adapters, models, devices, and dataset paths from CLI flags.
- Supports user interaction prompts, confirmation dialog, banner display, and training progress monitoring.
- After training completes, final checkpoints and adapter weights are saved in output directories.
- GPU memory cleanup is performed explicitly on training exit.

---

## 5. Large-Scale SFT Workflow Diagram (Bridging Natural Language to Code Entities)

```mermaid
flowchart TD
  NL_Data["Muse Dataset (Raw Audio + Metadata JSON)"]
  PreprocessCLI["training_v2/cli/train_fixed.py --preprocess"]
  preprocess_func["preprocess_audio_files()\n(training_v2/preprocess.py)"]
  pass1["Pass 1: VAE + TextEnc → .tmp.pt"]
  pass2["Pass 2: DIT Encoder → .pt tensors"]
  DataModule["PreprocessedDataModule\n(training/data_module.py)"]
  loadModel["load_decoder_for_training()\n(training_v2/model_loader.py)"]
  adapterCfg["AdapterConfig (LoRA / LoKR)\n(training_v2/configs.py)"]
  trainingCfg["TrainingConfigV2\n(training_v2/configs.py)"]
  FixedTrainer["FixedLoRATrainer.train()\n(training_v2/trainer_fixed.py)"]
  LightningFabric["Lightning Fabric (optional)\n(multi-GPU, mixed precision)"]

  NL_Data --> PreprocessCLI
  PreprocessCLI --> preprocess_func
  preprocess_func --> pass1
  pass1 --> pass2
  pass2 --> DataModule
  DataModule --> FixedTrainer
  loadModel --> FixedTrainer
  adapterCfg --> FixedTrainer
  trainingCfg --> FixedTrainer
  FixedTrainer --> LightningFabric
```

This diagram shows the flow from the natural language Muse dataset through preprocessing, model loading, adapter and training configuration, into the fixed trainer and distributed training backends.

Sources: `training_v2/cli/train_fixed.py:49-132`(), `training_v2/preprocess.py:47-159`(), `training_v2/trainer_fixed.py:71-377`(), `training_v2/model_loader.py:118-184`(), `training_v2/configs.py`()

---

## 6. Storage and Hardware Requirements

### Storage

- The Muse dataset typically contains thousands of audio tracks and corresponding metadata. Preprocessing converts these into `.pt` tensors, which occupy significant disk space.
- Expect tens or hundreds of GBs of storage for preprocessed datasets.
- Output directories store adapter weights and checkpoints, which may be several hundred MBs per save.
- Frequent checkpointing (every few epochs) enables recovery but increases storage usage.

### Hardware

- VRAM requirements vary by model variant and training batch size:
  - Base ACE-Step 1.5 models (turbo/base/sft) typically require GPUs with 12+ GB VRAM for full-parameter finetuning.
  - XL variants and larger batch sizes need proportionally more VRAM.
- Multi-GPU setups (2 or more GPUs) are strongly recommended for large-scale training to reduce epoch times via distributed data parallel.
- Mixed precision (bf16/fp16) enabled by Lightning Fabric helps reduce VRAM usage and improve throughput.
- CPU-only training is possible but extremely slow and not recommended.
- VRAM monitoring and configuration logic is implemented in the CLI to prevent OOM errors.

---

## 7. Summary and Key Recommendations

- Use the provided two-pass preprocessing pipeline to prepare Muse datasets into `.pt` tensors optimized for training.
- Load models with `load_decoder_for_training()` ensuring correct device and precision.
- Configure your training with the `FixedLoRATrainer` class, using adapter configs suitable for your workflow (LoRA/LoKR/full fine-tune).
- For multi-GPU training, use the recommended Lightning Fabric backend and specify `--num-devices` and strategy options.
- Regularly checkpoint and monitor VRAM to prevent resource exhaustion.
- Use the interactive wizard or CLI for ease of configuration and launching training jobs.
- Plan hardware and storage accordingly as large-scale training can be demanding.

---

## 8. Commands and Configurations

Typical CLI invocation example for fixed (corrected) SFT training:

```bash
python -m acestep.training_v2.cli.train_fixed \
  --checkpoint-dir ./checkpoints \
  --dataset-dir ./preprocessed_tensors \
  --model-variant sft \
  --output-dir ./lora_output \
  --device cuda \
  --precision bf16 \
  --batch-size 4 \
  --epochs 50 \
  --num-devices 2 \
  --strategy ddp \
  --adapter-type lora \
  --rank 64 \
  --alpha 128 \
  --cfg-ratio 0.15 \
  --yes
```

Preprocessing command example:

```bash
python -m acestep.training_v2.cli.train_fixed --preprocess \
  --checkpoint-dir ./checkpoints \
  --audio-dir ./muse_audio \
  --tensor-output ./preprocessed_tensors \
  --model-variant sft \
  --device cuda \
  --precision bf16
```

---

# Supplemental Mermaid Diagram  
## ACE-Step Large-Scale SFT Training: Full Pipeline Code Map

```mermaid
stateDiagram-v2
    [*] --> CLI: 'training_v2/cli/train_fixed.py'
    CLI --> Preprocess: 'preprocess_audio_files() in preprocess.py'
    Preprocess --> Pass1: 'Pass 1: VAE + text encoder'
    Pass1 --> Pass2: 'Pass 2: DIT encoder'
    Pass2 --> DatasetMod: 'PreprocessedDataModule'
    CLI --> LoadModel: 'load_decoder_for_training in model_loader.py'
    CLI --> BuildConfigs: 'build_configs() in cli/config_builder.py'
    CLI --> Trainer: 'FixedLoRATrainer in trainer_fixed.py'
    Trainer --> Module: 'FixedLoRAModule in fixed_lora_module.py'
    Trainer --> Fabric: 'Lightning Fabric (optional)'
    Fabric --> DDP: 'DistributedDataParallel wrap'
    DDP --> MultiGPU: 'Multiple GPUs used'
    Trainer --> Checkpoint: 'Checkpoint saving/loading'
    Trainer --> Logger: 'TrainingLogger (tensorboard_utils.py)'
    [*] <-- Logger
```

---

## References to Key Code Files

| Area                         | Code File                                        | Lines/Sections Cited         |
|------------------------------|-------------------------------------------------|-----------------------------|
| CLI Parsing and Execution     | `training_v2/cli/train_fixed.py`                 | 49-132, 198-307             |
| Preprocessing Pipeline        | `training_v2/preprocess.py`                       | 47-159                      |
| Full Model Loading            | `training_v2/model_loader.py`                     | 118-184                     |
| Training Logic Orchestration  | `training_v2/trainer_fixed.py`                    | 71-377                      |
| Training Step Implementation  | `training_v2/fixed_lora_module.py`                | 139-513                     |
| CLI Config Builder            | `training_v2/cli/config_builder.py`               | 25-178                      |
| Training Utilities            | `training_v2/trainer_helpers.py`                   | Various                     |

---

# Summary

This completes the detailed technical documentation covering large-scale supervised fine-tuning (SFT) training workflows in ACE-Step 1.5, leveraging the Muse dataset, multi-GPU distributed training, comprehensive preprocessing, and full-parameter tuning. Users can employ the CLI or interactive wizard to preprocess datasets, configure models, and launch efficient large-scale training on modern hardware.

---

Sources:  
- `acestep/training_v2/cli/train_fixed.py:49-132`(), `acestep/training_v2/preprocess.py:47-159`(),  
- `acestep/training_v2/model_loader.py:118-184`(), `acestep/training_v2/trainer_fixed.py:71-377`(),  
- `acestep/training_v2/fixed_lora_module.py:139-513`(), `acestep/training_v2/cli/config_builder.py:25-178`()

---

# Page: Configuration & Deployment

# 7. Configuration & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/container.yml](.github/workflows/container.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.jetson](Dockerfile.jetson)
- [README.md](README.md)
- [acestep/core/generation/handler/memory_utils.py](acestep/core/generation/handler/memory_utils.py)
- [acestep/gpu_config.py](acestep/gpu_config.py)
- [acestep/ui/gradio/api/api_routes.py](acestep/ui/gradio/api/api_routes.py)
- [docker-compose.jetson.yml](docker-compose.jetson.yml)
- [docker-compose.yml](docker-compose.yml)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/en/INSTALL.md](docs/en/INSTALL.md)
- [docs/en/UI_SUPPORT.md](docs/en/UI_SUPPORT.md)
- [docs/ja/INSTALL.md](docs/ja/INSTALL.md)
- [docs/zh/INSTALL.md](docs/zh/INSTALL.md)
- [start_api_server_rocm.bat](start_api_server_rocm.bat)

</details>





This page provides a high-level guide to system configuration, hardware adaptation, and deployment strategies for ACE-Step 1.5. The system is designed to be "hardware-aware," automatically scaling its features—such as the 5Hz Language Model (LM) and diffusion optimizations—based on detected VRAM and platform capabilities.

For detailed procedures, refer to the child pages:
*   [Environment Variables](#7.1) — Reference for all `.env` and system variables.
*   [GPU Configuration & Auto-Detection](#7.2) — Details on the tier system and VRAM optimization.
*   [Platform-Specific Setup](#7.3) — Guides for CUDA, ROCm, MLX (Apple), and Intel XPU.
*   [Model Selection Guide](#7.4) — Choosing DiT and LM variants based on hardware.

---

## Configuration Architecture

ACE-Step 1.5 utilizes a layered configuration system where explicit user intent (CLI/Env) overrides automated hardware detection. The system supports multiple entry points including a Gradio Web UI, a REST API server, and a CLI wizard.

### Configuration Resolution Flow
The following diagram illustrates how the system transitions from environment detection to the initialization of code entities like `AceStepHandler`.

```mermaid
graph TD
    subgraph "Input_Layer"
        CLI["cli.py / sys.argv"]
        DotEnv[".env File / dotenv"]
        Scripts["Launch Scripts (.bat/.sh)"]
    end

    subgraph "Logic_Layer_gpu_config_py"
        Detect["get_gpu_memory_gb<br/>[acestep/gpu_config.py:422-581]"]
        Tier["get_gpu_tier<br/>[acestep/gpu_config.py:689-722]"]
        Config["get_gpu_config<br/>[acestep/gpu_config.py:725-799]"]
    end

    subgraph "Code_Entity_Space"
        Handler["AceStepHandler<br/>[acestep/handler.py]"]
        Init["initialize_service<br/>[acestep/core/generation/handler/init_service_orchestrator.py:48-182]"]
        LLM["LLMHandler<br/>[acestep/llm_inference.py]"]
    end

    CLI --> Detect
    DotEnv --> Detect
    Scripts --> DotEnv
    Detect --> Tier
    Tier --> Config
    Config --> Init
    Init --> Handler
    Init --> LLM
```

Sources: `acestep/gpu_config.py:422-799`(), `acestep/core/generation/handler/init_service_orchestrator.py:48-182`(), `docs/en/INSTALL.md:83-114`()

---

## GPU Tiers & Auto-Detection

The system categorizes hardware into "Tiers" based on available VRAM. This determines whether the 5Hz LM is enabled by default and which model sizes (0.6B, 1.7B, or 4B) are recommended. The `VRAM_AUTO_OFFLOAD_THRESHOLD_GB` is set to 20.0GB, above which the system attempts to keep all models in VRAM simultaneously [acestep/gpu_config.py:34-36]().

| Tier | VRAM | Default LM | Optimization |
| :--- | :--- | :--- | :--- |
| **Low** | < 6GB | Disabled | DiT-only mode, forced offloading |
| **Medium** | 6-12GB | 0.6B | CPU Offloading enabled [acestep/gpu_config.py:160-164]() |
| **High** | 12-20GB | 1.7B | Partial Offloading, 16GB tolerance applied [acestep/gpu_config.py:31-32]() |
| **XL/Ultra**| 20GB+ | 4B | `auto_offload` disabled, `xl` model support [acestep/gpu_config.py:148-152]() |

**VRAM Simulation:** For testing, you can force a specific memory profile using `MAX_CUDA_VRAM`, `MAX_MPS_VRAM`, or `MAX_XPU_VRAM` environment variables [acestep/gpu_config.py:24-27]().

For details, see [GPU Configuration & Auto-Detection](#7.2).

Sources: `acestep/gpu_config.py:24-36`(), `acestep/gpu_config.py:148-182`(), `acestep/gpu_config.py:689-722`()

---

## Platform-Specific Deployment

ACE-Step 1.5 supports diverse backends including NVIDIA (CUDA), AMD (ROCm), Apple Silicon (MLX), and Intel (XPU).

### Hardware to Backend Mapping
This diagram bridges physical hardware platforms to the specific code modules and third-party integrations used for inference.

```mermaid
graph LR
    subgraph "Hardware_Platforms"
        NVIDIA["NVIDIA GPU<br/>(Compute >= 7.0)"]
        AMD["AMD GPU<br/>(ROCm/HIP)"]
        Apple["Apple Silicon<br/>(M1/M2/M3/M4)"]
        Intel["Intel XPU<br/>(Ultra/Arc)"]
    end

    subgraph "Backend_Entities"
        VLLM["nano-vllm<br/>[acestep/third_parts/nano-vllm]"]
        MLX_B["MLX Backend<br/>[acestep/third_parts/mlx_lm]"]
        PT["PyTorch Eager<br/>(torch.nn.Module)"]
    end

    subgraph "Optimizations"
        FA2["Flash Attention 2<br/>(In nano-vllm)"]
        AO["torchao (Quantization)<br/>[acestep/core/generation/handler/init_service_loader.py:92-114]"]
    end

    NVIDIA --> VLLM
    VLLM --> FA2
    AMD --> PT
    Apple --> MLX_B
    Intel --> PT
    PT --> AO
```

*   **NVIDIA:** Uses `nano-vllm` for LLM acceleration. Legacy GPUs (Pre-Volta, Capability < 7) are detected to avoid incompatible defaults [acestep/gpu_config.py:136-139]().
*   **Apple Silicon:** Automatically switches to the `mlx` backend for native ARM64 acceleration [acestep/gpu_config.py:44-58]().
*   **AMD ROCm:** Requires `ACESTEP_LM_BACKEND=pt` as `nano-vllm` is currently CUDA-only. It uses `MIOPEN_FIND_MODE=FAST` to prevent VAE decoding hangs [start_api_server_rocm.bat:9-22]().
*   **CPU-Only:** The system can run in CPU-only mode, though performance will be significantly reduced. This is typically used for development or environments without compatible GPUs.

For details, see [Platform-Specific Setup](#7.3).

Sources: `acestep/gpu_config.py:42-139`(), `start_api_server_rocm.bat:9-22`(), `docs/en/INSTALL.md:133-151`()

---

## Model Selection & Initialization

The `initialize_service` method in `InitServiceOrchestratorMixin` is the central entry point for loading model weights. It orchestrates several specialized mixins:
1.  **Downloading**: `ModelDownloader` fetches weights from HuggingFace or ModelScope [acestep/model_downloader.py:214-220]().
2.  **Memory Management**: `MemoryUtilsMixin` calculates optimal `VAE_DECODE_CHUNK_SIZE` based on free VRAM to prevent OOM during the final audio synthesis step [acestep/core/generation/handler/memory_utils.py:81-116]().
3.  **Offloading**: `InitServiceOffloadContextMixin` manages the movement of the DiT, VAE, and LM between GPU and system RAM [acestep/core/generation/handler/init_service.py:8-22]().

For details, see [Model Selection Guide](#7.4).

Sources: `acestep/core/generation/handler/init_service_orchestrator.py:48-182`(), `acestep/core/generation/handler/memory_utils.py:81-116`(), `acestep/model_downloader.py:1-220`()

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [acestep/core/generation/handler/init_service.py](acestep/core/generation/handler/init_service.py)
- [acestep/core/generation/handler/init_service_catalog.py](acestep/core/generation/handler/init_service_catalog.py)
- [acestep/core/generation/handler/init_service_loader.py](acestep/core/generation/handler/init_service_loader.py)
- [acestep/core/generation/handler/init_service_memory_basic.py](acestep/core/generation/handler/init_service_memory_basic.py)
- [acestep/core/generation/handler/init_service_memory_transfer.py](acestep/core/generation/handler/init_service_memory_transfer.py)
- [acestep/core/generation/handler/init_service_offload_context.py](acestep/core/generation/handler/init_service_offload_context.py)
- [acestep/core/generation/handler/init_service_orchestrator.py](acestep/core/generation/handler/init_service_orchestrator.py)
- [acestep/core/generation/handler/init_service_setup.py](acestep/core/generation/handler/init_service_setup.py)
- [acestep/core/generation/handler/init_service_test.py](acestep/core/generation/handler/init_service_test.py)
- [acestep/core/generation/handler/memory_utils.py](acestep/core/generation/handler/memory_utils.py)
- [acestep/gpu_config.py](acestep/gpu_config.py)
- [acestep/launcher_compat.py](acestep/launcher_compat.py)
- [cli.py](cli.py)
- [docs/en/CLI.md](docs/en/CLI.md)

</details>



Environment variables provide a centralized, platform-agnostic way to configure ACE-Step's runtime behavior. These variables control model selection, backend configuration, memory optimization, platform-specific features, and service settings. Variables can be set through a `.env` file, shell/batch scripts, or the system environment.

For GPU-specific configuration logic and tier detection, see [GPU Configuration & Auto-Detection](#7.2). For platform installation and runtime requirements, see [Platform-Specific Setup](#7.3).

---

## Configuration Sources and Priority

Environment variables in ACE-Step are loaded from multiple sources with the following precedence:

**Precedence Hierarchy Diagram**
```mermaid
graph LR
    SystemEnv["System Environment"]
    EnvFile[".env File"]
    ScriptDefaults["Launch Script Defaults"]
    CodeDefaults["Code Defaults"]
    
    SystemEnv -->|"Highest Priority"| EnvFile
    EnvFile --> ScriptDefaults
    ScriptDefaults -->|"Lowest Priority"| CodeDefaults
    
    EnvFile -.->|"Loaded by"| LoadEnvFile["_load_env_file()"]
    LoadEnvFile -->|"cli.py:10-26"| PythonCLI["CLI / Module Load"]
    LoadEnvFile -->|"start_gradio_ui.sh"| ShellScript["Launch Scripts"]
    LoadEnvFile -->|"start_gradio_ui.bat"| BatchScript["Windows Scripts"]
```

**Sources:** [cli.py:10-26]()

### `.env` File Structure

The `.env` file uses simple `KEY=value` syntax. The system looks for `.env` in the project root, falling back to `.env.example` if necessary.

```bash
# Service Configuration
PORT=7860
SERVER_NAME=127.0.0.1
LANGUAGE=en

# Model Selection
ACESTEP_CONFIG_PATH=acestep-v15-turbo
ACESTEP_LM_MODEL_PATH=acestep-5Hz-lm-1.7B
ACESTEP_INIT_LLM=auto

# Storage and Downloads
ACESTEP_CHECKPOINTS_DIR=~/ace-step-models
ACESTEP_DOWNLOAD_SOURCE=modelscope
```

The `.env` file is excluded from version control and survives repository updates, making it the **recommended configuration method** [.env.example:9-10]().

**Sources:** [.env.example:1-84](), [cli.py:10-26]()

---

## Variable Reference

### Service & Network Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `PORT` | integer | `7860` | Server listening port for Gradio UI [.env.example:69](). |
| `SERVER_NAME` | string | `127.0.0.1` | Bind address. Use `0.0.0.0` for network access [.env.example:72](). |
| `LANGUAGE` | string | `en` | UI language: `en`, `zh`, `he`, `ja` [.env.example:75](). |
| `ACESTEP_API_KEY` | string | none | API authentication key for REST endpoints [.env.example:65](). |
| `ACE_STEP_SUPPRESS_AUDIO_TOKENS` | boolean | `1` | Suppresses raw `<\|audio_code_...` strings in logs [cli.py:40-41](). |

**Sources:** [.env.example:63-79](), [cli.py:40-41]()

---

### Model Selection & Initialization

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `ACESTEP_CONFIG_PATH` | string | `acestep-v15-turbo` | DiT model name or path [.env.example:14](). |
| `ACESTEP_LM_MODEL_PATH` | string | `acestep-5Hz-lm-1.7B` | LM model name or path [.env.example:18](). |
| `ACESTEP_INIT_LLM` | string | `auto` | LLM initialization: `auto`, `true`, `false` [.env.example:51](). |
| `ACESTEP_DOWNLOAD_SOURCE` | string | `auto` | Download source: `auto`, `huggingface`, `modelscope` [.env.example:61](). |
| `ACESTEP_CHECKPOINTS_DIR` | string | auto | Shared checkpoints directory [.env.example:57](). |
| `ACESTEP_NO_INIT` | boolean | `false` | Skip model loading at startup (lazy load) [.env.example:84](). |
| `ACESTEP_VAE_CHECKPOINT` | string | `acestep-v15-vae` | VAE model variant to load. Overrides default [acestep/core/generation/handler/init_service_orchestrator.py:134](). |

#### `ACESTEP_INIT_LLM` Decision Flow
This variable controls whether the Language Model (LLM/5Hz LM) is initialized based on GPU VRAM detection [acestep/gpu_config.py:34-36]().

```mermaid
flowchart TD
    Start["Application Startup"]
    ReadEnv["Read ACESTEP_INIT_LLM"]
    CheckValue{Value?}
    
    Auto["'auto' or empty"]
    True["'true' / '1' / 'yes'"]
    False["'false' / '0' / 'no'"]
    
    GPUDetect["GPU Detection<br/>get_global_gpu_config()"]
    TierCheck{VRAM Detection}
    
    ForceEnable["Force Enable LLM"]
    ForceDisable["Force Disable LLM"]
    
    LowVRAM["Low VRAM: Disable"]
    HighVRAM["High VRAM: Enable"]
    
    LoadDiTOnly["Load DiT Only"]
    LoadLLM["Load LLM + DiT"]
    
    Start --> ReadEnv
    ReadEnv --> CheckValue
    
    CheckValue -->|auto| Auto
    CheckValue -->|true| True
    CheckValue -->|false| False
    
    Auto --> GPUDetect
    GPUDetect --> TierCheck
    TierCheck -->|Low| LowVRAM
    TierCheck -->|High| HighVRAM
    
    True --> ForceEnable
    False --> ForceDisable
    
    LowVRAM --> LoadDiTOnly
    HighVRAM --> LoadLLM
    
    ForceEnable --> LoadLLM
    ForceDisable --> LoadDiTOnly
```

**Sources:** [.env.example:26-51](), [acestep/gpu_config.py:34-36](), [acestep/core/generation/handler/init_service_orchestrator.py:132-136]()

---

### Backend & Device Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `ACESTEP_DEVICE` | string | `auto` | Device selection: `auto`, `cuda`, `cpu`, `xpu`, `mps` [.env.example:21](). |
| `ACESTEP_LM_BACKEND` | string | `vllm` | LM inference backend: `vllm`, `pt`, `mlx` [.env.example:24](). |
| `ACESTEP_ROCM_DTYPE` | string | `float32` | ROCm specific: Model dtype for ROCm devices. Can be `float16` or `bfloat16` [acestep/core/generation/handler/init_service_orchestrator.py:34](). |
| `MAX_CUDA_VRAM` | float | none | Debug: Simulates a specific CUDA VRAM size (GB) [acestep/gpu_config.py:7](). |
| `MAX_MPS_VRAM` | float | none | Debug: Simulates a specific MPS VRAM size (GB) [acestep/gpu_config.py:10](). |
| `MAX_XPU_VRAM` | float | none | Debug: Simulates a specific XPU VRAM size (GB) [acestep/gpu_config.py:26](). |
| `HSA_OVERRIDE_GFX_VERSION` | string | `11.0.0` | ROCm specific: GPU architecture override for RDNA3 [acestep/launcher_compat.py](). |
| `MIOPEN_FIND_MODE` | string | `FAST` | ROCm specific: Faster kernel selection for MIOpen [acestep/launcher_compat.py](). |

**Sources:** [.env.example:20-25](), [acestep/gpu_config.py:23-27](), [acestep/core/generation/handler/init_service_orchestrator.py:34](), [acestep/launcher_compat.py]()

---

### Memory & Performance Optimization

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `ACESTEP_VAE_DECODE_CHUNK_SIZE` | integer | auto | VAE decode chunk size (latent frames per batch) [acestep/core/generation/handler/memory_utils.py:83](). |
| `ACESTEP_MPS_DECODE_OFFLOAD` | boolean | auto | Force enable/disable CPU offload during VAE decode on MPS [acestep/core/generation/handler/memory_utils.py:120](). |
| `ACESTEP_SAVE_MEMORY` | boolean | none | Global flag to trigger aggressive memory saving [acestep/gpu_config.py:27](). |
| `ACESTEP_BATCH_SIZE` | integer | auto | Default batch size for generation [.env.example:79](). |

#### `ACESTEP_VAE_DECODE_CHUNK_SIZE` Auto-Sizing Logic

The system dynamically calculates the decode chunk size based on available hardware memory in `MemoryUtilsMixin._get_auto_decode_chunk_size()` [acestep/core/generation/handler/memory_utils.py:81-116]().

```mermaid
graph TD
    Start["MemoryUtilsMixin._get_auto_decode_chunk_size()"]
    CheckOverride{ENV: ACESTEP_VAE_DECODE_CHUNK_SIZE?}
    OverrideValue["Return integer value"]
    
    CheckDevice{self.device?}
    
    MPS["'mps'"]
    CUDA["'cuda'"]
    Other["'cpu'/'xpu'"]
    
    MPSMemory["_get_effective_mps_memory_gb()"]
    CUDAMemory["get_effective_free_vram_gb()"]
    
    MPS48["≥48GB: 1536"]
    MPS24["≥24GB: 1024"]
    MPSLow["<24GB: 512"]
    
    CUDA24["≥24GB: 512"]
    CUDA16["≥16GB: 384"]
    CUDA12["≥12GB: 256"]
    CUDALow["<12GB: 128"]
    
    Default["256"]
    FinalCap["min(value, 512)"]
    
    Start --> CheckOverride
    CheckOverride -->|Yes| OverrideValue
    CheckOverride -->|No| CheckDevice
    
    CheckDevice --> MPS
    CheckDevice --> CUDA
    CheckDevice --> Other
    
    MPS --> MPSMemory
    MPSMemory --> MPS48
    MPSMemory --> MPS24
    MPSMemory --> MPSLow
    
    CUDA --> CUDAMemory
    CUDAMemory --> CUDA24
    CUDAMemory --> CUDA16
    CUDAMemory --> CUDA12
    CUDAMemory --> CUDALow
    
    Other --> Default
    
    MPS48 --> FinalCap
    MPS24 --> FinalCap
    MPSLow --> FinalCap
    CUDA24 --> FinalCap
    CUDA16 --> FinalCap
    CUDA12 --> FinalCap
    CUDALow --> FinalCap
    Default --> FinalCap
```

**Sources:** [acestep/core/generation/handler/memory_utils.py:81-116](), [acestep/gpu_config.py:27-32]()

---

## Data Flow: Variable to Entity Space

Environment variables are consumed across multiple architectural layers, from high-level launcher scripts to low-level hardware orchestration.

**Env Var to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Env Vars)"
        E1["ACESTEP_CHECKPOINTS_DIR"]
        E2["ACESTEP_LM_BACKEND"]
        E3["ACESTEP_DEVICE"]
        E4["ACESTEP_ROCM_DTYPE"]
        E5["ACESTEP_VAE_DECODE_CHUNK_SIZE"]
    end

    subgraph "Code Entity Space (Classes/Functions)"
        F1["model_downloader.get_checkpoints_dir()"]
        F2["gpu_config.VALID_LM_BACKENDS"]
        F3["gpu_config.is_mps_platform()"]
        F4["MemoryUtilsMixin._vram_guard_reduce_batch()"]
        F5["_resolve_rocm_dtype()"]
        F6["MemoryUtilsMixin._get_auto_decode_chunk_size()"]
    end

    E1 --> F1
    E2 --> F2
    E3 --> F3
    E3 --> F4
    E4 --> F5
    E5 --> F6

    F1 -->|"Resolves"| Path1["Checkpoints Path"]
    F2 -->|"Validates"| Logic1["Backend Selection"]
    F3 -->|"Normalizes"| Logic2["Platform Detection"]
    F4 -->|"Calculates"| Logic3["Batch Safety"]
    F5 -->|"Sets"| Logic4["ROCm Dtype"]
    F6 -->|"Determines"| Logic5["VAE Chunk Size"]
```

**Sources:** [acestep/gpu_config.py:24-58](), [acestep/core/generation/handler/memory_utils.py:138-195](), [.env.example:53-62](), [acestep/core/generation/handler/init_service_orchestrator.py:25-42](), [acestep/core/generation/handler/memory_utils.py:81-116]()

---

## Implementation Details

### Checkpoint Directory Resolution
The system resolves the checkpoints folder using the following priority:
1. Programmatic `custom_dir` argument.
2. `ACESTEP_CHECKPOINTS_DIR` environment variable [acestep/core/generation/handler/init_service_catalog.py:21]().
3. Project-local `./checkpoints` directory [acestep/core/generation/handler/init_service_catalog.py:25]().

**Sources:** [acestep/core/generation/handler/init_service_catalog.py:20-25]()

### VRAM Guard and Dynamic Scaling
The `MemoryUtilsMixin` uses environment variables to adjust runtime parameters. For instance, `_vram_guard_reduce_batch` dynamically lowers the user-requested batch size if the detected free VRAM is insufficient for the requested audio duration [acestep/core/generation/handler/memory_utils.py:138-195]().

**Sources:** [acestep/core/generation/handler/memory_utils.py:138-195](), [acestep/gpu_config.py:143-182]()

### ROCm/AMD Specific Overrides
The `ACESTEP_ROCM_DTYPE` environment variable allows users to override the default `float32` dtype for ROCm devices, enabling `float16` or `bfloat16` if their hardware fully supports it [acestep/core/generation/handler/init_service_orchestrator.py:34-42](). Additionally, launch scripts may set `HSA_OVERRIDE_GFX_VERSION` and `MIOPEN_FIND_MODE` to optimize ROCm performance [acestep/launcher_compat.py]().

**Sources:** [acestep/core/generation/handler/init_service_orchestrator.py:34-42](), [acestep/gpu_config.py:91-109](), [acestep/launcher_compat.py]()

---

# Page: GPU Configuration & Auto-Detection

# GPU Configuration & Auto-Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/acestep_v15_pipeline_test.py](acestep/acestep_v15_pipeline_test.py)
- [acestep/api/startup_llm_init.py](acestep/api/startup_llm_init.py)
- [acestep/api/startup_llm_init_test.py](acestep/api/startup_llm_init_test.py)
- [acestep/core/generation/handler/memory_utils.py](acestep/core/generation/handler/memory_utils.py)
- [acestep/gpu_config.py](acestep/gpu_config.py)
- [acestep/gpu_config_test.py](acestep/gpu_config_test.py)
- [docs/en/GPU_COMPATIBILITY.md](docs/en/GPU_COMPATIBILITY.md)
- [docs/en/GPU_TROUBLESHOOTING.md](docs/en/GPU_TROUBLESHOOTING.md)
- [docs/en/Tutorial.md](docs/en/Tutorial.md)
- [docs/ja/GPU_COMPATIBILITY.md](docs/ja/GPU_COMPATIBILITY.md)
- [docs/ja/Tutorial.md](docs/ja/Tutorial.md)
- [docs/ko/GPU_COMPATIBILITY.md](docs/ko/GPU_COMPATIBILITY.md)
- [docs/ko/Tutorial.md](docs/ko/Tutorial.md)
- [docs/zh/GPU_COMPATIBILITY.md](docs/zh/GPU_COMPATIBILITY.md)
- [docs/zh/Tutorial.md](docs/zh/Tutorial.md)

</details>



This page documents ACE-Step's GPU memory detection system and automatic tier-based configuration. The system detects available VRAM at startup and configures model selection, batch limits, offloading strategies, and optimization defaults to match your hardware capabilities.

For information about platform-specific installation and environment setup, see [7.3 Platform-Specific Setup](). For guidance on choosing models for your hardware, see [7.4 Model Selection Guide]().

---

## Overview

ACE-Step uses a **tier-based configuration system** that automatically adapts to detected GPU memory. Each tier defines safe limits for generation duration, batch size, LM model availability, and memory optimization strategies. The system ensures that users can run ACE-Step on hardware ranging from 4GB consumer GPUs to high-end datacenter cards without manual configuration [docs/en/GPU_COMPATIBILITY.md:3-16]().

The core configuration logic is implemented in [`acestep/gpu_config.py`](acestep/gpu_config.py:1-899)().

---

## GPU Detection System

### Detection Functions

GPU detection occurs at startup through platform-specific detection functions:

| Function | Purpose | Returns |
|----------|---------|---------|
| `is_cuda_available()` | Detects NVIDIA CUDA GPUs | `bool` | [acestep/gpu_config.py:61-69]() |
| `is_mps_available()` | Detects Apple Silicon MPS | `bool` | [acestep/gpu_config.py:71-79]() |
| `is_xpu_available()` | Detects Intel XPU (Arc/Iris) | `bool` | [acestep/gpu_config.py:81-89]() |
| `is_rocm_available()` | Detects AMD ROCm/HIP GPUs | `bool` | [acestep/gpu_config.py:91-109]() |
| `is_mps_platform()` | Canonical check for macOS MPS | `bool` | [acestep/gpu_config.py:44-59]() |

The main detection function is `get_gpu_memory_gb()` which:

1. Checks for debug environment variable overrides (`MAX_CUDA_VRAM`, `MAX_MPS_VRAM`, `MAX_XPU_VRAM`) [acestep/gpu_config.py:435-442]().
2. Attempts CUDA detection via `torch.cuda.get_device_properties(0).total_memory` [acestep/gpu_config.py:503-512]().
3. Falls back to XPU via `torch.xpu.get_device_properties(0).total_memory` [acestep/gpu_config.py:514-522]().
4. Falls back to MPS via `torch.mps.recommended_max_memory()` or system memory estimation [acestep/gpu_config.py:524-548]().
5. Returns `0` if no GPU detected, triggering CPU fallback [acestep/gpu_config.py:581]().

Sources: [acestep/gpu_config.py:422-582](), [acestep/gpu_config.py:44-109]()

### Debug Mode: VRAM Simulation

For testing, you can simulate different GPU memory sizes using environment variables [acestep/gpu_config.py:23-27]():

```bash
# Simulate 8GB GPU on a 24GB card
MAX_CUDA_VRAM=8 uv run acestep

# Simulate 16GB MPS for testing tier6a on Apple Silicon
MAX_MPS_VRAM=16 uv run acestep
```

When a debug override is active, the system also enforces a **hard VRAM cap** via `torch.cuda.set_per_process_memory_fraction()` to make simulation realistic. The allocator budget accounts for a reference CUDA context size (0.5GB) to avoid over-penalizing the simulation [acestep/gpu_config.py:461-478]().

Sources: [acestep/gpu_config.py:435-483](), [docs/en/GPU_COMPATIBILITY.md:83-104]()

### Detection Flow Diagram

```mermaid
graph TB
    Start["Application Startup"]
    CheckDebug{"Debug env var<br/>'MAX_*_VRAM' set?"}
    DebugMode["Use simulated VRAM<br/>Set memory fraction"]
    
    TryCUDA{"'torch.cuda.is_available()'?"}
    GetCUDA["Get CUDA device properties<br/>'torch.cuda.get_device_properties(0)'"]
    CheckROCm{"'torch.version.hip' exists?"}
    ROCmLog["Log ROCm GPU detected<br/>with HIP version"]
    CUDALog["Log CUDA GPU detected"]
    
    TryXPU{"'torch.xpu.is_available()'?"}
    GetXPU["Get XPU device properties<br/>'torch.xpu.get_device_properties(0)'"]
    XPULog["Log Intel XPU detected"]
    
    TryMPS{"'torch.backends.mps.is_available()'?"}
    GetMPS["'torch.mps.recommended_max_memory()'<br/>or sysctl 'hw.memsize'"]
    MPSLog["Log MPS detected<br/>(unified memory)"]
    
    NoneDetected["No GPU: return 0<br/>Log diagnostic info"]
    
    ReturnGB["Return 'memory_gb'"]
    
    Start --> CheckDebug
    CheckDebug -->|Yes| DebugMode
    CheckDebug -->|No| TryCUDA
    DebugMode --> ReturnGB
    
    TryCUDA -->|Yes| GetCUDA
    TryCUDA -->|No| TryXPU
    GetCUDA --> CheckROCm
    CheckROCm -->|Yes| ROCmLog
    CheckROCm -->|No| CUDALog
    ROCmLog --> ReturnGB
    CUDALog --> ReturnGB
    
    TryXPU -->|Yes| GetXPU
    TryXPU -->|No| TryMPS
    GetXPU --> XPULog
    XPULog --> ReturnGB
    
    TryMPS -->|Yes| GetMPS
    TryMPS -->|No| NoneDetected
    GetMPS --> MPSLog
    MPSLog --> ReturnGB
    
    NoneDetected --> ReturnGB
```

Sources: [acestep/gpu_config.py:422-582](), [acestep/gpu_config.py:44-109]()

---

## GPU Tier System

### Tier Mapping

The `get_gpu_tier()` function maps detected VRAM to one of eight tiers [acestep/gpu_config.py:689-723]():

| VRAM Range | Tier | Typical Hardware |
|------------|------|------------------|
| ≤4GB | `tier1` | GTX 1050 Ti, GTX 1650 |
| 4-6GB | `tier2` | GTX 1060 6GB, RX 5500 XT |
| 6-8GB | `tier3` | RTX 3050, RTX 2060 |
| 8-12GB | `tier4` | RTX 3060 12GB, RX 6600 XT |
| 12-16GB | `tier5` | RTX 3060 Ti, RTX 4060 Ti 16GB |
| 16-20GB | `tier6a` | RTX 3080 16GB, RTX 4060 Ti 16GB |
| 20-24GB | `tier6b` | RTX 3090, RTX 4090 |
| ≥24GB | `unlimited` | RTX A6000, A100, H100 |

**Special handling for 16GB GPUs**: The tier system uses a tolerance of 0.5GB when detecting 16GB hardware [acestep/gpu_config.py:31-32](). If `gpu_memory_gb >= 15.5GB`, the system treats it as 16GB class hardware.

Sources: [acestep/gpu_config.py:689-723](), [acestep/gpu_config.py:27-32](), [docs/en/GPU_COMPATIBILITY.md:7-16]()

### Tier Configuration Table

Each tier defines specific constraints and defaults. The complete configuration is stored in `GPU_TIER_CONFIGS` [acestep/gpu_config.py:258-419]():

| Tier | Max Duration (LM/NoLM) | Max Batch (LM/NoLM) | LM Models | Recommended LM | Backend | Offload Strategy | Quantization | Compile |
|------|------------------------|---------------------|-----------|----------------|---------|------------------|--------------|---------|
| **tier1** | 4min / 6min | 1 / 1 | None | — | pt | CPU + DiT | ✅ INT8 | ✅ |
| **tier2** | 8min / 10min | 1 / 1 | None | — | pt | CPU + DiT | ✅ INT8 | ✅ |
| **tier3** | 8min / 10min | 2 / 2 | 0.6B | 0.6B | pt | CPU + DiT | ✅ INT8 | ✅ |
| **tier4** | 8min / 10min | 2 / 4 | 0.6B | 0.6B | vllm | CPU + DiT | ✅ INT8 | ✅ |
| **tier5** | 8min / 10min | 4 / 4 | 0.6B, 1.7B | 1.7B | vllm | CPU only | ✅ INT8 | ✅ |
| **tier6a** | 8min / 10min | 4 / 8 | 0.6B, 1.7B | 1.7B | vllm | CPU only | ✅ INT8 | ✅ |
| **tier6b** | 8min / 8min | 8 / 8 | 0.6B, 1.7B, 4B | 1.7B | vllm | None | ❌ | ✅ |
| **unlimited** | 10min / 10min | 8 / 8 | 0.6B, 1.7B, 4B | 4B | vllm | None | ❌ | ✅ |

**Offload Strategy Legend**:
- **CPU + DiT**: All models (DiT, VAE, text encoder) offloaded when not in use; DiT also offloaded between diffusion steps [acestep/gpu_config.py:265-274]().
- **CPU only**: VAE and text encoder offloaded; DiT remains on GPU [acestep/gpu_config.py:359-368]().
- **None**: All models remain on GPU [acestep/gpu_config.py:399-408]().

Sources: [acestep/gpu_config.py:258-419](), [docs/en/GPU_COMPATIBILITY.md:7-16]()

### Why Tier6 Split into 6a and 6b

Originally, all 16-24GB GPUs were grouped as `tier6`. This caused issues on 16GB GPUs (RTX 3080 16GB, RTX 4060 Ti 16GB) because they cannot hold DiT + VAE + text encoder + LM 1.7B simultaneously with the same batch sizes as 24GB cards.

The split into `tier6a` (16-20GB) and `tier6b` (20-24GB) ensures [acestep/gpu_config.py:375-419]():
- 16-20GB GPUs still use CPU offload for VAE/text encoder and INT8 quantization.
- Batch sizes are clamped appropriately (4 with LM, 8 without LM on `tier6a`).
- 20-24GB GPUs can disable offloading and quantization entirely.

The threshold is set at `VRAM_AUTO_OFFLOAD_THRESHOLD_GB = 20.0` [acestep/gpu_config.py:36]().

Sources: [acestep/gpu_config.py:35-36](), [acestep/gpu_config.py:375-419](), [docs/en/GPU_COMPATIBILITY.md:14-15]()

---

## GPUConfig Dataclass

The `GPUConfig` dataclass encapsulates all tier-based configuration [acestep/gpu_config.py:184-217]():

```python
@dataclass
class GPUConfig:
    tier: str  # "tier1", "tier2", ..., "unlimited"
    gpu_memory_gb: float
    
    # Duration limits (seconds)
    max_duration_with_lm: int
    max_duration_without_lm: int
    
    # Batch size limits
    max_batch_size_with_lm: int
    max_batch_size_without_lm: int
    
    # LM configuration
    init_lm_default: bool
    available_lm_models: List[str]
    recommended_lm_model: str
    lm_backend_restriction: str  # "all", "pt_mlx_only", "pt_only"
    recommended_backend: str  # "vllm", "pt", "mlx"
    
    # Memory optimization defaults
    offload_to_cpu_default: bool
    offload_dit_to_cpu_default: bool
    quantization_default: bool
    compile_model_default: bool
    
    # LM VRAM budget per model size
    lm_memory_gb: Dict[str, float]  # {"0.6B": 3, "1.7B": 8, ...}
```

Sources: [acestep/gpu_config.py:184-217]()

### Configuration Resolution Flow

```mermaid
graph TB
    Start["'get_gpu_config()'"]
    GetMem["'get_gpu_memory_gb()'"]
    GetTier["'get_gpu_tier(memory_gb)'"]
    LookupConfig["'GPU_TIER_CONFIGS[tier]'"]
    
    CheckMPS{"'is_mps_platform()'?"}
    MPSOverrides["Apply MPS overrides:<br/>- 'compile_model_default' = False<br/>- 'quantization_default' = False<br/>- 'recommended_backend' = 'mlx'<br/>- 'lm_backend_restriction' = 'pt_mlx_only'<br/>- 'offload_*_default' = False"]
    
    CreateConfig["Construct 'GPUConfig' dataclass"]
    
    CheckLegacy{"'is_legacy_cuda_gpu()'?"}
    LegacyOverride["'_apply_lm_backend_compatibility_overrides()':<br/>- 'lm_backend_restriction' = 'pt_only'<br/>- 'recommended_backend' = 'pt'"]
    
    CacheGlobal["'set_global_gpu_config(config)'"]
    Return["Return 'GPUConfig'"]
    
    Start --> GetMem
    GetMem --> GetTier
    GetTier --> LookupConfig
    LookupConfig --> CheckMPS
    
    CheckMPS -->|Yes| MPSOverrides
    CheckMPS -->|No| CreateConfig
    MPSOverrides --> CreateConfig
    
    CreateConfig --> CheckLegacy
    CheckLegacy -->|Yes| LegacyOverride
    CheckLegacy -->|No| CacheGlobal
    LegacyOverride --> CacheGlobal
    
    CacheGlobal --> Return
```

Sources: [acestep/gpu_config.py:725-799](), [acestep/gpu_config.py:219-228]()

---

## Platform-Specific Overrides

### MPS (Apple Silicon) Overrides

When running on macOS with Apple Silicon, the configuration system applies several mandatory overrides regardless of detected VRAM [acestep/gpu_config.py:755-798]():

| Override | Reason |
|----------|--------|
| `compile_model_default = False` | `torch.compile` unsupported on MPS; would error or fall back to eager mode |
| `quantization_default = False` | `torchao` INT8 quantization incompatible with macOS |
| `recommended_backend = "mlx"` | MLX provides native ARM64 acceleration for 5Hz LM |
| `lm_backend_restriction = "pt_mlx_only"` | `vllm` requires CUDA; only `pt` and `mlx` backends work on MPS |
| `offload_to_cpu_default = False` | Unified memory architecture; CPU offload adds overhead without benefit |
| `offload_dit_to_cpu_default = False` | Same reason as above |

The canonical check for MPS platform is `is_mps_platform()` [acestep/gpu_config.py:44-59]().

Sources: [acestep/gpu_config.py:44-59](), [acestep/gpu_config.py:755-798]()

### Legacy CUDA GPU Overrides

For pre-Volta NVIDIA GPUs (compute capability < 7.0, e.g., Pascal GTX 1060), the system forces PyTorch backend [acestep/gpu_config.py:219-228]():

```python
if is_legacy_cuda_gpu():
    config.lm_backend_restriction = "pt_only"
    config.recommended_backend = "pt"
```

This avoids vLLM's dependencies on modern CUDA features (flash attention, tensor cores) that don't exist on older hardware [acestep/gpu_config.py:136-140]().

Sources: [acestep/gpu_config.py:136-140](), [acestep/gpu_config.py:219-228](), [docs/en/GPU_COMPATIBILITY.md:51-63]()

### Platform Override Decision Tree

```mermaid
graph TB
    BaseConfig["Base config from<br/>'GPU_TIER_CONFIGS[tier]'"]
    
    CheckPlatform{"Platform?"}
    
    MPS["macOS MPS"]
    LegacyCUDA["Pre-Volta CUDA<br/>(compute cap < 7.0)"]
    ROCm["AMD ROCm"]
    ModernCUDA["Modern CUDA<br/>(sm_70+)"]
    XPU["Intel XPU"]
    
    MPSConfig["- no compile<br/>- no quantization<br/>- mlx backend<br/>- no offload"]
    LegacyConfig["- pt backend only<br/>- no vllm"]
    ROCmConfig["- pt backend<br/>- no quantization (torchao)<br/>- special env vars"]
    ModernConfig["Use tier defaults<br/>unchanged"]
    XPUConfig["- w8a8_dynamic quantization<br/>- PyTorch XPU backend"]
    
    FinalConfig["Final 'GPUConfig'"]
    
    BaseConfig --> CheckPlatform
    
    CheckPlatform --> MPS
    CheckPlatform --> LegacyCUDA
    CheckPlatform --> ROCm
    CheckPlatform --> ModernCUDA
    CheckPlatform --> XPU
    
    MPS --> MPSConfig
    LegacyCUDA --> LegacyConfig
    ROCm --> ROCmConfig
    ModernCUDA --> ModernConfig
    XPU --> XPUConfig
    
    MPSConfig --> FinalConfig
    LegacyConfig --> FinalConfig
    ROCmConfig --> FinalConfig
    ModernConfig --> FinalConfig
    XPUConfig --> FinalConfig
```

Sources: [acestep/gpu_config.py:755-799](), [acestep/gpu_config.py:219-228]()

---

## LM Backend Selection

### Backend Compatibility Matrix

The system supports three LM inference backends [acestep/gpu_config.py:41]():

| Backend | Platforms | Requirements | Performance |
|---------|-----------|--------------|-------------|
| **vllm** | CUDA only (sm_70+) | `nano-vllm` package, modern NVIDIA GPU | Best throughput via KV cache, CUDA graphs |
| **pt** | All platforms | PyTorch only | Universal fallback, decent performance |
| **mlx** | macOS ARM64 only | `mlx` package, Apple Silicon | Native ARM64 acceleration |

The valid backends are defined as `VALID_LM_BACKENDS = {"vllm", "pt", "mlx"}` [acestep/gpu_config.py:41]().

Sources: [acestep/gpu_config.py:41](), [docs/en/GPU_COMPATIBILITY.md:24]()

### Backend Resolution Logic

The `resolve_lm_backend()` function enforces compatibility restrictions [acestep/gpu_config.py:231-256]():

1. If requested backend is invalid or empty, use tier's `recommended_backend`.
2. Apply `lm_backend_restriction` from `GPUConfig`:
   - `"pt_only"` → force `"pt"` (legacy CUDA).
   - `"pt_mlx_only"` → force `"pt"` or `"mlx"`, reject `"vllm"` (MPS).
   - `"all"` → allow any valid backend.
3. Return resolved backend.

Sources: [acestep/gpu_config.py:231-256]()

---

## Memory Budgeting and VRAM Estimation

### Empirical VRAM Measurements

The configuration system uses empirically measured VRAM requirements (in GB, bf16 precision) for capacity planning [acestep/gpu_config.py:143-178]():

**Base Model Weights**:
```python
MODEL_VRAM = {
    "dit_turbo": 4.7,        # DiT turbo model (bf16)
    "dit_base": 4.7,         # DiT base model (bf16)
    "dit_xl_turbo": 9.0,     # DiT XL (4B) turbo (bf16)
    "vae": 0.33,             # AutoencoderOobleck (fp16)
    "text_encoder": 1.2,     # Qwen3-Embedding-0.6B (bf16)
    "cuda_context": 0.5,     # CUDA driver overhead
}
```

**LM Model Weights + KV Cache**:
```python
LM_VRAM = {
    "0.6B": {"weights": 1.2, "kv_cache_2k": 0.3, "kv_cache_4k": 0.6},
    "1.7B": {"weights": 3.4, "kv_cache_2k": 0.5, "kv_cache_4k": 1.0},
    "4B":   {"weights": 8.0, "kv_cache_2k": 0.8, "kv_cache_4k": 1.6},
}
```

**DiT Inference Activations** (per batch item):
```python
DIT_INFERENCE_VRAM_PER_BATCH = {
    "turbo": 0.3,     # No CFG, single forward pass
    "base": 0.6,      # With CFG, 2x forward passes
    "xl_turbo": 0.5,  # XL no CFG
    "xl_base": 1.0,   # XL with CFG
}
```

Sources: [acestep/gpu_config.py:143-178]()

### LM Memory Budget Allocation

Each tier's `lm_memory_gb` field defines the VRAM budget allocated for each LM model size [acestep/gpu_config.py:317-419]():

```python
# Tier 5 example (12-16GB)
"lm_memory_gb": {"0.6B": 3, "1.7B": 8}

# Tier unlimited example (≥24GB)
"lm_memory_gb": {"0.6B": 3, "1.7B": 8, "4B": 12}
```

Sources: [acestep/gpu_config.py:317-419]()

---

## Model Size Validation

### LM Model Size Extraction

The `get_lm_model_size()` function extracts the model size class from a model path [acestep/gpu_config.py:802-821]():

```python
get_lm_model_size("acestep-5Hz-lm-0.6B")         # -> "0.6B"
get_lm_model_size("acestep-5Hz-lm-1.7B-v4-fix")  # -> "1.7B"
```

Sources: [acestep/gpu_config.py:802-821]()

### Tier Compatibility Check

The `is_lm_model_size_allowed()` function validates whether a model size fits within a tier's available models [acestep/gpu_config.py:823-844]():

```python
# Tier 3 only allows 0.6B
is_lm_model_size_allowed("acestep-5Hz-lm-0.6B", tier3_models)       # -> True
is_lm_model_size_allowed("acestep-5Hz-lm-1.7B", tier3_models)       # -> False
```

Sources: [acestep/gpu_config.py:823-844]()

---

## Runtime Safety Features

### VRAM Guard

Before each inference, `_vram_guard_reduce_batch()` estimates requirements and reduces batch size if needed [acestep/core/generation/handler/memory_utils.py:138-200](). It uses `get_effective_free_vram_gb()` to probe actual remaining memory [acestep/core/generation/handler/memory_utils.py:164]().

### Adaptive VAE Decode

The VAE decode chunk size adapts to available VRAM via `_get_auto_decode_chunk_size()` [acestep/core/generation/handler/memory_utils.py:81-116]().
- On 24GB+ CUDA: 512 [acestep/core/generation/handler/memory_utils.py:109-110]()
- On <12GB CUDA: 128 [acestep/core/generation/handler/memory_utils.py:115]()

Sources: [acestep/core/generation/handler/memory_utils.py:81-200]()

---

## Diagnostic Information

When no GPU is detected, `_log_gpu_diagnostic_info()` provides troubleshooting steps [acestep/gpu_config.py:584-687](). This includes checking PyTorch build types and suggesting `HSA_OVERRIDE_GFX_VERSION` for AMD users [acestep/gpu_config.py:650-681]().

Sources: [acestep/gpu_config.py:584-687]()

---

## Global Configuration Management

### Singleton Pattern

GPU configuration uses a global singleton to avoid repeated detection [acestep/gpu_config.py:846-882]():

```python
_GLOBAL_GPU_CONFIG: Optional[GPUConfig] = None

def set_global_gpu_config(config: GPUConfig):
    global _GLOBAL_GPU_CONFIG
    _GLOBAL_GPU_CONFIG = config

def get_global_gpu_config() -> GPUConfig:
    global _GLOBAL_GPU_CONFIG
    if _GLOBAL_GPU_CONFIG is None:
        _GLOBAL_GPU_CONFIG = get_gpu_config()
    return _GLOBAL_GPU_CONFIG
```

Sources: [acestep/gpu_config.py:846-882]()

---

# Page: Platform-Specific Setup

# Platform-Specific Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [acestep/launcher_compat_test.py](acestep/launcher_compat_test.py)
- [acestep/launcher_legacy_torch_fix_test.py](acestep/launcher_legacy_torch_fix_test.py)
- [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py](acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py)
- [acestep/third_parts/nano-vllm/pyproject.toml](acestep/third_parts/nano-vllm/pyproject.toml)
- [acestep/ui/gradio/events/generation/service_init.py](acestep/ui/gradio/events/generation/service_init.py)
- [acestep/ui/gradio/events/generation/service_init_test.py](acestep/ui/gradio/events/generation/service_init_test.py)
- [docs/en/GPU_COMPATIBILITY.md](docs/en/GPU_COMPATIBILITY.md)
- [docs/en/GPU_TROUBLESHOOTING.md](docs/en/GPU_TROUBLESHOOTING.md)
- [docs/en/Tutorial.md](docs/en/Tutorial.md)
- [docs/ja/GPU_COMPATIBILITY.md](docs/ja/GPU_COMPATIBILITY.md)
- [docs/ja/Tutorial.md](docs/ja/Tutorial.md)
- [docs/ko/GPU_COMPATIBILITY.md](docs/ko/GPU_COMPATIBILITY.md)
- [docs/ko/Tutorial.md](docs/ko/Tutorial.md)
- [docs/zh/GPU_COMPATIBILITY.md](docs/zh/GPU_COMPATIBILITY.md)
- [docs/zh/Tutorial.md](docs/zh/Tutorial.md)
- [pyproject.toml](pyproject.toml)
- [requirements-rocm-linux.txt](requirements-rocm-linux.txt)
- [requirements-rocm.txt](requirements-rocm.txt)
- [requirements-xpu.txt](requirements-xpu.txt)
- [requirements.txt](requirements.txt)
- [start_api_server.bat](start_api_server.bat)
- [start_api_server.sh](start_api_server.sh)
- [start_api_server_macos.sh](start_api_server_macos.sh)
- [start_api_server_rocm.sh](start_api_server_rocm.sh)
- [start_gradio_ui.bat](start_gradio_ui.bat)
- [start_gradio_ui.sh](start_gradio_ui.sh)
- [start_gradio_ui_macos.sh](start_gradio_ui_macos.sh)
- [start_gradio_ui_macos_manual.sh](start_gradio_ui_macos_manual.sh)
- [start_gradio_ui_manual.sh](start_gradio_ui_manual.sh)
- [start_gradio_ui_rocm.bat](start_gradio_ui_rocm.bat)
- [start_gradio_ui_rocm.sh](start_gradio_ui_rocm.sh)
- [start_gradio_ui_rocm_manual.bat](start_gradio_ui_rocm_manual.bat)
- [start_gradio_ui_rocm_manual.sh](start_gradio_ui_rocm_manual.sh)

</details>



This document provides detailed setup instructions for running ACE-Step v1.5 on different hardware platforms and operating systems. It covers platform detection, dependencies, environment configuration, and known limitations for CUDA, ROCm, Intel XPU, and Apple Silicon backends.

For general installation instructions, see **2.1. Installation & Dependencies**. For automatic GPU tier detection and adaptive configuration, see **7.2. GPU Configuration & Auto-Detection**. For environment variable reference, see **7.1. Environment Variables**.

---

## Platform Detection and Dependency Matrix

ACE-Step v1.5 uses platform-specific PyTorch builds and dependency sets to optimize performance across different hardware. The system automatically detects the platform at runtime and selects appropriate backends.

**Platform Detection Flow**

```mermaid
graph TB
    Start["Application Start"]
    
    DetectOS["sys.platform"]
    DetectArch["platform.machine()"]
    
    CheckCUDA["torch.cuda.is_available()"]
    CheckROCm["hasattr(torch.version, 'hip')"]
    CheckXPU["hasattr(torch, 'xpu') and<br/>torch.xpu.is_available()"]
    CheckMPS["torch.backends.mps.is_available()<br/>and platform.machine == 'arm64'"]
    
    CUDA["CUDA Platform<br/>nano-vllm (tier3+) or pt backend"]
    ROCm["ROCm Platform<br/>pt backend only<br/>ACESTEP_LM_BACKEND=pt"]
    XPU["Intel XPU Platform<br/>pt backend only"]
    MPS["Apple Silicon (MPS/MLX)<br/>mlx backend (native) or pt"]
    CPU["CPU-only<br/>pt backend"]
    
    Start --> DetectOS
    DetectOS --> DetectArch
    DetectArch --> CheckCUDA
    
    CheckCUDA -->|"True"| CUDA
    CheckCUDA -->|"False"| CheckROCm
    
    CheckROCm -->|"True"| ROCm
    CheckROCm -->|"False"| CheckXPU
    
    CheckXPU -->|"True"| XPU
    CheckXPU -->|"False"| CheckMPS
    
    CheckMPS -->|"True"| MPS
    CheckMPS -->|"False"| CPU
```

Sources: [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:127-140](), [pyproject.toml:9-24](), [start_gradio_ui_macos.sh:146-161]()

---

## Dependency Matrix by Platform

The dependency installation is controlled by platform-specific requirements files and `pyproject.toml` markers. Note that Windows and Linux x86_64 target CUDA 12.8, while Linux aarch64 (e.g., NVIDIA DGX Spark) targets CUDA 13.0 [pyproject.toml:9-20]().

| Platform | OS | Machine | PyTorch Build | Requirements File | Backend Support |
|----------|-------|---------|----------------|-------------------|-----------------|
| **CUDA** | Windows | x86_64 | 2.7.1+cu128 | `requirements.txt` | nano-vllm, pt |
| **CUDA** | Linux | x86_64 | 2.10.0+cu128 | `requirements.txt` | nano-vllm, pt |
| **CUDA** | Linux | aarch64 | 2.10.0+cu130 | `requirements.txt` | nano-vllm, pt |
| **ROCm** | Windows | x86_64 | 2.9.1+rocmsdk | `requirements-rocm.txt` | pt only |
| **ROCm** | Linux | x86_64 | 2.10.0+rocm | `requirements-rocm-linux.txt` | pt only |
| **XPU** | Win/Linux | x86_64 | torch-xpu | `requirements-xpu.txt` | pt only |
| **MPS/MLX**| macOS | arm64 | torch>=2.9.1 | `requirements.txt` | mlx, pt |

**PyTorch Build Selection in pyproject.toml**

```mermaid
graph TB
    subgraph "Platform Markers"
        WinMarker["sys_platform == 'win32'"]
        LinuxX86["sys_platform == 'linux' and<br/>platform_machine == 'x86_64'"]
        LinuxARM["sys_platform == 'linux' and<br/>platform_machine == 'aarch64'"]
        MacOS["sys_platform == 'darwin' and<br/>platform_machine == 'arm64'"]
    end
    
    subgraph "PyTorch Wheels"
        WinCUDA["torch==2.7.1+cu128<br/>(Win32)"]
        LinuxCUDA128["torch==2.10.0+cu128<br/>(Linux x86)"]
        LinuxCUDA130["torch==2.10.0+cu130<br/>(Linux aarch64)"]
        MacMPS["torch>=2.9.1<br/>(Darwin arm64)"]
    end
    
    subgraph "Index URLs"
        CU128["pytorch-cu128 index"]
        CU130["pytorch-cu130 index"]
        PyPI["PyPI default"]
    end
    
    WinMarker --> CU128
    LinuxX86 --> CU128
    LinuxARM --> CU130
    MacOS --> PyPI
    
    CU128 --> WinCUDA
    CU128 --> LinuxCUDA128
    CU130 --> LinuxCUDA130
    PyPI --> MacMPS
```

Sources: [pyproject.toml:9-24](), [pyproject.toml:80-91](), [requirements.txt:5-19]()

---

## Windows CUDA Setup

Standard CUDA setup for Windows with NVIDIA GPUs using the `cu128` index [pyproject.toml:61-62]().

### Installation
**Using uv (Recommended):**
ACE-Step utilizes `uv` for environment management. The `start_gradio_ui.bat` script handles automatic `uv` detection and installation if needed [start_gradio_ui.bat:165-182]().

```batch
# Launch using the provided batch script
start_gradio_ui.bat
```

### Backend Selection
Windows CUDA supports both `nano-vllm` and PyTorch (`pt`) backends. The `nano-vllm` backend utilizes `triton-windows` and specific `flash-attn` wheels for Windows [requirements.txt:52-54]().

**Backend Override:**
```batch
set ACESTEP_LM_BACKEND=pt
start_gradio_ui.bat
```

Sources: [pyproject.toml:10](), [requirements.txt:52-54](), [start_gradio_ui.bat:141-161]()

---

## Linux CUDA Setup

CUDA setup for Linux distributions. Note the distinction between x86_64 and aarch64 (CUDA 13.0) architectures [pyproject.toml:13-20]().

### Prerequisites
- **Driver:** NVIDIA Driver supporting CUDA 12.8 (x86) or 13.0 (aarch64).
- **Python:** 3.11+ [pyproject.toml:6]().

### Installation
```bash
# Clone and sync with uv
git clone https://github.com/ACE-Step/ACE-Step-1.5.git
cd ACE-Step-1.5
uv sync
./start_gradio_ui.sh
```

Sources: [pyproject.toml:13-20](), [start_gradio_ui.sh:207-210]()

---

## AMD ROCm Setup

Setup for AMD Radeon GPUs using ROCm (Radeon Open Compute).

### Windows ROCm Setup
**Critical:** ROCm 7.2 on Windows requires **Python 3.12** [start_gradio_ui_rocm.bat:5](). The system uses a dedicated virtual environment `venv_rocm` to isolate ROCm wheels [start_gradio_ui_rocm.bat:84]().

**Required Environment Variables:**
The `start_gradio_ui_rocm.bat` script automatically configures the following [start_gradio_ui_rocm.bat:13-29]():
- `ACESTEP_LM_BACKEND=pt`: Bypasses `nano-vllm` dependencies.
- `HSA_OVERRIDE_GFX_VERSION=11.0.0`: Architecture override for RDNA3.
- `TORCH_COMPILE_BACKEND=eager`: Disables Triton on Windows ROCm.
- `MIOPEN_FIND_MODE=FAST`: Prevents VAE decode hangs.

Sources: [start_gradio_ui_rocm.bat:13-29](), [start_gradio_ui_rocm.bat:84]()

### Linux ROCm Setup
Linux ROCm utilizes the `requirements-rocm-linux.txt` file. Note that `torchcodec` is disabled on ROCm due to lack of support; a `soundfile` fallback is used instead [requirements-rocm-linux.txt:16]().

Sources: [requirements-rocm-linux.txt:1-28]()

---

## Intel XPU Setup

Setup for Intel Arc GPUs and integrated graphics.

### Installation
Intel XPU support requires the `xpu` extra index for PyTorch [requirements-xpu.txt:2](). Like ROCm, `torchcodec` is not supported on XPU [requirements-xpu.txt:21]().

```bash
pip install -r requirements-xpu.txt
```

Sources: [requirements-xpu.txt:1-27]()

---

## Apple Silicon (MPS/MLX) Setup

Native acceleration for Apple Silicon Macs using the MLX backend.

### Backend Selection Logic
The macOS launch scripts (`start_gradio_ui_macos.sh` and `start_api_server_macos.sh`) force the `mlx` backend for native acceleration [start_gradio_ui_macos.sh:75](), [start_api_server_macos.sh:13](). If the architecture is not `arm64`, the backend falls back to PyTorch (`pt`) [start_gradio_ui_macos.sh:153-161](), [start_api_server_macos.sh:60-66]().

### Installation
MLX dependencies are only installed on Darwin arm64 platforms [pyproject.toml:45-46]().

```bash
# Launch using the provided shell script
chmod +x start_gradio_ui_macos.sh
./start_gradio_ui_macos.sh
```

**Binary Signing:**
On macOS Sequoia and later, the `start_api_server_macos.sh` script proactively removes quarantine attributes and re-signs binaries in the embedded Python environment to prevent Gatekeeper blocks [start_api_server_macos.sh:150-154](). It also checks for MLX package compatibility and reinstalls/upgrades `mlx` and `mlx-lm` if necessary [start_api_server_macos.sh:165-176]().

Sources: [pyproject.toml:45-46](), [start_gradio_ui_macos.sh:75](), [start_gradio_ui_macos.sh:153-161](), [start_api_server_macos.sh:13](), [start_api_server_macos.sh:60-66](), [start_api_server_macos.sh:150-154](), [start_api_server_macos.sh:165-176]()

---

## Multi-GPU Distributed Processing

The `nano-vllm` engine supports tensor parallel inference across multiple GPUs.

**Distributed Backend Selection in ModelRunner**

```mermaid
graph TB
    InitRunner["ModelRunner.__init__()<br/>world_size > 1"]
    
    FindPort["find_available_port()<br/>Start from 2333"]
    
    CheckPlatform["sys.platform == 'win32'?"]
    
    WinBackend["backend = 'gloo'<br/>CPU-based all-reduce"]
    LinuxBackend["backend = 'nccl'<br/>GPU-optimized NCCL"]
    
    InitDist["dist_utils.initialize_distributed()<br/>tcp://127.0.0.1:port"]
    
    SetDevice["torch.cuda.set_device(rank)"]
    
    InitRunner --> FindPort
    FindPort --> CheckPlatform
    
    CheckPlatform -->|"Yes"| WinBackend
    CheckPlatform -->|"No"| LinuxBackend
    
    WinBackend --> InitDist
    LinuxBackend --> InitDist
    
    InitDist --> SetDevice
```

**Implementation Details:**
- **Port allocation:** `find_available_port` scans for open ports starting at 2333 [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:83-106]().
- **Backend selection:** Windows uses `gloo`, while Linux uses `nccl` [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:127-129]().
- **Precision:** `ModelRunner` detects GPU compute capability to determine `bfloat16` support (requires Ampere/Capability 8.0+) [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:136-139]().

Sources: [acestep/third_parts/nano-vllm/nanovllm/engine/model_runner.py:83-139]()

---

# Page: Model Selection Guide

# Model Selection Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/audio_utils.py](acestep/audio_utils.py)
- [acestep/audio_utils_test.py](acestep/audio_utils_test.py)
- [acestep/core/generation/handler/init_service_downloads.py](acestep/core/generation/handler/init_service_downloads.py)
- [acestep/core/generation/handler/init_service_loader_components.py](acestep/core/generation/handler/init_service_loader_components.py)
- [acestep/core/generation/handler/memory_utils.py](acestep/core/generation/handler/memory_utils.py)
- [acestep/gpu_config.py](acestep/gpu_config.py)
- [acestep/model_downloader.py](acestep/model_downloader.py)
- [acestep/model_downloader_test.py](acestep/model_downloader_test.py)
- [acestep/ui/gradio/interfaces/generation_service_config.py](acestep/ui/gradio/interfaces/generation_service_config.py)
- [acestep/ui/gradio/interfaces/generation_service_config_rows.py](acestep/ui/gradio/interfaces/generation_service_config_rows.py)
- [docs/en/ALT_VAE.md](docs/en/ALT_VAE.md)
- [docs/en/GPU_COMPATIBILITY.md](docs/en/GPU_COMPATIBILITY.md)
- [docs/en/GPU_TROUBLESHOOTING.md](docs/en/GPU_TROUBLESHOOTING.md)
- [docs/en/Tutorial.md](docs/en/Tutorial.md)
- [docs/ja/GPU_COMPATIBILITY.md](docs/ja/GPU_COMPATIBILITY.md)
- [docs/ja/Tutorial.md](docs/ja/Tutorial.md)
- [docs/ko/GPU_COMPATIBILITY.md](docs/ko/GPU_COMPATIBILITY.md)
- [docs/ko/Tutorial.md](docs/ko/Tutorial.md)
- [docs/zh/GPU_COMPATIBILITY.md](docs/zh/GPU_COMPATIBILITY.md)
- [docs/zh/Tutorial.md](docs/zh/Tutorial.md)

</details>



This page explains how to select appropriate DiT (Diffusion Transformer) and LM (Language Model) models based on your available VRAM and hardware platform. ACE-Step automatically detects your GPU and configures optimal model selection, but you can manually override these defaults when needed.

For detailed information about GPU memory optimization strategies, see **7.2 GPU Configuration & Auto-Detection**. For platform-specific installation procedures, see **7.3 Platform-Specific Setup**.

---

## DiT Model Variants

ACE-Step 1.5 introduces the **XL series** (4B parameters) alongside the standard models. Each variant offers different trade-offs between speed and audio quality.

| Model | Series | Parameters | VRAM (bf16) | CFG | Steps | Quality |
|-------|--------|------------|-------------|-----|-------|---------|
| `acestep-v15-turbo` | Standard | 0.6B | ~4.7 GB | ❌ | 8 | High |
| `acestep-v15-base` | Standard | 0.6B | ~4.7 GB | ✅ | 50 | Medium |
| `acestep-v15-xl-turbo`| XL | 4B | ~9.0 GB | ❌ | 8 | Very High|
| `acestep-v15-xl-base` | XL | 4B | ~9.0 GB | ✅ | 50 | Ultra |

**Task Support Notes:**
- **Turbo models** (Standard/XL) are the default and recommended for Text2Music, Cover, and Repaint tasks due to their speed.
- **Base/SFT models** use Classifier-Free Guidance (CFG), requiring two forward passes per step, which doubles inference VRAM activations [acestep/gpu_config.py:173-181]().
- **XL models** require significantly more VRAM (≥12GB with offload, ≥20GB recommended) [docs/en/GPU_COMPATIBILITY.md:18]().

**Sources:** [acestep/gpu_config.py:146-157](), [acestep/gpu_config.py:173-181](), [docs/en/GPU_COMPATIBILITY.md:7-18]()

---

## LM Model Sizes

The 5Hz Language Model acts as a planner, generating metadata and audio codes. Three sizes are available to fit different memory budgets:

| Model | Parameters | Weights (bf16) | KV Cache (2k ctx) | Capabilities |
|-------|------------|----------------|-------------------|--------------|
| `acestep-5Hz-lm-0.6B` | 0.6B | 1.2 GB | 0.3 GB | Basic Reasoning |
| `acestep-5Hz-lm-1.7B` | 1.7B | 3.4 GB | 0.5 GB | Advanced CoT |
| `acestep-5Hz-lm-4B` | 4B | 8.0 GB | 0.8 GB | Best Composition |

**Sources:** [acestep/gpu_config.py:159-164](), [docs/en/GPU_COMPATIBILITY.md:7-16]()

---

## GPU Tier System & Automatic Selection

ACE-Step uses a tier-based system to automatically configure models based on detected VRAM.

### Natural Language Space to Code Entity Space: VRAM Detection
The following diagram bridges the physical hardware detection to the internal configuration classes used in `acestep/gpu_config.py`.

```mermaid
graph TB
    subgraph "Hardware Detection (Natural Language Space)"
        PhysGPU["Physical GPU Memory"]
        UserEnv["User Environment Vars"]
    end

    subgraph "Code Entity Space (acestep/gpu_config.py)"
        Detect["get_gpu_memory_gb()"]
        Tier["get_gpu_tier()"]
        Config["GPUConfig Class"]
        
        MAX_CUDA["MAX_CUDA_VRAM"]
        MAX_MPS["MAX_MPS_VRAM"]
    end

    PhysGPU --> Detect
    UserEnv --> MAX_CUDA
    UserEnv --> MAX_MPS
    MAX_CUDA -.-> Detect
    MAX_MPS -.-> Detect
    
    Detect --> Tier
    Tier --> Config
    
    Config -->|Attributes| LMR["recommended_lm_model"]
    Config -->|Attributes| OFF["offload_to_cpu_default"]
    Config -->|Attributes| QNT["quantization_default"]
```
**Sources:** [acestep/gpu_config.py:24-27](), [acestep/gpu_config.py:689-723]()

### Tier-Based Defaults

| VRAM | Tier | Recommended LM | Recommended DiT | Offload | Quantization |
|------|------|----------------|-----------------|---------|--------------|
| ≤4GB | 1 | None | Standard Turbo | CPU+DiT | ✅ INT8 |
| 8-12GB | 4 | 0.6B | Standard Turbo | CPU+DiT | ✅ INT8 |
| 12-16GB| 5 | 1.7B | Standard Turbo | CPU | ✅ INT8 |
| 16-20GB| 6a | 1.7B | Standard Turbo | CPU | ✅ INT8 |
| 20-24GB| 6b | 1.7B | XL Turbo | None | ❌ No |
| ≥24GB | Unlimited | 4B | XL Turbo | None | ❌ No |

**Sources:** [acestep/gpu_config.py:258-420](), [docs/en/GPU_COMPATIBILITY.md:7-16]()

---

## Backend Selection Logic

The LM inference backend determines how the 5Hz Language Model executes.

```mermaid
graph TB
    subgraph "Hardware Platform"
        NV["NVIDIA GPU"]
        AMD["AMD GPU"]
        Apple["Apple Silicon"]
    end

    subgraph "Inference Backend (Code Entity Space)"
        VLLM["nano-vllm Backend"]
        PT["PyTorch Backend"]
        MLX["MLX Backend"]
    end

    subgraph "Selection Logic (gpu_config.py)"
        Resolve["resolve_lm_backend()"]
        Legacy["is_legacy_cuda_gpu()"]
    end

    NV --> Resolve
    AMD --> Resolve
    Apple --> Resolve
    
    Resolve -->|sm_70+| VLLM
    Resolve -->|Pre-Volta| Legacy
    Legacy --> PT
    Resolve -->|ROCm| PT
    Resolve -->|macOS| MLX
```

**Backend Characteristics:**
- **vllm**: Fastest for NVIDIA (sm_70+). Requires Volta architecture or newer [acestep/gpu_config.py:136-140]().
- **pt**: Universal fallback for ROCm, Intel XPU, and legacy NVIDIA (compute capability < 7.0) [acestep/gpu_config.py:136-140](), [docs/en/GPU_COMPATIBILITY.md:51-55]().
- **mlx**: Native acceleration for Apple Silicon [acestep/gpu_config.py:44-50]().

**Sources:** [acestep/gpu_config.py:44-50](), [acestep/gpu_config.py:136-140](), [acestep/gpu_config.py:756-780](), [docs/en/GPU_COMPATIBILITY.md:51-55]()

---

## Manual Overrides

You can override automatic selection via CLI or environment variables.

### CLI Examples
```bash
# Use XL Turbo model with 1.7B LM
uv run acestep --config_path acestep-v15-xl-turbo --lm_model_path acestep-5Hz-lm-1.7B

# Force PyTorch backend on NVIDIA
uv run acestep --backend pt
```

### Environment Variables
- `ACESTEP_LM_BACKEND`: Manually set the LM backend to `vllm`, `pt`, or `mlx` [acestep/gpu_config.py:41]().
- `ACESTEP_SAVE_MEMORY`: Force aggressive offloading [acestep/gpu_config.py:27]().
- `MAX_CUDA_VRAM`: Simulate a specific GPU memory size for testing [acestep/gpu_config.py:24]().

**Sources:** [acestep/gpu_config.py:24-41](), [acestep/ui/gradio/interfaces/generation_service_config_rows.py:176-182]()

---

## Memory Management in Code

The system dynamically adjusts behavior based on real-time VRAM availability.

### Dynamic Batch Reduction
The `MemoryUtilsMixin._vram_guard_reduce_batch` method monitors free memory and reduces requested batch sizes if the GPU is nearly full [acestep/core/generation/handler/memory_utils.py:138-144](). It calculates `per_sample_gb` based on duration and model type (XL models use ~70% more activations) [acestep/core/generation/handler/memory_utils.py:169-177]().

### VAE Tiling
For high-resolution audio, the VAE decoder uses `_get_auto_decode_chunk_size` to determine if it should process audio in tiles (chunks) to prevent OOM [acestep/core/generation/handler/memory_utils.py:81-92](). On CUDA devices, this ranges from 128 to 512 samples depending on effective free VRAM [acestep/core/generation/handler/memory_utils.py:103-116]().

**Sources:** [acestep/core/generation/handler/memory_utils.py:81-116](), [acestep/core/generation/handler/memory_utils.py:138-190]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [acestep/acestep_v15_pipeline.py](acestep/acestep_v15_pipeline.py)
- [acestep/api_server.py](acestep/api_server.py)
- [acestep/core/generation/handler/__init__.py](acestep/core/generation/handler/__init__.py)
- [acestep/core/generation/handler/generate_music.py](acestep/core/generation/handler/generate_music.py)
- [acestep/core/generation/handler/generate_music_execute.py](acestep/core/generation/handler/generate_music_execute.py)
- [acestep/core/generation/handler/generate_music_execute_test.py](acestep/core/generation/handler/generate_music_execute_test.py)
- [acestep/core/generation/handler/generate_music_request.py](acestep/core/generation/handler/generate_music_request.py)
- [acestep/core/generation/handler/generate_music_request_test.py](acestep/core/generation/handler/generate_music_request_test.py)
- [acestep/core/generation/handler/service_generate.py](acestep/core/generation/handler/service_generate.py)
- [acestep/core/generation/handler/service_generate_execute.py](acestep/core/generation/handler/service_generate_execute.py)
- [acestep/core/generation/handler/training_preset.py](acestep/core/generation/handler/training_preset.py)
- [acestep/core/generation/handler/training_preset_test.py](acestep/core/generation/handler/training_preset_test.py)
- [acestep/handler.py](acestep/handler.py)
- [acestep/inference.py](acestep/inference.py)
- [acestep/llm_backend_compat.py](acestep/llm_backend_compat.py)
- [acestep/llm_backend_compat_test.py](acestep/llm_backend_compat_test.py)
- [acestep/llm_inference.py](acestep/llm_inference.py)
- [acestep/llm_inference_cfg_fixes_test.py](acestep/llm_inference_cfg_fixes_test.py)
- [uv.lock](uv.lock)

</details>



This page provides an in-depth overview of the advanced features and internal mechanisms of ACE-Step 1.5. These topics cover sophisticated capabilities such as batch queue management, caching strategies, multi-model hosting, audio processing optimizations, constrained decoding with finite state machines, and runtime LoRA manipulation.

For detailed technical documentation on specific subsystems, refer to the child pages (sections [Batch Management & AutoGen](#8.1) through [MLX (Apple Silicon) Integration](#8.9)).

---

## System Architecture & Handlers

The advanced features in ACE-Step 1.5 are orchestrated by two primary handler classes that manage model operations and maintain internal state. These classes use a mixin-based architecture to separate concerns like memory management, audio I/O, and diffusion logic.

### Handler Class Relationships

```mermaid
graph TB
    subgraph "Logic Layer (acestep/handler.py)"
        AceStepHandler["AceStepHandler"]
    end
    
    subgraph "LM Layer (acestep/llm_inference.py)"
        LLMHandler["LLMHandler"]
    end

    subgraph "Core Mixins (acestep/core/generation/handler/)"
        InitServiceMixin["InitServiceMixin"]
        MemoryUtilsMixin["MemoryUtilsMixin"]
LoraManagerMixin["LoraManagerMixin"]
DiffusionMixin["DiffusionMixin"]
VaeDecodeMixin["VaeDecodeMixin"]
GenerateMusicMixin["GenerateMusicMixin"]
GenerateMusicRequestMixin["GenerateMusicRequestMixin"]
GenerateMusicExecuteMixin["GenerateMusicExecuteMixin"]
ServiceGenerateMixin["ServiceGenerateMixin"]
ServiceGenerateExecuteMixin["ServiceGenerateExecuteMixin"]
    end

    subgraph "External Backends"
        nano_vllm["nano-vllm"]
        MLX_Framework["MLX Framework"]
    end

    AceStepHandler -- "Inherits" --> InitServiceMixin
    AceStepHandler -- "Inherits" --> MemoryUtilsMixin
    AceStepHandler -- "Inherits" --> LoraManagerMixin
    AceStepHandler -- "Inherits" --> VaeDecodeMixin
    AceStepHandler -- "Inherits" --> DiffusionMixin
    AceStepHandler -- "Inherits" --> GenerateMusicMixin
    AceStepHandler -- "Inherits" --> GenerateMusicRequestMixin
    AceStepHandler -- "Inherits" --> GenerateMusicExecuteMixin
    AceStepHandler -- "Inherits" --> ServiceGenerateMixin
    AceStepHandler -- "Inherits" --> ServiceGenerateExecuteMixin
    
    LLMHandler -- "Uses" --> nano_vllm
    AceStepHandler -- "Uses" --> MLX_Framework
```

Sources: [acestep/handler.py:62-100](), [acestep/llm_inference.py:48-82](), [acestep/core/generation/handler/diffusion.py:9-16](), [acestep/core/generation/handler/__init__.py:41-79]()

---

## 8.1 Batch Management & AutoGen
The batch management system maintains a queue of generation results, enabling navigation, restoration, and automatic background generation. The `_JobStore` in the API server manages in-memory queues and task lifecycles, while the UI utilizes `GenerationWiringContext` for event flow. The `AceStepHandler` orchestrates the `service_generate` calls, which can be executed in a separate thread with a timeout to prevent UI freezes [acestep/core/generation/handler/generate_music_execute.py:73-157]().

For details, see [Batch Management & AutoGen](#8.1).

Sources: [acestep/api_server.py:37-37](), [acestep/api_server.py:188-199](), [acestep/api_server.py:109-114](), [acestep/core/generation/handler/generate_music_execute.py:73-157]()

## 8.2 Caching System
ACE-Step uses a caching system to store generation results and intermediate computations. The system tracks performance metrics in `progress_estimates.json` and utilizes a `LocalCache` implementation for persistent state. The `AceStepHandler` manages the loading and saving of these progress estimates [acestep/handler.py:141-149]().

For details, see [Caching System](#8.2).

Sources: [acestep/handler.py:141-149]()

## 8.3 Multi-Model Support
The system manages multiple checkpoints across Base, Turbo, and SFT variants. It supports hot-swapping between backends (e.g., `vllm`, `pt`, `mlx`) and handles different model sizes (0.6B, 1.5B) based on hardware availability. The `LLMHandler` is responsible for loading and unloading different LM backends [acestep/llm_inference.py:125-155](), while `AceStepHandler` manages the DiT and VAE models.

For details, see [Multi-Model Support](#8.3).

Sources: [acestep/llm_inference.py:61-64](), [acestep/llm_inference.py:125-155](), [acestep/acestep_v15_pipeline.py:167-182]()

## 8.4 Audio Processing Pipeline
The audio pipeline handles complex operations including tiled VAE encoding/decoding and post-processing. It integrates `DCWCorrector` for Differential Correction in the Wavelet domain (CVPR 2026) to address SNR-t bias during sampling. The `AudioSaver` utility [acestep/inference.py:30-30]() is used for saving processed audio.

### Audio Data Flow

```mermaid
graph LR
    subgraph "acestep/audio_utils.py"
        AudioSaver["AudioSaver"]
    end

    subgraph "acestep/core/generation/handler/"
        VaeEncodeChunksMixin["VaeEncodeChunksMixin"]
        VaeDecodeChunksMixin["VaeDecodeChunksMixin"]
    end

    subgraph "acestep/models/common/"
        DCWCorrector["DCWCorrector"]
    end

    Raw_Audio["Raw Audio"] --> VaeEncodeChunksMixin
    VaeEncodeChunksMixin --> DiT_Latents["DiT Latents"]
    DiT_Latents --> DCWCorrector
    DCWCorrector --> VaeDecodeChunksMixin
    VaeDecodeChunksMixin --> AudioSaver
    AudioSaver --> Final_Audio_File["Final Audio File"]
```

Sources: [acestep/handler.py:93-96](), [acestep/inference.py:30-30]()

## 8.5 Constrained Decoding & FSM
To ensure the Language Model produces valid musical metadata (BPM, Key, Time Signature), ACE-Step employs a `MetadataConstrainedLogitsProcessor` [acestep/llm_inference.py:26-26](). This prevents malformed outputs by restricting the token search space based on the expected metadata schema. The `LLMHandler` initializes and uses this processor [acestep/llm_inference.py:73-74]().

For details, see [Constrained Decoding & FSM](#8.5).

Sources: [acestep/llm_inference.py:26-26](), [acestep/llm_inference.py:73-74]()

## 8.6 LoRA Management
The `LoraManagerMixin` [acestep/handler.py:80-80]() provides runtime loading and merging of LoRA/LoKr adapters. It tracks active adapters in `_active_loras` and maintains a `_base_decoder` backup for memory-efficient swapping [acestep/handler.py:156-164](). This allows dynamic adjustment of model behavior without reloading the entire model.

For details, see [LoRA Management](#8.6).

Sources: [acestep/handler.py:80-80](), [acestep/handler.py:156-164]()

## 8.7 Device Management & CPU Offloading
ACE-Step features an adaptive device management system that detects VRAM tiers. It automatically enables CPU offloading (`offload_to_cpu`, `offload_dit_to_cpu`) for GPUs below the 20GB threshold (Tier 6/7) to prevent OOM errors [acestep/acestep_v15_pipeline.py:159-163](). The `AceStepHandler` tracks the offloading state [acestep/handler.py:134-137]() and `GenerateMusicMixin` performs VRAM pre-flight checks [acestep/core/generation/handler/generate_music.py:106-179]().

For details, see [Device Management & CPU Offloading](#8.7).

Sources: [acestep/handler.py:134-137](), [acestep/acestep_v15_pipeline.py:159-163](), [acestep/acestep_v15_pipeline.py:188-192](), [acestep/core/generation/handler/generate_music.py:106-179]()

## 8.8 Mixed Precision & Optimization
The system supports multiple optimization paths, including `torch.compile` and various quantization levels (`int8_weight_only`, `fp8_weight_only`, `w8a8_dynamic`) to balance inference speed and memory footprint. The `AceStepHandler` tracks the `compiled` state [acestep/handler.py:136-136]() and the `quantization` type [acestep/handler.py:152-154]().

For details, see [Mixed Precision & Optimization](#8.8).

Sources: [acestep/handler.py:136-136](), [acestep/handler.py:152-154]()

## 8.9 MLX (Apple Silicon) Integration
For macOS users, ACE-Step provides native Apple Silicon acceleration via the `mlx` backend. This includes specialized implementations like `mlx_generate_diffusion` and `_mlx_apg_forward` which leverage unified memory. The `AceStepHandler` includes specific mixins for MLX DiT and VAE initialization and decoding [acestep/handler.py:39-42](), and tracks the MLX state [acestep/handler.py:165-175]().

For details, see [MLX (Apple Silicon) Integration](#8.9).

Sources: [acestep/handler.py:39-42](), [acestep/handler.py:165-175]()

---

# Page: Batch Management & AutoGen

# Batch Management & AutoGen

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/core/generation/handler/conditioning_target_test.py](acestep/core/generation/handler/conditioning_target_test.py)
- [acestep/inference_repaint_cache_test.py](acestep/inference_repaint_cache_test.py)
- [acestep/ui/gradio/events/generation/mode_ui.py](acestep/ui/gradio/events/generation/mode_ui.py)
- [acestep/ui/gradio/events/generation/mode_ui_test.py](acestep/ui/gradio/events/generation/mode_ui_test.py)
- [acestep/ui/gradio/events/results/audio_transfer.py](acestep/ui/gradio/events/results/audio_transfer.py)
- [acestep/ui/gradio/events/results/audio_transfer_test.py](acestep/ui/gradio/events/results/audio_transfer_test.py)
- [acestep/ui/gradio/events/results/batch_management_background.py](acestep/ui/gradio/events/results/batch_management_background.py)
- [acestep/ui/gradio/events/results/batch_management_background_test.py](acestep/ui/gradio/events/results/batch_management_background_test.py)
- [acestep/ui/gradio/events/results/batch_management_helpers.py](acestep/ui/gradio/events/results/batch_management_helpers.py)
- [acestep/ui/gradio/events/results/batch_management_helpers_test.py](acestep/ui/gradio/events/results/batch_management_helpers_test.py)
- [acestep/ui/gradio/events/results/batch_management_test.py](acestep/ui/gradio/events/results/batch_management_test.py)
- [acestep/ui/gradio/events/results/batch_management_wrapper.py](acestep/ui/gradio/events/results/batch_management_wrapper.py)
- [acestep/ui/gradio/events/results/batch_queue.py](acestep/ui/gradio/events/results/batch_queue.py)
- [acestep/ui/gradio/events/results/batch_queue_test.py](acestep/ui/gradio/events/results/batch_queue_test.py)
- [acestep/ui/gradio/events/results/generation_progress.py](acestep/ui/gradio/events/results/generation_progress.py)
- [acestep/ui/gradio/events/results/generation_progress_repaint_cache_test.py](acestep/ui/gradio/events/results/generation_progress_repaint_cache_test.py)
- [acestep/ui/gradio/events/results/lrc_utils.py](acestep/ui/gradio/events/results/lrc_utils.py)
- [acestep/ui/gradio/events/results/session_artifacts.py](acestep/ui/gradio/events/results/session_artifacts.py)
- [acestep/ui/gradio/events/results/session_artifacts_test.py](acestep/ui/gradio/events/results/session_artifacts_test.py)
- [acestep/ui/gradio/events/results/session_artifacts_usage_test.py](acestep/ui/gradio/events/results/session_artifacts_usage_test.py)
- [acestep/ui/gradio/events/wiring/generation_batch_navigation_wiring.py](acestep/ui/gradio/events/wiring/generation_batch_navigation_wiring.py)
- [acestep/ui/gradio/events/wiring/generation_run_wiring.py](acestep/ui/gradio/events/wiring/generation_run_wiring.py)
- [acestep/ui/gradio/events/wiring/results_display_wiring.py](acestep/ui/gradio/events/wiring/results_display_wiring.py)

</details>



## Purpose and Scope

This document describes the batch management and AutoGen systems in ACE-Step 1.5, which provide **historical navigation**, **parameter preservation**, and **automatic background generation** of music batches. These systems enable users to explore multiple generations efficiently while maintaining complete reproducibility of results.

The batch management system serves three core purposes:

1.  **History Preservation**: Store complete generation state (audio, parameters, metadata, codes, scores, LRCs) for every batch.
2.  **Navigation**: Move between historical batches without re-generating.
3.  **AutoGen**: Automatically generate the next batch in the background while the user reviews current results.

**Sources:** [acestep/ui/gradio/events/results/batch_management_wrapper.py:25-68](), [acestep/ui/gradio/events/results/batch_queue.py:1-5]()

---

## Batch Queue Architecture

### Data Structure

The `batch_queue` is a Python dictionary that maps integer batch indices to complete generation state. Each batch entry is a dictionary containing:

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `status` | `str` | Batch state: `"completed"`, `"error"`. |
| `audio_paths` | `List[str]` | Paths to generated audio files. |
| `generation_info` | `str` | Formatted generation timing string. |
| `seeds` | `str` or `List` | Seed value(s) used for generation. |
| `codes` | `str` or `List` | Audio codes (single string or list for batch mode). |
| `scores` | `List[str]` | Multi-dimensional quality scores for each sample (8 slots). |
| `generation_params` | `Dict[str, Any]` | Complete dictionary of ALL generation parameters. |
| `lm_generated_metadata` | `Dict` | Metadata produced by the LLM (BPM, Key, etc.). |
| `extra_outputs` | `Dict[str, Any]` | Tensors or data needed for post-processing (e.g., LRC). |
| `timestamp` | `str` | ISO format creation time. |

**Sources:** [acestep/ui/gradio/events/results/batch_queue.py:14-82]()

### State & Data Flow (Code Entity Space)

The following diagram bridges high-level batch concepts with specific code entities in the `acestep` package, showing how the `batch_management_wrapper` orchestrates data movement between the inference engine and the queue.

**Title: Batch Management Data Flow**
```mermaid
graph TB
    subgraph "acestep.ui.gradio.events.results"
        WRAP["batch_management_wrapper.py<br/>generate_with_batch_management()"]
        QUEUE_MOD["batch_queue.py<br/>store_batch_in_queue()"]
        NAV_MOD["batch_queue.py<br/>restore_batch_parameters()"]
        BG_MOD["batch_management_background.py<br/>generate_next_batch_background()"]
        PROG["generation_progress.py<br/>generate_with_progress()"]
    end

    subgraph "Data Entities"
        BQ["batch_queue (Dict)"]
        PARAMS["generation_params (Dict)"]
        RES["final_result (Tuple)"]
    end

    WRAP -- "calls" --> PROG
    PROG -- "returns" --> RES
    WRAP -- "calls" --> QUEUE_MOD
    QUEUE_MOD -- "updates" --> BQ
    BG_MOD -- "reads" --> PARAMS
    BG_MOD -- "writes" --> BQ
    NAV_MOD -- "reads" --> BQ
    RES -- "parsed into" --> BQ
```
**Sources:** [acestep/ui/gradio/events/results/batch_management_wrapper.py:77-100](), [acestep/ui/gradio/events/results/batch_queue.py:14-28](), [acestep/ui/gradio/events/results/batch_management_background.py:20-31]()

---

## Navigation System

### Interactive State Control

Navigation buttons (`prev_batch_btn`, `next_batch_btn`) are controlled by the `update_navigation_buttons` function, which determines interactivity based on the current index relative to the total history size.

```python
def update_navigation_buttons(current_batch, total_batches):
    """Determine navigation button interactive states."""
    return current_batch > 0, current_batch < total_batches - 1
```

**Sources:** [acestep/ui/gradio/events/results/batch_queue.py:90-96]()

### Batch Navigation Wiring

The UI wiring for navigation involves mapping the stored `batch_queue` back to the 8 available audio slots and score displays in the Gradio interface. This is handled by `_build_navigation_outputs` which creates the contract for the 48+ Gradio outputs.

**Title: Navigation UI Mapping**
```mermaid
graph LR
    subgraph "batch_queue[index]"
        AP["audio_paths"]
        SC["scores"]
        CO["codes"]
    end

    subgraph "Gradio Results Section"
        A1["generated_audio_1"]
        A8["generated_audio_8"]
        S1["score_display_1"]
        C1["codes_display_1"]
    end

    AP -- "Index 0" --> A1
    AP -- "Index 7" --> A8
    SC -- "Index 0" --> S1
    CO -- "Index 0" --> C1
```
**Sources:** [acestep/ui/gradio/events/wiring/generation_batch_navigation_wiring.py:13-88]()

---

## Parameter Preservation & Restoration

### Parameter Capture

When a generation is completed, the system captures a snapshot of the UI state via `capture_current_params`. This snapshot is stored inside the `batch_queue` entry, allowing the user to return to exactly those settings later.

**Key Design Point:** In AutoGen flows, the `text2music_audio_code_string` is explicitly cleared in `capture_current_params` to ensure that background batches generate fresh content rather than repeating the same audio codes from the UI.

**Sources:** [acestep/ui/gradio/events/results/batch_queue.py:99-120](), [acestep/ui/gradio/events/results/batch_queue.py:137-137]()

### Parameter Restoration

The `restore_batch_parameters` function maps the stored dictionary back to a tuple of Gradio updates. This allows the "Restore Params" button to populate the generation tab with historical settings, including complex fields like `complete_track_classes` and `latent_rescale`.

**Sources:** [acestep/ui/gradio/events/results/batch_queue.py:184-186](), [acestep/ui/gradio/events/wiring/results_display_wiring.py:98-139]()

---

## AutoGen: Background Generation

### Overview

AutoGen is an orchestration system that triggers a new generation task immediately after the current one finishes, provided the `autogen_checkbox` is enabled. This generation happens in the background, populating the next slot in the `batch_queue`.

### Background Logic

The `generate_next_batch_background` function performs the following:
1.  **Index Calculation**: Determines `next_batch_idx = current_batch_index + 1`.
2.  **Deduplication**: If the next index is already "completed" in the queue, it simply updates the UI state [acestep/ui/gradio/events/results/batch_management_background.py:37-43]().
3.  **Background Inference**: Calls `generate_with_progress` (the same core engine used by the UI) but runs it to completion before storing results [acestep/ui/gradio/events/results/batch_management_background.py:62-130]().
4.  **Memory Management**: Triggers `gc.collect()` and accelerator cache clearing (CUDA/MPS) before starting to maximize available VRAM [acestep/ui/gradio/events/results/batch_management_background.py:54-60]().

**Sources:** [acestep/ui/gradio/events/results/batch_management_background.py:20-60](), [acestep/ui/gradio/events/results/batch_management_background.py:132-155]()

---

## Memory Management & VRAM Optimization

To prevent unbounded memory growth during long sessions with many batches, the system implements an aggressive cleanup strategy in `store_batch_in_queue`:

1.  **CPU Offloading**: When storing `batch_index`, the system checks `batch_index - 1`. If it contains large tensors in `extra_outputs` (like latents), they are moved from GPU to CPU to free VRAM [acestep/ui/gradio/events/results/batch_queue.py:49-56]().
2.  **Tensor Deletion**: For batches older than `batch_index - 1`, tensors are deleted entirely from `extra_outputs` to prevent unbounded RAM accumulation [acestep/ui/gradio/events/results/batch_queue.py:61-66]().
3.  **Metadata Preservation**: Non-tensor metadata (timing, parameters, scores) is preserved so that batch navigation and history remain functional without the heavy memory footprint of raw model outputs.

**Sources:** [acestep/ui/gradio/events/results/batch_queue.py:49-67]()

---

## UI Mode Synchronization

The batch management system interacts closely with the UI mode logic. When switching modes (e.g., from "Remix" to "Custom"), the system must clear stale state to prevent "noise" or invalid parameters from leaking into the next generation batch.

### State Clearing Rules
The `compute_mode_ui_updates` function ensures:
*   **Audio Codes**: Cleared when entering a mode that doesn't use them (e.g., Remix) to prevent stale codes from corrupting generation [acestep/ui/gradio/events/generation/mode_ui.py:124-130]().
*   **Source Audio**: Cleared when entering "Custom" or "Simple" modes to prevent accidental use of old reference audio [acestep/ui/gradio/events/generation/mode_ui.py:134-137]().
*   **Task Type**: Correctly updated (e.g., to `cover` or `text2music`) so the backend receives the proper instructions [acestep/ui/gradio/events/generation/mode_ui.py:153-153]().

**Sources:** [acestep/ui/gradio/events/generation/mode_ui.py:16-153](), [acestep/ui/gradio/events/generation/mode_ui_test.py:46-116]()

---

# Page: Caching System

# Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/local_cache.py](acestep/local_cache.py)
- [acestep/local_cache_thread_safety_test.py](acestep/local_cache_thread_safety_test.py)
- [acestep/ui/gradio/__init__.py](acestep/ui/gradio/__init__.py)
- [acestep/ui/gradio/api/__init__.py](acestep/ui/gradio/api/__init__.py)
- [acestep/ui/gradio/api/api_routes_thread_safety_test.py](acestep/ui/gradio/api/api_routes_thread_safety_test.py)
- [acestep/ui/gradio/i18n/__init__.py](acestep/ui/gradio/i18n/__init__.py)
- [acestep/ui/gradio/i18n/i18n.py](acestep/ui/gradio/i18n/i18n.py)
- [acestep/ui/gradio/i18n/i18n_thread_safety_test.py](acestep/ui/gradio/i18n/i18n_thread_safety_test.py)

</details>





## Purpose and Scope

The caching system provides persistent storage for job results, internationalization (i18n) state, and other temporary data in ACE-Step 1.5. It primarily uses `diskcache` as the backend storage engine to provide a Redis-compatible API through the `LocalCache` wrapper class. Additionally, it handles thread-safe internationalization context for concurrent requests.

This page covers the cache implementation, storage formats, integration points in the API and UI, and the thread-safety mechanisms used to isolate request state.

---

## Architecture Overview

The caching system consists of three main components: the `LocalCache` singleton for general data persistence, the `I18n` handler for localized UI strings, and specialized API result caches.

### System Components Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        API_SERVER["api_server.py<br/>_update_local_cache()"]
        I18N_UI["i18n.py<br/>t() / set_language_context()"]
        GRADIO_API["api_routes.py<br/>store_result() / get_result()"]
    end
    
    subgraph "Abstraction Layer"
        LOCAL_CACHE["LocalCache (Singleton)<br/>local_cache.py"]
        I18N_INSTANCE["I18n (Singleton)<br/>i18n.py"]
        API_CACHE_WRAP["Gradio Result Cache<br/>api_routes.py"]
    end
    
    subgraph "Persistence Backend"
        DISKCACHE["diskcache.Cache<br/>SQLite + Blobs"]
        JSON_FILES["Translation Files<br/>en.json, zh.json, etc."]
        MEM_DICT["In-memory Dict<br/>(Fallback)"]
    end
    
    API_SERVER --> LOCAL_CACHE
    I18N_UI --> I18N_INSTANCE
    GRADIO_API --> API_CACHE_WRAP
    
    LOCAL_CACHE --> DISKCACHE
    I18N_INSTANCE --> JSON_FILES
    API_CACHE_WRAP --> DISKCACHE
    API_CACHE_WRAP -.fallback.-> MEM_DICT
```

**Diagram: Caching and State Management Architecture**

Sources: [acestep/local_cache.py:1-132](), [acestep/ui/gradio/i18n/i18n.py:21-143](), [acestep/ui/gradio/api/api_routes.py:6-14]()

---

## LocalCache Implementation

The `LocalCache` class provides a Redis-compatible API wrapper around `diskcache`. It implements the singleton pattern with double-checked locking to ensure a single, thread-safe cache instance.

### Key Implementation Details

| Feature | Implementation Detail | Source |
| :--- | :--- | :--- |
| **Singleton Pattern** | Uses `__new__` with a class-level `_lock` for thread safety. | [acestep/local_cache.py:25-36]() |
| **Backend** | `diskcache.Cache` initialized in `.cache/local_redis`. | [acestep/local_cache.py:46-54]() |
| **Serialization** | Automatically `json.dumps` dicts and lists before storage. | [acestep/local_cache.py:69-71]() |
| **Key Methods** | `set()`, `get()`, `delete()`, `exists()`, `keys()`, `expire()`, `ttl()`. | [acestep/local_cache.py:57-113]() |

### LocalCache Method Support

| Method | Description | Compatibility Note |
| :--- | :--- | :--- |
| `set(name, value, ex)` | Stores value with optional TTL (seconds). | Full compatibility. |
| `keys(pattern)` | Lists keys matching a pattern. | Only supports prefix and `*` matching. |
| `ttl(name)` | Returns remaining time to live. | Returns -1 if exists (unknown TTL), -2 if missing. |

Sources: [acestep/local_cache.py:19-132](), [acestep/local_cache_thread_safety_test.py:9-14]()

---

## Internationalization (i18n) Caching

The `I18n` system manages localized strings across the Gradio UI. It uses a combination of a global singleton for translation data and `contextvars` for thread-safe request isolation.

### i18n Data Flow

```mermaid
graph LR
    subgraph "Code Entity Space"
        T_FUNC["t(key) function"]
        I18N_CLASS["I18n class"]
        CTX_VAR["_current_language_var<br/>(ContextVar)"]
        TRANS_MAP["self.translations<br/>(Dict)"]
    end

    subgraph "Logic Flow"
        REQ["Incoming Request"] --> SET_CTX["set_language_context(lang)"]
        SET_CTX --> CTX_VAR
        T_FUNC --> CHECK_CTX{ContextVar set?}
        CHECK_CTX -- Yes --> USE_CTX["Use ContextVar lang"]
        CHECK_CTX -- No --> USE_DEF["Use instance default"]
        USE_CTX --> LOOKUP["Lookup in TRANS_MAP"]
        USE_DEF --> LOOKUP
        LOOKUP --> FALLBACK{Found?}
        FALLBACK -- No --> EN["Fallback to 'en'"]
    end
```

**Diagram: i18n Translation and Context Flow**

### Thread Safety Mechanisms

The system ensures that concurrent UI requests do not leak language settings between users:

1.  **ContextVar Isolation**: The `_current_language_var` stores the language code for the current execution context (thread/async task) [acestep/ui/gradio/i18n/i18n.py:16-18]().
2.  **Locking**: A module-level `_i18n_lock` protects the initialization of the `_i18n_instance` singleton [acestep/ui/gradio/i18n/i18n.py:147-166]().
3.  **Fallback Logic**: The `t()` function first checks the `ContextVar`, then the instance-level default, and finally falls back to English if the key is missing [acestep/ui/gradio/i18n/i18n.py:74-94]().

Sources: [acestep/ui/gradio/i18n/i18n.py:1-201](), [acestep/ui/gradio/i18n/i18n_thread_safety_test.py:19-142]()

---

## API Result Caching

The `api_routes` module implements a specialized cache for storing task results. This allows clients to query the status of asynchronous generation tasks.

### Cache Configuration and Fallback

The system attempts to use `diskcache` for persistence but provides a thread-safe dictionary fallback if the library is missing.

| Entity | Role | Source |
| :--- | :--- | :--- |
| `_result_cache` | The actual storage object (either `diskcache.Cache` or `dict`). | [acestep/ui/gradio/api/api_routes.py:13-14]() |
| `_result_cache_lock` | A `threading.Lock` used to synchronize access to the fallback dictionary. | [acestep/ui/gradio/api/api_routes_thread_safety_test.py:8]() |
| `store_result()` | Function to persist a task result with a 7-day TTL. | [acestep/ui/gradio/api/api_routes.py:11-12]() |
| `get_result()` | Function to retrieve a result by `task_id`. | [acestep/ui/gradio/api/api_routes.py:11-12]() |

### API Key Synchronization

The system also caches the active API key in a synchronized global variable:
- `set_api_key(key)`: Updates the global key under `_api_key_lock` [acestep/ui/gradio/api/api_routes.py:7-10]().
- `_get_api_key()`: Retrieves the key safely for request validation [acestep/ui/gradio/api/api_routes.py:10]().

Sources: [acestep/ui/gradio/api/api_routes.py:6-14](), [acestep/ui/gradio/api/api_routes_thread_safety_test.py:17-66]()

---

## Cache Usage Patterns

### Pattern 1: Singleton Initialization
To ensure consistent access to the cache across different modules, the singleton pattern is enforced via `get_local_cache`.

```python
# Correct way to access the local cache
from acestep.local_cache import get_local_cache
cache = get_local_cache() 
```
Sources: [acestep/local_cache.py:120-132]()

### Pattern 2: Localized Scoping
When handling a web request, the language context should be scoped to that specific execution context using `ContextVar`.

```python
# In a Gradio event handler or API route
from acestep.ui.gradio.i18n import set_language_context, reset_language_context, t

token = set_language_context("zh")
try:
    # All t() calls in this block (and sub-calls) will use Chinese
    title = t("app.title") 
finally:
    reset_language_context(token)
```
Sources: [acestep/ui/gradio/i18n/i18n.py:173-196]()

---

## Performance and Persistence

- **TTL Management**: Results are typically stored with a 7-day expiration (`RESULT_EXPIRE_SECONDS = 604800`) to prevent disk bloat [acestep/ui/gradio/api/api_routes.py:13-14]().
- **Disk Format**: `diskcache` uses SQLite for metadata indexing, providing O(1) lookups for keys even with thousands of cached items [acestep/local_cache.py:1-5]().
- **Memory Efficiency**: Large audio metadata or job records are serialized and stored on disk, keeping the application's memory footprint stable during high-concurrency generation tasks.

Sources: [acestep/local_cache.py:1-132](), [acestep/ui/gradio/api/api_routes.py:1-14]()

---

# Page: Multi-Model Support

# Multi-Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/api/http/model_init_service.py](acestep/api/http/model_init_service.py)
- [acestep/api/http/model_init_service_test.py](acestep/api/http/model_init_service_test.py)
- [acestep/api/http/model_service_routes.py](acestep/api/http/model_service_routes.py)
- [acestep/api/http/model_service_routes_http_test.py](acestep/api/http/model_service_routes_http_test.py)
- [acestep/api/http/model_service_routes_test.py](acestep/api/http/model_service_routes_test.py)
- [acestep/api/http/reinitialize_route.py](acestep/api/http/reinitialize_route.py)
- [acestep/api/http/reinitialize_route_http_test.py](acestep/api/http/reinitialize_route_http_test.py)
- [acestep/api/http/reinitialize_route_test.py](acestep/api/http/reinitialize_route_test.py)
- [acestep/api/job_llm_preparation.py](acestep/api/job_llm_preparation.py)
- [acestep/api/job_llm_preparation_test.py](acestep/api/job_llm_preparation_test.py)
- [acestep/api/job_model_selection.py](acestep/api/job_model_selection.py)
- [acestep/api/job_model_selection_test.py](acestep/api/job_model_selection_test.py)
- [acestep/api/job_result_payload_test.py](acestep/api/job_result_payload_test.py)
- [acestep/api/job_runtime_state.py](acestep/api/job_runtime_state.py)
- [acestep/api/job_runtime_state_test.py](acestep/api/job_runtime_state_test.py)
- [acestep/api/lifespan_runtime.py](acestep/api/lifespan_runtime.py)
- [acestep/api/startup_model_init.py](acestep/api/startup_model_init.py)
- [acestep/api/startup_model_init_test.py](acestep/api/startup_model_init_test.py)
- [acestep/audio_utils.py](acestep/audio_utils.py)
- [acestep/audio_utils_test.py](acestep/audio_utils_test.py)
- [acestep/core/generation/handler/init_service_downloads.py](acestep/core/generation/handler/init_service_downloads.py)
- [acestep/core/generation/handler/init_service_loader_components.py](acestep/core/generation/handler/init_service_loader_components.py)
- [acestep/model_downloader.py](acestep/model_downloader.py)
- [acestep/model_downloader_test.py](acestep/model_downloader_test.py)
- [acestep/ui/gradio/interfaces/generation_service_config.py](acestep/ui/gradio/interfaces/generation_service_config.py)
- [acestep/ui/gradio/interfaces/generation_service_config_rows.py](acestep/ui/gradio/interfaces/generation_service_config_rows.py)
- [docs/en/ALT_VAE.md](docs/en/ALT_VAE.md)

</details>



## Purpose and Scope

This page documents the system's capability to manage multiple model checkpoints, including runtime selection and hot-swapping. While the REST API server ([acestep/api_server.py]()) supports hosting multiple DiT (Diffusion Transformer) model instances simultaneously, the core `AceStepHandler` architecture provides a robust `initialize_service` mechanism that allows for re-initializing components without restarting the process.

This functionality enables users to switch between different model variants (e.g., `turbo`, `sft`, `base`) and manage hardware-specific optimizations like quantization and CPU offloading dynamically.

---

## Model Discovery and Management

The system identifies available models by scanning the `checkpoints` directory. The location of this directory is resolved with a specific priority logic to support various deployment environments.

### Checkpoint Resolution Logic

The `InitServiceCatalogMixin` handles the discovery of models. The path is determined as follows:
1.  **Environment Variable**: `ACESTEP_CHECKPOINTS_DIR` takes highest precedence. [acestep/model_downloader.py:319-322]()
2.  **Project Root**: Falls back to `checkpoints/` under the project root. [acestep/model_downloader.py:323-324]()

### Model Variant Identification
The system identifies ACE-Step 1.5 models by scanning for directories with specific naming conventions.

| Method | Description |
|:---|:---|
| `get_available_checkpoints()` | Returns the base directory where checkpoints are stored. [acestep/model_downloader.py:330-335]() |
| `get_available_acestep_v15_models()` | Scans the checkpoint directory for folders starting with `acestep-v15-`. [acestep/model_downloader.py:337-349]() |

**Sources:** [acestep/model_downloader.py:319-349]()

---

## Service Initialization and Hot-Swapping

The `initialize_service` method in `InitServiceOrchestratorMixin` is the primary entrypoint for loading or switching models. Unlike typical static loaders, this method intentionally supports repeated calls to reinitialize components with new settings. [acestep/core/generation/handler/init_service_orchestrator.py:63-65]()

### Initialization Flow

```mermaid
graph TD
    START["InitServiceOrchestratorMixin.initialize_service()"] --> RESOLVE["_resolve_initialize_device()<br/>(cuda, mps, xpu, cpu)"]
    RESOLVE --> DTYPE["Determine DType<br/>(bf16/fp16/fp32)"]
    DTYPE --> DOWNLOAD["_ensure_models_present()<br/>(Check/Download)"]
    DOWNLOAD --> SYNC["_sync_model_code_if_needed()"]
    SYNC --> LOAD_DIT["_load_main_model_from_checkpoint()"]
    LOAD_DIT --> QUANT["_apply_dit_quantization()<br/>(torchao)"]
    QUANT --> LOAD_VAE["_load_vae_model()"]
    LOAD_VAE --> LOAD_TEXT["_load_text_encoder_and_tokenizer()"]
    LOAD_TEXT --> MLX["_initialize_mlx_backends()<br/>(Apple Silicon)"]
    MLX --> END["Update last_init_params"]
```
Title: Model Initialization Flow
Sources: [acestep/core/generation/handler/init_service_orchestrator.py:48-185]()

### Runtime Reconfiguration
When `initialize_service` is called, it clears existing GPU memory to prevent OOM (Out of Memory) errors during the swap. If a model is already loaded on a CUDA device, it is deleted and the cache is synchronized before the new load begins. [acestep/core/generation/handler/init_service_loader.py:130-142]()

---

## Multi-Model Support in REST API

The API server ([acestep/api_server.py]()) manages multiple `AceStepHandler` instances. This allows the server to handle requests for different model checkpoints (e.g., `turbo` vs `sft`) by routing them to the appropriate handler instance.

### Multi-Handler Architecture

```mermaid
graph TB
    subgraph "FastAPI Entry"
        REQ["POST /release_task<br/>model: 'acestep-v15-sft'"]
    end
    
    subgraph "API Selection Logic"
        SELECT["select_generation_handler()"]
    end
    
    subgraph "Handler Registry"
        H1["handler<br/>(Primary)"]
        H2["handler2<br/>(Secondary)"]
        H3["handler3<br/>(Tertiary)"]
    end
    
    subgraph "Resource Handlers"
        LLM["LLMHandler<br/>(Shared LM instance)"]
    end
    
    REQ --> SELECT
    SELECT -->|Route by model name| H2
    H2 --> GENERATE["AceStepHandler.generate_music()"]
    GENERATE --> LLM
```
Title: REST API Multi-Handler Architecture
Sources: [acestep/api/http/model_service_routes.py:67-73](), [acestep/api/http/model_init_service.py:27-52]()

The `initialize_models_for_request` function [acestep/api/http/model_init_service.py:55-165]() is responsible for initializing DiT and optional LM models based on the request. It supports multiple handler slots (1, 2, or 3) which correspond to `app_state.handler`, `app_state.handler2`, and `app_state.handler3` respectively. If a requested slot's handler was not constructed at startup (i.e., the corresponding environment variable like `ACESTEP_CONFIG_PATH2` was not set), a `RuntimeError` is raised. [acestep/api/http/model_init_service.py:38-43]()

The `_collect_model_inventory` function [acestep/api/http/model_service_routes.py:53-125]() gathers information about available and loaded DiT and LM models, including their names, load status, and supported task types. This inventory is exposed via the `/v1/models` and `/v1/model_inventory` API endpoints. [acestep/api/http/model_service_routes.py:180-186]()

### Gradio UI Integration
The Gradio UI provides controls for selecting and refreshing checkpoints. The `build_checkpoint_controls` function [acestep/ui/gradio/interfaces/generation_service_config_rows.py:71-98]() creates a dropdown for checkpoint selection and a refresh button. Similarly, `build_model_device_controls` [acestep/ui/gradio/interfaces/generation_service_config_rows.py:101-173]() allows selection of the DiT model and VAE variant.

**Sources:**
[acestep/api/http/model_service_routes.py:53-125]()
[acestep/api/http/model_init_service.py:27-165]()
[acestep/ui/gradio/interfaces/generation_service_config_rows.py:71-173]()
[acestep/api/job_runtime_state.py:12-71]()
[acestep/api/job_runtime_state_test.py:28-145]()

---

## Hardware-Specific Initializations

The system adapts its loading strategy based on the detected hardware platform and GPU capabilities.

### ROCm (AMD) Support
On ROCm devices, the system defaults to `float32` for model weights to avoid segfaults on specific hardware (like Strix Halo iGPUs), unless overridden by the `ACESTEP_ROCM_DTYPE` environment variable. [acestep/core/generation/handler/init_service_orchestrator.py:25-42]()

### Apple Silicon (MLX)
For macOS, the system attempts to initialize native MLX backends for both the DiT (`mlx_decoder`) and VAE (`mlx_vae`) to leverage Unified Memory efficiently. [acestep/core/generation/handler/init_service_orchestrator.py:174-178](), [acestep/handler.py:165-175]()

### Pre-Ampere CUDA
On older NVIDIA GPUs (Compute Capability < 8.0), the system automatically:
- Switches from `bfloat16` to `float16`. [acestep/core/generation/handler/init_service_orchestrator.py:93-98]()
- Uses `eager` attention instead of SDPA/FlashAttention to avoid numerical stability issues (NaN/Inf) in `float16` softmax. [acestep/core/generation/handler/init_service_loader.py:146-155]()

### Quantization Support
The system supports `torchao` quantization for the DiT linear layers. Supported modes include `int8_weight_only`, `fp8_weight_only`, and `w8a8_dynamic`. [acestep/core/generation/handler/init_service_loader.py:78-91]()

### VAE Variant Selection
The system supports switching between different VAE (Variational Autoencoder) variants, such as `official` and `scragvae`. These variants are registered in `VAE_REGISTRY` [acestep/model_downloader.py:352-355]() and can be selected via the Gradio UI, environment variables (`ACESTEP_VAE_CHECKPOINT`), or the Python API. The `_load_vae_model` method [acestep/core/generation/handler/init_service_loader_components.py:20-66]() resolves the VAE path and loads the model.

**Sources:**
[acestep/core/generation/handler/init_service_orchestrator.py:84-102]()
[acestep/core/generation/handler/init_service_loader.py:92-113]()
[acestep/model_downloader.py:352-355]()
[acestep/core/generation/handler/init_service_loader_components.py:20-66]()
[docs/en/ALT_VAE.md:25-71]()

---

# Page: Audio Processing Pipeline

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/audio_utils.py](acestep/audio_utils.py)
- [acestep/audio_utils_test.py](acestep/audio_utils_test.py)
- [acestep/core/generation/handler/audio_codes.py](acestep/core/generation/handler/audio_codes.py)
- [acestep/core/generation/handler/cover_noise_strength_forwarding_test.py](acestep/core/generation/handler/cover_noise_strength_forwarding_test.py)
- [acestep/core/generation/handler/init_service_downloads.py](acestep/core/generation/handler/init_service_downloads.py)
- [acestep/core/generation/handler/init_service_loader_components.py](acestep/core/generation/handler/init_service_loader_components.py)
- [acestep/core/generation/handler/io_audio.py](acestep/core/generation/handler/io_audio.py)
- [acestep/core/generation/handler/io_audio_test.py](acestep/core/generation/handler/io_audio_test.py)
- [acestep/core/generation/handler/metadata_utils.py](acestep/core/generation/handler/metadata_utils.py)
- [acestep/core/generation/handler/padding_utils.py](acestep/core/generation/handler/padding_utils.py)
- [acestep/core/generation/handler/prompt_utils.py](acestep/core/generation/handler/prompt_utils.py)
- [acestep/core/generation/handler/reference_audio_validation_test.py](acestep/core/generation/handler/reference_audio_validation_test.py)
- [acestep/model_downloader.py](acestep/model_downloader.py)
- [acestep/model_downloader_test.py](acestep/model_downloader_test.py)
- [acestep/ui/gradio/interfaces/generation_service_config.py](acestep/ui/gradio/interfaces/generation_service_config.py)
- [acestep/ui/gradio/interfaces/generation_service_config_rows.py](acestep/ui/gradio/interfaces/generation_service_config_rows.py)
- [docs/en/ALT_VAE.md](docs/en/ALT_VAE.md)

</details>





## Purpose and Scope

This page documents the audio processing pipeline that transforms DiT-generated latents into final audio files. The pipeline handles VAE decoding, post-processing effects (normalization, fades, latent transformations), repaint splicing, and multi-format audio saving. It also details the robust audio I/O mechanisms used to ingest reference and source audio.

For information about the overall generation flow and DiT synthesis, see **Generation Pipeline (3.4)**. For batch management and result handling in the UI, see **Results Management & Batch Navigation (4.1.3)**.

---

## Pipeline Overview

The audio processing pipeline executes after DiT diffusion generates latent representations. It consists of five major phases:

Title: Audio Processing Flow
```mermaid
graph LR
    DiT["DiT Latents<br/>[batch, 64, frames]<br/>25 Hz rate"]
    Transform["Latent Transform<br/>shift + rescale"]
    VAE["VAE Decoder<br/>Chunked processing"]
    Waveform["Audio Waveform<br/>[channels, samples]<br/>48 kHz stereo"]
    Splice["Repaint Splice<br/>(if repaint task)"]
    Normalize["Loudness Normalize<br/>Peak normalization"]
    Fade["Fade In/Out<br/>Linear ramps"]
    Save["AudioSaver<br/>Multi-format save"]
    Output["Output Files<br/>FLAC/WAV/MP3/etc"]
    
    DiT --> Transform
    Transform --> VAE
    VAE --> Waveform
    Waveform --> Splice
    Splice --> Normalize
    Normalize --> Fade
    Fade --> Save
    Save --> Output
```

**Sources:** [acestep/inference.py:590-761](), [acestep/audio_utils.py:113-258]()

---

## VAE Decoding Phase

### Chunked Decoding for Memory Efficiency

VAE decoding processes latents in chunks to prevent out-of-memory errors on low-VRAM systems. The `VaeDecodeChunksMixin` splits the latent sequence into smaller temporal segments, decodes each independently, and concatenates the results.

Title: Chunked Decoding Implementation
```mermaid
graph TB
    subgraph "VaeDecodeChunksMixin"
        Input["Latents<br/>[batch, 64, T_frames]"]
        ChunkCalc["chunk_size_calculator<br/>VRAM-based sizing"]
        Split["Split into chunks<br/>by time dimension"]
        Loop["For each chunk"]
        Decode["vae.decode<br/>[batch, 64, chunk_T]"]
        Concat["Concatenate waveforms<br/>torch.cat(dim=-1)"]
        Output["Full Waveform<br/>[batch, 2, samples]"]
    end
    
    Input --> ChunkCalc
    ChunkCalc --> Split
    Split --> Loop
    Loop --> Decode
    Decode --> Concat
    Concat --> Output
```

**Key Implementation Details:**

| Component | File Reference | Description |
|-----------|---------------|-------------|
| `VaeDecodeChunksMixin.vae_decode_chunks` | [acestep/core/generation/handler/vae_decode_chunks.py:19-40]() | Orchestrates chunked decoding with dynamic chunk sizing |
| `VaeDecodeMixin.vae_decode` | [acestep/core/generation/handler/vae_decode.py:1-40]() | Single-chunk decode wrapper, calls chunked version if needed |
| `AutoencoderOobleck` | [acestep/core/generation/handler/init_service_loader_components.py:46-53]() | The primary architecture for VAE decoding |

**Sources:** [acestep/core/generation/handler/vae_decode_chunks.py:19-40](), [acestep/core/generation/handler/vae_decode.py:1-40](), [acestep/core/generation/handler/init_service_loader_components.py:46-53]()

---

### Alternative VAE Support

ACE-Step-1.5 supports community-finetuned VAEs (e.g., `scragvae`) that share the `AutoencoderOobleck` architecture. These are managed via a registry and can be selected via environment variables or the Gradio UI.

| Method | Implementation | Reference |
|--------|----------------|-----------|
| Env Var | `ACESTEP_VAE_CHECKPOINT` | [docs/en/ALT_VAE.md:38-41]() |
| UI | `vae_checkpoint` Dropdown | [acestep/ui/gradio/interfaces/generation_service_config_rows.py:161-167]() |
| Registry | `_VAE_REGISTRY` mapping | [acestep/model_downloader.py:25-43]() (Conceptual mapping, actual registry is `VAE_REGISTRY` in `model_downloader.py`) |

**Sources:** [docs/en/ALT_VAE.md:1-108](), [acestep/ui/gradio/interfaces/generation_service_config_rows.py:148-173](), [acestep/model_downloader.py:25-43]()

---

## Audio Post-Processing

### Latent Transformations

Before VAE decoding, latents can be transformed using shift and rescale operations. These parameters allow fine-tuning of the output audio characteristics:

```python
# Logic applied in generate_music before VAE decode
latents = latents * latent_rescale + latent_shift
```

| Parameter | Default | Effect |
|-----------|---------|--------|
| `latent_shift` | 0.0 | Additive bias on latent values [acestep/inference.py:126-126]() |
| `latent_rescale` | 1.0 | Multiplicative scaling [acestep/inference.py:127-127]() |

**Sources:** [acestep/inference.py:124-128, 622-623]()

---

### Loudness Normalization

Peak normalization ensures consistent output loudness across generations. The `normalize_audio()` function scales audio to a target peak level in dBFS.

Title: Normalization Logic
```mermaid
graph LR
    Input["Audio Waveform"]
    Peak["Calculate Peak<br/>torch.max(abs(audio))"]
    TargetAmp["Target Amplitude<br/>10^(target_db/20)"]
    Gain["Compute Gain<br/>target_amp / peak"]
    Apply["Apply Gain<br/>audio * gain"]
    Output["Normalized Audio"]
    
    Input --> Peak
    Peak --> TargetAmp
    TargetAmp --> Gain
    Gain --> Apply
    Apply --> Output
```

**Implementation:**
- Function: `normalize_audio()` in [acestep/audio_utils.py:72-110]()
- Default target: `-1.0 dBFS` [acestep/inference.py:121-121]()
- Silences (peak < 1e-6) are skipped to avoid extreme gain values [acestep/audio_utils.py:97-99]()

**Sources:** [acestep/audio_utils.py:72-110](), [acestep/inference.py:118-121]()

---

### Fade In/Out Effects

Linear fade ramps smooth transitions at audio boundaries. The `apply_fade()` function applies sample-accurate fade curves.

Title: Audio Fading
```mermaid
graph TB
    subgraph "Fade In (First N samples)"
        FadeInStart["Sample 0: 0.0"]
        FadeInRamp["Linear Ramp<br/>0.0 -> 1.0"]
        FadeInEnd["Sample N-1: 1.0"]
        FadeInStart --> FadeInRamp --> FadeInEnd
    end
    
    subgraph "Constant Region"
        Middle["Samples N to (T-M): 1.0"]
    end
    
    subgraph "Fade Out (Last M samples)"
        FadeOutStart["Sample T-M: 1.0"]
        FadeOutRamp["Linear Ramp<br/>1.0 -> 0.0"]
        FadeOutEnd["Sample T-1: 0.0"]
        FadeOutStart --> FadeOutRamp --> FadeOutEnd
    end
    
    FadeInEnd --> Middle
    Middle --> FadeOutStart
```

**Implementation:**
- Function: `apply_fade()` in [acestep/audio_utils.py:25-69]()
- Supports both `torch.Tensor` and `np.ndarray` [acestep/audio_utils.py:43-44]()
- Clamps fade samples to total samples available [acestep/audio_utils.py:52, 61]()

**Sources:** [acestep/audio_utils.py:25-69](), [acestep/inference.py:122-123]()

---

## Audio Saving & Format Conversion

### AudioSaver Class

The `AudioSaver` class provides unified multi-format audio file I/O with backend selection based on format requirements.

Title: AudioSaver Backend Selection
```mermaid
graph TB
    subgraph "AudioSaver"
        Input["Audio Data<br/>torch.Tensor or np.ndarray"]
        Validate["Validate format<br/>+ normalize path"]
        Backend{"Select Backend"}
        
        Input --> Validate
        Validate --> Backend
        
        Backend -->|"FLAC/WAV/WAV32"| Soundfile["torchaudio.save<br/>backend='soundfile'"]
        Backend -->|"Opus/AAC"| FFmpegTorchaudio["torchaudio.save<br/>backend='ffmpeg'"]
        Backend -->|"MP3"| MP3Custom["_save_mp3<br/>via subprocess ffmpeg"]
        
        Soundfile --> Output["Saved File Path"]
        FFmpegTorchaudio --> Output
        MP3Custom --> Output
    end
```

**Supported Formats:**
- **FLAC/WAV/WAV32**: Handled via `soundfile` backend [acestep/audio_utils.py:215-215]()
- **MP3**: Handled via custom `_save_mp3` method using `ffmpeg` subprocess for bitrate control (default 128k) [acestep/audio_utils.py:134-192, 117-118]()
- **Opus/AAC**: Handled via `torchaudio` with `ffmpeg` backend [acestep/audio_utils_test.py:66, 86]()

**Sources:** [acestep/audio_utils.py:114-258](), [acestep/audio_utils_test.py:14-152]()

---

## Audio I/O Operations

### Audio Loading (IoAudioMixin)

The `IoAudioMixin` handles reading audio files with a fallback mechanism:
1. **Primary**: `soundfile.read()` (fast path) [acestep/core/generation/handler/io_audio.py:30-36]()
2. **Fallback**: `torchaudio.load()` (slow path, supports AAC/M4A via FFmpeg) [acestep/core/generation/handler/io_audio.py:42-51]()

### Audio Normalization to Standard Format

All input audio (reference or source) is normalized to a standard format for the model:
- **Sample Rate**: 48,000 Hz [acestep/core/generation/handler/io_audio.py:83-86]()
- **Channels**: Stereo (2 channels) [acestep/core/generation/handler/io_audio.py:78-81]()
- **Range**: Clamped to `[-1.0, 1.0]` [acestep/core/generation/handler/io_audio.py:88]()

**Sources:** [acestep/core/generation/handler/io_audio.py:13-95](), [acestep/core/generation/handler/io_audio_test.py:23-63]()

### Reference Audio Processing

Reference audio is processed by sampling three 10-second segments (front, middle, back) to create a 30-second representative tensor for style conditioning.

Title: Reference Audio Sampling
```mermaid
graph LR
    Input["Reference Audio<br/>(any length)"]
    Normalize["Normalize to<br/>Stereo 48k"]
    Segment["Divide into 3<br/>equal parts"]
    Sample["Sample 10s from<br/>each part randomly"]
    Concat["Concatenate segments<br/>(30s total)"]
    
    Input --> Normalize
    Normalize --> Segment
    Segment --> Sample
    Sample --> Concat
```

**Sources:** [acestep/core/generation/handler/io_audio.py:117-171](), [acestep/core/generation/handler/io_audio_test.py:104-127]()

---

## Repaint and Lego Padding

For outpainting or selective editing, the `PaddingMixin` manages the temporal alignment of source audio.

| Feature | Implementation | Description |
|---------|----------------|-------------|
| **Left Padding** | `torch.nn.functional.pad` | Handles negative `repainting_start` by adding silence [acestep/core/generation/handler/padding_utils.py:51-58]() |
| **Right Padding** | `torch.nn.functional.pad` | Handles `repainting_end` exceeding source duration [acestep/core/generation/handler/padding_utils.py:51-58]() |
| **Batch Sync** | `torch.stack` | Ensures all audio in a batch is padded to the maximum required length [acestep/core/generation/handler/padding_utils.py:93-103]() |

**Sources:** [acestep/core/generation/handler/padding_utils.py:14-103]()

---

# Page: Constrained Decoding & FSM

# Constrained Decoding & FSM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [acestep/acestep_v15_pipeline.py](acestep/acestep_v15_pipeline.py)
- [acestep/api_server.py](acestep/api_server.py)
- [acestep/constants.py](acestep/constants.py)
- [acestep/constrained_logits_processor.py](acestep/constrained_logits_processor.py)
- [acestep/core/generation/handler/__init__.py](acestep/core/generation/handler/__init__.py)
- [acestep/core/generation/handler/_flow_edit_dispatch_test_support.py](acestep/core/generation/handler/_flow_edit_dispatch_test_support.py)
- [acestep/core/generation/handler/service_generate_flow_edit.py](acestep/core/generation/handler/service_generate_flow_edit.py)
- [acestep/core/generation/handler/service_generate_flow_edit_test.py](acestep/core/generation/handler/service_generate_flow_edit_test.py)
- [acestep/core/generation/handler/training_preset.py](acestep/core/generation/handler/training_preset.py)
- [acestep/core/generation/handler/training_preset_test.py](acestep/core/generation/handler/training_preset_test.py)
- [acestep/dataset_handler.py](acestep/dataset_handler.py)
- [acestep/handler.py](acestep/handler.py)
- [acestep/llm_backend_compat.py](acestep/llm_backend_compat.py)
- [acestep/llm_backend_compat_test.py](acestep/llm_backend_compat_test.py)
- [acestep/llm_inference.py](acestep/llm_inference.py)
- [acestep/llm_inference_cfg_fixes_test.py](acestep/llm_inference_cfg_fixes_test.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page documents the Finite State Machine (FSM) based constrained decoding system used in the Language Model (LM) generation pipeline. The `MetadataConstrainedLogitsProcessor` enforces structured output by manipulating token probabilities at each generation step, ensuring that the LM produces valid metadata in YAML format followed by valid audio codes.

**Related Pages:**
- For the overall LM generation pipeline, see [LLMHandler - Language Model](3.3)
- For generation parameters and configuration, see [Parameter Tuning Guide](10.1)
- For the two-phase LM generation workflow, see [Generation Pipeline](3.4)

---

## Overview

The constrained decoding system solves a critical problem: ensuring that the Language Model outputs structured metadata (BPM, duration, key, etc.) in a valid format before generating audio codes. Without constraints, the model could generate malformed YAML, skip required fields, or produce invalid values.

The system uses a Finite State Machine that tracks the generation progress and modifies the token probability distribution (logits) at each step to enforce:
- Valid YAML metadata structure within `` tags.
- Correct field names (e.g., `bpm:`, `duration:`).
- Valid numeric ranges for BPM (30-300) and duration (10-600 seconds).
- Correct formatting for musical metadata like keyscale (e.g., "C major", "F# minor") and time signatures (2, 3, 4, 6).
- Valid language codes (e.g., "en", "zh", "ja").
- Prevention of invalid tokens or formats.
- Constrained audio code generation (0-63999).

This approach ensures that the generated output is directly usable without requiring post-processing or correction, which is crucial for reliable music generation.

### `MetadataConstrainedLogitsProcessor`

The core component is the `MetadataConstrainedLogitsProcessor` class [acestep/constrained_logits_processor.py:101-1000](), which inherits from `transformers.generation.logits_process.LogitsProcessor`. It is initialized with the tokenizer and an `enabled` flag [acestep/constrained_logits_processor.py:109-110]().

The processor maintains an internal `FSMState` [acestep/constrained_logits_processor.py:190-191]() to track the current stage of generation. At each step, its `__call__` method [acestep/constrained_logits_processor.py:1003-1004]() is invoked, which then calls `_get_allowed_tokens` [acestep/constrained_logits_processor.py:1009]() to determine valid next tokens based on the current FSM state. Invalid tokens have their logits set to `-inf`, effectively preventing their generation.

```mermaid
graph TD
    A[LLMHandler.generate] --> B{MetadataConstrainedLogitsProcessor}
    B --> C{__init__(tokenizer, enabled)}
    C --> D[Initializes FSMState to THINK_TAG]
    D --> E{__call__(input_ids, scores)}
    E --> F{_get_allowed_tokens(current_state, current_token_id)}
    F --> G{Masks logits for invalid tokens}
    G --> H[Returns modified scores]
    H --> E
```
Sources: [acestep/llm_inference.py:74-75](), [acestep/constrained_logits_processor.py:101-1000](), [acestep/constrained_logits_processor.py:1003-1004](), [acestep/constrained_logits_processor.py:1009](), [acestep/constrained_logits_processor.py:190-191]()

### FSM States

The `FSMState` enum [acestep/constrained_logits_processor.py:53-78]() defines the various stages of metadata generation.

| State | Description | Source |
| :--- | :--- | :--- |
| `THINK_TAG` | Generating "" | [acestep/constrained_logits_processor.py:76]() |
| `CODES_GENERATION` | Generating audio codes (0-63999) | [acestep/constrained_logits_processor.py:77]() |
| `COMPLETED` | Generation completed | [acestep/constrained_logits_processor.py:78]() |

### State Transition Flow

The order of metadata fields is strictly enforced to ensure parsing reliability. The FSM transitions sequentially through the metadata fields, ensuring each is generated in the correct order and format.

```mermaid
graph TD
    START["THINK_TAG"] --> NEWLINE1["NEWLINE_AFTER_THINK"]
    NEWLINE1 --> BPM_NAME["BPM_NAME"]
    BPM_NAME --> BPM_VAL["BPM_VALUE"]
    BPM_VAL --> NEWLINE_BPM["NEWLINE_AFTER_BPM"]
    NEWLINE_BPM --> CAPTION_NAME["CAPTION_NAME"]
    CAPTION_NAME --> CAPTION_VAL["CAPTION_VALUE"]
    CAPTION_VAL --> NEWLINE_CAPTION["NEWLINE_AFTER_CAPTION"]
    NEWLINE_CAPTION --> DUR_NAME["DURATION_NAME"]
    DUR_NAME --> DUR_VAL["DURATION_VALUE"]
    DUR_VAL --> NEWLINE_DUR["NEWLINE_AFTER_DURATION"]
    NEWLINE_DUR --> GENRE_NAME["GENRES_NAME"]
    GENRE_NAME --> GENRE_VAL["GENRES_VALUE"]
    GENRE_VAL --> NEWLINE_GENRE["NEWLINE_AFTER_GENRES"]
    NEWLINE_GENRE --> KEY_NAME["KEYSCALE_NAME"]
    KEY_NAME --> KEY_VAL["KEYSCALE_VALUE"]
    KEY_VAL --> NEWLINE_KEY["NEWLINE_AFTER_KEYSCALE"]
    NEWLINE_KEY --> LANG_NAME["LANGUAGE_NAME"]
    LANG_NAME --> LANG_VAL["LANGUAGE_VALUE"]
    LANG_VAL --> NEWLINE_LANG["NEWLINE_AFTER_LANGUAGE"]
    NEWLINE_LANG --> TIME_NAME["TIMESIG_NAME"]
    TIME_NAME --> TIME_VAL["TIMESIG_VALUE"]
    TIME_VAL --> NEWLINE_TIME["NEWLINE_AFTER_TIMESIG"]
    NEWLINE_TIME --> THINK_END["THINK_END_TAG"]
    
    THINK_END --> CODES["CODES_GENERATION"]
    CODES --> CODES
    CODES --> COMPLETE["COMPLETED"]
```

Sources: [acestep/constrained_logits_processor.py:53-78](), [acestep/constrained_logits_processor.py:649-1077]()

---

## Implementation Details

### CFG and Masking Fixes

In the `LLMHandler`, several critical fixes were implemented to ensure constrained decoding works correctly with Classifier-Free Guidance (CFG).

1.  **CoT CFG Suppression**: During the "Chain of Thought" (CoT) metadata phase, `cfg_scale` is forced to `1.0` [acestep/llm_inference.py:2103-2104](). This prevents text logits from being distorted by negative prompts, which are only intended for audio code generation.
2.  **Pre-CFG Masking**: The `non_audio_code_mask` (which blocks non-audio tokens) is applied **before** the CFG calculation [acestep/llm_inference.py:2200-2201](). This avoids wasted compute over the full 217k vocabulary and prevents probability mass leakage.

```mermaid
graph TD
    subgraph "Logits Processing Flow"
        RAW["Raw Logits (cond/uncond)"]
        CHECK{"State == CODES?"}
        MASK["Apply non_audio_code_mask"]
        CFG["cfg = uncond + scale * (cond - uncond)"]
        FSM["MetadataConstrainedLogitsProcessor"]
        SAMPLE["Sample Token"]
    end

    RAW --> CHECK
    CHECK -- "Yes" --> MASK
    MASK --> CFG
    CHECK -- "No" --> CFG
    CFG --> FSM
    FSM --> SAMPLE
```

Sources: [acestep/llm_inference.py:2103-2295](), [acestep/llm_inference_cfg_fixes_test.py:1-9]()

### Duration Constraint Mechanism

The system enforces a minimum audio length by blocking the EOS (End of Sequence) token until a specific number of audio codes are generated.

-   **Formula**: `target_codes = target_duration * 5` [acestep/constrained_logits_processor.py:156](). The model generates 5 tokens per second.
-   **Enforcement**: In `CODES_GENERATION` state, if `codes_count < target_codes`, the processor sets the logit for `eos_token_id` to `-inf` [acestep/constrained_logits_processor.py:990-991](). The `max_duration` is dynamically set based on the GPU configuration [acestep/constrained_logits_processor.py:122]().

Sources: [acestep/llm_inference.py:249](), [acestep/constrained_logits_processor.py:155-158](), [acestep/constrained_logits_processor.py:990-991](), [acestep/constrained_logits_processor.py:122]()

### Audio Code Token Masking

To ensure the model only produces valid audio codes during the synthesis phase, the processor precomputes masks during initialization.

-   **`audio_code_mask`**: Blocks audio codes during the text metadata phase [acestep/constrained_logits_processor.py:548-583]().
-   **`non_audio_code_mask`**: Blocks everything EXCEPT audio codes (0-63999) and EOS during the codes phase [acestep/constrained_logits_processor.py:609-647]().
-   **Regex Detection**: Valid tokens are identified using the pattern `^<\|audio_code_(\d+)\|>$` [acestep/constrained_logits_processor.py:570]().

Sources: [acestep/constrained_logits_processor.py:548-583](), [acestep/constrained_logits_processor.py:609-647](), [acestep/constrained_logits_processor.py:570]()

### Prefix Trees and Token Validation

For fields with fixed vocabularies or specific patterns, the processor uses prefix trees (tries) to validate token sequences step-by-step. This allows for efficient checking of partial token sequences against a predefined set of valid options.

| Field | Validation Logic | Reference |
| :--- | :--- | :--- |
| **BPM** | Validates numeric strings "30" to "300" | [acestep/constrained_logits_processor.py:221-225]() |
| **Duration** | Validates numeric strings "10" to "600" | [acestep/constrained_logits_processor.py:226-230]() |
| **Keyscale** | Validates combinations like "C# major" or "Bb minor" using `VALID_KEYSCALES` | [acestep/constrained_logits_processor.py:215-217](), [acestep/constants.py:37-42]() |
| **Language** | Validates ISO codes (en, zh, ja, etc.) using `VALID_LANGUAGES` | [acestep/constrained_logits_processor.py:235-237](), [acestep/constants.py:10-20]() |
| **Time Signature** | Validates integers 2, 3, 4, or 6 using `VALID_TIME_SIGNATURES` | [acestep/constrained_logits_processor.py:231-234](), [acestep/constants.py:66-67]()

Sources: [acestep/constrained_logits_processor.py:215-238](), [acestep/constants.py:25-42](), [acestep/constants.py:10-20](), [acestep/constants.py:66-67]()

---

# Page: LoRA Management

# LoRA Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/api/train_api_lokr_start_route.py](acestep/api/train_api_lokr_start_route.py)
- [acestep/api/train_api_lora_start_route.py](acestep/api/train_api_lora_start_route.py)
- [acestep/api/train_api_models.py](acestep/api/train_api_models.py)
- [acestep/api/train_api_runtime.py](acestep/api/train_api_runtime.py)
- [acestep/api/train_api_service.py](acestep/api/train_api_service.py)
- [acestep/core/generation/handler/lora/__init__.py](acestep/core/generation/handler/lora/__init__.py)
- [acestep/core/generation/handler/lora/adapter_discovery.py](acestep/core/generation/handler/lora/adapter_discovery.py)
- [acestep/core/generation/handler/lora/controls.py](acestep/core/generation/handler/lora/controls.py)
- [acestep/core/generation/handler/lora/lifecycle.py](acestep/core/generation/handler/lora/lifecycle.py)
- [acestep/core/generation/handler/lora/lifecycle_test.py](acestep/core/generation/handler/lora/lifecycle_test.py)
- [acestep/core/generation/handler/lora/registry_builder.py](acestep/core/generation/handler/lora/registry_builder.py)
- [acestep/core/generation/handler/lora/registry_state.py](acestep/core/generation/handler/lora/registry_state.py)
- [acestep/core/generation/handler/lora/scale_apply.py](acestep/core/generation/handler/lora/scale_apply.py)
- [acestep/core/generation/handler/lora_integration_test.py](acestep/core/generation/handler/lora_integration_test.py)
- [acestep/core/generation/handler/lora_manager.py](acestep/core/generation/handler/lora_manager.py)
- [acestep/core/lora/__init__.py](acestep/core/lora/__init__.py)
- [acestep/core/lora/introspection.py](acestep/core/lora/introspection.py)

</details>



This page documents the management of LoRA (Low-Rank Adaptation) and LoKr (Kronecker-Product Adaptation) weights in ACE-Step v1.5, including injection, loading, unloading, scaling, and runtime switching. ACE-Step uses a sophisticated registry system to manage multiple adapters and provides seamless switching between PEFT-based LoRA and LyCORIS-based LoKr architectures.

For information about the training process itself, see [Training Execution & Monitoring](6.5). For service configuration and model loading, see [Model Selection Guide](7.4).

---

## LoRA & LoKr Architecture

ACE-Step applies adapters exclusively to the **DiT decoder** module. While standard LoRA uses low-rank matrix decomposition, LoKr (LyCORIS) uses Kronecker products to achieve even higher parameter efficiency.

### Adapter Management Overview

```mermaid
graph TB
    subgraph "AceStepHandler (Host)"
        Model["model (AceStepConditionGenerationModel)"]
        Service["_lora_service (LoraService)"]
        Registry["_lora_adapter_registry (Snapshot)"]
        
        subgraph "DiT Decoder"
            BaseWeights["Base Weights (Frozen)"]
            subgraph "Active Adapters"
                PEFT["PEFT Layers (LoRA)"]
                LyCORIS["_lycoris_net (LoKr)"]
            end
        end
    end

    Model -->|"contains"| BaseWeights
    Model -->|"wrapped by"| PEFT
    Model -->|"attribute"| LyCORIS
    Service -->|"manages"| PEFT
    Service -->|"manages"| LyCORIS
    Service -->|"syncs to"| Registry
```

**Key components:**
- `LoraService`: The authoritative manager for adapter state and weight scaling [acestep/core/lora/__init__.py:1-8]().
- `LoraManagerMixin`: Provides the high-level API mixed into `AceStepHandler`. It expects host attributes like `model`, `device`, and `dtype` [acestep/core/generation/handler/lora_manager.py:11-18]().
- Adapter Registry: A snapshot of loaded adapters, their paths, and target modules, synced from the service to the handler [acestep/core/generation/handler/lora/registry_state.py:30-36]().

Sources: [acestep/core/generation/handler/lora_manager.py:1-36](), [acestep/core/generation/handler/lora/registry_state.py:1-62]()

---

## Lifecycle Management

ACE-Step supports dynamic loading and unloading of adapters without restarting the service. It automatically distinguishes between PEFT LoRA and LyCORIS LoKr based on file metadata and structure.

### Loading Logic Flow

```mermaid
graph TD
    Path["Adapter Path"]
    IsLoKr{"Is LoKr?<br/>(lokr_weights.safetensors)"}
    LoadLoKr["_load_lokr_adapter<br/>Create LycorisNetwork"]
    ValidatePEFT["_validate_peft_adapter_config<br/>Check adapter_config.json"]
    LoadPEFT["add_lora (PEFT)<br/>Wrap with PeftModel"]
    
    Path --> IsLoKr
    IsLoKr -->|"Yes"| LoadLoKr
    IsLoKr -->|"No"| ValidatePEFT
    ValidatePEFT -->|"Valid"| LoadPEFT
    ValidatePEFT -->|"Invalid"| Error["Return Error Message"]
```

### Implementation Details
- **LoKr Detection**: The system looks for `lokr_weights.safetensors` or safetensors files containing `lokr_config` metadata [acestep/core/generation/handler/lora/lifecycle.py:17-36](). It resolves these paths from both directories and direct file pointers [acestep/core/generation/handler/lora/lifecycle.py:39-58]().
- **PEFT Validation**: Standard LoRA adapters must contain an `adapter_config.json` with a valid `peft_type` [acestep/core/generation/handler/lora/lifecycle.py:61-84]().
- **Dynamic Injection**: `add_lora` can wrap a base decoder into a `PeftModel` on the fly or add additional adapters to an existing one [acestep/core/generation/handler/lora/lifecycle.py:191-196]().
- **LoKr Configuration**: LoKr parameters like `linear_dim`, `factor`, and `weight_decompose` (DoRA mode) are parsed from safetensors metadata via `LoKRConfig` [acestep/core/generation/handler/lora/lifecycle.py:87-126]().

Sources: [acestep/core/generation/handler/lora/lifecycle.py:17-196](), [acestep/core/generation/handler/lora/lifecycle_test.py:79-109]()

---

## Runtime Controls

Once loaded, adapters can be toggled, scaled, or switched during inference via the `LoraManagerMixin` methods.

### Enablement and Scaling

| Function | Description | Implementation Detail |
|-----------|-------------|-----------------------|
| `set_use_lora(bool)` | Globally toggles adapters | For LoKr, sets multiplier to 0.0. For PEFT, calls `disable_adapter_layers()` [acestep/core/generation/handler/lora/controls.py:35-80](). |
| `set_lora_scale(val)` | Sets adapter strength (0.0-1.0) | For LoKr, uses `set_multiplier`. For PEFT, updates the scaling registry and applies to modules [acestep/core/generation/handler/lora/controls.py:83-132](). |
| `set_active_lora_adapter(name)` | Switches active adapter | Updates the internal `_lora_active_adapter` and calls `decoder.set_adapter(name)` [acestep/core/generation/handler/lora/controls.py:140-152](). |

### LoKr Multiplier Mechanism
LoKr (LyCORIS) adapters are managed via a `set_multiplier` method on the `LycorisNetwork`. When `use_lora` is `False`, the multiplier is set to `0.0`, effectively bypassing the adapter without unloading weights from VRAM [acestep/core/generation/handler/lora/controls.py:12-32]().

Sources: [acestep/core/generation/handler/lora/controls.py:1-163](), [acestep/core/generation/handler/lora_manager.py:28-36]()

---

## Training Runtime Management

During training (LoRA or LoKr), the system must carefully manage VRAM by offloading unused components. The `RuntimeComponentManager` handles this transition.

### Training State Transition

```mermaid
graph LR
    Inference["Inference State<br/>(LLM + DiT + VAE in VRAM)"]
    StartTrain["/v1/training/start"]
    Offload["RuntimeComponentManager<br/>Offload LLM/VAE/Encoders"]
    Unwrap["unwrap_module<br/>Remove PEFT wrappers"]
    Training["Training State<br/>(DiT Decoder in VRAM)"]
    Restore["Restore State<br/>Reload LLM/VAE"]
    
    Inference --> StartTrain
    StartTrain --> Offload
    Offload --> Unwrap
    Unwrap --> Training
    Training --> Restore
    Restore --> Inference
```

### Critical Operations
1.  **Module Unwrapping**: Training requires the raw base module. `unwrap_module` strips `_forward_module` or `module` wrappers used by Fabric or PEFT [acestep/api/train_api_runtime.py:13-25]().
2.  **VRAM Optimization**: To fit the training gradient graphs, the LLM is unloaded, and the VAE, text encoder, and model encoder branches are moved to CPU [acestep/api/train_api_lora_start_route.py:47-52](), [acestep/api/train_api_runtime.py:98-122]().
3.  **Automatic Restoration**: After training finishes (or fails), the `RuntimeComponentManager.restore()` method brings the inference environment back to its original state by moving modules back to their original devices and re-initializing the LLM [acestep/api/train_api_runtime.py:136-172]().

Sources: [acestep/api/train_api_runtime.py:1-174](), [acestep/api/train_api_lora_start_route.py:46-71](), [acestep/api/train_api_lokr_start_route.py:46-85]()

---

## LoRA vs LoKr Training Configuration

The API distinguishes between LoRA and LoKr training through specific request models and endpoints.

### Request Parameters

| Feature | LoRA (`/v1/training/start`) | LoKr (`/v1/training/start_lokr`) |
|---------|-----------------|----------------------|
| **Rank/Dim** | `lora_rank` (1-256) | `lokr_linear_dim` (1-256) |
| **Alpha** | `lora_alpha` (1-512) | `lokr_linear_alpha` (1-512) |
| **Special** | `lora_dropout` | `lokr_factor`, `lokr_use_tucker`, `lokr_weight_decompose` (DoRA) |
| **Default LR** | `1e-4` | `0.03` |

Sources: [acestep/api/train_api_models.py:13-51](), [acestep/api/train_api_lora_start_route.py:58-71](), [acestep/api/train_api_lokr_start_route.py:65-85]()

---

## Inspection and Debugging

The registry system provides snapshots for debugging the current state of loaded adapters.

### Registry Snapshot
The `_debug_lora_registry_snapshot()` method returns a JSON-serializable dictionary containing:
- **Adapter Names**: List of all loaded adapters.
- **Paths**: The filesystem path each adapter was loaded from.
- **Targets**: List of module names and their classes (e.g., `Linear`, `Conv2d`) that have been patched. Module instances are stripped to ensure JSON serializability, replaced by `module_class` names [acestep/core/generation/handler/lora/registry_state.py:13-27]().

### Introspection Helpers
The system uses best-effort discovery to find adapter names across different PEFT versions by walking through attributes like `active_adapter`, `active_adapters`, and `peft_config` [acestep/core/lora/introspection.py:8-74](). It also includes conservative detection logic to identify LoRA-like modules based on naming conventions and the presence of `scaling` or `set_scale` APIs [acestep/core/lora/introspection.py:77-90]().

Sources: [acestep/core/generation/handler/lora/registry_state.py:59-62](), [acestep/core/generation/handler/lora_integration_test.py:46-59](), [acestep/core/lora/introspection.py:1-131]()

---

# Page: Device Management & CPU Offloading

# Device Management & CPU Offloading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [acestep/core/generation/handler/init_service.py](acestep/core/generation/handler/init_service.py)
- [acestep/core/generation/handler/init_service_catalog.py](acestep/core/generation/handler/init_service_catalog.py)
- [acestep/core/generation/handler/init_service_loader.py](acestep/core/generation/handler/init_service_loader.py)
- [acestep/core/generation/handler/init_service_memory_basic.py](acestep/core/generation/handler/init_service_memory_basic.py)
- [acestep/core/generation/handler/init_service_memory_transfer.py](acestep/core/generation/handler/init_service_memory_transfer.py)
- [acestep/core/generation/handler/init_service_offload_context.py](acestep/core/generation/handler/init_service_offload_context.py)
- [acestep/core/generation/handler/init_service_orchestrator.py](acestep/core/generation/handler/init_service_orchestrator.py)
- [acestep/core/generation/handler/init_service_setup.py](acestep/core/generation/handler/init_service_setup.py)
- [acestep/core/generation/handler/init_service_test.py](acestep/core/generation/handler/init_service_test.py)
- [acestep/core/generation/handler/memory_utils.py](acestep/core/generation/handler/memory_utils.py)
- [acestep/gpu_config.py](acestep/gpu_config.py)
- [acestep/launcher_compat.py](acestep/launcher_compat.py)
- [cli.py](cli.py)
- [docs/en/CLI.md](docs/en/CLI.md)

</details>



## Purpose and Scope

This document describes ACE-Step v1.5's device management and CPU offloading infrastructure. This system enables efficient VRAM usage across hardware tiers by dynamically moving models between GPU and CPU memory, supporting CUDA, ROCm, Intel XPU, Apple Silicon (MPS), and CPU-only execution.

Key components include:
- **Automatic device detection** with fallback logic.
- **Recursive model transfer** supporting standard and quantized tensors.
- **Context-managed offloading** for VAE, Text Encoder, and DiT models.
- **VRAM Guard** for dynamic batch size reduction.
- **Glibc Memory Optimization** for Linux-based CPU offloading.

Sources: [acestep/gpu_config.py:1-41](), [acestep/core/generation/handler/init_service.py:1-23](), [acestep/core/generation/handler/init_service_memory_basic.py:31-55]()

---

## System Architecture

The device management system is implemented as a series of mixins composed into the `AceStepHandler` via the `InitServiceMixin`.

```mermaid
graph TB
    subgraph "Device Selection & Detection"
        InitSetup["InitServiceSetupMixin._resolve_initialize_device()"]
        GPUConfig["gpu_config.is_cuda_available()"]
        MPSConfig["gpu_config.is_mps_available()"]
        XPUConfig["gpu_config.is_xpu_available()"]
    end
    
    subgraph "Memory Orchestration"
        Transfer["InitServiceMemoryTransferMixin._recursive_to_device()"]
        OffloadCtx["InitServiceOffloadContextMixin._load_model_context()"]
        BasicMem["InitServiceMemoryBasicMixin._empty_cache()"]
    end

    subgraph "Safety & Optimization"
        VRAMGuard["MemoryUtilsMixin._vram_guard_reduce_batch()"]
        VAETile["MemoryUtilsMixin._get_auto_decode_chunk_size()"]
        MallocTrim["_apply_malloc_mmap_threshold()"]
    end

    InitSetup --> GPUConfig
    InitSetup --> MPSConfig
    InitSetup --> XPUConfig
    
    OffloadCtx --> Transfer
    Transfer --> BasicMem
    
    VRAMGuard --> BasicMem
    Transfer --> MallocTrim
```
**Diagram: Device Management System Architecture**

**Code Entity Mapping**: The diagram shows how specific Mixin classes in `acestep/core/generation/handler/` implement the high-level device management logic.

Sources: [acestep/core/generation/handler/init_service.py:1-23](), [acestep/core/generation/handler/init_service_setup.py:14-57](), [acestep/core/generation/handler/init_service_memory_basic.py:31-55]()

---

## Device Detection and Selection

Device selection follows a priority order: **CUDA → MPS → XPU → CPU**.

### Auto-Detection Logic
The `_resolve_initialize_device` method in `InitServiceSetupMixin` handles the resolution of the `auto` device string or provides fallbacks if a requested backend is missing.

| Requested | Condition | Resolved | File:Line |
|-----------|-----------|----------|-----------|
| `auto` | CUDA Available | `cuda` | [acestep/core/generation/handler/init_service_setup.py:18-19]() |
| `auto` | MPS Available | `mps` | [acestep/core/generation/handler/init_service_setup.py:20-21]() |
| `cuda` | CUDA Missing | `mps` / `xpu` / `cpu` | [acestep/core/generation/handler/init_service_setup.py:26-34]() |

### Platform-Specific Overrides
`InitServiceSetupMixin._configure_initialize_runtime` applies constraints based on the resolved device. For example, on `mps`, `torch.compile` is disabled in favor of native MLX compilation (`mx.compile`) if requested [acestep/core/generation/handler/init_service_setup.py:70-77]().

Sources: [acestep/core/generation/handler/init_service_setup.py:14-82]()

---

## CPU Offloading Strategy

Offloading is controlled by two primary flags: `offload_to_cpu` (general) and `offload_dit_to_cpu` (DiT-specific) [acestep/core/generation/handler/init_service_orchestrator.py:75-76]().

### Offload Context Manager
The `_load_model_context` manager (in `InitServiceOffloadContextMixin`) ensures that models are moved to the accelerator only during their execution window.

1. **Enter**: Checks if the model is on CPU. If so, calls `_recursive_to_device` to move it to the target device.
2. **Execute**: Yields control to the generation logic.
3. **Exit**: If `offload_to_cpu` is active, moves the model back to CPU and calls `_empty_cache()`.

### Linux Memory Reclaim Optimization
To prevent system RAM bloat during offloading, the system calls `_apply_malloc_mmap_threshold()` which sets `M_MMAP_THRESHOLD` to 128 KB via `libc.mallopt`. This ensures that large PyTorch tensor storage freed during CPU-offload is returned to the OS immediately rather than being retained in glibc arenas [acestep/core/generation/handler/init_service_memory_basic.py:31-55]().

Sources: [acestep/core/generation/handler/init_service_memory_basic.py:31-55](), [acestep/core/generation/handler/init_service_memory_basic.py:61-70]()

---

## Recursive Device Transfer

The system must handle complex model structures, including PEFT/LoRA adapters and `torchao` quantized tensors. This is managed by `InitServiceMemoryTransferMixin._recursive_to_device`.

```mermaid
graph TD
    Start["_recursive_to_device(model, device)"]
    TryFast["model.to(target_device)"]
    CatchError["Catch NotImplementedError<br/>(Quantized Tensors)"]
    ManualMove["_move_module_recursive()"]
    CheckParam["_is_quantized_tensor(param)?"]
    ApplyFn["_move_quantized_param()<br/>via _apply_fn_to_data"]
    NormalTo["param.data.to(target_device)"]
    
    Start --> TryFast
    TryFast -- Fail --> CatchError
    CatchError --> ManualMove
    TryFast -- Success --> ManualMove
    ManualMove --> CheckParam
    CheckParam -- Yes --> ApplyFn
    CheckParam -- No --> NormalTo
```
**Diagram: Recursive Model Device Transfer Flow**

**Implementation Details**:
- **Quantization Support**: Detects `AffineQuantizedTensor` from `torchao` and uses `_apply_fn_to_data` to move underlying storage without breaking the quantization wrapper [acestep/core/generation/handler/init_service_memory_transfer.py:59-65]().
- **Recursive Sweep**: Scans `_modules`, `_parameters`, `_buffers`, and even `vars(module)` to find LoRA adapters stored as plain attributes [acestep/core/generation/handler/init_service_memory_transfer.py:24-58]().
- **Parameter Replacement**: Uses in-place `param.data` replacement to reduce transient memory allocations during the move [acestep/core/generation/handler/init_service_memory_transfer.py:34-37]().

Sources: [acestep/core/generation/handler/init_service_memory_transfer.py:10-104](), [acestep/core/generation/handler/init_service_memory_basic.py:114-152]()

---

## VRAM Guards and Memory Utilities

### VRAM Guard
`MemoryUtilsMixin._vram_guard_reduce_batch` calculates the estimated VRAM cost per sample and reduces the requested batch size if it exceeds available memory [acestep/core/generation/handler/memory_utils.py:138-200]().

- **Estimation Formula**: `0.5 + max(0.0, 0.15 * (duration - 60) / 60) GB` [acestep/core/generation/handler/memory_utils.py:168]().
- **Model Modifiers**:
    - **XL Models**: 1.7x activation cost [acestep/core/generation/handler/memory_utils.py:176]().
    - **Base Models (CFG)**: 2.0x cost due to double forward passes [acestep/core/generation/handler/memory_utils.py:178-179]().

Sources: [acestep/core/generation/handler/memory_utils.py:138-200](), [acestep/gpu_config.py:173-178]()

### VAE Decode Tiling
To prevent OOM during the final audio synthesis, `_get_auto_decode_chunk_size` dynamically adjusts the tiling size based on free VRAM [acestep/core/generation/handler/memory_utils.py:81-117]().

| Free VRAM | Chunk Size (Frames) |
|-----------|---------------------|
| ≥ 24 GB | 512 |
| 16 - 24 GB | 384 |
| 12 - 16 GB | 256 |
| < 12 GB | 128 |

Sources: [acestep/core/generation/handler/memory_utils.py:81-117]()

---

## Cross-Device Memory Helpers

The `InitServiceMemoryBasicMixin` provides low-level hooks for different backends.

| Function | CUDA Implementation | MPS Implementation | XPU Implementation |
|----------|---------------------|--------------------|--------------------|
| `_empty_cache` | `torch.cuda.empty_cache()` | `torch.mps.empty_cache()` | `torch.xpu.empty_cache()` |
| `_synchronize` | `torch.cuda.synchronize()` | `torch.mps.synchronize()` | `torch.xpu.synchronize()` |
| `_get_rss_mb` | `/proc/self/statm` (Linux) | `getrusage` (macOS) | `GetProcessMemoryInfo` (Win) |

Sources: [acestep/core/generation/handler/init_service_memory_basic.py:61-94](), [acestep/core/generation/handler/init_service_memory_basic.py:161-180]()

---

# Page: Mixed Precision & Optimization

# Mixed Precision & Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [acestep/core/generation/handler/init_service.py](acestep/core/generation/handler/init_service.py)
- [acestep/core/generation/handler/init_service_catalog.py](acestep/core/generation/handler/init_service_catalog.py)
- [acestep/core/generation/handler/init_service_loader.py](acestep/core/generation/handler/init_service_loader.py)
- [acestep/core/generation/handler/init_service_memory_basic.py](acestep/core/generation/handler/init_service_memory_basic.py)
- [acestep/core/generation/handler/init_service_memory_transfer.py](acestep/core/generation/handler/init_service_memory_transfer.py)
- [acestep/core/generation/handler/init_service_offload_context.py](acestep/core/generation/handler/init_service_offload_context.py)
- [acestep/core/generation/handler/init_service_orchestrator.py](acestep/core/generation/handler/init_service_orchestrator.py)
- [acestep/core/generation/handler/init_service_setup.py](acestep/core/generation/handler/init_service_setup.py)
- [acestep/core/generation/handler/init_service_test.py](acestep/core/generation/handler/init_service_test.py)
- [acestep/launcher_compat.py](acestep/launcher_compat.py)
- [acestep/models/base/modeling_acestep_v15_base.py](acestep/models/base/modeling_acestep_v15_base.py)
- [acestep/models/sft/modeling_acestep_v15_base.py](acestep/models/sft/modeling_acestep_v15_base.py)
- [acestep/models/turbo/modeling_acestep_v15_turbo.py](acestep/models/turbo/modeling_acestep_v15_turbo.py)
- [acestep/models/xl_base/modeling_acestep_v15_xl_base.py](acestep/models/xl_base/modeling_acestep_v15_xl_base.py)
- [acestep/models/xl_sft/modeling_acestep_v15_xl_base.py](acestep/models/xl_sft/modeling_acestep_v15_xl_base.py)
- [acestep/models/xl_turbo/modeling_acestep_v15_xl_turbo.py](acestep/models/xl_turbo/modeling_acestep_v15_xl_turbo.py)
- [cli.py](cli.py)
- [docs/en/CLI.md](docs/en/CLI.md)

</details>



This page documents ACE-Step v1.5's mixed precision training and inference strategies, model quantization, compilation optimizations, and numerical stability techniques. The system implements device-aware dtype selection, INT8/FP8/W8A8 quantization via `torchao`, `torch.compile` acceleration, Flash Attention 2, and Lightning Fabric-based mixed precision training.

For information about platform-specific configuration and GPU tier management, see [7.2. GPU Configuration & Auto-Detection](). For device management and CPU offloading strategies, see [8.7. Device Management & CPU Offloading]().

---

## Overview

ACE-Step v1.5 implements comprehensive mixed precision and optimization strategies across three model components (DiT, VAE, LM) and two operational modes (inference, training). The system automatically selects appropriate data types and optimizations based on the target hardware platform to balance performance, memory usage, and numerical stability.

**Key optimization features:**
- **Device-aware dtype selection**: `bf16` for CUDA/XPU, `fp32` for MPS/CPU, with component-specific overrides [acestep/core/generation/handler/init_service_orchestrator.py:91-101]().
- **ROCm Specifics**: Automatic fallback to `fp32` on ROCm to avoid segfaults unless overridden via `ACESTEP_ROCM_DTYPE` [acestep/core/generation/handler/init_service_orchestrator.py:25-42]().
- **Quantization**: INT8/FP8 weight quantization and W8A8 dynamic quantization via `torchao` (CUDA only) [acestep/core/generation/handler/init_service_orchestrator.py:104-116]().
- **Compilation**: `torch.compile` for DiT and VAE (CUDA/XPU only) [acestep/core/generation/handler/init_service_orchestrator.py:156-168]().
- **MLX Acceleration**: Native Apple Silicon acceleration using the MLX framework for DiT and VAE [acestep/core/generation/handler/init_service_orchestrator.py:174-179]().
- **Numerical Stability**: Adaptive Projected Guidance (APG) and Differential Correction in Wavelet domain (DCW) for sampling stability [acestep/models/base/modeling_acestep_v15_base.py:48-56]().

**Sources:** [acestep/core/generation/handler/init_service_orchestrator.py:25-179](), [acestep/models/base/modeling_acestep_v15_base.py:48-56]()

---

## Data Type Selection Strategy

The system selects compute and storage dtypes based on the target device to maximize performance while maintaining numerical stability.

### Device-Specific Defaults

The following diagram maps the hardware detection logic to the resulting data types used in the code.

**Hardware to Dtype Mapping**
```mermaid
graph TB
    DeviceDetect["InitServiceOrchestratorMixin.initialize_service"]
    
    CUDA["CUDA (NVIDIA)"]
    ROCM["ROCm (AMD)"]
    XPU["Intel XPU"]
    MPS["Apple Silicon MPS"]
    
    BF16["dtype = torch.bfloat16"]
    FP16["dtype = torch.float16"]
    FP32_ROCM["dtype = torch.float32 (Default)"]
    FP32_MPS["dtype = torch.float32"]
    
    DeviceDetect --> CUDA
    DeviceDetect --> ROCM
    DeviceDetect --> XPU
    DeviceDetect --> MPS
    
    CUDA --> BF16_CHECK{"Supports BF16?"}
    BF16_CHECK -->|Yes| BF16
    BF16_CHECK -->|No| FP16
    
    ROCM --> FP32_ROCM
    XPU --> BF16
    MPS --> FP32_MPS
    
    subgraph Backends ["Inference Backends"]
        PyTorch["PyTorch (CUDA/XPU/MPS)"]
        MLX["MLX (Native Apple Silicon)"]
    end
    
    BF16 --> PyTorch
    FP16 --> PyTorch
    FP32_MPS --> PyTorch
    MLX --> MLX_DTYPE["Float32/Float16 (Numpy-based)"]
```

**Sources:** [acestep/core/generation/handler/init_service_orchestrator.py:85-101](), [acestep/core/generation/handler/init_service_orchestrator.py:25-42]()

### Component Dtype Logic

| Component | CUDA/XPU Dtype | MPS Dtype | Rationale |
| :--- | :--- | :--- | :--- |
| **DiT** | `torch.bfloat16` | `torch.float32` | Native `bf16` support on Ampere+; standard `fp32` on MPS for stability [acestep/core/generation/handler/init_service_orchestrator.py:91-101](). |
| **VAE** | `torch.bfloat16` | `torch.float32` | Uses `_get_vae_dtype` for stable inference [acestep/core/generation/handler/init_service_test.py:80-82](). |
| **MLX Path** | N/A | `float32` | MLX operations convert Torch tensors to Numpy `float32` for processing [acestep/core/generation/handler/init_service_orchestrator.py:174-179](). |

**Sources:** [acestep/core/generation/handler/init_service_orchestrator.py:91-101](), [acestep/core/generation/handler/init_service_test.py:80-82](), [acestep/core/generation/handler/init_service_orchestrator.py:174-179]()

---

## Quantization Methods

ACE-Step v1.5 supports various quantization schemes via `torchao` to reduce model size and memory footprint, primarily for the DiT model. Quantization is configured during service initialization through the `quantization` parameter in `initialize_service` [acestep/core/generation/handler/init_service_orchestrator.py:57-61]().

### Supported Quantization Types

| Quantization Type | Description | Implementation |
| :--- | :--- | :--- |
| `int8_weight_only` | Quantizes weights to 8-bit integers. Activations remain in higher precision. | `Int8WeightOnlyConfig` from `torchao.quantization` [acestep/core/generation/handler/init_service_loader.py:81-82](). |
| `fp8_weight_only` | Quantizes weights to 8-bit floating-point. Activations remain in higher precision. | `Float8WeightOnlyConfig` from `torchao.quantization` [acestep/core/generation/handler/init_service_loader.py:83-84](). |
| `w8a8_dynamic` | Quantizes weights to 8-bit integers and activations to 8-bit integers dynamically. Uses asymmetric mapping. | `Int8DynamicActivationInt8WeightConfig` from `torchao.quantization` with `MappingType.ASYMMETRIC` [acestep/core/generation/handler/init_service_loader.py:85-87](). |

### Quantization Application

The `_apply_dit_quantization` method is responsible for applying the selected quantization to the DiT model. It uses a `filter_fn` to ensure only the decoder-side linear layers of the DiT model are quantized, excluding tokenizers [acestep/core/generation/handler/init_service_loader.py:92-114]().

```python
# acestep/core/generation/handler/init_service_loader.py
def _apply_dit_quantization(self, quantization: Optional[str]) -> None:
    if quantization is None:
        return
    from torchao.quantization import quantize_
    from torchao.quantization.quant_api import _is_linear

    quant_config = self._build_quantization_config(quantization)
    def _dit_filter_fn(module, fqn):
        # ... filtering logic ...
        return True

    quantize_(self.model, quant_config, filter_fn=_dit_filter_fn)
    logger.info(f"[initialize_service] DiT quantized with: {quantization}")
```

**Sources:** [acestep/core/generation/handler/init_service_orchestrator.py:57-61](), [acestep/core/generation/handler/init_service_loader.py:81-87](), [acestep/core/generation/handler/init_service_loader.py:92-114]()

---

## Compilation Optimizations

ACE-Step leverages `torch.compile` and Flash Attention 2 for performance acceleration.

### `torch.compile`

The `compile_model` parameter in `initialize_service` enables `torch.compile` for the DiT and VAE models [acestep/core/generation/handler/init_service_orchestrator.py:57-61](). This compiles the model into optimized kernels, which can significantly speed up inference.

```python
# acestep/core/generation/handler/init_service_orchestrator.py
normalized_compile, normalized_quantization, mlx_compile_requested = self._configure_initialize_runtime(
    device=resolved_device,
    compile_model=compile_model,
    quantization=quantization,
)
self.compiled = normalized_compile
# ...
self._load_main_model_from_checkpoint(
    # ...
    compile_model=normalized_compile,
    # ...
)
# ...
vae_path = self._load_vae_model(
    # ...
    compile_model=normalized_compile,
    # ...
)
```
The actual compilation happens within `_load_main_model_from_checkpoint` and `_load_vae_model` [acestep/core/generation/handler/init_service_orchestrator.py:156-168]().

### Flash Attention 2

Flash Attention 2 is a highly optimized attention mechanism that can provide significant speedups and memory savings on compatible hardware (NVIDIA GPUs with compute capability 8.0+). It is enabled via the `use_flash_attention` parameter in `initialize_service` [acestep/core/generation/handler/init_service_orchestrator.py:57-61]().

The system checks for Flash Attention 2 availability and falls back to `sdpa` (Scaled Dot Product Attention) or `eager` attention if not supported or if numerical stability issues are detected (e.g., on pre-Ampere GPUs with `float16`) [acestep/core/generation/handler/init_service_loader.py:144-162]().

```python
# acestep/core/generation/handler/init_service_loader.py
if use_flash_attention and self.is_flash_attention_available(device):
    attn_implementation = "flash_attention_2"
elif device == "cuda" and not gpu_config.cuda_supports_bfloat16():
    # Pre-Ampere GPUs (compute capability < 8.0) run in float16 which
    # can overflow in SDPA's fused softmax with longer sequences,
    # producing NaN/Inf latents (see issues #924, #927).  Eager
    # attention upcasts to float32 for softmax, avoiding the overflow.
    logger.info(
        "[initialize_service] Pre-Ampere CUDA detected: using eager "
        "attention for float16 numerical stability."
    )
    attn_implementation = "eager"
else:
    if use_flash_attention:
        logger.warning(
            f"[initialize_service] Flash attention requested but unavailable for device={device}. "
            "Falling back to SDPA."
        )
    attn_implementation = "sdpa"
```

**Sources:** [acestep/core/generation/handler/init_service_orchestrator.py:57-61](), [acestep/core/generation/handler/init_service_orchestrator.py:156-168](), [acestep/core/generation/handler/init_service_loader.py:144-162]()

---

## Numerical Stability & Guidance

ACE-Step 1.5 incorporates advanced guidance techniques to stabilize the diffusion trajectory, especially in mixed precision environments.

### Adaptive Projected Guidance (APG)
Implemented in `apg_forward` (and `adg_forward`, `cfg_forward`), this technique stabilizes CFG by projecting the guidance vector. It uses a `norm_threshold` to clamp the L2 norm of the difference between conditional and unconditional predictions [acestep/models/base/modeling_acestep_v15_base.py:48-51]().

### Differential Correction in Wavelet domain (DCW)
DCW (CVPR 2026) is an opt-in sampler-side correction for SNR-t bias. It is integrated via the `DCWCorrector` class and can be enabled with `dcw_*` kwargs on `generate_audio` [acestep/models/base/modeling_acestep_v15_base.py:53-56]().

**Sources:** [acestep/models/base/modeling_acestep_v15_base.py:48-51](), [acestep/models/base/modeling_acestep_v15_base.py:53-56]()

---

## Sampler Optimization

The system provides multiple sampler modes to balance speed and accuracy, particularly for the 8-step turbo models.

### Sampler Comparison
The core model files (`modeling_acestep_v15_base.py`, `modeling_acestep_v15_turbo.py`, etc.) define the sampling logic. While specific sampler names like "Euler" or "Heun" are not explicitly listed as distinct functions in the provided snippets, the underlying diffusion process involves iterative steps that can be implemented with different numerical integration methods. The `sample_t_r` function is used for sampling timesteps during training [acestep/models/base/modeling_acestep_v15_base.py:178-180]().

### Timestep Scheduling
The system uses pre-defined timestep tables for 8-step turbo inference, mapped by `shift` values (1.0, 2.0, 3.0). If custom `infer_steps` are provided, it switches to a continuous linspace schedule [acestep/models/base/modeling_acestep_v15_base.py:178-180]().

**Sources:** [acestep/models/base/modeling_acestep_v15_base.py:178-180]()

---

## Implementation Details

### Mixed Precision Latent Packing
The models use `pack_sequences` to efficiently handle multi-modal inputs (e.g., audio latents and text embeddings). This function concatenates and sorts sequences based on mask values to ensure valid tokens appear first, facilitating efficient attention computation in mixed precision [acestep/models/base/modeling_acestep_v15_base.py:144-175]().

A CUDA-specific workaround for `torch.bool.argsort` is implemented in `_apply_cuda_bool_argsort_workaround` to convert boolean masks to `int32` on older CUDA devices that do not support `bool.argsort` directly [acestep/core/generation/handler/init_service_loader.py:35-77]().

**Latent Packing Flow**
```mermaid
graph LR
    H1["hidden1 (Text)"] --> Cat["torch.cat"]
    H2["hidden2 (Audio)"] --> Cat
    M1["mask1"] --> MCat["torch.cat"]
    M2["mask2"] --> MCat
    
    Cat --> Sort["torch.gather (Sorted)"]
    MCat --> Argsort["mask.argsort (descending)"]
    
    Argsort --> Sort
    Sort --> Result["packed_hidden_states"]
```

**Sources:** [acestep/models/base/modeling_acestep_v15_base.py:144-175](), [acestep/models/turbo/modeling_acestep_v15_turbo.py:141-172](), [acestep/models/sft/modeling_acestep_v15_base.py:144-175](), [acestep/models/xl_turbo/modeling_acestep_v15_xl_turbo.py:141-172](), [acestep/models/xl_base/modeling_acestep_v15_xl_base.py:144-175](), [acestep/models/xl_sft/modeling_acestep_v15_xl_base.py:144-175](), [acestep/core/generation/handler/init_service_loader.py:35-77]()

---

# Page: MLX (Apple Silicon) Integration

# MLX (Apple Silicon) Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/core/generation/handler/diffusion.py](acestep/core/generation/handler/diffusion.py)
- [acestep/core/generation/handler/diffusion_test.py](acestep/core/generation/handler/diffusion_test.py)
- [acestep/core/generation/handler/mlx_dit_init.py](acestep/core/generation/handler/mlx_dit_init.py)
- [acestep/core/generation/handler/mlx_dit_init_test.py](acestep/core/generation/handler/mlx_dit_init_test.py)
- [acestep/core/generation/handler/mlx_vae_decode_native.py](acestep/core/generation/handler/mlx_vae_decode_native.py)
- [acestep/core/generation/handler/mlx_vae_encode_native.py](acestep/core/generation/handler/mlx_vae_encode_native.py)
- [acestep/core/generation/handler/mlx_vae_init.py](acestep/core/generation/handler/mlx_vae_init.py)
- [acestep/core/generation/handler/mlx_vae_init_test.py](acestep/core/generation/handler/mlx_vae_init_test.py)
- [acestep/core/generation/handler/mlx_vae_native_test.py](acestep/core/generation/handler/mlx_vae_native_test.py)
- [acestep/models/mlx/__init__.py](acestep/models/mlx/__init__.py)
- [acestep/models/mlx/dcw_correction_mlx.py](acestep/models/mlx/dcw_correction_mlx.py)
- [acestep/models/mlx/dcw_correction_mlx_test.py](acestep/models/mlx/dcw_correction_mlx_test.py)
- [acestep/models/mlx/dit_convert.py](acestep/models/mlx/dit_convert.py)
- [acestep/models/mlx/dit_generate.py](acestep/models/mlx/dit_generate.py)
- [acestep/models/mlx/dit_model.py](acestep/models/mlx/dit_model.py)
- [acestep/models/mlx/dit_model_static_buffers_test.py](acestep/models/mlx/dit_model_static_buffers_test.py)
- [acestep/models/mlx/vae_convert.py](acestep/models/mlx/vae_convert.py)
- [acestep/models/mlx/vae_model.py](acestep/models/mlx/vae_model.py)

</details>



The ACE-Step 1.5 system provides native acceleration for Apple Silicon (M1/M2/M3/M4) via the **MLX** framework. This integration bypasses the overhead of the PyTorch MPS (Metal Performance Shaders) backend by implementing core DiT and VAE components using native MLX operations, optimized memory layouts, and hardware-specific features like unified memory.

## 1. System Overview & Data Flow

The MLX integration is designed as a drop-in replacement for the PyTorch-based diffusion and VAE components. When a user selects the MLX backend or the system detects an Apple Silicon environment, the `AceStepHandler` initializes native MLX versions of the models.

### 1.1. MLX Component Architecture

The integration consists of three primary layers:
1.  **Native Model Re-implementations**: Pure MLX implementations of the DiT (`MLXDiTDecoder`) and VAE (`MLXAutoEncoderOobleck`).
2.  **Conversion Utilities**: Logic to fuse `weight_norm` parameters and reorder tensor axes from PyTorch's NCHW/NCL to MLX's preferred NHWC/NLC layouts.
3.  **Handler Mixins**: Integration points in the `AceStepHandler` that manage the lifecycle and execution of MLX models.
4.  **Optimized Samplers**: Native MLX implementations of ODE/SDE solvers including `euler` and `heun` predictors [acestep/models/mlx/dit_generate.py:6-10]().

### 1.2. Natural Language to Code Entity Mapping

The following diagram maps high-level MLX features to their specific implementation classes and files.

**Diagram: MLX System Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Native Acceleration"]
        B["Weight Conversion"]
        C["Memory Management"]
        D["Tiled Processing"]
        E["Advanced Sampling"]
        F["DCW Correction"]
    end

    subgraph "Code Entity Space (MLX)"
        A1["MLXDiTDecoder"]
        A2["MLXAutoEncoderOobleck"]
        B1["convert_vae_weights"]
        B2["convert_and_load"]
        C1["mx.compile"]
        C2["mx.clear_cache"]
        D1["_mlx_decode_single"]
        D2["_mlx_encode_single"]
        E1["mlx_generate_diffusion"]
        E2["_mlx_apg_forward"]
        F1["apply_mlx_dcw"]
        F2["_haar_dwt_1d"]
        F3["_torch_bridge_dcw"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    D --> D1
    D --> D2
    E --> E1
    E --> E2
    F --> F1
    F --> F2
    F --> F3
```
Sources: [acestep/models/mlx/dit_model.py:62-114](), [acestep/models/mlx/dit_generate.py:103-133](), [acestep/core/generation/handler/diffusion.py:6-52](), [acestep/models/mlx/dcw_correction_mlx.py:140-149]()

---

## 2. MLX VAE Implementation

The VAE implementation provides high-performance audio-to-latent encoding and latent-to-audio decoding. It utilizes **Overlap-Discard Tiling** to process long audio sequences that would otherwise exceed unified memory limits.

### 2.1. Initialization and Compilation
The `MlxVaeInitMixin` handles the transition from a loaded PyTorch VAE to the MLX runtime. It performs the following steps:
1.  Checks for MLX availability via `mlx_available()` [acestep/core/generation/handler/mlx_vae_init.py:34-38]().
2.  Converts PyTorch weights to MLX format, fusing `weight_norm` layers [acestep/models/mlx/vae_convert.py:18-35]().
3.  Optionally converts the model to FP16 based on the `ACESTEP_MLX_VAE_FP16` environment variable [acestep/core/generation/handler/mlx_vae_init.py:48-53]().
4.  Compiles the `decode` and `encode_and_sample` functions using `mx.compile()` for graph-level optimization [acestep/core/generation/handler/mlx_vae_init.py:72-80]().

### 2.2. Overlap-Discard Tiling
To prevent memory spikes, the VAE uses a tiling strategy defined in `MlxVaeDecodeNativeMixin` and `MlxVaeEncodeNativeMixin`.

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **Decode Chunking** | `_mlx_decode_single` | Splits latents into chunks (default 512) with 64-frame overlap [acestep/core/generation/handler/mlx_vae_decode_native.py:89-105](). |
| **Encode Chunking** | `_mlx_encode_single` | Splits audio into 30-second chunks with 2-second overlap [acestep/core/generation/handler/mlx_vae_encode_native.py:106-117](). |
| **Cache Clearing** | `mx.clear_cache()` | Called every 4 chunks to release transient Metal buffers [acestep/core/generation/handler/mlx_vae_decode_native.py:122-123](). |

Sources: [acestep/core/generation/handler/mlx_vae_init.py:9-96](), [acestep/core/generation/handler/mlx_vae_decode_native.py:74-124](), [acestep/core/generation/handler/mlx_vae_encode_native.py:89-141]()

---

## 3. MLX DiT & Diffusion Loop

The MLX backend re-implements the Diffusion Transformer and the sampling loop to ensure parity with the PyTorch reference while maximizing M-series performance.

### 3.1. Native Diffusion Loop (`mlx_generate_diffusion`)
The function `mlx_generate_diffusion` replicates the scheduling and stepping logic found in the base PyTorch models [acestep/models/mlx/dit_generate.py:3-4]().
*   **Timestep Scheduling**: Supports fixed 8-step schedules for Turbo models (Shifts 1.0, 2.0, 3.0) and continuous linspace schedules for base models [acestep/models/mlx/dit_generate.py:35-100]().
*   **Adaptive Projected Guidance (APG)**: Implemented natively as `_mlx_apg_forward`, performing projection along the sequence dimension (axis 1) to match PyTorch behavior [acestep/models/mlx/dit_generate.py:103-133]().
*   **Repaint Support**: Native MLX implementation of step injection and boundary blending for in-painting tasks [acestep/models/mlx/dit_generate.py:136-167]().

### 3.2. Differential Correction in Wavelet Domain (DCW)
ACE-Step 1.5 includes a native MLX implementation of **DCW** (CVPR 2026) to mitigate SNR-t bias.
*   **Native Haar Wavelet**: MLX uses a native Haar transform (`_haar_dwt_1d`, `_haar_idwt_1d`) to avoid Python dependencies [acestep/models/mlx/dcw_correction_mlx.py:31-63]().
*   **Correction Modes**: Supports `low`, `high`, `double`, and `pix` (latent-space) correction [acestep/models/mlx/dcw_correction_mlx.py:174-191]().
*   **PyTorch Bridge**: For non-Haar wavelets (e.g., `db4`, `sym8`), a bridge (`_torch_bridge_dcw`) converts MLX arrays to PyTorch tensors, performs the DCW correction using `pytorch_wavelets` on CPU, and converts back to MLX [acestep/models/mlx/dcw_correction_mlx.py:70-137](). This ensures feature parity with the PyTorch path.
*   **Integration**: The `DiffusionMixin._mlx_run_diffusion` method calls `apply_mlx_dcw` to apply the correction during the diffusion loop [acestep/core/generation/handler/diffusion.py:160]().

Sources: [acestep/models/mlx/dit_generate.py:1-200](), [acestep/core/generation/handler/diffusion.py:9-160](), [acestep/models/mlx/dcw_correction_mlx.py:1-206]()

---

## 4. Weight Conversion Utilities

Because PyTorch and MLX use different tensor layouts and normalization implementations, a conversion layer is required.

### 4.1. VAE Weight Transformation
The `convert_vae_weights` function in `acestep/models/mlx/vae_convert.py` handles the following:
*   **Axis Swapping**: Converts PyTorch `Conv1d` weights `[out, in, K]` to MLX `[out, K, in]` [acestep/models/mlx/vae_convert.py:89-91]().
*   **ConvTranspose1d**: Maps PyTorch `[in, out, K]` to MLX `[out, K, in]` [acestep/models/mlx/vae_convert.py:86-88]().
*   **Snake1d Activation**: Flattens alpha/beta parameters from `[1, C, 1]` to `[C]` [acestep/models/mlx/vae_convert.py:106-110]().

### 4.2. Weight Norm Fusion
MLX does not natively support `weight_norm` as a wrapper. The conversion utility fuses the scale (`weight_g`) and direction (`weight_v`) into a single weight tensor:
`w = g * v / (||v|| + eps)` [acestep/models/mlx/vae_convert.py:18-34]().

Sources: [acestep/models/mlx/vae_convert.py:1-150]()

---

## 5. Execution Flow Diagram

This diagram illustrates the transition from PyTorch tensors to MLX arrays and back during a native MLX VAE decode operation.

**Diagram: MLX VAE Decode Data Flow**
```mermaid
sequenceDiagram
    participant PT as "PyTorch (AceStepHandler)"
    participant MIX as "MlxVaeDecodeNativeMixin"
    participant MX as "MLX Core (Metal)"
    participant NP as "NumPy"

    PT->>MIX: "_mlx_vae_decode(latents_torch [B, C, F])"
    MIX->>NP: "Convert to NumPy [B, F, C]"
    MIX->>MX: "mx.array(latents_np)"
    loop For each sample in Batch
        MIX->>MIX: "_mlx_decode_single()"
        MIX->>MX: "decode_fn(chunk)"
        MX->>MX: "mx.eval()"
        MIX->>MX: "mx.clear_cache()"
    end
    MIX->>MX: "mx.concatenate(decoded_parts)"
    MX->>NP: "np.array(final_audio)"
    NP->>PT: "torch.from_numpy(audio_ncl)"
```
Sources: [acestep/core/generation/handler/mlx_vae_decode_native.py:31-72](), [acestep/core/generation/handler/mlx_vae_decode_native.py:74-124]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [acestep/acestep_v15_pipeline.py](acestep/acestep_v15_pipeline.py)
- [acestep/api_server.py](acestep/api_server.py)
- [acestep/core/generation/handler/__init__.py](acestep/core/generation/handler/__init__.py)
- [acestep/core/generation/handler/generate_music.py](acestep/core/generation/handler/generate_music.py)
- [acestep/core/generation/handler/generate_music_execute.py](acestep/core/generation/handler/generate_music_execute.py)
- [acestep/core/generation/handler/generate_music_execute_test.py](acestep/core/generation/handler/generate_music_execute_test.py)
- [acestep/core/generation/handler/generate_music_request.py](acestep/core/generation/handler/generate_music_request.py)
- [acestep/core/generation/handler/generate_music_request_test.py](acestep/core/generation/handler/generate_music_request_test.py)
- [acestep/core/generation/handler/service_generate.py](acestep/core/generation/handler/service_generate.py)
- [acestep/core/generation/handler/service_generate_execute.py](acestep/core/generation/handler/service_generate_execute.py)
- [acestep/core/generation/handler/training_preset.py](acestep/core/generation/handler/training_preset.py)
- [acestep/core/generation/handler/training_preset_test.py](acestep/core/generation/handler/training_preset_test.py)
- [acestep/handler.py](acestep/handler.py)
- [acestep/inference.py](acestep/inference.py)
- [acestep/llm_backend_compat.py](acestep/llm_backend_compat.py)
- [acestep/llm_backend_compat_test.py](acestep/llm_backend_compat_test.py)
- [acestep/llm_inference.py](acestep/llm_inference.py)
- [acestep/llm_inference_cfg_fixes_test.py](acestep/llm_inference_cfg_fixes_test.py)
- [uv.lock](uv.lock)

</details>



This document provides an overview of the three main API surfaces in ACE-Step 1.5: the Python handler classes, the REST API server, and the Gradio API routes. For detailed method signatures and endpoint specifications, see the child pages:

- **[AceStepHandler API](#9.1)** — DiT model operations and audio generation
- **[LLMHandler API](#9.2)** — Language model operations and code generation  
- **[REST API Endpoints](#9.3)** — HTTP API specifications
- **[Data Structures & Models](#9.4)** — Pydantic models and configuration classes

For information about using these APIs in practice, see [Tutorials & Best Practices](#10) and [Common Patterns & Examples](#10.4).

---

## API Architecture Overview

ACE-Step 1.5 exposes three API layers that share common handler implementations:

### System Component Relationship
Title: ACE-Step 1.5 API Layer Architecture
```mermaid
graph TB
    subgraph "API Surfaces"
        CLI["acestep CLI<br/>Gradio UI"]
        API["acestep-api CLI<br/>FastAPI Server"]
        GRADIO_API["Gradio with --enable-api<br/>Hybrid Mode"]
        PYTHON["Direct Python Import<br/>Handler Classes"]
    end
    
    subgraph "Handler Layer"
        DIT_H["AceStepHandler<br/>acestep/handler.py"]
        LLM_H["LLMHandler<br/>acestep/llm_inference.py"]
        DATASET_H["DatasetHandler<br/>acestep/dataset_handler.py"]
    end
    
    subgraph "HTTP API Implementations"
        FASTAPI["api_server.py<br/>Async job queue"]
        GRADIO_ROUTES["gradio_ui/api_routes.py<br/>Direct sync execution"]
    end
    
    subgraph "Core Models"
        DIT_MODEL["DiT Model<br/>Diffusion Transformer"]
        LM_MODEL["LM Model<br/>5Hz Language Model"]
        VAE_MODEL["VAE<br/>Audio Encoder/Decoder"]
        TEXT_ENC["Text Encoder<br/>Qwen3-Embedding"]
    end
    
    CLI --> DIT_H
    CLI --> LLM_H
    CLI --> DATASET_H
    
    API --> FASTAPI
    FASTAPI --> DIT_H
    FASTAPI --> LLM_H
    
    GRADIO_API --> CLI
    GRADIO_API --> GRADIO_ROUTES
    GRADIO_ROUTES --> DIT_H
    GRADIO_ROUTES --> LLM_H
    
    PYTHON --> DIT_H
    PYTHON --> LLM_H
    PYTHON --> DATASET_H
    
    DIT_H --> DIT_MODEL
    DIT_H --> VAE_MODEL
    DIT_H --> TEXT_ENC
    
    LLM_H --> LM_MODEL
```
**Sources:** [acestep/api_server.py:1-114](), [acestep/handler.py:62-100](), [acestep/acestep_v15_pipeline.py:104-127](), [acestep/llm_inference.py:48-82]()

### Entry Points

| Entry Point | Command | Purpose | API Surface |
|------------|---------|---------|-------------|
| Gradio UI | `python -m acestep.acestep_v15_pipeline` | Interactive web interface | Python handlers via UI events |
| REST API | `python -m acestep.api_server` | Production HTTP API | FastAPI endpoints → handlers |
| Gradio + API | `acestep --enable-api` | Hybrid mode | Both UI and HTTP endpoints |
| Python Import | `from acestep.handler import AceStepHandler` | Direct programmatic use | Handler classes directly |

**Sources:** [acestep/acestep_v15_pipeline.py:144-182](), [acestep/api_server.py:1-14]()

---

## Python Handler APIs

The core functionality is encapsulated in handler classes that use a mixin-based architecture for modularity [acestep/handler.py:62-100]().

### AceStepHandler

Main class for DiT model operations. It inherits from over 30 mixins to handle initialization, audio encoding/decoding, diffusion inference, and LoRA management [acestep/handler.py:62-100](). The class orchestrates complex flows such as `generate_music`, which handles VRAM pre-flight checks [acestep/core/generation/handler/generate_music.py:105-179]() and progress estimation [acestep/core/generation/handler/generate_music_execute.py:18-56]().

Title: AceStepHandler Internal Logic Flow
```mermaid
graph LR
    subgraph "AceStepHandler"
        INIT["InitServiceMixin.initialize_service"]
        ENCODE["VaeEncodeMixin.vae_encode"]
        DECODE["VaeDecodeMixin.vae_decode"]
        INFER["DiffusionMixin.diffusion_step"]
        LORA["LoraManagerMixin.load_lora"]
        GEN_MUSIC["GenerateMusicMixin.generate_music"]
        SERVICE_GEN["ServiceGenerateMixin.service_generate"]
    end
    
    subgraph "Key Operations"
        PROCESS_AUDIO["IoAudioMixin.load_audio"]
        BUILD_INPUTS["ConditioningTextMixin.get_text_embedding"]
    end
    
    subgraph "Models"
        MODEL["self.model<br/>DiT weights"]
        VAE["self.vae<br/>Audio VAE"]
        TEXT_ENC["self.text_encoder<br/>Qwen3"]
    end
    
    INIT --> MODEL
    INIT --> VAE
    INIT --> TEXT_ENC
    
    ENCODE --> VAE
    DECODE --> VAE
    INFER --> MODEL
    LORA --> MODEL
    
    GEN_MUSIC --> SERVICE_GEN
    SERVICE_GEN --> INFER
    SERVICE_GEN --> DECODE
    SERVICE_GEN --> PROCESS_AUDIO
    SERVICE_GEN --> BUILD_INPUTS
```

**Key Responsibilities:**
- **Model Orchestration**: Manages the high-level `service_generate` pipeline [acestep/core/generation/handler/service_generate.py:21-68]().
- **Audio I/O**: Handles encoding/decoding via VAE and post-processing like normalization [acestep/inference.py:124-125]().
- **Diffusion Execution**: Manages diffusion steps, including advanced features like Differential Correction in Wavelet domain (DCW) [acestep/inference.py:145-148]() and Repaint waveform splicing [acestep/core/generation/handler/generate_music.py:15-17]().
- **Hardware Management**: Automatic batch size reduction based on VRAM availability [acestep/core/generation/handler/generate_music_request.py:72-72]() and support for Apple Silicon via MLX [acestep/handler.py:165-176]().

**See [AceStepHandler API](#9.1) for detailed method documentation.**

**Sources:** [acestep/handler.py:62-176](), [acestep/core/generation/handler/generate_music.py:51-179](), [acestep/core/generation/handler/service_generate.py:13-85](), [acestep/inference.py:124-125](), [acestep/core/generation/handler/generate_music_execute.py:18-56](), [acestep/core/generation/handler/generate_music_request.py:72-72]()

### LLMHandler

Main class for 5Hz Language Model operations. Handles initialization, constrained decoding, and two-phase generation (CoT + codes) [acestep/llm_inference.py:48-52]().

Title: LLMHandler Generation Pipeline
```mermaid
graph LR
    subgraph "LLMHandler"
        INIT_LLM["LLMHandler.initialize"]
        GEN["generate_with_stop_condition"]
        CONSTRAINED["_setup_constrained_processor"]
    end
    
    subgraph "Backend Support"
        VLLM["_initialize_5hz_lm_vllm<br/>nano-vllm backend"]
        PT["_load_pytorch_model<br/>PyTorch backend"]
        MLX["_load_mlx_model<br/>Apple Silicon"]
    end
    
    subgraph "Generation Phases"
        COT["Phase 1: CoT<br/>Metadata reasoning"]
        CODES["Phase 2: Codes<br/>Audio code synthesis"]
    end
    
    subgraph "Components"
        LLM_MODEL["self.llm<br/>LM Weights"]
        TOKENIZER["self.llm_tokenizer<br/>AutoTokenizer"]
        PROC["MetadataConstrainedLogitsProcessor"]
    end
    
    INIT_LLM --> VLLM
    INIT_LLM --> PT
    INIT_LLM --> MLX
    
    GEN --> COT
    COT --> CODES
    
    COT --> PROC
    CODES --> PROC
```

**Key Responsibilities:**
- **Multi-backend Support**: Initialization via vLLM (nano-vllm), PyTorch, or MLX [acestep/llm_inference.py:56-82]().
- **Compatibility Guards**: Pre-flight checks for Python version compatibility with vLLM on Linux [acestep/llm_inference.py:36-45]().
- **Constrained Decoding**: Uses `MetadataConstrainedLogitsProcessor` to ensure valid music metadata generation [acestep/llm_inference.py:73-74]().
- **Two-phase Reasoning**: Implements Chain-of-Thought reasoning, separating metadata planning from audio code generation [acestep/llm_inference.py:51-51]().

**See [LLMHandler API](#9.2) for detailed method documentation.**

**Sources:** [acestep/llm_inference.py:48-158](), [acestep/llm_inference.py:36-45]()

---

## REST API Server

The FastAPI server (`acestep/api_server.py`) provides HTTP endpoints for programmatic access with an asynchronous job queuing system [acestep/api_server.py:1-14]().

### API Server Architecture

Title: REST API Job Lifecycle
```mermaid
graph TB
    subgraph "HTTP Endpoints"
        RELEASE["POST /release_task"]
        QUERY["POST /query_result"]
        SAMPLE["POST /create_random_sample"]
        FORMAT["POST /format_input"]
    end
    
    subgraph "Job Management"
        QUEUE["asyncio.Queue<br/>job_queue"]
        STORE["_JobStore<br/>In-memory state"]
        WORKER["_queue_worker<br/>Background task"]
    end
    
    subgraph "Processing"
        RUN_JOB["run_one_job_runtime"]
        BLOCKING_GEN["run_blocking_generate"]
    end
    
    subgraph "Core Handlers"
        DIT_H["AceStepHandler"]
        LLM_H["LLMHandler"]
    end
    
    RELEASE --> QUEUE
    QUEUE --> WORKER
    WORKER --> RUN_JOB
    
    RUN_JOB --> BLOCKING_GEN
    BLOCKING_GEN --> DIT_H
    BLOCKING_GEN --> LLM_H
    
    QUERY --> STORE
```

**Key Features:**
- **Async Job Queue**: Handles concurrent requests by queuing tasks [acestep/api_server.py:188-195]().
- **Result Caching**: Stores generated audio and metadata for up to 7 days [acestep/api_server.py:109-110]().
- **Multi-Model Routing**: Can select between multiple loaded DiT checkpoints [acestep/api_server.py:44-44]().
- **Authentication**: Supports API Key verification via headers or request bodies [acestep/api_server.py:61-65]().

**Important:** The server uses an in-memory queue and should be run with `workers=1` to ensure consistency [acestep/api_server.py:13-14]().

**See [REST API Endpoints](#9.3) for endpoint specifications and schemas.**

**Sources:** [acestep/api_server.py:1-114](), [acestep/api_server.py:188-204]()

---

## Request/Response Patterns

### Standard Response Wrapper

All API endpoints wrap their output in a standard JSON structure:

```json
{
    "data": { ... },
    "code": 200,
    "error": null,
    "timestamp": 1715846400000,
    "extra": null
}
```
**Sources:** [acestep/api_server.py:120-128]()

### Core Data Structures

The inference pipeline relies on several high-level dataclasses to manage parameters:

| Dataclass | Purpose | File Reference |
|-----------|---------|----------------|
| `GenerationParams` | Comprehensive configuration for music generation (task type, lyrics, metadata, DiT settings) | [acestep/inference.py:56-109]() |
| `GenerationConfig` | Runtime settings like batch size and audio format | [acestep/inference.py:180-198]() |
| `GenerationResult` | Encapsulates output audio paths and generation metadata | [acestep/inference.py:201-218]() |

**See [Data Structures & Models](#9.4) for complete specifications.**

**Sources:** [acestep/inference.py:56-109](), [acestep/inference.py:180-198](), [acestep/inference.py:201-218]()

---

## Performance & Optimization

### GPU Memory Management
The API supports automatic offloading to CPU for hardware with limited VRAM [acestep/handler.py:134-135](). The system also implements a `_vram_preflight_check` to ensure sufficient headroom for diffusion activations before execution [acestep/core/generation/handler/generate_music.py:105-179]().

### Hardware Acceleration
- **CUDA/XPU**: Optimized via `nano-vllm` for the LM and Triton/FlashAttention for the DiT.
- **Apple Silicon (MLX)**: Native MLX implementations for both DiT and VAE are available for macOS users [acestep/handler.py:165-176]().
- **Platform-Specific Backends**: The `LLMHandler` automatically selects the best backend (vLLM, PT, or MLX) based on hardware [acestep/llm_inference.py:61-61]().

**Sources:** [acestep/handler.py:134-176](), [acestep/core/generation/handler/generate_music.py:105-179](), [acestep/llm_inference.py:56-82]()

---

For detailed method signatures and usage examples, proceed to the child pages:
- **[AceStepHandler API](#9.1)**
- **[LLMHandler API](#9.2)**
- **[REST API Endpoints](#9.3)**
- **[Data Structures & Models](#9.4)**

---

# Page: AceStepHandler API

# AceStepHandler API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [acestep/acestep_v15_pipeline.py](acestep/acestep_v15_pipeline.py)
- [acestep/api_server.py](acestep/api_server.py)
- [acestep/core/generation/handler/__init__.py](acestep/core/generation/handler/__init__.py)
- [acestep/core/generation/handler/generate_music.py](acestep/core/generation/handler/generate_music.py)
- [acestep/core/generation/handler/generate_music_execute.py](acestep/core/generation/handler/generate_music_execute.py)
- [acestep/core/generation/handler/generate_music_execute_test.py](acestep/core/generation/handler/generate_music_execute_test.py)
- [acestep/core/generation/handler/generate_music_request.py](acestep/core/generation/handler/generate_music_request.py)
- [acestep/core/generation/handler/generate_music_request_test.py](acestep/core/generation/handler/generate_music_request_test.py)
- [acestep/core/generation/handler/service_generate.py](acestep/core/generation/handler/service_generate.py)
- [acestep/core/generation/handler/service_generate_execute.py](acestep/core/generation/handler/service_generate_execute.py)
- [acestep/core/generation/handler/training_preset.py](acestep/core/generation/handler/training_preset.py)
- [acestep/core/generation/handler/training_preset_test.py](acestep/core/generation/handler/training_preset_test.py)
- [acestep/handler.py](acestep/handler.py)
- [acestep/inference.py](acestep/inference.py)
- [acestep/llm_backend_compat.py](acestep/llm_backend_compat.py)
- [acestep/llm_backend_compat_test.py](acestep/llm_backend_compat_test.py)
- [acestep/llm_inference.py](acestep/llm_inference.py)
- [acestep/llm_inference_cfg_fixes_test.py](acestep/llm_inference_cfg_fixes_test.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page provides a complete API reference for the `AceStepHandler` class, the core business logic handler for DiT (Diffusion Transformer) model operations in ACE-Step 1.5. The handler encapsulates all data processing, model inference, and audio generation workflows through a mixin-based architecture.

**Sources:** [acestep/handler.py:1-4](), [acestep/handler.py:62-101]()

---

## Class Overview & Mixin Architecture

The `AceStepHandler` class uses a modular mixin architecture to decompose complex generation logic into manageable components. It inherits from over 30 specialized mixin classes defined in `acestep/core/generation/handler/`.

### Core Mixin Categories

| Category | Key Mixins | Role |
|:---|:---|:---|
| **Orchestration** | `GenerateMusicMixin`, `ServiceGenerateMixin` | Top-level flow control for generation requests. |
| **Data Prep** | `BatchPrepMixin`, `ConditioningBatchMixin`, `PaddingMixin`, `ServiceGenerateRequestMixin` | Input normalization and tensor batch assembly. |
| **Diffusion** | `DiffusionMixin`, `ServiceGenerateExecuteMixin` | Core diffusion loop, sampling, and progress estimation. |
| **Audio I/O** | `IoAudioMixin`, `VaeEncodeMixin`, `VaeDecodeMixin` | Audio loading, processing, and VAE encoding/decoding. |
| **Post-Process** | `LyricTimestampMixin`, `LyricScoreMixin`, `ServiceGenerateOutputsMixin` | Alignment-based LRC generation, quality scoring, and result formatting. |
| **Accelerators** | `MlxDitInitMixin`, `MlxVaeInitMixin` | Native Apple Silicon (MLX) support. |

**Sources:** [acestep/handler.py:62-100](), [acestep/core/generation/handler/__init__.py:3-79]()

### System Data Flow: Input to Audio

The following diagram bridges the **Natural Language Space** (prompts/lyrics) to the **Code Entity Space** (tensors/mixins) within the handler.

```mermaid
graph TB
    subgraph "Input Space"
        PROMPT["caption: 'Epic Rock'"]
        LYR["lyrics: 'Hello World'"]
        TASK["task_type: 'text2music'"]
    end

    subgraph "AceStepHandler Orchestration"
        GM["generate_music()"]
        SGM["service_generate()"]
    end

    subgraph "Code Entity Space (Mixins)"
        REQ_MIX["ServiceGenerateRequestMixin<br/>_normalize_service_generate_inputs()"]
        BATCH_MIX["BatchPrepMixin<br/>_prepare_batch()"]
        DIFF_MIX["DiffusionMixin<br/>model.generate_audio()"]
        VAE_MIX["VaeDecodeMixin<br/>tiled_decode()"]
        OUT_MIX["ServiceGenerateOutputsMixin<br/>_format_service_outputs()"]
    end

    PROMPT --> GM
    LYR --> GM
    TASK --> GM
    
    GM --> SGM
    SGM --> REQ_MIX
    REQ_MIX --> BATCH_MIX
    BATCH_MIX --> DIFF_MIX
    DIFF_MIX --> VAE_MIX
    VAE_MIX --> OUT_MIX
    
    OUT_MIX --> OUT["Audio Tensor [2, Samples]"]
```

**Sources:** [acestep/handler.py:62-100](), [acestep/core/generation/handler/service_generate.py:21-155](), [acestep/core/generation/handler/generate_music_request.py:36-131]()

---

## Core Generation API

### `generate_music()`

This is the primary high-level entry point for generating music. It coordinates request validation, VRAM checks, service execution, and audio decoding.

**Signature:**
[acestep/core/generation/handler/generate_music.py:180-211]()
```python
def generate_music(
    self,
    captions: str,
    lyrics: str,
    # ... metadata and sampling params ...
    task_type: str = "text2music",
    progress=None
) -> Dict[str, Any]:
```

**Key Internal Flow:**
1. **Validation**: Calls `_validate_generate_music_readiness()` to ensure models are loaded. [acestep/core/generation/handler/generate_music_request.py:29-39]()
2. **VRAM Pre-flight**: Checks if sufficient GPU memory is available for the requested batch and duration. [acestep/core/generation/handler/generate_music.py:105-178]()
3. **Execution**: Invokes `_run_generate_music_service_with_progress()` which wraps the CUDA work in a monitored thread with a timeout (default 600s). [acestep/core/generation/handler/generate_music_execute.py:18-41](), [acestep/core/generation/handler/generate_music_execute.py:115-128]()
4. **Decoding**: Uses `tiled_decode()` to convert latents to audio waveforms without OOM. [acestep/handler.py:93-94]()

**Sources:** [acestep/core/generation/handler/generate_music.py:180-250](), [acestep/core/generation/handler/generate_music_request.py:29-39](), [acestep/core/generation/handler/generate_music_execute.py:9-12]()

---

### `service_generate()`

A lower-level orchestration method used by `generate_music()` and the REST API. It handles the transition from raw inputs to model-ready tensors.

**Signature:**
[acestep/core/generation/handler/service_generate.py:21-53]()
```python
@torch.inference_mode()
def service_generate(self, captions, lyrics, ...):
```

**Implementation Details:**
- **Input Normalization**: Uses `_normalize_service_generate_inputs()` from `ServiceGenerateRequestMixin` to handle scalar vs. list inputs and clamp batch sizes (max 8). [acestep/core/generation/handler/service_generate_request.py:36-75]()
- **Batch Assembly**: Calls `_prepare_batch()` to construct the conditioning dictionary. [acestep/core/generation/handler/service_generate.py:108-124]()
- **Diffusion Execution**: Calls `_execute_service_generate_diffusion()` to run the DiT forward passes. [acestep/core/generation/handler/service_generate.py:147-155]()

**Sources:** [acestep/core/generation/handler/service_generate.py:21-155](), [acestep/core/generation/handler/service_generate_request.py:12-75]()

---

## Training Preset Management

The `TrainingPresetMixin` provides functionality to hot-swap model states for supervised fine-tuning (SFT) or LoRA training.

### `switch_to_training_preset()`

This method reinitializes the service with quantization disabled to ensure weight gradients can be calculated correctly during training.

**Signature:**
[acestep/core/generation/handler/training_preset.py:9-17]()
```python
def switch_to_training_preset(self) -> Tuple[str, bool]:
```

**Behavior:**
- **Short-circuit**: Returns immediately if `self.quantization` is already `None`. [acestep/core/generation/handler/training_preset.py:18-19]()
- **Reinitialization**: Uses `self.last_init_params` to trigger a new `initialize_service` call with `quantization=None`. [acestep/core/generation/handler/training_preset.py:24-38]()

**Sources:** [acestep/core/generation/handler/training_preset.py:1-41]()

---

## Padding and Repainting Logic

The `PaddingMixin` handles the temporal alignment for `repaint` and `lego` tasks, especially when "outpainting" (generating beyond the original audio boundaries).

```mermaid
graph LR
    subgraph "Code Entity: PaddingMixin.prepare_padding_info()"
        SRC["Source Audio<br/>(30s)"]
        PARAMS["repainting_start: -5.0<br/>repainting_end: 35.0"]
        
        PAD_L["Left Padding<br/>(5s silence)"]
        PAD_R["Right Padding<br/>(5s silence)"]
        
        TENSOR["padded_target_wavs<br/>(40s tensor)"]
    end
    
    SRC --> PAD_L
    SRC --> PAD_R
    PARAMS --> PAD_L
    PARAMS --> PAD_R
    PAD_L --> TENSOR
    PAD_R --> TENSOR
```

**Implementation:**
- Calculates `left_padding_duration` and `right_padding_duration` based on negative start times or end times exceeding source duration. [acestep/core/generation/handler/padding_utils.py:42-48]()
- Uses `torch.nn.functional.pad` to extend the source audio with silence. [acestep/core/generation/handler/padding_utils.py:54-60]()
- Adjusts the `repainting_start_batch` coordinates to account for the added padding. [acestep/core/generation/handler/padding_utils.py:110-114]()

**Sources:** [acestep/core/generation/handler/padding_utils.py:14-154]()

---

## Audio Saving and Normalization

The `AudioSaver` class (used by the handler) provides standardized audio export with peak normalization.

| Method | Role | Implementation |
|:---|:---|:---|
| `normalize_audio` | Peak Normalization | Calculates peak amplitude and applies gain to reach `target_db`. [acestep/audio_utils.py:72-110]() |
| `apply_fade` | Audio Fading | Applies linear ramps to the start/end of the tensor. [acestep/audio_utils.py:25-69]() |
| `save_audio` | File Export | Supports FLAC, WAV, MP3, OPUS, and AAC via `torchaudio` and `ffmpeg`. [acestep/audio_utils.py:193-210]() |
| `_save_mp3` | MP3 Encoding | Uses `libmp3lame` via `subprocess` to ensure high-quality ABR/CBR encoding. [acestep/audio_utils.py:134-186]() |

**Sources:** [acestep/audio_utils.py:1-210]()

---

## Technical Configuration Reference

### VRAM Pre-flight Constants
The handler uses hardcoded VRAM estimates to prevent OOM before starting the heavy diffusion process.

- **XL Base Model**: ~0.6 GB per batch item (normalized to 60s). [acestep/core/generation/handler/generate_music.py:150-153]()
- **Safety Margin**: 1.0 GB reserved for OS and UI overhead. [acestep/core/generation/handler/generate_music.py:153]()
- **CFG Factor**: Activation memory doubles when `guidance_scale > 1.0`. [acestep/core/generation/handler/generate_music.py:145-149]()

**Sources:** [acestep/core/generation/handler/generate_music.py:105-178]()

### Default Parameters
- **Sample Rate**: 48,000 Hz. [acestep/handler.py:121]()
- **Latent Rate**: 25 Hz (DiT operations). [acestep/core/generation/handler/service_generate_execute.py:39-40]()
- **Max Batch Size**: 8 songs. [acestep/core/generation/handler/service_generate_request.py:12]()
- **Timeout**: 600 seconds (configurable via `ACESTEP_GENERATION_TIMEOUT`). [acestep/core/generation/handler/generate_music_execute.py:9-12]()

**Sources:** [acestep/handler.py:103-176](), [acestep/core/generation/handler/service_generate_request.py:12-13]()

---

# Page: LLMHandler API

# LLMHandler API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [acestep/acestep_v15_pipeline.py](acestep/acestep_v15_pipeline.py)
- [acestep/api_server.py](acestep/api_server.py)
- [acestep/core/generation/handler/__init__.py](acestep/core/generation/handler/__init__.py)
- [acestep/core/generation/handler/memory_utils.py](acestep/core/generation/handler/memory_utils.py)
- [acestep/core/generation/handler/training_preset.py](acestep/core/generation/handler/training_preset.py)
- [acestep/core/generation/handler/training_preset_test.py](acestep/core/generation/handler/training_preset_test.py)
- [acestep/gpu_config.py](acestep/gpu_config.py)
- [acestep/handler.py](acestep/handler.py)
- [acestep/llm_backend_compat.py](acestep/llm_backend_compat.py)
- [acestep/llm_backend_compat_test.py](acestep/llm_backend_compat_test.py)
- [acestep/llm_inference.py](acestep/llm_inference.py)
- [acestep/llm_inference_cfg_fixes_test.py](acestep/llm_inference_cfg_fixes_test.py)
- [uv.lock](uv.lock)

</details>



This page provides a complete API reference for the `LLMHandler` class, which manages all Language Model operations in ACE-Step 1.5. The `LLMHandler` enables 5Hz audio code generation through a two-phase process: Chain-of-Thought (CoT) reasoning phase generating musical metadata, followed by an audio code generation phase that produces semantic audio codes.

**Scope**: This document covers the public API and internal workings of `LLMHandler`, including initialization, backend management, generation methods, and the FSM-based constrained decoding system which ensures valid token generation.

---

## Class Overview

The `LLMHandler` encapsulates all the logic related to language model interaction for ACE-Step. Its responsibilities include loading and managing different LM backends (`vllm`, `pt`, and `mlx`), preparing and running generation phases, applying constrained decoding via a Finite State Machine (FSM) to ensure semantic correctness of generated tokens, and handling interruptions like EOS tokens with proper stopping conditions.

```mermaid
graph TB
  subgraph "LLMHandler Initialization"
    INIT["LLMHandler.__init__()"]
    INIT --> INITIALIZE["LLMHandler.initialize()"]
    INITIALIZE --> BACKEND_SELECTION{"Select Backend"}
    BACKEND_SELECTION -->|Windows CUDA with Triton| VLLM["_initialize_5hz_lm_vllm()"]
    BACKEND_SELECTION -->|Fallback or CPU| PYTORCH["_load_pytorch_model()"]
    BACKEND_SELECTION -->|Apple Silicon| MLX["_initialize_mlx_model()"]
  end

  subgraph "Generation Pipeline"
    GEN_START["generate_with_stop_condition()"]
    GEN_START --> BUILD_PROMPT_1["build_formatted_prompt()"]
    BUILD_PROMPT_1 --> GEN_PHASE_1["generate_from_formatted_prompt() (CoT phase)"]
    GEN_PHASE_1 --> PARSE_META["_parse_metadata_from_cot()"]
    PARSE_META --> BUILD_PROMPT_2["build_formatted_prompt_with_cot()"]
    BUILD_PROMPT_2 --> GEN_PHASE_2["generate_from_formatted_prompt() (Token phase)"]
    GEN_PHASE_2 --> FSM_PROCESSOR["MetadataConstrainedLogitsProcessor (constrained decoding)"]
    FSM_PROCESSOR --> SAMPLER["Sampling Loop and Token Selection"]
  end
```

Sources: [acestep/llm_inference.py:48-90](), [acestep/llm_inference.py:311-404](), [acestep/llm_inference.py:869-1213]()

---

## Initialization & Backend Management

### Constructor: `__init__`

```python
def __init__(self, persistent_storage_path: Optional[str] = None)
```

- Initializes internal state members:
  - `llm`, `llm_tokenizer`: Stores the loaded LM and tokenizer instance.
  - Flags for initialization status, backend type, device, dtype.
  - Persistent storage path (enables HuggingFace Space cache).
  - Constrained decoding processor (`MetadataConstrainedLogitsProcessor`).
  - MLX model references for Apple Silicon backend.
  - Flags for legacy CFG prompt compatibility.
- No model is loaded at construction; initialization happens in `.initialize()`. [acestep/llm_inference.py:56-90]()

### Method: `initialize`

```python
def initialize(
    self,
    checkpoint_dir: str,
    lm_model_path: str,
    backend: str = "vllm",
    device: str = "auto",
    offload_to_cpu: bool = False,
    dtype: Optional[torch.dtype] = None,
) -> Tuple[str, bool]
```

- Loads the LM weights and tokenizer based on the selected backend.
- Backend selection:
  - Attempts to use `vllm` if available and compatible.
  - Falls back to `pt` (standard PyTorch) backend if `vllm` is unavailable or forbidden (e.g., on Windows without Triton).
  - Uses `mlx` backend on macOS Apple Silicon if selected.
- Checks platform-specific compatibility (e.g., Windows+CUDA+Triton).
- Retrieves GPU memory info to tune KV cache size for vLLM.
- Instantiates or resets the FSM constrained decoding processor.
- Sets device, dtype, and offload flags.
- Returns a status message and a boolean flag indicating success. [acestep/llm_inference.py:311-404](), [acestep/llm_backend_compat.py:9-36]()

---

## Generation Methods

### `generate_with_stop_condition`

```python
def generate_with_stop_condition(
    self,
    caption: str,
    lyrics: str,
    cfg_scale: float = 2.5,
    temperature: float = 0.85,
    negative_prompt: str = "",
    top_k: int | None = None,
    top_p: float | None = None,
    repetition_penalty: float = 1.0,
    infer_type: str = "dit",
    progress: callable | None = None,
) -> Tuple[str, str]
```

This is the primary high-level API to generate audio code sequences with intermediate reasoning:

1. **Phase 1 (CoT Phase)** - Chain-of-Thought text generation:
   - Builds a prompt using `build_formatted_prompt()`.
   - Generates text metadata describing musical attributes, styles, instruments, duration, BPM etc.
   - Uses `.generate_from_formatted_prompt()` with `cfg_scale=1.0` forcibly to avoid distortion caused by classifier-free guidance during reasoning.
   - Parses the metadata from the reasoning output with `_parse_metadata_from_cot()`.

2. **Phase 2 (Audio Code Generation Phase)**:
   - Builds a new prompt conditional on Phase 1 metadata with `build_formatted_prompt_with_cot()`.
   - Produces sequences of audio code tokens representing the desired music.
   - Applies token-level constraints by integrating a `MetadataConstrainedLogitsProcessor` that masks logits according to metadata FSM state.

The method supports progress callbacks and allows customization of generation parameters like temperature, top-k, top-p sampling, and repetition penalty.

The two-phase separation allows the LM to reason about musical semantics before generating the actual symbolic audio tokens.

### `generate_from_formatted_prompt`

```python
def generate_from_formatted_prompt(
    self,
    formatted_prompt: str,
    *,
    temperature: float = 0.85,
    cfg_scale: float = 2.5,
    negative_prompt: str = "",
    top_k: int | None = None,
    top_p: float | None = None,
    repetition_penalty: float = 1.0,
    max_new_tokens: int = 1024,
    stopping_tag: str = STOP_REASONING_TAG,
    generation_phase: str = "token",
    forced_bos_token_id: int | None = None,
    progress_callback: callable | None = None,
) -> str
```

- Core generation method used internally for both CoT and audio code phases.
- Encodes the prompt and initiates iterative token generation until stopping conditions (EOS token or stopping tag) are met.
- Applies classifier-free guidance with configurable strength `cfg_scale`.
- Applies constrained decoding by forwarding token logits through the `MetadataConstrainedLogitsProcessor`.
- Supports streaming generation through backends that allow token-wise callbacks.
- Returns the generated string sequence.

### Constrained Decoding with FSM

Key to the generation correctness is the use of a Finite State Machine to enforce valid sequencing of audio codes and metadata tokens. This FSM is embodied by `MetadataConstrainedLogitsProcessor`:

- Intercepts raw logits output from the LM.
- Applies a mask to invalidate non-audio code tokens not allowed in the current state.
- Enforces constraints based on musical metadata fields (duration, BPM, key, instrument indices etc.).
- Prevents invalid or out-of-context token generations by assigning -inf logits to forbidden tokens before sampling.
- Ensures generated sequences are syntactically correct and semantically consistent with metadata.

### Pipeline Overview Mermaid Diagram

```mermaid
graph LR
  subgraph "Generation Workflow"
    CAPTION["Input Caption + Lyrics"]
    BUILD_P1["build_formatted_prompt()"]
    GEN_P1["generate_from_formatted_prompt() (CoT phase)"]
    PARSE_META["_parse_metadata_from_cot()"]
    BUILD_P2["build_formatted_prompt_with_cot()"]
    GEN_P2["generate_from_formatted_prompt() (Audio Codes)"]
    FSM_PROC["MetadataConstrainedLogitsProcessor"]
    TOKEN_SAMPLING["Sampling"]
    RESULT["Output Audio Codes"]
  end

  CAPTION --> BUILD_P1 --> GEN_P1 --> PARSE_META --> BUILD_P2 --> GEN_P2
  GEN_P2 --> FSM_PROC --> TOKEN_SAMPLING --> RESULT
```

Sources: [acestep/llm_inference.py:870-1070](), [acestep/constrained_logits_processor.py:40-90]()

---

## Configuration Options and Flags

- **`backend`**: Choice of inference backend (`vllm`, `pt`, `mlx`)
- **`device`**: Computation device identifier (`cpu`, `cuda`, `mps`, `xpu`, or automatic selection)
- **`offload_to_cpu`**: Flag to offload model weights or cache to CPU to reduce GPU VRAM usage
- **`use_legacy_cfg_prompt`**: Toggle to use older prefix-style prompts for classifier-free guidance (for comparisons)
- **`max_model_len`**: Maximum context length for LM sequences; typically 4096 tokens
- **`disable_tqdm`**: Whether to disable progress bars on generation
- **`persistent_storage_path`**: Path to cache or persistent files (used on HuggingFace Spaces and similar)

---

## Memory and Resource Management

The `LLMHandler` provides robust resource control:

- `unload()`: Fully frees the LM weights, tokenizer, and constrained decoder to free VRAM and CPU memory.
- `_clear_accelerator_cache()`: Synchronizes and clears cached memory on CUDA, MPS, and XPU devices.
- Graceful fallback between backends with memory and capability detection.

---

## Error Handling and Compatibility

- Contains backend preflight checks (e.g., Triton presence on Windows for `vllm`).
- Logs friendly warnings and falls back to CPU or PyTorch backend if GPU/`vllm` requirements fail.
- Supports detection of incompatible platform or unavailable hardware features.

---

## Summary Table of Core Public Methods

| Method                         | Description                                    | Key Args/Notes                    | Source Location                    |
|-------------------------------|-----------------------------------------------|----------------------------------|----------------------------------|
| `__init__`                    | Constructor, initializes default state        | Optional persistent storage path | [llm_inference.py:56-90]()        |
| `initialize`                  | Load model and tokenizer, select backend      | checkpoint_dir, lm_model_path, backend, device | [llm_inference.py:311-404]()    |
| `unload`                     | Clears all loaded weights and tokenizer       | None                             | [llm_inference.py:125-156]()      |
| `generate_with_stop_condition` | Main 2-phase generation: reasoning + codes   | caption, lyrics, cfg_scale, temperature, etc. | [llm_inference.py:870-1070]()    |
| `generate_from_formatted_prompt` | Low-level generation given a prepared prompt | formatted_prompt, cfg_scale, temperature, max tokens | [llm_inference.py:890-1130]()     |

Sources: [acestep/llm_inference.py:50-150](), [acestep/llm_inference.py:870-1213]()

---

## Relationship Diagram: Natural Language to Code Entities

```mermaid
flowchart LR
  NL["Natural Language Input"] -->|User provides caption + lyrics| UI_Layer["Gradio UI / REST API"]
  UI_Layer -->|Calls| LLM_API["LLMHandler.generate_with_stop_condition()"]

  subgraph "LLM Generation"
    LLM_API --> P1_Prompt["build_formatted_prompt()"]
    P1_Prompt --> P1_Gen["generate_from_formatted_prompt() - Phase 1 (CoT)"]
    P1_Gen --> ParseMeta["_parse_metadata_from_cot()"]
    ParseMeta --> P2_Prompt["build_formatted_prompt_with_cot()"]
    P2_Prompt --> P2_Gen["generate_from_formatted_prompt() - Phase 2 (Audio Codes)"]
    P2_Gen --> FSM["MetadataConstrainedLogitsProcessor"]
    FSM --> Sampler["Token Sampling Loop"]
    Sampler --> Tokens["Generated Audio Code Tokens"]
  end

  Tokens -->|Passed to| AceStepHandler["AceStepHandler (DiT synthesis)"]
  AceStepHandler --> AudioOutput["Synthesized music audio output"]
```

This diagram shows how the `LLMHandler` translates natural language inputs into audio code tokens that the diffusion model (`AceStepHandler`) subsequently synthesizes.

Sources: [acestep/llm_inference.py:48-150](), [acestep/handler.py:62-176]()

---

## Notes on Backend Selection and Device Compatibility

- `vllm` (nano-vLLM) offers fastest GPU inference on recent CUDA hardware and Linux.
- `pt` (PyTorch backend) is the fall-back, supports CPU and GPU but usually slower.
- `mlx` backend is specific for Apple Silicon (macOS MPS) with native acceleration and limited model compatibility.
- `LLMHandler.initialize()` handles these selections gracefully including fallback and logging.

Sources: [acestep/llm_inference.py:310-404](), [acestep/gpu_config.py:30-80]()

---

# Summary

The `LLMHandler` is a core component bridging textual prompt reasoning and semantic audio token generation for ACE-Step. It implements a robust two-phase generation strategy enforcing metadata constraints through FSM-based decoding, supports multiple backends for hardware flexibility, and offers detailed resource and initialization management.

All generation parameters, backend, and device options can be finely controlled via configuration arguments. This makes the class highly adaptable to diverse environments and use cases within ACE-Step’s hybrid LM+DiT architecture.

---

# Appendix: Key Constants Used in LLMHandler

| Constant                              | Purpose                                         | Defined In                      |
|-------------------------------------|------------------------------------------------|--------------------------------|
| `STOP_REASONING_TAG = "</think>"`   | Special token indicating end of reasoning phase | [acestep/llm_inference.py:50-53]() |
| `DEFAULT_LM_INSTRUCTION`             | Default prefix instruction prompt for the LM   | [acestep/constants.py:20-30]()  |
| `DEFAULT_LM_REWRITE_INSTRUCTION`     | Instruction for rewriting or prompting LMs     | [acestep/constants.py:35-40]()  |
| `VRAM_SAFE_FREE_GB`                  | VRAM threshold for enabling LM backend          | [acestep/gpu_config.py:30-180]() |

Sources: [acestep/constants.py](), [acestep/llm_inference.py:20-30](), [acestep/gpu_config.py:30-180]()

---

# References

- **acestep/llm_inference.py**  
- **acestep/llm_backend_compat.py**  
- **acestep/constrained_logits_processor.py**  
- **acestep/gpu_config.py**  
- **acestep/handler.py**

---

End of LLMHandler API documentation.

---

# Page: REST API Endpoints

# REST API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/api/http/query_result_route.py](acestep/api/http/query_result_route.py)
- [acestep/api/http/query_result_route_http_test.py](acestep/api/http/query_result_route_http_test.py)
- [acestep/api/http/query_result_service.py](acestep/api/http/query_result_service.py)
- [acestep/api/http/release_task_audio_paths.py](acestep/api/http/release_task_audio_paths.py)
- [acestep/api/http/release_task_audio_paths_test.py](acestep/api/http/release_task_audio_paths_test.py)
- [acestep/api/http/release_task_models.py](acestep/api/http/release_task_models.py)
- [acestep/api/http/release_task_models_test.py](acestep/api/http/release_task_models_test.py)
- [acestep/api/http/release_task_param_parser.py](acestep/api/http/release_task_param_parser.py)
- [acestep/api/http/release_task_param_parser_test.py](acestep/api/http/release_task_param_parser_test.py)
- [acestep/api/http/release_task_request_builder.py](acestep/api/http/release_task_request_builder.py)
- [acestep/api/http/release_task_request_builder_test.py](acestep/api/http/release_task_request_builder_test.py)
- [acestep/api/job_analysis_runtime.py](acestep/api/job_analysis_runtime.py)
- [acestep/api/job_analysis_runtime_test.py](acestep/api/job_analysis_runtime_test.py)
- [acestep/api/jobs/local_cache_updates.py](acestep/api/jobs/local_cache_updates.py)
- [acestep/api/jobs/local_cache_updates_test.py](acestep/api/jobs/local_cache_updates_test.py)
- [acestep/core/generation/handler/conditioning_text.py](acestep/core/generation/handler/conditioning_text.py)
- [acestep/ui/gradio/api/api_routes_resource_test.py](acestep/ui/gradio/api/api_routes_resource_test.py)
- [acestep/ui/gradio/events/results/generation_task_type.py](acestep/ui/gradio/events/results/generation_task_type.py)
- [acestep/ui/gradio/events/results/generation_task_type_test.py](acestep/ui/gradio/events/results/generation_task_type_test.py)
- [docs/en/API.md](docs/en/API.md)
- [docs/en/GRADIO_GUIDE.md](docs/en/GRADIO_GUIDE.md)
- [docs/en/INFERENCE.md](docs/en/INFERENCE.md)
- [docs/en/ace_step_musicians_guide.md](docs/en/ace_step_musicians_guide.md)
- [docs/ja/API.md](docs/ja/API.md)
- [docs/ja/GRADIO_GUIDE.md](docs/ja/GRADIO_GUIDE.md)
- [docs/ja/INFERENCE.md](docs/ja/INFERENCE.md)
- [docs/zh/API.md](docs/zh/API.md)
- [docs/zh/GRADIO_GUIDE.md](docs/zh/GRADIO_GUIDE.md)
- [docs/zh/INFERENCE.md](docs/zh/INFERENCE.md)

</details>



This page provides detailed reference documentation for all REST API endpoints exposed by the ACE-Step 1.5 server. The REST API enables programmatic access to music generation, job management, and utility functions through HTTP requests.

For general API server architecture and job management internals, see [API Overview & Authentication](#4.2.1). For job lifecycle and queuing mechanisms, see [Job Management & Queuing](#4.2.3). For Gradio-based API endpoints (different from this standalone REST server), see [Gradio Web UI](#4.1).

## API Server Overview

The ACE-Step REST API is implemented using FastAPI and serves as a standalone server running on port 8001 (default). The server provides asynchronous job processing with in-memory queue management and persistent result storage.

**Key Components:**
- **FastAPI Application**: Main web framework providing routing and request handling. [acestep/api_server.py:33-33]()
- **Job Store**: In-memory job tracking with automatic cleanup (`_JobStore`). [acestep/api/jobs/store.py:37-37]()
- **Worker Tasks**: Background workers for async job execution. [acestep/api/worker_runtime.py:1-40]()
- **Handler Integration**: Direct integration with `AceStepHandler` and `LLMHandler`. [acestep/api_server.py:87-88]()

**Sources:** [acestep/api_server.py:1-100](), [acestep/api/jobs/store.py:1-50]()

### API Architecture

```mermaid
graph TB
    Client["Client Application"]
    FastAPI["FastAPI Server<br/>app = create_app()"]
    Auth["Authentication<br/>verify_api_key()<br/>verify_token_from_request()"]
    Routes["Route Handlers<br/>configure_api_routes()"]
    JobStore["_JobStore<br/>In-memory job tracking"]
    Queue["Job Queue<br/>asyncio.Queue"]
    Workers["Worker Tasks<br/>start_worker_tasks()"]
    
    subgraph "Core Handlers"
        AceHandler["AceStepHandler<br/>DiT generation"]
        LLMHandler["LLMHandler<br/>5Hz LM reasoning"]
    end
    
    subgraph "Job Execution"
        JobRuntime["run_one_job_runtime()"]
        BlockingGen["run_blocking_generate()"]
        GenMusic["generate_music()"]
    end
    
    Client -->|"HTTP Request"| FastAPI
    FastAPI --> Auth
    Auth --> Routes
    Routes -->|"POST /release_task"| JobStore
    JobStore -->|"Enqueue job"| Queue
    Queue --> Workers
    Workers --> JobRuntime
    JobRuntime --> BlockingGen
    BlockingGen --> AceHandler
    BlockingGen --> LLMHandler
    BlockingGen --> GenMusic
    JobRuntime -->|"Update status"| JobStore
    Routes -->|"POST /query_result"| JobStore
    Routes -->|"GET /v1/audio"| FileSystem["File System<br/>Audio files"]
```

**Sources:** [acestep/api_server.py:33-100](), [acestep/api/worker_runtime.py:1-40](), [acestep/api/jobs/store.py:1-50]()

### Server Startup and Lifespan

```mermaid
sequenceDiagram
    participant Main as run_api_server_main()
    participant App as create_app()
    participant Life as lifespan()
    participant Init as initialize_lifespan_runtime()
    participant Models as initialize_models_at_startup()
    participant Workers as start_worker_tasks()
    
    Main->>App: Create FastAPI app
    App->>Life: Setup lifespan context
    Life->>Init: Initialize runtime state
    Init->>Init: Create JobStore
    Init->>Init: Create handlers (AceStepHandler, LLMHandler)
    Init->>Init: Setup async queue
    Life->>Workers: start_worker_tasks()
    Workers->>Workers: Spawn N worker coroutines
    Life->>Models: initialize_models_at_startup()
    Models->>Models: Load DiT, VAE, Text Encoder
    Models->>Models: Load 5Hz LM (if enabled)
    Life-->>App: Ready to serve
    
    Note over App: Server running, accepting requests
    
    App->>Life: Shutdown signal
    Life->>Workers: stop_worker_tasks()
    Workers->>Workers: Cancel tasks & cleanup
    Life-->>Main: Shutdown complete
```

**Sources:** [acestep/api_server.py:187-200](), [acestep/api/lifespan_runtime.py:1-50](), [acestep/api/startup_model_init.py:1-60]()

## Authentication

The API supports optional API key authentication via the `Authorization` header or `ai_token` in the request body. [docs/en/API.md:34-60]()

### Configuration

Set the API key via environment variable:
`ACESTEP_API_KEY=your-secret-key` [docs/en/API.md:67-67]() or via the `.env` file [ .env.example:65-65]().

### Request Authentication

**Method A: ai_token in request body** [docs/en/API.md:42-50]()
```json
{
  "ai_token": "your-api-key",
  "prompt": "upbeat pop song"
}
```

**Method B: Authorization header** [docs/en/API.md:52-59]()
`Authorization: Bearer your-api-key`

**Sources:** [acestep/ui/gradio/api/api_routes.py:52-79](), [docs/en/API.md:34-71]()

## Standard Response Format

All endpoints return responses wrapped in a standard envelope: [acestep/ui/gradio/api/api_routes.py:41-49]()

```json
{
  "data": { ... },
  "code": 200,
  "error": null,
  "timestamp": 1700000000000,
  "extra": null
}
```

| Field | Type | Description |
|-------|------|-------------|
| `data` | any | Actual response data |
| `code` | int | Status code (200=success) |
| `error` | string | Error message (null on success) |
| `timestamp` | int | Response timestamp (milliseconds) |
| `extra` | any | Extra information |

**Sources:** [acestep/ui/gradio/api/api_routes.py:41-49](), [docs/en/API.md:75-96]()

## Endpoint Reference

### POST /release_task

Create a new music generation task. This endpoint uses a sophisticated parameter parsing system that supports extensive aliasing to maintain compatibility across different client implementations. [acestep/api/http/release_task_param_parser.py:9-46]()

**Request Body (Partial List):**

| Parameter | Alias | Default | Description |
|-----------|-------|---------|-------------|
| `prompt` | `caption` | "" | Music description |
| `lyrics` | - | "" | Lyrics content |
| `thinking` | - | false | Whether to use 5Hz LM to generate audio codes (lm-dit behavior) |
| `vocal_language` | `language` | "en" | Lyrics language (en, zh, ja, etc.) |
| `audio_format` | - | "mp3" | Output format: `flac`, `mp3`, `opus`, `aac`, `wav`, `wav32` |
| `sample_mode` | `sampleMode` | false | Enable random sample generation mode (auto-generates caption/lyrics/metas via LM) |
| `sample_query` | `description`, `desc` | "" | Natural language description for sample generation |
| `use_format` | `format` | false | Use LM to enhance/format the provided caption and lyrics |
| `model` | `model_name`, `dit_model` | null | Select which DiT model to use (e.g., `"acestep-v15-turbo"`) |
| `bpm` | - | null | Specify tempo (BPM), range 30-300 |
| `key_scale` | `keyscale`, `key` | "" | Key/scale (e.g., "C Major", "Am") |
| `time_signature` | `timesignature` | "" | Time signature (2, 3, 4, 6 for 2/4, 3/4, 4/4, 6/8) |
| `audio_duration` | `duration`, `target_duration` | null | Generation duration (seconds), range 10-600 |
| `audio_code_string` | `audioCodeString`, `audio_codes` | "" | Audio semantic tokens (5Hz) for `llm_dit` |
| `inference_steps` | `inferenceSteps` | 8 | Number of inference steps. Turbo model: 1-20 (recommended 8). Base model: 1-200 (recommended 32-64). |
| `guidance_scale` | `guidanceScale` | 7.0 | Prompt guidance coefficient. Only effective for base models. |
| `use_random_seed` | `useRandomSeed` | true | Whether to use a random seed |
| `seed` | - | -1 | Specify seed (when `use_random_seed=false`) |
| `batch_size` | - | null | Batch generation quantity (max 8) |
| `shift` | - | 3.0 | Timestep shift factor (range 1.0-5.0). Only for base models. |
| `infer_method` | `inferMethod` | "ode" | Diffusion inference method: `"ode"` (Euler, faster) or `"sde"` (stochastic) |
| `timesteps` | - | null | Custom timesteps (comma-separated, e.g., `'0.97,0.76,...'`). Overrides `inference_steps` and `shift`. |
| `use_adg` | - | false | Use adaptive dual guidance (only base models) |
| `cfg_interval_start` | - | 0.0 | CFG application start ratio (0.0-1.0) |
| `cfg_interval_end` | - | 1.0 | CFG application end ratio (0.0-1.0) |
| `lm_model_path` | - | null | 5Hz LM checkpoint directory name (e.g., `acestep-5Hz-lm-0.6B`) |
| `lm_backend` | - | "vllm" | `vllm` or `pt` |
| `lm_temperature` | - | 0.85 | Sampling temperature for LM |
| `lm_cfg_scale` | - | 2.5 | CFG scale for LM (>1 enables CFG) |
| `lm_negative_prompt` | - | "NO USER INPUT" | Negative prompt for LM CFG |
| `lm_top_k` | - | null | Top-k for LM (0/null disables) |
| `lm_top_p` | - | 0.9 | Top-p for LM (>=1 will be treated as disabled) |
| `lm_repetition_penalty` | - | 1.0 | Repetition penalty for LM |
| `use_cot_caption` | `cot_caption` | true | Let LM rewrite/enhance input caption via CoT |
| `use_cot_language` | `cot_language` | true | Let LM detect vocal language via CoT |
| `constrained_decoding` | `constrained` | true | Enable FSM-based constrained decoding for structured LM output |
| `constrained_decoding_debug` | - | false | Enable debug logs for constrained decoding |
| `allow_lm_batch` | `parallel_thinking` | true | Allow LM batch processing for efficiency |
| `reference_audio_path` | `ref_audio_path` | null | Reference audio path (style transfer) |
| `src_audio_path` | `ctx_audio_path` | null | Source audio path (repaint/cover) |
| `task_type` | `taskType` | "text2music" | Task type: `text2music`, `cover`, `repaint`, `lego`, `extract`, `complete` |
| `instruction` | - | auto | Editing instruction (auto-generated if not provided) |
| `repainting_start` | - | 0.0 | Repainting start time (seconds) |
| `repainting_end` | - | null | Repainting end time (seconds), -1 for end of file |
| `chunk_mask_mode` | - | "auto" | Chunk mask control: `"explicit"` for 0/1 mask from repaint interval; `"auto"` for automatic chunking. |
| `audio_cover_strength` | `cover_strength` | 1.0 | Cover strength (0.0-...) |
| `cover_noise_strength` | - | 0.0 | Cover noise blending strength (0.0=pure noise, 1.0=closest to source audio). Used for cover/repaint tasks. |
| `repaint_latent_crossfade_frames` | - | 10 | Latent-level boundary blend width in frames (25Hz, 10~0.4s) |
| `repaint_wav_crossfade_sec` | - | 0.0 | Waveform-level splice crossfade in seconds (0=hard cut) |
| `repaint_mode` | - | "balanced" | Repaint preservation mode: `conservative`, `balanced`, `aggressive` |
| `repaint_strength` | - | 0.5 | Balanced-mode repaint intensity: 0.0=conservative, 1.0=aggressive. Only used in balanced mode. |
| `analysis_only` | - | false | Only perform analysis, do not generate audio. |
| `full_analysis_only` | - | false | Only perform full analysis, do not generate audio. |
| `extract_codes_only` | - | false | Only extract audio codes, do not generate audio. |
| `use_tiled_decode` | - | true | Use tiled decoding for VAE. |
| `track_name` | - | null | Name of the track for multi-track generation. |
| `track_classes` | `instruments` | null | List of instrument classes for multi-track generation. |

**`thinking` Semantics:** [docs/en/API.md:161-170]()
- `thinking=false`: The server will **NOT** use 5Hz LM to generate `audio_code_string`. DiT runs in **text2music** mode and **ignores** any provided `audio_code_string`.
- `thinking=true`: The server will use 5Hz LM to generate `audio_code_string` (lm-dit behavior). DiT runs with LM-generated codes for enhanced music quality.
- The LM is **automatically skipped** for `cover`, `repaint`, and `extract` task types, even if `thinking=true` is set.

**Metadata Auto-Completion:** [docs/en/API.md:171-177]()
When `use_cot_caption=true` or `use_cot_language=true` or metadata fields are missing, the server may call 5Hz LM to fill the missing fields based on `caption`/`lyrics`: `bpm`, `key_scale`, `time_signature`, `audio_duration`. User-provided values always win.

**Sources:** [docs/en/API.md:111-205](), [acestep/api/http/release_task_param_parser.py:9-46](), [acestep/api/http/release_task_request_builder.py:39-102](), [acestep/api/http/release_task_models.py:12-126]()

### POST /query_result

Batch query task status using one or more `task_id`s. [docs/en/API.md:210-235]()

**Request Body:**
```json
{
  "task_ids": ["task_id_1", "task_id_2"],
  "ai_token": "your-api-key"
}
```

**Response Body:**
```json
{
  "data": {
    "task_id_1": {
      "status": 1,
      "result": {
        "audios": [
          {
            "path": "/path/to/audio1.mp3",
            "key": "unique_key_1",
            "sample_rate": 48000,
            "params": { ... }
          }
        ],
        "status_message": "Generation successful",
        "success": true,
        "error": null
      }
    },
    "task_id_2": {
      "status": 0,
      "result": null
    }
  },
  "code": 200,
  "error": null,
  "timestamp": 1700000000000,
  "extra": null
}
```

**Task Status Codes:** [docs/en/API.md:99-108]()
- `0`: queued/running
- `1`: succeeded
- `2`: failed

**Sources:** [docs/en/API.md:99-108](), [docs/en/API.md:210-235]()

### POST /create_random_sample

Generate a complete music sample (caption, lyrics, metadata) from a natural language description using the LLM. This endpoint leverages the `create_sample` function from the inference API. [docs/en/INFERENCE.md:113-131]()

**Request Body:**
```json
{
  "query": "a soft Bengali love song for a quiet evening",
  "instrumental": false,
  "vocal_language": "bn",
  "ai_token": "your-api-key"
}
```

**Response Body:**
```json
{
  "data": {
    "caption": "A gentle Bengali love song, perfect for a serene evening, featuring traditional instruments and heartfelt male vocals.",
    "lyrics": "...",
    "bpm": 80,
    "duration": 180.0,
    "keyscale": "C Major",
    "language": "Bengali",
    "timesignature": "4/4",
    "instrumental": false
  },
  "code": 200,
  "error": null,
  "timestamp": 1700000000000,
  "extra": null
}
```

**Sources:** [docs/en/INFERENCE.md:113-131](), [docs/en/API.md:240-250]()

### POST /format_input

Format and enhance user-provided caption and lyrics, generating structured metadata via the LLM. This endpoint leverages the `format_sample` function from the inference API. [docs/en/INFERENCE.md:134-150]()

**Request Body:**
```json
{
  "caption": "upbeat electronic dance music",
  "lyrics": "Feel the beat, move your feet",
  "user_metadata": {
    "bpm": 128
  },
  "ai_token": "your-api-key"
}
```

**Response Body:**
```json
{
  "data": {
    "caption": "Upbeat electronic dance music with a driving rhythm and pulsating bassline, perfect for a high-energy club night.",
    "lyrics": "Feel the beat, move your feet, let the music take control. Feel the heat, can't be beat, lose yourself and let it go.",
    "bpm": 128,
    "duration": null,
    "keyscale": "C Minor",
    "language": "English",
    "timesignature": "4/4"
  },
  "code": 200,
  "error": null,
  "timestamp": 1700000000000,
  "extra": null
}
```

**Sources:** [docs/en/INFERENCE.md:134-150](), [docs/en/API.md:255-265]()

### GET /v1/models

List available DiT and LM models currently loaded or available on the server. [acestep/ui/gradio/api/api_routes.py:203-221]()

**Response Body:**
```json
{
  "data": {
    "dit_models": [
      {"name": "acestep-v15-turbo", "path": "/path/to/acestep-v15-turbo"},
      {"name": "acestep-v15-base", "path": "/path/to/acestep-v15-base"}
    ],
    "lm_models": [
      {"name": "acestep-5Hz-lm-0.6B", "path": "/path/to/acestep-5Hz-lm-0.6B"},
      {"name": "acestep-5Hz-lm-1.7B", "path": "/path/to/acestep-5Hz-lm-1.7B"}
    ]
  },
  "code": 200,
  "error": null,
  "timestamp": 1700000000000,
  "extra": null
}
```

**Sources:** [acestep/ui/gradio/api/api_routes.py:203-221](), [docs/en/API.md:267-267]()

### GET /v1/audio

Download generated audio files by providing the relative path returned in the generation result. [docs/en/API.md:270-277]()

**Request Parameters:**
- `path`: Relative path to the audio file (e.g., `output/2023-11-20_10-30-00/audio.mp3`)

**Sources:** [docs/en/API.md:270-277]()

### GET /v1/stats

Retrieve server statistics, including job queue length, active workers, and model status. [acestep/ui/gradio/api/api_routes.py:223-237]()

**Response Body:**
```json
{
  "data": {
    "queue_length": 0,
    "active_workers": 1,
    "total_jobs_processed": 15,
    "dit_model_loaded": "acestep-v15-turbo",
    "lm_model_loaded": "acestep-5Hz-lm-0.6B",
    "gpu_tier": "Tier 3 (12-16GB)",
    "vram_usage_gb": 10.5
  },
  "code": 200,
  "error": null,
  "timestamp": 1700000000000,
  "extra": null
}
```

**Sources:** [acestep/ui/gradio/api/api_routes.py:223-237](), [docs/en/API.md:279-279]()

### GET /health

Perform a basic health check to ensure the API server is running. [acestep/ui/gradio/api/api_routes.py:239-244]()

**Response Body:**
```json
{
  "data": "OK",
  "code": 200,
  "error": null,
  "timestamp": 1700000000000,
  "extra": null
}
```

**Sources:** [acestep/ui/gradio/api/api_routes.py:239-244](), [docs/en/API.md:281-281]()

## Job Processing Pipeline

The API server utilizes a dedicated request builder and parser to transform incoming HTTP requests into internal generation models.

```mermaid
graph TD
    Request["POST /release_task"]
    Parse["RequestParser<br/>acestep.api.http.release_task_param_parser.py"]
    Builder["build_generate_music_request<br/>acestep.api.http.release_task_request_builder.py"]
    Validate["validate_audio_paths<br/>acestep.api.http.release_task_audio_paths.py"]
    JobStore["_JobStore<br/>acestep.api.jobs.store.py"]
    Queue["asyncio.Queue"]
    
    Worker["Worker Task<br/>acestep.api.worker_runtime.py"]
    Runtime["run_one_job_runtime()<br/>acestep.api.job_execution_runtime.py"]
    SelectHandler["select_generation_handler()<br/>acestep.api.job_model_selection.py"]
    BlockingGen["run_blocking_generate()<br/>acestep.api.job_blocking_generation.py"]
    
    subgraph "Core Generation"
        LMPhase["LLMHandler.generate_music<br/>LM Reasoning"]
        DiTPhase["AceStepHandler.generate<br/>DiT Synthesis"]
    end
    
    Request --> Parse
    Parse --> Builder
    Builder --> Validate
    Validate --> JobStore
    JobStore --> Queue
    Queue --> Worker
    Worker --> Runtime
    Runtime --> SelectHandler
    SelectHandler --> BlockingGen
    BlockingGen --> LMPhase
    LMPhase --> DiTPhase
```

**Sources:** [acestep/api/http/release_task_param_parser.py:94-162](), [acestep/api/http/release_task_request_builder.py:8-104](), [acestep/api/worker_runtime.py:1-40]()

## Error Codes and Handling

| HTTP Code | Condition | Description |
|-----------|-----------|-------------|
| 200 | Success | Task accepted or query returned |
| 401 | Unauthorized | Missing or invalid API key / `ai_token` |
| 429 | Queue Full | Server is at maximum capacity (`ACESTEP_QUEUE_MAXSIZE`) |
| 500 | Server Error | Internal processing failure |

**Sources:** [acestep/ui/gradio/api/api_routes.py:66-79](), [docs/en/API.md:75-96]()

## Configuration Environment Variables

Key variables used to configure the API server behavior, typically set in `.env`. [ .env.example:1-84]()

| Variable | Default | Description |
|----------|---------|-------------|
| `ACESTEP_API_KEY` | None | API key for authentication |
| `ACESTEP_LM_BACKEND` | `vllm` | Inference backend for LLM (`vllm`, `pt`, `mlx`) |
| `ACESTEP_DEVICE` | `auto` | Execution device (`cuda`, `cpu`, `xpu`) |
| `ACESTEP_NO_INIT` | `true` | Lazy-load models on first request |
| `ACESTEP_QUEUE_MAXSIZE` | 100 | Maximum number of jobs in the queue |
| `ACESTEP_WORKER_COUNT` | 1 | Number of background worker processes |
| `ACESTEP_OUTPUT_DIR` | `output` | Directory for saving generated audio files |

**Sources:** [ .env.example:12-84](), [docs/en/INSTALL.md:247-260]()

## Model Code Entity Mapping

| API Concept | Code Entity | File Path |
|-------------|-------------|-----------|
| Request Parsing | `RequestParser` | [acestep/api/http/release_task_param_parser.py:94-94]() |
| Request Building | `build_generate_music_request` | [acestep/api/http/release_task_request_builder.py:8-8]() |
| Job Storage | `_JobStore` | [acestep/api/jobs/store.py:37-37]() |
| Result Caching | `diskcache.Cache` | [acestep/ui/gradio/api/api_routes.py:106-106]() |
| LLM Handler | `LLMHandler` | [acestep/llm_inference.py:48-48]() |
| DiT Handler | `AceStepHandler` | [acestep/handler.py:87-87]() |
| Task Type Resolution | `resolve_no_fsq_task_type`, `resolve_chunk_mask_mode` | [acestep/ui/gradio/events/results/generation_task_type.py:4-17](), [acestep/ui/gradio/events/results/generation_task_type.py:20-32]()

**Sources:** [acestep/api/http/release_task_param_parser.py:94-94](), [acestep/ui/gradio/api/api_routes.py:101-115](), [acestep/ui/gradio/events/results/generation_task_type.py:4-32]()

---

# Page: Data Structures & Models

# Data Structures & Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/api/http/release_task_models.py](acestep/api/http/release_task_models.py)
- [acestep/api/http/release_task_models_test.py](acestep/api/http/release_task_models_test.py)
- [acestep/api/http/release_task_param_parser.py](acestep/api/http/release_task_param_parser.py)
- [acestep/api/http/release_task_param_parser_test.py](acestep/api/http/release_task_param_parser_test.py)
- [acestep/api/http/release_task_request_builder.py](acestep/api/http/release_task_request_builder.py)
- [acestep/api/http/release_task_request_builder_test.py](acestep/api/http/release_task_request_builder_test.py)
- [acestep/api/job_generation_setup.py](acestep/api/job_generation_setup.py)
- [acestep/api/job_generation_setup_test.py](acestep/api/job_generation_setup_test.py)
- [acestep/api/job_result_payload.py](acestep/api/job_result_payload.py)
- [acestep/core/generation/handler/conditioning_target.py](acestep/core/generation/handler/conditioning_target.py)
- [acestep/core/generation/handler/conditioning_text.py](acestep/core/generation/handler/conditioning_text.py)
- [acestep/core/generation/handler/generate_music.py](acestep/core/generation/handler/generate_music.py)
- [acestep/core/generation/handler/generate_music_execute.py](acestep/core/generation/handler/generate_music_execute.py)
- [acestep/core/generation/handler/generate_music_execute_test.py](acestep/core/generation/handler/generate_music_execute_test.py)
- [acestep/core/generation/handler/generate_music_request.py](acestep/core/generation/handler/generate_music_request.py)
- [acestep/core/generation/handler/generate_music_request_test.py](acestep/core/generation/handler/generate_music_request_test.py)
- [acestep/core/generation/handler/service_generate.py](acestep/core/generation/handler/service_generate.py)
- [acestep/core/generation/handler/service_generate_execute.py](acestep/core/generation/handler/service_generate_execute.py)
- [acestep/core/generation/handler/vae_decode_chunks.py](acestep/core/generation/handler/vae_decode_chunks.py)
- [acestep/inference.py](acestep/inference.py)
- [acestep/null_duration_fixes_test.py](acestep/null_duration_fixes_test.py)

</details>



This page documents the Pydantic models, dataclasses, and key data structures used throughout ACE-Step 1.5. These structures define the API contracts, internal state management, training data formats, and configuration schemas.

For information about API endpoint specifications and request/response flows, see [REST API Endpoints](). For complete method signatures of handler classes, see [AceStepHandler API]() and [LLMHandler API]().

---

## Overview

ACE-Step uses three primary categories of data structures:

1.  **Inference Parameters**: Dataclasses like `GenerationParams` and `GenerationConfig` that control the DiT and LM generation logic.
2.  **API Models**: Pydantic `BaseModel` classes for HTTP request validation and response serialization.
3.  **Training Models**: Dataclasses for dataset management and LoRA training configuration.

All API models use Pydantic for automatic validation, while internal generation logic relies on strictly typed dataclasses to bridge the gap between Natural Language (prompts/lyrics) and Code Entities (latents/tensors).

---

## Core Generation Structures

The system bridges natural language inputs to model execution using `GenerationParams` and `GenerationConfig`.

### GenerationParams

The primary container for all musical and technical parameters. It is initialized from user requests and passed through the `AceStepHandler` pipeline.

Sources: [acestep/inference.py:55-109]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        PROMPT["caption: str<br/>lyrics: str<br/>instruction: str"]
    end

    subgraph "GenerationParams (Code Entity Space)"
        direction TB
        META["<b>Metadata</b><br/>bpm: Optional[int]<br/>keyscale: str<br/>timesignature: str<br/>duration: float"]
        DIT_CTRL["<b>DiT Control</b><br/>inference_steps: int<br/>guidance_scale: float<br/>seed: int<br/>use_adg: bool"]
        TASK_CTRL["<b>Task Control</b><br/>task_type: str<br/>reference_audio: str<br/>src_audio: str<br/>repainting_start: float"]
        LM_CTRL["<b>LM Control</b><br/>thinking: bool<br/>lm_temperature: float<br/>lm_cfg_scale: float"]
        SAMPLER["<b>Sampler Tweaks</b><br/>sampler_mode: str<br/>dcw_enabled: bool<br/>velocity_ema_factor: float"]
    end

    PROMPT --> META
    PROMPT --> LM_CTRL
    META --> DIT_CTRL
    TASK_CTRL --> DIT_CTRL
    SAMPLER --> DIT_CTRL
```

**Key Attributes:**

| Attribute | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `task_type` | `str` | `"text2music"` | One of: `text2music`, `cover`, `repaint`, `lego`, `extract`, `complete`. [acestep/inference.py:111-111]() |
| `duration` | `float` | `-1.0` | Target length in seconds. `-1.0` triggers auto-calculation. [acestep/inference.py:132-132]() |
| `thinking` | `bool` | `True` | Enables "Chain-of-Thought" reasoning via the 5Hz Language Model. [acestep/inference.py:199-199]() |
| `audio_codes` | `str` | `""` | Serialized semantic codes for code-control generation. [acestep/inference.py:119-119]() |
| `dcw_enabled` | `bool` | `True` | Differential Correction in Wavelet domain to mitigate SNR-t bias. [acestep/inference.py:158-158]() |
| `repainting_start` | `float` | `0.0` | Start time for region-specific editing. [acestep/inference.py:161-161]() |

Sources: [acestep/inference.py:55-202](), [acestep/api/job_generation_setup.py:154-200]()

---

## API Request & Response Models

### Request Parsing & Aliasing

The REST API uses a `RequestParser` to handle various input formats (flat JSON, nested `param_obj`, or `metas` blocks) and provides canonical aliasing for parameters (e.g., `prompt` vs `caption`).

Sources: [acestep/api/http/release_task_param_parser.py:9-46](), [acestep/api/http/release_task_param_parser.py:94-131]()

```mermaid
graph TD
    subgraph "Client Request"
        CLIENT_REQ["HTTP Request Body/Query Params"]
    end

    subgraph "RequestParser (Code Entity Space)"
        direction LR
        RAW_DICT["_raw: dict<br/>(Raw Request Data)"]
        PARAM_OBJ["_param_obj: dict<br/>(Parsed 'param_obj' JSON)"]
        METAS_DICT["_metas: dict<br/>(Parsed 'metas' JSON)"]
        GET_METHOD["get(name: str, default: Any) -> Any"]
        STR_METHOD["str(name: str, default: str) -> str"]
        INT_METHOD["int(name: str, default: Optional[int]) -> Optional[int]"]
        FLOAT_METHOD["float(name: str, default: Optional[float]) -> Optional[float]"]
        BOOL_METHOD["bool(name: str, default: bool) -> bool"]
    end

    subgraph "Parameter Aliases"
        PARAM_ALIASES_MAP["PARAM_ALIASES: Dict[str, List[str]]"]
    end

    CLIENT_REQ --> RAW_DICT
    RAW_DICT -- "param_obj field" --> PARAM_OBJ
    RAW_DICT -- "metas/metadata fields" --> METAS_DICT

    GET_METHOD -- "Uses" --> PARAM_ALIASES_MAP
    GET_METHOD -- "Searches" --> RAW_DICT
    GET_METHOD -- "Searches" --> PARAM_OBJ
    GET_METHOD -- "Searches" --> METAS_DICT

    STR_METHOD -- "Calls" --> GET_METHOD
    INT_METHOD -- "Calls" --> GET_METHOD
    FLOAT_METHOD -- "Calls" --> GET_METHOD
    BOOL_METHOD -- "Calls" --> GET_METHOD

    classDef CodeEntity fill:#f9f,stroke:#333,stroke-width:2px;
    class RAW_DICT,PARAM_OBJ,METAS_DICT,GET_METHOD,STR_METHOD,INT_METHOD,FLOAT_METHOD,BOOL_METHOD CodeEntity;
```
Sources: [acestep/api/http/release_task_param_parser.py:9-46](), [acestep/api/http/release_task_param_parser.py:94-162]()

### Request Builders

Requests are built using `build_generate_music_request`, which maps parsed HTTP parameters into the internal request models used by the task queue.

Sources: [acestep/api/http/release_task_request_builder.py:8-104]()

### Job Result Handling

Successful generations return a structured payload containing audio paths and normalized metadata. The `normalize_metas` function ensures that internal sentinel values (like `-1` for auto-detected BPM) are converted to `"N/A"` or user-friendly strings.

Sources: [acestep/api/job_result_payload.py:8-32](), [acestep/api/job_result_payload.py:54-137]()

```mermaid
graph LR
    subgraph "Code Entity Space"
        RES["GenerationResult<br/>(Internal)"]
        META_IN["lm_metadata<br/>(Dict)"]
        PARAMS["GenerationParams<br/>(Dataclass)"]
    end

    subgraph "API Response Space"
        NORM["normalize_metas()<br/>(Function)"]
        PAYLOAD["Response JSON<br/>{first_audio_path, metas, ...}"]
    end

    RES --> NORM
    META_IN --> NORM
    PARAMS --> PAYLOAD
    NORM --> PAYLOAD
```

---

## Internal Processing Structures

### Service Execution Payload

During the diffusion process, the system unpacks preprocessed batch data into a keyed payload for the model backends.

Sources: [acestep/core/generation/handler/service_generate_execute.py:13-56]()

| Key | Type | Description |
| :--- | :--- | :--- |
| `target_latents` | `torch.Tensor` | VAE-encoded latents of the target audio. |
| `src_latents` | `torch.Tensor` | Latents used as context (e.g., for repainting). [acestep/core/generation/handler/service_generate_execute.py:40-40]() |
| `repaint_mask` | `torch.Tensor` | Boolean mask indicating regions to generate vs preserve. [acestep/core/generation/handler/service_generate_execute.py:55-55]() |
| `precomputed_lm_hints_25Hz` | `torch.Tensor` | 25Hz semantic codes from the LM. [acestep/core/generation/handler/service_generate_execute.py:32-32]() |

### Runtime Resolution

The `GenerateMusicRequestMixin` handles the resolution of runtime values like batch size (adjusted for VRAM), seed lists, and task-type auto-switching (e.g., switching `text2music` to `cover` if audio codes are provided).

Sources: [acestep/core/generation/handler/generate_music_request.py:47-56](), [acestep/core/generation/handler/generate_music_request.py:58-99]()

---

## Validation & Pre-flight Checks

### VRAM Pre-flight

Before generation, the system estimates the required VRAM based on model type (XL vs Base), batch size, and audio duration.

Sources: [acestep/core/generation/handler/generate_music.py:105-179]()

*   **XL Model Base**: ~0.6 GB per batch. [acestep/core/generation/handler/generate_music.py:150-150]()
*   **Duration Factor**: Memory scales linearly with duration relative to a 60s baseline. [acestep/core/generation/handler/generate_music.py:152-153]()
*   **CFG Overhead**: Active CFG (`guidance_scale > 1.0`) doubles activation memory. [acestep/core/generation/handler/generate_music.py:146-149]()

### Model Readiness

Standardized checks ensure all components (VAE, Tokenizer, Encoder, DiT) are loaded before processing begins.

Sources: [acestep/core/generation/handler/generate_music_request.py:29-39]()

---

## Audio & Latent Utilities

### Audio Post-Processing

The `GenerationParams` structure includes parameters for post-generation audio refinement.

Sources: [acestep/inference.py:123-131]()

*   **Normalization**: Loudness normalization to a target dBFS.
*   **Fades**: Linear fade-in/out durations in seconds.
*   **Latent Scaling**: `latent_shift` and `latent_rescale` applied before VAE decoding.

### Silence Latent Management

For tasks like repainting, the system manages a `silence_latent` tensor. If the requested duration exceeds the stored tensor length, it uses tiling to cover the span.

Sources: [acestep/null_duration_fixes_test.py:79-117]()

---

## Summary of Data Flow

1.  **Ingestion**: `RequestParser` extracts parameters from HTTP sources with alias resolution. [acestep/api/http/release_task_param_parser.py:132-141]()
2.  **Assembly**: `build_generation_setup` converts request fields into `GenerationParams` and `GenerationConfig`. [acestep/api/job_generation_setup.py:99-152]()
3.  **Normalization**: `_normalize_service_generate_inputs` ensures batch-consistent lists for conditioning. [acestep/core/generation/handler/service_generate.py:86-99]()
4.  **Execution**: `service_generate` coordinates preprocessing, diffusion (MLX or PyTorch), and output assembly. [acestep/core/generation/handler/service_generate.py:21-68]()
5.  **Output**: `build_generation_success_response` prepares the final JSON payload for the client. [acestep/api/job_result_payload.py:54-137]()

Sources: [acestep/inference.py:55-202](), [acestep/core/generation/handler/service_generate.py:21-118](), [acestep/api/job_result_payload.py:54-137]()

---

# Page: Tutorials & Best Practices

# Tutorials & Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/acestep-lyrics-transcription/SKILL.md](.claude/skills/acestep-lyrics-transcription/SKILL.md)
- [.claude/skills/acestep-lyrics-transcription/scripts/acestep-lyrics-transcription.sh](.claude/skills/acestep-lyrics-transcription/scripts/acestep-lyrics-transcription.sh)
- [.claude/skills/acestep-lyrics-transcription/scripts/config.example.json](.claude/skills/acestep-lyrics-transcription/scripts/config.example.json)
- [.claude/skills/acestep/SKILL.md](.claude/skills/acestep/SKILL.md)
- [.claude/skills/acestep/scripts/acestep.sh](.claude/skills/acestep/scripts/acestep.sh)
- [.claude/skills/acestep/scripts/config.example.json](.claude/skills/acestep/scripts/config.example.json)
- [README.md](README.md)
- [acestep/ui/gradio/api/api_routes.py](acestep/ui/gradio/api/api_routes.py)
- [acestep/ui/gradio/events/results/generation_task_type.py](acestep/ui/gradio/events/results/generation_task_type.py)
- [acestep/ui/gradio/events/results/generation_task_type_test.py](acestep/ui/gradio/events/results/generation_task_type_test.py)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/en/API.md](docs/en/API.md)
- [docs/en/GRADIO_GUIDE.md](docs/en/GRADIO_GUIDE.md)
- [docs/en/INFERENCE.md](docs/en/INFERENCE.md)
- [docs/en/INSTALL.md](docs/en/INSTALL.md)
- [docs/en/UI_SUPPORT.md](docs/en/UI_SUPPORT.md)
- [docs/en/ace_step_musicians_guide.md](docs/en/ace_step_musicians_guide.md)
- [docs/ja/API.md](docs/ja/API.md)
- [docs/ja/GRADIO_GUIDE.md](docs/ja/GRADIO_GUIDE.md)
- [docs/ja/INFERENCE.md](docs/ja/INFERENCE.md)
- [docs/ja/INSTALL.md](docs/ja/INSTALL.md)
- [docs/zh/API.md](docs/zh/API.md)
- [docs/zh/GRADIO_GUIDE.md](docs/zh/GRADIO_GUIDE.md)
- [docs/zh/INFERENCE.md](docs/zh/INFERENCE.md)
- [docs/zh/INSTALL.md](docs/zh/INSTALL.md)
- [start_api_server_rocm.bat](start_api_server_rocm.bat)

</details>



This page provides practical guidance for using ACE-Step 1.5 effectively. It covers parameter tuning strategies, workflow optimization techniques, and common usage patterns with code examples. For detailed API reference, see [API Reference](#9). For system architecture concepts, see [Core Architecture](#3). For LoRA training procedures, see [LoRA Training System](#6).

---

## Parameter Tuning Guide

This section provides a high-level overview of the parameters available for tuning music generation. For details, see [Parameter Tuning Guide](#10.1).

### Understanding GenerationParams Structure

The `GenerationParams` dataclass defines all configuration options for music generation. Understanding parameter categories helps you tune effectively.

**Parameter Categories:**

| Category | Key Parameters | Primary Use Case |
|----------|---------------|------------------|
| **Task & Instruction** | `task_type`, `instruction` | Defines the generation goal |
| **Audio Uploads** | `reference_audio`, `src_audio` | Input audio for tasks like cover or repaint |
| **LM Codes Hints** | `audio_codes` | Direct input of semantic tokens (advanced) |
| **Text Inputs** | `caption`, `lyrics`, `instrumental` | Content specification |
| **Music Metadata** | `vocal_language`, `bpm`, `keyscale`, `timesignature`, `duration` | Musical structure control |
| **DiT Synthesis** | `inference_steps`, `seed`, `guidance_scale`, `use_adg`, `cfg_interval_start`, `cfg_interval_end`, `shift`, `infer_method`, `timesteps` | Quality/speed tradeoff for the Diffusion Transformer |
| **Task-Specific** | `repainting_start`, `repainting_end`, `chunk_mask_mode`, `audio_cover_strength` | Parameters specific to repaint or cover tasks |
| **5Hz Language Model Parameters** | `thinking`, `lm_temperature`, `lm_cfg_scale`, `lm_top_k`, `lm_top_p`, `lm_negative_prompt`, `use_cot_metas`, `use_cot_caption`, `use_cot_lyrics`, `use_cot_language`, `use_constrained_decoding` | Controls the behavior of the Language Model for planning |
| **CoT Generated Values** | `cot_bpm`, `cot_keyscale`, `cot_timesignature`, `cot_duration`, `cot_vocal_language`, `cot_caption`, `cot_lyrics` | Outputs from the Chain-of-Thought reasoning |

Sources: [acestep/inference.py:159-219](), [docs/en/INFERENCE.md:157-219]()

### Parameter Decision Tree

This diagram illustrates the high-level flow of parameter usage based on the chosen task type and model configuration.

```mermaid
graph TD
    Start["Generation Request"]
    
    Start --> TaskType{"task_type?"}
    
    TaskType -->|"text2music"| TextMusic["Text-to-Music Path"]
    TaskType -->|"cover"| Cover["Cover Generation Path"]
    TaskType -->|"repaint"| Repaint["Repaint/Edit Path"]
    TaskType -->|"extract"| Extract["Stem Extraction Path"]
    TaskType -->|"lego"| Lego["Multi-Track Generation Path"]
    TaskType -->|"complete"| Complete["Audio Completion Path"]
    
    TextMusic --> UseLM{"thinking=true?"}
    UseLM -->|Yes| LMParams["LM Parameters<br/>lm_temperature: 0.85<br/>lm_cfg_scale: 2.0<br/>use_cot_metas: true<br/>use_cot_caption: true"]
    UseLM -->|No| SkipLM["Skip LM<br/>Use user metadata directly"]
    
    LMParams --> DiTParams["DiT Parameters"]
    SkipLM --> DiTParams
    
    DiTParams --> ModelType{"DiT Model?"}
    ModelType -->|"acestep-v15-turbo"| TurboSettings["inference_steps: 8<br/>guidance_scale: 7.0<br/>shift: 1.0<br/>infer_method: ode"]
    ModelType -->|"acestep-v15-base/sft"| BaseSettings["inference_steps: 32-100<br/>guidance_scale: 3.0-7.0"]
    
    Cover --> CoverParams["src_audio: required<br/>audio_cover_strength: 0.0-1.0"]
    Repaint --> RepaintParams["src_audio: required<br/>repainting_start/end<br/>caption: target content<br/>chunk_mask_mode: explicit"]
    Extract --> ExtractParams["src_audio: required<br/>instruction: extraction prompt<br/>LM is skipped for this task"]
    Lego --> LegoParams["src_audio: required<br/>caption: new layer content<br/>LM is used for planning"]
    Complete --> CompleteParams["src_audio: required<br/>LM is used for planning"]
    
    CoverParams --> PostProcess["Post-Processing"]
    RepaintParams --> PostProcess
    ExtractParams --> PostProcess
    LegoParams --> PostProcess
    CompleteParams --> PostProcess
    TurboSettings --> PostProcess
    BaseSettings --> PostProcess
    
    PostProcess --> Norm["audio_format: mp3/flac/wav<br/>use_random_seed: true/false"]
```

Sources: [acestep/inference.py:159-219](), [docs/en/INFERENCE.md:157-219](), [docs/en/GRADIO_GUIDE.md:104-180](), [acestep/ui/gradio/events/results/generation_task_type.py:20-32]()

### Basic Parameters: Caption and Lyrics

The `caption` and `lyrics` parameters are fundamental for guiding music generation.

**Caption Guidelines:**

The `caption` parameter is the primary creative prompt. For best results:

- **Style:** Be specific about genre, instruments, and mood.
- **Natural Language:** The LM-DiT architecture excels at understanding descriptive text like "a soft Bengali love song for a quiet evening" [docs/en/GRADIO_GUIDE.md:122-122]().
- **Formatting:** Use the `format_sample` or `format` API to let the 5Hz LM enhance your raw tags into structured prompts [docs/en/INFERENCE.md:132-149]().

**Lyrics Guidelines:**

The `lyrics` parameter controls vocal content and song structure:

- **Instrumental:** Check the `instrumental` toggle or use `[Instrumental]` tags [docs/en/GRADIO_GUIDE.md:115-115]().
- **Language:** Supports 50+ languages; specifying `vocal_language` helps the LM plan appropriate phonetics [docs/en/GRADIO_GUIDE.md:62-62]().

Sources: [docs/en/GRADIO_GUIDE.md:108-128](), [docs/en/INFERENCE.md:171-174]()

---

## Workflow Optimization

This section outlines best practices for optimizing generation speed, memory usage, and quality. For details, see [Workflow Optimization](#10.2).

### Hardware-Aware Configuration Workflow

The system automatically detects VRAM and assigns a "Tier" to optimize performance. This adaptive configuration ensures optimal settings are applied based on available hardware.

```mermaid
graph TD
    Detection["GPU Detection<br/>(e.g., `gpu_config.get_gpu_config` in `acestep/utils/gpu_config.py`)"]
    
    Detection --> Tier{"GPU Tier?"}
    
    Tier -->|"Tier 1-2<br/>≤6GB VRAM"| T0["DiT-Only Mode<br/>INIT_LLM=false<br/>quantization=int8<br/>offload_to_cpu=true<br/>LM Backend: pt/mlx (if applicable)"]
    
    Tier -->|"Tier 3-4<br/>6-12GB VRAM"| T1["Lightweight LM<br/>lm_model=acestep-5Hz-lm-0.6B<br/>LM Backend: vllm (NVIDIA) or pt/mlx<br/>offload_to_cpu=true"]
    
    Tier -->|"Tier 5-6a<br/>12-20GB VRAM"| T2["Standard LM<br/>lm_model=acestep-5Hz-lm-1.7B<br/>LM Backend: vllm (NVIDIA) or pt/mlx<br/>offload_to_cpu=true"]
    
    Tier -->|"Tier 6b+<br/>≥20GB VRAM"| T3["High Quality<br/>lm_model=acestep-5Hz-lm-4B<br/>LM Backend: vllm (NVIDIA) or pt/mlx<br/>offload_to_cpu=false<br/>quantization=none"]
    
    T0 --> Limits["Batch Size & Duration Limits<br/>(Adjusted dynamically)"]
    T1 --> Limits
    T2 --> Limits
    T3 --> Limits
    
    Limits --> ConfigComplete["Service Initialization<br/>(e.g., `AceStepHandler.initialize_service`, `LLMHandler.initialize`)"]
```

Sources: [docs/en/GRADIO_GUIDE.md:64-81](), [docs/en/UI_SUPPORT.md:72]()

### Memory Optimization Techniques

**CPU Offload & Quantization:**

For low-VRAM systems, these are managed via environment variables or UI toggles:

- **Offload to CPU:** Moves models to system RAM when idle. Automatically enabled on GPUs < 20GB [docs/en/GRADIO_GUIDE.md:75-75]().
- **INT8 Quantization:** Reduces DiT VRAM footprint. Enabled by default on GPUs < 20GB [docs/en/GRADIO_GUIDE.md:77-77]().
- **LM Backend:** Use `vllm` for speed on NVIDIA GPUs with ≥8GB VRAM; fallback to `pt` (PyTorch) for lower memory or other platforms [docs/en/GRADIO_GUIDE.md:65-65]().

Sources: [docs/en/GRADIO_GUIDE.md:70-81](), [docs/en/INSTALL.md:171-178]()

---

## Training a Custom LoRA

ACE-Step 1.5 allows fine-tuning the DiT model using LoRA adapters to capture specific styles or timbres. For details, see [Training a Custom LoRA](#10.3).

### Training Workflow

- **Data Requirements:** Works with as few as 8 songs; a 1-hour session on an RTX 3090 is typical for a basic style LoRA [README.md:79-79]().
- **Compatibility Note:** LoRA adapters cannot be loaded on quantized (INT8) models. Ensure **INT8 Quantization** is set to **None** before loading an adapter [docs/en/GRADIO_GUIDE.md:91-92]().

Sources: [README.md:79-79](), [docs/en/GRADIO_GUIDE.md:82-92]()

---

## Common Patterns & Examples

This section provides common usage patterns and examples for various generation tasks. For details, see [Common Patterns & Examples](#10.4).

### Pattern 1: Simple Text-to-Music (API)

**Use Case:** Submit a natural language query and let the LM handle the planning. This uses the `sample_mode` API parameter.

```python
import requests

# Submit task using the 'simple_mode' logic
resp = requests.post("http://localhost:8001/release_task", json={
    "sample_mode": True,
    "sample_query": "upbeat electronic dance music with heavy bass drops",
    "thinking": True,
    "duration": 30
})
task_id = resp.json()["data"]["task_id"]
```

Sources: [docs/en/API.md:150-152](), [docs/en/GRADIO_GUIDE.md:108-119](), [.claude/skills/acestep/SKILL.md:74-74]()

### Pattern 2: Local Audio Editing (Repaint)

**Use Case:** Regenerate a specific time segment of audio while keeping the rest intact. This is achieved using the `repaint` task type.

| Parameter | Value |
|-----------|-------|
| `task_type` | `"repaint"` |
| `src_audio` | Path to source file |
| `repainting_start` | Start time in seconds |
| `repainting_end` | End time in seconds |
| `caption` | Description of the desired content for the repainted section |

Sources: [docs/en/GRADIO_GUIDE.md:156-168](), [docs/en/INFERENCE.md:194-195](), [.claude/skills/acestep/SKILL.md:101-101]()

### Pattern 3: Style Transfer (Remix)

**Use Case:** Transform existing audio by maintaining its melodic structure but changing its style. This is handled by the `cover` task type.

- Set `task_type` to `"cover"`.
- Provide `src_audio` as the reference.
- Adjust `audio_cover_strength` (0.0 to 1.0) to control how closely the output follows the source's structure [docs/en/GRADIO_GUIDE.md:151-151]().

Sources: [docs/en/GRADIO_GUIDE.md:142-155](), [docs/en/INFERENCE.md:196-196](), [.claude/skills/acestep/SKILL.md:98-98]()

---

# Page: Parameter Tuning Guide

# Parameter Tuning Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/core/generation/handler/generate_music.py](acestep/core/generation/handler/generate_music.py)
- [acestep/core/generation/handler/generate_music_execute.py](acestep/core/generation/handler/generate_music_execute.py)
- [acestep/core/generation/handler/generate_music_execute_test.py](acestep/core/generation/handler/generate_music_execute_test.py)
- [acestep/core/generation/handler/generate_music_request.py](acestep/core/generation/handler/generate_music_request.py)
- [acestep/core/generation/handler/generate_music_request_test.py](acestep/core/generation/handler/generate_music_request_test.py)
- [acestep/core/generation/handler/service_generate.py](acestep/core/generation/handler/service_generate.py)
- [acestep/core/generation/handler/service_generate_execute.py](acestep/core/generation/handler/service_generate_execute.py)
- [acestep/inference.py](acestep/inference.py)
- [acestep/models/common/dcw_correction.py](acestep/models/common/dcw_correction.py)
- [acestep/models/common/dcw_correction_test.py](acestep/models/common/dcw_correction_test.py)
- [acestep/models/common/dcw_loader.py](acestep/models/common/dcw_loader.py)
- [acestep/models/common/dcw_primitives.py](acestep/models/common/dcw_primitives.py)
- [acestep/ui/gradio/events/results/generation_task_type.py](acestep/ui/gradio/events/results/generation_task_type.py)
- [acestep/ui/gradio/events/results/generation_task_type_test.py](acestep/ui/gradio/events/results/generation_task_type_test.py)
- [docs/en/API.md](docs/en/API.md)
- [docs/en/DCW.md](docs/en/DCW.md)
- [docs/en/GRADIO_GUIDE.md](docs/en/GRADIO_GUIDE.md)
- [docs/en/INFERENCE.md](docs/en/INFERENCE.md)
- [docs/en/ace_step_musicians_guide.md](docs/en/ace_step_musicians_guide.md)
- [docs/ja/API.md](docs/ja/API.md)
- [docs/ja/GRADIO_GUIDE.md](docs/ja/GRADIO_GUIDE.md)
- [docs/ja/INFERENCE.md](docs/ja/INFERENCE.md)
- [docs/zh/API.md](docs/zh/API.md)
- [docs/zh/GRADIO_GUIDE.md](docs/zh/GRADIO_GUIDE.md)
- [docs/zh/INFERENCE.md](docs/zh/INFERENCE.md)

</details>



## Purpose and Scope

This guide explains how to tune inference parameters for both the DiT (Diffusion Transformer) and LM (Language Model) components to achieve optimal results across different musical styles and quality requirements. It covers parameter ranges, their effects on output quality and generation speed, and provides recommended presets for common scenarios.

The guide details the technical implementation of these parameters within the `GenerationParams` [acestep/inference.py:56-109]() dataclass and how they are orchestrated by the `AceStepHandler` and `LLMHandler`.

---

## Parameter Categories Overview

ACE-Step v1.5's generation pipeline exposes parameters at three levels:

| Category | Component | Purpose | Key Parameters |
|----------|-----------|---------|----------------|
| **DiT Diffusion** | `AceStepHandler` | Controls denoising quality/speed | `inference_steps`, `guidance_scale`, `shift`, `infer_method`, `dcw_enabled` |
| **LM Generation** | `LLMHandler` | Controls code generation creativity | `lm_temperature`, `lm_cfg_scale`, `lm_top_k`, `lm_top_p` |
| **Advanced Control** | Both | Fine-grained sampling control | `sampler_mode`, `velocity_norm_threshold`, `cfg_interval_start/end` |
| **Post-Processing** | `AceStepHandler` | Output conditioning | `audio_cover_strength`, `latent_shift`, `latent_rescale`, `enable_normalization` |

**Diagram: Parameter Flow Through Generation Pipeline**

```mermaid
graph LR
    subgraph "User Inputs"
        Input["GenerationParams"]
    end
    
    subgraph "LM Phase (5Hz Planner)"
        LMTemp["lm_temperature"]
        LMCfg["lm_cfg_scale"]
        LMTp["lm_top_p"]
        Thinking["thinking (bool)"]
    end
    
    subgraph "DiT Phase (Diffusion Synthesis)"
        InfSteps["inference_steps"]
        GuidScale["guidance_scale"]
        Shift["shift"]
        DCW["dcw_enabled"]
        Sampler["sampler_mode"]
    end
    
    subgraph "Execution Entities"
        LLM["LLMHandler.generate_music_sample"]
        DiT["AceStepHandler.service_generate"]
    end
    
    Input --> Thinking
    Input --> LMTemp
    Input --> LMCfg
    
    Thinking --> LLM
    LMTemp --> LLM
    LMCfg --> LLM
    
    LLM -- "Audio Codes + Metadata" --> DiT
    
    Input --> InfSteps
    Input --> GuidScale
    Input --> DCW
    
    InfSteps --> DiT
    GuidScale --> DiT
    DCW --> DiT
    Sampler --> DiT
    
    DiT --> Result["GenerationResult"]
```

Sources: [acestep/inference.py:56-109](), [acestep/core/generation/handler/service_generate.py:21-68]()

---

## DiT Diffusion Parameters

### inference_steps
Controls the number of denoising iterations. More steps produce higher-quality audio at the cost of generation time.
- **Turbo models**: Optimized for 1-20 steps (default: 8) [acestep/inference.py:145-145]().
- **Base models**: Typically require 32-100 steps for full convergence [acestep/inference.py:79-79]().

### guidance_scale (CFG)
Classifier-free guidance strength. Higher values force the model to follow the text prompt more strictly but can introduce audio artifacts or "over-saturation" if set too high.
- **Range**: 1.0 - 15.0 (Default: 7.0) [acestep/inference.py:147-147]().
- **Note**: Turbo models typically ignore high CFG scales as they are trained for high-speed single-pass inference [acestep/inference.py:80-80]().

### shift
Timestep shift factor. It modifies the noise schedule trajectory.
- **Default**: 1.0 [acestep/inference.py:151-151]().
- **Formula**: `t = shift * t / (1 + (shift - 1) * t)` [acestep/inference.py:76-76]().
- **Usage**: Adjusting this can help the model focus more on high-frequency details or low-frequency structure during the denoising process.

### Differential Correction in Wavelet Domain (DCW)
A training-free, sampler-side correction to mitigate SNR-t bias, validated for flow-matching models like ACE-Step. [docs/en/DCW.md:1-12]().

| Parameter | Default | Description |
|-----------|---------|-------------|
| `dcw_enabled` | `None` | Enabled by default for Turbo and disabled by default for non-Turbo after the model is loaded. [acestep/inference.py:166-166](). |
| `dcw_mode` | `"double"` | `"low"`, `"high"`, `"double"`, or `"pix"` (latent space) [acestep/models/common/dcw_correction.py:53-53](). |
| `dcw_scaler` | `0.05` | Low-band correction strength (or the single scaler for `"high"` / `"pix"`). Usable range `0–0.1`. [acestep/inference.py:168-168](). |
| `dcw_high_scaler` | `0.02` | High-band correction strength (used only when `dcw_mode == "double"`). Usable range `0–0.1`. [acestep/inference.py:169-169](). |

Sources: [acestep/inference.py:166-170](), [docs/en/DCW.md:79-86](), [acestep/models/common/dcw_correction.py:56-75]()

---

## LM Generation (Thinking) Parameters

When `thinking=True`, the 5Hz Language Model acts as a "Chain-of-Thought" planner, generating semantic audio codes and metadata before the DiT begins synthesis [acestep/inference.py:99-109]().

- **lm_temperature**: Controls sampling randomness (0.0-2.0). Higher values lead to more varied and creative musical structures [acestep/inference.py:100-100]().
- **lm_cfg_scale**: Classifier-free guidance for the LLM [acestep/inference.py:101-101]().
- **lm_top_p**: Nucleus sampling (default 1.0). Limits the vocabulary to the top cumulative probability [acestep/inference.py:103-103]().
- **use_cot_metas**: If enabled, the LLM determines BPM, Key, and Time Signature based on the prompt [acestep/inference.py:106-106]().

Sources: [acestep/inference.py:99-109](), [docs/en/GRADIO_GUIDE.md:60-68]()

---

## Task-Specific Tuning

### Cover and Remix Mode
In `cover` or `remix` tasks, the `audio_cover_strength` parameter is critical.
- **Range**: 0.0 - 1.0 [acestep/inference.py:85-85]().
- **Tuning**: Set to high (0.8-1.0) to strictly follow the melody/structure of the reference audio. Set to low (0.2) for style transfer where you want the prompt to have more influence [acestep/inference.py:85-85]().

### Repaint Mode
For selective editing, the `repaint_injection_ratio` and `repaint_crossfade_frames` control the transition between original and generated audio.
- **Injection Ratio**: 1.0 = maximum preservation of source; 0.0 = pure diffusion [acestep/core/generation/handler/generate_music.py:32-37]().
- **Crossfade**: Controls the smoothness of the splice point [acestep/core/generation/handler/generate_music.py:40-40]().

**Diagram: Repaint Parameter Resolution Logic**

```mermaid
graph TD
    subgraph "generate_music.py :: _resolve_repaint_config"
        Mode["mode ('conservative', 'balanced', 'aggressive')"]
        Strength["strength (0.0 - 1.0)"]
    end
    
    Mode -- "aggressive" --> Out1["ratio: 0.0, crossfade: 0"]
    Mode -- "conservative" --> Out2["ratio: 1.0, crossfade: 25"]
    Mode -- "balanced" --> Calc["ratio: 1.0 - strength"]
    Calc --> Out3["ratio: inv, crossfade: 25 * inv"]
```

Sources: [acestep/core/generation/handler/generate_music.py:26-49](), [acestep/inference.py:83-85]()

---

## Performance and VRAM Optimization

The system performs a "VRAM Pre-flight Check" before generation to prevent OOM (Out of Memory) errors.

- **Batch Size Reduction**: The `_vram_preflight_check` [acestep/core/generation/handler/generate_music.py:105-178]() calculates required memory based on `actual_batch_size`, `audio_duration`, and whether `guidance_scale > 1.0` (which doubles activation memory) [acestep/core/generation/handler/generate_music.py:105-160]().
- **Offloading**: If `offload_to_cpu` is enabled, models are loaded one-at-a-time to save VRAM [acestep/core/generation/handler/generate_music.py:131-136]().
- **Quantization**: INT8 weight quantization is recommended for GPUs with <20GB VRAM to maintain performance while reducing footprint [docs/en/GRADIO_GUIDE.md:77-77]().

Sources: [acestep/core/generation/handler/generate_music.py:105-178](), [docs/en/GRADIO_GUIDE.md:70-81]()

---

## Summary Reference Table

| Scenario | Model | steps | guidance | dcw_scaler | lm_temp |
|----------|-------|-------|----------|------------|---------|
| **Fast Preview** | Turbo | 4-6 | 1.0 | 0.02 | 0.85 |
| **High Quality (Instrumental)** | Base | 32-64 | 7.5 | 0.05 | 0.70 |
| **Vocal-Heavy (Thinking)** | Turbo | 8-12 | 1.0 | 0.02 | 0.90 |
| **Style Transfer (Remix)** | Base | 32 | 7.0 | 0.05 | 0.85 |
| **Creative/Experimental** | Base | 64 | 9.0 | 0.08 | 1.20 |

Sources: [docs/en/DCW.md:148-157](), [acestep/inference.py:56-109](), [docs/en/GRADIO_GUIDE.md:104-168]()

---

# Page: Workflow Optimization

# Workflow Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [acestep/core/generation/handler/init_service.py](acestep/core/generation/handler/init_service.py)
- [acestep/core/generation/handler/init_service_catalog.py](acestep/core/generation/handler/init_service_catalog.py)
- [acestep/core/generation/handler/init_service_loader.py](acestep/core/generation/handler/init_service_loader.py)
- [acestep/core/generation/handler/init_service_memory_basic.py](acestep/core/generation/handler/init_service_memory_basic.py)
- [acestep/core/generation/handler/init_service_memory_transfer.py](acestep/core/generation/handler/init_service_memory_transfer.py)
- [acestep/core/generation/handler/init_service_offload_context.py](acestep/core/generation/handler/init_service_offload_context.py)
- [acestep/core/generation/handler/init_service_orchestrator.py](acestep/core/generation/handler/init_service_orchestrator.py)
- [acestep/core/generation/handler/init_service_setup.py](acestep/core/generation/handler/init_service_setup.py)
- [acestep/core/generation/handler/init_service_test.py](acestep/core/generation/handler/init_service_test.py)
- [acestep/core/generation/handler/memory_utils.py](acestep/core/generation/handler/memory_utils.py)
- [acestep/gpu_config.py](acestep/gpu_config.py)
- [acestep/launcher_compat.py](acestep/launcher_compat.py)
- [cli.py](cli.py)
- [docs/en/BENCHMARK.md](docs/en/BENCHMARK.md)
- [docs/en/CLI.md](docs/en/CLI.md)
- [docs/zh/BENCHMARK.md](docs/zh/BENCHMARK.md)
- [profile_inference.py](profile_inference.py)

</details>



## Purpose and Scope

This page covers efficient workflow strategies for music generation in ACE-Step 1.5, focusing on batch generation, automatic background generation (AutoGen), quality scoring, and batch navigation. These features enable rapid exploration of the creative space by generating multiple variants simultaneously and automatically assessing their quality.

For guidance on tuning individual generation parameters, see [Parameter Tuning Guide](). For code integration examples, see [Common Patterns & Examples]().

---

## Overview

ACE-Step 1.5's workflow optimization leverages three key capabilities:

1.  **Fast Inference**: Generation takes seconds per track (under 2s on A100, under 10s on RTX 3090), enabling rapid iteration.
2.  **Batch Generation**: Generate up to 8 tracks simultaneously with the same parameters but different random seeds.
3.  **Intelligent Automation**: AutoGen and automatic scoring reduce manual screening effort.

The core philosophy is **"generate while listening"**—while you review current results, the system prepares the next batch in the background.

**Sources:** [acestep/gpu_config.py:169-178](), [profile_inference.py:8-15]()

---

## Batch Generation System

### Architecture

The batch generation system maintains a persistent queue of generation results with full parameter history, enabling navigation, comparison, and reproduction.

#### Batch Queue Data Structure

```mermaid
graph TB
    subgraph "Batch Queue State (acestep/gradio_ui/events/results_handlers.py)"
        QUEUE["batch_queue<br/>(dict)"]
        BATCH0["Batch 0<br/>{status, audio_paths, seeds, ...}"]
        BATCH1["Batch 1<br/>{status, audio_paths, seeds, ...}"]
        BATCHN["Batch N<br/>{status, audio_paths, seeds, ...}"]
    end
    
    subgraph "Batch Entry Contents (acestep/gradio_ui/events/results_handlers.py:378-418)"
        STATUS["status: str"]
        AUDIO["audio_paths: list[str]"]
        INFO["generation_info: str"]
        SEEDS["seeds: str"]
        CODES["codes: list[str]"]
        SCORES["scores: list[str]"]
        LM_BATCH["allow_lm_batch: bool"]
        BATCH_SIZE["batch_size: int"]
        PARAMS["generation_params: dict"]
        LM_META["lm_generated_metadata: dict"]
        EXTRA["extra_outputs: dict"]
        TIMESTAMP["timestamp: str"]
    end
    
    QUEUE --> BATCH0
    QUEUE --> BATCH1
    QUEUE --> BATCHN
    
    BATCH0 --> STATUS
    BATCH0 --> AUDIO
    BATCH0 --> INFO
    BATCH0 --> SEEDS
    BATCH0 --> CODES
    BATCH0 --> SCORES
    BATCH0 --> LM_BATCH
    BATCH0 --> BATCH_SIZE
    BATCH0 --> PARAMS
    BATCH0 --> LM_META
    BATCH0 --> EXTRA
    BATCH0 --> TIMESTAMP
```

**Batch Queue Storage**

The `store_batch_in_queue` function persists complete generation state:

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `status` | `str` | Generation status ("completed", "error", etc.) |
| `audio_paths` | `list[str]` | Paths to generated audio files and JSON metadata |
| `generation_info` | `str` | Formatted markdown info with timing and metadata |
| `seeds` | `str` | Comma-separated seed values used |
| `codes` | `list[str]` | Audio codes for each track (8 slots) |
| `scores` | `list[str]` | Quality scores for each track (8 slots) |
| `allow_lm_batch` | `bool` | Whether LM batch mode was enabled |
| `batch_size` | `int` | Number of tracks generated |
| `generation_params` | `dict` | **Complete** parameter dictionary for reproduction |
| `lm_generated_metadata` | `dict` | LM-inferred BPM, key, caption, etc. |
| `extra_outputs` | `dict` | Tensors for LRC generation, scoring |
| `timestamp` | `str` | ISO-format generation timestamp |

**Sources:** [acestep/gradio_ui/events/results_handlers.py:378-418]()

---

### Batch Size Selection

The optimal batch size depends on GPU memory, LM initialization state, and generation duration.

#### VRAM Guard and Auto-Reduction

The system automatically validates and reduces batch size based on available VRAM in `MemoryUtilsMixin._vram_guard_reduce_batch` [acestep/core/generation/handler/memory_utils.py:138-195](). It uses conservative estimates (e.g., 0.5 GB base + duration scaling) to prevent OOM [acestep/core/generation/handler/memory_utils.py:169-170]().

**Batch Size Limits by VRAM Tier:**

| VRAM Tier | Max Batch (No LM) | Max Batch (With LM) | Recommended Strategy |
| :--- | :--- | :--- | :--- |
| **Tier 1-2** (≤6GB) | 1 | 0 (Disabled) | Sequential AutoGen |
| **Tier 3-4** (6-12GB) | 2-4 | 2 | Moderate batches |
| **Tier 5** (12-16GB) | 4 | 4 | Balanced batches |
| **Tier 6a** (16-20GB) | 8 | 4 | Large batches |
| **Tier 6b+** (≥20GB) | 8 | 8 | Maximum batches |

**Sources:** [acestep/core/generation/handler/memory_utils.py:138-195](), [acestep/gpu_config.py:34-36](), [acestep/gpu_config.py:173-178]()

---

## AutoGen: Automatic Background Generation

### What is AutoGen?

AutoGen automatically generates the next batch in the background while you review current results. It uses the **same parameters** but **new random seeds**, enabling continuous exploration.

#### AutoGen Architecture

```mermaid
graph LR
    subgraph "User Actions (Gradio UI)"
        REVIEW["User Reviews<br/>Batch N"]
        NAVIGATE["Navigate to<br/>Batch N+1"]
    end
    
    subgraph "AutoGen Background Process (acestep/gradio_ui/events/results_handlers.py)"
        DETECT["Detect Batch N<br/>Complete"]
        COPY_PARAMS["Copy Params<br/>from Batch N"]
        NEW_SEEDS["Generate New<br/>Random Seeds"]
        GENERATE["generate_with_progress()"]
        STORE["store_batch_in_queue()"]
    end
    
    REVIEW --> DETECT
    DETECT --> COPY_PARAMS
    COPY_PARAMS --> NEW_SEEDS
    NEW_SEEDS --> GENERATE
    GENERATE --> STORE
    STORE --> NAVIGATE
    
    NAVIGATE -.Next.-> REVIEW
```

**Sources:** [acestep/gradio_ui/events/results_handlers.py:378-418](), [acestep/core/generation/handler/memory_utils.py:138-150]()

---

## Quality Scoring System

### Overview

ACE-Step provides two complementary scoring mechanisms to assess generation quality automatically:

1.  **PMI-Based Text Alignment Score**: Evaluates prompt-audio semantic coherence [acestep/gradio_ui/events/results_handlers.py:1006-1018]().
2.  **DiT Lyrics Alignment Score**: Measures lyric-audio synchronization accuracy [acestep/gradio_ui/events/results_handlers.py:1020-1071]().

#### Scoring Architecture

```mermaid
graph TB
    subgraph "Input Data (acestep/gradio_ui/events/results_handlers.py)"
        AUDIO_CODES["audio_codes: str"]
        CAPTION["caption: str"]
        LYRICS["lyrics: str"]
        LM_META["lm_generated_metadata"]
        METAS["bpm, key_scale, etc."]
        TENSORS["pred_latent,<br/>encoder_hidden_states,<br/>lyric_token_ids"]
    end
    
    subgraph "Scoring Components (acestep/gradio_ui/events/results_handlers.py:944-1074)"
        PMI_SCORER["calculate_pmi_score()"]
        DIT_SCORER["calculate_dit_lyrics_score()"]
    end
    
    subgraph "Scores"
        PMI_SCORE["PMI Score<br/>(0-100)"]
        ALIGN_SCORE["Lyrics Alignment<br/>(0-1)"]
        COMBINED["Combined Display"]
    end
    
    AUDIO_CODES --> PMI_SCORER
    CAPTION --> PMI_SCORER
    LYRICS --> PMI_SCORER
    LM_META --> PMI_SCORER
    METAS --> PMI_SCORER
    
    TENSORS --> DIT_SCORER
    
    PMI_SCORER --> PMI_SCORE
    DIT_SCORER --> ALIGN_SCORE
    
    PMI_SCORE --> COMBINED
    ALIGN_SCORE --> COMBINED
```

**Sources:** [acestep/gradio_ui/events/results_handlers.py:944-1074]()

---

## Performance Optimization

### VAE Decoding Optimization

The system optimizes VAE decoding based on available memory using `MemoryUtilsMixin._get_auto_decode_chunk_size` [acestep/core/generation/handler/memory_utils.py:81-117]().

| Free VRAM | Chunk Size | Strategy |
| :--- | :--- | :--- |
| ≥24GB | 512 | Full GPU Decode |
| 16-24GB | 384 | Tiled GPU Decode |
| 12-16GB | 256 | Conservative Tiled |
| <12GB | 128 | High Tiling / CPU Fallback |

**Sources:** [acestep/core/generation/handler/memory_utils.py:81-117](), [acestep/core/generation/handler/memory_utils.py:118-136]()

### Mixed Precision and Quantization

ACE-Step 1.5 utilizes `torchao` for quantization to reduce VRAM footprints.
- **Implementation**: `InitServiceLoaderMixin._apply_dit_quantization` applies quantization to DiT linear layers [acestep/core/generation/handler/init_service_loader.py:92-113]().
- **Modes**: Supports `int8_weight_only`, `fp8_weight_only`, and `w8a8_dynamic` [acestep/core/generation/handler/init_service_loader.py:79-90]().

**Sources:** [acestep/core/generation/handler/init_service_loader.py:79-113](), [acestep/core/generation/handler/init_service_orchestrator.py:102-107]()

### CPU Offloading

For systems with limited VRAM, ACE-Step can offload model components to CPU memory. This is managed by the `InitServiceOrchestratorMixin` during service initialization.

-   **`offload_to_cpu`**: A general flag to enable CPU offloading for various components.
-   **`offload_dit_to_cpu`**: Specifically controls offloading of the DiT model.
-   **Automatic Detection**: The system automatically determines if offloading is necessary based on detected VRAM and the `VRAM_AUTO_OFFLOAD_THRESHOLD_GB` [acestep/gpu_config.py:36]().
-   **Implementation**: The `InitServiceOrchestratorMixin.initialize_service` method sets these flags [acestep/core/generation/handler/init_service_orchestrator.py:76-77](), and `MemoryUtilsMixin._vram_guard_reduce_batch` considers `offload_to_cpu` when determining batch sizes [acestep/core/generation/handler/memory_utils.py:153-162]().

**Sources:** [acestep/core/generation/handler/init_service_orchestrator.py:76-77](), [acestep/gpu_config.py:36](), [acestep/core/generation/handler/memory_utils.py:153-162]()

### Torch Compile

`torch.compile` can significantly speed up inference by optimizing the model graph.

-   **Activation**: Controlled by the `compile_model` parameter in `initialize_service` [acestep/core/generation/handler/init_service_orchestrator.py:54]().
-   **Platform Specifics**:
    -   **CUDA**: `torch.compile` is fully supported.
    -   **MPS (Apple Silicon)**: `torch.compile` is not directly supported. Instead, MLX components are compiled using `mx.compile` if `use_mlx_dit` is enabled and `mlx_compile_requested` is true [acestep/core/generation/handler/init_service_setup.py:70-77]().
-   **Workarounds**: For older CUDA devices that do not support boolean `argsort` operations, a workaround is applied in `InitServiceLoaderMixin._apply_cuda_bool_argsort_workaround` to ensure compatibility with `torch.compile` [acestep/core/generation/handler/init_service_loader.py:35-77]().

**Sources:** [acestep/core/generation/handler/init_service_orchestrator.py:54](), [acestep/core/generation/handler/init_service_setup.py:70-77](), [acestep/core/generation/handler/init_service_loader.py:35-77]()

---

## Recommended Workflows

### Workflow 1: Rapid Exploration (A100/3090)

**Objective**: Quickly discover promising creative directions.
- **Batch Size**: 8
- **AutoGen**: Enabled
- **Auto-Score**: Enabled
- **LM Thinking**: Enabled (via `LLMHandler`)

### Workflow 2: Low VRAM Efficiency (4-6GB)

**Objective**: Stable generation on consumer laptops.
- **LM Initialization**: Disabled or CPU-offloaded [acestep/core/generation/handler/init_service_orchestrator.py:76-77]().
- **Offload**: `offload_to_cpu` enabled [acestep/core/generation/handler/init_service_orchestrator.py:76-77]().
- **Quantization**: `int8_weight_only` enabled [acestep/core/generation/handler/init_service_loader.py:81-83]().
- **VAE Decode**: Tiled mode (Chunk Size 128) [acestep/core/generation/handler/memory_utils.py:115]().

**Sources:** [acestep/core/generation/handler/init_service_orchestrator.py:76-107](), [acestep/core/generation/handler/memory_utils.py:118-136](), [acestep/core/generation/handler/init_service_loader.py:79-90]()

---

# Page: Training a Custom LoRA

# Training a Custom LoRA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [acestep/core/generation/handler/lora/controls_test.py](acestep/core/generation/handler/lora/controls_test.py)
- [acestep/training/__init__.py](acestep/training/__init__.py)
- [acestep/training/configs.py](acestep/training/configs.py)
- [acestep/training/data_module.py](acestep/training/data_module.py)
- [acestep/training/dataset_builder.py](acestep/training/dataset_builder.py)
- [acestep/training/lora_checkpoint.py](acestep/training/lora_checkpoint.py)
- [acestep/training/lora_injection.py](acestep/training/lora_injection.py)
- [acestep/training/lora_utils.py](acestep/training/lora_utils.py)
- [acestep/training/test_lora_utils.py](acestep/training/test_lora_utils.py)
- [acestep/training/trainer.py](acestep/training/trainer.py)
- [acestep/training_v2/__init__.py](acestep/training_v2/__init__.py)
- [acestep/training_v2/cli/args.py](acestep/training_v2/cli/args.py)
- [acestep/training_v2/cli/common.py](acestep/training_v2/cli/common.py)
- [acestep/training_v2/cli/config_builder.py](acestep/training_v2/cli/config_builder.py)
- [acestep/training_v2/cli/train_fixed.py](acestep/training_v2/cli/train_fixed.py)
- [acestep/training_v2/cli/train_fixed_standalone_test.py](acestep/training_v2/cli/train_fixed_standalone_test.py)
- [acestep/training_v2/cli/validation.py](acestep/training_v2/cli/validation.py)
- [acestep/training_v2/configs.py](acestep/training_v2/configs.py)
- [acestep/training_v2/estimate.py](acestep/training_v2/estimate.py)
- [acestep/training_v2/optim.py](acestep/training_v2/optim.py)
- [acestep/training_v2/tensorboard_utils.py](acestep/training_v2/tensorboard_utils.py)
- [docs/en/Large_Scale_SFT_Training_Guide.md](docs/en/Large_Scale_SFT_Training_Guide.md)
- [docs/en/LoRA_Training_Tutorial.md](docs/en/LoRA_Training_Tutorial.md)
- [docs/ja/LoRA_Training_Tutorial.md](docs/ja/LoRA_Training_Tutorial.md)
- [docs/ko/LoRA_Training_Tutorial.md](docs/ko/LoRA_Training_Tutorial.md)
- [docs/zh/LoRA_Training_Tutorial.md](docs/zh/LoRA_Training_Tutorial.md)

</details>



This tutorial provides a step-by-step guide for collecting audio data, preparing a dataset, training a custom LoRA (Low-Rank Adaptation) adapter for the ACE-Step DiT model, and deploying the trained model. LoRA training enables fine-tuning the model to generate music in specific styles, genres, or with particular characteristics without modifying the base model weights.

**Scope**: This page covers the practical workflow for end-to-end LoRA training. For architectural details about the training system components, see **6. LoRA Training System**. For information about loading and using trained LoRA weights during generation, see **8.6. LoRA Management**.

**Prerequisites**: 
- ACE-Step service initialized with DiT model and LLM enabled.
- Audio files in supported formats (`.wav`, `.mp3`, `.flac`, `.ogg`, `.opus`) [docs/en/LoRA_Training_Tutorial.md:30]().
- Sufficient GPU memory (16GB minimum, 20GB+ recommended for long tracks) [docs/en/LoRA_Training_Tutorial.md:5-9]().
- Required packages: `peft`, `lightning`, and optionally `bitsandbytes` for 8-bit optimization [acestep/training/trainer.py:22-41]().

---

## When to Use LoRA Training

LoRA training is appropriate when you need the model to:

| Use Case | Description | Example |
|----------|-------------|---------|
| **Style Transfer** | Learn specific musical styles or production techniques | 8-bit retro game music, lo-fi hip hop |
| **Genre Specialization** | Improve quality for underrepresented genres | Regional folk music, experimental electronic |
| **Artist Emulation** | Capture characteristics of specific artists | Particular Timbre, specific mixing style |
| **Custom Instruments** | Generate music featuring specific instruments | Traditional instruments, unique synth patches |

**Important**: LoRA adapters modify only the DiT decoder's attention layers. They do not retrain the VAE or text encoder. The base model must already understand the general musical concepts you're targeting.

Sources: [acestep/training/lora_injection.py:116-133](), [docs/en/LoRA_Training_Tutorial.md:14-19]()

---

## Complete Training Workflow

The ACE-Step training pipeline is split into a two-pass preprocessing phase (to minimize VRAM) followed by the actual training loop.

### System Data Flow

```mermaid
graph TB
    subgraph "Phase_1_Dataset_Preparation"
        A1["Audio Files<br/>(wav/mp3/flac)"]
        A2["DatasetBuilder<br/>acestep/training/dataset_builder.py"]
        A3["Auto Labeling<br/>LLMHandler.generate()"]
        A4["Manual Editing<br/>Gradio UI"]
        A5["dataset.json<br/>Manifest"]
        
        A1 --> A2
        A2 --> A3
        A3 --> A4
        A4 --> A5
    end
    
    subgraph "Phase_2_Preprocessing_Passes"
        B1["Pass 1: Light Models<br/>VAE + Text Encoder"]
        B2["Intermediate .tmp.pt<br/>Latents + Embeddings"]
        B3["Pass 2: Heavy Models<br/>DiT Encoder"]
        B4["Final .pt Tensors<br/>acestep/training/data_module.py"]
        
        A5 --> B1
        B1 --> B2
        B2 --> B3
        B3 --> B4
    end
    
    subgraph "Phase_3_Training"
        C1["LoRA Injection<br/>inject_lora_into_dit()"]
        C2["LoRATrainer<br/>acestep/training/trainer.py"]
        C3["Lightning Fabric<br/>Mixed Precision Loop"]
        C4["Checkpoints<br/>adapter_model.safetensors"]
        
        B4 --> C2
        C1 --> C2
        C2 --> C3
        C3 --> C4
    end
    
    subgraph "Phase_4_Deployment"
        D1["Load LoRA<br/>AceStepHandler.load_lora()"]
        D2["Inference<br/>Generation with Adapter"]
        
        C4 --> D1
        D1 --> D2
    end
```

Sources: [acestep/training/trainer.py:1-10](), [acestep/training/data_module.py:35-46](), [acestep/training/dataset_builder.py:1-14]()

---

## Step 1: Data Preparation

Training data consists of an audio file, a corresponding `.lyrics.txt` file, and metadata (BPM, key, caption) [docs/en/LoRA_Training_Tutorial.md:28-33]().

### Directory Structure
```
dataset/
├── song1.mp3               # Audio
├── song1.lyrics.txt        # Lyrics (Timestamps removed)
├── song1.json              # Optional: Manual annotations
└── song1.caption.txt       # Optional: Manual caption
```

### Automatic Annotation
You can use external tools like **Key-BPM-Finder** to export a CSV with BPM and Key info [docs/en/LoRA_Training_Tutorial.md:148-166](). For captions, the system provides an "Auto Label" feature using the `LLMHandler` via the Gradio UI [docs/en/LoRA_Training_Tutorial.md:172-176]().

Sources: [docs/en/LoRA_Training_Tutorial.md:35-62](), [docs/en/LoRA_Training_Tutorial.md:148-166]()

---

## Step 2: Preprocessing to Tensors

Preprocessing is a critical step that pre-computes VAE latents and text embeddings. This allows the training loop to run without loading the VAE or Text Encoder, significantly saving VRAM [acestep/training/data_module.py:35-46]().

### Preprocessed Dataset
The `PreprocessedTensorDataset` loads pre-computed tensors directly [acestep/training/data_module.py:35-46]():
- `target_latents`: VAE-encoded audio [T, 64].
- `encoder_hidden_states`: Text encoder output [L, D].
- `context_latents`: Source context [T, 65].
- `attention_mask`: Audio latent mask.

The `collate_preprocessed_batch` function handles variable-length tensors by padding to the longest in the batch [acestep/training/data_module.py:152-162]().

Sources: [acestep/training/data_module.py:35-149](), [acestep/training/data_module.py:152-162]()

---

## Step 3: LoRA Configuration

Before training, define the adapter parameters using `LoRAConfig` [acestep/training/configs.py:12-21]() or `LoKRConfig` for Kronecker decomposition [acestep/training/configs.py:42-59]().

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `r` (Rank) | 8 | Dimension of low-rank matrices. Higher = more capacity. |
| `alpha` | 16 | Scaling factor. Usually 2x the rank. |
| `dropout` | 0.1 | Regularization to prevent overfitting. |
| `target_modules` | `["q_proj", "k_proj", "v_proj", "o_proj"]` | Linear layers to inject adapters into. |

### Injection Logic
The `inject_lora_into_dit` function unwraps the model using `_unwrap_decoder` [acestep/training/lora_injection.py:77-113]() and uses the `peft` library to apply the configuration [acestep/training/lora_injection.py:168-214]().

Sources: [acestep/training/configs.py:11-38](), [acestep/training/lora_injection.py:77-113](), [acestep/training/lora_injection.py:168-214]()

---

## Step 4: Training Execution

Training is performed using the `LoRATrainer` class, which utilizes **Lightning Fabric** for mixed-precision acceleration [acestep/training/trainer.py:4-6]().

### The Training Loop
The trainer uses a **Discrete Timestep Schedule** for the Turbo model [acestep/training/trainer.py:61-70](). It randomly samples one of 8 timesteps per training step [acestep/training/configs.py:84-86]().

```mermaid
graph LR
    subgraph "LoRATrainer.train_loop"
        A["Load Batch<br/>PreprocessedDataModule"]
        B["Sample Timestep<br/>TURBO_SHIFT3_TIMESTEPS"]
        C["Forward Pass<br/>DiT + LoRA Adapters"]
        D["Compute Loss<br/>Flow Matching MSE"]
        E["Backward Pass<br/>fabric.backward()"]
        F["Optimizer Step<br/>AdamW / bnb.AdamW8bit"]
        
        A --> B --> C --> D --> E --> F --> A
    end
```

### Memory Optimizations
- **8-bit Adam**: Uses `bitsandbytes` to reduce optimizer state memory [acestep/training/trainer.py:33-41]().
- **Mixed Precision**: Automatically selects `bf16-mixed` for CUDA/XPU or `16-mixed` for MPS [acestep/training/trainer.py:91-99]().
- **Gradient Checkpointing**: Can be enabled in `TrainingConfig` to trade compute for VRAM [acestep/training/configs.py:116]().

Sources: [acestep/training/trainer.py:91-99](), [acestep/training/configs.py:79-130]()

---

## Step 5: Checkpointing and Deployment

### Saving Weights
The system saves both full training checkpoints (including optimizer state) and standalone LoRA weights [acestep/training/lora_checkpoint.py:45-49]().
- `save_lora_weights`: Exports the weights compatible with the inference engine [acestep/training/trainer.py:45-49]().
- `merge_lora_weights`: Permanently integrates LoRA adaptations into the base model weights [acestep/training/lora_utils.py:25-43]().

### Deployment
To use the custom LoRA, the weights are loaded into the model at runtime. The `get_lora_info` function can be used to verify the adapter is active [acestep/training/lora_utils.py:46-82]().

Sources: [acestep/training/lora_utils.py:25-43](), [acestep/training/lora_utils.py:46-82](), [acestep/training/lora_checkpoint.py:45-49]()

---

## Troubleshooting

- **Non-finite Gradients**: The trainer includes a detailed logger `_count_nonfinite_grads_detailed` to identify which LoRA layer is producing NaNs or Infs [acestep/training/trainer.py:160-201]().
- **PEFT Availability**: Use `check_peft_available()` to verify the environment is ready for training [acestep/training/lora_utils.py:20-22]().
- **Windows Workers**: On Windows, `num_workers` is automatically defaulted to 0 in the CLI to avoid multiprocessing spawn issues [acestep/training_v2/cli/args.py:15]().

Sources: [acestep/training/trainer.py:160-201](), [acestep/training/lora_utils.py:20-22](), [acestep/training_v2/cli/args.py:15]()

---

# Page: Common Patterns & Examples

# Common Patterns & Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/acestep-lyrics-transcription/SKILL.md](.claude/skills/acestep-lyrics-transcription/SKILL.md)
- [.claude/skills/acestep-lyrics-transcription/scripts/acestep-lyrics-transcription.sh](.claude/skills/acestep-lyrics-transcription/scripts/acestep-lyrics-transcription.sh)
- [.claude/skills/acestep-lyrics-transcription/scripts/config.example.json](.claude/skills/acestep-lyrics-transcription/scripts/config.example.json)
- [.claude/skills/acestep/SKILL.md](.claude/skills/acestep/SKILL.md)
- [.claude/skills/acestep/scripts/acestep.sh](.claude/skills/acestep/scripts/acestep.sh)
- [.claude/skills/acestep/scripts/config.example.json](.claude/skills/acestep/scripts/config.example.json)
- [README.md](README.md)
- [acestep/core/generation/handler/generate_music.py](acestep/core/generation/handler/generate_music.py)
- [acestep/core/generation/handler/generate_music_execute.py](acestep/core/generation/handler/generate_music_execute.py)
- [acestep/core/generation/handler/generate_music_execute_test.py](acestep/core/generation/handler/generate_music_execute_test.py)
- [acestep/core/generation/handler/generate_music_request.py](acestep/core/generation/handler/generate_music_request.py)
- [acestep/core/generation/handler/generate_music_request_test.py](acestep/core/generation/handler/generate_music_request_test.py)
- [acestep/core/generation/handler/service_generate.py](acestep/core/generation/handler/service_generate.py)
- [acestep/core/generation/handler/service_generate_execute.py](acestep/core/generation/handler/service_generate_execute.py)
- [acestep/inference.py](acestep/inference.py)
- [acestep/ui/gradio/api/api_routes.py](acestep/ui/gradio/api/api_routes.py)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/en/INSTALL.md](docs/en/INSTALL.md)
- [docs/en/UI_SUPPORT.md](docs/en/UI_SUPPORT.md)
- [docs/ja/INSTALL.md](docs/ja/INSTALL.md)
- [docs/zh/INSTALL.md](docs/zh/INSTALL.md)
- [start_api_server_rocm.bat](start_api_server_rocm.bat)

</details>



This page provides practical code examples and common integration patterns for ACE-Step 1.5. It demonstrates how to use the system programmatically, covering typical workflows, parameter handling, and integration strategies.

## Handler Initialization Patterns

### Basic Handler Setup

The foundation of all programmatic access is initializing the core handlers. The system provides three main handler classes: `AceStepHandler` for DiT operations, `LLMHandler` for language model tasks, and `DatasetHandler` for training data management.

**Diagram: Natural Language Space to Code Entity Space (Initialization)**
```mermaid
graph TB
    subgraph "Natural Language Space (User Intent)"
        UI_REQ["User wants to start the service"]
        HW_REQ["User wants to optimize for hardware"]
    end

    subgraph "Code Entity Space (System Implementation)"
        HANDLER["AceStepHandler class<br/>(acestep/inference.py)"]
        LLM_H["LLMHandler class<br/>(acestep/llm_inference.py)"]
        INIT_M["InitServiceMixin<br/>(acestep/core/generation/handler/generate_music.py)"]
        GPU_C["get_global_gpu_config()<br/>(acestep/gpu_config.py)"]
    end

    UI_REQ --> INIT_M
    HW_REQ --> GPU_C
    INIT_M --> HANDLER
    INIT_M --> LLM_H
    GPU_C -.-> INIT_M
```
**Sources:** [acestep/inference.py:240-240](), [acestep/gpu_config.py:17-17](), [docs/en/INSTALL.md:31-32]()

### Pattern 1: Simple Initialization
For quick prototyping or when using default models, the `AceStepHandler` acts as a unified entry point for DiT and VAE operations [acestep/inference.py:240-240]().

```python
from acestep.inference import AceStepHandler

# Create handlers with defaults
dit_handler = AceStepHandler()

# Auto-initialize with defaults (downloads models if needed)
# The initialize_service method is provided via InitServiceMixin
init_status, enable_generate = dit_handler.initialize_service(
    config_path="acestep-v15-turbo",  # or None for auto-detect
    device="auto"
)
```
**Sources:** [acestep/inference.py:240-240]()

### Pattern 2: GPU-Aware Initialization
Automatically adapt to available hardware using the tier system [docs/en/INSTALL.md:31-32](). The system detects VRAM and sets defaults for offloading and quantization.

```python
from acestep.gpu_config import get_global_gpu_config as get_gpu_cfg
from acestep.inference import AceStepHandler

# Detect GPU configuration
gpu_config = get_gpu_cfg()

# Initialize DiT with appropriate settings based on VRAM
dit_handler = AceStepHandler()
# For Tier 1-4 (<=12GB), CPU offloading is often enabled by default
offload = gpu_config.gpu_memory_gb < 16

init_status, enable_generate = dit_handler.initialize_service(
    config_path="acestep-v15-turbo",
    device="auto",
    offload_to_cpu=offload,
    # Example: Enable INT8 quantization if VRAM is low
    # int8_quantization="torchao_int8" if gpu_config.gpu_memory_gb < 20 else None
)
```
**Sources:** [acestep/gpu_config.py:17-17](), [docs/en/INSTALL.md:31-32]()

## Generation Patterns

### Pattern 3: Text2Music with Chain-of-Thought
The `GenerationParams` dataclass defines the schema for music requests, including `thinking` mode which enables LM-based planning [acestep/inference.py:56-109]().

**Diagram: Natural Language Space to Code Entity Space (Generation Flow)**
```mermaid
graph LR
    subgraph "Natural Language Space"
        PROMPT["'A melancholic jazz song'"]
        LYRICS["'[Verse] Blue moon...'"]
    end

    subgraph "Code Entity Space"
        PARAMS["GenerationParams<br/>(acestep/inference.py)"]
        GEN_FUNC["generate_music()<br/>(acestep/inference.py)"]
        LLM_PROC["MetadataConstrainedLogitsProcessor<br/>(acestep/llm_inference.py)"]
        DIT_STEP["AceStepHandler.service_generate()<br/>(acestep/core/generation/handler/service_generate.py)"]
    end

    PROMPT --> PARAMS
    LYRICS --> PARAMS
    PARAMS --> GEN_FUNC
    GEN_FUNC --> LLM_PROC
    LLM_PROC --> DIT_STEP
```
**Sources:** [acestep/inference.py:56-109](), [acestep/inference.py:100-109](), [acestep/core/generation/handler/service_generate.py:20-68]()

```python
from acestep.inference import GenerationParams, GenerationConfig, generate_music

params = GenerationParams(
    caption="upbeat electronic dance music with heavy bass",
    lyrics="[Verse]\nEnergy rising high",
    bpm=128,
    duration=30.0,
    thinking=True,  # Enable Chain-of-Thought reasoning
    use_cot_metas=True
)

config = GenerationConfig(batch_size=2, audio_format="flac")
# Assuming dit_handler and llm_handler are initialized
# result = generate_music(dit_handler, llm_handler, params, config)
```
**Sources:** [acestep/inference.py:56-109](), [acestep/inference.py:225-233]()

### Pattern 4: Cover and Repaint Tasks
Transform style or edit specific regions by setting the `task_type` [acestep/inference.py:161-166]().

```python
from acestep.inference import GenerationParams

# Style Transfer (Cover)
cover_params = GenerationParams(
    task_type="cover",
    src_audio="path/to/original.wav", # Path to the source audio file
    audio_cover_strength=0.75, # 0.0-1.0 adherence to source
    caption="rock version with heavy drums"
)

# Local Editing (Repaint)
repaint_params = GenerationParams(
    task_type="repaint",
    src_audio="path/to/original.wav", # Path to the source audio file
    repainting_start=10.0, # Start time in seconds for the region to repaint
    repainting_end=20.0,   # End time in seconds for the region to repaint
    caption="change this section to a guitar solo"
)
```
**Sources:** [acestep/inference.py:161-166](), [acestep/inference.py:194-196]()

## Integration Patterns

### Pattern 5: REST API Integration
The API server provides asynchronous task management via `task_id`. The Gradio UI also exposes a compatible API [acestep/ui/gradio/api/api_routes.py:1-4]().

| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/release_task` | POST | Submit generation task, returns `task_id` |
| `/query_result` | POST | Check status (0=queued, 1=success, 2=failed) |
| `/v1/audio` | GET | Download generated file via path |

**Sources:** [acestep/ui/gradio/api/api_routes.py:1-4](), [acestep/ui/gradio/api/api_routes.py:190-210]()

### Pattern 6: Example JSON Usage
ACE-Step bundles 400+ example JSON files for `simple_mode` and `text2music` [acestep/ui/gradio/api/api_routes.py:134-163](). These can be used to seed random generations.

```python
import os
import json
from typing import List, Dict, Any

# This function is used internally by the API routes to load examples
def _load_all_examples(sample_mode: str = "simple_mode") -> List[Dict[str, Any]]:
    """Load all example JSON files from examples directory"""
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if sample_mode == "simple_mode":
        examples_dir = os.path.join(project_root, "examples", "simple_mode")
    else:
        examples_dir = os.path.join(project_root, "examples", "text2music")

    if not os.path.isdir(examples_dir):
        return []

    all_examples = []
    for filename in os.listdir(examples_dir):
        if filename.endswith(".json"):
            filepath = os.path.join(examples_dir, filename)
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        all_examples.extend(data)
                    elif isinstance(data, dict):
                        all_examples.append(data)
            except Exception:
                pass
    return all_examples

# Example usage:
simple_mode_examples = _load_all_examples("simple_mode")
text2music_examples = _load_all_examples("text2music")

print(f"Loaded {len(simple_mode_examples)} simple_mode examples.")
print(f"Loaded {len(text2music_examples)} text2music examples.")
```
**Sources:** [acestep/ui/gradio/api/api_routes.py:134-158]()

### Pattern 7: CLI and Skill Integration
For LLM agents (like Claude), the system provides a specialized bash script and skill definition [.claude/skills/acestep/SKILL.md:7-11]().

```bash
# Navigate to the skill directory
cd {project_root}/.claude/skills/acestep/

# Generate using the skill script
./scripts/acestep.sh generate -c "pop song" -l "[Verse] Lyrics..." --duration 60
```
**Sources:** [.claude/skills/acestep/scripts/acestep.sh:7-13](), [.claude/skills/acestep/SKILL.md:62-75]()

## Hardware & Deployment Adaptation

### Pattern 8: VRAM-Based Tiering
The system automatically restricts features based on detected VRAM to prevent OOM [docs/en/INSTALL.md:31-32]().

| VRAM | Tier | Recommended LM | Backend |
| :--- | :--- | :--- | :--- |
| <6GB | Tier 1-2 | Pure DiT (No LM) | N/A |
| 6-8GB | Tier 3 | 0.6B LM | PyTorch (`pt`) |
| 8-20GB | Tier 4-5 | 1.7B LM | `vllm` / `mlx` |
| >24GB | Tier 6+ | 4B LM | `vllm` |

**Sources:** [docs/en/INSTALL.md:31-32](), [docs/zh/INSTALL.md:29-32]()

### Pattern 9: Environment Configuration
Use `.env` to persist settings across updates, avoiding hardcoded changes in launch scripts. This is reflected in the launch scripts which read environment variables [docs/en/INSTALL.md:160-192]().

```bash
# .env example (create this file in the project root)
ACESTEP_CONFIG_PATH=acestep-v15-turbo
ACESTEP_LM_MODEL_PATH=acestep-5Hz-lm-1.7B
ACESTEP_LM_BACKEND=vllm
ACESTEP_INIT_LLM=auto
```
**Sources:** [docs/en/INSTALL.md:160-192](), [docs/zh/INSTALL.md:160-192]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [acestep/acestep_v15_pipeline.py](acestep/acestep_v15_pipeline.py)
- [acestep/api_server.py](acestep/api_server.py)
- [acestep/core/generation/handler/__init__.py](acestep/core/generation/handler/__init__.py)
- [acestep/core/generation/handler/generate_music.py](acestep/core/generation/handler/generate_music.py)
- [acestep/core/generation/handler/generate_music_execute.py](acestep/core/generation/handler/generate_music_execute.py)
- [acestep/core/generation/handler/generate_music_execute_test.py](acestep/core/generation/handler/generate_music_execute_test.py)
- [acestep/core/generation/handler/generate_music_request.py](acestep/core/generation/handler/generate_music_request.py)
- [acestep/core/generation/handler/generate_music_request_test.py](acestep/core/generation/handler/generate_music_request_test.py)
- [acestep/core/generation/handler/memory_utils.py](acestep/core/generation/handler/memory_utils.py)
- [acestep/core/generation/handler/service_generate.py](acestep/core/generation/handler/service_generate.py)
- [acestep/core/generation/handler/service_generate_execute.py](acestep/core/generation/handler/service_generate_execute.py)
- [acestep/core/generation/handler/training_preset.py](acestep/core/generation/handler/training_preset.py)
- [acestep/core/generation/handler/training_preset_test.py](acestep/core/generation/handler/training_preset_test.py)
- [acestep/gpu_config.py](acestep/gpu_config.py)
- [acestep/handler.py](acestep/handler.py)
- [acestep/inference.py](acestep/inference.py)
- [acestep/llm_backend_compat.py](acestep/llm_backend_compat.py)
- [acestep/llm_backend_compat_test.py](acestep/llm_backend_compat_test.py)
- [acestep/llm_inference.py](acestep/llm_inference.py)
- [acestep/llm_inference_cfg_fixes_test.py](acestep/llm_inference_cfg_fixes_test.py)
- [acestep/models/base/modeling_acestep_v15_base.py](acestep/models/base/modeling_acestep_v15_base.py)
- [acestep/models/sft/modeling_acestep_v15_base.py](acestep/models/sft/modeling_acestep_v15_base.py)
- [acestep/models/turbo/modeling_acestep_v15_turbo.py](acestep/models/turbo/modeling_acestep_v15_turbo.py)
- [acestep/models/xl_base/modeling_acestep_v15_xl_base.py](acestep/models/xl_base/modeling_acestep_v15_xl_base.py)
- [acestep/models/xl_sft/modeling_acestep_v15_xl_base.py](acestep/models/xl_sft/modeling_acestep_v15_xl_base.py)
- [acestep/models/xl_turbo/modeling_acestep_v15_xl_turbo.py](acestep/models/xl_turbo/modeling_acestep_v15_xl_turbo.py)
- [acestep/training/__init__.py](acestep/training/__init__.py)
- [acestep/training/configs.py](acestep/training/configs.py)
- [acestep/training/data_module.py](acestep/training/data_module.py)
- [acestep/training/dataset_builder.py](acestep/training/dataset_builder.py)
- [acestep/training/lora_checkpoint.py](acestep/training/lora_checkpoint.py)
- [acestep/training/lora_injection.py](acestep/training/lora_injection.py)
- [acestep/training/lora_utils.py](acestep/training/lora_utils.py)
- [acestep/training/test_lora_utils.py](acestep/training/test_lora_utils.py)
- [acestep/training/trainer.py](acestep/training/trainer.py)
- [acestep/training_v2/__init__.py](acestep/training_v2/__init__.py)
- [acestep/training_v2/cli/args.py](acestep/training_v2/cli/args.py)
- [acestep/training_v2/cli/common.py](acestep/training_v2/cli/common.py)
- [acestep/training_v2/cli/config_builder.py](acestep/training_v2/cli/config_builder.py)
- [acestep/training_v2/cli/train_fixed.py](acestep/training_v2/cli/train_fixed.py)
- [acestep/training_v2/cli/train_fixed_standalone_test.py](acestep/training_v2/cli/train_fixed_standalone_test.py)
- [acestep/training_v2/cli/validation.py](acestep/training_v2/cli/validation.py)
- [acestep/training_v2/configs.py](acestep/training_v2/configs.py)
- [acestep/training_v2/estimate.py](acestep/training_v2/estimate.py)
- [acestep/training_v2/optim.py](acestep/training_v2/optim.py)
- [acestep/training_v2/tensorboard_utils.py](acestep/training_v2/tensorboard_utils.py)
- [docs/en/Large_Scale_SFT_Training_Guide.md](docs/en/Large_Scale_SFT_Training_Guide.md)
- [uv.lock](uv.lock)

</details>





This page defines codebase-specific terminology, architectural jargon, and domain concepts used throughout the ACE-Step 1.5 repository. It serves as a technical reference for onboarding engineers to map conceptual terms to their respective code implementations.

## 1. Core Architecture Terms

### DiT (Diffusion Transformer)
The backbone of the music synthesis engine. Unlike traditional U-Net based diffusion models, ACE-Step uses a Transformer architecture to process audio latents.
*   **Implementation**: Managed via `AceStepHandler` [acestep/handler.py:62-101]().
*   **Role**: Performs the iterative denoising process to generate audio codes from Gaussian noise, guided by cross-attention to text and metadata embeddings.

### 5Hz LM (Language Model)
A specialized causal language model (based on Qwen architecture) that acts as a "Music Planner." It operates at a 5Hz token rate to generate high-level semantic blueprints.
*   **Implementation**: `LLMHandler` [acestep/llm_inference.py:48-82]().
*   **Role**: Performs Chain-of-Thought (CoT) reasoning to expand user prompts into detailed captions, metadata (BPM, Key), and initial audio semantic codes.

### VAE (Variational Autoencoder)
The component responsible for compressing raw audio waveforms into a compact latent space (encoding) and reconstructing them back into audible sound (decoding).
*   **Implementation**: Initialized in `AceStepHandler.__init__` [acestep/handler.py:111]().
*   **Acceleration**: On Apple Silicon, a native MLX implementation is used via `MlxVaeInitMixin` [acestep/handler.py:86]().

### Hybrid LM-DiT Pipeline
The end-to-end generation flow where the LM first generates a "plan" (semantic codes and metadata), which is then used as a condition for the DiT to synthesize the final high-fidelity audio.

**System Mapping: Natural Language to Code Entities**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Write a jazz song'"] -- "User Input" --> B["Music Planner"]
        B -- "Blueprint" --> C["Synthesis Engine"]
        C -- "Latent Audio" --> D["Audio Renderer"]
    end

    subgraph "Code Entity Space"
        B1["LLMHandler.generate_music_code()"]
        C1["AceStepHandler.service_generate()"]
        D1["AceStepHandler.vae_decode()"]
    end

    B -.-> B1
    C -.-> C1
    D -.-> D1
    
    B1 -- "GenerationParams" --> C1
    C1 -- "torch.Tensor (Latents)" --> D1
```
Sources: [acestep/handler.py:62-100](), [acestep/llm_inference.py:48-82](), [acestep/inference.py:41-94](), [acestep/core/generation/handler/service_generate.py:1-10]()

---

## 2. Inference & Generation Jargon

### CoT (Chain-of-Thought)
A reasoning technique where the 5Hz LM generates internal thoughts before the final output. In ACE-Step, this is used to "think" about the musical structure, instruments, and mood.
*   **Code Pointer**: Triggered by the `thinking` flag in `GenerationParams` [acestep/inference.py:89]().
*   **Separator**: The model uses `</think>` as a stop sequence [acestep/llm_inference.py:51]().

### CFG (Classifier-Free Guidance)
A technique to increase prompt adherence by pushing the model's output away from an unconditional (null) prompt.
*   **Implementation**: Controlled via `guidance_scale` [acestep/inference.py:136]().
*   **Note**: Not used in "Turbo" model variants which use distilled sampling.

### Adaptive Dual Guidance (ADG)
An advanced guidance mechanism that improves the quality of the base (non-turbo) DiT model.
*   **Code Pointer**: `use_adg` flag in `GenerationParams` [acestep/inference.py:137]().

### DCW (Differential Correction in Wavelet domain)
An opt-in sampler-side correction for SNR-t bias introduced in ACE-Step 1.5 to improve generation quality across frequency bands.
*   **Implementation**: `DCWCorrector` [acestep/models/base/modeling_acestep_v15_base.py:56]().
*   **Code Pointer**: Enabled via `dcw_enabled` in `GenerationParams` [acestep/inference.py:148]() and resolved in `_resolve_service_dcw_enabled` [acestep/core/generation/handler/service_generate_execute.py:64-71]().

### Repaint / Inpainting
The process of modifying a specific time range of an existing audio file while keeping the rest intact.
*   **Logic**: Uses `repainting_start` and `repainting_end` to define the temporal mask [acestep/inference.py:83-84]().
*   **Implementation**: The `apply_repaint_waveform_splice` function handles the actual waveform manipulation [acestep/core/generation/handler/generate_music.py:17-19]().

---

## 3. Infrastructure & Backends

### nano-vllm
A lightweight, optimized version of the vLLM engine integrated directly into the ACE-Step source tree for high-throughput LM inference.
*   **Implementation**: `LLMHandler` attempts vLLM initialization if hardware permits [acestep/llm_inference.py:128-134]().
*   **Key Logic**: Includes pre-release Python checks for stability [acestep/llm_inference.py:36-45]().

### MLX Backend
A framework specifically for Apple Silicon (M1-M4) that allows ACE-Step to run natively on the GPU/Neural Engine of Mac devices.
*   **Code Pointer**: `MlxDitInitMixin` and `MlxVaeInitMixin` [acestep/handler.py:83-86]().
*   **Detection**: `is_mps_platform()` checks for MPS availability [acestep/gpu_config.py:44-59]().

### GPU Tiers
A system-level classification of hardware capabilities used to auto-configure batch sizes and offloading behavior.
*   **Implementation**: `get_gpu_config()` [acestep/acestep_v15_pipeline.py:149]().
*   **Thresholds**: Auto-offload is typically enabled below 20GB VRAM [acestep/gpu_config.py:36]().

**Inference Data Flow Diagram**

```mermaid
graph TD
    subgraph "User Request"
        A[User Input Text Prompt] --> B{API Server / Gradio UI}
    end

    subgraph "LM Planning Phase"
        B --> C[LLMHandler.generate_music_code()]
        C -- "CoT Reasoning" --> D[LM Output: Audio Codes, Metadata]
    end

    subgraph "DiT Synthesis Phase"
        D --> E[AceStepHandler.service_generate()]
        E -- "Diffusion Steps" --> F[DiT Model (e.g., modeling_acestep_v15_base.py)]
        F -- "Latents" --> G[VAE (Encode/Decode)]
    end

    subgraph "Audio Output"
        G --> H[AudioSaver: Final Waveform]
        H --> I[User Output Audio File]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#cfc,stroke:#333,stroke-width:2px
    style F fill:#cfc,stroke:#333,stroke-width:2px
    style G fill:#ffc,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [acestep/api_server.py:42-50](), [acestep/handler.py:103-154](), [acestep/inference.py:41-143](), [acestep/llm_inference.py:48-82](), [acestep/core/generation/handler/service_generate.py:1-10](), [acestep/models/base/modeling_acestep_v15_base.py:1-10]()

---

## 4. Training & Fine-Tuning

### LoRA / LoKr
Lightweight adapters used to fine-tune the DiT model on specific musical styles or timbres without retraining the entire 4B+ parameter model.
*   **LoRA**: Low-Rank Adaptation [acestep/training/configs.py:42]().
*   **LoKr**: Kronecker Product Adaptation, often more parameter-efficient [acestep/training/configs.py:50-55]().
*   **Injection**: `inject_lora_into_dit` [acestep/training/lora_injection.py:1-10]() and `inject_lokr_into_dit` [acestep/training/lokr_utils.py:1-10]() are used to apply these adapters.

### Fabric (Lightning Fabric)
The underlying library used to manage distributed training, mixed precision (BF16), and device placement during LoRA training.
*   **Implementation**: `Fabric` initialization in `trainer.py` [acestep/training/trainer.py:23-28]().
*   **Precision**: `_select_fabric_precision` determines the appropriate precision setting based on the device [acestep/training/trainer.py:91-99]().

### Preprocessed Tensors
To speed up training, audio files are pre-encoded into VAE latents and saved as tensor files.
*   **Module**: `PreprocessedDataModule` [acestep/training/trainer.py:56]().
*   **Dataset Building**: The `DatasetBuilder` class is responsible for creating these preprocessed datasets [acestep/training/dataset_builder.py:1-10]().

---

## 5. API & Integration

### Job Store
An in-memory queue and status tracker for asynchronous generation tasks requested via the REST API.
*   **Implementation**: `_JobStore` [acestep/api_server.py:37]().
*   **Lifecycle**: Managed via `release_task` and `query_result` endpoints [acestep/api_server.py:4-5]().

### Constrained Decoding
A mechanism that forces the LM to output valid JSON or specific metadata formats using a Finite State Machine (FSM).
*   **Implementation**: `MetadataConstrainedLogitsProcessor` [acestep/llm_inference.py:26]().
*   **Usage**: This processor is set in the `LLMHandler` [acestep/llm_inference.py:74]().

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **SFT** | Supervised Fine-Tuning; refers to models trained on high-quality labeled datasets. | `acestep/models/xl_sft/modeling_acestep_v15_xl_base.py:1-10` |
| **Turbo** | Distilled models capable of generating audio in 8 steps instead of 50+. | `acestep/models/turbo/modeling_acestep_v15_turbo.py:1-10` |
| **Lego Task** | Multi-track generation where stems are added sequentially. | `acestep/inference.py:79` |
| **Latent Shift** | Post-processing adjustment to the DiT output before VAE decoding. | `acestep/inference.py:130` |

Sources: [acestep/handler.py:1-176](), [acestep/llm_inference.py:1-100](), [acestep/api_server.py:1-100](), [acestep/inference.py:40-150](), [acestep/training/trainer.py:1-100](), [acestep/training/configs.py:42-55](), [acestep/training/lora_injection.py:1-10](), [acestep/training/lokr_utils.py:1-10](), [acestep/training/dataset_builder.py:1-10](), [acestep/models/xl_sft/modeling_acestep_v15_xl_base.py:1-10](), [acestep/models/turbo/modeling_acestep_v15_turbo.py:1-10]()