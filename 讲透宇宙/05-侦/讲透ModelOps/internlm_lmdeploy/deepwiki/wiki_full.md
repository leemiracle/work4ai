# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/docker-build/SKILL.md](.claude/skills/docker-build/SKILL.md)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh-CN.md](README_zh-CN.md)
- [docs/en/get_started/ascend/get_started.md](docs/en/get_started/ascend/get_started.md)
- [docs/en/get_started/installation.md](docs/en/get_started/installation.md)
- [docs/en/supported_models/supported_models.md](docs/en/supported_models/supported_models.md)
- [docs/zh_cn/get_started/ascend/get_started.md](docs/zh_cn/get_started/ascend/get_started.md)
- [docs/zh_cn/get_started/installation.md](docs/zh_cn/get_started/installation.md)
- [docs/zh_cn/supported_models/supported_models.md](docs/zh_cn/supported_models/supported_models.md)
- [lmdeploy/__init__.py](lmdeploy/__init__.py)
- [lmdeploy/api.py](lmdeploy/api.py)
- [lmdeploy/archs.py](lmdeploy/archs.py)
- [lmdeploy/model.py](lmdeploy/model.py)
- [lmdeploy/pytorch/models/module_map.py](lmdeploy/pytorch/models/module_map.py)
- [lmdeploy/turbomind/supported_models.py](lmdeploy/turbomind/supported_models.py)
- [lmdeploy/version.py](lmdeploy/version.py)
- [lmdeploy/vl/model/builder.py](lmdeploy/vl/model/builder.py)
- [tests/test_lmdeploy/test_messages.py](tests/test_lmdeploy/test_messages.py)
- [tests/test_lmdeploy/test_model.py](tests/test_lmdeploy/test_model.py)

</details>



LMDeploy is a toolkit for compressing, deploying, and serving Large Language Models (LLMs) and Vision-Language Models (VLMs). Developed by the [MMRazor](https://github.com/open-mmlab/mmrazor) and [MMDeploy](https://github.com/open-mmlab/mmdeploy) teams, it provides a complete solution for optimizing and deploying transformer-based models in production environments. [README.md:96-106](), [README_zh-CN.md:97-107]()

This page provides a high-level overview of LMDeploy's architecture, design philosophy, and core capabilities. For detailed information about specific subsystems, refer to the child pages below:
- For architecture details, see [System Architecture](#1.1)
- For model compatibility and backend selection, see [Supported Models and Backend Selection](#1.2)
- For setup instructions, see [Installation and Setup](#1.3)

**Sources:** [README.md:96-106](), [README_zh-CN.md:97-107]()

## Core Purpose and Design Philosophy

LMDeploy addresses three primary challenges in LLM deployment:

1. **Compression**: Quantization techniques (W4A16, W8A8, KV INT4/8, FP8, MXFP4) to reduce model size and memory footprint. [README.md:31-41](), [README_zh-CN.md:31-41]()
2. **Deployment**: Converting models to optimized inference formats across multiple hardware platforms (NVIDIA, Ascend, ROCm, etc.). [docs/en/get_started/installation.md:6-12](), [docs/zh_cn/get_started/installation.md:6-12]()
3. **Serving**: High-performance API servers with OpenAI-compatible endpoints and multi-model orchestration. [README.md:104-106](), [README_zh-CN.md:104-106]()

The toolkit is designed around a **dual-engine architecture** that balances performance optimization with developer accessibility. The TurboMind engine, implemented in C++/CUDA, delivers maximum inference performance, while the PyTorch engine, developed in pure Python, enables rapid prototyping and broader hardware support. [docs/en/get_started/installation.md:3-5](), [lmdeploy/archs.py:12-54]()

## System Components

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["CLI Commands<br/>lmdeploy chat, serve"]
        PythonAPI["Python API<br/>lmdeploy.pipeline()"]
        Docker["Docker Images"]
    end
    
    subgraph "Model Management"
        ChatTemplate["ChatTemplateConfig<br/>MODELS Registry"]
        ModelDetection["get_model_arch()<br/>check_vl_llm()"]
        ModelRegistry["MODULE_MAP<br/>SUPPORTED_ARCHS"]
    end
    
    subgraph "Inference Engines"
        TurboMind["TurboMind<br/>C++/CUDA Engine"]
        PyTorchEngine["PyTorch Engine<br/>Python Engine"]
        BackendSelection["autoget_backend()"]
    end
    
    subgraph "Serving Layer"
        AsyncEngine["AsyncEngine<br/>VLAsyncEngine"]
        APIServer["FastAPI Server<br/>/v1/chat/completions"]
        ProxyServer["Proxy Server<br/>Multi-node orchestration"]
    end
    
    subgraph "Optimization"
        Quantization["Quantization<br/>W4A16, W8A8, KV INT4/8"]
        PrefixCache["Automatic Prefix Caching"]
        Parallelism["Distributed Execution<br/>TP, DP, EP, CP"]
    end
    
    CLI --> ChatTemplate
    PythonAPI --> ChatTemplate
    ChatTemplate --> ModelDetection
    ModelDetection --> ModelRegistry
    ModelRegistry --> BackendSelection
    BackendSelection --> TurboMind
    BackendSelection --> PyTorchEngine
    TurboMind --> AsyncEngine
    PyTorchEngine --> AsyncEngine
    AsyncEngine --> APIServer
    APIServer --> ProxyServer
    Quantization --> TurboMind
    Quantization --> PyTorchEngine
    PrefixCache --> TurboMind
    Parallelism --> PyTorchEngine
```

**System Component Diagram**

The system is organized into five primary layers:

1. **User Interface Layer**: Entry points via CLI, Python API, or Docker containers.
2. **Model Management**: Chat template registry, architecture detection, and model-to-backend mapping.
3. **Inference Engines**: TurboMind and PyTorch backends with automatic selection.
4. **Serving Layer**: Async execution engines and API servers.
5. **Optimization**: Performance features like quantization, caching, and parallelism.

**Sources:** [lmdeploy/archs.py:12-93](), [lmdeploy/pytorch/models/module_map.py:1-11](), [lmdeploy/archs.py:133-149]()

## Dual-Engine Architecture

LMDeploy implements two inference backends with distinct design goals:

| Aspect | TurboMind Engine | PyTorch Engine |
|--------|-----------------|----------------|
| **Implementation** | C++/CUDA | Pure Python |
| **Design Goal** | Maximum performance | Developer accessibility |
| **Model Support** | ~30 architectures | 60+ architectures |
| **Hardware Platforms** | NVIDIA GPUs (CUDA) | CUDA, Ascend, ROCm, MACA, Cambricon |
| **Data Types** | FP16/BF16, W4A16, KV INT4/8, MXFP4 | FP16/BF16, W8A8, W4A16, KV INT4/8 |
| **Key Features** | Persistent batching, blocked KV cache, custom CUDA kernels | Flexible backends, graph optimization, multi-device |

**Sources:** [README.md:38-41](), [docs/en/get_started/installation.md:3-5](), [docs/en/supported_models/supported_models.md:1-163]()

### Backend Selection Logic

```mermaid
graph TB
    ModelPath["Model Path"]
    GetArch["get_model_arch()<br/>Extract architecture from config.json"]
    CheckTM["is_supported()<br/>Check via lmdeploy.turbomind.supported_models"]
    
    CheckHeadDim{"head_dim == 128?"}
    CheckSpecial{"Special cases<br/>Window Attention<br/>VLM Support"}
    
    UseTM["TurboMind Backend<br/>turbomind_has = True"]
    UsePT["PyTorch Backend<br/>Fallback"]
    
    CreateConfig["autoget_backend_config()<br/>TurbomindEngineConfig<br/>or PytorchEngineConfig"]
    
    ModelPath --> GetArch
    GetArch --> CheckTM
    CheckTM -->|Supported by TurboMind| CheckHeadDim
    CheckTM -->|Not Supported| UsePT
    CheckHeadDim -->|Yes| CheckSpecial
    CheckHeadDim -->|No (e.g. Qwen2-0.5B)| UsePT
    CheckSpecial -->|Standard LLM| UseTM
    CheckSpecial -->|Window Attention| UsePT
    UseTM --> CreateConfig
    UsePT --> CreateConfig
```

**Backend Selection Flow**

The function `autoget_backend()` in [lmdeploy/archs.py:12-54]() determines which engine to use. Key validation checks include:

- **Architecture Support**: TurboMind checks if the architecture is supported by its C++ backend using `is_supported`. [lmdeploy/archs.py:37-38]()
- **Head Dimension**: TurboMind currently does not support KV cache quantization if `head_dim` is not 128 (e.g., Qwen2-0.5B, Llama3.2-1B). [docs/en/supported_models/supported_models.md:58-59]()
- **Window Attention**: Models using sliding window attention (e.g., Mistral, Qwen1.5) are recommended for the PyTorch engine. [docs/en/supported_models/supported_models.md:57]()

**Sources:** [lmdeploy/archs.py:12-93](), [docs/en/supported_models/supported_models.md:55-60]()

## Model Support System

LMDeploy supports over 60 LLM architectures and 20+ VLM models through a registration system.

### Model Architecture Mapping

The PyTorch engine uses `MODULE_MAP` to map HuggingFace architecture names to LMDeploy implementation classes, with device-specific maps like `ASCEND_MODULE_MAP` for hardware accelerators. [lmdeploy/pytorch/models/module_map.py:6-11]()

Example mappings:
- `LlamaForCausalLM` maps to `lmdeploy.pytorch.models.llama.LlamaForCausalLM`. [lmdeploy/pytorch/models/module_map.py:14-16]()
- `Qwen2VLForConditionalGeneration` maps to `lmdeploy.pytorch.models.qwen2_vl.Qwen2VLForConditionalGeneration`. [lmdeploy/pytorch/models/module_map.py:154-157]()

### Chat Templates

The `MODELS` registry in `lmdeploy/model.py` manages chat templates for various models. The `ChatTemplateConfig` class handles template parameters such as system prompts, user/assistant markers, and stop words. [lmdeploy/model.py:13-80]()

**Sources:** [lmdeploy/pytorch/models/module_map.py:1-213](), [lmdeploy/model.py:13-110]()

## Key Capabilities

### Performance Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Persistent Batching** | Continuous batching of requests for higher throughput | TurboMind engine |
| **Blocked KV Cache** | Memory-efficient KV cache management | Both engines |
| **Dynamic Split & Fuse** | Adaptive request batching | TurboMind engine |
| **CUDA Graphs** | Kernel fusion for faster inference | PyTorch engine |
| **Tensor Parallelism** | Model sharding across GPUs | Both engines |

**Sources:** [README.md:99-106](), [README_zh-CN.md:99-107]()

### Quantization Support

LMDeploy supports multiple quantization schemes:
- **W4A16**: 4-bit weights, 16-bit activations (AWQ, llm-compressor). [README.md:31-33]()
- **W8A8**: 8-bit weights and activations. [docs/en/supported_models/supported_models.md:64]()
- **KV INT4/8**: KV cache quantization for reduced memory usage. [README.md:60-61]()
- **MXFP4**: Microscaling format support on NVIDIA GPUs (V100+). [README.md:38-39]()

**Sources:** [README.md:31-41](), [docs/en/supported_models/supported_models.md:7-51]()

## Entry Points and Usage Patterns

### 1. Python Pipeline API

The `pipeline()` function automatically detects architecture using `get_model_arch()` and selects the task type (LLM or VLM) and engine class (e.g., `AsyncEngine` or `VLAsyncEngine`). [lmdeploy/archs.py:133-149]()

### 2. CLI Commands

CLI commands provide quick access to interactive chat and API serving modes.
- `lmdeploy chat`: Interactive terminal chat.
- `lmdeploy serve api_server`: Launch an OpenAI-compatible FastAPI server.

### 3. Docker Deployment

Pre-built Docker images are available for multiple CUDA versions and hardware platforms. Build support is provided for NVIDIA CUDA, Ascend, Cambricon, MACA, and AMD ROCm. [docs/en/get_started/installation.md:45-66]()

## Hardware and Platform Support

| Platform | Support Level | Engine | Precision |
|----------|---------------|--------|-----------|
| **NVIDIA GPUs (sm70-89)** | Full | TurboMind + PyTorch | FP16/BF16, W4A16, W8A8, KV INT4/8, MXFP4 |
| **Huawei Ascend** | PyTorch Only | PyTorch (graph/eager) | FP16/BF16, W8A8, W4A16 |
| **AMD ROCm** | PyTorch Only | PyTorch | FP16/BF16 |
| **MACA / Cambricon** | PyTorch Only | PyTorch | FP16/BF16 |

Minimum CUDA version: 11.3. [docs/en/get_started/installation.md:6-12]()

**Sources:** [docs/en/supported_models/supported_models.md:1-163](), [docs/en/get_started/installation.md:6-12](), [lmdeploy/pytorch/models/module_map.py:5-11]()

## Version Information

Current version: **0.14.0**. [lmdeploy/version.py:3]()

Installation is recommended using pip in a conda environment (Python 3.10 - 3.13). [docs/en/get_started/installation.md:13-22]()

**Sources:** [lmdeploy/version.py:1-28](), [docs/en/get_started/installation.md:13-22]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh-CN.md](README_zh-CN.md)
- [docs/en/supported_models/supported_models.md](docs/en/supported_models/supported_models.md)
- [docs/zh_cn/supported_models/supported_models.md](docs/zh_cn/supported_models/supported_models.md)
- [lmdeploy/archs.py](lmdeploy/archs.py)
- [lmdeploy/model.py](lmdeploy/model.py)
- [lmdeploy/pytorch/engine/engine.py](lmdeploy/pytorch/engine/engine.py)
- [lmdeploy/pytorch/engine/engine_instance.py](lmdeploy/pytorch/engine/engine_instance.py)
- [lmdeploy/pytorch/engine/mp_engine/base.py](lmdeploy/pytorch/engine/mp_engine/base.py)
- [lmdeploy/pytorch/engine/mp_engine/base_worker.py](lmdeploy/pytorch/engine/mp_engine/base_worker.py)
- [lmdeploy/pytorch/engine/mp_engine/ray_engine.py](lmdeploy/pytorch/engine/mp_engine/ray_engine.py)
- [lmdeploy/pytorch/engine/mp_engine/zmq_engine.py](lmdeploy/pytorch/engine/mp_engine/zmq_engine.py)
- [lmdeploy/pytorch/engine/mp_engine/zmq_rpc.py](lmdeploy/pytorch/engine/mp_engine/zmq_rpc.py)
- [lmdeploy/pytorch/engine/request.py](lmdeploy/pytorch/engine/request.py)
- [lmdeploy/pytorch/messages.py](lmdeploy/pytorch/messages.py)
- [lmdeploy/pytorch/models/module_map.py](lmdeploy/pytorch/models/module_map.py)
- [lmdeploy/pytorch/ray.py](lmdeploy/pytorch/ray.py)
- [lmdeploy/serve/core/async_engine.py](lmdeploy/serve/core/async_engine.py)
- [lmdeploy/serve/managers/session_manager.py](lmdeploy/serve/managers/session_manager.py)
- [lmdeploy/turbomind/supported_models.py](lmdeploy/turbomind/supported_models.py)
- [lmdeploy/vl/model/builder.py](lmdeploy/vl/model/builder.py)
- [tests/pytorch/engine/test_zmq_rpc.py](tests/pytorch/engine/test_zmq_rpc.py)
- [tests/test_lmdeploy/test_model.py](tests/test_lmdeploy/test_model.py)

</details>



## Purpose and Scope

This document describes the overall architecture of LMDeploy, explaining how its major components interact to provide Large Language Model (LLM) and Vision-Language Model (VLM) inference capabilities. It covers the system's entry points, the dual-engine design (TurboMind and PyTorch), model support layers, and serving infrastructure.

## High-Level System Structure

LMDeploy is organized into three main layers: user-facing interfaces, an inference coordination layer, and backend execution engines. The system supports multiple interaction modes while maintaining a consistent internal architecture.

### Dual-Engine Design
LMDeploy features two primary inference backends:
- **TurboMind Engine**: A high-performance C++/CUDA implementation optimized for throughput and latency. It includes features like persistent batching and blocked KV cache [README.md:98-100](). It supports advanced formats like MXFP4 on NVIDIA GPUs [README.md:38]() and online INT4/INT8 KV cache quantization [README.md:60]().
- **PyTorch Engine**: A pure Python implementation designed for rapid experimentation and lower developer barriers [README.md:68](). It supports CUDA graphs for performance [README.md:52]() and graph mode on Ascend platforms [README.md:50]().

### System Architecture Diagram

The following diagram illustrates the flow from user input to hardware execution, bridging the gap between natural language requests and code entities.

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["CLI Commands<br/>'lmdeploy.cli'"]
        PIPELINE["Python Pipeline API<br/>'lmdeploy.pipeline'"]
        API_CLIENT["API Client<br/>'lmdeploy.serve.openai.api_client'"]
    end
    
    subgraph "Serving Layer"
        API_SERVER["FastAPI Server<br/>'lmdeploy.serve.openai.api_server'"]
        PROXY["Proxy Server<br/>'lmdeploy.serve.proxy_server'"]
    end
    
    subgraph "Inference Coordination"
        CHAT_TEMPLATE["Chat Templates<br/>'lmdeploy.model.MODELS'"]
        BACKEND_SELECT["Backend Selector<br/>'lmdeploy.archs.autoget_backend'"]
        ASYNC_ENGINE["AsyncEngine<br/>'lmdeploy.serve.core.AsyncEngine'"]
        VL_ASYNC_ENGINE["VLAsyncEngine<br/>'lmdeploy.serve.core.VLAsyncEngine'"]
    end
    
    subgraph "Inference Engines"
        TM_ENGINE["TurboMind Engine<br/>'lmdeploy.turbomind.TurboMind'"]
        PT_ENGINE["PyTorch Engine<br/>'lmdeploy.pytorch.Engine'"]
    end
    
    subgraph "Model & Hardware Layer"
        MODEL_LOADER["Model Loader<br/>'lmdeploy.utils.get_model'"]
        ARCH_DETECT["Arch Detection<br/>'lmdeploy.archs.get_model_arch'"]
        TOKENIZER["Tokenizer<br/>'lmdeploy.tokenizer.Tokenizer'"]
        TARGET_DEVICE["Device Support<br/>CUDA, ROCm, Ascend, Maca, Cambricon"]
    end
    
    CLI --> PIPELINE
    CLI --> API_SERVER
    API_CLIENT --> API_SERVER
    API_SERVER --> PROXY
    
    PIPELINE --> CHAT_TEMPLATE
    API_SERVER --> ASYNC_ENGINE
    ASYNC_ENGINE --> CHAT_TEMPLATE
    
    CHAT_TEMPLATE --> BACKEND_SELECT
    BACKEND_SELECT --> TM_ENGINE
    BACKEND_SELECT --> PT_ENGINE
    
    MODEL_LOADER --> ARCH_DETECT
    ARCH_DETECT --> BACKEND_SELECT
    ARCH_DETECT --> TOKENIZER
    
    TM_ENGINE --> TARGET_DEVICE
    PT_ENGINE --> TARGET_DEVICE
```
**Sources:** [README.md:98-110](), [lmdeploy/archs.py:12-54](), [lmdeploy/archs.py:133-148](), [lmdeploy/serve/core/async_engine.py:79-152](), [lmdeploy/pytorch/engine/engine.py:92-164]()

## Backend Selection Mechanism

LMDeploy uses an automatic backend selection logic to determine the most efficient engine for a given model architecture and environment.

### Automatic Selection Logic
The `autoget_backend` function implements the decision tree [lmdeploy/archs.py:12-54]():
1. **TurboMind Check**: It first checks if the model architecture is supported by TurboMind using `is_supported` from `lmdeploy.turbomind.supported_models` [lmdeploy/archs.py:37-38]().
2. **Installation Check**: It verifies if the TurboMind binary components are correctly installed. If not, it logs a warning and defaults to PyTorch [lmdeploy/archs.py:48-51]().
3. **Fallback**: If TurboMind does not support the model (e.g., due to unsupported window attention in Mistral/Qwen1.5 or specific `head_dim` requirements), it falls back to the PyTorch engine [lmdeploy/archs.py:44-46](), [docs/en/supported_models/supported_models.md:57-59]().

### Configuration Mapping
When switching between backends, LMDeploy maps configuration parameters via `autoget_backend_config` to ensure consistency. For example, `cache_block_seq_len` in `TurbomindEngineConfig` is mapped to `block_size` in the `PytorchEngineConfig` [lmdeploy/archs.py:89-92]().

**Sources:** [lmdeploy/archs.py:12-93](), [docs/en/supported_models/supported_models.md:57-59]()

## Model Support Layer

LMDeploy maintains a comprehensive model support matrix across different hardware platforms, handling both LLMs and VLMs.

### Architecture Detection
The system identifies model types through `get_model_arch`, which inspects the HuggingFace `AutoConfig` [lmdeploy/archs.py:151-168](). It handles:
- **LLMs**: Standard Causal LM architectures like Llama, InternLM, and Qwen [docs/en/supported_models/supported_models.md:7-32]().
- **VLMs**: Vision-Language Models identified via `check_vl_llm` [lmdeploy/archs.py:96-130](). Supported VLMs include InternVL2, LLaVA, and Qwen2-VL [docs/en/supported_models/supported_models.md:40-44]().

### Model Mapping for PyTorch Engine
The PyTorch engine uses a `MODULE_MAP` to associate HuggingFace model classes with LMDeploy's optimized implementations [lmdeploy/pytorch/models/module_map.py:6-12]().

| Model Family | Code Entity (LMDeploy PyTorch) |
|--------------|-------------------------------|
| Llama | `lmdeploy.pytorch.models.llama.LlamaForCausalLM` [lmdeploy/pytorch/models/module_map.py:15]() |
| InternLM2 | `lmdeploy.pytorch.models.internlm2.InternLM2ForCausalLM` [lmdeploy/pytorch/models/module_map.py:70]() |
| Qwen2 | `lmdeploy.pytorch.models.qwen2.Qwen2ForCausalLM` [lmdeploy/pytorch/models/module_map.py:135]() |
| DeepSeek-V3 | `lmdeploy.pytorch.models.deepseek_v2.DeepseekV2ForCausalLM` [lmdeploy/pytorch/models/module_map.py:113]() |
| InternVL | `lmdeploy.pytorch.models.internvl.InternVLChatModel` [lmdeploy/pytorch/models/module_map.py:226]() |

### Chat Template System
Model interaction is normalized through the `ChatTemplateConfig` and the `MODELS` registry [lmdeploy/model.py:13-35](). The `BaseChatTemplate` provides the foundation for formatting user prompts, system instructions, and multi-turn history into model-specific formats [lmdeploy/model.py:113-167]().

**Sources:** [lmdeploy/archs.py:96-172](), [lmdeploy/pytorch/models/module_map.py:1-245](), [docs/en/supported_models/supported_models.md:1-90](), [lmdeploy/model.py:13-167]()

## Serving and Data Flow

The serving layer translates high-level API requests into engine-level operations.

### Request Lifecycle Diagram
The following sequence bridges the "Natural Language Space" (API requests) to the "Code Entity Space" (Engine classes).

```mermaid
sequenceDiagram
    participant U as User/Client
    participant S as api_server.py
    participant A as AsyncEngine (serve/core/async_engine.py)
    participant E as PytorchEngine (pytorch/engine/engine.py)
    participant B as Backend (TurboMind/PyTorch Executor)
    participant T as Tokenizer (tokenizer.py)

    U->>S: POST /v1/chat/completions (Prompt)
    S->>T: encode(Prompt)
    T-->>S: input_ids
    S->>A: generate(input_ids, gen_config)
    A->>E: executor.init()
    
    loop Generation
        E->>B: executor.execute(step)
        B-->>A: InferOutput (token_id)
        A-->>S: yield GenOut (text_chunk)
        S-->>U: SSE Stream Chunk
    end
    
    A->>E: stop_session()
```

### Key Serving Components
- **AsyncEngine**: The primary entry point for asynchronous inference, managing tokenization, session handling, and engine lifecycle [lmdeploy/serve/core/async_engine.py:79-152]().
- **OpenAI Compatibility**: The `api_server` provides a RESTful interface compatible with OpenAI's specification [README.md:66]().
- **Multi-Model Proxy**: The `proxy_server` allows for multi-node deployments, distributing requests across multiple model instances [README.md:67]().
- **VLM Support**: Specialized `VLAsyncEngine` handles multimodal inputs, identified via `get_task` [lmdeploy/archs.py:143-145]().

**Sources:** [lmdeploy/archs.py:133-149](), [lmdeploy/serve/core/async_engine.py:79-152](), [lmdeploy/pytorch/engine/engine.py:42-66]()

## Optimization and Hardware Features

LMDeploy implements several optimization techniques to maximize performance on various accelerators.

### Performance Optimizations
- **Persistent Batching**: Reduces idle time by inserting new requests into the batch during generation [README.md:100]().
- **Blocked KV Cache**: Efficiently manages memory by allocating KV cache in non-contiguous blocks [README.md:100]().
- **Quantization**: Supports weight-only (W4A16 AWQ), W8A8, and KV cache quantization (INT4/INT8) [README.md:102, 60](). It also supports 4-bit symmetric/asymmetric quantization via `llm-compressor` [README.md:31]().
- **Disaggregated Serving**: Supports DeepSeek PD Disaggregation through integration with Mooncake and DLSlime [README.md:40](). The `EngineP2PConnection` handles cross-engine KV cache migration [lmdeploy/pytorch/engine/engine.py:15-20]().
- **Prefix Caching**: Uses `PrefixCacheMeta` and `PrefixCacheState` to track and reuse KV cache for shared prompt prefixes [lmdeploy/pytorch/messages.py:47-98]().

### Hardware Compatibility
The system is designed to be cross-platform, supporting:
- **NVIDIA GPUs**: Volta (V100) to Blackwell. TurboMind supports MXFP4 on V100 and above [README.md:38]().
- **AMD GPUs**: Supported via ROCm and specialized module maps [lmdeploy/pytorch/models/module_map.py:8]().
- **Huawei Ascend**: Supported via PyTorch engine with graph mode for 2x speedup [README.md:50-51](). `ASCEND_MODULE_MAP` handles platform-specific kernels [lmdeploy/pytorch/models/module_map.py:7]().
- **Other Accelerators**: Support for Cambricon (CAMB) and MACA through specialized module maps [lmdeploy/pytorch/models/module_map.py:8-11]().

**Sources:** [README.md:31-62, 98-110](), [lmdeploy/pytorch/models/module_map.py:1-12](), [lmdeploy/pytorch/messages.py:47-98](), [lmdeploy/pytorch/engine/engine.py:14-20]()

---

# Page: Supported Models and Backend Selection

# Supported Models and Backend Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh-CN.md](README_zh-CN.md)
- [docs/en/supported_models/supported_models.md](docs/en/supported_models/supported_models.md)
- [docs/zh_cn/supported_models/supported_models.md](docs/zh_cn/supported_models/supported_models.md)
- [lmdeploy/archs.py](lmdeploy/archs.py)
- [lmdeploy/model.py](lmdeploy/model.py)
- [lmdeploy/pytorch/backends/default/rotary_embedding.py](lmdeploy/pytorch/backends/default/rotary_embedding.py)
- [lmdeploy/pytorch/backends/rotary_embedding.py](lmdeploy/pytorch/backends/rotary_embedding.py)
- [lmdeploy/pytorch/check_env/transformers.py](lmdeploy/pytorch/check_env/transformers.py)
- [lmdeploy/pytorch/configurations/gemma.py](lmdeploy/pytorch/configurations/gemma.py)
- [lmdeploy/pytorch/models/baichuan.py](lmdeploy/pytorch/models/baichuan.py)
- [lmdeploy/pytorch/models/chatglm2.py](lmdeploy/pytorch/models/chatglm2.py)
- [lmdeploy/pytorch/models/deepseek.py](lmdeploy/pytorch/models/deepseek.py)
- [lmdeploy/pytorch/models/deepseek_v2.py](lmdeploy/pytorch/models/deepseek_v2.py)
- [lmdeploy/pytorch/models/gemma.py](lmdeploy/pytorch/models/gemma.py)
- [lmdeploy/pytorch/models/glm4_1v.py](lmdeploy/pytorch/models/glm4_1v.py)
- [lmdeploy/pytorch/models/internlm.py](lmdeploy/pytorch/models/internlm.py)
- [lmdeploy/pytorch/models/internlm2.py](lmdeploy/pytorch/models/internlm2.py)
- [lmdeploy/pytorch/models/internlm3.py](lmdeploy/pytorch/models/internlm3.py)
- [lmdeploy/pytorch/models/llama.py](lmdeploy/pytorch/models/llama.py)
- [lmdeploy/pytorch/models/mistral.py](lmdeploy/pytorch/models/mistral.py)
- [lmdeploy/pytorch/models/mixtral.py](lmdeploy/pytorch/models/mixtral.py)
- [lmdeploy/pytorch/models/module_map.py](lmdeploy/pytorch/models/module_map.py)
- [lmdeploy/pytorch/models/phi3.py](lmdeploy/pytorch/models/phi3.py)
- [lmdeploy/pytorch/models/qwen2.py](lmdeploy/pytorch/models/qwen2.py)
- [lmdeploy/pytorch/models/qwen2_moe.py](lmdeploy/pytorch/models/qwen2_moe.py)
- [lmdeploy/pytorch/models/qwen2_vl.py](lmdeploy/pytorch/models/qwen2_vl.py)
- [lmdeploy/pytorch/models/qwen3.py](lmdeploy/pytorch/models/qwen3.py)
- [lmdeploy/pytorch/models/qwen3_5.py](lmdeploy/pytorch/models/qwen3_5.py)
- [lmdeploy/pytorch/models/qwen3_5_moe.py](lmdeploy/pytorch/models/qwen3_5_moe.py)
- [lmdeploy/pytorch/models/qwen3_5_mtp.py](lmdeploy/pytorch/models/qwen3_5_mtp.py)
- [lmdeploy/pytorch/models/qwen3_moe.py](lmdeploy/pytorch/models/qwen3_moe.py)
- [lmdeploy/pytorch/models/qwen3_vl.py](lmdeploy/pytorch/models/qwen3_vl.py)
- [lmdeploy/pytorch/models/qwen3_vl_moe.py](lmdeploy/pytorch/models/qwen3_vl_moe.py)
- [lmdeploy/pytorch/nn/norm.py](lmdeploy/pytorch/nn/norm.py)
- [lmdeploy/pytorch/nn/rotary_embedding.py](lmdeploy/pytorch/nn/rotary_embedding.py)
- [lmdeploy/pytorch/nn/utils.py](lmdeploy/pytorch/nn/utils.py)
- [lmdeploy/pytorch/spec_decode/__init__.py](lmdeploy/pytorch/spec_decode/__init__.py)
- [lmdeploy/turbomind/supported_models.py](lmdeploy/turbomind/supported_models.py)
- [lmdeploy/vl/model/builder.py](lmdeploy/vl/model/builder.py)
- [tests/pytorch/nn/test_rotary_embedding.py](tests/pytorch/nn/test_rotary_embedding.py)
- [tests/test_lmdeploy/test_model.py](tests/test_lmdeploy/test_model.py)

</details>



LMDeploy supports over 70 model families across both text-only LLMs and vision-language models (VLMs). The system automatically selects the optimal inference backend (TurboMind or PyTorch) based on model compatibility and provides a sophisticated chat template system for proper prompt formatting.

This page documents:
- The comprehensive list of supported model families
- PyTorch engine's `MODULE_MAP` supporting 40+ architectures
- TurboMind engine's `SUPPORTED_ARCHS` for high-performance inference
- The `autoget_backend()` selection logic
- The chat template matching system with 70+ registered templates

For TurboMind engine implementation details, see **2.1. TurboMind Engine**. For PyTorch engine specifics, see **2.2. PyTorch Engine**. For vision-language model support, see **5.1. Vision-Language Model Support**.

## Supported Model Families

LMDeploy supports 70+ model families spanning both language-only LLMs and vision-language models. The comprehensive list is maintained in the project README files and compatibility matrices.

### Large Language Models (LLMs)

| Model Family | Sizes | Notes |
|--------------|-------|-------|
| **Llama Series** | 7B - 65B | Llama, Llama2, Llama3, Llama3.1, Llama3.2 [docs/en/supported_models/supported_models.md:9-13]() |
| **InternLM Series** | 7B - 20B | InternLM, InternLM2, InternLM2.5, InternLM3 [docs/en/supported_models/supported_models.md:14-17]() |
| **Qwen Series** | 0.5B - 397B | Qwen, Qwen1.5, Qwen2, Qwen2.5, Qwen3, Qwen3.5 [docs/en/supported_models/supported_models.md:22-28](), [README.md:30]() |
| **Qwen MoE** | - | Qwen1.5-MoE, Qwen2-MoE, Qwen3-MoE [README.md:139-143]() |
| **DeepSeek Series** | 16B - 685B | DeepSeek-MoE, DeepSeek-V2, V2.5, V3, R1 [README.md:42, 130-134]() |
| **Mixtral** | 8x7B, 8x22B | Mixture-of-Experts models [docs/en/supported_models/supported_models.md:30]() |
| **Baichuan** | 7B - 13B | Baichuan, Baichuan2 [docs/en/supported_models/supported_models.md:35-36]() |
| **ChatGLM/GLM** | 6B - 355B | ChatGLM2, GLM-4, GLM-5 [README.md:146-149]() |
| **Yi** | 6B - 34B | Yi series models [docs/en/supported_models/supported_models.md:38]() |
| **Mistral** | 7B | Mistral-7B-Instruct [docs/en/supported_models/supported_models.md:29]() |
| **Gemma** | 2B - 27B | Gemma, Gemma2, Gemma3 [README.md:136, 169]() |
| **Phi Series** | 3.8B - 16x3.8B | Phi-3-mini, Phi-3.5-MoE, Phi-4-mini [README.md:138-141]() |
| **Code Llama** | 7B - 34B | Code completion, infilling, chat [README.md:80]() |
| **StarCoder2** | 3B - 15B | Code generation models [README.md:137]() |
| **gpt-oss** | 20B, 120B | OpenAI-style models [docs/en/supported_models/supported_models.md:52]() |

### Vision-Language Models (VLMs)

| Model Family | Sizes | Vision Capabilities |
|--------------|-------|---------------------|
| **LLaVA** | 7B - 34B | LLaVA-1.5, LLaVA-1.6 [docs/en/supported_models/supported_models.md:39]() |
| **InternVL Series** | 1B - 241B | InternVL v1.1-v1.5, InternVL2, InternVL2.5, InternVL3, InternVL3.5 [docs/en/supported_models/supported_models.md:40-44]() |
| **InternLM-XComposer** | 7B | XComposer2, XComposer2.5 [docs/en/supported_models/supported_models.md:18-19]() |
| **Qwen-VL Series** | 2B - 235B | Qwen-VL, Qwen2-VL, Qwen2.5-VL, Qwen3-VL [README.md:154-157]() |
| **DeepSeek-VL** | 7B - 27B | DeepSeek-VL, DeepSeek-VL2 [README.md:159-160]() |
| **Intern-S1** | 8.3B - 241B | Intern-S1, Intern-S1-mini [docs/en/supported_models/supported_models.md:20-21]() |
| **CogVLM** | 17B - 19B | CogVLM-Chat, CogVLM2-Chat [README.md:166-167]() |
| **MiniCPM-V** | - | MiniCPM-Llama3-V-2_5, MiniCPM-V-2_6 [docs/en/supported_models/supported_models.md:46-47]() |
| **Phi-3-vision** | 4.2B | Phi-3-vision, Phi-3.5-vision [README.md:168]() |
| **GLM-4V** | 9B | GLM-4V [README.md:172]() |
| **Molmo** | 7B-D, 72B | Vision-language models [docs/en/supported_models/supported_models.md:51]() |
| **ChemVLM** | 8B - 26B | Chemistry-focused VLMs [docs/en/supported_models/supported_models.md:45]() |

**Sources:** [README.md:103-196](), [README_zh-CN.md:114-197](), [docs/en/supported_models/supported_models.md:1-100]()

## PyTorch Backend Model Support (MODULE_MAP)

The PyTorch engine supports 40+ model architectures through the `MODULE_MAP` registry in [lmdeploy/pytorch/models/module_map.py](). This mapping connects Hugging Face architecture class names to LMDeploy's PyTorch implementations.

### MODULE_MAP Architecture Registry

**MODULE_MAP Registry: Architecture to Implementation**

```mermaid
graph TB
    subgraph "MODULE_MAP_Registry [lmdeploy/pytorch/models/module_map.py]"
        ModuleMap["MODULE_MAP<br/>Architecture → Implementation Path"]
    end
    
    subgraph "Core_LLM_Architectures"
        LlamaForCausalLM["LlamaForCausalLM"]
        InternLM2ForCausalLM["InternLM2ForCausalLM"]
        Qwen2ForCausalLM["Qwen2ForCausalLM"]
        Qwen3ForCausalLM["Qwen3ForCausalLM"]
        BaichuanForCausalLM["BaichuanForCausalLM"]
        MistralForCausalLM["MistralForCausalLM"]
    end
    
    subgraph "MoE_Architectures"
        MixtralForCausalLM["MixtralForCausalLM"]
        Qwen2MoeForCausalLM["Qwen2MoeForCausalLM"]
        DeepseekV2ForCausalLM["DeepseekV2ForCausalLM"]
        Glm4MoeForCausalLM["Glm4MoeForCausalLM"]
    end
    
    subgraph "VLM_Architectures"
        LlavaForConditionalGeneration["LlavaForConditionalGeneration"]
        Qwen2VLForConditionalGeneration["Qwen2VLForConditionalGeneration"]
        InternVLChatModel["InternVLChatModel"]
        Qwen3_5ForConditionalGeneration["Qwen3_5ForConditionalGeneration"]
    end
    
    subgraph "Implementation_Paths"
        LlamaImpl["lmdeploy.pytorch.models.llama.LlamaForCausalLM"]
        InternLM2Impl["lmdeploy.pytorch.models.internlm2.InternLM2ForCausalLM"]
        Qwen2Impl["lmdeploy.pytorch.models.qwen2.Qwen2ForCausalLM"]
        MixtralImpl["lmdeploy.pytorch.models.mixtral.MixtralForCausalLM"]
    end
    
    LlamaForCausalLM --> ModuleMap
    InternLM2ForCausalLM --> ModuleMap
    Qwen2ForCausalLM --> ModuleMap
    MixtralForCausalLM --> ModuleMap
    
    ModuleMap --> LlamaImpl
    ModuleMap --> InternLM2Impl
    ModuleMap --> Qwen2Impl
    ModuleMap --> MixtralImpl
```

**Key MODULE_MAP Entries**

| Architecture Class | LMDeploy Implementation Path | Model Families |
|--------------------|------------------------------|----------------|
| `LlamaForCausalLM` | `lmdeploy.pytorch.models.llama.LlamaForCausalLM` | Llama, Llama2, Llama3, Yi [lmdeploy/pytorch/models/module_map.py:15]() |
| `InternLM2ForCausalLM` | `lmdeploy.pytorch.models.internlm2.InternLM2ForCausalLM` | InternLM2, InternLM2.5 [lmdeploy/pytorch/models/module_map.py:70]() |
| `Qwen2ForCausalLM` | `lmdeploy.pytorch.models.qwen2.Qwen2ForCausalLM` | Qwen1.5, Qwen2, Qwen2.5 [lmdeploy/pytorch/models/module_map.py:135]() |
| `Qwen3ForCausalLM` | `lmdeploy.pytorch.models.qwen3.Qwen3ForCausalLM` | Qwen3 [lmdeploy/pytorch/models/module_map.py:145]() |
| `DeepseekV2ForCausalLM` | `lmdeploy.pytorch.models.deepseek_v2.DeepseekV2ForCausalLM` | DeepSeek-V2, DeepSeek-V3 [lmdeploy/pytorch/models/module_map.py:110]() |
| `MixtralForCausalLM` | `lmdeploy.pytorch.models.mixtral.MixtralForCausalLM` | Mixtral-8x7B, Mixtral-8x22B [lmdeploy/pytorch/models/module_map.py:80]() |
| `Qwen2VLForConditionalGeneration` | `lmdeploy.pytorch.models.qwen2_vl.Qwen2VLForConditionalGeneration` | Qwen2-VL [lmdeploy/pytorch/models/module_map.py:155]() |
| `InternVLChatModel` | `lmdeploy.pytorch.models.internvl.InternVLChatModel` | InternVL v1.1-v1.5 [lmdeploy/pytorch/models/module_map.py:226]() |
| `Qwen3_5ForConditionalGeneration` | `lmdeploy.pytorch.models.qwen3_5.Qwen3_5ForConditionalGeneration` | Qwen3.5 [lmdeploy/pytorch/models/module_map.py:180]() |

The PyTorch engine also supports device-specific optimizations through `DEVICE_SPECIAL_MODULE_MAP`, with separate registries for Ascend NPUs (`ASCEND_MODULE_MAP`), MACA accelerators (`MACA_MODULE_MAP`), and Cambricon MLUs (`CAMB_MODULE_MAP`) [lmdeploy/pytorch/models/module_map.py:7-11]().

**Sources:** [lmdeploy/pytorch/models/module_map.py:1-244]()

## TurboMind Backend Model Support (SUPPORTED_ARCHS)

The TurboMind engine provides highly optimized C++/CUDA inference for a curated set of model architectures. The `SUPPORTED_ARCHS` dictionary in [lmdeploy/turbomind/supported_models.py]() maps architecture classes to TurboMind's internal model identifiers.

### SUPPORTED_ARCHS Mapping

**TurboMind Architecture Mapping [lmdeploy/turbomind/supported_models.py]**

```mermaid
graph TB
    subgraph "SUPPORTED_ARCHS_Registry [lmdeploy/turbomind/supported_models.py]"
        ArchMap["SUPPORTED_ARCHS<br/>Architecture Class → Internal Model Name"]
    end
    
    subgraph "Llama_Family"
        LlamaArch["LlamaForCausalLM → 'llama'"]
        InternLM3Arch["InternLM3ForCausalLM → 'llama'"]
    end
    
    subgraph "Specialized_Architectures"
        InternLM2Arch["InternLM2ForCausalLM → 'internlm2'"]
        Qwen2Arch["Qwen2ForCausalLM → 'qwen2'"]
        Qwen3Arch["Qwen3ForCausalLM → 'qwen3'"]
        MixtralArch["MixtralForCausalLM → 'mixtral'"]
        Glm4MoeLiteArch["Glm4MoeLiteForCausalLM → 'glm4-moe-lite'"]
    end
    
    subgraph "VLM_Architectures"
        InternVLArch["InternVLChatModel → 'internvl'"]
        Qwen3_5Arch["Qwen3_5ForConditionalGeneration → 'qwen3_5'"]
    end
    
    LlamaArch --> ArchMap
    InternLM2Arch --> ArchMap
    Qwen2Arch --> ArchMap
    InternVLArch --> ArchMap
    MixtralArch --> ArchMap
```

| Architecture Class | Internal Model | Supported Models |
|--------------------|----------------|------------------|
| `LlamaForCausalLM` | `llama` | Llama, Llama2, Llama3, Yi, Mistral [lmdeploy/turbomind/supported_models.py:23]() |
| `InternLM2ForCausalLM` | `internlm2` | InternLM2, InternLM2.5 [lmdeploy/turbomind/supported_models.py:24]() |
| `Qwen2ForCausalLM` | `qwen2` | Qwen1.5, Qwen2, Qwen2.5 [lmdeploy/turbomind/supported_models.py:9]() |
| `Qwen3ForCausalLM` | `qwen3` | Qwen3 [lmdeploy/turbomind/supported_models.py:12]() |
| `MixtralForCausalLM` | `mixtral` | Mixtral-8x7B, Mixtral-8x22B [lmdeploy/turbomind/supported_models.py:31]() |
| `InternVLChatModel` | `internvl` | InternVL family [lmdeploy/turbomind/supported_models.py:19]() |

**Special Case Restrictions**

The `is_supported()` function applies additional validation beyond architecture matching [lmdeploy/turbomind/supported_models.py:35-73]():

| Restriction Type | Condition | Affected Models |
|------------------|-----------|-----------------|
| Window Attention | `use_sliding_window` enabled | Mistral, Qwen1.5 (use PyTorch) [docs/en/supported_models/supported_models.md:57]() |
| Head Dimension | `head_dim != 128` | Llama3.2-1B, Qwen2-0.5B (No KV Quant) [docs/en/supported_models/supported_models.md:58]() |
| Vision Support | `Glm4MoeLiteForCausalLM` with `vision_config` | Excluded from TurboMind [lmdeploy/turbomind/supported_models.py:69-71]() |
| Quantization | `quant_method == 'smooth_quant'` | Fallback to PyTorch [lmdeploy/turbomind/supported_models.py:64-65]() |

**Sources:** [lmdeploy/turbomind/supported_models.py:7-73](), [docs/en/supported_models/supported_models.md:5-60]()

## Automatic Backend Selection

LMDeploy's `autoget_backend()` function automatically selects the optimal inference backend based on model compatibility and system configuration. The selection prioritizes TurboMind for performance when supported, falling back to PyTorch for broader compatibility.

### Backend Selection Flow

**Decision Logic [lmdeploy/archs.py]**

```mermaid
flowchart TD
    Start["autoget_backend(model_path) [lmdeploy/archs.py]"] --> ImportTM["Try Import TurboMind"]
    ImportTM --> TMCheck{"TurboMind<br/>Installed?"}
    
    TMCheck -->|No| TMNotInstalled["is_turbomind_installed = False<br/>Log: Fallback to PyTorch"]
    TMCheck -->|Yes| CallIsSupported["is_supported_turbomind(model_path) [lmdeploy/turbomind/supported_models.py]"]
    
    CallIsSupported --> GetArch["get_model_arch(model_path)"]
    GetArch --> TritonCheck{"Triton model<br/>directory exists?"}
    
    TritonCheck -->|Yes| SupportedTrue["support_by_turbomind = True"]
    TritonCheck -->|No| CheckArch["arch in SUPPORTED_ARCHS?"]
    
    CheckArch -->|Yes| SpecialChecks["Apply Special Case Checks:<br/>- Head dim check<br/>- Quant method check<br/>- Vision config check"]
    CheckArch -->|No| NotSupported["support_by_turbomind = False"]
    
    SpecialChecks --> SupportCheck{"Checks<br/>passed?"}
    SupportCheck -->|Yes| SupportedTrue
    SupportCheck -->|No| NotSupported
    
    SupportedTrue --> ReturnTM["Return 'turbomind'"]
    NotSupported --> LogModelFallback["Log: Fallback to PyTorch"]
    TMNotInstalled --> ReturnPT["Return 'pytorch'"]
    LogModelFallback --> ReturnPT
```

**Backend Selection Implementation**

The selection process is implemented across two key functions:

1. **`autoget_backend(model_path)`** in [lmdeploy/archs.py:12-54]()
   - Checks TurboMind installation via import attempt.
   - Calls `is_supported_turbomind()` if available.
   - Returns `'turbomind'` or `'pytorch'`.

2. **`is_supported(model_path)`** in [lmdeploy/turbomind/supported_models.py:35-73]()
   - Detects TurboMind workspace models via `triton_models` directory presence [lmdeploy/turbomind/supported_models.py:58-60]().
   - Extracts model architecture via `get_model_arch()`.
   - Validates architecture exists in `SUPPORTED_ARCHS` [lmdeploy/turbomind/supported_models.py:67]().

**Sources:** [lmdeploy/archs.py:12-54](), [lmdeploy/turbomind/supported_models.py:35-73]()

## Chat Template System

LMDeploy provides a sophisticated chat template system that automatically matches models to appropriate prompt formats. The system supports 70+ model families through a registry-based approach with fallback to HuggingFace's native chat templates.

### Chat Template Architecture

The `ChatTemplateConfig` class manages the application of templates based on model names or paths [lmdeploy/model.py:35-109]().

**MODELS Registry and Template Matching [lmdeploy/model.py]**

```mermaid
flowchart TD
    Start["ChatTemplateConfig.chat_template()"] --> CheckRegistry["Is model_name in MODELS?"]
    
    CheckRegistry -->|Yes| GetFromMODELS["MODELS.get(model_name)"]
    CheckRegistry -->|No| LogWarning["Log: Could not find model in registered models"]
    
    LogWarning --> BaseTemplate["Register/Use BaseChatTemplate"]
    GetFromMODELS --> Instantiate["Instantiate Template with Attrs"]
    BaseTemplate --> Instantiate
    
    Instantiate --> PromptGen["Template.get_prompt() or messages2prompt()"]
```

**Key Template Logic**

- **BaseChatTemplate**: The root template providing basic prompt concatenation [lmdeploy/model.py:113-188]().
- **HFChatTemplate**: A specialized template that uses the HuggingFace `AutoTokenizer.apply_chat_template` method to ensure parity with the model's official format [tests/test_lmdeploy/test_model.py:59-81]().
- **MODELS Registry**: A central registry for all prompt templates [lmdeploy/model.py:13]().

**Sources:** [lmdeploy/model.py:1-109](), [tests/test_lmdeploy/test_model.py:5-81]()

## Vision-Language Model Detection

LMDeploy automatically detects vision-language models and routes them to the appropriate VL-specific inference engine (`VLAsyncEngine`).

### VL Model Detection Logic

The `check_vl_llm()` function in [lmdeploy/archs.py:96-130]() examines model configuration to detect multimodal capabilities. Key detection patterns:

1. **XComposer2 Detection**: Checks `auto_map` for `InternLMXComposer2ForCausalLM` [lmdeploy/archs.py:98-101]().
2. **DeepSeek-V2-VL Detection**: Verifies presence of both `language_config` and `vision_config` for Deepseek architectures [lmdeploy/archs.py:103-105]().
3. **Architecture-based Detection**: Matches against 20+ supported VLM architecture classes like `LlavaForConditionalGeneration`, `InternVLChatModel`, or `Qwen2VLForConditionalGeneration` [lmdeploy/archs.py:108-118]().
4. **Qwen-VL**: Checks for `visual` key in `QWenLMHeadModel` config [lmdeploy/archs.py:120-121]().

**Sources:** [lmdeploy/archs.py:96-130]()

## Model Detection and Configuration

The system uses a multi-step process to detect model architectures and extract configuration parameters, handling both standard Hugging Face models and specialized LMDeploy workspace formats.

### Architecture Detection Process

The `get_model_arch()` function in [lmdeploy/archs.py:151-182]() handles model identification:
- It uses `AutoConfig.from_pretrained(model_path)` to fetch configuration [lmdeploy/archs.py:158]().
- It identifies the architecture from the `architectures` list in the config [lmdeploy/archs.py:165]().
- It handles specialized `auto_map` cases, such as `InternLMXComposer2ForCausalLM` [lmdeploy/archs.py:168-169]().

**Sources:** [lmdeploy/archs.py:151-182]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/docker-build/SKILL.md](.claude/skills/docker-build/SKILL.md)
- [.gitignore](.gitignore)
- [docker/InternVL_Dockerfile](docker/InternVL_Dockerfile)
- [docs/en/faq.md](docs/en/faq.md)
- [docs/en/get_started/ascend/get_started.md](docs/en/get_started/ascend/get_started.md)
- [docs/en/get_started/installation.md](docs/en/get_started/installation.md)
- [docs/zh_cn/faq.md](docs/zh_cn/faq.md)
- [docs/zh_cn/get_started/ascend/get_started.md](docs/zh_cn/get_started/ascend/get_started.md)
- [docs/zh_cn/get_started/installation.md](docs/zh_cn/get_started/installation.md)
- [lmdeploy/version.py](lmdeploy/version.py)
- [requirements/lite.txt](requirements/lite.txt)
- [requirements/runtime_ascend.txt](requirements/runtime_ascend.txt)
- [requirements/runtime_camb.txt](requirements/runtime_camb.txt)
- [requirements/runtime_cuda.txt](requirements/runtime_cuda.txt)
- [requirements/runtime_maca.txt](requirements/runtime_maca.txt)
- [requirements/runtime_rocm.txt](requirements/runtime_rocm.txt)
- [requirements/serve.txt](requirements/serve.txt)
- [requirements/test.txt](requirements/test.txt)

</details>



This page covers the installation and configuration of LMDeploy across different platforms and environments. It details the setup process for both the high-performance TurboMind engine and the flexible PyTorch engine, including hardware requirements, software dependencies, and compilation options.

## Purpose and Scope

LMDeploy is a Python library for compressing, deploying, and serving Large Language Models (LLMs) and Vision-Language Models (VLMs) [docs/en/get_started/installation.md:3-4](). Its core inference engines include:
- **TurboMind Engine**: Developed in C++ and CUDA, striving for ultimate optimization of inference performance [docs/en/get_started/installation.md:4-5]().
- **PyTorch Engine**: Developed purely in Python to lower barriers for developers and enable rapid experimentation across multiple hardware backends (NVIDIA, AMD, Huawei Ascend, etc.) [docs/en/get_started/installation.md:4-5]().

This document provides technical details on system requirements, installation procedures (pip, source, Docker), and environment configuration.

**Sources:** [docs/en/get_started/installation.md:1-5]()

## System Requirements

### Hardware Compatibility

LMDeploy supports deployment on both Linux and Windows platforms [docs/en/get_started/installation.md:6-7](). The minimum required CUDA version is 11.3 [docs/en/get_started/installation.md:6-7](). Compatible NVIDIA GPU architectures include:

| Architecture | Compute Capability | Devices |
|--------------|-------------------|---------|
| Volta | sm70 | V100 |
| Turing | sm75 | 20 series, T4 |
| Ampere | sm80, sm86 | 30 series, A10, A16, A30, A100 |
| Ada Lovelace | sm89 | 40 series |

**Sources:** [docs/en/get_started/installation.md:6-11]()

### Software Requirements

LMDeploy supports Python versions 3.10 through 3.13 [docs/en/get_started/installation.md:15-16](). Core runtime dependencies for the CUDA platform include `torch` (>=2.0.0, <2.10.0), `triton` (>=3.0.0, <=3.6.0), and specialized libraries like `tilelang` and `flash-linear-attention` [requirements/runtime_cuda.txt:6-13]().

```mermaid
graph TB
    subgraph "Python_Environment"
        Python["Python 3.10 - 3.13"]
    end
    
    subgraph "CUDA_Requirements"
        CUDA113["CUDA 11.3+<br/>(Minimum)"]
        CUDA12["CUDA 12.x+<br/>(BF16 Support)"]
    end
    
    subgraph "Platform_Support"
        NVIDIA["NVIDIA GPUs<br/>(TurboMind + PyTorch)"]
        AMD["AMD GPUs<br/>(ROCm)"]
        Huawei["Huawei Ascend<br/>(Atlas 800T/300I)"]
        Others["Cambricon, MACA<br/>(dlinfer)"]
    end
    
    Python --> CUDA113
    CUDA113 --> CUDA12
    
    CUDA113 --> NVIDIA
    CUDA12 --> NVIDIA
    
    Python --> AMD
    Python --> Huawei
    Python --> Others
```

**Diagram: LMDeploy Platform and Version Support Matrix**

**Sources:** [docs/en/get_started/installation.md:6-15](), [requirements/runtime_cuda.txt:1-14]()

## Installation Methods

### Installation via pip (Recommended)

The recommended method is installing `lmdeploy` using pip within a clean conda environment. As of the current version `0.14.0` [lmdeploy/version.py:3](), pre-compiled wheels are available.

```bash
conda create -n lmdeploy python=3.12 -y
conda activate lmdeploy
pip install lmdeploy
```

**Sources:** [docs/en/get_started/installation.md:15-21](), [lmdeploy/version.py:3-4]()

### Installation from Source

When installing from source, LMDeploy builds with NVIDIA CUDA support by default, utilizing both the TurboMind and PyTorch backends [docs/en/get_started/installation.md:25-26]().

#### Build Configuration and Environment Variables

The build process is controlled via environment variables that dictate which backends are compiled and for which target hardware.

```mermaid
graph TB
    subgraph "Installation_Entry"
        Source["pip install git+..."]
    end
    
    subgraph "Build_Logic_Switches"
        TM_ON["Default Build<br/>(TurboMind + PyTorch)"]
        TM_OFF["DISABLE_TURBOMIND=1<br/>(PyTorch Only)"]
        DEV_TYPE["LMDEPLOY_TARGET_DEVICE"]
    end
    
    subgraph "Code_Entities"
        D_TM["DISABLE_TURBOMIND"]
        T_DEV["LMDEPLOY_TARGET_DEVICE"]
        PY_ENG["PytorchEngineConfig"]
    end

    Source --> TM_ON
    Source --> TM_OFF
    Source --> DEV_TYPE

    TM_OFF --> D_TM
    DEV_TYPE --> T_DEV
    T_DEV --> PY_ENG
```

**Diagram: Build Logic and Environment Variables**

**Standard Build:**
```bash
pip install git+https://github.com/InternLM/lmdeploy.git
```

**Disabling TurboMind:**
To avoid C++/CUDA compilation (e.g., when only the PyTorch engine is needed), set the `DISABLE_TURBOMIND` environment variable [docs/en/get_started/installation.md:33-37]().
```bash
DISABLE_TURBOMIND=1 pip install git+https://github.com/InternLM/lmdeploy.git
```

**Sources:** [docs/en/get_started/installation.md:23-43](), [docs/en/get_started/ascend/get_started.md:33-41]()

## Platform-Specific Setup

### NVIDIA CUDA Platform
The installation assumes a functional CUDA Toolkit. Users may encounter `ModuleNotFoundError: No module named '_turbomind'` if they are in the source root directory or if the FFI was not built correctly [docs/zh_cn/faq.md:13-23](). For developers, it is recommended to compile locally and link the library [docs/zh_cn/faq.md:25-39]().

### AMD ROCm Platform
For AMD GPUs, it is recommended to use the official ROCm PyTorch Docker image [docs/en/get_started/installation.md:50-61]().
```bash
# Inside ROCm container
LMDEPLOY_TARGET_DEVICE=rocm pip install git+https://github.com/InternLM/lmdeploy.git
```
**Sources:** [docs/en/get_started/installation.md:65-66]()

### Huawei Ascend Platform
LMDeploy supports Huawei Ascend NPUs (Atlas 800T A2/A3, Atlas 300I Duo) via the PyTorch Engine [docs/en/get_started/ascend/get_started.md:3-4](). Specific dependencies include `torch-npu` and `dlinfer-ascend` [requirements/runtime_ascend.txt:5-9]().
```bash
LMDEPLOY_TARGET_DEVICE=ascend pip install git+https://github.com/InternLM/lmdeploy.git
```
Users can specify the device in `PytorchEngineConfig` using `device_type="ascend"` [docs/en/get_started/ascend/get_started.md:33-41]().

**Sources:** [docs/en/get_started/installation.md:45-46](), [docs/en/get_started/ascend/get_started.md:1-41](), [requirements/runtime_ascend.txt:1-11]()

### Cambricon and MACA Platforms
Support for Cambricon and MACA is provided through the `dlinfer` integration [requirements/runtime_camb.txt:5](), [requirements/runtime_maca.txt:5](). These require setting `LMDEPLOY_TARGET_DEVICE` to `camb` or `maca` during installation [docs/en/get_started/installation.md:45-46]().

**Sources:** [requirements/runtime_camb.txt:1-10](), [requirements/runtime_maca.txt:1-11]()

## Versioning and Environment Configuration

### Versioning System
The current version is defined in `lmdeploy/version.py` [lmdeploy/version.py:3](). The `parse_version_info` function decomposes the version string into a tuple (e.g., `0.14.0` becomes `(0, 14, 0)`) to facilitate programmatic version checks [lmdeploy/version.py:7-27]().

```mermaid
graph LR
    subgraph "lmdeploy/version.py"
        V_STR["__version__ = '0.14.0'"]
        P_FUNC["parse_version_info()"]
        V_INFO["version_info"]
    end

    subgraph "Internal_Checks"
        CHECK["check_env"]
        VER_LOG["Version Logging"]
    end

    V_STR --> P_FUNC
    P_FUNC --> V_INFO
    V_INFO --> CHECK
    V_INFO --> VER_LOG
```

**Diagram: Versioning System Flow**

### Key Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DISABLE_TURBOMIND` | If set to `1`, skips C++/CUDA compilation of the TurboMind engine [docs/en/get_started/installation.md:33-37](). | `0` |
| `LMDEPLOY_TARGET_DEVICE` | Sets the target hardware backend (e.g., `rocm`, `ascend`, `camb`, `maca`) [docs/en/get_started/installation.md:45-46](). | `cuda` |
| `LMDEPLOY_FETCH_TIMEOUT` | Configures the timeout for fetching image URLs in VLM serving [docs/zh_cn/faq.md:93-97](). | `10` |
| `LD_LIBRARY_PATH` | May need to be updated to include NCCL paths if `libnccl.so.2` is not found [docs/zh_cn/faq.md:45-56](). | - |

**Sources:** [lmdeploy/version.py:1-27](), [docs/en/get_started/installation.md:33-66](), [docs/zh_cn/faq.md:45-97]()

---

# Page: Inference Engines

# Inference Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh-CN.md](README_zh-CN.md)
- [docs/en/supported_models/supported_models.md](docs/en/supported_models/supported_models.md)
- [docs/zh_cn/supported_models/supported_models.md](docs/zh_cn/supported_models/supported_models.md)
- [lmdeploy/archs.py](lmdeploy/archs.py)
- [lmdeploy/cli/chat.py](lmdeploy/cli/chat.py)
- [lmdeploy/cli/cli.py](lmdeploy/cli/cli.py)
- [lmdeploy/cli/entrypoint.py](lmdeploy/cli/entrypoint.py)
- [lmdeploy/cli/serve.py](lmdeploy/cli/serve.py)
- [lmdeploy/cli/utils.py](lmdeploy/cli/utils.py)
- [lmdeploy/messages.py](lmdeploy/messages.py)
- [lmdeploy/model.py](lmdeploy/model.py)
- [lmdeploy/pytorch/config.py](lmdeploy/pytorch/config.py)
- [lmdeploy/pytorch/engine/config_builder.py](lmdeploy/pytorch/engine/config_builder.py)
- [lmdeploy/pytorch/models/module_map.py](lmdeploy/pytorch/models/module_map.py)
- [lmdeploy/serve/openai/api_client.py](lmdeploy/serve/openai/api_client.py)
- [lmdeploy/serve/openai/api_server.py](lmdeploy/serve/openai/api_server.py)
- [lmdeploy/serve/openai/protocol.py](lmdeploy/serve/openai/protocol.py)
- [lmdeploy/serve/proxy/proxy.py](lmdeploy/serve/proxy/proxy.py)
- [lmdeploy/turbomind/supported_models.py](lmdeploy/turbomind/supported_models.py)
- [lmdeploy/turbomind/turbomind.py](lmdeploy/turbomind/turbomind.py)
- [lmdeploy/vl/model/builder.py](lmdeploy/vl/model/builder.py)
- [src/turbomind/python/bind.cpp](src/turbomind/python/bind.cpp)
- [tests/test_lmdeploy/test_model.py](tests/test_lmdeploy/test_model.py)

</details>



LMDeploy provides two distinct inference engines that serve different deployment scenarios: **TurboMind** (C++ high-performance) and **PyTorchEngine** (Python flexible). This page introduces both engines, explains the backend selection mechanism, and outlines when to use each engine based on your requirements.

For detailed information about specific engine implementations, see [TurboMind Engine](#2.1) and [PyTorch Engine](#2.2). For how requests are managed across engines, see [Request Management and Session Handling](#2.4).

## Dual-Engine Architecture

LMDeploy's architecture allows users to choose between two fundamentally different inference backends. The `AsyncEngine` [lmdeploy/serve/core.py:50]() serves as the unified orchestrator that works with either backend transparently. When initializing an engine, the system selects the appropriate backend or uses the user-specified choice via `TurbomindEngineConfig` [lmdeploy/messages.py:37]() or `PytorchEngineConfig` [lmdeploy/messages.py:35]().

### System Architecture Diagram

This diagram maps the high-level components to their corresponding code entities, showing the path from a user request to the specific engine backend.

```mermaid
graph TB
    User["User/Application"]
    API["API Server<br/>(lmdeploy.serve.openai.api_server:router)"]
    
    subgraph "Backend Configuration"
        TMConfig["TurbomindEngineConfig<br/>(lmdeploy.messages:TurbomindEngineConfig)"]
        PTConfig["PytorchEngineConfig<br/>(lmdeploy.messages:PytorchEngineConfig)"]
    end
    
    subgraph "TurboMind Backend"
        TMEngine["TurboMind<br/>(lmdeploy.turbomind.turbomind:TurboMind)"]
        TMLib["_turbomind C++ Binding<br/>(lmdeploy.turbomind.turbomind:30)"]
        TMWeight["_process_weights<br/>(lmdeploy.turbomind.turbomind:177)"]
    end
    
    subgraph "PyTorch Backend"
        PTEngine["Engine<br/>(lmdeploy.pytorch.engine.engine:Engine)"]
        CacheCfg["CacheConfig<br/>(lmdeploy.pytorch.config:CacheConfig)"]
        DistCfg["DistConfig<br/>(lmdeploy.pytorch.config:DistConfig)"]
    end
    
    User --> API
    API --> TMConfig
    API --> PTConfig
    
    TMConfig --> TMEngine
    PTConfig --> PTEngine
    
    TMEngine --> TMLib
    TMEngine --> TMWeight
    
    PTEngine --> CacheCfg
    PTEngine --> DistCfg
```

**Sources:** [lmdeploy/serve/openai/api_server.py:35-37](), [lmdeploy/turbomind/turbomind.py:111-186](), [lmdeploy/messages.py:35-37](), [lmdeploy/pytorch/config.py:108-158]()

## Backend Selection Logic

The system determines which backend to use through internal selection logic or via explicit user specification. The selection considers model architecture compatibility, specifically checking if a model is optimized for TurboMind's C++ kernels via the `is_supported` check.

```mermaid
graph TD
    Start["Inference Request"]
    ExplicitBackend{"User specified<br/>backend?"}
    UseSpecified["Use specified backend:<br/>'turbomind' or 'pytorch'"]
    
    AutoDetect["Internal Selection Logic"]
    
    CheckSupported{"Model in<br/>is_supported()?<br/>(lmdeploy.turbomind.supported_models)"}
    
    UseTM["Return 'turbomind'"]
    UsePT["Return 'pytorch'"]
    
    Start --> ExplicitBackend
    ExplicitBackend -->|Yes| UseSpecified
    ExplicitBackend -->|No| AutoDetect
    
    AutoDetect --> CheckSupported
    
    CheckSupported -->|No| UsePT
    CheckSupported -->|Yes| UseTM
```

**Sources:** [lmdeploy/turbomind/turbomind.py:25](), [lmdeploy/turbomind/supported_models.py:1-50](), [docs/en/supported_models/supported_models.md:5-62]()

## TurboMind Engine Overview

TurboMind is a C++-based inference engine optimized for maximum performance. It focuses on achieving the highest possible throughput and lowest latency through advanced C++/CUDA kernels and optimized memory management.

### Key Characteristics

| Feature | Description |
|---------|-------------|
| **Language** | C++ with Python bindings via `_turbomind` [lmdeploy/turbomind/turbomind.py:30]() |
| **Focus** | Extreme performance optimization for supported architectures |
| **Weight Processing** | Parallelized weight processing via `ThreadPoolExecutor` [lmdeploy/turbomind/turbomind.py:179-181]() |
| **KV Cache** | Blocked KV cache with optional INT4, INT8, or FP8 quantization [lmdeploy/messages.py:20-27]() |
| **Parallelism** | Supports complex TP, DP, and CP (Context Parallel) configurations [lmdeploy/turbomind/turbomind.py:68-109]() |

### TurboMind Component Association

This diagram bridges the TurboMind logical components to the specific code entities that implement them.

```mermaid
graph LR
    subgraph "Python Interface"
        TM["TurboMind Class"] -->|"lmdeploy/turbomind/turbomind.py"| TM_Entity["TurboMind"]
    end
    
    subgraph "C++ Binding Layer"
        TM_Entity -->|"_tm.TensorMap"| TMap["TensorMap"]
        TM_Entity -->|"_tm.from_dlpack"| DLPack["DLPack Interface"]
    end
    
    subgraph "Parallel Execution"
        TM_Entity -->|"update_parallel_config"| PCfg["update_parallel_config"]
        TM_Entity -->|"_process_weights"| WP["WeightProcessor"]
    end
```

**Sources:** [lmdeploy/turbomind/turbomind.py:48-65](), [lmdeploy/turbomind/turbomind.py:83-109](), [lmdeploy/turbomind/turbomind.py:111-186]()

## PyTorch Engine Overview

The PyTorch engine is implemented in Python and provides maximum flexibility for supporting diverse model architectures and hardware platforms.

### Key Characteristics

| Feature | Description |
|---------|-------------|
| **Language** | Pure Python (PyTorch) [lmdeploy/pytorch/config.py:7]() |
| **Focus** | Flexibility, rapid experimentation, and broad platform support |
| **Configuration** | Extensive control via `SchedulerConfig`, `CacheConfig`, and `DistConfig` [lmdeploy/pytorch/config.py:96-158]() |
| **Hardware** | NVIDIA (CUDA), Huawei Ascend, AMD (ROCm), and more [docs/en/supported_models/supported_models.md:62-100]() |
| **Advanced Features** | Supports Graph mode on Ascend and CUDA Graph on NVIDIA [README.md:50-52]() |

### PyTorch Component Association

This diagram bridges the PyTorch engine logical components to the specific code classes and files that implement them.

```mermaid
graph LR
    subgraph "Core Configuration"
        PTE["PytorchEngineConfig"] -->|"lmdeploy/messages.py"| PTE_Entity["PytorchEngineConfig"]
    end
    
    subgraph "Memory & Scheduling"
        PTE_Entity -->|"lmdeploy/pytorch/config.py"| CCH["CacheConfig"]
        PTE_Entity -->|"lmdeploy/pytorch/config.py"| SCH["SchedulerConfig"]
    end
    
    subgraph "Distributed Strategy"
        PTE_Entity -->|"lmdeploy/pytorch/config.py"| DC["DistConfig"]
        DC -->|"TPMode"| TPM["TPMode"]
    end
```

**Sources:** [lmdeploy/pytorch/config.py:96-176](), [lmdeploy/messages.py:35]()

## Comparison and Trade-offs

| Aspect | TurboMind | PyTorch Engine |
|--------|-----------|----------------|
| **Implementation** | C++ core with Python bindings | Python/PyTorch |
| **Parallelism** | TP, DP, CP [lmdeploy/turbomind/turbomind.py:103]() | TP, DP, EP (Expert Parallel) [lmdeploy/pytorch/config.py:159-170]() |
| **KV Cache Quant** | INT4, INT8, FP8, TurboQuant [lmdeploy/messages.py:20-27]() | INT4, INT8, FP8 [lmdeploy/pytorch/config.py:121]() |
| **Model Format** | HF, AWQ, GPTQ, FP8, MXFP4 [lmdeploy/cli/utils.py:144-149]() | HF, AWQ, GPTQ [lmdeploy/pytorch/config.py:44-50]() |
| **Serving Role** | Hybrid, Prefill, Decode [lmdeploy/messages.py:11]() | Hybrid, Prefill, Decode [lmdeploy/pytorch/config.py:132]() |

**Sources:** [lmdeploy/messages.py:20-27](), [lmdeploy/turbomind/turbomind.py:103](), [lmdeploy/pytorch/config.py:121-170](), [lmdeploy/cli/utils.py:144-149]()

## When to Use Each Engine

### Use TurboMind When:
- **Maximum performance** is required for standard LLM architectures (e.g., Llama, InternLM, Qwen).
- You are deploying on **NVIDIA GPUs** (V100, A100, H100, etc.) where MXFP4 or optimized FP8 kernels provide significant speedups [README.md:38-39]().
- You need specialized quantization like **MXFP4** or **TurboQuant** [lmdeploy/messages.py:27](), [lmdeploy/cli/utils.py:149]().
- You require **Context Parallelism (CP)** for extremely long sequences [lmdeploy/turbomind/turbomind.py:100]().

### Use PyTorch Engine When:
- You need to deploy on **non-NVIDIA hardware** such as **Huawei Ascend** or **AMD ROCm** [README.md:51](), [docs/en/supported_models/supported_models.md:62-100]().
- You are using **Mixture-of-Experts (MoE)** models that benefit from **Expert Parallelism (EP)** [lmdeploy/pytorch/config.py:160]().
- You require **CUDA Graph** optimization for smaller batch sizes to reduce overhead [README.md:52]().
- You are implementing **Disaggregated Serving** (Prefill-Decode separation) via DLSlime or Mooncake integration [lmdeploy/pytorch/config.py:131-133](), [README.md:40]().
- You are using models with **Sliding Window Attention** (e.g., Mistral, Qwen1.5) which TurboMind does not currently support [docs/en/supported_models/supported_models.md:57]().

---

For implementation details of each engine, see:
- [TurboMind Engine](#2.1) for C++/CUDA engine internals and weight processing.
- [PyTorch Engine](#2.2) for the Python-based engine architecture and execution strategies.
- [Engine Configuration](#2.3) for a deep dive into `TurbomindEngineConfig` and `PytorchEngineConfig`.
- [Memory Management and KV Cache](#2.5) for details on paging and cache policies.

---

# Page: TurboMind Engine

# TurboMind Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [builder/windows/README.md](builder/windows/README.md)
- [lmdeploy/cli/chat.py](lmdeploy/cli/chat.py)
- [lmdeploy/cli/cli.py](lmdeploy/cli/cli.py)
- [lmdeploy/cli/entrypoint.py](lmdeploy/cli/entrypoint.py)
- [lmdeploy/cli/serve.py](lmdeploy/cli/serve.py)
- [lmdeploy/cli/utils.py](lmdeploy/cli/utils.py)
- [lmdeploy/messages.py](lmdeploy/messages.py)
- [lmdeploy/pytorch/config.py](lmdeploy/pytorch/config.py)
- [lmdeploy/pytorch/engine/config_builder.py](lmdeploy/pytorch/engine/config_builder.py)
- [lmdeploy/serve/openai/api_client.py](lmdeploy/serve/openai/api_client.py)
- [lmdeploy/serve/openai/api_server.py](lmdeploy/serve/openai/api_server.py)
- [lmdeploy/serve/openai/protocol.py](lmdeploy/serve/openai/protocol.py)
- [lmdeploy/serve/proxy/proxy.py](lmdeploy/serve/proxy/proxy.py)
- [lmdeploy/turbomind/__init__.py](lmdeploy/turbomind/__init__.py)
- [lmdeploy/turbomind/converter.py](lmdeploy/turbomind/converter.py)
- [lmdeploy/turbomind/linear.py](lmdeploy/turbomind/linear.py)
- [lmdeploy/turbomind/turbomind.py](lmdeploy/turbomind/turbomind.py)
- [lmdeploy/turbomind/weight_format.py](lmdeploy/turbomind/weight_format.py)
- [src/turbomind/comm/CMakeLists.txt](src/turbomind/comm/CMakeLists.txt)
- [src/turbomind/comm/cuda_ipc/CMakeLists.txt](src/turbomind/comm/cuda_ipc/CMakeLists.txt)
- [src/turbomind/comm/gloo/CMakeLists.txt](src/turbomind/comm/gloo/CMakeLists.txt)
- [src/turbomind/comm/nccl/CMakeLists.txt](src/turbomind/comm/nccl/CMakeLists.txt)
- [src/turbomind/core/CMakeLists.txt](src/turbomind/core/CMakeLists.txt)
- [src/turbomind/engine/CMakeLists.txt](src/turbomind/engine/CMakeLists.txt)
- [src/turbomind/engine/engine.cc](src/turbomind/engine/engine.cc)
- [src/turbomind/kernels/CMakeLists.txt](src/turbomind/kernels/CMakeLists.txt)
- [src/turbomind/kernels/attention/attention_params.h](src/turbomind/kernels/attention/attention_params.h)
- [src/turbomind/kernels/attention/attention_universal.h](src/turbomind/kernels/attention/attention_universal.h)
- [src/turbomind/kernels/attention/cp_utils.cu](src/turbomind/kernels/attention/cp_utils.cu)
- [src/turbomind/kernels/attention/cp_utils.h](src/turbomind/kernels/attention/cp_utils.h)
- [src/turbomind/kernels/attention/decoding.cu](src/turbomind/kernels/attention/decoding.cu)
- [src/turbomind/kernels/attention/kv_cache_utils_v2.cu](src/turbomind/kernels/attention/kv_cache_utils_v2.cu)
- [src/turbomind/kernels/attention/kv_cache_utils_v2.h](src/turbomind/kernels/attention/kv_cache_utils_v2.h)
- [src/turbomind/kernels/attention/test_attention.cu](src/turbomind/kernels/attention/test_attention.cu)
- [src/turbomind/kernels/gemm/moe_utils_v2.cu](src/turbomind/kernels/gemm/moe_utils_v2.cu)
- [src/turbomind/kernels/gemm/moe_utils_v2.h](src/turbomind/kernels/gemm/moe_utils_v2.h)
- [src/turbomind/kernels/gemm/test/test_moe_utils.cu](src/turbomind/kernels/gemm/test/test_moe_utils.cu)
- [src/turbomind/kernels/norm/rms_norm.cu](src/turbomind/kernels/norm/rms_norm.cu)
- [src/turbomind/kernels/norm/rms_norm.h](src/turbomind/kernels/norm/rms_norm.h)
- [src/turbomind/models/CMakeLists.txt](src/turbomind/models/CMakeLists.txt)
- [src/turbomind/models/llama/BlockManager.cc](src/turbomind/models/llama/BlockManager.cc)
- [src/turbomind/models/llama/BlockManager.h](src/turbomind/models/llama/BlockManager.h)
- [src/turbomind/models/llama/BlockTrie.cc](src/turbomind/models/llama/BlockTrie.cc)
- [src/turbomind/models/llama/BlockTrie.h](src/turbomind/models/llama/BlockTrie.h)
- [src/turbomind/models/llama/CMakeLists.txt](src/turbomind/models/llama/CMakeLists.txt)
- [src/turbomind/models/llama/GatedDeltaNetLayer.cc](src/turbomind/models/llama/GatedDeltaNetLayer.cc)
- [src/turbomind/models/llama/LlamaFfnLayer.cc](src/turbomind/models/llama/LlamaFfnLayer.cc)
- [src/turbomind/models/llama/LlamaFfnLayer.h](src/turbomind/models/llama/LlamaFfnLayer.h)
- [src/turbomind/models/llama/SequenceManager.cc](src/turbomind/models/llama/SequenceManager.cc)
- [src/turbomind/models/llama/SequenceManager.h](src/turbomind/models/llama/SequenceManager.h)
- [src/turbomind/models/llama/llama_params.h](src/turbomind/models/llama/llama_params.h)
- [src/turbomind/models/llama/mla_utils.cu](src/turbomind/models/llama/mla_utils.cu)
- [src/turbomind/models/llama/moe_ffn_layer.cc](src/turbomind/models/llama/moe_ffn_layer.cc)
- [src/turbomind/models/llama/moe_ffn_layer.h](src/turbomind/models/llama/moe_ffn_layer.h)
- [src/turbomind/models/llama/unified_attention_layer.cc](src/turbomind/models/llama/unified_attention_layer.cc)
- [src/turbomind/models/llama/unified_attention_layer.h](src/turbomind/models/llama/unified_attention_layer.h)
- [src/turbomind/models/llama/unified_decoder.cc](src/turbomind/models/llama/unified_decoder.cc)
- [src/turbomind/models/llama/unified_decoder.h](src/turbomind/models/llama/unified_decoder.h)
- [src/turbomind/python/CMakeLists.txt](src/turbomind/python/CMakeLists.txt)
- [src/turbomind/python/bind.cpp](src/turbomind/python/bind.cpp)
- [src/turbomind/turbomind.cc](src/turbomind/turbomind.cc)
- [src/turbomind/utils/CMakeLists.txt](src/turbomind/utils/CMakeLists.txt)

</details>



TurboMind is LMDeploy's high-performance C++/CUDA inference backend optimized for maximum throughput and minimal latency. It implements custom kernels, persistent batching, and memory-efficient KV cache management to achieve state-of-the-art inference performance on NVIDIA GPUs.

**Scope**: This page covers TurboMind's C++/CUDA architecture, model conversion pipeline, weight management, Python bindings, and performance optimizations.

---

## Architecture Overview

TurboMind is a C++/CUDA inference backend exposed to Python through pybind11 bindings. The system follows a pipeline: model conversion → weight loading → request batching → inference execution.

### Component Hierarchy

```mermaid
graph TB
    subgraph "Python API Layer"
        TurboMind["TurboMind<br/>lmdeploy/turbomind/turbomind.py"]
        TMInstance["TurboMindInstance"]
    end
    
    subgraph "Python-C++ Bridge"
        BindCpp["_turbomind module<br/>src/turbomind/python/bind.cpp<br/>PYBIND11_MODULE"]
        AbstractModel["AbstractTransformerModel<br/>(pybind11 wrapper)"]
        ModelRequest["ModelRequest<br/>(pybind11 wrapper)"]
    end
    
    subgraph "C++ Model Lifecycle"
        TritonModel["LlamaTritonModel<br/>src/turbomind/triton_backend/llama/LlamaTritonModel.cc"]
        CreateShared["createSharedWeights()"]
        CreateEngine["createEngine()"]
    end
    
    subgraph "C++ Core Components"
        Weight["LlamaWeight<br/>src/turbomind/models/llama/LlamaWeight.h<br/>decoder_layer_weights[]"]
        Engine["Engine (LlamaBatch typedef)<br/>src/turbomind/models/llama/LlamaBatch.h"]
        Model["LlamaV2<br/>src/turbomind/models/llama/LlamaV2.h<br/>unified_decoder_"]
    end
    
    subgraph "Memory Subsystem"
        SeqMgr["SequenceManager<br/>src/turbomind/models/llama/SequenceManager.cc<br/>block_manager_"]
        BlkMgr["BlockManager<br/>src/turbomind/models/llama/BlockManager.cc<br/>blocks_, free_ids_"]
        BlkTrie["BlockTrie"]
    end
    
    subgraph "Inference Execution"
        Decoder["UnifiedDecoder<br/>src/turbomind/models/llama/unified_decoder.h<br/>attn_layer_, ffn_layer_"]
        AttnLayer["UnifiedAttentionLayer<br/>src/turbomind/models/llama/unified_attention_layer.cc"]
    end
    
    TurboMind --> BindCpp
    TMInstance --> ModelRequest
    
    BindCpp --> AbstractModel
    AbstractModel --> TritonModel
    
    TritonModel --> CreateShared
    TritonModel --> CreateEngine
    
    CreateShared --> Weight
    CreateEngine --> Engine
    
    Engine --> Model
    Engine --> SeqMgr
    
    Model --> Weight
    Model --> Decoder
    
    SeqMgr --> BlkMgr
    SeqMgr --> BlkTrie
```

**Key Classes and Their Roles**:

| C++ Class | Source File | Primary Responsibilities |
|-----------|-------------|--------------------------|
| `LlamaBatch` (typedef `Engine`) | [src/turbomind/models/llama/LlamaBatch.h]() | Request orchestration, batching, scheduling loop |
| `LlamaV2` | [src/turbomind/models/llama/LlamaV2.h]() | Forward pass execution, embedding lookup, layer iteration |
| `LlamaWeight` | [src/turbomind/models/llama/LlamaWeight.h]() | Weight storage, tensor parallelism distribution |
| `SequenceManager` | [src/turbomind/models/llama/SequenceManager.cc]() | Sequence lifecycle, KV block allocation, prefix cache matching |
| `BlockManager` | [src/turbomind/models/llama/BlockManager.cc]() | Physical KV block allocation, LRU eviction |
| `UnifiedDecoder` | [src/turbomind/models/llama/unified_decoder.h]() | Decoder layer execution (attention + FFN) |

**Sources**: [lmdeploy/turbomind/turbomind.py:111-176](), [src/turbomind/python/bind.cpp:39-158](), [src/turbomind/models/llama/SequenceManager.cc:34-146](), [src/turbomind/models/llama/unified_attention_layer.cc:95-181]()

---

## Python Interface and Model Initialization

The `TurboMind` class in Python provides the entry point for creating inference engines. It handles model format detection, configuration parsing, and engine initialization.

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant TurboMind as TurboMind<br/>(Python)
    participant Loader as Model Loader
    participant CppModel as AbstractTransformerModel<br/>(C++)
    participant SeqMgr as SequenceManager<br/>(C++)
    
    User->>TurboMind: __init__(model_path, engine_config)
    TurboMind->>TurboMind: update_parallel_config(_engine_config)
    
    TurboMind->>Loader: _from_hf(model_path, engine_config)
    Loader-->>TurboMind: model_comm, model_loader
    
    TurboMind->>TurboMind: _process_weights()
    TurboMind->>CppModel: model_comm.process_weight(gpu_id)
    
    TurboMind->>TurboMind: _create_engine()
    TurboMind->>CppModel: model_comm.create_engine(engine_config)
    CppModel->>SeqMgr: SequenceManager(params)
    SeqMgr->>SeqMgr: Initialize block_manager_
    
    TurboMind-->>User: TurboMind instance
```

**Sources**: [lmdeploy/turbomind/turbomind.py:126-185](), [lmdeploy/turbomind/turbomind.py:83-109](), [src/turbomind/models/llama/SequenceManager.cc:55-146]()

### Parallel Configuration
TurboMind supports complex parallelism strategies including Tensor Parallelism (TP), Data Parallelism (DP), and Context Parallelism (CP). The configuration is normalized in `update_parallel_config`.

| Parameter | Role |
|-----------|------|
| `attn_tp_size` | Tensor parallel size for attention layers [lmdeploy/turbomind/turbomind.py:71]() |
| `mlp_tp_size` | Tensor parallel size for MLP layers [lmdeploy/turbomind/turbomind.py:73]() |
| `attn_cp_size` | Context parallel size [lmdeploy/turbomind/turbomind.py:100]() |
| `outer_dp_size` | Global data parallel size [lmdeploy/turbomind/turbomind.py:74]() |

**Sources**: [lmdeploy/turbomind/turbomind.py:68-109]()

---

## Weight Management and Python Bindings

TurboMind uses DLPack to bridge Python (PyTorch/NumPy) tensors and C++ TurboMind tensors without copying.

### Tensor Conversion (bind.cpp)
The Python FFI uses `pybind11` to expose C++ structures. Key functions handle the conversion of memory types and data types:

- `getMemoryType`: Maps `DLDevice` to TurboMind's `DeviceType` (CPU, CPUpinned, DEVICE) [src/turbomind/python/bind.cpp:160-171]().
- `getDataType`: Maps `DLDataType` to TurboMind's `DataType` (bool, uint, int, float, half, bfloat16) [src/turbomind/python/bind.cpp:173-214]().
- `TritonTensorToDLManagedTensor`: Wraps a TurboMind C++ Tensor into a `DLManagedTensor` for Python consumption [src/turbomind/python/bind.cpp:82-158]().

### Python Utility Wrappers
In `turbomind.py`, these bindings are wrapped for easier use:
- `_np_dict_to_tm_dict`: Converts a dictionary of NumPy arrays to a TurboMind `TensorMap` [lmdeploy/turbomind/turbomind.py:48-54]().
- `_tm_dict_to_torch_dict`: Converts a TurboMind `TensorMap` back to PyTorch tensors [lmdeploy/turbomind/turbomind.py:57-65]().

**Sources**: [src/turbomind/python/bind.cpp:82-214](), [lmdeploy/turbomind/turbomind.py:48-65]()

---

## Inference Execution and Performance

### Unified Attention Layer
The `UnifiedAttentionLayer` is the core of TurboMind's performance. It manages:
- **KV Cache Allocation**: Interacts with `SequenceManager` to get block pointers for paged attention [src/turbomind/models/llama/unified_attention_layer.cc:144-152]().
- **RoPE**: Handles rotary positional embeddings, including dynamic NTK scaling [src/turbomind/models/llama/unified_attention_layer.cc:183-193]().
- **Workspace Management**: Allocates symmetry-aware workspaces for Context Parallelism [src/turbomind/models/llama/unified_attention_layer.cc:164-173]().

### Memory Management (SequenceManager)
`SequenceManager` manages the physical memory for KV caches:
- **Linear State Pool**: For models with linear attention/RNN components, it manages pools for `pooled_conv_states_` and `pooled_recurrent_states_` [src/turbomind/models/llama/SequenceManager.cc:84-102]().
- **Block Budgeting**: It calculates the number of available KV blocks based on free memory and model requirements [src/turbomind/models/llama/SequenceManager.cc:121-138]().
- **Prefix Caching**: If `enable_prefix_caching` is set, it initializes a `BlockTrie` to allow multiple requests to share common prefix blocks [src/turbomind/models/llama/SequenceManager.cc:142-145]().

**Sources**: [src/turbomind/models/llama/unified_attention_layer.cc:95-181](), [src/turbomind/models/llama/SequenceManager.cc:34-146]()

---

## Build System

TurboMind uses CMake to manage its C++/CUDA dependencies and compilation.

| Feature | CMake Implementation |
|---------|----------------------|
| **Multi-GPU** | Controlled by `BUILD_MULTI_GPU`, integrates with NCCL [CMakeLists.txt:41, 145-178]() |
| **Python FFI** | Controlled by `BUILD_PY_FFI` to generate `_turbomind` module [CMakeLists.txt:42]() |
| **CUDA Arch** | Supports FP16 and BF16 (if CUDA >= 11) [CMakeLists.txt:35-37]() |
| **Dependencies** | Uses `FetchContent` for `fmt`, `cutlass`, `yaml-cpp`, and `xgrammar` [CMakeLists.txt:49-126]() |

**Sources**: [CMakeLists.txt:15-206]()

---

# Page: PyTorch Engine

# PyTorch Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmdeploy/pytorch/backends/cuda/graph_runner.py](lmdeploy/pytorch/backends/cuda/graph_runner.py)
- [lmdeploy/pytorch/backends/cuda/op_backend.py](lmdeploy/pytorch/backends/cuda/op_backend.py)
- [lmdeploy/pytorch/backends/graph_runner.py](lmdeploy/pytorch/backends/graph_runner.py)
- [lmdeploy/pytorch/engine/base.py](lmdeploy/pytorch/engine/base.py)
- [lmdeploy/pytorch/engine/engine.py](lmdeploy/pytorch/engine/engine.py)
- [lmdeploy/pytorch/engine/engine_checker.py](lmdeploy/pytorch/engine/engine_checker.py)
- [lmdeploy/pytorch/engine/engine_instance.py](lmdeploy/pytorch/engine/engine_instance.py)
- [lmdeploy/pytorch/engine/engine_loop.py](lmdeploy/pytorch/engine/engine_loop.py)
- [lmdeploy/pytorch/engine/inputs_maker.py](lmdeploy/pytorch/engine/inputs_maker.py)
- [lmdeploy/pytorch/engine/logits_process.py](lmdeploy/pytorch/engine/logits_process.py)
- [lmdeploy/pytorch/engine/model_agent/agent.py](lmdeploy/pytorch/engine/model_agent/agent.py)
- [lmdeploy/pytorch/engine/request.py](lmdeploy/pytorch/engine/request.py)
- [lmdeploy/pytorch/kernels/cuda/multinomial_sampling.py](lmdeploy/pytorch/kernels/cuda/multinomial_sampling.py)
- [lmdeploy/pytorch/messages.py](lmdeploy/pytorch/messages.py)
- [lmdeploy/pytorch/model_inputs.py](lmdeploy/pytorch/model_inputs.py)
- [lmdeploy/pytorch/models/utils/cudagraph.py](lmdeploy/pytorch/models/utils/cudagraph.py)
- [lmdeploy/pytorch/multimodal/data_type.py](lmdeploy/pytorch/multimodal/data_type.py)
- [lmdeploy/pytorch/paging/scheduler.py](lmdeploy/pytorch/paging/scheduler.py)
- [lmdeploy/pytorch/strategies/ar/model_agent.py](lmdeploy/pytorch/strategies/ar/model_agent.py)
- [lmdeploy/pytorch/strategies/ar/sampling.py](lmdeploy/pytorch/strategies/ar/sampling.py)
- [lmdeploy/pytorch/strategies/ar_spec/__init__.py](lmdeploy/pytorch/strategies/ar_spec/__init__.py)
- [lmdeploy/pytorch/strategies/ar_spec/cudagraph.py](lmdeploy/pytorch/strategies/ar_spec/cudagraph.py)
- [lmdeploy/pytorch/strategies/ar_spec/model_inputs.py](lmdeploy/pytorch/strategies/ar_spec/model_inputs.py)
- [lmdeploy/pytorch/strategies/base/model_agent.py](lmdeploy/pytorch/strategies/base/model_agent.py)
- [lmdeploy/pytorch/strategies/base/model_inputs.py](lmdeploy/pytorch/strategies/base/model_inputs.py)
- [lmdeploy/pytorch/strategies/base/sampling.py](lmdeploy/pytorch/strategies/base/sampling.py)
- [lmdeploy/pytorch/strategies/dllm/model_agent.py](lmdeploy/pytorch/strategies/dllm/model_agent.py)
- [lmdeploy/serve/core/__init__.py](lmdeploy/serve/core/__init__.py)
- [lmdeploy/serve/core/health.py](lmdeploy/serve/core/health.py)
- [tests/pytorch/engine/test_cache_engine.py](tests/pytorch/engine/test_cache_engine.py)
- [tests/pytorch/engine/test_cudagraph_capture_batch_sizes.py](tests/pytorch/engine/test_cudagraph_capture_batch_sizes.py)
- [tests/pytorch/engine/test_engine_checker.py](tests/pytorch/engine/test_engine_checker.py)
- [tests/pytorch/engine/test_engine_sleep.py](tests/pytorch/engine/test_engine_sleep.py)
- [tests/pytorch/engine/test_inputs_maker.py](tests/pytorch/engine/test_inputs_maker.py)
- [tests/pytorch/engine/test_logits_process.py](tests/pytorch/engine/test_logits_process.py)
- [tests/pytorch/engine/test_model_agent.py](tests/pytorch/engine/test_model_agent.py)
- [tests/pytorch/engine/test_request.py](tests/pytorch/engine/test_request.py)
- [tests/pytorch/spec_decode/test_cudagraph_strategy.py](tests/pytorch/spec_decode/test_cudagraph_strategy.py)

</details>



The PyTorch Engine is LMDeploy's Python-based inference backend, providing a flexible and extensible architecture for LLM serving. It prioritizes model compatibility and ease of development, supporting a wide range of model architectures across multiple hardware platforms (NVIDIA CUDA, Huawei Ascend, AMD ROCm, etc.). The engine handles request scheduling, batching, KV cache management, and inference orchestration through a pure Python implementation.

For the C++/CUDA performance-optimized backend, see **TurboMind Engine**. For request lifecycle management, see **Request Management and Session Handling**.

## Architecture Overview

The PyTorch Engine follows a layered architecture where the `Engine` class serves as the main orchestrator, coordinating between the `Scheduler` for request batching, the `ModelAgent` for model inference, and various strategy factories for model-specific behavior.

### System Component Map
The following diagram bridges the natural language concepts to the specific code entities used in the PyTorch engine implementation.

```mermaid
graph TB
    subgraph "Engine Layer [lmdeploy/pytorch/engine/engine.py]"
        Engine["Engine Class<br/>(Main Orchestrator)"]
        RequestManager["RequestManager<br/>(Request Queue)"]
        ConfigBuilder["ConfigBuilder<br/>(Parameter Parser)"]
        EngineLoop["EngineLoop<br/>(Async Step Control)"]
    end
    
    subgraph "Scheduling Layer [lmdeploy/pytorch/paging/]"
        Scheduler["Scheduler Class<br/>(Batching & Paging)"]
        SequenceManager["SequenceManager<br/>(Sequence Tracking)"]
        BlockManager["BlockManager<br/>(Memory Allocation)"]
        BlockTrie["BlockTrie<br/>(Prefix Caching)"]
    end
    
    subgraph "Execution Layer [lmdeploy/pytorch/engine/executor/]"
        Executor["Executor<br/>(Uni/MP/Ray)"]
        ModelAgent["ModelAgent Class<br/>(Inference Execution)"]
        PatchedModel["build_patched_model()<br/>(HF Wrapper)"]
        InputsMaker["InputsMaker<br/>(Tensor Preparation)"]
    end
    
    subgraph "Infrastructure"
        CacheEngine["CacheEngine<br/>(KV Cache)"]
        StrategyFactory["StrategyFactory<br/>(Model-specific logic)"]
        LogitsProcessor["FusedLogitsProcessor<br/>(Sampling)"]
    end
    
    Engine --> RequestManager
    Engine --> Scheduler
    Engine --> Executor
    Engine --> EngineLoop
    
    Scheduler --> SequenceManager
    Scheduler --> BlockManager
    Scheduler --> BlockTrie
    
    Executor --> ModelAgent
    ModelAgent --> PatchedModel
    ModelAgent --> CacheEngine
    ModelAgent --> LogitsProcessor
    
    EngineLoop --> InputsMaker
    EngineLoop --> Executor
    
    Engine --> StrategyFactory
    ModelAgent --> StrategyFactory
```
**Sources:** [lmdeploy/pytorch/engine/engine.py:92-185](), [lmdeploy/pytorch/engine/model_agent/agent.py:156-203](), [lmdeploy/pytorch/paging/scheduler.py:73-104](), [lmdeploy/pytorch/engine/engine_loop.py:106-148]()

## Core Components

### Engine Class
The `Engine` class ([lmdeploy/pytorch/engine/engine.py:92-185]()) is the central entry point. It initializes all subsystems, including the executor, scheduler, and request manager. It manages the high-level request lifecycle from submission to response generation.

**Key Initialization Steps:**
1.  **Config Building**: Uses `ConfigBuilder` to generate `SchedulerConfig`, `CacheConfig`, and `DistConfig` from the user-provided `PytorchEngineConfig` ([lmdeploy/pytorch/engine/engine.py:137-141]()).
2.  **Executor Setup**: Calls `build_executor()` to prepare the execution environment (Single GPU, Multiprocessing, or Ray) ([lmdeploy/pytorch/engine/engine.py:152-164]()).
3.  **Strategy Selection**: Builds strategies for sampling, sequence management, and model agent behavior via `build_strategy_factory()` ([lmdeploy/pytorch/engine/engine.py:168-174]()).
4.  **Scheduler Initialization**: Creates the `Scheduler` using the built configs and sequence metadata ([lmdeploy/pytorch/engine/engine.py:183]()).

**Sources:** [lmdeploy/pytorch/engine/engine.py:92-185](), [lmdeploy/pytorch/engine/executor.py:1-33]()

### ModelAgent
The `ModelAgent` ([lmdeploy/pytorch/engine/model_agent/agent.py:1-45]()) is responsible for the actual execution of the model on the hardware. It encapsulates the patched model and manages the `CacheEngine`.

**Primary Responsibilities:**
-   **Model Forward**: Executes `model_forward` ([lmdeploy/pytorch/engine/model_agent/agent.py:156-203]()) which handles the context building, KV cache interaction, and the actual PyTorch forward call.
-   **Sampling**: Uses `FusedLogitsProcessor` to transform raw logits into token IDs based on `SamplingParam` ([lmdeploy/pytorch/engine/logits_process.py:23-23]()).
-   **Cache Swapping**: Coordinates with the `CacheEngine` to perform `swap_in` and `swap_out` operations between CPU and GPU memory ([lmdeploy/pytorch/engine/model_agent/agent.py:139-153]()).

**Sources:** [lmdeploy/pytorch/engine/model_agent/agent.py:156-203](), [lmdeploy/pytorch/engine/model_agent/agent.py:139-153](), [lmdeploy/pytorch/engine/logits_process.py:23-23]()

## Execution Strategies and Sampling

LMDeploy uses a strategy-based system to handle different model paradigms (Autoregressive, Speculative, etc.).

### Sampling Pipeline
The sampling process transforms raw logits into next-token predictions. This is primarily handled by the `SamplingStrategy` and the `FusedLogitsProcessor` ([lmdeploy/pytorch/engine/logits_process.py:23-23]()).

| Operation | Implementation | Description |
| :--- | :--- | :--- |
| **Temperature** | `_process_temperature_` | Scales logits to control randomness ([lmdeploy/pytorch/engine/logits_process.py:17-21]()). |
| **Repetition Penalty** | `_process_repetition_penalty_` | Penalizes tokens already present in the sequence ([lmdeploy/pytorch/engine/logits_process.py:59-66]()). |
| **Top-K / Top-P / Min-P** | `_filter_topk_sorted_`, `_filter_topp_sorted_`, `_filter_minp_sorted_` | Truncates the probability distribution ([lmdeploy/pytorch/engine/logits_process.py:68-96]()). |
| **Bad Words** | `_process_bad_words_` | Sets scores of forbidden tokens to `-inf` ([lmdeploy/pytorch/engine/logits_process.py:24-56]()). |
| **N-Gram Filter** | `ngram` | Prevents repetitive n-gram patterns ([lmdeploy/pytorch/engine/logits_process.py:103-143]()). |

**Sources:** [lmdeploy/pytorch/engine/logits_process.py:17-143](), [lmdeploy/pytorch/messages.py:101-185]()

## CUDA Graph Optimization

To reduce CPU overhead and kernel launch latency during the decoding phase, the PyTorch engine supports **CUDA Graphs**.

### Graph Capture and Replay
The engine uses specialized runners to manage the lifecycle of CUDA graphs. LMDeploy supports capturing multiple graphs for different batch sizes to maximize coverage ([lmdeploy/pytorch/backends/cuda/graph_runner.py:41-57]()).

1.  **Capture**: During a warmup phase, the engine records the GPU operations into a graph using `CUDASingleGraphRunner.capture()` ([lmdeploy/pytorch/backends/cuda/graph_runner.py:115-143]()).
2.  **Input Buffers**: Static input buffers are created for `input_ids`, `position_ids`, and `block_offsets` via `make_buffers_cudagraph()` ([lmdeploy/pytorch/models/utils/cudagraph.py:145-210]()).
3.  **Replay**: For subsequent decoding steps with the same batch size, the engine simply updates the static buffers and calls `_graph.replay()` ([lmdeploy/pytorch/backends/cuda/graph_runner.py:146-159]()), bypassing standard PyTorch overhead.

```mermaid
sequenceDiagram
    participant MA as ModelAgent
    participant GR as CUDAGraphRunner
    participant CG as CUDASingleGraphRunner
    participant GPU as GPU Device
    
    MA->>GR: forward(inputs)
    alt Graph exists for Batch Size
        GR->>CG: forward(**kwargs)
        CG->>CG: fill_buffers_cudagraph()
        CG->>GPU: _graph.replay()
    else No Graph / New Batch Size
        GR->>CG: capture(**kwargs)
        CG->>GPU: Warmup & Record (torch.cuda.graph)
        CG->>CG: Store CUDAGraph
    end
    GR-->>MA: return output_buffers
```
**Sources:** [lmdeploy/pytorch/backends/cuda/graph_runner.py:65-160](), [lmdeploy/pytorch/models/utils/cudagraph.py:145-210](), [lmdeploy/pytorch/backends/cuda/op_backend.py:139-166]()

## Speculative Decoding

LMDeploy implements speculative decoding to accelerate inference by using a small "draft" model to predict multiple tokens, which are then verified by the "target" model in a single forward pass.

-   **Speculative Configuration**: The `SpeculativeConfig` is used to initialize the draft model and verification parameters ([lmdeploy/messages.py:12]()).
-   **Hardware Requirements**: Speculative decoding on CUDA requires FlashAttention-3 (FA3) unless using FlashMLA, as standard Triton kernels may not handle multi-token decoding queries efficiently ([lmdeploy/pytorch/backends/cuda/graph_runner.py:181-189]()).
-   **Execution Loop**: The `EngineLoop` coordinates the speculative token generation and validation flow ([lmdeploy/pytorch/engine/engine_loop.py:79-104]()).

**Sources:** [lmdeploy/messages.py:12](), [lmdeploy/pytorch/engine/engine.py:143-149](), [lmdeploy/pytorch/backends/cuda/graph_runner.py:181-189]()

## Data Flow: From Request to Token

The following diagram illustrates how a request flows through the code entities of the PyTorch engine.

```mermaid
flowchart LR
    subgraph "Request Entry"
        Req["Request(ADD_MESSAGE)"] --> RM["RequestManager.step()"]
    end

    subgraph "Scheduling"
        RM --> Sched["Scheduler.schedule()"]
        Sched --> Seq["SchedulerSequence"]
    end

    subgraph "Input Preparation"
        Seq --> IM["InputsMaker.make_inputs()"]
        IM --> MI["ModelInputs"]
    end

    subgraph "Inference"
        MI --> MA["ModelAgent.model_forward()"]
        MA --> PM["PatchedModel(**input_dict)"]
        PM --> Logits["Logits Tensor"]
    end

    subgraph "Output Generation"
        Logits --> FP["FusedLogitsProcessor"]
        FP --> Tokens["next_token_ids"]
        Tokens --> RM
    end
```
**Sources:** [lmdeploy/pytorch/engine/engine.py:78-89](), [lmdeploy/pytorch/engine/model_agent/agent.py:156-203](), [lmdeploy/pytorch/engine/logits_process.py:23-23](), [lmdeploy/pytorch/paging/scheduler.py:73-104](), [lmdeploy/pytorch/engine/inputs_maker.py:1-10]()

---

# Page: Engine Configuration

# Engine Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/inference/turbomind_config.md](docs/en/inference/turbomind_config.md)
- [docs/zh_cn/inference/turbomind_config.md](docs/zh_cn/inference/turbomind_config.md)
- [lmdeploy/cli/chat.py](lmdeploy/cli/chat.py)
- [lmdeploy/cli/cli.py](lmdeploy/cli/cli.py)
- [lmdeploy/cli/entrypoint.py](lmdeploy/cli/entrypoint.py)
- [lmdeploy/cli/serve.py](lmdeploy/cli/serve.py)
- [lmdeploy/cli/utils.py](lmdeploy/cli/utils.py)
- [lmdeploy/lite/quantization/weight/quant_utils.py](lmdeploy/lite/quantization/weight/quant_utils.py)
- [lmdeploy/messages.py](lmdeploy/messages.py)
- [lmdeploy/pytorch/backends/attention.py](lmdeploy/pytorch/backends/attention.py)
- [lmdeploy/pytorch/check_env/__init__.py](lmdeploy/pytorch/check_env/__init__.py)
- [lmdeploy/pytorch/check_env/triton_custom_add.py](lmdeploy/pytorch/check_env/triton_custom_add.py)
- [lmdeploy/pytorch/config.py](lmdeploy/pytorch/config.py)
- [lmdeploy/pytorch/configurations/builder.py](lmdeploy/pytorch/configurations/builder.py)
- [lmdeploy/pytorch/configurations/default.py](lmdeploy/pytorch/configurations/default.py)
- [lmdeploy/pytorch/configurations/internvl.py](lmdeploy/pytorch/configurations/internvl.py)
- [lmdeploy/pytorch/configurations/llava_hf.py](lmdeploy/pytorch/configurations/llava_hf.py)
- [lmdeploy/pytorch/engine/config_builder.py](lmdeploy/pytorch/engine/config_builder.py)
- [lmdeploy/pytorch/kernels/cuda/__init__.py](lmdeploy/pytorch/kernels/cuda/__init__.py)
- [lmdeploy/pytorch/kernels/cuda/w8a8_triton_kernels.py](lmdeploy/pytorch/kernels/cuda/w8a8_triton_kernels.py)
- [lmdeploy/pytorch/kernels/default/__init__.py](lmdeploy/pytorch/kernels/default/__init__.py)
- [lmdeploy/pytorch/models/patch.py](lmdeploy/pytorch/models/patch.py)
- [lmdeploy/serve/openai/api_client.py](lmdeploy/serve/openai/api_client.py)
- [lmdeploy/serve/openai/api_server.py](lmdeploy/serve/openai/api_server.py)
- [lmdeploy/serve/openai/protocol.py](lmdeploy/serve/openai/protocol.py)
- [lmdeploy/serve/proxy/proxy.py](lmdeploy/serve/proxy/proxy.py)
- [lmdeploy/turbomind/turbomind.py](lmdeploy/turbomind/turbomind.py)
- [src/turbomind/python/bind.cpp](src/turbomind/python/bind.cpp)

</details>



## Overview

This page documents the configuration systems for both the PyTorch and TurboMind inference engines in LMDeploy. Engine configuration controls all aspects of model inference including performance parameters, memory management, parallelism strategies, and optimization settings.

**Scope**: This page covers the configuration data structures and parameters defined in `lmdeploy/messages.py` and `lmdeploy/pytorch/config.py`. For implementation details of the engines themselves, see [TurboMind Engine](2.1) and [PyTorch Engine](2.2).

## Configuration Architecture

Engine configurations follow a hierarchical structure where a top-level engine config (`PytorchEngineConfig` or `TurbomindEngineConfig`) is decomposed into specialized sub-configurations during engine initialization.

### Configuration Flow Diagram

Title: "Engine Configuration Decomposition Flow"
```mermaid
graph TB
    subgraph "User_Layer"
        ["UserPyTorch"] -- "PytorchEngineConfig<br/>lmdeploy.messages" --> ["ConfigBuilder"]
        ["UserTurboMind"] -- "TurbomindEngineConfig<br/>lmdeploy.messages" --> ["TM_Update"]
    end
    
    subgraph "PyTorch_Engine_Initialization"
        ["ConfigBuilder"] -- "lmdeploy.pytorch.engine.config_builder" --> ["SchedulerConfig"]
        ["ConfigBuilder"] --> ["CacheConfig"]
        ["ConfigBuilder"] --> ["BackendConfig"]
        ["ConfigBuilder"] --> ["DistConfig"]
        
        ["SchedulerConfig"] -- "max_batches, max_session_len,<br/>eviction_type, prefill_interval" --> ["PyTorchEngine"]
        ["CacheConfig"] -- "block_size, num_gpu_blocks,<br/>num_cpu_blocks, window_size" --> ["PyTorchEngine"]
        ["BackendConfig"] -- "eager_mode, device_type" --> ["PyTorchEngine"]
        ["DistConfig"] -- "tp, dp, ep, world_size,<br/>attn_tp, mlp_tp, moe_tp" --> ["PyTorchEngine"]
    end
    
    subgraph "TurboMind_Model_Initialization"
        ["TM_Update"] -- "update_parallel_config<br/>lmdeploy.turbomind.turbomind" --> ["TM_Model"]
        ["TM_Model"] -- "TurboMind<br/>lmdeploy.turbomind.turbomind.TurboMind" --> ["TurboMindEngine"]
    end
    
    subgraph "Engine_Instances"
        ["PyTorchEngine"] -- "Engine (PyTorch)<br/>lmdeploy.pytorch.engine.engine.Engine" --> ["Runtime"]
        ["TurboMindEngine"] -- "TurboMind (C++)<br/>_turbomind.so" --> ["Runtime"]
    end
```
**Sources**: [lmdeploy/pytorch/config.py:88-164](), [lmdeploy/turbomind/turbomind.py:83-110](), [lmdeploy/messages.py:388-580]()

## PyTorch Engine Configuration

The PyTorch engine uses `PytorchEngineConfig` as its top-level configuration class (defined in `lmdeploy/messages.py`), which is then processed to create internal config objects in `lmdeploy/pytorch/config.py`.

### PytorchEngineConfig Parameters

The `PytorchEngineConfig` class provides parameters that are mapped to internal configuration categories:

| Category | Parameters | Description |
|----------|-----------|-------------|
| **Parallelism** | `tp`, `dp`, `ep` | Tensor, data, and expert parallelism settings [lmdeploy/messages.py:410-412]() |
| **Memory** | `cache_max_entry_count`, `cache_block_seq_len` | KV cache sizing and block allocation [lmdeploy/messages.py:404-405]() |
| **Performance** | `prefill_interval`, `enable_prefix_caching`, `eager_mode` | Scheduling and optimization toggles [lmdeploy/messages.py:408-417]() |
| **Hardware** | `device_type`, `distributed_executor_backend` | Device targeting and distribution backend [lmdeploy/messages.py:403-416]() |
| **Model** | `dtype`, `download_dir`, `revision`, `adapters` | Weight precision and LoRA adapter management [lmdeploy/messages.py:399-402]() |

### Internal Configuration Classes

#### SchedulerConfig
Controls the request scheduling behavior, including adapter limits and eviction strategies.

```python
@dataclass
class SchedulerConfig:
    max_batches: int              # Maximum concurrent sequences
    max_session_len: int          # Maximum tokens per session
    max_request_output_len: int   # Default output tokens (512)
    eviction_type: str            # "recompute" strategy
    prefill_interval: int         # Tokens between prefill checks
    max_active_adapters: int      # LoRA adapter limit
```
**Sources**: [lmdeploy/pytorch/config.py:96-105]()

#### CacheConfig
Manages KV cache allocation and behavior, including support for Disaggregated LLM Serving roles via `EngineRole` and specific budgets for prefix caching states.

```python
@dataclass
class CacheConfig:
    block_size: int                # Tokens per cache block
    num_cpu_blocks: int            # CPU memory blocks
    num_gpu_blocks: int            # GPU memory blocks
    cache_max_entry_count: float   # Max GPU memory fraction (default: 0.8)
    enable_prefix_caching: bool    # Enable automatic prefix caching
    quant_policy: QuantPolicy      # KV cache quantization (NONE, INT4, INT8, FP8)
    role: EngineRole               # Prefill, Decode, or Hybrid (Hybrid is default)
    prefix_cache_state_budget: int # Budget for prefix cache states
```
**Sources**: [lmdeploy/pytorch/config.py:108-134](), [lmdeploy/pytorch/config.py:137-138]()

#### DistConfig
Configures distributed execution and complex parallelism modes. It supports independent TP settings for Attention, MLP, and MoE layers, and provides a `DP_TP` mode for MLP and MoE.

```python
@dataclass
class DistConfig:
    dp: int                    # Data parallelism degree
    tp: int                    # Tensor parallelism degree
    ep: int                    # Expert parallelism degree
    attn_tp: int               # TP for attention layers
    mlp_tp: int                # TP for MLP layers
    moe_tp: int                # TP for moe layers
    mlp_tp_mode: TPMode        # DEFAULT or DP_TP mode
```
**Sources**: [lmdeploy/pytorch/config.py:158-175]()

## TurboMind Engine Configuration

TurboMind uses `TurbomindEngineConfig` (defined in `lmdeploy/messages.py`). Unlike the PyTorch engine, TurboMind performs significant parallelism calculations during initialization via `update_parallel_config`.

### Parallel Configuration Logic

TurboMind calculates complex parallelism parameters (DP, TP, CP) to optimize communication overhead. It ensures that the product of parallelism degrees matches the available `device_num`. The logic handles the relationship between Attention TP and MLP TP sizes.

```python
def update_parallel_config(cfg: TurbomindEngineConfig):
    # Derives outer_dp_size, attn_dp_size, attn_tp_size, etc.
    # Logic ensures: attn_dp_size * attn_tp_size * attn_cp_size == mlp_dp_size * mlp_tp_size
    # and: attn_dp_size * attn_tp_size * attn_cp_size * outer_dp_size == device_num
```
**Sources**: [lmdeploy/turbomind/turbomind.py:83-104]()

### TurboMind Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_format` | str | `hf`, `awq`, `gptq`, `fp8`, `mxfp4`, etc. [lmdeploy/messages.py:539]() |
| `rope_scaling_factor`| float| Scaling factor for RoPE [lmdeploy/messages.py:534]() |
| `cache_max_entry_count`| float| GPU memory utilization for KV cache [lmdeploy/messages.py:531]() |
| `cache_block_seq_len` | int | KV cache block size (default: 64) [lmdeploy/messages.py:532]() |
| `quant_policy` | int | KV cache quantization (0, 4, 8, 16, 17, 42) [lmdeploy/messages.py:20-27]() |

**Sources**: [lmdeploy/messages.py:521-580]()

## Generation and Sampling Configuration

Runtime behavior for individual requests is controlled by `GenerationConfig` (defined in `lmdeploy/messages.py`). This includes parameters for sampling, constraints (JSON/Regex), and disaggregation-specific flags.

### GenerationConfig Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_new_tokens` | int | 512 | Max tokens to generate |
| `do_sample` | bool | False | Use sampling vs greedy decoding |
| `temperature` | float | 0.8 | Sampling temperature |
| `top_p` | float | 1.0 | Nucleus sampling threshold |
| `repetition_penalty`| float | 1.0 | Penalty for repeated tokens |
| `stop_token_ids` | list[int]| None | IDs that trigger generation stop |
| `response_format` | dict | None | JSON schema or Regex constraints [lmdeploy/messages.py:77-106]() |
| `with_cache` | bool | False | For disaggregation cache handling [lmdeploy/messages.py:143]() |

**Sources**: [lmdeploy/messages.py:36-137]()

## API and CLI Integration

Configurations are typically initialized via the LMDeploy CLI using the `ArgumentHelper` utility.

### CLI to Engine Mapping

Title: "CLI Argument to Code Entity Mapping"
```mermaid
graph LR
    subgraph "CLI_Parsing"
        ["CLI_Serve"] -- "lmdeploy serve api_server<br/>lmdeploy/cli/serve.py" --> ["ArgHelper"]
        ["ArgHelper"] -- "lmdeploy/cli/utils.py" --> ["ConvertArgs"]
        ["ArgHelper"] --> ["GetSpec"]
    end
    
    subgraph "Logic"
        ["ConvertArgs"] -- "convert_args" --> ["PEC"]
        ["ConvertArgs"] --> ["TEC"]
        ["GetSpec"] -- "get_speculative_config" --> ["SC"]
    end
    
    subgraph "Output_Configs"
        ["PEC"] -- "PytorchEngineConfig<br/>lmdeploy.messages" --> ["Engine"]
        ["TEC"] -- "TurbomindEngineConfig<br/>lmdeploy.messages" --> ["TurboMind"]
        ["SC"] -- "SpeculativeConfig<br/>lmdeploy.messages" --> ["Engine"]
    end
```
**Sources**: [lmdeploy/cli/utils.py:31-35](), [lmdeploy/cli/utils.py:91-102](), [lmdeploy/cli/serve.py:97-147]()

### API Server Arguments
The `SubCliServe.api_server` command defines extensive arguments for both engines, including specific flags for Disaggregated LLM Serving (PD Disaggregation) such as `--role` and `--migration-backend`.

| Argument | Code Mapping | Role |
|----------|--------------|------|
| `--role` | `EngineRole` | Sets node as Prefill, Decode, or Hybrid [lmdeploy/cli/serve.py:131]() |
| `--migration-backend` | `MigrationBackend` | Sets KV cache migration protocol (e.g., DLSlime) [lmdeploy/cli/serve.py:132]() |
| `--tp` | `tp` | Tensor Parallelism degree [lmdeploy/cli/serve.py:116]() |
| `--cache-max-entry-count` | `cache_max_entry_count` | KV Cache memory limit [lmdeploy/cli/serve.py:119]() |

**Sources**: [lmdeploy/cli/serve.py:113-137]()

---

# Page: Request Management and Session Handling

# Request Management and Session Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmdeploy/pipeline.py](lmdeploy/pipeline.py)
- [lmdeploy/pytorch/engine/engine.py](lmdeploy/pytorch/engine/engine.py)
- [lmdeploy/pytorch/engine/engine_instance.py](lmdeploy/pytorch/engine/engine_instance.py)
- [lmdeploy/pytorch/engine/guided_process.py](lmdeploy/pytorch/engine/guided_process.py)
- [lmdeploy/pytorch/engine/mp_engine/base.py](lmdeploy/pytorch/engine/mp_engine/base.py)
- [lmdeploy/pytorch/engine/mp_engine/base_worker.py](lmdeploy/pytorch/engine/mp_engine/base_worker.py)
- [lmdeploy/pytorch/engine/mp_engine/ray_engine.py](lmdeploy/pytorch/engine/mp_engine/ray_engine.py)
- [lmdeploy/pytorch/engine/mp_engine/zmq_engine.py](lmdeploy/pytorch/engine/mp_engine/zmq_engine.py)
- [lmdeploy/pytorch/engine/mp_engine/zmq_rpc.py](lmdeploy/pytorch/engine/mp_engine/zmq_rpc.py)
- [lmdeploy/pytorch/engine/request.py](lmdeploy/pytorch/engine/request.py)
- [lmdeploy/pytorch/messages.py](lmdeploy/pytorch/messages.py)
- [lmdeploy/pytorch/ray.py](lmdeploy/pytorch/ray.py)
- [lmdeploy/serve/core/async_engine.py](lmdeploy/serve/core/async_engine.py)
- [lmdeploy/serve/managers/session_manager.py](lmdeploy/serve/managers/session_manager.py)
- [lmdeploy/tokenizer.py](lmdeploy/tokenizer.py)
- [tests/pytorch/engine/test_zmq_rpc.py](tests/pytorch/engine/test_zmq_rpc.py)
- [tests/test_lmdeploy/test_grammar.py](tests/test_lmdeploy/test_grammar.py)
- [tests/test_lmdeploy/test_pipeline.py](tests/test_lmdeploy/test_pipeline.py)
- [tests/test_lmdeploy/test_tokenizer.py](tests/test_lmdeploy/test_tokenizer.py)
- [tests/test_lmdeploy/test_vl/test_nonhf_chat_template.py](tests/test_lmdeploy/test_vl/test_nonhf_chat_template.py)

</details>



## Overview

LMDeploy's request management system operates at two layers:

1.  **Serving Layer (`AsyncEngine`)**: Manages HTTP API requests, session state, and instance pooling. It serves as the primary entry point for the `lmdeploy.serve.openai.api_server` and the `lmdeploy.pipeline` API [[lmdeploy/serve/core/async_engine.py:79-118]]().
2.  **Engine Layer (`Engine` + `RequestManager`)**: Handles low-level request routing, session lifecycle, and scheduler coordination within the specific inference backend (TurboMind or PyTorch) [[lmdeploy/pytorch/engine/engine.py:92-107]]().

This document explains how requests flow from API endpoints through to the scheduler and back.

**Key Components**:
*   `AsyncEngine`: API-level request orchestration and management of the inference pipeline [[lmdeploy/serve/core/async_engine.py:79-118]]().
*   `RequestManager`: Engine-level request routing and callback handling [[lmdeploy/pytorch/engine/request.py:172-185]]().
*   `SessionManager`: Manages `Session` objects and `RequestHandlePool` for the serving layer [[lmdeploy/serve/managers/session_manager.py:17-35]](), [[lmdeploy/serve/managers/session_manager.py:148-170]]().
*   `RequestSender`: A proxy for sending requests to the `RequestManager` from multiple client threads or instances [[lmdeploy/pytorch/engine/request.py:65-79]]().

**Sources**: [[lmdeploy/serve/core/async_engine.py:79-118]](), [[lmdeploy/pytorch/engine/engine.py:92-107]](), [[lmdeploy/pytorch/engine/request.py:172-185]](), [[lmdeploy/serve/managers/session_manager.py:17-35]](), [[lmdeploy/serve/managers/session_manager.py:148-170]]()

---

## System Architecture

### Request Flow and Entity Mapping

The following diagram maps high-level system components to their corresponding code entities.

**Request Architecture Mapping**
```mermaid
graph TB
    subgraph "Serving_Layer_(Natural_Language_Space)"
        AsyncEngine["AsyncEngine<br/>(lmdeploy/serve/core/async_engine.py)"]
        Session["Session<br/>(lmdeploy/serve/managers/session_manager.py)"]
        HandlePool["RequestHandlePool<br/>(lmdeploy/serve/managers/session_manager.py)"]
    end
    
    subgraph "Engine_Layer_(Code_Entity_Space)"
        Engine["class Engine<br/>(lmdeploy/pytorch/engine/engine.py)"]
        EngineInstance["class EngineInstance<br/>(lmdeploy/pytorch/engine/engine_instance.py)"]
        RequestManager["class RequestManager<br/>(lmdeploy/pytorch/engine/request.py)"]
        RequestSender["class RequestSender<br/>(lmdeploy/pytorch/engine/request.py)"]
    end
    
    subgraph "Request_Definitions"
        RequestTypes["enum RequestType:<br/>ADD_SESSION<br/>ADD_MESSAGE<br/>STOP_SESSION<br/>END_SESSION"]
    end
    
    AsyncEngine --> Session
    Session --> HandlePool
    HandlePool --> EngineInstance
    EngineInstance --> RequestSender
    RequestSender --> RequestManager
    Engine --> RequestManager
    RequestManager --> RequestTypes
```

**Sources**: [[lmdeploy/serve/core/async_engine.py:124-152]](), [[lmdeploy/pytorch/engine/engine.py:168-185]](), [[lmdeploy/pytorch/engine/request.py:15-24]](), [[lmdeploy/pytorch/engine/request.py:65-79]](), [[lmdeploy/serve/managers/session_manager.py:17-35]]()

---

## Core Components

### AsyncEngine Class (Serving Layer)

The `AsyncEngine` orchestrates the high-level inference process. It manages the tokenizer, chat templates, and the underlying inference engine [[lmdeploy/serve/core/async_engine.py:124-128]]().

**Key Responsibilities**:
*   Initializing the backend engine (TurboMind or PyTorch) [[lmdeploy/serve/core/async_engine.py:135-145]]().
*   Managing the `SessionManager` and `RequestHandlePool` [[lmdeploy/serve/core/async_engine.py:156-160]]().
*   Handling multimodal inputs via `MultimodalProcessor` [[lmdeploy/serve/core/async_engine.py:126-126]]().
*   Managing generation output via `GenOut` which packs response strings, token lengths, and metadata [[lmdeploy/serve/core/async_engine.py:44-57]]().

**Sources**: [[lmdeploy/serve/core/async_engine.py:124-160]](), [[lmdeploy/serve/core/async_engine.py:44-57]]()

### RequestManager Class (Engine Layer)

The `RequestManager` in the PyTorch engine handles request routing between asynchronous `EngineInstance` calls and the engine's main loop [[lmdeploy/pytorch/engine/request.py:172-185]]().

**Request Communication Flow**:

```mermaid
graph LR
    Sender["RequestSender<br/>(request.py)"] -->|"send_async()"| ReqQueue["asyncio.Queue<br/>(RequestManager.requests)"]
    ReqQueue --> MainLoop["Engine._loop()"]
    MainLoop --> Handler["Engine._on_add_session<br/>Engine._on_add_message"]
    Handler --> Response["Response<br/>(request.py)"]
    Response -->|"req_manager.response()"| Client["EngineInstance"]
```

**Request Types**:

| RequestType | Source Function | Purpose |
| :--- | :--- | :--- |
| `ADD_SESSION` | `async_try_add_session()` | Registers a new session in the scheduler [[lmdeploy/pytorch/engine/engine_instance.py:32-41]](). |
| `STOP_SESSION` | `async_cancel()` | Interrupts active generation for a session [[lmdeploy/pytorch/engine/engine_instance.py:43-47]](). |
| `END_SESSION` | `end()` | Removes session and frees associated resources [[lmdeploy/pytorch/engine/engine_instance.py:61-64]](). |
| `ADD_MESSAGE` | `async_stream_infer()` | Submits new tokens and sampling parameters to the engine [[lmdeploy/pytorch/engine/engine_instance.py:175-182]](). |

**Sources**: [[lmdeploy/pytorch/engine/request.py:15-24]](), [[lmdeploy/pytorch/engine/request.py:172-185]](), [[lmdeploy/pytorch/engine/engine_instance.py:32-64]]()

### Session and RequestHandlePool

LMDeploy uses a pooling strategy to manage concurrent requests to avoid engine starvation and handle resource limits [[lmdeploy/serve/managers/session_manager.py:148-154]]().

*   **`Session`**: Tracks user history, prompt state, and the assigned inference handle. It uses an `asyncio.Event` (`_active`) to wait for the session to become active [[lmdeploy/serve/managers/session_manager.py:17-35]]().
*   **`RequestHandlePool`**: Maintains a fixed number of `EngineInstance` objects. Requests must acquire a handle from this pool before they can interact with the engine [[lmdeploy/serve/managers/session_manager.py:172-175]]().

```python
# Acquisition pattern in lmdeploy/serve/managers/session_manager.py
async with session.request_handle() as handle:
    async for output in handle.async_stream_infer(...):
        yield output
```

**Sources**: [[lmdeploy/serve/managers/session_manager.py:79-104]](), [[lmdeploy/serve/managers/session_manager.py:172-175]]()

---

## Request Lifecycle

### Full Request Flow: API to Engine

The following sequence diagram illustrates the flow from the API server through `AsyncEngine` to the underlying PyTorch engine instances.

**Inference Request Sequence**
```mermaid
sequenceDiagram
    participant API as "api_server.py"
    participant AE as "AsyncEngine"
    participant S as "Session"
    participant HP as "RequestHandlePool"
    participant EI as "EngineInstance"
    participant RM as "RequestManager"
    
    API->>AE: generate(session_id, prompt)
    AE->>S: request_handle()
    S->>HP: get()
    HP-->>S: EngineInstance
    S->>EI: async_stream_infer(tokens)
    EI->>RM: async_send(ADD_MESSAGE)
    RM-->>EI: Response (Stream)
    loop Generation
        EI-->>S: EngineOutput
        S-->>AE: GenOut
        AE-->>API: Stream Response
    end
    S->>HP: put(EngineInstance)
```

**Sources**: [[lmdeploy/serve/core/async_engine.py:156-160]](), [[lmdeploy/serve/managers/session_manager.py:79-104]](), [[lmdeploy/pytorch/engine/engine_instance.py:175-182]](), [[lmdeploy/pytorch/engine/request.py:161-164]]()

---

## Session Termination and Cleanup

1.  **Cancel Session**: Interrupts active streaming. The `EngineInstance` sends a `STOP_SESSION` request to the `RequestManager` [[lmdeploy/pytorch/engine/engine_instance.py:43-47]]().
2.  **End Session**: Fully releases resources. `EngineInstance.async_end` triggers an `END_SESSION` request to the engine [[lmdeploy/pytorch/engine/engine_instance.py:61-64]]().

```python
# lmdeploy/pytorch/engine/engine_instance.py:43-47
async def async_cancel(req_sender: RequestSender, session_id: int):
    """Stop current streaming inference."""
    resp = await req_sender.async_send(RequestType.STOP_SESSION, dict(session_id=session_id))
    _check_resp_success(resp, (f'Failed to cancel session: {session_id}. '
                               f'Error: {resp.type}.'))
```

**Sources**: [[lmdeploy/pytorch/engine/engine_instance.py:43-47]](), [[lmdeploy/pytorch/engine/engine_instance.py:61-64]]()

---

## Multi-Process and Distributed Handling

For multi-GPU or distributed setups, LMDeploy utilizes a Multi-Process Engine architecture (`MPEngine`) [[lmdeploy/pytorch/engine/mp_engine/base.py:26-30]]().

*   **`ZMQMPEngine`**: Spawns a separate process for the engine and communicates via ZMQ RPC [[lmdeploy/pytorch/engine/mp_engine/zmq_engine.py:32-46]]().
*   **`AsyncRPCServer`**: Handles method registration and execution in the worker process, supporting both standard async and streaming async functions [[lmdeploy/pytorch/engine/mp_engine/zmq_rpc.py:118-136]]().
*   **`EngineWorkerBase`**: Acts as a wrapper around the `Engine` in the worker process, managing an internal `EngineInstancePool` [[lmdeploy/pytorch/engine/mp_engine/base_worker.py:67-73]]().
*   **`EngineOutputGather`**: A helper class in the worker process to collect incremental engine outputs before sending them back to the client [[lmdeploy/pytorch/engine/mp_engine/base_worker.py:149-154]]().

**Sources**: [[lmdeploy/pytorch/engine/mp_engine/base.py:26-30]](), [[lmdeploy/pytorch/engine/mp_engine/zmq_engine.py:32-46]](), [[lmdeploy/pytorch/engine/mp_engine/zmq_rpc.py:118-136]](), [[lmdeploy/pytorch/engine/mp_engine/base_worker.py:67-73]](), [[lmdeploy/pytorch/engine/mp_engine/base_worker.py:149-154]]()

---

# Page: Memory Management and KV Cache

# Memory Management and KV Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmdeploy/pytorch/backends/cuda/attention/default.py](lmdeploy/pytorch/backends/cuda/attention/default.py)
- [lmdeploy/pytorch/backends/cuda/attention/fa3.py](lmdeploy/pytorch/backends/cuda/attention/fa3.py)
- [lmdeploy/pytorch/block.py](lmdeploy/pytorch/block.py)
- [lmdeploy/pytorch/engine/base.py](lmdeploy/pytorch/engine/base.py)
- [lmdeploy/pytorch/engine/cache_engine.py](lmdeploy/pytorch/engine/cache_engine.py)
- [lmdeploy/pytorch/engine/engine_loop.py](lmdeploy/pytorch/engine/engine_loop.py)
- [lmdeploy/pytorch/engine/inputs_maker.py](lmdeploy/pytorch/engine/inputs_maker.py)
- [lmdeploy/pytorch/kernels/cuda/fill_kv_cache.py](lmdeploy/pytorch/kernels/cuda/fill_kv_cache.py)
- [lmdeploy/pytorch/kernels/cuda/flatten_kv_cache.py](lmdeploy/pytorch/kernels/cuda/flatten_kv_cache.py)
- [lmdeploy/pytorch/kernels/cuda/pagedattention.py](lmdeploy/pytorch/kernels/cuda/pagedattention.py)
- [lmdeploy/pytorch/nn/attention.py](lmdeploy/pytorch/nn/attention.py)
- [lmdeploy/pytorch/paging/block_manager/__init__.py](lmdeploy/pytorch/paging/block_manager/__init__.py)
- [lmdeploy/pytorch/paging/block_manager/base_block_manager.py](lmdeploy/pytorch/paging/block_manager/base_block_manager.py)
- [lmdeploy/pytorch/paging/block_manager/default_block_manager.py](lmdeploy/pytorch/paging/block_manager/default_block_manager.py)
- [lmdeploy/pytorch/paging/block_manager/window_block_manager.py](lmdeploy/pytorch/paging/block_manager/window_block_manager.py)
- [lmdeploy/pytorch/paging/block_trie.py](lmdeploy/pytorch/paging/block_trie.py)
- [lmdeploy/pytorch/paging/eviction_helper/recompute_eviction_helper.py](lmdeploy/pytorch/paging/eviction_helper/recompute_eviction_helper.py)
- [lmdeploy/pytorch/paging/scheduler.py](lmdeploy/pytorch/paging/scheduler.py)
- [lmdeploy/pytorch/paging/state_manager.py](lmdeploy/pytorch/paging/state_manager.py)
- [lmdeploy/serve/core/__init__.py](lmdeploy/serve/core/__init__.py)
- [lmdeploy/serve/core/health.py](lmdeploy/serve/core/health.py)
- [src/turbomind/engine/engine.cc](src/turbomind/engine/engine.cc)
- [src/turbomind/kernels/attention/cp_utils.cu](src/turbomind/kernels/attention/cp_utils.cu)
- [src/turbomind/kernels/attention/cp_utils.h](src/turbomind/kernels/attention/cp_utils.h)
- [src/turbomind/models/llama/BlockManager.cc](src/turbomind/models/llama/BlockManager.cc)
- [src/turbomind/models/llama/BlockManager.h](src/turbomind/models/llama/BlockManager.h)
- [src/turbomind/models/llama/BlockTrie.cc](src/turbomind/models/llama/BlockTrie.cc)
- [src/turbomind/models/llama/BlockTrie.h](src/turbomind/models/llama/BlockTrie.h)
- [src/turbomind/models/llama/SequenceManager.cc](src/turbomind/models/llama/SequenceManager.cc)
- [src/turbomind/models/llama/SequenceManager.h](src/turbomind/models/llama/SequenceManager.h)
- [tests/pytorch/config/test_hf_overrides.py](tests/pytorch/config/test_hf_overrides.py)
- [tests/pytorch/engine/test_executor_base.py](tests/pytorch/engine/test_executor_base.py)
- [tests/pytorch/engine/test_inputs_maker.py](tests/pytorch/engine/test_inputs_maker.py)
- [tests/pytorch/kernel/test_fa3_attention.py](tests/pytorch/kernel/test_fa3_attention.py)
- [tests/pytorch/kernel/test_fill_kv_cache.py](tests/pytorch/kernel/test_fill_kv_cache.py)
- [tests/pytorch/kernel/test_flatten_kv_cache.py](tests/pytorch/kernel/test_flatten_kv_cache.py)
- [tests/pytorch/kernel/test_paged_attention.py](tests/pytorch/kernel/test_paged_attention.py)
- [tests/pytorch/paging/test_block_manager.py](tests/pytorch/paging/test_block_manager.py)
- [tests/pytorch/paging/test_block_trie.py](tests/pytorch/paging/test_block_trie.py)
- [tests/pytorch/paging/test_scheduler.py](tests/pytorch/paging/test_scheduler.py)
- [tests/pytorch/paging/test_state_manager.py](tests/pytorch/paging/test_state_manager.py)

</details>



## Purpose and Scope

This document describes the memory management and KV (Key-Value) cache systems in LMDeploy. The KV cache is critical for efficient transformer inference, storing attention keys and values to avoid recomputation during autoregressive generation. This page covers:

- Blocked KV cache architecture used by both PyTorch and TurboMind engines.
- Physical and logical block management.
- CPU/GPU memory allocation and swapping.
- Prefix caching for sharing computation across sequences.
- Cache quantization (INT4/INT8/FP8) and Multi-Head Latent Attention (MLA) optimizations.
- Disaggregated serving and cache migration strategies.

---

## KV Cache Fundamentals

### Blocked Cache Architecture

LMDeploy implements a **blocked KV cache** architecture where memory is organized into fixed-size blocks rather than contiguous allocations per sequence. This design enables efficient memory utilization, dynamic allocation as sequences grow, and prefix caching where multiple sequences reference the same physical blocks.

```mermaid
graph TB
    subgraph "Sequence A (Logical Space)"
        LA1["Logical Block 0<br/>(tokens 0-15)"]
        LA2["Logical Block 1<br/>(tokens 16-31)"]
        LA3["Logical Block 2<br/>(tokens 32-47)"]
    end
    
    subgraph "Sequence B (Logical Space)"
        LB1["Logical Block 0<br/>(tokens 0-15)"]
        LB2["Logical Block 1<br/>(tokens 16-31)"]
    end
    
    subgraph "Physical Memory (GPU) - Managed by BlockManager"
        P1["Physical Block 0"]
        P2["Physical Block 1"]
        P3["Physical Block 2"]
        P4["Physical Block 3"]
    end
    
    subgraph "Physical Memory (CPU) - Swap Space"
        PC1["CPU Block 0"]
        PC2["CPU Block 1"]
    end
    
    LA1 -.->|shared prefix| P1
    LA2 --> P2
    LA3 --> P3
    
    LB1 -.->|shared prefix| P1
    LB2 --> P4
    
    P3 -.->|swapped out| PC1
    PC2 -.->|available| PC2
```
**Diagram: Blocked KV Cache Architecture with Logical-to-Physical Mapping**

Sources: [lmdeploy/pytorch/engine/cache_engine.py:112-156](), [src/turbomind/models/llama/BlockManager.cc:12-46](), [src/turbomind/models/llama/SequenceManager.cc:34-55]()

---

## PyTorch Engine Cache System

### CacheEngine Class

The `CacheEngine` manages GPU and CPU memory for the PyTorch backend. It handles the allocation of KV cache tensors across all model layers.

**Key Components**:
- **Allocation**: `allocate_gpu_cache` and `allocate_cpu_cache` create the physical storage for KV pairs [lmdeploy/pytorch/engine/cache_engine.py:144-145]().
- **Quantization**: Supports `QuantPolicy.INT8`, `QuantPolicy.INT4`, `QuantPolicy.FP8`, and `QuantPolicy.TURBO_QUANT` to reduce memory footprint [lmdeploy/pytorch/engine/cache_engine.py:61-67]().
- **MLA Optimization**: Supports specialized FP8 cache for Multi-Head Latent Attention with a head dimension of 656 (`MLA_FP8_HEAD_DIM`) [lmdeploy/pytorch/engine/cache_engine.py:89-124]().
- **Swapping**: Moves blocks between GPU and CPU via a dedicated `cache_stream` and uses `torch.cuda.Event` for synchronization [lmdeploy/pytorch/engine/cache_engine.py:152-155]().

```mermaid
graph TD
    CE["CacheEngine (lmdeploy.pytorch.engine.cache_engine.CacheEngine)"]
    CE --> |"Allocates"| GC["local_gpu_cache (torch.Tensor)"]
    CE --> |"Allocates"| CC["local_cpu_cache (torch.Tensor)"]
    CE --> |"Sync"| CS["cache_stream (torch.cuda.Stream)"]
    
    subgraph "Memory Structures"
        GC --> |"Layer 0..N"| GL["K/V Block Tensors"]
        CC --> |"Layer 0..N"| CL["K/V Block Tensors"]
    end
    
    CE -.-> |"Quantization Policy"| QP["QuantPolicy (lmdeploy.messages.QuantPolicy)"]
```
**Diagram: PyTorch CacheEngine Code Entities**

Sources: [lmdeploy/pytorch/engine/cache_engine.py:92-156](), [lmdeploy/pytorch/engine/cache_engine.py:56-67]()

### Prefix Caching and Scheduling (PyTorch)

Prefix caching in the PyTorch engine is managed by the `BlockTrie` class. It implements a trie structure where each node represents a full token block. The `Scheduler` orchestrates the interaction between the `BlockTrie`, `BlockManager`, and `StateManager` [lmdeploy/pytorch/paging/scheduler.py:94-96]().

- **Matching**: The `BlockTrie.match()` function walks the trie to find the longest common prefix already present in the cache before allocation [lmdeploy/pytorch/paging/scheduler.py:7-9]().
- **SSM Checkpoints**: For models with State Space Model (SSM) layers, the trie manages state-cache slots. The scheduler ensures runtime state availability by potentially evicting unpinned checkpoints [lmdeploy/pytorch/paging/scheduler.py:110-122]().
- **Eviction**: LMDeploy supports multiple eviction policies, including recompute-based eviction [lmdeploy/pytorch/paging/scheduler.py:99]().
- **Rollback**: If eviction or state allocation fails after a tentative prefix match, the scheduler performs a rollback to undo trie mutations [lmdeploy/pytorch/paging/scheduler.py:129-151]().

Sources: [lmdeploy/pytorch/paging/scheduler.py:1-104](), [lmdeploy/pytorch/paging/scheduler.py:110-151]()

---

## TurboMind Engine Cache System

### SequenceManager and BlockManager

TurboMind manages memory through a C++ hierarchy centered around `SequenceManager` and `BlockManager`.

- **`BlockManager`**: Handles physical allocation of memory chunks and manages block status (Free, Active, Cached) [src/turbomind/models/llama/BlockManager.cc:12-46]().
- **`SequenceManager`**: Manages the lifecycle of sequences and their associated blocks [src/turbomind/models/llama/SequenceManager.cc:148-163](). It also handles persistent states for linear attention models (e.g., Qwen 3.5 MoE) using `conv_states` and `recurrent_states` [src/turbomind/models/llama/SequenceManager.h:54-61]().
- **Prefix Caching**: If enabled, a `BlockTrie` is initialized to track shared blocks [src/turbomind/models/llama/SequenceManager.cc:142-146]().

```mermaid
graph TD
    SM["SequenceManager (turbomind::SequenceManager)"]
    BM["BlockManager (turbomind::BlockManager)"]
    BT["BlockTrie (turbomind::BlockTrie)"]
    S["Sequence (turbomind::Sequence)"]

    SM --> BM
    SM --> BT
    SM --> |"manages"| S
    S --> |"owns"| BIDS["BlockIds (std::vector<int>)"]
    BM --> |"allocates"| DATA["Physical Data (std::byte*)"]
```
**Diagram: TurboMind Memory Management Entities**

Sources: [src/turbomind/models/llama/SequenceManager.h:19-78](), [src/turbomind/models/llama/SequenceManager.cc:142-146](), [src/turbomind/engine/engine.cc:226-243]()

### Linear State Management
For models like Gated DeltaNet, `SequenceManager` allocates specific slots for persistent SSM states. These are allocated on the first request and preserved across requests for the same session [src/turbomind/models/llama/SequenceManager.cc:72-102](). The states include:
- `conv_states`: Per-channel rolling convolution history [src/turbomind/models/llama/SequenceManager.h:57]().
- `recurrent_states`: SSM state history [src/turbomind/models/llama/SequenceManager.h:58]().

Sources: [src/turbomind/models/llama/SequenceManager.cc:72-102](), [src/turbomind/models/llama/SequenceManager.h:54-61]()

---

## Performance and Kernels

### Paged Attention Kernels
LMDeploy uses custom Triton kernels to perform attention over blocked KV caches.
- **`_fwd_grouped_split_kernel`**: A split-k attention kernel that handles grouped query attention and paged KV layouts [lmdeploy/pytorch/kernels/cuda/pagedattention.py:48-87]().
- **Quantization Support**: Kernels include constants for `Q_POLICY_INT4`, `Q_POLICY_INT8`, and `Q_POLICY_FP8` to perform dequantization on-the-fly during the attention computation [lmdeploy/pytorch/kernels/cuda/pagedattention.py:20-27]().

### KV Cache Management Kernels
- **`fill_kv_cache`**: Efficiently fills the blocked KV cache with new tokens during both prefill and decoding phases [lmdeploy/pytorch/kernels/cuda/fill_kv_cache.py:47-77](). It supports per-tensor FP8 quantization via `_fill_kv_cache_fp8_scalar_kernel` [lmdeploy/pytorch/kernels/cuda/fill_kv_cache.py:139-173]().
- **`flatten_kv_cache`**: Converts blocked cache back into a contiguous layout if required by specific backend operations [lmdeploy/pytorch/kernels/cuda/flatten_kv_cache.py:22-51]().

Sources: [lmdeploy/pytorch/kernels/cuda/pagedattention.py:20-87](), [lmdeploy/pytorch/kernels/cuda/fill_kv_cache.py:47-173](), [lmdeploy/pytorch/kernels/cuda/flatten_kv_cache.py:22-51]()

---

## Disaggregated Serving and Sleep/Wake
LMDeploy supports disaggregated serving where KV cache can be migrated between engines. The `EngineLoop` provides mechanisms to pause scheduling and drain resources for "sleep" states [lmdeploy/pytorch/engine/engine_loop.py:155-180]().

- **Drain for Sleep**: `drain_for_sleep()` sets a requested state and waits for `_main_sleep_drain_event` and `_migration_sleep_drain_event` to ensure all KV resources are at safe boundaries [lmdeploy/pytorch/engine/engine_loop.py:155-180]().
- **Resume**: `resume_from_sleep()` restores engine resources and resumes scheduling [lmdeploy/pytorch/engine/engine_loop.py:181-189]().

Sources: [lmdeploy/pytorch/engine/engine_loop.py:155-189]()

---

## Configuration Reference

Memory behavior is primarily controlled via `CacheConfig` and engine parameters.

| Parameter | Source | Description |
| :--- | :--- | :--- |
| `block_size` | `CacheConfig` | Number of tokens per logical block. [lmdeploy/pytorch/engine/cache_engine.py:120](). |
| `num_gpu_blocks` | `CacheConfig` | Total number of blocks allocated in GPU memory [lmdeploy/pytorch/engine/cache_engine.py:171-173](). |
| `num_cpu_blocks` | `CacheConfig` | Total number of blocks allocated in CPU memory for swapping [lmdeploy/pytorch/engine/cache_engine.py:176-178](). |
| `quant_policy` | `QuantPolicy` | KV cache quantization policy (None, INT4, INT8, FP8) [lmdeploy/pytorch/engine/cache_engine.py:56-67](). |
| `cache_block_seq_len` | `EngineParam` | Block size for TurboMind engine [src/turbomind/models/llama/SequenceManager.cc:56](). |
| `enable_prefix_caching`| `SequenceManager` | Toggle for prefix sharing in TurboMind [src/turbomind/models/llama/SequenceManager.cc:142-146](). |

Sources: [lmdeploy/pytorch/engine/cache_engine.py:120-178](), [src/turbomind/models/llama/SequenceManager.cc:56-146](), [lmdeploy/pytorch/engine/cache_engine.py:56-67]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh-CN.md](README_zh-CN.md)
- [docs/en/supported_models/supported_models.md](docs/en/supported_models/supported_models.md)
- [docs/zh_cn/supported_models/supported_models.md](docs/zh_cn/supported_models/supported_models.md)
- [lmdeploy/archs.py](lmdeploy/archs.py)
- [lmdeploy/lite/quantization/weight/quant_utils.py](lmdeploy/lite/quantization/weight/quant_utils.py)
- [lmdeploy/model.py](lmdeploy/model.py)
- [lmdeploy/pytorch/configurations/builder.py](lmdeploy/pytorch/configurations/builder.py)
- [lmdeploy/pytorch/configurations/default.py](lmdeploy/pytorch/configurations/default.py)
- [lmdeploy/pytorch/configurations/internvl.py](lmdeploy/pytorch/configurations/internvl.py)
- [lmdeploy/pytorch/configurations/llava_hf.py](lmdeploy/pytorch/configurations/llava_hf.py)
- [lmdeploy/pytorch/models/module_map.py](lmdeploy/pytorch/models/module_map.py)
- [lmdeploy/pytorch/models/patch.py](lmdeploy/pytorch/models/patch.py)
- [lmdeploy/turbomind/supported_models.py](lmdeploy/turbomind/supported_models.py)
- [lmdeploy/vl/model/builder.py](lmdeploy/vl/model/builder.py)
- [tests/test_lmdeploy/test_model.py](tests/test_lmdeploy/test_model.py)

</details>



## Overview

Model Management encompasses the systems responsible for discovering, loading, configuring, and preparing models for inference within LMDeploy. This includes determining model architectures, selecting appropriate backends, applying chat templates, and handling both text-only Large Language Models (LLMs) and Vision-Language Models (VLMs).

This page provides an overview of the model management infrastructure. For detailed information on specific subsystems:
- Chat template configuration and prompt formatting: see [Chat Templates and Model Configuration](#3.1)
- Model loading from various sources and format conversion: see [Model Loading and Conversion](#3.2)
- Weight and KV cache quantization methods: see [Quantization Techniques](#3.3)

The model management system addresses several key challenges:
1. **Multi-source compatibility**: Loading models from HuggingFace Hub or local directories, with support for Qwen, Llama, InternLM, DeepSeek, and InternVL families [tests/test_lmdeploy/test_model.py:5-55]().
2. **Architecture detection**: Automatically identifying model types and tasks (LLM vs. VLM) from configuration files [lmdeploy/archs.py:151-171]().
3. **Backend routing**: Determining whether a model should use TurboMind (optimized C++/CUDA) or the PyTorch engine based on feature support like window attention or specific head dimensions [lmdeploy/archs.py:12-54]().
4. **Format standardization**: Mapping diverse HuggingFace architectures to optimized internal implementations [lmdeploy/pytorch/models/module_map.py:6-273]().
5. **VLM handling**: Managing multi-modal models with specialized vision encoders and preprocessors [lmdeploy/vl/model/builder.py:40-89]().

## Model Sources and Discovery

LMDeploy supports loading models from multiple sources. When a model path does not exist locally, the system automatically attempts to download it from the configured hub (e.g., HuggingFace or ModelScope).

| Source | Primary Configuration Mechanism |
|--------|------------------|
| HuggingFace Hub | `transformers.AutoConfig.from_pretrained()` [lmdeploy/archs.py:158-159]() |
| Local Path | Direct file system access [lmdeploy/turbomind/supported_models.py:58-61]() |

The `get_model_arch` function handles the initial configuration loading and architecture identification by wrapping `AutoConfig` from the `transformers` library [lmdeploy/archs.py:151-163]().

**Sources:** [lmdeploy/archs.py:151-171](), [lmdeploy/vl/model/builder.py:54-57]()

## Architecture Detection System

Architecture detection is the first step in the model management pipeline, mapping a model path to a specific code entity and configuration object.

Title: Architecture Detection Flow
```mermaid
graph TB
    subgraph "Model_Path_Input"
        MODEL_PATH["model_path<br/>(str)"]
    end
    
    subgraph "Configuration_Loading"
        AUTO_CONFIG["AutoConfig.from_pretrained()"]
        PRETRAINED_CONFIG["PretrainedConfig.from_pretrained()"]
        CONFIG_DICT["config.to_dict()"]
    end
    
    subgraph "Architecture_Extraction"
        ARCH_CHECK1["Check_config['architectures'][0]"]
        ARCH_CHECK2["Check_config['auto_map']"]
        ARCH_CHECK3["Check_config['language_config']"]
    end
    
    subgraph "Return_Values"
        ARCH["arch (str)<br/>e.g., 'LlamaForCausalLM'"]
        CFG["cfg (AutoConfig)"]
    end
    
    MODEL_PATH --> AUTO_CONFIG
    AUTO_CONFIG --> |"Success"| CONFIG_DICT
    AUTO_CONFIG --> |"Exception"| PRETRAINED_CONFIG
    PRETRAINED_CONFIG --> CONFIG_DICT
    
    CONFIG_DICT --> ARCH_CHECK1
    CONFIG_DICT --> ARCH_CHECK2
    CONFIG_DICT --> ARCH_CHECK3
    
    ARCH_CHECK1 --> ARCH
    ARCH_CHECK2 --> ARCH
    ARCH_CHECK3 --> ARCH
    
    CONFIG_DICT --> CFG
    
    ARCH --> GET_MODEL_ARCH["get_model_arch()<br/>returns (arch, cfg)"]
    CFG --> GET_MODEL_ARCH
```

The `get_model_arch()` function follows a hierarchical search strategy to identify the model type [lmdeploy/archs.py:151-171](). For multi-modal models, `check_vl_llm()` determines if the model is a Vision-Language Model by inspecting keys like `language_config`, `vision_config`, or specific architecture strings such as `LlavaForConditionalGeneration`, `Qwen2VLForConditionalGeneration`, or `InternVLChatModel` [lmdeploy/archs.py:96-130]().

**Sources:** [lmdeploy/archs.py:96-171]()

## Backend Compatibility and Selection

LMDeploy selects between the **TurboMind** engine (high-performance C++/CUDA) and the **PyTorch** engine based on architecture support and hardware constraints.

Title: Backend Selection Logic
```mermaid
graph TB
    subgraph "Input"
        MODEL_PATH["model_path"]
    end
    
    subgraph "Architecture_Analysis"
        GET_ARCH["get_model_arch(model_path)"]
        TRITON_CHECK["Check_triton_models_workspace"]
    end
    
    subgraph "Compatibility_Logic"
        SUPPORTED_ARCHS["SUPPORTED_ARCHS_Dict"]
        HEAD_DIM_CHECK["head_dim_==_128?"]
        WINDOW_ATTN_CHECK["use_sliding_window?"]
    end
    
    subgraph "Backend_Selection"
        AUTOGET["autoget_backend()"]
    end
    
    MODEL_PATH --> GET_ARCH
    MODEL_PATH --> TRITON_CHECK
    
    GET_ARCH --> SUPPORTED_ARCHS
    SUPPORTED_ARCHS --> HEAD_DIM_CHECK
    SUPPORTED_ARCHS --> WINDOW_ATTN_CHECK
    
    HEAD_DIM_CHECK --> AUTOGET
    WINDOW_ATTN_CHECK --> |"True"| PYTORCH["PyTorch_Engine"]
    TRITON_CHECK --> |"Exists"| TURBOMIND["TurboMind_Engine"]
    
    AUTOGET --> TURBOMIND
    AUTOGET --> PYTORCH
```

The TurboMind engine supports a wide range of models including Llama (up to 3.2), InternLM (up to 3), Qwen (up to 3.5), and InternVL [lmdeploy/turbomind/supported_models.py:7-32](). However, if a model uses window attention (e.g., Mistral or Qwen1.5 with `use_sliding_window` enabled), the system falls back to the PyTorch engine [docs/en/supported_models/supported_models.md:57-60](). Similarly, TurboMind requires `head_dim` to be 128 for KV cache quantization and inference on certain architectures like Llama 3.2 1B or Qwen2 0.5B [docs/en/supported_models/supported_models.md:58-60]().

**Sources:** [lmdeploy/archs.py:12-54](), [lmdeploy/turbomind/supported_models.py:7-73](), [docs/en/supported_models/supported_models.md:5-60]()

## Model Registry and Mapping

LMDeploy utilizes registries and mapping dictionaries to decouple model definitions from the inference logic.

### Chat Template Registry (`MODELS`)
The `MODELS` registry [lmdeploy/model.py:13]() manages how conversations are formatted into model-specific prompts. It includes templates for models like `internlm`, `llama2`, `qwen`, `baichuan2`, and `deepseek` [tests/test_lmdeploy/test_model.py:5-55]().

- **`ChatTemplateConfig`**: A dataclass for template parameters [lmdeploy/model.py:35-70]().
- **`BaseChatTemplate`**: The base implementation for prompt concatenation [lmdeploy/model.py:113-141]().
- **`HFChatTemplate`**: A wrapper that leverages HuggingFace's `apply_chat_template` via the `hf` registry name [tests/test_lmdeploy/test_model.py:60-67]().

**Sources:** [lmdeploy/model.py:13-109](), [tests/test_lmdeploy/test_model.py:5-55]()

### PyTorch Model Mapping
The PyTorch engine uses a `MODULE_MAP` to associate HuggingFace architecture names with LMDeploy-optimized implementations [lmdeploy/pytorch/models/module_map.py:6-273]().

| HF Architecture | LMDeploy PyTorch Implementation |
|-----------------|---------------------------------|
| `LlamaForCausalLM` | `lmdeploy.pytorch.models.llama.LlamaForCausalLM` [lmdeploy/pytorch/models/module_map.py:15]() |
| `InternLM2ForCausalLM` | `lmdeploy.pytorch.models.internlm2.InternLM2ForCausalLM` [lmdeploy/pytorch/models/module_map.py:70]() |
| `Qwen2ForCausalLM` | `lmdeploy.pytorch.models.qwen2.Qwen2ForCausalLM` [lmdeploy/pytorch/models/module_map.py:135]() |
| `DeepseekV2ForCausalLM` | `lmdeploy.pytorch.models.deepseek_v2.DeepseekV2ForCausalLM` [lmdeploy/pytorch/models/module_map.py:110]() |
| `InternVLChatModel` | `lmdeploy.pytorch.models.internvl.InternVLChatModel` [lmdeploy/pytorch/models/module_map.py:226]() |

**Sources:** [lmdeploy/pytorch/models/module_map.py:1-273]()

## Model Configuration Hierarchy

| Configuration Class | Purpose | Key Attributes |
|---------------------|---------|----------------|
| `ChatTemplateConfig` | Chat template parameters | `model_name`, `system`, `user`, `assistant`, `stop_words` [lmdeploy/model.py:56-69]() |
| `PytorchEngineConfig` | PyTorch backend settings | `tp`, `session_len`, `block_size` [lmdeploy/archs.py:6]() |
| `TurbomindEngineConfig` | TurboMind backend settings | `tp`, `model_format`, `cache_block_seq_len` [lmdeploy/archs.py:6]() |

**Sources:** [lmdeploy/model.py:56-69](), [lmdeploy/archs.py:6-93]()

---

# Page: Chat Templates and Model Configuration

# Chat Templates and Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh-CN.md](README_zh-CN.md)
- [docs/en/supported_models/supported_models.md](docs/en/supported_models/supported_models.md)
- [docs/zh_cn/supported_models/supported_models.md](docs/zh_cn/supported_models/supported_models.md)
- [lmdeploy/archs.py](lmdeploy/archs.py)
- [lmdeploy/lite/quantization/weight/quant_utils.py](lmdeploy/lite/quantization/weight/quant_utils.py)
- [lmdeploy/model.py](lmdeploy/model.py)
- [lmdeploy/pipeline.py](lmdeploy/pipeline.py)
- [lmdeploy/pytorch/configurations/builder.py](lmdeploy/pytorch/configurations/builder.py)
- [lmdeploy/pytorch/configurations/default.py](lmdeploy/pytorch/configurations/default.py)
- [lmdeploy/pytorch/configurations/internvl.py](lmdeploy/pytorch/configurations/internvl.py)
- [lmdeploy/pytorch/configurations/llava_hf.py](lmdeploy/pytorch/configurations/llava_hf.py)
- [lmdeploy/pytorch/engine/guided_process.py](lmdeploy/pytorch/engine/guided_process.py)
- [lmdeploy/pytorch/models/module_map.py](lmdeploy/pytorch/models/module_map.py)
- [lmdeploy/pytorch/models/patch.py](lmdeploy/pytorch/models/patch.py)
- [lmdeploy/tokenizer.py](lmdeploy/tokenizer.py)
- [lmdeploy/turbomind/supported_models.py](lmdeploy/turbomind/supported_models.py)
- [lmdeploy/vl/model/builder.py](lmdeploy/vl/model/builder.py)
- [tests/test_lmdeploy/test_grammar.py](tests/test_lmdeploy/test_grammar.py)
- [tests/test_lmdeploy/test_model.py](tests/test_lmdeploy/test_model.py)
- [tests/test_lmdeploy/test_pipeline.py](tests/test_lmdeploy/test_pipeline.py)
- [tests/test_lmdeploy/test_tokenizer.py](tests/test_lmdeploy/test_tokenizer.py)
- [tests/test_lmdeploy/test_vl/test_nonhf_chat_template.py](tests/test_lmdeploy/test_vl/test_nonhf_chat_template.py)

</details>



## Purpose and Scope

This document covers the **chat template system** in LMDeploy, which handles the formatting of conversational prompts for different model families. The system provides:

- A flexible `ChatTemplateConfig` dataclass for defining chat templates [lmdeploy/model.py:35-111]().
- A `MODELS` registry containing 40+ pre-configured chat templates [lmdeploy/model.py:13]().
- Automatic template detection based on model architecture and path matching [lmdeploy/model.py:194-200]().
- A universal `HFChatTemplate` fallback for HuggingFace models using native Jinja templates [lmdeploy/model.py:678-775]().
- Conversion utilities for transforming OpenAI-style message arrays into model-specific prompt strings [lmdeploy/model.py:170-191]().

For information about model loading and architecture detection, see **Model Loading and Conversion (3.2)**. For details on backend selection based on model compatibility, see **Supported Models and Backend Selection (1.2)**.

---

## System Overview

The chat template system bridges the gap between the OpenAI message format (used by the API server) and the diverse prompt formats required by different LLM families.

### Natural Language to Code Entity Space

The following diagram maps high-level concepts to the specific code entities that implement them within the LMDeploy codebase.

```mermaid
graph TB
    subgraph "Natural Language Concepts"
        Msg["Conversation Messages"]
        ModelID["Model Identifier"]
        FmtPrompt["Formatted Prompt"]
    end

    subgraph "Code Entity Space (lmdeploy/model.py)"
        Messages2Prompt["BaseChatTemplate.messages2prompt()<br/>(Line 169)"]
        ChatTemplateConfig["class ChatTemplateConfig<br/>(Line 35)"]
        MODELS["Registry MODELS<br/>(Line 13)"]
        HFChatTemplate["class HFChatTemplate<br/>(Line 678)"]
        GetChatTemplate["get_chat_template()<br/>(Line 765)"]
    end

    Msg -- "processed by" --> Messages2Prompt
    ModelID -- "input to" --> GetChatTemplate
    GetChatTemplate -- "queries" --> MODELS
    GetChatTemplate -- "returns" --> ChatTemplateConfig
    Messages2Prompt -- "produces" --> FmtPrompt
    HFChatTemplate -- "inherits" --> Messages2Prompt

    style ChatTemplateConfig fill:none
    style MODELS fill:none
    style HFChatTemplate fill:none
```
**Sources:** [lmdeploy/model.py:13-775]()

---

## ChatTemplateConfig Dataclass

The `ChatTemplateConfig` dataclass [lmdeploy/model.py:35-111]() provides a structured way to define chat templates. It encapsulates all formatting parameters needed to convert messages into prompts.

### Configuration Parameters

| Parameter | Type | Purpose | Example |
|-----------|------|---------|---------|
| `model_name` | `str` | Template identifier (registered in MODELS) | `"llama2"`, `"internlm"` |
| `model_path` | `str \| None` | Model path for HFChatTemplate | `"meta-llama/Llama-2-7b-chat-hf"` |
| `system` | `str \| None` | Beginning of system prompt section | `"[INST] <<SYS>>\n"` |
| `meta_instruction` | `str \| None` | Default system message content | `"You are a helpful assistant."` |
| `eosys` | `str \| None` | End of system prompt section | `"\n<</SYS>>\n\n"` |
| `user` | `str \| None` | Beginning of user message | `"USER: "` |
| `eoh` | `str \| None` | End of user message (end of human) | `" "` |
| `assistant` | `str \| None` | Beginning of assistant message | `"ASSISTANT: "` |
| `eoa` | `str \| None` | End of assistant message | `"</s>"` |
| `capability` | `Literal` | Model capability type | `"chat"`, `"completion"`, `"infilling"` |
| `stop_words` | `List[str] \| None` | Stop token strings | `["</s>", "<|im_end|>"]` |

**Sources:** [lmdeploy/model.py:35-70]()

### Template Selection Flow

This diagram illustrates how LMDeploy selects a template starting from a model path.

```mermaid
graph TD
    Start["Model Path / Name"] --> GetChatTemplate["get_chat_template()"]
    GetChatTemplate --> CheckRegistry{"In MODELS Registry?"}
    CheckRegistry -- "Yes" --> Instantiate["Instantiate Template Class"]
    CheckRegistry -- "No" --> TryHF{"Try HFChatTemplate"}
    TryHF -- "Success" --> HFInstance["Use HuggingFace Template"]
    TryHF -- "Failure" --> BaseFallback["BaseChatTemplate Fallback"]
    
    Instantiate --> Final["BaseChatTemplate Object"]
    HFInstance --> Final
    BaseFallback --> Final

    subgraph "Registry Entities"
        MODELS["Registry('model')"]
        HFChatTemplate["HFChatTemplate"]
        BaseChatTemplate["BaseChatTemplate"]
    end
```
**Sources:** [lmdeploy/model.py:71-111](), [lmdeploy/model.py:765-782]()

---

## MODELS Registry

The `MODELS` registry [lmdeploy/model.py:13]() is a global `mmengine.Registry` object that maps model names to chat template classes.

### Key Registered Templates

| Registration Name(s) | Template Class | Model Families |
|---------------------|---------------|----------------|
| `base` | `BaseChatTemplate` | Generic/fallback [lmdeploy/model.py:113-114]() |
| `vicuna` | `Vicuna` | Vicuna, WizardLM [lmdeploy/model.py:238-240]() |
| `internlm` | `InternLMChat7B` | InternLM 7B-20B [lmdeploy/model.py:310-312]() |
| `llama2` | `Llama2` | Llama 2, Code Llama [lmdeploy/model.py:373-375]() |
| `hf` | `HFChatTemplate` | Universal HF fallback [lmdeploy/model.py:678-680]() |

### HFChatTemplate Universal Fallback

The `HFChatTemplate` class [lmdeploy/model.py:678-775]() provides a universal fallback by directly using the model's native `tokenizer.apply_chat_template()` method from the `transformers` library. This is used extensively for newer models like `Qwen2.5`, `DeepSeek-V3`, and `InternVL2` as verified in tests [tests/test_lmdeploy/test_model.py:5-57]().

---

## Message to Prompt Conversion

The core functionality is converting OpenAI-style message arrays into model-specific prompt strings via `messages2prompt()` [lmdeploy/model.py:169-191]().

### Conversion Implementation

```python
# lmdeploy/model.py:180-189
box_map = dict(user=self.user, assistant=self.assistant, system=self.system, tool=self.tool)
eox_map = dict(user=self.eoh, assistant=self.eoa + self.separator, system=self.eosys, tool=self.eotool)
ret = ''
if self.meta_instruction is not None and sequence_start:
    if len(messages) and messages[0]['role'] != 'system':
        ret += f'{self.system}{self.meta_instruction}{self.eosys}'
for message in messages:
    role = message['role']
    content = get_text(message['content'])
    ret += f'{box_map[role]}{content}{eox_map[role]}'
```

### Specialized Capability: CodeLlama Infilling

The `CodeLlama` template [lmdeploy/model.py:410-453]() supports `infilling` capability using `<PRE>`, `<SUF>`, and `<MID>` tokens:

```python
# lmdeploy/model.py:434-442
def _infill_prompt(self, prompt):
    prefix, suffix = prompt.split('<FILL>')
    if self.suffix_first:
        prompt = f'<PRE> <SUF>{suffix} <MID> {prefix}'
    else:
        prompt = f'<PRE> {prefix} <SUF>{suffix} <MID>'
    return prompt
```

---

## Integration with Architecture Detection

LMDeploy automatically detects the required template and backend by inspecting the model's architecture.

### Architecture Mapping and Backend Selection

The function `autoget_backend` [lmdeploy/archs.py:12-54]() determines whether to use the `turbomind` or `pytorch` engine. It checks if the architecture is supported by TurboMind using `is_supported` [lmdeploy/turbomind/supported_models.py:35-73]().

The `SUPPORTED_ARCHS` dictionary in TurboMind [lmdeploy/turbomind/supported_models.py:7-32]() maps architecture names to backend implementations:
- `Qwen2ForCausalLM` -> `qwen2` [lmdeploy/turbomind/supported_models.py:9]()
- `LlamaForCausalLM` -> `llama` [lmdeploy/turbomind/supported_models.py:23]()
- `InternVLForConditionalGeneration` -> `internvl` [lmdeploy/turbomind/supported_models.py:20]()

### Model Configuration Builders

For the PyTorch engine, model-specific logic is often handled by the `MODULE_MAP` [lmdeploy/pytorch/models/module_map.py:6-248](), which maps HuggingFace architecture strings to LMDeploy's internal PyTorch implementations. For example:
- `LlamaForCausalLM` maps to `lmdeploy.pytorch.models.llama.LlamaForCausalLM` [lmdeploy/pytorch/models/module_map.py:14-16]().
- `InternLM2ForCausalLM` maps to `lmdeploy.pytorch.models.internlm2.InternLM2ForCausalLM` [lmdeploy/pytorch/models/module_map.py:69-71]().

### Tokenizer and Vision Integration

The `HuggingFaceTokenizer` [lmdeploy/tokenizer.py:39-180]() wraps `AutoTokenizer` and is used by `HFChatTemplate` to apply native templates. For vision-language models (VLMs), `load_vl_model` [lmdeploy/vl/model/builder.py:40-90]() uses the `VISION_MODELS` registry [lmdeploy/vl/model/builder.py:9]() to match and build the appropriate vision encoder and preprocessor.

```mermaid
graph LR
    subgraph "Tokenizer Layer"
        HFT["HuggingFaceTokenizer<br/>(lmdeploy/tokenizer.py:39)"]
        DS["DetokenizeState<br/>(lmdeploy/tokenizer.py:16)"]
    end
    
    subgraph "Architecture Detection"
        AGB["autoget_backend()<br/>(lmdeploy/archs.py:12)"]
        GMA["get_model_arch()<br/>(lmdeploy/archs.py:151)"]
        MMAP["MODULE_MAP<br/>(lmdeploy/pytorch/models/module_map.py)"]
    end

    HFT -- "tracks state with" --> DS
    AGB -- "uses" --> GMA
    GMA -- "architecture used in" --> MMAP
```

**Sources:** [lmdeploy/model.py:1-775](), [lmdeploy/tokenizer.py:16-180](), [lmdeploy/archs.py:12-170](), [lmdeploy/turbomind/supported_models.py:7-73](), [lmdeploy/pytorch/models/module_map.py:6-248](), [lmdeploy/vl/model/builder.py:9-90](), [tests/test_lmdeploy/test_model.py:5-184]()

---

# Page: Model Loading and Conversion

# Model Loading and Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmdeploy/pytorch/configurations/internvl3_hf.py](lmdeploy/pytorch/configurations/internvl3_hf.py)
- [lmdeploy/pytorch/engine/executor/__init__.py](lmdeploy/pytorch/engine/executor/__init__.py)
- [lmdeploy/pytorch/engine/executor/base.py](lmdeploy/pytorch/engine/executor/base.py)
- [lmdeploy/pytorch/engine/executor/base_worker.py](lmdeploy/pytorch/engine/executor/base_worker.py)
- [lmdeploy/pytorch/engine/executor/mp_executor.py](lmdeploy/pytorch/engine/executor/mp_executor.py)
- [lmdeploy/pytorch/engine/executor/ray_executor.py](lmdeploy/pytorch/engine/executor/ray_executor.py)
- [lmdeploy/pytorch/engine/executor/uni_executor.py](lmdeploy/pytorch/engine/executor/uni_executor.py)
- [lmdeploy/pytorch/envs.py](lmdeploy/pytorch/envs.py)
- [lmdeploy/pytorch/models/internvl.py](lmdeploy/pytorch/models/internvl.py)
- [lmdeploy/pytorch/models/internvl3_hf.py](lmdeploy/pytorch/models/internvl3_hf.py)
- [lmdeploy/pytorch/models/utils/model.py](lmdeploy/pytorch/models/utils/model.py)
- [lmdeploy/pytorch/weight_loader/model_weight_loader.py](lmdeploy/pytorch/weight_loader/model_weight_loader.py)
- [lmdeploy/turbomind/converter.py](lmdeploy/turbomind/converter.py)
- [lmdeploy/turbomind/linear.py](lmdeploy/turbomind/linear.py)
- [lmdeploy/turbomind/models/__init__.py](lmdeploy/turbomind/models/__init__.py)
- [lmdeploy/turbomind/models/mixtral.py](lmdeploy/turbomind/models/mixtral.py)
- [lmdeploy/turbomind/models/utils.py](lmdeploy/turbomind/models/utils.py)
- [lmdeploy/turbomind/weight_format.py](lmdeploy/turbomind/weight_format.py)
- [lmdeploy/utils.py](lmdeploy/utils.py)
- [lmdeploy/vl/model/internvl3_hf.py](lmdeploy/vl/model/internvl3_hf.py)
- [tests/pytorch/test_internvl_lora.py](tests/pytorch/test_internvl_lora.py)
- [tests/test_lmdeploy/test_utils.py](tests/test_lmdeploy/test_utils.py)

</details>



This document explains how LMDeploy loads models from various sources and converts them for inference. It covers architecture detection, backend selection, HuggingFace model loading, TurboMind format resolution, weight management, and the construction of parallelized model components.

---

## Model Source and Architecture Detection

LMDeploy supports loading models from local directories, HuggingFace Hub, ModelScope, and pre-converted TurboMind workspaces. The system automatically detects model architecture and determines compatibility with available backends.

### Architecture Detection Flow

Title: Model Source Detection and Architecture Identification
```mermaid
graph TB
    Input["Model Path Input"]
    CheckWorkspace["Check if TurboMind workspace<br/>(triton_models/weights exists)"]
    LoadConfig["Load config.yaml<br/>Extract model_arch"]
    LoadHF["Load HuggingFace config<br/>AutoConfig.from_pretrained()"]
    ExtractArch["Extract architecture<br/>from config['architectures'][0]"]
    CheckVL["check_vl_llm()<br/>Detect vision-language models"]
    Return["Return (architecture, config)"]
    
    Input --> CheckWorkspace
    CheckWorkspace -->|Yes| LoadConfig
    CheckWorkspace -->|No| LoadHF
    LoadConfig --> Return
    LoadHF --> ExtractArch
    ExtractArch --> CheckVL
    CheckVL --> Return
```

**Architecture Identification**
The system identifies the model's architecture and loads its configuration:

**For TurboMind workspaces:**
- Checks for `triton_models/weights/config.yaml`.
- Parses YAML configuration.

**For HuggingFace models:**
- Uses `AutoConfig.from_pretrained()` with `trust_remote_code=True` [lmdeploy/utils.py:13]() (referenced via usage in `ModelConfig.from_pretrained`).
- Extracts architecture from `config['architectures'][0]`.
- Detects vision-language models via specialized checks for specific architecture names and configuration fields.

**Vision-Language Model Detection:**
The system identifies VLMs by checking for specific architecture names (e.g., `InternVLChatModel`) and configuration fields (e.g., `vision_config`). For InternVL models, it specifically checks for vision encoders and projection layers [lmdeploy/pytorch/models/internvl.py:23-24]().

Sources: [lmdeploy/pytorch/engine/executor/__init__.py:73-85](), [lmdeploy/pytorch/models/internvl.py:23-24](), [lmdeploy/utils.py:12-13]()

---

## Backend Selection

LMDeploy automatically selects between TurboMind and PyTorch backends based on model architecture, installed components, and hardware constraints.

### Backend Selection Logic

Title: Backend Selection Decision Tree
```mermaid
graph TB
    Start["build_executor(model_path)"]
    EnvCheck["Check LMDEPLOY_EXECUTOR_BACKEND"]
    DistCheck["Check world_size and DP"]
    SupportCheck["get_backend(device_type).support_ray()"]
    SelectUni["backend = 'uni' (Single Device)"]
    SelectRay["backend = 'ray' (Distributed)"]
    SelectMP["backend = 'mp' (Multi-process)"]
    
    Start --> EnvCheck
    EnvCheck -->|Set| SelectRay
    EnvCheck -->|Not Set| DistCheck
    DistCheck -->|world_size=1| SelectUni
    DistCheck -->|DP > 1| SelectRay
    DistCheck -->|DP=1, WS>1| SupportCheck
    SupportCheck -->|Supports Ray| SelectRay
    SupportCheck -->|No Ray Support| SelectMP
```

Sources: [lmdeploy/pytorch/engine/executor/__init__.py:11-54](), [lmdeploy/pytorch/engine/executor/__init__.py:87-147]()

---

## Weight Loading and Management

### PyTorch Engine Weight Loading

The PyTorch engine utilizes `ModelWeightLoader` to handle sharded weights (safetensors or pytorch bin).

Title: PyTorch Weight Loading Architecture
```mermaid
graph TB
    Loader["ModelWeightLoader.load_model_weights"]
    ShardPaths["_get_shard_paths()"]
    Iterator["_get_weights_iterator()"]
    Rename["DeployModelMixin.rename_weight()"]
    Load["model.load_weights(iterator)"]
    
    Loader --> ShardPaths
    ShardPaths --> Iterator
    Iterator --> Rename
    Rename --> Load
```

The loading process follows these steps:
1. **Weight Type Detection**: `ModelWeightLoader` identifies if the model uses `safetensors` or standard `pytorch` checkpoints.
2. **Rename Mechanism**: Models can define a `rename_weight` class method to translate HuggingFace parameter names to LMDeploy internal names [lmdeploy/pytorch/models/utils/model.py:57-59]().
3. **Lazy Loading**: Weights are iterated and loaded into parameters. For InternVL models, the `load_weight` function is used to populate vision and language components [lmdeploy/pytorch/models/internvl.py:19-20]().
4. **Random Loading**: For testing or profiling, the system can bypass real weight loading using the `LMDEPLOY_RANDOM_LOAD_WEIGHT` environment variable [lmdeploy/pytorch/envs.py:97-98]().

Sources: [lmdeploy/pytorch/models/utils/model.py:48-59](), [lmdeploy/pytorch/models/internvl.py:19-20](), [lmdeploy/pytorch/envs.py:97-98]()

---

## Model Construction and Configuration

### Configuration Builders
LMDeploy uses a builder pattern to transform HuggingFace `PretrainedConfig` into internal `ModelConfig` [lmdeploy/pytorch/engine/executor/__init__.py:73-85]().

- **ModelConfig**: Encapsulates model parameters, tensor parallelism settings, and quantization metadata [lmdeploy/pytorch/config.py:15]() (referenced).
- **InternVL Support**: Specific configurations for InternVL handle vision-language bridging, including patch embeddings and vision encoders [lmdeploy/pytorch/models/internvl.py:137-160]().

Sources: [lmdeploy/pytorch/engine/executor/__init__.py:73-85](), [lmdeploy/pytorch/models/internvl.py:137-160]()

### Model Patching and Rewriting
To optimize inference, LMDeploy replaces standard HuggingFace modules with optimized versions.

Title: Model Patching and Module Mapping
```mermaid
graph TB
    Build["build_model_from_hf_config"]
    ModAgent["build_model_agent()"]
    Executor["UniExecutor / RayExecutor"]
    Model["DeployModelMixinV1 / vlm_model"]
    
    Executor --> ModAgent
    ModAgent --> Build
    Build --> Model
```

- **VLM Decorator**: The `@vlm_model` decorator allows for selective disabling of vision encoders during certain phases (like profiling) to save memory [lmdeploy/pytorch/models/utils/model.py:177-187]().
- **Context Management**: The `get_build_model_context` provides flags like `disable_vision_encoder` to control model instantiation [lmdeploy/pytorch/models/utils/model.py:10-11]().

Sources: [lmdeploy/pytorch/models/utils/model.py:177-187](), [lmdeploy/pytorch/engine/executor/uni_executor.py:44-54](), [lmdeploy/pytorch/engine/executor/ray_executor.py:121-151]()

---

## Parallelism Handling

LMDeploy implements Tensor Parallelism (TP) by sharding weights across multiple devices during the construction and loading phases.

### Parallel Layer Builders
Specialized builders create layers that understand sharding:
- **Column-wise Linear**: `build_colwise_linear` shards the output dimension [lmdeploy/pytorch/models/internvl.py:18]().
- **Row-wise Linear**: `build_rowwise_linear` shards the input dimension and typically performs an `AllReduce` [lmdeploy/pytorch/models/internvl.py:18]().
- **QKV Projection**: `build_qkv_proj` handles the complex sharding of Query, Key, and Value heads [lmdeploy/pytorch/models/internvl.py:18]().

### Distributed Execution
Distributed execution is managed by the `Executor` layer:
- **RayExecutor**: Uses Ray to orchestrate multiple `RayWorkerWrapper` instances across nodes [lmdeploy/pytorch/engine/executor/ray_executor.py:196-212]().
- **MPExecutor**: Uses Python's `multiprocessing` for single-node multi-GPU setups [lmdeploy/pytorch/engine/executor/mp_executor.py:207-208]().
- **UniExecutor**: Handles single-device execution without distribution overhead [lmdeploy/pytorch/engine/executor/uni_executor.py:16-19]().

Sources: [lmdeploy/pytorch/models/internvl.py:18](), [lmdeploy/pytorch/engine/executor/ray_executor.py:118-151](), [lmdeploy/pytorch/engine/executor/mp_executor.py:207-208](), [lmdeploy/pytorch/engine/executor/uni_executor.py:16-19]()

---

## Weight Export and Transformation Interface

The `DeployModelMixin` and its variants provide the standard interface for weight management:

- **Weight Tying**: `update_weights` handles the `tie_word_embeddings` logic, ensuring input and output embeddings share the same memory [lmdeploy/pytorch/models/utils/model.py:130-133]().
- **Quantization Configuration**: `update_quant_config` translates layer names for quantization ignoring (e.g., mapping `.q_proj` to `.qkv_proj`) to maintain compatibility with LMDeploy's fused layers [lmdeploy/pytorch/models/utils/model.py:81-113]().
- **LM Head Construction**: `build_lm_head` can optionally use FP32 for the output layer via `fp32_lm_head` flag in the build context to prevent precision loss [lmdeploy/pytorch/models/utils/model.py:135-153]().

Sources: [lmdeploy/pytorch/models/utils/model.py:81-153]()

---

# Page: Quantization Techniques

# Quantization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/quantization/llm_compressor.md](docs/en/quantization/llm_compressor.md)
- [docs/en/quantization/w4a16.md](docs/en/quantization/w4a16.md)
- [docs/zh_cn/quantization/llm_compressor.md](docs/zh_cn/quantization/llm_compressor.md)
- [docs/zh_cn/quantization/w4a16.md](docs/zh_cn/quantization/w4a16.md)
- [lmdeploy/cli/lite.py](lmdeploy/cli/lite.py)
- [lmdeploy/lite/apis/auto_awq.py](lmdeploy/lite/apis/auto_awq.py)
- [lmdeploy/lite/apis/calibrate.py](lmdeploy/lite/apis/calibrate.py)
- [lmdeploy/lite/apis/gptq.py](lmdeploy/lite/apis/gptq.py)
- [lmdeploy/lite/apis/smooth_quant.py](lmdeploy/lite/apis/smooth_quant.py)
- [lmdeploy/lite/model/__init__.py](lmdeploy/lite/model/__init__.py)
- [lmdeploy/lite/model/base.py](lmdeploy/lite/model/base.py)
- [lmdeploy/lite/model/mixtral.py](lmdeploy/lite/model/mixtral.py)
- [lmdeploy/lite/model/qwen.py](lmdeploy/lite/model/qwen.py)
- [lmdeploy/lite/quantization/activation/observer.py](lmdeploy/lite/quantization/activation/observer.py)
- [lmdeploy/lite/quantization/awq.py](lmdeploy/lite/quantization/awq.py)
- [lmdeploy/lite/quantization/calibration.py](lmdeploy/lite/quantization/calibration.py)
- [lmdeploy/lite/utils/batch_split.py](lmdeploy/lite/utils/batch_split.py)
- [lmdeploy/lite/utils/calib_dataloader.py](lmdeploy/lite/utils/calib_dataloader.py)
- [lmdeploy/lite/utils/load.py](lmdeploy/lite/utils/load.py)
- [lmdeploy/pytorch/backends/blockedf8_modules.py](lmdeploy/pytorch/backends/blockedf8_modules.py)
- [lmdeploy/pytorch/backends/cuda/blockedf8_modules.py](lmdeploy/pytorch/backends/cuda/blockedf8_modules.py)
- [lmdeploy/pytorch/backends/cuda/moe/__init__.py](lmdeploy/pytorch/backends/cuda/moe/__init__.py)
- [lmdeploy/pytorch/backends/cuda/moe/ep_utils.py](lmdeploy/pytorch/backends/cuda/moe/ep_utils.py)
- [lmdeploy/pytorch/backends/cuda/moe/w8a8.py](lmdeploy/pytorch/backends/cuda/moe/w8a8.py)
- [lmdeploy/pytorch/backends/cuda/warmup_manager.py](lmdeploy/pytorch/backends/cuda/warmup_manager.py)
- [lmdeploy/pytorch/check_env/triton.py](lmdeploy/pytorch/check_env/triton.py)
- [lmdeploy/pytorch/kernels/cuda/bitonic_topk.py](lmdeploy/pytorch/kernels/cuda/bitonic_topk.py)
- [lmdeploy/pytorch/kernels/cuda/blocked_fp8_fused_moe.py](lmdeploy/pytorch/kernels/cuda/blocked_fp8_fused_moe.py)
- [lmdeploy/pytorch/kernels/cuda/blocked_gemm_fp8.py](lmdeploy/pytorch/kernels/cuda/blocked_gemm_fp8.py)
- [lmdeploy/pytorch/kernels/cuda/utils.py](lmdeploy/pytorch/kernels/cuda/utils.py)
- [lmdeploy/pytorch/models/q_modules.py](lmdeploy/pytorch/models/q_modules.py)
- [lmdeploy/pytorch/nn/linear/__init__.py](lmdeploy/pytorch/nn/linear/__init__.py)
- [lmdeploy/pytorch/nn/linear/awq.py](lmdeploy/pytorch/nn/linear/awq.py)
- [lmdeploy/pytorch/nn/linear/base.py](lmdeploy/pytorch/nn/linear/base.py)
- [lmdeploy/pytorch/nn/linear/blocked_fp8.py](lmdeploy/pytorch/nn/linear/blocked_fp8.py)
- [lmdeploy/pytorch/nn/linear/default.py](lmdeploy/pytorch/nn/linear/default.py)
- [lmdeploy/pytorch/nn/linear/lora.py](lmdeploy/pytorch/nn/linear/lora.py)
- [lmdeploy/pytorch/nn/linear/utils.py](lmdeploy/pytorch/nn/linear/utils.py)
- [lmdeploy/pytorch/nn/linear/w8a8.py](lmdeploy/pytorch/nn/linear/w8a8.py)
- [lmdeploy/pytorch/nn/moe/__init__.py](lmdeploy/pytorch/nn/moe/__init__.py)
- [lmdeploy/pytorch/nn/moe/blocked_fp8.py](lmdeploy/pytorch/nn/moe/blocked_fp8.py)
- [tests/pytorch/kernel/test_fuse_moe_blocked_fp8.py](tests/pytorch/kernel/test_fuse_moe_blocked_fp8.py)
- [tests/pytorch/kernel/test_gemm_fp8.py](tests/pytorch/kernel/test_gemm_fp8.py)

</details>



This document covers LMDeploy's quantization capabilities for reducing model memory usage and improving inference performance. LMDeploy supports multiple quantization techniques, including W4A16 AWQ, W8A8 SmoothQuant, and FP8, along with comprehensive calibration infrastructure for optimal results.

## Quantization Architecture Overview

LMDeploy's quantization system provides a unified interface for multiple algorithms while supporting different model architectures and deployment backends (TurboMind and PyTorch).

### System Data Flow and Code Entities

The following diagram illustrates the relationship between Natural Language quantization concepts and the corresponding code entities.

**Quantization System Map**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserCmd["CLI Command: lmdeploy lite auto_awq"]
        AlgoChoice["Algorithm: AWQ / SmoothQuant / GPTQ"]
        CalibData["Calibration Dataset: wikitext2 / ptb"]
        ModelArch["Model Architecture: Llama / InternLM2 / Qwen2"]
    end

    subgraph "Code Entity Space (lmdeploy/lite/)"
        LiteCLI["lmdeploy.cli.lite.SubCliLite"]
        AutoAWQ["lmdeploy.lite.apis.auto_awq.auto_awq"]
        SmoothQuant["lmdeploy.lite.apis.smooth_quant.smooth_quant"]
        Calibrate["lmdeploy.lite.apis.calibrate.calibrate"]
        
        subgraph "Quantization Logic"
            AWQCore["lmdeploy.lite.quantization.awq"]
            GPTQCore["lmdeploy.lite.apis.gptq"]
            SmoothCore["lmdeploy.pytorch.models.q_modules"]
        end

        subgraph "Infrastructure"
            CalibCtx["lmdeploy.lite.quantization.CalibrationContext"]
            Obs["lmdeploy.lite.quantization.ActivationObserver"]
            LayerMap["lmdeploy.lite.apis.calibrate.LAYER_TYPE_MAP"]
        end
    end

    UserCmd --> LiteCLI
    LiteCLI --> AutoAWQ
    AlgoChoice --> AWQCore
    AlgoChoice --> SmoothQuant
    CalibData --> Calibrate
    ModelArch --> LayerMap
    AutoAWQ --> Calibrate
    Calibrate --> CalibCtx
    CalibCtx --> Obs
```
**Sources:** [lmdeploy/lite/apis/auto_awq.py:41-106](), [lmdeploy/lite/apis/calibrate.py:14-37](), [lmdeploy/cli/lite.py:6-141](), [lmdeploy/lite/quantization/calibration.py:19-83]()

## Supported Quantization Methods

LMDeploy supports several quantization levels to balance performance and quality:

| Method | Implementation | Backend Support | Use Case |
| :--- | :--- | :--- | :--- |
| **W4A16 AWQ** | 4-bit Weight, 16-bit Activation | TurboMind | Production deployment, high compression |
| **W8A8** | 8-bit Weight & Activation | PyTorch | Balanced precision and speed |
| **FP8** | 8-bit Floating Point (E4M3/E5M2) | PyTorch (DeepGemm/Triton) | H100/L40S hardware acceleration |
| **KV Cache** | 4/8-bit KV Quantization | TurboMind / PyTorch | Long-context memory reduction |

### W4A16 (AWQ) Workflow
AWQ (Activation-aware Weight Quantization) is the primary method for 4-bit deployment. It uses activation scales to protect salient weights. LMDeploy supports AWQ models quantized via its own `lite` module or external tools like `llm-compressor`.

**AWQ Implementation Logic**
```mermaid
graph TD
    Start["auto_awq()"] --> Calib["calibrate()"]
    Calib --> GetStats["Load inputs_stats.pth"]
    
    subgraph "Optimization Loop"
        SearchScale{search_scale?}
        SearchScale -->|Yes| AWQLayers["awq_layers() - Search Scale Ratios"]
        SearchScale -->|No| SmoothLayers["smooth_layers() - 0.5 Smooth Ratio"]
    end
    
    AWQLayers --> QuantW["quant_weights()"]
    SmoothLayers --> QuantW
    
    QuantW --> Save["model.save_pretrained() with quantization_config"]
```
**Sources:** [lmdeploy/lite/apis/auto_awq.py:83-138](), [lmdeploy/lite/quantization/awq.py:145-205](), [docs/en/quantization/w4a16.md:26-55](), [docs/zh_cn/quantization/w4a16.md:26-55]()

### FP8 Quantization
LMDeploy supports FP8 (E4M3) quantization, specifically optimized for NVIDIA Hopper and Ada Lovelace architectures. It utilizes high-performance kernels like `DeepGemm` or Triton fallbacks for linear operations and Fused MoE.

**FP8 Data Flow**
```mermaid
graph LR
    Input["FP16/BF16 Input"] --> Quant["quant_fp8_tma() / quant_fp8()"]
    Weight["FP8 Weight"] --> GEMM["deep_gemm_fp8() / blocked_gemm_fp8()"]
    Quant --> GEMM
    GEMM --> Output["FP16/BF16 Output"]
```
**Sources:** [lmdeploy/pytorch/backends/cuda/blockedf8_modules.py:111-126](), [lmdeploy/pytorch/kernels/cuda/blocked_gemm_fp8.py:158-190](), [lmdeploy/pytorch/kernels/cuda/blocked_fp8_fused_moe.py:173-188]()

## Calibration Infrastructure

The calibration process is critical for all quantization methods. It involves running inference on a small dataset (e.g., wikitext2) to collect activation statistics.

### Key Classes and Functions
- `CalibrationContext`: Manages the lifecycle of calibration, including observer insertion and device management [lmdeploy/lite/quantization/calibration.py:19-40]().
- `ActivationObserver`: Collects `absmax`, `min`, `max`, and `mean` statistics for tensors [lmdeploy/lite/quantization/activation/observer.py:9-10]().
- `_prepare_for_calibrate`: Recursively moves specific layers (like `lm_head`) to CPU to save GPU memory during calibration [lmdeploy/lite/apis/calibrate.py:135-165]().

### Layer Mapping
LMDeploy uses internal maps to identify layers across different model architectures:
- `LAYER_TYPE_MAP`: Identifies decoder layers (e.g., `InternLM2DecoderLayer`, `Qwen2DecoderLayer`) [lmdeploy/lite/apis/calibrate.py:14-37]().
- `NORM_TYPE_MAP`: Identifies normalization layers (e.g., `InternLM2RMSNorm`, `Qwen2RMSNorm`) [lmdeploy/lite/apis/calibrate.py:39-62]().
- `NORM_FCS_MAP`: Maps norms to their dependent linear layers for SmoothQuant scaling [lmdeploy/lite/quantization/awq.py:6-68]().

**Sources:** [lmdeploy/lite/apis/calibrate.py:14-62](), [lmdeploy/lite/quantization/calibration.py:66-81](), [lmdeploy/lite/quantization/awq.py:6-68]()

## Performance-Quality Tradeoffs

| Technique | Memory Savings | Speedup | Quality Impact |
| :--- | :--- | :--- | :--- |
| **AWQ (4-bit)** | ~70% | High (TurboMind) | Low (Perplexity +0.1-0.5) |
| **SmoothQuant (8-bit)** | ~50% | Moderate | Very Low |
| **FP8 (Hopper)** | ~50% | Very High | Negligible |
| **KV Cache INT8** | Context Dependent | Low | Negligible |

**Notes on Accuracy:**
- LMDeploy benchmarked Llama-2 models on RTX 4090, showing TurboMind (AWQ) achieves significantly higher throughput (206.4 tokens/s for 7B) compared to standard AWQ implementations [docs/en/quantization/w4a16.md:121-125]().
- If accuracy drops significantly, users should enable `--search-scale` during `auto_awq` to find optimal scaling factors [docs/en/quantization/w4a16.md:54-55]().
- Out-of-memory errors during quantization can be mitigated by reducing `--calib-seqlen` or using a batch size of 1 [docs/en/quantization/w4a16.md:128-129]().

**Sources:** [docs/en/quantization/w4a16.md:117-125](), [lmdeploy/lite/apis/auto_awq.py:122-128]()

---

# Page: Serving and APIs

# Serving and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmdeploy/cli/chat.py](lmdeploy/cli/chat.py)
- [lmdeploy/cli/cli.py](lmdeploy/cli/cli.py)
- [lmdeploy/cli/entrypoint.py](lmdeploy/cli/entrypoint.py)
- [lmdeploy/cli/serve.py](lmdeploy/cli/serve.py)
- [lmdeploy/cli/utils.py](lmdeploy/cli/utils.py)
- [lmdeploy/messages.py](lmdeploy/messages.py)
- [lmdeploy/pytorch/config.py](lmdeploy/pytorch/config.py)
- [lmdeploy/pytorch/engine/config_builder.py](lmdeploy/pytorch/engine/config_builder.py)
- [lmdeploy/pytorch/engine/mp_engine/base.py](lmdeploy/pytorch/engine/mp_engine/base.py)
- [lmdeploy/pytorch/engine/mp_engine/base_worker.py](lmdeploy/pytorch/engine/mp_engine/base_worker.py)
- [lmdeploy/pytorch/engine/mp_engine/ray_engine.py](lmdeploy/pytorch/engine/mp_engine/ray_engine.py)
- [lmdeploy/pytorch/engine/mp_engine/zmq_engine.py](lmdeploy/pytorch/engine/mp_engine/zmq_engine.py)
- [lmdeploy/pytorch/engine/mp_engine/zmq_rpc.py](lmdeploy/pytorch/engine/mp_engine/zmq_rpc.py)
- [lmdeploy/pytorch/ray.py](lmdeploy/pytorch/ray.py)
- [lmdeploy/serve/core/async_engine.py](lmdeploy/serve/core/async_engine.py)
- [lmdeploy/serve/managers/session_manager.py](lmdeploy/serve/managers/session_manager.py)
- [lmdeploy/serve/openai/api_client.py](lmdeploy/serve/openai/api_client.py)
- [lmdeploy/serve/openai/api_server.py](lmdeploy/serve/openai/api_server.py)
- [lmdeploy/serve/openai/protocol.py](lmdeploy/serve/openai/protocol.py)
- [lmdeploy/serve/proxy/proxy.py](lmdeploy/serve/proxy/proxy.py)
- [lmdeploy/turbomind/turbomind.py](lmdeploy/turbomind/turbomind.py)
- [src/turbomind/python/bind.cpp](src/turbomind/python/bind.cpp)
- [tests/pytorch/engine/test_zmq_rpc.py](tests/pytorch/engine/test_zmq_rpc.py)

</details>



## Overview

This document covers the serving layer and API interfaces in LMDeploy, which provide multiple ways to interact with deployed language models. The serving system enables:

- **Command-line interaction** via `lmdeploy chat` for terminal-based conversations.
- **Python API** through the `pipeline` interface for programmatic inference.
- **HTTP/REST API** via OpenAI-compatible endpoints for client-server deployments.
- **Multi-node serving** with proxy servers for distributed workloads and PD (Prefill-Decode) disaggregation.

For details on the underlying inference engines (TurboMind and PyTorch), see [Inference Engines](#2). For model loading and configuration, see [Model Management](#3). For deployment options including Docker and hardware platforms, see [Deployment and Hardware Support](#6).

Sources: [lmdeploy/serve/openai/api_server.py:1-106](), [lmdeploy/cli/serve.py:1-25](), [lmdeploy/cli/cli.py:15-30]()

---

## System Architecture Overview

The following diagram illustrates the relationship between user-facing entry points and the underlying code entities.

**Serving Architecture and Code Entities**

```mermaid
graph TB
    subgraph "Client_Space"
        CLI["CLI: lmdeploy chat"]
        SDK["Python: lmdeploy.pipeline"]
        HTTP["HTTP: OpenAI SDK / requests"]
    end
    
    subgraph "Serving_Layer_(Code_Entities)"
        ChatMain["lmdeploy.cli.chat:main"]
        PipelineAPI["lmdeploy:pipeline"]
        FastAPIApp["lmdeploy.serve.openai.api_server:router"]
        
        subgraph "Internal_Management"
            VarInterface["VariableInterface"]
            SessionMgr["SessionManager"]
            Protocol["lmdeploy.serve.openai.protocol"]
        end
    end
    
    subgraph "Engine_Space_(Code_Entities)"
        AsyncEngine["lmdeploy.serve.core:AsyncEngine"]
        TM["lmdeploy.turbomind:TurboMind"]
        PT["lmdeploy.pytorch.engine:Engine"]
    end
    
    CLI --> ChatMain
    SDK --> PipelineAPI
    HTTP --> FastAPIApp
    
    ChatMain --> PipelineAPI
    FastAPIApp --> VarInterface
    VarInterface --> AsyncEngine
    PipelineAPI --> AsyncEngine
    
    AsyncEngine --> TM
    AsyncEngine --> PT
    
    VarInterface -- "manages" --> SessionMgr
    FastAPIApp -- "validates_with" --> Protocol
```

Sources: [lmdeploy/serve/openai/api_server.py:103-144](), [lmdeploy/cli/cli.py:164-173](), [lmdeploy/serve/openai/protocol.py:142-208](), [lmdeploy/serve/openai/api_server.py:50-51](), [lmdeploy/serve/core/async_engine.py:79-118]()

---

## Entry Points

### 4.1 Pipeline API and Command-line Interface

The Pipeline API and CLI provide synchronous and interactive ways to use LMDeploy models without running a web server. For details, see [Pipeline API and Command-line Interface](#4.1).

#### CLI Chat Interface

The `lmdeploy chat` command provides an interactive terminal interface:

```bash
lmdeploy chat <model_path> [--backend turbomind|pytorch] [options]
```

**Implementation Flow:**

```mermaid
graph LR
    EntryPoint["cli.py:CLI.chat"]
    ChatMain["lmdeploy.cli.chat:main"]
    Pipeline["lmdeploy:pipeline"]
    EngineConfig["EngineConfig"]
    
    EntryPoint --> ChatMain
    ChatMain --> Pipeline
    Pipeline -- "initializes" --> EngineConfig
```

The chat CLI is implemented in `lmdeploy/cli/chat.py`. It initializes the inference pipeline by converting CLI arguments into internal configurations like `TurbomindEngineConfig` or `PytorchEngineConfig` [lmdeploy/cli/chat.py:17-53]().

Sources: [lmdeploy/cli/cli.py:23-82](), [lmdeploy/cli/cli.py:164-173](), [lmdeploy/cli/chat.py:72-108]()

#### Python Pipeline API

The pipeline API provides programmatic access. It supports various inference parameters and can be used for offline batch inference or interactive sessions via the `pipeline` function [lmdeploy/cli/chat.py:47-52]().

#### Configuration Helpers

Shared configuration utilities in `lmdeploy/cli/utils.py`:

| Helper Function | Purpose | Location |
|----------------|---------|----------|
| `get_chat_template()` | Load `ChatTemplateConfig` from name or JSON | [lmdeploy/cli/utils.py:67-89]() |
| `get_lora_adapters()` | Parse LoRA adapter path specifications | [lmdeploy/cli/utils.py:38-64]() |
| `get_speculative_config()` | Build `SpeculativeConfig` from args | [lmdeploy/cli/utils.py:91-101]() |

Sources: [lmdeploy/cli/utils.py:38-101]()

---

### 4.2 OpenAI-compatible API Server

The API server provides HTTP/REST endpoints compatible with OpenAI's API specification. For details, see [OpenAI-compatible API Server](#4.2).

#### Server Launch

The server is launched via `lmdeploy serve api_server` [lmdeploy/cli/serve.py:30-34](). It uses a `VariableInterface` [lmdeploy/serve/openai/api_server.py:103-113]() to maintain server-wide state, including the `AsyncEngine` [lmdeploy/serve/core/async_engine.py:79]() and an optional `EngineHealthMonitor` [lmdeploy/serve/openai/api_server.py:106]().

Sources: [lmdeploy/cli/serve.py:28-147](), [lmdeploy/serve/openai/api_server.py:103-144](), [lmdeploy/serve/core/async_engine.py:79-118]()

#### OpenAI-Compatible Endpoints

The server implements core endpoints using FastAPI's `APIRouter` [lmdeploy/serve/openai/api_server.py:158](). Protocol models are defined in `lmdeploy/serve/openai/protocol.py`.

| Endpoint | Method | Request Model | Response Model |
|----------|--------|---------------|----------------|
| `/v1/chat/completions` | POST | `ChatCompletionRequest` | `ChatCompletionResponse` |
| `/v1/completions` | POST | `CompletionRequest` | `CompletionResponse` |
| `/v1/models` | GET | - | `ModelList` |
| `/v1/embeddings` | POST | `EmbeddingsRequest` | `PoolingResponse` |

Sources: [lmdeploy/serve/openai/api_server.py:173-180](), [lmdeploy/serve/openai/protocol.py:47-51](), [lmdeploy/serve/openai/protocol.py:142-208]()

---

### 4.3 Proxy Server and Multi-Model Serving

The proxy server enables distributed serving with load balancing across multiple API server nodes and supports advanced disaggregated serving. For details, see [Proxy Server and Multi-Model Serving](#4.3).

**Distributed Serving Flow**

```mermaid
graph TB
    Client["HTTP Client"]
    Proxy["lmdeploy.serve.proxy.proxy:NodeManager"]
    
    subgraph "API_Server_Cluster"
        NodeA["api_server: Node A (Prefill)"]
        NodeB["api_server: Node B (Decode)"]
    end
    
    Client --> Proxy
    Proxy -- "RoutingStrategy" --> NodeA
    Proxy -- "RoutingStrategy" --> NodeB
    
    NodeA -- "MigrationRequest" --> NodeB
```

**Disaggregated Serving (PD Disaggregation)**: Supports separating prefill and decode phases using the `EngineRole` [lmdeploy/serve/proxy/proxy.py:48](). It utilizes a `PDConnectionPool` [lmdeploy/serve/proxy/proxy.py:119]() and `MigrationRequest` [lmdeploy/messages.py:145]() for migrating KV cache data between prefill and decode nodes via protocols like RDMA [lmdeploy/serve/proxy/proxy.py:117-118]().

Sources: [lmdeploy/serve/proxy/proxy.py:71-121](), [lmdeploy/serve/proxy/proxy.py:122-137](), [lmdeploy/messages.py:11-12](), [lmdeploy/messages.py:145]()

---

## Configuration Summary

The serving layer utilizes `GenerationConfig` [lmdeploy/messages.py:36-113]() to control inference behavior.

| Category | Parameters |
|----------|------------|
| **Sampling** | `temperature`, `top_p`, `top_k`, `min_p`, `do_sample` [lmdeploy/messages.py:117-121]() |
| **Penalty** | `repetition_penalty`, `repetition_ngram_size` [lmdeploy/messages.py:122-152]() |
| **Constraints** | `max_new_tokens`, `stop_words`, `bad_words` [lmdeploy/messages.py:116-128]() |
| **Output** | `logprobs`, `response_format`, `include_stop_str_in_output` [lmdeploy/messages.py:132-137]() |

Sources: [lmdeploy/messages.py:36-153](), [lmdeploy/serve/openai/protocol.py:142-185]()

---

# Page: Pipeline API and Command-line Interface

# Pipeline API and Command-line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/llm/pipeline.md](docs/en/llm/pipeline.md)
- [docs/en/multi_modal/vl_pipeline.md](docs/en/multi_modal/vl_pipeline.md)
- [docs/zh_cn/llm/pipeline.md](docs/zh_cn/llm/pipeline.md)
- [docs/zh_cn/multi_modal/vl_pipeline.md](docs/zh_cn/multi_modal/vl_pipeline.md)
- [lmdeploy/__init__.py](lmdeploy/__init__.py)
- [lmdeploy/api.py](lmdeploy/api.py)
- [lmdeploy/pipeline.py](lmdeploy/pipeline.py)
- [lmdeploy/pytorch/engine/guided_process.py](lmdeploy/pytorch/engine/guided_process.py)
- [lmdeploy/tokenizer.py](lmdeploy/tokenizer.py)
- [tests/test_lmdeploy/test_grammar.py](tests/test_lmdeploy/test_grammar.py)
- [tests/test_lmdeploy/test_messages.py](tests/test_lmdeploy/test_messages.py)
- [tests/test_lmdeploy/test_pipeline.py](tests/test_lmdeploy/test_pipeline.py)
- [tests/test_lmdeploy/test_tokenizer.py](tests/test_lmdeploy/test_tokenizer.py)
- [tests/test_lmdeploy/test_vl/test_nonhf_chat_template.py](tests/test_lmdeploy/test_vl/test_nonhf_chat_template.py)

</details>



## Purpose and Scope

This page documents the primary user-facing interfaces for LMDeploy inference: the **Pipeline API** (`lmdeploy.pipeline`) for offline batch inference in Python and the **Command-line Interface (CLI)** for interactive chat and server-based deployments. These interfaces abstract the complexities of engine initialization, session management, and model-specific prompt formatting across both TurboMind and PyTorch backends.

## Pipeline API Overview

The Pipeline API provides a high-level Python interface that manages the lifecycle of an inference engine. It supports synchronous batch inference, asynchronous streaming, and advanced features like guided decoding and multimodal inputs.

### Pipeline Creation and Initialization

The `Pipeline` class is the primary entry point for offline inference. During initialization, it automatically detects the appropriate backend and task type based on the model configuration and user-provided `backend_config`.

*   **Model Loading**: If the `model_path` does not exist locally, the pipeline triggers a download via `get_model` [lmdeploy/pipeline.py:61-65]().
*   **Backend Detection**: It uses `autoget_backend_config` to resolve whether to use TurboMind or the PyTorch engine [lmdeploy/pipeline.py:72-73]().
*   **Async Engine Initialization**: The pipeline wraps an `async_engine` (either TurboMind or PyTorch) and starts an internal event loop thread to handle requests [lmdeploy/pipeline.py:78-91]().
*   **Tokenizer**: A `Tokenizer` instance is initialized to handle text encoding and incremental detokenization via `DetokenizeState` [lmdeploy/tokenizer.py:16-32]().

### Pipeline Data Flow

The following diagram illustrates how a user request flows through the `Pipeline` class to the underlying engine implementations.

**Diagram: Pipeline to Engine Request Flow**
```mermaid
graph TD
    User["User Code"]
    Pipeline["Pipeline (lmdeploy/pipeline.py)"]
    AsyncEngine["AsyncEngine (lmdeploy/serve/core/async_engine.py)"]
    TurboMind["TurboMind Engine (lmdeploy/turbomind/turbomind.py)"]
    PyTorch["PyTorch Engine (lmdeploy/pytorch/engine/engine.py)"]

    User -->|".infer(prompts)"| Pipeline
    User -->|".stream_infer(prompts)"| Pipeline
    
    subgraph "Pipeline Internal Processing"
        Format["MultimodalProcessor.format_prompts()"]
        TaskSel["get_task() / autoget_backend_config()"]
        Loop["_EventLoopThread (lmdeploy/pipeline.py)"]
    end

    Pipeline --> Format
    Format --> TaskSel
    TaskSel --> AsyncEngine
    
    AsyncEngine -->| "TurbomindEngineConfig"| TurboMind
    AsyncEngine -->| "PytorchEngineConfig"| PyTorch
    
    TurboMind -->| "Response"| Pipeline
    PyTorch -->| "Response"| Pipeline
    Pipeline -->| "Response / Iterator"| User
```
Sources: [lmdeploy/pipeline.py:33-91](), [lmdeploy/pipeline.py:116-130](), [lmdeploy/api.py:15-80](), [lmdeploy/tokenizer.py:39-50]()

### Key Pipeline Classes and Functions

| Entity | File Path | Role |
| :--- | :--- | :--- |
| `Pipeline` | [lmdeploy/pipeline.py:33-43]() | Main user-facing class for offline inference and session management. |
| `pipeline()` | [lmdeploy/api.py:15-80]() | Factory function to instantiate the `Pipeline` class. |
| `GenerationConfig` | [lmdeploy/messages.py:4-4]() | Controls sampling (temperature, top_p), stop words, and response formats. |
| `GuidedDecodingManager` | [lmdeploy/pytorch/engine/guided_process.py:13-21]() | Manages grammar-constrained generation using `xgrammar`. |
| `HuggingFaceTokenizer` | [lmdeploy/tokenizer.py:39-50]() | Wrapper for `transformers` tokenizers with incremental decoding support. |

Sources: [lmdeploy/pipeline.py:32-43](), [lmdeploy/api.py:15-22](), [lmdeploy/tokenizer.py:39-50]()

## Command-line Interface (CLI)

The CLI provides a unified entry point for various LMDeploy tasks, including chat, serving, and environment diagnostics.

**Diagram: CLI Command to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Shell Command"
        CMD["lmdeploy"]
    end

    subgraph "CLI Dispatcher (lmdeploy/cli/cli.py)"
        CLICLASS["class CLI"]
        PARSER["FlexibleArgumentParser"]
    end

    subgraph "Command Implementations"
        CHAT_MAIN["lmdeploy/cli/chat.py:main()"]
        CHECK_ENV["lmdeploy/cli/cli.py:check_env()"]
        SERVE_SUB["lmdeploy/cli/serve.py:SubCliServe"]
    end

    CMD --> PARSER
    PARSER -->| "chat"| CHAT_MAIN
    PARSER -->| "check_env"| CHECK_ENV
    PARSER -->| "serve"| SERVE_SUB
```
Sources: [lmdeploy/cli/cli.py:15-20](), [lmdeploy/cli/serve.py:16-25]()

## Offline Batch Inference Patterns

LMDeploy is optimized for high-throughput batch inference through the `Pipeline.infer` method.

### Synchronous and Streaming Inference
*   **Synchronous**: `Pipeline.infer` takes a list of prompts and returns a list of `Response` objects [lmdeploy/pipeline.py:92-134]().
*   **Streaming**: `Pipeline.stream_infer` returns an iterator of `Response` objects, enabling real-time token processing [lmdeploy/pipeline.py:140-158]().
*   **Batch Inference**: Previously known as `batch_infer`, this method is now deprecated in favor of `infer` [lmdeploy/pipeline.py:136-138]().

### Guided Decoding (Structured Output)
The Pipeline supports structured generation (JSON, Regex) via `GenerationConfig.response_format`. This is handled by the `GuidedDecodingManager` [lmdeploy/pytorch/engine/guided_process.py:13-53]().

| Format Type | Description | Code Reference |
| :--- | :--- | :--- |
| `json_schema` | Validates output against a JSON schema | [lmdeploy/pytorch/engine/guided_process.py:30-40]() |
| `regex_schema` | Forces output to match a regular expression | [lmdeploy/pytorch/engine/guided_process.py:41-42]() |
| `json_object` | Ensures the output is a valid JSON object | [lmdeploy/pytorch/engine/guided_process.py:43-44]() |

Sources: [lmdeploy/pytorch/engine/guided_process.py:13-53](), [tests/test_lmdeploy/test_grammar.py:20-56]()

### Multi-turn Chat and Session Management
The `Pipeline.chat` method simplifies multi-turn conversations by maintaining a `Session` object that tracks history and the current sequence step [lmdeploy/pipeline.py:167-195]().

## Configuration Tuning

Performance and behavior can be tuned via backend-specific configurations passed to the `pipeline` function.

*   **TurboMind Configuration**: Managed via `TurbomindEngineConfig`, which includes parameters like `tp` (tensor parallelism) and `cache_max_entry_count` [lmdeploy/messages.py:4-4]().
*   **PyTorch Configuration**: Managed via `PytorchEngineConfig`, allowing for adjustments to `session_len` and `adapters` for LoRA support [lmdeploy/messages.py:4-4]().
*   **KV Cache Strategy**: The `cache_max_entry_count` parameter dictates the percentage of GPU memory (total or free, depending on version) allocated for KV cache storage [docs/en/llm/pipeline.md:19-41]().

Sources: [lmdeploy/pipeline.py:35-55](), [lmdeploy/api.py:15-39](), [docs/en/llm/pipeline.md:19-41]()

---

# Page: OpenAI-compatible API Server

# OpenAI-compatible API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autotest/utils/toolkit.py](autotest/utils/toolkit.py)
- [benchmark/benchmark_generate.py](benchmark/benchmark_generate.py)
- [docs/en/api/cli.rst](docs/en/api/cli.rst)
- [docs/en/llm/api_server.md](docs/en/llm/api_server.md)
- [docs/en/llm/api_server_anthropic.md](docs/en/llm/api_server_anthropic.md)
- [docs/en/llm/api_server_tools.md](docs/en/llm/api_server_tools.md)
- [docs/zh_cn/api/cli.rst](docs/zh_cn/api/cli.rst)
- [docs/zh_cn/llm/api_server.md](docs/zh_cn/llm/api_server.md)
- [docs/zh_cn/llm/api_server_anthropic.md](docs/zh_cn/llm/api_server_anthropic.md)
- [docs/zh_cn/llm/api_server_tools.md](docs/zh_cn/llm/api_server_tools.md)
- [lmdeploy/cli/chat.py](lmdeploy/cli/chat.py)
- [lmdeploy/cli/cli.py](lmdeploy/cli/cli.py)
- [lmdeploy/cli/entrypoint.py](lmdeploy/cli/entrypoint.py)
- [lmdeploy/cli/serve.py](lmdeploy/cli/serve.py)
- [lmdeploy/cli/utils.py](lmdeploy/cli/utils.py)
- [lmdeploy/messages.py](lmdeploy/messages.py)
- [lmdeploy/pytorch/config.py](lmdeploy/pytorch/config.py)
- [lmdeploy/pytorch/engine/config_builder.py](lmdeploy/pytorch/engine/config_builder.py)
- [lmdeploy/serve/anthropic/__init__.py](lmdeploy/serve/anthropic/__init__.py)
- [lmdeploy/serve/anthropic/endpoints/__init__.py](lmdeploy/serve/anthropic/endpoints/__init__.py)
- [lmdeploy/serve/anthropic/endpoints/messages_count_tokens.py](lmdeploy/serve/anthropic/endpoints/messages_count_tokens.py)
- [lmdeploy/serve/anthropic/streaming.py](lmdeploy/serve/anthropic/streaming.py)
- [lmdeploy/serve/openai/api_client.py](lmdeploy/serve/openai/api_client.py)
- [lmdeploy/serve/openai/api_server.py](lmdeploy/serve/openai/api_server.py)
- [lmdeploy/serve/openai/protocol.py](lmdeploy/serve/openai/protocol.py)
- [lmdeploy/serve/openai/serving_chat_completion.py](lmdeploy/serve/openai/serving_chat_completion.py)
- [lmdeploy/serve/openai/serving_completion.py](lmdeploy/serve/openai/serving_completion.py)
- [lmdeploy/serve/openai/serving_generate.py](lmdeploy/serve/openai/serving_generate.py)
- [lmdeploy/serve/parsers/_openai_harmony.py](lmdeploy/serve/parsers/_openai_harmony.py)
- [lmdeploy/serve/parsers/response_parser.py](lmdeploy/serve/parsers/response_parser.py)
- [lmdeploy/serve/parsers/tool_parser/glm47_tool_parser.py](lmdeploy/serve/parsers/tool_parser/glm47_tool_parser.py)
- [lmdeploy/serve/parsers/tool_parser/llama3_tool_parser.py](lmdeploy/serve/parsers/tool_parser/llama3_tool_parser.py)
- [lmdeploy/serve/parsers/tool_parser/qwen3coder_tool_parser.py](lmdeploy/serve/parsers/tool_parser/qwen3coder_tool_parser.py)
- [lmdeploy/serve/parsers/tool_parser/tool_parser.py](lmdeploy/serve/parsers/tool_parser/tool_parser.py)
- [lmdeploy/serve/parsers/tool_parser/xml_tool_parser.py](lmdeploy/serve/parsers/tool_parser/xml_tool_parser.py)
- [lmdeploy/serve/proxy/proxy.py](lmdeploy/serve/proxy/proxy.py)
- [lmdeploy/turbomind/turbomind.py](lmdeploy/turbomind/turbomind.py)
- [src/turbomind/python/bind.cpp](src/turbomind/python/bind.cpp)
- [tests/test_lmdeploy/serve/openai/chat_completions/test_delta_tool_call_id.py](tests/test_lmdeploy/serve/openai/chat_completions/test_delta_tool_call_id.py)
- [tests/test_lmdeploy/serve/parsers/test_deepseek_v3_parser.py](tests/test_lmdeploy/serve/parsers/test_deepseek_v3_parser.py)
- [tests/test_lmdeploy/serve/parsers/test_glm47_parser.py](tests/test_lmdeploy/serve/parsers/test_glm47_parser.py)
- [tests/test_lmdeploy/serve/parsers/test_gpt_oss_parser.py](tests/test_lmdeploy/serve/parsers/test_gpt_oss_parser.py)
- [tests/test_lmdeploy/serve/parsers/test_interns1_parser.py](tests/test_lmdeploy/serve/parsers/test_interns1_parser.py)
- [tests/test_lmdeploy/serve/parsers/test_llama3_parser.py](tests/test_lmdeploy/serve/parsers/test_llama3_parser.py)
- [tests/test_lmdeploy/serve/parsers/test_qwen3_5_parser.py](tests/test_lmdeploy/serve/parsers/test_qwen3_5_parser.py)
- [tests/test_lmdeploy/serve/parsers/test_qwen3_parser.py](tests/test_lmdeploy/serve/parsers/test_qwen3_parser.py)

</details>



## Purpose and Scope

This document describes LMDeploy's FastAPI-based HTTP server that provides an OpenAI-compatible REST API for language model inference. The server exposes endpoints that match OpenAI's API specification, enabling drop-in replacement for OpenAI clients. This includes `/v1/chat/completions`, `/v1/completions`, `/v1/models`, and utility endpoints for health checks, tokenization, and reasoning extraction.

The server acts as a thin HTTP layer over `AsyncEngine`, which handles request orchestration and dispatching to inference backends (TurboMind or PyTorch).

**Sources:** [lmdeploy/serve/openai/api_server.py:1-50](), [lmdeploy/serve/openai/api_server.py:103-113]()

## Architecture Overview

The central coordination point is the `VariableInterface` class, which maintains global state including the `AsyncEngine` instance, tool parsers, and reasoning parsers.

### Component Interaction

```mermaid
graph TB
    subgraph "FastAPI Application [lmdeploy/serve/openai/api_server.py]"
        router["router = APIRouter()"]
        auth["AuthenticationMiddleware"]
        sleeping["EngineSleepingMiddleware"]
    end
    
    subgraph "Endpoint Handlers"
        chat_completions["@router.post('/v1/chat/completions')<br/>chat_completions_v1()"]
        completions["@router.post('/v1/completions')<br/>completions_v1()"]
        models["@router.get('/v1/models')<br/>available_models()"]
        encode["@router.post('/v1/encode')<br/>encode_v1()"]
        anthropic["create_anthropic_router()"]
    end
    
    subgraph "Global State Singleton"
        VariableInterface["class VariableInterface"]
        async_engine["async_engine: AsyncEngine"]
        response_parser_cls["response_parser_cls: type[ResponseParser]"]
    end
    
    subgraph "Request Orchestration [lmdeploy/serve/core.py]"
        AsyncEngine["class AsyncEngine"]
        generate["generate() method"]
    end
    
    subgraph "Backend Engines"
        TurboMind["class TurboMind [lmdeploy/turbomind/turbomind.py]"]
        PytorchEngine["Pytorch Engine"]
    end
    
    router --> chat_completions
    router --> completions
    router --> anthropic
    chat_completions --> VariableInterface
    VariableInterface --> async_engine
    async_engine --> AsyncEngine
    AsyncEngine --> generate
    generate --> TurboMind
    generate --> PytorchEngine
    
    auth --> router
    sleeping --> router
```

**Sources:** [lmdeploy/serve/openai/api_server.py:103-113](), [lmdeploy/serve/openai/api_server.py:158-159](), [lmdeploy/serve/utils/server_utils.py:1-92](), [lmdeploy/serve/openai/api_server.py:49-49]()

### Request Flow Sequence

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as api_server.py
    participant Parser as ResponseParser
    participant Engine as AsyncEngine
    participant Backend as TurboMind/PyTorch
    
    Client->>FastAPI: POST /v1/chat/completions
    FastAPI->>FastAPI: check_request()
    FastAPI->>FastAPI: normalize_chat_request()
    FastAPI->>Engine: generate(messages, gen_config)
    
    loop Inference
        Engine->>Backend: step()
        Backend-->>Engine: EngineOutput
        alt is streaming
            Engine-->>FastAPI: yield res
            FastAPI->>Parser: stream_chunk(delta_text)
            FastAPI-->>Client: data: {ChatCompletionStreamResponse}
        end
    end
    
    alt not streaming
        Engine-->>FastAPI: final EngineOutput
        FastAPI->>Parser: parse_complete(full_text)
        FastAPI-->>Client: JSON {ChatCompletionResponse}
    end
```

**Sources:** [lmdeploy/serve/openai/api_server.py:381-674](), [lmdeploy/serve/openai/api_server.py:194-210](), [lmdeploy/serve/parsers/response_parser.py:92-128]()

## Server Initialization

The API server is typically launched via the CLI command `lmdeploy serve api_server`. This command parses arguments into engine configurations and starts the Uvicorn server.

### Configuration and Launch
The `VariableInterface` maintains the singleton engine and parser configurations used across all routes.

| Class/Function | File | Role |
|---|---|---|
| `VariableInterface` | [lmdeploy/serve/openai/api_server.py:103-113]() | Holds the singleton `async_engine` and parser configurations. |
| `ChatCompletionRequest` | [lmdeploy/serve/openai/protocol.py:142-220]() | Pydantic model for validating OpenAI chat requests. |
| `GenerationConfig` | [lmdeploy/messages.py:36-153]() | Internal config mapped from API request parameters. |
| `ResponseParser` | [lmdeploy/serve/parsers/response_parser.py:131-163]() | Abstract base for parsing model outputs into structured content. |

**Sources:** [lmdeploy/serve/openai/api_server.py:103-113](), [lmdeploy/serve/openai/protocol.py:142-220](), [lmdeploy/messages.py:36-153]()

## Core Endpoints

### 1. Chat Completions (`/v1/chat/completions`)
The primary endpoint for conversational AI. It supports both synchronous and streaming responses.

*   **Request Validation:** Uses `check_request` to ensure parameters like `model` exist in the available model list [lmdeploy/serve/openai/api_server.py:194-197](). It delegates specific validation to `serving_chat_completion.check_request` [lmdeploy/serve/openai/api_server.py:200-202]().
*   **Session Management:** Sessions are created or retrieved via `VariableInterface.create_session()` which manages the mapping between user session IDs and internal engine session IDs [lmdeploy/serve/openai/api_server.py:115-128]().
*   **Normalization:** `normalize_chat_request` handles mapping deprecated fields like `max_tokens` to `max_completion_tokens` and converting tool call arguments from JSON strings to dicts for rendering [lmdeploy/serve/parsers/response_parser.py:92-128]().

### 2. Models (`/v1/models`)
Returns a list of available models. If LoRA adapters are loaded, they are included in the list.
*   **Implementation:** `available_models()` calls `get_model_list()` which queries the engine's `model_name` and the `adapters` attribute from the backend config [lmdeploy/serve/openai/api_server.py:162-180]().

### 3. Utility Endpoints
*   **`/v1/encode`**: Returns token IDs and sequence length for a given input string or list of strings [lmdeploy/serve/openai/api_server.py:832-851]().
*   **`/v1/embeddings`**: Provides vector embeddings for input text [lmdeploy/serve/openai/api_server.py:788-812]().

### 4. Anthropic Compatibility (`/v1/messages`)
LMDeploy includes a router to support Anthropic-style message requests. This is registered via `create_anthropic_router` [lmdeploy/serve/openai/api_server.py:49-49]().
*   **Adapter Logic:** Converts `MessagesRequest` to OpenAI-compatible `ChatCompletionRequest` and maps finish reasons [lmdeploy/serve/anthropic/endpoints/messages.py:68-78]().
*   **Streaming:** Uses `stream_messages_response` to yield SSE events in Anthropic format [lmdeploy/serve/anthropic/endpoints/messages.py:102-110]().

**Sources:** [lmdeploy/serve/openai/api_server.py:162-180](), [lmdeploy/serve/openai/api_server.py:115-128](), [lmdeploy/serve/parsers/response_parser.py:92-128](), [lmdeploy/serve/anthropic/endpoints/messages.py:39-110]()

## Unified Response Parsing

LMDeploy uses a sophisticated parsing system to handle streaming reasoning content and tool calls simultaneously.

### Reasoning and Tool Parsers
The `ResponseParser` coordinates between reasoning and tool calling logic.
*   **Reasoning Parsing:** Identifies thinking blocks (e.g., `<thought>`). If `starts_in_reasoning_mode` is set in the `ProtocolProfile`, the parser treats initial output as reasoning until a close tag is found [lmdeploy/serve/parsers/response_parser.py:169-189]().
*   **Tool Parsing:** Models use specialized parsers to extract structured tool calls from XML or JSON-like payloads.
    *   `Qwen3CoderToolParser`: Extracts function names and parameters from `<function=...>` and `<parameter=...>` tags [lmdeploy/serve/parsers/tool_parser/qwen3coder_tool_parser.py:17-43]().
    *   `ToolParser`: Provides base logic for incremental JSON decoding of tool arguments using `partial_json_parser` [lmdeploy/serve/parsers/tool_parser/tool_parser.py:116-164]().

### Harmony Integration
For specialized models like GPT-OSS, the `GptOssResponseParser` integrates with the `openai-harmony` library to perform token-based event parsing for analysis, commentary, and final output channels [lmdeploy/serve/parsers/_openai_harmony.py:42-71](). It also injects `response_format` schemas into the system prompt to maintain compatibility with Harmony-native modes [lmdeploy/serve/parsers/_openai_harmony.py:73-132]().

**Sources:** [lmdeploy/serve/parsers/response_parser.py:131-163](), [lmdeploy/serve/parsers/tool_parser/qwen3coder_tool_parser.py:17-43](), [lmdeploy/serve/parsers/_openai_harmony.py:42-71](), [lmdeploy/serve/parsers/tool_parser/tool_parser.py:116-164]()

## Protocol and Validation

The server uses Pydantic models in `protocol.py` to ensure OpenAI compatibility.

| Model | Description |
|---|---|
| `UsageInfo` | Contains `prompt_tokens`, `total_tokens`, and `completion_tokens` [lmdeploy/serve/openai/protocol.py:59-65](). |
| `Tool` | Wraps a `Function` description for tool calling [lmdeploy/serve/openai/protocol.py:84-88](). |
| `ResponseFormat` | Supports `text`, `json_object`, `json_schema`, and LMDeploy-extended `regex_schema` [lmdeploy/serve/openai/protocol.py:130-135](). |
| `ChatCompletionRequest` | Extends OpenAI fields with `session_id`, `repetition_penalty`, and `ignore_eos` [lmdeploy/serve/openai/protocol.py:142-220](). |

### Logits Bias and Logprobs
*   **Logits Bias:** Supported in the request protocol via `logit_bias` [lmdeploy/serve/openai/protocol.py:156]().
*   **Logprobs:** If `logprobs=True`, the server calculates token-level probabilities and can return the top-N candidates per position [lmdeploy/serve/openai/api_server.py:235-268](). The `_create_chat_completion_logprobs` helper maps tokenizer output to the `ChoiceLogprobs` protocol [lmdeploy/serve/openai/api_server.py:206-210]().

**Sources:** [lmdeploy/serve/openai/protocol.py:1-220](), [lmdeploy/serve/openai/api_server.py:235-268](), [lmdeploy/serve/openai/api_server.py:206-210]()

---

# Page: Proxy Server and Multi-Model Serving

# Proxy Server and Multi-Model Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/benchmark_chat_completion.py](benchmark/benchmark_chat_completion.py)
- [lmdeploy/cli/chat.py](lmdeploy/cli/chat.py)
- [lmdeploy/cli/cli.py](lmdeploy/cli/cli.py)
- [lmdeploy/cli/entrypoint.py](lmdeploy/cli/entrypoint.py)
- [lmdeploy/cli/serve.py](lmdeploy/cli/serve.py)
- [lmdeploy/cli/utils.py](lmdeploy/cli/utils.py)
- [lmdeploy/messages.py](lmdeploy/messages.py)
- [lmdeploy/metrics/loggers.py](lmdeploy/metrics/loggers.py)
- [lmdeploy/metrics/metrics_processor.py](lmdeploy/metrics/metrics_processor.py)
- [lmdeploy/metrics/stats.py](lmdeploy/metrics/stats.py)
- [lmdeploy/pytorch/config.py](lmdeploy/pytorch/config.py)
- [lmdeploy/pytorch/engine/config_builder.py](lmdeploy/pytorch/engine/config_builder.py)
- [lmdeploy/serve/anthropic/adapter.py](lmdeploy/serve/anthropic/adapter.py)
- [lmdeploy/serve/anthropic/endpoints/messages.py](lmdeploy/serve/anthropic/endpoints/messages.py)
- [lmdeploy/serve/anthropic/protocol.py](lmdeploy/serve/anthropic/protocol.py)
- [lmdeploy/serve/openai/api_client.py](lmdeploy/serve/openai/api_client.py)
- [lmdeploy/serve/openai/api_server.py](lmdeploy/serve/openai/api_server.py)
- [lmdeploy/serve/openai/protocol.py](lmdeploy/serve/openai/protocol.py)
- [lmdeploy/serve/proxy/proxy.py](lmdeploy/serve/proxy/proxy.py)
- [lmdeploy/turbomind/turbomind.py](lmdeploy/turbomind/turbomind.py)
- [src/turbomind/python/bind.cpp](src/turbomind/python/bind.cpp)
- [tests/test_lmdeploy/serve/anthropic/test_adapter_conversion.py](tests/test_lmdeploy/serve/anthropic/test_adapter_conversion.py)
- [tests/test_lmdeploy/serve/anthropic/test_endpoints.py](tests/test_lmdeploy/serve/anthropic/test_endpoints.py)
- [tests/test_lmdeploy/serve/openai/chat_completions/test_arguments_validation.py](tests/test_lmdeploy/serve/openai/chat_completions/test_arguments_validation.py)
- [tests/test_lmdeploy/test_metrics_loggers.py](tests/test_lmdeploy/test_metrics_loggers.py)

</details>



This document describes LMDeploy's proxy server (`proxy_server`) for request distribution, multi-model deployment across machines, and disaggregated LLM serving. The proxy server acts as a centralized router that dispatches requests to API server nodes based on configurable routing strategies. For information about the single-node API server, see page 4.2. For distributed execution and parallelism within a single model instance, see page 5.2.

## Overview

LMDeploy's proxy server enables distributed serving through a centralized routing architecture:
- **Multi-model serving** across multiple machines and nodes.
- **Load balancing** with pluggable routing strategies.
- **Disaggregated serving** with separate Prefill and Decode nodes.
- **Health monitoring** with automatic node removal.
- **P2P KV cache migration** using RDMA or NVLINK.

The core component is the `NodeManager` class [lmdeploy/serve/proxy/proxy.py:71-120](), which manages registered API server nodes and routes incoming requests based on the configured serving and routing strategies.

Sources: [lmdeploy/serve/proxy/proxy.py:1-120](), [lmdeploy/serve/proxy/proxy.py:229-232]()

## Architecture Components

### Proxy Server Architecture

The proxy server is implemented by the `NodeManager` class, which provides centralized request routing and node management.

**Core Classes:**

| Class | Location | Purpose |
|-------|----------|---------|
| `NodeManager` | [lmdeploy/serve/proxy/proxy.py:71-120]() | Manages node registry, routing, and health checks. |
| `Status` | [lmdeploy/serve/proxy/proxy.py:46-53]() | Tracks node role, models, unfinished requests, and latency. |
| `Node` | [lmdeploy/serve/proxy/proxy.py:55-58]() | Represents a registered node with URL and status. |
| `PDConnectionPool` | [lmdeploy/pytorch/disagg/conn/proxy_conn.py:26]() | Manages P2P connections for KV cache migration. |

**NodeManager Key Attributes:**
- `nodes` (Dict[str, Status]): Registry of all nodes indexed by URL [lmdeploy/serve/proxy/proxy.py:94]().
- `serving_strategy` (ServingStrategy): Either Hybrid or DistServe [lmdeploy/serve/proxy/proxy.py:95]().
- `routing_strategy` (RoutingStrategy): Algorithm for selecting target nodes [lmdeploy/serve/proxy/proxy.py:96]().
- `pd_connection_pool` (PDConnectionPool): Connection pool for disaggregated serving [lmdeploy/serve/proxy/proxy.py:119]().
- `migration_protocol` (MigrationProtocol): RDMA or NVLINK for KV cache transfer [lmdeploy/serve/proxy/proxy.py:117]().
- `rdma_config` (DistServeRDMAConfig): RDMA configuration parameters [lmdeploy/serve/proxy/proxy.py:118]().

Sources: [lmdeploy/serve/proxy/proxy.py:71-120](), [lmdeploy/pytorch/disagg/config.py:24](), [lmdeploy/pytorch/disagg/conn/proxy_conn.py:26]()

### Proxy Server Request Flow

**Request Routing Architecture**

```mermaid
graph TB
    Client["Client Request"]
    Proxy["Proxy Server<br/>NodeManager"]
    Router["Routing Strategy<br/>select_node()"]
    
    subgraph "Node Registry"
        Hybrid["Hybrid Nodes<br/>hybrid_nodes"]
        Prefill["Prefill Nodes<br/>prefill_nodes"]
        Decode["Decode Nodes<br/>decode_nodes"]
    end
    
    subgraph "Selected Node"
        API["API Server<br/>AsyncEngine"]
        Status["Node Status<br/>unfinished++"]
    end
    
    PDPool["PDConnectionPool<br/>P2P Connections"]
    Response["Response to Client"]
    
    Client --> Proxy
    Proxy --> Router
    
    Router --> Hybrid
    Router --> Prefill
    Router --> Decode
    
    Hybrid --> API
    Prefill --> API
    Decode --> API
    
    API --> Status
    API --> PDPool
    PDPool --> Decode
    
    API --> Response
    Response --> Client
    
    Status -.update.-> Router
```

**Request Processing Steps:**
1. Client sends request to proxy server.
2. `NodeManager.select_node()` [lmdeploy/serve/proxy/proxy.py:230-299]() chooses target node based on routing strategy.
3. For Hybrid strategy: selects from `hybrid_nodes` [lmdeploy/serve/proxy/proxy.py:127-128]().
4. For DistServe strategy: routes Prefill to `prefill_nodes` [lmdeploy/serve/proxy/proxy.py:131-132](), Decode to `decode_nodes` [lmdeploy/serve/proxy/proxy.py:135-136]().
5. Proxy forwards request to selected API server node.
6. Node processes request and updates status (e.g., `unfinished` count) [lmdeploy/serve/proxy/proxy.py:406]().
7. For disaggregated serving: KV cache migrated via `PDConnectionPool` [lmdeploy/serve/proxy/proxy.py:119]().
8. Response returned to client.

Sources: [lmdeploy/serve/proxy/proxy.py:230-299](), [lmdeploy/serve/proxy/proxy.py:122-136](), [lmdeploy/serve/proxy/proxy.py:406]()

### API Server Nodes

API server nodes are standard LMDeploy API servers that register themselves with the proxy server.

**Node Registration Process:**

Each API server can register itself to a proxy by setting the `--proxy-url` parameter [lmdeploy/cli/serve.py:65]():

1. API server starts with `--proxy-url` argument pointing to proxy.
2. Proxy's `NodeManager.add()` adds node to registry [lmdeploy/serve/proxy/proxy.py:152-179]().
3. Proxy queries node's `/v1/models` endpoint for available models using `APIClient` [lmdeploy/serve/openai/api_client.py:48-66]().

**Node Roles:**

| Role | Purpose | Configuration |
|------|---------|---------------|
| **Hybrid** | Full inference (prefill + decode) | Default role [lmdeploy/pytorch/disagg/config.py:24](). |
| **Prefill** | Prefill phase only | Set `EngineRole.Prefill` [lmdeploy/pytorch/disagg/config.py:24](). |
| **Decode** | Decode phase only | Set `EngineRole.Decode` [lmdeploy/pytorch/disagg/config.py:24](). |

Sources: [lmdeploy/serve/proxy/proxy.py:152-179](), [lmdeploy/pytorch/disagg/config.py:24](), [lmdeploy/cli/serve.py:65](), [lmdeploy/serve/openai/api_client.py:48-66]()

## Serving Strategies

### Hybrid Serving

In Hybrid serving, each node runs a complete inference engine that handles both prefill and decode phases.

**Node Properties:**
- All nodes have `role=EngineRole.Hybrid` [lmdeploy/pytorch/disagg/config.py:24]().
- Each node processes complete requests independently.
- Load balancing based on routing strategy.

**Implementation:**
- Proxy selects from `hybrid_nodes` property [lmdeploy/serve/proxy/proxy.py:127-128]().
- Request sent to single selected node.
- No inter-node communication required for KV cache.

Sources: [lmdeploy/serve/proxy/proxy.py:127-128](), [lmdeploy/pytorch/disagg/config.py:24]()

### Disaggregated Prefill-Decode Serving

DistServe strategy separates prefill and decode phases onto specialized nodes for better resource utilization.

**Disaggregated Data Flow**

```mermaid
graph TB
    Client["Client"]
    Proxy["Proxy Server<br/>serving_strategy=DistServe"]
    
    subgraph "Prefill Cluster"
        P1["Prefill Node 1<br/>role=Prefill"]
        P2["Prefill Node 2<br/>role=Prefill"]
    end
    
    subgraph "Decode Cluster"
        D1["Decode Node 1<br/>role=Decode"]
        D2["Decode Node 2<br/>role=Decode"]
    end
    
    PDPool["PDConnectionPool<br/>establish_connection()"]
    MigReq["MigrationRequest<br/>cache_block_ids<br/>token_ids"]
    
    Client --> Proxy
    Proxy --> P1
    Proxy --> P2
    
    P1 --> PDPool
    P2 --> PDPool
    
    PDPool --> MigReq
    MigReq --> D1
    MigReq --> D2
    
    D1 --> Client
    D2 --> Client
```

**Disaggregated Inference Workflow:**

1. **Prefill Phase:**
   - Client request routed to Prefill node [lmdeploy/serve/proxy/proxy.py:131-132]().
   - Prefill node processes input, generates KV cache and initial tokens.

2. **P2P Connection Establishment:**
   - Proxy calls `pd_connection_pool.establish_connection()` [lmdeploy/serve/proxy/proxy.py:345-353]().
   - Creates direct P2P connection between Prefill and Decode nodes.
   - Uses RDMA or NVLINK for zero-copy KV cache transfer [lmdeploy/serve/proxy/proxy.py:117-118]().

3. **Decode Phase:**
   - Request routed to Decode node [lmdeploy/serve/proxy/proxy.py:135-136]().
   - Decode node fetches KV cache blocks via P2P connection using `MigrationRequest` [lmdeploy/pytorch/disagg/conn/protocol.py:11]().
   - Continues generation from cached state without re-computation.

Sources: [lmdeploy/serve/proxy/proxy.py:300-395](), [lmdeploy/pytorch/disagg/conn/protocol.py:11](), [lmdeploy/serve/proxy/proxy.py:131-136]()

## Routing Strategies

The proxy supports routing strategies defined in `RoutingStrategy` [lmdeploy/serve/proxy/utils.py:36]().

### Strategy Comparison

| Strategy | Selection Method | Best For |
|----------|-----------------|----------|
| **random** | Weighted random by speed/load | Simple load balancing. |
| **min_expected_latency** | Estimate based on queue + processing time | Predictive load balancing. |
| **min_observed_latency** | Recent request completion times | Adaptive load balancing. |

### random Strategy

Selects nodes with weighted probability based on node speed or inverse load.

**Implementation:**
- Weights are calculated based on inverse unfinished requests [lmdeploy/serve/proxy/proxy.py:260-270]().
- `random.choices` is used to pick the node.

Sources: [lmdeploy/serve/proxy/proxy.py:260-270](), [lmdeploy/serve/proxy/utils.py:36]()

### min_expected_latency Strategy

Calculates expected latency by considering both the current queue depth and average processing time.

**Calculation Formula:**
`expected_latency = (unfinished_requests * avg_latency) + estimated_request_time`

**Implementation Details:**
- Maintains `node.latency` deque of recent request completion times [lmdeploy/serve/proxy/proxy.py:51]().
- Averages last `LATENCY_DEQUE_LEN` (default: 15) requests [lmdeploy/serve/proxy/utils.py:36]().
- Estimates new request time based on input token count [lmdeploy/serve/proxy/proxy.py:271-285]().
- Selects the node with minimum calculated expected latency.

Sources: [lmdeploy/serve/proxy/proxy.py:271-285](), [lmdeploy/serve/proxy/utils.py:36]()

### min_observed_latency Strategy

Selects node with lowest recent average latency, ignoring current queue.

**Implementation:**
- Averages recent latencies for all available nodes [lmdeploy/serve/proxy/proxy.py:286-299]().
- Uses `np.argmin` to select the node with the lowest average [lmdeploy/serve/proxy/proxy.py:298]().

Sources: [lmdeploy/serve/proxy/proxy.py:286-299](), [lmdeploy/serve/proxy/utils.py:36]()

## Node Management

### Node Lifecycle

**State Management for Serving Nodes**

```mermaid
stateDiagram-v2
    [*] --> Unregistered
    Unregistered --> Registered: NodeManager.add(url)
    Registered --> Active: heart_beat_thread OK
    Active --> Stale: CONTROLLER_HEART_BEAT_EXPIRATION
    Stale --> Removed: remove_stale_nodes_by_expiration()
    Removed --> [*]
    
    Active --> Active: update_config_file()
    Active --> Removed: NodeManager.remove(url)
    
    note right of Active
        Status.unfinished++
        Status.latency.append()
    end note
```

### Node Registration

**Adding a Node:**
- Proxy calls `add(node_url, status)` [lmdeploy/serve/proxy/proxy.py:152]().
- Queries node's available models via `APIClient` [lmdeploy/serve/openai/api_client.py:48-66]().
- Updates local configuration file `proxy_config.json` [lmdeploy/serve/proxy/proxy.py:178]().

**Configuration Persistence:**
- Nodes saved to `proxy_config.json` [lmdeploy/serve/proxy/proxy.py:100]().
- Config loaded on proxy restart [lmdeploy/serve/proxy/proxy.py:103-111]().

Sources: [lmdeploy/serve/proxy/proxy.py:152-179](), [lmdeploy/serve/proxy/proxy.py:100-111]()

### Health Monitoring

**Heart Beat System:**
- Background thread `heart_beat_thread` runs periodically [lmdeploy/serve/proxy/proxy.py:112-113]().
- Calls `remove_stale_nodes_by_expiration()` [lmdeploy/serve/proxy/proxy.py:68]().
- Expiration time controlled by `LMDEPLOY_CONTROLLER_HEART_BEAT_EXPIRATION` [lmdeploy/serve/proxy/proxy.py:61]().

**Stale Node Removal:**
- Nodes that fail health checks or exceed expiration are marked stale.
- `remove_stale_nodes_by_expiration()` iterates through nodes and removes those that haven't updated [lmdeploy/serve/proxy/proxy.py:196-228]().
- P2P connections are deregistered during removal [lmdeploy/serve/proxy/proxy.py:176]().

Sources: [lmdeploy/serve/proxy/proxy.py:61-70](), [lmdeploy/serve/proxy/proxy.py:196-228]()

### Status Tracking

**Node Status Updates:**
Each node maintains status information updated during request processing:
- `unfinished`: Current pending requests [lmdeploy/serve/proxy/proxy.py:50]().
- `latency`: Deque of recent request completion times [lmdeploy/serve/proxy/proxy.py:51]().

**Latency Tracking:**
- Request start time recorded [lmdeploy/serve/proxy/proxy.py:404]().
- On completion: `latency.append(end_time - start_time)` [lmdeploy/serve/proxy/proxy.py:547-552]().
- Deque limited to last `LATENCY_DEQUE_LEN` (15) [lmdeploy/serve/proxy/utils.py:36]().

Sources: [lmdeploy/serve/proxy/proxy.py:46-53](), [lmdeploy/serve/proxy/proxy.py:547-552](), [lmdeploy/serve/proxy/utils.py:36]()

## Metrics and Monitoring

LMDeploy integrates a `metrics_processor` to handle serving metrics.

**Scheduler Statistics:**
The `SchedulerStats` class tracks the state of requests across the API server and Engine core [lmdeploy/metrics/stats.py:13-42]().

| Metric | Description |
|--------|-------------|
| `num_total_reqs` | Total requests received since start [lmdeploy/metrics/stats.py:45](). |
| `num_succeeded_reqs` | Successfully completed requests [lmdeploy/metrics/stats.py:46](). |
| `num_api_routed_reqs` | Requests successfully routed to request handles [lmdeploy/metrics/stats.py:50](). |
| `num_running_reqs` | Requests currently executing in engine [lmdeploy/metrics/stats.py:53](). |
| `gpu_cache_usage` | Fraction of GPU KV blocks utilized [lmdeploy/metrics/stats.py:55](). |

**Metrics Processing:**
- `metrics_processor` (singleton) consumes data from a queue [lmdeploy/serve/openai/api_server.py:39]().
- Updates statistics based on `ScheduleMetrics` from the engine [lmdeploy/turbomind/turbomind.py:20]().
- Records iteration and finish stats via configured loggers.

Sources: [lmdeploy/metrics/stats.py:13-57](), [lmdeploy/serve/openai/api_server.py:39](), [lmdeploy/turbomind/turbomind.py:20]()

## P2P Connection for Disaggregation

### PDConnectionPool

The `PDConnectionPool` manages peer-to-peer connections between Prefill and Decode nodes.

**Connection Workflow:**
1. Proxy calls `establish_connection()` [lmdeploy/serve/proxy/proxy.py:345-353]().
2. Sends `DistServeInitRequest` to nodes [lmdeploy/serve/openai/api_server.py:46]().
3. Sends `DistServeConnectionRequest` to nodes [lmdeploy/serve/openai/api_server.py:44]().
4. Nodes establish RDMA/NVLINK connection.

**Deregistration:**
- Called when node is removed: `dereg_instance(node_url)` [lmdeploy/serve/proxy/proxy.py:176]().
- Sends `DistServeDropConnectionRequest` to clean up resources [lmdeploy/serve/openai/api_server.py:45]().

Sources: [lmdeploy/serve/proxy/proxy.py:345-395](), [lmdeploy/serve/openai/api_server.py:42-48](), [lmdeploy/pytorch/disagg/conn/proxy_conn.py:26]()

### MigrationRequest Protocol

The `MigrationRequest` dataclass communicates KV cache location from Prefill to Decode nodes [lmdeploy/serve/openai/api_server.py:47]().

**Key Fields:**
- `cache_block_ids`: Block IDs in Prefill node's cache.
- `token_ids`: Generated token sequence.
- `prefill_url`: Source node URL for P2P transfer.

**End-to-End Flow:**
1. Prefill node completes prefill and returns `cache_block_ids`.
2. Proxy constructs `MigrationRequest` with these IDs [lmdeploy/serve/proxy/proxy.py:363-372]().
3. Proxy forwards `MigrationRequest` to the selected Decode node [lmdeploy/serve/proxy/proxy.py:384-391]().
4. Decode node fetches KV cache blocks via established P2P connection.

Sources: [lmdeploy/serve/openai/api_server.py:47](), [lmdeploy/serve/proxy/proxy.py:363-391]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmdeploy/pytorch/engine/executor/__init__.py](lmdeploy/pytorch/engine/executor/__init__.py)
- [lmdeploy/pytorch/engine/executor/base.py](lmdeploy/pytorch/engine/executor/base.py)
- [lmdeploy/pytorch/engine/executor/base_worker.py](lmdeploy/pytorch/engine/executor/base_worker.py)
- [lmdeploy/pytorch/engine/executor/mp_executor.py](lmdeploy/pytorch/engine/executor/mp_executor.py)
- [lmdeploy/pytorch/engine/executor/ray_executor.py](lmdeploy/pytorch/engine/executor/ray_executor.py)
- [lmdeploy/pytorch/engine/executor/uni_executor.py](lmdeploy/pytorch/engine/executor/uni_executor.py)
- [lmdeploy/pytorch/envs.py](lmdeploy/pytorch/envs.py)
- [lmdeploy/serve/processors/multimodal.py](lmdeploy/serve/processors/multimodal.py)
- [lmdeploy/utils.py](lmdeploy/utils.py)
- [lmdeploy/vl/engine.py](lmdeploy/vl/engine.py)
- [lmdeploy/vl/model/base.py](lmdeploy/vl/model/base.py)
- [tests/test_lmdeploy/test_content_merge.py](tests/test_lmdeploy/test_content_merge.py)
- [tests/test_lmdeploy/test_utils.py](tests/test_lmdeploy/test_utils.py)

</details>



This document covers LMDeploy's advanced capabilities that extend beyond basic single-device inference. For basic model loading and inference, see [Overview](#1). For serving and API details, see [Serving and APIs](#4).

The advanced features documented here include:
- **Vision-Language Model Support** ([Vision-Language Model Support](#5.1)): Processing multimodal inputs with image encoders and specialized preprocessors.
- **Distributed Execution and Parallelism** ([Distributed Execution and Parallelism](#5.2)): Scaling inference across multiple devices and nodes using Ray or multi-processing backends.

---

## Vision-Language Model Processing Architecture

LMDeploy supports vision-language models (VLMs) through a modular pipeline that separates vision processing from language model inference. The system uses the `ImageEncoder` class to orchestrate vision model operations and integrate them with both TurboMind and PyTorch engines.

### ImageEncoder Orchestration

The `ImageEncoder` class ([lmdeploy/vl/engine.py:73-83]()) serves as the entry point for VLM processing. It loads the appropriate vision model based on the model architecture via `load_vl_model` ([lmdeploy/vl/engine.py:84-87]()) and coordinates preprocessing and feature extraction. It also handles feature data type management by resolving `mm_feature_dtype` from the HuggingFace configuration and backend settings ([lmdeploy/vl/engine.py:44-60]()).

**ImageEncoder Workflow**

```mermaid
graph TB
    subgraph "ImageEncoder_Lifecycle"
        Init["ImageEncoder.__init__()<br/>lmdeploy/vl/engine.py:76"]
        LoadVL["load_vl_model()<br/>lmdeploy/vl/model/builder.py:12"]
        VisionModel["VisionModel_instance<br/>lmdeploy/vl/model/base.py:24"]
    end
    
    subgraph "Processing_Pipeline"
        Preprocess["preprocess()<br/>lmdeploy/vl/engine.py:109"]
        AsyncInfer["async_infer()<br/>lmdeploy/vl/engine.py:124"]
        WrapPT["wrap_for_pytorch()<br/>lmdeploy/vl/engine.py:137"]
        WrapTM["wrap_for_turbomind()<br/>lmdeploy/vl/engine.py:180"]
    end
    
    subgraph "Backend_Integration"
        PTEngine["PytorchEngineConfig<br/>lmdeploy/messages.py:10"]
        TMEngine["TurbomindEngineConfig<br/>lmdeploy/messages.py:10"]
    end
    
    Init --> LoadVL
    LoadVL --> VisionModel
    VisionModel --> Preprocess
    Preprocess --> AsyncInfer
    AsyncInfer --> WrapPT
    AsyncInfer --> WrapTM
    WrapPT --> PTEngine
    WrapTM --> TMEngine
```

Sources: [lmdeploy/vl/engine.py:15-188](), [lmdeploy/messages.py:10](), [lmdeploy/vl/model/base.py:24-71]()

### Multimodal Preprocessing

The `MultimodalProcessor` ([lmdeploy/serve/processors/multimodal.py:20]()) handles the normalization of message content. It includes logic to merge multiple text blocks using newline separators to match industry standards ([lmdeploy/serve/processors/multimodal.py:43-91]()) and provides parsing for various media types including images, videos, audios, and time-series data ([lmdeploy/serve/processors/multimodal.py:94-159]()).

**Supported Modalities**
- **Images**: Handled via `ImageMediaIO` and `PIL.Image` ([lmdeploy/serve/processors/multimodal.py:137-146]()).
- **Videos**: Handled via `VideoMediaIO` with frame sampling and metadata extraction ([lmdeploy/serve/processors/multimodal.py:147-151]()).
- **Audios**: Handled via `AudioMediaIO` ([lmdeploy/serve/processors/multimodal.py:152-154]()).
- **Time Series**: Handled via `TimeSeriesMediaIO` ([lmdeploy/serve/processors/multimodal.py:155-157]()).

Sources: [lmdeploy/serve/processors/multimodal.py:20-161](), [lmdeploy/vl/constants.py:13-45]()

### VisionModel Implementations

The `VisionModel` abstract base class ([lmdeploy/vl/model/base.py:24]()) defines the interface for visual feature extraction. It provides utilities for casting floating MM feature tensors to the target model dtype ([lmdeploy/vl/model/base.py:78-92]()) and collecting multimodal items from messages ([lmdeploy/vl/model/base.py:133-151]()).

For details, see [Vision-Language Model Support](#5.1).

---

## Distributed Execution Architecture

LMDeploy's distributed execution system enables inference across multiple devices and nodes using different executor implementations.

### Executor Selection and Factory

The `build_executor()` factory ([lmdeploy/pytorch/engine/executor/__init__.py:55-67]()) automatically selects the appropriate executor backend. The selection logic is handled by `get_distributed_executor_backend` ([lmdeploy/pytorch/engine/executor/__init__.py:11-54]()), which checks environment variables like `LMDEPLOY_EXECUTOR_BACKEND` ([lmdeploy/pytorch/envs.py:111]()) and hardware capabilities.

**Executor System Map**

```mermaid
graph TD
    subgraph "Executor_Factory"
        BuildExec["build_executor()<br/>lmdeploy/pytorch/engine/executor/__init__.py:55"]
        GetBackend["get_distributed_executor_backend()<br/>lmdeploy/pytorch/engine/executor/__init__.py:11"]
    end
    
    subgraph "Execution_Entities"
        UniExec["UniExecutor<br/>lmdeploy/pytorch/engine/executor/uni_executor.py:16"]
        RayExec["RayExecutor<br/>lmdeploy/pytorch/engine/executor/ray_executor.py:196"]
        MPExec["MPExecutor<br/>lmdeploy/pytorch/engine/executor/mp_executor.py:207"]
    end
    
    subgraph "Worker_Layer"
        RayWorker["RayWorkerWrapper<br/>lmdeploy/pytorch/engine/executor/ray_executor.py:118"]
        ModelAgent["ModelAgent<br/>lmdeploy/pytorch/engine/model_agent.py"]
    end
    
    BuildExec --> GetBackend
    GetBackend -->|"world_size == 1"| UniExec
    GetBackend -->|"dp > 1 or ray_support"| RayExec
    GetBackend -->|"fallback"| MPExec
    
    RayExec --> RayWorker
    UniExec --> ModelAgent
    RayWorker --> ModelAgent
```

Sources: [lmdeploy/pytorch/engine/executor/__init__.py:11-147](), [lmdeploy/pytorch/engine/executor/uni_executor.py:16-54](), [lmdeploy/pytorch/engine/executor/ray_executor.py:118-203]()

### Executor Implementations

1.  **UniExecutor**: Used for single-node, single-device execution ([lmdeploy/pytorch/engine/executor/uni_executor.py:16-17]()). It directly builds a `ModelAgent` to manage the model and cache ([lmdeploy/pytorch/engine/executor/uni_executor.py:44-54]()).
2.  **RayExecutor**: The primary distributed executor. It uses Ray to manage a pool of `RayWorkerWrapper` actors ([lmdeploy/pytorch/engine/executor/ray_executor.py:118-194]()). It supports tensor parallelism (TP) and data parallelism (DP) by coordinating workers across a Ray `PlacementGroup` ([lmdeploy/pytorch/engine/executor/ray_executor.py:10-11]()).
3.  **MPExecutor**: A multi-processing based executor ([lmdeploy/pytorch/engine/executor/mp_executor.py:207-208]()) that uses shared memory (`SharedBuffer`) ([lmdeploy/pytorch/engine/executor/mp_executor.py:95-114]()) and `Notifier` for synchronization.

### P2P Disaggregation and KV Cache Migration

LMDeploy implements an advanced disaggregated serving architecture where prefill and decode phases can be separated. This is supported by the P2P Disaggregation API in the `ExecutorBase` ([lmdeploy/pytorch/engine/executor/base.py:149-163]()).

Key methods include:
- `p2p_initialize`: Initializes the RDMA/P2P link for KV transfer ([lmdeploy/pytorch/engine/executor/base.py:151-153]()).
- `p2p_connect`: Connects to a remote engine instance via `DistServeKVTransferEndpointInfo` ([lmdeploy/pytorch/engine/executor/base.py:155-157]()).
- `migrate`: Executes the actual migration of KV cache blocks using a `MigrationExecutionBatch` ([lmdeploy/pytorch/engine/executor/base.py:159-161]()).

Both `UniExecutor` ([lmdeploy/pytorch/engine/executor/uni_executor.py:126-143]()) and `WorkerWrapperBase` ([lmdeploy/pytorch/engine/executor/base_worker.py:188-198]()) implement these interfaces by delegating to the underlying `ModelAgent` and its `CacheEngine`.

### Memory and Environment Configuration

The system provides extensive environment variable control via `lmdeploy/pytorch/envs.py` ([lmdeploy/pytorch/envs.py:95-180]()). This includes settings for:
- **Distributed Serving**: `LMDEPLOY_DIST_MASTER_ADDR` and `LMDEPLOY_DIST_MASTER_PORT` ([lmdeploy/pytorch/envs.py:132-133]()).
- **Profiling**: `LMDEPLOY_RAY_NSYS_ENABLE` and `LMDEPLOY_PROFILE_CUDA` ([lmdeploy/pytorch/envs.py:100-115]()).
- **DeepEP Optimizations**: `DEEPEP_BUFFER_NUM_SMS` and `DEEPEP_MAX_TOKENS_PER_RANK` ([lmdeploy/pytorch/envs.py:151-156]()).
- **Multimodal Optimization**: `LMDEPLOY_MULTIMODAL_SESSION_TRIM_COUNT` for memory management ([lmdeploy/pytorch/envs.py:166]()).

For details, see [Distributed Execution and Parallelism](#5.2).

Sources: [lmdeploy/pytorch/engine/executor/base.py:29-163](), [lmdeploy/pytorch/engine/executor/base_worker.py:20-198](), [lmdeploy/pytorch/envs.py:1-185]()

---

# Page: Vision-Language Model Support

# Vision-Language Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/multi_modal/index.rst](docs/en/multi_modal/index.rst)
- [docs/en/multi_modal/multimodal_inputs.md](docs/en/multi_modal/multimodal_inputs.md)
- [docs/zh_cn/multi_modal/index.rst](docs/zh_cn/multi_modal/index.rst)
- [docs/zh_cn/multi_modal/multimodal_inputs.md](docs/zh_cn/multi_modal/multimodal_inputs.md)
- [lmdeploy/pytorch/configurations/interns1_pro.py](lmdeploy/pytorch/configurations/interns1_pro.py)
- [lmdeploy/pytorch/models/cogvlm.py](lmdeploy/pytorch/models/cogvlm.py)
- [lmdeploy/pytorch/models/glm4.py](lmdeploy/pytorch/models/glm4.py)
- [lmdeploy/pytorch/models/interns1_pro.py](lmdeploy/pytorch/models/interns1_pro.py)
- [lmdeploy/pytorch/models/interns1_pro_time_series.py](lmdeploy/pytorch/models/interns1_pro_time_series.py)
- [lmdeploy/pytorch/models/llava.py](lmdeploy/pytorch/models/llava.py)
- [lmdeploy/pytorch/models/phi3_v.py](lmdeploy/pytorch/models/phi3_v.py)
- [lmdeploy/pytorch/models/whisper.py](lmdeploy/pytorch/models/whisper.py)
- [lmdeploy/serve/processors/multimodal.py](lmdeploy/serve/processors/multimodal.py)
- [lmdeploy/vl/__init__.py](lmdeploy/vl/__init__.py)
- [lmdeploy/vl/engine.py](lmdeploy/vl/engine.py)
- [lmdeploy/vl/model/base.py](lmdeploy/vl/model/base.py)
- [lmdeploy/vl/model/cogvlm.py](lmdeploy/vl/model/cogvlm.py)
- [lmdeploy/vl/model/deepseek.py](lmdeploy/vl/model/deepseek.py)
- [lmdeploy/vl/model/deepseek_vl2.py](lmdeploy/vl/model/deepseek_vl2.py)
- [lmdeploy/vl/model/gemma3_vl.py](lmdeploy/vl/model/gemma3_vl.py)
- [lmdeploy/vl/model/glm4_1v.py](lmdeploy/vl/model/glm4_1v.py)
- [lmdeploy/vl/model/glm4_v.py](lmdeploy/vl/model/glm4_v.py)
- [lmdeploy/vl/model/interns1_pro.py](lmdeploy/vl/model/interns1_pro.py)
- [lmdeploy/vl/model/internvl.py](lmdeploy/vl/model/internvl.py)
- [lmdeploy/vl/model/internvl_llava.py](lmdeploy/vl/model/internvl_llava.py)
- [lmdeploy/vl/model/llava.py](lmdeploy/vl/model/llava.py)
- [lmdeploy/vl/model/llava_hf.py](lmdeploy/vl/model/llava_hf.py)
- [lmdeploy/vl/model/llava_next.py](lmdeploy/vl/model/llava_next.py)
- [lmdeploy/vl/model/minicpmv.py](lmdeploy/vl/model/minicpmv.py)
- [lmdeploy/vl/model/mllama.py](lmdeploy/vl/model/mllama.py)
- [lmdeploy/vl/model/molmo.py](lmdeploy/vl/model/molmo.py)
- [lmdeploy/vl/model/phi3_vision.py](lmdeploy/vl/model/phi3_vision.py)
- [lmdeploy/vl/model/preprocess_utils.py](lmdeploy/vl/model/preprocess_utils.py)
- [lmdeploy/vl/model/qwen.py](lmdeploy/vl/model/qwen.py)
- [lmdeploy/vl/model/qwen2.py](lmdeploy/vl/model/qwen2.py)
- [lmdeploy/vl/model/qwen3.py](lmdeploy/vl/model/qwen3.py)
- [lmdeploy/vl/model/qwen3_5.py](lmdeploy/vl/model/qwen3_5.py)
- [lmdeploy/vl/model/utils.py](lmdeploy/vl/model/utils.py)
- [lmdeploy/vl/model/xcomposer2.py](lmdeploy/vl/model/xcomposer2.py)
- [lmdeploy/vl/model/yi.py](lmdeploy/vl/model/yi.py)
- [lmdeploy/vl/utils.py](lmdeploy/vl/utils.py)
- [tests/test_lmdeploy/test_content_merge.py](tests/test_lmdeploy/test_content_merge.py)
- [tests/test_lmdeploy/test_vl/test_preprocess_utils.py](tests/test_lmdeploy/test_vl/test_preprocess_utils.py)
- [tests/test_lmdeploy/test_vl/test_qwen3vl_processor.py](tests/test_lmdeploy/test_vl/test_qwen3vl_processor.py)
- [tests/test_lmdeploy/test_vl/test_vl_encode.py](tests/test_lmdeploy/test_vl/test_vl_encode.py)

</details>



LMDeploy supports Vision-Language Models (VLMs) through the `ImageEncoder` class [lmdeploy/vl/engine.py:73-151]() and an extensible `VisionModel` registry [lmdeploy/vl/model/base.py:21-344](). VLM support includes 20+ model architectures with automatic model detection, multimodal preprocessing (images, video, and time-series), feature extraction, and backend integration for both TurboMind and PyTorch engines.

## Overview

The VLM subsystem consists of:

**Core Components:**
- `ImageEncoder` [lmdeploy/vl/engine.py:73-151](): Orchestrates preprocessing, inference, and backend wrapping.
- `VisionModel` [lmdeploy/vl/model/base.py:24-344](): Abstract base class for vision model implementations.
- `VISION_MODELS` [lmdeploy/vl/model/base.py:21](): Registry mapping architectures to implementations.
- `load_vl_model()` [lmdeploy/vl/model/builder.py:38-79](): Factory function for vision model loading.

**Processing Pipeline:**
1. `preprocess()`: Convert multimodal data (images/video/TS) to tensors [lmdeploy/vl/engine.py:109-122]().
2. `async_infer()`: Extract multimodal features (TurboMind only) [lmdeploy/vl/engine.py:124-135]().
3. `wrap_for_pytorch()` or `wrap_for_turbomind()`: Format for engine consumption [lmdeploy/vl/engine.py:137-184]().

**Multimodal Data Flow:**
The `MultimodalProcessor` [lmdeploy/serve/processors/multimodal.py:20-201]() handles the conversion of high-level request objects (URLs, base64 strings) into concrete data types (PIL Images, numpy arrays) before passing them to the encoder.

Sources: [lmdeploy/vl/engine.py:73-184](), [lmdeploy/vl/model/base.py:21-344](), [lmdeploy/serve/processors/multimodal.py:20-201]()

## ImageEncoder Processing Pipeline

**ImageEncoder Workflow: Preprocessing → Inference → Backend Wrapping**

```mermaid
graph TB
    subgraph Input["User Input"]
        Messages["messages: List[Dict]<br/>role='user', content=[<br/>  {type='text', text='...'},<br/>  {type='image', image=PIL.Image}<br/>]"]
    end
    
    subgraph ImageEncoderClass["ImageEncoder (lmdeploy/vl/engine.py)"]
        Constructor["ImageEncoder.__init__(model_path, backend,<br/>vision_config, backend_config)"]
        LoadVLModel["load_vl_model()"]
        Preprocess["async preprocess(messages,<br/>input_prompt, mm_processor_kwargs)"]
        AsyncInfer["async async_infer(messages)"]
        WrapPT["async wrap_for_pytorch(messages,<br/>chat_template, tokenizer, ...)"]
        WrapTM["async wrap_for_turbomind(messages,<br/>chat_template, tokenizer, ...)"]
    end
    
    subgraph VisionModelImpl["VisionModel Implementation<br/>(e.g., Qwen2VLModel, InternVLVisionModel)"]
        BuildPreproc["build_preprocessor():<br/>Initialize processor/transforms"]
        BuildModel["build_model():<br/>Load vision_tower weights"]
        PreprocMethod["preprocess(messages, input_prompt, ...):<br/>→ pixel_values, tokens"]
        ForwardMethod["forward(messages, max_batch_size):<br/>→ multimodal_embeddings"]
        ToPytorch["to_pytorch(messages, ...):<br/>→ {prompt, input_ids, multimodal}"]
        ToTurbomind["to_turbomind(messages, ...):<br/>→ {prompt, input_ids, input_embeddings}"]
    end
    
    Messages --> Preprocess
    Constructor --> LoadVLModel
    LoadVLModel --> BuildPreproc
    LoadVLModel --> BuildModel
    
    Preprocess --> PreprocMethod
    PreprocMethod -->|"messages.append(<br/>{role='preprocess',<br/> content=[...]})"| AsyncInfer
    
    AsyncInfer --> ForwardMethod
    ForwardMethod -->|"TurboMind only:<br/>messages.append(<br/>{role='forward',<br/> content=[embeddings]})"| WrapPT
    ForwardMethod --> WrapTM
    
    WrapPT --> ToPytorch
    WrapTM --> ToTurbomind
    
    ToPytorch -->|"PyTorch Engine"| PTOutput["Dict[prompt, input_ids,<br/>multimodal={pixel_values, offset, ...}]"]
    ToTurbomind -->|"TurboMind Engine"| TMOutput["Dict[prompt, input_ids,<br/>input_embeddings,<br/>input_embedding_ranges]"]
```

**Key Methods:**

| Method | Responsibility | Backend |
|--------|---------------|---------|
| `ImageEncoder.preprocess()` [lmdeploy/vl/engine.py:109-122]() | Calls `VisionModel.preprocess()` to convert raw data → pixel/TS values | Both |
| `ImageEncoder.async_infer()` [lmdeploy/vl/engine.py:124-135]() | Calls `VisionModel.forward()` for feature extraction | TurboMind |
| `ImageEncoder.wrap_for_pytorch()` [lmdeploy/vl/engine.py:137-179]() | Formats data for PyTorch engine via `VisionModel.to_pytorch()` | PyTorch |
| `ImageEncoder.wrap_for_turbomind()` [lmdeploy/vl/engine.py:180-184]() | Formats data for TurboMind via `VisionModel.to_turbomind()` | TurboMind |

Sources: [lmdeploy/vl/engine.py:73-184](), [lmdeploy/vl/model/base.py:24-344]()

## Supported Models by Backend

### TurboMind Engine

| Model Family | Implementation | Notes |
|--------------|----------------|-------|
| InternVL 1.5/2/2.5 | `InternVLVisionModel` | Patch-based dynamic resolution [lmdeploy/vl/model/internvl.py:75-154]() |
| Qwen2-VL / Qwen2.5-VL | `Qwen2VLModel` | Dynamic resolution support via `process_vision_info` [lmdeploy/vl/model/qwen2.py:23-53]() |
| InternLM-XComposer2 | `Xcomposer2VisionModel` | Supports 4KHD and 2.5 variants [lmdeploy/vl/model/xcomposer2.py:87-136]() |
| MiniCPM-V 2.5/2.6 | `MiniCPMVModel` | Slice mode support [lmdeploy/vl/model/minicpmv.py:17-131]() |
| Qwen-VL | `QwenVisionModel` | Original Qwen-VL architecture [lmdeploy/vl/model/qwen.py:15-83]() |

Sources: [lmdeploy/vl/model/internvl.py:75-154](), [lmdeploy/vl/model/qwen2.py:23-53](), [lmdeploy/vl/model/xcomposer2.py:87-136](), [lmdeploy/vl/model/minicpmv.py:17-131]()

### PyTorch Engine

| Model Family | Implementation | Notes |
|--------------|----------------|-------|
| Qwen3-VL | `Qwen3VLModel` | Unified Image/Video token support [lmdeploy/vl/model/qwen3.py:20-48]() |
| Intern-S1 Pro | `InternS1ProVisionModel` | Numerical Time-Series support [lmdeploy/vl/model/interns1_pro.py:16-41]() |
| CogVLM / CogVLM2 | `CogVLMVisionModel` | Multi-head attention pooling [lmdeploy/vl/model/cogvlm.py:18-30]() |
| LLaVA | `LlavaHfVisionModel` | Support for HuggingFace LLaVA variants [lmdeploy/vl/model/llava_hf.py]() |

Sources: [lmdeploy/vl/model/qwen3.py:20-48](), [lmdeploy/vl/model/interns1_pro.py:16-41](), [lmdeploy/vl/model/cogvlm.py:18-30](), [lmdeploy/vl/model/llava.py]()

## VisionModel Implementation Details

### InternVLVisionModel: Dynamic Preprocessing

InternVL models utilize a dynamic aspect ratio strategy to handle high-resolution images by splitting them into patches [lmdeploy/vl/model/internvl.py:39-71]().

```python
# Simplified logic from lmdeploy/vl/model/internvl.py:39-71
def dynamic_preprocess(image, min_num=1, max_num=6, image_size=448, use_thumbnail=False):
    # 1. Find closest aspect ratio from target_ratios
    # 2. Resize image to target_width/height
    # 3. Crop image into blocks (patches)
    # 4. Add thumbnail if use_thumbnail=True
    return processed_images
```

The model calculates `image_tokens_per_patch` based on `force_image_size`, `patch_size`, and `downsample_ratio` [lmdeploy/vl/model/internvl.py:124-127]().

### Qwen3VLModel: Unified Multimodal Tokens

Qwen3-VL introduces unified handling for images and video. The `MultimodalSpecialTokens` class manages tokens for image and video data [lmdeploy/vl/model/qwen3.py:42-47]().

```python
# From lmdeploy/vl/model/qwen3.py:25-47
def build_preprocessor(self, trust_remote_code: bool = False):
    self.processor = AutoProcessor.from_pretrained(self.model_path, ...)
    self.mm_tokens = MultimodalSpecialTokens(
        image_token=self.processor.image_token,
        video_token=self.processor.video_token,
        image_token_id=self.processor.image_token_id,
        video_token_id=self.processor.video_token_id,
    )
```

### InternS1Pro: Time-Series Support

The `InternS1ProVisionModel` extends `Qwen3VLModel` to support numerical time-series data by normalizing and calculating token counts based on sampling rates [lmdeploy/vl/model/interns1_pro.py:43-98]().

```python
# From lmdeploy/vl/model/interns1_pro.py:55-77
def time_series_processor(self, text, time_series, sampling_rate, ...):
    # 1. Normalize input: (ts - mean) / (std + 1e-8)
    # 2. Compute num ts tokens based on sampling_rate
    stride = np.floor(160 / ((1 + np.exp(-sampling_rate / 100))**6))
    patch_size = stride * 2
    embed_length = (np.ceil((ts_len - patch_size) / stride) + 1)
    ts_tokens = int((embed_length // 2 + 1) // 2)
    # 3. Replace placeholder in text with ts_tokens
```

Sources: [lmdeploy/vl/model/internvl.py:39-127](), [lmdeploy/vl/model/qwen3.py:25-47](), [lmdeploy/vl/model/interns1_pro.py:43-98]()

## VisionModel Registry and Loading

**VISION_MODELS Registry Lookup Flow**

```mermaid
graph TB
    LoadCall["load_vl_model(model_path,<br/>backend, backend_config)"]
    GetArch["arch, hf_config = get_model_arch(model_path)"]
    IterRegistry["for name, model_cls in<br/>VISION_MODELS.module_dict.items()"]
    CheckMatch["model_cls.match(hf_config)?"]
    Instantiate["vision_model = model_cls(<br/>model_path, backend=backend, ...<br/>)"]
    BuildPre["vision_model.build_preprocessor()"]
    BuildMod["if backend == 'turbomind'<br/>or with_llm:<br/>  vision_model.build_model()"]
    Return["return vision_model"]
    
    LoadCall --> GetArch
    GetArch --> IterRegistry
    IterRegistry --> CheckMatch
    CheckMatch -->|"False"| IterRegistry
    CheckMatch -->|"True"| Instantiate
    Instantiate --> BuildPre
    BuildPre --> BuildMod
    BuildMod --> Return
```

**Implementation Registration Example:**
```python
# From lmdeploy/vl/model/qwen2.py:22-26
@VISION_MODELS.register_module()
class Qwen2VLModel(VisionModel):
    """Qwen2VL model."""
    _arch = ['Qwen2VLForConditionalGeneration', 'Qwen2_5_VLForConditionalGeneration']
```

Sources: [lmdeploy/vl/model/builder.py:38-79](), [lmdeploy/vl/model/base.py:21](), [lmdeploy/vl/model/qwen2.py:22-26]()

## Backend Wrapping Details

### PyTorch Wrapping (`wrap_for_pytorch`)

The PyTorch engine expects raw tensors (like `pixel_values` or `ts_values`) which are passed to the model's forward pass along with the text prompt [lmdeploy/vl/engine.py:137-179]().

```python
# From lmdeploy/vl/engine.py:164-173
has_input_ids = self.model.has_input_ids(messages)
if not has_input_ids:
    result = self.model.to_pytorch(messages, chat_template, tokenizer, ...)
else:
    result = self.model.to_pytorch_with_input_ids(messages)
```

### TurboMind Wrapping (`wrap_for_turbomind`)

The TurboMind engine requires pre-computed embeddings. The `to_turbomind` method maps the vision features extracted by `async_infer` to their positions in the text prompt [lmdeploy/vl/engine.py:180-184]().

```python
# From lmdeploy/vl/engine.py:180-184
async def wrap_for_turbomind(self, messages, chat_template, tokenizer, sequence_start, ...):
    result = self.model.to_turbomind(messages, chat_template, tokenizer, sequence_start, ...)
    return result
```

Sources: [lmdeploy/vl/engine.py:137-184](), [lmdeploy/vl/model/base.py:301-335]()

---

# Page: Distributed Execution and Parallelism

# Distributed Execution and Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmdeploy/pytorch/check_env/dist.py](lmdeploy/pytorch/check_env/dist.py)
- [lmdeploy/pytorch/disagg/README.md](lmdeploy/pytorch/disagg/README.md)
- [lmdeploy/pytorch/disagg/backend/base.py](lmdeploy/pytorch/disagg/backend/base.py)
- [lmdeploy/pytorch/disagg/backend/dlslime.py](lmdeploy/pytorch/disagg/backend/dlslime.py)
- [lmdeploy/pytorch/disagg/conn/engine_conn.py](lmdeploy/pytorch/disagg/conn/engine_conn.py)
- [lmdeploy/pytorch/disagg/messages.py](lmdeploy/pytorch/disagg/messages.py)
- [lmdeploy/pytorch/distributed.py](lmdeploy/pytorch/distributed.py)
- [lmdeploy/pytorch/engine/executor/__init__.py](lmdeploy/pytorch/engine/executor/__init__.py)
- [lmdeploy/pytorch/engine/executor/base.py](lmdeploy/pytorch/engine/executor/base.py)
- [lmdeploy/pytorch/engine/executor/base_worker.py](lmdeploy/pytorch/engine/executor/base_worker.py)
- [lmdeploy/pytorch/engine/executor/mp_executor.py](lmdeploy/pytorch/engine/executor/mp_executor.py)
- [lmdeploy/pytorch/engine/executor/ray_executor.py](lmdeploy/pytorch/engine/executor/ray_executor.py)
- [lmdeploy/pytorch/engine/executor/uni_executor.py](lmdeploy/pytorch/engine/executor/uni_executor.py)
- [lmdeploy/pytorch/envs.py](lmdeploy/pytorch/envs.py)
- [lmdeploy/pytorch/paging/seq_states/states.py](lmdeploy/pytorch/paging/seq_states/states.py)
- [lmdeploy/pytorch/spec_decode/proposers/deepseek_mtp.py](lmdeploy/pytorch/spec_decode/proposers/deepseek_mtp.py)
- [lmdeploy/pytorch/spec_decode/spec_agent.py](lmdeploy/pytorch/spec_decode/spec_agent.py)
- [lmdeploy/pytorch/strategies/ar/model_inputs.py](lmdeploy/pytorch/strategies/ar/model_inputs.py)
- [lmdeploy/pytorch/strategies/ar/sequence.py](lmdeploy/pytorch/strategies/ar/sequence.py)
- [lmdeploy/pytorch/strategies/ar_spec/model_agent.py](lmdeploy/pytorch/strategies/ar_spec/model_agent.py)
- [lmdeploy/pytorch/strategies/ar_spec/sequence.py](lmdeploy/pytorch/strategies/ar_spec/sequence.py)
- [lmdeploy/pytorch/strategies/ar_spec/step_inputs.py](lmdeploy/pytorch/strategies/ar_spec/step_inputs.py)
- [lmdeploy/pytorch/strategies/dllm/sequence.py](lmdeploy/pytorch/strategies/dllm/sequence.py)
- [lmdeploy/utils.py](lmdeploy/utils.py)
- [src/turbomind/comm/cuda_ipc/allgather.cu](src/turbomind/comm/cuda_ipc/allgather.cu)
- [src/turbomind/comm/cuda_ipc/allreduce.cu](src/turbomind/comm/cuda_ipc/allreduce.cu)
- [src/turbomind/comm/cuda_ipc/broadcast.cu](src/turbomind/comm/cuda_ipc/broadcast.cu)
- [src/turbomind/comm/cuda_ipc/cuda_ipc_comm.cu](src/turbomind/comm/cuda_ipc/cuda_ipc_comm.cu)
- [src/turbomind/comm/cuda_ipc/cuda_ipc_comm.h](src/turbomind/comm/cuda_ipc/cuda_ipc_comm.h)
- [src/turbomind/comm/cuda_ipc/fused_allreduce.cu](src/turbomind/comm/cuda_ipc/fused_allreduce.cu)
- [src/turbomind/comm/cuda_ipc/fused_allreduce_ex.cu](src/turbomind/comm/cuda_ipc/fused_allreduce_ex.cu)
- [src/turbomind/comm/cuda_ipc/mscclpp.h](src/turbomind/comm/cuda_ipc/mscclpp.h)
- [src/turbomind/comm/cuda_ipc/semaphore.h](src/turbomind/comm/cuda_ipc/semaphore.h)
- [src/turbomind/comm/device_comm.h](src/turbomind/comm/device_comm.h)
- [src/turbomind/comm/nccl/nccl.cu](src/turbomind/comm/nccl/nccl.cu)
- [src/turbomind/comm/test_comm.cu](src/turbomind/comm/test_comm.cu)
- [tests/pytorch/spec_decode/test_spec_agent.py](tests/pytorch/spec_decode/test_spec_agent.py)
- [tests/pytorch/spec_decode/test_strategies.py](tests/pytorch/spec_decode/test_strategies.py)
- [tests/test_lmdeploy/test_utils.py](tests/test_lmdeploy/test_utils.py)

</details>



This page describes LMDeploy's distributed execution infrastructure and parallelism strategies. It covers the executor layer that manages distributed model execution across multiple devices and nodes, including tensor parallelism, data parallelism, expert parallelism, and P2P disaggregation for KV cache migration.

## Overview

LMDeploy's distributed execution system consists of three main components:

1.  **Executor Layer**: Manages the lifecycle and coordination of distributed workers via `ExecutorBase` [lmdeploy/pytorch/engine/executor/base.py:29-42]().
2.  **Parallelism Strategies**: Splits model computation across devices using Tensor Parallelism (TP), Data Parallelism (DP), and Expert Parallelism (EP) defined in `DistConfig` [lmdeploy/pytorch/config.py:1-20]().
3.  **Communication Infrastructure**: Handles data transfer and synchronization between workers using Ray or PyTorch multiprocessing [lmdeploy/pytorch/engine/executor/ray_executor.py:196-212]().

The system automatically selects the appropriate executor based on world size, data parallelism, and device type through a factory function in `lmdeploy/pytorch/engine/executor/__init__.py`.

## Executor Selection and Factory

The `build_executor` function [lmdeploy/pytorch/engine/executor/__init__.py:55-67]() automatically selects the appropriate executor implementation based on configuration parameters.

Title: Executor Selection Logic
```mermaid
graph TB
    BuildExecutor["build_executor()"]
    GetBackend["get_distributed_executor_backend()"]
    
    subgraph "Decision Logic"
        CheckWorldSize{"world_size == 1?"}
        CheckDP{"dp > 1?"}
        CheckRaySupport{"device supports ray?"}
    end
    
    subgraph "Executor Types"
        UniExec["UniExecutor<br/>Single device"]
        RayExec["RayExecutor<br/>Ray-based distribution"]
        MPExec["MPExecutor<br/>Multiprocessing<br/>(DEPRECATED)"]
    end
    
    BuildExecutor --> GetBackend
    GetBackend --> CheckWorldSize
    
    CheckWorldSize -->|Yes| UniExec
    CheckWorldSize -->|No| CheckDP
    
    CheckDP -->|Yes| RayExec
    CheckDP -->|No| CheckRaySupport
    
    CheckRaySupport -->|Yes| RayExec
    CheckRaySupport -->|No| MPExec
    
    UniExec --> ModelAgent["ModelAgent<br/>Direct execution"]
    RayExec --> Workers["RayWorkerWrapper[]<br/>Distributed workers"]
    MPExec --> Processes["ExecutorProc[]<br/>Sub-processes"]
```
Sources: [lmdeploy/pytorch/engine/executor/__init__.py:55-141](), [lmdeploy/pytorch/engine/executor/__init__.py:11-54]()

### Executor Selection Logic

The `get_distributed_executor_backend` function implements the following decision tree:

| Condition | Executor | Rationale |
|-----------|----------|-----------|
| `world_size == 1` | `uni` | No distribution overhead needed. [lmdeploy/pytorch/engine/executor/__init__.py:29-30]() |
| `dp > 1` | `ray` | Data parallelism requires Ray for cross-node coordination. [lmdeploy/pytorch/engine/executor/__init__.py:32-34]() |
| `device` supports Ray | `ray` | Default for multi-GPU setups. [lmdeploy/pytorch/engine/executor/__init__.py:36-40]() |
| Device doesn't support Ray | `mp` | Fallback to multiprocessing (Deprecated). [lmdeploy/pytorch/engine/executor/__init__.py:38-38]() |

The selection can be overridden using the `LMDEPLOY_EXECUTOR_BACKEND` environment variable [lmdeploy/pytorch/envs.py:111-111]().

## Parallelism Strategies

LMDeploy supports multiple parallelism strategies configured through `DistConfig` [lmdeploy/pytorch/config.py:1-20]().

### Tensor Parallelism (TP)
Tensor parallelism splits model layers horizontally across devices. LMDeploy allows fine-grained TP configuration:
*   **attn_tp**: Splits attention computation (Q, K, V projections).
*   **mlp_tp**: Splits feed-forward network (FFN) layers.
*   **moe_tp**: Splits Mixture-of-Experts (MoE) experts across devices.

### Data Parallelism (DP)
Data parallelism replicates the model across worker groups. Each group (replica) processes different batches of requests independently. The total `world_size` is calculated as `dp * tp` [lmdeploy/pytorch/engine/executor/__init__.py:70-71]().

### Expert Parallelism (EP)
For MoE models, experts are distributed across different devices. LMDeploy integrates with `DeepEP` for high-performance token dispatching on CUDA backends, with configurable buffer sizes and SMS [lmdeploy/pytorch/envs.py:151-156]().

Sources: [lmdeploy/pytorch/config.py:1-20](), [lmdeploy/pytorch/envs.py:151-156]()

## RayExecutor: Distributed Execution

`RayExecutor` is the primary backend for distributed inference. It manages a pool of `RayWorkerWrapper` actors [lmdeploy/pytorch/engine/executor/ray_executor.py:118-135]().

Title: RayExecutor Architecture
```mermaid
graph TB
    subgraph "RayExecutor (Driver)"
        Executor["RayExecutor Class"]
        RayCtx["RayContext"]
    end
    
    subgraph "Ray Actor Pool"
        W0["RayWorkerWrapper (Rank 0)"]
        W1["RayWorkerWrapper (Rank 1)"]
        Wn["RayWorkerWrapper (Rank N)"]
    end
    
    Executor --> RayCtx
    RayCtx --> PlacementGroup["PlacementGroup"]
    PlacementGroup --> W0
    PlacementGroup --> W1
    PlacementGroup --> Wn
    
    W0 -- "PyTorch Dist" --> W1
    W1 -- "PyTorch Dist" --> Wn
```
Sources: [lmdeploy/pytorch/engine/executor/ray_executor.py:196-224](), [lmdeploy/pytorch/engine/executor/ray_executor.py:118-135]()

### RayWorkerWrapper
Each worker is a Ray actor that encapsulates a `ModelAgent`.
*   **`init_process_group`**: Initializes the underlying PyTorch distributed backend (NCCL/Gloo) using a master address/port discovered via Ray [lmdeploy/pytorch/engine/executor/base_worker.py:59-70]().
*   **`build_model`**: Instantiates the `ModelAgent` via `build_model_agent` and patches the model for the specific rank [lmdeploy/pytorch/engine/executor/base_worker.py:79-95]().
*   **`forward_async`**: Accepts `ModelInputs` and triggers the model forward pass [lmdeploy/pytorch/engine/executor/base_worker.py:174-176]().

## P2P Disaggregation for KV Cache Migration

LMDeploy implements "Prefill-Decode Disaggregation," where prefill and decode phases run on different engine instances. This requires migrating KV cache blocks between engines.

### Implementation Flow
1.  **Initialization**: Engines exchange connection info via `p2p_initialize` [lmdeploy/pytorch/engine/executor/uni_executor.py:128-133]().
2.  **Connection**: The receiving engine connects to the sender via `p2p_connect` [lmdeploy/pytorch/engine/executor/uni_executor.py:135-137]().
3.  **Migration**: The `migrate` function triggers the transfer of specific KV cache blocks [lmdeploy/pytorch/engine/executor/uni_executor.py:139-141]().

The `RayExecutor` implements these by broadcasting the calls to all distributed workers [lmdeploy/pytorch/engine/executor/ray_executor.py:151-161]().

Sources: [lmdeploy/pytorch/engine/executor/base.py:151-161](), [lmdeploy/pytorch/engine/executor/uni_executor.py:128-141]()

## Speculative Decoding

Speculative decoding uses a smaller "draft" model to propose tokens that are verified by the "target" model in parallel.

### SpecModelAgent
The `SpecModelAgent` manages the interaction between the proposer (draft model) and the main model agent [lmdeploy/pytorch/spec_decode/spec_agent.py:102-124]().
*   **Proposer**: Built via `build_specdecode_proposer` [lmdeploy/pytorch/spec_decode/spec_agent.py:124-124]().
*   **Draft Context**: Uses a local distributed context `draft_dist_ctx` for the draft model [lmdeploy/pytorch/spec_decode/spec_agent.py:131-135]().

In distributed settings, the `ExecutorBase` provides utilities to handle KV cache block sizing when target and speculative models coexist, calculating `total_cache_block_size` as the sum of target and spec blocks [lmdeploy/pytorch/engine/executor/base.py:165-176]().

Sources: [lmdeploy/pytorch/spec_decode/spec_agent.py:102-173](), [lmdeploy/pytorch/engine/executor/base.py:165-185]()

## Hardware-Specific Distribution

### Ascend NPU Support
For Huawei Ascend, LMDeploy can set visible devices via Ray if `ASCEND_SET_RT_VISIBLE_DEVICES_BY_RAY` is enabled [lmdeploy/pytorch/envs.py:104-104]().

### Logging and Profiling
LMDeploy provides distributed logging and profiling utilities:
*   **RemoteLogger**: Captures logs from Ray workers [lmdeploy/pytorch/engine/executor/ray_executor.py:95-116]().
*   **NSYS Integration**: Supports Nsight Systems profiling across Ray workers [lmdeploy/pytorch/engine/executor/ray_executor.py:81-92]().

Sources: [lmdeploy/pytorch/engine/executor/ray_executor.py:81-116](), [lmdeploy/pytorch/envs.py:100-101]()

---

# Page: Deployment and Hardware Support

# Deployment and Hardware Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/docker-build/SKILL.md](.claude/skills/docker-build/SKILL.md)
- [.github/md-link-config.json](.github/md-link-config.json)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docker_dev.yml](.github/workflows/docker_dev.yml)
- [.github/workflows/test_docker.yml](.github/workflows/test_docker.yml)
- [.gitignore](.gitignore)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.jetson](docker/Dockerfile.jetson)
- [docker/Dockerfile_dev](docker/Dockerfile_dev)
- [docker/build.sh](docker/build.sh)
- [docker/install.sh](docker/install.sh)
- [docker/prepare_3rdparty_wheel.sh](docker/prepare_3rdparty_wheel.sh)
- [docs/en/get_started/ascend/get_started.md](docs/en/get_started/ascend/get_started.md)
- [docs/en/get_started/installation.md](docs/en/get_started/installation.md)
- [docs/zh_cn/get_started/ascend/get_started.md](docs/zh_cn/get_started/ascend/get_started.md)
- [docs/zh_cn/get_started/installation.md](docs/zh_cn/get_started/installation.md)
- [generate.sh](generate.sh)
- [lmdeploy/__main__.py](lmdeploy/__main__.py)
- [lmdeploy/version.py](lmdeploy/version.py)

</details>



This section provides an overview of LMDeploy's deployment options and hardware platform compatibility. LMDeploy is a Python library for compressing, deploying, and serving Large Language Models (LLMs) and Vision-Language Models (VLMs) [docs/en/get_started/installation.md:3-4](). It supports deployment across multiple hardware platforms including NVIDIA CUDA GPUs, Huawei Ascend NPUs, AMD ROCm GPUs, Cambricon MLUs, and MACA accelerators [docs/en/get_started/installation.md:6-47]().

For detailed Docker configuration and multi-stage build processes, see [Docker Deployment](#6.1). For platform-specific setup instructions and execution modes, see [Multi-Platform Support](#6.2). For inference optimization techniques including blocked KV cache and MoE optimizations, see [Performance Optimization Features](#6.3).

## Deployment Architecture

LMDeploy provides three primary deployment methods: `pip` installation (recommended), source builds, and Docker containers [docs/en/get_started/installation.md:13-31](). The system utilizes a multi-stage build process to ensure that runtime images remain lean while containing necessary platform-specific kernels and drivers [docker/Dockerfile:1-94]().

### Deployment Workflow Diagram

This diagram bridges the high-level deployment methods to the specific scripts and Docker stages used in the codebase.

```mermaid
graph TB
    subgraph "Deployment_Methods"
        PIP["pip install lmdeploy"]
        SOURCE["Source Build<br/>pip install git+..."]
        DOCKER["Docker Build<br/>docker build ."]
    end
    
    subgraph "Code_Entities_Scripts_and_Stages"
        DOCKERFILE["docker/Dockerfile"]
        INSTALL_SH["docker/install.sh"]
        BUILD_SH["docker/build.sh"]
        PREPARE_3RD["docker/prepare_3rdparty_wheel.sh"]
        
        subgraph "Docker_Stages"
            DEV_STAGE["'dev' stage<br/>Base CUDA + uv venv"]
            DEPS_STAGE["'runtime-deps-pip' stage<br/>requirements/runtime_cuda.txt"]
            WHEEL_STAGE["'lmdeploy-wheel' stage<br/>Runs build.sh"]
            FINAL_STAGE["'final' stage<br/>Runs install.sh"]
        end
    end
    
    DOCKER --> DOCKERFILE
    DOCKERFILE --> DEV_STAGE
    DEV_STAGE --> DEPS_STAGE
    DEPS_STAGE --> WHEEL_STAGE
    WHEEL_STAGE --> BUILD_SH
    DEPS_STAGE --> FINAL_STAGE
    FINAL_STAGE --> INSTALL_SH
    
    PREPARE_3RD -.-> FINAL_STAGE
    SOURCE --> BUILD_SH
```
**Sources:** [docker/Dockerfile:1-94](), [docker/install.sh:1-89](), [docker/build.sh:1-63](), [docs/en/get_started/installation.md:13-31]()

## Hardware Platform Compatibility

LMDeploy supports multiple hardware platforms through a unified architecture. While NVIDIA remains the primary target with the C++ TurboMind engine, extensive support for Huawei Ascend, AMD, and other accelerators is provided via the PyTorch engine [docs/en/get_started/installation.md:4-47]().

### Platform Support Matrix

| Platform | Backend Implementation | Supported Engines | Minimum Requirements / Specifics |
|----------|------------------------|-------------------|----------------------------------|
| **NVIDIA GPU** | `cuda` | TurboMind, PyTorch | CUDA 11.3+, Volta (sm70) to Ada (sm89) [docs/en/get_started/installation.md:6-11]() |
| **Huawei Ascend** | `ascend` | PyTorch | Atlas 800T A2/A3, 300I Duo [docs/en/get_started/ascend/get_started.md:3]() |
| **AMD GPU** | `rocm` | PyTorch | ROCm official PyTorch Docker recommended [docs/en/get_started/installation.md:47-61]() |
| **MACA** | `maca` | PyTorch | Built with `LMDEPLOY_TARGET_DEVICE=maca` [docs/en/get_started/installation.md:45]() |
| **Cambricon** | `camb` | PyTorch | Built with `LMDEPLOY_TARGET_DEVICE=camb` [docs/en/get_started/installation.md:45]() |
| **NVIDIA Jetson** | `cuda` | PyTorch | ARM64 support via `Dockerfile.jetson` [.github/workflows/test_docker.yml:106-136]() |

**Sources:** [docs/en/get_started/installation.md:6-66](), [docs/en/get_started/ascend/get_started.md:1-5]()

### Hardware-to-Code Mapping

The following diagram shows how hardware-specific logic is organized within the deployment and build infrastructure.

```mermaid
graph TD
    subgraph "Hardware_Dispatch_Logic"
        direction TB
        PT_CONFIG["PytorchEngineConfig<br/>device_type='ascend'|'cuda'|'rocm'"]
        PIPELINE["pipeline(...)<br/>backend_config=PT_CONFIG"]
    end

    subgraph "Build_Infrastructure"
        GENERATE_SH["generate.sh<br/>-DBUILD_MULTI_GPU=ON"]
        DOCKER_D["docker/Dockerfile<br/>ARG CUDA_VERSION"]
        DOCKER_A["docker/Dockerfile_ascend_a3<br/>--platform linux/arm64"]
    end

    subgraph "Runtime_Dependencies"
        NVSHMEM["nvidia-nvshmem-cu12/13"]
        NCCL["nvidia-nccl-cu12>2.29"]
        DLBLAS["dlblas==0.0.7"]
    end

    PIPELINE --> PT_CONFIG
    PT_CONFIG --> NVSHMEM
    PT_CONFIG --> NCCL
    
    GENERATE_SH --> DOCKER_D
    DOCKER_D --> NVSHMEM
    DOCKER_D --> DLBLAS
```
**Sources:** [docs/en/get_started/ascend/get_started.md:35-41](), [docker/install.sh:49-56](), [generate.sh:10-18](), [docker/Dockerfile:1-13]()

## Docker Deployment Overview

LMDeploy provides highly optimized Docker images for various environments. The standard `Dockerfile` supports multiple CUDA versions (12.6, 12.8, 13.0) and uses `uv` for fast dependency management [docker/Dockerfile:5-31]().

### Docker Image Variants
The build system produces several specialized variants:
- **CUDA Variants:** `cu12`, `cu12.8`, `cu13` targets for different NVIDIA driver generations [docker/Dockerfile:5-13]().
- **Ascend Variant:** A specialized image for Huawei Ascend NPUs using `Dockerfile_ascend_a3` and `linux/arm64` platform [.github/workflows/docker.yml:145]().
- **Jetson Variant:** Optimized for NVIDIA Jetson (L4T) via `Dockerfile.jetson` [.github/workflows/test_docker.yml:136]().

### 3rd-Party Optimizations
The build process integrates specialized libraries for performance:
- **NVSHMEM:** High-performance GPU-to-GPU communication for distributed inference [docker/install.sh:49-53]().
- **DLBLAS & DLSLIME:** Optimized BLAS and slime kernels [docker/install.sh:56]().
- **NCCL:** Optimized for specific versions to resolve memory leaks (e.g., NCCL > 2.29 for cu128) [docker/install.sh:65-70]().

**Sources:** [docker/Dockerfile:1-94](), [docker/install.sh:1-71](), [.github/workflows/docker.yml:35-147]()

## Multi-Platform Support Details

LMDeploy provides platform-specific configurations through its engine settings:

1.  **Ascend Specifics:** Supports Atlas 800T A2 (eager mode) and Atlas 300I Duo (graph mode). It supports quantization via `auto_awq` and `smooth_quant` with `--device npu` [docs/en/get_started/ascend/get_started.md:3-125]().
2.  **AMD Specifics:** Support for ROCm environments, typically deployed using the official ROCm PyTorch Docker image [docs/en/get_started/installation.md:47-66]().
3.  **General Hardware Dispatch:** The `PytorchEngineConfig` allows users to specify the `device_type` (e.g., "ascend", "cuda") to target specific hardware during initialization [docs/en/get_started/ascend/get_started.md:35-41]().

For details on how these platforms implement specific kernels, see [Performance Optimization Features](#6.3).

**Sources:** [docs/en/get_started/ascend/get_started.md:1-140](), [docs/en/get_started/installation.md:45-66]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/md-link-config.json](.github/md-link-config.json)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docker_dev.yml](.github/workflows/docker_dev.yml)
- [.github/workflows/linux_x64_gpu.yml](.github/workflows/linux_x64_gpu.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [.github/workflows/test_docker.yml](.github/workflows/test_docker.yml)
- [.github/workflows/unit_test.yml](.github/workflows/unit_test.yml)
- [.github/workflows/windows_x64_gpu.yml](.github/workflows/windows_x64_gpu.yml)
- [builder/manywheel/Dockerfile_2014](builder/manywheel/Dockerfile_2014)
- [builder/manywheel/README.md](builder/manywheel/README.md)
- [builder/manywheel/build_all_lmdeploy_builders.sh](builder/manywheel/build_all_lmdeploy_builders.sh)
- [builder/manywheel/build_all_wheel.sh](builder/manywheel/build_all_wheel.sh)
- [builder/manywheel/build_lmdeploy_builder.sh](builder/manywheel/build_lmdeploy_builder.sh)
- [builder/manywheel/build_wheel.sh](builder/manywheel/build_wheel.sh)
- [builder/manywheel/entrypoint_build.sh](builder/manywheel/entrypoint_build.sh)
- [builder/manywheel/scripts/install_conda.sh](builder/manywheel/scripts/install_conda.sh)
- [builder/manywheel/scripts/install_cuda.sh](builder/manywheel/scripts/install_cuda.sh)
- [builder/manywheel/scripts/install_openmpi.sh](builder/manywheel/scripts/install_openmpi.sh)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.jetson](docker/Dockerfile.jetson)
- [docker/Dockerfile_dev](docker/Dockerfile_dev)
- [docker/build.sh](docker/build.sh)
- [docker/install.sh](docker/install.sh)
- [docker/prepare_3rdparty_wheel.sh](docker/prepare_3rdparty_wheel.sh)
- [generate.sh](generate.sh)
- [lmdeploy/__main__.py](lmdeploy/__main__.py)
- [lmdeploy/logger.py](lmdeploy/logger.py)
- [setup.py](setup.py)
- [src/turbomind/kernels/gemm/tma.cu](src/turbomind/kernels/gemm/tma.cu)
- [src/turbomind/utils/cuda_utils.cc](src/turbomind/utils/cuda_utils.cc)
- [src/turbomind/utils/cuda_utils.h](src/turbomind/utils/cuda_utils.h)
- [tests/test_lmdeploy/test_logger.py](tests/test_lmdeploy/test_logger.py)

</details>



This document describes the Docker build system for LMDeploy, including multi-stage Dockerfiles, CUDA version variants (CUDA 12.6, 12.8, 13.0), platform-specific images (Jetson ARM64, Huawei Ascend NPU), build scripts, and the GitHub Actions CI/CD workflow that publishes images to Docker Hub.

For information about runtime hardware requirements and device-specific optimizations, see [Multi-Platform Support](#6.2). For general installation methods including pip and source builds, see [Installation and Setup](#1.3).

## Multi-Stage Build Architecture

The Docker build system uses a multi-stage architecture to minimize final image size while supporting multiple CUDA versions and Python versions. The Dockerfile leverages build arguments `CUDA_VERSION`, `PYTHON_VERSION`, and `IMAGE_TYPE` to control the final output.

### Build Stage Overview

```mermaid
graph TB
    subgraph Stage1["Stage 1: Base Selection"]
        CU13Base["nvidia/cuda:13.0.2-devel-ubuntu22.04<br/>AS cu13"]
        CU128Base["nvidia/cuda:12.8.1-devel-ubuntu22.04<br/>AS cu12.8"]
        CU12Base["nvidia/cuda:12.6.3-devel-ubuntu22.04<br/>AS cu12"]
        SelectedBase["FROM $CUDA_VERSION"]
    end
    
    subgraph Stage2["Stage 2: dev stage"]
        DevStage["FROM $CUDA_VERSION AS dev"]
        DevPackages["apt-get install:<br/>libibverbs, ibverbs-providers<br/>librdmacm, rdma-core, libmlx5<br/>rapidjson-dev, libgoogle-glog-dev"]
        UVTool["wget install.sh | sh<br/>uv venv -p python$PYTHON_VERSION"]
        DevEnv["pip install --upgrade<br/>pip build"]
    end
    
    subgraph Stage3["Stage 3: runtime-deps-pip"]
        PipDeps["FROM dev AS runtime-deps-pip"]
        CopyReqsCuda["COPY requirements/runtime_cuda.txt"]
        InstallCudaReqs["pip install -r runtime_cuda.txt<br/>--extra-index-url pytorch.org/whl/$CUDA_VERSION_SHORT"]
    end

    subgraph Stage4["Stage 4: wheels"]
        ThirdParty["FROM runtime-deps-pip AS thirdparty-wheels"]
        Prepare3rd["bash docker/prepare_3rdparty_wheel.sh"]
        LMDeployWheel["FROM runtime-deps-pip AS lmdeploy-wheel"]
        BuildScript["bash docker/build.sh"]
        WheelsStage["FROM runtime-deps-pip AS wheels"]
        CombineWheels["COPY --from=thirdparty-wheels /wheels<br/>COPY --from=lmdeploy-wheel /wheels"]
    end
    
    subgraph Stage5["Stage 5: final stage"]
        FinalStage["FROM $CUDA_VERSION-base AS final"]
        CopyReqsServe["COPY requirements/serve.txt"]
        InstallScript["RUN --mount=from=wheels,source=/wheels<br/>docker/install.sh"]
        SetEnv["ENV PATH=/opt/py3/bin:$PATH<br/>ENV TRITON_PTXAS_PATH=..."]
    end
    
    CU13Base --> SelectedBase
    CU128Base --> SelectedBase
    CU12Base --> SelectedBase
    
    SelectedBase --> DevStage
    DevStage --> DevPackages
    DevPackages --> UVTool
    UVTool --> DevEnv
    
    DevEnv --> PipDeps
    PipDeps --> InstallCudaReqs
    
    InstallCudaReqs --> ThirdParty
    InstallCudaReqs --> LMDeployWheel
    ThirdParty --> Prepare3rd
    LMDeployWheel --> BuildScript
    
    Prepare3rd --> WheelsStage
    BuildScript --> WheelsStage
    WheelsStage --> CombineWheels
    
    CombineWheels --> FinalStage
    FinalStage --> InstallScript
    InstallScript --> SetEnv
```
Sources: [docker/Dockerfile:1-93]()

### Stage Definitions

The Dockerfile defines five distinct stages using Docker's multi-stage build pattern:

**Stage 1: Base Image Selection** [docker/Dockerfile:5-15]()
Three CUDA development base images are defined as named stages: `cu13` (CUDA 13.0.2), `cu12.8` (CUDA 12.8.1), and `cu12` (CUDA 12.6.3). Each stage sets `CUDA_VERSION_SHORT` environment variable (e.g., `cu130`, `cu128`, `cu126`) used by `pip` to find the correct PyTorch wheels.

**Stage 2: Development Environment (`dev`)** [docker/Dockerfile:15-33]()
Inherits from `${CUDA_VERSION}`. Key setup steps:
- Installs system packages: `libibverbs1`, `rdma-core`, `libmlx5-1` (RDMA support), `rapidjson-dev`, `libgoogle-glog-dev` (C++ dependencies) [docker/Dockerfile:25-28]().
- Downloads and installs `uv` tool via `wget -qO- https://astral.sh/uv/install.sh` [docker/Dockerfile:31]().
- Creates Python virtual environment: `uv venv -p python${PYTHON_VERSION} --seed /opt/py3` [docker/Dockerfile:32]().
- Upgrades pip and installs `build` module [docker/Dockerfile:33]().

**Stage 3: Runtime Dependencies (`runtime-deps-pip`)** [docker/Dockerfile:36-43]()
Installs heavy Python dependencies listed in `requirements/runtime_cuda.txt`. It uses the `--extra-index-url` pointing to the PyTorch wheel index for the specific `${CUDA_VERSION_SHORT}`.

**Stage 4: Wheels Collection** [docker/Dockerfile:45-67]()
This stage is split into two parallel tracks:
- `thirdparty-wheels`: Executes `docker/prepare_3rdparty_wheel.sh` to compile external dependencies [docker/Dockerfile:48-53]().
- `lmdeploy-wheel`: Copies the full source tree and executes `docker/build.sh` to create the `lmdeploy` wheel [docker/Dockerfile:56-63]().
The `wheels` stage then consolidates all `.whl` files into a single `/wheels` directory [docker/Dockerfile:64-67]().

**Stage 5: Final Image (`final`)** [docker/Dockerfile:79-92]()
Inherits from `${CUDA_VERSION}-base` runtime stage. Key installation steps:
- Executes `docker/install.sh` while mounting the `/wheels` directory from the `wheels` stage using `--mount=from=wheels` [docker/Dockerfile:86-88]().
- Installs `requirements/serve.txt` for serving-specific dependencies (e.g., `timm` for InternVL) [docker/Dockerfile:84]().
- Sets environment variables: `PATH=/opt/py3/bin:$PATH` and `TRITON_PTXAS_PATH=/usr/local/cuda/bin/ptxas` [docker/Dockerfile:91-92]().

Sources: [docker/Dockerfile:5-93](), [docker/install.sh:1-71]()

## CUDA Version Variants

LMDeploy supports multiple CUDA versions via the `CUDA_VERSION` build argument. The `docker/install.sh` script handles version-specific logic for build tools and specialized libraries.

| CUDA Version | Short Code | Base Image (Devel) | PyTorch Index | Additional Dependencies |
|--------------|------------|--------------------|---------------|-------------------------|
| CUDA 13.0 | `cu130` | nvidia/cuda:13.0.2 | cu130 | `nvidia-nvshmem-cu13` [docker/install.sh:49-50]() |
| CUDA 12.8 | `cu128` | nvidia/cuda:12.8.1 | cu128 | `nvidia-nvshmem-cu12`, `nvidia-nccl-cu12>2.29` [docker/install.sh:65-70]() |
| CUDA 12.6 | `cu126` | nvidia/cuda:12.6.3 | cu126 | `nvidia-nvshmem-cu12` [docker/install.sh:52]() |

Sources: [docker/Dockerfile:5-12](), [docker/install.sh:27-33, 49-53, 65-70]()

## Build and Installation Process

### LMDeploy Wheel Build

The wheel construction is managed by `setup.py`, which integrates C++ compilation via `cmake_build_extension`.

```mermaid
graph LR
    Setup["setup.py"] -- "calls" --> CMake["cmake_build_extension.BuildExtension"]
    CMake -- "configures" --> Turbomind["_turbomind module"]
    Turbomind -- "flags" --> FFI["-DBUILD_PY_FFI=ON"]
    Turbomind -- "flags" --> MGPU["-DBUILD_MULTI_GPU=ON"]
    Setup -- "detects" --> Device["get_target_device()"]
    Device -- "default" --> CUDA["cuda"]
```
Sources: [setup.py:13-15, 134-158](), [generate.sh:10-18]()

The core C++ components, specifically the `TurboMind` engine, are compiled using CMake. The build configuration typically includes:
- `-DBUILD_PY_FFI=ON` to enable Python bindings [setup.py:151]().
- `-DBUILD_MULTI_GPU=ON` for distributed inference support [setup.py:152]().
- Linking the `_turbomind` pybind11 module with necessary libraries like `nvidia-nccl` and `nvidia-cuda-runtime` based on the detected CUDA version [setup.py:35-55]().

### Runtime Installation (`docker/install.sh`)

The `docker/install.sh` script performs the final environment setup:

1.  **System Packages**: Installs `libibverbs1`, `rdma-core`, `libmlx5-1` for RDMA support [docker/install.sh:10]().
2.  **CUDA Build Tools**: Installs `cuda-minimal-build-X-Y` based on the version (e.g., `cuda-minimal-build-12-8` for `cu128`) [docker/install.sh:27-33]().
3.  **Python Wheels**:
    *   Installs `nvidia-nvshmem` (version 3.4.5) corresponding to the CUDA version [docker/install.sh:49-53]().
    *   Installs all wheels from the `/wheels` directory (including `lmdeploy` and third-party wheels) [docker/install.sh:55]().
    *   Installs `dlblas` and `dlslime` [docker/install.sh:56]().
4.  **NCCL Patching**: For `cu128`, it explicitly installs `nvidia-nccl-cu12>2.29` to resolve memory leak issues in NCCL 2.27/2.28 and support future GIN features [docker/install.sh:65-70]().

Sources: [docker/install.sh:1-71]()

## CI/CD Workflows

### Docker Image Publishing

The `.github/workflows/docker.yml` workflow automates the publishing of images to Docker Hub. It utilizes a matrix strategy for CUDA versions `cu12.8` and `cu12` [.github/workflows/docker.yml:41]().

**Workflow Logic:**
1.  **Build and Push**: Executes `docker build` with the specific `CUDA_VERSION` argument [.github/workflows/docker.yml:82]().
2.  **Latest Tag**: If the build is for `cu12`, it tags the image as `latest` [.github/workflows/docker.yml:85-90]().
3.  **Release Tag**: If triggered by a version tag (e.g., `v0.1.0`), it tags the image with the release name [.github/workflows/docker.yml:91-97]().
4.  **Ascend Support**: A separate job `publish_ascend_docker_image` builds for the `linux/arm64` platform using `docker/Dockerfile_ascend_a3` [.github/workflows/docker.yml:99-147]().

Sources: [.github/workflows/docker.yml:1-147]()

### Manywheel Builder

For PyPI distribution, LMDeploy uses a "manywheel" builder to create `manylinux` compatible wheels across multiple Python versions (3.10 to 3.13) [.github/workflows/pypi.yml:16]().

-   **Builder Image**: `builder/manywheel/Dockerfile_2014` uses `quay.io/pypa/manylinux2014_x86_64` as a base [builder/manywheel/Dockerfile_2014:3](). It sets up Conda environments for all supported Python versions [builder/manywheel/Dockerfile_2014:32-37]().
-   **Entrypoint**: `builder/manywheel/entrypoint_build.sh` runs inside the container, executes `python -m build --wheel` [builder/manywheel/entrypoint_build.sh:19](), and uses `change_wheel_version` to update the platform tag to include the `manylinux` and `PLAT_NAME` information [builder/manywheel/entrypoint_build.sh:23]().

Sources: [builder/manywheel/Dockerfile_2014:1-45](), [builder/manywheel/entrypoint_build.sh:1-27](), [.github/workflows/pypi.yml:13-54]()

## Platform-Specific Variants

### Jetson Support
The `docker/Dockerfile.jetson` provides support for NVIDIA Jetson devices, verified in the `test_jetson_docker_image` job [.github/workflows/test_docker.yml:106-146]().

### Ascend Support
The `docker/Dockerfile_ascend_a3` provides support for Huawei Ascend NPUs. The CI workflow builds this image specifically for the `linux/arm64` platform [.github/workflows/docker.yml:145]().

### Development Image
The `docker/Dockerfile_dev` is optimized for a development workflow, used in unit testing [.github/workflows/unit_test.yml:42](). It typically includes extra debugging tools and is used as a base for CI testing on A100 nodes [.github/workflows/unit_test.yml:39-43]().

Sources: [.github/workflows/test_docker.yml:106-146](), [.github/workflows/docker.yml:144-147](), [.github/workflows/unit_test.yml:38-48]()

## Containerized Serving Workflows

Once the image is built, LMDeploy can be used for serving via the CLI.

**Common Docker Commands:**

| Action | Command |
| :--- | :--- |
| **Check Env** | `docker run --rm <image> lmdeploy check_env` |
| **Chat** | `docker run --rm -it --gpus all <image> lmdeploy chat <model_path>` |
| **API Server** | `docker run --rm -it --gpus all -p 23333:23333 <image> lmdeploy serve api_server <model_path>` |

The `test-docker` workflow verifies these images by running `lmdeploy check_env` immediately after the build to ensure the environment is correctly configured [.github/workflows/test_docker.yml:57]().

Sources: [.github/workflows/test_docker.yml:54-57]()

---

# Page: Multi-Platform Support

# Multi-Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile_ascend_a2_300i](docker/Dockerfile_ascend_a2_300i)
- [docker/Dockerfile_ascend_a3](docker/Dockerfile_ascend_a3)
- [lmdeploy/pytorch/backends/cuda/attention/__init__.py](lmdeploy/pytorch/backends/cuda/attention/__init__.py)
- [lmdeploy/pytorch/backends/dlinfer/__init__.py](lmdeploy/pytorch/backends/dlinfer/__init__.py)
- [lmdeploy/pytorch/backends/dlinfer/ascend/op_backend.py](lmdeploy/pytorch/backends/dlinfer/ascend/op_backend.py)
- [lmdeploy/pytorch/backends/dlinfer/ascend/utils.py](lmdeploy/pytorch/backends/dlinfer/ascend/utils.py)
- [lmdeploy/pytorch/backends/dlinfer/attention.py](lmdeploy/pytorch/backends/dlinfer/attention.py)
- [lmdeploy/pytorch/backends/dlinfer/camb/op_backend.py](lmdeploy/pytorch/backends/dlinfer/camb/op_backend.py)
- [lmdeploy/pytorch/backends/dlinfer/flash_attention.py](lmdeploy/pytorch/backends/dlinfer/flash_attention.py)
- [lmdeploy/pytorch/backends/dlinfer/linear.py](lmdeploy/pytorch/backends/dlinfer/linear.py)
- [lmdeploy/pytorch/backends/dlinfer/maca/op_backend.py](lmdeploy/pytorch/backends/dlinfer/maca/op_backend.py)
- [lmdeploy/pytorch/backends/dlinfer/moe.py](lmdeploy/pytorch/backends/dlinfer/moe.py)
- [lmdeploy/pytorch/backends/dlinfer/op_backend.py](lmdeploy/pytorch/backends/dlinfer/op_backend.py)
- [lmdeploy/pytorch/backends/dlinfer/qmodules.py](lmdeploy/pytorch/backends/dlinfer/qmodules.py)
- [lmdeploy/pytorch/backends/selector.py](lmdeploy/pytorch/backends/selector.py)
- [lmdeploy/pytorch/configurations/utils.py](lmdeploy/pytorch/configurations/utils.py)
- [lmdeploy/pytorch/engine/executor/dist_utils.py](lmdeploy/pytorch/engine/executor/dist_utils.py)
- [lmdeploy/pytorch/kernels/dispatcher.py](lmdeploy/pytorch/kernels/dispatcher.py)
- [lmdeploy/pytorch/kernels/dlinfer/__init__.py](lmdeploy/pytorch/kernels/dlinfer/__init__.py)
- [lmdeploy/pytorch/kernels/dlinfer/fill_kv_cache.py](lmdeploy/pytorch/kernels/dlinfer/fill_kv_cache.py)
- [lmdeploy/pytorch/kernels/dlinfer/flash_attention.py](lmdeploy/pytorch/kernels/dlinfer/flash_attention.py)
- [lmdeploy/pytorch/kernels/dlinfer/fused_moe.py](lmdeploy/pytorch/kernels/dlinfer/fused_moe.py)
- [lmdeploy/pytorch/kernels/dlinfer/linear.py](lmdeploy/pytorch/kernels/dlinfer/linear.py)
- [lmdeploy/pytorch/kernels/dlinfer/moe_gating_topk_softmax.py](lmdeploy/pytorch/kernels/dlinfer/moe_gating_topk_softmax.py)
- [lmdeploy/pytorch/kernels/dlinfer/pagedattention.py](lmdeploy/pytorch/kernels/dlinfer/pagedattention.py)
- [lmdeploy/pytorch/kernels/dlinfer/w8a8_kernels.py](lmdeploy/pytorch/kernels/dlinfer/w8a8_kernels.py)
- [requirements/runtime_ascend.txt](requirements/runtime_ascend.txt)
- [requirements/runtime_camb.txt](requirements/runtime_camb.txt)
- [requirements/runtime_cuda.txt](requirements/runtime_cuda.txt)
- [requirements/runtime_maca.txt](requirements/runtime_maca.txt)
- [requirements/runtime_rocm.txt](requirements/runtime_rocm.txt)

</details>



This document describes LMDeploy's multi-platform capabilities, including support for NVIDIA CUDA, Huawei Ascend NPUs, AMD ROCm GPUs, Cambricon MLUs, and Maca accelerators. It covers device-specific initialization, the `dlinfer` backend abstraction, and platform-specific considerations for inference and quantization.

## Overview of Supported Platforms

LMDeploy supports multiple hardware platforms primarily through its PyTorch engine, which utilizes a device abstraction layer to route operations to hardware-specific kernels.

### Platform Support Matrix

| Platform | Device Type | Engine Support | Key Features |
|----------|-------------|----------------|--------------|
| NVIDIA CUDA | `cuda` | TurboMind & PyTorch | Full feature set, all quantization methods (AWQ, W8A8, FP8) |
| Huawei Ascend | `ascend` | PyTorch | Support for Atlas 800T (A2/A3) and 300I Duo, Graph mode, KV INT8 |
| AMD ROCm | `rocm` | PyTorch | Support for Instinct series via ROCm toolkit |
| Cambricon | `camb` | PyTorch | Support for MLU accelerators via `dlinfer-camb` |
| Maca | `maca` | PyTorch | Support for Maca accelerators via `dlinfer-maca` |

**Sources:** [requirements/runtime_cuda.txt:3-13](), [requirements/runtime_ascend.txt:5-10](), [requirements/runtime_rocm.txt:1-5](), [requirements/runtime_camb.txt:3-9](), [requirements/runtime_maca.txt:3-10]()

### Multi-Platform Architecture with dlinfer

LMDeploy leverages the `dlinfer` library as a unified interface for non-CUDA accelerators. This allows a shared implementation of high-level logic while dispatching to device-specific kernels. The `selector` module is responsible for choosing the appropriate backend based on the environment.

```mermaid
graph TD
    subgraph "LMDeploy PyTorch Engine"
        PE["PytorchEngine"]
        LBS["lmdeploy.pytorch.backends.selector.get_backend"]
    end

    subgraph "Hardware Specific Backends"
        direction TB
        AB["AscendOpsBackend"]
        MB["MacaOpsBackend"]
        CB["CambOpsBackend"]
    end

    subgraph "dlinfer Abstraction Layer"
        DOB["DlinferOpsBackend"]
        DK["dlinfer.ops"]
    end

    PE --> LBS
    LBS --> AB
    LBS --> MB
    LBS --> CB

    AB -- "inherits" --> DOB
    MB -- "inherits" --> DOB
    CB -- "inherits" --> DOB

    DOB --> DK
    DK -->|"Dispatch"| HW["NPU / MLU / GPU"]
```

**Figure 1: Multi-Platform Backend Abstraction via dlinfer**

**Sources:** [lmdeploy/pytorch/backends/dlinfer/ascend/op_backend.py:117-127](), [lmdeploy/pytorch/backends/dlinfer/maca/op_backend.py:13-20](), [lmdeploy/pytorch/backends/dlinfer/camb/op_backend.py:12-19](), [lmdeploy/pytorch/kernels/dlinfer/pagedattention.py:4-5](), [lmdeploy/pytorch/backends/selector.py:9-10]()

## Huawei Ascend Support

LMDeploy provides deep integration for Huawei Ascend hardware (Atlas 800T A2/A3, Atlas 300I Duo) through the `AscendOpsBackend` [lmdeploy/pytorch/backends/dlinfer/ascend/op_backend.py:117-118]().

### Device Identification and Versioning
The `SocVersion` class identifies the specific Ascend hardware to apply version-specific optimizations, such as block shapes for Paged Attention [lmdeploy/pytorch/backends/dlinfer/ascend/op_backend.py:24-60]().

| Function | Purpose | Logic |
|----------|---------|-------|
| `is_Ascend910()` | Identifies 910 series | Checks if `device_name()` starts with 'Ascend910' [lmdeploy/pytorch/backends/dlinfer/ascend/op_backend.py:44-45]() |
| `is_A2()` | Identifies A2 architecture | Checks if SOC version is between 220 and 225 [lmdeploy/pytorch/backends/dlinfer/ascend/op_backend.py:53-54]() |
| `is_A3()` | Identifies A3 architecture | Checks if SOC version is between 250 and 255 [lmdeploy/pytorch/backends/dlinfer/ascend/op_backend.py:57-58]() |

**Sources:** [lmdeploy/pytorch/backends/dlinfer/ascend/op_backend.py:24-59]()

### KV Cache and Attention Implementation
Ascend utilizes Paged Attention via `dlinfer`. The `AscendOpsBackend` manages the sequence lengths and block offsets required by the NPU kernels. It handles both `prefill_attention` (with or without cache) and `paged_token_attention` for decoding [lmdeploy/pytorch/kernels/dlinfer/pagedattention.py:8-185]().

```mermaid
graph LR
    subgraph "AscendOpsBackend::update_step_context"
        SC["step_context"]
        TC["Type_Casting_to_int32"]
        SL["get_cpu_seqlens"]
    end

    subgraph "Attention_Execution"
        AM["DlinferAttentionMetadata"]
        PA["paged_attention_fwd"]
        FKV["fill_kv_cache"]
    end

    SC --> TC
    TC --> SL
    SL --> AM
    AM --> PA
    FKV --> PA
```

**Figure 2: Data Flow for Ascend Attention Metadata**

**Sources:** [lmdeploy/pytorch/backends/dlinfer/ascend/op_backend.py:154-185](), [lmdeploy/pytorch/kernels/dlinfer/pagedattention.py:115-140](), [lmdeploy/pytorch/backends/dlinfer/attention.py:54-57]()

### Ascend Quantization Support
Ascend supports several quantization schemes to optimize memory and performance. The `AscendKVQuantMeta` class handles loading scales and offsets from record files for KV-cache quantization [lmdeploy/pytorch/backends/dlinfer/ascend/op_backend.py:72-114]().

*   **KV Cache Quantization:** Supports offline INT8 KV-cache quantization. It parses record files for `scale` and `offset` pairs, supporting both per-layer and per-K/V channel scales [lmdeploy/pytorch/backends/dlinfer/ascend/op_backend.py:80-104]().
*   **W8A8 Support:** Integrated via `w8a8_kernels.py` using `dlinfer` operations [lmdeploy/pytorch/kernels/dlinfer/w8a8_kernels.py:1-10]().

**Sources:** [lmdeploy/pytorch/backends/dlinfer/ascend/op_backend.py:72-114](), [lmdeploy/pytorch/kernels/dlinfer/w8a8_kernels.py:1-10]()

## Maca and Cambricon Support

Support for Maca and Cambricon platforms is implemented via specialized `OpsBackend` classes that inherit from `DlinferOpsBackend`.

### Maca Implementation Details
The `MacaOpsBackend` manages device-specific metadata, including `kv_start_indices` for the prefill and decoding phases [lmdeploy/pytorch/backends/dlinfer/maca/op_backend.py:13-20]().

*   **Prefill Phase:** Calculates `kv_start_indices` by mapping history length and query sequence length to the slot table [lmdeploy/pytorch/backends/dlinfer/maca/op_backend.py:81-90]().
*   **Decoding Phase:** Gathers the single last block offset to update the KV cache for the new token [lmdeploy/pytorch/backends/dlinfer/maca/op_backend.py:73-76]().

**Sources:** [lmdeploy/pytorch/backends/dlinfer/maca/op_backend.py:13-108]()

### Hardware Specific Block Shapes
Each backend defines the expected shape of KV cache blocks, which varies by hardware architecture.

| Backend | K Block Shape | V Block Shape |
|---------|---------------|---------------|
| `AscendOpsBackend` | `(block_size, num_heads, head_size)` | `(block_size, num_heads, head_size)` |
| `MacaOpsBackend` | `(block_size, num_heads, head_size)` | `(block_size, num_heads, head_size)` |

**Sources:** [lmdeploy/pytorch/backends/dlinfer/ascend/op_backend.py:130-151](), [lmdeploy/pytorch/backends/dlinfer/maca/op_backend.py:23-38]()

## Linear and MoE Support

### Linear Layer
The `DlinferLinearImpl` handles weight transformations and forward passes for non-CUDA platforms [lmdeploy/pytorch/backends/dlinfer/linear.py:12-33](). It supports a specialized layout for NPUs via the `DLINFER_LINEAR_USE_NN_LAYOUT` environment variable, which triggers a weight transpose [lmdeploy/pytorch/backends/dlinfer/linear.py:17-19]().

**Sources:** [lmdeploy/pytorch/backends/dlinfer/linear.py:12-33]()

### Mixture of Experts (MoE)
The MoE implementation for `dlinfer` backends supports Expert Parallelism (EP) and fused execution [lmdeploy/pytorch/backends/dlinfer/moe.py:1-15]().

1.  **DlinferSoftmaxTopKImpl:** Implements the gating logic using `moe_gating_topk_softmax` [lmdeploy/pytorch/backends/dlinfer/moe.py:17-31]().
2.  **DlinferFusedMoEImpl:** Implements expert execution via `fused_moe`. If `ep_size > 1`, it calculates `expert_ids_per_ep_rank` to handle token routing across distributed ranks [lmdeploy/pytorch/backends/dlinfer/moe.py:43-63]().

**Sources:** [lmdeploy/pytorch/backends/dlinfer/moe.py:17-63](), [lmdeploy/pytorch/kernels/dlinfer/fused_moe.py:7-12]()

## Hardware Constraints and Requirements

| Platform | Dependencies | Constraints |
|----------|--------------|-------------|
| **Ascend** | `torch-npu`, `dlinfer-ascend` | Requires `torch>=2.3.1`, `torch-npu>=2.3.1` [requirements/runtime_ascend.txt:8-9](). |
| **Cambricon** | `dlinfer-camb` | Requires `accelerate==1.2.0`, `torch<=2.6.0` [requirements/runtime_camb.txt:3-8](). |
| **Maca** | `dlinfer-maca` | Requires `triton>=2.1.0`, `accelerate==0.32.1` [requirements/runtime_maca.txt:3-10](). |
| **ROCm** | ROCm Toolkit | Standard PyTorch ROCm support [requirements/runtime_rocm.txt:1-5](). |

**Sources:** [requirements/runtime_ascend.txt:5-9](), [requirements/runtime_camb.txt:3-8](), [requirements/runtime_maca.txt:3-10]()

---

# Page: Performance Optimization Features

# Performance Optimization Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmdeploy/pytorch/backends/blockedf8_modules.py](lmdeploy/pytorch/backends/blockedf8_modules.py)
- [lmdeploy/pytorch/backends/cuda/blockedf8_modules.py](lmdeploy/pytorch/backends/cuda/blockedf8_modules.py)
- [lmdeploy/pytorch/backends/cuda/graph_runner.py](lmdeploy/pytorch/backends/cuda/graph_runner.py)
- [lmdeploy/pytorch/backends/cuda/moe/__init__.py](lmdeploy/pytorch/backends/cuda/moe/__init__.py)
- [lmdeploy/pytorch/backends/cuda/moe/ep_utils.py](lmdeploy/pytorch/backends/cuda/moe/ep_utils.py)
- [lmdeploy/pytorch/backends/cuda/moe/w8a8.py](lmdeploy/pytorch/backends/cuda/moe/w8a8.py)
- [lmdeploy/pytorch/backends/cuda/op_backend.py](lmdeploy/pytorch/backends/cuda/op_backend.py)
- [lmdeploy/pytorch/backends/cuda/token_dispatcher.py](lmdeploy/pytorch/backends/cuda/token_dispatcher.py)
- [lmdeploy/pytorch/backends/cuda/warmup_manager.py](lmdeploy/pytorch/backends/cuda/warmup_manager.py)
- [lmdeploy/pytorch/backends/default/token_dispatcher.py](lmdeploy/pytorch/backends/default/token_dispatcher.py)
- [lmdeploy/pytorch/backends/graph_runner.py](lmdeploy/pytorch/backends/graph_runner.py)
- [lmdeploy/pytorch/backends/moe.py](lmdeploy/pytorch/backends/moe.py)
- [lmdeploy/pytorch/backends/token_dispatcher.py](lmdeploy/pytorch/backends/token_dispatcher.py)
- [lmdeploy/pytorch/check_env/triton.py](lmdeploy/pytorch/check_env/triton.py)
- [lmdeploy/pytorch/kernels/__init__.py](lmdeploy/pytorch/kernels/__init__.py)
- [lmdeploy/pytorch/kernels/cuda/apply_rotary_pos_emb.py](lmdeploy/pytorch/kernels/cuda/apply_rotary_pos_emb.py)
- [lmdeploy/pytorch/kernels/cuda/bitonic_topk.py](lmdeploy/pytorch/kernels/cuda/bitonic_topk.py)
- [lmdeploy/pytorch/kernels/cuda/blocked_fp8_fused_moe.py](lmdeploy/pytorch/kernels/cuda/blocked_fp8_fused_moe.py)
- [lmdeploy/pytorch/kernels/cuda/blocked_gemm_fp8.py](lmdeploy/pytorch/kernels/cuda/blocked_gemm_fp8.py)
- [lmdeploy/pytorch/kernels/cuda/flashattention.py](lmdeploy/pytorch/kernels/cuda/flashattention.py)
- [lmdeploy/pytorch/kernels/cuda/fused_moe.py](lmdeploy/pytorch/kernels/cuda/fused_moe.py)
- [lmdeploy/pytorch/kernels/cuda/rms_norm.py](lmdeploy/pytorch/kernels/cuda/rms_norm.py)
- [lmdeploy/pytorch/kernels/cuda/utils.py](lmdeploy/pytorch/kernels/cuda/utils.py)
- [lmdeploy/pytorch/kernels/cuda/w8a8_fused_moe.py](lmdeploy/pytorch/kernels/cuda/w8a8_fused_moe.py)
- [lmdeploy/pytorch/model_inputs.py](lmdeploy/pytorch/model_inputs.py)
- [lmdeploy/pytorch/models/utils/cudagraph.py](lmdeploy/pytorch/models/utils/cudagraph.py)
- [lmdeploy/pytorch/multimodal/data_type.py](lmdeploy/pytorch/multimodal/data_type.py)
- [src/turbomind/kernels/ban_bad_words.cu](src/turbomind/kernels/ban_bad_words.cu)
- [src/turbomind/kernels/gpt_kernels.cu](src/turbomind/kernels/gpt_kernels.cu)
- [src/turbomind/kernels/reduce_kernel_utils.cuh](src/turbomind/kernels/reduce_kernel_utils.cuh)
- [src/turbomind/kernels/sampling_kernels.cu](src/turbomind/kernels/sampling_kernels.cu)
- [src/turbomind/kernels/sampling_penalty_kernels.cu](src/turbomind/kernels/sampling_penalty_kernels.cu)
- [src/turbomind/kernels/sampling_topk_kernels.cu](src/turbomind/kernels/sampling_topk_kernels.cu)
- [src/turbomind/kernels/sampling_topk_kernels.h](src/turbomind/kernels/sampling_topk_kernels.h)
- [src/turbomind/kernels/sampling_topp_kernels.cu](src/turbomind/kernels/sampling_topp_kernels.cu)
- [src/turbomind/kernels/sampling_topp_kernels.h](src/turbomind/kernels/sampling_topp_kernels.h)
- [src/turbomind/models/llama/llama_kernels.cu](src/turbomind/models/llama/llama_kernels.cu)
- [src/turbomind/models/llama/llama_kernels.h](src/turbomind/models/llama/llama_kernels.h)
- [tests/pytorch/engine/test_cudagraph_capture_batch_sizes.py](tests/pytorch/engine/test_cudagraph_capture_batch_sizes.py)
- [tests/pytorch/kernel/test_apply_rotary.py](tests/pytorch/kernel/test_apply_rotary.py)
- [tests/pytorch/kernel/test_flash_attention.py](tests/pytorch/kernel/test_flash_attention.py)
- [tests/pytorch/kernel/test_fuse_moe_blocked_fp8.py](tests/pytorch/kernel/test_fuse_moe_blocked_fp8.py)
- [tests/pytorch/kernel/test_fused_moe.py](tests/pytorch/kernel/test_fused_moe.py)
- [tests/pytorch/kernel/test_gemm_fp8.py](tests/pytorch/kernel/test_gemm_fp8.py)
- [tests/pytorch/kernel/test_multinomial_sampling.py](tests/pytorch/kernel/test_multinomial_sampling.py)
- [tests/pytorch/kernel/test_rms_norm.py](tests/pytorch/kernel/test_rms_norm.py)

</details>



This page details the performance optimization techniques implemented in LMDeploy to achieve high-throughput, low-latency inference for Large Language Models (LLMs) and Vision-Language Models (VLMs). These optimizations span memory management, attention computation, batching strategies, and execution efficiency.

## Overview

LMDeploy achieves significant request throughput improvements through a combination of memory-efficient algorithms, optimized CUDA/Triton kernels, and intelligent batching strategies. The core optimizations include:

- **Memory Management**: Paged Attention with blocked KV cache, cache quantization (INT4/INT8/FP8), and automatic prefix caching [lmdeploy/pytorch/backends/cuda/op_backend.py:90-115]().
- **Attention Computation**: Flash Attention 2/3 via `TritonAttentionBuilder` [lmdeploy/pytorch/backends/cuda/op_backend.py:28-30](), FlashMLA for DeepSeek models [lmdeploy/pytorch/backends/cuda/op_backend.py:118-132](), and Split-K Decoding.
- **Batching**: Persistent batching and dynamic split & fuse in the engine loop.
- **Execution**: CUDA Graph via `CUDAGraphRunner` [lmdeploy/pytorch/backends/cuda/graph_runner.py:166-173]() and high-performance custom Triton kernels for MoE, Linear layers, and Mamba-based architectures.
- **Quantization**: Support for W4A16, W8A8, and FP8 (E4M3) with blocked scaling factors [lmdeploy/pytorch/kernels/cuda/blocked_gemm_fp8.py:158-173]().

Sources: [lmdeploy/pytorch/backends/cuda/op_backend.py:14-81](), [lmdeploy/pytorch/backends/cuda/graph_runner.py:166-173](), [lmdeploy/pytorch/kernels/cuda/blocked_gemm_fp8.py:158-173]()

## Memory Management Optimizations

### Paged Attention and Blocked KV Cache
LMDeploy implements **Paged Attention** to manage memory during inference. The KV cache is divided into fixed-size blocks. The `CudaOpsBackend` provides the block shapes for K and V caches based on the model configuration.

Title: Logical to Physical KV Cache Mapping
```mermaid
graph TD
    subgraph "Logical_to_Physical_Mapping"
        Logical["Logical Sequence<br/>(Tokens 0...N)"]
        BlockOffsets["block_offsets Tensor<br/>(Indices into Physical Cache)"]
        PhysicalCache["Physical KV Cache<br/>(Blocked Memory)"]
        
        Logical --> BlockOffsets
        BlockOffsets --> PhysicalCache
    end

    subgraph "Code_Entities"
        TritonAttentionMetadata["TritonAttentionMetadata<br/>lmdeploy.pytorch.backends.cuda.attention"]
        CudaOpsBackend["CudaOpsBackend<br/>lmdeploy.pytorch.backends.cuda.op_backend"]
        PagedAttentionKernel["_fwd_grouped_split_kernel<br/>lmdeploy.pytorch.kernels.cuda.pagedattention"]
    end

    TritonAttentionMetadata -- "contains" --> BlockOffsets
    CudaOpsBackend -- "defines_shape" --> PhysicalCache
    PagedAttentionKernel -- "reads" --> BlockOffsets
```

- `get_k_block_shape`: Returns `(block_size, num_heads, head_size)` [lmdeploy/pytorch/backends/cuda/op_backend.py:90-101]().
- `get_v_block_shape`: Returns `(block_size, num_heads, head_size)` [lmdeploy/pytorch/backends/cuda/op_backend.py:103-115]().

Sources: [lmdeploy/pytorch/backends/cuda/op_backend.py:90-115](), [lmdeploy/pytorch/backends/cuda/op_backend.py:23-27]()

## Attention and Recurrent Optimizations

### Flash Attention and Prefill Kernels
LMDeploy utilizes optimized Triton kernels for attention prefilling. The `_flash_prefill_fwd_kernel` implements a high-performance attention mechanism with support for causal masking, window sizes, and logit softcapping [lmdeploy/pytorch/kernels/cuda/flashattention.py:164-203](). It leverages Triton's `tl.dot` for efficient matrix multiplication [lmdeploy/pytorch/kernels/cuda/flashattention.py:72-76]() and `tl_exp2` for softmax scaling [lmdeploy/pytorch/kernels/cuda/flashattention.py:125-127]().

### FlashMLA for DeepSeek
For DeepSeek models, LMDeploy supports **FlashMLA**, which optimizes Multi-Head Latent Attention (MLA). The system updates MLA metadata including `tile_scheduler_metadata` and `num_splits` using `flash_mla.get_mla_metadata` [lmdeploy/pytorch/backends/cuda/op_backend.py:120-132](). This is integrated into the `CudaGraphMeta` to support CUDA Graph execution for DeepSeek architectures [lmdeploy/pytorch/models/utils/cudagraph.py:176-191]().

Sources: [lmdeploy/pytorch/kernels/cuda/flashattention.py:164-203](), [lmdeploy/pytorch/backends/cuda/op_backend.py:118-132](), [lmdeploy/pytorch/models/utils/cudagraph.py:176-191]()

## MoE and FP8 Optimizations

### Fused MoE
LMDeploy features a **Fused MoE** kernel that combines expert routing and computation to reduce kernel launch overhead.

- **Standard Fused MoE**: `fused_moe_kernel` implements routing and expert GEMMs with Triton autotuning [lmdeploy/pytorch/kernels/cuda/fused_moe.py:172-201]().
- **FP8 Blocked MoE**: `fused_moe_blocked_f8_kernel` uses blocked quantization for both weights and activations, supporting fine-grained scaling via `group_ak`, `group_bk`, and `group_bn` [lmdeploy/pytorch/kernels/cuda/blocked_fp8_fused_moe.py:28-66]().

The routing logic is split into two phases:
1. **Phase 1**: Sorts within CTA and uses atomic operations to count tokens per expert (`_sorted_idx_phase1_kernel`) [lmdeploy/pytorch/kernels/cuda/fused_moe.py:97-127]().
2. **Phase 2**: Scatters sorted indices using the cumsum result to prepare for expert computation (`_sorted_idx_phase2_kernel`) [lmdeploy/pytorch/kernels/cuda/fused_moe.py:129-165]().

For distributed MoE, LMDeploy integrates **DeepEP** for high-performance token dispatching and combining [lmdeploy/pytorch/backends/cuda/token_dispatcher.py:104-117](). The `DeepEPTokenDispatcher` manages RDMA and NVLink buffers to optimize cross-node expert communication [lmdeploy/pytorch/backends/cuda/token_dispatcher.py:173-185]().

Sources: [lmdeploy/pytorch/kernels/cuda/fused_moe.py:97-201](), [lmdeploy/pytorch/kernels/cuda/blocked_fp8_fused_moe.py:28-66](), [lmdeploy/pytorch/backends/cuda/token_dispatcher.py:104-185]()

### Blocked FP8 Linear Layers
For dense layers, LMDeploy implements blocked FP8 GEMM using Triton or DeepGemm.
- **Quantization**: `quant_fp8` and `quant_fp8_tma` (for Hopper architectures) convert activations to FP8 with per-block scaling [lmdeploy/pytorch/kernels/cuda/blocked_gemm_fp8.py:158-190]().
- **Implementation Selection**: `TritonLinearBlockedF8Builder` attempts to use `DeepGemmLinearBlockedF8Impl` if the library is available, otherwise falling back to `TritonLinearBlockedF8Impl` [lmdeploy/pytorch/backends/cuda/blockedf8_modules.py:57-70]().
- **Hopper Optimization**: `DeepGemmLinearBlockedF8Impl` includes a warmup phase to compile and optimize kernels for various token counts (`m` alignments) [lmdeploy/pytorch/backends/cuda/blockedf8_modules.py:88-109]().

Sources: [lmdeploy/pytorch/kernels/cuda/blocked_gemm_fp8.py:158-190](), [lmdeploy/pytorch/backends/cuda/blockedf8_modules.py:57-136]()

## Execution Optimizations

### CUDA Graph
CUDA Graph is used to eliminate CPU-side kernel launch overhead during the decoding phase. The `CUDAGraphRunner` manages multiple captured graphs for different batch sizes.

Title: CUDA Graph Runner and Model Integration
```mermaid
graph LR
    subgraph "Capture_and_Replay"
        CUDAGraphRunner["CUDAGraphRunner<br/>lmdeploy.pytorch.backends.cuda.graph_runner"]
        SingleRunner["CUDASingleGraphRunner<br/>(Per Batch Size)"]
        GraphMap["_runner_map<br/>(Key: batch_size)"]
        
        CUDAGraphRunner --> GraphMap
        GraphMap --> SingleRunner
    end

    subgraph "Model_Integration"
        CudaGraphMixin["CudaGraphMixin<br/>lmdeploy.pytorch.models.utils.cudagraph"]
        StepContext["StepContext<br/>lmdeploy.pytorch.model_inputs"]
    end

    SingleRunner -- "captures_via" --> CudaGraphMixin
    CudaGraphMixin -- "accesses" --> StepContext
    SingleRunner -- "replays" --> CUDAGraph["torch.cuda.CUDAGraph"]
```

- **Batch Size Strategy**: `_get_capture_batch_size_impl` defines the batch sizes for which graphs are captured, using a mix of power-of-2 and fixed steps to balance memory and coverage [lmdeploy/pytorch/backends/cuda/graph_runner.py:41-57]().
- **Buffer Management**: `CudaGraphMixin` provides `make_buffers_cudagraph` and `fill_buffers_cudagraph` to manage static memory addresses required for graph replay [lmdeploy/pytorch/models/utils/cudagraph.py:145-210]().

Sources: [lmdeploy/pytorch/backends/cuda/graph_runner.py:41-159](), [lmdeploy/pytorch/models/utils/cudagraph.py:88-210](), [lmdeploy/pytorch/model_inputs.py:17-17]()

### Speculative Decoding Support
LMDeploy supports speculative decoding, which requires handling multi-token decoding queries. On CUDA backends, this is optimized using FlashAttention-3 (FA3) when available, as standard paged attention kernels are typically optimized for single-token decoding [lmdeploy/pytorch/backends/cuda/graph_runner.py:181-190](). The `CudaGraphMeta` tracks `use_fa3_decoding` to enable these optimized paths during graph replay [lmdeploy/pytorch/models/utils/cudagraph.py:82-82]().

Sources: [lmdeploy/pytorch/backends/cuda/graph_runner.py:181-195](), [lmdeploy/pytorch/models/utils/cudagraph.py:82-82]()

---

# Page: Performance and Benchmarking

# Performance and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/benchmark_chat_completion.py](benchmark/benchmark_chat_completion.py)
- [benchmark/benchmark_guided.py](benchmark/benchmark_guided.py)
- [benchmark/benchmark_pipeline.py](benchmark/benchmark_pipeline.py)
- [benchmark/benchmark_serving.py](benchmark/benchmark_serving.py)
- [benchmark/benchmark_throughput.py](benchmark/benchmark_throughput.py)
- [benchmark/lmdeploy.yml](benchmark/lmdeploy.yml)
- [benchmark/profile_pipeline_api.py](benchmark/profile_pipeline_api.py)
- [benchmark/profile_restful_api.py](benchmark/profile_restful_api.py)
- [benchmark/profile_throughput.py](benchmark/profile_throughput.py)
- [docs/en/advance/spec_decoding.md](docs/en/advance/spec_decoding.md)
- [docs/zh_cn/advance/spec_decoding.md](docs/zh_cn/advance/spec_decoding.md)
- [lmdeploy/metrics/loggers.py](lmdeploy/metrics/loggers.py)
- [lmdeploy/metrics/metrics_processor.py](lmdeploy/metrics/metrics_processor.py)
- [lmdeploy/metrics/stats.py](lmdeploy/metrics/stats.py)
- [lmdeploy/profiler.py](lmdeploy/profiler.py)
- [lmdeploy/pytorch/utils.py](lmdeploy/pytorch/utils.py)
- [tests/test_lmdeploy/test_metrics_loggers.py](tests/test_lmdeploy/test_metrics_loggers.py)

</details>



This document provides an overview of LMDeploy's performance evaluation capabilities and benchmarking infrastructure. It covers the tools, methodologies, and metrics used to measure inference performance across different backends, hardware configurations, and workloads.

For detailed information about specific benchmarking utilities and how to run performance tests, see [Benchmarking Tools](#7.1).

## Purpose and Scope

LMDeploy includes a comprehensive benchmarking system to evaluate inference performance across multiple dimensions:

- **Throughput measurement**: Requests per second and tokens per second under concurrent load.
- **Latency profiling**: Time-to-first-token (TTFT), inter-token latency (ITL), and end-to-end request latency.
- **Backend comparison**: Performance evaluation of TurboMind vs PyTorch engines.
- **Configuration optimization**: Testing different parallelism strategies (TP/DP/EP), batch sizes, and caching configurations.
- **Hardware utilization**: GPU KV cache memory usage and prefix caching efficiency.
- **Guided Decoding Overhead**: Measuring the performance impact of JSON schema or regex constraints on generation.

The benchmarking tools support offline inference profiling, pipeline API testing, and live OpenAI-compatible API server performance evaluation.

## Benchmark Architecture

The benchmarking system is built around a unified profiling infrastructure that works with both inference backends and can measure performance under various configurations.

```mermaid
graph TB
    subgraph "Benchmark Entry Points"
        ProfileThroughput["profile_throughput.py<br/>Offline throughput benchmark"]
        ProfileRestful["profile_restful_api.py<br/>API server benchmark"]
        ProfilePipeline["profile_pipeline_api.py<br/>Pipeline API benchmark"]
        ProfileGuided["benchmark_guided.py<br/>Guided decoding overhead"]
        BenchmarkServing["benchmark_serving.py<br/>YAML-based orchestration"]
        BenchmarkChat["benchmark_chat_completion.py<br/>OpenAI-compatible sweep"]
    end
    
    subgraph "Dataset Loading"
        ShareGPT["ShareGPT Dataset<br/>sample_sharegpt_requests()"]
        RandomDataset["Random Dataset<br/>sample_random_requests()"]
        DatasetSampler["Dataset Sampler<br/>Filter and prepare requests"]
    end
    
    subgraph "Profiling Infrastructure"
        Profiler["Profiler<br/>lmdeploy/profiler.py"]
        Session["Session<br/>Per-request tracking"]
    end
    
    subgraph "Engine Wrapper"
        EngineClass["Engine<br/>Unified interface"]
        TMBackend["TurboMind.from_pretrained()"]
        PTBackend["PytorchEngine.from_pretrained()"]
        PipelineAPI["pipeline()<br/>lmdeploy/api.py"]
    end
    
    subgraph "Inference Execution"
        AsyncInfer["async_stream_infer()<br/>Token generation"]
        StreamInfer["stream_infer()<br/>Pipeline streaming"]
        RestAPI["POST /v1/chat/completions<br/>AIOHTTP request"]
    end
    
    subgraph "Metrics Collection"
        SessionTick["sess.tick(n_token)<br/>Progress tracking"]
        SessionFinish["sess.finish(status)<br/>Request completion"]
        MetricsCompute["compute_metrics()<br/>Aggregate statistics"]
    end
    
    subgraph "Output"
        Summary["summarize()<br/>Console output"]
        CSV["save_csv()<br/>Results export"]
    end
    
    ProfileThroughput --> ShareGPT
    ProfileThroughput --> RandomDataset
    ProfileRestful --> ShareGPT
    BenchmarkServing --> ProfileRestful
    ProfileGuided --> ShareGPT
    BenchmarkChat --> ShareGPT
    
    ShareGPT --> DatasetSampler
    RandomDataset --> DatasetSampler
    
    DatasetSampler --> Profiler
    Profiler --> Session
    
    ProfileThroughput --> EngineClass
    ProfilePipeline --> PipelineAPI
    ProfileGuided --> PipelineAPI
    
    EngineClass --> TMBackend
    EngineClass --> PTBackend
    
    TMBackend --> AsyncInfer
    PTBackend --> AsyncInfer
    PipelineAPI --> StreamInfer
    ProfileRestful --> RestAPI
    BenchmarkChat --> RestAPI
    
    AsyncInfer --> SessionTick
    StreamInfer --> SessionTick
    RestAPI --> SessionTick
    
    SessionTick --> SessionFinish
    SessionFinish --> MetricsCompute
    
    MetricsCompute --> Summary
    MetricsCompute --> CSV
```

**Sources:** [benchmark/profile_throughput.py:134-220](), [benchmark/profile_pipeline_api.py:132-185](), [benchmark/profile_restful_api.py:159-205](), [benchmark/benchmark_serving.py:92-111](), [benchmark/benchmark_guided.py:34-46](), [benchmark/benchmark_chat_completion.py:1-12]()

## Benchmark Datasets

LMDeploy's benchmarking tools support two types of datasets for generating realistic workloads:

### ShareGPT Dataset

The ShareGPT dataset contains real conversational data from users, providing realistic input/output length distributions. The benchmark uses the first turn as the prompt and the second turn to determine expected output length.

| Feature | Description |
|---------|-------------|
| **Function** | `sample_sharegpt_requests()` |
| **Format** | JSON with conversation turns [benchmark/profile_throughput.py:32-37]() |
| **Filtering** | Sequences between 4-1024 input tokens, 4-2048 total tokens [benchmark/profile_throughput.py:55-60]() |
| **Sampling** | Random shuffle, configurable request count [benchmark/profile_throughput.py:40-45]() |
| **Output Control** | Optional fixed output length override [benchmark/profile_throughput.py:27-30]() |

### Random Dataset

For controlled testing scenarios, the random dataset generates requests with specified input/output length distributions:

| Feature | Description |
|---------|-------------|
| **Function** | `sample_random_requests()` |
| **Input Length** | Sampled from `[input_len * range_ratio, input_len]` [benchmark/profile_throughput.py:77-81]() |
| **Output Length** | Sampled from `[output_len * range_ratio, output_len]` [benchmark/profile_throughput.py:82-86]() |
| **Content Source** | ShareGPT tokens repeated/truncated to target length [benchmark/profile_throughput.py:89-119]() |

**Sources:** [benchmark/profile_throughput.py:23-131](), [benchmark/profile_pipeline_api.py:20-129]()

## Profiling Infrastructure

### Engine Wrapper

The `Engine` class in the benchmark scripts provides a unified interface for both TurboMind and PyTorch backends, managing the underlying model instances and tokenizer.

| Class/Method | Role |
|--------------|------|
| `Engine.__init__` | Initializes `TurboMind` or `PytorchEngine` based on config [benchmark/profile_throughput.py:136-154]() |
| `Engine._inference` | Manages the asynchronous inference loop for concurrent requests [benchmark/profile_throughput.py:157-161]() |
| `Profiler.compute_metrics` | Aggregates session data into TTFT, TPOT, and throughput metrics [lmdeploy/profiler.py:48-103]() |

### Session Tracking

Each request is tracked through a `Session` object that records timing and token generation progress:

- `Session.tick(n_token)`: Records the timestamp and current token count [lmdeploy/profiler.py:22-24]().
- `Session.finish(status)`: Marks the request as SUCCESS or FAIL [lmdeploy/profiler.py:26-27]().
- `Profiler.save_csv()`: Exports results including `mean_ttft_ms`, `mean_tpot_ms`, and `request_throughput` [lmdeploy/profiler.py:139-173]().

### Specialized Benchmarking

- **Guided Decoding**: `benchmark_guided.py` measures overhead of JSON/Regex constraints. It focuses on **TPOT / ITL** (per-token latency) as the primary metric because constraints bias output length [benchmark/README.md:39-46]().
- **Chat Completion Sweep**: `benchmark_chat_completion.py` performs concurrency/RPS sweeps against OpenAI-compatible endpoints, recording latency traces for TTFT/ITL/TPOT [benchmark/benchmark_chat_completion.py:1-12]().

**Sources:** [benchmark/profile_throughput.py:134-175](), [benchmark/benchmark_guided.py:34-46](), [benchmark/benchmark_chat_completion.py:65-110](), [lmdeploy/profiler.py:9-173]()

## Real-time Monitoring and Metrics

LMDeploy includes a sophisticated metrics collection system for live monitoring, supporting console logging and Prometheus/Grafana integration.

### Metrics Collection Pipeline

The `MetricsProcessor` serves as a central hub for collecting statistics from the inference engines and API server.

```mermaid
graph TD
    subgraph "Data Generation"
        AsyncEngine["AsyncEngine<br/>lmdeploy/serve/core/async_engine.py"]
        Scheduler["Scheduler<br/>lmdeploy/pytorch/engine/scheduler.py"]
        BlockTrie["BlockTrie<br/>lmdeploy/pytorch/paging/block_trie.py"]
    end

    subgraph "Processor"
        MP["MetricsProcessor<br/>lmdeploy/metrics/metrics_processor.py"]
        MQueue["metrics_queue<br/>asyncio.Queue"]
    end

    subgraph "Loggers"
        LoggingLogger["LoggingStatLogger<br/>Console print()"]
        PrometheusLogger["PrometheusStatLogger<br/>Prometheus client"]
    end

    AsyncEngine -->|queue_update| MP
    Scheduler -->|update_schedule_stats| MP
    BlockTrie -->|stats.hit_rate| Scheduler
    MP --> MQueue
    MQueue -->|record_iteration| LoggingLogger
    MQueue -->|record_iteration| PrometheusLogger
```

**Sources:** [lmdeploy/metrics/metrics_processor.py:14-31](), [lmdeploy/metrics/loggers.py:34-131](), [lmdeploy/metrics/stats.py:90-94]()

### Core Metrics

The system tracks `SchedulerStats` and `RequestStats` to provide a complete view of system health:

- **Scheduler Metrics**: Tracks `num_running_reqs`, `num_waiting_reqs`, `gpu_cache_usage`, and `prefix_cache_hit_rate` [lmdeploy/metrics/stats.py:45-56]().
- **Request Metrics**: Tracks `arrival_time`, `first_token_time`, `lastest_token_time`, and `finish_reason` [lmdeploy/metrics/stats.py:123-133]().
- **Speculative Decoding Metrics**: Tracks `num_draft_tokens`, `num_accepted_tokens`, mean acceptance length, and per-position acceptance rates [lmdeploy/metrics/loggers.py:61-71](), [lmdeploy/metrics/loggers.py:80-95]().

**Sources:** [lmdeploy/metrics/stats.py:13-143](), [lmdeploy/metrics/loggers.py:34-130](), [lmdeploy/metrics/metrics_processor.py:84-90]()

---

# Page: Benchmarking Tools

# Benchmarking Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/benchmark_chat_completion.py](benchmark/benchmark_chat_completion.py)
- [benchmark/benchmark_guided.py](benchmark/benchmark_guided.py)
- [benchmark/benchmark_pipeline.py](benchmark/benchmark_pipeline.py)
- [benchmark/benchmark_serving.py](benchmark/benchmark_serving.py)
- [benchmark/benchmark_throughput.py](benchmark/benchmark_throughput.py)
- [benchmark/lmdeploy.yml](benchmark/lmdeploy.yml)
- [benchmark/profile_pipeline_api.py](benchmark/profile_pipeline_api.py)
- [benchmark/profile_restful_api.py](benchmark/profile_restful_api.py)
- [benchmark/profile_throughput.py](benchmark/profile_throughput.py)
- [docs/en/advance/spec_decoding.md](docs/en/advance/spec_decoding.md)
- [docs/en/benchmark/evaluate_with_vlmevalkit.md](docs/en/benchmark/evaluate_with_vlmevalkit.md)
- [docs/zh_cn/advance/spec_decoding.md](docs/zh_cn/advance/spec_decoding.md)
- [docs/zh_cn/benchmark/evaluate_with_vlmevalkit.md](docs/zh_cn/benchmark/evaluate_with_vlmevalkit.md)
- [lmdeploy/metrics/loggers.py](lmdeploy/metrics/loggers.py)
- [lmdeploy/metrics/metrics_processor.py](lmdeploy/metrics/metrics_processor.py)
- [lmdeploy/metrics/stats.py](lmdeploy/metrics/stats.py)
- [lmdeploy/profiler.py](lmdeploy/profiler.py)
- [lmdeploy/pytorch/utils.py](lmdeploy/pytorch/utils.py)
- [tests/test_lmdeploy/test_metrics_loggers.py](tests/test_lmdeploy/test_metrics_loggers.py)

</details>



LMDeploy provides benchmarking utilities to measure the performance characteristics of inference engines under various workloads. These tools enable profiling of throughput, latency, token generation rates, and other key metrics for both TurboMind and PyTorch backends. The benchmarking system supports realistic workload simulation using datasets like ShareGPT or synthetic random prompts.

For general performance optimization features, see [Performance Optimization Features](#6.3). For information about inference engine configurations, see [Engine Configuration](#2.3).

## Overview

The benchmarking infrastructure consists of several primary tools designed for different deployment scenarios:

| Tool | Purpose | Use Case |
|------|---------|----------|
| `profile_throughput.py` | Direct engine profiling | Benchmark model throughput with configurable concurrency and workload patterns [benchmark/profile_throughput.py:1-22]() |
| `profile_pipeline_api.py` | Pipeline API profiling | Measure performance using the high-level `lmdeploy.pipeline` interface [benchmark/profile_pipeline_api.py:11-15]() |
| `profile_restful_api.py` | API server profiling | Benchmark the OpenAI-compatible API server under load [benchmark/profile_restful_api.py:4-11]() |
| `benchmark_chat_completion.py` | Chat endpoint profiling | Focuses on eval-style JSONL dumps and OpenAI-compatible `/v1/chat/completions` [benchmark/benchmark_chat_completion.py:1-12]() |
| `benchmark_guided.py` | Guided Decoding profiling | Measures overhead of JSON/Regex schema enforcement [benchmark/README.md:34-46]() |

Both tools support concurrent request processing, metrics collection, and CSV export for analysis. The profiling system uses the `Profiler` class from `lmdeploy.profiler` to track request sessions, compute percentile statistics, and generate performance reports [benchmark/profile_throughput.py:15-17]().

**Sources:** [benchmark/README.md:1-31](), [benchmark/profile_throughput.py:1-22](), [benchmark/profile_restful_api.py:4-11](), [benchmark/benchmark_chat_completion.py:1-12](), [benchmark/README.md:34-46]()

## Throughput Profiling Architecture

The throughput profiling tool (`profile_throughput.py`) orchestrates the complete benchmarking workflow from dataset preparation through metrics collection and reporting.

### High-Level Workflow

```mermaid
graph TB
    CLI["CLI Arguments<br/>(parse_args)"]
    Dataset["Dataset Selection"]
    ShareGPT["sample_sharegpt_requests<br/>Real conversations"]
    Random["sample_random_requests<br/>Synthetic prompts"]
    
    EngineConfig["Engine Configuration"]
    TMConfig["TurbomindEngineConfig"]
    PTConfig["PytorchEngineConfig"]
    
    Engine["Engine<br/>Wrapper class"]
    Tokenizer["Tokenizer<br/>lmdeploy.tokenizer"]
    Backend["Backend Instance"]
    TM["TurboMind"]
    PT["PytorchEngine"]
    
    RequestQueue["Request Queue<br/>Queue()"]
    Profiler["Profiler<br/>Session tracking"]
    
    AsyncLoop["_inference<br/>Async processing loop"]
    ModelInst["model_inst.async_stream_infer"]
    
    Metrics["compute_metrics<br/>Percentiles, throughput"]
    CSV["save_csv<br/>Performance data"]
    Summary["summarize<br/>Console output"]
    
    CLI --> Dataset
    Dataset --> ShareGPT
    Dataset --> Random
    
    CLI --> EngineConfig
    EngineConfig --> TMConfig
    EngineConfig --> PTConfig
    
    TMConfig --> Engine
    PTConfig --> Engine
    
    Engine --> Tokenizer
    Engine --> Backend
    Backend --> TM
    Backend --> PT
    
    ShareGPT --> RequestQueue
    Random --> RequestQueue
    
    RequestQueue --> Profiler
    Profiler --> AsyncLoop
    
    AsyncLoop --> ModelInst
    ModelInst --> AsyncLoop
    
    AsyncLoop --> Metrics
    Metrics --> CSV
    Metrics --> Summary
```

**Sources:** [benchmark/profile_throughput.py:134-235](), [benchmark/profile_throughput.py:23-131]()

### Engine Wrapper

The `Engine` class [benchmark/profile_throughput.py:134-235]() wraps either TurboMind or PyTorch backends and provides a unified interface for benchmarking:

- **Initialization**: Loads `Tokenizer` and creates backend instance based on `engine_config` type [benchmark/profile_throughput.py:136-151]().
- **Backend Detection**: Sets `self.backend` to `'turbomind'` or `'pytorch'` for backend-specific handling [benchmark/profile_throughput.py:145-152]().
- **Async Inference**: Implements `_inference` coroutine that processes requests from a queue [benchmark/profile_throughput.py:157-235]().
- **Session Management**: Assigns unique session IDs with increment by concurrency to avoid collisions [benchmark/profile_throughput.py:175-180]().

**Sources:** [benchmark/profile_throughput.py:134-151](), [benchmark/profile_throughput.py:157-235]()

## Dataset Preparation

The benchmarking tool supports two dataset modes for generating requests with varied input/output lengths.

### ShareGPT Dataset Sampling

```mermaid
graph LR
    JSON["ShareGPT JSON<br/>Conversations"]
    Filter["Filter<br/>≥2 turns"]
    Extract["Extract<br/>First 2 turns"]
    Shuffle["random.shuffle"]
    
    subgraph "For each conversation"
        Tokenize["Tokenize prompt<br/>& completion"]
        LenCheck{"Length<br/>valid?"}
        FixedLen{"fixed_output_len<br/>specified?"}
        UseFixed["Use fixed length"]
        UseActual["Use actual length"]
        Append["Append to<br/>filtered_dataset"]
    end
    
    Output["List[Tuple[str, int, int]]<br/>(prompt, input_len, output_len)"]
    
    JSON --> Filter
    Filter --> Extract
    Extract --> Shuffle
    Shuffle --> Tokenize
    Tokenize --> LenCheck
    LenCheck -->|4 ≤ len ≤ 1024| FixedLen
    LenCheck -->|Invalid| Tokenize
    FixedLen -->|Yes| UseFixed
    FixedLen -->|No| UseActual
    UseFixed --> Append
    UseActual --> Append
    Append --> Output
```

The `sample_sharegpt_requests` function [benchmark/profile_throughput.py:23-65]() processes ShareGPT conversations:

1. **Load and Filter**: Reads JSON dataset, filters conversations with at least 2 turns [benchmark/profile_throughput.py:32-35]().
2. **Extract Pairs**: Takes first user message (prompt) and assistant response (completion) [benchmark/profile_throughput.py:37]().
3. **Shuffle**: Randomizes order using `random.shuffle(dataset)` [benchmark/profile_throughput.py:40]().
4. **Length Validation**: Filters sequences where `prompt_len < 4` or `output_len < 4`, and prunes if `prompt_len > 1024` [benchmark/profile_throughput.py:55-60]().
5. **Optional Fixed Output**: If `fixed_output_len` is specified, overrides the natural completion length [benchmark/profile_throughput.py:54]().

**Sources:** [benchmark/profile_throughput.py:23-66]()

### Random Dataset Generation

The `sample_random_requests` function [benchmark/profile_throughput.py:68-131]() generates synthetic requests:

- **Length Distribution**: Uses `np.random.randint` with `range_ratio` to vary lengths around target `input_len` and `output_len` [benchmark/profile_throughput.py:77-86]().
- **Token Sampling**: Samples from ShareGPT and repeats/truncates to match desired lengths [benchmark/profile_throughput.py:113-117]().
- **Decoding**: Uses `tokenizer.decode` to convert sampled token IDs back to text for the engine [benchmark/profile_throughput.py:118]().

**Sources:** [benchmark/profile_throughput.py:68-132]()

## Request Processing Flow

The core benchmarking loop uses asynchronous processing with configurable concurrency to simulate realistic server load.

### Concurrent Request Execution

The `_inference` coroutine [benchmark/profile_throughput.py:157-235]() executes the following workflow for each request:

1. **Session Initialization**: Calls `sess.tick(0)` to mark request start [benchmark/profile_throughput.py:163]().
2. **Input Preparation**: Tokenizes prompt (unless `skip_tokenize=True`) and initializes `DetokenizeState` [benchmark/profile_throughput.py:165-170]().
3. **Stream Generation**: Invokes `model_inst.async_stream_infer` with `GenerationConfig` [benchmark/profile_throughput.py:175-180]().
4. **Token Tracking**: For each yielded output batch:
   - Updates token count based on output token length [benchmark/profile_throughput.py:186]().
   - Calls `sess.tick(n_token)` for latency tracking [benchmark/profile_throughput.py:186]().
   - Checks completion: marks session `SUCCESS` if finished [benchmark/profile_throughput.py:194-195]().
5. **Resource Release**: For PyTorch backend, calls `async_end(session_id)` to release resources [benchmark/profile_throughput.py:197]().

**Sources:** [benchmark/profile_throughput.py:157-235]()

## API Server Profiling

The `profile_restful_api.py` and `benchmark_chat_completion.py` tools benchmark the OpenAI-compatible API server under load.

### Request and Output Models
The tools use specialized dataclasses to encapsulate benchmarking data:
- `RequestFuncInput`: Contains `prompt`, `api_url`, `prompt_len`, `output_len`, and `extra_request_body` [benchmark/profile_restful_api.py:61-68]().
- `RequestFuncOutput`: Tracks performance via `latency`, `ttft` (Time to First Token), and `itl` (Inter-token Latency list) [benchmark/profile_restful_api.py:72-81]().
- `RequestTrace`: Used in chat completion benchmarking to record detailed streaming latency traces and token usage [benchmark/benchmark_chat_completion.py:66-86]().

### Metrics Collection
During request processing, the tool calculates:
- **TTFT**: Calculated when the first token chunk is received [benchmark/profile_restful_api.py:131-134]().
- **ITL**: Appends the delta between subsequent token timestamps to the `itl` list [benchmark/profile_restful_api.py:137-138]().
- **TPOT**: Time per output token, calculated as `(end_time - first_token_time) / (completion_tokens - 1)` [benchmark/benchmark_chat_completion.py:105-109]().

**Sources:** [benchmark/profile_restful_api.py:61-81](), [benchmark/profile_restful_api.py:131-138](), [benchmark/benchmark_chat_completion.py:66-109]()

## Guided Decoding Benchmarking
The `benchmark_guided.py` tool specifically measures the performance overhead of grammar-constrained decoding (e.g., JSON schema, Regex) [benchmark/README.md:34-37]().

### Primary Metric: Per-Token Latency (ITL)
Unlike standard throughput benchmarks, guided decoding performance is evaluated primarily via **Inter-Token Latency (ITL)** or **TPOT** [benchmark/README.md:39-46](). This is because:
1. Grammar constraints may cause early termination or force specific output lengths, making standard throughput (tokens/s) length-biased [benchmark/README.md:41-43]().
2. ITL directly reflects the bitmask overhead of the grammar parser at each decoding step [benchmark/README.md:44-46]().

**Sources:** [benchmark/README.md:34-46]()

## Prometheus/Grafana Monitoring Stack

LMDeploy features a robust metrics collection system for production monitoring, centered around the `MetricsProcessor`.

### Metrics Architecture

```mermaid
graph TD
    Engine["Engine Core<br/>(TurboMind/PyTorch)"]
    Scheduler["Scheduler<br/>lmdeploy.pytorch.engine.scheduler"]
    
    subgraph "Metrics Collection"
        MP["MetricsProcessor<br/>lmdeploy.metrics.metrics_processor"]
        Queue["metrics_queue<br/>asyncio.Queue"]
        Handler["_run_metrics_handler<br/>Background Task"]
    end
    
    subgraph "Loggers"
        LL["LoggingStatLogger<br/>Console output"]
        PL["PrometheusStatLogger<br/>Prometheus client"]
    end
    
    subgraph "Stats Data"
        SS["SchedulerStats<br/>Waiting/Running/Cache"]
        IS["IterationStats<br/>Tokens/s"]
        RS["RequestStats<br/>Latency/TTFT"]
        SDS["SpeculativeDecodingStats<br/>Acceptance rates"]
    end
    
    Engine --> MP
    Scheduler --> MP
    MP --> Queue
    Queue --> Handler
    Handler --> SS
    Handler --> IS
    Handler --> RS
    Handler --> SDS
    
    SS --> LL
    IS --> LL
    RS --> LL
    SDS --> LL
    
    SS --> PL
    IS --> PL
    RS --> PL
```

### Key Components

- **MetricsProcessor**: A singleton class that manages metrics collection and distribution to loggers [lmdeploy/metrics/metrics_processor.py:14-23](). It consumes data from an `asyncio.Queue` in a background task [lmdeploy/metrics/metrics_processor.py:45-82]().
- **SchedulerStats**: Tracks request lifecycle states (total, succeeded, failed, routed, waiting) and engine core states (running, waiting, cache usage) [lmdeploy/metrics/stats.py:13-42]().
- **SpeculativeDecodingStats**: Tracks draft acceptance rates and mean acceptance lengths when speculative decoding is enabled [lmdeploy/metrics/stats.py:10-10]().
- **LoggingStatLogger**: Formats metrics into human-readable console logs, including average throughput (tokens/s) and KV cache usage percentage [lmdeploy/metrics/loggers.py:34-127]().
- **PrometheusStatLogger**: Exports metrics to a Prometheus-compatible endpoint, including gauges for request counts and backend information [lmdeploy/metrics/loggers.py:131-172]().

### Performance Monitoring
The system monitors prefix caching performance via the `SchedulerStats` class, tracking hit rates [lmdeploy/metrics/stats.py:41-56](). Speculative decoding performance is also tracked, calculating draft acceptance rates and mean acceptance lengths [lmdeploy/metrics/loggers.py:75-95]().

**Sources:** [lmdeploy/metrics/metrics_processor.py:13-122](), [lmdeploy/metrics/stats.py:13-96](), [lmdeploy/metrics/loggers.py:34-172]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/action_tools.py](.github/scripts/action_tools.py)
- [.github/scripts/eval_base_config.py](.github/scripts/eval_base_config.py)
- [.github/scripts/eval_chat_config.py](.github/scripts/eval_chat_config.py)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/daily_ete_test.yml](.github/workflows/daily_ete_test.yml)
- [.github/workflows/evaluate.yml](.github/workflows/evaluate.yml)
- [.github/workflows/pr_ete_test.yml](.github/workflows/pr_ete_test.yml)
- [autotest/interface/pipeline/test_pipeline_func.py](autotest/interface/pipeline/test_pipeline_func.py)
- [autotest/interface/pipeline/test_pipeline_longtext_func.py](autotest/interface/pipeline/test_pipeline_longtext_func.py)
- [autotest/utils/benchmark_utils.py](autotest/utils/benchmark_utils.py)
- [autotest/utils/get_run_config.py](autotest/utils/get_run_config.py)
- [autotest/utils/pipeline_chat.py](autotest/utils/pipeline_chat.py)
- [autotest/utils/run_client_chat.py](autotest/utils/run_client_chat.py)
- [autotest/utils/run_restful_chat.py](autotest/utils/run_restful_chat.py)
- [docs/en/api/openapi.rst](docs/en/api/openapi.rst)
- [docs/en/conf.py](docs/en/conf.py)
- [docs/en/index.rst](docs/en/index.rst)
- [docs/zh_cn/api/openapi.rst](docs/zh_cn/api/openapi.rst)
- [docs/zh_cn/conf.py](docs/zh_cn/conf.py)
- [docs/zh_cn/index.rst](docs/zh_cn/index.rst)
- [lmdeploy/vl/media/connection.py](lmdeploy/vl/media/connection.py)
- [requirements/docs.txt](requirements/docs.txt)
- [tests/test_lmdeploy/test_vl/test_safe_url.py](tests/test_lmdeploy/test_vl/test_safe_url.py)

</details>



## Overview

The LMDeploy development infrastructure provides automated testing, continuous integration/deployment (CI/CD), and documentation generation capabilities. This page provides an overview of the infrastructure components and their interactions. For detailed information about specific subsystems, see:

- [Testing and CI/CD](#8.1) — Detailed information about test workflows, categories, and execution.
- [Documentation System](#8.2) — Detailed information about Sphinx-based documentation generation.

## Architecture Overview

The development infrastructure consists of three major subsystems: GitHub Actions workflows for automation, a comprehensive testing framework (`autotest`), and a Sphinx-based documentation system.

```mermaid
graph TB
    subgraph "Developer Actions"
        PR["Pull Request"]
        Commit["Push to main"]
        Manual["Manual Trigger"]
    end
    
    subgraph "GitHub Actions Workflows"
        BuildWorkflow["linux-build<br/>.github/workflows/daily_ete_test.yml"]
        PRTest["pr_ete_test<br/>.github/workflows/pr_ete_test.yml"]
        DailyTest["daily_ete_test<br/>.github/workflows/daily_ete_test.yml"]
        Evaluate["evaluate<br/>.github/workflows/evaluate.yml"]
        Benchmark["benchmark_test<br/>.github/workflows/benchmark.yml"]
    end
    
    subgraph "Testing Infrastructure"
        TestUtils["autotest/utils/<br/>config_utils.py<br/>pipeline_chat.py<br/>run_restful_chat.py"]
        TestCases["Test Cases<br/>autotest/interface/<br/>autotest/tools/<br/>autotest/benchmark/"]
        Fixtures["Test Fixtures<br/>pytest markers<br/>config files"]
    end
    
    subgraph "Documentation System"
        SphinxConf["docs/*/conf.py<br/>Sphinx Configuration"]
        DocSources["docs/*/index.rst<br/>Markdown Sources"]
        OpenAPIGen["OpenAPI Spec<br/>Generation"]
    end
    
    subgraph "Artifacts & Reports"
        Wheels["Python Wheels<br/>lmdeploy-*.whl"]
        DockerImages["Docker Images<br/>openmmlab/lmdeploy"]
        AllureReports["Allure Reports<br/>Test Results"]
        Coverage["Coverage Reports<br/>.coverage"]
        Docs["HTML Documentation<br/>ReadTheDocs"]
        CSVMetrics["CSV Metrics<br/>Benchmark Results"]
    end
    
    PR --> PRTest
    Commit --> DailyTest
    Manual --> Evaluate
    Manual --> Benchmark
    
    PRTest --> BuildWorkflow
    DailyTest --> BuildWorkflow
    Evaluate --> BuildWorkflow
    Benchmark --> BuildWorkflow
    
    BuildWorkflow --> Wheels
    
    PRTest --> TestUtils
    DailyTest --> TestUtils
    TestUtils --> TestCases
    TestCases --> Fixtures
    
    TestUtils --> AllureReports
    TestUtils --> Coverage
    
    Benchmark --> CSVMetrics
    Evaluate --> CSVMetrics
    
    SphinxConf --> OpenAPIGen
    DocSources --> SphinxConf
    SphinxConf --> Docs
    
    Wheels --> DockerImages
```

**Sources:** [.github/workflows/daily_ete_test.yml:1-58](), [.github/workflows/pr_ete_test.yml:1-30](), [.github/workflows/evaluate.yml:1-46](), [.github/workflows/benchmark.yml:1-43]()

## GitHub Actions Workflow System

LMDeploy uses GitHub Actions for automated builds, testing, and deployment. The workflow system is organized into several specialized workflows:

| Workflow | File | Trigger | Purpose |
|----------|------|---------|---------|
| `daily_ete_test` | [.github/workflows/daily_ete_test.yml:1-42]() | Schedule (weekdays 14:00 UTC), Manual | Comprehensive end-to-end testing |
| `pr_ete_test` | [.github/workflows/pr_ete_test.yml:1-17]() | Pull Request | Fast validation tests for PRs |
| `evaluate` | [.github/workflows/evaluate.yml:1-41]() | Manual | Model evaluation with OpenCompass |
| `benchmark_test` | [.github/workflows/benchmark.yml:1-31]() | Manual | Performance benchmarking |

### Build Pipeline

All workflows begin with a `linux-build` job that creates Python wheel packages using the `build_wheel.sh` script:

```mermaid
graph LR
    Checkout["Checkout Code<br/>actions/checkout@v6"]
    Build["Build Wheel<br/>builder/manywheel/build_wheel.sh"]
    Upload["Upload Artifacts<br/>actions/upload-artifact@v4"]
    
    Checkout --> Build
    Build --> Upload
    
    subgraph "Build Configuration"
        Python["Python: py312"]
        Platform["Platform: manylinux2014_x86_64"]
        CUDA["CUDA: 12.8"]
    end
    
    Build --> Python
    Build --> Platform
    Build --> CUDA
```

The build process uses Docker containers to ensure reproducible builds across different platforms and CUDA versions (defaulting to `cuda12.8`). 

**Sources:** [.github/workflows/daily_ete_test.yml:64-108](), [.github/workflows/benchmark.yml:54-98](), [.github/workflows/evaluate.yml:52-97]()

### Test Job Matrix

Workflows like `benchmark_test` use a matrix strategy to test multiple configurations (backends, GPU counts, and transformer versions) in parallel.

```mermaid
graph TB
    subgraph "Test Categories"
        Quant["test_quantization<br/>AWQ W4A16<br/>W8A8"]
        Tools["test_tools<br/>Backend x Model x Function"]
        Restful["test_restful<br/>Multiple Models<br/>TP Configurations"]
        Pipeline["test_pipeline<br/>Longtext Tests"]
        Bench["test_benchmark<br/>Performance Tests"]
    end
    
    subgraph "Matrix Dimensions"
        Backend["backend:<br/>turbomind, pytorch"]
        Model["model:<br/>llm, mllm"]
        Function["function:<br/>chat, pipeline, restful"]
        GPU["gpu_num:<br/>gpu_num_1, 2, 4, 8"]
    end
    
    Tools --> Backend
    Tools --> Model
    Tools --> Function
    
    Bench --> GPU
    
    subgraph "Test Execution"
        Container["Docker Container<br/>openmmlab/lmdeploy:nightly-test-cu12.8"]
        Volumes["Mounted Volumes<br/>/nvme/qa_test_models<br/>/nvme/huggingface_hub"]
        pytest["pytest -n N --alluredir"]
    end
    
    Quant --> Container
    Tools --> Container
    Container --> Volumes
    Container --> pytest
```

**Sources:** [.github/workflows/daily_ete_test.yml:156-175](), [.github/workflows/benchmark.yml:143-162](), [.github/workflows/pr_ete_test.yml:31-66]()

## Testing Infrastructure

The testing infrastructure is built on `pytest` with custom utilities to manage complex test scenarios across different backends, models, and hardware configurations.

### Core Testing Utilities

| Utility | Purpose | Key Functions |
|---------|---------|---------------|
| `config_utils.py` | Test configuration management | `get_case_str_by_config()`, `get_cli_common_param()`, `resolve_extra_params()` |
| `pipeline_chat.py` | Pipeline testing helpers | `run_pipeline_llm_test()`, `run_pipeline_mllm_test()` |
| `run_restful_chat.py` | RESTful API testing | `start_openai_service()`, `run_all_step()`, `terminate_restful_api()` |
| `benchmark_utils.py` | Performance test helpers | `throughput_test()`, `longtext_throughput_test()`, `restful_test()` |

**Sources:** [autotest/utils/pipeline_chat.py:14-100](), [autotest/utils/run_restful_chat.py:28-124](), [autotest/utils/benchmark_utils.py:17-144]()

### Test Execution Flow

```mermaid
graph TB
    Worker["pytest Worker<br/>gw0, gw1, etc."]
    
    GetConfig["get_case_str_by_config()<br/>Generate test identifiers"]
    
    MatrixConfig["Test Matrix<br/>backend x model x quant x parallel"]
    
    SetupEnv["Setup Environment<br/>CUDA_VISIBLE_DEVICES<br/>MASTER_PORT"]
    
    ExecuteTest{{"Test Type"}}
    
    Pipeline["Pipeline Test<br/>run_pipeline_llm_test()"]
    Restful["RESTful Test<br/>start_openai_service()<br/>run_all_step()"]
    CLI["CLI Test<br/>hf_command_line_test()"]
    
    Validate["Validate Results<br/>assert_result()<br/>assert_pipeline_*_return()"]
    
    SaveLogs["Save Logs<br/>Allure attachments<br/>Coverage data"]
    
    Worker --> GetConfig
    GetConfig --> MatrixConfig
    MatrixConfig --> SetupEnv
    SetupEnv --> ExecuteTest
    
    ExecuteTest -->|pipeline| Pipeline
    ExecuteTest -->|api_server| Restful
    ExecuteTest -->|chat| CLI
    
    Pipeline --> Validate
    Restful --> Validate
    CLI --> Validate
    
    Validate --> SaveLogs
```

Each test type uses specialized helpers:
- **Pipeline tests**: `run_pipeline_llm_test` executes inference via `autotest/tools/pipeline/llm_case.py` using `cuda_prefix` to isolate GPUs. [autotest/utils/pipeline_chat.py:45-48]()
- **RESTful tests**: `start_openai_service` spawns the `lmdeploy serve api_server` process, modifies `extra_params` for ports, and performs health checks. [autotest/utils/run_restful_chat.py:29-100]()

**Sources:** [autotest/utils/pipeline_chat.py:19-48](), [autotest/utils/run_restful_chat.py:29-100](), [autotest/interface/pipeline/test_pipeline_func.py:38-46](), [autotest/utils/run_client_chat.py:29-54]()

## Documentation System

LMDeploy uses Sphinx to generate documentation in English and Chinese. The system supports multi-language tutorials and API references.

### Documentation Structure

The documentation is organized by language and category, including:
- **Get Started**: Installation and basic usage. [docs/en/index.rst:37-44]()
- **Model Support**: Compatibility matrices. [docs/en/index.rst:46-52]()
- **Deployment**: LLM and VLM serving instructions. [docs/en/index.rst:54-75]()
- **Advanced Guide**: Deep dives into `TurboMind` and `PyTorch` engines. [docs/en/index.rst:104-121]()

**Sources:** [docs/en/index.rst:1-128](), [docs/zh_cn/index.rst:1-129]()

## Reporting and Evaluation

The `action_tools.py` script provides utilities for model evaluation using `OpenCompass` and for generating GitHub Step Summaries from CSV results.

```mermaid
graph LR
    BenchmarkCSV["Benchmark CSV Files<br/>throughput/*.csv<br/>restful/*.csv"]
    
    SummaryGen["add_summary()<br/>Parse CSV to Markdown"]
    
    OC_Eval["evaluate()<br/>Run OpenCompass"]
    
    AppendSummary["_append_summary()<br/>Add to GITHUB_STEP_SUMMARY"]
    
    BenchmarkCSV --> SummaryGen
    SummaryGen --> AppendSummary
    OC_Eval --> AppendSummary
```

The `evaluate` function in `action_tools.py` clones the `opencompass` repository, installs it, and runs evaluations using `Config.fromfile` to load model-specific parameters.

**Sources:** [.github/scripts/action_tools.py:77-135](), [.github/scripts/action_tools.py:57-75](), [.github/workflows/evaluate.yml:153-159]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/action_tools.py](.github/scripts/action_tools.py)
- [.github/scripts/eval_base_config.py](.github/scripts/eval_base_config.py)
- [.github/scripts/eval_chat_config.py](.github/scripts/eval_chat_config.py)
- [.github/scripts/eval_stable_object_config.py](.github/scripts/eval_stable_object_config.py)
- [.github/scripts/eval_stable_subject_config.py](.github/scripts/eval_stable_subject_config.py)
- [.github/workflows/api_eval.yml](.github/workflows/api_eval.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/daily_ete_test.yml](.github/workflows/daily_ete_test.yml)
- [.github/workflows/daily_ete_test_3090.yml](.github/workflows/daily_ete_test_3090.yml)
- [.github/workflows/daily_ete_test_5080.yml](.github/workflows/daily_ete_test_5080.yml)
- [.github/workflows/evaluate.yml](.github/workflows/evaluate.yml)
- [.github/workflows/linux_x64_gpu.yml](.github/workflows/linux_x64_gpu.yml)
- [.github/workflows/mllm_api_eval.yml](.github/workflows/mllm_api_eval.yml)
- [.github/workflows/pr_ete_test.yml](.github/workflows/pr_ete_test.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [.github/workflows/stable.yml](.github/workflows/stable.yml)
- [.github/workflows/unit_test.yml](.github/workflows/unit_test.yml)
- [.github/workflows/windows_x64_gpu.yml](.github/workflows/windows_x64_gpu.yml)
- [autotest/evaluate/eval_config_chat.py](autotest/evaluate/eval_config_chat.py)
- [autotest/evaluate/test_api_evaluate.py](autotest/evaluate/test_api_evaluate.py)
- [autotest/evaluate/test_mllm_api_evaluate.py](autotest/evaluate/test_mllm_api_evaluate.py)
- [autotest/interface/pipeline/test_pipeline_func.py](autotest/interface/pipeline/test_pipeline_func.py)
- [autotest/interface/pipeline/test_pipeline_longtext_func.py](autotest/interface/pipeline/test_pipeline_longtext_func.py)
- [autotest/interface/restful/reasoning_parser/__init__.py](autotest/interface/restful/reasoning_parser/__init__.py)
- [autotest/interface/restful/reasoning_parser/conftest.py](autotest/interface/restful/reasoning_parser/conftest.py)
- [autotest/interface/restful/reasoning_parser/test_reasoning_api.py](autotest/interface/restful/reasoning_parser/test_reasoning_api.py)
- [autotest/interface/restful/test_restful_generate.py](autotest/interface/restful/test_restful_generate.py)
- [autotest/interface/restful/tool_parser/__init__.py](autotest/interface/restful/tool_parser/__init__.py)
- [autotest/interface/restful/tool_parser/conftest.py](autotest/interface/restful/tool_parser/conftest.py)
- [autotest/interface/restful/tool_parser/test_tool_call_advanced.py](autotest/interface/restful/tool_parser/test_tool_call_advanced.py)
- [autotest/interface/restful/tool_parser/test_tool_call_basic.py](autotest/interface/restful/tool_parser/test_tool_call_basic.py)
- [autotest/interface/restful/tool_parser/test_tool_call_concurrent_parity.py](autotest/interface/restful/tool_parser/test_tool_call_concurrent_parity.py)
- [autotest/tools/chat/test_command_chat_hf_pytorch.py](autotest/tools/chat/test_command_chat_hf_pytorch.py)
- [autotest/tools/chat/test_command_chat_hf_turbomind.py](autotest/tools/chat/test_command_chat_hf_turbomind.py)
- [autotest/tools/pipeline/llm_case.py](autotest/tools/pipeline/llm_case.py)
- [autotest/tools/pipeline/mllm_case.py](autotest/tools/pipeline/mllm_case.py)
- [autotest/tools/pipeline/test_pipeline_chat_pytorch_llm.py](autotest/tools/pipeline/test_pipeline_chat_pytorch_llm.py)
- [autotest/tools/pipeline/test_pipeline_chat_pytorch_mllm.py](autotest/tools/pipeline/test_pipeline_chat_pytorch_mllm.py)
- [autotest/tools/pipeline/test_pipeline_chat_turbomind_llm.py](autotest/tools/pipeline/test_pipeline_chat_turbomind_llm.py)
- [autotest/tools/pipeline/test_pipeline_chat_turbomind_mllm.py](autotest/tools/pipeline/test_pipeline_chat_turbomind_mllm.py)
- [autotest/tools/restful/test_restful_chat_hf_pytorch_llm.py](autotest/tools/restful/test_restful_chat_hf_pytorch_llm.py)
- [autotest/tools/restful/test_restful_chat_hf_pytorch_mllm.py](autotest/tools/restful/test_restful_chat_hf_pytorch_mllm.py)
- [autotest/tools/restful/test_restful_chat_hf_turbomind_llm.py](autotest/tools/restful/test_restful_chat_hf_turbomind_llm.py)
- [autotest/tools/restful/test_restful_chat_hf_turbomind_mllm.py](autotest/tools/restful/test_restful_chat_hf_turbomind_mllm.py)
- [autotest/utils/benchmark_utils.py](autotest/utils/benchmark_utils.py)
- [autotest/utils/config_utils.py](autotest/utils/config_utils.py)
- [autotest/utils/constant.py](autotest/utils/constant.py)
- [autotest/utils/evaluate_utils.py](autotest/utils/evaluate_utils.py)
- [autotest/utils/get_run_config.py](autotest/utils/get_run_config.py)
- [autotest/utils/pipeline_chat.py](autotest/utils/pipeline_chat.py)
- [autotest/utils/run_client_chat.py](autotest/utils/run_client_chat.py)
- [autotest/utils/run_restful_chat.py](autotest/utils/run_restful_chat.py)
- [autotest/utils/tool_reasoning_definitions.py](autotest/utils/tool_reasoning_definitions.py)
- [builder/manywheel/build_wheel.sh](builder/manywheel/build_wheel.sh)
- [builder/manywheel/entrypoint_build.sh](builder/manywheel/entrypoint_build.sh)
- [builder/manywheel/scripts/install_conda.sh](builder/manywheel/scripts/install_conda.sh)
- [builder/manywheel/scripts/install_openmpi.sh](builder/manywheel/scripts/install_openmpi.sh)
- [lmdeploy/logger.py](lmdeploy/logger.py)
- [setup.py](setup.py)
- [tests/test_lmdeploy/test_logger.py](tests/test_lmdeploy/test_logger.py)

</details>



This page describes the testing infrastructure and continuous integration/continuous deployment (CI/CD) pipelines for LMDeploy. It covers GitHub Actions workflows, test categories, testing utilities, and artifact management. For information about benchmarking tools and performance metrics, see [7.1 Benchmarking Tools]().

## Overview

LMDeploy employs a comprehensive testing strategy with automated CI/CD pipelines that validate code changes across multiple dimensions:

- **Daily end-to-end tests** that run comprehensive test suites on schedule [[.github/workflows/daily_ete_test.yml:1-47]]().
- **Pull request tests** that validate changes before merge [[.github/workflows/pr_ete_test.yml:1-20]]().
- **Benchmark tests** that measure performance across different configurations [[.github/workflows/benchmark.yml:1-40]]().
- **Evaluation tests** that assess model quality using OpenCompass [[.github/workflows/evaluate.yml:1-45]]().
- **Publishing pipelines** that automate wheel building and PyPI releases [[.github/workflows/pypi.yml:1-12]]().

The testing infrastructure is built around `pytest` with custom utilities for managing model configurations, GPU allocation, and result validation.

## GitHub Actions Workflows

### Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        Schedule["Schedule (Cron)"]
        PR["Pull Request"]
        Manual["Workflow Dispatch"]
    end
    
    subgraph "Build Stage"
        BuildWheel["linux-build<br/>manywheel build"]
    end
    
    subgraph "Daily ETE Workflow"
        DownloadPkgs["download_pkgs<br/>Prepare artifacts"]
        TestQuant["test_quantization<br/>AWQ, W8A8 tests"]
        TestTools["test_tools<br/>Matrix: backend x model x function"]
        TestRestful["test_restful<br/>Multi-model API tests"]
        TestPipeline["test_pipeline<br/>Longtext, batching"]
        TestBenchmark["test_benchmark<br/>Throughput, latency"]
        GetCoverage["get_coverage_report<br/>Coverage analysis"]
    end
    
    subgraph "PR ETE Workflow"
        PRFuncTest["pr_functions_test<br/>Quick validation"]
        PRRestfulTest["Restful Server Tests<br/>Multiple models"]
    end
    
    subgraph "Evaluation Workflow"
        EvalBuild["linux-build"]
        EvalRun["evaluate<br/>OpenCompass integration"]
    end
    
    subgraph "Benchmark Workflow"
        BenchBuild["linux-build"]
        BenchRun["benchmark<br/>Matrix: type x gpu_num"]
    end
    
    Schedule --> BuildWheel
    PR --> PRFuncTest
    Manual --> BuildWheel
    Manual --> EvalBuild
    Manual --> BenchBuild
    
    BuildWheel --> DownloadPkgs
    DownloadPkgs --> TestQuant
    TestQuant --> TestTools
    TestQuant --> TestRestful
    TestQuant --> TestPipeline
    TestQuant --> TestBenchmark
    
    TestTools --> GetCoverage
    TestRestful --> GetCoverage
    TestPipeline --> GetCoverage
    TestBenchmark --> GetCoverage
    
    PRFuncTest --> PRRestfulTest
    
    EvalBuild --> EvalRun
    BenchBuild --> BenchRun
```

**Sources:** [[.github/workflows/daily_ete_test.yml:1-65]](), [[.github/workflows/pr_ete_test.yml:1-31]](), [[.github/workflows/evaluate.yml:1-101]](), [[.github/workflows/benchmark.yml:1-145]]()

### Daily End-to-End Test Workflow

The `daily_ete_test` workflow is the primary comprehensive testing pipeline that runs on schedule or via manual dispatch [[.github/workflows/daily_ete_test.yml:1-47]]().

**Job Flow:**

1. **linux-build**: Builds Python wheel using manywheel builder script `builder/manywheel/build_wheel.sh` [[.github/workflows/daily_ete_test.yml:64-101]]().
2. **download_pkgs**: Clones repository, downloads artifacts, and prepares the test environment in an A100 container [[.github/workflows/daily_ete_test.yml:111-146]]().
3. **test_quantization**: Validates model quantization techniques like AWQ and W8A8. It uses a matrix strategy to test different dependency profiles (e.g., `transformers==4.57.6`) [[.github/workflows/daily_ete_test.yml:156-175]]().
4. **test_tools**: Executes a matrix of functional tests across backends (`turbomind`, `pytorch`) and model categories (`llm`, `mllm`) [[.github/workflows/daily_ete_test.yml:215-327]]().
5. **test_restful**: Comprehensive RESTful API tests with multiple model configurations, including Reasoning and Tool Call parsers [[.github/workflows/daily_ete_test.yml:329-539]]().

**Sources:** [[.github/workflows/daily_ete_test.yml:1-539]]()

### Pull Request Test Workflow

The `pr_ete_test` workflow provides fast validation for pull requests, running a focused subset of tests [[.github/workflows/pr_ete_test.yml:1-20]]().

**Key Features:**
- Runs on paths matching source code, tests, or build configuration [[.github/workflows/pr_ete_test.yml:4-15]]().
- Tests critical models: `Qwen3.5-35B-A3B` (PyTorch), `Qwen3-32B` (TurboMind), and `InternVL3-38B` (TurboMind) [[.github/workflows/pr_ete_test.yml:67-126]]().
- Validates advanced features like `logprobs-mode`, `reasoning-parser`, and `speculative-algorithm` [[.github/workflows/pr_ete_test.yml:69-70]]().
- Health checks with retry logic ensure the `api_server` is ready before testing via the `/health` endpoint [[.github/workflows/pr_ete_test.yml:74-84]]().

**Sources:** [[.github/workflows/pr_ete_test.yml:1-142]]()

## Test Categories

### Test Infrastructure to Code Mapping

The following diagram bridges the high-level test categories to the specific code entities that implement them.

```mermaid
graph TD
    subgraph "Functional Test Suite"
        Pipeline["Pipeline API Test"] --> P_Case["autotest/tools/pipeline/llm_case.py"]
        Restful["RESTful API Test"] --> R_Case["autotest/utils/run_restful_chat.py"]
        Chat["CLI Chat Test"] --> C_Case["autotest/utils/run_client_chat.py"]
    end

    subgraph "Test Utilities"
        P_Case --> P_Util["run_pipeline_llm_test()"]
        R_Case --> R_Util["start_openai_service()"]
        C_Case --> C_Util["hf_command_line_test()"]
        
        P_Util --> Assert["autotest/utils/rule_condition_assert.py"]
        R_Util --> Return["autotest/utils/restful_return_check.py"]
    end

    subgraph "Configuration"
        Config["autotest/utils/config_utils.py"] --> GetList["get_func_config_list()"]
        GetList --> SUFFIX["SUFFIX_INNER_AWQ"]
    end
```

**Sources:** [[autotest/utils/pipeline_chat.py:14-40]](), [[autotest/utils/run_restful_chat.py:28-54]](), [[autotest/utils/config_utils.py:10-43]]()

### Quantization and Functional Tests

Tests validate both model compression and engine correctness.

- **Quantization**: Matrix testing covers various formats. `get_func_config_list` generates combinations for AWQ (`SUFFIX_INNER_AWQ`), GPTQ (`SUFFIX_INNER_GPTQ`), and W8A8 (`SUFFIX_INNER_W8A8`) [[autotest/utils/config_utils.py:14-16]]().
- **Pipeline Tests**: `run_pipeline_llm_test` in `autotest/utils/pipeline_chat.py` executes offline inference scenarios by calling `llm_case.py`. It includes `memory_test` and `code_testcase` checks [[autotest/utils/pipeline_chat.py:46-61]]().
- **MLLM Tests**: `run_pipeline_mllm_test` handles vision-language models, asserting responses for specific images (e.g., detecting "tiger" or "ski") and batch processing [[autotest/utils/pipeline_chat.py:106-146]]().

**Sources:** [[autotest/utils/config_utils.py:1-100]](), [[autotest/utils/pipeline_chat.py:14-146]]()

## Testing Infrastructure

### Configuration Management

The `config_utils.py` module provides centralized configuration management for tests.

- **`resolve_extra_params`**: Resolves relative model paths in `extra_params` (like `speculative-draft-model`) to absolute paths based on `model_base_path` [[autotest/utils/config_utils.py:44-67]]().
- **Dependency Profiles**: `parse_deps_profile_selector` parses `DEPS_PROFILE` environment variables to filter test cases based on specific package versions (e.g., `transformers==4.57.6`) [[autotest/utils/config_utils.py:120-138]]().
- **Device Support**: Checks for hardware capabilities like `is_bf16_supported` to adjust engine configurations [[autotest/utils/config_utils.py:10]]().

**Sources:** [[autotest/utils/config_utils.py:1-160]]()

### RESTful API Testing

The `run_restful_chat.py` module manages the API server lifecycle.

```mermaid
sequenceDiagram
    participant Test as Pytest Worker
    participant Server as lmdeploy serve api_server
    participant Client as OpenAI Client
    
    Test->>Server: start_openai_service()
    Note over Server: subprocess.Popen
    loop Health Check
        Test->>Server: health_check()
    end
    Test->>Client: open_chat_test()
    Client->>Server: /v1/chat/completions
    Server-->>Client: Streaming Response (SSE)
    Test->>Server: terminate_restful_api()
```

- **`start_openai_service`**: Launches `lmdeploy serve api_server` with calculated ports and CUDA prefixes. It handles model path resolution and `extra_params` injection [[autotest/utils/run_restful_chat.py:29-73]]().
- **`open_chat_test`**: Uses the `OpenAI` client to validate streaming chat completions, capturing `reasoning_content` and standard `content` chunks [[autotest/utils/run_restful_chat.py:144-188]]().
- **`terminate_restful_api`**: Safely shuts down the server using the `/terminate` endpoint [[autotest/utils/run_restful_chat.py:111-123]]().

**Sources:** [[autotest/utils/run_restful_chat.py:1-188]]()

### Benchmarking and Evaluation

LMDeploy integrates performance and quality evaluation into CI.

- **Throughput and Latency**: The `benchmark_test` workflow runs throughput, api_server, and longtext benchmarks across different GPU counts (`gpu_num_1` to `gpu_num_8`) [[.github/workflows/benchmark.yml:143-162]]().
- **OpenCompass Evaluation**: The `evaluate` function in `action_tools.py` automates model quality assessment using OpenCompass, generating summary CSV reports and GitHub step summaries [[.github/scripts/action_tools.py:77-183]]().
- **Distributed Evaluation**: `test_api_evaluate.py` provides utilities like `ApiServerPerTest` and `ray_worker_node_wait` to handle multi-node evaluation using Ray or Proxy managers [[autotest/evaluate/test_api_evaluate.py:19-78]]().

**Sources:** [[.github/workflows/benchmark.yml:143-162]](), [[.github/scripts/action_tools.py:77-183]](), [[autotest/evaluate/test_api_evaluate.py:1-110]]()

### Build and Release Infrastructure

- **Wheel Building**: `build_wheel.sh` handles multi-version Python wheel creation for Linux and Windows [[.github/workflows/pypi.yml:13-88]]().
- **Release Automation**: The `publish to pypi` workflow triggers on main branch updates to `lmdeploy/version.py`, building and uploading wheels to PyPI using `twine` [[.github/workflows/pypi.yml:1-112]]().
- **Setup Configuration**: `setup.py` manages dependencies across different target devices (`cuda`, `ascend`, etc.) and includes TurboMind C++ extensions via `cmake_build_extension` [[setup.py:134-158]]().

**Sources:** [[.github/workflows/pypi.yml:1-112]](), [[setup.py:1-192]]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/api/openapi.rst](docs/en/api/openapi.rst)
- [docs/en/api/pipeline.rst](docs/en/api/pipeline.rst)
- [docs/en/conf.py](docs/en/conf.py)
- [docs/en/index.rst](docs/en/index.rst)
- [docs/en/llm/api_server_lora.md](docs/en/llm/api_server_lora.md)
- [docs/zh_cn/api/openapi.rst](docs/zh_cn/api/openapi.rst)
- [docs/zh_cn/api/pipeline.rst](docs/zh_cn/api/pipeline.rst)
- [docs/zh_cn/conf.py](docs/zh_cn/conf.py)
- [docs/zh_cn/index.rst](docs/zh_cn/index.rst)
- [docs/zh_cn/llm/api_server_lora.md](docs/zh_cn/llm/api_server_lora.md)
- [lmdeploy/vl/media/connection.py](lmdeploy/vl/media/connection.py)
- [requirements/docs.txt](requirements/docs.txt)
- [requirements/readthedocs.txt](requirements/readthedocs.txt)
- [tests/test_lmdeploy/test_vl/test_safe_url.py](tests/test_lmdeploy/test_vl/test_safe_url.py)

</details>



The Documentation System provides comprehensive technical documentation for LMDeploy using Sphinx as the documentation generator. It supports multi-language documentation (English and Chinese), auto-generates API specifications from code, and maintains consistent formatting across multiple documentation formats including reStructuredText (RST) and Markdown.

For information about testing the documentation and CI/CD workflows, see [Testing and CI/CD](#8.1). For details about the OpenAI-compatible API server that is documented, see [OpenAI-compatible API Server](#4.2).

---

## System Architecture

The documentation system is built on Sphinx 8.0.2 with extensive plugin support for auto-generation, multi-format content, and interactive features. The system automatically generates OpenAPI specifications from FastAPI servers and CLI documentation from argparse configurations.

### Documentation Build Architecture

```mermaid
graph TB
    subgraph "Source_Files"
        IndexRST["index.rst<br/>Main TOC"]
        ConfPy["conf.py<br/>Sphinx Config"]
        MDFiles["*.md files<br/>Markdown Content"]
        RSTFiles["*.rst files<br/>RST Content"]
    end
    
    subgraph "Code_Sources"
        APIServer["lmdeploy.serve.openai.api_server.router<br/>APIRouter"]
        ProxyServer["lmdeploy.serve.proxy.proxy.app<br/>FastAPI"]
        CLIModule["lmdeploy.cli.run<br/>ArgumentParser Factory"]
        VersionFile["lmdeploy.version.__version__"]
    end
    
    subgraph "Build_Process"
        ConfPy --> OpenAPIGen["OpenAPI Generation<br/>openai_server.openapi()<br/>proxy_server.openapi()"]
        OpenAPIGen --> YAMLFiles["_static/openai.yaml<br/>_static/proxy.yaml"]
        
        ConfPy --> Extensions["Sphinx Extensions<br/>myst_parser<br/>sphinx_argparse_cli<br/>sphinxcontrib.openapi"]
        
        APIServer --> OpenAPIGen
        ProxyServer --> OpenAPIGen
        CLIModule --> Extensions
        
        IndexRST --> SphinxBuild["sphinx-build"]
        MDFiles --> SphinxBuild
        RSTFiles --> SphinxBuild
        YAMLFiles --> SphinxBuild
        Extensions --> SphinxBuild
        VersionFile --> ConfPy
    end
    
    subgraph "Output"
        SphinxBuild --> HTMLDocs["HTML Documentation"]
        SphinxBuild --> SearchIndex["Search Index"]
        SphinxBuild --> StaticAssets["Static Assets<br/>CSS, JS, Images"]
    end
```

Sources: [docs/en/conf.py:1-102](), [docs/zh_cn/conf.py:1-102](), [docs/en/index.rst:1-125](), [docs/zh_cn/index.rst:1-126]()

---

## Sphinx Configuration

The Sphinx configuration is defined in `conf.py` files located in both `docs/en/` and `docs/zh_cn/` directories. These files configure extensions, themes, build options, and auto-generation features.

### Core Configuration

| Configuration Item | Value | Purpose |
|-------------------|-------|---------|
| Sphinx Version | 8.0.2 | Documentation generator [requirements/docs.txt:4-4]() |
| Theme | sphinx_book_theme | Modern, responsive HTML theme [docs/en/conf.py:142-142]() |
| Master Document | index | Root of documentation tree [docs/en/conf.py:119-119]() |
| Source Formats | .rst, .md | reStructuredText and Markdown [docs/en/conf.py:113-116]() |
| Languages | en, zh_CN | English and Chinese [docs/en/conf.py:127-127](), [docs/zh_cn/conf.py:126-126]() |

### Project Metadata

The configuration dynamically imports version information from the codebase:

```python
version_file = '../../lmdeploy/version.py'
with open(version_file) as f:
    exec(compile(f.read(), version_file, 'exec'))
__version__ = locals()['__version__']
```

This approach at [docs/en/conf.py:28-31]() ensures documentation version always matches the code version.

### Theme Configuration

The `sphinx_book_theme` is configured with repository integration:

| Theme Option | Value | Feature |
|-------------|-------|---------|
| path_to_docs | docs/en or docs/zh_cn | Documentation source path [docs/en/conf.py:152-152]() |
| repository_url | https://github.com/InternLM/lmdeploy | GitHub integration [docs/en/conf.py:153-153]() |
| repository_branch | main | Default branch [docs/en/conf.py:154-154]() |
| use_edit_page_button | True | Edit on GitHub [docs/en/conf.py:158-158]() |
| use_source_button | True | View source [docs/en/conf.py:159-159]() |
| use_issues_button | True | Report issues [docs/en/conf.py:160-160]() |
| use_repository_button | True | Go to repository [docs/en/conf.py:161-161]() |
| use_download_button | True | Download documentation [docs/en/conf.py:162-162]() |
| use_sidenotes | True | Margin notes support [docs/en/conf.py:163-163]() |

Sources: [docs/en/conf.py:151-173](), [docs/zh_cn/conf.py:152-174]()

---

## OpenAPI Auto-Generation

The documentation system automatically generates OpenAPI specifications from FastAPI applications during the Sphinx build process. This ensures API documentation always reflects the actual implementation.

### OpenAPI Specification Generation Flow

```mermaid
sequenceDiagram
    participant ConfPy as "docs/en/conf.py"
    participant APIServer as "lmdeploy.serve.openai.api_server.router"
    participant RespRouter as "lmdeploy.serve.openai.responses.create_responses_router"
    participant ProxyServer as "lmdeploy.serve.proxy.proxy.app"
    participant FastAPI as "FastAPI Framework"
    participant FileSystem as "docs/en/_static/*.yaml"
    
    ConfPy->>APIServer: Import router
    ConfPy->>RespRouter: Import create_responses_router
    ConfPy->>ProxyServer: Import app
    
    ConfPy->>FastAPI: Create "openai_server = FastAPI()"
    ConfPy->>FastAPI: "openai_server.include_router(router)"
    ConfPy->>FastAPI: "openai_server.include_router(create_responses_router(None))"
    ConfPy->>FastAPI: Add "/metrics" endpoint (metrics() function)
    
    ConfPy->>FastAPI: "openai_server.openapi()"
    FastAPI-->>ConfPy: OpenAPI dict
    
    ConfPy->>FastAPI: "proxy_server.openapi()"
    FastAPI-->>ConfPy: OpenAPI dict
    
    ConfPy->>FileSystem: Write "docs/en/_static/openai.yaml"
    ConfPy->>FileSystem: Write "docs/en/_static/proxy.yaml"
    
    Note over ConfPy,FileSystem: YAML specs used by<br/>sphinxcontrib.openapi<br/>to render API docs
```

### Implementation Details

The OpenAPI generation happens at [docs/en/conf.py:44-76]() and [docs/zh_cn/conf.py:45-77]():

1. **Import FastAPI applications**: The configuration imports the `router` from `lmdeploy.serve.openai.api_server` [docs/en/conf.py:24-24]() and `app` (aliased as `proxy_server`) from `lmdeploy.serve.proxy.proxy` [docs/en/conf.py:26-26]().
2. **Create FastAPI instance**: A new `openai_server` FastAPI instance is created and the main router plus the responses router are included [docs/en/conf.py:46-48]().
3. **Add additional endpoints**: A `/metrics` endpoint is added via the `metrics()` function with Prometheus metrics documentation [docs/en/conf.py:51-66]().
4. **Generate OpenAPI specs**: Calls `.openapi()` method on both FastAPI applications [docs/en/conf.py:73-76]().
5. **Write YAML files**: Specifications are written to `_static/openai.yaml` and `_static/proxy.yaml` using `yaml.safe_dump` [docs/en/conf.py:72-76]().

The generated YAML files are then referenced in documentation pages using the `sphinxcontrib.openapi` extension in `docs/en/api/openapi.rst` [docs/en/api/openapi.rst:8-22]().

Sources: [docs/en/conf.py:44-76](), [docs/zh_cn/conf.py:45-77](), [docs/en/api/openapi.rst:1-25]()

---

## CLI Documentation Auto-Generation

The CLI documentation is automatically generated from the argparse-based command-line interface using the `sphinx-argparse-cli` extension.

### CLI Documentation Generation

```mermaid
graph LR
    CLIModule["lmdeploy.cli.run()"]
    SphinxArgparse["sphinx_argparse_cli<br/>extension"]
    CLIRST["docs/en/api/cli.rst"]
    HTMLOutput["HTML CLI Docs"]
    
    CLIModule -->|"Introspects ArgumentParser"| SphinxArgparse
    CLIRST -->|"Directive invokes"| SphinxArgparse
    SphinxArgparse -->|"Generates RST"| HTMLOutput
```

### Implementation

The CLI documentation pages use the `sphinx_argparse_cli` directive. This directive at [docs/en/api/cli.rst:4-8]() and [docs/zh_cn/api/cli.rst:4-8]():

- **:module:** Specifies `lmdeploy.cli`.
- **:func:** Points to `run`.
- **:prog:** Sets the program name to `lmdeploy`.

The extension introspects the `run()` function in `lmdeploy.cli`, extracts the argparse configuration, and generates formatted documentation showing all commands, subcommands, arguments, and options.

Sources: [docs/en/api/cli.rst:1-9](), [docs/zh_cn/api/cli.rst:1-9]()

---

## Multi-Language Support

The documentation system provides complete multi-language support with separate build configurations for English and Chinese documentation.

### Directory Structure

```
docs/
├── en/                      # English documentation [docs/en/conf.py:152]
│   ├── conf.py             # English Sphinx config
│   ├── index.rst           # English main TOC
│   ├── _static/            # English static assets
│   └── ...                 # English content files
└── zh_cn/                  # Chinese documentation [docs/zh_cn/conf.py:154]
    ├── conf.py             # Chinese Sphinx config
    ├── index.rst           # Chinese main TOC
    ├── _static/            # Chinese static assets
    └── ...                 # Chinese content files
```

### Configuration Differences

| Setting | English | Chinese |
|---------|---------|---------|
| Language Code | `en` [docs/en/conf.py:127] | `zh_CN` [docs/zh_cn/conf.py:126] |
| Path to Docs | `docs/en` [docs/en/conf.py:152] | `docs/zh_cn` [docs/zh_cn/conf.py:154] |
| Index Title | "Welcome to LMDeploy's tutorials!" [docs/en/index.rst:1] | "欢迎来到 LMDeploy 的中文教程！" [docs/zh_cn/index.rst:1] |

### Multi-Language Documentation Structure

```mermaid
graph TB
    subgraph "English_Docs_en"
        ENIndex["index.rst<br/>Get Started, Models, etc."]
        ENGetStarted["get_started/*.md"]
        ENLLM["llm/*.md"]
        ENMultiModal["multi_modal/*.md"]
        ENAPI["api/*.rst"]
    end
    
    subgraph "Chinese_Docs_zh_cn"
        CNIndex["index.rst<br/>快速上手, 模型列表, etc."]
        CNGetStarted["get_started/*.md"]
        CNLLM["llm/*.md"]
        CNMultiModal["multi_modal/*.md"]
        CNAPI["api/*.rst"]
    end
    
    ENIndex --> ENGetStarted
    ENIndex --> ENLLM
    ENIndex --> ENMultiModal
    ENIndex --> ENAPI
    
    CNIndex --> CNGetStarted
    CNIndex --> CNLLM
    CNIndex --> CNMultiModal
    CNIndex --> CNAPI
```

Sources: [docs/en/index.rst:1-125](), [docs/zh_cn/index.rst:1-126](), [docs/en/conf.py:127](), [docs/zh_cn/conf.py:126]()

---

## Sphinx Extensions

The documentation system uses multiple Sphinx extensions to provide advanced features. Extensions are configured identically in both language versions at [docs/en/conf.py:88-102]() and [docs/zh_cn/conf.py:89-103]().

### Extension Configuration Table

| Extension | Purpose |
|-----------|---------|
| `myst_parser` | Markdown support via MyST [docs/en/conf.py:89] |
| `sphinx_argparse_cli` | CLI documentation auto-generation [docs/en/conf.py:90] |
| `sphinx.ext.autodoc` | Python API documentation from docstrings [docs/en/conf.py:91] |
| `sphinx.ext.autosectionlabel` | Auto-generate cross-reference labels [docs/en/conf.py:92] |
| `sphinx.ext.viewcode` | Source code links in documentation [docs/en/conf.py:96] |
| `sphinxcontrib.mermaid` | Mermaid diagram rendering [docs/en/conf.py:100] |
| `sphinxcontrib.openapi` | OpenAPI spec rendering [docs/en/conf.py:101] |

### MyST Parser Extensions

The MyST parser is configured with additional extensions at [docs/en/conf.py:182-194]():

```python
myst_enable_extensions = [
    'dollarmath',      # LaTeX math with $ delimiters
    'amsmath',         # Advanced math environments
    'deflist',         # Definition lists
    'colon_fence',     # ::: fenced blocks
]
myst_heading_anchors = 5  # Auto-generate anchors for h1-h5
```

Sources: [docs/en/conf.py:88-102](), [docs/en/conf.py:182-194]()

---

## Documentation Structure

The documentation is organized into a hierarchical structure defined in `index.rst`.

### Documentation Navigation Structure

```mermaid
graph TB
    Index["index.rst<br/>Main Entry Point"]
    
    GetStarted["Get Started<br/>Installation, Quick Start"]
    Models["Models<br/>Supported Models, Reward Models"]
    LLMDeploy["LLMs Deployment<br/>Pipeline, API Server, Tools"]
    VLMDeploy["VLMs Deployment<br/>Multi-modal Pipeline, API"]
    Quantization["Quantization<br/>W4A16, W8A8, KV Quant"]
    Benchmark["Benchmark<br/>Performance, OpenCompass"]
    Advanced["Advanced Guide<br/>TurboMind, PyTorch, Profiling"]
    API["API Reference<br/>Pipeline, OpenAPI, CLI"]
    
    Index --> GetStarted
    Index --> Models
    Index --> LLMDeploy
    Index --> VLMDeploy
    Index --> Quantization
    Index --> Benchmark
    Index --> Advanced
    Index --> API
```

### API Reference Structure

The API Reference section uses different auto-generation strategies:

1. **Pipeline API** (`api/pipeline.rst`): Uses `sphinx.ext.autodoc` to document the `pipeline` function and `Pipeline`, `PytorchEngineConfig`, `TurbomindEngineConfig`, `GenerationConfig`, and `ChatTemplateConfig` classes [docs/en/api/pipeline.rst:7-19]().
2. **OpenAPI** (`api/openapi.rst`): Uses `sphinxcontrib.openapi` to render the auto-generated YAML specifications from `_static/openai.yaml` and `_static/proxy.yaml` [docs/en/api/openapi.rst:8-22]().
3. **CLI** (`api/cli.rst`): Uses `sphinx_argparse_cli` to document the command-line interface [docs/en/api/cli.rst:4-8]().

Sources: [docs/en/index.rst:38-128](), [docs/zh_cn/index.rst:37-122](), [docs/en/api/pipeline.rst:1-20]()

---

## Build Dependencies

The documentation build process requires specific Python packages.

### Core Documentation Dependencies

From [requirements/docs.txt:1-12]():
- `sphinx==8.0.2`: Core documentation engine.
- `myst-parser`: Markdown support.
- `sphinxcontrib-mermaid`: Diagram support.
- `sphinxcontrib-openapi`: API documentation rendering.

### ReadTheDocs Dependencies

The [requirements/readthedocs.txt:1-15]() file includes additional dependencies needed for building on ReadTheDocs, including `fastapi`, `pyyaml`, `torch`, and `transformers`. These are necessary to import the codebase modules during the build process to generate the OpenAPI specs and docstrings.

Sources: [requirements/docs.txt:1-12](), [requirements/readthedocs.txt:1-15]()

---

## HTML Output Configuration

The Sphinx build generates HTML documentation with specific styling.

### Static Files and Styling

The documentation includes custom CSS at [docs/en/conf.py:178-179]():

```python
html_static_path = ['_static']
html_css_files = ['css/readthedocs.css']
```

### Documentation Build Process Flow

```mermaid
graph TB
    Start["Documentation Build Start"]
    
    ReadConf["Read conf.py<br/>Import version<br/>Import API modules"]
    
    GenOpenAPI["Generate OpenAPI<br/>_static/openai.yaml<br/>_static/proxy.yaml"]
    
    ProcessRST["Process RST Files<br/>Apply directives<br/>sphinx_argparse_cli"]
    
    ProcessMD["Process MD Files<br/>MyST parser<br/>CommonMark + extensions"]
    
    Autodoc["Autodoc Processing<br/>Extract docstrings<br/>Generate API docs"]
    
    RenderOpenAPI["Render OpenAPI<br/>sphinxcontrib.openapi<br/>YAML → HTML"]
    
    BuildHTML["Build HTML<br/>Apply theme<br/>Generate search index"]
    
    Output["HTML Output<br/>_build/html/"]
    
    Start --> ReadConf
    ReadConf --> GenOpenAPI
    GenOpenAPI --> ProcessRST
    GenOpenAPI --> ProcessMD
    ProcessRST --> Autodoc
    ProcessRST --> RenderOpenAPI
    ProcessMD --> BuildHTML
    Autodoc --> BuildHTML
    RenderOpenAPI --> BuildHTML
    BuildHTML --> Output
```

Sources: [docs/en/conf.py:1-102](), [docs/zh_cn/conf.py:1-102]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh-CN.md](README_zh-CN.md)
- [docs/en/quantization/w4a16.md](docs/en/quantization/w4a16.md)
- [docs/en/supported_models/supported_models.md](docs/en/supported_models/supported_models.md)
- [docs/zh_cn/quantization/w4a16.md](docs/zh_cn/quantization/w4a16.md)
- [docs/zh_cn/supported_models/supported_models.md](docs/zh_cn/supported_models/supported_models.md)
- [lmdeploy/archs.py](lmdeploy/archs.py)
- [lmdeploy/cli/chat.py](lmdeploy/cli/chat.py)
- [lmdeploy/cli/cli.py](lmdeploy/cli/cli.py)
- [lmdeploy/cli/entrypoint.py](lmdeploy/cli/entrypoint.py)
- [lmdeploy/cli/lite.py](lmdeploy/cli/lite.py)
- [lmdeploy/cli/serve.py](lmdeploy/cli/serve.py)
- [lmdeploy/cli/utils.py](lmdeploy/cli/utils.py)
- [lmdeploy/lite/apis/auto_awq.py](lmdeploy/lite/apis/auto_awq.py)
- [lmdeploy/lite/apis/calibrate.py](lmdeploy/lite/apis/calibrate.py)
- [lmdeploy/lite/apis/gptq.py](lmdeploy/lite/apis/gptq.py)
- [lmdeploy/lite/apis/smooth_quant.py](lmdeploy/lite/apis/smooth_quant.py)
- [lmdeploy/lite/quantization/activation/observer.py](lmdeploy/lite/quantization/activation/observer.py)
- [lmdeploy/lite/quantization/awq.py](lmdeploy/lite/quantization/awq.py)
- [lmdeploy/lite/quantization/calibration.py](lmdeploy/lite/quantization/calibration.py)
- [lmdeploy/lite/utils/calib_dataloader.py](lmdeploy/lite/utils/calib_dataloader.py)
- [lmdeploy/lite/utils/load.py](lmdeploy/lite/utils/load.py)
- [lmdeploy/messages.py](lmdeploy/messages.py)
- [lmdeploy/model.py](lmdeploy/model.py)
- [lmdeploy/pytorch/backends/cuda/graph_runner.py](lmdeploy/pytorch/backends/cuda/graph_runner.py)
- [lmdeploy/pytorch/backends/cuda/op_backend.py](lmdeploy/pytorch/backends/cuda/op_backend.py)
- [lmdeploy/pytorch/backends/graph_runner.py](lmdeploy/pytorch/backends/graph_runner.py)
- [lmdeploy/pytorch/config.py](lmdeploy/pytorch/config.py)
- [lmdeploy/pytorch/engine/base.py](lmdeploy/pytorch/engine/base.py)
- [lmdeploy/pytorch/engine/config_builder.py](lmdeploy/pytorch/engine/config_builder.py)
- [lmdeploy/pytorch/engine/engine.py](lmdeploy/pytorch/engine/engine.py)
- [lmdeploy/pytorch/engine/engine_instance.py](lmdeploy/pytorch/engine/engine_instance.py)
- [lmdeploy/pytorch/engine/engine_loop.py](lmdeploy/pytorch/engine/engine_loop.py)
- [lmdeploy/pytorch/engine/executor/__init__.py](lmdeploy/pytorch/engine/executor/__init__.py)
- [lmdeploy/pytorch/engine/executor/base.py](lmdeploy/pytorch/engine/executor/base.py)
- [lmdeploy/pytorch/engine/executor/base_worker.py](lmdeploy/pytorch/engine/executor/base_worker.py)
- [lmdeploy/pytorch/engine/executor/mp_executor.py](lmdeploy/pytorch/engine/executor/mp_executor.py)
- [lmdeploy/pytorch/engine/executor/ray_executor.py](lmdeploy/pytorch/engine/executor/ray_executor.py)
- [lmdeploy/pytorch/engine/executor/uni_executor.py](lmdeploy/pytorch/engine/executor/uni_executor.py)
- [lmdeploy/pytorch/engine/inputs_maker.py](lmdeploy/pytorch/engine/inputs_maker.py)
- [lmdeploy/pytorch/engine/request.py](lmdeploy/pytorch/engine/request.py)
- [lmdeploy/pytorch/envs.py](lmdeploy/pytorch/envs.py)
- [lmdeploy/pytorch/messages.py](lmdeploy/pytorch/messages.py)
- [lmdeploy/pytorch/model_inputs.py](lmdeploy/pytorch/model_inputs.py)
- [lmdeploy/pytorch/models/module_map.py](lmdeploy/pytorch/models/module_map.py)
- [lmdeploy/pytorch/models/q_modules.py](lmdeploy/pytorch/models/q_modules.py)
- [lmdeploy/pytorch/models/utils/cudagraph.py](lmdeploy/pytorch/models/utils/cudagraph.py)
- [lmdeploy/pytorch/multimodal/data_type.py](lmdeploy/pytorch/multimodal/data_type.py)
- [lmdeploy/pytorch/paging/scheduler.py](lmdeploy/pytorch/paging/scheduler.py)
- [lmdeploy/serve/core/__init__.py](lmdeploy/serve/core/__init__.py)
- [lmdeploy/serve/core/health.py](lmdeploy/serve/core/health.py)
- [lmdeploy/serve/openai/api_client.py](lmdeploy/serve/openai/api_client.py)
- [lmdeploy/serve/openai/api_server.py](lmdeploy/serve/openai/api_server.py)
- [lmdeploy/serve/openai/protocol.py](lmdeploy/serve/openai/protocol.py)
- [lmdeploy/serve/proxy/proxy.py](lmdeploy/serve/proxy/proxy.py)
- [lmdeploy/turbomind/supported_models.py](lmdeploy/turbomind/supported_models.py)
- [lmdeploy/turbomind/turbomind.py](lmdeploy/turbomind/turbomind.py)
- [lmdeploy/utils.py](lmdeploy/utils.py)
- [lmdeploy/vl/model/builder.py](lmdeploy/vl/model/builder.py)
- [src/turbomind/python/bind.cpp](src/turbomind/python/bind.cpp)
- [tests/pytorch/engine/test_cudagraph_capture_batch_sizes.py](tests/pytorch/engine/test_cudagraph_capture_batch_sizes.py)
- [tests/pytorch/engine/test_inputs_maker.py](tests/pytorch/engine/test_inputs_maker.py)
- [tests/test_lmdeploy/test_model.py](tests/test_lmdeploy/test_model.py)
- [tests/test_lmdeploy/test_utils.py](tests/test_lmdeploy/test_utils.py)

</details>



This page provides definitions and technical context for codebase-specific terms, domain concepts, and architectural components within LMDeploy. It serves as a reference for onboarding engineers to understand the internal language and implementation details of the system.

## Core Architectural Terms

### TurboMind
The high-performance C++/CUDA inference engine of LMDeploy. It is designed for maximum throughput and low latency, featuring custom CUDA kernels for attention and quantization. It supports weight-only 4-bit quantization (W4A16), KV cache quantization, and recently MXFP4 on NVIDIA GPUs [README.md:38-40](), [README.md:100-110](). Implementation is handled via the `TurboMind` class which interfaces with the `_turbomind` C++ extension [lmdeploy/turbomind/turbomind.py:111-132]().

### PyTorch Engine
A secondary inference backend developed entirely in Python [README.md:68](). It allows for rapid experimentation and supports features like CUDA Graph optimization, graph mode on Ascend platforms, and speculative decoding [README.md:50-52](). The main entry point is the `Engine` class [lmdeploy/pytorch/engine/engine.py:92-107]().

### AsyncEngine
The top-level asynchronous wrapper used for serving. It manages the lifecycle of requests and coordinates with the underlying inference backend (TurboMind or PyTorch) [lmdeploy/serve/openai/api_server.py:50](). It maintains an `epoch` to coordinate session-wide aborts or terminations [lmdeploy/serve/openai/api_server.py:126-128]().

### Continuous Batching (Persistent Batching)
A technique where requests are inserted into the running batch as soon as they arrive, rather than waiting for the entire current batch to finish. This significantly increases GPU utilization and request throughput [README.md:100]().

---

## Model & Chat System

### Chat Template
A structure that defines how raw user messages (roles like `user`, `assistant`, `system`) are formatted into a single string (prompt) that the model understands.
*   **Registry**: Managed via the `MODELS` registry [lmdeploy/model.py:13]().
*   **Config**: Defined in `ChatTemplateConfig`, which allows overriding system prompts, stop words, and separators [lmdeploy/model.py:35-70]().
*   **Base Template**: The `BaseChatTemplate` provides the default logic for concatenating messages into a prompt string [lmdeploy/model.py:113-142]().

### Stop Words / Bad Words
*   **Stop Words**: Specific strings or token IDs that, when generated, signal the engine to terminate generation for that request [lmdeploy/messages.py:125-127]().
*   **Bad Words**: Tokens that the model is explicitly prohibited from generating [lmdeploy/messages.py:126-128]().

### Model Entity Mapping
The following diagram bridges the conceptual chat template to the code entities that implement it.

**Chat Template Implementation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message"]
        SysPrompt["System Prompt"]
    end

    subgraph "Code Entity Space"
        CTC["ChatTemplateConfig (lmdeploy/model.py)"]
        Registry["MODELS Registry (lmdeploy/model.py)"]
        BaseTempl["BaseChatTemplate (lmdeploy/model.py)"]
        
        CTC -->|model_name| Registry
        Registry -->|returns| BaseTempl
        BaseTempl -->|get_prompt| FinalStr["Formatted Prompt String"]
    end

    UserMsg --> CTC
    SysPrompt --> CTC
```
Sources: [lmdeploy/model.py:13-110](), [lmdeploy/model.py:113-167]()

---

## Inference & Execution

### Blocked KV Cache
A memory management strategy that divides the Key-Value cache into fixed-size "blocks" (paged attention). This prevents memory fragmentation and allows for efficient prefix caching [README.md:100](). Configuration is managed via `CacheConfig`, which defines `block_size` and `num_gpu_blocks` [lmdeploy/pytorch/config.py:108-130]().

### Executor
The component responsible for hardware-level execution. It abstracts the differences between single-GPU and multi-GPU (distributed) environments.
*   **RayExecutor**: Uses Ray for multi-node/multi-GPU distribution [lmdeploy/pytorch/engine/executor/ray_executor.py:23]().
*   **build_executor**: A factory function used by the `Engine` to initialize the appropriate executor based on `device_type` and `distributed_executor_backend` [lmdeploy/pytorch/engine/engine.py:152-164]().

### Tensor Parallelism (TP)
A model parallelism strategy where individual layers (tensors) are split across multiple GPUs. LMDeploy supports TP for both engines to handle large models [README.md:88-90](). TurboMind uses a specific `update_parallel_config` to handle `attn_tp_size` and `mlp_tp_size` [lmdeploy/turbomind/turbomind.py:83-104](). PyTorch engine manages TP via `DistConfig` [lmdeploy/pytorch/config.py:158-199]().

### Data Flow: Request to Token
The following diagram maps the logical flow of a request through the system's code entities.

**Request Processing Pipeline**
```mermaid
sequenceDiagram
    participant API as "api_server.py (lmdeploy/serve/openai)"
    participant AE as "AsyncEngine (lmdeploy/serve/core)"
    participant RM as "RequestManager (lmdeploy/pytorch/engine/request)"
    participant SCHED as "Scheduler (lmdeploy/pytorch/paging/scheduler)"
    participant EXE as "Executor (lmdeploy/pytorch/engine/executor/base)"

    API->>AE: generate(ChatCompletionRequest)
    AE->>RM: add_request(session_id, input_ids)
    RM->>SCHED: schedule()
    Note over SCHED: Allocates KV Cache Blocks
    SCHED->>EXE: execute(batch)
    EXE->>EXE: _tm_model.step() / model.forward()
    EXE-->>API: Yields tokens/logprobs
```
Sources: [lmdeploy/serve/openai/api_server.py:116-128](), [lmdeploy/pytorch/engine/engine.py:152-185](), [lmdeploy/pytorch/engine/request.py:33]()

---

## Quantization Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **W4A16** | 4-bit Weight, 16-bit Activation. Common for AWQ. | [docs/en/supported_models/supported_models.md:7-13]() |
| **KV INT8/INT4** | Quantizing the Key-Value cache to 8-bit or 4-bit to save memory. | [README.md:60](), [lmdeploy/messages.py:20-27]() |
| **AWQ** | Activation-aware Weight Quantization, a popular 4-bit quantization method. | [README.md:87](), [lmdeploy/pytorch/config.py:46-50]() |
| **SmoothQuant** | A technique to migrate quantization difficulty from activations to weights. | [lmdeploy/lite/apis/smooth_quant.py]() |
| **FP8** | 8-bit floating point quantization (e4m3fn or e5m2) for KV cache. | [lmdeploy/messages.py:25-26]() |
| **MXFP4** | Microscaling 4-bit floating point, supported in TurboMind for V100+ GPUs. | [README.md:38]() |

---

## Serving & Protocols

### OpenAI Protocol
LMDeploy implements an OpenAI-compatible API. Key data structures include:
*   `ChatCompletionRequest`: The standard input format supporting `messages`, `tools`, and `response_format` [lmdeploy/serve/openai/protocol.py:142-201]().
*   `UsageInfo`: Tracks prompt and completion token counts [lmdeploy/serve/openai/protocol.py:59-74]().

### Session
A sequence of related requests from a single user. LMDeploy uses `session_id` to manage KV cache persistence across multiple turns in a conversation [lmdeploy/serve/openai/api_server.py:116-128](). The `VariableInterface` in the API server handles session creation and mapping [lmdeploy/serve/openai/api_server.py:103-149]().

### Disaggregated Serving
A deployment mode where Prefill (computing KV cache for the prompt) and Decoding (generating new tokens) are separated into different instances or nodes. This uses specialized configurations like `EngineRole` (Prefill, Decoding, or Hybrid) [lmdeploy/pytorch/disagg/config.py:14]() and migration protocols to move cache blocks between engines [lmdeploy/pytorch/engine/engine.py:54-56](). Migration requests are handled via the `MigrationRequest` protocol [lmdeploy/messages.py:145]().

Sources: [lmdeploy/messages.py:11-12](), [lmdeploy/serve/openai/api_server.py:31-88](), [lmdeploy/pytorch/config.py:108-134](), [lmdeploy/pytorch/engine/engine.py:14-20]()