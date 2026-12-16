<!-- source: DeepWiki mcp.deepwiki.com · repo oobabooga/textgen · page 1 Overview · fetched 2026-11-19 -->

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

