<!-- source: DeepWiki mcp.deepwiki.com · repo internlm/lmdeploy · page 1 Overview · fetched 2026-11-28 -->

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

