<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · page 2 Getting Started · fetched 2026-11-19 -->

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

