<!-- source: DeepWiki mcp.deepwiki.com · repo kvcache-ai/ktransformers · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/balance-serve.md](doc/en/balance-serve.md)
- [doc/en/fp8_kernel.md](doc/en/fp8_kernel.md)
- [doc/en/install.md](doc/en/install.md)
- [doc/en/llama4.md](doc/en/llama4.md)
- [doc/zh/DeepseekR1_V3_tutorial_zh.md](doc/zh/DeepseekR1_V3_tutorial_zh.md)
- [install.sh](install.sh)
- [ktransformers.py](ktransformers.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document provides an overview of how to begin using KTransformers for either inference or fine-tuning of large language models. It covers the prerequisites, basic concepts, deployment options, and points you to detailed instructions for each use case.

For detailed installation instructions, see [Installation](#2.1). For minimal working examples, see [Quick Start Guide](#2.2). For containerized deployment, see [Docker Deployment](#2.3).

## Prerequisites

Before starting with KTransformers, ensure your system meets these minimum requirements:

| Component | Minimum Requirement | Recommended |
|-----------|-------------------|-------------|
| **CPU** | Intel Xeon (4th Gen+) or AMD EPYC with AVX2 | Intel Sapphire Rapids (AMX support) or dual-socket Xeon |
| **RAM** | 136GB for DeepSeek-V2 | 382GB+ for DeepSeek-V3/R1 |
| **GPU** | 11GB VRAM (single GPU) | 24GB VRAM (NVIDIA RTX 4090 or better) |
| **OS** | Linux (Ubuntu 22.04+) | Linux with NUMA support |
| **Python** | 3.11 | 3.11 |

**Optional but recommended:**
- **Multi-GPU setup**: For better performance with larger models [doc/zh/DeepseekR1_V3_tutorial_zh.md:29-30]().
- **Dual-socket CPU**: For NUMA-aware parallel expert computation [doc/en/install.md:108-115]().
- **Intel AMX support**: For significant acceleration on Sapphire Rapids or newer [doc/zh/DeepseekR1_V3_tutorial_zh.md:43-49]().

Sources: [doc/en/install.md:41-63](), [doc/zh/DeepseekR1_V3_tutorial_zh.md:51-58](), [doc/en/balance-serve.md:107-125]()

## Architecture Overview

KTransformers consists of two primary modules that can be used separately or together:

```mermaid
graph TB
    subgraph "KTransformers Framework"
        ktkernel["kt-kernel Module<br/>(C++ Inference Kernels)"]
        ktsft["kt-sft Module<br/>(Fine-tuning Support)"]
    end
    
    subgraph "Use Cases"
        inference["Inference Serving<br/>(CPU-GPU Heterogeneous)"]
        finetune["Fine-Tuning<br/>(LLaMA-Factory Backend)"]
    end
    
    subgraph "Entry Points"
        localchat["local_chat.py<br/>(Single-round testing)"]
        balanceserve["main.py<br/>(--backend_type balance_serve)"]
        sglang["SGLang Integration<br/>(sglang-kt)"]
        llamafactory["LLaMA-Factory<br/>(ktransformers[sft])"]
    end
    
    ktkernel --> inference
    ktsft --> finetune
    
    inference --> localchat
    inference --> balanceserve
    inference --> sglang
    
    finetune --> llamafactory
```

**Diagram: Module and Entry Point Mapping**

Sources: [setup.py:1-29](), [ktransformers.py:1-35](), [doc/en/balance-serve.md:20-30]()

## Module Selection Guide

### kt-kernel: High-Performance Inference
Use `kt-kernel` when you need to:
- Run inference on large MoE models like DeepSeek-R1, V3, or LLaMA 4 [doc/en/install.md:3-16](), [doc/en/llama4.md:1-5]().
- Deploy production serving with heterogeneous CPU-GPU computation [doc/en/balance-serve.md:13-25]().
- Leverage Intel AMX instructions for optimized MoE kernels [doc/zh/DeepseekR1_V3_tutorial_zh.md:109-114]().

**Key Entry Point**: `ktransformers.server.main` or `ktransformers.local_chat` [doc/en/install.md:155-155](), [doc/en/balance-serve.md:114-125]().

### kt-sft: Fine-Tuning Framework
Use `kt-sft` when you need to:
- Fine-tune ultra-large models with limited GPU memory via heterogeneous acceleration [setup.py:20-24]().
- Integrate with LLaMA-Factory workflows by installing the `sft` extra [setup.py:21-24]().
- Use optimized `transformers-kt` and `accelerate-kt` components [setup.py:22-23]().

Sources: [setup.py:1-29](), [ktransformers.py:27-32](), [doc/en/install.md:134-160]()

## Inference Deployment Options

KTransformers provides multiple inference serving modes, optimized for different hardware and concurrency needs:

```mermaid
graph LR
    subgraph "Deployment Modes"
        A["local_chat.py<br/>(Simple CLI)"]
        B["balance_serve<br/>(C++ Async Scheduler)"]
        C["SGLang-KT<br/>(Production Fork)"]
    end
    
    subgraph "Input Requirements"
        model["--model_path<br/>(Config Files)"]
        gguf["--gguf_path<br/>(Weights Dir)"]
        yaml["--optimize_config_path<br/>(Injection Rules)"]
    end
    
    model --> A & B & C
    gguf --> A & B & C
    yaml --> A & B & C
    
    B --> batch["--max_batch_size"]
    B --> chunk["--chunk_size"]
    B --> cache["--cache_lens"]
```

**Diagram: Inference Deployment Architecture**

### Mode Comparison

| Mode | Concurrency | Key Feature | Command Entry Point |
|------|-------------|----------|---------------------|
| `local_chat.py` | Single | Simple testing tool for GGUF/Safetensor models | `python -m ktransformers.local_chat` [doc/en/install.md:155-155]() |
| `balance_serve` | Multi (v0.2.4+) | Continuous batching, chunked prefill, C++ scheduling | `python ktransformers/server/main.py --backend_type balance_serve` [doc/en/balance-serve.md:114-125]() |
| `SGLang` | Multi | Production-grade high-throughput serving | `sglang-kt` [setup.py:25-27]() |

Sources: [doc/en/balance-serve.md:5-30](), [doc/en/install.md:134-165]()

## Getting Started Workflow

1.  **Environment Setup**: Create a Conda environment with Python 3.11 and install `libstdcxx-ng` (GLIBCXX_3.4.32+) [doc/en/install.md:48-57]().
2.  **Installation**: Clone the repository and run `bash install.sh`. For multi-concurrency support, use `USE_BALANCE_SERVE=1` [doc/en/install.md:96-125]().
3.  **Model Preparation**: Obtain model configuration files (HF `config.json`) and quantized weights (GGUF or FP8 Safetensors) [doc/en/install.md:146-150](), [doc/en/fp8_kernel.md:17-35]().
4.  **Configuration**: Select an optimization rule from `ktransformers/optimize/optimize_rules/` matching your model and hardware [doc/en/balance-serve.md:118-118]().
5.  **Execution**: Start the inference server or local chat script [doc/en/balance-serve.md:114-125]().

Sources: [doc/en/install.md:91-132](), [doc/en/balance-serve.md:62-105]()

## Hardware Configuration Considerations

### CPU Instruction Sets
KTransformers leverages different CPU features based on hardware availability:
- **AMX**: Recommended for Intel Sapphire Rapids+ (Xeon 4th Gen) for maximum prefill and decode performance [doc/zh/DeepseekR1_V3_tutorial_zh.md:43-49]().
- **AVX512**: Standard acceleration for modern server CPUs, used in standard Docker images [doc/en/balance-serve.md:45-48]().
- **AVX2**: Fallback for older CPUs; pre-compiled wheels are often provided for this variant [doc/en/install.md:89-89]().

### NUMA and Memory
For dual-socket systems, set `USE_NUMA=1` during installation to enable memory pinning and prevent performance degradation from cross-socket traffic [doc/en/install.md:108-115](). Systems with 1TB+ RAM are recommended for full-parameter MoE models like DeepSeek-V3 [doc/en/install.md:108-111]().

### FP8 Acceleration
For GPUs supporting FP8 (e.g., NVIDIA H100, 4090), KTransformers supports hybrid quantization where Attention/Shared-Experts use FP8 while MoE experts use GGML (GGUF) on the CPU [doc/en/fp8_kernel.md:1-15]().

Sources: [doc/en/install.md:108-125](), [doc/zh/DeepseekR1_V3_tutorial_zh.md:109-114](), [doc/en/fp8_kernel.md:1-10]()

## Next Steps

- **[Installation](#2.1)**: Detailed setup for Linux/WSL, system dependencies, and build flags.
- **[Quick Start Guide](#2.2)**: Minimal commands to run DeepSeek-R1, V3, and LLaMA 4.
- **[Docker Deployment](#2.3)**: Deploy using pre-built images with specialized CPU support.

Sources: [doc/en/install.md:1-160](), [doc/en/balance-serve.md:44-52](), [doc/en/llama4.md:1-127]()

---

