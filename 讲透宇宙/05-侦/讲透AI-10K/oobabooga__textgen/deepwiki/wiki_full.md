# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/01 - Chat Tab.md](docs/01 - Chat Tab.md)
- [docs/02 - Default and Notebook Tabs.md](docs/02 - Default and Notebook Tabs.md)
- [docs/06 - Session Tab.md](docs/06 - Session Tab.md)
- [docs/07 - Extensions.md](docs/07 - Extensions.md)
- [docs/11 - AMD Setup.md](docs/11 - AMD Setup.md)
- [docs/README.md](docs/README.md)
- [modules/shared.py](modules/shared.py)
- [one_click.py](one_click.py)
- [server.py](server.py)

</details>



**text-generation-webui** is a comprehensive Gradio-based interface for running Large Language Models (LLMs) locally, designed to be 100% private and offline [README.md:14-16](). It serves as a unified control plane for various inference backends, providing a feature-rich environment for text generation, chat, model training, and image generation.

### Key Capabilities

*   **Multi-Backend Support**: Integrated support for `llama.cpp`, `Transformers`, `ExLlamaV3`, and `TensorRT-LLM` [README.md:29-29]().
*   **Flexible Chat Modes**: Supports `instruct` (instruction following), `chat` (character roleplay), and `chat-instruct` modes with automatic Jinja2 prompt formatting [README.md:37-37]().
*   **API Interoperability**: Provides an OpenAI/Anthropic-compatible API for Chat, Completions, and Messages [README.md:30-30]().
*   **Tool Calling & Agents**: Enables models to invoke Python-based tools or Model Context Protocol (MCP) servers for web search, math, and more [README.md:31-31]().
*   **Multimodal & Vision**: Support for image attachments in chat for visual understanding [README.md:32-32]().
*   **Training**: Built-in LoRA fine-tuning for both multi-turn chat and raw text datasets [README.md:34-34]().
*   **Extensions**: A modular system for adding features like TTS (Coqui, Silero), STT (Whisper), and RAG (Superbooga) [docs/07 - Extensions.md:21-35]().

---

### System Architecture

The application is centered around a global state managed in `modules/shared.py`, which acts as a singleton for the loaded model, tokenizer, and configuration [modules/shared.py:19-42](). The server lifecycle is orchestrated by `server.py`, which initializes the UI, API, and extension modules [server.py:105-112]().

#### High-Level Component Relationship

The following diagram illustrates how the user interacts with the UI/API and how those requests flow through the backend abstraction layer to the specific inference engines.

**Diagram: System Flow & Code Entities**
```mermaid
graph TD
    subgraph "Frontend Layer"
        UI["Gradio Interface (ui.py)"]
        API["FastAPI Server (modules/api/script.py)"]
    end

    subgraph "Core Logic (modules/)"
        Shared["shared.py (Global State)"]
        Loader["models.py: load_model()"]
        Gen["chat.py / ui_default.py"]
    end

    subgraph "Inference Backends"
        Llama["LlamaServer (llama.cpp)"]
        Trans["Transformers (HF)"]
        ExL["ExLlamaV3"]
        TRT["TensorRT-LLM"]
    end

    UI --> Shared
    API --> Shared
    Shared --> Loader
    Loader --> Llama
    Loader --> Trans
    Loader --> ExL
    Loader --> TRT
    Gen --> Shared
```
**Sources:** [server.py:55-112](), [modules/shared.py:19-42](), [modules/models.py:19-19]()

---

### Inference Backends

The web UI abstracts different inference engines into a common interface. The `load_model()` function in `modules/models.py` handles the initialization of these backends based on the user's selection in the UI or command-line flags [server.py:19-19](), [modules/shared.py:75-75]().

| Backend | Code Identifier | Primary Use Case |
| :--- | :--- | :--- |
| **llama.cpp** | `llama.cpp` | GGUF models, CPU/GPU hybrid execution [README.md:53-53]() |
| **Transformers** | `Transformers` | Standard Hugging Face models, 4/8-bit bitsandbytes [README.md:29-29]() |
| **ExLlamaV3** | `ExLlamav3` | High-performance EXL2 quantization for NVIDIA GPUs [README.md:29-29]() |
| **TensorRT-LLM** | `TensorRT-LLM` | Optimized NVIDIA production inference [README.md:29-29]() |

**Sources:** [modules/shared.py:75-75](), [README.md:29-29]()

---

### Directory & Data Structure

The application uses a specific directory structure for assets and configuration. By default, user-generated data is stored in a `user_data` directory to keep the core codebase clean [modules/shared.py:16-16]().

**Diagram: User Data Mapping**
```mermaid
graph LR
    subgraph "user_data/ (Persistent State)"
        M["models/"]
        L["loras/"]
        C["characters/"]
        S["settings.yaml"]
        T["tools/"]
    end

    subgraph "Code Entity Reference"
        Shared_Dir["shared.user_data_dir"]
        Model_Dir["shared.args.model_dir"]
        Set_File["shared.settings"]
    end

    M -.-> Model_Dir
    S -.-> Set_File
    Shared_Dir --- user_data/
```
**Sources:** [modules/shared.py:49-56](), [modules/paths.py:12-12]()

---

### Navigation & Child Pages

For detailed technical information on specific subsystems, refer to the following sections:

*   **[Getting Started & Installation](#1.1)**: Step-by-step guide to installing and launching the web UI via one-click installers or manual setup.
*   **[Configuration & User Data Directory](#1.2)**: Details on the `user_data/` layout, `settings.yaml`, and managing persistent state.
*   **[Core Architecture](#2)**: Server lifecycle, global state management, and the model loading pipeline.
*   **[User Interface](#3)**: Deep dive into the Gradio tabs (Chat, Notebook, Model) and frontend rendering.
*   **[Inference Backends](#4)**: Technical details on Transformers, llama.cpp, and ExLlamaV3 integration.
*   **[OpenAI-Compatible API](#5)**: Documentation for the FastAPI endpoints and streaming responses.
*   **[Tool Calling & Agentic Features](#6)**: How the model interacts with external Python tools and MCP servers.
*   **[Extensions System](#7)**: The hook-based framework for extending UI and generation logic.
*   **[Training & Evaluation](#8)**: LoRA fine-tuning and perplexity measurement.
*   **[Image Generation](#9)**: The `diffusers`-based image generation subsystem.
*   **[Deployment & Infrastructure](#10)**: Docker, CI/CD, and dependency management.
*   **[Model Downloading & Asset Management](#11)**: Using the CLI and UI to fetch models from Hugging Face.

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd_linux.sh](cmd_linux.sh)
- [cmd_macos.sh](cmd_macos.sh)
- [cmd_windows.bat](cmd_windows.bat)
- [modules/shared.py](modules/shared.py)
- [one_click.py](one_click.py)
- [server.py](server.py)
- [start_linux.sh](start_linux.sh)
- [start_macos.sh](start_macos.sh)
- [start_windows.bat](start_windows.bat)
- [update_wizard_linux.sh](update_wizard_linux.sh)
- [update_wizard_macos.sh](update_wizard_macos.sh)
- [update_wizard_windows.bat](update_wizard_windows.bat)
- [user_data/CMD_FLAGS.txt](user_data/CMD_FLAGS.txt)

</details>



This page provides a technical guide for installing and launching the Text Generation Web UI. It covers the automated one-click installer, manual setup via virtual environments, and the configuration of launch parameters.

## Installation Methods

The codebase supports three primary installation paths, ranging from zero-configuration portable builds to a full-featured automated environment setup.

### 1. One-Click Installer (Recommended)
The one-click installer uses `Miniforge` to create a self-contained `Conda` environment in the `installer_files/` directory [start_windows.bat:37-39](). It automates the installation of hardware-specific dependencies (CUDA, ROCm, etc.) and manages the Python environment without affecting system-wide settings.

**Installation Flow:**
1.  **Entry Point:** Run `start_windows.bat`, `start_linux.sh`, or `start_macos.sh`.
2.  **Environment Isolation:** The scripts unset `PYTHONPATH` and `PYTHONHOME` to prevent conflicts with existing Python installations [start_linux.sh:4-6]().
3.  **Conda Setup:** If not present, the script downloads and installs `Miniforge` [start_windows.bat:50-85]().
4.  **Environment Creation:** A Python 3.13 environment is created in `installer_files/env` [one_click.py:15-20]().
5.  **Hardware Detection:** `one_click.py` prompts the user for their GPU vendor and saves the choice to `.installer_state.json` [one_click.py:80-108]().

### 2. Portable Builds
Portable builds are pre-compiled releases that include all necessary libraries (like `llama.cpp` binaries). When the `portable_env` directory is detected, the startup scripts automatically bypass the standard installer and launch the server using the `--portable` flag [start_windows.bat:13-16]().

### 3. Manual Installation
For developers, a manual setup using `venv` is possible. This requires manually selecting the correct requirements file from `requirements/portable/` or `requirements/full/` based on the target hardware [README.md:55-81]().

---

## Technical Implementation: One-Click Lifecycle

The following diagram illustrates how the shell scripts and `one_click.py` interact to establish the runtime environment.

### Environment Setup Logic
```mermaid
graph TD
    subgraph Shell_Entry ["Entry Scripts (start_*.sh/bat)"]
        A["Check for 'portable_env'"] -->|Found| B["Launch server.py --portable"]
        A -->|Not Found| C["Check for 'installer_files/conda'"]
        C -->|Missing| D["Download & Install Miniforge"]
        C -->|Exists| E["Activate Conda Env"]
        D --> E
        E --> F["Execute one_click.py"]
    end

    subgraph Python_Logic ["one_click.py"]
        F --> G["get_gpu_choice()"]
        G --> H["Check .installer_state.json"]
        H --> I["get_pytorch_install_command()"]
        I --> J["get_requirements_file()"]
        J --> K["run_cmd(pip install)"]
    end
    
    K --> L["Launch server.py"]
```
Sources: [start_windows.bat:13-103](), [one_click.py:80-162](), [one_click.py:192-203]()

---

## CMD_FLAGS.txt & Configuration

Launch parameters can be passed directly to the startup scripts or persisted in `user_data/CMD_FLAGS.txt`. These flags are parsed by the `argparse` implementation in `modules/shared.py` [modules/shared.py:45-130]().

### Key CMD Flags
| Flag | Description | Code Reference |
| :--- | :--- | :--- |
| `--api` | Enables the FastAPI-based OpenAI-compatible API. | [modules/shared.py:121]() |
| `--model` | Name of the model to load automatically on startup. | [modules/shared.py:51]() |
| `--loader` | Manually choose the backend (e.g., `Transformers`, `llama.cpp`, `ExLlamaV3`). | [modules/shared.py:75]() |
| `--gpu-layers` | Number of layers to offload to GPU (for `llama.cpp`). | [modules/shared.py:96]() |
| `--user-data-dir` | Overrides the default directory for models and settings. | [modules/shared.py:49]() |

### Data Flow: Flag Initialization
```mermaid
graph LR
    subgraph Config_Loading ["Configuration Initialization"]
        CMD["Command Line Args"] --> PARSE["shared.py: parser.parse_args()"]
        FLAGS_FILE["user_data/CMD_FLAGS.txt"] --> PARSE
        PARSE --> STATE["shared.args (Global Object)"]
    end

    subgraph Server_Startup ["server.py: create_interface()"]
        STATE --> API_SETUP["api_setup() if shared.args.api"]
        STATE --> EXT_LOAD["load_extensions() if shared.args.extensions"]
        STATE --> INTERFACE["Initialize Gradio Interface State"]
    end
```
Sources: [modules/shared.py:15-130](), [server.py:105-112](), [server.py:114-118]()

---

## Hardware-Specific Requirements

The installation logic branches significantly based on the detected GPU architecture. This is handled by mapping the user's `GPU_CHOICE` to specific `pip` indices and requirement files.

| GPU Type | PyTorch Index / URL | Requirement File |
| :--- | :--- | :--- |
| **NVIDIA** | `.../whl/cu128` | `requirements/full/requirements.txt` |
| **AMD** | `.../rocm/manylinux/rocm-rel-7.2/...` | `requirements/full/requirements_amd.txt` |
| **Apple** | `.../whl/cpu` (MPS supported via base torch) | `requirements/full/requirements_apple_*.txt` |
| **Intel** | `.../whl/xpu` | `requirements/full/requirements_cpu_only.txt` |

Sources: [one_click.py:111-127](), [one_click.py:147-162]()

---

## First-Run Model Loading

Upon first launch, the UI is typically empty. The model loading process involves:

1.  **Discovery:** The `get_available_models()` function (called via `ui_model_menu`) scans the `models/` directory [modules/shared.py:53]().
2.  **Selection:** Users select a model in the "Model" tab, which triggers `load_model()` in `modules/models.py` [server.py:19]().
3.  **Metadata Inspection:** `get_model_metadata()` reads `config.json` or GGUF headers to suggest the best loader [server.py:21]().
4.  **Interface Update:** The global `shared.model` and `shared.tokenizer` objects are populated, and the Gradio UI state is updated via `persistent_interface_state` [server.py:114-118]().

### Graceful Shutdown
The server implements a signal handler for `SIGINT` and `SIGTERM`. If a `LlamaServer` (llama.cpp) backend is active, it explicitly calls `shared.model.stop()` to ensure the subprocess is terminated before the main process exits [server.py:34-48]().

Sources: [server.py:34-48](), [server.py:114-118](), [modules/shared.py:19-21]()

---

# Page: Configuration & User Data Directory

# Configuration & User Data Directory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Colab-TextGen-GPU.ipynb](Colab-TextGen-GPU.ipynb)
- [README.md](README.md)
- [download-model.py](download-model.py)
- [modules/image_utils.py](modules/image_utils.py)
- [modules/shared.py](modules/shared.py)
- [modules/ui_file_saving.py](modules/ui_file_saving.py)
- [modules/ui_session.py](modules/ui_session.py)
- [modules/utils.py](modules/utils.py)
- [one_click.py](one_click.py)
- [server.py](server.py)
- [user_data/CMD_FLAGS.txt](user_data/CMD_FLAGS.txt)
- [user_data/presets/Top-P.yaml](user_data/presets/Top-P.yaml)
- [user_data/users/Default.yaml](user_data/users/Default.yaml)

</details>



This page details the structure of the `user_data/` directory, the management of application settings via `settings.yaml`, and the mechanisms used to persist state across sessions. The `user_data/` directory is the central hub for all user-generated content, downloaded models, and configuration files, ensuring a clean separation between the application code and user assets.

## User Data Directory Layout

The `user_data/` directory is resolved early during the startup sequence by `modules.paths.resolve_user_data_dir()` [modules/shared.py:12-16](). It serves as the base path for most relative asset lookups.

### Subdirectory Structure

| Directory | Content Type | Usage |
| :--- | :--- | :--- |
| `models/` | LLM Weights | Default path for GGUF, Safetensors, and Transformers models [modules/shared.py:53](). |
| `loras/` | LoRA Adapters | Directory for PEFT adapters to be applied to base models [modules/shared.py:54](). |
| `characters/` | YAML/JSON | Chat character definitions (name, context, greeting) [modules/ui_file_saving.py:36](). |
| `presets/` | YAML | Generation parameter sets (e.g., `Top-P.yaml`) [modules/utils.py:220](). |
| `grammars/` | GBNF | Formal grammars for constrained sampling [modules/utils.py:50](). |
| `instruction-templates/` | YAML/Jinja | Templates for formatting instruction-following prompts. |
| `image_models/` | Diffusers | Weights for image generation models (e.g., SDXL, Z-Image) [modules/shared.py:64](). |
| `image_outputs/` | PNG/JPG | Generated images (excluded in `--multi-user` mode) [server.py:101-102](). |
| `tools/` | Python | Custom tool definitions for model function calling. |
| `training/` | Datasets | JSON/TXT files used for fine-tuning LoRAs. |
| `cache/` | Temporary | Gradio temporary files and profile picture thumbnails [server.py:80-85](). |
| `logs/` | TXT/CSV | Chat histories, notebook prompts, and training logs [modules/utils.py:224](). |

**Sources:** [modules/shared.py:48-64](), [server.py:80-102](), [modules/utils.py:207-224](), [modules/ui_file_saving.py:34-67]().

---

## Configuration Management

### Settings Persistence (`settings.yaml`)
The primary configuration file is `user_data/settings.yaml`. If present, it is loaded automatically on startup; otherwise, the system defaults to values defined in `modules/shared.py`.

*   **Manual Save:** Users can trigger a save of the current UI state to `settings.yaml` via the "Session" tab [modules/ui_session.py:20-33]().
*   **Implementation:** The `handle_save_settings` function in `modules/ui_session.py` gathers interface values and writes them to the YAML file [modules/ui_session.py:52-61]().
*   **Command Line Override:** The `--settings` flag can be used to load an alternative configuration file [modules/shared.py:56]().

### Persistent Interface State
The system maintains a `shared.persistent_interface_state` dictionary to track values that must survive page refreshes or be forced upon initial load, such as the active `mode` or `loader` [server.py:114-127]().

### Configuration Flow Diagram

This diagram shows how user configurations flow from the filesystem into the runtime environment.

"Data Flow: Filesystem to Runtime State"
```mermaid
graph TD
    subgraph "Filesystem (user_data/)"
        A["settings.yaml"]
        B["CMD_FLAGS.txt"]
        C["presets/*.yaml"]
    end

    subgraph "Code Entity Space"
        D["modules/shared.py:settings"]
        E["modules/shared.py:args"]
        F["modules/shared.py:persistent_interface_state"]
        G["modules/ui_session.py:handle_save_settings()"]
    end

    A -->|"yaml.load()"| D
    B -->|"one_click.py"| E
    C -->|"modules/presets.py"| F
    D -->|"server.py:create_interface()"| F
    F -->|"gradio.State"| G
    G -->|"yaml.dump()"| A
```
**Sources:** [modules/shared.py:11-56](), [server.py:114-127](), [modules/ui_session.py:52-61]().

---

## State Persistence Implementation

### File Operations and Security
All file saving and deletion operations are routed through `modules/utils.py` to ensure security and directory integrity.

*   **Path Validation:** The `_is_path_allowed` function checks that any file operation stays within the `user_data_dir` to prevent directory traversal attacks [modules/utils.py:29-38]().
*   **Sanitization:** Filenames are stripped of path traversal components using `sanitize_filename` [modules/utils.py:18-26]().
*   **Extension Filtering:** The `save_file` function restricts writes to specific safe extensions (`.yaml`, `.json`, `.txt`, `.gbnf`) [modules/utils.py:50-52]().

### Multi-User Mode Constraints
When the `--multi-user` flag is active, several persistence features are disabled to protect privacy and prevent session cross-talk:
1.  **Chat History:** Not automatically saved or loaded [modules/shared.py:50]().
2.  **File Modification:** Saving and deleting files (characters, presets, settings) is disabled in the UI [modules/ui_file_saving.py:24,32,39]().
3.  **Image Outputs:** The `image_outputs` directory is removed from Gradio's allowed paths [server.py:101-102]().

### Asset Discovery and Resolution

"Entity Association: Asset Management"
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Model Discovery"
        "Path Resolution"
        "File Cleanup"
    end

    subgraph "Code Entity Space"
        H["modules/utils.py:get_available_models()"]
        I["modules/utils.py:resolve_model_path()"]
        J["modules/utils.py:delete_file()"]
        K["modules/shared.py:user_data_dir"]
    end

    "Model Discovery" --- H
    "Path Resolution" --- I
    "File Cleanup" --- J
    H --> K
    I --> K
    J --> K
```

**Sources:** [modules/utils.py:18-102](), [modules/shared.py:49-50](), [server.py:101-102](), [modules/ui_file_saving.py:9-39]().

### Model Downloader Logic
The `ModelDownloader` class in `download-model.py` manages the acquisition of new assets. It targets `user_data/models/` by default and implements specific logic for different formats:
*   **GGUF:** Attempts to download only the `Q4_K_M` quant if no specific file is requested [download-model.py:165-175]().
*   **Transformers:** Prioritizes `.safetensors` over `.bin` or `.pt` files [download-model.py:157-163]().

**Sources:** [download-model.py:32-186]().

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [modules/LoRA.py](modules/LoRA.py)
- [modules/callbacks.py](modules/callbacks.py)
- [modules/logits.py](modules/logits.py)
- [modules/models.py](modules/models.py)
- [modules/shared.py](modules/shared.py)
- [modules/text_generation.py](modules/text_generation.py)
- [one_click.py](one_click.py)
- [server.py](server.py)

</details>



The `text-generation-webui` architecture is designed as a modular, backend-agnostic framework for serving Large Language Models. It decouples the user interface (Gradio), the API layer (FastAPI), and the inference engines (Transformers, llama.cpp, ExLlamaV3, etc.) through a centralized state management system and a standardized model loading pipeline.

### System Overview

The server operates by initializing a global state in `modules/shared.py`, which acts as a singleton for configuration and loaded model instances. The lifecycle is managed by `server.py`, which orchestrates the startup of the Gradio UI and the optional API server while handling OS signals for graceful termination.

#### High-Level Component Interaction
The following diagram illustrates how the core modules interact during a typical generation request.

**Request Flow & Entity Mapping**
```mermaid
graph TD
    subgraph "User Space"
        UI["Gradio Web UI"]
        API["FastAPI /v1/chat/completions"]
    end

    subgraph "Core Orchestration"
        S_PY["server.py (Entry Point)"]
        SH_PY["modules/shared.py (Global State)"]
        TG_PY["modules/text_generation.py (Dispatcher)"]
    end

    subgraph "Inference Layer"
        MOD_PY["modules/models.py (Loader Logic)"]
        HF["Transformers Backend"]
        LCPP["llama.cpp (LlamaServer)"]
        EXL["ExLlamaV3 Backend"]
    end

    UI -->|calls| TG_PY
    API -->|calls| TG_PY
    TG_PY -->|reads shared.model| SH_PY
    S_PY -->|initializes| SH_PY
    MOD_PY -->|updates shared.model| SH_PY
    TG_PY -->|routes to| HF
    TG_PY -->|routes to| LCPP
    TG_PY -->|routes to| EXL
```
**Sources:** [server.py:1-112](), [modules/shared.py:1-43](), [modules/text_generation.py:19-60]().

---

### 2.1 Server Lifecycle & Global State
The server entry point is `server.py`. Upon execution, it performs environment setup, configures signal handlers for `SIGINT` and `SIGTERM`, and initializes the `shared.py` module. 

*   **Global State**: `modules/shared.py` maintains critical singletons including `shared.model`, `shared.tokenizer`, and `shared.args` (command-line flags). [modules/shared.py:19-43]()
*   **Startup Logic**: The `create_interface()` function in `server.py` builds the Gradio `gr.Blocks` layout, loads extensions, and starts the API server if requested via `--api`. [server.py:55-112]()
*   **Graceful Shutdown**: Signal handlers ensure that subprocesses, such as the `LlamaServer` for llama.cpp, are explicitly stopped before the main process exits. [server.py:34-52]()

For details, see [Server Lifecycle & Global State](#2.1).

**Sources:** [server.py:34-52](), [modules/shared.py:1-110]().

---

### 2.2 Model Loading & Backend Abstraction
The system uses a factory pattern to handle various inference backends. The `load_model()` function in `modules/models.py` maps a user-selected `loader` string to specific loader functions.

| Loader Name | Backend Implementation | Key Characteristics |
| :--- | :--- | :--- |
| `Transformers` | `modules/transformers_loader.py` | Supports HF `AutoModel`, 4/8-bit via bitsandbytes. |
| `llama.cpp` | `modules/llama_cpp_server.py` | Runs `LlamaServer` as a persistent subprocess. |
| `ExLlamav3` | `modules/exllamav3.py` | High-performance GPTQ/EXL2 inference. |
| `TensorRT-LLM` | `modules/tensorrt_llm.py` | NVIDIA-optimized engine loading. |

**Model Loading Pipeline**
```mermaid
graph LR
    M_PY["modules/models.py:load_model()"]
    META["modules/models_settings.py:get_model_metadata()"]
    
    subgraph "Loaders"
        L_CPP["llama_cpp_server_loader()"]
        L_HF["transformers_loader()"]
        L_EXL["ExLlamav3_loader()"]
    end

    M_PY --> META
    M_PY --> L_CPP
    M_PY --> L_HF
    M_PY --> L_EXL
    L_CPP -->|instantiates| LS["class LlamaServer"]
    L_HF -->|returns| AM["AutoModelForCausalLM"]
```

For details, see [Model Loading & Backend Abstraction](#2.2).

**Sources:** [modules/models.py:22-80](), [modules/models.py:83-132]().

---

### 2.3 Text Generation Pipeline
The primary interface for generating text is `generate_reply()` in `modules/text_generation.py`. This function acts as a wrapper that handles:
1.  **Concurrency**: Managing the `shared.generation_lock` to prevent race conditions on the GPU (unless the backend supports parallel requests). [modules/text_generation.py:23-44]()
2.  **Streaming**: Utilizing the `Iteratorize` adapter to convert blocking inference calls into generators for real-time UI updates. [modules/callbacks.py:12-48]()
3.  **Extension Hooks**: Applying `custom_generate_reply` or `input`/`output` filters from loaded extensions. [modules/text_generation.py:49-70]()

For details, see [Text Generation Pipeline](#2.3).

**Sources:** [modules/text_generation.py:19-130](), [modules/callbacks.py:12-48]().

---

### 2.4 Sampler Hijack & Logits Processors
To provide advanced sampling features (like DRY, XTC, and Mirostat) across different backends, the UI employs a "hijacking" mechanism. 

When a model is loaded via the Transformers backend, `modules/sampler_hijack.py` monkey-patches the `transformers` library's `_get_logits_processor` method. This allows the UI to inject custom `LogitsProcessor` instances into the generation loop without modifying the underlying library. For non-Transformers backends (like llama.cpp), sampling is typically handled by passing parameters directly to the backend's native API. [modules/models.py:46-49]()

For details, see [Sampler Hijack & Logits Processors](#2.4).

**Sources:** [modules/models.py:46-49](), [modules/logits.py:64-82]().

---

# Page: Server Lifecycle & Global State

# Server Lifecycle & Global State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [modules/LoRA.py](modules/LoRA.py)
- [modules/callbacks.py](modules/callbacks.py)
- [modules/logits.py](modules/logits.py)
- [modules/models.py](modules/models.py)
- [modules/shared.py](modules/shared.py)
- [modules/text_generation.py](modules/text_generation.py)
- [one_click.py](one_click.py)
- [server.py](server.py)

</details>



This page details the startup sequence, runtime management, and global state architecture of the Text Generation Web UI. The server is designed around a singleton pattern for resource management, ensuring that heavy objects like Large Language Models (LLMs) and tokenizers are globally accessible while providing mechanisms for graceful lifecycle transitions.

## Server Startup Sequence

The entry point for the application is `server.py`. The startup process involves initializing environment variables, setting up signal handlers for process management, and orchestrating the loading of extensions, APIs, and the Gradio interface.

### Initialization Flow

1.  **Environment & Signal Setup**: The server immediately configures environment variables (e.g., suppressing `bitsandbytes` welcome messages) and registers handlers for `SIGINT` and `SIGTERM` to ensure a clean exit [server.py:26-52]().
2.  **User Data Discovery**: The `modules.shared` module resolves the `user_data` directory early to ensure configuration files and models can be located [modules/shared.py:15-17]().
3.  **Interface Creation**: The `create_interface()` function initializes the web environment. This includes:
    *   Clearing Gradio temporary cache directories [server.py:79-82]().
    *   Configuring authentication if `--gradio-auth` or `--gradio-auth-path` are provided [server.py:91-97]().
    *   Loading extensions via `extensions_module.load_extensions()` [server.py:105-106]().
    *   Initializing the FastAPI-based API if enabled via `--api` [server.py:109-111]().
4.  **UI Construction**: Gradio `Blocks` are constructed, defining the tabs (Chat, Notebook, Model, etc.) and binding them to the global `shared.gradio` dictionary [server.py:165-185]().

### Startup Entity Mapping
The following diagram maps the logical startup phases to the specific code entities responsible for them.

**Startup Logic to Code Entities**
```mermaid
graph TD
    subgraph "Initialization Phase"
        START["Entry: python server.py"] --> SIG["signal_handler()"]
        SIG --> ENV["os.environ setup"]
    end

    subgraph "State Resolution"
        ENV --> USERDATA["modules.shared.user_data_dir"]
        USERDATA --> ARGS["shared.parser.parse_args()"]
    end

    subgraph "Component Setup"
        ARGS --> EXT["extensions_module.load_extensions()"]
        EXT --> API["modules.api.script.setup()"]
        API --> UI["server.create_interface()"]
    end

    subgraph "Gradio Launch"
        UI --> BLOCKS["gr.Blocks()"]
        BLOCKS --> LAUNCH["interface.launch()"]
    end
```
Sources: [server.py:1-185](), [modules/shared.py:15-100]()

## Global State: The shared.py Singleton

The `modules/shared.py` module acts as a central repository for the application's state. It uses a singleton-like pattern where variables are defined at the module level, allowing any part of the codebase to access the currently loaded model, settings, or command-line arguments.

### Key Global Variables

| Variable | Description |
| :--- | :--- |
| `model` | The currently loaded LLM object (e.g., a `LlamaServer` or `Transformers` model) [modules/shared.py:19](). |
| `tokenizer` | The tokenizer associated with the loaded model [modules/shared.py:20](). |
| `args` | Namespace containing all command-line flags parsed by `argparse` [modules/shared.py:45](). |
| `settings` | Dictionary containing configuration from `settings.yaml` [modules/shared.py:102](). |
| `generation_lock` | A `threading.Lock` used to prevent concurrent inference on backends that do not support it [modules/shared.py:36](). |
| `stop_everything` | A boolean flag used to signal an immediate interrupt to running generation tasks [modules/shared.py:35](). |

### Global State Entity Map
This diagram illustrates how various modules interact with the central `shared.py` hub.

**Global State Interaction Map**
```mermaid
graph LR
    subgraph "Central Hub: modules/shared.py"
        MODEL["shared.model"]
        ARGS["shared.args"]
        LOCK["shared.generation_lock"]
        STOP["shared.stop_everything"]
    end

    subgraph "Model Management"
        LM["modules.models.load_model()"] -- "Writes to" --> MODEL
        UM["modules.models.unload_model()"] -- "Clears" --> MODEL
    end

    subgraph "Inference Engine"
        GR["modules.text_generation.generate_reply()"] -- "Checks" --> STOP
        GR -- "Acquires" --> LOCK
        GR -- "Uses" --> MODEL
    end

    subgraph "CLI/Config"
        SP["server.py"] -- "Reads" --> ARGS
    end
```
Sources: [modules/shared.py:15-42](), [modules/models.py:22-80](), [modules/text_generation.py:19-45]()

## Shutdown & Signal Handling

The server implements a graceful shutdown procedure to ensure that subprocesses (like the `llama.cpp` server) are terminated correctly and resources are freed.

### Signal Handler
The `signal_handler` function in `server.py` manages `SIGINT` (Ctrl+C) and `SIGTERM`.
*   **First Trigger**: Attempts a graceful shutdown. If `shared.model` is an instance of `LlamaServer`, it explicitly calls `shared.model.stop()` to prevent orphan processes [server.py:41-46]().
*   **Second Trigger**: If the user sends a second signal, the server performs an immediate `sys.exit(0)` via the default signal behavior [server.py:35-37]().

Sources: [server.py:34-52]()

## Idle Timeout & Automatic Unloading

To conserve system resources (VRAM/RAM), the server includes an idle timeout mechanism that can automatically unload the model after a period of inactivity.

### Implementation Logic
*   **Monitoring**: A background thread runs the `unload_model_if_idle` function if `--idle-timeout` is greater than 0 [modules/models.py:163-166]().
*   **Inactivity Check**: It compares the current time against `last_generation_time`. If the difference exceeds the timeout and no generation is currently active (`active_generation_count == 0`), it triggers `unload_model(keep_model_name=True)` [modules/models.py:172-177]().
*   **Automatic Reload**: When a new generation request arrives via `generate_reply`, it calls `load_model_if_idle_unloaded()`. This checks if the model was previously unloaded due to timeout and reloads it before proceeding [modules/text_generation.py:19-20](), [modules/models.py:15-20]().

### Concurrency Management
The `active_generation_count` is protected by `_generation_count_lock` to ensure thread-safe tracking of parallel requests [modules/models.py:11-12]().

Sources: [modules/models.py:10-20](), [modules/models.py:163-182](), [modules/text_generation.py:19-45]()

## Restart Logic

The UI includes a "Restart" capability, primarily used when model-dirty states occur (e.g., after LoRA training).

1.  **Flagging**: The `shared.need_restart` boolean is set when a system-wide reboot of the interface is required [modules/shared.py:42]().
2.  **Unloading**: Before a restart or model switch, `unload_model()` is called. This clears the `shared.model` and `shared.tokenizer` references and, for Transformers models, triggers `clear_torch_cache()` to free VRAM [modules/models.py:134-156]().
3.  **Reloading**: `reload_model()` wraps the unload/load sequence to refresh the model state using the current `shared.model_name` [modules/models.py:158-160]().

Sources: [modules/models.py:134-160](), [modules/shared.py:42]()

---

# Page: Model Loading & Backend Abstraction

# Model Loading & Backend Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/.dockerignore](docker/.dockerignore)
- [docker/.env.example](docker/.env.example)
- [docker/TensorRT-LLM/Dockerfile](docker/TensorRT-LLM/Dockerfile)
- [docs/09 - Docker.md](docs/09 - Docker.md)
- [modules/LoRA.py](modules/LoRA.py)
- [modules/api/completions.py](modules/api/completions.py)
- [modules/callbacks.py](modules/callbacks.py)
- [modules/exllamav3.py](modules/exllamav3.py)
- [modules/exllamav3_hf.py](modules/exllamav3_hf.py)
- [modules/llama_cpp_server.py](modules/llama_cpp_server.py)
- [modules/loaders.py](modules/loaders.py)
- [modules/logits.py](modules/logits.py)
- [modules/models.py](modules/models.py)
- [modules/models_settings.py](modules/models_settings.py)
- [modules/tensorrt_llm.py](modules/tensorrt_llm.py)
- [modules/text_generation.py](modules/text_generation.py)
- [modules/ui.py](modules/ui.py)
- [modules/ui_model_menu.py](modules/ui_model_menu.py)

</details>



This section describes the architectural layer responsible for mapping high-level model requests to specific inference engines. The system utilizes a provider-agnostic `load_model()` interface that handles the lifecycle of LLMs, including initialization, hardware offloading, and memory management across diverse backends like Transformers, llama.cpp, and ExLlamaV3.

## The load_model() Pipeline

The primary entry point for model initialization is `load_model()` in `modules/models.py`. This function maps a string-based loader name to a specific internal loader function. It also manages global state updates in `modules/shared.py`, such as setting `shared.model` and `shared.tokenizer` [modules/models.py:22-80]().

### Loader Mapping
The system supports the following mapping of loaders to backend implementations:

| Loader Name | Implementation Function | Backend Engine |
| :--- | :--- | :--- |
| `llama.cpp` | `llama_cpp_server_loader` | `LlamaServer` (Subprocess) |
| `Transformers` | `transformers_loader` | Hugging Face `transformers` |
| `ExLlamav3_HF` | `ExLlamav3_HF_loader` | `Exllamav3HF` (Transformers Wrapper) |
| `ExLlamav3` | `ExLlamav3_loader` | `Exllamav3Model` (Native) |
| `TensorRT-LLM` | `TensorRT_LLM_loader` | `TensorRTLLMModel` |

Sources: [modules/models.py:28-34](), [modules/models.py:83-132]()

### Logic Flow of load_model()
The loading sequence performs several critical setup steps:
1. **Metadata Retrieval**: Fetches model-specific configurations (context length, recommended loader) using `get_model_metadata()` [modules/models.py:36-41]().
2. **Sampler Hijacking**: If the loader is not `llama.cpp`, it triggers `sampler_hijack.hijack_samplers()` to intercept standard Transformers sampling logic [modules/models.py:46-48]().
3. **Context Initialization**: Sets default context sizes (e.g., 8192 for non-llama.cpp loaders) if not specified [modules/models.py:51-52]().
4. **Execution**: Calls the mapped loader function and populates `shared.model` and `shared.tokenizer` [modules/models.py:54-61]().

## Backend Abstraction Layer

The following diagram illustrates how the generic generation request is routed to specific code entities based on the loaded model class.

### Generation Routing Diagram
"Natural Language Space" (Request) to "Code Entity Space" (Implementation)

```mermaid
graph TD
    subgraph "Request Layer"
        A["generate_reply()"] -- "Calls" --> B["_generate_reply()"]
    end

    subgraph "Abstraction Layer"
        B -- "shared.model class check" --> C{Model Type?}
    end

    subgraph "Implementation Layer"
        C -- "LlamaServer / Exllamav3Model / TensorRTLLMModel" --> D["generate_reply_custom()"]
        C -- "PreTrainedModel (HF)" --> E["generate_reply_HF()"]
    end

    subgraph "Code Entities"
        D -- "HTTP POST /completion" --> F["LlamaServer.generate_with_streaming()"]
        D -- "Native C++/CUDA" --> G["Exllamav3Model.generate_with_streaming()"]
        E -- "torch.generation" --> H["modules.transformers_loader.load_model_HF"]
    end
```
Sources: [modules/text_generation.py:19-60](), [modules/models.py:83-132]()

## LlamaServer Subprocess Management

The `llama.cpp` backend is unique because it operates as a separate server process managed by the `LlamaServer` class. This allows the web UI to interface with `llama.cpp` via a local HTTP API while providing a unified Python interface [modules/llama_cpp_server.py:28-44]().

- **Port Discovery**: Automatically finds an available port for the server [modules/llama_cpp_server.py:35]().
- **Subprocess Lifecycle**: `_start_server()` launches the binary, while `stop()` terminates it during model unloading [modules/llama_cpp_server.py:44](), [modules/models.py:144]().
- **Unified Tokenization**: Implements `encode()` and `decode()` by proxying requests to the `/tokenize` and `/detokenize` endpoints of the subprocess [modules/llama_cpp_server.py:46-68]().

## Model Lifecycle & VRAM Management

The system implements automated cleanup and idle management to prevent VRAM bloat and handle multi-user scenarios.

### Unload and Reload Lifecycle
- **unload_model()**: Clears `shared.model`, resets LoRA names, and calls backend-specific stop methods (e.g., `shared.model.stop()` for `LlamaServer` or `shared.model.unload()` for ExLlamaV3) [modules/models.py:134-156]().
- **clear_torch_cache()**: Specifically called for non-llama.cpp models to release GPU memory back to the OS [modules/models.py:151-152]().

### Idle Management
The server can automatically manage memory based on inactivity:
- **unload_model_if_idle()**: A background thread that monitors `last_generation_time`. If the time elapsed exceeds `shared.args.idle_timeout`, it triggers a model unload while preserving the model name for potential auto-reloading [modules/models.py:163-182]().
- **load_model_if_idle_unloaded()**: Automatically reloads the previously used model when a new generation request arrives if it was previously unloaded due to a timeout [modules/models.py:15-20]().

### Model Loading State Machine
```mermaid
stateDiagram-v2
    [*] --> Unloaded
    Unloaded --> Loading : "load_model()"
    Loading --> Loaded : "Success"
    Loading --> Unloaded : "Error"
    
    state Loaded {
        [*] --> Idle
        Idle --> Generating : "generate_reply()"
        Generating --> Idle : "Generation Finished"
    }
    
    Loaded --> Unloading : "unload_model() or idle_timeout"
    Unloading --> Unloaded : "clear_torch_cache()"
    
    Idle --> Unloading : "Inactivity > idle_timeout"
    Unloaded --> Loading : "load_model_if_idle_unloaded()"
```
Sources: [modules/models.py:15-20](), [modules/models.py:134-182](), [modules/text_generation.py:19-46]()

## Configuration and Metadata

Model settings are resolved through a hierarchy of sources in `modules/models_settings.py`:
1. **Fallback Defaults**: Base settings like `ctx_size: 8192` [modules/models_settings.py:14-21]().
2. **Model Metadata**: Inspection of `config.json` (Transformers) or GGUF headers to detect architecture and context limits [modules/models_settings.py:30-88]().
3. **User Overrides**: Applied from `user_data/models/config-user.yaml` based on regex matching of the model name [modules/models_settings.py:163-173]().

### Loader Inference logic
The function `infer_loader()` determines the best backend for a given file path. It prioritizes `llama.cpp` for `.gguf` files and `Transformers` for directories containing a `config.json` [modules/models_settings.py:181-189]().

Sources: [modules/models_settings.py:24-189]()

---

# Page: Text Generation Pipeline

# Text Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/03 - Parameters Tab.md](docs/03 - Parameters Tab.md)
- [modules/LoRA.py](modules/LoRA.py)
- [modules/callbacks.py](modules/callbacks.py)
- [modules/logits.py](modules/logits.py)
- [modules/models.py](modules/models.py)
- [modules/presets.py](modules/presets.py)
- [modules/sampler_hijack.py](modules/sampler_hijack.py)
- [modules/text_generation.py](modules/text_generation.py)
- [modules/ui_parameters.py](modules/ui_parameters.py)

</details>



The text generation pipeline in `textgen-webui` is a sophisticated routing and processing layer that abstracts multiple inference backends (Transformers, llama.cpp, ExLlamaV3, and TensorRT-LLM) into a unified interface. The primary entry point is `generate_reply()`, which manages concurrency, state application, and streaming output.

## Core Generation Flow

The pipeline operates by wrapping model-specific inference logic in a standardized generator. It handles the transition from high-level UI/API requests to low-level token manipulation and back to human-readable text.

### High-Level Sequence Diagram

The following diagram illustrates how a request flows from the entry point through the routing logic to the specific backends.

**Generation Routing and Execution**
```mermaid
sequenceDiagram
    participant U as UI/API Caller
    participant GR as generate_reply()
    participant M as modules.models
    participant EGR as _generate_reply()
    participant B as Backend (HF/Custom)

    U->>GR: Call with prompt & state
    GR->>M: load_model_if_idle_unloaded()
    Note over GR: Check for parallel support
    alt Not Parallel
        GR->>GR: Acquire shared.generation_lock
    end
    GR->>EGR: Iterate over results
    EGR->>EGR: apply_extensions('custom_generate_reply')
    alt Custom Backend (ExLlama/llama.cpp/TRT)
        EGR->>B: generate_reply_custom()
    else Transformers
        EGR->>B: generate_reply_HF()
    end
    B-->>EGR: Yield raw strings/tokens
    EGR->>EGR: apply_stopping_strings()
    EGR-->>GR: Yield processed reply
    GR-->>U: Yield final result
    Note over GR: Release shared.generation_lock
```
**Sources:** [modules/text_generation.py:19-129](), [modules/models.py:15-20]()

## Key Components

### 1. Concurrency and the Generation Lock
To prevent race conditions and VRAM over-allocation, the pipeline uses a global `shared.generation_lock`. 
- **Standard Locking:** Most backends (like Transformers) acquire the lock at the start of `generate_reply()` and release it only when generation is complete [modules/text_generation.py:29-30](), [modules/text_generation.py:43-44]().
- **Parallel Support:** Certain backends (ExLlamaV3, LlamaServer, TensorRT-LLM) support internal concurrency. If the model supports it and a `stop_event` is provided, the global lock is bypassed to allow simultaneous requests [modules/text_generation.py:23-27]().
- **Inactivity Tracking:** The pipeline tracks `active_generation_count` and updates `last_generation_time` to support the automatic idle timeout feature [modules/text_generation.py:32-42](), [modules/models.py:163-181]().

### 2. The Iteratorize Adapter
Since many inference engines are synchronous or use callbacks, the `Iteratorize` class is used to transform these into lazy Python generators. This allows the UI to stream text as it is generated.
- It runs the generation function in a separate `Thread` [modules/callbacks.py:47-48]().
- It uses a `queue.Queue` to pass generated tokens back to the main thread [modules/callbacks.py:24-33]().
- It monitors `shared.stop_everything` to allow users to interrupt generation immediately [modules/callbacks.py:31-32]().

### 3. Encoding and Decoding Nuances
The pipeline provides wrapper functions `encode()` and `decode()` that handle the idiosyncrasies of different tokenizers:
- **llama.cpp:** Uses the `LlamaServer`'s internal encoding logic [modules/text_generation.py:138-140]().
- **Transformers:** Manages BOS (Beginning of Stream) tokens manually to prevent double-BOS issues often found in complex prompt templates [modules/text_generation.py:158-168]().
- **Truncation:** Both functions support a `truncation_length` parameter to ensure inputs fit within the model's context window [modules/text_generation.py:142-144](), [modules/text_generation.py:170-171]().

**Sources:** [modules/text_generation.py:131-189](), [modules/callbacks.py:12-58]()

## Logic Flow: From Text to Code

This diagram maps the conceptual "Natural Language Space" (the prompt and generation settings) to the "Code Entity Space" (the functions and variables that process them).

**Prompt Processing Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        P["User Prompt"]
        SS["Stopping Strings"]
        PR["Generation Parameters (Temp, Top-P)"]
    end

    subgraph "Code Entity Space"
        direction LR
        ENC["encode() in modules.text_generation.py"]
        GRC["generate_reply_custom()"]
        GRH["generate_reply_HF()"]
        SH["sampler_hijack.py"]
        AST["apply_stopping_strings()"]
    end

    P --> ENC
    ENC --> GRC
    ENC --> GRH
    PR --> SH
    SH --> GRH
    SS --> AST
    GRC --> AST
    GRH --> AST
```
**Sources:** [modules/text_generation.py:47-131](), [modules/sampler_hijack.py:18-20]()

## Stopping Strings and Stream Control

The pipeline implements custom stopping logic that goes beyond the model's native EOS (End of Sentence) token:
- **Stopping Strings:** The function `apply_stopping_strings()` checks the tail of the generated text against a list of user-defined strings [modules/text_generation.py:98]().
- **Stream Throttling:** To prevent Gradio UI lag, the pipeline includes logic to limit the update frequency. If `max_tokens_second` is set, it forces a `time.sleep()` between yields [modules/text_generation.py:104-110]().
- **Latency Threshold:** For API calls or high-speed local generation, it skips UI updates if tokens are produced faster than 1000 tokens/second to keep the interface responsive [modules/text_generation.py:115-119]().

## Logits Access

For advanced use cases (like the API's logprobs feature or the "Logits" UI tab), the pipeline provides `get_next_logits()`. 
- It can either return raw logprobs or apply the full sampling suite (via `sampler_hijack`) to return the probabilities after temperature, top-p, etc., have been applied [modules/logits.py:33-82]().
- For non-Transformers models (like ExLlamaV3), it calls `model.get_logits()` directly [modules/logits.py:84-90]().

**Sources:** [modules/logits.py:13-128](), [modules/text_generation.py:94-123]()

---

# Page: Sampler Hijack & Logits Processors

# Sampler Hijack & Logits Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/03 - Parameters Tab.md](docs/03 - Parameters Tab.md)
- [modules/grammar/grammar_utils.py](modules/grammar/grammar_utils.py)
- [modules/grammar/logits_process.py](modules/grammar/logits_process.py)
- [modules/presets.py](modules/presets.py)
- [modules/sampler_hijack.py](modules/sampler_hijack.py)
- [modules/ui_parameters.py](modules/ui_parameters.py)

</details>



The text-generation-webui implements a sophisticated sampling pipeline that extends the base capabilities of the Hugging Face `transformers` library. This is achieved through a "hijack" mechanism that monkey-patches core generation methods to inject custom logic, advanced samplers (like DRY, XTC, and Dynamic Temperature), and a user-configurable sampler priority system.

## The Hijack Mechanism

The core of the sampling customization lies in `modules/sampler_hijack.py`. The system intercepts the creation of logits processors to allow for fine-grained control over how token probabilities are modified before selection.

### Monkey-Patching Transformers
The system captures the original implementations of `GenerationConfig.__init__` and `GenerationMixin._get_logits_processor` [modules/sampler_hijack.py:18-19](). It then replaces the `_get_logits_processor` method with a custom version that constructs a `LogitsProcessorList` based on the UI settings and the defined `sampler_priority` [modules/sampler_hijack.py:279-281]().

### Sampler Priority & Ordering
Unlike the standard Transformers implementation where the order of logits processors is hardcoded, this system allows users to define the execution order. The `sampler_priority` string (stored in presets) determines the sequence in which warpers and processors are applied [modules/presets.py:49]().

**Data Flow: From UI to Logits**
1. User adjusts a slider in the **Parameters > Generation** tab [modules/ui_parameters.py:31-62]().
2. The `state` object is updated with the new value.
3. During generation, `_get_logits_processor` is called.
4. The function iterates through the `sampler_priority` list [modules/sampler_hijack.py:315]().
5. For each enabled sampler, the corresponding `LogitsProcessor` is instantiated and added to the list [modules/sampler_hijack.py:318-500]().

**Natural Language to Code Entity Mapping: Generation Pipeline**
| Concept | Code Entity | File |
| :--- | :--- | :--- |
| **Sampler Priority** | `sampler_priority` (str) | [modules/presets.py:49]() |
| **Hijack Entry Point** | `hijack_samplers()` | [modules/sampler_hijack.py:530]() |
| **Logits Processor List** | `transformers.generation.LogitsProcessorList` | [modules/sampler_hijack.py:11]() |
| **Custom Temperature** | `TemperatureLogitsWarperCustom` | [modules/sampler_hijack.py:24]() |
| **Grammar Constraint** | `GrammarConstrainedLogitsProcessor` | [modules/grammar/logits_process.py:31]() |

Sources: [modules/sampler_hijack.py:1-20](), [modules/sampler_hijack.py:279-315](), [modules/presets.py:49-51]().

## Custom Samplers Implementation

The web UI introduces several advanced sampling techniques not found in standard backends. These are implemented as classes inheriting from `transformers.LogitsProcessor`.

### 1. DRY (Don't Repeat Yourself)
The `DRYLogitsProcessor` penalizes tokens that would continue a sequence that has already appeared in the recent context. It uses a `dry_multiplier`, `dry_base`, and `dry_allowed_length` to calculate the penalty [modules/sampler_hijack.py:186-215]().
* **Key Logic**: It scans the `input_ids` for matches of the current trailing sequence and applies an exponential penalty to the tokens that followed those matches previously [modules/sampler_hijack.py:255-274]().

### 2. XTC (eXclusion from Top Choices)
`XTCLogitsWarper` identifies cases where multiple tokens have high probability (above `xtc_threshold`). It then potentially removes the top choice to encourage the model to pick a less obvious but still highly probable alternative [modules/sampler_hijack.py:504-510]().

### 3. Dynamic Temperature
`DynamicTemperatureLogitsWarper` calculates the entropy of the current probability distribution. If the model is "uncertain" (high entropy), it applies a different temperature than when the model is "certain" (low entropy) [modules/sampler_hijack.py:47-66]().
* **Formula**: It maps normalized entropy to a temperature range between `dynatemp_low` and `dynatemp_high` using `dynatemp_exponent` [modules/sampler_hijack.py:81-84]().

### 4. Quadratic Sampling (Smoothing)
`QuadraticSamplingLogitsWarper` applies a non-linear transformation to the logits to flatten or sharpen the distribution using a smoothing factor and curve [modules/sampler_hijack.py:105-112]().

**Sampler Class Relationships**
```mermaid
graph TD
    subgraph "Transformers Base"
        A["LogitsProcessor (ABC)"]
    end

    subgraph "Custom Warpers (modules/sampler_hijack.py)"
        B["TemperatureLogitsWarperCustom"] --> A
        C["DynamicTemperatureLogitsWarper"] --> A
        D["QuadraticSamplingLogitsWarper"] --> A
        E["TailFreeLogitsWarper"] --> A
        F["TopALogitsWarper"] --> A
    end

    subgraph "Repetition Control"
        G["DRYLogitsProcessor"] --> A
    end

    subgraph "Constraint Engines"
        H["GrammarConstrainedLogitsProcessor"] --> A
    end

    style A stroke-dasharray: 5 5
```
Sources: [modules/sampler_hijack.py:47-130](), [modules/sampler_hijack.py:186-274](), [modules/grammar/logits_process.py:31-36]().

## Preset Management

Presets allow users to save and swap entire sampling configurations. These are stored as YAML files in the `user_data/presets/` directory.

### Default Values and Neutralization
The system defines a set of `default_preset_values` that represent "neutral" sampling (e.g., temperature 1.0, top_p 1.0) [modules/presets.py:12-51]().
* **Neutralize Samplers**: The `neutralize_samplers_for_ui` function resets all generation parameters in the UI state to these defaults [modules/presets.py:107-111]().
* **Filtering**: Certain samplers are filtered out based on the active loader (e.g., `llama.cpp` vs `Transformers`) to ensure only compatible parameters are shown [modules/presets.py:114-118]().

### Loading Logic
When a preset is loaded via `load_preset`, the system:
1. Starts with the default values [modules/presets.py:70]().
2. Reads the YAML file from the filesystem [modules/presets.py:72-75]().
3. Overwrites defaults with the values found in the file [modules/presets.py:77-78]().

**Preset Interaction Diagram**
```mermaid
sequenceDiagram
    participant UI as "modules/ui_parameters.py"
    participant P as "modules/presets.py"
    participant FS as "user_data/presets/*.yaml"
    participant S as "shared.py (State)"

    UI->>P: load_preset_for_ui(name, state)
    P->>FS: Read YAML
    FS-->>P: Return dict
    P->>P: merge with default_preset_values
    P->>S: state.update(params)
    P-->>UI: Return values for Gradio components
```
Sources: [modules/presets.py:12-51](), [modules/presets.py:69-86](), [modules/ui_parameters.py:16-21]().

## Grammar-Constrained Generation

The `GrammarConstrainedLogitsProcessor` integrates EBNF grammar parsing into the sampling loop. It is injected into the logits processor list when a grammar file is selected in the UI [modules/grammar/logits_process.py:31]().

1. **Initialization**: It initializes a "stack" representing the valid next tokens based on the grammar state [modules/grammar/logits_process.py:55-56]().
2. **Filtering**: In each generation step, it calls `filter_logits`, which sets the logits of all tokens that do not follow the grammar to `-math.inf` [modules/grammar/logits_process.py:37-44]().
3. **State Update**: As tokens are accepted, the processor updates its internal state to track the progress through the grammar rules [modules/grammar/logits_process.py:72-77]().

Sources: [modules/grammar/logits_process.py:31-100](), [modules/grammar/grammar_utils.py:142-150]().

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [css/html_instruct_style.css](css/html_instruct_style.css)
- [css/main.css](css/main.css)
- [js/main.js](js/main.js)
- [modules/llama_cpp_server.py](modules/llama_cpp_server.py)
- [modules/loaders.py](modules/loaders.py)
- [modules/models_settings.py](modules/models_settings.py)
- [modules/ui.py](modules/ui.py)
- [modules/ui_model_menu.py](modules/ui_model_menu.py)

</details>



The user interface of `text-generation-webui` is built using the [Gradio](https://gradio.app/) library, providing a highly customizable and reactive web environment for interacting with Large Language Models. It is designed around a modular tab-based structure where the core generation logic is decoupled from the specific frontend representation.

The UI is initialized in `server.py` and defined primarily through `modules/ui.py` and specific sub-modules for each tab. It features a persistent sidebar, a responsive chat interface, and a complex state management system that synchronizes UI components with the backend `shared.py` singleton.

### UI Layout and Navigation

The interface uses a vertical sidebar (the `header_bar`) for tab navigation, allowing the main content area to remain focused on model interaction. This layout is enforced via custom CSS in [css/main.css:140-151]().

*   **Header Bar:** A fixed-position vertical sidebar containing buttons for each major functional area (Chat, Model, Parameters, etc.) [css/main.css:140-151]().
*   **Tab System:** Gradio `gr.Tab` elements are used to separate different workflows. Major tabs include `Chat`, `Default`, `Notebook`, `Model`, `Parameters`, and `Extensions` [modules/ui.py:461-512]().
*   **Responsive Adjustments:** JavaScript in `js/main.js` handles dynamic layout changes, such as hiding the extensions area when the Chat tab is active unless specific controls are toggled [js/main.js:20-46]().

### UI State Flow

The UI state is managed through a combination of Gradio components and the `shared.gradio` dictionary. When a user interacts with a slider, dropdown, or checkbox, the value is typically updated in the `shared.settings` or `shared.args` via callback functions.

#### UI to Backend Synchronization
The following diagram illustrates how a user interaction in the Gradio frontend flows through the system to influence the `LlamaServer` or `Transformers` backend.

**Diagram: UI State Propagation**
```mermaid
graph TD
    subgraph "Gradio Frontend (Natural Language Space)"
        A["gr.Slider (Temperature)"] -- "onChange" --> B["gradio_dict['temperature']"]
    end

    subgraph "Backend (Code Entity Space)"
        B -- "apply_model_settings_to_state()" --> C["modules/shared.py (settings)"]
        C -- "prepare_payload()" --> D["modules/llama_cpp_server.py (LlamaServer)"]
        D -- "POST /completion" --> E["llama.cpp subprocess"]
    end
    
    Source1["modules/models_settings.py:16-22"]
    Source2["modules/llama_cpp_server.py:70-152"]
```
Sources: [modules/models_settings.py:16-22](), [modules/llama_cpp_server.py:70-152]()

### Major UI Areas

The interface is divided into specialized tabs, each handled by its own logic:

| Tab | Purpose | Key Code Entities |
| :--- | :--- | :--- |
| **Chat** | Multi-turn conversation with character support. | `chatbot_wrapper`, `generate_chat_prompt` |
| **Default/Notebook** | Single-turn completion and raw prompt engineering. | `generate_reply`, `textbox_default` |
| **Model** | Loading/unloading models and configuring loaders. | `ui_model_menu.py`, `load_model()` |
| **Parameters** | Fine-tuning sampling (Temp, Top-P, Sampler Priority). | `list_interface_input_elements`, `samplers` |

#### 1. Chat Tab
The primary interface for interaction. It supports "Instruct", "Chat", and "Chat-Instruct" modes. It handles message versioning (swiping), character metadata, and multimodal (vision) attachments.
For details, see [Chat Tab](#3.1).

#### 2. Default & Notebook Tabs
These tabs provide a more traditional LLM interface. The **Default** tab is optimized for single questions, while the **Notebook** tab provides a large text area for raw text completion without chat formatting.
For details, see [Default & Notebook Tabs](#3.2).

#### 3. Model Tab & Settings
This area allows users to select models from the `models/` directory, choose a backend loader (e.g., `llama.cpp`, `Transformers`, `ExLlamaV3`), and configure loader-specific settings like `gpu-layers` or `tensor_split`.
For details, see [Model Tab & Settings](#3.3).

#### 4. Parameters Tab
Exposes the sampling pipeline configuration. Users can modify values like `temperature` or `top_p` and reorder the `sampler_priority` list via a drag-and-drop interface.
For details, see [Parameters Tab](#3.4).

### Frontend Assets (CSS/JS)

The UI relies on a significant amount of custom CSS and JavaScript to overcome Gradio's layout limitations and provide features like syntax highlighting and LaTeX rendering.

**Diagram: Frontend Asset Architecture**
```mermaid
graph TD
    subgraph "Browser Layer"
        JS["js/main.js (MutationObserver)"]
        CSS["css/main.css (Layout/Theming)"]
    end

    subgraph "Logic Layer"
        JS -- "manages" --> CHAT["Chat Scrolling & Typing Dots"]
        JS -- "triggers" --> HL["highlight.js (Code Syntax)"]
        JS -- "triggers" --> KT["KaTeX (Math Rendering)"]
    end

    subgraph "Initialization"
        UI["modules/ui.py"] -- "reads" --> JS
        UI -- "reads" --> CSS
    end
```
Sources: [modules/ui.py:25-45](), [js/main.js:147-199]()

*   **Custom Styling:** Styles for dark mode, chat bubbles, and the sidebar are defined in `css/main.css` [css/main.css:1-115]().
*   **Dynamic Behavior:** `js/main.js` implements keyboard shortcuts (e.g., `Ctrl+Enter` to generate), auto-scrolling logic, and the `MutationObserver` that toggles the visibility of "Stop" and "Generate" buttons [js/main.js:65-134](), [js/main.js:182-199]().
*   **Markdown & HTML:** Chat messages are converted from raw text to Markdown and then sanitized for display.
For details, see [Frontend: CSS, JavaScript & Rendering](#3.5) and [HTML Generation & Markdown Rendering](#3.6).

### Auto-Save and Persistence
The UI includes an auto-save mechanism for settings. When a user changes a parameter, a debounced timer in `modules/ui.py` triggers `save_model_settings` to update the `config-user.yaml` or the global `settings.yaml`.
Sources: [modules/ui.py:14-21](), [modules/models_settings.py:163-173]()

---

# Page: Chat Tab

# Chat Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/01 - Chat Tab.md](docs/01 - Chat Tab.md)
- [docs/02 - Default and Notebook Tabs.md](docs/02 - Default and Notebook Tabs.md)
- [docs/06 - Session Tab.md](docs/06 - Session Tab.md)
- [docs/07 - Extensions.md](docs/07 - Extensions.md)
- [docs/11 - AMD Setup.md](docs/11 - AMD Setup.md)
- [extensions/gallery/script.py](extensions/gallery/script.py)
- [modules/chat.py](modules/chat.py)
- [modules/html_generator.py](modules/html_generator.py)
- [modules/paths.py](modules/paths.py)
- [modules/ui_chat.py](modules/ui_chat.py)

</details>



The Chat tab is the primary interface for multi-turn conversations. It implements a complex architecture that manages conversation history, character personas, instruction templates, and multimodal inputs. The system abstracts the differences between base models and instruction-tuned models through three distinct "modes," ensuring that the prompt sent to the model matches its training format.

## Chat UI Architecture

The Chat UI is built using Gradio components defined in `modules/ui_chat.py`. It separates the internal state (raw text and metadata) from the visible state (HTML rendered for the browser).

### Key State Components
*   **`history`**: A `gr.State` dictionary containing `internal` (list of message pairs), `visible` (HTML-safe pairs), and `metadata` (message-specific attributes) [modules/ui_chat.py:21]().
*   **`chatbot_wrapper`**: The core function that handles message submission, history updates, and triggers the generation process [modules/chat.py:534]().
*   **`html_display`**: A `gr.HTML` component that renders the conversation using `chat_html_wrapper` [modules/ui_chat.py:52]().

### Data Flow: Message Submission
The following diagram illustrates the flow from a user clicking "Send" to the model receiving a formatted prompt.

**Chat Submission Pipeline**
```mermaid
graph TD
    User["User Input (Textbox)"] -->|Click Send| CW["chatbot_wrapper()"]
    CW -->|Append User Msg| Hist["History State"]
    Hist -->|Request Prompt| GCP["generate_chat_prompt()"]
    GCP -->|Apply Jinja2| Template["Instruction Template"]
    Template -->|Formatted String| GR["generate_reply()"]
    GR -->|Tokens| Model["LLM Backend"]
    Model -->|Streaming Output| UI["HTML Display"]
    
    subgraph "modules/chat.py"
    CW
    GCP
    end
    
    subgraph "modules/text_generation.py"
    GR
    end
```
Sources: [modules/ui_chat.py:58-64](), [modules/chat.py:534-580](), [modules/chat.py:1095-1150]()

## Generation Modes

The `mode` parameter determines how `modules/chat.py` constructs the prompt.

| Mode | Description | Typical Use Case |
| :--- | :--- | :--- |
| **Chat** | Simple `Name: Message` format. Uses Character Persona and Greeting. | Base models or simple roleplay. |
| **Instruct** | Uses a specific instruction template (e.g., Alpaca, Llama-3). | Fine-tuned instruction models. |
| **Chat-Instruct** | Wraps a character persona inside an instruction template. | Roleplaying with an instruction-tuned model. |

In `chat-instruct` mode, the system uses a "Command for chat-instruct" (e.g., `Continue the chat below as <|character|>:`) to bridge the gap between instruction following and character consistency [docs/01 - Chat Tab.md:42-46](), [modules/chat.py:1120-1135]().

Sources: [docs/01 - Chat Tab.md:46-110](), [modules/chat.py:1095-1150]()

## Message Versioning (Swiping)

The Chat tab supports multiple versions of model responses, allowing users to "swipe" between different generations for the same prompt.

*   **Implementation**: Message versions are stored in the `history['metadata']` dictionary under keys like `assistant_0`, `assistant_1`, etc. [modules/chat.py:59-73]().
*   **Navigation**: When a user regenerates, the new response is appended to a list of "swipes." The UI provides navigation arrows to cycle through these versions without deleting previous attempts.
*   **Branching**: The `branch_chat` button creates a new history file starting from a specific message index, effectively "forking" the conversation [modules/ui_chat.py:28-33]().

Sources: [modules/chat.py:59-75](), [modules/ui_chat.py:28-33](), [docs/01 - Chat Tab.md:25-26]()

## Multimodal Attachments

The UI uses `gr.MultimodalTextbox` to handle text, images, and PDFs [modules/ui_chat.py:58]().

1.  **Processing**: When a file is uploaded, it is passed to `chatbot_wrapper`.
2.  **Images**: If a vision-capable model (like LLaVA or Qwen-VL) is loaded via a supported backend (e.g., Transformers or ExLlamaV3), the image is processed into embeddings.
3.  **Text/PDFs**: Long text or PDF content can be automatically converted into attachments to avoid cluttering the visible chat history [docs/06 - Session Tab.md:7-9]().
4.  **Web Search**: If "Activate web search" is enabled, the system fetches search results and injects them as temporary context via `add_web_search_attachments` [modules/chat.py:45](), [modules/ui_chat.py:89-91]().

Sources: [modules/ui_chat.py:58](), [modules/chat.py:45](), [docs/06 - Session Tab.md:7-9]()

## Character Loading & History Persistence

### Character Metadata
Characters are defined by YAML or JSON files in `user_data/characters/`. These files contain:
*   `context`: The system prompt or persona.
*   `greeting`: The first message shown.
*   `name`: The display name of the character.

### History Persistence
Conversations are saved as JSON files in `user_data/logs/chat/`. 
*   **Naming**: Files are named using a timestamp or a custom name if renamed by the user [modules/ui_chat.py:41-45]().
*   **Locking**: Thread safety for history writes is managed via `_history_file_lock` [modules/chat.py:47]().
*   **Automatic Loading**: When a character is selected via `character_menu`, the system looks for the most recent history file associated with that character name [modules/ui_chat.py:103-105]().

**Character and History Resolution**
```mermaid
graph LR
    subgraph "Storage (user_data/)"
    C_DIR["characters/"] --> C_FILE["char_name.yaml"]
    L_DIR["logs/chat/"] --> H_FILE["chat_history_2023.json"]
    end
    
    subgraph "Code Logic"
    GAC["get_available_characters()"]
    UCH["upload_chat_history()"]
    LCH["load_latest_history()"]
    end
    
    C_FILE --> GAC
    H_FILE --> LCH
    UCH --> H_FILE
```
Sources: [modules/chat.py:47](), [modules/utils.py:40-43](), [modules/ui_chat.py:48-49](), [extensions/gallery/script.py:76-89]()

## HTML Generation & Markdown

The visual appearance of the chat is handled by `modules/html_generator.py`.

1.  **`chat_html_wrapper`**: Entry point for converting the history object into a single HTML string [modules/html_generator.py:9]().
2.  **`convert_to_markdown`**: Converts raw model output into formatted HTML, supporting:
    *   **LaTeX**: Protected via `_LATEX_PATTERN` to prevent markdown parsers from corrupting equations [modules/html_generator.py:19-22]().
    *   **Code Blocks**: Syntax highlighting via `highlight.js`.
    *   **Thinking Blocks**: `<think>` tags are extracted and rendered as expandable accordions using `build_thinking_block` [modules/html_generator.py:153-176]().
3.  **CSS Styles**: Styles are loaded from `css/chat_style-[name].css` and minified at runtime [modules/html_generator.py:55-75]().

Sources: [modules/html_generator.py:1-185](), [modules/chat.py:24-29]()

---

# Page: Default & Notebook Tabs

# Default & Notebook Tabs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/prompts.py](modules/prompts.py)
- [modules/ui_default.py](modules/ui_default.py)
- [modules/ui_notebook.py](modules/ui_notebook.py)

</details>



The **Default** and **Notebook** tabs provide non-chat interfaces for interacting with Large Language Models. While the Chat tab focuses on multi-turn dialogue with character personas, these tabs are designed for raw text completion, prompt engineering, and technical inspection of model outputs (logits and tokens).

## Overview

The "Notebook" and "Default" interfaces are functionally similar but differ in their layout and intended workflow:

*   **Notebook Tab**: A single-column interface where the generated text is appended directly into the input textbox. It mimics a text editor or a "raw" completion environment where the user can edit any part of the text at any time [modules/ui_notebook.py:30-34]().
*   **Default Tab**: A two-column interface (Input on the left, Output on the right). This is designed for single-turn completion tasks where the prompt remains static and the response is isolated in a separate view [modules/ui_default.py:21-51]().

### Technical Comparison

| Feature | Notebook Tab | Default Tab |
| :--- | :--- | :--- |
| **Primary Input** | `textbox-notebook` | `textbox-default` |
| **Primary Output** | `textbox-notebook` (Appended) | `output_textbox` |
| **Data Flow** | Single-buffer (Input = Output) | Dual-buffer (Input -> Output) |
| **Persistence** | Auto-saves to `logs/notebook/` | Shared prompt loading |
| **Key Function** | `generate_and_save_wrapper_notebook` | `generate_reply_wrapper` |

---

## Data Flow and Generation Pipeline

The generation process in these tabs bypasses the complex chat-formatting logic used in the Chat tab. Instead, the raw string from the textbox is sent directly to the inference backend.

### Notebook Generation Logic
In the Notebook tab, the `generate_and_save_wrapper_notebook` function manages the lifecycle of a request. It handles the iterative update of the UI as tokens stream in and ensures the resulting text is persisted to disk.

### Diagram: Notebook Generation Sequence
This diagram shows how a user interaction in `ui_notebook.py` triggers the backend generation and updates the global state.

```mermaid
sequenceDiagram
    participant UI as "modules/ui_notebook.py"
    participant Wrap as "generate_and_save_wrapper_notebook"
    participant TGen as "modules/text_generation.py"
    participant Disk as "logs/notebook/"

    UI->>Wrap: Click "Generate" (textbox content)
    Wrap->>TGen: Call generate_reply_wrapper()
    loop Streaming
        TGen-->>Wrap: Yield partial text
        Wrap-->>UI: Update 'textbox-notebook'
    end
    Wrap->>Disk: save_notebook_text()
    Note right of Disk: Persists to .txt file
```
**Sources:** [modules/ui_notebook.py:84-91](), [modules/ui_notebook.py:126-136]()

---

## Prompt Management

Both tabs share a prompt management system located in `modules/prompts.py`. Prompts are stored as plain `.txt` files within the user's data directory.

*   **Storage Location**: `user_data/logs/notebook/` [modules/prompts.py:12-13]().
*   **Loading**: The `load_prompt(fname)` function reads the file content and returns it as a string to be populated into the UI textboxes [modules/prompts.py:8-31]().
*   **Sanitization**: Filenames are passed through `sanitize_filename` to prevent directory traversal or invalid pathing [modules/prompts.py:22]().

### Implementation Details
When a user selects a prompt from the `prompt_menu-default` or `prompt_menu-notebook` dropdown, a change event is triggered:
1.  `load_prompt(selected_name)` is called [modules/ui_default.py:103]().
2.  The resulting string is placed into the input textbox.
3.  In the Default tab, the output textbox is cleared simultaneously [modules/ui_default.py:103]().

**Sources:** [modules/prompts.py:8-31](), [modules/ui_default.py:103](), [modules/ui_notebook.py:67-75]()

---

## Technical Inspection Tools

A key feature of the Default and Notebook tabs is the inclusion of low-level inspection tools that are absent from the Chat interface.

### Token Counter
Both tabs feature a real-time token counter overlay.
*   **Implementation**: An HTML element (`token-counter-default` / `token-counter-notebook`) updated via the `count_tokens` function [modules/ui_default.py:26](), [modules/ui_notebook.py:34]().
*   **Logic**: It calls `get_encoded_length(text)` from the generation backend to provide an accurate count based on the currently loaded model's tokenizer [modules/prompts.py:34-39]().

### Logits and Token IDs
Users can inspect the mathematical output of the model before sampling:
1.  **Get Logits**: The `get_logits` buttons call `logits.get_next_logits`. This returns the probability distribution for the next potential token [modules/ui_notebook.py:46](), [modules/ui_default.py:63]().
2.  **Use Samplers**: A checkbox allows users to see logits either raw or after being processed by the active sampler stack (Temperature, Top-P, etc.) [modules/ui_notebook.py:48]().
3.  **Token IDs**: The "Tokens" tab converts the raw text into its integer representation using `get_token_ids` [modules/ui_notebook.py:55-56]().

### Entity Map: UI to Code Logic
This diagram maps UI components to the specific functions and modules that handle their logic.

```mermaid
graph TD
    subgraph UI_Layer ["Gradio UI (modules/ui_notebook.py)"]
        BTN_GEN["Generate Button"]
        BTN_LOGITS["Get Logits Button"]
        BTN_TOKENS["Get Tokens Button"]
        TXT_BOX["textbox-notebook"]
    end

    subgraph Logic_Layer ["Backend Logic"]
        FUNC_GEN["generate_reply_wrapper"]
        FUNC_LOGITS["logits.get_next_logits"]
        FUNC_TIDS["get_token_ids"]
        FUNC_COUNT["prompts.count_tokens"]
    end

    subgraph Data_Layer ["Shared State / Storage"]
        SH_ARGS["shared.args"]
        SH_MODEL["shared.model"]
        LOGS["logs/notebook/*.txt"]
    end

    BTN_GEN -->|calls| FUNC_GEN
    BTN_LOGITS -->|calls| FUNC_LOGITS
    BTN_TOKENS -->|calls| FUNC_TIDS
    TXT_BOX -.->|monitored by| FUNC_COUNT
    FUNC_GEN -->|writes to| LOGS
    FUNC_LOGITS -->|reads| SH_MODEL
```
**Sources:** [modules/ui_notebook.py:25-63](), [modules/ui_default.py:77-83](), [modules/prompts.py:34-40]()

---

## State Persistence and Debouncing

To prevent data loss in the Notebook tab, the system implements an auto-save mechanism.

*   **Debouncing**: Every time the text in the notebook changes, `store_notebook_state_and_debounce` is called [modules/ui_notebook.py:141](). This function uses a timer to wait for a pause in typing before writing to disk, preventing excessive I/O operations [modules/ui_notebook.py:147-160]().
*   **File Lock**: A threading lock `_notebook_file_lock` is used to ensure that the auto-save thread and the generation thread do not attempt to write to the same log file simultaneously [modules/ui_notebook.py:16](), [modules/ui_notebook.py:162]().

**Sources:** [modules/ui_notebook.py:16-19](), [modules/ui_notebook.py:141-168]()

---

# Page: Model Tab & Settings

# Model Tab & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/04 - Model Tab.md](docs/04 - Model Tab.md)
- [docs/What Works.md](docs/What Works.md)
- [modules/llama_cpp_server.py](modules/llama_cpp_server.py)
- [modules/loaders.py](modules/loaders.py)
- [modules/metadata_gguf.py](modules/metadata_gguf.py)
- [modules/models_settings.py](modules/models_settings.py)
- [modules/ui.py](modules/ui.py)
- [modules/ui_model_menu.py](modules/ui_model_menu.py)

</details>



The **Model Tab** serves as the primary interface for managing the lifecycle of Large Language Models (LLMs) within the web UI. It handles model selection, backend loader configuration, hardware resource allocation (VRAM/GPU layers), and speculative decoding setup.

## Overview of the Model UI

The UI is constructed in `modules/ui_model_menu.py` using Gradio. It is divided into three functional areas:
1.  **Model Selection & Lifecycle**: Dropdowns for selecting models and loaders, with buttons to Load, Unload, or Save settings [modules/ui_model_menu.py:30-37]().
2.  **Loader Settings**: Dynamic parameters that change based on the selected `loader` (e.g., `gpu-layers` for llama.cpp vs `load-in-4bit` for Transformers) [modules/ui_model_menu.py:39-66]().
3.  **Model Downloader**: A utility to fetch models directly from Hugging Face repositories [modules/ui_model_menu.py:145-163]().

### UI Component Mapping

| UI Element | Code Identifier (shared.gradio) | Purpose |
| :--- | :--- | :--- |
| Model Dropdown | `model_menu` | Selects a folder from `models/` [modules/ui_model_menu.py:33](). |
| Loader Dropdown | `loader` | Selects the inference backend [modules/ui_model_menu.py:39](). |
| Load Button | `load_model` | Triggers `modules.models.load_model()` [modules/ui_model_menu.py:35](). |
| Save Settings | `save_model_settings` | Persists current UI state to `config-user.yaml` [modules/ui_model_menu.py:37](). |

**Sources:** [modules/ui_model_menu.py:26-70](), [modules/loaders.py:4-77]()

## Model Loading Pipeline

When the "Load" button is clicked, the system invokes `load_model()` in `modules/models.py`. This function coordinates the transition from a model name on disk to a functional object in `shared.model`.

### Data Flow: Selection to Backend

The following diagram illustrates how UI selections are transformed into backend configurations.

**Model Loading Logic Flow**
```mermaid
graph TD
    UI_Model["shared.gradio['model_menu']"] -->|Selects| ModelName["Model Name"]
    UI_Loader["shared.gradio['loader']"] -->|Selects| LoaderName["Loader Name"]
    
    ModelName --> GetMeta["get_model_metadata()"]
    GetMeta -->|Reads| ConfigJSON["config.json / GGUF Header"]
    
    LoaderName --> LoadModel["modules.models.load_model()"]
    LoadModel -->|Initializes| Backend["Backend Class (e.g., LlamaServer)"]
    
    Backend -->|Sets| SharedModel["shared.model"]
    Backend -->|Sets| SharedTokenizer["shared.tokenizer"]
    
    subgraph "Metadata Extraction"
        ConfigJSON -->|Context Length| CtxSize["shared.gradio['ctx_size']"]
        ConfigJSON -->|Layers| MaxLayers["shared.gradio['gpu_layers']"]
    end
```
**Sources:** [modules/ui_model_menu.py:33-39](), [modules/models.py:14-22](), [modules/models_settings.py:24-111]()

## Loader-Specific Parameters

The UI dynamically filters visible parameters based on the selected loader defined in `modules/loaders.py`.

### llama.cpp (LlamaServer)
*   **gpu-layers**: Number of layers offloaded to VRAM. Setting `-1` enables automatic offloading [modules/ui_model_menu.py:44]().
*   **cache-type**: KV cache quantization (`fp16`, `q8_0`, `q4_0`) [modules/llama_cpp_server.py:25]().
*   **tensor_split**: Proportion-based memory distribution for multi-GPU setups (e.g., `30,70`) [docs/04 - Model Tab.md:14]().

### Transformers
*   **load-in-4bit / 8bit**: Enables `bitsandbytes` quantization [modules/ui_model_menu.py:58-59]().
*   **gpu-split**: Explicit VRAM allocation in GB per device (e.g., `20,7,7`) [modules/ui_model_menu.py:46]().
*   **attn-implementation**: Selection between `sdpa`, `eager`, or `flash_attention_2` [modules/ui_model_menu.py:47]().

### ExLlamaV3
*   **cache-type**: Supports granular KV quantization from `q2` to `q8`, or custom strings like `q4_q8` [modules/ui_model_menu.py:48]().
*   **enable_tp**: Activates Tensor Parallelism for multi-GPU performance [modules/ui_model_menu.py:61]().

**Sources:** [modules/loaders.py:4-77](), [modules/ui_model_menu.py:40-66](), [docs/04 - Model Tab.md:5-80]()

## Speculative Decoding Configuration

The UI allows configuring a "draft model" to speed up inference by predicting tokens that the main model then verifies.

*   **draft-max**: Maximum tokens to draft per iteration [modules/ui_model_menu.py:76]().
*   **model-draft**: A secondary, smaller model sharing the same vocabulary [modules/ui_model_menu.py:80]().
*   **Implementation**: Supported by `llama.cpp` and `ExLlamav3` loaders [modules/loaders.py:25-29, 67-69]().

**Sources:** [modules/ui_model_menu.py:75-86](), [modules/loaders.py:4-77]()

## Model Download UI

The download section provides a wrapper for the `ModelDownloader` class.

**Download Entity Relationship**
```mermaid
graph LR
    UI_Download["shared.gradio['download_model']"] -->|Triggers| DownloadFunc["modules.ui_model_menu.download_model_wrapper()"]
    DownloadFunc -->|Instantiates| Downloader["modules.utils.ModelDownloader"]
    Downloader -->|Calls| HF_API["Hugging Face Hub API"]
    HF_API -->|Streams| LocalFiles["models/repo_name/"]
    DownloadFunc -->|Updates| Progress["shared.gradio['download_status']"]
```

*   **Input**: Accepts Hugging Face repo IDs (e.g., `facebook/opt-1.3b`) or specific GGUF filenames [modules/ui_model_menu.py:145-147]().
*   **Verification**: Optionally checks SHA256 hashes of downloaded files [modules/ui_model_menu.py:155]().

**Sources:** [modules/ui_model_menu.py:145-163](), [modules/ui_model_menu.py:204-245]()

## Settings Persistence & Auto-Save

The web UI manages settings through two primary mechanisms:

1.  **Manual Save**: The "Save settings" button calls `save_model_settings()`, which writes current UI parameters to `user_data/models/config-user.yaml` [modules/models_settings.py:192-205]().
2.  **UI Auto-Save**: For general UI state (non-model specific), `modules/ui.py` implements a debounced timer.
    *   **Function**: `wait_then_save_settings()` [modules/ui.py:198-212]().
    *   **Logic**: It waits for a period of inactivity (debounce) before persisting the `shared.settings` dictionary to `settings.yaml` [modules/ui.py:207-210]().

**Sources:** [modules/ui_model_menu.py:37](), [modules/models_settings.py:192-210](), [modules/ui.py:14-21, 198-212]()

---

# Page: Parameters Tab

# Parameters Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/03 - Parameters Tab.md](docs/03 - Parameters Tab.md)
- [modules/presets.py](modules/presets.py)
- [modules/sampler_hijack.py](modules/sampler_hijack.py)
- [modules/ui_parameters.py](modules/ui_parameters.py)
- [user_data/presets/Top-P.yaml](user_data/presets/Top-P.yaml)

</details>



The **Parameters Tab** is the central interface for configuring the text generation behavior of the model. It provides fine-grained control over sampling algorithms, repetition suppression, and structural constraints like grammars. These settings are encapsulated into **Presets**, which can be saved, loaded, and shared.

## 1. Generation Parameters

The generation sub-tab organizes controls into functional categories that influence how the model selects the next token from the predicted probability distribution.

### Curve Shape & Cutoff
These parameters modify the "shape" of the probability distribution before a token is sampled.

| Parameter | Description | Implementation / Logic |
| :--- | :--- | :--- |
| `temperature` | Scales the logits to increase or decrease randomness. | `TemperatureLogitsWarperCustom` [modules/sampler_hijack.py:24-44]() |
| `dynamic_temperature` | Dynamically adjusts temperature based on the entropy of the distribution. | `DynamicTemperatureLogitsWarper` [modules/sampler_hijack.py:47-102]() |
| `top_p` | Nucleus sampling: keeps tokens with cumulative probability up to `top_p`. | `transformers.TopPLogitsWarper` |
| `top_k` | Limits sampling to the top `K` most likely tokens. | `transformers.TopKLogitsWarper` |
| `min_p` | Discards tokens with probability less than `min_p * max_prob`. | `MinPLogitsWarper` [modules/sampler_hijack.py:214-239]() |
| `tfs` | Tail-Free Sampling: identifies and removes the "tail" of the distribution. | `TailFreeLogitsWarper` [modules/sampler_hijack.py:132-170]() |
| `top_a` | Discards tokens with probability less than `top_a * max_prob^2`. | `TopALogitsWarper` [modules/sampler_hijack.py:172-212]() |
| `xtc_threshold` | Exclusion from Top Choices: removes the top token if others are above a threshold. | `XTCLogitsWarper` [modules/sampler_hijack.py:317-372]() |

### Repetition Suppression
Mechanisms designed to prevent the model from entering infinite loops or repeating phrases excessively.

*   **DRY (Don't Repeat Yourself):** Penalizes tokens that would extend a sequence already present in the context. Controlled by `dry_multiplier`, `dry_base`, and `dry_allowed_length` [modules/ui_parameters.py:53-55](). Implementation: `DRYLogitsProcessor` [modules/sampler_hijack.py:440-544]().
*   **Repetition Penalty:** Multiplicative penalty applied to previously generated tokens [modules/ui_parameters.py:56]().
*   **Presence/Frequency Penalty:** Additive penalties based on whether a token has appeared or how often it has appeared [modules/ui_parameters.py:57-58]().

**Sources:** [modules/ui_parameters.py:31-62](), [modules/sampler_hijack.py:24-544](), [docs/03 - Parameters Tab.md:38-56]()

---

## 2. Preset Management

Presets allow users to persist and swap between different generation configurations.

### Implementation Details
*   **Storage:** Presets are stored as YAML files in `user_data/presets/` [modules/presets.py:72]().
*   **Neutralize Samplers:** A feature that resets all sampling parameters to their "neutral" state (e.g., `temperature=1`, `top_p=1`), effectively resulting in greedy decoding if `do_sample` is false [modules/presets.py:107-111]().
*   **Persistence:** The `load_preset` function merges saved values with `default_preset_values` to ensure all keys are present even if the YAML is partial [modules/presets.py:69-86]().

### UI-to-Code Mapping: Preset Actions
| UI Element | Code Function | File |
| :--- | :--- | :--- |
| `preset_menu` | `utils.get_available_presets()` | [modules/ui_parameters.py:16]() |
| `save_preset` | `generate_preset_yaml(state)` | [modules/presets.py:132]() |
| `reset_preset` | `reset_preset_for_ui(name, state)` | [modules/presets.py:100]() |
| `neutralize_samplers`| `neutralize_samplers_for_ui(state)` | [modules/presets.py:107]() |

**Sources:** [modules/presets.py:12-51](), [modules/ui_parameters.py:16-21](), [user_data/presets/Top-P.yaml:1-2]()

---

## 3. Sampler Priority and Hijacking

The order in which samplers are applied significantly impacts the final output. The UI provides a drag-and-drop interface (represented as a newline-separated string in the backend) to define this sequence.

### Sampler Hijack Mechanism
The system "hijacks" the standard Transformers generation pipeline to inject custom logic and respect the user-defined priority.

1.  **Monkey Patching:** The `transformers.GenerationMixin._get_logits_processor` is replaced with a custom version [modules/sampler_hijack.py:19]().
2.  **Dynamic List Construction:** The `_get_logits_processor` override reads `shared.opts['sampler_priority']` and constructs a `LogitsProcessorList` in the specified order [modules/sampler_hijack.py:614-777]().
3.  **State Management:** Values from the UI (Gradio components) are mapped to the `GenerationConfig` object used by the backend.

### Diagram: Logits Processing Pipeline
This diagram illustrates how raw logits from the model pass through the custom processors defined in the Parameters Tab.

```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        A["UI Slider: Temperature"] -->|Value| B["shared.gradio['temperature']"]
        C["UI Drag-Drop: Priority"] -->|Order| D["shared.settings['sampler_priority']"]
    end

    subgraph "Code Entity Space (Backend)"
        B --> E["GenerationConfig"]
        D --> F["_get_logits_processor hijack"]
        
        G["Model Raw Logits"] --> H["LogitsProcessorList"]
        F -->|Constructs| H
        
        subgraph "Processor Chain"
            H --> P1["RepetitionPenaltyLogitsProcessor"]
            P1 --> P2["DRYLogitsProcessor"]
            P2 --> P3["TemperatureLogitsWarperCustom"]
            P3 --> P4["TopPLogitsWarper"]
        end
        
        P4 --> I["Final Token Probability"]
    end
```
**Sources:** [modules/sampler_hijack.py:18-21](), [modules/sampler_hijack.py:614-777](), [modules/presets.py:49]()

---

## 4. Grammar and Constraints

The Parameters tab also handles structured generation through **GBNF (Gradio-Based Normal Form)** grammars.

### Grammar Selection
*   **File Selection:** Users can select `.gbnf` files from `user_data/grammars/`.
*   **Data Flow:** When a grammar is selected, it is passed to the backend (specifically `llama.cpp` or `Transformers` with specific processors) to constrain the model's output to valid syntax (e.g., JSON, Python, or specific character formats).

### Code-to-System Mapping
```mermaid
graph LR
    subgraph "UI Component"
        G1["shared.gradio['grammar_file']"]
    end

    subgraph "modules/ui_parameters.py"
        F1["create_ui()"] --> G1
    end

    subgraph "Inference Backend"
        L1["llama.cpp / LlamaServer"]
        T1["Transformers LogitsProcessor"]
    end

    G1 -->|Path| L1
    G1 -->|Compiled GBNF| T1
```
**Sources:** [modules/ui_parameters.py:9-24](), [modules/utils.py:1-10]() (implied by utility usage)

---

## 5. Loader Filtering
The UI includes a "Filter by loader" dropdown [modules/ui_parameters.py:24](). Since different backends (Transformers, llama.cpp, ExLlamaV3) support different subsets of samplers, this filter hides parameters that are incompatible with the currently active model loader to prevent configuration errors.

*   **Logic:** The `loaders.loaders_and_params` dictionary defines which parameters are valid for which loader [modules/ui_parameters.py:24]().
*   **Portable Mode:** If the application is running in portable mode, the filter is restricted primarily to `llama.cpp` parameters [modules/ui_parameters.py:24]().

**Sources:** [modules/ui_parameters.py:24](), [modules/presets.py:114-119]()

---

# Page: Frontend: CSS, JavaScript & Rendering

# Frontend: CSS, JavaScript & Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [css/chat_style-Dark.css](css/chat_style-Dark.css)
- [css/chat_style-TheEncrypted777.css](css/chat_style-TheEncrypted777.css)
- [css/chat_style-cai-chat-square.css](css/chat_style-cai-chat-square.css)
- [css/chat_style-cai-chat.css](css/chat_style-cai-chat.css)
- [css/chat_style-messenger.css](css/chat_style-messenger.css)
- [css/chat_style-wpp.css](css/chat_style-wpp.css)
- [css/highlightjs/github-dark.min.css](css/highlightjs/github-dark.min.css)
- [css/highlightjs/github.min.css](css/highlightjs/github.min.css)
- [css/html_instruct_style.css](css/html_instruct_style.css)
- [css/html_readable_style.css](css/html_readable_style.css)
- [css/main.css](css/main.css)
- [extensions/perplexity_colors/script.py](extensions/perplexity_colors/script.py)
- [js/dark_theme.js](js/dark_theme.js)
- [js/global_scope_js.js](js/global_scope_js.js)
- [js/highlightjs/highlightjs-copy.min.js](js/highlightjs/highlightjs-copy.min.js)
- [js/katex/auto-render.js](js/katex/auto-render.js)
- [js/main.js](js/main.js)
- [js/morphdom/morphdom-umd.min.js](js/morphdom/morphdom-umd.min.js)
- [js/save_files.js](js/save_files.js)
- [js/show_controls.js](js/show_controls.js)
- [js/switch_tabs.js](js/switch_tabs.js)
- [js/update_big_picture.js](js/update_big_picture.js)

</details>



The frontend of `text-generation-webui` is built on top of Gradio but heavily customized through a client-side layer of CSS and JavaScript. This layer manages the application layout, real-time UI state monitoring via `MutationObserver`, syntax highlighting, mathematical rendering, and interactive message features like swiping and inline editing.

## 1. Layout and Styling (CSS)

The interface utilizes a custom sidebar-based layout defined in `css/main.css`. The primary structure is managed by the `.header_bar` class, which transforms the standard Gradio tab navigation into a fixed vertical sidebar [css/main.css:140-151]().

### Key Layout Components
| Component | CSS Selector / ID | Description |
| :--- | :--- | :--- |
| **Header Bar** | `.header_bar` | The fixed vertical sidebar containing main navigation buttons (Chat, Model, etc.) [css/main.css:140-151](). |
| **Chat Parent** | `.chat-parent` | The main container for the chat interface, styled with custom scrollbars [js/main.js:147-149](). |
| **Extensions** | `#extensions` | A container for extension-specific UI elements, positioned relative to the sidebar [css/main.css:120-125](). |
| **Token Counter** | `#default-token-counter` | Absolute-positioned overlay for real-time token counts [css/main.css:305-309](). |

### Chat Styles
The application supports multiple visual themes for the chat interface (e.g., WhatsApp, Messenger, Character.AI). These are implemented as modular CSS files:
*   **Instruct Style**: A clean, modern look with centered message bodies [css/html_instruct_style.css:47-75]().
*   **WPP Style**: Mimics WhatsApp with right-aligned green user bubbles and left-aligned white bot bubbles [css/chat_style-wpp.css:32-51]().
*   **CAI Style**: Features circular profile pictures and a grid-based layout [css/chat_style-cai-chat.css:1-11]().

**Sources:** `[css/main.css:140-151]()`, `[js/main.js:147-149]()`, `[css/html_instruct_style.css:47-75]()`, `[css/chat_style-wpp.css:32-51]()`.

## 2. Client-Side Logic (JavaScript)

The core logic resides in `js/main.js`, which handles keyboard shortcuts, scroll management, and state observation.

### State Monitoring with MutationObserver
A `MutationObserver` is used to monitor the state of the chat container. It specifically watches for the `_generating` class, which is applied by the backend during inference. When this class is detected, the UI toggles the visibility of the "Stop" and "Generate" buttons and activates the typing animation (`typing-dots`) [js/main.js:182-199]().

### Keyboard Shortcuts
The frontend registers several global listeners to enhance user workflow:
*   **Escape**: Triggers the `stopButton.click()` to halt generation [js/main.js:67-74]().
*   **Ctrl + Enter**: Triggers the `Regenerate` button [js/main.js:94-97]().
*   **Alt + Enter**: Triggers the `Continue` button [js/main.js:99-103]().
*   **ArrowLeft / ArrowRight**: Navigates through message versions (swiping) [js/main.js:120-131]().

### Component Interaction Diagram
The following diagram illustrates how the frontend JavaScript interacts with Gradio-rendered DOM elements.

**Frontend Event & State Flow**
```mermaid
graph TD
    subgraph "Browser DOM"
        A["#chat-tab"] -- "MutationObserver" --> B["_generating class"]
        C["Keyboard Event"] -- "keydown" --> D["Shortcut Handler"]
        E["#stop button"]
        F["#Generate button"]
    end

    subgraph "js/main.js Logic"
        B -- "Detected" --> G["Show Stop / Hide Generate"]
        B -- "Removed" --> H["Hide Stop / Show Generate"]
        D -- "Escape" --> E
        D -- "Ctrl+Enter" --> I["#Regenerate.click()"]
    end

    subgraph "Gradio Backend"
        J["Inference Engine"] -- "Toggle Class" --> B
    end
```
**Sources:** `[js/main.js:67-74]()`, `[js/main.js:182-199]()`, `[js/main.js:94-103]()`.

## 3. Rendering: Syntax Highlighting & LaTeX

The frontend ensures that model outputs are rendered correctly using specialized libraries.

### Syntax Highlighting
The application uses `highlight.js` for code blocks. The theme is dynamically synchronized with the application's dark/light mode by updating the `href` of the `#highlight-css` element [js/main.js:6-10](). Highlighting is triggered after scrolling stops to maintain performance [js/main.js:175-178]().

### LaTeX Rendering
Mathematical expressions are rendered using `KaTeX`. The system uses an auto-render extension to find and transform delimiters (like `$...$` or `$$...$$`) into formatted math. Inline math is specifically styled with a larger font size for readability [css/main.css:131-134]().

**Sources:** `[js/main.js:6-10]()`, `[js/main.js:175-178]()`, `[css/main.css:131-134]()`.

## 4. Message Versioning & Navigation

One of the most complex frontend features is the ability to "swipe" between different versions of an assistant's response.

### Navigation Logic
When a user navigates versions (via UI arrows or keyboard), the frontend identifies the target message using `getMessageElement` and `isUserRole` helpers [js/global_scope_js.js:11-20](). Navigation commands are sent to the backend by updating hidden Gradio components like `Branch-index` and triggering their associated buttons [js/global_scope_js.js:74-96]().

### Inline Editing
The `editHere` function allows users to transform a rendered message back into a raw `<textarea>` [js/global_scope_js.js:102-117]().
1.  **Capture**: The `data-raw` attribute of the message is read to get the unformatted text [js/global_scope_js.js:120]().
2.  **Interface**: A temporary UI with "Save" and "Cancel" buttons is injected [js/global_scope_js.js:153-176]().
3.  **Submission**: Upon saving, the text is sent to the `Edit-message-text` component, and a synthetic `input` event is dispatched so Gradio registers the change [js/global_scope_js.js:23-25](), [js/global_scope_js.js:208-212]().

**Message Interaction Architecture**
```mermaid
graph LR
    subgraph "User Interface"
        U["Edit Button"] --> EH["editHere()"]
        S["Swipe Arrow"] --> NV["navigateLastAssistantMessage()"]
    end

    subgraph "js/global_scope_js.js"
        EH --> SE["startEditing()"]
        SE --> UI["createEditingInterface()"]
        UI --> SM["submitMessageEdit()"]
        SM --> DGI["dispatchGradioInput()"]
    end

    subgraph "Gradio Components"
        DGI --> EMT["#Edit-message-text"]
        EMT --> EB["#Edit-message.click()"]
    end
```
**Sources:** `[js/global_scope_js.js:11-25]()`, `[js/global_scope_js.js:74-96]()`, `[js/global_scope_js.js:102-120]()`, `[js/global_scope_js.js:208-212]()`.

## 5. File Upload and Persistence

The frontend includes specialized handlers for file operations:
*   **Paste-to-File**: The `js/save_files.js` logic (referenced in the cluster) allows users to save content directly from the UI.
*   **File Saver UI**: A custom modal defined in CSS handles the presentation of file-saving prompts, centering them over a dimmed background [css/main.css:218-242]().
*   **Profile Pictures**: PFP URLs are appended with a timestamp `Date.now()` to bypass browser caching when a character's image is updated [js/global_scope_js.js:5-7]().

**Sources:** `[css/main.css:218-242]()`, `[js/global_scope_js.js:5-7]()`.

---

# Page: HTML Generation & Markdown Rendering

# HTML Generation & Markdown Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/gallery/script.py](extensions/gallery/script.py)
- [modules/chat.py](modules/chat.py)
- [modules/html_generator.py](modules/html_generator.py)
- [modules/paths.py](modules/paths.py)
- [modules/sane_markdown_lists.py](modules/sane_markdown_lists.py)
- [modules/ui_chat.py](modules/ui_chat.py)

</details>



This page details the technical implementation of the rendering pipeline that transforms raw model output and chat history into the structured HTML displayed in the web interface. The system handles complex formatting requirements including LaTeX mathematical expressions, nested markdown, reasoning "thinking" blocks, and tool-call accordions.

## Overview of the Rendering Pipeline

The rendering process is primarily managed by `modules/html_generator.py` and invoked by the chat logic in `modules/chat.py`. The pipeline ensures that the Gradio `gr.HTML` component receives a sanitized, styled, and interactive representation of the conversation.

### Data Flow

1.  **Raw Input**: The `history` dictionary (containing `internal` and `visible` messages) and the current generation state [modules/ui_chat.py:21-22]().
2.  **HTML Wrapping**: `chat_html_wrapper` is called to select the appropriate CSS and structure the chat container [modules/html_generator.py:341-344]().
3.  **Message Processing**: Each message is passed through `convert_to_markdown`, which handles the LaTeX-protection pipeline [modules/html_generator.py:187-191]().
4.  **Reasoning Extraction**: If a model outputs reasoning (e.g., `<think>` blocks), `extract_reasoning` separates it from the main response to be rendered in a collapsible accordion [modules/html_generator.py:119-122]().
5.  **Final Output**: A single HTML string containing the full chat history and necessary CSS is returned to the Gradio frontend [modules/html_generator.py:461-465]().

### Natural Language to Code Mapping: Rendering Flow

The following diagram maps the conceptual "Chat Message" to the specific code entities responsible for its transformation.

**Diagram: Message Rendering Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Model Output"] --> B["Markdown Text"]
        B --> C["LaTeX / Math"]
        B --> D["Thinking Blocks"]
    end

    subgraph "Code Entity Space (modules/html_generator.py)"
        E["chat_html_wrapper"] --> F["convert_to_markdown"]
        F --> G["protect_latex_content"]
        G --> H["markdown.markdown()"]
        H --> I["unprotect_latex_content"]
        
        E --> J["extract_thinking_block"]
        J --> K["build_thinking_block"]
        
        E --> L["build_tool_call_block"]
    end

    A -- "input to" --> E
    B -- "processed by" --> F
    C -- "escaped by" --> G
    D -- "extracted by" --> J
```
Sources: [modules/html_generator.py:119-125](), [modules/html_generator.py:187-205](), [modules/html_generator.py:341-350]()

---

## Key Components

### 1. LaTeX Protection Pipeline
Standard Markdown parsers often corrupt LaTeX expressions (e.g., interpreting underscores as italics). The UI uses a "Protection-Conversion-Unprotection" pattern.

*   **`_LATEX_PATTERN`**: A pre-compiled regex that identifies `$$...$$`, `\[...\]`, `\(...\)`, and inline `$...$` blocks [modules/html_generator.py:19-22]().
*   **`protect_latex_content`**: Replaces sensitive characters like `*`, `_`, and `|` within LaTeX blocks with unique placeholders (e.g., `LATEXASTERISKPLACEHOLDER`) [modules/html_generator.py:200-218]().
*   **`unprotect_latex_content`**: Restores the original characters after the Markdown-to-HTML conversion is complete [modules/html_generator.py:220-226]().

### 2. Markdown Conversion
The core conversion uses the `markdown` library with specific extensions:
*   **`fenced_code`**: For code block support.
*   **`tables`**: For GFM-style tables.
*   **`SaneListExtension`**: A custom extension in `modules/sane_markdown_lists.py` that modifies list behavior to be more predictable (e.g., requiring consistent indentation for nested lists) [modules/sane_markdown_lists.py:1-18]().

### 3. Reasoning & Tool-Call UI
Special blocks are rendered as `<details>` accordions to keep the UI clean.

| Block Type | Function | Description |
| :--- | :--- | :--- |
| **Thinking** | `build_thinking_block` | Wraps `<think>` content in an accordion with an "info" SVG icon. Supports a `data-streaming` attribute for CSS animations [modules/html_generator.py:153-176](). |
| **Tool Call** | `build_tool_call_block` | Renders function calls with a "tool" SVG icon. Uses a `<code class="nohighlight">` block to prevent syntax highlighting interference [modules/html_generator.py:125-150](). |

Sources: [modules/html_generator.py:125-176](), [modules/sane_markdown_lists.py:42-62]()

---

## Chat Styles & CSS Management

The UI supports multiple chat "styles" (e.g., `cai-chat`, `haru`, `discord`). These are managed by loading CSS files from the `css/` directory.

### CSS Minification & Inheritance
*   **`minify_css`**: A utility that strips comments, whitespace, and newlines from CSS strings to reduce the payload size sent to the browser [modules/html_generator.py:28-47]().
*   **Style Inheritance**: Chat styles can inherit from others by referencing them in the first line of their CSS file (e.g., `chat_style-classic.css`). The generator parses this and prepends the parent CSS [modules/html_generator.py:61-69]().

**Diagram: CSS Loading Logic**
```mermaid
graph LR
    subgraph "Filesystem"
        CSS1["css/chat_style-default.css"]
        CSS2["css/chat_style-custom.css"]
    end

    subgraph "modules/html_generator.py"
        LOAD["get_available_chat_styles"] --> PARSE["Regex Search for Parent"]
        PARSE --> MIN["minify_css"]
        MIN --> STORE["chat_styles dict"]
    end

    CSS1 --> LOAD
    CSS2 --> LOAD
    STORE --> WRAP["chat_html_wrapper"]
```
Sources: [modules/html_generator.py:28-75](), [modules/html_generator.py:341-355]()

---

## Technical Function Reference

### `chat_html_wrapper(history, name1, name2, mode, style, character)`
The main entry point for generating the chat HTML.
*   **Logic**:
    1.  Determines the correct CSS based on the `mode` (chat, instruct, or regular) [modules/html_generator.py:347-355]().
    2.  Iterates through `history['visible']` [modules/html_generator.py:382]().
    3.  Calls `convert_to_markdown` for each message [modules/html_generator.py:408]().
    4.  Injects profile pictures using `make_thumbnail` and `image_cache` [modules/html_generator.py:393-398]().

### `convert_to_markdown(string, is_chat=True)`
Transforms a string into HTML while preserving LaTeX and handling blockquotes.
*   **Logic**:
    1.  Replaces literal quotes with `<q>` tags via `replace_quotes` [modules/html_generator.py:85-112]().
    2.  Applies the LaTeX protection pipeline [modules/html_generator.py:187-218]().
    3.  Converts to HTML using `markdown.markdown()` [modules/html_generator.py:230]().

### `make_thumbnail(image)`
Ensures profile pictures are appropriately sized for the chat bubbles.
*   **Logic**: Uses `ImageOps.fit` to create a 100x100 square thumbnail and caches the path to avoid redundant processing [modules/html_generator.py:255-275]().

Sources: [modules/html_generator.py:85-112](), [modules/html_generator.py:255-275](), [modules/html_generator.py:341-410]()

---

# Page: Inference Backends

# Inference Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/LoRA.py](modules/LoRA.py)
- [modules/callbacks.py](modules/callbacks.py)
- [modules/llama_cpp_server.py](modules/llama_cpp_server.py)
- [modules/loaders.py](modules/loaders.py)
- [modules/logits.py](modules/logits.py)
- [modules/models.py](modules/models.py)
- [modules/models_settings.py](modules/models_settings.py)
- [modules/text_generation.py](modules/text_generation.py)
- [modules/ui.py](modules/ui.py)
- [modules/ui_model_menu.py](modules/ui_model_menu.py)

</details>



The text-generation-webui supports a diverse range of inference backends to accommodate various model formats (GGUF, Safetensors, EXL2) and hardware configurations (NVIDIA, AMD, Apple Silicon, CPU). These backends are abstracted through a unified loading interface that maps specific model architectures to their optimal execution engine.

The selection of a backend is determined by the `loader` parameter, which can be manually specified in the UI or automatically inferred from the model's file structure and metadata [modules/models.py:36-44]().

### Backend Selection and Lifecycle

The `load_model` function in `modules/models.py` serves as the central dispatcher [modules/models.py:22-34](). It maps loader names to specific loader functions:

| Loader Name | Implementation Function | Model Format Support |
| :--- | :--- | :--- |
| `llama.cpp` | `llama_cpp_server_loader` | GGUF |
| `Transformers` | `transformers_loader` | HF Safetensors / PyTorch |
| `ExLlamav3` | `ExLlamav3_loader` | EXL2 / GPTQ |
| `ExLlamav3_HF` | `ExLlamav3_HF_loader` | EXL2 (with HF-like interface) |
| `TensorRT-LLM` | `TensorRT_LLM_loader` | Compiled TensorRT Engines |

Models can be unloaded to free VRAM via `unload_model`, which handles specific cleanup logic for each backend, such as stopping the `LlamaServer` subprocess or clearing the Torch cache [modules/models.py:134-156]().

**Sources:** [modules/models.py:22-80](), [modules/models.py:134-162]()

### Model Loading Architecture

The following diagram illustrates how the `load_model` function interacts with different backend entities and the global `shared` state.

**Model Dispatcher Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserChoice["User selects Model & Loader in UI"]
    end

    subgraph "Code Entity Space"
        UI["modules/ui_model_menu.py"]
        Dispatcher["modules/models.py: load_model()"]
        Shared["modules/shared.py: model, tokenizer"]
        
        LCpp["modules/llama_cpp_server.py: LlamaServer"]
        Trans["modules/transformers_loader.py: load_model_HF()"]
        ExL["modules/exllamav3.py: Exllamav3Model"]
        TRT["modules/tensorrt_llm.py: TensorRTLLMModel"]
    end

    UserChoice --> UI
    UI --> Dispatcher
    Dispatcher --> LCpp
    Dispatcher --> Trans
    Dispatcher --> ExL
    Dispatcher --> TRT
    
    LCpp --> Shared
    Trans --> Shared
    ExL --> Shared
    TRT --> Shared
```
**Sources:** [modules/models.py:22-34](), [modules/ui_model_menu.py:33-39](), [modules/shared.py:1-20]()

---

## Supported Backends

### [Transformers Backend](#4.1)
The default backend for loading standard HuggingFace models. It supports various precision modes (FP16, BF16) and integration with `bitsandbytes` for 8-bit and 4-bit quantization [modules/loaders.py:40-53](). It is the only backend that supports applying LoRA adapters via the PEFT library [modules/LoRA.py:7-20]().

For details, see [Transformers Backend](#4.1).

### [llama.cpp Backend (LlamaServer)](#4.2)
Used for GGUF models. Unlike other backends that run within the main Python process, this backend launches a separate `LlamaServer` subprocess [modules/llama_cpp_server.py:28-44](). It communicates with the web UI via a local HTTP API to perform tokenization, detokenization, and completion [modules/llama_cpp_server.py:46-68]().

For details, see [llama.cpp Backend (LlamaServer)](#4.2).

### [ExLlamaV3 Backend](#4.3)
A high-performance backend optimized for NVIDIA GPUs, specifically designed for EXL2 and GPTQ formats. It offers two loaders: `ExLlamav3` for raw performance and `ExLlamav3_HF` which provides a HuggingFace-compatible wrapper [modules/models.py:111-122](). It supports advanced features like 4-bit KV cache and speculative decoding [modules/loaders.py:63-72]().

For details, see [ExLlamaV3 Backend](#4.3).

### [LoRA Adapters](#4.4)
LoRA (Low-Rank Adaptation) allows for modifying model behavior without full fine-tuning. The system supports loading multiple LoRAs and merging them on-the-fly for Transformers-based models [modules/LoRA.py:74-81](). Note that loading or removing LoRAs typically triggers a model reload or "dirty" state [modules/LoRA.py:44-47]().

For details, see [LoRA Adapters](#4.4).

---

## Text Generation Routing

When a generation request is made via `generate_reply`, the system routes the request to either `generate_reply_HF` or `generate_reply_custom` based on the active model's class [modules/text_generation.py:47-60]().

**Generation Pipeline Routing**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Prompt["User Prompt Input"]
    end

    subgraph "Code Entity Space"
        GenReply["modules/text_generation.py: generate_reply()"]
        CheckModel["modules/utils.py: check_model_loaded()"]
        
        HF_Path["modules/text_generation.py: generate_reply_HF()"]
        Custom_Path["modules/text_generation.py: generate_reply_custom()"]
        
        LlamaSrv["LlamaServer (llama.cpp)"]
        Exl3["Exllamav3Model"]
        TRT["TensorRTLLMModel"]
    end

    Prompt --> GenReply
    GenReply --> CheckModel
    GenReply -- "Is Transformers/AutoModel" --> HF_Path
    GenReply -- "Is LlamaServer/ExLlama/TRT" --> Custom_Path
    
    Custom_Path --> LlamaSrv
    Custom_Path --> Exl3
    Custom_Path --> TRT
```
**Sources:** [modules/text_generation.py:19-60](), [modules/utils.py:16-17]()

### Logits and Sampling
Different backends have varying levels of support for custom samplers. While the Transformers backend uses a `sampler_hijack` mechanism to inject custom logic into the HuggingFace generation loop [modules/models.py:46-48](), the `LlamaServer` backend implements its own sampling logic within the subprocess, configured via a JSON payload [modules/llama_cpp_server.py:70-98]().

**Sources:** [modules/models.py:46-49](), [modules/llama_cpp_server.py:70-152](), [modules/logits.py:33-61]()

---

# Page: Transformers Backend

# Transformers Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/08 - Additional Tips.md](docs/08 - Additional Tips.md)
- [modules/LoRA.py](modules/LoRA.py)
- [modules/callbacks.py](modules/callbacks.py)
- [modules/logits.py](modules/logits.py)
- [modules/models.py](modules/models.py)
- [modules/text_generation.py](modules/text_generation.py)
- [modules/torch_utils.py](modules/torch_utils.py)
- [modules/transformers_loader.py](modules/transformers_loader.py)

</details>



The Transformers backend is the primary model loader for the `text-generation-webui`, leveraging the Hugging Face `transformers` library to support a vast array of Large Language Models (LLMs). It provides a flexible interface for loading models in various precisions, applying quantization techniques like `bitsandbytes` (8-bit/4-bit) and `torchao`, and managing hardware distribution via `accelerate` device mapping.

## Model Loading Pipeline

The entry point for loading a model via this backend is the `transformers_loader` function in `modules/models.py`, which invokes `load_model_HF` [modules/models.py:106-108](). The loader dynamically configures the model based on user-provided arguments and model metadata.

### Configuration and Initialization
1.  **Metadata Retrieval**: The loader first fetches model-specific metadata to determine the appropriate loader class [modules/models.py:36-41]().
2.  **Loader Selection**: If the model is an encoder-decoder architecture, it uses `AutoModelForSeq2SeqLM`; otherwise, it defaults to `AutoModelForCausalLM` [modules/transformers_loader.py:136-140]().
3.  **Dtype Logic**: The backend automatically detects the `torch_dtype` from the model's `config.json`. If the `--bf16` flag is set, it forces `torch.bfloat16`. If the config specifies `float16` or `bfloat16`, it respects that; otherwise, it defaults to `float16` to save VRAM [modules/transformers_loader.py:124-131]().

### Hardware and Device Mapping
The backend uses the `accelerate` library's `device_map='auto'` to distribute model layers across available GPUs, CPU, and disk [modules/transformers_loader.py:153](). 
- **Multi-GPU Sharding**: Users can specify `gpu_split` to define how many GiB should be allocated per GPU [modules/transformers_loader.py:191-192]().
- **Offloading**: If VRAM is insufficient, the backend supports offloading to CPU memory or disk [modules/transformers_loader.py:143-149]().

### Data Flow: Loading a Transformers Model
The following diagram illustrates the transition from user configuration to the initialized `transformers` objects.

**Model Initialization Flow**
```mermaid
graph TD
    subgraph "Natural Language / User Space"
        A["Model Name (e.g., 'Llama-3')"]
        B["CMD Flags (e.g., --load-in-4bit)"]
    end

    subgraph "Code Entity Space: modules/transformers_loader.py"
        C["load_model_HF(model_name)"]
        D["AutoConfig.from_pretrained()"]
        E["BitsAndBytesConfig"]
        F["AutoModelForCausalLM.from_pretrained()"]
        G["load_tokenizer()"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    C --> G
    F --> H["shared.model"]
    G --> I["shared.tokenizer"]
```
Sources: [modules/models.py:106-108](), [modules/transformers_loader.py:105-165](), [modules/transformers_loader.py:85-102]()

---

## Quantization Backends

The Transformers backend integrates several third-party quantization libraries to reduce the memory footprint of models.

### BitsAndBytes (8-bit and 4-bit)
The UI supports `bitsandbytes` quantization through the `BitsAndBytesConfig` class [modules/transformers_loader.py:15-18]().
- **8-bit**: Enabled via `--load-in-8bit`. It uses LLM.int8() quantization.
- **4-bit**: Enabled via `--load-in-4bit`. It supports advanced features like Double Quantization (`--use_double_quant`) and different compute types (FP16, BF16) [modules/transformers_loader.py:181-188]().

### Torchao
Integration with `torchao` allows for newer quantization methods like `int8wo` (weight-only) or `int4wo`, though these often require specific hardware support for speedups.

---

## Text Generation and Callbacks

Generation is handled by the `generate_reply_HF` function, which wraps the standard `model.generate()` call with custom callbacks for streaming and interruption.

### Streaming with Iteratorize
Because `model.generate()` is typically a blocking call, the UI uses the `Iteratorize` class to run generation in a separate thread [modules/callbacks.py:12-49](). This allows the main thread to yield partial tokens to the UI as they are produced.

### Stopping and Streaming Criteria
The backend utilizes the `transformers.StoppingCriteria` API to manage generation lifecycle:
1.  **Stream Class**: Captures new tokens via a `callback_func` and sends them to the UI queue [modules/transformers_loader.py:35-43]().
2.  **StopEverything Class**: Monitors the global `shared.stop_everything` flag. If a user clicks "Stop" in the UI, this criteria returns `True`, causing the `transformers` loop to exit immediately [modules/transformers_loader.py:27-32]().

**Generation Pipeline Diagram**
```mermaid
sequenceDiagram
    participant UI as "Gradio UI / API"
    participant TG as "modules/text_generation.py"
    participant IT as "modules/callbacks.py (Iteratorize)"
    participant TR as "transformers (model.generate)"
    participant SC as "modules/transformers_loader.py (Stream)"

    UI->>TG: generate_reply(prompt, state)
    TG->>IT: Initialize with _callback
    IT->>TR: Start model.generate(stopping_criteria=[Stream, ...])
    loop Every Token
        TR->>SC: __call__(input_ids)
        SC->>IT: _callback(token)
        IT->>UI: Yield token string
    end
    TR->>IT: Complete
    IT->>UI: Sentinel (End of Stream)
```
Sources: [modules/text_generation.py:19-46](), [modules/callbacks.py:12-58](), [modules/transformers_loader.py:27-43]()

---

## Logits Processing

The backend allows for sophisticated manipulation of token probabilities through `LogitsProcessor` subclasses:
- **LogitsBiasProcessor**: Applies a user-defined bias to specific token IDs, allowing users to "ban" or "force" certain words [modules/transformers_loader.py:46-62]().
- **LogprobProcessor**: Extracts the log-probabilities of the top-N alternative tokens for every generated step, which is used for the "Logprobs" UI display [modules/transformers_loader.py:64-82]().

### Sampling Hijack
For non-standard samplers (like DRY or XTC), the UI performs a "sampler hijack." It replaces the default `_get_logits_processor` in the `transformers` library with a custom version that injects the UI's sampler suite into the generation pipeline [modules/models.py:46-48]().

---

## LoRA Support

The Transformers backend supports loading Low-Rank Adaptation (LoRA) adapters using the `peft` library [modules/LoRA.py:20]().
- **Loading**: Adapters are loaded via `PeftModel.from_pretrained` [modules/LoRA.py:57]().
- **Multi-LoRA**: Multiple adapters can be loaded simultaneously. If they share the same rank, they are merged into a single `__merged` adapter using `add_weighted_adapter` [modules/LoRA.py:74-81]().
- **Hot-swapping**: If a user removes a LoRA, the model is "unloaded" back to its base state to ensure no residual weights remain [modules/LoRA.py:45-46]().

Sources: [modules/LoRA.py:7-81](), [modules/models.py:147-148]()

---

# Page: llama.cpp Backend (LlamaServer)

# llama.cpp Backend (LlamaServer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/LoRA.py](modules/LoRA.py)
- [modules/callbacks.py](modules/callbacks.py)
- [modules/llama_cpp_server.py](modules/llama_cpp_server.py)
- [modules/loaders.py](modules/loaders.py)
- [modules/logits.py](modules/logits.py)
- [modules/models.py](modules/models.py)
- [modules/models_settings.py](modules/models_settings.py)
- [modules/text_generation.py](modules/text_generation.py)
- [modules/ui.py](modules/ui.py)
- [modules/ui_model_menu.py](modules/ui_model_menu.py)

</details>



The llama.cpp backend in text-generation-webui is implemented via the `LlamaServer` class, which acts as a subprocess wrapper around the `llama-server` (formerly `server`) binary from the llama.cpp project. This architecture allows the web UI to leverage the high-performance C++ inference engine while maintaining a clean separation of processes.

## Overview and Lifecycle

The `LlamaServer` is initialized when the user selects "llama.cpp" as the model loader. Unlike other backends that load models into the Python process memory, `LlamaServer` launches an external process and communicates with it via a local HTTP API.

### Key Lifecycle Events
1.  **Port Discovery**: The class automatically finds an available TCP port on the local machine to host the llama.cpp server [modules/llama_cpp_server.py:35]().
2.  **Command-Line Construction**: It builds a complex command-line string based on the user's settings (GPU layers, context size, threads, etc.) [modules/llama_cpp_server.py:255-388]().
3.  **Subprocess Management**: The server is launched using `subprocess.Popen`. The Python side monitors the server's `stderr` to track loading progress and errors [modules/llama_cpp_server.py:391-423]().
4.  **Shutdown**: When the model is unloaded, the Python wrapper sends a termination signal to the subprocess [modules/models.py:143-144]().

### Data Flow: Request to Subprocess
The following diagram illustrates how a generation request moves from the Web UI through the `LlamaServer` wrapper to the underlying binary.

**LlamaServer Request Flow**
```mermaid
graph TD
    subgraph "Python Space (text-generation-webui)"
        A["generate_reply()"] --> B["LlamaServer.generate_with_streaming()"]
        B --> C["LlamaServer.prepare_payload()"]
        C --> D["requests.Session.post('/completion')"]
    end

    subgraph "Subprocess Space (llama-server)"
        D -- "HTTP POST" --> E["HTTP API Endpoint"]
        E --> F["llama.cpp Inference Engine"]
        F -- "SSE Stream" --> G["Chunked Response"]
    end

    G -- "JSON Fragments" --> H["LlamaServer.generate_with_streaming() Parser"]
    H --> I["Yield Text to UI"]
```
Sources: [modules/text_generation.py:19-27](), [modules/llama_cpp_server.py:175-180](), [modules/llama_cpp_server.py:70-71]().

## Implementation Details

### Command-Line Construction
The `_start_server` method translates Web UI arguments into llama.cpp flags. Notable mappings include:
*   `gpu_layers` maps to `--n-gpu-layers` [modules/llama_cpp_server.py:269]().
*   `ctx_size` maps to `--ctx-size` [modules/llama_cpp_server.py:273]().
*   `cache_type` (K/V quantization) maps to `--cache-type-k` and `--cache-type-v` [modules/llama_cpp_server.py:301-304]().
*   `tensor_split` maps to `--tensor-split` for multi-GPU setups [modules/llama_cpp_server.py:306-308]().

### The ik_llama_cpp Patch
The backend supports a specialized variant called `ik_llama_cpp`. When the `ik` flag is enabled, the system attempts to use a modified version of the llama.cpp binary that includes custom samplers or optimizations not present in the upstream master branch [modules/ui_model_menu.py:54-55]().

### KV Cache Rotation (Hadamard/StreamingLLM)
The backend supports `streaming_llm` via the `--streaming-llm` flag. This activates a KV cache rotation mechanism that allows the model to handle contexts longer than its defined window by keeping "sink tokens" (initial tokens) and a sliding window of recent tokens, preventing the performance collapse usually seen when rotating a standard cache [modules/loaders.py:17](), [modules/llama_cpp_server.py:317-318]().

## The /completion HTTP API
Communication with the subprocess occurs over three primary endpoints:

| Endpoint | Purpose | Implementation |
| :--- | :--- | :--- |
| `/completion` | Main text generation (supports streaming via SSE) | [modules/llama_cpp_server.py:176-177]() |
| `/tokenize` | Converts text to token IDs | [modules/llama_cpp_server.py:50-51]() |
| `/detokenize` | Converts token IDs back to text | [modules/llama_cpp_server.py:61-62]() |
| `/props` | Retrieves model properties (context length, etc.) | [modules/llama_cpp_server.py:426-427]() |

### Progress Parsing
While the server is starting, `LlamaServer` reads the `stderr` stream in a loop. It looks for specific patterns to determine if the server is ready or if it has failed (e.g., "HTTP server listening"). This ensures the UI doesn't attempt to send requests before the model is fully resident in VRAM [modules/llama_cpp_server.py:403-420]().

## Code Entity Map
The following diagram maps the logical components of the llama.cpp backend to their specific classes and functions within the codebase.

**Backend Entity Mapping**
```mermaid
classDiagram
    class LlamaServer {
        +__init__(model_path)
        +encode(text)
        +decode(tokens)
        +generate_with_streaming(prompt, state)
        -_start_server()
        -_find_available_port()
        -prepare_payload(state)
    }

    class ModelLoading {
        +llama_cpp_server_loader(model_name)
        +unload_model()
    }

    class TextGen {
        +generate_reply_custom()
        +encode()
        +decode()
    }

    ModelLoading --> LlamaServer : "Instantiates"
    TextGen --> LlamaServer : "Calls generate/encode"
    LlamaServer --> subprocess_Popen : "Spawns llama-server"
```
Sources: [modules/llama_cpp_server.py:28-29](), [modules/models.py:83-84](), [modules/text_generation.py:56-57]().

## Sampling and Parameters
The `prepare_payload` method is responsible for mapping the Web UI's universal sampler settings into the specific JSON format expected by the llama.cpp server.

*   **Sampler Priority**: llama.cpp allows defining the order of samplers (e.g., `top_k`, `tfs`, `typ_p`, `top_p`, `min_p`, `temperature`). The wrapper parses the `sampler_priority` string and converts it into the `samplers` list in the API payload [modules/llama_cpp_server.py:109-135]().
*   **DRY Sampling**: The "Don't Repeat Yourself" (DRY) sampler parameters are specifically formatted, including the `dry_sequence_breakers` which are parsed from a string into a JSON list [modules/llama_cpp_server.py:101-106]().
*   **Logit Bias**: Custom token bans and logit biases are converted into the `[[token_id, bias], ...]` format required by the backend [modules/llama_cpp_server.py:137-146]().

Sources: [modules/llama_cpp_server.py:70-152](), [modules/loaders.py:209-246]().

---

# Page: ExLlamaV3 Backend

# ExLlamaV3 Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/api/completions.py](modules/api/completions.py)
- [modules/exllamav3.py](modules/exllamav3.py)
- [modules/exllamav3_hf.py](modules/exllamav3_hf.py)

</details>



The ExLlamaV3 backend provides a high-performance inference implementation for specialized GPTQ and EXL2 quantized models. It is built upon the `exllamav3` library and supports advanced features such as tensor parallelism, flash attention, multimodal vision embeddings, and speculative decoding. In `text-generation-webui`, this backend is implemented through two primary classes: `Exllamav3Model` (a native wrapper for the ExLlamaV3 generator) and `Exllamav3HF` (a Hugging Face-compatible wrapper).

## Architecture and Model Loading

The loading process begins by initializing a `Config` object from the model directory and then instantiating the `Model` [modules/exllamav3.py:139-140](). A critical step in the initialization is the configuration of the KV cache, which supports both 16-bit and quantized formats to optimize VRAM usage.

### KV Cache Quantization
The backend allows for granular control over KV cache precision via the `cache_type` parameter [modules/exllamav3.py:150-170]().
*   **FP16**: Uses `CacheLayer_fp16` for maximum precision [modules/exllamav3.py:153]().
*   **Quantized (Q2-Q8)**: Uses `CacheLayer_quant` [modules/exllamav3.py:155](). Users can specify different bit-widths for Keys and Values (e.g., `q4_q8`) or a unified bit-width (e.g., `q4`) [modules/exllamav3.py:158-163]().

### Tensor Parallelism and GPU Splitting
ExLlamaV3 supports sharding models across multiple GPUs. If `enable_tp` is set, the backend utilizes tensor parallelism with a specified backend (e.g., NCCL) [modules/exllamav3.py:184-186](). Alternatively, simple `gpu_split` allows for distribution of layers across devices [modules/exllamav3.py:179-181]().

### Component Loading Order
To ensure proper VRAM allocation, components are loaded in a specific sequence:
1.  **Vision Model**: Loaded first if a `vision_config` is detected [modules/exllamav3.py:193-197]().
2.  **Draft Model**: Loaded second for speculative decoding [modules/exllamav3.py:204-208]().
3.  **Main Model**: Loaded last, allowing the auto-split logic to account for the memory already occupied by vision and draft components [modules/exllamav3.py:214]().

## Concurrent Generation

The `ConcurrentGenerator` class enables asynchronous execution of inference jobs by wrapping the synchronous ExLlamaV3 `iterate()` loop [modules/exllamav3.py:62-70]().

### Threading Model
*   **_iterate_loop**: A dedicated background thread that continuously calls `self.generator.iterate()` as long as jobs are present in the queue [modules/exllamav3.py:72-80]().
*   **Job Queues**: Each generation request is submitted as a `Job` and assigned a unique `queue.Queue` [modules/exllamav3.py:99-105]().
*   **Result Dispatching**: As the generator produces tokens, the loop identifies the associated job and pushes the result to the corresponding queue [modules/exllamav3.py:89-93]().

### Logic Flow: Request to Token
```mermaid
graph TD
    subgraph "Request Handling"
        A["generate_reply()"] --> B["ConcurrentGenerator.submit(job)"]
        B --> C["job_queues[job] = Queue"]
    end

    subgraph "Inference Loop (Background Thread)"
        D["_iterate_loop()"] -- "wait for jobs" --> E["generator.iterate()"]
        E --> F["results = List[Dict]"]
        F --> G{"For result in results"}
        G --> H["Identify result['job']"]
        H --> I["job_queues[job].put(result)"]
    end

    subgraph "Consumer"
        C -.-> J["Queue.get()"]
        I -.-> J
        J --> K["Yield Token to UI/API"]
    end
```
Sources: [modules/exllamav3.py:62-118]()

## Speculative Decoding

ExLlamaV3 implements speculative decoding to accelerate inference by using a smaller "draft" model to predict multiple tokens, which are then verified in parallel by the larger "target" model.

*   **Draft Loading**: The draft model is initialized using the same configuration logic as the main model but is flagged as a "draft" component [modules/exllamav3.py:207]().
*   **Verification**: The `Generator` handles the internal logic of draft prediction and target verification.
*   **Integration**: In `text-generation-webui`, this is enabled by providing the `draft_model` to the `Generator` during instantiation [modules/exllamav3.py:226]().

## ExLlamaV3 HF Wrapper

The `Exllamav3HF` class provides a `PreTrainedModel` interface, allowing ExLlamaV3 models to be used with standard Hugging Face tools and the internal `generate_reply` pipeline that expects HF-like objects [modules/exllamav3_hf.py:26]().

### Cache Management
Unlike the native generator, `Exllamav3HF` must manually manage the KV cache state across forward passes:
*   **past_seq**: Stores the sequence of tokens currently held in the cache [modules/exllamav3_hf.py:86]().
*   **Prefix Matching**: On each call, the wrapper compares the new `input_ids` with `past_seq` to find the longest common prefix [modules/exllamav3_hf.py:141-146]().
*   **Cache Reuse**: It only processes the new tokens (the suffix) using `self.ex_model.prefill()`, significantly reducing latency for multi-turn conversations [modules/exllamav3_hf.py:153-169]().

### Logits and Prompt Processing
The wrapper is capable of returning logits for the entire prompt, which is required for features like OpenAI-compatible logprobs [modules/api/completions.py:98-107](). It uses the `labels` parameter as a signal to compute logits for all positions rather than just the final token [modules/api/completions.py:103-106]().

## Multimodal Support

ExLlamaV3 supports vision-language models (like Llama-3.2-Vision) through native embedding injection.

*   **MMTokenAllocator**: A global allocator is reset during model loading to prevent token ID corruption between sessions [modules/exllamav3.py:133-137]().
*   **Vision Component**: The `vision_model` processes image attachments into embeddings [modules/exllamav3.py:196-197]().
*   **Embedding Injection**: For each generation job, images are converted to PIL format, processed by the vision model, and the resulting embeddings are mapped to specific token ranges in the prompt [modules/exllamav3.py:262-286]().

### Multimodal Data Flow
```mermaid
graph LR
    subgraph "Input Processing"
        A["Image Attachments"] --> B["convert_image_attachments_to_pil"]
        B --> C["vision_model.get_embeddings"]
    end

    subgraph "Prompt Construction"
        D["Text Prompt"] --> E["tokenizer.encode"]
        C --> F["MM Embedding Map"]
        E --> F
    end

    subgraph "Inference"
        F --> G["exllamav3.Job"]
        G --> H["ConcurrentGenerator"]
    end
```
Sources: [modules/exllamav3.py:191-201](), [modules/exllamav3.py:262-286]()

## Summary of Key Classes

| Class | Role | File |
| :--- | :--- | :--- |
| `Exllamav3Model` | Primary loader and interface for the native ExLlamaV3 backend. | [modules/exllamav3.py:120]() |
| `Exllamav3HF` | Hugging Face-compatible wrapper for Transformers integration. | [modules/exllamav3_hf.py:26]() |
| `ConcurrentGenerator` | Threaded manager for handling asynchronous token generation. | [modules/exllamav3.py:62]() |
| `LogitBiasFilter` | Applies additive logit masks during the sampling process. | [modules/exllamav3.py:39]() |

Sources: [modules/exllamav3.py](), [modules/exllamav3_hf.py](), [modules/api/completions.py]()

---

# Page: LoRA Adapters

# LoRA Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/05 - Training Tab.md](docs/05 - Training Tab.md)
- [modules/LoRA.py](modules/LoRA.py)
- [modules/callbacks.py](modules/callbacks.py)
- [modules/evaluate.py](modules/evaluate.py)
- [modules/logits.py](modules/logits.py)
- [modules/models.py](modules/models.py)
- [modules/text_generation.py](modules/text_generation.py)
- [modules/training.py](modules/training.py)
- [user_data/training/datasets/example_messages.json](user_data/training/datasets/example_messages.json)
- [user_data/training/datasets/example_sharegpt.json](user_data/training/datasets/example_sharegpt.json)
- [user_data/training/datasets/example_text.json](user_data/training/datasets/example_text.json)
- [user_data/training/datasets/put-trainer-datasets-here.txt](user_data/training/datasets/put-trainer-datasets-here.txt)

</details>



This page describes the implementation and management of Low-Rank Adaptation (LoRA) adapters within the `text-generation-webui` framework. It focuses on the application of PEFT-based adapters to Transformers models, the logic for merging multiple adapters, and the state management required for hot-swapping and training.

## Overview

The LoRA implementation primarily targets the **Transformers** backend using the Hugging Face `peft` library [modules/LoRA.py:20](). While other backends like `llama.cpp` or `ExLlamaV3` support LoRAs natively through their own internal mechanisms, the web UI's dedicated LoRA management logic is centered on `PeftModel` integration for `AutoModelForCausalLM` instances [modules/LoRA.py:57]().

### Key Capabilities
*   **Dynamic Loading**: Adding or removing adapters without restarting the server.
*   **Adapter Merging**: Combining multiple LoRAs into a single weighted adapter (`__merged`) [modules/LoRA.py:79]().
*   **Training Integration**: Tracking "dirty" model states during fine-tuning to ensure consistency [modules/models.py:148]().

---

## Data Flow: Loading and Applying LoRAs

The entry point for applying adapters is `add_lora_to_model`, which dispatches to `add_lora_transformers` [modules/LoRA.py:7-8](). The system compares the requested `lora_names` against the currently loaded `shared.lora_names` to determine if adapters need to be added or if the model must be reset.

### LoRA Application Logic
1.  **Diff Check**: The system calculates `added_set` and `removed_set` [modules/LoRA.py:25-26]().
2.  **Incremental Addition**: If only new LoRAs are being added and no merged adapter exists, it calls `shared.model.load_adapter()` for each new entry [modules/LoRA.py:36]().
3.  **Hard Reset**: If any LoRA is removed, the system calls `shared.model.unload()` to revert to the base model before reapplying the remaining requested adapters [modules/LoRA.py:46]().
4.  **Weight Application**: For Transformers, it uses `PeftModel.from_pretrained` for the first adapter and `load_adapter` for subsequent ones [modules/LoRA.py:57-59]().

### Code Entity Map: Adapter Application
The following diagram maps the logical process of applying adapters to the specific functions and global states in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Load LoRA_A and LoRA_B'"]
    end

    subgraph "Code Entity Space (modules/LoRA.py)"
        Entry["add_lora_to_model(lora_names)"]
        Logic["add_lora_transformers(lora_names)"]
        PathHelper["get_lora_path(lora_name)"]
        Merge["merge_loras()"]
    end

    subgraph "Global State (modules/shared.py)"
        S_Model["shared.model"]
        S_Loras["shared.lora_names"]
    end

    UserRequest --> Entry
    Entry --> Logic
    Logic --> PathHelper
    Logic --> S_Model
    Logic --> Merge
    Merge --> S_Model
    Logic -- "Update list" --> S_Loras
```
**Sources:** [modules/LoRA.py:7-42](), [modules/shared.py]()

---

## Merging and Weighted Adapters

When multiple LoRAs are loaded simultaneously, the UI attempts to merge them into a single active adapter named `__merged` [modules/LoRA.py:79-80]().

### Merge Limitations
*   **Rank Consistency**: All adapters must have the same LoRA Rank ($r$). If ranks differ, the system logs a warning and only the first adapter remains active [modules/LoRA.py:75-77]().
*   **Weighting**: Currently, the system applies a uniform weight of `1` to all adapters during the call to `add_weighted_adapter` [modules/LoRA.py:79]().

**Sources:** [modules/LoRA.py:74-81]()

---

## The Model-Dirty Reload Pattern

Training a LoRA modifies the underlying model state in memory. To prevent interference between training sessions or between training and inference, the UI implements a "dirty" flag.

### shared.model_dirty_from_training
This boolean flag is set to `True` when a training operation begins [modules/models.py:148](). 
*   **Inference Check**: Before generation, the system checks if the model is loaded and if it is "dirty" [modules/text_generation.py:51]().
*   **Reload Requirement**: If the model is dirty, it must be reloaded via `reload_model()` to clear the training gradients and internal PEFT state [modules/models.py:158-160]().
*   **Unload Behavior**: Calling `unload_model()` resets `shared.model_dirty_from_training` to `False` [modules/models.py:148]().

### Training Lifecycle Diagram
This diagram shows how the training module interacts with the model loading system to manage the dirty state.

```mermaid
sequenceDiagram
    participant UI as modules/training.py
    participant MOD as modules/models.py
    participant PEFT as peft library

    UI->>MOD: reload_model()
    Note over MOD: Clears shared.model_dirty_from_training
    MOD->>MOD: load_model(shared.model_name)
    UI->>PEFT: Start LoRA Training
    Note over UI: Training modifies model weights/buffers
    UI->>MOD: Set shared.model_dirty_from_training = True
    
    rect rgb(240, 240, 240)
    Note right of UI: User attempts inference
    UI->>MOD: check_model_loaded()
    MOD-->>UI: Warning: Model is dirty, please reload.
    end
```
**Sources:** [modules/models.py:134-160](), [modules/training.py:27-29](), [modules/text_generation.py:19-60]()

---

## Technical Limitations and Hot-Swapping

While the UI supports "hot-swapping" adapters for Transformers models, several technical constraints apply:

| Feature | Support Detail |
| :--- | :--- |
| **Backend Support** | Hot-swapping is primarily implemented for the `Transformers` loader [modules/LoRA.py:19](). |
| **Quantization** | Applying LoRAs to 4-bit or 8-bit models (via `bitsandbytes`) is supported, but requires specific `device_map` handling during `PeftModel` initialization [modules/LoRA.py:51-54](). |
| **Memory Cleanup** | Removing a LoRA triggers a `shared.model.unload()`, followed by `clear_torch_cache()` to reclaim VRAM [modules/models.py:151-152](). |
| **Sequence-to-Sequence** | The system tracks `shared.is_seq2seq` during model load, which affects how adapters are applied to models like T5 or Flan [modules/models.py:26](). |

### Key Functions Reference

| Function | File | Description |
| :--- | :--- | :--- |
| `add_lora_to_model` | [modules/LoRA.py:7]() | Main entry point for updating the model's active adapters. |
| `merge_loras` | [modules/LoRA.py:74]() | Combines multiple adapters into a single weighted adapter using PEFT's `add_weighted_adapter`. |
| `get_lora_path` | [modules/LoRA.py:11]() | Resolves the filesystem path for a LoRA, looking in `shared.args.lora_dir`. |
| `unload_model` | [modules/models.py:134]() | Clears the model, tokenizer, and active LoRA list from global state. |

**Sources:** [modules/LoRA.py](), [modules/models.py]()

---

# Page: OpenAI-Compatible API

# OpenAI-Compatible API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/12 - OpenAI API.md](docs/12 - OpenAI API.md)
- [modules/api/completions.py](modules/api/completions.py)
- [modules/api/models.py](modules/api/models.py)
- [modules/api/script.py](modules/api/script.py)
- [modules/api/typing.py](modules/api/typing.py)
- [modules/exllamav3.py](modules/exllamav3.py)
- [modules/exllamav3_hf.py](modules/exllamav3_hf.py)

</details>



The text-generation-webui includes a high-performance, FastAPI-based API server designed as a drop-in replacement for the OpenAI and Anthropic APIs [docs/12 - OpenAI API.md:1-3](). It is 100% offline, private, and does not require an internet connection or external accounts [docs/12 - OpenAI API.md:5-9](). The API supports text completions, chat completions (including tool calling), multimodal vision inputs, and image generation [docs/12 - OpenAI API.md:26-154]().

## Enabling the API

The API is disabled by default and must be explicitly enabled via command-line flags.

| Flag | Description |
| :--- | :--- |
| `--api` | Enables the FastAPI server on the default port (5000) [docs/12 - OpenAI API.md:12](). |
| `--api-port` | Specifies a custom port for the API server [docs/12 - OpenAI API.md:16](). |
| `--api-key` | Sets a Bearer token requirement for authentication [docs/12 - OpenAI API.md:18](). |
| `--listen` | Allows connections from other devices on the local network [docs/12 - OpenAI API.md:15](). |
| `--public-api` | Generates a public Cloudflare tunnel URL for remote access [docs/12 - OpenAI API.md:14](). |

Sources: [docs/12 - OpenAI API.md:10-19]()

## System Architecture

The API server is built on `FastAPI` and `uvicorn` [modules/api/script.py:11-12](). It interacts with the global state maintained in `modules/shared.py` to access the currently loaded model and tokenizer [modules/api/script.py:27]().

### API Server Component Map

The following diagram shows how the FastAPI routes map to the underlying generation logic.

```mermaid
graph TD
    subgraph "FastAPI Server (modules/api/script.py)"
        R_Chat["/v1/chat/completions"]
        R_Comp["/v1/completions"]
        R_Models["/v1/internal/model/*"]
        R_Logits["/v1/internal/logits"]
    end

    subgraph "Inference Logic"
        G_Chat["generate_chat_reply()"]
        G_Base["generate_reply()"]
        M_Load["load_model()"]
    end

    subgraph "Global State"
        S_Model["shared.model"]
        S_Args["shared.args"]
    end

    R_Chat --> G_Chat
    R_Comp --> G_Base
    R_Models --> M_Load
    G_Chat --> S_Model
    G_Base --> S_Model
    M_Load --> S_Model
    S_Args -.-> R_Chat
```
Sources: [modules/api/script.py:20-30](), [modules/api/completions.py:18-27](), [modules/api/models.py:4-5]()

## Authentication & Security

Authentication is handled via dependency injection in FastAPI. If an `--api-key` is provided at startup, the `verify_api_key` function checks the `Authorization` header for a matching `Bearer` token [modules/api/script.py:68-71]().

For administrative actions, such as loading or unloading models via the API, a separate `--admin-key` can be configured to restrict access to sensitive endpoints [modules/api/script.py:74-77](). By default, the server is strict about host headers, only allowing `localhost` or `127.0.0.1` unless `--listen` or `--public-api` is enabled [modules/api/script.py:144-155]().

Sources: [modules/api/script.py:68-97](), [modules/api/script.py:144-155]()

## Streaming Support

The API supports Server-Sent Events (SSE) for real-time streaming of tokens. When the `stream: true` parameter is passed in a request, the server uses `EventSourceResponse` to yield tokens as they are generated [modules/api/script.py:168-192]().

The streaming implementation includes a disconnect monitor. If a client closes the connection, the server catches the `http.disconnect` event and signals a `stop_event` to halt the inference engine immediately, preventing wasted VRAM/compute [modules/api/script.py:59-66](), [modules/api/script.py:175-190]().

Sources: [modules/api/script.py:59-66](), [modules/api/script.py:168-192]()

## API Endpoint Groups

The API is divided into standard OpenAI-compatible endpoints and internal utility endpoints for managing the web UI state remotely.

### Chat & Completions
These endpoints handle the primary text generation tasks. They support:
* **Chat Completions**: Instruction-following and character-based chat [docs/12 - OpenAI API.md:40-78]().
* **Tool Calling**: Model-agnostic tool use and MCP integration [modules/api/completions.py:15]().
* **Multimodal**: Processing images via `image_url` for supported backends like `llama.cpp` and `ExLlamaV3` [docs/12 - OpenAI API.md:80-140]().

For details, see [Chat & Completions Endpoints](#5.1).

### Internal & Utility
These endpoints provide control over the server and access to model internals:
* **Model Management**: Listing, loading, and unloading models or LoRAs [modules/api/models.py:17-91]().
* **Tokenization**: Encoding and decoding text to/from token IDs [modules/api/script.py:24]().
* **Logits**: Accessing raw probability distributions for research and debugging [modules/api/script.py:21]().
* **Image Generation**: Generating images using Diffusers-based models [docs/12 - OpenAI API.md:142-170]().

For details, see [Internal & Utility Endpoints](#5.2).

### Endpoint Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as script.py
    participant Logic as completions.py
    participant Backend as text_generation.py

    Client->>FastAPI: POST /v1/chat/completions (stream=true)
    FastAPI->>Logic: stream_completions(request_data)
    Logic->>Backend: generate_reply()
    loop Generation
        Backend-->>Logic: Yield Token
        Logic-->>FastAPI: Format SSE Data
        FastAPI-->>Client: data: {"choices": [...]}
    end
    FastAPI-->>Client: data: [DONE]
```
Sources: [modules/api/script.py:174-192](), [modules/api/completions.py:27](), [modules/text_generation.py:27]()

---

# Page: Chat & Completions Endpoints

# Chat & Completions Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/12 - OpenAI API.md](docs/12 - OpenAI API.md)
- [modules/api/completions.py](modules/api/completions.py)
- [modules/api/models.py](modules/api/models.py)
- [modules/api/script.py](modules/api/script.py)
- [modules/api/typing.py](modules/api/typing.py)
- [modules/api/utils.py](modules/api/utils.py)
- [modules/exllamav3.py](modules/exllamav3.py)
- [modules/exllamav3_hf.py](modules/exllamav3_hf.py)

</details>



The OpenAI-compatible API in `text-generation-webui` provides a FastAPI-based interface for text generation, supporting both legacy completions and modern chat-based interactions. These endpoints act as a drop-in replacement for existing OpenAI or Anthropic client libraries, allowing for private, offline inference with support for streaming, logprobs, tool calling, and multimodal inputs [docs/12 - OpenAI API.md:1-9]().

## Request Flow and Architecture

Requests are handled by `modules/api/script.py`, which defines the FastAPI routes and manages authentication via API keys [modules/api/script.py:68-96](). The core logic for processing completions is delegated to `modules/api/completions.py`.

### Request Handling Pipeline
The following diagram illustrates how a request travels from the FastAPI endpoint through the processing logic to the underlying inference engine.

**API Request Processing Flow**
```mermaid
graph TD
    subgraph "FastAPI Layer [modules/api/script.py]"
        A["POST /v1/chat/completions"] --> B["openai_chat_completions()"]
        C["POST /v1/completions"] --> D["openai_completions()"]
    end

    subgraph "Processing Layer [modules/api/completions.py]"
        B --> E["chat_completions()"]
        D --> F["completions()"]
        E --> G["generate_chat_reply()"]
        F --> H["generate_reply()"]
    end

    subgraph "Inference Layer [modules/text_generation.py]"
        G --> I["generate_reply()"]
        H --> I
        I --> J["shared.model.generate()"]
    end
```
Sources: [modules/api/script.py:163-220](), [modules/api/completions.py:19-27](), [modules/text_generation.py:27-27]()

## Endpoint Details

### 1. Chat Completions (`/v1/chat/completions`)
This endpoint is designed for instruction-following models. It accepts a list of messages and transforms them into a single prompt using the model's instruction template [docs/12 - OpenAI API.md:40-43]().

*   **Multimodal Support**: Supports `image_url` within the message content for `llama.cpp` and `ExLlamaV3` backends [docs/12 - OpenAI API.md:80-103]().
*   **Modes**: Supports `chat`, `instruct`, and `chat-instruct` modes via the `mode` parameter [docs/12 - OpenAI API.md:72-78]().
*   **Tool Calling**: Supports tool signatures passed via MCP or standard OpenAI format in the `tools` field [modules/api/typing.py:152-153]().

### 2. Completions (`/v1/completions`)
The legacy completion endpoint for raw text generation. It can also accept a `messages` format for multimodal raw completions [modules/api/typing.py:108-109]().

### 3. Streaming via SSE
Both endpoints support Server-Sent Events (SSE) when `stream: true` is provided in the request. The server yields JSON chunks until the generation is complete, ending with a `[DONE]` signal [modules/api/script.py:177-192]().

## Logprobs and Metadata

The API can return log probabilities for generated tokens and, for certain loaders, the prompt tokens themselves.

*   **Prompt Logprobs**: Supported for HF-compatible loaders (Transformers, `ExLlamav3_HF`) and `llama.cpp`. It performs a forward pass to compute logprobs for the input tokens [modules/api/completions.py:61-111]().
*   **Implementation**: For HF models, it uses `model.forward()` with labels to ensure logits are returned for all positions [modules/api/completions.py:100-107]().
*   **Chunking**: Logits are processed in chunks (default 2048) on the GPU to minimize VRAM spikes when moving data to the CPU [modules/api/completions.py:117-144]().

**Logprob Computation Logic**
```mermaid
graph TD
    subgraph "Logprob Extraction [modules/api/completions.py]"
        K["_compute_prompt_logprob_entries()"] --> L{"Check Loader"}
        L -- "llama.cpp" --> M["model.get_prompt_logprob_entries()"]
        L -- "HF / ExLlamaV3_HF" --> N["model.forward(labels=input_ids)"]
        N --> O["torch.topk(logits)"]
        O --> P["Calculate log_softmax"]
    end
```
Sources: [modules/api/completions.py:83-107](), [modules/api/completions.py:125-130]()

## Tool and Function Calling

The API implements a tool-use loop that detects and parses model outputs into structured function calls.

1.  **Detection**: The `detect_tool_call_format` function identifies the expected output format (e.g., DeepSeek, Mistral, or standard JSON) [modules/api/completions.py:15]().
2.  **Parsing**: `parse_tool_call` extracts the function name and arguments [modules/api/completions.py:15]().
3.  **Reasoning Extraction**: If the model generates a "thought" block (e.g., `<think>`), `extract_reasoning` is used to separate the chain-of-thought from the final response or tool call [modules/api/completions.py:17]().

## Parallel Request Handling

Parallelism depends on the underlying backend's capabilities:
*   **ExLlamaV3**: Uses `ConcurrentGenerator` to manage multiple generation jobs. It utilizes a `threading.Lock` and a loop that calls `generator.iterate()` to process batches of active jobs [modules/exllamav3.py:62-98]().
*   **FastAPI**: Requests are handled asynchronously. Non-streaming requests are offloaded to a thread pool using `asyncio.to_thread` to prevent blocking the event loop [modules/api/script.py:198-203]().
*   **Cancellation**: The API monitors client disconnects using `_wait_for_disconnect`. If a client closes the connection, a `stop_event` is set to terminate the generation early [modules/api/script.py:59-67]().

## Request Parameters Mapping

The API maps standard OpenAI parameters to the internal `GenerationOptions` used by the web UI.

| OpenAI Parameter | Internal Mapping | Source |
| :--- | :--- | :--- |
| `temperature` | `shared.args.temperature` | [modules/api/typing.py:122]() |
| `top_p` | `shared.args.top_p` | [modules/api/typing.py:123]() |
| `logit_bias` | `LogitBiasFilter` (ExLlamaV3) | [modules/exllamav3.py:39-44]() |
| `stop` | `stopping_strings` | [modules/api/typing.py:118]() |
| `max_tokens` | `max_new_tokens` | [modules/api/typing.py:115]() |

Sources: [modules/api/typing.py:106-134](), [modules/exllamav3.py:39-60]()

---

# Page: Internal & Utility Endpoints

# Internal & Utility Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/12 - OpenAI API.md](docs/12 - OpenAI API.md)
- [modules/api/__init__.py](modules/api/__init__.py)
- [modules/api/anthropic.py](modules/api/anthropic.py)
- [modules/api/cache_embedding_model.py](modules/api/cache_embedding_model.py)
- [modules/api/embeddings.py](modules/api/embeddings.py)
- [modules/api/errors.py](modules/api/errors.py)
- [modules/api/images.py](modules/api/images.py)
- [modules/api/logits.py](modules/api/logits.py)
- [modules/api/models.py](modules/api/models.py)
- [modules/api/moderations.py](modules/api/moderations.py)
- [modules/api/script.py](modules/api/script.py)
- [modules/api/tokens.py](modules/api/tokens.py)
- [modules/api/typing.py](modules/api/typing.py)
- [modules/image_models.py](modules/image_models.py)
- [modules/reasoning.py](modules/reasoning.py)
- [modules/tool_parsing.py](modules/tool_parsing.py)
- [modules/ui_image_generation.py](modules/ui_image_generation.py)

</details>



The API server provides a suite of internal and utility endpoints alongside the standard OpenAI-compatible Chat and Completions interfaces. These endpoints allow for programmatic control over the server state (model loading/unloading), low-level access to model outputs (logits), token manipulation, and auxiliary AI tasks such as embedding generation, content moderation, and image generation.

## Model Management Endpoints

These endpoints provide remote control over the server's loaded model and LoRA adapters. Unlike the standard OpenAI API which assumes models are always available, these allow for dynamic VRAM management and configuration updates.

### `/v1/internal/model/load`
Loads a specific model with optional arguments. It first calls `unload_model()` [modules/api/models.py:47]() to free VRAM. It then resets `shared.args` to `shared.original_args` [modules/api/models.py:61-62]() before applying new parameters to prevent settings leakage between sessions.
* **Security Note**: Sensitive flags like `extra_flags` are blocked from being set via this endpoint [modules/api/models.py:54-55]().

### `/v1/internal/model/list`
Returns a list of all models available in the `models/` directory using `get_available_models()` [modules/api/models.py:18]().

### `/v1/internal/model/info`
Returns the currently loaded model name, active LoRAs, and the loader type [modules/api/models.py:9-14]().

### `/v1/internal/lora/load`
Applies a list of LoRA adapters to the currently loaded model via `add_lora_to_model()` [modules/api/models.py:85-86]().

**Model Loading Data Flow**

```mermaid
graph TD
    A["API Request: /v1/internal/model/load"] --> B["_load_model(data)"]
    B --> C["unload_model()"]
    C --> D["shared.args Reset"]
    D --> E["get_model_metadata(model_name)"]
    E --> F["update_model_parameters(settings)"]
    F --> G["load_model(model_name)"]
    G --> H["shared.model & shared.tokenizer"]
    H --> I["Apply instruction_template"]
```
**Sources:** [modules/api/models.py:43-79](), [modules/api/script.py:277-290]()

---

## Logits & Generation Control

### `/v1/internal/logits`
Returns the raw logit values for a given prompt. It supports applying the server's sampling pipeline (temperature, top_p, etc.) before returning the values if `use_samplers` is set to `true` [docs/12 - OpenAI API.md:201-211]().

### `/v1/internal/stop-generation`
Triggers the `stop_everything_event` [modules/api/script.py:30](). This is the programmatic equivalent of clicking the "Stop" button in the Gradio UI, immediately halting any active inference.

**Logits & Control Entities**

```mermaid
graph LR
    subgraph "Inference Space"
        L["LogitsRequest"] -->|contains| P["prompt"]
        L -->|contains| S["use_samplers"]
    end
    subgraph "Code Entity Space"
        P --> R["OAIlogits.logits"]
        R --> G["shared.model"]
        S --> SM["modules.sampler_hijack"]
        ST["/v1/internal/stop-generation"] --> SE["stop_everything_event"]
    end
```
**Sources:** [modules/api/script.py:270-275](), [modules/api/logits.py:1-20](), [docs/12 - OpenAI API.md:193-211]()

---

## Utility Endpoints (Tokens & Embeddings)

### Tokenization: `/v1/internal/encode` & `/v1/internal/decode`
These endpoints provide direct access to the loaded model's tokenizer. 
* **Encode**: Converts a string into a list of token IDs [modules/api/script.py:43-44]().
* **Decode**: Converts a list of token IDs back into a string [modules/api/script.py:39-40]().

### Embeddings: `/v1/v1/embeddings`
Generates vector representations of input text. By default, it uses `sentence-transformers/all-mpnet-base-v2` [modules/api/embeddings.py:23](), which is loaded lazily on the first request [modules/api/embeddings.py:60](). It supports both standard list output and `base64` encoding [modules/api/embeddings.py:81-84]().

### Moderations: `/v1/moderations`
A local implementation of the OpenAI Moderation API. It calculates the cosine similarity between the input text's embeddings and pre-defined category embeddings (e.g., "sexual", "violence", "hate") [modules/api/moderations.py:11-30](). If the score exceeds `flag_threshold` (default 0.5), the content is flagged [modules/api/moderations.py:12]().

**Utility Implementation Details**
| Feature | Implementation Function | Key Dependency |
| :--- | :--- | :--- |
| **Encoding** | `token_encode` | `shared.tokenizer` |
| **Decoding** | `token_decode` | `shared.tokenizer` |
| **Embeddings** | `get_embeddings` | `SentenceTransformer` |
| **Moderation** | `moderations` | `cosine_similarity` |

**Sources:** [modules/api/tokens.py:1-25](), [modules/api/embeddings.py:71-97](), [modules/api/moderations.py:33-67]()

---

## Image Generation Endpoint

### `/v1/images/generations`
Enables image generation via local Diffusion models (e.g., SDXL, Flux). This endpoint maps OpenAI-style requests to the internal `modules.ui_image_generation.generate` function [modules/api/images.py:21]().

**Data Flow:**
1.  **Validation**: Ensures `shared.image_model` is loaded [modules/api/images.py:23-24]().
2.  **State Mapping**: Converts the API request into a `state` dictionary compatible with the UI's generation pipeline [modules/api/images.py:29-42]().
3.  **Inference**: Executes the `generate` generator until completion [modules/api/images.py:46-47]().
4.  **Metadata**: Embeds generation settings (seed, prompt, steps) into the PNG `tEXt` chunk using `PngInfo` [modules/api/images.py:59-62]().
5.  **Response**: Returns either a `b64_json` string or a Data URI [modules/api/images.py:67-70]().

**Sources:** [modules/api/images.py:16-74](), [modules/ui_image_generation.py:135-161]()

---

## Anthropic Compatibility Layer

The server includes a translation layer for the Anthropic Messages API. The `convert_request` function in `modules/api/anthropic.py` transforms Anthropic-formatted payloads into the internal format used by the text generation pipeline.

**Key Transformations:**
*   **System Prompts**: Converts Anthropic's top-level `system` field into a standard system message [modules/api/anthropic.py:12-21]().
*   **Thinking Blocks**: Automatically strips `<thinking>` blocks from assistant messages to prevent internal CoT leakage [modules/api/anthropic.py:53-54]().
*   **Tool Use**: Maps Anthropic's `tool_use` and `tool_result` blocks to OpenAI-compatible `tool_calls` and `tool` roles [modules/api/anthropic.py:44-52]().
*   **Image Handling**: Converts base64 image blocks into standard Data URIs [modules/api/anthropic.py:88-96]().

**Sources:** [modules/api/anthropic.py:7-173](), [modules/api/script.py:23-24]()

---

# Page: Tool Calling & Agentic Features

# Tool Calling & Agentic Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Tool Calling Tutorial.md](docs/Tool Calling Tutorial.md)
- [modules/api/images.py](modules/api/images.py)
- [modules/image_models.py](modules/image_models.py)
- [modules/reasoning.py](modules/reasoning.py)
- [modules/tool_parsing.py](modules/tool_parsing.py)
- [modules/tool_use.py](modules/tool_use.py)
- [modules/ui_image_generation.py](modules/ui_image_generation.py)
- [modules/web_search.py](modules/web_search.py)
- [user_data/tools/calculate.py](user_data/tools/calculate.py)
- [user_data/tools/fetch_webpage.py](user_data/tools/fetch_webpage.py)
- [user_data/tools/get_datetime.py](user_data/tools/get_datetime.py)
- [user_data/tools/roll_dice.py](user_data/tools/roll_dice.py)
- [user_data/tools/web_search.py](user_data/tools/web_search.py)

</details>



The tool-calling framework in `text-generation-webui` allows Large Language Models (LLMs) to interact with external systems, perform computations, and retrieve real-time data. This system bridges the gap between the model's static training data and dynamic capabilities like web searching or mathematical execution.

### Architecture Overview

The framework consists of three main components: a parsing layer that detects structured calls in model output, an execution dispatcher that runs local or remote functions, and a UI layer that manages tool selection and result visualization.

#### Tool Calling Loop
```mermaid
graph TD
    A["User Prompt"] --> B["generate_reply()"]
    B --> C["LLM Output"]
    C --> D["parse_tool_call()"]
    D -- "Tool Found" --> E["execute_tool()"]
    E --> F["Tool Result (JSON)"]
    F --> G["Append to History"]
    G --> B
    D -- "No Tool/Final Answer" --> H["Display to User"]

    subgraph "Natural Language Space"
    A
    C
    H
    end

    subgraph "Code Entity Space"
    D["modules/tool_parsing.py:parse_tool_call"]
    E["modules/tool_use.py:execute_tool"]
    F
    end
```
**Sources:** [modules/tool_parsing.py:8-15](), [modules/tool_use.py:172-186](), [docs/Tool Calling Tutorial.md:96-158]()

---

### 6.1 Tool Parsing & Execution
The system supports a wide variety of model-specific tool-calling formats, including DeepSeek, Mistral, Llama 4, and GPT-OSS. The `parse_tool_call` function acts as a multi-format dispatcher that extracts function names and arguments from the raw text stream.

*   **Streaming Safety:** To prevent "leaking" raw JSON or XML tags to the UI during generation, `streaming_tool_buffer_check` monitors the output buffer for partial tool-call markers and suppresses them until the call is complete.
*   **Dispatcher:** The `execute_tool` function takes the parsed arguments and routes them to the appropriate Python callable or MCP endpoint.

For details, see [Tool Parsing & Execution](#6.1).

**Sources:** [modules/tool_parsing.py:34-85](), [modules/tool_parsing.py:141-186]()

---

### 6.2 Built-in Tools & MCP Integration
The application includes a set of core tools located in `user_data/tools/`. These are dynamically loaded at runtime using `importlib`.

| Tool Name | File Path | Capability |
| :--- | :--- | :--- |
| `web_search` | `user_data/tools/web_search.py` | Search via DuckDuckGo |
| `fetch_webpage` | `user_data/tools/fetch_webpage.py` | Markdown extraction from URLs |
| `calculate` | `user_data/tools/calculate.py` | Safe AST-based math evaluation |
| `get_datetime` | `user_data/tools/get_datetime.py` | Current system time/date |

*   **MCP (Model Context Protocol):** The system can connect to remote MCP servers. Tools from these servers are discovered via `load_mcp_tools` and integrated into the model's available toolset alongside local scripts.

For details, see [Built-in Tools & MCP Integration](#6.2).

**Sources:** [modules/tool_use.py:10-14](), [modules/tool_use.py:160-170](), [user_data/tools/web_search.py:3-16]()

---

### 6.3 Reasoning / Chain-of-Thought Extraction
Modern models often output internal "thoughts" before invoking a tool or providing a final answer (e.g., DeepSeek's `<think>` blocks).

*   **Extraction:** `extract_reasoning` identifies these blocks using a list of known markers defined in `THINKING_FORMATS`.
*   **UI Handling:** The reasoning content is stripped from the main message body and rendered inside a collapsible accordion in the Gradio UI to keep the chat interface clean.

For details, see [Reasoning / Chain-of-Thought Extraction](#6.3).

**Sources:** [modules/reasoning.py:3-14](), [modules/reasoning.py:17-25]()

---

### Tool Entity Mapping
This diagram maps the conceptual "Tools" available in the UI to the underlying code structures that define and execute them.

```mermaid
classDiagram
    class UI_Sidebar {
        +selected_tools: list
        +mcp_servers: str
    }
    class ToolUseModule {
        +get_available_tools()
        +load_tools(selected_names)
        +execute_tool(func_name, arguments)
    }
    class ToolScript {
        +tool: dict (OpenAI Format)
        +execute(arguments): callable
    }
    class MCPSession {
        +list_tools()
        +call_tool(name, args)
    }

    UI_Sidebar --> ToolUseModule : "Triggers Load"
    ToolUseModule --> ToolScript : "Imports from user_data/tools/"
    ToolUseModule --> MCPSession : "Wraps via _make_mcp_executor"
    ToolScript --|> web_search_py : "Example"
    ToolScript --|> calculate_py : "Example"
```
**Sources:** [modules/tool_use.py:10-56](), [modules/tool_use.py:101-105](), [user_data/tools/calculate.py:29-42]()

---

# Page: Tool Parsing & Execution

# Tool Parsing & Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/api/images.py](modules/api/images.py)
- [modules/image_models.py](modules/image_models.py)
- [modules/reasoning.py](modules/reasoning.py)
- [modules/tool_parsing.py](modules/tool_parsing.py)
- [modules/tool_use.py](modules/tool_use.py)
- [modules/ui_image_generation.py](modules/ui_image_generation.py)
- [modules/web_search.py](modules/web_search.py)
- [user_data/tools/calculate.py](user_data/tools/calculate.py)
- [user_data/tools/fetch_webpage.py](user_data/tools/fetch_webpage.py)
- [user_data/tools/get_datetime.py](user_data/tools/get_datetime.py)
- [user_data/tools/roll_dice.py](user_data/tools/roll_dice.py)
- [user_data/tools/web_search.py](user_data/tools/web_search.py)

</details>



This page describes the technical implementation of the tool-calling pipeline in `text-generation-webui`. It covers how the system detects, buffers, and extracts structured function calls from LLM streams across various model families, and how the execution dispatcher handles the resulting tool requests.

## Overview of Tool Flow

The tool calling system operates as a loop between the model's text generation and the server's execution environment. The pipeline consists of three major phases:
1.  **Buffering**: Preventing partial tool markup from leaking into the UI.
2.  **Parsing**: Identifying the specific model format (e.g., Mistral, DeepSeek, GPT-OSS) and extracting JSON arguments.
3.  **Execution**: Dispatching the call to local Python scripts or Model Context Protocol (MCP) servers.

### Data Flow Diagram: Generation to Execution

The following diagram illustrates the transition from Natural Language Space (the LLM's raw output) to Code Entity Space (the execution logic).

"Tool Execution Pipeline"
```mermaid
graph TD
    subgraph "Natural Language Space (LLM Output)"
        A["Raw Stream Chunk"] --> B{"streaming_tool_buffer_check"}
        B -- "Match Found" --> C["Buffer Text (Hide from UI)"]
        B -- "No Match" --> D["Display in UI"]
    end

    subgraph "Code Entity Space (modules/tool_parsing.py)"
        C --> E["parse_tool_calls"]
        E --> F{"Format Detector"}
        F --> G["_parse_mistral_token_tool_calls"]
        F --> H["_parse_channel_tool_calls"]
        F --> I["_parse_xml_tool_calls"]
        F --> J["_parse_json_tool_calls"]
    end

    subgraph "Execution Space (modules/tool_use.py)"
        G & H & I & J --> K["execute_tool"]
        K --> L{"Executor Map"}
        L --> M["Local Python Tool (execute)"]
        L --> N["MCP Server (_call_mcp_tool)"]
    end
```
Sources: [modules/tool_parsing.py:34-85](), [modules/tool_parsing.py:178-210](), [modules/tool_use.py:172-186]()

## Streaming Buffer Safety

To ensure a seamless user experience, the system must withhold text from the UI if it looks like a tool call is starting. This is handled by `streaming_tool_buffer_check`.

### Buffer Logic
- **Thinking Block Isolation**: The function calls `extract_reasoning` to strip `<think>` blocks before checking for markers. This prevents false positives if a model "thinks" about calling a tool without actually doing so [modules/tool_parsing.py:51-53]().
- **Marker Matching**: It checks against a global list `TOOL_CALL_OPENING_MARKERS` which includes formats like `<tool_call>`, `[TOOL_CALLS]`, and `<|tool_call_begin|>` [modules/tool_parsing.py:19-31]().
- **Partial Prefix Matching**: If a stream ends with a partial marker (e.g., `<|tool_`), the buffer remains active until the marker is completed or invalidated [modules/tool_parsing.py:70-75]().
- **Bare Name Detection**: If the model template is unknown, the system can perform partial-prefix matching on the names of currently loaded tools [modules/tool_parsing.py:77-83]().

Sources: [modules/tool_parsing.py:19-85](), [modules/reasoning.py:17-101]()

## Multi-Family Tool Parsing

The function `parse_tool_calls` acts as a dispatcher that attempts various extraction strategies based on the model's behavior.

| Format Family | Primary Markers | Extraction Logic |
| :--- | :--- | :--- |
| **Mistral / Devstral** | `[TOOL_CALLS]`, `[ARGS]` | Searches for special tokens and parses the JSON following `[ARGS]` [modules/tool_parsing.py:178-210](). |
| **GPT-OSS / Kimi** | `to=functions.`, `<|channel|>` | Uses regex to find function names and `_extract_balanced_json` for arguments [modules/tool_parsing.py:141-175](). |
| **DeepSeek / Llama 4** | `<｜tool▁call▁begin｜>`, `<tool_call>` | XML-style tag parsing [modules/tool_parsing.py:25-26](). |
| **JSON / Bare** | `{ "name": ... }` | Attempts to find balanced JSON blocks and validates them against `tool_names` [modules/tool_parsing.py:88-105](). |

### Balanced JSON Extraction
A critical utility is `_extract_balanced_json`, which tracks brace depth (`{}`) and string boundaries to extract valid JSON objects even when nested or surrounded by conversational text [modules/tool_parsing.py:108-138]().

Sources: [modules/tool_parsing.py:108-210]()

## Tool Execution Dispatcher

Once a tool call is parsed into a structured dictionary, it is passed to `execute_tool` in `modules/tool_use.py`.

### The Execution Dispatcher
The dispatcher performs the following steps:
1.  **Lookup**: Retrieves the executable function from the `executors` map [modules/tool_use.py:174-176]().
2.  **Argument Preparation**: If arguments are provided as a string, they are deserialized via `json.loads` [modules/tool_use.py:179-180]().
3.  **Invocation**: Calls the tool. This can be a local function (from `user_data/tools/`) or an MCP bridge [modules/tool_use.py:181]().
4.  **Serialization**: Ensures the result is returned as a JSON string for the LLM to process in the next turn [modules/tool_use.py:182]().

### Tool Registry Entity Map

This diagram maps the file-based tool definitions to their runtime execution entities.

"Tool Registry & Execution Entities"
```mermaid
classDiagram
    class ToolUseModule {
        +get_available_tools()
        +load_tools(selected_names)
        +execute_tool(func_name, arguments, executors)
    }
    class LocalToolScript {
        +dict tool
        +execute(arguments)
    }
    class MCPBridge {
        +_make_mcp_executor(name, url, headers)
        +_call_mcp_tool(name, arguments, url, headers)
    }

    ToolUseModule --> LocalToolScript : "imports via importlib"
    ToolUseModule --> MCPBridge : "wraps via asyncio.run"
    LocalToolScript <|-- CalculateTool : "user_data/tools/calculate.py"
    LocalToolScript <|-- WebSearchTool : "user_data/tools/web_search.py"
```
Sources: [modules/tool_use.py:10-56](), [modules/tool_use.py:101-104](), [user_data/tools/calculate.py:29-53](), [user_data/tools/web_search.py:3-28]()

### Local Tool Implementation
Local tools are defined as simple Python files in `user_data/tools/`. Each must contain:
- A `tool` dictionary: Following the OpenAI tool definition schema [user_data/tools/calculate.py:29-42]().
- An `execute(arguments)` function: The logic that processes the model's request [user_data/tools/calculate.py:45-52]().

Sources: [modules/tool_use.py:43-47](), [user_data/tools/calculate.py:1-53]()

---

# Page: Built-in Tools & MCP Integration

# Built-in Tools & MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/tool_use.py](modules/tool_use.py)
- [modules/web_search.py](modules/web_search.py)
- [user_data/tools/calculate.py](user_data/tools/calculate.py)
- [user_data/tools/fetch_webpage.py](user_data/tools/fetch_webpage.py)
- [user_data/tools/get_datetime.py](user_data/tools/get_datetime.py)
- [user_data/tools/roll_dice.py](user_data/tools/roll_dice.py)
- [user_data/tools/web_search.py](user_data/tools/web_search.py)

</details>



This page describes the implementation of the built-in toolset and the Model Context Protocol (MCP) integration within `text-generation-webui`. The system allows Large Language Models (LLMs) to interact with the external world through Python-based scripts and standardized MCP server connections.

## Overview of Tool Loading

Tools are dynamically discovered and loaded from the `user_data/tools/` directory [modules/tool_use.py:11-14](). Each tool is defined as a Python script containing a `tool` dictionary (OpenAI-compatible function schema) and an `execute` function [modules/tool_use.py:43-44]().

### Dynamic Tool Loading Flow
The system uses `importlib.util` to load tool scripts at runtime without requiring a server restart.

1.  **Discovery**: `get_available_tools()` scans `user_data/tools/*.py` [modules/tool_use.py:12-14]().
2.  **Import**: `load_tools()` iterates through selected names, creating a module spec for each [modules/tool_use.py:36-38]().
3.  **Validation**: It verifies the presence of the `tool` metadata and `execute` callable [modules/tool_use.py:45-47]().
4.  **Registration**: Tools are mapped by their function name into an `executors` dictionary [modules/tool_use.py:54]().

**Tool Loading Architecture**
```mermaid
graph TD
    subgraph "Filesystem"
        A["user_data/tools/*.py"]
    end

    subgraph "modules/tool_use.py"
        B["get_available_tools()"]
        C["load_tools(selected_names)"]
        D["importlib.util.spec_from_file_location"]
        E["exec_module(module)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F["tool_defs (List)"]
    E --> G["executors (Dict)"]
```
Sources: [modules/tool_use.py:10-56]()

---

## Built-in Tools Reference

The following tools are provided by default in the `user_data/tools/` directory.

| Tool Name | File Path | Purpose | Key Implementation Details |
| :--- | :--- | :--- | :--- |
| `web_search` | `user_data/tools/web_search.py` | Search DuckDuckGo | Returns titles and URLs; uses `modules/web_search.py` [user_data/tools/web_search.py:21]() |
| `fetch_webpage` | `user_data/tools/fetch_webpage.py` | Read URL content | Uses `trafilatura` for Markdown extraction [modules/web_search.py:64-69]() |
| `calculate` | `user_data/tools/calculate.py` | Math evaluation | Safe evaluation using `ast.parse` and `operator` [user_data/tools/calculate.py:48-49]() |
| `roll_dice` | `user_data/tools/roll_dice.py` | Randomization | Supports custom count and sides [user_data/tools/roll_dice.py:20-22]() |
| `get_datetime` | `user_data/tools/get_datetime.py` | Temporal context | Returns formatted date and time [user_data/tools/get_datetime.py:17-18]() |

### Web Search & Security
The `web_search` and `fetch_webpage` tools utilize a shared utility module `modules/web_search.py`. A critical security feature is `_validate_url`, which prevents Server-Side Request Forgery (SSRF) by resolving hostnames and blocking access to non-public IP ranges (e.g., `127.0.0.1` or `192.168.x.x`) [modules/web_search.py:17-34]().

**Web Search Data Flow**
```mermaid
sequenceDiagram
    participant LLM as "LLM (Tool Call)"
    participant T as "user_data/tools/web_search.py"
    participant M as "modules/web_search.py"
    participant DDG as "DuckDuckGo HTML"

    LLM->>T: execute({"query": "..."})
    T->>M: perform_web_search(query, fetch_content=False)
    M->>DDG: GET https://html.duckduckgo.com/html/
    DDG-->>M: HTML Response
    M->>M: Regex Extract (result__a)
    M-->>T: List of {title, url}
    T-->>LLM: JSON Results
```
Sources: [modules/web_search.py:79-153](), [user_data/tools/web_search.py:19-27]()

---

## MCP Integration

The Model Context Protocol (MCP) integration allows the web UI to act as an MCP client, connecting to remote or local MCP servers to discover and execute tools.

### Session Management
MCP servers are defined via a newline-separated string of URLs and optional headers [modules/tool_use.py:59-75](). The system uses `asyncio` to manage these connections.

*   **`_mcp_session`**: A helper that initializes a `streamablehttp_client` and a `ClientSession` [modules/tool_use.py:90-98]().
*   **Discovery**: `_connect_mcp_server` calls `list_tools()` on the remote server and converts the results to OpenAI format using `_mcp_tool_to_openai` [modules/tool_use.py:107-119]().
*   **Concurrency**: `load_mcp_tools` uses `asyncio.gather` to connect to all configured servers simultaneously [modules/tool_use.py:138-143]().

### Async Wrapper (Executor)
Since the tool execution pipeline in the web UI is largely synchronous, MCP tools are wrapped in a special executor that runs the async call inside `asyncio.run()` [modules/tool_use.py:101-104]().

**MCP Client Architecture**
```mermaid
graph LR
    subgraph "text-generation-webui (Client)"
        A["load_mcp_tools()"] --> B["asyncio.gather"]
        B --> C["_connect_mcp_server"]
        C --> D["ClientSession.list_tools()"]
        E["_make_mcp_executor"] -- "wraps" --> F["asyncio.run(_call_mcp_tool)"]
    end

    subgraph "External MCP Server"
        D -- "HTTP/SSE" --> G["Server Tools List"]
        F -- "HTTP/SSE" --> H["Server Tool Execution"]
    end
```
Sources: [modules/tool_use.py:90-135](), [modules/tool_use.py:160-169]()

---

## Tool Execution Logic

The `execute_tool` function serves as the central dispatcher [modules/tool_use.py:172]().

1.  **Lookup**: It retrieves the function reference from the `executors` dictionary [modules/tool_use.py:174]().
2.  **Parsing**: If arguments are provided as a JSON string, they are deserialized [modules/tool_use.py:179-180]().
3.  **Execution**: The function (either a local script's `execute` or an MCP wrapper) is called [modules/tool_use.py:181]().
4.  **Serialization**: Results are returned as a JSON string for consumption by the LLM [modules/tool_use.py:182]().

Sources: [modules/tool_use.py:172-186]()

---

# Page: Reasoning / Chain-of-Thought Extraction

# Reasoning / Chain-of-Thought Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/gallery/script.py](extensions/gallery/script.py)
- [modules/api/images.py](modules/api/images.py)
- [modules/chat.py](modules/chat.py)
- [modules/html_generator.py](modules/html_generator.py)
- [modules/image_models.py](modules/image_models.py)
- [modules/paths.py](modules/paths.py)
- [modules/reasoning.py](modules/reasoning.py)
- [modules/tool_parsing.py](modules/tool_parsing.py)
- [modules/ui_chat.py](modules/ui_chat.py)
- [modules/ui_image_generation.py](modules/ui_image_generation.py)

</details>



This page describes the technical implementation of reasoning extraction in `text-generation-webui`. It covers how the system identifies, isolates, and renders "thinking" blocks (Chain-of-Thought) from various model families, the UI components used for display, and the suppression of internal markup during streaming.

## Overview

Modern LLMs (such as DeepSeek-R1, GPT-OSS, and Gemma 2/4) often output internal reasoning or "thoughts" before providing a final answer. To provide a clean user experience, the web UI extracts these blocks into expandable HTML accordions, preventing the raw tags (e.g., `` | None |
| GPT-OSS Analysis | `<\|channel\|>analysis<\|message\|>` | `<\|end\|>` | `<\|channel\|>final<\|message\|>` |
| GPT-OSS Commentary | `<\|channel\|>commentary<\|message\|>` | `<\|end\|>` | `<\|channel\|>final<\|message\|>` |
| Seed/Think | `<seed:think>` | `</seed:think>` | None |
| Gemma 4 | `<\|channel>thought` | `<channel\|>` | None |
| Solar Open | `<\|think\|>` | `<\|end\|>` | `<\|content\|>` |

### The `extract_reasoning` Function
The `extract_reasoning` function [modules/reasoning.py:17-101]() is the primary entry point. It processes a string and returns a tuple: `(reasoning_content, final_content)`.

1.  **Tag Detection**: It iterates through `THINKING_FORMATS`. If a start tag is found, it identifies the boundaries of the "thought" [modules/reasoning.py:31-54]().
2.  **Streaming Handling**: If a start tag is partially formed at the end of a stream, it returns empty strings to prevent the partial tag from leaking into the UI [modules/reasoning.py:46-51]().
3.  **Fallback & Content Markers**: For models like GPT-OSS, it looks for a "content start" tag (e.g., `final<|message|>`) if the end tag of the reasoning block is missing or ambiguous [modules/reasoning.py:57-87]().
4.  **HTML Escaping**: The function supports an `html_escaped=True` flag, which allows it to operate on strings that have already been sanitized for the Gradio UI [modules/reasoning.py:29-32]().

**Sources:** [modules/reasoning.py:5-101]()

## UI Rendering and Display

The extraction results are passed to the HTML generation pipeline to create the "Thinking..." accordion.

### Data Flow: Generation to Display

The following diagram illustrates how raw text from the inference backend is transformed into the UI components.

**Reasoning Extraction Data Flow**
```mermaid
graph TD
    subgraph "Inference Backend"
        A["Raw Model Output<br/>(e.g. &lt;think&gt; I should... &lt;/think&gt; Hello!)"]
    end

    subgraph "modules/chat.py"
        B["generate_chat_reply()"]
    end

    subgraph "modules/reasoning.py"
        C["extract_reasoning()"]
    end

    subgraph "modules/html_generator.py"
        D["extract_thinking_block()"]
        E["build_thinking_block()"]
        F["build_main_content_block()"]
    end

    subgraph "Gradio UI"
        G["Chatbot HTML Display"]
    end

    A --> B
    B --> C
    C -- "Reasoning Content" --> D
    C -- "Final Content" --> F
    D --> E
    E -- "HTML &lt;details&gt;" --> G
    F -- "Markdown HTML" --> G
```
**Sources:** [modules/chat.py:24-32](), [modules/html_generator.py:13-28](), [modules/reasoning.py:17-101]()

### Thinking Block UI Component
The UI uses an HTML `<details>` element with specific CSS classes to render the reasoning block [modules/html_generator.py:153-176]():
*   **Header**: Displays "Thinking..." during streaming or "Thought" when complete [modules/html_generator.py:165-173]().
*   **Content**: The extracted reasoning text is processed through the standard markdown pipeline before being placed inside the accordion [modules/html_generator.py:159-174]().
*   **Attributes**: The element includes a `data-streaming` attribute to allow the frontend CSS/JS to apply specific styles (like animations) while the model is still thinking [modules/html_generator.py:169]().

**Sources:** [modules/html_generator.py:153-176](), [modules/ui_chat.py:85]()

## Streaming Suppression

To ensure a clean UI, the system must withhold text that contains partial or complete internal markup that shouldn't be visible to the user.

### Tool Call vs. Reasoning Suppression
While reasoning blocks are extracted and shown in accordions, tool call markup (e.g., `<tool_call>`) is often suppressed entirely until the call is complete. The function `streaming_tool_buffer_check` in `modules/tool_parsing.py` explicitly calls `extract_reasoning` first to strip thinking blocks [modules/tool_parsing.py:34-53](). This prevents tool-call syntax appearing *inside* a model's "thought" process from accidentally triggering the tool-call buffering logic.

### GPT-OSS Framing Tokens
In models like GPT-OSS, the region between the reasoning end tag (`<|end|>`) and the final content tag contains internal framing tokens (like `<|start|>assistant`). `extract_reasoning` specifically detects and suppresses these tokens during streaming to prevent "tag leaks" [modules/reasoning.py:76-85]().

**Sources:** [modules/tool_parsing.py:34-53](), [modules/reasoning.py:76-85]()

## Implementation Mapping

The following diagram maps the logical concepts of reasoning extraction to the specific classes and functions in the codebase.

**Code Entity Mapping**
```mermaid
classDiagram
    class ReasoningModule {
        +THINKING_FORMATS : list
        +extract_reasoning(text, html_escaped)
    }
    
    class HTMLGenerator {
        +extract_thinking_block(string)
        +build_thinking_block(content, msg_id)
        +process_markdown_content(string)
    }
    
    class ChatModule {
        +generate_chat_reply()
        +chat_html_wrapper()
    }

    class ToolParsing {
        +streaming_tool_buffer_check(text)
    }

    ChatModule ..> ReasoningModule : "Uses for text cleanup"
    ChatModule ..> HTMLGenerator : "Calls for UI rendering"
    HTMLGenerator ..> ReasoningModule : "Calls extract_reasoning"
    ToolParsing ..> ReasoningModule : "Strips thoughts before parsing tools"
```

**Sources:** [modules/reasoning.py:1-101](), [modules/html_generator.py:119-176](), [modules/chat.py:24-29](), [modules/tool_parsing.py:5-53]()

---

# Page: Extensions System

# Extensions System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/01 - Chat Tab.md](docs/01 - Chat Tab.md)
- [docs/02 - Default and Notebook Tabs.md](docs/02 - Default and Notebook Tabs.md)
- [docs/06 - Session Tab.md](docs/06 - Session Tab.md)
- [docs/07 - Extensions.md](docs/07 - Extensions.md)
- [docs/11 - AMD Setup.md](docs/11 - AMD Setup.md)
- [extensions/sd_api_pictures/README.MD](extensions/sd_api_pictures/README.MD)
- [extensions/sd_api_pictures/script.py](extensions/sd_api_pictures/script.py)
- [extensions/send_pictures/script.py](extensions/send_pictures/script.py)
- [extensions/silero_tts/script.py](extensions/silero_tts/script.py)
- [modules/extensions.py](modules/extensions.py)

</details>



The extensions system provides a modular framework for injecting custom logic into the text generation pipeline and the Gradio user interface. Extensions can modify inputs before they reach the model, alter outputs before they are displayed, or completely override core generation functions.

### Extension Discovery and Loading
Extensions are discovered as `script.py` files located within subdirectories of either the system `extensions/` folder or the `user_data/extensions/` folder [[docs/07 - Extensions.md:3-5]](). If an extension exists in both locations, the version in `user_data/` takes priority [[docs/07 - Extensions.md:11-11]]().

Extensions are enabled via the `--extensions` command-line flag or the "Session" tab in the UI [[modules/extensions.py:31-31]](), [[docs/06 - Session Tab:10-16]](). The order in which extensions are listed determines the execution order for sequential hooks like input and output modifiers [[modules/extensions.py:79-83]](), [[docs/07 - Extensions.md:87-96]]().

**Sources:** [modules/extensions.py:31-83](), [docs/07 - Extensions.md:3-11](), [docs/06 - Session Tab:10-16]()

---

### Extension Architecture Overview
The following diagram illustrates how the `modules/extensions.py` manager interfaces with individual extension scripts and the global state.

**Extension System Data Flow**
```mermaid
graph TD
    subgraph "Core System"
        A["shared.args.extensions"] -- "List of names" --> B["load_extensions()"]
        C["shared.settings"] -- "Settings injection" --> D["apply_settings()"]
    end

    subgraph "Discovery Logic"
        B --> E{"Path Check"}
        E -- "user_data/extensions/" --> F["Import User Script"]
        E -- "extensions/" --> G["Import System Script"]
    end

    subgraph "Extension Script (script.py)"
        F & G --> H["setup()"]
        H --> I["params{}"]
        I --> J["ui()"]
        I --> K["Modifiers/Hooks"]
    end

    subgraph "Hook Execution"
        L["iterator()"] -- "Yields ordered" --> M["_apply_string_extensions()"]
        M --> N["input_modifier()"]
        M --> O["output_modifier()"]
    end
```
**Sources:** [modules/extensions.py:16-58](), [modules/extensions.py:80-114]()

---

### Hook Types and UI Injection
Extensions interact with the web UI through a series of defined hook functions. These hooks allow for deep integration without modifying the core codebase.

| Hook Category | Function Name | Description |
| :--- | :--- | :--- |
| **Lifecycle** | `setup()` | Executed once when the extension is imported [[modules/extensions.py:53-54]](). |
| **UI Injection** | `ui()` | Defines Gradio elements to be rendered in the UI [[docs/07 - Extensions.md:44-44]](). |
| **UI Injection** | `custom_css()` / `custom_js()` | Injects raw CSS or JavaScript into the webview [[modules/extensions.py:193-197]](). |
| **Text Pipeline** | `input_modifier()` | Modifies the prompt/input before it enters the model [[modules/extensions.py:87-114]](). |
| **Text Pipeline** | `output_modifier()` | Modifies the model's reply before UI rendering [[modules/extensions.py:87-114]](). |
| **State/Params** | `state_modifier()` | Modifies the `state` dictionary (UI parameters) before generation [[modules/extensions.py:136-141]](). |
| **Advanced** | `custom_generate_reply()` | Overrides the main generation loop (only the first one found is used) [[modules/extensions.py:185-190]](). |

For a deep dive into how these hooks are implemented and how to write your own, see [Extension Framework Internals](#7.1).

**Sources:** [modules/extensions.py:53-197](), [docs/07 - Extensions.md:39-58]()

---

### Built-in Extension Catalog
The project includes a variety of built-in extensions that demonstrate the system's capabilities, ranging from audio processing to image generation.

**Core Extension-Model Interactions**
```mermaid
graph LR
    subgraph "Extension Scripts"
        TTS["silero_tts/script.py"]
        SD["sd_api_pictures/script.py"]
        SND["send_pictures/script.py"]
    end

    subgraph "External/Core Entities"
        MOD["torch.hub (Silero)"]
        A1111["Stable Diffusion API"]
        BLIP["BlipProcessor (HuggingFace)"]
    end

    TTS -- "load_model()" --> MOD
    SD -- "requests.post()" --> A1111
    SND -- "caption_image()" --> BLIP
```

*   **Multimodal/Images:**
    *   `sd_api_pictures`: Connects to an external Stable Diffusion API to generate images based on bot descriptions [[extensions/sd_api_pictures/script.py:132-162]]().
    *   `send_pictures`: Adds an upload field to send images to the bot, using BLIP for automatic captioning [[extensions/send_pictures/script.py:17-33]]().
*   **Audio (TTS/STT):**
    *   `silero_tts`: High-performance local text-to-speech [[extensions/silero_tts/script.py:53-63]]().
    *   `coqui_tts`: Advanced XTTS v2 support.
    *   `whisper_stt`: Microphone input for chat.
*   **Utility:**
    *   `superboogav2`: RAG system using ChromaDB for large document context.
    *   `google_translate`: Real-time translation of inputs and outputs.

For a complete list and configuration details for each, see [Built-in Extensions Reference](#7.2).

**Sources:** [extensions/silero_tts/script.py:53-63](), [extensions/sd_api_pictures/script.py:132-162](), [extensions/send_pictures/script.py:17-33](), [docs/07 - Extensions.md:19-35]()

---

# Page: Extension Framework Internals

# Extension Framework Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/character_bias/script.py](extensions/character_bias/script.py)
- [extensions/example/script.py](extensions/example/script.py)
- [extensions/google_translate/requirements.txt](extensions/google_translate/requirements.txt)
- [extensions/google_translate/script.py](extensions/google_translate/script.py)
- [extensions/sd_api_pictures/README.MD](extensions/sd_api_pictures/README.MD)
- [extensions/sd_api_pictures/script.py](extensions/sd_api_pictures/script.py)
- [extensions/send_pictures/script.py](extensions/send_pictures/script.py)
- [extensions/silero_tts/script.py](extensions/silero_tts/script.py)
- [modules/extensions.py](modules/extensions.py)

</details>



The extension framework provides a modular system for injecting custom logic into the text generation pipeline and the Gradio user interface. It allows for modifying inputs, outputs, chat history, and internal model states without altering the core codebase.

## Extension Discovery and Loading

Extensions are discovered from two primary locations. The system prioritizes user-defined extensions over built-in ones if a name collision occurs [modules/extensions.py:38-40]().

1.  **User Extensions**: Located in `user_data/extensions/{name}/script.py` [modules/extensions.py:39]().
2.  **Built-in Extensions**: Located in `extensions/{name}/script.py` [modules/extensions.py:49]().

### Loading Sequence
The loading process is managed by `load_extensions()` in `modules/extensions.py`.
*   **Order**: Extensions are loaded based on the order they appear in the `--extensions` command-line argument [modules/extensions.py:31]().
*   **Initialization**: For each extension, the framework:
    1.  Imports the `script.py` module [modules/extensions.py:47-49]().
    2.  Applies persistent settings from `settings.yaml` to the extension's `params` dictionary [modules/extensions.py:16-25]().
    3.  Calls the `setup()` function if defined in the extension [modules/extensions.py:53-54]().
    4.  Stores the extension object in the global `state` dictionary [modules/extensions.py:57]().

### Extension Component Discovery
Title: Discovery and Registration Flow
```mermaid
graph TD
    A["shared.args.extensions"] --> B{"load_extensions()"}
    B --> C["Check user_data/extensions/"]
    B --> D["Check extensions/"]
    C --> E["importlib.util.spec_from_file_location()"]
    D --> F["importlib.import_module()"]
    E --> G["extension.setup()"]
    F --> G
    G --> H["extension.ui()"]
    H --> I["EXTENSION_MAP Registration"]
    
    subgraph "Code Entities"
    B
    G
    H
    I
    end
```
Sources: [modules/extensions.py:27-58](), [modules/extensions.py:126-192]()

## Hook Types (EXTENSION_MAP)

The framework uses a set of predefined hook names to call extension functions at specific points in the generation lifecycle.

| Hook Name | Purpose | Data Flow |
| :--- | :--- | :--- |
| `input_modifier` | Modifies the raw prompt or user input. | `string, state -> string` |
| `output_modifier` | Modifies the LLM response before display. | `string, state -> string` |
| `chat_input_modifier`| Modifies chat-specific input and visible text. | `text, visible_text, state -> (text, visible_text)` |
| `state_modifier` | Modifies UI parameters (sliders, checkboxes). | `state -> state` |
| `history_modifier` | Modifies the chat history before prompt generation. | `history -> history` |
| `tokenizer_modifier` | Modifies token IDs or embeddings. | `state, prompt, ids, embeds -> (prompt, ids, embeds)` |
| `logits_processor_modifier` | Injects custom `LogitsProcessor` classes. | `processor_list, input_ids -> processor_list` |
| `custom_generate_reply` | Replaces the core generation function. | Returns a generator function |

### Logic and Data Flow
Title: Generation Pipeline Extension Hooks
```mermaid
sequenceDiagram
    participant UI as "Gradio UI"
    participant EX as "Extension Framework"
    participant TG as "text_generation.py"
    participant MD as "Model/Backend"

    UI->>EX: _apply_state_modifier_extensions(state)
    EX->>TG: Modified State
    TG->>EX: _apply_chat_input_extensions(text, visible)
    EX->>TG: Modified Input
    TG->>EX: _apply_tokenizer_extensions(...)
    EX->>MD: Input IDs / Embeds
    MD->>EX: _apply_logits_processor_extensions(list)
    EX->>MD: Modified Logits
    MD->>TG: Raw Output String
    TG->>EX: _apply_string_extensions(output_modifier)
    EX->>UI: Final Rendered HTML/Text
```
Sources: [modules/extensions.py:87-171](), [extensions/example/script.py:40-102]()

## Writing a New Extension

A valid extension must contain a `script.py` file. It can optionally include a `requirements.txt` for dependencies and a `style.css` for UI styling.

### Required Structure
1.  **`params` dictionary**: Stores configuration. Keys are automatically prefixed with the extension name in `settings.yaml` [modules/extensions.py:21-22]().
2.  **`ui()` function**: Defines Gradio components to be injected into the UI [extensions/example/script.py:131-139]().
3.  **Hooks**: Implementation of any of the `_modifier` functions described above.

### Example: UI Injection
Extensions can add elements to the UI by defining a `ui()` function. This is typically used to create an `gr.Accordion` containing settings for the extension [extensions/silero_tts/script.py:186-203]().

```python
def ui():
    with gr.Accordion("My Extension"):
        activate = gr.Checkbox(value=params['activate'], label='Activate')
        activate.change(lambda x: params.update({"activate": x}), activate, None)
```

### Advanced Hook: Logits Processing
Extensions can influence token selection by appending a `LogitsProcessor` to the `processor_list` [extensions/example/script.py:86-93]().

```python
class MyLogits(LogitsProcessor):
    def __call__(self, input_ids, scores):
        # Modify scores (logits) here
        return scores

def logits_processor_modifier(processor_list, input_ids):
    processor_list.append(MyLogits())
    return processor_list
```

Sources: [extensions/example/script.py:21-38](), [extensions/example/script.py:86-93](), [modules/extensions.py:164-171]()

## Dependency Management

If an extension requires external Python packages, they should be listed in a `requirements.txt` file within the extension folder [extensions/google_translate/requirements.txt:1]().

If a `ModuleNotFoundError` occurs during loading, the framework provides instructions to the user on how to install the missing requirements using the `update_wizard` or manual `pip` commands [modules/extensions.py:59-73]().

## Implementation Details

### Parameter Mapping
The `apply_settings` function maps global settings to extension-local `params`. If `settings.yaml` contains a key like `silero_tts-speaker`, it will overwrite `params['speaker']` in the `silero_tts` extension [modules/extensions.py:16-24]().

### Custom CSS/JS
Extensions can inject global CSS or JS into the Gradio template via `custom_css()` and `custom_js()` hooks [modules/extensions.py:193-201](). These strings are concatenated from all active extensions and appended to the main UI [modules/extensions.py:194-196]().

Sources: [modules/extensions.py:16-25](), [modules/extensions.py:193-201](), [extensions/silero_tts/script.py:181-183]()

---

# Page: Built-in Extensions Reference

# Built-in Extensions Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/coqui_tts/script.py](extensions/coqui_tts/script.py)
- [extensions/long_replies/script.py](extensions/long_replies/script.py)
- [extensions/ngrok/README.md](extensions/ngrok/README.md)
- [extensions/ngrok/requirements.txt](extensions/ngrok/requirements.txt)
- [extensions/ngrok/script.py](extensions/ngrok/script.py)
- [extensions/sd_api_pictures/README.MD](extensions/sd_api_pictures/README.MD)
- [extensions/sd_api_pictures/script.py](extensions/sd_api_pictures/script.py)
- [extensions/send_pictures/script.py](extensions/send_pictures/script.py)
- [extensions/silero_tts/harvard_sentences.txt](extensions/silero_tts/harvard_sentences.txt)
- [extensions/silero_tts/requirements.txt](extensions/silero_tts/requirements.txt)
- [extensions/silero_tts/script.py](extensions/silero_tts/script.py)
- [extensions/silero_tts/style.css](extensions/silero_tts/style.css)
- [extensions/silero_tts/test_tts.py](extensions/silero_tts/test_tts.py)
- [extensions/silero_tts/tts_preprocessor.py](extensions/silero_tts/tts_preprocessor.py)
- [extensions/superbooga/chromadb.py](extensions/superbooga/chromadb.py)
- [extensions/superbooga/requirements.txt](extensions/superbooga/requirements.txt)
- [extensions/superbooga/script.py](extensions/superbooga/script.py)
- [extensions/superboogav2/chat_handler.py](extensions/superboogav2/chat_handler.py)
- [extensions/superboogav2/notebook_handler.py](extensions/superboogav2/notebook_handler.py)
- [extensions/superboogav2/script.py](extensions/superboogav2/script.py)
- [extensions/whisper_stt/readme.md](extensions/whisper_stt/readme.md)
- [extensions/whisper_stt/requirements.txt](extensions/whisper_stt/requirements.txt)
- [extensions/whisper_stt/script.js](extensions/whisper_stt/script.js)
- [extensions/whisper_stt/script.py](extensions/whisper_stt/script.py)
- [modules/extensions.py](modules/extensions.py)

</details>



The text-generation-webui ecosystem includes a variety of built-in extensions that enhance the core generation capabilities with multimodal support (TTS, STT, Image Generation), retrieval-augmented generation (RAG), and utility features like translation and UI customization. These extensions are managed by the internal extension framework which handles lifecycle hooks and UI injection.

## Extension Lifecycle and Hooks

Extensions are discovered in the `extensions/` or `user_data/extensions/` directories and loaded via `modules.extensions.load_extensions()` [modules/extensions.py:27-31](). Each extension can implement specific hook functions that the web UI calls at different stages of the generation and rendering process.

### Key Hook Types
| Hook Name | Purpose |
| :--- | :--- |
| `setup()` | Initialization logic called once when the extension is loaded [modules/extensions.py:53-54](). |
| `ui()` | Defines Gradio UI elements to be rendered in the "Extensions" tab or chat sidebar [modules/extensions.py:214-216](). |
| `input_modifier()` | Transforms the prompt before it is sent to the model [modules/extensions.py:87-114](). |
| `output_modifier()` | Post-processes the model's response before it is displayed [modules/extensions.py:87-114](). |
| `state_modifier()` | Modifies the generation parameters (the `state` dict) dynamically [modules/extensions.py:136-141](). |
| `history_modifier()` | Alters the chat history before it is used for prompt construction [modules/extensions.py:145-150](). |

**Sources:** `[modules/extensions.py:1-216]()`

---

## Audio Extensions (TTS & STT)

### Silero TTS & Coqui TTS
These extensions convert LLM text output into speech. Both implement `output_modifier` to intercept the response string and generate a `.wav` file, which is then embedded into the chat UI using an HTML `<audio>` tag.

**Silero TTS Implementation Detail:**
- Uses `torch.hub` to load models [extensions/silero_tts/script.py:53-63]().
- Supports SSML-like prosody for speed and pitch control [extensions/silero_tts/script.py:133-135]().
- Forces `state['stream'] = False` via `state_modifier` because audio generation requires the complete sentence [extensions/silero_tts/script.py:86-91]().

**Coqui TTS (XTTSv2) Implementation Detail:**
- Uses the `TTS` API to load the `xtts_v2` model [extensions/coqui_tts/script.py:64-67]().
- Includes a "Voice Preview" feature and a history converter to permanently replace audio tags with text [extensions/coqui_tts/script.py:94-105, 197-208]().

### Whisper STT
Enables voice input via the browser microphone.
- **Data Flow:** The frontend captures audio, converts it to base64, and sends it to the `auto_transcribe` function [extensions/whisper_stt/script.py:56-66]().
- **Processing:** Uses `pydub` to normalize audio to 16kHz mono [extensions/whisper_stt/script.py:41-44]() before passing it to the `openai-whisper` model [extensions/whisper_stt/script.py:50-52]().
- **UI Hijack:** If `auto_submit` is enabled, it uses an `input_hijack` pattern to inject the transcription directly into the chat reply wrapper [extensions/whisper_stt/script.py:63-65, 30-36]().

**Audio Extension Data Flow**
```mermaid
graph TD
    subgraph "Speech to Text (Whisper)"
        A["Browser Mic"] -->|JS Blob| B["auto_transcribe()"]
        B -->|Base64| C["do_stt()"]
        C -->|pydub| D["WHISPERMODEL.transcribe()"]
        D -->|Text| E["input_hijack"]
    end

    subgraph "Text to Speech (Silero/Coqui)"
        F["LLM Output"] --> G["output_modifier()"]
        G --> H["TTS Model.save_wav()"]
        H --> I["HTML <audio> Tag"]
        I --> J["Chat UI Display"]
    end
```
**Sources:** `[extensions/silero_tts/script.py:17-143]()`, `[extensions/coqui_tts/script.py:19-158]()`, `[extensions/whisper_stt/script.py:14-66]()`

---

## Image & Vision Extensions

### sd_api_pictures
Connects to a Stable Diffusion WebUI (Automatic1111) instance to generate images based on the LLM's descriptions.
- **Triggers:** Can be set to "Manual", "Immersive" (detects words like "send me a pic"), or "Always On" [extensions/sd_api_pictures/script.py:20-22, 94-99]().
- **VRAM Management:** Can automatically unload the LLM from VRAM to make room for SD, and vice versa, using the `/sdapi/v1/unload-checkpoint` and `/sdapi/v1/reload-checkpoint` endpoints [extensions/sd_api_pictures/script.py:46-78]().
- **Prompting:** Extracts descriptions from the LLM response and sends them to the SD API's `txt2img` endpoint [extensions/sd_api_pictures/script.py:132-162]().

### send_pictures
Allows users to upload images to the chat.
- Uses a `BlipProcessor` and `BlipForConditionalGeneration` to generate a text caption for the uploaded image [extensions/send_pictures/script.py:17-18, 30-33]().
- The caption is sent to the LLM so it "sees" the image, while the image itself is displayed in the chat history as a base64 encoded JPEG [extensions/send_pictures/script.py:36-44]().

**Sources:** `[extensions/sd_api_pictures/script.py:20-191]()`, `[extensions/send_pictures/script.py:12-59]()`

---

## Retrieval Augmented Generation (RAG)

### Superbooga & SuperboogaV2
These extensions implement RAG using ChromaDB to provide a pseudo-infinite context.

- **Implementation:** Uses `ChromaCollector` class to manage a local Chroma database [extensions/superbooga/chromadb.py:15-22]().
- **Embedding:** Uses `sentence-transformers/all-mpnet-base-v2` for generating vector embeddings [extensions/superbooga/chromadb.py:12]().
- **Data Ingestion:** Supports feeding raw text, files, or URLs (via `BeautifulSoup` and `download_urls`) into the database [extensions/superbooga/script.py:27-81]().
- **Retrieval Logic:** 
    - In **Instruct Mode**, it queries the database for chunks similar to the user's input and appends them as context [extensions/superbooga/script.py:102-105]().
    - In **Chat Mode**, it performs a "time-weighted" query of previous chat exchanges to bring relevant past history back into the current context window [extensions/superbooga/script.py:123-134, 58-62]().

**RAG Architecture Diagram**
```mermaid
graph TD
    subgraph "Data Ingestion"
        URL["URLs/Files"] -->|BS4/LXML| TEXT["Raw Text"]
        TEXT -->|Chunking| CHUNKS["Data Chunks"]
        CHUNKS -->|Embedder| CDB[("ChromaDB Collection")]
    end

    subgraph "Inference Flow"
        INPUT["User Input"] -->|Query| CDB
        CDB -->|Similarity Search| RES["Relevant Chunks"]
        RES -->|Time Weighting| SORTED["Sorted Context"]
        SORTED -->|Injection| PROMPT["Final LLM Prompt"]
    end
```
**Sources:** `[extensions/superbooga/script.py:13-162]()`, `[extensions/superbooga/chromadb.py:12-83]()`

---

## Utility Extensions

| Extension | Description | Key Functions |
| :--- | :--- | :--- |
| **google_translate** | Translates input to English and output back to a target language. | `input_modifier`, `output_modifier` |
| **character_bias** | Injects a hidden string at the end of the prompt to bias the model's personality. | `input_modifier` |
| **long_replies** | Forces the model to keep generating by appending "Continue" to the prompt automatically. | `state_modifier` |
| **ngrok** | Creates a secure tunnel to expose the local web UI to the internet. | `setup` |
| **perplexity_colors** | Colors the background of generated tokens based on their logprobs (if available). | `custom_js` |

**Sources:** `[modules/extensions.py:80-114]()`, `[extensions/long_replies/script.py]()`, `[extensions/ngrok/script.py]()`

---

# Page: Training & Evaluation

# Training & Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/05 - Training Tab.md](docs/05 - Training Tab.md)
- [modules/evaluate.py](modules/evaluate.py)
- [modules/training.py](modules/training.py)
- [user_data/training/datasets/example_messages.json](user_data/training/datasets/example_messages.json)
- [user_data/training/datasets/example_sharegpt.json](user_data/training/datasets/example_sharegpt.json)
- [user_data/training/datasets/example_text.json](user_data/training/datasets/example_text.json)
- [user_data/training/datasets/put-trainer-datasets-here.txt](user_data/training/datasets/put-trainer-datasets-here.txt)

</details>



The **Training & Evaluation** subsystem provides a comprehensive pipeline for fine-tuning Large Language Models using Low-Rank Adaptation (LoRA) and assessing model performance through perplexity metrics. This system is designed to work primarily with the `Transformers` backend, leveraging the PEFT (Parameter-Efficient Fine-Tuning) library for adapter management and the Hugging Face `Trainer` API for the execution of training loops [modules/training.py:29-30]().

### High-Level Architecture

The training and evaluation logic is partitioned into two primary modules:
1.  `modules/training.py`: Manages the UI, configuration state, and the threaded execution of the LoRA training lifecycle [modules/training.py:36-40]().
2.  `modules/evaluate.py`: Implements the sliding-window perplexity evaluator and manages the persistence of evaluation results to `evaluations.csv` [modules/evaluate.py:14-24]().

### Training & Evaluation Data Flow
This diagram illustrates the relationship between the UI components, the dataset files, and the core processing functions.

**System to Code Entity Mapping**
| System Component | Code Entity |
| :--- | :--- |
| **Training UI** | `modules/training.py:create_ui()` |
| **Training Engine** | `modules/training.py:do_train()` |
| **Evaluation Engine** | `modules/evaluate.py:calculate_perplexity()` |
| **Dataset Storage** | `user_data/training/datasets/` |
| **Result Logging** | `user_data/logs/evaluations.csv` |

```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        A["Dataset JSON/TXT"]
        B["Training Hyperparameters"]
        C["Model Selection"]
    end

    subgraph "Code Entity Space (modules/)"
        D["training.py:do_train()"]
        E["evaluate.py:calculate_perplexity()"]
        F["models.py:reload_model()"]
    end

    subgraph "Storage & Artifacts"
        G["loras/ (Adapters)"]
        H["logs/evaluations.csv"]
    end

    A --> D
    A --> E
    B --> D
    C --> F
    F --> D
    F --> E
    D --> G
    E --> H
```

---

## LoRA Training Pipeline

The training pipeline allows users to create task-specific adapters without modifying the base model weights. It supports multiple dataset formats, including **ShareGPT**, **OpenAI Messages**, and **Raw Text** [docs/05 - Training Tab.md:40-81]().

Key features include:
*   **Target Module Selection**: Users can target specific layers (e.g., `q_proj`, `v_proj`) or use the `all-linear` mode to target every linear layer except the output head [modules/training.py:55-72]().
*   **Checkpoint Management**: Training can be interrupted and resumed from checkpoints, preserving the optimizer and scheduler state [docs/05 - Training Tab.md:13-18]().
*   **Instruction Masking**: For instruction-based datasets, the system automatically masks user prompts to ensure the model only learns from the assistant's responses [docs/05 - Training Tab.md:34]().

For a deep dive into the training lifecycle, dataset preprocessing, and VRAM optimization, see [LoRA Training Pipeline](#8.1).

---

## Perplexity Evaluation

Perplexity is the primary metric used by the web UI to quantify how well a model predicts a given dataset. A lower perplexity indicates the model is more "certain" about the text [docs/05 - Training Tab.md:113-117]().

The evaluator uses a **sliding-window** approach to calculate the Negative Log-Likelihood (NLL) across long documents, ensuring that context is preserved even when the dataset exceeds the model's maximum sequence length [modules/evaluate.py:101-124]().

### Evaluation Lifecycle
This diagram traces the execution of a perplexity calculation from dataset loading to result persistence.

```mermaid
sequenceDiagram
    participant UI as "Gradio UI"
    participant EVAL as "evaluate.py:calculate_perplexity()"
    participant MODEL as "shared.model"
    participant LOG as "evaluations.csv"

    UI->>EVAL: Trigger with (models, dataset, stride)
    loop For each Model
        EVAL->>MODEL: Load Model & Tokenizer
        EVAL->>EVAL: Tokenize Dataset
        loop Sliding Window
            EVAL->>MODEL: Forward Pass (compute loss)
            MODEL-->>EVAL: neg_log_likelihood
        end
        EVAL->>EVAL: Compute mean(NLL) and exp()
        EVAL->>LOG: save_past_evaluations()
        EVAL-->>UI: Yield Markdown Table
    end
```

For details on the NLL computation, multi-model comparison, and the evaluation table UI, see [Perplexity Evaluation](#8.2).

---
**Sources:**
* [modules/training.py:1-100]()
* [modules/evaluate.py:1-166]()
* [docs/05 - Training Tab.md:1-121]()

---

# Page: LoRA Training Pipeline

# LoRA Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/05 - Training Tab.md](docs/05 - Training Tab.md)
- [modules/evaluate.py](modules/evaluate.py)
- [modules/training.py](modules/training.py)
- [user_data/training/datasets/example_messages.json](user_data/training/datasets/example_messages.json)
- [user_data/training/datasets/example_sharegpt.json](user_data/training/datasets/example_sharegpt.json)
- [user_data/training/datasets/example_text.json](user_data/training/datasets/example_text.json)
- [user_data/training/datasets/put-trainer-datasets-here.txt](user_data/training/datasets/put-trainer-datasets-here.txt)

</details>



The LoRA (Low-Rank Adaptation) training pipeline in `text-generation-webui` provides a streamlined interface for fine-tuning Large Language Models using the PEFT (Parameter-Efficient Fine-Tuning) library. It supports multiple dataset formats, automated label masking for instruction tuning, and integrated checkpoint management.

## Pipeline Overview

The training process is managed by `modules/training.py`. It orchestrates the transition from raw data to a functional LoRA adapter through a series of validation, preprocessing, and execution steps.

### Training Flow: From UI to Adapter
The following diagram illustrates the data flow from the User Interface through the preprocessing logic into the HuggingFace `Trainer`.

**Training Data Flow & Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        UI_START["'Start LoRA Training' Button"]
        UI_PARAMS["Training Parameters (LR, Rank, Epochs)"]
        UI_DATASET["Dataset Selection (JSON/Text)"]
    end

    subgraph "Code Entity Space (modules/training.py)"
        FUNC_TRAIN["do_train()"]
        FUNC_VALIDATE["validate_training_settings()"]
        FUNC_RELOAD["reload_model()"]
        
        subgraph "Data Preparation"
            DP_JSON["ds_format_to_list()"]
            DP_TOKENIZE["tokenize_and_mask_instruction_ds()"]
            DP_TEXT["tokenize_text_ds()"]
        end

        subgraph "Execution"
            HF_CONFIG["peft.LoraConfig"]
            HF_TRAINER["transformers.Trainer"]
            HF_SAVE["trainer.save_model()"]
        end
    end

    UI_START --> FUNC_TRAIN
    UI_PARAMS --> FUNC_VALIDATE
    UI_DATASET --> DP_JSON
    
    FUNC_TRAIN --> FUNC_VALIDATE
    FUNC_VALIDATE --> FUNC_RELOAD
    FUNC_RELOAD --> DP_JSON
    
    DP_JSON --> DP_TOKENIZE
    DP_JSON --> DP_TEXT
    
    DP_TOKENIZE --> HF_TRAINER
    DP_TEXT --> HF_TRAINER
    HF_CONFIG --> HF_TRAINER
    
    HF_TRAINER --> HF_SAVE
```
**Sources:** [modules/training.py:36-120](), [modules/training.py:360-400](), [docs/05 - Training Tab.md:5-11]()

---

## Model Validation and Dirty-Reload

Before training begins, the system performs a "dirty-reload" check. Training requires a clean base model loaded via the **Transformers** backend without any existing LoRA adapters applied [docs/05 - Training Tab.md:7-11]().

1.  **Validation**: The function `validate_training_settings` ensures the model is compatible (e.g., not a `llama.cpp` model) and that the output directory is valid [modules/training.py:403-450]().
2.  **State Reset**: If the model currently has LoRAs loaded, or if the user requests a fresh start, `reload_model()` is called to clear the VRAM and re-initialize the base weights [modules/training.py:530-545]().
3.  **PEFT Integration**: The model is prepared for training using `prepare_model_for_kbit_training` if 4-bit/8-bit quantization is active [modules/training.py:650-660]().

**Sources:** [modules/training.py:403-450](), [modules/training.py:530-545](), [docs/05 - Training Tab.md:7-11]()

---

## Dataset Preprocessing

The pipeline supports three primary data formats, handled by `ds_format_to_list()` [modules/training.py:236-260]().

### 1. ShareGPT / OpenAI JSON
These formats are used for instruction fine-tuning. The system uses the model's `apply_chat_template()` to ensure the training data matches the model's expected prompt format [docs/05 - Training Tab.md:27-35]().

*   **Label Masking**: In `tokenize_and_mask_instruction_ds`, the system masks the "User" and "System" parts of the conversation. Only the "Assistant" responses contribute to the loss calculation [modules/training.py:270-310]().
*   **Multi-turn**: Conversations are processed as single sequences where the loss is only calculated on the response tokens [docs/05 - Training Tab.md:35-36]().

### 2. Raw Text Dataset
For pretraining or domain adaptation, the "Text Dataset" tab processes raw strings.
*   **Concatenation**: Documents are joined (optionally with EOS tokens) and split into chunks defined by `Cutoff Length` [docs/05 - Training Tab.md:83-86]().
*   **Sliding Window**: The `Stride Length` parameter allows for overlapping chunks, providing the model with more context across boundaries [docs/05 - Training Tab.md:87-88]().

| Format | File Pattern | Processing Function | Key Fields |
| :--- | :--- | :--- | :--- |
| **ShareGPT** | `.json` | `tokenize_and_mask_instruction_ds` | `conversations`, `from`, `value` |
| **OpenAI** | `.json` | `tokenize_and_mask_instruction_ds` | `messages`, `role`, `content` |
| **Raw Text** | `.json` | `tokenize_text_ds` | `text` |

**Sources:** [modules/training.py:236-310](), [docs/05 - Training Tab.md:40-88](), [user_data/training/datasets/example_sharegpt.json:1-10]()

---

## LoRA Configuration and Target Modules

The `LoraConfig` determines which layers of the transformer architecture are modified.

*   **Target All Linear**: When `all_linear` is enabled, the pipeline automatically identifies all `nn.Linear` modules (except `lm_head`) to maximize learning capacity [modules/training.py:57-58](), [docs/05 - Training Tab.md:91-92]().
*   **Manual Selection**: Users can target specific projections: `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `down_proj`, and `up_proj` [modules/training.py:60-72]().
*   **Rank and Alpha**: `lora_rank` (dimension) and `lora_alpha` (scaling) control the adapter's complexity. A common practice is setting `alpha = 2 * rank` [modules/training.py:76-77]().

**Sources:** [modules/training.py:55-77](), [docs/05 - Training Tab.md:91-94]()

---

## Execution and Interrupt Handling

Training runs in a separate thread to prevent blocking the Gradio UI [modules/training.py:365-375]().

### The Trainer Loop
The pipeline utilizes the HuggingFace `Trainer` class. Key parameters include:
*   **Gradient Accumulation**: Calculated as `batch_size / micro_batch_size` [modules/training.py:78-79]().
*   **Gradient Checkpointing**: Enabled by default to save VRAM by recomputing activations during the backward pass [docs/05 - Training Tab.md:103-104]().
*   **Optimizer**: Supports `adamw_torch`, `adamw_bnb_8bit` (for lower VRAM), and `adafactor` [modules/training.py:93]().

### Interrupt Handling
The global variable `WANT_INTERRUPT` is used to signal a graceful stop [modules/training.py:30]().
*   The `ToolboxCallback` class (a `TrainerCallback` subclass) checks this flag at the end of every step [modules/training.py:320-335]().
*   If `WANT_INTERRUPT` is true, it calls `control.should_training_stop = True`, allowing the trainer to save the current state before exiting [modules/training.py:330-335]().

**Sources:** [modules/training.py:30-35](), [modules/training.py:320-335](), [modules/training.py:680-720]()

---

## Checkpoint and Adapter Persistence

Training results are stored in `loras/<lora_name>/`.

1.  **Intermediate Checkpoints**: If `save_steps` > 0, the trainer saves full optimizer and scheduler states in subdirectories (e.g., `checkpoint-500`) [modules/training.py:83-84]().
2.  **Resuming**: If `always_override` is unchecked and a checkpoint exists, the pipeline automatically resumes training from the latest step [docs/05 - Training Tab.md:15-18]().
3.  **Final Output**: Upon completion, `trainer.save_model()` writes the `adapter_config.json` and `adapter_model.bin` (or `.safetensors`) to the root of the LoRA folder [modules/training.py:750-760]().
4.  **Metadata**: The training parameters are saved to a `training_parameters.yaml` file within the LoRA folder for future reference or parameter copying [modules/training.py:765-775]().

**Sources:** [modules/training.py:83-84](), [modules/training.py:750-775](), [docs/05 - Training Tab.md:13-18]()

---

# Page: Perplexity Evaluation

# Perplexity Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/05 - Training Tab.md](docs/05 - Training Tab.md)
- [modules/evaluate.py](modules/evaluate.py)
- [modules/training.py](modules/training.py)
- [user_data/training/datasets/example_messages.json](user_data/training/datasets/example_messages.json)
- [user_data/training/datasets/example_sharegpt.json](user_data/training/datasets/example_sharegpt.json)
- [user_data/training/datasets/example_text.json](user_data/training/datasets/example_text.json)
- [user_data/training/datasets/put-trainer-datasets-here.txt](user_data/training/datasets/put-trainer-datasets-here.txt)

</details>



The Perplexity Evaluation system provides a standardized way to measure the performance of different models and LoRA adapters using Negative Log-Likelihood (NLL). It implements a sliding-window computation method to handle long datasets within the constraints of a model's maximum context length.

## Overview of the Evaluation Pipeline

The evaluation process is centered around the `calculate_perplexity` generator. It automates the loading of models, tokenization of datasets, and the mathematical computation of perplexity. Results are persisted to a local CSV file, allowing for multi-model comparisons over time.

### System Data Flow

The following diagram illustrates how the evaluation request flows from the Gradio UI through the evaluation logic to the underlying model backends.

**Diagram: Evaluation Request Pipeline**
```mermaid
graph TD
    subgraph "Gradio UI (modules/training.py)"
        UI_TAB["Training Tab"] --> EVAL_SUBTAB["Perplexity Evaluation Sub-tab"]
        EVAL_SUBTAB --> START_BTN["'Start' Button Click"]
    end

    subgraph "Logic Layer (modules/evaluate.py)"
        START_BTN --> CALC_PPL["calculate_perplexity()"]
        CALC_PPL --> DATA_LOAD["load_dataset() / open()"]
        CALC_PPL --> MODEL_MGMT["load_model() / unload_model()"]
        CALC_PPL --> SLIDING_WINDOW["Sliding Window Loop"]
    end

    subgraph "Inference Space (modules/models.py)"
        MODEL_MGMT --> SHARED_MODEL["shared.model"]
        SLIDING_WINDOW --> FORWARD_PASS["shared.model(input_ids, labels)"]
    end

    subgraph "Persistence"
        FORWARD_PASS --> ADD_ENTRY["add_entry_to_past_evaluations()"]
        ADD_ENTRY --> CSV_FILE["user_data/logs/evaluations.csv"]
    end
```
**Sources:** [modules/training.py:38-40](), [modules/evaluate.py:34-133](), [modules/evaluate.py:136-150]()

## Core Implementation: calculate_perplexity

The `calculate_perplexity` function is a generator that yields status updates to the UI while performing the evaluation.

### Dataset Loading
The system supports three built-in datasets via the `datasets` library and custom text files:
*   **wikitext**: Loads `wikitext-2-raw-v1` (test split) [modules/evaluate.py:58-60]().
*   **ptb**: Loads `penn_treebank` (validation split) [modules/evaluate.py:61-63]().
*   **ptb_new**: Loads `penn_treebank` (test split) [modules/evaluate.py:64-66]().
*   **Custom**: Reads `.txt` files from `user_data/training/datasets/` [modules/evaluate.py:67-69]().

### Model Management
For each model in the evaluation list, the system:
1.  Checks if the evaluation was already performed via `is_in_past_evaluations` [modules/evaluate.py:72-75]().
2.  If the model is not the "current model", it triggers a reload using `unload_model()` and `load_model()` [modules/evaluate.py:83-84]().
3.  Updates global state using `get_model_metadata()` and `update_model_parameters()` to ensure the backend is configured correctly for that specific model [modules/evaluate.py:80-82]().

### Sliding-Window Computation
To compute perplexity for sequences longer than the model's `max_length`, the evaluator uses a sliding window defined by a `stride` [modules/evaluate.py:103-122]().

**Diagram: Sliding Window Logic**
```mermaid
sequenceDiagram
    participant E as calculate_perplexity
    participant T as Tokenizer
    participant M as shared.model
    
    E->>T: encode(text)
    T-->>E: encodings (seq_len)
    
    loop for begin_loc in range(0, seq_len, stride)
        E->>E: Calculate end_loc (min begin+max_length, seq_len)
        E->>E: Calculate trg_len (end_loc - prev_end_loc)
        E->>E: Mask target_ids (set non-target to -100)
        E->>M: forward(input_ids, labels=target_ids)
        M-->>E: outputs.loss (Negative Log-Likelihood)
        E->>E: append NLL to list
    end
    
    E->>E: torch.exp(mean(nlls))
    Note over E: Result = Perplexity
```
**Sources:** [modules/evaluate.py:92-124]()

## Result Persistence and UI

Evaluations are stored in a centralized CSV file to facilitate comparison between different models or LoRA configurations.

### Data Storage
The file is located at `user_data/logs/evaluations.csv` [modules/evaluate.py:15-16](). It tracks the following fields:
*   **Model**: The base model name [modules/evaluate.py:139]().
*   **LoRAs**: A comma-separated list of active LoRAs [modules/evaluate.py:140]().
*   **Dataset**: The name of the evaluation dataset [modules/evaluate.py:141]().
*   **Perplexity**: The final exponential of the mean NLL [modules/evaluate.py:142]().
*   **stride/max_length**: The hyperparameters used during the run [modules/evaluate.py:143-144]().

### Evaluation Table
The UI displays these results in a sorted table via `generate_markdown_table()`, which sorts entries by Dataset, Stride, and then Perplexity (ascending) to highlight the best-performing models [modules/evaluate.py:163-166]().

| Function | Role |
| :--- | :--- |
| `load_past_evaluations` | Reads the CSV into a Pandas DataFrame on startup [modules/evaluate.py:14-20](). |
| `save_past_evaluations` | Writes the updated DataFrame back to disk [modules/evaluate.py:26-31](). |
| `is_in_past_evaluations` | Prevents redundant computations for identical parameters [modules/evaluate.py:151-160](). |

**Sources:** [modules/evaluate.py:14-31](), [modules/evaluate.py:136-166]()

---

# Page: Image Generation

# Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Image Generation Tutorial.md](docs/Image Generation Tutorial.md)
- [modules/api/images.py](modules/api/images.py)
- [modules/image_models.py](modules/image_models.py)
- [modules/reasoning.py](modules/reasoning.py)
- [modules/tool_parsing.py](modules/tool_parsing.py)
- [modules/ui_image_generation.py](modules/ui_image_generation.py)
- [user_data/image_models/place-your-models-here.txt](user_data/image_models/place-your-models-here.txt)

</details>



The image generation subsystem in `text-generation-webui` provides a dedicated interface and API for local text-to-image synthesis using the `diffusers` library. It supports modern high-performance models like `Z-Image-Turbo`, featuring advanced quantization, VRAM optimization, and integration with the LLM backend for prompt enhancement.

### Core Components

The system is divided into three primary functional areas: model management, the generation pipeline, and the user interface.

1.  **Model Management**: Handled via `modules/image_models.py`, this layer manages the lifecycle of `DiffusionPipeline` objects, including loading with 4-bit/8-bit quantization and CPU offloading for low-VRAM environments [modules/image_models.py:80-157]().
2.  **Generation Pipeline**: The `generate()` function in `modules/ui_image_generation.py` serves as the central orchestrator, handling batching, seed resolution, and progress updates [modules/ui_image_generation.py:446-565]().
3.  **API Surface**: An OpenAI-compatible endpoint `/v1/images/generations` allows external applications to trigger generations using the currently loaded model [modules/api/images.py:16-74]().

### Natural Language to Code Mapping

The following diagrams illustrate how high-level user actions and concepts map to specific code entities within the image generation subsystem.

**Model Loading and Pipeline Setup**
```mermaid
graph TD
    User["User selects 'Load'"] --> LoadFunc["load_image_model() in modules/image_models.py"]
    LoadFunc --> Quant["get_quantization_config()"]
    Quant --> BnB["BitsAndBytesConfig"]
    Quant --> TAO["TorchAoConfig"]
    LoadFunc --> Diffusers["DiffusionPipeline.from_pretrained()"]
    Diffusers --> Shared["shared.image_model (Singleton)"]
    
    subgraph "Natural Language Space"
    User
    end
    
    subgraph "Code Entity Space"
    LoadFunc
    Quant
    Shared
    end
```
*Sources: [modules/image_models.py:8-61](), [modules/image_models.py:80-157]()*

**Generation Flow and Metadata Persistence**
```mermaid
graph TD
    Prompt["User Prompt"] --> Gen["generate() in modules/ui_image_generation.py"]
    Gen --> LLMVar["apply_llm_prompt_variations()"]
    LLMVar --> Pipe["shared.image_model() call"]
    Pipe --> Save["save_generated_images()"]
    Save --> Meta["build_generation_metadata()"]
    Meta --> PNG["PIL.PngImagePlugin.PngInfo (tEXt chunk)"]
    
    subgraph "Natural Language Space"
    Prompt
    end
    
    subgraph "Code Entity Space"
    Gen
    LLMVar
    Save
    Meta
    PNG
    end
```
*Sources: [modules/ui_image_generation.py:120-132](), [modules/ui_image_generation.py:135-161](), [modules/ui_image_generation.py:446-565]()*

### Key Features

| Feature | Implementation Detail |
| :--- | :--- |
| **Quantization** | Supports `bnb-4bit`, `bnb-8bit`, and `torchao` (int8wo, fp4, float8wo) [modules/image_models.py:8-61](). |
| **Aspect Ratio** | Presets (1:1, 16:9, etc.) with logic to round dimensions to 16-pixel steps [modules/ui_image_generation.py:23-29](), [modules/ui_image_generation.py:51-52](). |
| **Metadata** | Settings like prompt, seed, and model name are embedded into PNG `tEXt` chunks [modules/ui_image_generation.py:144-158](). |
| **LLM Variations** | Uses the currently loaded LLM to rewrite and expand prompts for increased creativity [modules/ui_image_generation.py:381-443](). |
| **Gallery** | A paginated Gradio gallery with a local cache for viewing historical outputs [modules/ui_image_generation.py:213-255](). |

### Sub-Pages

For detailed technical breakdowns of the image generation subsystems, refer to the following child pages:

*   **[Image Model Loading & Pipeline](#9.1)**: Details on `load_image_model()`, specific pipeline variants (`ZImage`, `QwenImage`), and memory management strategies like `cpu_offload` and `torch.compile`.
*   **[Image Generation UI & Gallery](#9.2)**: Exploration of the Gradio interface, including the `Send-to-Generate` workflow, metadata extraction from existing images, and the implementation of the paginated image history gallery.

### API Integration

The system exposes an OpenAI-compatible `/v1/images/generations` endpoint. This endpoint requires an image model to be pre-loaded via the UI [modules/api/images.py:23-24](). It translates incoming JSON requests into the internal `state` format required by the `generate()` pipeline and returns base64-encoded PNGs containing full generation metadata [modules/api/images.py:29-74]().

*Sources: [modules/api/images.py:1-81](), [docs/Image Generation Tutorial.md:79-98]()*

---

# Page: Image Model Loading & Pipeline

# Image Model Loading & Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/api/images.py](modules/api/images.py)
- [modules/image_models.py](modules/image_models.py)
- [modules/reasoning.py](modules/reasoning.py)
- [modules/tool_parsing.py](modules/tool_parsing.py)
- [modules/ui_image_generation.py](modules/ui_image_generation.py)

</details>



The image generation subsystem in `text-generation-webui` leverages the Hugging Face `diffusers` library to provide a flexible interface for local image synthesis. It supports automated pipeline detection, various quantization methods for VRAM optimization, and integrated metadata management for generated assets.

## Model Loading Implementation

The primary entry point for initializing an image model is the `load_image_model()` function. This function abstracts the complexities of `diffusers` pipeline selection and hardware optimization.

### Key Loading Steps
1.  **Path Resolution**: The model name is resolved to a local directory path within the configured image models directory [modules/image_models.py:103]().
2.  **Quantization Configuration**: Based on the `quant_method` argument, a `PipelineQuantizationConfig` is generated to apply bit-depth reductions to both the `transformer` and `text_encoder` components [modules/image_models.py:10-61]().
3.  **Pipeline Initialization**: `DiffusionPipeline.from_pretrained()` is used to automatically detect and load the appropriate class (e.g., `StableDiffusionPipeline`, `ZImagePipeline`, or `QwenImagePipeline`) [modules/image_models.py:120-123]().
4.  **Hardware Optimization**:
    *   **Dtype Mapping**: Supports `bfloat16` and `float16` for reduced memory footprint [modules/image_models.py:100-101]().
    *   **Attention Backend**: Optionally sets the attention mechanism to `flash` for compatible hardware [modules/image_models.py:133-138]().
    *   **CPU Offloading**: If `cpu_offload` is enabled, `enable_model_cpu_offload()` is called to move model components to system RAM when not in active use [modules/image_models.py:149-150]().
    *   **Compilation**: Uses `torch.compile` on the transformer/unet modules for optimized execution speed after an initial slow run [modules/image_models.py:141-147]().

### Quantization Options
The system utilizes `bitsandbytes` and `torchao` via `diffusers` to support the following quantization methods:

| Method | Implementation Class | Target Modules |
| :--- | :--- | :--- |
| `bnb-8bit` | `DiffusersBnBConfig` | transformer, text_encoder |
| `bnb-4bit` | `DiffusersBnBConfig` (NF4) | transformer, text_encoder |
| `torchao-int8wo` | `TorchAoConfig` (int8wo) | transformer, text_encoder |
| `torchao-fp4` | `TorchAoConfig` (fp4_e2m1) | transformer, text_encoder |
| `torchao-float8wo` | `TorchAoConfig` (float8wo) | transformer, text_encoder |

Sources: [modules/image_models.py:8-61](), [modules/image_models.py:80-161]()

## Data Flow: Model Loading & Pipeline Selection

The following diagram illustrates the relationship between the UI/API request and the underlying `diffusers` pipeline management.

**Image Model Lifecycle**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / API Request"]
    end

    subgraph "Code Entity Space"
        UI_IMG["modules/ui_image_generation.py"]
        API_IMG["modules/api/images.py"]
        IMG_MOD["modules/image_models.py"]
        SHARED["modules/shared.py"]
        DIFF["diffusers.DiffusionPipeline"]

        UserPrompt -->|Trigger Load| UI_IMG
        UI_IMG -->|load_image_model| IMG_MOD
        API_IMG -->|Check shared.image_model| SHARED
        
        IMG_MOD -->|get_quantization_config| IMG_MOD
        IMG_MOD -->|from_pretrained| DIFF
        DIFF -->|Returns Pipeline Instance| SHARED
        
        SHARED -->|image_model| PipelineInstance["Loaded Pipeline (ZImage/QwenImage/SD)"]
        IMG_MOD -->|get_pipeline_type| PipelineType["Pipeline Variant String"]
        PipelineType -->|Stored in| SHARED
    end
```
Sources: [modules/image_models.py:64-77](), [modules/image_models.py:152-154](), [modules/api/images.py:23-24]()

## Pipeline Variants

The loader tracks the specific variant of the loaded pipeline to handle architectural differences in generation logic.

*   **ZImagePipeline**: Detected when the pipeline class name is `ZImagePipeline` [modules/image_models.py:72-73]().
*   **QwenImagePipeline**: Detected when the pipeline class name is `QwenImagePipeline` [modules/image_models.py:74-75]().
*   **Standard Diffusers**: Default fallback for standard Stable Diffusion or Flux pipelines [modules/image_models.py:76-77]().

The detected type is stored in `shared.image_pipeline_type` and used by the generation logic to route parameters correctly [modules/image_models.py:154]().

## VRAM & Resource Management

Efficient resource handling is critical for running image models alongside LLMs.

### Unloading
The `unload_image_model()` function is responsible for cleaning up resources:
1.  Deletes the reference in `shared.image_model` [modules/image_models.py:169-170]().
2.  Resets metadata strings to 'None' or `None` [modules/image_models.py:171-172]().
3.  Calls `clear_torch_cache()` (which triggers `torch.cuda.empty_cache()`) to ensure the GPU memory is actually released to the OS/other processes [modules/image_models.py:174-175]().

### Global State
The `modules/shared.py` singleton maintains the active state:
*   `shared.image_model`: The actual `diffusers` pipeline object [modules/image_models.py:152]().
*   `shared.image_model_name`: The string identifier of the loaded model [modules/image_models.py:153]().
*   `shared.image_pipeline_type`: The variant (zimage, qwenimage, unknown) [modules/image_models.py:154]().

Sources: [modules/image_models.py:164-178](), [modules/shared.py]()

## Integration with Generation Pipeline

When an image is generated, the pipeline utilizes the loaded model and its specific configuration.

**Inference Data Flow**
```mermaid
graph LR
    subgraph "Input Processing"
        ST["State Dict (Width, Height, Steps)"]
        PR["Prompt / Neg Prompt"]
    end

    subgraph "Execution: modules/ui_image_generation.py"
        GEN["generate() Generator"]
        META["build_generation_metadata()"]
        SAVE["save_generated_images()"]
    end

    subgraph "Backend: modules/shared.py"
        PIPE["shared.image_model"]
    end

    ST & PR --> GEN
    GEN -->|Call| PIPE
    PIPE -->|PIL Images| GEN
    GEN --> META
    META -->|JSON| SAVE
    SAVE -->|PNG + tEXt Chunk| Disk[("image_outputs/")]
```
Sources: [modules/ui_image_generation.py:120-132](), [modules/ui_image_generation.py:135-161](), [modules/api/images.py:44-47]()

---

# Page: Image Generation UI & Gallery

# Image Generation UI & Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Image Generation Tutorial.md](docs/Image Generation Tutorial.md)
- [modules/api/images.py](modules/api/images.py)
- [modules/image_models.py](modules/image_models.py)
- [modules/reasoning.py](modules/reasoning.py)
- [modules/tool_parsing.py](modules/tool_parsing.py)
- [modules/ui_image_generation.py](modules/ui_image_generation.py)

</details>



The Image Generation subsystem provides a Gradio-based interface for interacting with `diffusers` models. It supports a complete workflow from parameter configuration and batch generation to metadata-enriched storage and a paginated history gallery.

## UI Components and Data Flow

The interface is divided into two primary areas: the **Generate** tab for active creation and the **Gallery** tab for reviewing past outputs.

### Generation Controls
The UI provides granular control over the diffusion process:
*   **Batch Controls**: Users can specify `image_batch_count` (sequential runs) and `image_batch_size` (parallel images per run) [modules/ui_image_generation.py:270-271]().
*   **Dimension Management**: Resolution is managed via `image_width` and `image_height`. A helper function `round_to_step` ensures dimensions are multiples of 16 (defined as `STEP`) [modules/ui_image_generation.py:31, 51-52]().
*   **Aspect Ratio Presets**: The `ASPECT_RATIOS` dictionary defines common ratios like "16:9 Cinema" and "9:16 Mobile" [modules/ui_image_generation.py:23-29](). Selecting a preset dynamically updates the height/width via `update_height_from_width` or `update_width_from_height` [modules/ui_image_generation.py:82-101]().
*   **Seed Management**: Supports fixed seeds or random generation (using `-1`). The actual seed used is resolved and stored in the image metadata [modules/ui_image_generation.py:120-132]().

### Image Gallery & Cache
The gallery provides a paginated view of images stored in `user_data/image_outputs/` [modules/ui_image_generation.py:217]().
*   **Caching**: To ensure performance, image paths are stored in `_image_cache`. The cache is refreshed if more than 2 seconds have passed since the last update or if a `force_refresh` is triggered [modules/ui_image_generation.py:47, 213-224]().
*   **Pagination**: Images are displayed in sets of 32 (`IMAGES_PER_PAGE`) [modules/ui_image_generation.py:32](). The UI includes "First", "Prev", "Next", and "Last" navigation buttons [modules/ui_image_generation.py:284-287]().

### Natural Language to Code Mapping (UI Entities)

The following diagram maps the logical UI components to their implementation functions and state variables.

**UI Component to Code Mapping**
```mermaid
graph TD
    subgraph "Gradio UI (Generate Tab)"
        A["Prompt Input"] --> B["image_prompt (state)"]
        C["Generate Button"] --> D["generate() function"]
        E["Aspect Ratio Dropdown"] --> F["apply_aspect_ratio()"]
        G["Dimensions Sliders"] --> H["round_to_step()"]
    end

    subgraph "Backend Logic (modules/ui_image_generation.py)"
        D --> I["build_generation_metadata()"]
        D --> J["save_generated_images()"]
        J --> K["PNG tEXt Chunk"]
    end

    subgraph "Gallery Tab"
        L["Gallery Grid"] --> M["get_all_history_images()"]
        M --> N["_image_cache"]
        O["Send to Generate"] --> P["read_image_metadata()"]
        P --> B
    end
```
Sources: [modules/ui_image_generation.py:23-48](), [modules/ui_image_generation.py:51-101](), [modules/ui_image_generation.py:120-161](), [modules/ui_image_generation.py:213-224]().

---

## Metadata and Persistence

The system embeds generation parameters directly into the output PNG files using the `tEXt` chunk [modules/ui_image_generation.py:155]().

### PNG Metadata (tEXt Chunk)
When an image is saved, the `save_generated_images` function creates a JSON string containing the prompt, negative prompt, dimensions, steps, seed, CFG scale, and model name [modules/ui_image_generation.py:135-161](). This is stored under the key `image_gen_settings` [modules/ui_image_generation.py:155]().

### Send-to-Generate Feature
The Gallery includes a "Send to Generate" button that closes the loop:
1.  `read_image_metadata(image_path)` extracts the JSON from the PNG [modules/ui_image_generation.py:164-177]().
2.  The UI state is updated with these values, allowing the user to perfectly recreate an image or use it as a starting point for further variations.

**Metadata Flow Diagram**
```mermaid
sequenceDiagram
    participant U as User UI
    participant G as generate()
    participant S as save_generated_images()
    participant F as Filesystem (PNG)
    participant R as read_image_metadata()

    U->>G: Click Generate
    G->>S: Pass Image + State
    S->>S: build_generation_metadata()
    S->>F: Save with 'image_gen_settings' tEXt
    Note over F: user_data/image_outputs/YYYY-MM-DD/
    U->>R: Click 'Send to Generate'
    F->>R: Load PNG
    R->>U: Populate image_prompt, image_seed, etc.
```
Sources: [modules/ui_image_generation.py:120-132](), [modules/ui_image_generation.py:135-161](), [modules/ui_image_generation.py:164-177]().

---

## LLM Prompt Variations

A unique feature of the UI is the ability to use a loaded Large Language Model (LLM) to expand or vary prompts before they are sent to the diffusion model [docs/Image Generation Tutorial.md:61-77]().

*   **Logic**: If `image_llm_variations` is enabled, the UI sends the user's base prompt to the LLM to generate a more descriptive version [modules/ui_image_generation.py:276]().
*   **Sequential Count**: When `image_batch_count` > 1, the LLM can generate a unique prompt for every batch, increasing the creative variety of a single generation run [docs/Image Generation Tutorial.md:73-74]().

---

## Execution and Interrupts

The generation process is wrapped in a generator to allow for UI updates and interruption.

### Interrupt Callback
The `generate` function respects the global `stop_everything_event` [modules/ui_image_generation.py:20](). If a user clicks the "Stop" button in the Gradio UI, the diffusion loop is terminated early via this shared event flag.

### Batch Processing Loop
The generation follows a nested loop structure:
1.  **Outer Loop**: Iterates through `image_batch_count`.
2.  **Prompt Variation**: (Optional) LLM generates a new prompt.
3.  **Inner Loop**: The `shared.image_model` (DiffusionPipeline) processes the `image_batch_size` [modules/ui_image_generation.py:152]().
4.  **Post-Processing**: Images are saved to disk, metadata is embedded, and the gallery cache is invalidated [modules/ui_image_generation.py:135-161]().

Sources: [modules/ui_image_generation.py:20](), [modules/ui_image_generation.py:135-161](), [modules/ui_image_generation.py:270-280](), [modules/image_models.py:152]().

---

# Page: Deployment & Infrastructure

# Deployment & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-portable-release-cuda.yml](.github/workflows/build-portable-release-cuda.yml)
- [.github/workflows/build-portable-release-rocm.yml](.github/workflows/build-portable-release-rocm.yml)
- [.github/workflows/build-portable-release-vulkan.yml](.github/workflows/build-portable-release-vulkan.yml)
- [.github/workflows/build-portable-release.yml](.github/workflows/build-portable-release.yml)
- [cmd_linux.sh](cmd_linux.sh)
- [cmd_macos.sh](cmd_macos.sh)
- [cmd_windows.bat](cmd_windows.bat)
- [docker/amd/Dockerfile](docker/amd/Dockerfile)
- [docker/cpu/Dockerfile](docker/cpu/Dockerfile)
- [docker/intel/Dockerfile](docker/intel/Dockerfile)
- [docker/nvidia/Dockerfile](docker/nvidia/Dockerfile)
- [start_linux.sh](start_linux.sh)
- [start_macos.sh](start_macos.sh)
- [start_windows.bat](start_windows.bat)

</details>



The `text-generation-webui` project provides a robust infrastructure designed for cross-platform portability and ease of use. The deployment system is built around three primary pillars: a "One-Click" installer for local environments, Docker containers for isolated or server-side deployment, and a CI/CD pipeline that generates pre-compiled "portable" releases for various hardware backends.

### Deployment Architecture Overview

The following diagram illustrates the relationship between the entry point scripts, the installation environment, and the underlying hardware-specific requirements.

**Installation & Execution Flow**
```mermaid
graph TD
    subgraph "Entry Points"
        WIN["start_windows.bat"]
        LIN["start_linux.sh"]
        MAC["start_macos.sh"]
    end

    subgraph "Environment Management"
        PORT["portable_env"]
        CONDA["installer_files/env (Conda)"]
        ONE_CLICK["one_click.py"]
    end

    subgraph "Backend Requirements"
        CUDA["requirements/portable/requirements.txt"]
        ROCM["requirements/portable/requirements_amd.txt"]
        VULKAN["requirements/portable/requirements_vulkan.txt"]
        CPU["requirements/portable/requirements_cpu_only.txt"]
    end

    WIN -->|Checks for| PORT
    LIN -->|Checks for| PORT
    MAC -->|Checks for| PORT

    WIN -->|If no portable, init| CONDA
    LIN -->|If no portable, init| CONDA
    MAC -->|If no portable, init| CONDA

    CONDA -->|Calls| ONE_CLICK
    ONE_CLICK -->|Installs| CUDA
    ONE_CLICK -->|Installs| ROCM
    ONE_CLICK -->|Installs| VULKAN
    ONE_CLICK -->|Installs| CPU

    PORT -->|Launches| SERVER["server.py --portable"]
```
Sources: [start_windows.bat:12-16](), [start_linux.sh:10-14](), [start_macos.sh:10-14](), [start_windows.bat:103-103](), [.github/workflows/build-portable-release-cuda.yml:140-144]()

---

### One-Click Installer & Launch Scripts
The primary method for end-users to deploy the application is through the platform-specific launch scripts. These scripts perform environment isolation by unsetting global Python variables [start_windows.bat:4-8]() and managing a localized Miniforge/Conda installation within the `installer_files` directory [start_windows.bat:37-39]().

If a `portable_env` directory is detected, the scripts bypass the standard Conda logic and execute the server in a fully self-contained mode [start_linux.sh:11-14](). For manual environment management, `cmd_windows.bat`, `cmd_linux.sh`, and `cmd_macos.sh` provide a shell pre-configured with the internal environment's paths and variables [cmd_windows.bat:28-32]().

For details, see [One-Click Installer & Launch Scripts](#10.1).

### Docker Deployment
The codebase includes Docker support for various hardware accelerators, including NVIDIA (CUDA), AMD (ROCm), Intel (OneAPI), and CPU-only configurations. The Dockerfiles leverage the existing `start_linux.sh` logic to perform internal installation while exposing the necessary ports for the Gradio UI and the OpenAI-compatible API [docker/nvidia/Dockerfile:16-20]().

**Docker Entity Mapping**
```mermaid
graph LR
    subgraph "Docker Space"
        D_NV["docker/nvidia/Dockerfile"]
        D_AMD["docker/amd/Dockerfile"]
        D_INTEL["docker/intel/Dockerfile"]
        D_CPU["docker/cpu/Dockerfile"]
    end

    subgraph "Script Space"
        SL["start_linux.sh"]
        OC["one_click.py"]
    end

    D_NV -->|RUN| SL
    D_AMD -->|RUN| SL
    D_INTEL -->|RUN| SL
    D_CPU -->|RUN| SL
    SL -->|Executes| OC
```
Sources: [docker/nvidia/Dockerfile:16-16](), [docker/intel/Dockerfile:15-15](), [start_linux.sh:77-77]()

For details, see [Docker Deployment](#10.2).

### Dependency Management & Requirements
Dependencies are strictly managed through the `requirements/` directory, which differentiates between standard installations and "portable" builds. The system branches requirements based on hardware:
*   **CUDA:** Uses `requirements.txt` or `requirements_cuda131.txt` [.github/workflows/build-portable-release-cuda.yml:141-143]().
*   **ROCm:** Uses `requirements_amd.txt` [.github/workflows/build-portable-release-rocm.yml:137-137]().
*   **Vulkan:** Uses `requirements_vulkan.txt` [.github/workflows/build-portable-release-vulkan.yml:137-137]().
*   **Apple Silicon/Intel:** Uses `requirements_apple_silicon.txt` or `requirements_apple_intel.txt` [.github/workflows/build-portable-release.yml:157-159]().

For details, see [Dependency Management & Requirements](#10.3).

### CI/CD & GitHub Workflows
The project utilizes GitHub Actions to automate the creation of portable releases. These workflows define a build matrix covering Windows, Linux, and macOS [.github/workflows/build-portable-release.yml:59-62](). The build process involves:
1.  Downloading a standalone Python distribution via `python-build-standalone` [.github/workflows/build-portable-release-cuda.yml:119-126]().
2.  Installing targeted requirements into a `portable_env` [.github/workflows/build-portable-release-cuda.yml:148-148]().
3.  Stripping unnecessary files (e.g., `.git`, `docker`, `requirements/`) to reduce package size [.github/workflows/build-portable-release-cuda.yml:151-151]().
4.  Archiving the result for distribution as a GitHub Release [.github/workflows/build-portable-release-cuda.yml:165-172]().

For details, see [CI/CD & GitHub Workflows](#10.4).

---

### Child Pages
*   [One-Click Installer & Launch Scripts](#10.1)
*   [Docker Deployment](#10.2)
*   [Dependency Management & Requirements](#10.3)
*   [CI/CD & GitHub Workflows](#10.4)

---

# Page: One-Click Installer & Launch Scripts

# One-Click Installer & Launch Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd_linux.sh](cmd_linux.sh)
- [cmd_macos.sh](cmd_macos.sh)
- [cmd_windows.bat](cmd_windows.bat)
- [modules/shared.py](modules/shared.py)
- [one_click.py](one_click.py)
- [server.py](server.py)
- [start_linux.sh](start_linux.sh)
- [start_macos.sh](start_macos.sh)
- [start_windows.bat](start_windows.bat)
- [update_wizard_linux.sh](update_wizard_linux.sh)
- [update_wizard_macos.sh](update_wizard_macos.sh)
- [update_wizard_windows.bat](update_wizard_windows.bat)

</details>



The One-Click Installer system provides a streamlined, cross-platform entry point for installing and running the Text Generation Web UI. It abstracts the complexities of environment isolation, dependency management (Conda/Miniforge), and hardware-specific PyTorch configurations.

## Entry Point Scripts

The system utilizes OS-specific wrapper scripts that handle the initial environment bootstrapping before handing off execution to the Python-based logic.

### Shell/Batch Logic
Each script performs the following sequence:
1.  **Environment Isolation**: Clears `PYTHONPATH`, `PYTHONHOME`, and sets `PYTHONNOUSERSITE=1` to prevent conflicts with system-wide Python installations [start_windows.bat:4-8](), [start_linux.sh:3-6]().
2.  **Path Validation**: Checks for spaces in the installation path, as Miniforge cannot be silently installed in directories containing spaces [start_windows.bat:20](), [start_linux.sh:16]().
3.  **Miniforge Management**: Downloads and installs a local Miniforge distribution into `installer_files/conda` if it does not exist [start_windows.bat:50-77](), [start_linux.sh:41-49]().
4.  **Conda Environment**: Creates a dedicated environment in `installer_files/env` with a pinned Python version (3.13) [start_windows.bat:90](), [start_linux.sh:60]().
5.  **Execution**: Activates the environment and calls `one_click.py` [start_windows.bat:100-103](), [start_linux.sh:73-77]().

### Portable Mode Detection
If a `portable_env` directory is detected in the root, the scripts bypass the installer logic and directly launch `server.py` using the portable environment's interpreter [start_windows.bat:13-16](), [start_linux.sh:11-14]().

**Sources:** [start_windows.bat:1-118](), [start_linux.sh:1-78](), [start_macos.sh:1-78]()

## one_click.py Logic

`one_click.py` is the primary orchestrator for the installation and update lifecycle. It manages hardware detection, state persistence, and dependency resolution.

### Installation & Requirement Logic
The script uses `install_webui()` (implied entry) to coordinate the setup. Key functions include:

*   **GPU Selection**: `get_gpu_choice()` checks the `GPU_CHOICE` environment variable or prompts the user. Choices include NVIDIA (CUDA 12.8), AMD (ROCm 7.2), Apple Silicon, Intel Arc, or CPU-only [one_click.py:80-108]().
*   **PyTorch Routing**: `get_pytorch_install_command()` and `get_pytorch_update_command()` return the specific `pip install` strings for the selected hardware, including custom index URLs (e.g., `download.pytorch.org/whl/cu128` for NVIDIA) [one_click.py:111-144]().
*   **Requirements Mapping**: `get_requirements_file()` maps the GPU choice to a specific file in `requirements/full/` [one_click.py:147-162]().

### State Tracking
The installer maintains persistence via `.installer_state.json`. This file tracks the user's hardware selection to avoid re-prompting on subsequent launches [one_click.py:63-78]().

### Update Wizard
When launched with the `--update-wizard` flag, the script enters an interactive menu that allows users to:
1.  Update the web UI and its requirements.
2.  Install/update requirements for extensions [one_click.py:170-171]().
3.  Reinstall PyTorch.
4.  Clear Conda and Pip caches [one_click.py:187-190]().

**Sources:** [one_click.py:1-204](), [update_wizard_windows.bat:31](), [update_wizard_linux.sh:26]()

## Launch Configuration & Flags

The system provides two primary ways to configure the server without modifying the scripts themselves.

| Method | Description |
| :--- | :--- |
| **Command-Line Arguments** | Arguments passed to the `start_` scripts are forwarded directly to `one_click.py` and eventually `server.py` [start_windows.bat:103](), [one_click.py:24](). |
| **CMD_FLAGS.txt** | A file located in `user_data/CMD_FLAGS.txt`. `one_click.py` reads this file and appends its contents to the execution command, allowing for persistent flags like `--api` or `--listen`. |

### Implementation Flow: Launch Sequence
The following diagram illustrates the transition from the OS shell to the application core.

**Diagram: One-Click Launch Pipeline**
```mermaid
graph TD
    A["start_os.sh / .bat"] -- "1. Bootstrap Conda" --> B["installer_files/env"]
    B -- "2. Execute" --> C["one_click.py"]
    C -- "3. Read" --> D["user_data/CMD_FLAGS.txt"]
    C -- "4. Detect State" --> E[".installer_state.json"]
    C -- "5. Subprocess" --> F["server.py"]
    F -- "6. Parse Args" --> G["modules/shared.py (parser)"]
    G -- "7. Init" --> H["Gradio Interface"]
```
**Sources:** [start_windows.bat:103](), [one_click.py:24](), [one_click.py:63-71](), [modules/shared.py:45-49]()

## Utility Scripts

Beyond the main entry points, the codebase includes utility scripts for environment maintenance.

### Interactive Shell (cmd_ scripts)
`cmd_windows.bat`, `cmd_linux.sh`, and `cmd_macos.sh` provide an interactive terminal session already activated within the `installer_files/env` environment. This allows developers to manually run `pip` or `python` commands within the isolated context [cmd_windows.bat:28-32](), [cmd_linux.sh:21-22]().

### Logic Association Table

| Code Entity | System Role | File Reference |
| :--- | :--- | :--- |
| `get_gpu_choice()` | Hardware Detection | [one_click.py:80]() |
| `run_cmd()` | Subprocess Wrapper | [one_click.py:192]() |
| `CONDA_ROOT_PREFIX` | Miniforge Path | [start_windows.bat:38]() |
| `INSTALL_ENV_DIR` | Virtual Env Path | [start_linux.sh:32]() |
| `TORCH_VERSION` | Pinned Dependency | [one_click.py:14]() |

**Diagram: Dependency Resolution Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        N1["'I have an NVIDIA GPU'"]
        N2["'I want to update'"]
    end

    subgraph "Code Entity Space"
        C1["get_gpu_choice()"]
        C2["get_pytorch_install_command()"]
        C3["get_requirements_file()"]
        C4["one_click.py --update-wizard"]
    end

    N1 --> C1
    C1 --> C2
    C1 --> C3
    N2 --> C4
    C2 -- "returns" --> R1["whl/cu128"]
    C3 -- "returns" --> R2["requirements.txt"]
```
**Sources:** [one_click.py:80-162](), [update_wizard_windows.bat:31]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/.dockerignore](docker/.dockerignore)
- [docker/.env.example](docker/.env.example)
- [docker/TensorRT-LLM/Dockerfile](docker/TensorRT-LLM/Dockerfile)
- [docker/amd/Dockerfile](docker/amd/Dockerfile)
- [docker/amd/docker-compose.yml](docker/amd/docker-compose.yml)
- [docker/cpu/Dockerfile](docker/cpu/Dockerfile)
- [docker/cpu/docker-compose.yml](docker/cpu/docker-compose.yml)
- [docker/intel/Dockerfile](docker/intel/Dockerfile)
- [docker/intel/docker-compose.yml](docker/intel/docker-compose.yml)
- [docker/nvidia/Dockerfile](docker/nvidia/Dockerfile)
- [docker/nvidia/docker-compose.yml](docker/nvidia/docker-compose.yml)
- [docs/09 - Docker.md](docs/09 - Docker.md)
- [modules/tensorrt_llm.py](modules/tensorrt_llm.py)

</details>



The `text-generation-webui` provides a robust Docker-based deployment strategy designed to abstract hardware-specific dependencies (CUDA, ROCm, OneAPI) into isolated containers. The deployment architecture relies on `docker compose` to orchestrate the build process, environment configuration, and persistent data mounting via a unified `user_data/` volume.

## Hardware Variants and Orchestration

The codebase maintains four primary Docker variants located within the `docker/` directory. Each variant contains a specialized `Dockerfile` and a `docker-compose.yml` tailored to specific hardware backends.

| Variant | Directory | Backend | Key Requirements |
| :--- | :--- | :--- | :--- |
| **NVIDIA** | `docker/nvidia` | CUDA | NVIDIA Container Toolkit [docs/09 - Docker.md:14-14]() |
| **AMD** | `docker/amd` | ROCm | ROCm-compatible GPU, `/dev/kfd` access [docker/amd/docker-compose.yml:21-22]() |
| **Intel** | `docker/intel` | OneAPI | Intel Arc GPU, `/dev/dri` access [docker/intel/docker-compose.yml:21-22]() |
| **CPU** | `docker/cpu` | CPU | None (standard x86/ARM) [docs/09 - Docker.md:25-25]() |

### Build Logic Flow
The Dockerfiles follow a multi-stage pattern that leverages the `start_linux.sh` script to handle internal environment setup.

1.  **Base Image**: Typically `ubuntu:22.04` [docker/nvidia/Dockerfile:2]().
2.  **Clone**: The repository is cloned directly into `/home/app/` [docker/nvidia/Dockerfile:14]().
3.  **Environment Setup**: The `GPU_CHOICE` variable is passed to `start_linux.sh` to trigger the correct dependency installation (e.g., `A` for NVIDIA, `B` for AMD, `D` for Intel) [docker/nvidia/Dockerfile:16](), [docker/amd/Dockerfile:15](), [docker/intel/Dockerfile:15]().
4.  **Runtime**: The container starts with `umask 0002` to ensure shared permissions and executes `start_linux.sh --listen` [docker/nvidia/Dockerfile:20]().

### Docker Deployment Architecture
This diagram maps the Docker orchestration entities to the host system resources and internal scripts.

```mermaid
graph TD
    subgraph "Host System"
        ENV[".env file"]
        UD["user_data/ directory"]
        GPU["GPU Hardware (NVIDIA/AMD/Intel)"]
    end

    subgraph "Docker Container"
        SL["start_linux.sh"]
        SP["server.py"]
        LOD["Model Loader Pipeline"]
    end

    ENV -->|"Sets HOST_PORT, APP_UID"| DC["docker-compose.yml"]
    UD -->|"Mounted to /home/app/.../user_data"| DC
    GPU -->|"Passed via devices/reservations"| DC
    
    DC -->|"Triggers build with GPU_CHOICE"| DF["Dockerfile"]
    DF -->|"Calls with --verbose"| SL
    SL -->|"Launches"| SP
    SP -->|"Uses"| LOD
```
**Sources:** [docker/nvidia/docker-compose.yml:12-28](), [docker/nvidia/Dockerfile:16-20](), [docs/09 - Docker.md:38-46]().

---

## Configuration and Environment Variables

Configuration is managed via a `.env` file, which should be copied from `docker/.env.example` [docs/09 - Docker.md:31-31]().

### Key Variables in `.env.example`
-   `TORCH_CUDA_ARCH_LIST`: Defines the compute capabilities for NVIDIA GPUs (e.g., `8.6` for RTX 3090, `8.9` for RTX 4090) [docker/.env.example:5]().
-   `HOST_PORT` / `CONTAINER_PORT`: Maps the Gradio UI port (default `7860`) [docker/.env.example:7-9]().
-   `HOST_API_PORT` / `CONTAINER_API_PORT`: Maps the OpenAI-compatible API port (default `5000`) [docker/.env.example:11-13]().
-   `APP_RUNTIME_GID`: Sets the group ID for the running process to match host permissions, ensuring the container can write to `user_data/` [docker/.env.example:16-18]().

**Sources:** [docker/.env.example:1-21]().

---

## Persistent Data and Volume Mounting

The `user_data/` directory is the central point of persistence. It is ignored by Docker builds via `.dockerignore` [docker/.dockerignore:3]() and mounted at runtime to `/home/app/text-generation-webui/user_data` [docker/nvidia/docker-compose.yml:20]().

### Data Flow within `user_data/`
When the container runs, the following entities are stored/read from the host's `user_data/` folder:
-   **Models**: Downloaded via the UI or placed manually in `user_data/models/`.
-   **Configuration**: The `settings.yaml` and `config-user.yaml` files.
-   **Startup Flags**: A `CMD_FLAGS.txt` file inside `user_data/` can be used to pass arguments like `--api` or `--listen` to `server.py` [docs/09 - Docker.md:46-46]().

```mermaid
graph LR
    subgraph "Host Machine"
        H_UD["user_data/"]
        H_MODELS["user_data/models/"]
        H_FLAGS["user_data/CMD_FLAGS.txt"]
    end

    subgraph "Container (Runtime)"
        C_UD["/home/app/.../user_data/"]
        C_APP["server.py"]
    end

    H_UD -- "bind mount" --> C_UD
    H_FLAGS -- "read by" --> C_APP
    C_APP -- "loads/saves" --> C_UD
```
**Sources:** [docker/nvidia/docker-compose.yml:19-20](), [docs/09 - Docker.md:38-48]().

---

## TensorRT-LLM Docker Integration

The `TensorRT-LLM` backend requires a specialized environment due to its heavy reliance on specific CUDA versions and OpenMPI. A dedicated Dockerfile is provided for this purpose [docker/TensorRT-LLM/Dockerfile:1]().

### Implementation Details
-   **Base**: Uses `nvidia/cuda:13.0.1-cudnn-runtime-ubuntu24.04` [docker/TensorRT-LLM/Dockerfile:1]().
-   **Dependencies**: Installs `openmpi-bin` and `libopenmpi-dev` which are required for the `tensorrt_llm` Python package [docker/TensorRT-LLM/Dockerfile:4]().
-   **Model Loading**: The `TensorRTLLMModel` class in `modules/tensorrt_llm.py` uses the `LLM` class from the `tensorrt_llm` library to load engines from the `shared.args.model_dir` [modules/tensorrt_llm.py:10-21]().
-   **Generation**: Implements `generate_with_streaming` using `llm.generate_async` with a `SamplingParams` object constructed from the UI `state` [modules/tensorrt_llm.py:28-48]().

**Sources:** [docker/TensorRT-LLM/Dockerfile:1-24](), [modules/tensorrt_llm.py:10-48]().

---

## External Wrapper: Atinoda

While the main repository provides standard Docker files, an external wrapper maintained by **Atinoda** offers extended features:
-   Pre-configured "one-click" `docker compose` variants.
-   Automated image builds for various hardware configurations.
-   Enhanced volume management for easier updates.

The repository is located at: `https://github.com/Atinoda/text-generation-webui-docker` [docs/09 - Docker.md:52-52]().

---

## Summary of Docker Entrypoints

| File | Purpose |
| :--- | :--- |
| `docker/nvidia/Dockerfile` | Builds image for NVIDIA GPUs using `start_linux.sh` [docker/nvidia/Dockerfile:16]() |
| `docker/amd/Dockerfile` | Builds image for AMD GPUs using `start_linux.sh` [docker/amd/Dockerfile:15]() |
| `docker/cpu/docker-compose.yml` | Standard orchestration without GPU device mapping [docker/cpu/docker-compose.yml:1-19]() |
| `docker/TensorRT-LLM/Dockerfile` | Specialized environment for TensorRT-LLM engines [docker/TensorRT-LLM/Dockerfile:1-24]() |

**Sources:** [docker/nvidia/Dockerfile:1-21](), [docker/amd/Dockerfile:1-19](), [docker/cpu/docker-compose.yml:1-19](), [docker/TensorRT-LLM/Dockerfile:1-24]().

---

# Page: Dependency Management & Requirements

# Dependency Management & Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements/full/requirements.txt](requirements/full/requirements.txt)
- [requirements/full/requirements_amd.txt](requirements/full/requirements_amd.txt)
- [requirements/full/requirements_apple_intel.txt](requirements/full/requirements_apple_intel.txt)
- [requirements/full/requirements_apple_silicon.txt](requirements/full/requirements_apple_silicon.txt)
- [requirements/full/requirements_cpu_only.txt](requirements/full/requirements_cpu_only.txt)
- [requirements/full/requirements_nowheels.txt](requirements/full/requirements_nowheels.txt)
- [requirements/portable/requirements.txt](requirements/portable/requirements.txt)
- [requirements/portable/requirements_amd.txt](requirements/portable/requirements_amd.txt)
- [requirements/portable/requirements_apple_intel.txt](requirements/portable/requirements_apple_intel.txt)
- [requirements/portable/requirements_apple_silicon.txt](requirements/portable/requirements_apple_silicon.txt)
- [requirements/portable/requirements_cpu_only.txt](requirements/portable/requirements_cpu_only.txt)
- [requirements/portable/requirements_cuda131.txt](requirements/portable/requirements_cuda131.txt)
- [requirements/portable/requirements_ik.txt](requirements/portable/requirements_ik.txt)
- [requirements/portable/requirements_ik_cpu_only.txt](requirements/portable/requirements_ik_cpu_only.txt)
- [requirements/portable/requirements_ik_cuda131.txt](requirements/portable/requirements_ik_cuda131.txt)
- [requirements/portable/requirements_nowheels.txt](requirements/portable/requirements_nowheels.txt)
- [requirements/portable/requirements_vulkan.txt](requirements/portable/requirements_vulkan.txt)

</details>



The `text-generation-webui` codebase utilizes a modular dependency management system located in the `requirements/` directory. This structure allows the application to support a wide array of hardware accelerators (CUDA, ROCm, Vulkan, Apple Silicon) and deployment scenarios (Full vs. Portable) while maintaining strict version pinning for stability.

## Requirements Directory Structure

The repository splits requirements into two primary variants to optimize for different user needs:

1.  **Full (`requirements/full/`)**: Contains the complete set of dependencies required for all features, including training (LoRA fine-tuning), image generation (Diffusers), and all inference backends (Transformers, ExLlamaV3, etc.).
2.  **Portable (`requirements/portable/`)**: A trimmed-down version focused primarily on GGUF inference via `llama-cpp-python`. It excludes heavy dependencies like `torch`, `bitsandbytes`, and `diffusers` to provide a lightweight environment for users who do not need the full Transformers stack.

### Variant Comparison

| Feature | Full Variant | Portable Variant |
| :--- | :--- | :--- |
| **Inference** | All backends [requirements/full/requirements.txt:1-32]() | GGUF/llama.cpp only [requirements/portable/requirements.txt:26-29]() |
| **Training** | Supported (`peft`, `datasets`) [requirements/full/requirements.txt:4,15]() | Not Supported |
| **Image Gen** | Supported (`diffusers`) [requirements/full/requirements.txt:5]() | Not Supported |
| **Common API** | `fastapi`, `sse-starlette` [requirements/full/requirements.txt:7,40]() | `fastapi`, `sse-starlette` [requirements/portable/requirements.txt:2,23]() |

**Sources:**
- [requirements/full/requirements.txt:1-52]()
- [requirements/portable/requirements.txt:1-29]()

---

## Hardware-Specific Branching

The application uses specific requirement files for different hardware architectures. This is critical because deep learning libraries (especially `llama-cpp-python` and `exllamav3`) require binaries compiled against specific compute platforms.

### Hardware Mapping Architecture

The following diagram illustrates how the system maps natural language hardware choices to specific code entities (requirement files).

**Hardware to Requirement File Mapping**
```mermaid
graph TD
    subgraph "Hardware Selection"
        NVIDIA["NVIDIA GPU (CUDA)"]
        AMD["AMD GPU (ROCm)"]
        VULKAN["Generic GPU (Vulkan)"]
        APPLE_S["Apple Silicon (M1/M2/M3)"]
        APPLE_I["Apple Intel"]
        CPU["CPU Only"]
    end

    subgraph "Code Entities (Full)"
        F_CUDA["requirements/full/requirements.txt"]
        F_AMD["requirements/full/requirements_amd.txt"]
        F_CPU["requirements/full/requirements_cpu_only.txt"]
        F_AS["requirements/full/requirements_apple_silicon.txt"]
        F_AI["requirements/full/requirements_apple_intel.txt"]
    end

    subgraph "Code Entities (Portable)"
        P_CUDA["requirements/portable/requirements.txt"]
        P_AMD["requirements/portable/requirements_amd.txt"]
        P_VUL["requirements/portable/requirements_vulkan.txt"]
        P_CPU["requirements/portable/requirements_cpu_only.txt"]
    end

    NVIDIA --> F_CUDA
    NVIDIA --> P_CUDA
    AMD --> F_AMD
    AMD --> P_AMD
    VULKAN --> P_VUL
    APPLE_S --> F_AS
    APPLE_I --> F_AI
    CPU --> F_CPU
    CPU --> P_CPU
```

**Sources:**
- [requirements/full/requirements_amd.txt:1-43]()
- [requirements/full/requirements_apple_silicon.txt:1-42]()
- [requirements/portable/requirements_vulkan.txt:1-29]()

---

## Pinned Wheel URLs & Binaries

To ensure "one-click" functionality without requiring users to have complex build tools (C++ compilers, CUDA Toolkits) installed locally, the project relies on pre-compiled wheels hosted on GitHub.

### Gradio Custom Fork
The UI uses a custom fork of Gradio. Both `full` and `portable` variants pin these specific wheel URLs to ensure compatibility with the web UI's frontend customizations.
- `gradio==4.37.2+custom.19` [requirements/full/requirements.txt:35-36]()

### Llama-cpp-binaries
The project maintains a specialized repository (`oobabooga/llama-cpp-binaries`) to provide pre-built wheels for `llama-cpp-python`. These are branched by:
- **Platform**: `win_amd64`, `linux_x86_64`, `macosx_arm64`.
- **Compute**: `cu124` (CUDA 12.4), `rocm7.2`, `vulkan`, `cpu`.
- **Variant**: `ik_llama_cpp_binaries` vs standard.

### ExLlamaV3 & Flash Attention
For CUDA users in the `full` variant, specific wheels are provided for `exllamav3` and `flash-attention` to match specific Python and Torch versions (e.g., Python 3.13 + Torch 2.9.0).
- `exllamav3-0.0.28+cu128` [requirements/full/requirements.txt:48-49]()
- `flash_attn-2.8.3+cu128` [requirements/full/requirements.txt:50-51]()

**Sources:**
- [requirements/full/requirements.txt:34-51]()
- [requirements/portable/requirements_apple_silicon.txt:41]()
- [requirements/portable/requirements_vulkan.txt:27-28]()

---

## Special Variants

### ik_llama_cpp
The `ik` variants (e.g., `requirements_ik.txt`) refer to a patched version of `llama-cpp-python`. These are often used in the portable distribution to support specific features or optimizations not yet upstreamed.
- Portable ik: [requirements/portable/requirements_ik.txt]()
- Linux/Windows CUDA ik: [requirements/full/requirements.txt:46-47]()

### nowheels Variant
The `requirements_nowheels.txt` file is provided for users who wish to compile all dependencies from source or are running on unsupported architectures where pre-compiled wheels are unavailable. It contains the same package list as the standard variant but strips the direct GitHub URLs for `.whl` files.
- Full nowheels: [requirements/full/requirements_nowheels.txt:1-39]()

**Binary Dependency Data Flow**
```mermaid
graph LR
    subgraph "External Binary Sources"
        GH_GRADIO["oobabooga/gradio/releases"]
        GH_LLAMA["oobabooga/llama-cpp-binaries/releases"]
        GH_EXL["turboderp-org/exllamav3/releases"]
    end

    subgraph "Requirement Files"
        REQS_F["requirements/full/requirements.txt"]
        REQS_P["requirements/portable/requirements.txt"]
    end

    GH_GRADIO -- "Pinned .whl" --> REQS_F
    GH_GRADIO -- "Pinned .whl" --> REQS_P
    GH_LLAMA -- "CUDA/ROCm/CPU .whl" --> REQS_F
    GH_LLAMA -- "ik_llama_cpp .whl" --> REQS_P
    GH_EXL -- "cu128 .whl" --> REQS_F
```

**Sources:**
- [requirements/full/requirements_nowheels.txt:1-39]()
- [requirements/full/requirements.txt:44-51]()
- [requirements/portable/requirements_ik.txt]()

---

# Page: CI/CD & GitHub Workflows

# CI/CD & GitHub Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report_template.yml](.github/ISSUE_TEMPLATE/bug_report_template.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/build-everything-tgw.yml](.github/workflows/build-everything-tgw.yml)
- [.github/workflows/build-portable-release-cuda.yml](.github/workflows/build-portable-release-cuda.yml)
- [.github/workflows/build-portable-release-ik-cuda.yml](.github/workflows/build-portable-release-ik-cuda.yml)
- [.github/workflows/build-portable-release-ik.yml](.github/workflows/build-portable-release-ik.yml)
- [.github/workflows/build-portable-release-rocm.yml](.github/workflows/build-portable-release-rocm.yml)
- [.github/workflows/build-portable-release-vulkan.yml](.github/workflows/build-portable-release-vulkan.yml)
- [.github/workflows/build-portable-release.yml](.github/workflows/build-portable-release.yml)

</details>



This section details the automation infrastructure of `text-generation-webui`, focusing on GitHub Actions workflows for building portable releases, dependency management via Dependabot, and the standardized templates for community contributions.

## Portable Release Pipeline

The codebase utilizes a modular set of GitHub Actions to build "portable" versions of the web UI. These releases include a standalone Python environment and pre-installed dependencies for specific hardware backends, allowing users to run the application without a pre-existing Python installation.

### Build Matrix Orchestration
Every portable build workflow begins with a `define_matrix` job. This job uses PowerShell (`pwsh`) to dynamically construct a JSON matrix based on manual inputs (`workflow_dispatch`) or automated calls (`workflow_call`).

**Build Matrix Logic:**
- **OS Support:** Ubuntu 22.04, Windows 2022, and macOS (14/15) [ .github/workflows/build-portable-release.yml:60]().
- **Python Version:** Currently pinned to 3.13 [ .github/workflows/build-portable-release.yml:61]().
- **Configuration Overrides:** Allows specific hardware targets (e.g., `cuda:12.4,13.1`) to be injected into the matrix [ .github/workflows/build-portable-release-cuda.yml:62-65]().

### Portable Build Process
The build process follows a standardized sequence across all hardware variants (CUDA, ROCm, Vulkan, CPU):

1.  **Environment Isolation:** A clean copy of the repository is made, and non-essential extensions (those requiring complex external dependencies) are removed. Only `character_bias`, `gallery`, and `sd_api_pictures` are retained [ .github/workflows/build-portable-release.yml:108-109]().
2.  **Standalone Python Injection:** The workflow downloads a pre-compiled Python binary from `python-build-standalone` [ .github/workflows/build-portable-release.yml:118-138]().
3.  **Dependency Targeting:** Packages are installed directly into a `portable_env` directory within the application folder using the `--target` flag [ .github/workflows/build-portable-release.yml:169]().
4.  **Hardware-Specific Requirements:**
    *   **CUDA:** Uses `requirements/portable/requirements.txt` or `requirements_cuda131.txt` [ .github/workflows/build-portable-release-cuda.yml:140-144]().
    *   **ROCm:** Uses `requirements/portable/requirements_amd.txt` [ .github/workflows/build-portable-release-rocm.yml:137]().
    *   **Vulkan:** Uses `requirements/portable/requirements_vulkan.txt` [ .github/workflows/build-portable-release-vulkan.yml:137]().
    *   **ik Variants:** Injects the `--ik` flag into `start_linux.sh` and `start_windows.bat` using `sed` [ .github/workflows/build-portable-release-ik-cuda.yml:147]().

### Build-Everything Workflow
The `build-everything-tgw.yml` workflow acts as a master controller, triggering all specific hardware workflows in parallel to generate a full release suite.

**Workflow Hierarchy:**
```mermaid
graph TD
    subgraph "Master Controller"
        BE["build-everything-tgw.yml"]
    end

    subgraph "Specialized Builders"
        BCUDA["build-portable-release-cuda.yml"]
        BROCM["build-portable-release-rocm.yml"]
        BVULK["build-portable-release-vulkan.yml"]
        BCPU["build-portable-release.yml"]
        BIK["build-portable-release-ik-cuda.yml"]
    end

    BE -->|"uses"| BCUDA
    BE -->|"uses"| BROCM
    BE -->|"uses"| BVULK
    BE -->|"uses"| BCPU
    BE -->|"uses"| BIK
```
Sources: [ .github/workflows/build-everything-tgw.yml:15-106](), [ .github/workflows/build-portable-release.yml:43-180]()

## Dependency Management

The project uses GitHub Dependabot to maintain up-to-date dependencies. It is configured to monitor two primary directories within the `requirements/` folder.

| Ecosystem | Directory | Target Branch | Schedule |
| :--- | :--- | :--- | :--- |
| `pip` | `/requirements/full/` | `dev` | Weekly |
| `pip` | `/requirements/portable/` | `dev` | Weekly |

Sources: [ .github/dependabot.yml:6-15]()

## Issue and PR Templates

Standardized templates ensure that contributors provide necessary technical context for debugging and feature implementation.

### Bug Reports
The bug report template [ .github/ISSUE_TEMPLATE/bug_report_template.yml]() enforces a structured schema:
- **Reproduction Steps:** Required to eliminate ambiguity [ .github/ISSUE_TEMPLATE/bug_report_template.yml:25-31]().
- **Logs:** Requires the full stacktrace rendered in a shell block [ .github/ISSUE_TEMPLATE/bug_report_template.yml:38-44]().
- **System Info:** Mandatory field for OS and GPU type (NVIDIA/AMD/Intel/Apple) [ .github/ISSUE_TEMPLATE/bug_report_template.yml:46-53]().

### Pull Requests
The PR template [ .github/pull_request_template.md]() includes a mandatory checklist ensuring the contributor has read the project's contributing guidelines.

## Implementation Flow: Portable Release

The following diagram illustrates the data flow from a GitHub Action trigger to the final uploaded release asset.

**Release Asset Generation Flow:**
```mermaid
sequenceDiagram
    participant GHA as GitHub Actions (Runner)
    participant S as Shell (pwsh/bash)
    participant P as python-build-standalone
    participant R as requirements/portable/
    participant REL as GitHub Release Assets

    GHA->>S: Invoke define_matrix
    S->>GHA: Return Matrix (OS, CUDA, PyVer)
    GHA->>S: Checkout ref (Version Tag)
    S->>P: Download CPython tarball
    S->>S: Extract to ./portable_env
    S->>R: Select req_file (e.g., requirements_cuda131.txt)
    S->>S: pip install --target ./portable_env/site-packages
    S->>S: Remove .git, requirements/, and one_click.py
    S->>S: Compress to .zip (Windows) or .tar.gz (Linux)
    S->>REL: Upload via svenstaro/upload-release-action
```

Sources: [ .github/workflows/build-portable-release-cuda.yml:102-178](), [ .github/workflows/build-portable-release.yml:116-150]()

---

# Page: Model Downloading & Asset Management

# Model Downloading & Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Colab-TextGen-GPU.ipynb](Colab-TextGen-GPU.ipynb)
- [download-model.py](download-model.py)
- [modules/image_utils.py](modules/image_utils.py)
- [modules/metadata_gguf.py](modules/metadata_gguf.py)
- [modules/ui_file_saving.py](modules/ui_file_saving.py)
- [modules/ui_session.py](modules/ui_session.py)
- [modules/utils.py](modules/utils.py)

</details>



The **Model Downloading & Asset Management** system provides a robust infrastructure for acquiring, verifying, and discovering Large Language Models (LLMs) and their associated metadata. It handles the complexity of the Hugging Face ecosystem, including LFS (Large File Storage), multi-threaded downloads, and file format prioritization (e.g., preferring Safetensors over PyTorch binaries).

## System Overview

The asset management lifecycle begins with the `ModelDownloader` class, which interacts with the Hugging Face Hub API to traverse repository trees and fetch files. Once downloaded, models are stored in the `user_data/models` directory, where the `get_available_models()` utility scans for valid model structures to populate the Web UI.

### Core Components Association

The following diagram maps the logical asset management tasks to their respective code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Download Model"]
        B["Scan Local Models"]
        C["Verify Integrity"]
        D["Select Branch"]
    end

    subgraph "Code Entity Space"
        A --> E["ModelDownloader class"]
        B --> F["get_available_models()"]
        C --> G["ModelDownloader.check_hashes()"]
        D --> H["sanitize_model_and_branch_names()"]
    end

    E["ModelDownloader"] -- "uses" --> I["requests.Session"]
    F["get_available_models"] -- "calls" --> J["get_available_ggufs()"]
    G["check_hashes"] -- "computes" --> K["hashlib.sha256"]
```
**Sources:** [download-model.py:32-37](), [modules/utils.py:120-171](), [download-model.py:59-78]()

---

## The ModelDownloader Class

The `ModelDownloader` is the central engine for remote asset acquisition. It is designed to be resilient, utilizing a `requests.Session` with configurable retries and support for Hugging Face authentication tokens [download-model.py:32-57]().

### Tree Traversal and Priority Logic
When a repository ID is provided, the downloader performs a recursive-style traversal of the Hugging Face API tree [download-model.py:80-156](). It applies specific logic to ensure the most efficient and compatible files are downloaded:
*   **Safetensors Priority:** If both `.safetensors` and `.bin` (PyTorch) files are present, it automatically filters out the PyTorch files to save bandwidth and improve security [download-model.py:157-164]().
*   **GGUF Smart Selection:** For GGUF repositories, if no specific file is requested, it defaults to searching for and downloading the `Q4_K_M` (4-bit Medium) quantization [download-model.py:165-176]().
*   **Resumable Downloads:** The system uses HTTP `Range` headers to resume interrupted downloads, preventing data loss on large model files [download-model.py:255-263]().

### Multi-threaded Execution
To maximize bandwidth utilization, the downloader uses `thread_map` from `tqdm` to perform concurrent downloads of model shards [download-model.py:25-27](), [download-model.py:344-348]().

**Sources:** [download-model.py:80-178](), [download-model.py:240-270]()

---

## Model Discovery and Validation

The Web UI relies on `modules/utils.py` to identify which models are available for loading. This process involves scanning the filesystem and filtering out incomplete or irrelevant files.

### get_available_models() logic
This function aggregates different model types into a single list for the UI dropdown [modules/utils.py:120-171]():
1.  **GGUF Detection:** Scans for `.gguf` files and filters out secondary parts of multi-part files (e.g., only showing `part-00001-of-00005.gguf`) [modules/utils.py:122-139]().
2.  **Transformers Detection:** Identifies directories containing `.safetensors` or `.pt` files [modules/utils.py:149-156]().
3.  **Directory Filtering:** Validates directories to ensure they contain actual model weights rather than just configuration files [modules/utils.py:158-168]().

### Asset Management Flow

```mermaid
sequenceDiagram
    participant U as User / CLI
    participant D as ModelDownloader
    participant HF as Hugging Face API
    participant FS as Local Filesystem

    U->>D: Provide Repo ID (e.g. "user/model")
    D->>HF: GET /api/models/{repo}/tree/{branch}
    HF-->>D: JSON File List + SHA256 OIDs
    D->>D: Apply Priority (Safetensors > PyTorch)
    D->>FS: Check for existing shards
    D->>HF: GET shard (Range: bytes=X-)
    HF-->>FS: Stream data to disk
    D->>FS: Verify SHA256
```
**Sources:** [download-model.py:80-100](), [download-model.py:157-164](), [download-model.py:255-263](), [modules/utils.py:120-140]()

---

## Child Pages

For detailed technical specifications and usage instructions, refer to the following sub-pages:

### [Model Downloader CLI](#11.1)
Covers the `download-model.py` script usage, including command-line arguments like `--threads`, `--branch`, and `--specific-file`. It also details the SHA256 verification process and the Colab notebook integration [Colab-TextGen-GPU.ipynb:94-103]().

### [Model Metadata & Settings Persistence](#11.2)
Explains how the system inspects model files to extract metadata. This includes parsing GGUF headers via `modules/metadata_gguf.py` [modules/metadata_gguf.py:66-92]() and calculating VRAM requirements. It also covers the persistence of model-specific settings (like `n-gpu-layers` or `alpha_value`) into the `config-user.yaml` file.

**Sources:** [download-model.py:1-27](), [modules/utils.py:120-203](), [modules/metadata_gguf.py:1-92]()

---

# Page: Model Downloader CLI

# Model Downloader CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Colab-TextGen-GPU.ipynb](Colab-TextGen-GPU.ipynb)
- [download-model.py](download-model.py)
- [modules/image_utils.py](modules/image_utils.py)
- [modules/ui_file_saving.py](modules/ui_file_saving.py)
- [modules/ui_session.py](modules/ui_session.py)
- [modules/utils.py](modules/utils.py)

</details>



The `download-model.py` script is a standalone utility designed to fetch large language models (LLMs) from Hugging Face. It handles the complexities of the Hugging Face API, including tree traversal, file classification, multi-threaded downloads, and resumable transfers using HTTP Range headers.

## Overview and Usage

The script serves as the primary command-line interface for populating the `user_data/models/` directory. It supports repository IDs, specific branches, and individual file downloads (crucial for GGUF formats).

### Basic Syntax
The basic usage requires a Hugging Face repository ID:
```bash
python download-model.py organization/model-name
```
[download-model.py:4-7]()

### Command-Line Arguments
| Argument | Description |
| :--- | :--- |
| `model` | The repo ID (e.g., `facebook/opt-1.3b`) or a full Hugging Face URL. [download-model.py:60-68]() |
| `--branch` | Specify a non-main branch (e.g., `gptq`, `main`). [download-model.py:68-71]() |
| `--specific-file` | Download a single file instead of the whole repo (used for GGUF). [download-model.py:106-107]() |
| `--threads` | Number of parallel download threads (default: 4). [download-model.py:25]() |
| `--check` | Verify SHA256 checksums after download. [download-model.py:126-127]() |
| `--output` | Override the default `user_data/models/` destination. [download-model.py:180-182]() |

**Sources:** [download-model.py:9-25](), [download-model.py:60-112]()

---

## Technical Implementation

The downloader is encapsulated in the `ModelDownloader` class. It manages a `requests.Session` configured with retry logic and authentication tokens.

### Data Flow: Metadata to Disk
The following diagram illustrates the transition from a Hugging Face Repository string to physical files on disk.

**Model Download Sequence**
```mermaid
sequenceDiagram
    participant CLI as "download-model.py"
    participant MD as "ModelDownloader"
    participant HF as "Hugging Face API"
    
    CLI->>MD: sanitize_model_and_branch_names(model, branch)
    MD-->>CLI: Cleaned Repo ID & Branch
    CLI->>MD: get_download_links_from_huggingface()
    MD->>HF: GET /api/models/{model}/tree/{branch}
    HF-->>MD: JSON File Tree
    Note over MD: Classifies files (Safetensors, GGUF, etc.)
    MD-->>CLI: List of Links & SHA256 hashes
    CLI->>MD: download_files()
    loop For each file
        MD->>MD: get_single_file()
        Note over MD: Checks for existing partial downloads
        MD->>HF: GET (Range Header if resuming)
        HF-->>MD: Octet-stream
        MD->>CLI: Update tqdm progress bar
    end
```
**Sources:** [download-model.py:32-57](), [download-model.py:80-156](), [download-model.py:180-186]()

### File Classification and Priority
The downloader implements logic to avoid redundant downloads when multiple formats exist in the same repository:
1. **Safetensors Priority**: If both `.safetensors` and `.bin` (PyTorch) files are present, it defaults to downloading only `.safetensors`. [download-model.py:159-164]()
2. **GGUF Selection**: If the model is GGUF and no `--specific-file` is provided, the script attempts to locate a `Q4_K_M` quantization. If found, it downloads only that file; otherwise, it skips `.gguf` files to prevent downloading every single quantization in a repo. [download-model.py:166-176]()

### Resumable Downloads
The implementation uses HTTP `Range` headers to support resuming interrupted downloads.
- It checks the local file size of the target path. [download-model.py:124-131]()
- If the file exists and is smaller than the remote size, it sends a `Range: bytes=n-` header.
- The `tqdm` progress bars are updated dynamically using a `progress_queue` to ensure thread-safe UI updates during multi-threaded downloads. [download-model.py:37-38](), [download-model.py:22-25]()

---

## Code Entity Map

This diagram associates the logical downloader components with their specific Python implementations.

**Entity Mapping**
```mermaid
graph TD
    subgraph "CLI Entry"
        START["download-model.py"]
    end

    subgraph "Logic Layer (ModelDownloader)"
        AUTH["get_session()"]
        TREE["get_download_links_from_huggingface()"]
        PATH["get_output_folder()"]
    end

    subgraph "Utility Layer (modules/utils.py)"
        SCAN["get_available_models()"]
        SANI["sanitize_filename()"]
    end

    START --> AUTH
    START --> TREE
    TREE --> PATH
    PATH --> SANI
    SCAN --> PATH
```
**Sources:** [download-model.py:32-57](), [download-model.py:80-179](), [modules/utils.py:18-26](), [modules/utils.py:120-171]()

---

## Integration and Environments

### Colab Integration
The `Colab-TextGen-GPU.ipynb` notebook utilizes `download-model.py` to prepare the environment. It parses a `model_url` provided by the user and executes the script via a shell command:
- It strips URLs to extract repo IDs. [Colab-TextGen-GPU.ipynb:85-90]()
- It handles direct GGUF resolve links by passing them directly to the downloader. [Colab-TextGen-GPU.ipynb:92-94]()
- It uses the `--branch` flag if specified in the notebook UI. [Colab-TextGen-GPU.ipynb:98-102]()

### Model Discovery
Once files are downloaded, `modules/utils.py` provides the `get_available_models()` function used by the Web UI to populate the model selection dropdown. It:
- Scans `shared.args.model_dir`. [modules/utils.py:140]()
- Identifies GGUF files (including multi-part files, showing only part 1). [modules/utils.py:122-138]()
- Detects directories containing `.safetensors` or `.pt` files as valid model folders. [modules/utils.py:149-156]()

**Sources:** [Colab-TextGen-GPU.ipynb:85-103](), [modules/utils.py:120-171]()

---

# Page: Model Metadata & Settings Persistence

# Model Metadata & Settings Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/llama_cpp_server.py](modules/llama_cpp_server.py)
- [modules/loaders.py](modules/loaders.py)
- [modules/metadata_gguf.py](modules/metadata_gguf.py)
- [modules/models_settings.py](modules/models_settings.py)
- [modules/ui.py](modules/ui.py)
- [modules/ui_model_menu.py](modules/ui_model_menu.py)

</details>



This section describes how the web UI discovers model properties, estimates resource requirements, and persists user-defined configurations across sessions. The system utilizes a combination of file-based inspection (GGUF, JSON) and a YAML-based user configuration layer to ensure models are loaded with optimal parameters.

## Model Metadata Inspection

The primary entry point for model inspection is `get_model_metadata()`. This function aggregates data from various sources to determine the appropriate loader, context size, and instruction template.

### Discovery Logic
1.  **Loader Inference**: If a loader is not explicitly defined, `infer_loader()` evaluates the model directory. It prioritizes `llama.cpp` if `.gguf` files are present or if the system is running in "portable" mode [modules/models_settings.py:181-190]().
2.  **GGUF Headers**: For `llama.cpp` models, the system uses `modules/metadata_gguf.py` to parse the binary header of the first `.gguf` file found. It extracts critical keys such as `.context_length` and `.block_count` [modules/models_settings.py:59-68]().
3.  **Transformers Config**: For non-GGUF models, it inspects `config.json`. It looks for context length markers like `max_position_embeddings`, `model_max_length`, or `max_seq_len` [modules/models_settings.py:91-107]().
4.  **Instruction Templates**: The system attempts to auto-detect the chat template by checking:
    *   `chat_template.jinja` [modules/models_settings.py:118-120]()
    *   `chat_template.json` [modules/models_settings.py:124-129]()
    *   `tokenizer_config.json` [modules/models_settings.py:132-141]()
    *   GGUF `tokenizer.chat_template` metadata [modules/models_settings.py:69-70]()

### VRAM Estimation
The UI provides real-time VRAM estimation via `update_gpu_layers_and_vram()`. For GGUF models, it calculates the memory required for weights based on the file size and estimates the KV cache size based on the selected `ctx-size` and `cache-type` (e.g., `fp16`, `q8_0`, `q4_0`) [modules/models_settings.py:236-258]().

**Metadata Extraction Flow**
```mermaid
graph TD
    A["get_model_metadata(model)"] --> B{"File Type?"}
    B -- ".gguf" --> C["load_metadata(fname)"]
    B -- "HF Directory" --> D["Read config.json"]
    C --> E["Extract ctx_size & gpu_layers"]
    D --> F["Extract max_position_embeddings"]
    E --> G["Check chat_template"]
    F --> G
    G --> H["Apply config-user.yaml overrides"]
    H --> I["Return model_settings dict"]
```
Sources: [modules/models_settings.py:24-178](), [modules/metadata_gguf.py:66-92](), [modules/ui_model_menu.py:44-53]()

## Settings Persistence

User-defined settings for specific models are persisted in `user_data/models/config-user.yaml`. This allows the UI to remember per-model configurations like `gpu-layers`, `loader`, or `tensor_split` without modifying the global `settings.yaml`.

### save_model_settings()
When the "Save settings" button is clicked in the Model tab, `save_model_settings()` is invoked.
1.  It captures the current state of UI elements associated with the model loader (e.g., `gpu_layers`, `cache_type`) [modules/models_settings.py:214-220]().
2.  It reads the existing `config-user.yaml`.
3.  It updates the entry corresponding to the model name (using a regex-ready version of the name as the key) [modules/models_settings.py:223-228]().
4.  The updated dictionary is written back to the YAML file [modules/models_settings.py:231-233]().

### apply_model_settings_to_state()
When a model is selected in the dropdown, `apply_model_settings_to_state()` is called to update the global `shared.state`.
1.  It retrieves the metadata and saved settings via `get_model_metadata()` [modules/models_settings.py:193-194]().
2.  It iterates through the settings and updates `shared.state` [modules/models_settings.py:196-203]().
3.  This ensures that when the "Load" button is pressed, the backend receives the correct parameters stored in the UI state [modules/ui_model_menu.py:168-175]().

**Data Persistence Lifecycle**
```mermaid
graph LR
    subgraph "Gradio UI Space"
        UI_Dropdown["shared.gradio['model_menu']"]
        UI_Slider["shared.gradio['gpu_layers']"]
    end

    subgraph "Code Entity Space"
        SMS["save_model_settings()"]
        GMM["get_model_metadata()"]
        AMSS["apply_model_settings_to_state()"]
        State["shared.state"]
    end

    subgraph "Storage"
        YAML["config-user.yaml"]
    end

    UI_Slider -- "Capture" --> SMS
    SMS -- "Write" --> YAML
    UI_Dropdown -- "Trigger" --> AMSS
    YAML -- "Read" --> GMM
    GMM -- "Provide" --> AMSS
    AMSS -- "Update" --> State
```
Sources: [modules/models_settings.py:192-233](), [modules/ui_model_menu.py:37-44](), [modules/shared.py:1-20]()

## Instruction Template Auto-Detection

The system features a robust mechanism to map models to their correct instruction formats (e.g., ChatML, Llama-3, Alpaca).

1.  **Custom Templates**: If a Jinja template is found in the model metadata, it is assigned as `Custom (obtained from model metadata)` and stored in `model_settings['instruction_template_str']` [modules/models_settings.py:157-158]().
2.  **Fallback Mapping**: If no template is found, it defaults to `Alpaca` [modules/models_settings.py:161]().
3.  **Persistence**: If the user manually selects a different template and saves the model settings, `save_instruction_template()` records this choice in `user_data/instruction-templates/` or links it in the model's YAML entry [modules/ui_model_menu.py:18-19]().

## Key Functions Summary

| Function | File | Purpose |
| :--- | :--- | :--- |
| `get_model_metadata` | [modules/models_settings.py:24]() | Aggregates GGUF/HF/YAML data into a settings dict. |
| `save_model_settings` | [modules/models_settings.py:214]() | Persists current UI model parameters to `config-user.yaml`. |
| `apply_model_settings_to_state` | [modules/models_settings.py:192]() | Synchronizes saved model settings into the active `shared.state`. |
| `infer_loader` | [modules/models_settings.py:181]() | Heuristically determines the best backend for a model directory. |
| `load_metadata` | [modules/metadata_gguf.py:66]() | Binary parser for GGUF header Key-Value pairs. |
| `update_gpu_layers_and_vram` | [modules/models_settings.py:236]() | Calculates VRAM usage for the UI "VRAM Info" box. |

Sources: [modules/models_settings.py:1-260](), [modules/ui_model_menu.py:1-100](), [modules/metadata_gguf.py:1-93]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/03 - Parameters Tab.md](docs/03 - Parameters Tab.md)
- [docs/05 - Training Tab.md](docs/05 - Training Tab.md)
- [extensions/gallery/script.py](extensions/gallery/script.py)
- [extensions/sd_api_pictures/README.MD](extensions/sd_api_pictures/README.MD)
- [extensions/sd_api_pictures/script.py](extensions/sd_api_pictures/script.py)
- [extensions/send_pictures/script.py](extensions/send_pictures/script.py)
- [extensions/silero_tts/script.py](extensions/silero_tts/script.py)
- [modules/LoRA.py](modules/LoRA.py)
- [modules/api/completions.py](modules/api/completions.py)
- [modules/api/images.py](modules/api/images.py)
- [modules/callbacks.py](modules/callbacks.py)
- [modules/chat.py](modules/chat.py)
- [modules/evaluate.py](modules/evaluate.py)
- [modules/exllamav3.py](modules/exllamav3.py)
- [modules/exllamav3_hf.py](modules/exllamav3_hf.py)
- [modules/extensions.py](modules/extensions.py)
- [modules/html_generator.py](modules/html_generator.py)
- [modules/image_models.py](modules/image_models.py)
- [modules/llama_cpp_server.py](modules/llama_cpp_server.py)
- [modules/loaders.py](modules/loaders.py)
- [modules/logits.py](modules/logits.py)
- [modules/models.py](modules/models.py)
- [modules/models_settings.py](modules/models_settings.py)
- [modules/paths.py](modules/paths.py)
- [modules/presets.py](modules/presets.py)
- [modules/reasoning.py](modules/reasoning.py)
- [modules/sampler_hijack.py](modules/sampler_hijack.py)
- [modules/shared.py](modules/shared.py)
- [modules/text_generation.py](modules/text_generation.py)
- [modules/tool_parsing.py](modules/tool_parsing.py)
- [modules/tool_use.py](modules/tool_use.py)
- [modules/training.py](modules/training.py)
- [modules/ui.py](modules/ui.py)
- [modules/ui_chat.py](modules/ui_chat.py)
- [modules/ui_image_generation.py](modules/ui_image_generation.py)
- [modules/ui_model_menu.py](modules/ui_model_menu.py)
- [modules/ui_parameters.py](modules/ui_parameters.py)
- [modules/web_search.py](modules/web_search.py)
- [one_click.py](one_click.py)
- [requirements/full/requirements.txt](requirements/full/requirements.txt)
- [requirements/full/requirements_apple_intel.txt](requirements/full/requirements_apple_intel.txt)
- [requirements/full/requirements_apple_silicon.txt](requirements/full/requirements_apple_silicon.txt)
- [server.py](server.py)
- [user_data/tools/calculate.py](user_data/tools/calculate.py)
- [user_data/tools/fetch_webpage.py](user_data/tools/fetch_webpage.py)
- [user_data/tools/get_datetime.py](user_data/tools/get_datetime.py)
- [user_data/tools/roll_dice.py](user_data/tools/roll_dice.py)
- [user_data/tools/web_search.py](user_data/tools/web_search.py)
- [user_data/training/datasets/example_messages.json](user_data/training/datasets/example_messages.json)
- [user_data/training/datasets/example_sharegpt.json](user_data/training/datasets/example_sharegpt.json)
- [user_data/training/datasets/example_text.json](user_data/training/datasets/example_text.json)
- [user_data/training/datasets/put-trainer-datasets-here.txt](user_data/training/datasets/put-trainer-datasets-here.txt)

</details>



This glossary defines codebase-specific terminology, architectural concepts, and domain-specific abbreviations used throughout the `text-generation-webui` project.

## Core System Concepts

### user_data
The directory where all persistent user assets and configurations are stored. By default, this is auto-detected or specified via the `--user-data-dir` flag [modules/shared.py:49-49](). It contains subdirectories for `models`, `characters`, `loras`, `extensions`, and `tools` [modules/shared.py:53-57]().

### shared
A singleton module (`modules/shared.py`) that acts as the global state container for the entire application. It holds references to the currently loaded `model`, `tokenizer`, `image_model`, and various generation locks and UI state objects [modules/shared.py:19-41]().

### Model Loader
An abstraction layer that determines which backend is used to load and run a model. The UI supports several loaders including `Transformers`, `llama.cpp`, `ExLlamav3`, and `TensorRT-LLM` [modules/models.py:28-34]().

### Generation Lock
A `threading.Lock` instance stored in `shared.generation_lock` [modules/shared.py:36-36](). It ensures that for non-parallel backends (like standard Transformers), only one generation request is processed at a time to prevent VRAM over-allocation [modules/text_generation.py:29-30]().

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BOS/EOS** | Beginning of String and End of String tokens. Used to signal the start and end of a sequence to the model. | [modules/shared.py:26-27]() |
| **Dirty Model** | A model state where a LoRA has been applied or training has occurred, requiring a reload to return to the base state. | [modules/shared.py:24-24]() |
| **Extension Hook** | Specific function names (e.g., `custom_generate_reply`, `input`, `output`) that extensions can implement to intercept data flow. | [modules/text_generation.py:49-49]() |
| **GGUF** | The file format used by `llama.cpp`. The UI automatically scans for these in model directories. | [modules/models.py:91-96]() |
| **LlamaServer** | A subprocess wrapper that manages the `llama.cpp` server backend, handling its lifecycle and HTTP communication. | [modules/models.py:84-100]() |
| **Stopping Strings** | Custom sequences of text that, when generated by the model, trigger an immediate halt to the generation process. | [modules/text_generation.py:72-78]() |

---

## Data Flow: From UI to Inference

The following diagram illustrates how a user request moves from the Gradio interface through the generation pipeline into the specific model backends.

### Request Routing Architecture
```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        A["shared.gradio['textbox']"] -- "User Input" --> B["ui_chat.py"]
    end

    subgraph "Code Entity Space (Backend)"
        B -- "calls" --> C["modules/text_generation.py:generate_reply()"]
        C -- "Check Idle" --> D["load_model_if_idle_unloaded()"]
        C -- "Extension Hook" --> E["apply_extensions('custom_generate_reply')"]
        
        E -- "Default Flow" --> F["_generate_reply()"]
        
        F -- "Transformers Backend" --> G["generate_reply_HF()"]
        F -- "Custom Backends" --> H["generate_reply_custom()"]
        
        G -- "Inference" --> I["shared.model.generate()"]
        H -- "Inference" --> J["LlamaServer / Exllamav3"]
    end
    
    I -- "Tokens" --> K["decode()"]
    J -- "Tokens" --> K
    K -- "Markdown/HTML" --> L["modules/html_generator.py"]
    L -- "Final Render" --> M["shared.gradio['html_display']"]
```
**Sources:** [modules/text_generation.py:19-60](), [modules/ui_chat.py:52-58](), [modules/html_generator.py:187-191]()

---

## Model Lifecycle Management

The system manages models through a set of loading and unloading functions that interact with the `shared` state.

### Model Loading Flow
```mermaid
sequenceDiagram
    participant UI as ui_model_menu.py
    participant M as modules/models.py
    participant S as modules/shared.py
    participant L as modules/loaders.py

    UI->>M: load_model(model_name, loader)
    M->>M: get_model_metadata(model_name)
    M->>S: update shared.model_name
    M->>L: Invoke specific loader (e.g., transformers_loader)
    L-->>M: Return (model, tokenizer)
    M->>S: Set shared.model, shared.tokenizer
    M->>S: Update shared.settings (truncation_length, etc.)
    M-->>UI: Load Complete
```
**Sources:** [modules/models.py:22-80](), [modules/ui_model_menu.py:33-36](), [modules/shared.py:19-21]()

---

## Specialized Components

### Jinja2 Templates
The UI uses `jinja2` for prompt formatting, specifically for chat characters and instruction templates. The environment is sandboxed for security [modules/chat.py:76-80](). It includes custom filters like `tojson` and globals like `strftime_now` [modules/chat.py:83-88]().

### Thinking Blocks
A mechanism for extracting and displaying reasoning or "chain-of-thought" content (often wrapped in `<think>` tags). The system uses `extract_reasoning` to separate this from the final answer and renders it in an accordion UI element [modules/html_generator.py:119-122](), [modules/html_generator.py:153-176]().

### Tool Calling
A framework allowing models to invoke Python functions (tools). Tools are defined as `.py` files in `user_data/tools/` [modules/ui_chat.py:95-96](). The `tool_use` module manages the detection and execution of these calls during the generation loop.

### One-Click Installer
The `one_click.py` script and associated `start_` scripts manage a portable Conda environment. It tracks installation state in `.installer_state.json` [one_click.py:21-21]() and determines hardware-specific requirements (NVIDIA, AMD, Apple, Intel) to install the correct PyTorch and backend binaries [one_click.py:80-108]().

**Sources:** [modules/chat.py:76-107](), [modules/html_generator.py:153-176](), [one_click.py:13-25](), [modules/shared.py:48-60]()