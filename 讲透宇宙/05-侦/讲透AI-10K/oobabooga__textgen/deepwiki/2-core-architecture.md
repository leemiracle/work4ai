<!-- source: DeepWiki mcp.deepwiki.com · repo oobabooga/textgen · page 2 Core Architecture · fetched 2026-11-19 -->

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

