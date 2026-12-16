<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL · page 6 Deployment · fetched 2026-11-18 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [docker/docker_web_demo.sh](docker/docker_web_demo.sh)
- [requirements_web_demo.txt](requirements_web_demo.txt)
- [web_demo_mm.py](web_demo_mm.py)

</details>



## Purpose and Scope

This page provides comprehensive guidance on deploying Qwen3-VL models across various environments, from local development to production-scale serving. It covers the deployment architecture, backend options, and configuration strategies that apply across all deployment methods.

For specific deployment implementations:
- Local inference with Transformers library: see [Local Inference with Transformers](#6.1)
- Browser-based Gradio interface: see [Web Demo Interface](#6.2)
- High-throughput vLLM serving: see [vLLM Server Deployment](#6.3)
- SGLang alternative backend: see [SGLang Server Deployment](#6.4)
- Containerized deployment: see [Docker Deployment](#6.5)
- Cloud-managed API service: see [Cloud API (DashScope)](#6.6)

For model loading and inference fundamentals, see [Model Loading and Inference](#4.3).

---

## Deployment Architecture Overview

```mermaid
graph TB
    subgraph ModelArtifacts["Model Artifacts"]
        Checkpoint["Model Checkpoint<br/>config.json, safetensors"]
        Processor["AutoProcessor<br/>tokenizer, image/video processors"]
        FP8["FP8 Quantized Models<br/>*-FP8 variants"]
    end
    
    subgraph LocalDev["Local Development"]
        HFTransformers["AutoModelForImageTextToText<br/>transformers library"]
        WebDemoHF["web_demo_mm.py<br/>--backend hf"]
    end
    
    subgraph HighThroughput["High-Throughput Serving"]
        vLLMEngine["vllm.LLM<br/>vllm serve"]
        SGLangEngine["sglang.Engine<br/>sglang.launch_server"]
        WebDemoVLLM["web_demo_mm.py<br/>--backend vllm"]
    end
    
    subgraph APILayer["API Layer"]
        OpenAICompat["OpenAI-Compatible<br/>API Endpoint"]
        VLLMOffline["Offline Inference<br/>LLM.generate()"]
    end
    
    subgraph Container["Containerization"]
        DockerImage["qwenllm/qwenvl:qwen3vl-cu128<br/>Dockerfile-qwen3vl-cu128"]
        DockerScript["docker_web_demo.sh"]
    end
    
    subgraph Cloud["Cloud Services"]
        DashScope["DashScope API<br/>dashscope.aliyuncs.com"]
    end
    
    Checkpoint --> HFTransformers
    Checkpoint --> vLLMEngine
    Checkpoint --> SGLangEngine
    Processor --> HFTransformers
    Processor --> vLLMEngine
    Processor --> SGLangEngine
    FP8 --> vLLMEngine
    
    HFTransformers --> WebDemoHF
    vLLMEngine --> WebDemoVLLM
    vLLMEngine --> OpenAICompat
    SGLangEngine --> OpenAICompat
    vLLMEngine --> VLLMOffline
    
    WebDemoHF --> DockerImage
    WebDemoVLLM --> DockerImage
    DockerImage --> DockerScript
    
    DashScope --> OpenAICompat
```

**Deployment Architecture for Qwen3-VL Models**

The deployment architecture provides multiple pathways from model artifacts to production services. Model checkpoints and processors serve as the foundation, with three primary deployment backends: HuggingFace Transformers for development, vLLM for high-throughput production, and SGLang as an alternative. The `web_demo_mm.py` script supports both HF and vLLM backends through the `--backend` flag [web_demo_mm.py:48-52](). All serving options typically expose OpenAI-compatible APIs for standardized integration.

Sources: [README.md:856-1252](), [web_demo_mm.py:1-63]()

---

## Deployment Backend Options

### Backend Selection Matrix

| Backend | Use Case | Throughput | Memory Efficiency | Parallelism Support | Streaming |
|---------|----------|------------|-------------------|---------------------|-----------|
| **HuggingFace Transformers** | Development, prototyping, single requests | Low | Moderate | Limited (DataParallel) | ✅ `TextIteratorStreamer` |
| **vLLM** | Production serving, batch inference | High | High (PagedAttention) | ✅ Tensor/Expert parallel | ✅ Native streaming |
| **SGLang** | Alternative production backend | High | High | ✅ Tensor parallel | ✅ Native streaming |
| **DashScope API** | Managed cloud service | N/A | N/A | Managed | ✅ API streaming |

Sources: [README.md:856-896](), [web_demo_mm.py:48-52]()

### Backend Implementation Details

```mermaid
graph LR
    subgraph HFBackend["HuggingFace Backend"]
        HFLoad["AutoModelForImageTextToText.from_pretrained()"]
        HFProcessor["AutoProcessor.from_pretrained()"]
        HFGenerate["model.generate(**inputs)"]
        HFStreamer["TextIteratorStreamer"]
    end
    
    subgraph VLLMBackend["vLLM Backend"]
        VLLMLoad["LLM(model=path)"]
        VLLMProcessor["AutoProcessor + process_vision_info()"]
        VLLMGenerate["llm.generate(inputs, SamplingParams)"]
        VLLMServe["vllm serve"]
    end
    
    subgraph SGLangBackend["SGLang Backend"]
        SGLLoad["Engine(model_path=path)"]
        SGLProcessor["AutoProcessor + process_vision_info()"]
        SGLGenerate["engine.generate()"]
        SGLServe["sglang.launch_server"]
    end
    
    HFLoad --> HFGenerate
    HFProcessor --> HFGenerate
    HFGenerate --> HFStreamer
    
    VLLMLoad --> VLLMGenerate
    VLLMProcessor --> VLLMGenerate
    VLLMLoad --> VLLMServe
    
    SGLLoad --> SGLGenerate
    SGLProcessor --> SGLGenerate
    SGLLoad --> SGLServe
```

**Backend Implementation Pathways**

Each backend follows a distinct initialization and inference pattern. The HuggingFace backend uses `AutoModelForImageTextToText` with standard PyTorch inference [web_demo_mm.py:97-105](), while vLLM uses its specialized `LLM` class with `SamplingParams` for optimized batching [web_demo_mm.py:77-84](). The `web_demo_mm.py` script abstracts these differences through the `_load_model_processor()` function [web_demo_mm.py:66-105]().

Sources: [web_demo_mm.py:66-105](), [README.md:876-895]()

---

## Model Format and Quantization Support

### Supported Model Formats

Qwen3-VL models are available in multiple precision formats. The base models support BF16/FP16 with automatic mixed precision, while quantized variants include FP8 for vLLM deployment [README.md:65-66](). FP8 models provide optimal throughput on H100/H200 GPUs with CUDA 12+ [README.md:877-878](). AWQ-quantized models are also available for specific versions like Qwen2.5-VL [README.md:69-70]().

Sources: [README.md:65-72](), [README.md:877-886]()

### Quantization Configuration

The FP8 quantized models are recommended for production deployment with vLLM:

- **Checkpoint naming**: Models end with `-FP8` suffix (e.g., `Qwen3-VL-235B-A22B-Instruct-FP8`) [README.md:65-66]().
- **Hardware requirement**: NVIDIA H100 or H200 GPUs with CUDA 12+.
- **Memory savings**: Significant reduction compared to BF16 with minimal accuracy loss.
- **Loading**: Automatically detected by vLLM when using the FP8 checkpoint path.

```bash
# Example FP8 deployment command from vLLM documentation
vllm serve Qwen/Qwen3-VL-235B-A22B-Instruct-FP8 \
  --tensor-parallel-size 8 \
  --mm-encoder-tp-mode data \
  --enable-expert-parallel
```

Sources: [README.md:876-886]()

---

## Hardware and Parallelism Configuration

### Parallelism Strategies

vLLM supports multiple parallelism strategies for efficient deployment of large Qwen3-VL models. Tensor parallelism splits model layers across GPUs [web_demo_mm.py:57-60](), while expert parallelism distributes MoE experts for A3B and A22B variants [README.md:882](). Vision encoder parallelism enables data-parallel processing of images and videos [README.md:881](). The `web_demo_mm.py` script automatically detects GPU count for tensor parallelism if not specified [web_demo_mm.py:72-74]().

Sources: [README.md:876-886](), [web_demo_mm.py:53-60](), [web_demo_mm.py:72-84]()

---

## Vision Input Configuration

### Vision Processing Pipeline in Deployment

Vision inputs require careful configuration for optimal performance and token budget management. The `qwen-vl-utils` package provides `process_vision_info()` for preprocessing [web_demo_mm.py:181-186](). The `patch_size` is a critical parameter, usually 16 for Qwen3-VL [web_demo_mm.py:183]().

Sources: [web_demo_mm.py:181-186](), [README.md:412-435]()

---

## Context Length Extension

### YaRN Configuration for Extended Context

Qwen3-VL natively supports 256K context length, extensible to 1M+ using the YaRN (Yet another RoPE extensioN) method [README.md:32-33](). Configuration requires modifying `config.json` or passing server arguments to adjust `rope_scaling` parameters.

Sources: [README.md:763-795]()

---

## Web Demo Integration

### Web Demo Architecture

The `web_demo_mm.py` script provides a unified Gradio interface supporting both HuggingFace and vLLM backends. Backend selection occurs at startup via the `--backend` flag [web_demo_mm.py:48-52](). The script handles complex multimodal message transformations to ensure compatibility across different inference engines [web_demo_mm.py:157-175]().

Sources: [web_demo_mm.py:1-175](), [requirements_web_demo.txt:1-12]()

### Web Demo Command-Line Arguments

The web demo supports extensive configuration via command-line arguments [web_demo_mm.py:24-63]():

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `-c, --checkpoint-path` | str | `Qwen/Qwen3-VL-235B-A22B-Instruct` | Model checkpoint path |
| `--cpu-only` | flag | False | Run on CPU without GPU |
| `--flash-attn2` | flag | False | Enable Flash Attention 2 |
| `--backend` | str | `vllm` | Backend: `hf` or `vllm` |
| `--gpu-memory-utilization` | float | 0.70 | vLLM GPU memory fraction |
| `--tensor-parallel-size` | int | None | vLLM tensor parallel size |

Sources: [web_demo_mm.py:24-63]()

---

## Docker Containerization

### Docker Image Structure

The Docker image `qwenllm/qwenvl:qwen3vl-cu128` [docker/docker_web_demo.sh:5]() builds on vLLM's official OpenAI server image [docker/Dockerfile-qwen3vl-cu128:2](), adding necessary dependencies for multimodal processing like `qwen-vl-utils` and `torchcodec` [docker/Dockerfile-qwen3vl-cu128:7-8]().

Sources: [docker/Dockerfile-qwen3vl-cu128:1-14]()

### Docker Deployment Script

The `docker_web_demo.sh` script automates Docker deployment by pulling the image and starting a container with GPU access [docker/docker_web_demo.sh:51-60](). It mounts the checkpoint directory to a shared path inside the container [docker/docker_web_demo.sh:58]().

**Script usage**:
```bash
bash docker/docker_web_demo.sh -c /path/to/Qwen-Instruct --port 8901
```

Sources: [docker/docker_web_demo.sh:1-64]()

---

## API Serving Interfaces

### OpenAI-Compatible API

All serving backends (vLLM, SGLang, DashScope) expose OpenAI-compatible APIs. This allows users to use standard clients like the `openai` Python library to interact with Qwen3-VL models, including support for image and video inputs via URL or base64 [README.md:897-980]().

Sources: [README.md:897-980](), [README.md:800-822]()

---

