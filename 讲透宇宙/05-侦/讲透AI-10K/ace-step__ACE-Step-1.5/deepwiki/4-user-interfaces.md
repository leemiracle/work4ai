<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · page 4 User Interfaces · fetched 2026-11-19 -->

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

