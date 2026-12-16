<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/lmdeploy · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh-CN.md](README_zh-CN.md)
- [docs/en/get_started/installation.md](docs/en/get_started/installation.md)
- [docs/en/multi_modal/cogvlm.md](docs/en/multi_modal/cogvlm.md)
- [docs/en/supported_models/supported_models.md](docs/en/supported_models/supported_models.md)
- [docs/zh_cn/get_started/installation.md](docs/zh_cn/get_started/installation.md)
- [docs/zh_cn/multi_modal/cogvlm.md](docs/zh_cn/multi_modal/cogvlm.md)
- [docs/zh_cn/supported_models/supported_models.md](docs/zh_cn/supported_models/supported_models.md)
- [lmdeploy/__init__.py](lmdeploy/__init__.py)
- [lmdeploy/archs.py](lmdeploy/archs.py)
- [lmdeploy/model.py](lmdeploy/model.py)
- [lmdeploy/pytorch/models/module_map.py](lmdeploy/pytorch/models/module_map.py)
- [lmdeploy/turbomind/supported_models.py](lmdeploy/turbomind/supported_models.py)
- [lmdeploy/version.py](lmdeploy/version.py)
- [lmdeploy/vl/model/builder.py](lmdeploy/vl/model/builder.py)
- [tests/test_lmdeploy/test_messages.py](tests/test_lmdeploy/test_messages.py)
- [tests/test_lmdeploy/test_model.py](tests/test_lmdeploy/test_model.py)

</details>



LMDeploy is a toolkit for compressing, deploying, and serving Large Language Models (LLMs) and Vision-Language Models (VLMs). Developed by the [MMRazor](https://github.com/open-mmlab/mmrazor) and [MMDeploy](https://github.com/open-mmlab/mmdeploy) teams, it provides a complete solution for optimizing and deploying transformer-based models in production environments. It focuses on efficiency, flexible deployment, and rich serving capabilities, enabling high-performance inference on multiple hardware platforms with a unified user interface. [README.md:96-106](), [README_zh-CN.md:97-107]()

This page provides a high-level overview of LMDeploy's architecture, design philosophy, and core capabilities. For detailed information on specific aspects, refer to the following child pages:
- For architecture details, see [System Architecture](#1.1)
- For model compatibility and backend selection, see [Supported Models and Backend Selection](#1.2)
- For setup instructions, see [Installation and Setup](#1.3)

---

## Core Purpose and Design Philosophy

LMDeploy addresses three core challenges in large model deployment:

1. **Compression**: Offers state-of-the-art quantization techniques such as 4-bit weight (W4A16) quantization including AWQ, 8-bit weight-activation quantization (W8A8), KV cache quantization to INT4/8, FP8, and MXFP4 formats, significantly reducing model size and accelerating inference. [README.md:31-41](), [README_zh-CN.md:31-41]()

2. **Deployment**: Enables conversion of models to inference-optimized formats and supports multi-platform deployment across NVIDIA GPUs (CUDA), Huawei Ascend NPUs, AMD GPUs (ROCm), Cambricon and MACA accelerators. This extensible device support allows deploying a wide variety of LLM and VLM architectures. [docs/en/get_started/installation.md:6-12](), [docs/zh_cn/get_started/installation.md:6-12]()

3. **Serving**: Provides scalable and extensible serving layers with OpenAI-compatible REST APIs, multi-model and multi-machine orchestration, proxy servers for distributed deployments, and asynchronous engines designed for high throughput and low latency. [README.md:104-106](), [README_zh-CN.md:104-106]()

The toolkit implements a **dual-engine design** balancing extreme performance with accessibility:
- **TurboMind Engine**: Developed in C++/CUDA for ultimate inference speed, employing persistent batching, blocked KV cache, optimized CUDA kernels, and advanced quantization, primarily targeting NVIDIA GPUs.
- **PyTorch Engine**: Fully Python-based, supporting a broader range of platforms and rapid prototyping, with native PyTorch integration, CUDA graph optimizations, and multiple backend abstractions.

This dual approach enables users to choose the engine that best fits their deployment scenario and hardware environment. [docs/en/get_started/installation.md:3-5](), [lmdeploy/archs.py:10-51]()

---

## System Components

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["CLI Commands<br/>`lmdeploy chat`, `lmdeploy serve`"]
        PythonAPI["Python API<br/>`lmdeploy.pipeline()`"]
        Docker["Docker Images"]
    end

    subgraph "Model Management Layer"
        ChatTemplate["`ChatTemplateConfig`<br/>`MODELS` registry"]
        ModelDetection["`get_model_arch()`<br/>`check_vl_llm()`"]
        ModelRegistry["`MODULE_MAP`<br/>Supported model mapping"]
    end

    subgraph "Inference Engines"
        TurboMind["TurboMind Engine<br/>C++/CUDA"]
        PyTorchEngine["PyTorch Engine<br/>Pure Python"]
        BackendSelector["`autoget_backend()`"]
    end

    subgraph "Serving Layer"
        AsyncEngine["`AsyncEngine`<br/>`VLAsyncEngine`"]
        APIServer["FastAPI Server<br/>OpenAI-compatible APIs"]
        ProxyServer["Proxy Server<br/>Multi-node orchestration"]
    end

    subgraph "Optimization Features"
        Quantization["Quantization<br/>W4A16, W8A8, KV INT4/8"]
        PrefixCache["Automatic Prefix Caching"]
        Parallelism["Distributed Execution<br/>TP, DP, EP"]
    end

    CLI --> ChatTemplate
    PythonAPI --> ChatTemplate
    ChatTemplate --> ModelDetection
    ModelDetection --> ModelRegistry
    ModelRegistry --> BackendSelector
    BackendSelector --> TurboMind
    BackendSelector --> PyTorchEngine
    TurboMind --> AsyncEngine
    PyTorchEngine --> AsyncEngine
    AsyncEngine --> APIServer
    APIServer --> ProxyServer
    Quantization --> TurboMind
    Quantization --> PyTorchEngine
    PrefixCache --> TurboMind
    Parallelism --> PyTorchEngine
```

### Explanation:

- **User Interface Layer** exposes command line tools, Python APIs, and containerized deployment options.
- **Model Management Layer** handles chat template application, architecture detection, and maps models to implementations.
- **Inference Engines** include TurboMind (high-performance CUDA backend) and PyTorch (flexible Python backend), with an automatic backend selector.
- **Serving Layer** provides asynchronous execution, HTTP API serving, and distributed proxy support.
- **Optimization Features** include quantization, prefix caching, and parallelism enabling efficient and scalable deployment.

**Sources:** [lmdeploy/archs.py:10-121](), [lmdeploy/pytorch/models/module_map.py:6-11](), [lmdeploy/archs.py:124-162]()

---

## Dual-Engine Architecture and Backend Selection

LMDeploy employs two inference backends balancing trade-offs between performance and feature coverage:

| Aspect                | TurboMind Engine                            | PyTorch Engine                                 |
|-----------------------|--------------------------------------------|------------------------------------------------|
| **Implementation**    | C++ with CUDA kernels                       | Pure Python with PyTorch                        |
| **Design Goal**       | Maximize inference speed & efficiency      | Developer accessibility and wider hardware support |
| **Model Coverage**    | ~35 popular architectures                   | Over 60 architectures including multimodal    |
| **Hardware Support**  | NVIDIA GPUs (CUDA, sm70+)                    | CUDA, Ascend, ROCm, MACA, Cambricon           |
| **Precision Formats** | FP16/BF16, W4A16, KV INT4/8, MXFP4         | FP16/BF16, W8A8, W4A16, KV INT4/8              |
| **Key Features**      | Persistent batch, blocked KV cache, custom CUDA kernels | Graph optimizations, flexible backends, multi-device |

### Backend Selection Flow

```mermaid
graph TB
    ModelPath["Model Path"]
    GetArch["`get_model_arch()`<br/>Extract arch from config"]
    CheckTM["`is_supported()`<br/>Check TurboMind support"]
    CheckHeadDim{"head_dim == 128?"}
    CheckSpecial{"Special Cases<br/>Window Attention<br/>VLM Models"}
    UseTM["Select TurboMind Backend"]
    UsePT["Fallback to PyTorch Backend"]
    Configure["`autoget_backend_config()`<br/>Engine Config"]

    ModelPath --> GetArch
    GetArch --> CheckTM
    CheckTM -->|Supported| CheckHeadDim
    CheckTM -->|Not Supported| UsePT
    CheckHeadDim -->|Yes| CheckSpecial
    CheckHeadDim -->|No| UsePT
    CheckSpecial -->|Standard LLM| UseTM
    CheckSpecial -->|Window Attn or VLM| UsePT
    UseTM --> Configure
    UsePT --> Configure
```

- The function `autoget_backend()` automatically selects TurboMind if the model architecture and conditions are fully supported, otherwise falls back to PyTorch.
- Checks include TurboMind support, model head dimension requirements (TurboMind requires head_dim=128 for KV cache quantization), and special cases like window attention requiring PyTorch. [lmdeploy/archs.py:10-51](), [lmdeploy/turbomind/supported_models.py:39-76](), [docs/en/supported_models/supported_models.md:49-54]()

**Sources:** [lmdeploy/archs.py:10-90](), [docs/en/supported_models/supported_models.md:49-54]()

---

## Model Support System

LMDeploy supports a broad set of LLM and VLM architectures curated through a flexible registration system.

### PyTorch Engine Model Mapping

The PyTorch engine maps HuggingFace style model class names to LMDeploy implementations using `MODULE_MAP` and specialized device mappings (`ASCEND_MODULE_MAP`, etc.). This supports models like Llama, Qwen, GLM, DeepSeek, InternVL, and many others.

```plaintext
MODULE_MAP Examples:
- 'LlamaForCausalLM' -> 'lmdeploy.pytorch.models.llama.LlamaForCausalLM'
- 'Qwen2VLForConditionalGeneration' -> 'lmdeploy.pytorch.models.qwen2_vl.Qwen2VLForConditionalGeneration'
```

This mapping enables seamless loading and inference through PyTorch backend on multiple devices. [lmdeploy/pytorch/models/module_map.py:6-228]()

### Chat Templates

LMDeploy uses a registry `MODELS` to manage chat template implementations that format prompts and conversations appropriately per model.

- The `ChatTemplateConfig` dataclass encapsulates chat prompt parameters like system messages, user/assistant delimiters, stopping words, and capabilities such as "chat", "completion", or "python".
- Templates are extensible and support remote code trust flags.
- Base and model-specific chat templates define how user inputs are converted into textual prompts used for generation. [lmdeploy/model.py:14-110]()

**Sources:** [lmdeploy/model.py:14-110](), [lmdeploy/pytorch/models/module_map.py:24-245]()

---

## Key Capabilities and Features

| Feature                    | Description                                              | Implementation Layer             |
|----------------------------|----------------------------------------------------------|---------------------------------|
| Persistent Batching        | Continuous batching of multiple requests for better throughput | TurboMind engine                |
| Blocked KV Cache           | Efficient KV cache with blocking to optimize memory usage | Both engines                   |
| Dynamic Split & Fuse       | Adaptive splitting and fusion of requests for performance| TurboMind engine                |
| CUDA Graphs                | Kernel and execution graph fusion for faster inference   | PyTorch engine                 |
| Tensor Parallelism (TP)    | Model sharding across multiple GPUs                      | Both engines                   |
| Quantization Support       | W4A16 (AWQ, llm-compressor), W8A8, KV INT4/8, FP8       | Both engines                   |
| Multi-platform Support     | NVIDIA CUDA, Huawei Ascend, AMD ROCm, MACA, Cambricon    | Especially PyTorch engine      |
| OpenAI-Compatible API      | HTTP API server that mimics OpenAI API, supporting streaming | Serving layer                  |
| Multi-model Serving        | Proxy server handles routing and load balancing across machines and models | Serving layer                  |

**Sources:** [README.md:31-41](), [README_zh-CN.md:99-107](), [docs/en/supported_models/supported_models.md:5-155]()

---

## Entry Points and Usage Patterns

### Python Pipeline API

The `lmdeploy.pipeline()` function abstracts model loading, backend selection, and task dispatching. It uses `get_model_arch()` to detect model architecture and selects task types ("llm" or "vlm") mapping to engine classes such as `AsyncEngine` or `VLAsyncEngine`. [lmdeploy/archs.py:120-132]()

### CLI Commands

- `lmdeploy chat`: Interactive chat interface with a specified model backend.
- `lmdeploy serve api_server`: Launches an OpenAI-compatible FastAPI-based server for inference.
- Other commands support batch inference and model conversion.

### Docker and Container Deployment

LMDeploy provides prebuilt Docker images and multi-stage build scripts supporting different CUDA versions and hardware targets (Ascend, ROCm, MACA, Cambricon). This facilitates easy deployment in diverse environments. [docs/en/get_started/installation.md:45-66]()

---

## Hardware and Platform Support Summary

| Platform                | Engine Support         | Precision & Features                  | Notes                        |
|------------------------|-----------------------|-------------------------------------|------------------------------|
| NVIDIA GPUs (V100+)    | TurboMind + PyTorch   | FP16/BF16, W4A16, KV INT4/8, MXFP4 | High performance with TurboMind  |
| Huawei Ascend          | PyTorch only          | FP16/BF16, W8A8, W4A16              | Graph mode support            |
| AMD ROCm               | PyTorch only          | FP16/BF16                           | ROCm PyTorch builds           |
| MACA / Cambricon       | PyTorch only          | FP16/BF16                           | Specialized accelerator support|

Minimum recommended CUDA version is 11.3. [docs/en/get_started/installation.md:6-12]()

**Sources:** [docs/en/supported_models/supported_models.md:5-158](), [docs/en/get_started/installation.md:6-12](), [lmdeploy/pytorch/models/module_map.py:6-11]()

---

## Version and Installation Recommendations

- LMDeploy current version is **0.18.0**. [lmdeploy/version.py:3]()
- Recommended to install via pip inside a conda environment with Python 3.10-3.13.
- Supports installation from source with CUDA and optional backends.
- Environment variables can disable TurboMind or enable support for specific hardware.

Example pip installation:

```shell
conda create -n lmdeploy python=3.12 -y
conda activate lmdeploy
pip install lmdeploy
```

For source:

```shell
pip install git+https://github.com/InternLM/lmdeploy.git
```

For disabling TurboMind (no CUDA build):

```shell
DISABLE_TURBOMIND=1 pip install git+https://github.com/InternLM/lmdeploy.git
```

**Sources:** [lmdeploy/version.py:1-27](), [docs/en/get_started/installation.md:13-22](), [docs/zh_cn/get_started/installation.md:13-22]()

---

# Summary

LMDeploy is a comprehensive toolkit catering to efficient LLM and VLM compression, deployment, and serving. Its dual-engine design provides both maximum inference throughput via TurboMind and broad versatile support via the PyTorch engine. It integrates advanced quantization, distributed serving, multiple hardware platforms, and OpenAI-compatible APIs to streamline large-scale model deployment pipelines.

The following child pages provide detailed technical insights and guides to specific aspects:
- [System Architecture](#1.1)
- [Supported Models and Backend Selection](#1.2)
- [Installation and Setup](#1.3)

---

**Sources:**  
[README.md:96-106]()  
[README_zh-CN.md:97-107]()  
[lmdeploy/archs.py:10-121,124-162]()  
[lmdeploy/model.py:14-110]()  
[lmdeploy/pytorch/models/module_map.py:6-228]()  
[docs/en/get_started/installation.md:3-66]()  
[docs/en/supported_models/supported_models.md:5-158]()  
[lmdeploy/version.py:1-27]()

---

