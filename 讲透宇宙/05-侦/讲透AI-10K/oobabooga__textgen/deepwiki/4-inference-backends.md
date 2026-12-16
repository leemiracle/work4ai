<!-- source: DeepWiki mcp.deepwiki.com · repo oobabooga/textgen · page 4 Inference Backends · fetched 2026-11-19 -->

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

