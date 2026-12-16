# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [doc/README.md](doc/README.md)
- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/en/DeepseekR1_V3_tutorial.md](doc/en/DeepseekR1_V3_tutorial.md)
- [doc/en/FAQ.md](doc/en/FAQ.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md](doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md)
- [doc/en/SFT/README.md](doc/en/SFT/README.md)
- [doc/en/kt-kernel/README.md](doc/en/kt-kernel/README.md)
- [doc/en/kt-kernel/kt-cli.md](doc/en/kt-kernel/kt-cli.md)

</details>



This document provides a high-level introduction to the KTransformers framework, its architecture, core modules, and capabilities. For detailed installation instructions, see **Installation**. For model-specific deployment guides, see **Model Deployment Guides**.

## What is KTransformers

KTransformers is a research framework for efficient large language model (LLM) inference and fine-tuning through CPU-GPU heterogeneous computing. The project addresses the challenge of running ultra-large mixture-of-experts (MoE) models (e.g., DeepSeek-V3 with 671B parameters) on consumer hardware by strategically offloading computation between GPU and CPU based on arithmetic intensity. [README.md:14-16](), [doc/en/DeepseekR1_V3_tutorial.md:39-59]()

The framework has evolved into **two independently usable core modules**:

- **kt-kernel**: High-performance CPU-optimized inference kernels with AMX/AVX acceleration. [README.md:55-57](), [doc/README.md:57-59]()
- **kt-sft**: Fine-tuning framework integrated with LLaMA-Factory for heterogeneous training. [README.md:89-91](), [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:5-15]()

Sources: [README.md:14-16](), [doc/README.md:14-16](), [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:1-15]()

## Core Architecture

### Dual-Module Design

```mermaid
graph TB
    subgraph "KTransformers_Framework"
        subgraph "kt-kernel_Module"
            KernelAPI["Python_API<br/>ktransformers.operators"]
            CPPExtension["C++_Extension<br/>kt_kernel_ext.so"]
            CPUKernels["CPU_Kernels<br/>AMX/AVX/Llamafile"]
            MoEWrapper["KTMoEWrapper<br/>BaseMoEWrapper"]
        end
        
        subgraph "kt-sft_Module"
            LlamaFactory["LLaMA-Factory<br/>src/train.py"]
            KTBackend["KTransformers_Backend<br/>use_kt:true"]
            LoRASupport["LoRA_Training<br/>Adapter_Management"]
        end
        
        subgraph "Serving_Layer"
            LocalChat["local_chat.py<br/>Single_conversation"]
            BalanceServe["balance_serve<br/>Multi-concurrency"]
            SGLangIntegration["SGLang_Integration<br/>sglang-kt"]
        end
    end
    
    subgraph "External_Dependencies"
        PyTorch["PyTorch/Transformers"]
        HuggingFace["HuggingFace_Models"]
        FlashInfer["FlashInfer<br/>custom_flashinfer"]
    end
    
    KernelAPI --> CPPExtension
    CPPExtension --> CPUKernels
    CPPExtension --> MoEWrapper
    
    KTBackend --> KernelAPI
    LlamaFactory --> KTBackend
    
    LocalChat --> KernelAPI
    BalanceServe --> KernelAPI
    SGLangIntegration --> KernelAPI
    
    PyTorch --> KernelAPI
    PyTorch --> LlamaFactory
    HuggingFace --> LocalChat
    FlashInfer --> BalanceServe
```

**Diagram: KTransformers Module Organization**

The framework is structured around two independent modules that share the low-level `kt_kernel_ext` extension. The `kt-kernel` module provides CPU-optimized operators for inference, while `kt-sft` leverages these operators for memory-efficient fine-tuning via `ktransformers[sft]`. [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:63-73](). The serving layer offers deployment modes including `local_chat.py`, `balance_serve` for multi-request concurrency, and SGLang for production serving via `sglang-kt`. [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:149-153]()

Sources: [README.md:14-16](), [README.md:55-86](), [README.md:89-116](), [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:147-156]()

### Heterogeneous Computing Model

```mermaid
graph LR
    subgraph "Input_Processing"
        Tokens["Input_Tokens"]
        Router["Expert_Router<br/>Top-K_Selection"]
    end
    
    subgraph "GPU_Operations"
        MLA["KDeepseekV2Attention<br/>MLA_Attention"]
        KVCache["Compressed_KV_Cache<br/>3-layer:_GPU/CPU/Disk"]
        HotExperts["Hot_Experts<br/>KExpertsMarlin<br/>generate_device:_cuda"]
        SharedExperts["Shared_Experts<br/>Always_Active"]
    end
    
    subgraph "CPU_Operations"
        ColdExperts["Cold_Experts<br/>KExpertsCPU<br/>generate_device:_cpu"]
        AMX["AMX_MOE_BASE<br/>INT4/INT8"]
        Llamafile["llamafile_Backend<br/>GGUF_Q4_K_M"]
        NUMA["NUMA_Allocation<br/>libnuma"]
    end
    
    subgraph "Configuration"
        YAML["Optimization_Rules<br/>YAML_config"]
        InjectionEngine["Module_Injection<br/>ktransformers.optimize"]
    end
    
    Tokens --> Router
    Router --> MLA
    Router --> HotExperts
    Router --> SharedExperts
    Router --> ColdExperts
    
    MLA --> KVCache
    KVCache --> MLA
    
    ColdExperts --> AMX
    ColdExperts --> Llamafile
    ColdExperts --> NUMA
    
    YAML --> InjectionEngine
    InjectionEngine --> MLA
    InjectionEngine --> ColdExperts
    InjectionEngine --> HotExperts
    
    MLA --> Output["Output_Tokens"]
    HotExperts --> Output
    SharedExperts --> Output
    ColdExperts --> Output
```

**Diagram: Heterogeneous Inference Pipeline with Code Entities**

The heterogeneous pipeline operates by routing tokens through the `Expert Router`. High arithmetic-intensity operations (`KDeepseekV2Attention`, shared experts, hot experts) execute on GPU using classes like `KExpertsMarlin`. [doc/en/DeepseekR1_V3_tutorial.md:71-72](). Low arithmetic-intensity operations (cold experts in `KExpertsCPU`) offload to CPU with quantized kernels (`AMX_MOE_BASE`, `llamafile`). [README.md:65-67](). The `ktransformers.optimize` module injects these optimized operators based on YAML rules. [README.md:48]()

Sources: [doc/en/DeepseekR1_V3_tutorial.md:39-59](), [README.md:55-86]()

## Core Modules

### kt-kernel: CPU-Optimized Inference

The `kt-kernel` module provides high-performance CPU kernels for MoE inference:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| **AMX Kernels** | Intel AMX INT4/INT8 optimized matrix operations | `AMX_MOE_BASE` in C++ extension [README.md:65]() |
| **AVX512 Kernels** | AVX512_BF16, AVX512_VNNI, AVX512_VBMI variants | Multi-variant build system [README.md:65]() |
| **Llamafile Backend** | GGUF format support with `iqk_mul_mat` | Submodule integration [README.md:49]() |
| **CPUInfer** | Thread pool with NUMA-aware allocation | `kt-kernel` core [README.md:66]() |
| **Python API** | Wrapper classes for model integration | `KTMoEWrapper` [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:93]() |

Sources: [README.md:55-86](), [doc/README.md:57-88]()

### kt-sft: Fine-Tuning Framework

The `kt-sft` module enables memory-efficient fine-tuning of ultra-large models:

| Feature | Description | Usage |
|---------|-------------|-------|
| **LLaMA-Factory Integration** | Backend for LLaMA-Factory training | `ktransformers[sft]` entry point [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:73]() |
| **LoRA Support** | Low-rank adapter training with heterogeneous offload | `use_kt: true` in YAML config [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:145]() |
| **Resource Efficiency** | DeepSeek-V3 671B on limited GPU memory | Layer-wise offloading to CPU [README.md:99-101]() |
| **DPO Training** | Direct Preference Optimization support | `DPO_tutorial.md` [README.md:27]() |

Sources: [README.md:89-116](), [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:5-15]()

## Supported Models

KTransformers supports major MoE model families with varying resource requirements:

| Model | Parameters | VRAM | DRAM | Quantization | Status |
|-------|-----------|------|------|--------------|--------|
| **DeepSeek-R1** | 671B | 14GB | 382GB | Q4_K_M / FP8 | ✅ Stable [doc/en/DeepseekR1_V3_tutorial.md:39]() |
| **DeepSeek-V3** | 671B | 14GB | 382GB | Q4_K_M / FP8 | ✅ Stable [doc/en/DeepseekR1_V3_tutorial.md:39]() |
| **DeepSeek-V2** | 236B | 11GB | - | - | ✅ Stable [README.md:47]() |
| **Kimi-K2-Thinking** | - | 14GB | - | RAWINT4 | ✅ Stable [README.md:28]() |
| **Kimi-K2.5** | - | - | - | RAWINT4/INT8 | ✅ Day-0 Support [README.md:24]() |
| **Qwen3-Next** | - | - | - | - | ✅ Stable [README.md:33]() |
| **LLaMA 4** | - | - | - | Q4_K_M | ⚠️ Experimental [README.md:40]() |
| **MiniMax-M2.5** | - | - | - | - | ✅ Day-0 Support [README.md:22]() |

Sources: [README.md:20-48](), [doc/en/DeepseekR1_V3_tutorial.md:39-59]()

## Key Features

### CPU Instruction Set Support

KTransformers includes a build system that supports multiple CPU variants for hardware compatibility:

- **AMX**: Intel Sapphire Rapids (2023+) and newer. [README.md:39]()
- **AVX512**: Variants including BF16, VNNI, and VBMI. [README.md:65]()
- **AVX2**: Support for older or non-AVX512 CPUs. [README.md:21]()

### Multi-Concurrency Serving

The `balance_serve` backend implements high-performance concurrent scheduling:

- **Continuous Batching**: Support for multiple simultaneous requests. [README.md:41]()
- **3-Layer KV Cache**: GPU-CPU-Disk hierarchy for context reuse. [README.md:37]()
- **SGLang Integration**: Production-ready serving layer. [README.md:32]()

### Weight Quantization Pipeline

KTransformers supports multiple weight formats through specialized loaders:

- **GGUF**: Support for various GGML quantization levels (Q4_K_M, IQ1_S, etc.). [README.md:43-50]()
- **FP8**: GPU-side kernels for DeepSeek-V3 and R1. [README.md:44]()
- **Native Precision**: BF16 and FP8 per-channel precision. [README.md:25]()

Sources: [README.md:20-51](), [doc/en/DeepseekR1_V3_tutorial.md:97-117]()

## Getting Started

### Basic Inference Setup

```bash
# Install kt-kernel for inference
cd kt-kernel
pip install .
```
[README.md:72-74]()

### Fine-Tuning Setup

```bash
# Install LLaMA-Factory and KT SFT
cd /path/to/LLaMA-Factory
pip install -e .
pip install -r requirements/ktransformers.txt
```
[doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:52-55]()

Sources: [README.md:70-74](), [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:17-55]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-pypi.yml](.github/workflows/release-pypi.yml)
- [install.sh](install.sh)
- [kt-kernel/CMakeLists.txt](kt-kernel/CMakeLists.txt)
- [kt-kernel/README.md](kt-kernel/README.md)
- [kt-kernel/README_zh.md](kt-kernel/README_zh.md)
- [kt-kernel/autosetup.sh](kt-kernel/autosetup.sh)
- [kt-kernel/install.sh](kt-kernel/install.sh)
- [kt-kernel/pyproject.toml](kt-kernel/pyproject.toml)
- [kt-kernel/requirements.txt](kt-kernel/requirements.txt)
- [kt-kernel/setup.py](kt-kernel/setup.py)
- [ktransformers.py](ktransformers.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



Detailed installation procedures for `kt-kernel` and `kt-sft` modules, covering PyPI distribution, source compilation, and hardware-specific configurations.

---

## Installation Methods Overview

The KTransformers framework consists of two primary modules: `kt-kernel` (the C++/Python inference engine) and `kt-sft` (the fine-tuning framework based on a fork of SGLang).

Title: Installation and Module Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        PYPI["PyPI Distribution<br/>'pip install ktransformers'"]
        SOURCE["Source Build<br/>'install.sh'"]
    end
    
    subgraph "Code Entity Space: Modules"
        PYPI --> KTK["kt-kernel<br/>CPU/GPU Kernels"]
        PYPI --> SGL["sglang-kt<br/>Serving & SFT"]
    end

    subgraph "Code Entity Space: Selection Logic"
        KTK --> RUNTIME["kt_kernel/_cpu_detect.py<br/>detect_cpu_features()<br/>load_extension()"]
        SOURCE --> BUILDTIME["kt-kernel/cmake/DetectCPU.cmake<br/>detect_cpu_features()<br/>CMakeBuild.detect_cpu_info()"]
    end

    subgraph "Target Hardware Backends"
        RUNTIME --> AMX["Intel AMX<br/>(Sapphire Rapids+)"]
        RUNTIME --> AVX512["AVX512<br/>(Skylake-X+)"]
        RUNTIME --> AVX2["AVX2<br/>(Haswell+)"]
        RUNTIME --> CUDA["NVIDIA GPU<br/>(SM 80, 86, 89, 90)"]
    end
```

**Sources:** [setup.py:1-29](), [kt-kernel/README.md:47-66](), [kt-kernel/setup.py:153-196](), [kt-kernel/CMakeLists.txt:33-36]()

---

## Method 1: Quick Install (Recommended)

### Basic Installation
The meta-package `ktransformers` installs both the kernel and the serving/SFT components.

```bash
pip install ktransformers
```

This installs `kt-kernel` and `sglang-kt` as dependencies [setup.py:15-28](). The pre-compiled `kt-kernel` wheel contains multiple CPU instruction set variants with automatic runtime selection [kt-kernel/README.md:59-63]().

### CPU Variant Hierarchy
`kt-kernel` includes 6 optimized variants that are **automatically selected at runtime** based on your CPU [kt-kernel/README.md:110-121]():

| Variant | CPU Support | Performance | Auto-Selected When |
|---------|-------------|-------------|-------------------|
| **AMX** | Intel Sapphire Rapids+ (2023+) | ⚡⚡⚡ Best | AMX instructions detected |
| **AVX512+BF16** | Ice Lake server, Zen 4+ (2021+) | ⚡⚡⚡ Excellent | AVX512 + BF16 detected |
| **AVX512+VBMI** | Ice Lake client (2019+) | ⚡⚡ Great | AVX512 + VBMI detected |
| **AVX512+VNNI** | Cascade Lake+ (2019+) | ⚡⚡ Great | AVX512 + VNNI detected |
| **AVX512 Base** | Skylake-X+ (2017+) | ⚡⚡ Good | AVX512 base detected |
| **AVX2** | Haswell+ (2013+), AMD Zen+ | ⚡ Good | Fallback for maximum compatibility |

**Sources:** [kt-kernel/README.md:110-121](), [kt-kernel/README_zh.md:86-98]()

### CUDA Support
The PyPI wheel includes GPU acceleration for NVIDIA GPUs (SM 80, 86, 89, 90) with a static CUDA runtime, meaning no CUDA toolkit installation is required [kt-kernel/README.md:62-64]().

---

## Method 2: Source Installation

For developers or users with specific hardware (e.g., AMD CPUs requiring BLIS), building from source is required.

### 1. System Dependencies
The `install.sh` script in the root directory automates dependency installation [install.sh:147-159]().

```bash
# Install system prerequisites (cmake, libhwloc-dev, pkg-config, libnuma-dev)
./install.sh deps
```

On Debian-based systems, this executes `apt update && apt install -y libhwloc-dev pkg-config` [kt-kernel/install.sh:125-130]().

### 2. Full Source Build
This initializes submodules, installs dependencies, and builds both `sglang-kt` and `kt-kernel` [install.sh:163-210]().

```bash
git clone --recursive https://github.com/kvcache-ai/ktransformers.git
cd ktransformers
./install.sh
```

### 3. Build Configuration (kt-kernel)
Compilation is controlled via environment variables passed to `setup.py` [kt-kernel/setup.py:14-41]():

| Variable | Default | Purpose |
|----------|---------|---------|
| `CPUINFER_CPU_INSTRUCT` | `NATIVE` | Instruction set (`NATIVE`, `FANCY`, `AVX512`, `AVX2`) |
| `CPUINFER_ENABLE_AMX` | `OFF` | Explicitly enable Intel AMX (`ON`/`OFF`) |
| `CPUINFER_ENABLE_BLIS` | `OFF` | Enable AMD BLIS for prefill/decode [kt-kernel/README.md:33]() |
| `CPUINFER_USE_CUDA` | `0` | Enable CUDA support (`1`/`0`) |
| `CPUINFER_PARALLEL` | `auto` | Number of parallel build jobs |

**Example: Building for Maximum Portability (AVX2)**
```bash
export CPUINFER_CPU_INSTRUCT=AVX2
export CPUINFER_ENABLE_AMX=OFF
./install.sh kt-kernel --manual
```
**Sources:** [kt-kernel/install.sh:65-70](), [kt-kernel/setup.py:14-41](), [kt-kernel/README.md:152-171]()

---

## SFT & sglang-kt Installation

`kt-sft` is provided via the `sglang-kt` package, which is a fork of SGLang optimized for KTransformers [kt-kernel/README_zh.md:116-133]().

### Integration with LLaMA-Factory
To use KTransformers as a backend for fine-tuning, install the `sft` extras:

```bash
pip install ktransformers[sft]
```

This installs `transformers-kt` and `accelerate-kt` alongside the core package [setup.py:20-24]().

---

## Verification

Verify the installation using the `kt doctor` CLI or via Python.

### Using CLI
```bash
kt doctor
```
[kt-kernel/README.md:37](), [kt-kernel/pyproject.toml:50]()

### Using Python
```python
import kt_kernel
from kt_kernel import kt_kernel_ext

# Verify detected CPU variant
print(f"CPU variant: {kt_kernel.__cpu_variant__}")

# Verify CUDA support
cpu_infer = kt_kernel_ext.CPUInfer(4)
has_cuda = hasattr(cpu_infer, 'submit_with_cuda_stream')
print(f"CUDA support: {has_cuda}")
```
**Sources:** [kt-kernel/README.md:123-138](), [.github/workflows/release-pypi.yml:132-142]()

---

## Implementation Details: Build System

The `kt-kernel` build system bridges Python and C++ using `pybind11` and `CMake`.

Title: Build System Data Flow
```mermaid
graph LR
    subgraph "Python Build Interface"
        PY_SETUP["kt-kernel/setup.py<br/>CMakeBuild.run()"]
        PY_EXT["kt-kernel/setup.py<br/>CMakeExtension"]
    end

    subgraph "CMake Configuration"
        CM_LIST["kt-kernel/CMakeLists.txt<br/>project(kt_kernel_ext)"]
        DET_CPU["kt-kernel/cmake/DetectCPU.cmake<br/>check_cxx_compiler_flag()"]
    end

    subgraph "Binary Output"
        BIND["kt-kernel/python/bindings.cpp<br/>PYBIND11_MODULE"]
        SO_FILE["_kt_kernel_ext_[variant].so"]
    end

    PY_SETUP -- "passes ENV variables" --> CM_LIST
    CM_LIST -- "detects ISA" --> DET_CPU
    DET_CPU -- "sets LLAMA_AVX*" --> CM_LIST
    CM_LIST -- "compiles" --> BIND
    BIND -- "produces" --> SO_FILE
```

### Key Build Components:
- **`setup.py`**: Handles environment variable parsing (e.g., `CPUINFER_USE_CUDA`) and drives the CMake process [kt-kernel/setup.py:64-110]().
- **`CMakeLists.txt`**: Configures compiler flags (`-O3`, `-ffast-math`) and manages `OpenMP` and `HWLOC` [kt-kernel/CMakeLists.txt:123-134]().
- **`DetectCPU.cmake`**: Performs low-level feature detection to set variables like `KTRANSFORMERS_CPU_USE_AMX` [kt-kernel/CMakeLists.txt:33-36]().
- **`autosetup.sh`**: A script for building multiple wheels across different Python and Torch versions, verifying the CUDA runtime stack and wheel contents [kt-kernel/autosetup.sh:5-118]().

**Sources:** [kt-kernel/setup.py:143-256](), [kt-kernel/CMakeLists.txt:1-56](), [kt-kernel/autosetup.sh:1-205]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/README.md](doc/README.md)
- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/en/DeepseekR1_V3_tutorial.md](doc/en/DeepseekR1_V3_tutorial.md)
- [doc/en/FAQ.md](doc/en/FAQ.md)
- [doc/en/balance-serve.md](doc/en/balance-serve.md)
- [doc/en/fp8_kernel.md](doc/en/fp8_kernel.md)
- [doc/en/install.md](doc/en/install.md)
- [doc/en/llama4.md](doc/en/llama4.md)
- [doc/zh/DeepseekR1_V3_tutorial_zh.md](doc/zh/DeepseekR1_V3_tutorial_zh.md)

</details>



This guide walks you through running your first inference with KTransformers, understanding basic YAML configuration files, and verifying that CPU variant detection is working correctly. By the end of this guide, you will have successfully run a local inference session and understand the core concepts needed to deploy KTransformers models.

**Prerequisites:** This guide assumes you have completed the installation steps in [Installation](#2.1). For Docker deployment, see [Docker Deployment](#2.3). For production serving, see [Inference Serving](#6).

---

## Overview: First Inference Workflow

The simplest way to experience KTransformers is through the `local_chat` module, which provides a command-line interface for single-round inference. This workflow involves three main components:

### Natural Language to Code Entity Mapping: Inference Workflow
```mermaid
graph TB
    subgraph "User Input Space"
        CMD["python -m ktransformers.local_chat"]
        ARGS["Command Arguments<br/>--model_path<br/>--gguf_path<br/>--optimize_config_path"]
    end
    
    subgraph "Code Entity Space (KTransformers Runtime)"
        DETECT["CPU Variant Detection<br/>ktransformers.operators.cpuinfer._cpu_detect.initialize"]
        LOAD["Model Loading<br/>ktransformers.models.modeling_xxx<br/>AutoModelForCausalLM"]
        INJECT["YAML Injection<br/>ktransformers.optimize.optimize.optimize_and_load_gguf"]
        ENGINE["Inference Engine<br/>ktransformers.server.backend.base.InferenceEngine"]
    end
    
    subgraph "Hardware Layer"
        GPU["GPU: MLA + Shared Experts<br/>KDeepseekV2Attention"]
        CPU["CPU: Routed Experts<br/>KExpertsCPU (AMX/AVX512/AVX2)"]
    end
    
    CMD --> ARGS
    ARGS --> DETECT
    DETECT --> LOAD
    LOAD --> INJECT
    INJECT --> ENGINE
    ENGINE --> GPU
    ENGINE --> CPU
```

**Sources:** [doc/en/install.md:134-165](), [README.md:155-160](), [doc/en/balance-serve.md:20-25]()

---

## Running Your First Inference

### Step 1: Download Model Weights

KTransformers requires two types of weights:
- **GPU weights** (config files from HuggingFace): Used for attention and shared experts.
- **CPU weights** (GGUF quantized files): Used for routed experts.

```bash
# Example: DeepSeek-V2-Lite (smallest supported model)
mkdir DeepSeek-V2-Lite-Chat-GGUF
cd DeepSeek-V2-Lite-Chat-GGUF

# Download quantized weights (Q4_K_M format)
wget https://huggingface.co/mradermacher/DeepSeek-V2-Lite-GGUF/resolve/main/DeepSeek-V2-Lite.Q4_K_M.gguf \
  -O DeepSeek-V2-Lite-Chat.Q4_K_M.gguf

cd ..
```

**Sources:** [doc/en/install.md:146-151](), [README.md:146-151]()

### Step 2: Run Local Chat

Execute the following command to start an interactive inference session:

```bash
python -m ktransformers.local_chat \
  --model_path deepseek-ai/DeepSeek-V2-Lite-Chat \
  --gguf_path ./DeepSeek-V2-Lite-Chat-GGUF \
  --cpu_infer 10
```

**Key Arguments:**
| Argument | Description | Default |
|----------|-------------|---------|
| `--model_path` | HuggingFace model name or local path containing `config.json` | Required |
| `--gguf_path` | Directory containing GGUF quantized weights | Required |
| `--optimize_config_path` | Path to YAML injection rules (auto-detected for supported models) | Optional |
| `--cpu_infer` | Number of CPU cores for inference (recommend `total_cores - 2`) | 10 |
| `--max_new_tokens` | Maximum tokens to generate per response | 1000 |

**Expected Output During Startup:**
```
Loading model from deepseek-ai/DeepSeek-V2-Lite-Chat
Detecting CPU variant...
CPU variant detected: amx  # or avx512, avx2, llamafile
Loading GGUF weights from ./DeepSeek-V2-Lite-Chat-GGUF
Injecting optimized operators...
Model loaded successfully. Type your message:
```

**Sources:** [doc/en/install.md:142-165](), [README.md:155-160]()

---

## Understanding YAML Configuration

YAML injection rules define how KTransformers replaces standard Transformers modules with optimized operators. The system uses a `match-replace` pattern to surgically inject custom kernels.

### Module Injection Logic
```mermaid
graph LR
    subgraph "YAML Configuration Space"
        RULES["OptimizeRuleConfig"]
    end
    
    subgraph "Rule Definition"
        MATCH["match:<br/>name: regex<br/>class: torch.nn.Module"]
        REPLACE["replace:<br/>class: ktransformers.operators.X<br/>kwargs: {...}"]
    end
    
    subgraph "Code Entity Space (Injection)"
        TRAVERSE["ktransformers.optimize.optimize.optimize_and_load_gguf"]
        PATTERN["Module Injection Logic<br/>re.match(name, rule.match.name)"]
        SWAP["setattr(parent, name, new_module)"]
    end
    
    RULES --> MATCH
    RULES --> REPLACE
    
    MATCH --> TRAVERSE
    REPLACE --> TRAVERSE
    
    TRAVERSE --> PATTERN
    PATTERN --> SWAP
```

**Sources:** [doc/zh/DeepseekR1_V3_tutorial_zh.md:139-140](), [doc/en/fp8_kernel.md:58-60]()

### Example: DeepSeek-V3-Chat YAML Rules

The following rules demonstrate how experts are offloaded to CPU while attention stays on GPU:

```yaml
# Replace Routed Experts with CPU Kernels
- match:
    name: "^model\\.layers\\..*\\.mlp\\.experts$"
  replace:
    class: ktransformers.operators.experts.KTransformersExperts
    device: "cpu"
    kwargs:
      generate_device: "cpu"
      generate_op: "KExpertsCPU"
      out_device: "cuda"
  recursive: False

# Replace Attention with Optimized MLA on GPU
- match:
    name: "^model\\.layers\\..*\\.self_attn$"
  replace:
    class: ktransformers.operators.attention.KDeepseekV2Attention
    kwargs:
      generate_device: "cuda"
      prefill_device: "cuda"
```

**Sources:** [doc/zh/DeepseekR1_V3_tutorial_zh.md:139-140](), [doc/en/fp8_kernel.md:58-60]()

---

## Verifying CPU Variant Detection

KTransformers automatically detects the optimal CPU instruction set at runtime. This detection occurs during module import and selects the highest-performance backend available.

### Detection Hierarchy
KTransformers checks for hardware features in the following order:
1. **AMX**: Intel Sapphire Rapids+ (e.g., Xeon Gold 6454S) [doc/en/DeepseekR1_V3_tutorial.md:75-79]().
2. **AVX512**: Modern Intel/AMD CPUs (e.g., Zen 4) [README.md:65-66]().
3. **AVX2**: Older x86_64 CPUs [README.md:21-22]().
4. **llamafile**: Fallback for universal compatibility [README.md:49-50]().

### Manual Verification
You can verify the detected variant using the following snippet:
```python
from ktransformers.operators.cpuinfer import _cpu_detect
_cpu_detect.initialize()
print(f"Detected variant: {_cpu_detect.cpu_variant}")
```

**Sources:** [doc/en/DeepseekR1_V3_tutorial.md:75-79](), [README.md:21-22](), [README.md:49-50]()

---

## Interactive Inference Session

Once the model loads, you can start chatting. KTransformers provides performance statistics for both prefill and decoding phases.

### Performance Comparison: DeepSeek-V3-Q4_K_M (Single Socket 32 Cores)
| Phase | KTransformers (v0.2) | llama.cpp | Speedup |
|-------|----------------------|-----------|---------|
| Prefill | 54.21 tokens/s | 10.31 tokens/s | **5.2x** |
| Decode | 8.73 tokens/s | 4.51 tokens/s | **1.9x** |

**Sources:** [doc/en/DeepseekR1_V3_tutorial.md:52-59](), [doc/zh/DeepseekR1_V3_tutorial_zh.md:41-47]()

---

## Common First-Run Issues

### 1. CUDA Out of Memory (OOM)
If you encounter OOM on a 24GB VRAM GPU when running DeepSeek-R1, ensure you are using the optimized YAML rule: `DeepSeek-V3-Chat-serve.yaml`. This rule is specifically tuned for constrained VRAM environments [doc/en/balance-serve.md:118-125]().

### 2. NUMA Configuration
For dual-socket systems (e.g., 2x Xeon), you must set `USE_NUMA=1` during installation to avoid performance degradation caused by cross-socket memory traffic [doc/en/install.md:108-115]().

### 3. R1 "No Thinking"
If DeepSeek-R1 skips the reasoning process, use the `--force_think` flag to ensure the model generates the `<thought>` tags [doc/en/balance-serve.md:137-138]().

**Sources:** [doc/en/install.md:68-71](), [doc/en/balance-serve.md:123-124](), [doc/zh/DeepseekR1_V3_tutorial_zh.md:152-153]()

---

## Next Steps

- **Multi-Concurrency**: Upgrade to the `balance_serve` backend for handling multiple simultaneous requests [doc/en/balance-serve.md:1-7]().
- **FP8 Kernels**: Use the FP8 hybrid quantization for better performance on 4090+ GPUs [doc/en/fp8_kernel.md:1-10]().
- **Fine-Tuning**: Integrate with LLaMA-Factory using the `kt-sft` module [README.md:91-102]().

**Sources:** [doc/en/balance-serve.md:134-135](), [doc/en/fp8_kernel.md:5-10](), [README.md:91-102]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/assets/DeepSeek-on-KTransformers.png](doc/assets/DeepSeek-on-KTransformers.png)
- [doc/en/Docker.md](doc/en/Docker.md)
- [doc/en/deepseek-v2-injection.md](doc/en/deepseek-v2-injection.md)
- [doc/en/multi-gpu-tutorial.md](doc/en/multi-gpu-tutorial.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/README-packaging.md](docker/README-packaging.md)
- [docker/build-docker-tar.sh](docker/build-docker-tar.sh)
- [docker/docker-utils.sh](docker/docker-utils.sh)
- [docker/push-to-dockerhub.sh](docker/push-to-dockerhub.sh)

</details>



This page explains the KTransformers Docker deployment system, including the multi-stage image architecture, pre-built DockerHub images, GPU-enabled container execution, and multi-CPU variant packaging. For local installation from source, see [Installation](#2.1). For basic usage after deployment, see [Quick Start Guide](#2.2).

## Overview

KTransformers provides official Docker images that bundle both inference and fine-tuning capabilities in a single container. The images include:

- **Dual conda environments**: `serve` (SGLang + kt-kernel) and `fine-tune` (LLaMA-Factory + ktransformers) [docker/Dockerfile:209-210]().
- **Multi-CPU variant support**: AMX, AVX512, and AVX2 backends compiled into a single image with runtime detection [docker/Dockerfile:7-8](), [docker/README-packaging.md:10]().
- **Production dependencies**: CUDA toolkit, NCCL, FlashInfer, DeepEP, and all required system libraries [docker/Dockerfile:1-141]().
- **Version tracking**: Automated extraction of SGLang, KTransformers, and LLaMA-Factory versions into a `versions.env` file [docker/Dockerfile:378-404](), [docker/docker-utils.sh:112-130]().

Sources: [docker/Dockerfile:1-408](), [docker/README-packaging.md:1-58](), [doc/en/Docker.md:1-12]()

## Docker Image Architecture

### Multi-Stage Build Structure

The Dockerfile uses a multi-stage build pattern to create a layered image with both inference and fine-tuning capabilities.

Title: Docker Build Stage Pipeline
```mermaid
graph TB
    subgraph "Stage 1: base [docker/Dockerfile:2-186]"
        BASE["FROM nvidia/cuda:12.8.1-cudnn-devel-ubuntu24.04"]
        SYSLIBS["System Libraries<br/>build-essential, cmake, NUMA,<br/>NCCL, InfiniBand, pybind11"]
        GDRCOPY["GDRCopy Installation<br/>[docker/Dockerfile:144-151]"]
        MINICONDA["Miniconda3<br/>/opt/miniconda3 [docker/Dockerfile:166-172]"]
    end
    
    subgraph "Stage 2: framework [docker/Dockerfile:187-408]"
        REPOS["Git Clone Repositories<br/>sglang, LLaMA-Factory,<br/>ktransformers"]
        
        subgraph "Environment 1: serve [docker/Dockerfile:209]"
            SERVE_ENV["conda create -n serve python=3.12"]
            SGL_KERNEL["sgl-kernel (CUDA kernels)"]
            SGLANG["SGLang (kvcache-ai fork)"]
            FLASHINFER["FlashInfer cubin download"]
            DEEPEP["DeepEP (MoE backend)"]
            KTKERNEL["kt-kernel build<br/>BUILD_ALL_CPU_VARIANTS=1"]
        end
        
        subgraph "Environment 2: fine-tune [docker/Dockerfile:210]"
            FINETUNE_ENV["conda create -n fine-tune python=3.12"]
            PYTORCH["PyTorch 2.8"]
            LLAMAFACTORY["LLaMA-Factory"]
            KTWHEEL["ktransformers wheel<br/>(pre-built with multi-CPU)"]
            FLASHATTN["flash_attn wheel"]
        end
        
        VERSIONS["Extract Versions<br/>/workspace/versions.env [docker/Dockerfile:404]"]
    end
    
    BASE --> SYSLIBS
    SYSLIBS --> GDRCOPY
    GDRCOPY --> MINICONDA
    MINICONDA --> REPOS
    
    REPOS --> SERVE_ENV
    REPOS --> FINETUNE_ENV
    
    SERVE_ENV --> SGL_KERNEL
    SGL_KERNEL --> SGLANG
    SGLANG --> FLASHINFER
    FLASHINFER --> DEEPEP
    DEEPEP --> KTKERNEL
    
    FINETUNE_ENV --> PYTORCH
    PYTORCH --> LLAMAFACTORY
    LLAMAFACTORY --> KTWHEEL
    KTWHEEL --> FLASHATTN
    
    KTKERNEL --> VERSIONS
    FLASHATTN --> VERSIONS
```

**Dual Environment Design**

The image contains two independent Python 3.12 environments:

| Environment | Purpose | Key Packages | Location |
|-------------|---------|--------------|----------|
| `serve` | Production inference | sglang, sgl-kernel, flashinfer, deepep, kt-kernel | `/opt/miniconda3/envs/serve` |
| `fine-tune` | LoRA training | llamafactory, ktransformers (wheel), flash_attn, pytorch 2.8 | `/opt/miniconda3/envs/fine-tune` |

Sources: [docker/Dockerfile:209-210](), [docker/Dockerfile:213-363](), [docker/README-packaging.md:255-267]()

### Multi-CPU Variant Compilation

The `serve` environment builds `kt-kernel` with all CPU variants enabled via the `BUILD_ALL_CPU_VARIANTS=1` argument [docker/Dockerfile:8](), [docker/Dockerfile:315]().

Title: Runtime CPU Variant Selection
```mermaid
graph LR
    subgraph "kt-kernel Build Process [docker/Dockerfile:304-318]"
        BUILD_FLAG["BUILD_ALL_CPU_VARIANTS=1"]
        INSTALL_SH["kt-kernel/install.sh build"]
        
        subgraph "Compiled Backends"
            AMX["AMX Backend<br/>Sapphire Rapids+"]
            AVX512["AVX512 Backend<br/>Skylake-X, Ice Lake"]
            AVX2["AVX2 Backend<br/>Haswell+"]
            LLAMAFILE["llamafile Backend<br/>Universal fallback"]
        end
        
        DETECT["Runtime Detection<br/>_cpu_detect.initialize()"]
        LOAD["Load Optimal Variant<br/>Based on CPU features"]
    end
    
    BUILD_FLAG --> INSTALL_SH
    INSTALL_SH --> AMX
    INSTALL_SH --> AVX512
    INSTALL_SH --> AVX2
    INSTALL_SH --> LLAMAFILE
    
    AMX --> DETECT
    AVX512 --> DETECT
    AVX2 --> DETECT
    LLAMAFILE --> DETECT
    
    DETECT --> LOAD
```

**Environment Variable Override**
Users can force a specific variant using `KT_KERNEL_CPU_VARIANT=amx|avx512|avx2` [docker/README-packaging.md:276-281]().

Sources: [docker/Dockerfile:7-8](), [docker/Dockerfile:315-318](), [docker/README-packaging.md:269-286]()

## Pre-built Images

### DockerHub Repository

Official images are published to DockerHub. 

```bash
# Example pull using simplified tag
docker pull kvcache/ktransformers:v0.5.3-cu128
```

Sources: [docker/README-packaging.md:31-38](), [doc/en/Docker.md:8-11]()

### Image Naming Convention

Images follow a standardized naming pattern for traceability [docker/docker-utils.sh:171-209]():

Title: Docker Tag Naming Convention
```mermaid
graph LR
    FULL["Full Tag Format"]
    
    subgraph "Tag Components [docker/docker-utils.sh:204-206]"
        SGLANG["sglang-v{version}"]
        KT["ktransformers-v{version}"]
        CPU["{cpu_variant}"]
        GPU["{cuda_short}"]
        FUNC["{functionality}"]
        TIME["{timestamp}"]
    end
    
    EXAMPLE["Example:<br/>sglang-v0.5.6_ktransformers-v0.5.3_<br/>x86-intel-multi_cu128_<br/>sft_llamafactory-v0.9.3_<br/>20241212143022"]
    
    SIMPLIFIED["Simplified Tag:<br/>v{kt_version}-{cuda_short}<br/>[docker/docker-utils.sh:216-224]"]
    
    FULL --> SGLANG
    SGLANG --> KT
    KT --> CPU
    CPU --> GPU
    GPU --> FUNC
    FUNC --> TIME
    TIME --> EXAMPLE
    
    FULL -.also tagged as.-> SIMPLIFIED
```

| Component | Values | Description |
|-----------|--------|-------------|
| `cpu_variant` | `x86-intel-multi` | Includes AMX, AVX512, AVX2 variants [docker/README-packaging.md:46]() |
| `cuda_short` | `cu128` | CUDA version (e.g., 12.8) [docker/docker-utils.sh:88]() |
| `functionality` | `sft_llamafactory-v{ver}` or `infer` | Included features [docker/docker-utils.sh:196-201]() |
| `timestamp` | `YYYYMMDDHHMMSS` | Build time in Beijing timezone (UTC+8) [docker/docker-utils.sh:55-64]() |

Sources: [docker/docker-utils.sh:163-224](), [docker/README-packaging.md:16-50]()

## Running Containers

### NVIDIA GPU Usage

Requires `nvidia-container-toolkit` on the host [doc/en/Docker.md:24-25]().

```bash
docker run -it --rm \
  --gpus all \
  -v /path/to/models:/models \
  kvcache/ktransformers:v0.5.3-cu128 \
  /bin/bash
```

Sources: [docker/README-packaging.md:231-251](), [doc/en/Docker.md:26-27]()

### Environment Activation

The image provides aliases for switching environments [docker/README-packaging.md:255-267]():

- `serve`: Activates the inference environment (`conda activate serve`).
- `finetune`: Activates the training environment (`conda activate fine-tune`).

```bash
# Inside container
serve
python -m ktransformers.local_chat --model_path /models/DeepSeek-V3 --cpu_infer 33
```

Sources: [docker/README-packaging.md:255-267](), [doc/en/Docker.md:28]()

## Building Custom Images

### Local Tar Export

Use `build-docker-tar.sh` to build an image and export it to a `.tar` file for offline distribution [docker/build-docker-tar.sh:3-13]().

```bash
cd docker
./build-docker-tar.sh \
  --cuda-version 12.8.1 \
  --ubuntu-mirror 1 \
  --output-dir ./builds
```

Sources: [docker/build-docker-tar.sh:1-127](), [docker/README-packaging.md:69-89]()

### Build Script Parameters

Both `build-docker-tar.sh` and `push-to-dockerhub.sh` support these key arguments:

| Option | Default | Description |
|--------|---------|-------------|
| `--cuda-version` | `12.8.1` | Target CUDA version [docker/build-docker-tar.sh:39]() |
| `--ubuntu-mirror` | `0` | Use Tsinghua mirror (1) or default (0) [docker/build-docker-tar.sh:40]() |
| `--cpu-variant` | `x86-intel-multi` | CPU architecture label [docker/build-docker-tar.sh:43]() |
| `--functionality`| `sft` | Mode: `sft` (training + inference) or `infer` [docker/build-docker-tar.sh:44]() |
| `--http-proxy` | - | Proxy for build-time network access [docker/build-docker-tar.sh:41]() |

Sources: [docker/build-docker-tar.sh:35-54](), [docker/push-to-dockerhub.sh:35-60]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/README.md](doc/README.md)
- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/en/DeepseekR1_V3_tutorial.md](doc/en/DeepseekR1_V3_tutorial.md)
- [doc/en/FAQ.md](doc/en/FAQ.md)
- [doc/en/balance-serve.md](doc/en/balance-serve.md)
- [doc/en/fp8_kernel.md](doc/en/fp8_kernel.md)
- [doc/en/install.md](doc/en/install.md)
- [doc/en/llama4.md](doc/en/llama4.md)
- [doc/zh/DeepseekR1_V3_tutorial_zh.md](doc/zh/DeepseekR1_V3_tutorial_zh.md)

</details>



## Purpose and Scope

This page provides an overview of KTransformers' fundamental architectural design, including its dual-module structure, core design principles, and how components integrate. For detailed information about specific aspects, see:

- [System Design Overview](#3.1) — Overview of the dual-module architecture (kt-kernel + kt-sft), serving layers, and integration with external frameworks.
- [CPU-GPU Heterogeneous Computing](#3.2) — Details on the heterogeneous inference architecture, expert routing, and memory distribution strategy across GPU/CPU/disk.
- [Build System and Compilation](#3.3) — CMake build system, multi-variant compilation, CPU feature detection, and environment variables.

## Dual-Module Architecture

KTransformers is structured as two independent but complementary modules:

**kt-kernel**: High-performance inference engine focused on CPU-GPU heterogeneous execution, featuring AMX/AVX optimized kernels for quantized MoE inference. [README.md:57-59]()

**kt-sft**: Fine-tuning framework that integrates with LLaMA-Factory to enable LoRA-based training of ultra-large models using the same heterogeneous computing strategy. [README.md:91-93]()

Both modules share the same operator injection system and heterogeneous computing principles, but serve distinct use cases:

| Aspect | kt-kernel | kt-sft |
|--------|-----------|--------|
| **Primary Use Case** | Production inference serving | Model fine-tuning and training |
| **Entry Point** | `ktransformers.server.main` / SGLang integration | LLaMA-Factory with `USE_KT=1` flag |
| **Key Classes** | `KTMoEWrapper`, `CPUInfer`, `balance_serve` | Custom trainer, LoRA injection |
| **Backend Integration** | SGLang, balance_serve scheduler | LLaMA-Factory training loop |
| **Weight Format** | Quantized (INT4/INT8/FP8/RAWINT4) | BF16/FP16 with heterogeneous acceleration |

### System Components Diagram
This diagram bridges the natural language concepts of the framework to the specific code entities and directories.

```mermaid
graph TB
    subgraph "KTransformers Framework"
        Core["Core Framework<br/>ktransformers/"]
        
        subgraph "kt-kernel Module"
            KTK["kt-kernel/"]
            KTKPython["Python API<br/>ktransformers.local_chat"]
            KTKC["C++ Extension<br/>csrc/"]
            CPUDetect["CPU Detection<br/>cpufeature"]
        end
        
        subgraph "kt-sft Module"
            KTSFT["kt-sft/"]
            LFactory["LLaMA-Factory Integration"]
            Trainer["USE_KT=1 Flag"]
        end
        
        subgraph "Serving Infrastructure"
            BS["balance_serve<br/>csrc/"]
            SGL["sglang integration"]
        end
    end
    
    subgraph "External Integration"
        SGLang["SGLang Serving"]
        GGUF["GGUF/Safetensor Weights"]
    end
    
    Core --> KTK
    Core --> KTSFT
    
    KTK --> KTKPython
    KTK --> KTKC
    KTK --> CPUDetect
    
    KTSFT --> LFactory
    LFactory --> Trainer
    
    KTK --> BS
    KTK --> SGL
    
    BS --> SGLang
    KTK --> GGUF
```
Sources: [README.md:14-118](), [doc/en/balance-serve.md:21-27](), [doc/en/install.md:61-63]()

## Operator Injection System

The core architectural pattern in KTransformers is **operator injection**: replacing standard PyTorch modules with optimized implementations at runtime based on YAML configuration files. This enables both inference and fine-tuning to use heterogeneous computing without modifying model source code. [doc/en/DeepseekR1_V3_tutorial.md:118-125]()

```mermaid
graph LR
    subgraph "Injection Workflow"
        HF["HuggingFace Model"]
        YAML["optimize_rules/*.yaml"]
        
        Injector["Injection Engine<br/>ktransformers.server.main"]
        
        Match["Match Rules<br/>--optimize_config_path"]
        Replace["Replace Module<br/>Custom Operators"]
    end
    
    subgraph "Optimized Entities"
        Attn["Triton MLA Kernel"]
        Experts["GGML Experts"]
        MoE["AMX-based MoE Kernel"]
    end
    
    subgraph "Execution Backends"
        GPU["GPU Kernels<br/>FlashInfer, FP8"]
        CPU["CPU Kernels<br/>AMX, AVX512, llamafile"]
    end
    
    HF --> Injector
    YAML --> Injector
    
    Injector --> Match
    Match --> Replace
    
    Replace --> Attn
    Replace --> Experts
    Replace --> MoE
    
    Attn --> GPU
    MoE --> CPU
    Experts --> CPU
```
Sources: [doc/en/DeepseekR1_V3_tutorial.md:52-60](), [doc/en/balance-serve.md:114-118](), [doc/en/fp8_kernel.md:4-9]()

## Heterogeneous Computing Strategy

The central architectural principle is **heterogeneous computing**: operators with high computational density (attention, shared experts) execute on GPU, while operators with high memory requirements (routed experts in large MoE models) execute on CPU. [README.md:78-80]()

### Resource Allocation Examples

| Component | Device Placement | Optimization Method |
|--------------|------------------|------------------|
| **MLA Attention** | GPU | Triton MLA Kernel / FlashInfer [doc/en/DeepseekR1_V3_tutorial.md:97-98]() |
| **Shared Experts** | GPU | FP8/BF16 Precision [doc/en/fp8_kernel.md:7-7]() |
| **Routed Experts** | CPU | AMX/AVX INT4/INT8 Quantization [README.md:65-67]() |

### Memory Hierarchy and Caching
KTransformers implements a 3-layer prefix cache (GPU-CPU-Disk) to optimize memory usage during long-context inference. [README.md:37-37]()

Sources: [doc/en/DeepseekR1_V3_tutorial.md:52-60](), [doc/en/fp8_kernel.md:4-10]()

## Serving and Concurrency

Starting from v0.2.4, KTransformers introduced the `balance_serve` backend, which provides a high-performance asynchronous concurrent scheduling system. [doc/en/balance-serve.md:3-7]()

- **Server**: Handles user requests and serves the OpenAI-compatible API. [doc/en/balance-serve.md:23-23]()
- **Inference Engine**: Executes model inference and supports chunked prefill. [doc/en/balance-serve.md:24-24]()
- **Scheduler**: Manages task orchestration and continuous batching in C++. [doc/en/balance-serve.md:25-25]()

Sources: [doc/en/balance-serve.md:20-27]()

## Runtime CPU Optimization

KTransformers builds multiple CPU-optimized variants, selecting the optimal backend at runtime based on hardware capabilities detected via `cpufeature`. [doc/en/install.md:61-63]()

| Variant | CPU Support | Performance Characteristics |
|---------|-------------|-------------|
| **AMX** | Intel Sapphire Rapids+ | Optimized INT8/INT4 MoE kernels [doc/en/DeepseekR1_V3_tutorial.md:54-54]() |
| **AVX512** | Modern Intel/AMD CPUs | High-performance fallback [doc/en/balance-serve.md:45-48]() |
| **AVX2** | Legacy CPUs | Minimum requirement for heterogeneous inference [README.md:21-21]() |

The build system supports environment variables like `USE_NUMA=1` to enable NUMA-aware memory management for multi-socket server configurations. [doc/en/install.md:113-115]()

Sources: [doc/en/DeepseekR1_V3_tutorial.md:52-60](), [doc/en/install.md:68-71]()

---

# Page: System Design Overview

# System Design Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-pypi.yml](.github/workflows/release-pypi.yml)
- [README.md](README.md)
- [doc/README.md](doc/README.md)
- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/en/DeepseekR1_V3_tutorial.md](doc/en/DeepseekR1_V3_tutorial.md)
- [doc/en/FAQ.md](doc/en/FAQ.md)
- [kt-kernel/CMakeLists.txt](kt-kernel/CMakeLists.txt)
- [kt-kernel/README.md](kt-kernel/README.md)
- [kt-kernel/README_zh.md](kt-kernel/README_zh.md)
- [kt-kernel/install.sh](kt-kernel/install.sh)
- [kt-kernel/setup.py](kt-kernel/setup.py)

</details>



## Purpose and Scope

This document provides a high-level overview of KTransformers' system architecture, focusing on the dual-module design (`kt-kernel` and `kt-sft`), serving layer options, and integration mechanisms with external frameworks. For detailed information about specific subsystems, refer to:

- CPU-GPU heterogeneous computing architecture: [3.2]()
- Build system and compilation: [3.3]()
- kt-kernel inference engine details: [4]()
- kt-sft fine-tuning framework details: [5]()
- Operator injection mechanics: [10.3]()

KTransformers is designed as a research framework for efficient inference and fine-tuning of large language models through heterogeneous computing. The system separates concerns into two independent but complementary modules, each with distinct build systems, dependencies, and deployment targets.

Sources: [README.md:14-16](), [doc/README.md:14-16]()

## Dual-Module Architecture

KTransformers consists of two core modules that can be installed and deployed independently:

### Module Organization

```mermaid
graph TB
    subgraph "kt-kernel Module [Inference Kernels]"
        KTKernel["kt-kernel/"]
        KTKernelPy["Python Bindings<br/>kt_kernel/__init__.py"]
        KTKernelCpp["C++ Extensions<br/>kt-kernel/csrc/"]
        KTKernelSetup["Build System<br/>kt-kernel/setup.py"]
        
        KTKernel --> KTKernelPy
        KTKernel --> KTKernelCpp
        KTKernel --> KTKernelSetup
    end
    
    subgraph "kt-sft Module [Fine-Tuning Framework]"
        KTSFT["kt-sft/"]
        KTSFTCore["ktransformers Core<br/>ktransformers/"]
        KTSFTOpt["Optimization Rules<br/>ktransformers/optimize/"]
        KTSFTOps["Operators<br/>ktransformers/operators/"]
        
        KTSFT --> KTSFTCore
        KTSFT --> KTSFTOpt
        KTSFT --> KTSFTOps
    end
    
    subgraph "External Dependencies"
        PyTorch["PyTorch/Transformers"]
        LlamaFactory["LLaMA-Factory"]
        SGLang["SGLang (sglang-kt)"]
    end
    
    KTKernelPy --> PyTorch
    KTSFTCore --> PyTorch
    KTSFTCore --> LlamaFactory
    KTKernelPy --> SGLang
```

**kt-kernel: High-Performance Inference Kernels**

The `kt-kernel` module provides CPU-optimized kernel operations for heterogeneous LLM inference. It is implemented as a standalone Python package with C++ extensions, optimized for Intel AMX, AVX512, and AVX2 instruction sets.

| Component | Path | Purpose |
|-----------|------|---------|
| Python API | `kt-kernel/kt_kernel/` | Exposes `KTMoEWrapper`, `CPUInfer` interfaces |
| C++ Kernels | `kt-kernel/csrc/` | AMX/AVX implementations, llamafile backend |
| Build System | `kt-kernel/setup.py` | Multi-variant compilation (AMX, AVX512, AVX2) [kt-kernel/setup.py:105-110]() |

Key classes:
- `KTMoEWrapper`: Base wrapper for MoE operators [kt-kernel/README.md:35-37]()
- `CPUInfer`: Thread pool for CPU inference with NUMA awareness [kt-kernel/README.md:45-48]()
- `AMXMoEWrapper`: Specialized wrapper for Intel AMX-accelerated experts [kt-kernel/setup.py:7-9]()

**kt-sft: Fine-Tuning Framework**

The `kt-sft` module provides heterogeneous training capabilities by integrating with LLaMA-Factory.

| Component | Path | Purpose |
|-----------|------|---------|
| Core Framework | `ktransformers/` | Model injection, operator wrappers |
| Optimization Rules | `ktransformers/optimize/optimize_rules/` | YAML configuration for injection |
| Operators | `ktransformers/operators/` | Custom operators (attention, experts, linear) |
| Server | `ktransformers/server/` | Serving backends (balance_serve, ktransformers) |

Sources: [README.md:14-117](), [kt-kernel/README.md:1-150](), [kt-kernel/setup.py:1-48]()

## Serving Layer Architecture

KTransformers provides three serving configurations depending on deployment requirements:

### Serving Backends

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["kt-cli<br/>kt chat/bench/quant"]
        LocalChat["local_chat.py<br/>Single concurrency"]
        ServerMain["server/main.py<br/>--backend_type"]
    end
    
    subgraph "Backend Implementations"
        KTransformersBackend["ktransformers backend<br/>Single concurrency"]
        BalanceServe["balance_serve backend<br/>Multi-concurrency"]
        SGLangIntegration["SGLang Integration<br/>sglang.launch_server --kt-method"]
    end
    
    subgraph "Core Components [Code Entities]"
        KTMoEWrapper["KTMoEWrapper<br/>CPU expert execution"]
        CPUInfer["CPUInfer<br/>WorkerPool/NUMA management"]
        SGLangKT["sglang-kt<br/>Triton MLA integration"]
    end
    
    CLI --> LocalChat
    CLI --> ServerMain
    
    LocalChat --> KTransformersBackend
    ServerMain --> KTransformersBackend
    ServerMain --> BalanceServe
    
    BalanceServe --> KTMoEWrapper
    BalanceServe --> CPUInfer
    
    SGLangIntegration --> SGLangKT
    SGLangKT --> KTMoEWrapper
```

### Backend Comparison

| Backend | Concurrency | Use Case | Entry Point |
|---------|-------------|----------|-------------|
| `ktransformers` | Single request | Development, testing | `--backend_type ktransformers` |
| `balance_serve` | Multi-request | Production serving | `--backend_type balance_serve` |
| SGLang (`sglang-kt`) | Multi-request | High-throughput production | `python -m sglang.launch_server --kt-method` |

**SGLang Integration Architecture**

KTransformers integrates with SGLang via the `sglang-kt` package [kt-kernel/README_zh.md:125-133](). This integration allows offloading "cold" experts to the CPU while keeping "hot" experts and MLA operators on the GPU.

Configuration parameters for SGLang integration [kt-kernel/README_zh.md:171-189]():
- `--kt-method`: Backend type (`AMXINT4`, `AMXINT8`, or `LLAMAFILE`).
- `--kt-weight-path`: Path to converted CPU weights.
- `--kt-cpuinfer`: Number of CPU inference threads (recommended: physical core count).
- `--kt-threadpool-count`: Number of thread pools (recommended: NUMA node count).
- `--kt-num-gpu-experts`: Number of experts retained on the GPU.

Sources: [kt-kernel/README.md:12-15](), [kt-kernel/README_zh.md:109-191](), [doc/README.md:41-44]()

## Module Injection System

KTransformers uses a YAML-based module injection system to transform standard HuggingFace models into heterogeneous-optimized versions without modifying model code.

### Injection Workflow

```mermaid
graph LR
    subgraph "Input"
        HFModel["HuggingFace Model<br/>AutoModelForCausalLM"]
        YAMLRules["YAML Rules<br/>optimize/optimize_rules/*.yaml"]
    end
    
    subgraph "Injection Process"
        Iterator["Module Iterator<br/>Traverse model tree"]
        Matcher["Rule Matcher<br/>Regex + class check"]
        Replacer["Module Replacer<br/>Instantiate custom ops"]
    end
    
    subgraph "Output"
        OptimizedModel["Optimized Model<br/>KTransformers ops injected"]
    end
    
    subgraph "Custom Operators [Code Entities]"
        KDeepseekV2Attention["KDeepseekV2Attention<br/>MLA optimization"]
        KTransformersExperts["KTransformersExperts<br/>CPU/GPU expert routing"]
        KTransformersLinear["KTransformersLinear<br/>Quantized linear"]
    end
    
    HFModel --> Iterator
    YAMLRules --> Matcher
    Iterator --> Matcher
    Matcher --> Replacer
    
    Replacer --> KDeepseekV2Attention
    Replacer --> KTransformersExperts
    Replacer --> KTransformersLinear
    
    KDeepseekV2Attention --> OptimizedModel
    KTransformersExperts --> OptimizedModel
    KTransformersLinear --> OptimizedModel
```

### YAML Rule Structure

Each injection rule in YAML files under `ktransformers/optimize/optimize_rules/` defines how to replace standard layers with optimized KTransformers operators.

**MLA Optimization**:
KTransformers replaces standard attention with optimized operators to capitalize on Multi-head Latent Attention (MLA). This involves absorbing decompression matrices into projection layers to reduce KV cache size and increase arithmetic intensity [README.md:43-45]().

Sources: [README.md:47-51](), [kt-kernel/README_zh.md:41-42]()

## Hardware Abstraction Layer

KTransformers provides a hardware abstraction layer that enables operator implementations to target different devices and backends.

### CPU Backend Runtime Selection

The `kt-kernel` module features automatic CPU detection that selects the optimal kernel variant at runtime [kt-kernel/README.md:112-122]():

- **AMX**: Best performance for Intel Sapphire Rapids+ (2023+) using AMX instructions.
- **AVX512+BF16**: Excellent performance for Ice Lake server and Zen 4+.
- **AVX512+VBMI**: Required for high-performance FP8 MoE.
- **AVX512+VNNI**: Optimized for INT8 quantization.
- **AVX2**: Universal fallback for Intel Haswell+ and AMD Zen+.

### Expert Placement Strategy

KTransformers supports heterogeneous expert placement to optimize for hardware constraints [README.md:78-80]():
- **GPU**: Stores MLA operators and "hot" experts for low latency.
- **CPU**: Stores the bulk of MoE experts in system DRAM.
- **Disk**: Used in the 3-layer prefix cache system (GPU-CPU-Disk) for KV cache reuse [README.md:37]().

Sources: [kt-kernel/README.md:112-122](), [kt-kernel/README_zh.md:87-98](), [README.md:37, 65-67]()

## Integration with External Frameworks

### LLaMA-Factory Integration

KTransformers integrates with LLaMA-Factory to enable fine-tuning of ultra-large MoE models (e.g., DeepSeek-V3/R1) on consumer hardware by offloading experts to CPU [README.md:91-102]().
- **Heterogeneous Training**: Supports CPU/GPU hybrid fine-tuning with INT8/INT4 quantization.
- **Performance**: Achieves 6-12x training speedup compared to standard ZeRO-Offload in MoE workloads.

### SGLang Integration

KTransformers is integrated into the SGLang project via the `sglang-kt` package [kt-kernel/README.md:12-15](). This integration enables:
- **Triton MLA Kernel**: High-efficiency attention for long context [doc/en/DeepseekR1_V3_tutorial.md:97-98]().
- **Mixed Chunk Execution**: Optimized prefill and decode via `--enable-mixed-chunk` [kt-kernel/README_zh.md:257]().

Sources: [README.md:89-116](), [kt-kernel/README_zh.md:116-133](), [doc/en/DeepseekR1_V3_tutorial.md:97-98]()

---

# Page: CPU-GPU Heterogeneous Computing

# CPU-GPU Heterogeneous Computing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/README.md](doc/README.md)
- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/en/DeepseekR1_V3_tutorial.md](doc/en/DeepseekR1_V3_tutorial.md)
- [doc/en/FAQ.md](doc/en/FAQ.md)
- [doc/en/balance-serve.md](doc/en/balance-serve.md)
- [doc/en/fp8_kernel.md](doc/en/fp8_kernel.md)
- [doc/en/install.md](doc/en/install.md)
- [doc/en/llama4.md](doc/en/llama4.md)
- [doc/zh/DeepseekR1_V3_tutorial_zh.md](doc/zh/DeepseekR1_V3_tutorial_zh.md)
- [kt-kernel/operators/llamafile/moe.hpp](kt-kernel/operators/llamafile/moe.hpp)
- [kt-kernel/python/experts_base.py](kt-kernel/python/experts_base.py)
- [kt-kernel/python/utils/llamafile.py](kt-kernel/python/utils/llamafile.py)
- [kt-kernel/python/utils/moe_kernel.py](kt-kernel/python/utils/moe_kernel.py)

</details>



## Purpose and Scope

This document describes the heterogeneous computing architecture that enables KTransformers to run ultra-large Mixture-of-Experts (MoE) models on consumer-grade hardware by intelligently distributing computation between CPU and GPU resources. The system leverages CPU-optimized kernels for cold experts and GPU acceleration for attention and hot experts.

**Related Documentation:**
- For overall system architecture, see [System Design Overview](3.1)
- For build configuration and CPU optimization variants, see [Build System and Compilation](3.3)
- For MoE operator implementation details, see [MoE Operator System](4.2)
- For production serving configuration, see [SGLang Integration](4.3)

---

## Heterogeneous Inference Strategy

### Why Heterogeneous Computing?

Traditional approaches to running large MoE models face a fundamental constraint: GPU memory capacity. For example, DeepSeek-V3 with 671B parameters requires 8×80GB GPUs for standard inference using the official implementation. This makes such models inaccessible to most researchers and developers.

KTransformers addresses this by recognizing a key architectural insight: not all model components have the same computational characteristics or access patterns.

**Computational Characteristics:**

| Component | Compute Intensity | Memory Access Pattern | Optimal Device |
|-----------|------------------|----------------------|----------------|
| **Multi-head Latent Attention (MLA)** | Very High | Sequential (KV cache) | GPU |
| **Hot Experts** (frequently activated) | High | Random access | GPU |
| **Cold Experts** (rarely activated) | Medium | Sparse access | CPU |
| **Shared Experts** | High | Sequential | GPU |

The Multi-head Latent Attention operations are highly computationally intensive and benefit greatly from GPU parallelism. However, in MoE architectures, experts exhibit a skewed activation pattern where a small subset accounts for the majority of activations.

Sources: [README.md:14-118](), [doc/en/DeepseekR1_V3_tutorial.md:37-61]()

### Architecture Overview

```mermaid
graph TB
    subgraph Input["Input Processing"]
        Tokens["Input Tokens<br/>(batch_size, seq_len)"]
    end
    
    subgraph GPU["GPU Domain (CUDA)"]
        Embed["model.embed_tokens"]
        MLA["KDeepseekV2Attention<br/>(absorb_for_prefill)"]
        KVCache["3-Layer KV Cache<br/>GPU/CPU/Disk"]
        HotExperts["GPU Expert Set<br/>(MLPCUDAExperts)"]
        SharedExperts["model.layers[*].mlp.shared_experts"]
        
        MLA --> KVCache
        KVCache --> MLA
    end
    
    subgraph CPU["CPU Domain (AMX/AVX512/AVX2)"]
        ColdExperts["KTransformersExperts<br/>(generate_op: KExpertsCPU)"]
        CPUInfer["CPUInfer Thread Pool<br/>(kt_kernel_ext.CPUInfer)"]
        ExpertBuffer["KExpertsCPUBuffer<br/>(INT4/INT8/GGUF weights)"]
        Backend["Backend Selection:<br/>AMX_MOE_BASE<br/>LLAMAFILE<br/>RAWINT4/FP8/BF16"]
        
        ColdExperts --> CPUInfer
        CPUInfer --> Backend
        Backend --> ExpertBuffer
    end
    
    subgraph Router["Expert Router (Top-K)"]
        TopK["Router.forward()<br/>(num_experts_per_tok=8)"]
        GPUMask["GPU Expert Mask<br/>(--kt-num-gpu-experts)"]
    end
    
    subgraph Injection["Module Injection (YAML)"]
        Rules["optimize_rules/*.yaml<br/>match patterns"]
    end
    
    Tokens --> Embed
    Embed --> MLA
    MLA --> Router
    Router --> TopK
    TopK --> GPUMask
    GPUMask -->|"Expert in GPU set"| HotExperts
    GPUMask -->|"Expert not in GPU set"| ColdExperts
    Rules -.->|"Inject operators"| MLA
    Rules -.->|"Inject operators"| ColdExperts
    HotExperts --> Output["Output Logits"]
    ColdExperts --> Output
    SharedExperts --> Output
```

**Heterogeneous Execution Flow with Code Entities (Diagram)**

Sources: [README.md:53-77](), [kt-kernel/python/experts_base.py:143-191]()

**Key Code Entities:**

| Component | Class/Module | Location |
|-----------|-------------|----------|
| CPU Expert Wrapper | `LlamafileMoEWrapper` | [kt-kernel/python/utils/llamafile.py:21]() |
| General MoE Wrapper | `GeneralMoEWrapper` | [kt-kernel/python/utils/moe_kernel.py:29]() |
| CPU Inference Pool | `CPUInfer` | [kt-kernel/python/experts_base.py:196]() |
| MoE Base Class | `BaseMoEWrapper` | [kt-kernel/python/experts_base.py:143]() |
| CPU Buffer | `KExpertsCPUBuffer` | [kt-kernel/python/experts_base.py:75]() |

Sources: [kt-kernel/python/experts_base.py:1-200](), [kt-kernel/python/utils/llamafile.py:21-45](), [kt-kernel/python/utils/moe_kernel.py:29-53]()

**Key Design Principles:**

1. **Selective Offloading**: Only cold experts are offloaded to CPU, not entire layers.
2. **Pinned Memory Buffers**: Expert outputs transferred via pinned memory buffers to avoid synchronization overhead [kt-kernel/python/experts_base.py:75-80]().
3. **NUMA-Aware Allocation**: CPU buffers and thread pools designed for multi-socket machines [doc/en/install.md:110-125]().
4. **Backend Versatility**: Support for `LLAMAFILE` (GGUF), `MOE_INT8`, and `MOE_INT4` backends [kt-kernel/python/utils/moe_kernel.py:74-84]().

---

## Expert Placement Strategy

### Hot vs Cold Experts

The expert placement problem determines which experts reside in GPU memory versus CPU memory. This decision critically impacts both performance and memory usage.

**Expert Activation Distribution:**

In typical MoE inference, expert activations follow a power-law distribution. For DeepSeek-V3, only a small fraction of experts are activated per token (e.g., 6 or 8 out of 256).

```mermaid
graph LR
    subgraph Placement["Expert Placement Decision"]
        Router["Router Logits<br/>(num_experts scores)"]
        TopK["Top-K Selection<br/>(k=8 for DeepSeek-V3)"]
        
        Router --> TopK
    end
    
    subgraph Strategy["Placement Strategies"]
        Uniform["uniform<br/>Evenly distribute GPU experts<br/>across layers"]
        Frequency["frequency<br/>Place most-activated experts<br/>on GPU (requires stats)"]
        FrontLoad["front-loading<br/>Fill GPU from first<br/>MoE layer onwards"]
        Random["random<br/>Random selection<br/>(seed=42)"]
    end
    
    subgraph Runtime["Runtime Execution"]
        GPUCheck{"Expert in<br/>GPU set?"}
        GPUExec["Execute on GPU<br/>(CUDA kernel)"]
        CPUExec["Execute on CPU<br/>(AMX/AVX512)"]
        
        GPUCheck -->|Yes| GPUExec
        GPUCheck -->|No| CPUExec
    end
    
    TopK --> GPUCheck
    Strategy -.->|"Initial placement"| GPUCheck
```

**Expert Placement Strategies (Diagram)**

Sources: [kt-kernel/python/experts_base.py:21-72]()

### GPU Expert Selection

The `num_gpu_experts` parameter controls how many experts are kept in GPU memory. The selection is often based on activation frequency.

**Configuration Parameters:**

| Parameter | Description | Example Value | Code Reference |
|-----------|-------------|---------------|----------------|
| `num_gpu_experts` | Total experts in GPU memory | `32` (for 24GB GPU) | [kt-kernel/python/experts_base.py:23]() |
| `gpu_experts_mask` | Boolean mask for GPU placement | `torch.Tensor` | [kt-kernel/python/experts_base.py:159]() |
| `activation_freq` | Frequency table for selection | `torch.Tensor` | [kt-kernel/python/experts_base.py:22]() |

**Selection Logic:**
The function `generate_gpu_experts_masks` selects the top `num_gpu_experts` experts with the highest activation frequency across all layers to be placed on the GPU [kt-kernel/python/experts_base.py:21-72]().

### Dynamic Expert Updates

KTransformers supports CPU-GPU Expert Scheduling [README.md:25](). This allows the system to monitor actual expert activation patterns during inference and redistribute GPU experts accordingly.

**Dynamic Update Process:**

```mermaid
sequenceDiagram
    participant Sched as Scheduler
    participant GPU as GPU Prefill
    participant Stats as Statistics Collector
    participant Placement as Expert Placement Manager
    participant CPU as CPU Experts
    
    Sched->>GPU: Start prefill
    
    GPU->>Stats: Collect routing statistics
    Stats->>Stats: Rank experts by frequency
    
    alt Redistribution
        Stats->>Placement: Update GPU Expert Mask via generate_gpu_experts_masks
        Note over Placement: Hot experts → GPU<br/>Cold experts → CPU
    end
    
    Placement->>GPU: Update GPU expert set
    Placement->>CPU: Update CPU expert set
```

**Dynamic Expert Update Flow (Diagram)**

Sources: [README.md:25](), [kt-kernel/python/experts_base.py:21-72]()

---

## Memory Management

The heterogeneous architecture requires careful memory management across GPU VRAM, CPU DRAM (potentially across NUMA nodes), and disk storage.

### CPU-Side Memory (NUMA)

**NUMA-Aware Weight Loading:**

On multi-socket systems, KTransformers implements NUMA-aware memory layout for thread pools to maximize memory bandwidth utilization [doc/en/install.md:110-125]().

```mermaid
graph TB
    subgraph WeightLoading["Weight Loading Process"]
        WeightFile["Weight Files<br/>(GGUF/SafeTensors)"]
        WrapperAPI["BaseMoEWrapper API"]
        LoaderBackend["Backend Selection:<br/>GeneralMoEWrapper<br/>LlamafileMoEWrapper"]
    end
    
    subgraph NUMA0["NUMA Node 0 (Socket 0)"]
        Buffer0["KExpertsCPUBuffer[0]<br/>(pinned memory)"]
        ThreadPool0["CPUInfer Pool 0"]
    end
    
    subgraph NUMA1["NUMA Node 1 (Socket 1)"]
        Buffer1["KExpertsCPUBuffer[1]<br/>(pinned memory)"]
        ThreadPool1["CPUInfer Pool 1"]
    end
    
    WeightFile --> WrapperAPI
    WrapperAPI --> LoaderBackend
    LoaderBackend -->|"NUMA node 0"| Buffer0
    LoaderBackend -->|"NUMA node 1"| Buffer1
    
    Buffer0 --> ThreadPool0
    Buffer1 --> ThreadPool1
```

**NUMA-Aware Memory Architecture with Code Entities (Diagram)**

**Key Implementation Details:**

- **Buffer Management**: `KExpertsCPUBuffer` manages pinned memory buffers for efficient GPU-CPU data transfer [kt-kernel/python/experts_base.py:75-80]().
- **Thread Affinity**: `subpool_numa_map` defines the mapping of thread subpools to NUMA nodes [kt-kernel/python/experts_base.py:185-195]().
- **Worker Configuration**: `WorkerPoolConfig` is used to initialize `CPUInfer` with specific thread counts per subpool [kt-kernel/python/experts_base.py:177-196]().

**Thread Pool Configuration:**

| Parameter | Recommended Value | Purpose |
|-----------|------------------|---------|
| `cpuinfer_threads` | Physical core count | Total number of CPU inference threads [kt-kernel/python/experts_base.py:161]() |
| `threadpool_count` | NUMA node count | Number of NUMA subpools (TP count) [kt-kernel/python/experts_base.py:162]() |

Sources: [kt-kernel/python/experts_base.py:75-135](), [kt-kernel/python/experts_base.py:159-198]()

### 3-Layer KV Cache

For extended context support, KTransformers implements a 3-layer KV cache hierarchy (GPU-CPU-Disk) [README.md:37]().

```mermaid
graph TB
    subgraph Tier1["Tier 1: GPU Memory (Fast)"]
        GPUCache["GPU KV Cache"]
    end
    
    subgraph Tier2["Tier 2: CPU Memory (Medium)"]
        CPUCache["CPU KV Cache"]
    end
    
    subgraph Tier3["Tier 3: Disk (Slow)"]
        DiskCache["Disk KV Cache"]
    end
    
    Request["New Request"] --> GPUCache
    GPUCache -->|"Evict"| CPUCache
    CPUCache -->|"Evict"| DiskCache
```

**3-Layer KV Cache Architecture (Diagram)**

Sources: [README.md:37](), [doc/en/DeepseekR1_V3_tutorial.md:21-23]()

---

## Integration with SGLang (Balance Serve)

KTransformers v0.2.4+ integrates with SGLang principles to provide production-ready serving via the `balance_serve` backend [doc/en/balance-serve.md:5-25]().

**Integration Architecture with Code Entities:**

```mermaid
graph TB
    subgraph SGLang["Server Layer"]
        Main["ktransformers.server.main"]
        OpenAI["OpenAI-compatible API"]
    end
    
    subgraph SchedulerLayer["Scheduler (C++)"]
        ContBatch["Continuous Batching"]
        ChunkPrefill["Chunked Prefill"]
        TaskOrch["Request Orchestration"]
    end
    
    subgraph EngineLayer["Inference Engine"]
        BalServe["balance_serve backend"]
        FlashInfer["custom_flashinfer"]
        KTMoE["KTMoEWrapper / BaseMoEWrapper"]
    end
    
    Main --> OpenAI
    OpenAI --> ContBatch
    ContBatch --> BalServe
    BalServe --> FlashInfer
    BalServe --> KTMoE
```

**Balance Serve Integration with Code Entities (Diagram)**

**Multi-Concurrency Features:**
- **Continuous Batching**: Organized queued requests into batches in a First-Come-First-Served (FCFS) manner [doc/en/balance-serve.md:25]().
- **Variable Batch Size CUDA Graph**: Implemented via `custom_flashinfer` to reduce memory and padding overhead [doc/en/balance-serve.md:17]().
- **Chunked Prefill**: Allows processing large prompts in manageable segments [doc/en/balance-serve.md:24]().

Sources: [doc/en/balance-serve.md:1-42](), [doc/en/DeepseekR1_V3_tutorial.md:97-98]()

---

## Performance Characteristics

### Throughput Analysis

**DeepSeek-R1-Q4KM Benchmarks:**

| Configuration | Prefill (tokens/s) | Decode (tokens/s) |
|---------------|--------------------|-------------------|
| KTransformers (32 cores) | 54.21 | 8.73 |
| KTransformers (2x32 cores) | 74.36 | 11.26 |
| KTransformers (V0.3 AMX) | 255.26 | 13.69 |
| llama.cpp (2x32 cores) | 10.31 | 4.51 |

KTransformers achieves up to **27.79× speedup** in prefill and **3.03× speedup** in decode compared to llama.cpp [doc/en/DeepseekR1_V3_tutorial.md:52-58]().

### Memory Bandwidth Utilization

The inference process for large MoE models is primarily constrained by the CPU's computational speed and memory bandwidth [doc/en/DeepseekR1_V3_tutorial.md:65](). Heterogeneous computing maximizes utilization by:
- Offloading high arithmetic intensity Multi-head Latent Attention (MLA) to GPU [doc/en/DeepseekR1_V3_tutorial.md:65]().
- Using optimized CPU kernels (AMX/AVX512) for MoE expert computation [doc/en/DeepseekR1_V3_tutorial.md:60]().

Sources: [doc/en/DeepseekR1_V3_tutorial.md:52-65](), [doc/en/balance-serve.md:18-19]()

---

# Page: Build System and Compilation

# Build System and Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-pypi.yml](.github/workflows/release-pypi.yml)
- [kt-kernel/CMakeLists.txt](kt-kernel/CMakeLists.txt)
- [kt-kernel/CMakePresets.json](kt-kernel/CMakePresets.json)
- [kt-kernel/README.md](kt-kernel/README.md)
- [kt-kernel/README_zh.md](kt-kernel/README_zh.md)
- [kt-kernel/autosetup.sh](kt-kernel/autosetup.sh)
- [kt-kernel/cmake/DetectCPU.cmake](kt-kernel/cmake/DetectCPU.cmake)
- [kt-kernel/install.sh](kt-kernel/install.sh)
- [kt-kernel/operators/amx/test/mmq-test.cpp](kt-kernel/operators/amx/test/mmq-test.cpp)
- [kt-kernel/operators/amx/test/mmq.cpp](kt-kernel/operators/amx/test/mmq.cpp)
- [kt-kernel/operators/llamafile/mla.hpp](kt-kernel/operators/llamafile/mla.hpp)
- [kt-kernel/operators/moe_kernel/la/kernel.hpp](kt-kernel/operators/moe_kernel/la/kernel.hpp)
- [kt-kernel/pyproject.toml](kt-kernel/pyproject.toml)
- [kt-kernel/python/_cpu_detect.py](kt-kernel/python/_cpu_detect.py)
- [kt-kernel/requirements.txt](kt-kernel/requirements.txt)
- [kt-kernel/scripts/check_cpu_features.py](kt-kernel/scripts/check_cpu_features.py)
- [kt-kernel/setup.py](kt-kernel/setup.py)

</details>



This document describes the build system for `kt-kernel`, covering CMake configuration, multi-variant compilation, CPU feature detection, and runtime variant selection.

## Purpose and Scope

The `kt-kernel` build system is designed to provide high-performance kernels across a wide variety of x86-64 hardware. It supports:
- **Single-variant builds**: Optimized for a specific CPU using `-march=native` (ideal for local development). [[kt-kernel/setup.py:104-109]]()
- **Multi-variant builds**: Compiles six progressive CPU variants (AMX, AVX512 variants, AVX2) into a single wheel to ensure the best performance on any target machine. [[kt-kernel/setup.py:300-372]](), [[kt-kernel/README.md:110-122]]()
- **Automatic CPU detection**: Both at build time (via CMake) and runtime (via Python). [[kt-kernel/cmake/DetectCPU.cmake:4-65]](), [[kt-kernel/python/_cpu_detect.py:26-163]]()
- **GPU backend support**: Integration for CUDA (with static runtime support), ROCm, MUSA, and Intel XPU. [[kt-kernel/CMakeLists.txt:16-19]]()
- **Environment-based configuration**: Extensive control over compilation via `CPUINFER_*` variables. [[kt-kernel/setup.py:14-40]]()

## Build System Architecture

The build system uses a Python driver (`setup.py`) that orchestrates CMake to compile C++ and CUDA kernels. 

### Architecture Diagram: Build System Components
```mermaid
graph TB
    subgraph "Build Driver Layer"
        InstallSH["install.sh<br/>(kt-kernel/install.sh)"]
        SetupPy["setup.py<br/>(kt-kernel/setup.py)"]
        AutoSetup["autosetup.sh<br/>(kt-kernel/autosetup.sh)"]
    end
    
    subgraph "Build Configuration"
        EnvVars["Environment Variables<br/>CPUINFER_*"]
        CMakeArgs["CMake Arguments<br/>-DLLAMA_*, -DKTRANSFORMERS_*"]
    end
    
    subgraph "Build Engine"
        CMakeLists["CMakeLists.txt<br/>(kt-kernel/CMakeLists.txt)"]
        DetectCPU["DetectCPU.cmake<br/>(kt-kernel/cmake/DetectCPU.cmake)"]
    end
    
    subgraph "Build Output"
        SingleVariant["kt_kernel_ext.*.so<br/>(Host-optimized)"]
        MultiVariant["_kt_kernel_ext_VARIANT.so<br/>(6 variants)"]
    end
    
    InstallSH --> EnvVars
    AutoSetup --> EnvVars
    SetupPy --> EnvVars
    EnvVars --> CMakeArgs
    CMakeArgs --> CMakeLists
    CMakeLists --> DetectCPU
    
    CMakeLists --> SingleVariant
    CMakeLists --> MultiVariant
    
    SetupPy -.->|"CPUINFER_BUILD_ALL_VARIANTS=0"| SingleVariant
    SetupPy -.->|"CPUINFER_BUILD_ALL_VARIANTS=1"| MultiVariant
```
**Sources:** [[kt-kernel/setup.py:10-47]](), [[kt-kernel/CMakeLists.txt:1-35]](), [[kt-kernel/install.sh:4-84]](), [[kt-kernel/autosetup.sh:1-15]]()

### Component Roles

| Component | File | Responsibility |
|-----------|------|----------------|
| `install.sh` | [[kt-kernel/install.sh]]() | Detects host CPU features and installs system dependencies (`libhwloc-dev`, `pkg-config`). [[kt-kernel/install.sh:89-147]]() |
| `setup.py` | [[kt-kernel/setup.py]]() | Python build driver using `setuptools.command.build_ext`. Implements the multi-variant build loop. [[kt-kernel/setup.py:143-151]]() |
| `CMakeLists.txt` | [[kt-kernel/CMakeLists.txt]]() | Core build logic, compiler flags (`-O3`, `-ffast-math`), and backend selection. [[kt-kernel/CMakeLists.txt:129-134]]() |
| `DetectCPU.cmake` | [[kt-kernel/cmake/DetectCPU.cmake]]() | Auto-detects CPU features from `/proc/cpuinfo` during CMake configuration. [[kt-kernel/cmake/DetectCPU.cmake:17-60]]() |
| `_cpu_detect.py` | [[kt-kernel/python/_cpu_detect.py]]() | Performs runtime detection to load the optimal `.so` variant on the user's machine. [[kt-kernel/python/_cpu_detect.py:26-41]]() |

## Build Modes

### Single-Variant Build (Default)
Builds one optimized `.so` file for the host CPU. By default, it uses `NATIVE` mode which maps to `-DLLAMA_NATIVE=ON` (enabling `-march=native`). [[kt-kernel/setup.py:109]](), [[kt-kernel/CMakeLists.txt:5]]()

### Multi-Variant Build (Distribution)
Triggered by `CPUINFER_BUILD_ALL_VARIANTS=1`. It compiles six distinct variants to ensure compatibility across different CPU generations. [[kt-kernel/setup.py:300-372]]()

| Variant | Instruction Requirements | Performance |
|---------|-------------------------|-------------|
| `amx` | AMX (Tile/Int8/BF16) + AVX512 | ⚡⚡⚡ Best |
| `avx512_bf16` | AVX512 + BF16 | ⚡⚡⚡ Excellent |
| `avx512_vbmi` | AVX512 + VBMI | ⚡⚡ Great |
| `avx512_vnni` | AVX512 + VNNI | ⚡⚡ Great |
| `avx512_base` | AVX512 Foundation + BW | ⚡⚡ Good |
| `avx2` | AVX2 (Fallback) | ⚡ Good |

**Sources:** [[kt-kernel/setup.py:300-372]](), [[kt-kernel/README.md:110-122]]()

## CPU Feature Detection

### Build-Time Detection (CMake)
The `detect_cpu_features` function in `DetectCPU.cmake` parses `/proc/cpuinfo` to set CMake cache variables. This is skipped if flags are already provided via environment variables (e.g., from `install.sh` or `setup.py`). [[kt-kernel/cmake/DetectCPU.cmake:12-26]](), [[kt-kernel/cmake/DetectCPU.cmake:75-87]]()

### Runtime Detection (Python)
When `kt_kernel` is imported, it uses a progressive variant hierarchy to load the best binary available in the package.

### Diagram: Runtime Variant Selection
```mermaid
graph TD
    A["import kt_kernel"] --> B["_cpu_detect.detect_cpu_features()"]
    B --> C{"KT_KERNEL_CPU_VARIANT<br/>env set?"}
    C -- "Yes" --> D["Use override variant"]
    C -- "No" --> E["Scan /proc/cpuinfo<br/>or use cpufeature pkg"]
    E --> F["Match against hierarchy:<br/>1. AMX<br/>2. AVX512_BF16<br/>3. AVX512_VBMI<br/>4. AVX512_VNNI<br/>5. AVX512_BASE<br/>6. AVX2"]
    F --> G["load_extension(variant)"]
    G --> H{"File exists?"}
    H -- "No" --> I["Try Fallback Chain"]
    I --> G
    H -- "Yes" --> J["Import extension module"]
```
**Sources:** [[kt-kernel/python/_cpu_detect.py:26-163]](), [[kt-kernel/python/_cpu_detect.py:165-264]]()

## Environment Variables

### Compilation Knobs
- `CPUINFER_CPU_INSTRUCT`: Target instruction set (NATIVE, FANCY, AVX512, AVX2). [[kt-kernel/setup.py:18]]()
- `CPUINFER_BUILD_TYPE`: Build optimization level (Debug, Release, etc.). [[kt-kernel/setup.py:113]]()
- `CPUINFER_PARALLEL`: Number of parallel build jobs. [[kt-kernel/setup.py:116-124]]()
- `USE_CONDA_TOOLCHAIN`: If `ON`, prioritizes compilers and libraries in the active conda environment. [[kt-kernel/CMakeLists.txt:4-49]]()

### Feature Toggles
- `CPUINFER_ENABLE_AMX`: Maps to `-DKTRANSFORMERS_CPU_USE_AMX`. [[kt-kernel/setup.py:19]]()
- `CPUINFER_ENABLE_AVX512_VBMI`: Required for FP8 MoE kernels. [[kt-kernel/setup.py:26]]()
- `CPUINFER_USE_CUDA`: Enables NVIDIA GPU acceleration. [[kt-kernel/setup.py:38]]()
- `CPUINFER_CUDA_STATIC_RUNTIME`: Statically links the CUDA runtime for portable wheels. [[.github/workflows/release-pypi.yml:113]]()

**Sources:** [[kt-kernel/setup.py:14-33]](), [[kt-kernel/CMakeLists.txt:4-28]]()

## Build Process Flow

The build process is typically initiated via `install.sh` or `pip install`. For CI/CD, `autosetup.sh` is used to build wheels against multiple Python and PyTorch versions. [[kt-kernel/autosetup.sh:5-10]]()

### Sequence Diagram: Build Pipeline
```mermaid
sequenceDiagram
    participant U as User
    participant I as install.sh
    participant S as setup.py
    participant C as CMake
    
    U->>I: bash install.sh all
    I->>I: install_dependencies() (apt/dnf)
    I->>I: detect_cpu_features()
    I->>S: pip install .
    S->>C: cmake -S . -B build
    C->>C: DetectCPU.cmake (Auto-detect)
    C->>C: FindOpenMP, FindCUDA
    C->>S: Makefile/Ninja generated
    S->>C: cmake --build build
    C->>S: .so binary produced
    S->>U: kt-kernel installed
```
**Sources:** [[kt-kernel/install.sh:197-240]](), [[kt-kernel/setup.py:143-151]](), [[kt-kernel/CMakeLists.txt:132-134]]()

---

# Page: kt-kernel: Inference Engine

# kt-kernel: Inference Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-pypi.yml](.github/workflows/release-pypi.yml)
- [kt-kernel/CMakeLists.txt](kt-kernel/CMakeLists.txt)
- [kt-kernel/README.md](kt-kernel/README.md)
- [kt-kernel/README_zh.md](kt-kernel/README_zh.md)
- [kt-kernel/ext_bindings.cpp](kt-kernel/ext_bindings.cpp)
- [kt-kernel/install.sh](kt-kernel/install.sh)
- [kt-kernel/python/experts.py](kt-kernel/python/experts.py)
- [kt-kernel/python/utils/amx.py](kt-kernel/python/utils/amx.py)
- [kt-kernel/python/utils/loader.py](kt-kernel/python/utils/loader.py)
- [kt-kernel/setup.py](kt-kernel/setup.py)

</details>



## Purpose and Scope

`kt-kernel` is the high-performance CPU inference engine for KTransformers, providing optimized MoE (Mixture-of-Experts) operator implementations for heterogeneous CPU-GPU inference. It delivers hardware-accelerated matrix operations using Intel AMX, AVX512, AVX2, and vendor-specific libraries (BLIS for AMD, KML for ARM).

This page provides an overview of kt-kernel's architecture, backend system, and integration points. For detailed information:
- Runtime architecture and dynamic loading: see [Architecture and Design](#4.1)
- MoE operator internals and C++ interfaces: see [MoE Operator System](#4.2)
- Production serving integration: see [SGLang Integration](#4.3)
- Python wrapper APIs: see [Python API Reference](#4.4)
- Command-line tools: see [CLI Tools (kt-cli)](#4.5)

For training-related functionality, see [kt-sft: Fine-Tuning Framework](#5).

**Sources:** [kt-kernel/README.md:1-47]()

---

## System Architecture

kt-kernel employs a three-layer architecture with runtime CPU detection, dynamic backend selection, and hardware-optimized operator implementations.

### Architecture Layers

```mermaid
graph TB
    subgraph "Python_Interface[Python Interface Layer]"
        KTMoE["KTMoEWrapper<br/>kt-kernel/python/experts.py"]
        BaseMoE["BaseMoEWrapper<br/>kt-kernel/python/experts_base.py"]
        Factory["KTMoEWrapper.__new__()<br/>(backend selection)"]
    end
    
    subgraph "Runtime_Detection[Runtime CPU Detection]"
        CPUDetect["_initialize_cpu()<br/>kt-kernel/python/_cpu_detect.py"]
        Loader["load_extension()<br/>kt-kernel/python/_cpu_detect.py"]
        EnvOverride["KT_KERNEL_CPU_VARIANT<br/>(environment override)"]
        Initialize["initialize()<br/>_cpu_detect.py"]
    end
    
    subgraph "Cpp_Variants[C++ Extension Variants (.so files)]"
        AMX_SO["_kt_kernel_ext_amx.cpython-*.so<br/>(Sapphire Rapids+)"]
        BF16_SO["_kt_kernel_ext_avx512_bf16.cpython-*.so<br/>(Ice Lake server, Zen4+)"]
        VBMI_SO["_kt_kernel_ext_avx512_vbmi.cpython-*.so<br/>(Ice Lake client)"]
        VNNI_SO["_kt_kernel_ext_avx512_vnni.cpython-*.so<br/>(Cascade Lake+)"]
        BASE_SO["_kt_kernel_ext_avx512_base.cpython-*.so<br/>(Skylake-X+)"]
        AVX2_SO["_kt_kernel_ext_avx2.cpython-*.so<br/>(Haswell+ 2013)"]
    end
    
    subgraph "Backend_Impls[C++ Backend Template Instantiations]"
        AMX_K2["AMX_K2_MOE_TP<br/>operators/amx/k2-moe.hpp"]
        AMX_AWQ["AMX_AWQ_MOE_TP<br/>operators/amx/awq-moe.hpp"]
        AMX_FP8["AMX_FP8_MOE_TP<br/>operators/amx/fp8-moe.hpp"]
        AMX_INT8["AMX_INT8_MOE_TP<br/>(via AMXInt8_MOE)"]
        LLAMA["LLAMA_MOE_TP<br/>operators/llamafile/moe.hpp"]
        AVX2_BF16["AVX2BF16_MOE<br/>operators/avx2/bf16-moe.hpp"]
    end
    
    KTMoE --> Factory
    BaseMoE --> Factory
    Factory --> Initialize
    Initialize --> CPUDetect
    CPUDetect --> Loader
    EnvOverride -.-> CPUDetect
    
    Loader --> AMX_SO
    Loader -.-> BF16_SO
    Loader -.-> VBMI_SO
    Loader -.-> VNNI_SO
    Loader -.-> BASE_SO
    Loader -.-> AVX2_SO
    
    AMX_SO --> AMX_K2
    AMX_SO --> AMX_AWQ
    AMX_SO --> AMX_FP8
    AMX_SO --> AMX_INT8
    BF16_SO --> AMX_FP8
    AVX2_SO --> LLAMA
    AVX2_SO --> AVX2_BF16
```

**Progressive Variant Fallback Chain:**
The runtime loader attempts variants in order: `amx` → `avx512_bf16` → `avx512_vbmi` → `avx512_vnni` → `avx512_base` → `avx2`. If a variant's `.so` file is missing, it automatically falls back to the next lower variant.

**Sources:** [kt-kernel/python/_cpu_detect.py:26-164](), [kt-kernel/setup.py:258-431](), [kt-kernel/README.md:112-122]()

---

## Core Components

### Python API Layer

The Python layer provides the main entry points for expert execution and memory management:

**`KTMoEWrapper`** (`kt-kernel/python/experts.py`) - Factory-based interface:
- **Constructor**: `KTMoEWrapper(layer_idx, num_experts, num_experts_per_tok, hidden_size, moe_intermediate_size, gpu_experts_mask, cpuinfer_threads, threadpool_count, weight_path, chunked_prefill_size, method, ...)` [kt-kernel/python/experts.py:118-180]()
- **Backend Selection**: Automatically selects between `AMXMoEWrapper`, `NativeMoEWrapper`, `LlamafileMoEWrapper`, or `GeneralMoEWrapper` based on the `method` parameter [kt-kernel/python/experts.py:186-218]().
- **SFT Support**: Includes specific logic for Supervised Fine-Tuning modes and LoRA ranks [kt-kernel/python/experts.py:221-255]().

**`BaseMoEWrapper`** (`kt-kernel/python/experts_base.py`) - Abstract base class:
- **Core Interface**: Defines the contract for weight loading (`load_weights`) and expert execution.
- **Asynchronous API**: Supports `submit_forward()` and `sync_forward()` to enable CPU-GPU pipelining.
- **Buffer Management**: Integrates with `KExpertsCPUBuffer` to manage pinned memory for efficient data transfer.

**Sources:** [kt-kernel/python/experts.py:68-255](), [kt-kernel/python/experts_base.py:25-300]()

---

### Runtime CPU Detection

The package automatically detects hardware capabilities to load the most optimized kernel variant at runtime.

```mermaid
graph LR
    subgraph "Detection Flow"
        Start["import kt_kernel"] --> CheckEnv["Check KT_KERNEL_CPU_VARIANT"]
        CheckEnv -->|set| UseEnv["Use override variant"]
        CheckEnv -->|not set| ReadCPU["Read /proc/cpuinfo"]
        ReadCPU --> ParseFlags["Parse CPU flags"]
        ParseFlags --> MatchVariant["Match requirements<br/>(priority order)"]
        
        MatchVariant --> CheckAMX["AMX?<br/>(amx_tile+amx_int8+amx_bf16<br/>+full AVX512)"]
        CheckAMX -->|yes| RetAMX["variant='amx'"]
        CheckAMX -->|no| CheckBF16["AVX512+BF16?<br/>(f+bw+vnni+vbmi+bf16)"]
        CheckBF16 -->|yes| RetBF16["variant='avx512_bf16'"]
        CheckBF16 -->|no| CheckVBMI["AVX512+VBMI?<br/>(f+bw+vnni+vbmi)"]
        CheckVBMI -->|yes| RetVBMI["variant='avx512_vbmi'"]
        CheckVBMI -->|no| CheckVNNI["AVX512+VNNI?<br/>(f+bw+vnni)"]
        CheckVNNI -->|yes| RetVNNI["variant='avx512_vnni'"]
        CheckVNNI -->|no| CheckBase["AVX512 Base?<br/>(f+bw)"]
        CheckBase -->|yes| RetBase["variant='avx512_base'"]
        CheckBase -->|no| RetAVX2["variant='avx2'"]
        
        UseEnv --> LoadExt["load_extension(variant)"]
        RetAMX --> LoadExt
        RetBF16 --> LoadExt
        RetVBMI --> LoadExt
        RetVNNI --> LoadExt
        RetBase --> LoadExt
        RetAVX2 --> LoadExt
        
        LoadExt --> FindSO["Find .so file<br/>(glob pattern)"]
        FindSO --> Import["importlib.util.spec_from_file_location()"]
        Import --> Return["Return kt_kernel_ext module"]
    end
```

**Detection Algorithm:** [kt-kernel/python/_cpu_detect.py:26-106]()
The `detect_cpu_features()` function parses `/proc/cpuinfo` flags on Linux to identify support for AMX, AVX512 variants (VNNI, BF16, VBMI), and AVX2.

**Loader Implementation:** [kt-kernel/python/_cpu_detect.py:165-264]()
The `load_extension(variant)` function handles the dynamic loading of the C++ shared objects and implements a progressive fallback chain if the optimal variant is unavailable.

**Sources:** [kt-kernel/python/_cpu_detect.py:1-295](), [kt-kernel/python/__init__.py:38-49]()

---

### C++ Extension Build System

The build system produces multiple optimized binaries in a single compilation pass to support the runtime detection system.

**Build Script Implementation:**
The `setup.py` build system implements two modes via `CMakeBuild.build_extension()` [kt-kernel/setup.py:244-256]:
1. **Multi-variant mode** (`CPUINFER_BUILD_ALL_VARIANTS=1`): Builds all 6 configurations (AMX, AVX512 variants, AVX2) [kt-kernel/setup.py:251-256]().
2. **Single-variant mode**: Builds only the NATIVE or specified target variant [kt-kernel/setup.py:254-256]().

**CMake Integration:**
- **AMX detection**: Auto-enables if `amx_tile`, `amx_int8`, `amx_bf16` are detected [kt-kernel/setup.py:182-185]().
- **Architecture flags**: Configured via `ARCH_FLAGS` in [kt-kernel/CMakeLists.txt:154-180]().

**Sources:** [kt-kernel/setup.py:10-48](), [kt-kernel/CMakeLists.txt:1-180](), [kt-kernel/install.sh:149-196]()

---

## Backend Implementations

kt-kernel supports multiple MoE backends implemented as C++ template specializations.

| Backend | Method String | Implementation Class | Hardware | Weight Format |
|---------|--------------|----------------------|----------|---------------|
| **AMX KGroup** | `"RAWINT4"` | `AMXInt4_KGroup_MOE` | Sapphire Rapids+ | RAWINT4 (KGroup) |
| **AMX INT4** | `"AMXINT4"` | `AMXInt4_MOE` | Sapphire Rapids+ | INT4 Quantized |
| **AMX INT8** | `"AMXINT8"` | `AMXInt8_MOE` | Sapphire Rapids+ | INT8 Quantized |
| **AMX FP8** | `"FP8"` | `AMXFP8_MOE` | Ice Lake+ / Zen 4+ | FP8 SafeTensor |
| **AMX BF16** | `"BF16"` | `AMXBF16_MOE` | Ice Lake+ / Zen 4+ | BF16 SafeTensor |
| **llamafile** | `"LLAMAFILE"` | `MOE` (llamafile) | AVX2+ | GGUF (Q4_K, etc.) |
| **General MoE** | `"MOE_INT8"` | `Int8_KERNEL_MOE` | Universal | INT8 |

**Backend Selection**: Selection is handled in `KTMoEWrapper` [kt-kernel/python/experts.py:186-218]() and exposed via pybind11 in `kt-kernel/ext_bindings.cpp`.

**Sources:** [kt-kernel/python/experts.py:34-65](), [kt-kernel/python/utils/amx.py:18-42](), [kt-kernel/ext_bindings.cpp:44-63]()

---

## Weight Loading Pipeline

The engine supports various weight formats and loading mechanisms:

- **SafeTensorLoader**: Primary loader for AMX-quantized weights (INT4/INT8) and native formats (FP8/BF16) [kt-kernel/python/utils/loader.py:102-170]().
- **GGUFLoader**: Specialized loader for llamafile-based GGUF weights [kt-kernel/python/utils/loader.py:16-52]().
- **Online Quantization**: Supported for `GeneralMoEWrapper` via `load_weights_from_tensors()` which quantizes FP16/BF16 tensors to INT4/INT8 at runtime.

**NUMA Sharding**: Weights can be sharded across NUMA nodes for multi-socket systems to maximize memory bandwidth [kt-kernel/python/utils/loader.py:175-189]().

**Sources:** [kt-kernel/python/utils/loader.py:1-200](), [kt-kernel/python/utils/amx.py:145-146]()

---

## SGLang Integration

kt-kernel integrates with SGLang to provide high-performance CPU expert execution for production serving.

**Key Parameters**:
- `--kt-method`: Selects the backend (e.g., `AMXINT8`, `LLAMAFILE`) [kt-kernel/README.md:183]().
- `--kt-cpuinfer`: Sets the number of CPU inference threads [kt-kernel/README.md:185]().
- `--kt-threadpool-count`: Sets the number of NUMA thread pools [kt-kernel/README.md:186]().
- `--kt-num-gpu-experts`: Configures the number of experts to remain on GPU [kt-kernel/README.md:187]().
- `--kt-max-deferred-experts-per-token`: Configures pipelining depth [kt-kernel/README.md:188]().

**Sources:** [kt-kernel/README.md:109-191]()

---

## CI/CD and Distribution

### PyPI Release Pipeline

The project uses GitHub Actions to build and distribute multi-variant wheels.

**Workflow Highlights**:
- **Multi-Variant Build**: Builds for Python 3.11 and 3.12 with all CPU variants included in a single wheel [kt-kernel/.github/workflows/release-pypi.yml:109-122]().
- **Static CUDA**: Statically links the CUDA runtime so users do not need the CUDA toolkit installed [kt-kernel/.github/workflows/release-pypi.yml:113, 151-159]().
- **Verification**: Automates verification of CPU variants and CUDA support before publishing [kt-kernel/.github/workflows/release-pypi.yml:124-150]().

**Sources:** [.github/workflows/release-pypi.yml:76-221]()

---

# Page: Architecture and Design

# Architecture and Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/kt-kernel/experts-sched-Tutorial.md](doc/en/kt-kernel/experts-sched-Tutorial.md)
- [kt-kernel/cpu_backend/cpuinfer.h](kt-kernel/cpu_backend/cpuinfer.h)
- [kt-kernel/cpu_backend/task_queue.cpp](kt-kernel/cpu_backend/task_queue.cpp)
- [kt-kernel/cpu_backend/task_queue.h](kt-kernel/cpu_backend/task_queue.h)
- [kt-kernel/ext_bindings.cpp](kt-kernel/ext_bindings.cpp)
- [kt-kernel/python/__init__.py](kt-kernel/python/__init__.py)
- [kt-kernel/python/cli/__init__.py](kt-kernel/python/cli/__init__.py)
- [kt-kernel/python/experts.py](kt-kernel/python/experts.py)
- [kt-kernel/python/utils/amx.py](kt-kernel/python/utils/amx.py)
- [kt-kernel/python/utils/loader.py](kt-kernel/python/utils/loader.py)
- [version.py](version.py)

</details>



## Purpose and Scope

This page documents the core architecture of the `kt-kernel` module, focusing on its multi-variant build system, runtime CPU detection, and the Python-C++ interface that orchestrates high-performance inference.

`kt-kernel` is the high-performance engine of KTransformers, designed to provide optimal CPU performance across diverse x86-64 and ARM hardware by distributing multiple optimized kernel variants in a single package and automatically selecting the best variant at runtime.

---

## Multi-Variant Build System

`kt-kernel` uses a **single wheel, multiple binaries** approach. It includes several progressively optimized CPU variants that are selected automatically at runtime based on the host's instruction set support.

### Build Architecture

```mermaid
graph TB
    subgraph "Build Time (setup.py)"
        BuildEntry["setup.py::build_multi_variants()"]
        
        subgraph "Variant Builds"
            AMX["AMX Variant<br/>-mamx-tile -mamx-int8<br/>-mavx512f -mavx512_bf16"]
            AVX512BF16["AVX512_BF16 Variant<br/>-mavx512f -mavx512_bf16<br/>-mavx512_vnni -mavx512_vbmi"]
            AVX2["AVX2 Variant<br/>-mavx2 -mfma"]
        end
        
        CMake["CMakeLists.txt<br/>Compiler Flags"]
    end
    
    BuildEntry --> AMX
    BuildEntry --> AVX512BF16
    BuildEntry --> AVX2
    
    AMX --> CMake
    AVX512BF16 --> CMake
    AVX2 --> CMake
    
    subgraph "Output Artifacts"
        SO1["_kt_kernel_ext_amx.so"]
        SO2["_kt_kernel_ext_avx512_bf16.so"]
        SO3["_kt_kernel_ext_avx2.so"]
    end
    
    AMX --> SO1
    AVX512BF16 --> SO2
    AVX2 --> SO3
```

**Variant Build Process**
The build system produces specialized binaries for different instruction sets. For example, the AMX variant includes specific support for INT4 and INT8 operations using Intel Advanced Matrix Extensions [kt-kernel/python/utils/amx.py:18-23]().

| Variant | Instruction Set Requirements | Key Supported Kernels |
|---------|-----------------------------|-----------------------|
| **amx** | AMX_TILE, AMX_INT8, AMX_BF16 | `AMXInt4_MOE`, `AMXInt8_MOE`, `AMXFP8_MOE` |
| **avx512** | AVX512F, AVX512_VNNI, etc. | `AVXVNNI256GPTQInt4_MOE`, `AVXVNNI256RawInt4_MOE` |
| **avx2** | AVX2, FMA | `AVX2BF16_MOE`, `AVX2FP8_MOE`, `AVX2RawInt4_MOE` |

Sources: [kt-kernel/python/utils/amx.py:18-42](), [kt-kernel/python/__init__.py:8-9]()

---

## Runtime CPU Detection and Loading

At import time, `kt-kernel` automatically detects CPU features and loads the optimal kernel variant. This process is managed by `_cpu_detect.py` and exposed through the package initialization.

### Detection Flow

```mermaid
flowchart TD
    Start["import kt_kernel"]
    
    EnvCheck{"KT_KERNEL_CPU_VARIANT<br/>environment set?"}
    Override["Use override variant"]
    
    ReadCPU["Read /proc/cpuinfo"]
    ParseFlags["Parse CPU flags"]
    
    CheckAMX{"Has AMX flags?<br/>amx_tile, amx_int8"}
    CheckAVXVNNI{"Has AVX_VNNI?<br/>avx_vnni"}
    CheckAVX2{"Has AVX2?<br/>avx2"}
    
    LoadAMX["variant = 'amx'"]
    LoadVNNI["variant = 'avxvnni'"]
    LoadAVX2["variant = 'avx2'"]
    
    DynLoad["_initialize_cpu()<br/>Loads _kt_kernel_ext_{variant}"]
    SetGlobal["sys.modules['kt_kernel_ext'] = module<br/>__cpu_variant__ = variant"]
    
    Start --> EnvCheck
    EnvCheck -->|Yes| Override
    EnvCheck -->|No| ReadCPU
    
    ReadCPU --> ParseFlags
    ParseFlags --> CheckAMX
    
    CheckAMX -->|Yes| LoadAMX
    CheckAMX -->|No| CheckAVXVNNI
    CheckAVXVNNI -->|Yes| LoadVNNI
    CheckAVXVNNI -->|No| CheckAVX2
    CheckAVX2 -->|Yes| LoadAVX2
    
    Override --> DynLoad
    LoadAMX --> DynLoad
    LoadVNNI --> DynLoad
    LoadAVX2 --> DynLoad
    
    DynLoad --> SetGlobal
```

**Implementation Details**
- **Flag Detection**: The system reads `/proc/cpuinfo` to identify flags like `avx_vnni` or `amx_tile` [kt-kernel/python/utils/amx.py:47-59]().
- **Dynamic Injection**: The selected C++ extension is injected into `sys.modules` as `kt_kernel_ext` [kt-kernel/python/__init__.py:41-47](). This allows other Python modules to use `import kt_kernel_ext` regardless of which physical binary was loaded.
- **Environment Overrides**: Users can manually select a variant using `KT_KERNEL_CPU_VARIANT` [kt-kernel/python/__init__.py:31-32](). Specific backends can also be forced, such as `KT_GPTQ_INT4_BACKEND` or `KT_RAWINT4_BACKEND` [kt-kernel/python/utils/amx.py:75-104]().

Sources: [kt-kernel/python/__init__.py:31-50](), [kt-kernel/python/utils/amx.py:47-136]()

---

## Python-C++ Interface

The interface between Python and the C++ kernels is built using `pybind11`. It centers around the `CPUInfer` class and a task-based execution model.

### Execution Architecture

```mermaid
graph LR
    subgraph "Python (kt-kernel)"
        Wrapper["KTMoEWrapper"]
        Loader["SafeTensorLoader"]
    end

    subgraph "C++ Extension (kt_kernel_ext)"
        CPUInfer["class CPUInfer"]
        TaskQueue["class TaskQueue"]
        WorkerPool["class WorkerPool"]
        TP_MOE["template TP_MOE&lt;T&gt;"]
    end

    Wrapper -->|"submit(params)"| CPUInfer
    CPUInfer -->|"enqueue(task)"| TaskQueue
    TaskQueue -->|"workerThread"| TP_MOE
    TP_MOE -->|"parallel execution"| WorkerPool
```

### Key Components

1.  **CPUInfer**: The main C++ orchestrator. It manages a `WorkerPool` for parallel execution and a `TaskQueue` for serializing requests from Python [kt-kernel/cpu_backend/cpuinfer.h:34-39]().
2.  **TaskQueue**: A thread-safe queue that uses a `std::thread` worker to execute tasks asynchronously [kt-kernel/cpu_backend/task_queue.cpp:19-23](). It provides a `sync()` method to wait for task completion [kt-kernel/cpu_backend/task_queue.cpp:53-59]().
3.  **WorkerPool**: Manages a pool of threads, often NUMA-aware, to perform the actual heavy lifting of matrix multiplications and MoE routing [kt-kernel/cpu_backend/cpuinfer.h:44-46]().
4.  **MOEBindings**: A C++ template class that exposes MoE operations to Python. It includes methods for `warm_up`, `load_weights`, and inference execution [kt-kernel/ext_bindings.cpp:172-205]().

**Data Flow Example: Weight Loading**
1. Python's `SafeTensorLoader` reads weights from disk [kt-kernel/python/utils/loader.py:102-113]().
2. `KTMoEWrapper` calls the C++ `load_weights` via `CPUInfer::submit` [kt-kernel/ext_bindings.cpp:190-201]().
3. The `TaskQueue` executes the loading task, which populates the C++ `TP_MOE` structures with weight pointers [kt-kernel/ext_bindings.cpp:196-199]().

Sources: [kt-kernel/cpu_backend/cpuinfer.h:34-51](), [kt-kernel/cpu_backend/task_queue.cpp:19-59](), [kt-kernel/ext_bindings.cpp:172-205](), [kt-kernel/python/utils/loader.py:102-113]()

---

## Backend Selection Strategy

`KTMoEWrapper` acts as a factory that selects the specific implementation based on the requested `method` and `mode` [kt-kernel/python/experts.py:68-74]().

### Support Matrix

| Mode | Method | Backend Class | Features |
| :--- | :--- | :--- | :--- |
| **Inference** | `AMXINT4` | `AMXMoEWrapper` | AMX-optimized INT4 quantization [kt-kernel/python/utils/amx.py:139-143]() |
| **Inference** | `LLAMAFILE` | `LlamafileMoEWrapper` | GGUF format support via llamafile [kt-kernel/python/experts.py:29]() |
| **Inference** | `BF16` | `NativeMoEWrapper` | Native BF16 precision [kt-kernel/python/utils/amx.py:28]() |
| **SFT** | `AMXBF16_SFT` | `AMXSFTMoEWrapper` | Fine-tuning with LoRA adapters [kt-kernel/python/experts.py:139]() |

**Dynamic Expert Placement**
The system supports heterogeneous placement where some experts reside on GPU and others on CPU. This is controlled via the `gpu_experts_mask` [kt-kernel/python/experts.py:155-158](). Strategies like `uniform` or `frequency` determine this mask at runtime to optimize throughput [doc/en/kt-kernel/experts-sched-Tutorial.md:96-105]().

Sources: [kt-kernel/python/experts.py:34-65](), [kt-kernel/python/utils/amx.py:139-162](), [doc/en/kt-kernel/experts-sched-Tutorial.md:96-105]()

---

# Page: MoE Operator System

# MoE Operator System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kt-kernel/ext_bindings.cpp](kt-kernel/ext_bindings.cpp)
- [kt-kernel/operators/common.hpp](kt-kernel/operators/common.hpp)
- [kt-kernel/operators/llamafile/moe.hpp](kt-kernel/operators/llamafile/moe.hpp)
- [kt-kernel/operators/moe_kernel/moe.hpp](kt-kernel/operators/moe_kernel/moe.hpp)
- [kt-kernel/python/experts.py](kt-kernel/python/experts.py)
- [kt-kernel/python/experts_base.py](kt-kernel/python/experts_base.py)
- [kt-kernel/python/utils/amx.py](kt-kernel/python/utils/amx.py)
- [kt-kernel/python/utils/llamafile.py](kt-kernel/python/utils/llamafile.py)
- [kt-kernel/python/utils/loader.py](kt-kernel/python/utils/loader.py)
- [kt-kernel/python/utils/moe_kernel.py](kt-kernel/python/utils/moe_kernel.py)
- [kt-kernel/scripts/convert_cpu_weights.py](kt-kernel/scripts/convert_cpu_weights.py)

</details>



## Purpose and Scope

This document describes the MoE (Mixture of Experts) operator system in `kt-kernel`, which provides CPU-optimized MoE inference with multiple quantization backends. The system implements a factory pattern for backend selection, abstract base classes for shared functionality, and specialized implementations for different quantization methods including AMX INT4/INT8, RAWINT4, FP8, BF16, and GGUF.

For Python API usage examples, see [Python API Reference](#4.4). For integration with SGLang serving, see [SGLang Integration](#4.3). For CPU acceleration details, see [Intel AMX Optimization](#7.1) and [AMX Kernel Implementation](#7.2).

## Architecture Overview

The MoE operator system uses a three-layer architecture: a Python factory interface (`KTMoEWrapper`), Python backend implementations inheriting from `BaseMoEWrapper`, and C++ kernel implementations connected via `pybind11` in `ext_bindings.cpp`.

### System Layers

```mermaid
graph TD
    subgraph "Python Layer (kt-kernel/python/)"
        Factory["KTMoEWrapper<br/>(Factory)"]
        Base["BaseMoEWrapper<br/>(Abstract Base)"]
        AMX["AMXMoEWrapper"]
        Native["NativeMoEWrapper"]
        Llamafile["LlamafileMoEWrapper"]
        General["GeneralMoEWrapper"]
    end
    
    subgraph "Weight Loading Layer (kt-kernel/python/utils/loader.py)"
        SafeTensor["SafeTensorLoader"]
        CompressedSafe["CompressedSafeTensorLoader"]
        FP8Safe["FP8SafeTensorLoader"]
        BF16Safe["BF16SafeTensorLoader"]
        GGUFLoader["GGUFLoader"]
    end
    
    subgraph "C++ Kernel Layer (kt-kernel/)"
        Bindings["ext_bindings.cpp<br/>pybind11"]
        CPUInfer["CPUInfer<br/>Thread Pool"]
        AMXKernel["AMXInt4_MOE<br/>AMXInt8_MOE"]
        LlamaKernel["LLAMA_MOE_TP"]
        AVX2Kernel["AVX2BF16_MOE<br/>AVX2RawInt4_MOE"]
    end
    
    Factory -->|"method='AMXINT4/8'"| AMX
    Factory -->|"method='RAWINT4/FP8/BF16'"| Native
    Factory -->|"method='LLAMAFILE'"| Llamafile
    Factory -->|"method='MOE_INT4/8'"| General
    
    AMX --> Base
    Native --> Base
    Llamafile --> Base
    General --> Base
    
    AMX --> SafeTensor
    Native --> CompressedSafe
    Native --> FP8Safe
    Native --> BF16Safe
    Llamafile --> GGUFLoader
    
    AMX --> Bindings
    Native --> Bindings
    Llamafile --> Bindings
    
    Bindings --> CPUInfer
    Bindings --> AMXKernel
    Bindings --> LlamaKernel
    Bindings --> AVX2Kernel
```

Sources: [kt-kernel/python/experts.py:68-116](), [kt-kernel/python/experts_base.py:145-215](), [kt-kernel/python/utils/amx.py:139-163](), [kt-kernel/ext_bindings.cpp:172-227]()

### Backend Selection Logic

The `KTMoEWrapper` factory selects backends based on the `method` parameter and hardware capabilities detected at runtime.

| Method | Backend Class | Quantization | ISA Requirements |
|--------|--------------|--------------|------------------|
| `AMXINT4` | `AMXMoEWrapper` | INT4 block-wise | AMX-INT8 (Sapphire Rapids+) [kt-kernel/python/utils/amx.py:141-143]() |
| `AMXINT8` | `AMXMoEWrapper` | INT8 block-wise | AMX-INT8 [kt-kernel/python/utils/amx.py:141-143]() |
| `RAWINT4` | `NativeMoEWrapper` | INT4 KGroup | AMX or AVX-VNNI or AVX2 [kt-kernel/python/utils/amx.py:103-136]() |
| `FP8` | `NativeMoEWrapper` | FP8 block-wise | AMX-FP16 or AVX2 [kt-kernel/python/utils/amx.py:21-25]() |
| `BF16` | `NativeMoEWrapper` | None (BF16) | AMX-BF16 or AVX2 [kt-kernel/python/utils/amx.py:22-24]() |
| `LLAMAFILE` | `LlamafileMoEWrapper` | GGUF (Various) | AVX2+ [kt-kernel/python/utils/llamafile.py:67-71]() |
| `MOE_INT4/8` | `GeneralMoEWrapper` | INT4/8 | Generic CPU [kt-kernel/python/utils/moe_kernel.py:75-84]() |

Sources: [kt-kernel/python/experts.py:34-47](), [kt-kernel/python/utils/amx.py:18-42]()

## BaseMoEWrapper Interface

`BaseMoEWrapper` provides common functionality for all backend implementations, including thread pool management and buffer coordination.

### Class Hierarchy and State

```mermaid
graph TD
    Base["BaseMoEWrapper<br/>(kt-kernel/python/experts_base.py)"]
    
    subgraph "Shared State"
        CPUInferSingleton["_cpu_infer_instance<br/>(kt_kernel_ext.CPUInfer)"]
        MOEInstance["moe<br/>(C++ MOE object)"]
        ExpertsMask["gpu_experts_mask<br/>(torch.uint8)"]
    end
    
    subgraph "Abstract Interface"
        LoadWeights["load_weights()"]
        LoadTensors["load_weights_from_tensors()"]
    end
    
    Base --> CPUInferSingleton
    Base --> MOEInstance
    Base --> ExpertsMask
    Base --> LoadWeights
    Base --> LoadTensors
```

Sources: [kt-kernel/python/experts_base.py:145-215]()

### CPUInfer Singleton Management

All MoE layers share a single `CPUInfer` instance to manage the thread pool efficiently across the model. The instance is configured with NUMA-aware subpools based on the `threadpool_count`.

```python
# From kt-kernel/python/experts_base.py:158-198
@classmethod
def _get_cpu_infer(cls, cpuinfer_threads, threadpool_count, numa_nodes=None):
    if cls._cpu_infer_instance is None:
        worker_config = kt_kernel_ext.WorkerPoolConfig()
        # ... configuration logic ...
        cls._cpu_infer_instance = kt_kernel_ext.CPUInfer(worker_config)
    return cls._cpu_infer_instance
```

Sources: [kt-kernel/python/experts_base.py:158-198]()

## Backend Implementations

### AMXMoEWrapper

Implements AMX-accelerated INT4/INT8 quantization. It relies on the `SafeTensorLoader` to handle weights that are typically sharded by NUMA node for optimal CPU performance.

**Weight Loading**: It supports loading from pre-quantized Safetensors or online quantization from high-precision tensors.
- `load_weights()`: Loads `.safetensors` using `SafeTensorLoader` [kt-kernel/python/utils/amx.py:255-300]().
- `load_weights_from_tensors()`: Performs online quantization and stores results in the C++ backend [kt-kernel/python/utils/amx.py:213-253]().

Sources: [kt-kernel/python/utils/amx.py:139-320]()

### LlamafileMoEWrapper

Integrates the llamafile backend to support GGUF formats. It enforces specific alignment requirements for Tensor Parallelism (TP).

**TP Alignment**: Llamafile requires that the intermediate size be divisible by `QK_K` (256) to ensure blocks are not split across threads/NUMA nodes.

```python
# From kt-kernel/python/utils/llamafile.py:82-89
QK_K = 256
if moe_intermediate_size % QK_K != 0:
    raise ValueError(
        f"intermediate_size ({moe_intermediate_size}) must be divisible by QK_K ({QK_K}) "
        f"for Llamafile backend"
    )
```

Sources: [kt-kernel/python/utils/llamafile.py:21-138]()

## Weight Loading Mechanisms

### Loader Hierarchy

KTransformers provides several specialized loaders in `kt-kernel/python/utils/loader.py`:

- **SafeTensorLoader**: Standard loader for AMX-quantized weights [kt-kernel/python/utils/loader.py:102]().
- **CompressedSafeTensorLoader**: Handles `RAWINT4` formats [kt-kernel/python/utils/loader.py:241]().
- **GGUFLoader**: Reads GGUF files for llamafile kernels [kt-kernel/python/utils/loader.py:636]().
- **BF16SafeTensorLoader**: Supports unquantized BF16 experts, including packed formats used in Qwen models [kt-kernel/python/utils/loader.py:459]().

### Online Quantization and Conversion

The script `kt-kernel/scripts/convert_cpu_weights.py` provides tools for offline conversion, while the MoE wrappers support online quantization via `load_weights_from_tensors`.

**Conversion Features**:
- Dequantization of AWQ/GPTQ formats [kt-kernel/scripts/convert_cpu_weights.py:48-55]().
- Re-packing into KTransformers-native formats [kt-kernel/scripts/convert_cpu_weights.py:122-141]().
- NUMA-aware weight distribution [kt-kernel/scripts/convert_cpu_weights.py:27-28]().

Sources: [kt-kernel/scripts/convert_cpu_weights.py:1-120](), [kt-kernel/python/utils/loader.py:1-50]()

## C++ Backend Implementations

The C++ layer provides the high-performance execution engine.

### ext_bindings.cpp

This file defines the Python interface for all MoE variants. It uses `MOEBindings` to expose C++ classes to Python.

```cpp
// From kt-kernel/ext_bindings.cpp:172-189
template <class T>
class MOEBindings {
 public:
  class WarmUpBindings { ... };
  class LoadWeightsBindings { ... };
  // ...
};
```

Sources: [kt-kernel/ext_bindings.cpp:172-200]()

### MOE_KERNEL_TP

A generic kernel implementation used by `GeneralMoEWrapper`. It supports saving and loading quantized weights in a custom `.kt` format.

**Weight Persistence**:
- `write_weights()`: Serializes quantized experts to disk [kt-kernel/operators/moe_kernel/moe.hpp:63-85]().
- `read_weights()`: Deserializes experts for inference [kt-kernel/operators/moe_kernel/moe.hpp:87-112]().

Sources: [kt-kernel/operators/moe_kernel/moe.hpp:21-112]()

### LLAMA_MOE_TP

The Llamafile-specific C++ implementation. It manages internal buffers for FP32 intermediate states and quantized inputs required by the `ggml` kernels.

```cpp
// From kt-kernel/operators/llamafile/moe.hpp:34-55
class LLAMA_MOE_TP {
  uint8_t* m_local_gate_proj_;
  float* s_input_fp32_;
  uint8_t* s_gate_input_;
  // ...
};
```

Sources: [kt-kernel/operators/llamafile/moe.hpp:34-122]()

---

# Page: SGLang Integration

# SGLang Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-pypi.yml](.github/workflows/release-pypi.yml)
- [doc/en/Kimi-K2.5.md](doc/en/Kimi-K2.5.md)
- [doc/en/MiniMax-M2.5.md](doc/en/MiniMax-M2.5.md)
- [doc/en/Qwen3.5.md](doc/en/Qwen3.5.md)
- [doc/en/SFT_Installation_Guide_KimiK2.5.md](doc/en/SFT_Installation_Guide_KimiK2.5.md)
- [doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md](doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md)
- [doc/en/kt-kernel/experts-sched-Tutorial.md](doc/en/kt-kernel/experts-sched-Tutorial.md)
- [kt-kernel/CMakeLists.txt](kt-kernel/CMakeLists.txt)
- [kt-kernel/README.md](kt-kernel/README.md)
- [kt-kernel/README_zh.md](kt-kernel/README_zh.md)
- [kt-kernel/install.sh](kt-kernel/install.sh)
- [kt-kernel/python/__init__.py](kt-kernel/python/__init__.py)
- [kt-kernel/python/cli/__init__.py](kt-kernel/python/cli/__init__.py)
- [kt-kernel/setup.py](kt-kernel/setup.py)
- [version.py](version.py)

</details>



This page describes how `kt-kernel` integrates with SGLang for production inference serving. The integration enables CPU-GPU heterogeneous MoE inference: the GPU executes attention and "hot" experts, while the CPU executes "cold" experts using optimized AMX/AVX kernels.

## Overview

SGLang is an inference serving framework that `kt-kernel` extends with heterogeneous MoE capabilities. The integration operates through SGLang's `--kt-*` command-line parameters that instantiate `KTMoEWrapper` instances for MoE layers. This allows deployment of extremely large models, such as DeepSeek-V3 (671B), Kimi-K2.5, or Qwen3-Next-80B, on hardware with limited VRAM by offloading experts to system RAM.

**Key Integration Points:**
- **Entry**: `sglang.launch_server` CLI with `--kt-method`, `--kt-weight-path`, and `--kt-cpuinfer` parameters [kt-kernel/README.md:180-189]().
- **Wrapper**: `KTMoEWrapper` class [kt-kernel/python/__init__.py:53]() instantiated per MoE layer to coordinate hybrid execution.
- **Backends**: AMX (INT4/INT8), LLAMAFILE (GGUF), RAWINT4 (native INT4), and FP8/BF16 native backends [kt-kernel/README.md:41-45]().
- **Execution**: `CPUInfer` C++ class [kt-kernel/README.md:132-133]() manages worker pools and NUMA-aware expert computation.

Sources: `kt-kernel/README.md:12-18`, `kt-kernel/README.md:110-113`, `doc/en/Kimi-K2.5.md:1-4`

## Integration Architecture

The following diagram illustrates the flow from SGLang CLI parameters to the underlying C++ execution engine.

**SGLang-KTransformers Integration Flow**

```mermaid
graph TB
    subgraph SGLang["SGLang Server Process"]
        LaunchCLI["python -m sglang.launch_server"]
        ModelRunner["ModelRunner (SGLang)"]
        AttentionLayer["Attention layers (GPU)"]
        MoELayer["MoE layers (Hybrid)"]
    end
    
    subgraph KTKernel["kt-kernel Integration"]
        KTMoEWrapper["KTMoEWrapper (per layer)"]
        MethodParam["kt_method"]
        WeightPath["kt_weight_path"]
    end
    
    subgraph BackendImpl["Backend Implementations"]
        AMX["AMX_MOE_BASE / AMX_INT8_MOE"]
        LLAMA["LlamafileBackend"]
        RAWINT["RAWINT4Backend"]
        FP8BF16["AVX512 Native Precision"]
    end
    
    subgraph CPUExec["CPU Execution Engine"]
        CPUInferEntity["CPUInfer (kt_kernel_ext)"]
        ThreadPools["WorkerPool[threadpool_count]"]
        NumaBind["NUMA-Aware Execution"]
    end
    
    subgraph Weights["Weight Storage"]
        CPUPath["--kt-weight-path"]
        GPUPath["--model (HF/SafeTensors)"]
    end
    
    LaunchCLI -->|"--kt-method AMXINT8 --kt-cpuinfer 64"| ModelRunner
    ModelRunner --> AttentionLayer
    ModelRunner --> MoELayer
    
    MoELayer --> KTMoEWrapper
    KTMoEWrapper --> MethodParam
    KTMoEWrapper --> WeightPath
    
    MethodParam -->|"'AMXINT4'/'AMXINT8'"| AMX
    MethodParam -->|"'LLAMAFILE'"| LLAMA
    MethodParam -->|"'RAWINT4'/'FP8'"| RAWINT
    MethodParam -->|"'BF16'"| FP8BF16
    
    AMX --> CPUInferEntity
    LLAMA --> CPUInferEntity
    RAWINT --> CPUInferEntity
    FP8BF16 --> CPUInferEntity
    
    CPUInferEntity --> ThreadPools
    ThreadPools --> NumaBind
    
    WeightPath --> CPUPath
    CPUPath --> AMX
    CPUPath --> LLAMA
    CPUPath --> RAWINT
    CPUPath --> FP8BF16
    
    GPUPath --> AttentionLayer
```

**Code Entity Mapping:**

| SGLang CLI Parameter | Internal kt-kernel Variable | Entity Definition |
|----------------------|-----------------------------|-------------------|
| `--kt-method` | `method` | `KTMoEWrapper` constructor [kt-kernel/python/__init__.py:12-25]() |
| `--kt-weight-path` | `weight_path` | `KTMoEWrapper` constructor [kt-kernel/python/__init__.py:12-25]() |
| `--kt-cpuinfer` | `cpuinfer_threads` | `kt_kernel_ext.CPUInfer` [kt-kernel/README.md:132-133]() |
| `--kt-threadpool-count`| `threadpool_count` | `KTMoEWrapper` constructor [kt-kernel/python/__init__.py:21]() |

Sources: `kt-kernel/README.md:110-113`, `kt-kernel/README.md:125-138`, `doc/en/Kimi-K2.5.md:75-96`

## Installation

To use the integration, you must install the `kvcache-ai` fork of SGLang (distributed as `sglang-kt`) alongside `kt-kernel`.

```bash
# Install the specialized SGLang fork
pip install sglang-kt

# Install KTransformers kernels
pip install kt-kernel
```

> **Note**: If you have the official `sglang` package installed, you must uninstall it first: `pip uninstall sglang -y` [kt-kernel/README_zh.md:133]().

Sources: `kt-kernel/README.md:49-54`, `doc/en/Kimi-K2.5.md:37-43`, `kt-kernel/README_zh.md:121-125`

## Weight Preparation

Serving with SGLang and `kt-kernel` typically requires specific weight formats for the CPU side, depending on the chosen backend.

### CPU Weights: AMX Backend (`AMXINT4`/`AMXINT8`)
Requires converting Hugging Face weights (BF16/FP16/FP8) into AMX-optimized layouts using `convert_cpu_weights.py` [kt-kernel/README_zh.md:146-151]().
```bash
python scripts/convert_cpu_weights.py \
  --input-path /path/to/model \
  --output /path/to/cpu-weights \
  --quant-method int8
```

### CPU Weights: Native Backends (`RAWINT4`, `FP8`, `BF16`)
These backends often use the same weights for both CPU and GPU. For example, Kimi-K2.5 uses `RAWINT4` weights for both [doc/en/Kimi-K2.5.md:61-63]().

### CPU Weights: LLAMAFILE Backend (`LLAMAFILE`)
Uses standard **GGUF** format weights. No conversion script is needed if GGUF files are downloaded directly from repositories like Hugging Face or ModelScope [kt-kernel/README_zh.md:160-165]().

Sources: `kt-kernel/README.md:31-33`, `doc/en/Kimi-K2.5.md:61-63`, `kt-kernel/README_zh.md:146-165`

## Server Configuration

Launch the SGLang server using the `sglang.launch_server` module with `--kt-*` flags.

### Core KT-Kernel Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `--kt-method` | String | Backend type: `AMXINT4`, `AMXINT8`, `RAWINT4`, `FP8`, `BF16`, `LLAMAFILE` [kt-kernel/README_zh.md:172](). |
| `--kt-weight-path` | Path | Directory containing CPU-optimized weights or GGUF file [kt-kernel/README_zh.md:173](). |
| `--kt-cpuinfer` | Int | Number of physical CPU cores to use for inference [kt-kernel/README_zh.md:174](). |
| `--kt-threadpool-count`| Int | Number of thread pools (typically set to NUMA node count) [kt-kernel/README_zh.md:175](). |
| `--kt-num-gpu-experts` | Int | Number of experts to keep on the GPU [kt-kernel/README_zh.md:176](). |
| `--kt-max-deferred-experts-per-token` | Int | Pipeline depth for CPU-GPU overlap [kt-kernel/README_zh.md:177](). |
| `--kt-gpu-prefill-token-threshold` | Int | Threshold to switch to layerwise prefill or expert redistribution [doc/en/kt-kernel/experts-sched-Tutorial.md:138](). |
| `--kt-expert-placement-strategy` | String | Strategy for placing experts: `uniform`, `frequency`, `front-loading`, `random` [doc/en/kt-kernel/experts-sched-Tutorial.md:100-105](). |

Sources: `doc/en/Kimi-K2.5.md:75-96`, `kt-kernel/README_zh.md:171-189`, `doc/en/kt-kernel/experts-sched-Tutorial.md:131-140`

## Tuning Guidelines

### Backend Selection
- **`AMXINT8`/`AMXINT4`**: Best for Intel Sapphire Rapids+ using quantized weights [kt-kernel/README.md:116]().
- **`RAWINT4`**: Optimized for Kimi-K2 models using native INT4 weights [doc/en/Kimi-K2.5.md:84]().
- **`AVX512 Native Precision`**: Supported for `FP8`, `BF16` and `RAWINT4` formats on AVX512 CPUs [kt-kernel/README.md:30]().
- **`LLAMAFILE`**: Universal fallback for any CPU supporting AVX2 [kt-kernel/README.md:121]().

### Threading and NUMA
- **`--kt-cpuinfer`**: Recommended to be set to the number of **physical cores** [kt-kernel/README_zh.md:174]().
- **`--kt-threadpool-count`**: Should match the number of **NUMA nodes** (sockets) on the system [kt-kernel/README_zh.md:175]().

### Expert Scheduling
- **`frequency` Strategy**: Places the most frequently activated experts on GPU. Requires activation statistics (`--init-expert-location`) [doc/en/kt-kernel/experts-sched-Tutorial.md:103]().
- **Dynamic Update**: Use `--kt-enable-dynamic-expert-update` to allow the system to redistribute experts during inference based on real-time activation patterns [doc/en/kt-kernel/experts-sched-Tutorial.md:125]().

## Deployment Examples

### Kimi-K2.5 (RAWINT4)
```bash
python -m sglang.launch_server \
  --model /path/to/kimi-k2.5 \
  --kt-weight-path /path/to/kimi-k2.5 \
  --kt-cpuinfer 96 \
  --kt-threadpool-count 2 \
  --kt-num-gpu-experts 30 \
  --kt-method RAWINT4 \
  --kt-gpu-prefill-token-threshold 400 \
  --tensor-parallel-size 4 \
  --enable-mixed-chunk
```
Sources: `doc/en/Kimi-K2.5.md:76-96`

### MiniMax-M2.5 (FP8)
```bash
python -m sglang.launch_server \
  --model /path/to/minimax-m2.5 \
  --kt-weight-path /path/to/minimax-m2.5 \
  --kt-cpuinfer 96 \
  --kt-method FP8 \
  --kt-num-gpu-experts 30 \
  --tensor-parallel-size 4 \
  --enable-mixed-chunk
```
Sources: `doc/en/MiniMax-M2.5.md:73-94`

## Parameter Flow and Data Path

The diagram below shows how requests flow through the integrated system.

**SGLang Request Execution Path**

```mermaid
sequenceDiagram
    participant User
    participant SGLServer as SGLang Server
    participant Model as ModelRunner
    participant KTWrapper as KTMoEWrapper
    participant CPUInf as CPUInfer (C++ Extension)

    User->>SGLServer: POST /v1/chat/completions
    SGLServer->>Model: Forward(tokens)
    Model->>Model: Attention (GPU)
    Model->>KTWrapper: Forward(hidden_states)
    
    KTWrapper->>KTWrapper: Expert Mask Selection (GPU vs CPU)
    KTWrapper->>Model: Execute GPU Experts
    KTWrapper->>CPUInf: submit_with_cuda_stream(CPU Experts)
    
    Note over CPUInf: WorkerPool executes kernels<br/>(AMX/AVX512/BF16)
    
    CPUInf-->>KTWrapper: Expert Outputs
    KTWrapper-->>Model: Combined MoE Output
    Model-->>SGLServer: Logits
    SGLServer-->>User: Response
```

Sources: `kt-kernel/python/__init__.py:12-25`, `kt-kernel/README.md:132-135`, `doc/en/Kimi-K2.5.md:109-118`

---

# Page: Python API Reference

# Python API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/kt-kernel/Native-Precision-Tutorial.md](doc/en/kt-kernel/Native-Precision-Tutorial.md)
- [kt-kernel/cpu_backend/worker_pool.cpp](kt-kernel/cpu_backend/worker_pool.cpp)
- [kt-kernel/cpu_backend/worker_pool.h](kt-kernel/cpu_backend/worker_pool.h)
- [kt-kernel/ext_bindings.cpp](kt-kernel/ext_bindings.cpp)
- [kt-kernel/operators/llamafile/moe.hpp](kt-kernel/operators/llamafile/moe.hpp)
- [kt-kernel/python/cli/commands/chat.py](kt-kernel/python/cli/commands/chat.py)
- [kt-kernel/python/experts.py](kt-kernel/python/experts.py)
- [kt-kernel/python/experts_base.py](kt-kernel/python/experts_base.py)
- [kt-kernel/python/utils/amx.py](kt-kernel/python/utils/amx.py)
- [kt-kernel/python/utils/llamafile.py](kt-kernel/python/utils/llamafile.py)
- [kt-kernel/python/utils/loader.py](kt-kernel/python/utils/loader.py)
- [kt-kernel/python/utils/moe_kernel.py](kt-kernel/python/utils/moe_kernel.py)

</details>



This page documents the Python API for kt-kernel's MoE CPU inference and fine-tuning (SFT) operations. The API is centered around the `KTMoEWrapper` factory class, which provides a unified interface for creating backend-specific MoE operators (AMX, LLAMAFILE, Native, etc.). This reference covers initialization parameters, weight loading methods, forward inference interfaces, and buffer management utilities.

For integration with SGLang for production serving, see [SGLang Integration](4.3). For details on the underlying C++ kernel implementations, see [MoE Operator System](4.2).

---

## KTMoEWrapper Factory Class

The `KTMoEWrapper` class serves as the main entry point for kt-kernel's Python API. It is implemented as a factory that automatically selects and instantiates the appropriate backend implementation based on the `mode` and `method` parameters [kt-kernel/python/experts.py:68-116]().

### Class Hierarchy

```mermaid
graph TD
    KTMoEWrapper["KTMoEWrapper<br/>(Factory)"]
    BaseMoEWrapper["BaseMoEWrapper<br/>(Base Class)"]
    
    AMXMoEWrapper["AMXMoEWrapper<br/>(AMXINT4/AMXINT8)"]
    NativeMoEWrapper["NativeMoEWrapper<br/>(RAWINT4/FP8/BF16/GPTQ)"]
    LlamafileMoEWrapper["LlamafileMoEWrapper<br/>(LLAMAFILE)"]
    GeneralMoEWrapper["GeneralMoEWrapper<br/>(MOE_INT4/MOE_INT8)"]
    
    KTMoEWrapper -->|"__new__(method='AMXINT4')"| AMXMoEWrapper
    KTMoEWrapper -->|"__new__(method='RAWINT4')"| NativeMoEWrapper
    KTMoEWrapper -->|"__new__(method='LLAMAFILE')"| LlamafileMoEWrapper
    KTMoEWrapper -->|"__new__(method='MOE_INT4')"| GeneralMoEWrapper
    
    AMXMoEWrapper -.->|inherits| BaseMoEWrapper
    NativeMoEWrapper -.->|inherits| BaseMoEWrapper
    LlamafileMoEWrapper -.->|inherits| BaseMoEWrapper
    GeneralMoEWrapper -.->|inherits| BaseMoEWrapper
    
    BaseMoEWrapper -->|manages| KExpertsCPUBuffer["KExpertsCPUBuffer<br/>(Buffer Cache)"]
```
**Sources:** [kt-kernel/python/experts.py:68-116](), [kt-kernel/python/experts_base.py:145-200](), [kt-kernel/python/utils/amx.py:139-167]()

### Backend Selection Logic

The factory automatically routes to the appropriate backend based on the `method` parameter [kt-kernel/python/experts.py:186-210]():

| Method Value | Backend Class | Use Case |
|-------------|--------------|----------|
| `AMXINT4`, `AMXINT8` | `AMXMoEWrapper` | Intel AMX-optimized INT4/INT8 quantization [kt-kernel/python/utils/amx.py:139]() |
| `RAWINT4`, `FP8`, `BF16`, `GPTQ_INT4` | `NativeMoEWrapper` | Native weight formats or standard quantization [kt-kernel/python/utils/amx.py:246]() |
| `LLAMAFILE` | `LlamafileMoEWrapper` | GGUF-based universal CPU backend via llamafile [kt-kernel/python/utils/llamafile.py:21]() |
| `MOE_INT4`, `MOE_INT8` | `GeneralMoEWrapper` | General purpose quantized kernels [kt-kernel/python/utils/moe_kernel.py:29]() |

---

## Initialization Parameters

The `KTMoEWrapper` constructor accepts the following parameters to configure the MoE operator [kt-kernel/python/experts.py:149-174]():

### Core Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `layer_idx` | `int` | Layer index in the model. |
| `num_experts` | `int` | Total number of experts in this MoE layer. |
| `num_experts_per_tok` | `int` | Number of experts per token (top-k routing). |
| `hidden_size` | `int` | Hidden dimension size (model width). |
| `moe_intermediate_size` | `int` | Intermediate dimension in expert FFN. |

### Resource Allocation Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `gpu_experts_mask` | `Optional[torch.Tensor]` | Boolean mask indicating which experts are on GPU. If `None`, all are on CPU [kt-kernel/python/experts.py:155-158](). |
| `cpuinfer_threads` | `int` | Number of CPU inference threads. |
| `threadpool_count` | `int` | Number of NUMA subpools (typically matching NUMA node count). |
| `numa_nodes` | `Optional[List[int]]` | Explicit list of NUMA node IDs for subpool mapping [kt-kernel/python/experts.py:166](). |
| `chunked_prefill_size` | `int` | Maximum prefill chunk size for batch processing. |

### Weight and Backend Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `weight_path` | `str` | Path to CPU weights (directory for SafeTensors or path for GGUF). |
| `method` | `str` | Backend method: `"AMXINT4"`, `"BF16"`, `"LLAMAFILE"`, etc. |
| `mode` | `str` | Operation mode: `"inference"` or `"sft"` [kt-kernel/python/experts.py:168](). |
| `cpu_save` | `bool` | Whether to save weights to CPU memory (used for online quantization) [kt-kernel/python/experts.py:164](). |
| `max_deferred_experts_per_token` | `Optional[int]` | Number of experts per token to defer for pipelined execution [kt-kernel/python/experts.py:165](). |

**Sources:** [kt-kernel/python/experts.py:118-220](), [kt-kernel/python/experts_base.py:159-200]()

---

## Weight Loading Methods

Two primary methods exist for loading weights into the operator.

### load_weights (Pre-quantized Weights)

```python
wrapper.load_weights(physical_to_logical_map_cpu)
```
Loads pre-quantized weights from disk. For AMX backends, this typically looks for `.safetensors` files in the `weight_path` [kt-kernel/python/utils/amx.py:177-244](). For Llamafile, it loads from a GGUF file [kt-kernel/python/utils/llamafile.py:158-180]().

**Parameters:**
- `physical_to_logical_map_cpu` (`torch.Tensor`): Int32 tensor mapping physical expert IDs to logical IDs [kt-kernel/python/utils/llamafile.py:163]().

### load_weights_from_tensors (Online Quantization)

```python
wrapper.load_weights_from_tensors(gate_proj, up_proj, down_proj, physical_to_logical_map_cpu)
```
Loads weights from BF16/FP16 tensors and performs online quantization to the target format. This is used when `cpu_save=True` is set [kt-kernel/python/utils/moe_kernel.py:125-181]().

**Sources:** [kt-kernel/python/utils/amx.py:177-244](), [kt-kernel/python/utils/moe_kernel.py:125-181]()

---

## Forward Inference Methods

The API supports synchronous and asynchronous execution.

### Synchronous Forward
`wrapper.forward(...)` performs a full forward pass, blocking until completion [kt-kernel/python/experts_base.py:270]().

### Asynchronous Forward (Pipelined)
1. **`submit_forward(...)`**: Submits the expert computation to the CPU thread pool and returns immediately [kt-kernel/python/experts_base.py:241]().
2. **`sync_forward(...)`**: Waits for the submitted computation to complete and returns the result [kt-kernel/python/experts_base.py:255]().

### Inference Data Flow

```mermaid
graph TD
    Input["hidden_states<br/>topk_ids<br/>topk_weights"]
    
    subgraph "Python Wrapper"
        Submit["submit_forward()"]
        Sync["sync_forward()"]
    end
    
    subgraph "C++ Backend (CPUInfer)"
        TaskQueue["CPUInfer::submit()"]
        WorkerPool["WorkerPool::process_tasks()"]
    end
    
    Input --> Submit
    Submit --> TaskQueue
    TaskQueue --> WorkerPool
    WorkerPool -.->|"background compute"| WorkerPool
    Sync -->|"wait on cv"| TaskQueue
    TaskQueue -.->|"notify"| Sync
    Sync --> Output["Result Tensor"]
```
**Sources:** [kt-kernel/python/experts_base.py:241-268](), [kt-kernel/cpu_backend/worker_pool.cpp:169-200]()

---

## Buffer Management

The `KExpertsCPUBuffer` class manages pinned memory buffers to optimize GPU-to-CPU transfers and avoid allocation overhead [kt-kernel/python/experts_base.py:75-80]().

### Key Methods
- **`get_buffer(hidden_states, num_experts_per_tok)`**: Retrieves or allocates pinned memory buffers for a specific batch size [kt-kernel/python/experts_base.py:89-142]().
- **`buffer_depth`**: Number of buffers kept for pipelining (default is 2) [kt-kernel/python/experts_base.py:86]().

### Buffer Lifecycle

```mermaid
graph LR
    BS["Batch Size"] -->|"Check Cache"| Cache{"KExpertsCPUBuffer<br/>capture_buffers"}
    Cache --"Hit"--> Reuse["Return Pinned Buffer"]
    Cache --"Miss"--> Alloc["torch.zeros(..., pin_memory=True)"]
    Alloc --> Store["Store in temp_buffer"]
    Reuse --> Inference["Compute"]
    Store --> Inference
```
**Sources:** [kt-kernel/python/experts_base.py:82-142]()

---

## Code Entity Mapping

This diagram maps high-level Python concepts to their corresponding C++ entities exposed via `pybind11`.

```mermaid
graph TD
    subgraph "Python Space (kt-kernel/python)"
        KTW["KTMoEWrapper"]
        BaseW["BaseMoEWrapper"]
        AMXW["AMXMoEWrapper"]
    end
    
    subgraph "C++ Space (kt-kernel/ext_bindings.cpp)"
        Binding["MOEBindings&lt;T&gt;"]
        Config["MOEConfig"]
        CPUInf["CPUInfer"]
    end
    
    subgraph "Kernel Space (kt-kernel/operators)"
        TP_MOE["TP_MOE&lt;T&gt;"]
        AMX_K["AMXInt4_MOE"]
        LLAMA_K["LLAMA_MOE_TP"]
    end
    
    KTW -->|instantiates| AMXW
    AMXW -->|uses| CPUInf
    AMXW -->|configures| Config
    Binding -->|wraps| TP_MOE
    TP_MOE -->|calls| AMX_K
    NativeW["NativeMoEWrapper"] -->|uses| LLAMA_K
```
**Sources:** [kt-kernel/ext_bindings.cpp:172-205](), [kt-kernel/python/experts.py:68-116](), [kt-kernel/operators/llamafile/moe.hpp:34-91]()

---

## Key API Summary

| Class / Function | Source | Purpose |
|------------------|--------|---------|
| `KTMoEWrapper` | [kt-kernel/python/experts.py:68]() | Main entry point for MoE operations. |
| `CPUInfer` | [kt-kernel/ext_bindings.cpp:205]() | C++ engine managing thread pools and task queues. |
| `KExpertsCPUBuffer` | [kt-kernel/python/experts_base.py:75]() | Manager for pinned memory buffers. |
| `generate_gpu_experts_masks` | [kt-kernel/python/experts_base.py:21]() | Utility to decide expert placement based on frequency. |
| `SafeTensorLoader` | [kt-kernel/python/utils/loader.py:102]() | Loader for NUMA-sharded expert weights. |
| `GGUFLoader` | [kt-kernel/python/utils/loader.py:246]() | Loader for llamafile-compatible GGUF weights. |
| `AMXMoEWrapper` | [kt-kernel/python/utils/amx.py:139]() | Implementation for AMX-accelerated MoE. |

**Sources:** [kt-kernel/python/experts.py:1-220](), [kt-kernel/python/experts_base.py:1-275](), [kt-kernel/python/utils/loader.py:1-300]()

---

# Page: CLI Tools (kt-cli)

# CLI Tools (kt-cli)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_ZH.md](README_ZH.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md](doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md)
- [doc/en/SFT/README.md](doc/en/SFT/README.md)
- [doc/en/kt-kernel/README.md](doc/en/kt-kernel/README.md)
- [doc/en/kt-kernel/kt-cli.md](doc/en/kt-kernel/kt-cli.md)
- [kt-kernel/python/cli/commands/doctor.py](kt-kernel/python/cli/commands/doctor.py)
- [kt-kernel/python/cli/commands/model.py](kt-kernel/python/cli/commands/model.py)
- [kt-kernel/python/cli/commands/quant.py](kt-kernel/python/cli/commands/quant.py)
- [kt-kernel/python/cli/commands/run.py](kt-kernel/python/cli/commands/run.py)
- [kt-kernel/python/cli/commands/version.py](kt-kernel/python/cli/commands/version.py)
- [kt-kernel/python/cli/completions/kt-completion.bash](kt-kernel/python/cli/completions/kt-completion.bash)
- [kt-kernel/python/cli/i18n.py](kt-kernel/python/cli/i18n.py)
- [kt-kernel/python/cli/main.py](kt-kernel/python/cli/main.py)
- [kt-kernel/python/cli/utils/analyze_moe_model.py](kt-kernel/python/cli/utils/analyze_moe_model.py)
- [kt-kernel/python/cli/utils/debug_configs.py](kt-kernel/python/cli/utils/debug_configs.py)
- [kt-kernel/python/cli/utils/download_helper.py](kt-kernel/python/cli/utils/download_helper.py)
- [kt-kernel/python/cli/utils/input_validators.py](kt-kernel/python/cli/utils/input_validators.py)
- [kt-kernel/python/cli/utils/model_registry.py](kt-kernel/python/cli/utils/model_registry.py)
- [kt-kernel/python/cli/utils/sglang_checker.py](kt-kernel/python/cli/utils/sglang_checker.py)

</details>



This page documents the `kt-cli` command-line interface, which provides a unified entry point for KTransformers operations including inference, quantization, benchmarking, and configuration management. The CLI is designed to simplify common workflows by offering both interactive and direct modes of operation.

---

## Overview

The `kt-cli` tool consolidates multiple KTransformers functionalities into a single command-line interface. The CLI standardizes the user experience and adds interactive guidance for users unfamiliar with the numerous configuration options.

**Key Features:**
- **Interactive Mode**: Run commands without arguments to get step-by-step guided prompts [doc/en/kt-kernel/kt-cli.md:9](). This includes first-run setup and model discovery [kt-kernel/python/cli/main.py:77-101]().
- **Direct Mode**: Full argument support for scripting and automation, wrapping SGLang server launches [kt-kernel/python/cli/commands/run.py:34-84](). Arguments are compatible with previous SGLang + KTransformers workflows [doc/en/kt-kernel/kt-cli.md:11]().
- **Unified Interface**: Single entry point for chat, quantization, benchmarking, and configuration [kt-kernel/python/cli/main.py:48-54]().
- **I18n Support**: Full support for English and Chinese localized help texts and prompts [kt-kernel/python/cli/main.py:28-44](). Language can be set via system locale or `KT_LANG` environment variable [kt-kernel/python/cli/i18n.py:4-6]().

Sources: [doc/en/kt-kernel/kt-cli.md:1-44](), [kt-kernel/python/cli/main.py:1-54](), [kt-kernel/python/cli/i18n.py:1-6]()

---

## Command Hierarchy

The CLI is built using the `typer` and `click` libraries, organizing functionality into logical subcommands.

```mermaid
graph TB
    subgraph "kt_CLI_Entry_Point [kt-kernel/python/cli/main.py]"
        kt["kt"]
    end
    
    subgraph "Information_Commands"
        version["kt version [commands/version.py]"]
        doctor["kt doctor [commands/doctor.py]"]
    end
    
    subgraph "Inference_Commands"
        run["kt run [commands/run.py]"]
        chat["kt chat [commands/chat.py]"]
    end
    
    subgraph "Weight_Management"
        quant["kt quant [commands/quant.py]"]
        model["kt model [commands/model.py]"]
    end
    
    subgraph "Benchmarking"
        bench["kt bench [commands/bench.py]"]
    end
    
    subgraph "Training"
        sft["kt sft [commands/sft.py]"]
    end
    
    kt --> version
    kt --> doctor
    kt --> run
    kt --> chat
    kt --> quant
    kt --> model
    kt --> bench
    kt --> sft
```

Sources: [kt-kernel/python/cli/main.py:13-54](), [kt-kernel/python/cli/commands/run.py:34-84](), [doc/en/kt-kernel/kt-cli.md:31-44]()

---

## Core Commands Reference

### `kt run`
Starts the model inference server using SGLang integrated with `kt-kernel` [kt-kernel/python/cli/commands/run.py:1-5](). It acts as a wrapper for `sglang.launch_server` [kt-kernel/python/cli/commands/run.py:119]().

**Key Options:**
| Option | Description |
|--------|-------------|
| `--model` | Model name (e.g., `deepseek-v3`, `m2`) or local path [kt-kernel/python/cli/commands/run.py:38](). |
| `--gpu-experts` | Number of experts per layer to place on GPU [kt-kernel/python/cli/commands/run.py:41](). |
| `--cpu-threads` | Number of CPU inference threads [kt-kernel/python/cli/commands/run.py:42](). |
| `--numa-nodes` | Explicit NUMA node IDs for threadpools [kt-kernel/python/cli/commands/run.py:43-50](). |
| `--kt-method` | Quantization method (e.g., `AMXINT4`, `RAWINT4`, `FP8`) [kt-kernel/python/cli/commands/run.py:56](). |
| `--tp` | Tensor parallel size for multi-GPU setups [kt-kernel/python/cli/commands/run.py:52](). |

Sources: [kt-kernel/python/cli/commands/run.py:34-110]()

### `kt doctor`
Diagnoses environment issues and provides optimization recommendations [kt-kernel/python/cli/commands/doctor.py:1-5]().

**Diagnostics Performed:**
- **CPU ISA Detection**: Checks for `AMX-INT8`, `AVX512`, and `AVX2` support [kt-kernel/python/cli/commands/doctor.py:163-199]().
- **kt-kernel Verification**: Checks for installed `.so` variants (e.g., `_kt_kernel_ext_amx.so`) and identifies the active CPU variant [kt-kernel/python/cli/commands/doctor.py:34-92]().
- **NUMA Topology**: Reports CPU core distribution across NUMA nodes [kt-kernel/python/cli/commands/doctor.py:201-214]().
- **GPU & CUDA**: Validates NVIDIA driver and CUDA toolkit versions [kt-kernel/python/cli/commands/doctor.py:118-150]().
- **Memory & Disk**: Checks available RAM and disk space [kt-kernel/python/cli/commands/doctor.py:216-235]().

Sources: [kt-kernel/python/cli/commands/doctor.py:95-235]()

### `kt model`
Manages the local model registry and storage paths. It supports fuzzy matching for built-in models [kt-kernel/python/cli/utils/model_registry.py:1-6]().

**Built-in Registry Examples:**
- **DeepSeek-V3-0324**: Defaults to `AMXINT4` with `triton` attention backend [kt-kernel/python/cli/utils/model_registry.py:35-48]().
- **Kimi-K2-Thinking**: Defaults to `RAWINT4` with `flashinfer` attention [kt-kernel/python/cli/utils/model_registry.py:85-103]().
- **MiniMax-M2.1**: Defaults to `FP8` with `flashinfer` and specific `tool-call-parser` [kt-kernel/python/cli/utils/model_registry.py:129-152]().

Sources: [kt-kernel/python/cli/utils/model_registry.py:34-152]()

---

## Data Flow: From CLI to Backend

The following diagram illustrates how a command like `kt run` translates user input into a running SGLang server instance.

```mermaid
graph LR
    subgraph "CLI_Layer [kt-kernel/python/cli/]"
        User["User Command"] --> RunCmd["commands/run.py: run()"]
        RunCmd --> Registry["utils/model_registry.py: ModelRegistry"]
    end
    
    subgraph "Validation_and_Prep"
        Registry --> Settings["config/settings.py: get_settings()"]
        Settings --> EnvCheck["utils/environment.py: detect_cpu_info()"]
    end
    
    subgraph "Execution_Layer"
        EnvCheck --> SGLCheck["utils/sglang_checker.py: check_sglang_installation()"]
        SGLCheck --> Subproc["subprocess.run()"]
        Subproc --> SGLServer["python -m sglang.launch_server"]
    end
```

Sources: [kt-kernel/python/cli/commands/run.py:170-186](), [kt-kernel/python/cli/utils/sglang_checker.py:18-30](), [kt-kernel/python/cli/utils/environment.py:30]()

---

## Package and Version Management

The `kt version` command provides detailed information about the heterogeneous stack, including the installation source of `sglang-kt` (e.g., whether it is the `kvcache-ai` fork) [kt-kernel/python/cli/commands/version.py:18-50]().

**Version Information Displayed:**
- **Core Environment**: Python version, Platform, and CUDA version [kt-kernel/python/cli/commands/version.py:59-66]().
- **Key Packages**: `kt-kernel` and `sglang-kt` (with source detection) [kt-kernel/python/cli/commands/version.py:73-77]().
- **Additional Dependencies**: `ktransformers`, `llamafactory`, `torch`, and `transformers` (visible with `--verbose`) [kt-kernel/python/cli/commands/version.py:88-100]().

Sources: [kt-kernel/python/cli/commands/version.py:52-103](), [kt-kernel/python/cli/utils/sglang_checker.py:18-30]()

---

## Configuration Management

The CLI manages persistent settings in `~/.ktransformers/config.yaml` [kt-kernel/python/cli/main.py:85-101]().

**First-Run Setup Wizard:**
When `kt` is run for the first time, it triggers `_show_first_run_setup`, which:
1. Prompts for language selection (English/Chinese) [kt-kernel/python/cli/main.py:128-140]().
2. Performs global model discovery to find existing weights on the system (scanning non-system paths) [kt-kernel/python/cli/main.py:172-193]().
3. Initializes the user model registry in `registry.yaml` [kt-kernel/python/cli/main.py:98-101](), [kt-kernel/python/cli/utils/model_registry.py:173]().

Sources: [kt-kernel/python/cli/main.py:77-148](), [kt-kernel/python/cli/utils/model_registry.py:170-180]()

---

# Page: kt-sft: Fine-Tuning Framework

# kt-sft: Fine-Tuning Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_ZH.md](README_ZH.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md](doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md](doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md](doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md)
- [doc/en/SFT/README.md](doc/en/SFT/README.md)
- [doc/en/SFT/injection_tutorial.md](doc/en/SFT/injection_tutorial.md)
- [doc/en/kt-kernel/README.md](doc/en/kt-kernel/README.md)
- [doc/en/kt-kernel/kt-cli.md](doc/en/kt-kernel/kt-cli.md)
- [doc/en/kt-kernel/kt-kernel_intro.md](doc/en/kt-kernel/kt-kernel_intro.md)

</details>



## Purpose and Scope

The `kt-sft` module is KTransformers' fine-tuning framework that enables efficient LoRA-based training of ultra-large MoE models on consumer hardware. It acts as a pluggable backend for LLaMA-Factory, implementing heterogeneous CPU-GPU training strategies to fine-tune models like DeepSeek-V3 (671B parameters) using only 2-4 RTX 4090 GPUs [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:18-24]().

This page provides an architectural overview of the fine-tuning system. For specific implementation details, see:
- **Architecture details and design patterns**: [Architecture Overview](#5.1)
- **LLaMA-Factory integration mechanics**: [LLaMA-Factory Integration](#5.2)
- **YAML configuration and optimization rules**: [Training Configuration](#5.3)
- **LoRA Adapter Management**: [LoRA Adapter Management](#5.4)
- **DPO Training workflow**: [DPO Training](#5.5)

For inference-related features, see [kt-kernel: Inference Engine](#4). For operator injection mechanisms shared between training and inference, see [Optimization Rules (YAML)](#10.1).

---

## System Architecture

The `kt-sft` framework is designed as a backend module that integrates with LLaMA-Factory's training orchestration. LLaMA-Factory handles high-level concerns (data processing, training loops, configuration management), while `kt-sft` provides the low-level operator implementations that enable heterogeneous execution [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:24-26]().

**Diagram 1: kt-sft Integration with LLaMA-Factory**

```mermaid
graph TB
    subgraph "LLaMA-Factory_Layer"
        ["Config: YAML Configuration"]
        ["DataProc: Data Processing"]
        ["TrainLoop: transformers.Trainer"]
    end
    
    subgraph "kt-sft_Backend"
        ["KTrainer: Custom Trainer"]
        ["OptRules: YAML Injection Rules"]
        
        subgraph "Attention_Path"
            ["KTLinearLora: Inherits KTransformersLinear + LoraLayer"]
            ["LoRAParams: lora_A, lora_B matrices"]
        end
        
        subgraph "MoE_Path"
            ["AutogradFunc: KSFTExpertsCPU"]
            ["CPPBackend: pybind11 Extension"]
            ["AMXKernel: AMXBF16 / AMXINT8 / llamafile"]
        end
    end
    
    subgraph "Execution_Hardware"
        ["GPU: Attention + LoRA"]
        ["CPU: Offloaded MoE Experts"]
    end
    
    ["Config"] --> ["KTrainer"]
    ["DataProc"] --> ["TrainLoop"]
    ["TrainLoop"] --> ["KTrainer"]
    
    ["KTrainer"] --> ["OptRules"]
    ["OptRules"] --> ["KTLinearLora"]
    ["OptRules"] --> ["AutogradFunc"]
    
    ["KTLinearLora"] --> ["LoRAParams"]
    ["AutogradFunc"] --> ["CPPBackend"]
    ["CPPBackend"] --> ["AMXKernel"]
    
    ["KTLinearLora"] --> ["GPU"]
    ["AutogradFunc"] --> ["CPU"]
```
**Sources:** [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:45-50](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:66-77]()

---

## Core Components

### KTrainer: Custom Training Orchestrator

The `KTrainer` class extends `transformers.Trainer` to implement explicit layer placement instead of standard DataParallel. When `USE_KT=1` is set, it [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:81-88]():

1. **Prevents automatic model-to-device transfer**: Blocks the default `.to(device)` call that would copy the entire model to a single GPU.
2. **Applies YAML-based placement rules**: Uses the `kt_optimize_rule` file to assign each layer to a specific device (`cuda:0`, `cuda:1`, or `cpu`).
3. **Manages construction**: Layers are constructed directly on the target device to avoid extra copies [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:87-88]().

### LoRA Integration for Attention Layers

**Diagram 2: KTransformersLinearLora Class Hierarchy**

```mermaid
classDiagram
    class BaseInjectedModule {
        <<ktransformers>>
        +inject_forward()
    }
    
    class KTransformersLinear {
        <<ktransformers>>
        +prefill_linear()
        +generate_linear()
    }
    
    class LoraLayer {
        <<peft>>
        +lora_A
        +lora_B
    }
    
    class KTransformersLinearLora {
        <<kt-sft>>
        +forward()
        +prefill_linear_lora()
    }
    
    BaseInjectedModule <|-- KTransformersLinear
    KTransformersLinear <|-- KTransformersLinearLora
    LoraLayer <|-- KTransformersLinearLora
```
**Sources:** [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:51-62](), [doc/en/SFT/injection_tutorial.md:61-68]()

The `KTransformersLinearLora` class achieves dual inheritance to combine KTransformers optimizations (prefill/generate kernels) with LoRA trainability (low-rank matrices A and B) [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-56]().

### MoE Operator Encapsulation

MoE layers are wrapped as a differentiable black-box node (`KSFTExpertsCPU`) in PyTorch's computation graph using a custom Autograd Function [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:68-71]().

1. **Upstream**: The MoE layer behaves like a standard `nn.Module` with gradients.
2. **Downstream**: Calls C++ extensions for forward/backward passes.
3. **Backward Optimizations**: Pre-computes weight transposes ($W^\top$) and caches intermediate activations (e.g., expert projections) to reduce recomputation during the backward pass [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:76-79]().

---

## Training Workflow

**Diagram 3: End-to-End Training Data Flow**

```mermaid
sequenceDiagram
    participant User
    participant LF as LLaMA-Factory CLI
    participant KT as KTrainer
    participant GPU as GPU (Attention + LoRA)
    participant CPU as CPU (MoE Experts)
    
    User->>LF: accelerate launch src/train.py --use_kt true
    LF->>KT: Initialize with kt_optimize_rule
    
    Note over KT,CPU: Initialization Phase
    KT->>GPU: Construct Attention layers (CUDA)
    KT->>CPU: Construct MoE Experts (CPU)
    
    Note over KT,CPU: Training Step
    KT->>GPU: Forward pass (Attention + LoRA A/B)
    GPU->>CPU: Transfer hidden states
    CPU->>CPU: Forward pass (Experts via AMX/llamafile)
    CPU->>GPU: Transfer outputs
    GPU->>GPU: Compute Loss & Backward
    CPU->>CPU: Backward pass (Using cached Wᵀ)
    
    KT->>User: Save adapter_model.safetensors
```
**Sources:** [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:81-88](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:76-79](), [README_ZH.md:107-111]()

---

## Performance Characteristics

| Model | Backend | Throughput | GPU Memory |
|-------|---------|------------|------------|
| DeepSeek-V2-Lite 14B | HuggingFace | 303.58 token/s | 32.12 GB |
| DeepSeek-V2-Lite 14B | Unsloth | 455.37 token/s | 9.64 GB |
| DeepSeek-V2-Lite 14B | **KTransformers** | **530.38 token/s** | **6.08 GB** |
| DeepSeek-V3 671B | **KTransformers** | **40.35 token/s** | **70 GB** (Total) |

**Sources:** [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:30-35](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:30-35]()

---

## Configuration Summary

Training is controlled through YAML configuration. Key parameters include:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `use_kt` | Enable KTransformers backend | `true` |
| `kt_optimize_rule` | Path to placement strategy YAML | `qwen3_5moe_lora_sft_kt.yaml` |
| `backend` | CPU computation backend | `AMXBF16`, `llamafile` |
| `finetuning_type` | Training method | `lora` |

**Sources:** [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:112-115](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:71](), [doc/en/SFT/injection_tutorial.md:20-31]()

For details on installation and environment setup, see [Installation](#2.1).

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md](doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md](doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md)
- [doc/en/SFT/injection_tutorial.md](doc/en/SFT/injection_tutorial.md)
- [doc/en/kt-kernel/kt-kernel_intro.md](doc/en/kt-kernel/kt-kernel_intro.md)
- [kt-kernel/python/sft/__init__.py](kt-kernel/python/sft/__init__.py)
- [kt-kernel/python/sft/base.py](kt-kernel/python/sft/base.py)

</details>



## Purpose and Scope

The **kt-sft** module is the fine-tuning component of the KTransformers framework. It is designed to enable efficient LoRA (Low-Rank Adaptation) fine-tuning of ultra-large Mixture-of-Experts (MoE) models—such as DeepSeek-V3 (671B) and Qwen3-MoE—on resource-constrained hardware (e.g., 2–4 RTX 4090 GPUs) [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:20-22](). 

By integrating with the **LLaMA-Factory** orchestration layer, kt-sft provides a pluggable high-performance backend that takes over core operators (Attention and MoE) to enable **GPU+CPU heterogeneous training** [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:24-26]().

Key architectural features include:
- **Heterogeneous Training**: Offloading heavyweight MoE experts to CPU while keeping Attention and KV cache on GPU [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:49-50]().
- **LoRA Coexistence**: A dual-inheritance architecture that allows KTransformers' optimized kernels to work seamlessly with PEFT LoRA adapters [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-56]().
- **Differentiable MoE Operators**: Encapsulating expert computation into custom Autograd functions with C++ backends (AMX, llamafile) [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:67-72]().

---

## Integration with LLaMA-Factory

kt-sft functions as a backend for LLaMA-Factory. While LLaMA-Factory manages data processing, training schedules, and LoRA configuration, KTransformers injects optimized operators into the model structure at runtime [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:24-26]().

### System Component Interaction

```mermaid
graph TB
    subgraph "LLaMA-Factory (Orchestration)"
        LF_CLI["llamafactory-cli"]
        LF_Config["YAML Config<br/>(use_kt: true)"]
        LF_Trainer["HF Trainer / LoraModel"]
    end

    subgraph "kt-sft (Core Architecture)"
        KTrainer["KTrainer<br/>(Custom Placement)"]
        InjSystem["Injection System<br/>(BaseInjectedModule)"]
        KT_Lora["KTransformersLinearLora<br/>(Dual Inheritance)"]
        KT_MoE["KSFTExpertsCPU<br/>(Autograd Function)"]
    end

    subgraph "Hardware Backends"
        GPU["GPU (CUDA)<br/>Attention / LoRA A+B"]
        CPU["CPU (AMX/AVX512)<br/>MoE Experts"]
    end

    LF_CLI --> LF_Config
    LF_Config --> LF_Trainer
    LF_Trainer --> KTrainer
    KTrainer --> InjSystem
    InjSystem --> KT_Lora
    InjSystem --> KT_MoE
    KT_Lora --> GPU
    KT_MoE --> CPU
```

**Sources:** [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:24-26](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:24-26](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:87-88]()

---

## Attention Layer: Dual Inheritance Architecture

To support fine-tuning, KTransformers must handle both the optimized base weights (often quantized or offloaded) and the trainable LoRA parameters. This is achieved via the `KTransformersLinearLora` class [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-54]().

### Class Hierarchy and Data Flow

`KTransformersLinearLora` inherits from both the high-performance `KTransformersLinear` and the PEFT `LoraLayer` [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-56]().

```mermaid
classDiagram
    class KTransformersLinear {
        +prefill_linear()
        +generate_linear()
    }
    class LoraLayer {
        +lora_A
        +lora_B
        +update_layer()
    }
    class KTransformersLinearLora {
        +forward(x)
    }
    KTransformersLinear <|-- KTransformersLinearLora
    LoraLayer <|-- KTransformersLinearLora

    class ModelInjection {
        +replace_q_k_v_o()
    }
    ModelInjection ..> KTransformersLinearLora : "creates"
```

**Sources:** [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-56](), [kt-kernel/python/sft/lora.py:37-39]()

In this architecture:
1. **Inheritance**: The class retains KT's fast paths (e.g., `prefill_linear`) while accepting standard LoRA parameters [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:55-56]().
2. **Execution**: During the forward pass, the input is processed by the KT kernel for the base weight and simultaneously passed through the LoRA A and B matrices on the GPU [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:60-62]().

---

## MoE Operator Design

MoE layers are the primary memory bottleneck. kt-sft encapsulates expert computation as a differentiable "black-box" operator [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:68-70]().

### Differentiable CPU MoE

The MoE layer is registered as a single node in the PyTorch Autograd graph using `KTMoEFunction` (mapped to `KSFTExpertsCPU` in earlier docs) [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:70-71](), [kt-kernel/python/sft/autograd.py:20]().

```mermaid
graph LR
    subgraph "PyTorch Autograd Graph"
        Input["Input Tensor"] --> Node["KTMoEFunction Node"]
        Node --> Output["Output Tensor"]
    end

    subgraph "C++ Backend (kt-kernel)"
        Node -- "Forward Call" --> AMX["AMX BF16/INT8 Kernel"]
        Node -- "Backward Call" --> BwdKernel["CPU Backward Kernel"]
        AMX -- "expert_forward" --> Res["Result"]
        BwdKernel -- "expert_backward" --> Grad["Gradients"]
    end

    subgraph "Memory Management"
        Weights["W (Precomputed)"]
        Transposed["W_T (Cached)"]
        Activations["Intermediate Activations (Cached)"]
    end

    BwdKernel --> Transposed
    BwdKernel --> Activations
```

**Sources:** [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:70-72](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:77-79](), [kt-kernel/python/sft/autograd.py:20]()

### Key MoE Optimizations
- **Weight Transpose Caching**: To avoid expensive runtime transposes during the backward pass (where $W^\top$ is required), $W^\top$ is precomputed at load time [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:77-78]().
- **Activation Caching**: Intermediate expert projections are cached during the forward pass to be reused in backward calculations, reducing recomputation [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:78-79]().
- **Pluggable Backends**: Users can switch between `AMXBF16`, `AMXINT8`, or `llamafile` via YAML configuration [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:71-72]().
- **Buffer Management**: The `KExpertsSFTBuffer` provides a grow-only shared CPU buffer for forward and backward passes, minimizing reallocation overhead [kt-kernel/python/sft/base.py:21-27]().

---

## Multi-GPU Placement Strategy

kt-sft eschews standard DataParallel (which replicates the entire model) in favor of **Model Parallelism + Explicit Placement** [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:81-83]().

### KTrainer and Device Mapping

The `KTrainer` class takes over the `.to(device)` calls to prevent moving the entire model to a single GPU [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:87-88]().

| Component | Device Placement | Strategy |
| :--- | :--- | :--- |
| **Attention / KV Cache** | GPU (`cuda:0`, `cuda:1`, etc.) | Layer-wise distribution across GPUs |
| **MoE Experts** | CPU | Offloaded to system RAM, shared across GPUs |
| **Gradients** | `cuda:0` | Aggregated on a primary device for optimization |

**Sources:** [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:83-88](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:103-104]()

### Injection Rules (YAML)
Placement is controlled via `kt_optimize_rule` YAML files. These rules define which module class to use and which device to assign [doc/en/SFT/injection_tutorial.md:18-37]().

```yaml
- match:
    name: "^model\\.layers\\..*\\.mlp\\.experts$"
  replace:
    class: ktransformers.operators.experts.KTransformersExperts
    kwargs:
      generate_device: "cpu"
      backend: "AMXBF16"
```
**Sources:** [doc/en/SFT/injection_tutorial.md:108-116]()

---

## Data Flow: Forward and Backward

1. **Forward Pass**:
    - LLaMA-Factory prepares input batches [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:24-25]().
    - Attention layers execute on GPU using `KTransformersLinearLora` (Base + LoRA) [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:60-62]().
    - MoE layers route tokens to CPU, where `kt-kernel` executes expert FFNs using shared buffers [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:70-71](), [kt-kernel/python/sft/base.py:51-60]().
2. **Backward Pass**:
    - Gradients are computed for LoRA parameters on GPU [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:55-56]().
    - Custom C++ backward kernels compute gradients for MoE layers on CPU using cached activations and transposed weights [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:77-79](), [kt-kernel/python/sft/base.py:61-65]().
    - All gradients are synchronized and the optimizer updates parameters [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:103-104]().

**Sources:** [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:47-110](), [kt-kernel/python/sft/base.py:21-68]()

---

# Page: LLaMA-Factory Integration

# LLaMA-Factory Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_ZH.md](README_ZH.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md](doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md](doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md](doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md)
- [doc/en/SFT/README.md](doc/en/SFT/README.md)
- [doc/en/SFT/injection_tutorial.md](doc/en/SFT/injection_tutorial.md)
- [doc/en/kt-kernel/README.md](doc/en/kt-kernel/README.md)
- [doc/en/kt-kernel/kt-cli.md](doc/en/kt-kernel/kt-cli.md)
- [doc/en/kt-kernel/kt-kernel_intro.md](doc/en/kt-kernel/kt-kernel_intro.md)

</details>



## Purpose and Scope

This page documents the technical integration between KTransformers and LLaMA-Factory, explaining how `kt-sft` serves as a pluggable backend for fine-tuning ultra-large MoE models. The integration enables LoRA fine-tuning of models like DeepSeek-V3 (671B parameters) on consumer GPUs (e.g., 2–4 RTX 4090s) by combining LLaMA-Factory's training orchestration with KTransformers' heterogeneous CPU-GPU execution.

The integration is delivered via the `ktransformers[sft]` package entry, which includes `kt-kernel`, `transformers-kt`, and `accelerate-kt` [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:57-69]().

---

## Integration Architecture

LLaMA-Factory acts as the orchestration layer for data processing and training loops. KTransformers acts as a high-performance operator backend that takes over Attention and MoE layers under the same training configurations [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:24-26]().

### System Data Flow

```mermaid
graph TB
    subgraph "LLaMA-Factory (Orchestration)"
        YAML["YAML Config<br/>(use_kt: true)"]
        TrainPy["src/train.py"]
        PEFT["PEFT Library<br/>(LoRA Injection)"]
    end
    
    subgraph "kt-sft Backend (Logic)"
        KTrainer["KTrainer<br/>(Custom Trainer)"]
        OpInject["Operator Injection<br/>(BaseInjectedModule)"]
        KTLinearLora["KTransformersLinearLora"]
    end
    
    subgraph "kt-kernel (Execution)"
        CPUInfer["CPUInfer Worker Pool"]
        AMX["AMX/AVX Kernels<br/>(INT8/BF16)"]
        Llamafile["llamafile Backend"]
    end

    YAML --> TrainPy
    TrainPy --> KTrainer
    KTrainer --> OpInject
    PEFT --> KTLinearLora
    
    OpInject --> KTLinearLora
    KTLinearLora -->|"Attention (GPU)"| GPU["NVIDIA GPU"]
    
    OpInject -->|"MoE (CPU)"| CPUInfer
    CPUInfer --> AMX
    CPUInfer --> Llamafile
```

**Key Components:**
- **KTrainer**: A custom trainer that overrides default `transformers.Trainer` behavior to handle explicit device placement and prevent automatic model movement to a single GPU [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:87-88]().
- **KTransformersLinearLora**: A hybrid class inheriting from `KTransformersLinear` and `LoraLayer` to support both KT optimized paths and LoRA training [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-54]().
- **CPUInfer**: The C++ extension interface that executes the MoE forward and backward passes on the CPU [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:71-72]().

**Sources:** [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:24-28](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:51-58](), [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:63-69]()

---

## LoRA Operator Integration

To support fine-tuning, KTransformers provides a specialized linear layer that maintains high-performance inference paths while accepting LoRA parameters.

### Class Hierarchy and Inheritance

```mermaid
graph BT
    subgraph "KTransformers Code Space"
        BIM["BaseInjectedModule"]
        KTL["KTransformersLinear"]
    end
    
    subgraph "PEFT Code Space"
        LL["LoraLayer"]
    end
    
    subgraph "Hybrid Integration"
        KTLL["KTransformersLinearLora"]
    end

    BIM -->|"inherits"| KTL
    KTL -->|"inherits"| KTLL
    LL -->|"inherits"| KTLL
```

**Implementation Details:**
- **Inheritance**: `KTransformersLinearLora` retains KT's `prefill_linear` and `generate_linear` paths while accepting `lora_A` and `lora_B` parameters [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:55-56]().
- **Replacement**: During model preparation, original layers are replaced with this hybrid class to preserve optimizations while enabling trainability [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:56-57]().

**Sources:** [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:51-62]()

---

## MoE Autograd Function

For MoE layers, which are too large for GPU memory, KTransformers encapsulates expert computation as a differentiable black-box operator.

### MoE Operator Logic

```mermaid
graph LR
    subgraph "PyTorch Graph"
        Input["Input Tensor"]
        KSFTNode["KSFTExpertsCPU<br/>(Autograd Function)"]
        Output["Output Tensor"]
    end

    subgraph "C++ Extension (kt-kernel)"
        Forward["moe_forward()"]
        Backward["moe_backward()"]
        Cache["Activation Cache"]
    end

    Input --> KSFTNode
    KSFTNode --> Forward
    Forward --> Cache
    KSFTNode --> Output
    
    GradOut["∂L/∂Output"] --> KSFTNode
    KSFTNode --> Backward
    Cache --> Backward
    Backward --> GradIn["∂L/∂Input"]
```

**Optimization Features:**
- **Encapsulation**: The MoE layer appears as a single node in the PyTorch graph, hiding the complexity of routing and dispatching from the standard autograd engine [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:70-71]().
- **Weight Transpose Caching**: To accelerate the backward pass, the system precomputes and caches transposed weights ($W^\top$) at load time [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:77-78]().
- **Activation Caching**: Intermediate expert projections are cached during the forward pass to be reused during backward, reducing recomputation overhead [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:77-78]().

**Sources:** [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:66-80]()

---

## Training Configuration and Workflow

The integration uses LLaMA-Factory's standard CLI but requires specific environment setups and YAML parameters.

### Configuration Parameters

| Parameter | Location | Description |
|-----------|----------|-------------|
| `use_kt` | Train YAML | Enables the KTransformers backend for the training session [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:145](). |
| `kt_config` | Train YAML | Path to the optimization rule (e.g., expert placement and backend selection) [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:145](). |
| `config_file` | Accelerate Launch | Path to specialized accelerate configs like `fsdp2_kt_int8.yaml` [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:107-110](). |

### Execution Workflow

1. **Environment Initialization**: Install `ktransformers[sft]` which provides the patched `accelerate-kt` and `transformers-kt` [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:63-69]().
2. **Model Loading**: Use `KTrainer` to load the model. It uses the `kt_optimize_rule` to place Attention on GPU and MoE on CPU [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:87-88]().
3. **Training**: Launch via `accelerate launch` with the KT-specific config file [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:107-110]().
4. **Adapter Management**: The resulting LoRA adapter is saved normally and can be loaded for inference using the `kt-kernel` backend [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:149-153]().

**Sources:** [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:102-145](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:81-90]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/Kimi-K2.5.md](doc/en/Kimi-K2.5.md)
- [doc/en/MiniMax-M2.5.md](doc/en/MiniMax-M2.5.md)
- [doc/en/Qwen3.5.md](doc/en/Qwen3.5.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md](doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md](doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md)
- [doc/en/SFT/injection_tutorial.md](doc/en/SFT/injection_tutorial.md)
- [doc/en/SFT_Installation_Guide_KimiK2.5.md](doc/en/SFT_Installation_Guide_KimiK2.5.md)
- [doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md](doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md)
- [doc/en/kt-kernel/kt-kernel_intro.md](doc/en/kt-kernel/kt-kernel_intro.md)

</details>



## Purpose and Scope

This document describes the YAML configuration system for fine-tuning models using `kt-sft` with LLaMA-Factory integration. It covers the dual-level configuration structure, the `use_kt` parameter, `kt_optimize_rule` syntax, and resource allocation strategies for heterogeneous CPU-GPU training. 

KTransformers enables fine-tuning ultra-large MoE models (like DeepSeek-V3 671B) on consumer hardware (e.g., 2–4 RTX 4090s) by offloading expert computation to the CPU while keeping Attention and LoRA parameters on the GPU [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:20-28]().

## Configuration Structure

Training configuration in `kt-sft` uses a two-level YAML system:

1.  **Main Training Configuration**: A LLaMA-Factory-compatible YAML file that specifies model paths, datasets, training hyperparameters, and KTransformers-specific activation flags [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:122-132]().
2.  **Optimization Rule Configuration**: A KTransformers-specific YAML file (`kt_optimize_rule`) that defines operator placement (CPU/GPU) and backend selection (AMX/llamafile) [doc/en/SFT/injection_tutorial.md:18-31]().

```mermaid
graph TB
    subgraph "Natural Language / Config Space"
        MainConfig["Main Training YAML<br/>(e.g., kimik2_lora_sft_kt.yaml)"]
        OptRule["Optimization Rule YAML<br/>(e.g., DeepSeek-V3-Chat.yaml)"]
    end

    subgraph "Code Entity Space"
        CLI["llamafactory-cli train"]
        KTrainer["KTrainer class<br/>(Custom Trainer)"]
        Inject["BaseInjectedModule<br/>(Injection System)"]
        LORA["KTransformersLinearLora<br/>(LoRA + KT Operator)"]
    end
    
    MainConfig --> CLI
    MainConfig -- "kt_optimize_rule" --> OptRule
    CLI --> KTrainer
    OptRule --> Inject
    KTrainer --> Inject
    Inject --> LORA
```
**Sources**: [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:122-132](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:51-58](), [doc/en/SFT/injection_tutorial.md:18-31]()

## Main Training Configuration

### Configuration Sections

The training YAML is passed to `llamafactory-cli train`. Key sections include:

```yaml
### model
model_name_or_path: /path/to/model_bf16
trust_remote_code: true

### method
stage: sft
finetuning_type: lora
bf16: true

### ktransformers
use_kt: true
kt_optimize_rule: examples/optimize_rules/DeepSeek-V3-Chat.yaml
cpu_infer: 32
chunk_size: 8192
```

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `model_name_or_path` | string | Path to model. **Must be BF16 format** for `kt-sft` training [doc/en/SFT/SFT_Installation_Guide_KimiK2.5.md:101-102](). |
| `finetuning_type` | string | Set to `"lora"` to enable `KTransformersLinearLora` injection [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-56](). |
| `use_kt` | boolean | Set to `true` to activate the KTransformers backend [doc/en/SFT/SFT_Installation_Guide_KimiK2.5.md:127](). |
| `kt_optimize_rule` | string | Path to the YAML defining operator replacement rules [doc/en/SFT/SFT_Installation_Guide_KimiK2.5.md:128](). |
| `cpu_infer` | int | Number of CPU threads for expert computation [doc/en/SFT/SFT_Installation_Guide_KimiK2.5.md:129](). |

**Sources**: [doc/en/SFT/SFT_Installation_Guide_KimiK2.5.md:122-131](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-56]()

## Optimization Rule Configuration (`kt_optimize_rule`)

This YAML defines how KTransformers identifies modules in the PyTorch graph and replaces them with optimized heterogeneous operators.

### Rule Syntax
Rules use a `match` and `replace` pattern:
- **match**: Uses `name` (regex) or `class` to identify target modules [doc/en/SFT/injection_tutorial.md:21-23]().
- **replace**: Specifies the `class` of the replacement operator and its `kwargs` [doc/en/SFT/injection_tutorial.md:24-29]().
- **recursive**: Whether to inject submodules (default `True`). Set to `False` for MoE experts to prevent deep injection into individual expert linear layers [doc/en/SFT/injection_tutorial.md:30-40]().

### Operator Placement and Backends

| Component | Target Name Regex | Replacement Class | Device/Backend |
| :--- | :--- | :--- | :--- |
| **Attention** | `^model\.layers\..*\.self_attn$` | `KDeepseekV2Attention` | `cuda:0` (MLA implementation) [doc/en/SFT/injection_tutorial.md:94-99]() |
| **MoE Experts** | `^model\.layers\..*\.mlp\.experts$` | `KTransformersExperts` | `cpu` (using `AMXBF16` or `llamafile`) [doc/en/SFT/injection_tutorial.md:109-114]() |
| **Linear** | `^model\.layers\..*\.mlp\.(gate\|up\|down)_proj$` | `KTransformersLinear` | `cuda:0` (Marlin or Torch backend) [doc/en/SFT/injection_tutorial.md:121-125]() |

```mermaid
graph LR
    subgraph "Injection Logic (BaseInjectedModule)"
        Match["match: name regex"]
        Replace["replace: class + kwargs"]
    end

    subgraph "Operator Entities"
        KTE["KTransformersExperts<br/>(MoE Wrapper)"]
        KTA["KDeepseekV2Attention<br/>(MLA Wrapper)"]
        KTL["KTransformersLinearLora<br/>(Training Linear)"]
    end

    Match --> Replace
    Replace -- "Injects" --> KTE
    Replace -- "Injects" --> KTA
    Replace -- "Injects" --> KTL
```
**Sources**: [doc/en/SFT/injection_tutorial.md:63-79](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-56]()

## Resource Allocation and Placement

### Multi-GPU Training
To lower per-GPU memory peaks, `kt-sft` uses **model parallelism + explicit placement** instead of standard `DataParallel` [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:83-84]().

- **KTrainer**: A custom trainer that overrides `.to(device)` to honor the YAML placement rules, constructing layers directly on the target GPU [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:87-88]().
- **Gradient Aggregation**: Gradients from layers on different GPUs are aggregated for the optimizer update [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:83-85]().

### CPU Memory and Backends
- **MoE Offloading**: Sparse MoE parts are executed on the CPU, while Attention compute and KV cache reside on the GPU [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:49-50]().
- **Backward Pass**: $W^\top$ (weight transposes) are precomputed and cached at load time to reduce runtime overhead. Intermediate activations are also cached for reuse in backward passes [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:76-79]().
- **Backends**: Supported backends for training include `AMX (INT8/BF16)` and `llamafile` [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:77-78]().

### Performance Comparison (DeepSeek-V3 671B)
| Backend | Hardware | Peak GPU Memory | Throughput |
| :--- | :--- | :--- | :--- |
| HuggingFace | Theoretical | 1400 GB | N/A (Out of Memory) |
| **KTransformers** | 2-4x RTX 4090 | **70 GB** | **40.35 token/s** |

**Sources**: [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:30-37](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:30-37]()

## Summary of Configuration Flow

1.  **Set Environment**: Export `USE_KT=1` to activate the KTransformers trainer [doc/en/SFT/SFT_Installation_Guide_KimiK2.5.md:151]().
2.  **Define Training Params**: Set `use_kt: true` and specify `kt_optimize_rule` in the main YAML [doc/en/SFT/SFT_Installation_Guide_KimiK2.5.md:122-132]().
3.  **Define Injection Rules**: Map model submodules to `KTransformers` operators and assign devices (e.g., `cpu` for MoE, `cuda:x` for Attention) in the optimization rule YAML [doc/en/SFT/injection_tutorial.md:89-114]().
4.  **Execute**: Run `llamafactory-cli train <config>.yaml` [doc/en/SFT/SFT_Installation_Guide_KimiK2.5.md:151]().

**Sources**: [doc/en/SFT/SFT_Installation_Guide_KimiK2.5.md:122-151](), [doc/en/SFT/injection_tutorial.md:89-114]()

---

# Page: LoRA Adapter Management

# LoRA Adapter Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/Kimi-K2.5.md](doc/en/Kimi-K2.5.md)
- [doc/en/MiniMax-M2.5.md](doc/en/MiniMax-M2.5.md)
- [doc/en/Qwen3.5.md](doc/en/Qwen3.5.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md](doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md](doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md)
- [doc/en/SFT/injection_tutorial.md](doc/en/SFT/injection_tutorial.md)
- [doc/en/SFT_Installation_Guide_KimiK2.5.md](doc/en/SFT_Installation_Guide_KimiK2.5.md)
- [doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md](doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md)
- [doc/en/kt-kernel/kt-kernel_intro.md](doc/en/kt-kernel/kt-kernel_intro.md)

</details>



## Purpose and Scope

This page covers the management of LoRA (Low-Rank Adaptation) adapters after training with the `kt-sft` module. It documents the conversion, storage, and serving workflows for LoRA adapters trained using LLaMA-Factory with KTransformers backend. The system supports heterogeneous execution where base model experts are offloaded to CPU while LoRA parameters and attention remain on the GPU for efficient inference of ultra-large MoE models [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:24-28]().

---

## LoRA Adapter Lifecycle

The complete lifecycle of a LoRA adapter in KTransformers involves three main stages: training, conversion, and serving. In the `kt-sft` framework, `KTransformersLinearLora` [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-56]() is the key entity that bridges KTransformers' high-performance kernels with PEFT's trainable parameters.

```mermaid
graph LR
    subgraph "Training Stage (kt-sft)"
        LF["LlamaFactory + KTransformers<br/>use_kt=1"]
        TrainYAML["Training YAML<br/>kt_optimize_rule"]
        KTLL["KTransformersLinearLora<br/>Inherits LoraLayer"]
    end
    
    subgraph "Training Output"
        LoRAOutput["LoRA Adapter<br/>output_dir/<br/>adapter_model.safetensors<br/>adapter_config.json"]
        BaseModel["Base Model<br/>BF16 weights"]
    end
    
    subgraph "Conversion Stage"
        ConvertLora["convert_lora.py<br/>--base_path<br/>--lora_path<br/>--output_path"]
        ConvertWeights["convert_cpu_weights.py<br/>(optional)<br/>--quant_method int8"]
    end
    
    subgraph "Serving Stage (kt-kernel)"
        SGLang["SGLang Server<br/>--enable-lora<br/>--lora-paths<br/>--lora-backend triton"]
        API["OpenAI API<br/>/v1/chat/completions<br/>model: lora1"]
    end
    
    TrainYAML --> LF
    LF --> KTLL
    KTLL --> LoRAOutput
    LF --> BaseModel
    
    LoRAOutput --> ConvertLora
    BaseModel --> ConvertLora
    BaseModel --> ConvertWeights
    
    ConvertLora --> SGLang
    ConvertWeights --> SGLang
    BaseModel --> SGLang
    
    SGLang --> API
```

**Adapter Lifecycle Stages**

Sources: [doc/en/SFT_Installation_Guide_KimiK2.5.md:7-9](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-56]()

---

## Post-Training Adapter Structure

After training with LlamaFactory, the LoRA adapter is saved to the directory specified by `output_dir` [doc/en/SFT_Installation_Guide_KimiK2.5.md:120-134](). During training, `KTransformersLinearLora` replaces original `KTransformersLinear` layers (Q/K/V/O), preserving KT optimizations while enabling LoRA trainability [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-57]().

### Directory Structure

```
output_dir/
├── adapter_config.json          # LoRA configuration (rank, alpha, target_modules)
├── adapter_model.safetensors    # LoRA weights (matrices A and B)
├── trainer_state.json           # Training loss and metrics
└── training_args.bin            # Binary training arguments
```

### Code Entity Association

| Natural Language Concept | Code Entity (Class/File) | Role |
| :--- | :--- | :--- |
| **LoRA Layer Injection** | `KTransformersLinearLora` [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-56]() | Coexists KT fast paths (`prefill_linear`) with LoRA parameters (`lora_A/B`) |
| **Injection Base** | `BaseInjectedModule` [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-56]() | Base class for operator injection system |
| **Training Orchestrator** | `KTrainer` [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:87-88]() | Takes over device placement to prevent OOM on multi-GPU setups |

Sources: [doc/en/SFT_Installation_Guide_KimiK2.5.md:150-154](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-88]()

---

## Converting LoRA Adapters for Serving

LoRA adapters trained with `kt-sft` must be converted to be compatible with the SGLang inference backend. The conversion script `convert_lora.py` prepares the weights for high-performance serving [doc/en/SFT_Installation_Guide_KimiK2.5.md:177-184]().

### Conversion Script Usage

```bash
python ktransformers/kt-kernel/scripts/convert_lora.py \
  --base_path /path/to/base-model \
  --lora_path /path/to/llamafactory/output_dir \
  --output_path /path/to/lora_converted
```

### Data Flow Diagram: LoRA Conversion

```mermaid
graph TD
    subgraph "Input Space"
        B_PTH["Base Path<br/>BF16 Weights"]
        L_PTH["LoRA Path<br/>adapter_model.safetensors"]
    end
    
    subgraph "convert_lora.py Logic"
        MAP["Map PEFT Tensors<br/>to SGLang Format"]
        VLD["Validate Rank/Alpha<br/>Consistency"]
        EXP["Export SGLang-compatible<br/>SafeTensors"]
    end
    
    subgraph "Output Space"
        SGL_L["Converted Adapter<br/>sglang_lora.safetensors"]
    end
    
    B_PTH --> MAP
    L_PTH --> MAP
    MAP --> VLD
    VLD --> EXP
    EXP --> SGL_L
```

Sources: [doc/en/SFT_Installation_Guide_KimiK2.5.md:180-184]()

---

## Converting Base Model Weights (Optional)

To reduce CPU memory consumption during serving, base model weights can be quantized to INT8 or INT4 using `convert_cpu_weights.py` [doc/en/SFT_Installation_Guide_KimiK2.5.md:186-194](). This is particularly critical for ultra-large models like Kimi-K2.5 or DeepSeek-V3.2 where experts are offloaded to CPU [doc/en/Kimi-K2.5.md:3](), [doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md:3]().

### Weight Conversion Script

```bash
python ktransformers/kt-kernel/scripts/convert_cpu_weights.py \
  --input-path /path/to/base-model \
  --output /path/to/output-dir \
  --quant-method int4 \
  --cpuinfer-threads 60
```

### Precision vs. Memory Footprint (Example: DeepSeek-V3.2 / Kimi-K2.5)

| Precision | Format | CPU RAM Required | Note |
| :--- | :--- | :--- | :--- |
| **BF16** | Native | ~1.3 TB | Required for SFT training [doc/en/SFT_Installation_Guide_KimiK2.5.md:101]() |
| **INT8** | Quantized | ~600 GB | Recommended for serving [doc/en/SFT_Installation_Guide_KimiK2.5.md:38]() |
| **INT4** | AMXINT4 | ~350 GB | Minimum config for MoE experts [doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md:18-20]() |

Sources: [doc/en/SFT_Installation_Guide_KimiK2.5.md:186-199](), [doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md:74-82]()

---

## Serving with LoRA Adapters

Serving is handled by `sglang-kt` (the kvcache-ai fork of SGLang) [doc/en/Kimi-K2.5.md:35-43](). The server supports heterogeneous execution where the base model experts run on CPU while LoRA and Attention run on GPU [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:49-51]().

### Launch Command Example

```bash
python -m sglang.launch_server \
  --enable-lora \
  --lora-paths lora1=/path/to/lora_converted \
  --lora-backend triton \
  --model-path /path/to/base-model \
  --kt-weight-path /path/to/base-model-int8/int8 \
  --kt-method RAWINT4 \
  --kt-cpuinfer 96
```

### LoRA Parameter Reference

| Parameter | Code/CLI Symbol | Description |
| :--- | :--- | :--- |
| **Enable LoRA** | `--enable-lora` | Activates the LoRA serving subsystem in SGLang [doc/en/SFT_Installation_Guide_KimiK2.5.md:208]() |
| **Adapter Map** | `--lora-paths` | Key-value pairs of `adapter_name=path` [doc/en/SFT_Installation_Guide_KimiK2.5.md:209]() |
| **Backend** | `--lora-backend` | Selects the kernel for LoRA (typically `triton`) [doc/en/SFT_Installation_Guide_KimiK2.5.md:210]() |
| **CPU Weights** | `--kt-weight-path` | Path to the INT8/INT4 experts for CPU offloading [doc/en/SFT_Installation_Guide_KimiK2.5.md:215]() |

Sources: [doc/en/SFT_Installation_Guide_KimiK2.5.md:207-216](), [doc/en/Kimi-K2.5.md:76-85]()

---

## Verification and Testing

### Quick Sanity Check (LlamaFactory)

Before full deployment, use the `llamafactory-cli chat` command with the KTransformers backend to verify the adapter's correctness and reproducibility [doc/en/SFT_Installation_Guide_KimiK2.5.md:156-172]().

```bash
llamafactory-cli chat examples/inference/kimik2_lora_sft_kt.yaml
```

**Requirements for Verification YAML:**
- `adapter_name_or_path`: Points to the training output directory [doc/en/SFT_Installation_Guide_KimiK2.5.md:139]()
- `infer_backend: ktransformers`: Uses the optimized KT kernel for verification [doc/en/SFT_Installation_Guide_KimiK2.5.md:140]()
- `use_kt: true`: Enables heterogeneous CPU/GPU logic [doc/en/SFT_Installation_Guide_KimiK2.5.md:141]()

Sources: [doc/en/SFT_Installation_Guide_KimiK2.5.md:156-173]()

---

# Page: DPO Training

# DPO Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/SFT/DPO_tutorial.md](doc/en/SFT/DPO_tutorial.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md](doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md](doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md)
- [doc/en/SFT/injection_tutorial.md](doc/en/SFT/injection_tutorial.md)
- [doc/en/kt-kernel/kt-kernel_intro.md](doc/en/kt-kernel/kt-kernel_intro.md)

</details>



Direct Preference Optimization (DPO) is a stable and efficient method for aligning large language models with human preferences. Within the KTransformers framework, DPO training is integrated via **LLaMA-Factory**, leveraging the **kt-sft** module to enable fine-tuning of ultra-large Mixture-of-Experts (MoE) models (e.g., DeepSeek-V3 671B) on consumer-grade hardware like 2–4 RTX 4090 GPUs [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:20-24]().

## Overview and Architecture

The DPO workflow uses LLaMA-Factory as the orchestration layer for data processing, training scheduling, and LoRA injection, while KTransformers serves as a pluggable high-performance backend [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:24-26]().

### Data and Logic Flow
In DPO training, the system processes preference pairs (chosen vs. rejected responses). The **kt-sft** backend optimizes this by offloading heavyweight MoE experts to the CPU while keeping the Attention mechanism and active LoRA adapters on the GPU [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:49-51]().

**System Data Flow for DPO Training:**

```mermaid
graph TD
    subgraph "Natural Language Space (LLaMA-Factory)"
        A["Dataset (e.g., dpo_en_demo)"] --> B["Preference Pairs"]
        B --> C["DPO Loss (sigmoid/orpo/simpo)"]
    end

    subgraph "Code Entity Space (kt-sft)"
        C --> D["KTrainer"]
        D --> E["BaseInjectedModule"]
        E --> F["KTransformersLinearLora"]
        E --> G["KSFTExpertsCPU"]
    end

    subgraph "Hardware Allocation"
        F --> H["GPU (Attention + LoRA)"]
        G --> I["CPU (MoE Experts via AMX/llamafile)"]
    end
```
Sources: [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:24-26](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-58](), [doc/en/SFT/DPO_tutorial.md:92-93]()

## Installation

DPO training requires both the LLaMA-Factory environment and the KTransformers SFT components.

1.  **Environment Setup**: Create a Conda environment with Python 3.11+ and necessary CUDA runtimes [doc/en/SFT/DPO_tutorial.md:9-13]().
2.  **LLaMA-Factory**: Clone and install the framework with metrics support [doc/en/SFT/DPO_tutorial.md:18-21]().
3.  **KTransformers**: Install via pre-built wheels or from source using the `kt-sft` directory [doc/en/SFT/DPO_tutorial.md:25-43]().
4.  **Flash Attention**: Required for optimized attention performance [doc/en/SFT/DPO_tutorial.md:45-53]().

Sources: [doc/en/SFT/DPO_tutorial.md:7-60]()

## Training Configuration

DPO training is configured via a YAML file. Key parameters include the training stage, preference loss type, and KTransformers-specific optimization rules.

### Key YAML Parameters
| Parameter | Description | Example Value |
| :--- | :--- | :--- |
| `stage` | Training stage for DPO | `dpo` |
| `finetuning_type` | Use LoRA for parameter efficiency | `lora` |
| `pref_loss` | Preference loss function | `sigmoid`, `orpo`, or `simpo` |
| `use_kt` | Enable KTransformers backend | `true` |
| `kt_optimize_rule` | Path to the injection rule YAML | `DeepSeek-V2-Lite-Chat-sft-amx.yaml` |

Sources: [doc/en/SFT/DPO_tutorial.md:81-129]()

### Example Configuration Snippet
To initiate DPO training for a model like DeepSeek-V2-Lite, use the following command:
`USE_KT=1 llamafactory-cli train examples/train_lora/deepseek2_lora_dpo_kt.yaml` [doc/en/SFT/DPO_tutorial.md:70-70]().

## Implementation Details

### Operator Injection for DPO
KTransformers uses a specialized class, `KTransformersLinearLora`, which inherits from both `KTransformersLinear` and `LoraLayer` [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-56](). This allows the model to use high-performance KT kernels while maintaining the ability to train LoRA weights during the DPO process.

**Class Inheritance and Injection Diagram:**

```mermaid
classDiagram
    class LoraLayer {
        +lora_A
        +lora_B
    }
    class KTransformersLinear {
        +prefill_linear()
        +generate_linear()
    }
    class KTransformersLinearLora {
        +forward()
    }
    class BaseInjectedModule {
        +inject()
    }

    LoraLayer <|-- KTransformersLinearLora
    KTransformersLinear <|-- KTransformersLinearLora
    BaseInjectedModule ..> KTransformersLinearLora : "Injects into Model"
    
    note for KTransformersLinearLora "Handles both KT optimized paths\nand trainable LoRA matrices"
```
Sources: [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-62](), [doc/en/SFT/injection_tutorial.md:19-31]()

### MoE Optimization
For MoE layers, `KSFTExpertsCPU` (referenced as `KExpertsCPU` in injection rules) encapsulates expert computation as a differentiable black-box operator [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:68-71](). This is critical for DPO as it requires calculating gradients through the sparse MoE structure on the CPU. The backend uses precomputed weight transposes ($W^\top$) to accelerate the backward pass and caches intermediate activations to reduce recomputation [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:76-79]().

## Inference with DPO Adapters
After training, the resulting LoRA adapters can be loaded for inference using the same `kt_optimize_rule` used during training. The `infer_backend` should be set to `ktransformers` in the inference YAML to leverage the optimized CPU/GPU heterogeneous serving [doc/en/SFT/DPO_tutorial.md:135-147]().

Sources: [doc/en/SFT/DPO_tutorial.md:133-147]()

---

# Page: Inference Serving

# Inference Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/README.md](doc/README.md)
- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/en/DeepseekR1_V3_tutorial.md](doc/en/DeepseekR1_V3_tutorial.md)
- [doc/en/FAQ.md](doc/en/FAQ.md)
- [doc/en/balance-serve.md](doc/en/balance-serve.md)
- [doc/en/fp8_kernel.md](doc/en/fp8_kernel.md)
- [doc/en/install.md](doc/en/install.md)
- [doc/en/llama4.md](doc/en/llama4.md)
- [doc/zh/DeepseekR1_V3_tutorial_zh.md](doc/zh/DeepseekR1_V3_tutorial_zh.md)

</details>



This page documents the inference serving infrastructure in KTransformers. It covers server architecture, backend types, request processing pipelines, and deployment configurations for production serving of large language models using CPU-GPU heterogeneous computing.

For detailed information on specific serving features, see:
- Multi-concurrency implementation: [balance_serve Multi-Concurrency](#6.1)
- KV cache management: [Prefix Cache System](#6.2)
- Distributed inference: [Multi-GPU Inference](#6.3)
- Optimization guidelines: [Performance Tuning](#6.4)
- Long context support: [Long Context Inference](#6.5)

For integration with the SGLang serving framework, see [SGLang Integration](#4.3).

## Architecture Overview

### Three-Layer Serving Architecture

KTransformers implements a three-layer serving architecture designed to handle concurrent inference requests by offloading heavy Mixture-of-Experts (MoE) computations to the CPU while keeping attention and "hot" experts on the GPU.

```mermaid
graph TB
    subgraph "Layer_1_Server[Layer 1: Server Layer]"
        MainPy["ktransformers/server/main.py"]
        APIEndpoint["/v1/chat/completions<br/>/v1/completions"]
        RESTHandler["FastAPI Request Handler"]
    end
    
    subgraph "Layer_2_Scheduler[Layer 2: Scheduler Layer]"
        RequestQueue["Request Queue<br/>FCFS ordering"]
        ContinuousBatcher["Continuous Batcher<br/>form_batch()"]
        KVCacheAlloc["KV Cache Allocator<br/>allocate_kv_slots()"]
        ThreeLayerCache["3-Layer Cache<br/>GPU/CPU/Disk"]
    end
    
    subgraph "Layer_3_Engine[Layer 3: Inference Engine]"
        BackendSwitch{"backend_type param"}
        KTBackend["ktransformers backend<br/>Single request"]
        BSBackend["balance_serve backend<br/>Multi-concurrent"]
        
        GPUOps["GPU Operators<br/>FlashInfer attention<br/>Hot experts"]
        CPUOps["CPU Operators<br/>kt-kernel MoE<br/>CPUInfer threads"]
    end
    
    MainPy --> APIEndpoint
    APIEndpoint --> RESTHandler
    RESTHandler --> RequestQueue
    RequestQueue --> ContinuousBatcher
    ContinuousBatcher --> KVCacheAlloc
    KVCacheAlloc --> ThreeLayerCache
    ThreeLayerCache --> BackendSwitch
    
    BackendSwitch -->|"--backend_type ktransformers"| KTBackend
    BackendSwitch -->|"--backend_type balance_serve"| BSBackend
    
    KTBackend --> GPUOps
    KTBackend --> CPUOps
    BSBackend --> GPUOps
    BSBackend --> CPUOps
```

**Sources:** [doc/en/balance-serve.md:20-26](), [doc/en/install.md:173-186]()

The architecture consists of:

1.  **Server Layer** ([ktransformers/server/main.py:1-150]()): Handles user requests and serves the OpenAI-compatible API.
2.  **Scheduler Layer**: Manages task scheduling and requests orchestration. Supports continuous batching by organizing queued requests into batches in a First-Come-First-Serve (FCFS) manner and sending them to the inference engine [doc/en/balance-serve.md:25-25]().
3.  **Inference Engine Layer**: Executes model inference using heterogeneous CPU-GPU computing via either `ktransformers` (single-concurrency) or `balance_serve` (multi-concurrency) backends.

## Server Entry Point

### Main Server Script

The main server entry point is `ktransformers/server/main.py`. This script:
- Parses command-line arguments.
- Initializes the model with operator injection rules from YAML files [doc/en/balance-serve.md:118-118]().
- Loads quantized weights from GGUF format or Safetensors [doc/en/balance-serve.md:116-117]().
- Creates the inference engine (either `ktransformers` or `balance_serve` backend).
- Exposes OpenAI-compatible API endpoints via FastAPI.

### Server Module Structure

```mermaid
graph TB
    MainPy["ktransformers/server/main.py<br/>Entry point and CLI argument parser"]
    
    ModelInit["Model Initialization"]
    YAMLRules["YAML Optimization Rules<br/>--optimize_config_path"]
    WeightLoad["Weight Loader<br/>--gguf_path directory"]
    
    EngineFactory{"Engine Factory"}
    KTEngine["KTransformers Engine<br/>Single-concurrency"]
    BSEngine["Balance Serve Engine<br/>Multi-concurrency<br/>C++ scheduler"]
    
    FastAPIServer["FastAPI Server<br/>--port parameter"]
    ChatEndpoint["/v1/chat/completions"]
    CompletionEndpoint["/v1/completions"]
    
    MainPy --> ModelInit
    ModelInit --> YAMLRules
    ModelInit --> WeightLoad
    ModelInit --> EngineFactory
    
    EngineFactory -->|"backend_type='ktransformers'"| KTEngine
    EngineFactory -->|"backend_type='balance_serve'"| BSEngine
    
    MainPy --> FastAPIServer
    FastAPIServer --> ChatEndpoint
    FastAPIServer --> CompletionEndpoint
    
    KTEngine -.-> ChatEndpoint
    BSEngine -.-> ChatEndpoint
```

**Sources:** [doc/en/install.md:176-186](), [doc/en/balance-serve.md:113-140]()

### Command-Line Parameters

| Parameter | Description | Default | Required |
| :--- | :--- | :--- | :--- |
| `--port` | HTTP server port | 10002 | No |
| `--model_path` | Path to model config directory (must be local path) | - | Yes |
| `--gguf_path` | Path to directory containing GGUF quantized weight files | - | Yes |
| `--optimize_config_path` | YAML file defining operator injection rules and device placement | - | Yes |
| `--backend_type` | Backend engine: `ktransformers` (single) or `balance_serve` (multi-concurrent) | `ktransformers` | No |
| `--cpu_infer` | Number of CPU worker threads for expert computation | - | Yes |
| `--max_new_tokens` | Maximum tokens to generate per request | 1024 | No |
| `--chunk_size` | Maximum tokens processed per engine run (chunked prefill) | 256 | No |
| `--cache_lens` | Total KV cache length allocated by scheduler (tokens) | 32768 | No |
| `--max_batch_size` | Maximum concurrent requests (balance_serve only) | 1 | No |
| `--force_think` | Force DeepSeek-R1 to output reasoning tokens | False | No |

**Important Constraints:**
- Since v0.2.4, `--model_path` **MUST** be a local directory containing configuration files; Hugging Face online links are not supported for the server [doc/en/balance-serve.md:136-136]().
- `--max_batch_size` is only supported by the `balance_serve` backend [doc/en/balance-serve.md:131-131]().

**Sources:** [doc/en/install.md:176-186](), [doc/en/balance-serve.md:113-140](), [doc/en/balance-serve.md:136-140]()

## Backend Types

KTransformers supports two backend engines with different concurrency models:

### ktransformers Backend (Single-Concurrency)

The original single-request-at-a-time backend suitable for:
- Interactive single-user scenarios (e.g., `local_chat.py`).
- Development and debugging.
- Maximum per-request throughput with minimal latency for one user.

**Invocation:** `--backend_type ktransformers` [doc/en/balance-serve.md:134-134]()

### balance_serve Backend (Multi-Concurrency)

Introduced in v0.2.4, this backend supports high-performance asynchronous concurrent scheduling implemented in C++ [doc/en/balance-serve.md:6-7]().

**Key Features:**
- **Continuous Batching**: Organizes queued requests into batches in an FCFS manner [doc/en/balance-serve.md:25-25]().
- **Chunked Prefill**: Breaks large prompts into chunks for incremental processing [doc/en/balance-serve.md:24-24]().
- **Variable Batch Size CUDA Graph**: Implemented via `custom_flashinfer` to reduce memory and padding overhead [doc/en/balance-serve.md:17-17]().
- **Throughput Gains**: Improved overall throughput by approximately 130% under 4-way concurrency in benchmarks [doc/en/balance-serve.md:18-18]().

**Build Requirements:**
To enable `balance_serve`, users must set `USE_BALANCE_SERVE=1` during installation [doc/en/install.md:119-119]().

**Sources:** [doc/en/balance-serve.md:1-31](), [doc/en/balance-serve.md:113-141](), [doc/en/install.md:119-125]()

## Request Processing Flow

### Sequence Diagram: balance_serve Multi-Concurrency

```mermaid
sequenceDiagram
    participant Client
    participant MainPy["Server<br/>ktransformers/server/main.py"]
    participant Scheduler["C++ Scheduler<br/>csrc/ components"]
    participant Engine["Inference Engine<br/>balance_serve backend"]
    participant FlashInfer["GPU: FlashInfer Operators<br/>custom_flashinfer"]
    participant CPUInfer["CPU: CPUInfer Thread Pool<br/>kt-kernel workers"]
    participant KVCache["KV Cache Manager<br/>3-layer GPU/CPU/Disk"]
    
    Client->>MainPy: POST /v1/chat/completions
    MainPy->>Scheduler: enqueue_request(messages, temperature, top_p)
    
    Note over Scheduler,KVCache: Prefill Phase (Chunked)
    Scheduler->>Scheduler: form_batch(max_batch_size=4)
    Scheduler->>KVCache: allocate_kv_slots(batch_size * max_new_tokens)
    
    loop For each chunk_size=256 tokens
        Scheduler->>Engine: run_prefill(batch, chunk_size)
        Engine->>FlashInfer: mla_attention(chunk, compressed_kv)
        FlashInfer->>KVCache: store_compressed_kv()
        Engine->>CPUInfer: compute_moe_experts()
        CPUInfer-->>Engine: expert_outputs
        Engine-->>Scheduler: chunk_complete
    end
    
    Note over Scheduler,KVCache: Decode Phase (Auto-regressive)
    loop Until EOS or max_new_tokens
        Scheduler->>Engine: run_decode(batch)
        Engine->>KVCache: fetch_kv(position_ids)
        Engine->>FlashInfer: attention_with_kv_cache()
        Engine->>CPUInfer: route_to_experts()
        CPUInfer-->>Engine: expert_results
        Engine->>KVCache: append_new_kv()
        Engine-->>Scheduler: generated_token_batch
        Scheduler-->>MainPy: stream_tokens
        MainPy-->>Client: SSE: data: {"choices": [...]}
    end
    
    Scheduler->>KVCache: release_slots(request_id)
    MainPy-->>Client: SSE: data: [DONE]
```

**Sources:** [doc/en/balance-serve.md:20-26](), [doc/en/balance-serve.md:7-8](), [doc/en/balance-serve.md:16-17]()

## Key Serving Concepts

### Continuous Batching
The scheduler manages task scheduling and request orchestration by organizing queued requests into batches in a First-Come-First-Serve (FCFS) manner and sending them to the inference engine [doc/en/balance-serve.md:25-25]().

### Chunked Prefill
The inference engine supports chunked prefill, allowing large prompts to be processed in segments defined by `--chunk_size` [doc/en/balance-serve.md:24-24](), [doc/en/balance-serve.md:132-132]().

### 3-Layer Prefix Cache
KTransformers supports prefix cache reuse using a 3-layer scheme (GPU-CPU-Disk) [README.md:37-37]().
- **GPU**: Highest performance, lowest capacity.
- **CPU**: Medium performance, large capacity.
- **Disk**: High capacity, used for long-term storage.

For configuration details, see [Prefix Cache System](#6.2).

## Launching an Inference Server

### Multi-Concurrency Server (balance_serve Backend)

For production deployments with concurrent request handling:

```bash
# Install dependencies
sudo apt install libtbb-dev libssl-dev libcurl4-openssl-dev libaio1 libaio-dev libfmt-dev libgflags-dev zlib1g-dev patchelf
# Build with balance_serve support
USE_BALANCE_SERVE=1 bash ./install.sh

# Run the server
python ktransformers/server/main.py \
  --port 10002 \
  --model_path /path/to/local_config_dir \
  --gguf_path /path/to/gguf_weights \
  --optimize_config_path ktransformers/optimize/optimize_rules/DeepSeek-V3-Chat-serve.yaml \
  --max_new_tokens 1024 \
  --cache_lens 32768 \
  --chunk_size 256 \
  --max_batch_size 4 \
  --backend_type balance_serve \
  --force_think
```

**Sources:** [doc/en/balance-serve.md:86-105](), [doc/en/balance-serve.md:113-124]()

## Model-Specific Configurations

### DeepSeek-R1 / V3
DeepSeek-R1 and V3 are supported on single (24GB VRAM) or multi-GPU setups.
- **Rule**: Use `DeepSeek-V3-Chat-serve.yaml` or `DeepSeek-V3-Chat-fp8-linear-ggml-experts-serve.yaml` for hybrid quantization [doc/zh/DeepseekR1_V3_tutorial_zh.md:139-139]().
- **Force Think**: Use `--force_think` to ensure R1 outputs reasoning tags [doc/en/balance-serve.md:137-137]().
- **Long Context**: Supports up to 139K context for R1 in 24GB VRAM using FP8 kernels [README.md:43-43]().

### LLaMA 4 (Experimental)
LLaMA 4 models (Scout 17B-16E and Maverick 17B-128E) are experimentally supported via the `support-llama4` branch using the `balance_serve` backend [doc/en/llama4.md:3-5]().
- **Requirement**: `transformers >= 4.51.0` [doc/en/llama4.md:125-125]().
- **Rule**: Use `Llama4-serve.yaml` [doc/en/llama4.md:95-95]().

### MiniMax-M2.5
MiniMax-M2.5 is supported with native FP8 precision and day-0 support [README.md:22-22]().

## Related Documentation

- **[balance_serve Multi-Concurrency](#6.1)**: Detailed scheduler implementation and continuous batching.
- **[Prefix Cache System](#6.2)**: 3-layer KV cache architecture.
- **[Multi-GPU Inference](#6.3)**: Layer distribution and transfer maps for distributed inference.
- **[Performance Tuning](#6.4)**: Optimization guidelines and benchmarking methodologies.
- **[Long Context Inference](#6.5)**: Support for 128K-1M tokens with sparse attention.

---

# Page: balance_serve Multi-Concurrency

# balance_serve Multi-Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/balance-serve.md](doc/en/balance-serve.md)
- [doc/en/fp8_kernel.md](doc/en/fp8_kernel.md)
- [doc/en/install.md](doc/en/install.md)
- [doc/en/llama4.md](doc/en/llama4.md)
- [doc/zh/DeepseekR1_V3_tutorial_zh.md](doc/zh/DeepseekR1_V3_tutorial_zh.md)

</details>



## Purpose and Scope

This document explains the `balance_serve` backend engine, the multi-concurrency inference system introduced in KTransformers v0.2.4. The `balance_serve` backend enables handling multiple concurrent inference requests through continuous batching, chunked prefill, and asynchronous C++ scheduling. It is specifically designed to optimize throughput for large models like DeepSeek-V3/R1 and LLaMA 4 by leveraging CPU-GPU heterogeneous resources.

Sources: [doc/en/balance-serve.md:1-42](), [doc/en/install.md:118-125](), [doc/en/llama4.md:1-5]()

## Architecture Overview

The `balance_serve` backend implements a three-layer architecture inspired by SGLang's scheduling framework, refactored with over 11,000 lines of code to support high-performance asynchronous execution.

### System Architecture Diagram
The following diagram maps the logical layers to the code entities and hardware execution paths.

```mermaid
graph TB
    subgraph "Layer 1: Server (Python)"
        Main["ktransformers/server/main.py<br/>Entry Point"]
        API["OpenAI-Compatible API<br/>POST /v1/chat/completions"]
        RequestHandler["Request Handler<br/>Enqueue & Response Streaming"]
    end
    
    subgraph "Layer 2: Scheduler (C++)"
        Queue["Request Queue<br/>/csrc/scheduler/ FIFO"]
        Batcher["Continuous Batcher<br/>max_batch_size requests"]
        KVManager["KV Cache Manager<br/>cache_lens total allocation"]
    end
    
    subgraph "Layer 3: Inference Engine (C++)"
        Prefill["Chunked Prefill<br/>chunk_size tokens/run"]
        Decode["Decode Phase<br/>Token-by-token generation"]
        FlashInfer["custom_flashinfer<br/>Variable Batch CUDA Graph"]
    end
    
    subgraph "Hardware Execution"
        GPU["GPU: MLA Attention<br/>FP8 Linear Kernels"]
        CPU["CPU: Expert Computation<br/>AMX/AVX via CPUInfer"]
    end
    
    Main --> API
    API --> RequestHandler
    RequestHandler --> Queue
    Queue --> Batcher
    Batcher --> KVManager
    KVManager --> Prefill
    Prefill --> Decode
    
    Prefill --> FlashInfer
    Decode --> FlashInfer
    
    FlashInfer --> GPU
    FlashInfer --> CPU
    
    GPU --> RequestHandler
    CPU --> RequestHandler
```

**Three-Layer Responsibilities:**

| Layer | Component | Responsibility | Implementation |
|-------|-----------|---------------|----------------|
| **Server** | `ktransformers.server` | Handles user requests and serves the OpenAI-compatible API | Python [doc/en/balance-serve.md:23-23]() |
| **Scheduler** | `Scheduler` | Manages task scheduling, request orchestration, and continuous batching | C++ [doc/en/balance-serve.md:25-25]() |
| **Inference Engine** | `Inference Engine` | Executes model inference and supports chunked prefill | C++ [doc/en/balance-serve.md:24-24]() |

Sources: [doc/en/balance-serve.md:20-26](), [doc/en/balance-serve.md:40-42]()

## Key Features

### Continuous Batching
The scheduler organizes queued requests into batches in a First-Come-First-Served (FCFS) manner. This allows the engine to process new requests (prefill) while simultaneously generating tokens for existing requests (decode).

**Batching Constraints:**
- **`--max_batch_size`**: Maximum number of requests (prefill + decode) processed in a single run. [doc/en/balance-serve.md:131-131]()
- **`--cache_lens`**: Total length of KV cache allocated by the scheduler. All requests share this space. [doc/en/balance-serve.md:130-130]()
- **Space Management**: KV cache space is released immediately after a request completes. [doc/en/balance-serve.md:133-133]()

Sources: [doc/en/balance-serve.md:7-8](), [doc/en/balance-serve.md:130-134]()

### Chunked Prefill
To prevent long prefill operations from blocking the generation (decode) of other requests, `balance_serve` uses chunked prefill.

| Parameter | Description | Recommended Value |
|-----------|-------------|-------------------|
| `--chunk_size` | Maximum number of tokens processed in a single engine run. | 256 [doc/en/balance-serve.md:121-121]() |

This mechanism ensures that the engine's execution time per step remains bounded, improving overall system responsiveness.

Sources: [doc/en/balance-serve.md:24-24](), [doc/en/balance-serve.md:132-132]()

### Variable Batch Size CUDA Graph
The backend utilizes `custom_flashinfer`, a specialized implementation based on the [FlashInfer](https://github.com/flashinfer-ai/flashinfer/) library.

- **Variable Batch Size**: Supports dynamic batch compositions without requiring fixed-size padding. [doc/en/balance-serve.md:17-17]()
- **Memory Efficiency**: Reduces memory overhead and padding waste. [doc/en/balance-serve.md:17-17]()
- **Performance**: Contributes to the ~130% throughput improvement observed in 4-way concurrency benchmarks. [doc/en/balance-serve.md:18-18]()

Sources: [doc/en/balance-serve.md:16-18](), [doc/en/balance-serve.md:39-40]()

## Implementation Details

### Code Entity Space Mapping
The following diagram bridges the natural language concepts to specific code entities in the `/csrc` and `ktransformers` directories.

```mermaid
graph LR
    subgraph "Natural Language Space"
        CB["Continuous Batching"]
        CP["Chunked Prefill"]
        VB["Variable Batch CUDA Graph"]
        ME["Multi-Concurrency Engine"]
    end

    subgraph "Code Entity Space"
        direction TB
        S_CPP["/csrc/ (Centralized C++ Code)"]
        FI["custom_flashinfer (Operator Library)"]
        BS["balance_serve (Backend Type)"]
        Main["ktransformers/server/main.py"]
    end

    CB -.-> S_CPP
    CP -.-> S_CPP
    VB -.-> FI
    ME -.-> BS
    BS -.-> Main
```

**Key Project Structure:**
- **`/csrc`**: Centralized location for all C/C++ code including the scheduler and engine. [doc/en/balance-serve.md:27-27]()
- **`custom_flashinfer`**: High-performance operator library integration based on flashinfer. [doc/en/balance-serve.md:39-39]()

Sources: [doc/en/balance-serve.md:27-28](), [doc/en/balance-serve.md:39-42]()

## Configuration and Deployment

### Command-Line Arguments
To use the multi-concurrency backend, the `--backend_type` must be set to `balance_serve`.

| Argument | Description | Usage Example |
|----------|-------------|---------------|
| `--backend_type` | Specifies the engine. `balance_serve` for multi-concurrency. | `balance_serve` |
| `--max_batch_size` | Max requests in one run. | `4` |
| `--cache_lens` | Total KV cache capacity (tokens). | `32768` |
| `--chunk_size` | Max tokens per engine step. | `256` |
| `--model_path` | Local directory containing model config. | `/path/to/config` |
| `--force_think` | Forces reasoning tags for DeepSeek-R1. | Flag |

Sources: [doc/en/balance-serve.md:114-138](), [doc/en/llama4.md:91-101]()

### Build and Installation
Enabling `balance_serve` requires specific build-time environment variables and system dependencies.

**System Dependencies:**
```bash
sudo apt install libtbb-dev libssl-dev libcurl4-openssl-dev libaio1 libaio-dev libfmt-dev libgflags-dev zlib1g-dev patchelf
```
Sources: [doc/en/balance-serve.md:86-88](), [doc/en/install.md:72-76]()

**Installation Commands:**
- **Single NUMA**: `USE_BALANCE_SERVE=1 bash ./install.sh` [doc/en/balance-serve.md:102-102]()
- **Dual NUMA**: `USE_BALANCE_SERVE=1 USE_NUMA=1 bash ./install.sh` [doc/en/balance-serve.md:104-104]()

Sources: [doc/en/balance-serve.md:86-105](), [doc/en/install.md:118-125]()

## Performance Benchmarks

The `balance_serve` backend significantly improves throughput by utilizing hardware more efficiently during concurrent requests.

| Platform | Configuration | Throughput (1 req) | Throughput (Multi) | Improvement |
|----------|---------------|-------------------|--------------------|-------------|
| Standard | 4-way concurrency | - | - | ~130% [doc/en/balance-serve.md:18-18]() |
| Xeon6 + MRDIMM-8800 | Multi-concurrent | 17 tokens/s | 40 tokens/s | ~2.35x [doc/en/balance-serve.md:19-19]() |

**Bottleneck Analysis:**
On high-performance CPU platforms (like Xeon6), the bottleneck has shifted from CPU expert computation to the GPU (e.g., 4090D), suggesting that more powerful GPUs could further unlock performance. [doc/en/balance-serve.md:19-19]()

Sources: [doc/en/balance-serve.md:18-19]()

## Supported Models
The `balance_serve` backend is the primary engine for:
- **DeepSeek-V3/R1**: Optimized via `DeepSeek-V3-Chat-serve.yaml`. [doc/en/balance-serve.md:118-118]()
- **LLaMA 4 (Experimental)**: Supported via the `support-llama4` branch and `Llama4-serve.yaml`. [doc/en/llama4.md:1-7](), [doc/en/llama4.md:95-100]()
- **Kimi-K2**: Native GGUF serving support. [doc/en/install.md:155-160]()

Sources: [doc/en/balance-serve.md:118-118](), [doc/en/llama4.md:1-7](), [doc/en/llama4.md:95-101](), [doc/en/install.md:155-160]()

---

# Page: Prefix Cache System

# Prefix Cache System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/prefix_cache.md](doc/en/prefix_cache.md)

</details>



**Purpose and Scope**: This page documents KTransformers' 3-layer prefix cache system, which stores and reuses KV (Key-Value) cache across GPU, CPU, and disk storage tiers. This system enables efficient serving with prefix reuse, particularly for long-context models and high-concurrency environments.

## Overview

The prefix cache system in KTransformers implements a hierarchical storage strategy for KV cache data. By distributing cache across three tiers, the system overcomes GPU VRAM limitations while maintaining high performance through intelligent migration.

**Key Benefits:**
- **Prefix Reuse**: Common prompt prefixes (e.g., system prompts, few-shot examples) are cached and reused across requests, saving prefill computation [doc/en/prefix_cache.md:1-3]().
- **Tiered Storage**: Hot cache entries stay in GPU memory, while cold entries move to CPU RAM or persistent disk storage [doc/en/prefix_cache.md:13-18]().
- **Scalability**: Supports massive context lengths by utilizing system RAM and NVMe storage [doc/en/prefix_cache.md:16-18]().

The system is integrated into the `balance_serve` multi-concurrency backend and utilizes **PhotonLibOS** for high-performance disk I/O [doc/en/prefix_cache.md:3-35]().

**Sources**: [doc/en/prefix_cache.md:1-40]()

## 3-Layer Cache Architecture

### Storage Tier Hierarchy

The system automatically manages the lifecycle of KV cache pages across the following hierarchy:

| Tier | Storage Medium | Configuration Parameter | Characteristics |
| :--- | :--- | :--- | :--- |
| **Tier 1** | GPU VRAM | `utilization_percentage` | Fastest access; used for active inference and hot prefixes. |
| **Tier 2** | CPU DRAM | `cpu_memory_size_GB` | Large capacity; stores warm prefixes evicted from GPU. |
| **Tier 3** | Disk (NVMe/SSD) | `disk_path` | Persistent; stores cold prefixes. Powered by PhotonLibOS. |

**Sources**: [doc/en/prefix_cache.md:13-18](), [doc/en/prefix_cache.md:37-39]()

### System Entity Map

The following diagram maps high-level prefix cache concepts to the underlying configuration parameters and the storage flow.

**Diagram: Prefix Cache Data Flow and Entities**
```mermaid
graph TB
    subgraph "Inference Request"
        Req["Request Prompt"]
        Matcher["Prefix Matcher"]
    end

    subgraph "Memory Hierarchy"
        direction TB
        GPU["GPU KV Cache"]
        CPU["CPU KV Cache Pool"]
        Disk["PhotonLibOS Disk Storage"]
    end

    subgraph "Configuration (config.yaml)"
        CfgPage["attn.page_size"]
        CfgChunk["attn.chunk_size"]
        CfgGpuOnly["kvc2.gpu_only"]
        CfgCPU["kvc2.cpu_memory_size_GB"]
        CfgDisk["kvc2.disk_path"]
    end

    Req --> Matcher
    Matcher -->|Lookup| GPU
    GPU -- "Evict" --> CPU
    CPU -- "Spill" --> Disk
    Disk -- "Load" --> CPU
    CPU -- "Promote" --> GPU

    CfgPage -.-> GPU
    CfgChunk -.-> GPU
    CfgGpuOnly -.-> Matcher
    CfgCPU -.-> CPU
    CfgDisk -.-> Disk
```

**Sources**: [doc/en/prefix_cache.md:7-18](), [doc/en/prefix_cache.md:37-39]()

## Configuration

The prefix cache is configured via `./ktransformers/configs/config.yaml`. To enable the 3-layer mode, `gpu_only` must be set to `false`.

### Parameters

| Section | Parameter | Default | Description |
| :--- | :--- | :--- | :--- |
| `attn` | `page_size` | 16 | Size of a page in KV Cache (tokens). [doc/en/prefix_cache.md:11]() |
| `attn` | `chunk_size` | 256 | Processing chunk size for prefill operations. [doc/en/prefix_cache.md:12]() |
| `kvc2` | `gpu_only` | false | Set to `false` to enable Disk + CPU + GPU storage. [doc/en/prefix_cache.md:14]() |
| `kvc2` | `utilization_percentage` | 1.0 | Target GPU memory utilization before eviction. [doc/en/prefix_cache.md:15]() |
| `kvc2` | `cpu_memory_size_GB` | 500 | Amount of CPU memory (GB) allocated for KV Cache. [doc/en/prefix_cache.md:16]() |
| `kvc2` | `disk_path` | - | Path to store KV Cache on disk. [doc/en/prefix_cache.md:17]() |

**Sources**: [doc/en/prefix_cache.md:7-18]()

## PhotonLibOS Integration

KTransformers integrates **PhotonLibOS** as a submodule to handle the persistent storage layer. This allows for high-throughput asynchronous disk operations, ensuring that spilling KV cache to disk does not block the main inference thread.

### Data Persistence Workflow

**Diagram: Disk Storage Interaction**
```mermaid
sequenceDiagram
    participant BS as "balance_serve"
    participant KVM as "KVCacheManager"
    participant PLOS as "PhotonLibOS"
    participant Disk as "disk_path"

    BS->>KVM: Prefill completed
    KVM->>KVM: Check CPU Pool capacity
    alt CPU Pool Full
        KVM->>PLOS: Async Write (Spill)
        PLOS->>Disk: Write .kvc files
    end
    
    Note over BS, Disk: On Cache Miss / Restart
    
    BS->>KVM: Request Prefix Match
    KVM->>PLOS: Async Read (Load)
    PLOS->>Disk: Read .kvc files
    KVM->>BS: Return KV Tensors
```

**Sources**: [doc/en/prefix_cache.md:22-26](), [doc/en/prefix_cache.md:37-39]()

## Setup and Enabling

### 1. Update Submodules
PhotonLibOS must be initialized before compilation to support the disk tier:
```bash
git submodule update --init --recursive
```
[doc/en/prefix_cache.md:22-26]()

### 2. Compilation
The prefix cache system is typically used with the `balance_serve` backend. Compilation requires specific flags:

- **Single NUMA**:
  ```bash
  USE_BALANCE_SERVE=1 bash ./install.sh
  ```
- **Dual NUMA (e.g., Dual CPUs, high RAM)**:
  ```bash
  USE_BALANCE_SERVE=1 USE_NUMA=1 bash ./install.sh
  ```
[doc/en/prefix_cache.md:30-35]()

## Maintenance and Limitations

### Cache Management
Currently, the system does not support an internal API for deleting specific KV cache entries. If the `disk_path` accumulates too much data, users must manually delete the `.kvc` files from the filesystem [doc/en/prefix_cache.md:37-39]().

### Hardware Recommendations
- **Disk Tier**: NVMe SSDs are highly recommended for the `disk_path` to ensure the latency of loading prefixes from disk remains acceptable.
- **CPU Tier**: Sufficient system RAM should be allocated via `cpu_memory_size_GB` to act as a buffer between GPU and Disk.

**Sources**: [doc/en/prefix_cache.md:13-18](), [doc/en/prefix_cache.md:37-39]()

---

# Page: Multi-GPU Inference

# Multi-GPU Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/assets/DeepSeek-on-KTransformers.png](doc/assets/DeepSeek-on-KTransformers.png)
- [doc/en/Docker.md](doc/en/Docker.md)
- [doc/en/deepseek-v2-injection.md](doc/en/deepseek-v2-injection.md)
- [doc/en/multi-gpu-tutorial.md](doc/en/multi-gpu-tutorial.md)

</details>



This page describes how to distribute model layers across multiple GPUs in KTransformers for improved inference performance. Multi-GPU inference enables running large models (e.g., DeepSeek-V3 671B parameters) by partitioning computation and memory across available GPU devices.

For general CPU-GPU heterogeneous architecture, see [CPU-GPU Heterogeneous Computing](#3.2). For optimizing expert placement and performance, see [Performance Tuning](#6.4). For YAML-based configuration syntax, see [Optimization Rules (YAML)](#10.1).

## Architecture Overview

Multi-GPU inference in KTransformers operates by distributing transformer layers across available GPU devices. The framework uses the `KDeepseekV2Model` operator to intercept layer outputs and transfer hidden states between GPUs according to a configured `transfer_map`.

### Layer Distribution Strategy

```mermaid
graph TB
    subgraph "InputProcessing"
        Tokens["Input Tokens"]
        Embed["Embedding Layer (cuda:0)"]
    end
    
    subgraph "GPU0 [cuda:0]"
        L0["Layer 0"]
        L1["Layer 1"]
        L2["..."]
        L29["Layer 29"]
    end
    
    subgraph "TransferOperation"
        T1["KDeepseekV2Model<br/>transfer_map: {30: 'cuda:1'}"]
    end
    
    subgraph "GPU1 [cuda:1]"
        L30["Layer 30"]
        L31["Layer 31"]
        L32["..."]
        L59["Layer 59"]
    end
    
    subgraph "OutputProcessing"
        Final["Final Layer Norm (cuda:1)"]
        LMHead["LM Head (cuda:1)"]
    end
    
    Tokens --> Embed
    Embed --> L0
    L0 --> L1
    L1 --> L2
    L2 --> L29
    L29 --> T1
    T1 --> L30
    L30 --> L31
    L31 --> L32
    L32 --> L59
    L59 --> Final
    Final --> LMHead
```

**Diagram: Layer Distribution Across Two GPUs**

The `transfer_map` dictionary specifies at which layer indices the hidden state should be transferred to a different GPU device. In the example above, layer 30 marks the boundary where computation moves from `cuda:0` to `cuda:1`.

Sources: [doc/en/multi-gpu-tutorial.md:4-16](), [doc/en/multi-gpu-tutorial.md:18-26]()

## Transfer Map Configuration

The `transfer_map` parameter in the `KDeepseekV2Model` operator controls inter-GPU data transfers. It maps layer indices to target GPU devices.

### Basic Transfer Map Syntax

```yaml
- match:
    name: "^model$"
  replace:
    class: "ktransformers.operators.models.KDeepseekV2Model"
    kwargs:
      transfer_map: 
        30: "cuda:1"
        45: "cuda:2"
        52: "cuda:3"
```

This configuration transfers hidden states to:
- `cuda:1` starting at layer 30
- `cuda:2` starting at layer 45  
- `cuda:3` starting at layer 52

### Transfer Map Semantics

| Layer Index | GPU Device | Explanation |
|-------------|------------|-------------|
| 0-29 | `cuda:0` | Default device (first GPU) |
| 30-44 | `cuda:1` | Transfer occurs at layer 30 |
| 45-51 | `cuda:2` | Transfer occurs at layer 45 |
| 52-59 | `cuda:3` | Transfer occurs at layer 52 |

The framework automatically inserts transfer operations between layers based on this mapping. Hidden state tensors are moved across devices as specified in the `KDeepseekV2Model` configuration.

Sources: [doc/en/multi-gpu-tutorial.md:16-26]()

## Device Allocation for Module Types

Each module type (attention, experts, linear layers) must be configured to output tensors on the appropriate GPU device. This is controlled via parameters like `out_device`, `generate_device`, and `prefill_device` in YAML injection rules.

### Module-Level Device Assignment

```mermaid
graph LR
    subgraph "Layers0to29 [cuda:0]"
        A0["KDeepseekV2Attention<br/>generate_device: cuda:0"]
        E0["KTransformersExperts<br/>generate_op: KExpertsCPU<br/>out_device: cuda:0"]
        L0["KTransformersLinear<br/>generate_device: cuda:0"]
    end
    
    subgraph "Layers30to59 [cuda:1]"
        A1["KDeepseekV2Attention<br/>generate_device: cuda:1"]
        E1["KTransformersExperts<br/>generate_op: KExpertsCPU<br/>out_device: cuda:1"]
        L1["KTransformersLinear<br/>generate_device: cuda:1"]
    end
    
    A0 --> E0
    E0 --> L0
    A1 --> E1
    E1 --> L1
```

**Diagram: Device Allocation Pattern for Multi-GPU Configuration**

### MoE Expert Configuration

For a 2-GPU setup with 60 layers, experts are configured with layer-range-specific rules:

```yaml
# Layers 0-29: Output to cuda:0
- match:
    name: "^model\\.layers\\.(0|[1-9]|[12][0-9])\\.mlp\\.experts$"
  replace:
    class: ktransformers.operators.experts.KTransformersExperts
    kwargs:
      generate_device: "cpu"
      generate_op: "KExpertsCPU"
      out_device: "cuda:0"
  recursive: False

# Layers 30-59: Output to cuda:1
- match:
    name: "^model\\.layers\\.([345][0-9])\\.mlp\\.experts$"
  replace:
    class: ktransformers.operators.experts.KTransformersExperts
    kwargs:
      generate_device: "cpu"
      generate_op: "KExpertsCPU"
      out_device: "cuda:1"
  recursive: False
```

The regex patterns partition layers:
- `(0|[1-9]|[12][0-9])` matches 0-29
- `([345][0-9])` matches 30-59

Sources: [doc/en/multi-gpu-tutorial.md:42-66]()

## NUMA-Aware Multi-GPU Configuration

When using multiple GPUs on NUMA systems (dual-socket servers), GPU-to-NUMA-node affinity affects performance. Each GPU should ideally be paired with the CPU socket it is physically connected to via PCIe to minimize cross-socket latency.

### NUMA Topology Considerations

```mermaid
graph TB
    subgraph "NUMA0 [Socket 0]"
        CPU0["CPU Cores 0-31"]
        DRAM0["Local DRAM"]
        GPU0["GPU 0 (cuda:0)"]
    end
    
    subgraph "NUMA1 [Socket 1]"
        CPU1["CPU Cores 32-63"]
        DRAM1["Local DRAM"]
        GPU1["GPU 1 (cuda:1)"]
    end
    
    CPU0 -.->|Local Access| DRAM0
    CPU0 -.->|Local Access| GPU0
    CPU1 -.->|Local Access| DRAM1
    CPU1 -.->|Local Access| GPU1
    
    CPU0 -.->|Remote Access| DRAM1
    CPU1 -.->|Remote Access| DRAM0
    
    GPU0 -.->|P2P/PCIe| GPU1
```

**Diagram: NUMA-Aware GPU and Memory Topology**

### Expert Memory Placement

On dual-socket systems, KTransformers can leverage both NUMA nodes. When running inference, the `--cpu_infer` parameter specifies the number of CPU threads used for MoE computation. For optimal performance on NUMA systems, ensure that the CPU threads are pinned or allocated in a way that respects the physical connection to the GPUs.

Sources: [doc/en/Docker.md:28](), [doc/en/deepseek-v2-injection.md:39-54]()

## Advanced VRAM Utilization

Multi-GPU setups provide additional VRAM that can be used to move more operators from CPU to GPU. Specifically, "hot" experts or entire expert layers can be offloaded to GPU memory.

### Moving Experts to GPU

By default, MoE experts run on CPU using `KExpertsCPU`. For layers with sufficient VRAM, experts can be moved to GPU using `KExpertsMarlin` or `MLPCUDAExperts`:

```yaml
# Higher priority rule: Move experts in layers 4-8 to GPU
- match:
    name: "^model\\.layers\\.([4-8])\\.mlp\\.experts$"
  replace:
    class: ktransformers.operators.experts.KTransformersExperts
    kwargs:
      generate_device: "cuda:0"
      generate_op:  "KExpertsMarlin"
  recursive: False

# Lower priority rule: Remaining experts on CPU
- match:
    name: "^model\\.layers\\.(0|[1-9]|[12][0-9])\\.mlp\\.experts$"
  replace:
    class: ktransformers.operators.experts.KTransformersExperts
    kwargs:
      generate_device: "cpu"
      generate_op:  "KExpertsCPU"
      out_device: "cuda:0"
  recursive: False
```

The first matched rule takes precedence. Layers 4-8 use GPU experts (`KExpertsMarlin`), while layers 0-3 and 9-29 use CPU experts (`KExpertsCPU`).

Sources: [doc/en/multi-gpu-tutorial.md:88-110](), [doc/en/multi-gpu-tutorial.md:116]()

### Performance Trade-offs

| Aspect | Impact | Recommendation |
|--------|--------|----------------|
| **VRAM Usage** | ~6GB per expert layer (DeepSeek-R1/V3) | Monitor with `nvidia-smi` |
| **Loading Speed** | Slower for each expert moved to GPU | Use for critical performance layers |
| **CUDA Graph** | Must be closed to move experts to GPU | Check `--cuda_graph` settings |
| **Inference Speed** | Significant speedup for offloaded experts | Prioritize based on VRAM budget |

Sources: [doc/en/multi-gpu-tutorial.md:113-115]()

## Complete Multi-GPU Configuration Example

The following diagram shows the complete data flow for a 2-GPU setup:

```mermaid
graph TB
    subgraph "ClientRequest"
        Input["Input Tokens"]
    end
    
    subgraph "GPU0_Processing"
        Embed0["Embedding (cuda:0)"]
        
        subgraph "Layers_0_to_29"
            Attn0["KDeepseekV2Attention<br/>(cuda:0)"]
            Exp0["KExpertsCPU<br/>(Out: cuda:0)"]
        end
    end
    
    subgraph "Transfer_Logic"
        Transfer["KDeepseekV2Model<br/>transfer_map: {30: 'cuda:1'}"]
    end
    
    subgraph "GPU1_Processing"
        subgraph "Layers_30_to_59"
            Attn1["KDeepseekV2Attention<br/>(cuda:1)"]
            Exp1["KExpertsCPU<br/>(Out: cuda:1)"]
        end
        
        Norm1["Layer Norm (cuda:1)"]
        Head1["LM Head (cuda:1)"]
    end
    
    subgraph "CPUMemory"
        ExpertWeights["Quantized Experts<br/>(DRAM)"]
    end
    
    Input --> Embed0
    Embed0 --> Attn0
    Attn0 --> Exp0
    ExpertWeights -.->|Compute| Exp0
    Exp0 --> Transfer
    Transfer --> Attn1
    Attn1 --> Exp1
    ExpertWeights -.->|Compute| Exp1
    Exp1 --> Norm1
    Norm1 --> Head1
```

**Diagram: Complete Multi-GPU Inference Data Flow**

### Rule Precedence and Matching

YAML injection rules are processed in order. The first matching rule is applied. This allows for fine-grained control over which layers are offloaded to specific GPUs or the CPU.

Sources: [doc/en/multi-gpu-tutorial.md:112-116](), [doc/en/multi-gpu-tutorial.md:7-16]()

---

# Page: Performance Tuning

# Performance Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/benchmark.md](doc/en/benchmark.md)
- [doc/en/kt-kernel/experts-sched-Tutorial.md](doc/en/kt-kernel/experts-sched-Tutorial.md)
- [kt-kernel/operators/llamafile/moe.hpp](kt-kernel/operators/llamafile/moe.hpp)
- [kt-kernel/python/__init__.py](kt-kernel/python/__init__.py)
- [kt-kernel/python/cli/__init__.py](kt-kernel/python/cli/__init__.py)
- [kt-kernel/python/experts_base.py](kt-kernel/python/experts_base.py)
- [kt-kernel/python/utils/llamafile.py](kt-kernel/python/utils/llamafile.py)
- [kt-kernel/python/utils/moe_kernel.py](kt-kernel/python/utils/moe_kernel.py)
- [version.py](version.py)

</details>



This page covers performance optimization techniques for KTransformers inference serving. It focuses on tuning expert placement, batch processing, CPU resources, and memory-performance tradeoffs for heterogeneous CPU-GPU inference. 

For multi-concurrency configuration, see [6.1](). For prefix cache optimization, see [6.2](). For multi-GPU distribution, see [6.3]().

---

## Expert Placement Overview

KTransformers distributes MoE experts across GPU and CPU to balance performance with memory constraints. The system provides both static placement strategies (configured at startup) and dynamic updates (during inference).

### Expert Placement Architecture

```mermaid
graph TB
    subgraph "Startup Phase"
        Config["Server Launch Parameters"]
        Strategy["--kt-expert-placement-strategy"]
        NumGPU["--kt-num-gpu-experts"]
        InitStats["--init-expert-location<br/>(optional .pt file)"]
        
        Config --> Strategy
        Config --> NumGPU
        Strategy --> InitStats
    end
    
    subgraph "Placement Strategies"
        Uniform["uniform:<br/>Distribute evenly across layers"]
        Frequency["frequency:<br/>Place most-activated on GPU<br/>(requires statistics)"]
        FrontLoad["front-loading:<br/>Fill GPU from first layer"]
        Random["random:<br/>Random selection (seed=42)"]
        
        Strategy --> Uniform
        Strategy --> Frequency
        Strategy --> FrontLoad
        Strategy --> Random
    end
    
    subgraph "Runtime Phase"
        DynamicUpdate["--kt-enable-dynamic-expert-update"]
        PrefillStats["Layerwise Prefill<br/>Routing Statistics"]
        Redistribution["GPU Expert Redistribution<br/>Based on Actual Usage"]
        
        DynamicUpdate --> PrefillStats
        PrefillStats --> Redistribution
    end
    
    subgraph "Execution"
        Router["Expert Router<br/>Top-K Selection"]
        GPUExperts["GPU Experts<br/>Low Latency"]
        CPUExperts["CPU Experts<br/>Quantized (INT4/INT8/GGUF)"]
        
        Router --> GPUExperts
        Router --> CPUExperts
    end
    
    Uniform --> GPUExperts
    Frequency --> GPUExperts
    FrontLoad --> GPUExperts
    Random --> GPUExperts
    Redistribution --> GPUExperts
    
    NumGPU -.->|"Controls count"| GPUExperts
```

Sources: `doc/en/kt-kernel/experts-sched-Tutorial.md:85-141`, `kt-kernel/python/experts_base.py:21-72`

---

## Static Expert Placement Strategies

Static strategies determine which experts reside on GPU at server startup. Configuration uses `--kt-expert-placement-strategy` parameter.

### Strategy Comparison

| Strategy | Description | Use Case | Requires Statistics |
|----------|-------------|----------|---------------------|
| `uniform` | Evenly distributes GPU experts across all MoE layers | Default, no prior knowledge needed | No |
| `frequency` | Places most frequently activated experts on GPU | Best performance when statistics available | Yes (`--init-expert-location`) |
| `front-loading` | Fills GPU experts starting from layer 0 | Early-layer bottleneck scenarios | No |
| `random` | Random selection with fixed seed (42) | Baseline comparison, testing | No |

**Example Configuration:**

```bash
python -m sglang.launch_server \
  --model /path/to/model \
  --kt-expert-placement-strategy frequency \
  --kt-num-gpu-experts 8 \
  --init-expert-location /path/to/activation_stats.pt \
  --kt-cpuinfer 64 \
  --kt-threadpool-count 2
```

### Generating Frequency Statistics

To use the `frequency` strategy, generate expert activation statistics by profiling on representative workloads. The `generate_gpu_experts_masks` function in `kt-kernel/python/experts_base.py` implements the logic for selecting top-k experts across layers based on an activation frequency table of shape `(num_layers, num_experts)` [kt-kernel/python/experts_base.py:21-72]().

Sources: `doc/en/kt-kernel/experts-sched-Tutorial.md:96-115`, `doc/en/kt-kernel/experts-sched-Tutorial.md:131-140`, `kt-kernel/python/experts_base.py:21-72`

---

## Dynamic Expert Updates

Dynamic expert updates redistribute GPU experts during inference based on actual routing statistics. Particularly effective at lower GPU expert ratios (10%-70%).

### Dynamic Update Flow

```mermaid
graph LR
    subgraph "Configuration"
        EnableFlag["--kt-enable-dynamic-expert-update"]
        ThresholdParam["--kt-gpu-prefill-token-threshold"]
        InitStrategy["--kt-expert-placement-strategy"]
    end
    
    subgraph "Prefill Phase"
        LayerwisePrefill["Layerwise Prefill<br/>(tokens > threshold)"]
        CollectStats["Collect Routing Statistics<br/>Per Layer, Per Expert"]
        AnalyzeFreq["Analyze Activation Frequencies"]
    end
    
    subgraph "Redistribution"
        RankExperts["Rank Experts by<br/>Actual Usage"]
        SwapDecision["Identify Hot/Cold<br/>Expert Pairs"]
        SwapExecution["Swap GPU ↔ CPU Experts<br/>Update Mappings"]
    end
    
    subgraph "Subsequent Inference"
        OptimizedPlacement["Optimized Expert Locations"]
        ImprovedPerf["Reduced CPU Offload<br/>Lower Latency"]
    end
    
    EnableFlag --> LayerwisePrefill
    ThresholdParam --> LayerwisePrefill
    InitStrategy --> LayerwisePrefill
    
    LayerwisePrefill --> CollectStats
    CollectStats --> AnalyzeFreq
    AnalyzeFreq --> RankExperts
    RankExperts --> SwapDecision
    SwapDecision --> SwapExecution
    SwapExecution --> OptimizedPlacement
    OptimizedPlacement --> ImprovedPerf
```

### Requirements and Configuration

**Requirements:**
- `--kt-gpu-prefill-token-threshold` must be set (e.g., 512-4096).
- Prefill length must exceed threshold value to trigger redistribution.
- Primarily available for native backends (`FP8`, `RAWINT4`, `BF16`).

**Example Configuration:**

```bash
python -m sglang.launch_server \
  --model /path/to/model \
  --kt-enable-dynamic-expert-update \
  --kt-gpu-prefill-token-threshold 512 \
  --kt-num-gpu-experts 8 \
  --kt-expert-placement-strategy frequency
```

**Performance Impact:**
- Most effective at 10%-70% GPU expert ratios.
- At a 10% ratio, throughput can increase from 58.60 tokens/s (static) to 70.22 tokens/s (dynamic) [doc/en/kt-kernel/experts-sched-Tutorial.md:181]().
- Overhead: one-time statistics collection and expert swapping during prefill.

Sources: `doc/en/kt-kernel/experts-sched-Tutorial.md:117-127`, `doc/en/kt-kernel/experts-sched-Tutorial.md:174-192`

---

## CPU Resource Configuration

CPU performance depends critically on thread count and NUMA topology configuration. The `kt-kernel` module detects CPU capabilities at runtime [kt-kernel/python/__init__.py:39-41]().

### CPU Thread and NUMA Configuration

```mermaid
graph TB
    subgraph "kt_kernel_ext::WorkerPoolConfig"
        SubpoolCount["subpool_count"]
        SubpoolNumaMap["subpool_numa_map"]
        SubpoolThreadCount["subpool_thread_count"]
    end

    subgraph "kt_kernel_ext::CPUInfer"
        Backend["backend_"]
    end

    subgraph "Parameter Mapping"
        CPUInferThreads["cpuinfer_threads"]
        TPCount["threadpool_count"]
        NUMANodes["numa_nodes"]
    end

    CPUInferThreads --> SubpoolThreadCount
    TPCount --> SubpoolCount
    NUMANodes --> SubpoolNumaMap
    
    SubpoolCount --> kt_kernel_ext::CPUInfer
    SubpoolNumaMap --> kt_kernel_ext::CPUInfer
    SubpoolThreadCount --> kt_kernel_ext::CPUInfer
```

### Configuration Guidelines

The `_MoEBase._get_cpu_infer` method manages the singleton `CPUInfer` instance, configuring it based on provided threads and NUMA nodes [kt-kernel/python/experts_base.py:159-198]().

**Physical Cores vs Hyperthreads:**
- ✅ **Correct**: `cpuinfer_threads` = physical core count.
- ❌ **Incorrect**: `cpuinfer_threads` = hyperthread count (often degrades performance).

**NUMA Node Configuration:**
NUMA-aware execution is handled by designing thread pools for multi-socket machines. The `threadpool_count` should typically match the number of NUMA nodes [kt-kernel/python/experts_base.py:180-195]().

Sources: `kt-kernel/python/experts_base.py:159-198`, `kt-kernel/python/__init__.py:39-41`, `doc/en/kt-kernel/experts-sched-Tutorial.md:131-140`

---

## Pipelined Execution (Deferred Experts)

The `max_deferred_experts_per_token` parameter in `BaseMoEWrapper` enables CPU-GPU pipelining by deferring expert execution [kt-kernel/python/experts_base.py:253-264]().

### Deferred Expert Pipeline

```mermaid
graph LR
    subgraph "Token N Processing"
        RouterN["Router<br/>Token N"]
        GPUExpN["GPU Experts<br/>Immediate"]
        CPUExpN["CPU Experts<br/>Deferred"]
    end
    
    subgraph "Token N+1 Processing"
        RouterN1["Router<br/>Token N+1"]
        GPUExpN1["GPU Experts<br/>Immediate"]
        CPUExpN1["CPU Experts<br/>Deferred"]
    end
    
    subgraph "Pipeline Overlap"
        CPUWork["CPU processes<br/>Token N experts"]
        GPUWork["GPU processes<br/>Token N+1"]
    end
    
    RouterN --> GPUExpN
    RouterN --> CPUExpN
    
    CPUExpN -.->|"Deferred to next iteration"| CPUWork
    GPUExpN --> RouterN1
    
    RouterN1 --> GPUExpN1
    RouterN1 --> CPUExpN1
    
    CPUWork -.->|"Parallel execution"| GPUWork
    GPUExpN1 --> GPUWork
```

### Parameter Impact

- **Mechanism**: Allows CPU to process a subset of experts for the previous token batch while the GPU begins processing the current batch.
- **Tuning**: In `LlamafileMoEWrapper`, `max_deferred_experts_per_token` defaults to 0 if not specified [kt-kernel/python/utils/llamafile.py:64]().

Sources: `kt-kernel/python/experts_base.py:253-264`, `kt-kernel/python/utils/llamafile.py:42-66`

---

## Prefill Optimization

The `chunked_prefill_size` parameter determines the maximum size for processing prefill tokens in chunks, which is used to initialize the underlying MoE kernels [kt-kernel/python/utils/moe_kernel.py:156]().

### Prefill Strategy Decision

```mermaid
graph TB
    subgraph "Input"
        TokenCount["Prefill Token Count"]
        Threshold["--kt-gpu-prefill-token-threshold<br/>(e.g., 512-4096)"]
    end
    
    subgraph "Decision"
        Compare{"Token Count<br/>vs Threshold"}
    end
    
    subgraph "Standard Prefill (≤ threshold)"
        HybridDesc["Standard CPU/GPU Expert Execution"]
    end
    
    subgraph "Layerwise/Dynamic Prefill (> threshold)"
        LayerwiseDesc["Trigger Dynamic Expert Redistribution"]
        LayerwisePerf["Optimized for Long Prefills"]
    end
    
    TokenCount --> Compare
    Threshold --> Compare
    
    Compare -->|"≤ threshold"| HybridDesc
    Compare -->|"> threshold"| LayerwiseDesc
```

Sources: `doc/en/kt-kernel/experts-sched-Tutorial.md:126-127`, `kt-kernel/python/utils/moe_kernel.py:156`

---

## Backend-Specific Considerations

### AMX Backend (AMXINT4/AMXINT8)
- **Target**: Intel Sapphire Rapids+ (2023+).
- **Optimization**: Uses AMX tile registers and quantized weights.
- **Support**: `GeneralMoEWrapper` supports `MOE_INT4` and `MOE_INT8` methods [kt-kernel/python/utils/moe_kernel.py:32-33]().

### Native Backends (RAWINT4/BF16/FP8)
- **Target**: AVX512-capable CPUs (Skylake-X+, Zen 4+).
- **Feature**: Automatically detects CPU variant (`amx`, `avx512`, `avx2`) at runtime [kt-kernel/python/__init__.py:8-9]().

### LLAMAFILE Backend
- **Target**: Universal (AVX2+).
- **Weight Format**: Directly uses GGUF weights. `LlamafileMoEWrapper` requires `moe_intermediate_size` to be divisible by `QK_K` (256) for alignment [kt-kernel/python/utils/llamafile.py:82-89]().
- **NUMA Support**: Implements tensor parallel (TP) splits across NUMA nodes by distributing blocks to different subpools [kt-kernel/python/utils/llamafile.py:92-121]().

Sources: `kt-kernel/python/utils/moe_kernel.py:32-33`, `kt-kernel/python/__init__.py:8-9`, `kt-kernel/python/utils/llamafile.py:82-121`

---

# Page: Long Context Inference

# Long Context Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/long_context_introduction.md](doc/en/long_context_introduction.md)
- [doc/en/long_context_tutorial.md](doc/en/long_context_tutorial.md)

</details>



KTransformers provides robust support for long context inference, enabling models like InternLM2.5-7B-Chat-1M and ChatGLM4 to handle sequences ranging from 128K to 1M tokens on consumer-grade hardware. This is achieved through a combination of heterogeneous CPU/GPU memory management, sparse attention mechanisms, and optimized KV cache offloading.

## Overview and Purpose

As context windows grow, the primary bottleneck for local inference is the massive KV cache requirement. For instance, InternLM2.5-7B-Chat-1M requires approximately 145GB of memory for its 1M-token KV cache [doc/en/long_context_introduction.md:13-13](). KTransformers addresses this by leveraging the mathematical principle of **Attention Sparsity**, where typically less than 5% of tokens contribute significantly to the attention score [doc/en/long_context_introduction.md:18-20]().

The framework implements a sparse attention operator that retrieves only the most relevant "semantic blocks" from CPU/DRAM or Disk to participate in the GPU-based attention calculation [doc/en/long_context_introduction.md:30-32]().

## System Architecture for Long Context

The long context system utilizes a 3-layer storage scheme (GPU, CPU, and Disk) to manage the KV cache. This architecture is designed to keep the "local" (most recent) window on the GPU while offloading the historical "global" context to the CPU or Disk.

### Data Flow and Code Entities

The following diagram illustrates the relationship between the natural language concepts of long context and the specific code entities in KTransformers.

**Long Context Inference Architecture**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Input["User Prompt (1M Tokens)"]
        Query["Current Query Token"]
        Context["Historical Context"]
    end

    subgraph "CodeEntitySpace"
        LocalChat["local_chat.py (mode='long_context')"]
        KVCache["KV Cache Manager"]
        SparseOp["Sparse Attention Operator"]
        
        subgraph "MemoryLayers"
            GPU_KV["GPU Local Window (local_windows_len)"]
            CPU_KV["CPU DRAM (max_seq_len)"]
            Disk_KV["Disk Storage (disk_path)"]
        end
    end

    Input --> LocalChat
    LocalChat --> KVCache
    Query --> SparseOp
    SparseOp -- "Retrieves Semantic Blocks" --> CPU_KV
    SparseOp -- "Direct Access" --> GPU_KV
    KVCache -- "Offloads/Swaps" --> Disk_KV
```
Sources: [doc/en/long_context_tutorial.md:7-16](), [doc/en/long_context_introduction.md:30-32]()

## Implementation Details

### Sparse Attention Mechanism
KTransformers implements a "Retrieval-based" approach inspired by InfLLM and Quest. Instead of pruning the KV cache, it organizes tokens into semantic blocks and selects representative tokens (anchors) to calculate similarity [doc/en/long_context_introduction.md:32-42]().

Key configuration parameters for this mechanism include:
- `anchor_type`: Method for selecting representative tokens (e.g., `DYNAMIC`) [doc/en/long_context_tutorial.md:18-18]().
- `block_size`: The granularity of KV cache management (default 128) [doc/en/long_context_tutorial.md:14-14]().
- `second_select_num`: Number of blocks retrieved for the attention calculation [doc/en/long_context_tutorial.md:16-16]().
- `anchor_num`: The number of representative tokens within a single KVCache block [doc/en/long_context_tutorial.md:21-21]().

### Prefix Cache System
The prefix cache system enables the reuse of precomputed KV caches across different requests, significantly reducing prefill time for long documents.

**KV Cache Hierarchy and Management**

```mermaid
graph LR
    subgraph "StorageHierarchy"
        GPU["GPU VRAM (Local Window)"]
        CPU["CPU DRAM (Sparse Retrieval)"]
        Disk["Disk Storage"]
    end

    subgraph "Logic(config.yaml)"
        WS["local_windows_len: 4096"]
        MSL["max_seq_len: 100000"]
        BS["block_size: 128"]
    end

    GPU <-->|Fast Swap| CPU
    CPU <-->|Offload| Disk
    WS --> GPU
    MSL --> CPU
    BS --> CPU
```
Sources: [doc/en/long_context_tutorial.md:12-15](), [doc/en/long_context_introduction.md:38-42]()

## Configuration and Usage

Long context is currently supported via the `local_chat.py` interface by setting the `--mode` flag [doc/en/long_context_tutorial.md:3-3]().

### Basic Command
To run InternLM2.5-7B with 1M context on a 24GB GPU:
```bash
python local_chat.py \
  --model_path="/path/to/internlm2_5_to_llama_1m" \
  --gguf_path="/path/to/internlm2_5_to_llama_1m" \
  --mode="long_context" \
  --max_new_tokens=500 \
  --cpu_infer=10 \
  --use_cuda_graph=True
```
[doc/en/long_context_tutorial.md:37-39]()

### Configurable Parameters (`~/.ktransformers/config.yaml`)

| Parameter | Description | Default/Example |
| :--- | :--- | :--- |
| `max_seq_len` | Total KVCache length supported (limited by DRAM) | 100000 |
| `local_windows_len` | Length of KVCache stored directly on GPU | 4096 |
| `threads_num` | CPU threads for sparse retrieval | 64 |
| `kv_type` | Precision of the stored KV cache (e.g., FP16) | FP16 |
| `chunk_size` | Prefill chunk size | 4096 |
| `preselect_block` | Whether to preselect blocks | False |

Sources: [doc/en/long_context_tutorial.md:11-27]()

## Performance Benchmarks

In 128K context scenarios, KTransformers achieves a **7.1x speedup** compared to `llama.cpp` while maintaining 100% accuracy on "needle in a haystack" tests [doc/en/long_context_introduction.md:7-7](). In 1M context scenarios, it can reach ~16 tokens/s on a single 24GB GPU [doc/en/long_context_introduction.md:7-7]().

| Context Length | DRAM Required | GPU VRAM Required | Speed (Tokens/s) |
| :--- | :--- | :--- | :--- |
| 32K | 4.29 GB | < 24 GB | - |
| 128K | 17.1 GB | < 24 GB | ~16 |
| 1M | 145.49 GB | < 24 GB | ~16 |

Sources: [doc/en/long_context_introduction.md:7-7](), [doc/en/long_context_tutorial.md:31-33]()

## Key Files and Modules
- `ktransformers/local_chat.py`: Main entry point for long context mode [doc/en/long_context_tutorial.md:3-3]().
- `~/.ktransformers/config.yaml`: Configuration for KV cache layers and block sizes [doc/en/long_context_tutorial.md:9-27]().
- `doc/en/long_context_introduction.md`: Mathematical principles and research background for sparse attention [doc/en/long_context_introduction.md:1-46]().

Sources: [doc/en/long_context_tutorial.md:3-27](), [doc/en/long_context_introduction.md:1-46]()

---

# Page: Hardware Acceleration

# Hardware Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/assets/amx.png](doc/assets/amx.png)
- [doc/assets/amx_avx.png](doc/assets/amx_avx.png)
- [doc/assets/amx_intro.png](doc/assets/amx_intro.png)
- [doc/assets/onednn_1.png](doc/assets/onednn_1.png)
- [doc/en/AMX.md](doc/en/AMX.md)
- [kt-kernel/operators/amx/awq-moe.hpp](kt-kernel/operators/amx/awq-moe.hpp)
- [kt-kernel/operators/amx/fp8-moe.hpp](kt-kernel/operators/amx/fp8-moe.hpp)
- [kt-kernel/operators/amx/moe.hpp](kt-kernel/operators/amx/moe.hpp)
- [kt-kernel/operators/amx/moe_base.hpp](kt-kernel/operators/amx/moe_base.hpp)

</details>



## Purpose and Scope

This page documents CPU hardware acceleration technologies used in KTransformers for efficient inference of large MoE models. It covers the Intel AMX instruction set, custom kernel implementations, AVX/AVX512 support, and the llamafile backend integration. For GPU acceleration and attention mechanisms, see [SGLang Integration](#4.3). For overall CPU-GPU heterogeneous computing architecture, see [CPU-GPU Heterogeneous Computing](#3.2).

## CPU Acceleration Technologies Overview

KTransformers leverages specialized CPU instruction sets to accelerate matrix multiplication operations required for MoE expert computation. The framework uses a multi-variant build system that includes progressive CPU variants, with automatic runtime selection based on detected hardware features.

### Multi-Variant Architecture

```mermaid
graph TB
    subgraph "Build System"
        BuildAll["CPUINFER_BUILD_ALL_VARIANTS=1"]
        BuildSingle["CPUINFER_CPU_INSTRUCT=NATIVE"]
        
        BuildAll --> Variant1["_kt_kernel_ext_amx.so<br/>Sapphire Rapids+ (2023)"]
        BuildAll --> Variant2["_kt_kernel_ext_avx512_bf16.so<br/>Ice Lake/Zen 4+ (2021)"]
        BuildAll --> Variant3["_kt_kernel_ext_avx512_vbmi.so<br/>Ice Lake (2019)"]
        BuildAll --> Variant4["_kt_kernel_ext_avx512_vnni.so<br/>Cascade Lake+ (2019)"]
        BuildAll --> Variant5["_kt_kernel_ext_avx512_base.so<br/>Skylake-X+ (2017)"]
        BuildAll --> Variant6["_kt_kernel_ext_avx2.so<br/>Haswell+ (2013)"]
        
        BuildSingle --> SingleSO["kt_kernel_ext.so<br/>Optimized for host CPU only"]
    end
    
    subgraph "Runtime Detection"
        Import["import kt_kernel"]
        CPUDetect["_cpu_detect.py::detect_cpu_features()"]
        LoadExt["_cpu_detect.py::load_extension()"]
        
        Import --> CPUDetect
        CPUDetect --> LoadExt
        LoadExt --> SelectedVariant["Selected .so variant"]
    end
    
    subgraph "Fallback Chain"
        Variant1 -.->|Not available| Variant2
        Variant2 -.->|Not available| Variant3
        Variant3 -.->|Not available| Variant4
        Variant4 -.->|Not available| Variant5
        Variant5 -.->|Not available| Variant6
        Variant6 -.->|Not available| SingleSO
    end
```

**CPU Variant Capabilities:**

| Variant | CPU Requirements | Data Types | Performance Tier | Example CPUs |
|---------|-----------------|------------|------------------|--------------|
| **AMX** | AMX + AVX512 (F/BW/VNNI/VBMI/BF16) | INT4, INT8, BF16, FP8 | ⚡⚡⚡ Best | Intel Sapphire Rapids (2023+) |
| **AVX512_BF16** | AVX512F/BW/VNNI/VBMI/BF16 | BF16, RAWINT4 | ⚡⚡⚡ Excellent | Ice Lake server, Zen 4+ (2021+) |
| **AVX512_VBMI** | AVX512F/BW/VNNI/VBMI | INT4, INT8 | ⚡⚡ Great | Ice Lake client (2019+) |
| **AVX512_VNNI** | AVX512F/BW/VNNI | INT8, FP32 | ⚡⚡ Great | Cascade Lake+ (2019+) |
| **AVX512_BASE** | AVX512F/BW | INT4, INT8, FP32 | ⚡⚡ Good | Skylake-X+ (2017+) |
| **AVX2** | AVX2 | BF16, FP8, GPTQ_INT4 | ⚡ Good | Haswell+ (2013+), AMD Zen+ |

Sources: [doc/en/AMX.md:34-66](), [kt-kernel/operators/amx/moe_base.hpp:35-37]()

## Intel AMX Optimization

Intel Advanced Matrix Extensions (AMX) provide hardware acceleration for matrix operations through specialized tile registers and compute instructions. AMX can theoretically provide 8 times the performance of AVX-512 by performing matrix multiply-accumulate operations at the register level [doc/en/AMX.md:64-66]().

### Tile Register Architecture

```mermaid
graph LR
    subgraph "AMX_Register_File"
        TILECFG["TILECFG<br/>64-byte config register"]
        TMM0["tmm0<br/>16x64 bytes"]
        TMM1["tmm1<br/>16x64 bytes"]
        TMM2["tmm2<br/>16x64 bytes"]
        TMM3["tmm3<br/>16x64 bytes"]
        TMM4["tmm4<br/>16x64 bytes"]
        TMM5["tmm5<br/>16x64 bytes"]
        TMM6["tmm6<br/>16x64 bytes"]
        TMM7["tmm7<br/>16x64 bytes"]
    end
    
    subgraph "AMX_Instructions"
        LoadInst["TILELOADD<br/>Load from memory"]
        StoreInst["TILESTORED<br/>Store to memory"]
        ComputeInst["TDPBF16PS/TDPBSSD<br/>Matrix multiply-accumulate"]
        ConfigInst["LDTILECFG<br/>Configure tiles"]
    end
    
    Memory["Memory<br/>64-byte aligned"] --> LoadInst
    LoadInst --> TMM0
    LoadInst --> TMM1
    TMM0 --> ComputeInst
    TMM1 --> ComputeInst
    ComputeInst --> TMM2
    TMM2 --> StoreInst
    StoreInst --> Memory
    ConfigInst --> TILECFG
```

**Key AMX Instructions:**

| Instruction Category | Instructions | Description |
|---------------------|--------------|-------------|
| Configuration | `LDTILECFG`, `STTILECFG`, `TILERELEASE`, `TILEZERO` | Configure/reset tile registers and metadata |
| Load/Store | `TILELOADD`, `TILELOADDT1`, `TILESTORED` | Transfer data between memory and tiles |
| INT8 Compute | `TDPBSSD`, `TDPBUSD`, `TDPBUUD`, `TDPBSUD` | INT8 matrix multiply-accumulate |
| BF16 Compute | `TDPBF16PS` | BF16 matrix multiply-accumulate |

For implementation details, see [Intel AMX Optimization](#7.1).

Sources: [doc/en/AMX.md:34-66](), [kt-kernel/operators/amx/moe_base.hpp:15-17]()

## AMX Kernel Implementation

KTransformers implements custom AMX kernels optimized for MoE inference with cache-aware memory layouts and multi-level tiling strategies.

### AMX_MOE_BASE and CRTP Pattern
The AMX backend uses the Curiously Recurring Template Pattern (CRTP) to implement specialized MoE operators. The `AMX_MOE_BASE` class provides the common infrastructure for memory allocation and forward pass logic [kt-kernel/operators/amx/moe_base.hpp:39-85]().

```mermaid
classDiagram
    class AMX_MOE_BASE {
        +GeneralMOEConfig config_
        +forward(qlen, k, expert_ids, weights, input, output)
        +init()
        +warm_up()
    }
    class AMX_MOE_TP {
        +derived_init()
        +do_gate_up_gemm()
        +do_down_gemm()
    }
    class AMX_AWQ_MOE_TP {
        +load_weights()
        +read_weights()
    }
    class AMX_FP8_MOE_TP {
        +load_weights()
        +do_gate_up_gemm()
    }
    AMX_MOE_BASE <|-- AMX_MOE_TP
    AMX_MOE_BASE <|-- AMX_AWQ_MOE_TP
    AMX_MOE_BASE <|-- AMX_FP8_MOE_TP
```

**Key Implementation Features:**
- **Tiling-aware Memory Layout**: Expert weight matrices are pre-rearranged into Tile-friendly sub-matrices whose shapes precisely match AMX Tile register dimensions [doc/en/AMX.md:78-85]().
- **Expert Mapping**: Uses a `physical_to_logical_map` to handle expert distribution across NUMA nodes and CPU cores [kt-kernel/operators/amx/fp8-moe.hpp:175-177]().
- **Quantization Support**: Specialized implementations for AWQ INT4 [kt-kernel/operators/amx/awq-moe.hpp:29-30]() and Native FP8 [kt-kernel/operators/amx/fp8-moe.hpp:28-29]().

For details, see [AMX Kernel Implementation](#7.2).

## AVX/AVX512 Support

KTransformers provides support for CPUs without AMX, including older Intel and AMD processors, through AVX2 and AVX512 fallback paths.

**Key Features:**
- **Runtime Kernel Selection**: The system detects CPU flags like `AVX512_BF16` or `AVX512_VNNI` to select the most efficient available kernel [doc/en/AMX.md:74-77]().
- **BF16 Support**: Native BF16 computation is supported on CPUs with `AVX512_BF16` instructions [doc/en/AMX.md:47-48]().
- **INT8/INT4 fallback**: Provides optimized kernels for quantized weights even on consumer-grade hardware [doc/en/AMX.md:17-19]().

For details, see [AVX/AVX512 Support](#7.3).

## llamafile Backend

The llamafile backend serves as a high-compatibility layer, particularly useful for GGUF formatted models. It integrates `iqk_mul_mat` operations and `sgemm` implementations.

**Integration Details:**
- **GGUF Support**: Allows loading and executing models in GGUF format [doc/en/AMX.md:24-25]().
- **AMX Synergy**: While the llamafile backend was the initial CPU path, KTransformers v0.3 introduced native AMX kernels to overcome performance bottlenecks in the llamafile implementation [doc/en/AMX.md:74-77]().

For details, see [llamafile Backend](#7.4).

## AMD, Intel GPU, and Alternative Hardware Support

KTransformers is expanding its hardware support beyond Intel CPUs to include AMD processors and alternative accelerators.

- **AMD Support**: Leverages AVX2 and AVX512 (on Zen 4+) for CPU acceleration. Performance is sensitive to memory frequency and channel configuration [doc/en/AMX.md:8-10]().
- **Intel GPU (XPU)**: Support for Intel Arc and Data Center GPUs.
- **Heterogeneous Scaling**: The framework is designed to hit "performance sweet spots" for both server-grade Xeon workstations and consumer-grade PCs with RTX 4090 GPUs [doc/en/AMX.md:4-10]().

For details, see [AMD, Intel GPU, and Alternative Hardware Support](#7.5).

Sources: [doc/en/AMX.md:1-19](), [kt-kernel/operators/amx/moe_base.hpp:39-85](), [kt-kernel/operators/amx/awq-moe.hpp:29-30](), [kt-kernel/operators/amx/fp8-moe.hpp:28-29]()

---

# Page: Intel AMX Optimization

# Intel AMX Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/assets/amx.png](doc/assets/amx.png)
- [doc/assets/amx_avx.png](doc/assets/amx_avx.png)
- [doc/assets/amx_intro.png](doc/assets/amx_intro.png)
- [doc/assets/onednn_1.png](doc/assets/onednn_1.png)
- [doc/en/AMX.md](doc/en/AMX.md)
- [kt-kernel/operators/amx/awq-moe.hpp](kt-kernel/operators/amx/awq-moe.hpp)
- [kt-kernel/operators/amx/fp8-moe.hpp](kt-kernel/operators/amx/fp8-moe.hpp)
- [kt-kernel/operators/amx/moe.hpp](kt-kernel/operators/amx/moe.hpp)
- [kt-kernel/operators/amx/moe_base.hpp](kt-kernel/operators/amx/moe_base.hpp)

</details>



## Purpose and Scope

This document describes Intel Advanced Matrix Extensions (AMX) optimization in KTransformers, including the instruction set capabilities, implementation architecture, and integration with the CPU inference kernels. AMX provides hardware-accelerated matrix operations for Intel 4th generation Xeon Scalable processors (Sapphire Rapids) and newer CPUs. KTransformers v0.3+ introduced high-performance AMX operators for BF16, Int8, FP8, and Int4 (AWQ/KGroup) formats to eliminate CPU bottlenecks during MoE inference [doc/en/AMX.md:1-2]().

---

## AMX Instruction Set Overview

Intel AMX introduces specialized hardware for matrix computations through tile registers and dedicated matrix multiply-accumulate instructions. Each CPU core contains 8 tile registers (`tmm0-tmm7`) capable of holding 2D sub-matrices up to 16 rows × 64 bytes, plus a 64-byte configuration register (`TILECFG`) [doc/en/AMX.md:34-38]().

### Instruction Categories

| Category | Instructions | Purpose |
|----------|-------------|---------|
| Configuration | `LDTILECFG`, `STTILECFG`, `TILERELEASE`, `TILEZERO` | Configure and reset tile registers [doc/en/AMX.md:44]() |
| Data Movement | `TILELOADD`, `TILELOADDT1`, `TILESTORED` | Transfer between memory and tiles [doc/en/AMX.md:45]() |
| INT8 Compute | `TDPBSSD`, `TDPBUSD`, `TDPBUUD`, `TDPBSUD` | INT8 matrix multiply-accumulate [doc/en/AMX.md:46]() |
| BF16 Compute | `TDPBF16PS` | BF16 matrix multiply-accumulate [doc/en/AMX.md:47]() |

A single `TDPBSSD` instruction performs 16×64 INT8 matrix multiplication (32,768 operations) in 16 CPU cycles, achieving **2048 operations per cycle per core** — 8× the throughput of AVX-512 [doc/en/AMX.md:65]().

Sources: [doc/en/AMX.md:34-66]()

---

## AMX in KTransformers Architecture

### System Context and Kernel Mapping

The diagram below bridges the Python-level `CPUInfer` manager to the C++ template-based AMX operators, including the specialized AWQ and FP8 implementations.

```mermaid
graph TB
    subgraph "Python Interface"
        Wrapper["KTMoEWrapper<br/>(experts.py)"]
        CPUInfer["CPUInfer<br/>(kt_kernel_ext)"]
    end
    
    subgraph "C++ Operator Layer (CRTP)"
        Base["AMX_MOE_BASE<br/>(moe_base.hpp)"]
        AWQMOE["AMX_AWQ_MOE_TP<br/>(awq-moe.hpp)"]
        FP8MOE["AMX_FP8_MOE_TP<br/>(fp8-moe.hpp)"]
        BF16MOE["AMX_BF16_MOE_TP<br/>(bf16-moe.hpp)"]
    end
    
    subgraph "Low-Level AMX Kernels"
        KGroup["amx::vec_mul_kgroup<br/>(amx_kernels.hpp)"]
        MatMul["amx::mat_mul<br/>(amx_kernels.hpp)"]
        GemmFP8["GemmKernel224FP8<br/>(amx_raw_kernels.hpp)"]
    end
    
    subgraph "Hardware Intrinsics"
        Int8Ops["_tile_dpbssd<br/>(INT8/INT4)"]
        BF16Ops["_tile_dpbf16ps<br/>(BF16/FP8)"]
    end
    
    Wrapper --> CPUInfer
    CPUInfer --> AWQMOE
    CPUInfer --> FP8MOE
    CPUInfer --> BF16MOE
    
    AWQMOE -- "Inherits" --> Base
    FP8MOE -- "Inherits" --> Base
    BF16MOE -- "Inherits" --> Base
    
    AWQMOE --> KGroup
    FP8MOE --> KGroup
    BF16MOE --> MatMul
    
    KGroup --> Int8Ops
    KGroup --> BF16Ops
```

Sources: [kt-kernel/operators/amx/awq-moe.hpp:29-30](), [kt-kernel/operators/amx/fp8-moe.hpp:28-29](), [kt-kernel/operators/amx/moe_base.hpp:38-39](), [kt-kernel/operators/amx/fp8-moe.hpp:93-101]()

---

## Implementation Architecture

### Memory Layout: Tile-Aware Preprocessing

To exploit AMX, KTransformers introduces **AMX Tiling-aware memory preprocessing**. Expert weight matrices are pre-rearranged into sub-matrices matching AMX Tile register dimensions (e.g., 16x64 for Int8/Int4). This eliminates dynamic transposition overhead during inference [doc/en/AMX.md:78-82]().

**Key Layout Features:**
- **Alignment**: Sub-matrix start addresses are strictly aligned to 64 bytes to avoid cache line splits [doc/en/AMX.md:82]().
- **Symmetric Group-wise Quantization**: For Int8/Int4, each column forms a group sharing a scale factor stored separately to maintain alignment for tile data [doc/en/AMX.md:84-85]().
- **AWQ Int4**: Implemented with group-wise scales and zero-points (KGroup Int4 with zeros) [kt-kernel/operators/amx/awq-moe.hpp:11-12]().
- **FP8 Block-wise**: Supports 128x128 block-wise scales for DeepSeek V3.2 native inference [kt-kernel/operators/amx/fp8-moe.hpp:8-9]().

### Cache-Friendly Kernel Design

KTransformers uses blocking strategies to keep working sets within the CPU cache hierarchy. The `AMX_MOE_BASE` class manages shared memory buffers across NUMA nodes [kt-kernel/operators/amx/moe_base.hpp:147]().

```mermaid
graph TD
    subgraph "Expert Task Execution"
        LoadW["load_weights()<br/>(load_weights)"]
        TaskSplit["do_work_stealing_job<br/>(WorkerPool)"]
    end
    
    subgraph "Memory Buffers"
        BufA["BufferA<br/>(Activation)"]
        BufB["BufferB<br/>(Weights/Scales)"]
        BufC["BufferC<br/>(Output)"]
    end
    
    subgraph "Execution Pipeline"
        TileCfg["_tile_loadconfig"]
        Gemm["do_gate_up_gemm<br/>do_down_gemm"]
        Compute["amx::vec_mul_kgroup"]
        TileRel["_tile_release"]
    end
    
    LoadW --> BufB
    TaskSplit --> TileCfg
    TileCfg --> Gemm
    Gemm --> Compute
    Compute --> TileRel
    TileRel --> BufC
```

Sources: [kt-kernel/operators/amx/moe_base.hpp:87-148](), [kt-kernel/operators/amx/awq-moe.hpp:277-285](), [kt-kernel/operators/amx/fp8-moe.hpp:93-101]()

---

### Dynamic Kernel Selection: Prefill vs Decode

KTransformers selects different execution paths based on the query length (`qlen`).

| Mode | Threshold Logic | Implementation |
| :--- | :--- | :--- |
| **Prefill** | `qlen > 1` | `forward_prefill` utilizing matrix-matrix optimizations [kt-kernel/operators/amx/moe_base.hpp:166-167]() |
| **Decode** | `qlen == 1` | `forward_decode` optimized for low-latency vector-matrix operations [kt-kernel/operators/amx/moe_base.hpp:168-169]() |

Sources: [kt-kernel/operators/amx/moe_base.hpp:165-171]()

---

## Performance Characteristics

### Benchmark Results (Xeon 4th Gen)
Thanks to AMX optimizations, KTransformers achieves significant prefill performance gains:
- **Workstation (Xeon 4 + RTX 4090)**: Up to **347 tokens/s** prefill performance for Qwen3MoE [doc/en/AMX.md:19]().
- **Efficiency**: AMX can provide up to **4 TOPS** of compute power per core, 8 times the performance of AVX-512 [doc/en/AMX.md:65]().

### Precision Support
- **BF16**: Native inference without quantization [doc/en/AMX.md:2]().
- **Int8**: Symmetric Group-wise Quantization [doc/en/AMX.md:84]().
- **Int4 (AWQ)**: KGroup Int4 with zeros and group-wise scales [kt-kernel/operators/amx/awq-moe.hpp:11-12]().
- **FP8**: 128x128 block-wise FP8 for DeepSeek V3.2 [kt-kernel/operators/amx/fp8-moe.hpp:8-9]().

---

## Build and Configuration

### Hardware Detection
The codebase detects AMX availability at compile-time using preprocessor macros and includes the relevant intrinsics [kt-kernel/operators/amx/moe_base.hpp:15]().

### Usage in SGLang/Server
To use the AMX backend, specify the appropriate optimization rule in the startup command:

```bash
# AMX backend for Qwen3MoE
python ktransformers/server/main.py \
    --architectures Qwen3MoeForCausalLM \
    --model_path <model_dir> \
    --gguf_path <gguf_dir> \
    --optimize_config_path ktransformers/optimize/optimize_rules/Qwen3Moe-serve-amx.yaml \
    --backend_type balance_serve
```
*Note: Currently, Qwen3MoE with AMX requires BF16 GGUF weights [doc/en/AMX.md:27-30]().*

Sources: [doc/en/AMX.md:21-30](), [kt-kernel/operators/amx/moe_base.hpp:1-15]()

---

## Related Verification Tools
- `write_weights`: C++ function to persist rearranged AMX-friendly weights to disk (`.kt` files) [kt-kernel/operators/amx/moe.hpp:41-63]().
- `read_weights`: C++ function to load pre-rearranged weights from disk during model initialization [kt-kernel/operators/amx/moe.hpp:65-90]().
- `verify_load_right`: Debug utility to ensure memory-mapped or loaded weights match expected patterns [kt-kernel/operators/amx/moe.hpp:97-123]().

Sources: [kt-kernel/operators/amx/moe.hpp:41-123](), [kt-kernel/operators/amx/awq-moe.hpp:51-70]()

---

# Page: AMX Kernel Implementation

# AMX Kernel Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kt-kernel/bench/bench_write_buffer.py](kt-kernel/bench/bench_write_buffer.py)
- [kt-kernel/examples/test_bf16_moe.py](kt-kernel/examples/test_bf16_moe.py)
- [kt-kernel/examples/test_write_buffer.py](kt-kernel/examples/test_write_buffer.py)
- [kt-kernel/operators/amx/awq-moe.hpp](kt-kernel/operators/amx/awq-moe.hpp)
- [kt-kernel/operators/amx/bf16-moe.hpp](kt-kernel/operators/amx/bf16-moe.hpp)
- [kt-kernel/operators/amx/fp8-moe.hpp](kt-kernel/operators/amx/fp8-moe.hpp)
- [kt-kernel/operators/amx/k2-moe.hpp](kt-kernel/operators/amx/k2-moe.hpp)
- [kt-kernel/operators/amx/la/amx_buffers.hpp](kt-kernel/operators/amx/la/amx_buffers.hpp)
- [kt-kernel/operators/amx/la/amx_kernels.hpp](kt-kernel/operators/amx/la/amx_kernels.hpp)
- [kt-kernel/operators/amx/la/amx_quantization.hpp](kt-kernel/operators/amx/la/amx_quantization.hpp)
- [kt-kernel/operators/amx/la/amx_raw_kernels.hpp](kt-kernel/operators/amx/la/amx_raw_kernels.hpp)
- [kt-kernel/operators/amx/la/utils.hpp](kt-kernel/operators/amx/la/utils.hpp)
- [kt-kernel/operators/amx/moe.hpp](kt-kernel/operators/amx/moe.hpp)
- [kt-kernel/operators/amx/moe_base.hpp](kt-kernel/operators/amx/moe_base.hpp)

</details>



This page documents the implementation details of AMX-accelerated kernels in KTransformers, focusing on the GEMM operators, buffer management, and the `AMX_MOE_BASE` architecture for MoE inference. For background on AMX instructions and optimization principles, see [Intel AMX Optimization](7.1). For fallback implementations, see [AVX/AVX512 Support](7.3).

## Overview

The AMX kernel implementation provides high-performance matrix multiplication for MoE layers using Intel Advanced Matrix Extensions (AMX). The system dispatches to optimized GEMM implementations based on input shape, quantization format, and hardware capabilities.

**Core Components:**

- **GEMM Kernels**: Template-based kernels using `_tile_dpb*` intrinsics for BF16, INT8, INT4, and FP8 quantization.
- **Dispatch Logic**: Runtime selection between `mat_mul` (batch) and `vec_mul` (single-row) variants based on `qlen`.
- **Buffer Management**: Memory layout transformations for optimal tile register access patterns.
- **Quantization Support**: K2 (INT4), AWQ (INT4+zero-point), FP8 (block-wise), and Native BF16 variants.
- **MoE Operators**: `AMX_K2_MOE_TP`, `AMX_AWQ_MOE_TP`, `AMX_FP8_MOE_TP`, and `AMX_BF16_MOE_TP`.

**Dispatch Strategy:**

```cpp
// Threshold-based dispatch in do_gate_up_gemm/do_down_gemm
if (qlen > 4 * config_.expert_num / config_.num_experts_per_tok) {
  amx::mat_mul_kgroup(m, n, k, group_size, ba, bb, bc, ith, nth);  // Batch GEMM
} else {
  amx::vec_mul_kgroup(m, n, k, group_size, ba, bb, bc, ith, nth);  // Optimized vec-mat
}
```

Sources: [kt-kernel/operators/amx/k2-moe.hpp:93-100](), [kt-kernel/operators/amx/awq-moe.hpp:25-27](), [kt-kernel/operators/amx/fp8-moe.hpp:86-101](), [kt-kernel/operators/amx/bf16-moe.hpp:97-101]()

## Kernel Architecture

### GEMM Kernel Types

The system implements multiple GEMM kernel variants optimized for different data types and tile configurations using a CRTP (Curiously Recurring Template Pattern) base class `AMX_MOE_BASE`.

```mermaid
graph TB
    subgraph "Base Kernel Templates"
        GemmKernel133["GemmKernel133&lt;TILE_K=32&gt;<br/>3x1 tile layout<br/>INT8/INT4 support"]
        GemmKernel224BF["GemmKernel224BF16<br/>2x2 tile layout<br/>BF16 support"]
        GemmKernel224Int8["GemmKernel224Int8<br/>2x2 tile layout<br/>INT8, TILE_K=64"]
        GemmKernel224Int4["GemmKernel224Int4<br/>2x2 tile layout<br/>INT4, TILE_K=64"]
        GemmKernel224FP8["GemmKernel224FP8<br/>2x2 tile layout<br/>FP8 (E4M3) support"]
    end
    
    subgraph "Specialized Kernels"
        Int4SmallKGroup["GemmKernel224Int4SmallKGroup<br/>TILE_K=32<br/>K-group quantization"]
        FP8Block["GemmKernel224FP8<br/>Block-wise scaling"]
    end
    
    subgraph "Core Parameters"
        TILE_M["TILE_M: 16"]
        TILE_N["TILE_N: 16"]
        TILE_K["TILE_K: 32 or 64"]
        M_STEP["M_STEP: 32"]
        N_STEP["N_STEP: 32"]
    end
    
    GemmKernel224Int4 --> Int4SmallKGroup
    GemmKernel224FP8 --> FP8Block
    
    GemmKernel224BF --> TILE_M
    GemmKernel224Int8 --> TILE_N
    Int4SmallKGroup --> TILE_K
```

**Diagram: AMX GEMM Kernel Hierarchy**

Sources: [kt-kernel/operators/amx/la/amx_kernels.hpp:88-133](), [kt-kernel/operators/amx/la/amx_raw_kernels.hpp:17-32](), [kt-kernel/operators/amx/la/amx_kernels.hpp:1063-1338](), [kt-kernel/operators/amx/k2-moe.hpp:27-28](), [kt-kernel/operators/amx/fp8-moe.hpp:28-29]()

### Tile Configuration

AMX kernels configure tile registers through `TileConfig`. For a 2x2 configuration like `GemmKernel224BF16`, the registers are partitioned for inputs (A, B) and accumulators (C).

```mermaid
graph LR
    subgraph "Tile Register Layout (2x2 BF16)"
        TMM0["TMM0<br/>A[0:16, 0:32]<br/>input row 0-15"]
        TMM1["TMM1<br/>A[16:32, 0:32]<br/>input row 16-31"]
        TMM2["TMM2<br/>B[0:16, 0:32]<br/>weight col 0-15"]
        TMM3["TMM3<br/>B[16:32, 0:32]<br/>weight col 16-31"]
        TMM4["TMM4<br/>C[0:16, 0:16]<br/>output tile 0,0"]
        TMM5["TMM5<br/>C[0:16, 16:32]<br/>output tile 0,1"]
        TMM6["TMM6<br/>C[16:32, 0:16]<br/>output tile 1,0"]
        TMM7["TMM7<br/>C[16:32, 16:32]<br/>output tile 1,1"]
    end
    
    TMM0 --> |"_tile_dpbf16ps"| TMM4
    TMM0 --> |"_tile_dpbf16ps"| TMM5
    TMM1 --> |"_tile_dpbf16ps"| TMM6
    TMM1 --> |"_tile_dpbf16ps"| TMM7
    TMM2 --> TMM4
    TMM2 --> TMM6
    TMM3 --> TMM5
    TMM3 --> TMM7
```

**Diagram: AMX Tile Register Layout for 2x2 BF16 Configuration**

Sources: [kt-kernel/operators/amx/la/amx_raw_kernels.hpp:42-58](), [kt-kernel/operators/amx/la/amx_raw_kernels.hpp:113-120]()

## Buffer Management System

The buffer system manages memory layout transformations for optimal AMX performance, supporting various quantization formats.

### Buffer Classes

- `BufferAImpl`: Input activation buffer with row-wise scaling [kt-kernel/operators/amx/la/amx_buffers.hpp:20-124]().
- `BufferAKGroupImpl`: Input activation buffer with k-group scaling [kt-kernel/operators/amx/la/amx_buffers.hpp:338-443]().
- `BufferBInt4KGroupImpl`: Packed INT4 weights with k-group scales [kt-kernel/operators/amx/la/amx_buffers.hpp:989-1045]().
- `BufferBFP8Impl`: FP8 weights with block-wise scaling [kt-kernel/operators/amx/la/amx_raw_buffers.hpp:178-230]().
- `BufferBBF16Impl`: Native BF16 weights in VNNI layout [kt-kernel/operators/amx/la/amx_raw_buffers.hpp:102-114]().

### Layout Transformations

Buffers use a blocked physical layout to match AMX tile access patterns. For example, `BufferABF16Impl` uses a 5D layout: `a[k_blocks][m_blocks][k_steps][M_STEP][K_STEP]` [kt-kernel/operators/amx/la/amx_raw_buffers.hpp:39-48]().

Weights in `BufferBBF16Impl` are transposed into a VNNI-compatible layout: `b[n_blocks][k_blocks][n_steps][k_steps][N_STEP][K_STEP]` with internal 16x16 transposes using `transpose_16x16_32bit` [kt-kernel/operators/amx/la/amx_raw_buffers.hpp:102-114]().

Sources: [kt-kernel/operators/amx/la/amx_raw_buffers.hpp:39-114](), [kt-kernel/operators/amx/la/amx_utils.hpp:19]()

## MoE Operator Implementation

The `AMX_MOE_BASE` class provides the foundation for specific MoE operators like `AMX_K2_MOE_TP` and `AMX_BF16_MOE_TP`.

### Architecture Overview

```mermaid
graph TB
    subgraph "Weight Storage (Expert Tensors)"
        gate_bb_["gate_bb_[expert_num]<br/>BufferB instances"]
        up_bb_["up_bb_[expert_num]<br/>BufferB instances"]
        down_bb_["down_bb_[expert_num]<br/>BufferB instances"]
    end
    
    subgraph "Scratch Memory Pools (NUMA-aware)"
        gate_up_ba_pool_["gate_up_ba_pool_<br/>Shared BufferA pool"]
        gate_bc_pool_["gate_bc_pool_<br/>Shared BufferC pool"]
        up_bc_pool_["up_bc_pool_<br/>Shared BufferC pool"]
        down_ba_pool_["down_ba_pool_<br/>Shared BufferA pool"]
        down_bc_pool_["down_bc_pool_<br/>Shared BufferC pool"]
    end
    
    subgraph "Buffer Instances"
        gate_up_ba_["gate_up_ba_[i]<br/>Points into pool"]
        gate_bc_["gate_bc_[i]<br/>Points into pool"]
        up_bc_["up_bc_[i]<br/>Points into pool"]
        down_ba_["down_ba_[i]<br/>Points into pool"]
        down_bc_["down_bc_[i]<br/>Points into pool"]
    end
    
    gate_up_ba_pool_ --> gate_up_ba_
    gate_bb_ --> |"GEMM"| gate_bc_
    up_bb_ --> |"GEMM"| up_bc_
    down_bb_ --> |"GEMM"| down_bc_
```

**Diagram: AMX MoE Operator Architecture**

Sources: [kt-kernel/operators/amx/moe_base.hpp:56-75](), [kt-kernel/operators/amx/moe_base.hpp:133-145](), [kt-kernel/operators/amx/moe_base.hpp:147]()

### Forward Pass Execution

The forward pass dispatches between `forward_prefill` (batch) and `forward_decode` (single-token) logic.

**Prefill Flow:**
1. **Gather**: Collect tokens belonging to local experts into `m_local_input_` [kt-kernel/operators/amx/moe_base.hpp:179-204]().
2. **Quantize Input**: Use `BufferA::from_mat` to convert gathered tokens to AMX-friendly format in `gate_up_ba_` [kt-kernel/operators/amx/moe_base.hpp:226-231]().
3. **Gate/Up GEMM**: Perform parallel matrix multiplication using `do_gate_up_gemm` [kt-kernel/operators/amx/moe_base.hpp:236-248]().
4. **Activation**: Apply SiLU activation and element-wise multiplication on `gate_bc_` and `up_bc_` [kt-kernel/operators/amx/moe_base.hpp:251-272]().
5. **Quantize Activation**: Convert activation results for the down projection into `down_ba_` [kt-kernel/operators/amx/moe_base.hpp:276-281]().
6. **Down GEMM**: Perform parallel matrix multiplication for the down projection [kt-kernel/operators/amx/moe_base.hpp:286-291]().
7. **Scatter**: Weighted accumulation of expert outputs back to the original sequence order in `output` [kt-kernel/operators/amx/moe_base.hpp:294-315]().

Sources: [kt-kernel/operators/amx/moe_base.hpp:179-315]()

## Specific Operator Variants

### K2 INT4 MoE (`AMX_K2_MOE_TP`)
Implemented for Kimi-K2, using `GemmKernel224Int4SmallKGroup`. It supports symmetric INT4 quantization with group-wise scales.
- **Weight Loading**: Loads packed INT4 from `config_.gate_proj` and scales from `config_.gate_scale` using `from_raw_mat` [kt-kernel/operators/amx/k2-moe.hpp:133-166]().
- **GEMM**: Dispatches to `amx::mat_mul_kgroup` or `amx::vec_mul_kgroup` based on `qlen` threshold [kt-kernel/operators/amx/k2-moe.hpp:86-112]().

### BF16 MoE (`AMX_BF16_MOE_TP`)
Native BF16 inference without quantization, using `GemmKernel224BF16`.
- **Buffer**: Uses `BufferABF16Impl` and `BufferBBF16Impl` which handle native `ggml_bf16_t` [kt-kernel/operators/amx/bf16-moe.hpp:66-84]().
- **Kernel**: Uses `_tile_dpbf16ps` for accumulation into FP32 tiles [kt-kernel/operators/amx/la/amx_raw_kernels.hpp:113-120]().

### AWQ INT4 MoE (`AMX_AWQ_MOE_TP`)
Supports INT4 quantization with zero-points for models like Qwen.
- **Buffer**: `BufferBInt4WithZeroImpl` stores packed weights, scales, and pre-calculated zero-point offsets (`mins`) [kt-kernel/operators/amx/awq-moe.hpp:486-538]().
- **Weight Loading**: Supports loading from offline pre-quantized weights or online quantization via AWQ logic [kt-kernel/operators/amx/awq-moe.hpp:245-314]().

Sources: [kt-kernel/operators/amx/k2-moe.hpp:27-28](), [kt-kernel/operators/amx/bf16-moe.hpp:31-32](), [kt-kernel/operators/amx/awq-moe.hpp:29-30]()

## Performance Tuning

### Dynamic Scheduling
The MoE operators use a `WorkerPool` to parallelize expert computations. Work is distributed as "work-stealing jobs" across available CPU cores, often partitioned by NUMA node [kt-kernel/operators/amx/k2-moe.hpp:135-151](), [kt-kernel/operators/amx/moe_base.hpp:147]().

### Cache-Friendly Design
Kernels are designed with multi-level blocking (M, N, K) to maximize cache hits. For instance, `GemmKernel224Int8` uses `N_BLOCK=64` and `K_BLOCK=3584` to fit working sets within CPU caches [kt-kernel/operators/amx/la/amx_kernels.hpp:823-824]().

### Tile-Aware Layout
The `BufferB` implementations ensure that weights are pre-packed and transposed into the exact layout expected by AMX tile registers. For BF16, this involves a VNNI layout transformation [kt-kernel/operators/amx/la/amx_raw_buffers.hpp:102-114]().

Sources: [kt-kernel/operators/amx/la/amx_kernels.hpp:823-831](), [kt-kernel/operators/amx/la/amx_raw_buffers.hpp:102-114](), [kt-kernel/operators/amx/moe_base.hpp:236-248]()

---

# Page: AVX/AVX512 Support

# AVX/AVX512 Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/kt-kernel/AVX2-Tutorial.md](doc/en/kt-kernel/AVX2-Tutorial.md)
- [doc/zh/AVX2-Tutorial_zh.md](doc/zh/AVX2-Tutorial_zh.md)
- [kt-kernel/operators/avx2/avx2_bf16_gemm.hpp](kt-kernel/operators/avx2/avx2_bf16_gemm.hpp)
- [kt-kernel/operators/avx2/avx2_bf16_utils.hpp](kt-kernel/operators/avx2/avx2_bf16_utils.hpp)
- [kt-kernel/operators/avx2/bf16-moe.hpp](kt-kernel/operators/avx2/bf16-moe.hpp)
- [kt-kernel/operators/avx2/fp8-moe.hpp](kt-kernel/operators/avx2/fp8-moe.hpp)
- [kt-kernel/operators/avx2/fp8_dequant.hpp](kt-kernel/operators/avx2/fp8_dequant.hpp)
- [kt-kernel/operators/avx2/gptq_int4-moe.hpp](kt-kernel/operators/avx2/gptq_int4-moe.hpp)
- [kt-kernel/operators/avx2/gptq_int4_avxvnni-moe.hpp](kt-kernel/operators/avx2/gptq_int4_avxvnni-moe.hpp)
- [kt-kernel/operators/avx2/rawint4-moe.hpp](kt-kernel/operators/avx2/rawint4-moe.hpp)
- [kt-kernel/operators/avx2/rawint4_avxvnni-moe.hpp](kt-kernel/operators/avx2/rawint4_avxvnni-moe.hpp)
- [kt-kernel/test/per_commit/test_moe_gptq_int4_accuracy.py](kt-kernel/test/per_commit/test_moe_gptq_int4_accuracy.py)
- [kt-kernel/test/per_commit/test_moe_rawint4_accuracy.py](kt-kernel/test/per_commit/test_moe_rawint4_accuracy.py)

</details>



## Purpose and Scope

This page documents AVX and AVX512 instruction set support in KTransformers' CPU inference kernels. It covers:
- Implementation of AVX2 and AVX512 variants for multiple precisions (BF16, FP8, GPTQ_INT4, RAWINT4).
- How AVX512/AVX2 kernels complement AMX kernels as fallback and low-latency alternatives.
- Runtime kernel selection and support for AVX-VNNI extensions.
- Specialized implementations for Kimi-style RAWINT4 weights on non-AMX hardware.

For AMX-specific implementation details, see [AMX Kernel Implementation]().

## Architecture Overview

KTransformers implements a multi-tier CPU acceleration strategy. AVX512 and AVX2 kernels serve three critical roles:
1. **Fallback kernels**: Providing high-performance execution on hardware lacking AMX (e.g., Intel Haswell/Skylake, AMD Zen series) [doc/en/kt-kernel/AVX2-Tutorial.md:3-32]().
2. **Low-latency kernels**: Handling small batch sizes (decode phase) where AMX tile configuration overhead may be suboptimal.
3. **Broad Format Support**: Supporting diverse quantization schemes including GPTQ, FP8, and RAWINT4 (Kimi-native) [doc/en/kt-kernel/AVX2-Tutorial.md:20-27]().

### SIMD Backend Hierarchy and Selection

```mermaid
graph TB
    subgraph Input["Runtime Configuration"]
        Method["--kt-method (BF16, FP8, GPTQ_INT4, RAWINT4)"]
        CPU_Flags["CPU Features (lscpu)"]
    end
    
    subgraph Selection["kt-kernel Dispatcher"]
        IsAMX{"AMX Supported?"}
        IsVNNI{"AVX-VNNI / AVX512?"}
        FallBack["AVX2 Fallback"]
    end

    subgraph Backends["Kernel Implementations"]
        AMX["AMX Kernels<br/>(TDPBF16PS / TDPBUSD)"]
        VNNI["VNNI Kernels<br/>(VPDPBUSD / AVX-VNNI-256)"]
        AVX2["Standard AVX2<br/>(VFMADD231PS / LUT)"]
    end

    Input --> Selection
    Selection --> IsAMX
    IsAMX -- "Yes" --> AMX
    IsAMX -- "No" --> IsVNNI
    IsVNNI -- "Yes" --> VNNI
    IsVNNI -- "No" --> FallBack
    FallBack --> AVX2
    
    subgraph AVX2_Ops["AVX2 Operator Classes"]
        BF16_OP["AVX2_BF16_MOE_TP"]
        FP8_OP["AVX2_FP8_MOE_TP"]
        RAW_OP["AVX2RawInt4_MOE"]
        GPTQ_OP["AVX2GPTQInt4_MOE"]
    end
    
    AVX2 --> BF16_OP
    AVX2 --> FP8_OP
    AVX2 --> RAW_OP
    AVX2 --> GPTQ_OP
```
**Sources**: [doc/en/kt-kernel/AVX2-Tutorial.md:75-77](), [kt-kernel/test/per_commit/test_moe_rawint4_accuracy.py:146-160](), [kt-kernel/operators/avx2/rawint4_avxvnni-moe.hpp:1-16]()

## AVX2 Implementation Details

On hardware lacking AMX/AVX512, KTransformers provides specialized AVX2 operators. These use 256-bit registers (`__m256`) and specific utility functions for quantization.

### BF16 MoE (AVX2)
The BF16 implementation performs on-the-fly conversion since AVX2 lacks native BF16 arithmetic.
- **Conversion**: BF16 values are loaded into 32-bit registers by shifting left 16 bits [kt-kernel/operators/avx2/avx2_bf16_utils.hpp:26-30]().
- **GEMM**: `gemm_bf16` implements the core loop using `_mm256_fmadd_ps` for FP32 accumulation [kt-kernel/operators/avx2/avx2_bf16_gemm.hpp:165-195]().
- **Layout**: Uses row-major storage for weights, avoiding the 16x16 tile transposition required for AMX [kt-kernel/operators/avx2/bf16-moe.hpp:8-12]().

### FP8 MoE (AVX2)
Uses a Lookup Table (LUT) approach for E4M3 dequantization.
- **LUT**: A 256-entry table initialized at startup maps FP8 to FP32 [kt-kernel/operators/avx2/fp8_dequant.hpp:26-52]().
- **Vectorized Lookup**: Employs `_mm256_i32gather_ps` to perform 8 parallel lookups from the LUT using zero-extended indices [kt-kernel/operators/avx2/fp8_dequant.hpp:70-77]().

### RAWINT4 (Kimi Native) Support
KTransformers provides two specialized backends for the Kimi RAWINT4 layout (signed int4 packed 2 per byte, BF16 scales):
1. **AVX2 Standard**: Uses bit-shifts to unpack nibbles and performs dequantization to FP32 before multiplication [kt-kernel/operators/avx2/rawint4-moe.hpp:23-29]().
2. **AVX-VNNI-256**: For CPUs supporting AVX-VNNI (e.g., Intel 12th Gen+), it quantizes activations to int8 on-the-fly and uses `dpbusd` for group-wise inner products [kt-kernel/operators/avx2/rawint4_avxvnni-moe.hpp:11-16]().

**Sources**: [kt-kernel/operators/avx2/rawint4-moe.hpp:1-9](), [kt-kernel/operators/avx2/rawint4_avxvnni-moe.hpp:1-16](), [kt-kernel/operators/avx2/fp8-moe.hpp:8-11]()

## Data Flow and Code Entities

The AVX backends utilize a CRTP (Curiously Recurring Template Pattern) structure to maximize performance while maintaining a clean MoE interface.

```mermaid
classDiagram
    class AVX2_MOE_BASE {
        <<template>>
        +GeneralMOEConfig config_
        +load_weights()
        +forward()
    }
    class AVX2_BF16_MOE_TP {
        +derived_init()
        +do_gate_up_gemm()
        +write_weights_to_buffer()
    }
    class GemmKernelAVX2RawInt4 {
        +struct BufferA
        +struct BufferB
        +struct BufferC
        +gemm_rawint4()
    }
    class GemmKernelAVXVNNI256RawInt4 {
        +quantize_activation_group_u8()
        +from_raw_mat()
    }

    AVX2_MOE_BASE <|-- AVX2_BF16_MOE_TP
    AVX2_BF16_MOE_TP ..> GemmKernelAVX2BF16 : uses
    AVX2RawInt4_MOE ..> GemmKernelAVX2RawInt4 : uses
    AVXVNNI256RawInt4_MOE ..> GemmKernelAVXVNNI256RawInt4 : uses
```

### Key Buffer Structures
- **BufferA**: Input activations. In `avxvnni_rawint4`, this buffer also handles the on-the-fly quantization of BF16 inputs to int8 [kt-kernel/operators/avx2/rawint4_avxvnni-moe.hpp:55-75]().
- **BufferB**: Weights. For `RAWINT4`, this stores packed uint8 nibbles. The `from_raw_mat` function handles the unpacking and sign-correction (value = nibble - 8) [kt-kernel/operators/avx2/rawint4-moe.hpp:23-29]().
- **BufferC**: Output buffer. Usually FP32, converted back to BF16 via `store_fp32_to_bf16` [kt-kernel/operators/avx2/avx2_bf16_utils.hpp:35-48]().

**Sources**: [kt-kernel/operators/avx2/bf16-moe.hpp:19-21](), [kt-kernel/operators/avx2/rawint4-moe.hpp:47-117](), [kt-kernel/operators/avx2/rawint4_avxvnni-moe.hpp:93-176]()

## Running on AVX2-only CPUs

KTransformers supports running large models on older hardware (Haswell+) by falling back to AVX2 kernels.

### Installation and Forcing AVX2
On machines that support AMX or AVX512, users can force the AVX2 path for debugging or latency comparison:
```bash
export KT_RAWINT4_BACKEND=avx2
export CPUINFER_CPU_INSTRUCT=AVX2
export CPUINFER_ENABLE_AMX=OFF
./install.sh kt-kernel --manual
```
[doc/en/kt-kernel/AVX2-Tutorial.md:50-57]()

### Performance Tuning
| Parameter | Recommendation |
| :--- | :--- |
| `--kt-cpuinfer` | Set to the number of **physical cores** [doc/en/kt-kernel/AVX2-Tutorial.md:208-209](). |
| `--kt-threadpool-count` | Set to the number of **NUMA nodes** [doc/en/kt-kernel/AVX2-Tutorial.md:209-210](). |
| Memory Type | DDR5 high-frequency memory is recommended due to bandwidth bottlenecks [doc/en/kt-kernel/AVX2-Tutorial.md:211](). |

### Verification
```bash
# Verify loaded variant
python -c "import kt_kernel; print(kt_kernel.__cpu_variant__)"
# Expected: avx2
```
[doc/en/kt-kernel/AVX2-Tutorial.md:67-69]()

**Sources**: [doc/en/kt-kernel/AVX2-Tutorial.md:50-73](), [doc/en/kt-kernel/AVX2-Tutorial.md:206-212]()

---

# Page: llamafile Backend

# llamafile Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kt-kernel/operators/llamafile/moe.hpp](kt-kernel/operators/llamafile/moe.hpp)
- [kt-kernel/python/experts_base.py](kt-kernel/python/experts_base.py)
- [kt-kernel/python/utils/llamafile.py](kt-kernel/python/utils/llamafile.py)
- [kt-kernel/python/utils/moe_kernel.py](kt-kernel/python/utils/moe_kernel.py)
- [third_party/llamafile/iqk_mul_mat.inc](third_party/llamafile/iqk_mul_mat.inc)
- [third_party/llamafile/iqk_mul_mat_arm.inc](third_party/llamafile/iqk_mul_mat_arm.inc)
- [third_party/llamafile/sgemm.cpp](third_party/llamafile/sgemm.cpp)
- [third_party/llamafile/sgemm.h](third_party/llamafile/sgemm.h)
- [third_party/llamafile/tinyblas_cpu_sgemm.inc](third_party/llamafile/tinyblas_cpu_sgemm.inc)

</details>



## Purpose and Scope

The llamafile backend provides a universal CPU inference backend for `kt-kernel` that supports any CPU with AVX2 or better instruction sets. It serves as the fallback and maximum-compatibility option when AMX or advanced AVX512 capabilities are unavailable. This backend uses GGUF-format weights directly without requiring weight conversion, making it the easiest path for deployment across diverse CPU architectures.

For AMX-optimized inference, see [AMX Kernel Implementation (7.2)](). For general MoE operator system overview, see [MoE Operator System (4.2)](). For CPU-specific optimizations, see [AVX/AVX512 Support (7.3)]().

---

## Overview

The llamafile backend is built on top of the llamafile project's highly optimized BLAS kernels, adapted for KTransformers' MoE inference needs. It provides:

- **Universal CPU Support**: Works on any x86-64 CPU with AVX2 (Intel Haswell 2013+, AMD Zen+) or ARM CPUs with NEON. [third_party/llamafile/sgemm.cpp:93-156]()
- **GGUF Native Loading**: Loads pre-quantized GGUF weights directly from disk via memory mapping using a singleton `GGUFLoader`. [kt-kernel/python/utils/llamafile.py:76-79](), [kt-kernel/python/utils/llamafile.py:158-195]()
- **Multiple Quantization Formats**: Supports Q4_K, Q8_0, and various i-quant (IQ) types through specialized dequantizers. [third_party/llamafile/iqk_mul_mat.inc:72-74](), [third_party/llamafile/iqk_mul_mat.inc:181-356]()
- **Architecture-Specific Variants**: Automatically selects optimal kernel variants (AVX2, AVX512F, Zen4, ARM82) at runtime. [third_party/llamafile/sgemm.cpp:32-162]()

The backend is selected using `--kt-method LLAMAFILE` in SGLang integration or `method="LLAMAFILE"` in the Python API. [kt-kernel/python/utils/llamafile.py:43]()

**Sources:** [third_party/llamafile/iqk_mul_mat.inc:1-70](), [kt-kernel/python/utils/llamafile.py:21-66](), [third_party/llamafile/sgemm.cpp:32-162]()

---

## System Architecture

### Integration with kt-kernel

```mermaid
graph TB
    subgraph "Python Layer"
        LMoEWrapper["LlamafileMoEWrapper"]
        GGUFLoader["GGUFLoader (Singleton)"]
    end
    
    subgraph "C++ Extension Layer (kt_kernel_ext)"
        CPUInfer["CPUInfer Thread Pool"]
        MOEConfig["MOEConfig Struct"]
        MOE["MOE Class"]
    end
    
    subgraph "llamafile Backend (C++)"
        LLAMA_MOE_TP["LLAMA_MOE_TP Class"]
        
        subgraph "SGEMM Operations"
            SGEMMDispatch["llamafile_sgemm() Dispatch"]
            TinyBLAS["tinyBLAS Template"]
        end
        
        subgraph "MoE Operations"
            IQKMoE["iqk_mul_mat_moe() Dispatch"]
            IQKZen4["iqk_mul_mat_moe_zen4"]
            IQKARM["iqk_mul_mat_moe_arm82"]
        end
    end
    
    subgraph "Weight Storage"
        GGUF["GGUF Files<br/>(Q4_K, Q8_0, IQx)"]
    end
    
    LMoEWrapper --> GGUFLoader
    LMoEWrapper --> |"submit"| CPUInfer
    CPUInfer --> MOE
    MOE --> LLAMA_MOE_TP
    
    LLAMA_MOE_TP --> SGEMMDispatch
    LLAMA_MOE_TP --> IQKMoE
    
    SGEMMDispatch --> TinyBLAS
    IQKMoE --> IQKZen4
    IQKMoE --> IQKARM
    
    GGUF --> LMoEWrapper
```

**llamafile Backend Integration Architecture**

The llamafile backend integrates through `LlamafileMoEWrapper`, which handles GGUF weight loading and TP (Tensor Parallel) block alignment. [kt-kernel/python/utils/llamafile.py:21-138](). The C++ core `LLAMA_MOE_TP` implements the actual matrix operations using specialized llamafile kernels. [kt-kernel/operators/llamafile/moe.hpp:34-93](). The `LlamafileMoEWrapper` uses a `GGUFLoader` to extract tensors like `blk.N.ffn_gate_expt.M.weight` directly from the GGUF file. [kt-kernel/python/utils/llamafile.py:177-185]()

**Sources:** [kt-kernel/python/utils/llamafile.py:21-138](), [kt-kernel/operators/llamafile/moe.hpp:34-93](), [third_party/llamafile/sgemm.h:53-65](), [kt-kernel/python/utils/llamafile.py:177-185]()

---

## Runtime CPU Detection and Kernel Dispatch

### CPU Variant Selection

The llamafile backend uses a static initializer `GemmFuncs` to detect CPU features and bind the most efficient function pointers at library load time. [third_party/llamafile/sgemm.cpp:32-39]()

```mermaid
graph LR
    subgraph "Feature Detection (sgemm.cpp)"
        CheckX86["Check x86_64 Features"]
        CheckARM["Check aarch64 Features"]
    end
    
    subgraph "Kernel Selection"
        Zen4["llamafile_sgemm_amd_zen4<br/>(AVX512 + VNNI + BF16)"]
        AVX512["llamafile_sgemm_amd_avx512f"]
        AVX2["llamafile_sgemm_amd_avx2"]
        ARM82["llamafile_sgemm_arm82"]
    end
    
    CheckX86 --> |"__AVX512BF16__"| Zen4
    CheckX86 --> |"__AVX512F__"| AVX512
    CheckX86 --> |"__AVX2__"| AVX2
    CheckARM --> |"__aarch64__"| ARM82
    
    Zen4 --> GemmFuncs["GemmFuncs.sgemm"]
    AVX512 --> GemmFuncs
    AVX2 --> GemmFuncs
    ARM82 --> GemmFuncs
```

**CPU Variant Selection and Dispatch**

The `GemmFuncs` struct provides a unified interface for `sgemm`, `mixmul`, and `iqk_mixmul` (MoE) operations. [third_party/llamafile/sgemm.cpp:32-162](). On ARM64, it defaults to `llamafile_sgemm_arm82` if the architecture is detected. [third_party/llamafile/sgemm.cpp:143-151]()

**Sources:** [third_party/llamafile/sgemm.cpp:32-162](), [third_party/llamafile/sgemm.h:15-80]()

---

## GGUF Weight Format Support

### Weight Format Compatibility

The llamafile backend supports a wide range of GGML types. [third_party/llamafile/iqk_mul_mat.inc:72-74](). Specifically, it includes optimized paths for:

- **Standard Quants**: `Q4_0`, `Q4_1`, `Q8_0`, `Q8_1`. [third_party/llamafile/tinyblas_cpu_sgemm.inc:196-230]()
- **K-Quants**: `Q4_K`, `Q5_K`, `Q6_K`. [third_party/llamafile/iqk_mul_mat.inc:50-65]()
- **I-Quants (Importance Quants)**: `IQ1_S`, `IQ2_XXS`, `IQ3_S`, etc., which use grid-based dequantization. [third_party/llamafile/iqk_mul_mat.inc:182-185]()

### Weight Loading and TP Alignment

`LlamafileMoEWrapper` ensures that MoE intermediate sizes are divisible by `QK_K` (256) to maintain alignment for block-based quantization. [kt-kernel/python/utils/llamafile.py:82-105](). It calculates TP splits by distributing `QK_K` blocks across the `threadpool_count`. [kt-kernel/python/utils/llamafile.py:91-120]()

```python
# Validation in LlamafileMoEWrapper
QK_K = 256
if moe_intermediate_size % QK_K != 0:
    raise ValueError(f"intermediate_size must be divisible by QK_K ({QK_K})")
```
[kt-kernel/python/utils/llamafile.py:85-89]()

**Sources:** [kt-kernel/python/utils/llamafile.py:81-120](), [third_party/llamafile/iqk_mul_mat.inc:72-74]()

---

## Matrix Multiplication Kernels

### SGEMM Implementation

The core of the llamafile backend is `llamafile_sgemm()`, which performs general matrix multiplication. [third_party/llamafile/sgemm.cpp:164-180]().

**Function Signature:**
```cpp
bool llamafile_sgemm(long m, long n, long k, const void* a, long lda, 
                     const void* b, long ldb, void* c, long ldc, 
                     int ith, int nth, int task_type, 
                     int a_type, int b_type, int c_type, int precision);
```
[third_party/llamafile/sgemm.h:63]()

### tinyBLAS Template Architecture

The kernels are implemented via the `tinyBLAS` template, which abstracts vector registers and data types to maximally exploit hardware performance for matrices fitting in CPU cache. [third_party/llamafile/tinyblas_cpu_sgemm.inc:37-45](), [third_party/llamafile/tinyblas_cpu_sgemm.inc:52-136]()

- **AVX512 Path**: Uses `__m512` with 16-element float blocks. [third_party/llamafile/tinyblas_cpu_sgemm.inc:58-64]()
- **AVX2 Path**: Uses `__m256` with 8-element float blocks. [third_party/llamafile/tinyblas_cpu_sgemm.inc:65-71]()
- **ARM NEON Path**: Uses `float32x4_t` with 4-element float blocks. [third_party/llamafile/tinyblas_cpu_sgemm.inc:72-78]()

**Sources:** [third_party/llamafile/tinyblas_cpu_sgemm.inc:37-136](), [third_party/llamafile/sgemm.h:63]()

---

## MoE-Specific Operations

### iqk_mul_mat_moe Implementation

For MoE layers, `iqk_mul_mat_moe` provides specialized matrix-matrix multiplication that reuses unpacked quants and scales across several columns to speed up prompt processing. [third_party/llamafile/iqk_mul_mat.inc:50-65]().

**Optimization Strategy:**
- **Reusing Unpacked Quants**: Unpacking `QX` quants and scales is expensive; the implementation reuses them for multiple `Q8_K` columns. [third_party/llamafile/iqk_mul_mat.inc:60-65]()
- **Tiling**: Uses a `k_x_step` (typically 64) within `MulMat::mul_mat_NxM` to achieve fewer memory loads. [third_party/llamafile/iqk_mul_mat.inc:126-155]()

### Dequantization Lookup Tables

For I-quants, the backend utilizes large pre-computed grid tables to accelerate the mapping from quantized bits to float values. [third_party/llamafile/iqk_mul_mat.inc:181-356]()

```cpp
// Example: IQ1_S grid table
static const uint64_t iq1s_grid_us[2048] = {
    0x0000000000000000, 0x0000000000000002, 0x0000000000000101, ...
};
```
[third_party/llamafile/iqk_mul_mat.inc:182-185]()

**Sources:** [third_party/llamafile/iqk_mul_mat.inc:50-160](), [third_party/llamafile/iqk_mul_mat.inc:181-356]()

---

## Performance Characteristics

Based on the implementation notes in `iqk_mul_mat.inc`, this backend provides significant speedups over baseline `llama.cpp` for prompt processing (prefill):

| Quantization Type | Speedup vs Mainline llama.cpp |
|-------------------|-------------------------------|
| Legacy & K-Quants | 150-200%                      |
| I-Quants (IQ)     | 250-400%                      |

[third_party/llamafile/iqk_mul_mat.inc:50-53]()

The speedup is primarily attributed to tiling and reusing unpacked data to minimize memory bandwidth bottlenecks. [third_party/llamafile/iqk_mul_mat.inc:63-65]()

**Sources:** [third_party/llamafile/iqk_mul_mat.inc:50-65]()

---

# Page: AMD, Intel GPU, and Alternative Hardware Support

# AMD, Intel GPU, and Alternative Hardware Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archive/ktransformers/operators/ascend/ascend_layernorm.py](archive/ktransformers/operators/ascend/ascend_layernorm.py)
- [archive/ktransformers/operators/ascend/ascend_linear.py](archive/ktransformers/operators/ascend/ascend_linear.py)
- [archive/ktransformers/operators/ascend/ascend_mlp.py](archive/ktransformers/operators/ascend/ascend_mlp.py)
- [doc/assets/MiniMax-M2_comparison.png](doc/assets/MiniMax-M2_comparison.png)
- [doc/assets/MiniMax-M2_speed.png](doc/assets/MiniMax-M2_speed.png)
- [doc/en/Docker_xpu.md](doc/en/Docker_xpu.md)
- [doc/en/kt-kernel/Kimi-K2-Thinking-Native.md](doc/en/kt-kernel/Kimi-K2-Thinking-Native.md)
- [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md](doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md)
- [doc/en/kt-kernel/amd_blis.md](doc/en/kt-kernel/amd_blis.md)
- [doc/en/xpu.md](doc/en/xpu.md)
- [doc/zh/DeepseekR1_V3_tutorial_zh_for_Ascend_NPU.md](doc/zh/DeepseekR1_V3_tutorial_zh_for_Ascend_NPU.md)

</details>



KTransformers extends its CPU-GPU heterogeneous inference capabilities beyond NVIDIA hardware to include AMD ROCm GPUs, Intel XPU/Arc GPUs, AMD EPYC CPU-specific accelerations, and experimental support for Huawei Ascend NPUs. This support is achieved through specialized kernel backends, optimized BLAS libraries, and hardware-specific modeling wrappers.

## Intel GPU Support (XPU/Arc)

KTransformers provides beta support for Intel GPUs, including Intel Arc (A770, B580) and Data Center Max Series GPUs, leveraging the `XPU` backend via PyTorch and IPEX-LLM [doc/en/xpu.md:1-6]().

### Software Requirements
*   **Driver**: Intel Level Zero GPU driver (verified version: `1.3.29735.27-914~22.04`) [doc/en/xpu.md:105-113]().
*   **Libraries**: `ipex-llm[xpu_2.6]` and `torch==2.7+xpu` [doc/en/xpu.md:50-52]().
*   **Environment**: Requires `SYCL_CACHE_PERSISTENT=1` and `ONEAPI_DEVICE_SELECTOR=level_zero:0` for optimal runtime performance [doc/en/xpu.md:74-75]().

### Configuration and Optimization
For constrained VRAM scenarios (e.g., 16GB GPUs), KTransformers uses specialized optimization rules:
*   **Optimization Rule**: `ktransformers/optimize/optimize_rules/xpu/DeepSeek-V3-Chat.yaml` [doc/en/xpu.md:81-81]().
*   **Hardware Tuning**: Performance is maximized by setting the CPU to `performance` mode and locking GPU frequency using `xpu-smi` [doc/en/xpu.md:93-100]().
*   **BIOS**: **Resizable BAR** must be enabled to avoid bus errors and ensure optimal data transfer [doc/en/xpu.md:23-24]().

**Sources:** [doc/en/xpu.md:1-133](), [doc/en/Docker_xpu.md:63-83]()

---

## AMD ROCm GPU Support

KTransformers provides beta support for AMD GPUs using the ROCm (Radeon Open Compute) platform, allowing hardware like the Radeon 7900 XTX to participate in expert offloading [doc/en/ROCm.md:1-6]().

### Implementation Details
The ROCm implementation utilizes `torch` with ROCm backends. 
*   **Marlin Kernels**: Currently, Marlin kernels are not supported on ROCm due to their NVIDIA-specific PTX/CUDA architecture [doc/en/ROCm.md:94-95]().
*   **VRAM Optimization**: Specific rules for 24GB AMD GPUs are provided in `ktransformers/optimize/optimize_rules/rocm/DeepSeek-V3-Chat.yaml` [doc/en/ROCm.md:62-69]().
*   **Linear Operators**: `KLinearTorch` is preferred over `KLinearMarlin` for stability on the ROCm path [doc/en/ROCm.md:73-82]().

**Sources:** [doc/en/ROCm.md:1-97]()

---

## AMD CPU Optimization: BLIS and AOCL

For AMD EPYC processors, KTransformers integrates the **AMD Optimizing CPU Libraries (AOCL)** and **BLIS** to accelerate the prefill phase.

### LPGEMM Acceleration
The primary optimization for AMD CPUs is **LPGEMM** (Low Precision GEMM) via AOCL-BLAS [doc/en/kt-kernel/amd_blis.md:8-9](). This targets `MOE_INT8` methods (`--kt-method MOE_INT8`) to significantly improve prefill throughput on EPYC hardware [doc/en/kt-kernel/amd_blis.md:3-8]().

### Build and Usage
*   **Environment Variable**: `export CPUINFER_ENABLE_BLIS=ON` must be set before installation [doc/en/kt-kernel/amd_blis.md:5-5]().
*   **Tested Hardware**: AMD EPYC 9355 (32-Core) with PCIe 5.0 support, which provides high-bandwidth access for expert offloading [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:37-38](), [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:168-169]().

**Sources:** [doc/en/kt-kernel/amd_blis.md:1-20](), [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:34-40]()

---

## Ascend NPU Experimental Support

KTransformers supports Huawei Ascend NPUs (specifically **Atlas 300I A2**) on Kunpeng-based servers for full-scale DeepSeek-V3/R1 deployment [doc/zh/DeepseekR1_V3_tutorial_zh_for_Ascend_NPU.md:10-14]().

### Core Features
*   **Graph Sinking**: Enabled via `TASK_QUEUE_ENABLE=0` and `--use_cuda_graph`, this allows the NPU to execute a sequence of operations with minimal CPU intervention [doc/zh/DeepseekR1_V3_tutorial_zh_for_Ascend_NPU.md:113-117](), [doc/zh/DeepseekR1_V3_tutorial_zh_for_Ascend_NPU.md:165-167]().
*   **Mixed Precision**: Supports a hybrid of Q4 and W8A8 weights, merged using `merge_safetensor_gguf.py` [doc/zh/DeepseekR1_V3_tutorial_zh_for_Ascend_NPU.md:105-108]().
*   **ARM Optimization**: For Kunpeng CPUs, the `llamafile` backend is adjusted by modifying `iqk_mul_mat_arm82.cpp` to optimize ARM-specific matrix multiplication [doc/zh/DeepseekR1_V3_tutorial_zh_for_Ascend_NPU.md:130-134]().

### Specialized NPU Operators
The framework utilizes custom operators that interface directly with `torch_npu`:
*   **RMSNorm**: `KDeepseekV3RMSNormW8A8` and `KQwen3MoeRMSNormW8A8` use `torch_npu.npu_rms_norm` [archive/ktransformers/operators/ascend/ascend_layernorm.py:32-49](), [archive/ktransformers/operators/ascend/ascend_layernorm.py:61-87]().
*   **Linear/MLP**: `KDeepseekV3MLPW8A8A2V1` uses `torch_npu.npu_dynamic_quant` and `torch_npu.npu_quant_matmul` for quantized inference on NPU [archive/ktransformers/operators/ascend/ascend_mlp.py:26-40]().

### Data Flow for NPU Inference
The following diagram illustrates the interaction between the CPU and NPU during inference.

**Title: Ascend NPU Inference Data Flow**
```mermaid
graph TD
    subgraph "CPU (Kunpeng 920)"
        A["ForwardBatchInput"] --> B["KNPUQwen3MoeForCausalLM"]
        B --> C["Dynamic Quantization"]
        C --> D["CPU-to-NPU Transfer"]
    end

    subgraph "NPU (Atlas 300I A2)"
        D --> E["NPU Graph Execution"]
        E --> F["torch_npu.npu_quant_matmul"]
        E --> G["torch_npu.npu_rms_norm"]
        F --> H["ForwardBatchOutput"]
    end

    H --> I["Logits to CPU"]
```
**Sources:** [archive/ktransformers/operators/ascend/ascend_mlp.py:26-40](), [archive/ktransformers/operators/ascend/ascend_layernorm.py:46-49](), [doc/zh/DeepseekR1_V3_tutorial_zh_for_Ascend_NPU.md:12-14]()

---

## System Entity Mapping

The following diagram maps hardware-specific software entities to their physical hardware targets within the KTransformers framework.

**Title: Hardware to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Hardware Targets"
        INTEL_GPU["Intel Arc/XPU"]
        AMD_GPU["AMD Radeon/ROCm"]
        AMD_CPU["AMD EPYC"]
        ASCEND_NPU["Atlas 300I A2"]
    end

    subgraph "Software Backends"
        INTEL_GPU --- IPEX["IPEX-LLM (xpu)"]
        AMD_GPU --- ROCM_YAML["DeepSeek-V3-Chat.yaml (rocm/)"]
        AMD_CPU --- BLIS_LIB["CPUINFER_ENABLE_BLIS"]
        ASCEND_NPU --- NPU_OPS["KDeepseekV3MLPW8A8A2V1"]
    end

    subgraph "KTransformers Core"
        IPEX --- LOCAL_CHAT["local_chat.py --device xpu"]
        ROCM_YAML --- LOCAL_CHAT_ROCM["local_chat.py --device cuda"]
        BLIS_LIB --- KT_KERNEL["kt-kernel (MOE_INT8)"]
        NPU_OPS --- BAL_SERVE["balance_serve (npu rules)"]
    end
```

**Sources:** [doc/en/xpu.md:78-83](), [doc/en/ROCm.md:62-69](), [doc/en/kt-kernel/amd_blis.md:3-5](), [archive/ktransformers/operators/ascend/ascend_mlp.py:26-26](), [doc/zh/DeepseekR1_V3_tutorial_zh_for_Ascend_NPU.md:161-167]()

---

## Hardware Comparison and Performance

KTransformers' heterogeneous approach allows different hardware combinations to achieve competitive performance by balancing the MoE expert load.

| Hardware | Model | Precision | Prefill (t/s) | Decode (t/s) |
| :--- | :--- | :--- | :--- | :--- |
| 2x RTX 5090 + EPYC 9355 | MiniMax-M2.1 | FP8 | 1847 (8K) | 35.5 |
| 2x RTX 4090 + Xeon 8488C | Kimi-K2-Thinking | RAWINT4 | 294 (8K) | - |
| Atlas 300I A2 + Kunpeng 920 | DeepSeek-V3 | W8A8/Q4 | 169.5 (2K) | 16.12 |
| Intel Arc A770 + i9-13900K | DeepSeek-R1 | GGUF/XPU | - | - |

*Note: Performance on Intel XPU is currently in beta with focus on local chat functionality; serving is not yet supported [doc/en/xpu.md:87-88]().*

**Sources:** [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:164-169](), [doc/en/kt-kernel/Kimi-K2-Thinking-Native.md:143-148](), [doc/zh/DeepseekR1_V3_tutorial_zh_for_Ascend_NPU.md:1-8](), [doc/en/xpu.md:87-88]()

---

# Page: Weight Quantization

# Weight Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kt-kernel/ext_bindings.cpp](kt-kernel/ext_bindings.cpp)
- [kt-kernel/operators/common.hpp](kt-kernel/operators/common.hpp)
- [kt-kernel/operators/moe_kernel/moe.hpp](kt-kernel/operators/moe_kernel/moe.hpp)
- [kt-kernel/python/experts.py](kt-kernel/python/experts.py)
- [kt-kernel/python/utils/amx.py](kt-kernel/python/utils/amx.py)
- [kt-kernel/python/utils/loader.py](kt-kernel/python/utils/loader.py)
- [kt-kernel/scripts/convert_cpu_weights.py](kt-kernel/scripts/convert_cpu_weights.py)

</details>



Weight quantization is the process of reducing the precision of model parameters from higher-bit representations (FP16, BF16, FP32) to lower-bit formats (INT4, INT8, FP8) to reduce memory footprint and accelerate inference. KTransformers supports multiple quantization methods optimized for different CPU instruction sets and use cases, particularly focusing on heterogeneous expert placement where "hot" experts reside on GPU and "cold" experts on CPU.

**Scope**: This document covers quantization methods, weight formats, conversion tools, and backend-specific requirements.
- For details on supported methods, see [Quantization Overview](#8.1).
- For using conversion tools, see [CPU Weight Conversion](#8.2).
- For format technicalities, see [Supported Weight Formats](#8.3).
- For the loading mechanism, see [Weight Loading Pipeline](#8.4).

---

## Supported Quantization Methods

KTransformers supports multiple quantization schemes, each optimized for different hardware backends (AMX, AVX512, AVX2) and accuracy requirements. The framework provides specialized wrappers like `AMXMoEWrapper`, `LlamafileMoEWrapper`, and `GeneralMoEWrapper` to handle these methods [kt-kernel/python/experts.py:28-30]().

| Method | Precision | Backend | Use Case | Memory Savings |
|--------|-----------|---------|----------|----------------|
| **AMXINT4** | 4-bit integer | Intel AMX | Maximum memory efficiency on Sapphire Rapids+ [kt-kernel/python/utils/amx.py:18-31]() | ~8x vs BF16 |
| **AMXINT8** | 8-bit integer | Intel AMX | Balanced compression and accuracy [kt-kernel/python/utils/amx.py:19-32]() | ~4x vs BF16 |
| **FP8** | 8-bit float | AVX512/AMX | High accuracy with compression [kt-kernel/python/utils/amx.py:21-34]() | ~4x vs BF16 |
| **RAWINT4** | 4-bit integer | AVX512/AVX2 | Native INT4 weights (e.g., Kimi-K2) [kt-kernel/python/utils/amx.py:20-33]() | ~8x vs BF16 |
| **GGUF** | Various | LLAMAFILE | Universal CPU compatibility (AVX2+) [kt-kernel/python/utils/loader.py:19-50]() | 4-8x vs BF16 |
| **GPTQ_INT4**| 4-bit integer | AVX-VNNI/AVX2 | Optimized for standard x86 CPUs [kt-kernel/python/utils/amx.py:26-39]() | ~8x vs BF16 |

### Quantization Decision Flow

The following diagram illustrates how quantization methods map to specific code entities and hardware:

```mermaid
graph TD
    Start["Model Weights<br/>(FP16/BF16/FP8)"] --> Backend{"Hardware Backend?"}
    
    Backend -->|"Intel AMX CPU"| AMXChoice{"Precision?"}
    Backend -->|"Standard x86"| GPTQChoice{"ISA Support?"}
    Backend -->|"Universal"| GGUF["GGUF Format<br/>LlamafileMoEWrapper"]
    
    AMXChoice -->|"INT4"| AMXINT4["AMXInt4_MOE<br/>(AMXMoEWrapper)"]
    AMXChoice -->|"INT8"| AMXINT8["AMXInt8_MOE<br/>(AMXMoEWrapper)"]
    
    GPTQChoice -->|"AVX-VNNI"| VNNI["AVXVNNI256GPTQInt4_MOE"]
    GPTQChoice -->|"AVX2"| AVX2["AVX2GPTQInt4_MOE"]
    
    AMXINT4 --> CPUWeights["CPU-resident<br/>'Cold' Experts"]
    AMXINT8 --> CPUWeights
    VNNI --> CPUWeights
    GGUF --> GGUFWeights["GGUF Files<br/>(GGML Types)"]
```
**Sources**: [kt-kernel/python/utils/amx.py:18-42](), [kt-kernel/python/experts.py:34-47](), [kt-kernel/python/utils/loader.py:19-50]()

---

## Weight Conversion Pipeline

KTransformers provides tools for preparing weights for heterogeneous inference. The primary tool for CPU-optimized weights is `convert_cpu_weights.py` [kt-kernel/scripts/convert_cpu_weights.py:1-19]().

### CPU Weight Conversion (`convert_cpu_weights.py`)

This tool converts weights to formats optimized for AMX and AVX inference. It supports input formats like FP8, FP16, and BF16 [kt-kernel/scripts/convert_cpu_weights.py:58-67](). For FP8 inputs, it uses a Triton-based dequantization kernel to handle block-wise scaling before re-quantizing for the CPU backend [kt-kernel/scripts/convert_cpu_weights.py:34-55]().

**Key Features**:
- **AWQ Interleaving Reversal**: Handles AWQ-specific weight interleaving to restore original row-major order for CPU kernels [kt-kernel/scripts/convert_cpu_weights.py:166-188]().
- **Packing/Unpacking**: Provides utilities to pack 4-bit integers into 32-bit storage formats for efficient memory transfer [kt-kernel/scripts/convert_cpu_weights.py:122-141]().
- **Config Validation**: Automatically detects model parameters like `num_experts` and `moe_intermediate_size` from `config.json` [kt-kernel/scripts/convert_cpu_weights.py:81-86]().

For details, see [CPU Weight Conversion](#8.2).

**Sources**: [kt-kernel/scripts/convert_cpu_weights.py:24-30](), [kt-kernel/scripts/convert_cpu_weights.py:122-141](), [kt-kernel/scripts/convert_cpu_weights.py:178-203]()

---

## Supported Weight Formats

KTransformers identifies and loads weights through a hierarchy of loaders defined in `loader.py` and `amx.py`.

### Format Mapping to Code Entities

The system uses specific loader classes to handle different file structures and quantization schemes:

```mermaid
graph LR
    subgraph "Storage Formats"
        ST[".safetensors"]
        GGUF[".gguf"]
        KT[".kt"]
    end
    
    subgraph "Code Loaders"
        STLoader["SafeTensorLoader<br/>(AMX/Native)"]
        GGUFLoader["GGUFReader<br/>(llama.cpp/GGML)"]
        CSTLoader["CompressedSafeTensorLoader"]
        FP8Loader["FP8SafeTensorLoader"]
        GPTQLoader["GPTQSafeTensorLoader"]
    end
    
    ST --> STLoader
    ST --> CSTLoader
    ST --> FP8Loader
    ST --> GPTQLoader
    GGUF --> GGUFLoader
    KT --> CSTLoader
```

| Format | Code Implementation | Description |
|--------|---------------------|-------------|
| **SafeTensor** | `SafeTensorLoader` | Standard format for AMX/Native quantized weights [kt-kernel/python/utils/loader.py:102-107](). |
| **GGUF** | `GGUFReader` | Used by `LlamafileMoEWrapper` for GGML-style quantization [kt-kernel/python/utils/loader.py:16-17](). |
| **CompressedSafeTensor** | `CompressedSafeTensorLoader` | Specialized loader for RAWINT4 and K-Group layouts [kt-kernel/python/utils/amx.py:10](). |
| **FP8SafeTensor** | `FP8SafeTensorLoader` | Loader for FP8 weights with block-wise or per-channel scales [kt-kernel/python/utils/amx.py:11](). |
| **GPTQSafeTensor** | `GPTQSafeTensorLoader` | Loader for GPTQ-style 4-bit quantized weights [kt-kernel/python/utils/amx.py:13](). |

For details, see [Supported Weight Formats](#8.3).

**Sources**: [kt-kernel/python/utils/loader.py:102-107](), [kt-kernel/python/utils/amx.py:8-14](), [kt-kernel/python/experts.py:21-30]()

---

## Weight Loading Pipeline

The loading pipeline is managed by the `KTMoEWrapper` factory, which instantiates the correct backend wrapper based on the `method` parameter [kt-kernel/python/experts.py:118-145]().

### Execution Flow

1.  **Initialization**: `KTMoEWrapper` selects a backend (e.g., `AMXMoEWrapper` or `LlamafileMoEWrapper`) [kt-kernel/python/experts.py:186-210]().
2.  **Loader Binding**: The backend initializes a specific loader (e.g., `SafeTensorLoader`) as a singleton or instance [kt-kernel/python/utils/amx.py:145-147]().
3.  **Expert Loading**: `load_experts` (or `load_weights`) is called to fetch weights and scales for specific layers and NUMA nodes [kt-kernel/python/utils/loader.py:175-189]().
4.  **C++ Binding**: Weights are passed to the C++ backend (e.g., `TP_MOE<T>::load_weights`) via `pybind11` bindings [kt-kernel/ext_bindings.cpp:190-201]().

For details, see [Weight Loading Pipeline](#8.4).

**Sources**: [kt-kernel/python/experts.py:68-116](), [kt-kernel/python/utils/amx.py:139-163](), [kt-kernel/ext_bindings.cpp:190-201](), [kt-kernel/operators/moe_kernel/moe.hpp:87-112]()

---

# Page: Quantization Overview

# Quantization Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-pypi.yml](.github/workflows/release-pypi.yml)
- [kt-kernel/CMakeLists.txt](kt-kernel/CMakeLists.txt)
- [kt-kernel/README.md](kt-kernel/README.md)
- [kt-kernel/README_zh.md](kt-kernel/README_zh.md)
- [kt-kernel/install.sh](kt-kernel/install.sh)
- [kt-kernel/operators/common.hpp](kt-kernel/operators/common.hpp)
- [kt-kernel/operators/moe_kernel/moe.hpp](kt-kernel/operators/moe_kernel/moe.hpp)
- [kt-kernel/scripts/convert_cpu_weights.py](kt-kernel/scripts/convert_cpu_weights.py)
- [kt-kernel/setup.py](kt-kernel/setup.py)

</details>



## Purpose and Scope

This page introduces the core concepts of weight quantization in KTransformers, explaining the supported quantization formats (INT4, INT8, FP8, BF16), methods (GPTQ, RTN, AWQ), and strategies for CPU-GPU heterogeneous execution. KTransformers leverages specialized CPU instruction sets like **Intel AMX** and **AVX512** to accelerate quantized inference, specifically targeting the Mixture-of-Experts (MoE) architecture where parameters are distributed across memory tiers.

## Core Quantization Strategies

In KTransformers' heterogeneous architecture, quantization is applied differently based on where the weights reside during inference:

1.  **CPU-resident Experts ("Cold Experts")**: Frequently quantized to **INT4** or **INT8** using AMX-optimized memory layouts. This allows large models (e.g., DeepSeek-V3 671B) to fit into system DRAM while maintaining high throughput via CPU acceleration [kt-kernel/README.md:31-31]().
2.  **GPU-resident Experts ("Hot Experts")**: Typically use **W4A16** or **W8A16** quantization to maximize VRAM efficiency for frequently accessed parameters.
3.  **Universal CPU Deployment**: Supports **GGUF** formats (Q4_K, Q5_K, etc.) via the llamafile backend for broad compatibility across different CPU architectures [kt-kernel/README.md:32-32, 44-44]().
4.  **Native Precision**: Supports `FP8`, `BF16`, and `RAWINT4` formats on AVX512-capable servers [kt-kernel/README.md:30-30, 42-42]().

Sources: [kt-kernel/README.md:29-45]()

## Supported Quantization Methods

KTransformers implements several quantization schemes, each mapped to specific C++ backend operators and kernel implementations.

### INT4 Variants
*   **AWQ INT4**: Supports 4-bit quantization with per-group scales and zero-points. The conversion process handles the complex interleaving required by AWQ [kt-kernel/scripts/convert_cpu_weights.py:178-188]().
*   **RAWINT4 (KGroup)**: A native INT4 format optimized for Kimi-K2, using group-wise scales. Supported on AVX512 CPUs with software fallback for older versions [kt-kernel/README_zh.md:41-41, 91-92]().
*   **AMX INT4**: High-performance 4-bit integer quantization for Intel Sapphire Rapids+ CPUs [kt-kernel/README.md:43-43]().

### INT8 and FP8
*   **AMX INT8**: High-performance 8-bit integer quantization for Intel Sapphire Rapids+ CPUs [kt-kernel/README.md:31-31, 43-43]().
*   **FP8 (E4M3)**: Supports 8-bit floating point with block-wise scaling. The conversion script supports processing FP8 inputs by extracting `weight_block_size` from `config.json` [kt-kernel/scripts/convert_cpu_weights.py:94-119]().

### BF16 and Native Precision
*   **Native BF16**: Direct inference on BFloat16 weights using AMX or AVX512 instructions [kt-kernel/README.md:30-30, 42-42]().

Sources: [kt-kernel/README.md:29-45](), [kt-kernel/scripts/convert_cpu_weights.py:1-120](), [kt-kernel/README_zh.md:35-48]()

## Quantization Workflow and Code Entities

The following diagram bridges the natural language concepts of the quantization pipeline to the specific code entities responsible for them.

```mermaid
graph TB
    subgraph "Quantization Pipeline (Code Entity Space)"
        Script["convert_cpu_weights.py"]
        Dequant["weight_dequant_kernel (Triton)"]
        Packer["pack (INT4)"]
        Factory["KTMoEWrapper"]
        
        subgraph "C++ Backend Bindings"
            MOE_K["MOE_KERNEL_TP"]
            CPU_INF["CPUInfer"]
        end
        
        subgraph "Hardware Kernels"
            AMX_K["AMX_MOE_BASE"]
            AVX_K["AVX2/AVX512 Kernels"]
            LF_K["llamafile backend"]
        end
    end

    Input["Source Weights (BF16/FP8/AWQ)"] --> Script
    Script --> Dequant
    Dequant --> Packer
    Packer --> Weights["Quantized Weights (.kt / .safetensors)"]
    
    Weights --> Factory
    Factory --> MOE_K
    MOE_K --> CPU_INF
    
    CPU_INF --> AMX_K
    CPU_INF --> AVX_K
    CPU_INF --> LF_K
    
    style Script stroke-width:2px
    style Factory stroke-width:2px
    style CPU_INF stroke-width:2px
```
**Diagram: Quantization Workflow with Code Entities**

The conversion starts with `convert_cpu_weights.py`, which handles dequantization (if input is AWQ/FP8) and re-packing into target formats [kt-kernel/scripts/convert_cpu_weights.py:1-203](). At runtime, `KTMoEWrapper` (instantiated via `kt_kernel`) initializes the `CPUInfer` backend [kt-kernel/README.md:124-138](). The C++ `MOE_KERNEL_TP` class manages the distribution of experts across NUMA nodes and invokes the appropriate hardware kernels [kt-kernel/operators/moe_kernel/moe.hpp:22-122]().

Sources: [kt-kernel/scripts/convert_cpu_weights.py:1-203](), [kt-kernel/operators/moe_kernel/moe.hpp:22-150](), [kt-kernel/README.md:124-138]()

## Implementation Details

### CPU Weight Conversion (`convert_cpu_weights.py`)
This tool handles the transformation of high-precision weights into formats optimized for CPU inference.

*   **Input Formats**: Supports BF16, FP16, FP8, and AWQ [kt-kernel/scripts/convert_cpu_weights.py:58-67, 178-180]().
*   **FP8 Handling**: Extracts `weight_block_size` (e.g., [128, 128]) from model configuration for block-wise scaling [kt-kernel/scripts/convert_cpu_weights.py:102-115]().
*   **Packing**: 4-bit weights are packed into 32-bit integers (`STORAGE_BITS`) for efficient memory storage [kt-kernel/scripts/convert_cpu_weights.py:24-26, 122-141]().
*   **AWQ Reordering**: Reverses AWQ interleaving using `REVERSE_AWQ_PACK_ORDER = [0, 4, 1, 5, 2, 6, 3, 7]` to recover the original row-major order [kt-kernel/scripts/convert_cpu_weights.py:29-29, 166-175]().

### C++ Backend Infrastructure
KTransformers uses a sophisticated C++ hierarchy to manage quantized weights:
*   **`MOE_KERNEL_TP`**: A template class that handles Tensor Parallelism (TP) parts and NUMA-aware weight loading [kt-kernel/operators/moe_kernel/moe.hpp:22-122]().
*   **`WorkerPool`**: Manages the thread pool and NUMA-aware job dispatching for inference [kt-kernel/operators/common.hpp:42-46, 158-158]().

```mermaid
graph LR
    subgraph "Inference Infrastructure"
        Wrapper["KTMoEWrapper (Python)"]
        CI["CPUInfer (C++)"]
        MK["MOE_KERNEL_TP (C++)"]
        WP["WorkerPool (C++)"]
    end
    
    Wrapper -- "pybind11" --> CI
    CI -- "Dispatches" --> MK
    MK -- "Uses" --> WP
    WP -- "Affinity" --> NUMA["NUMA Nodes 0..N"]
```
**Diagram: Inference Infrastructure and NUMA Mapping**

Sources: [kt-kernel/scripts/convert_cpu_weights.py:21-175](), [kt-kernel/operators/moe_kernel/moe.hpp:22-150](), [kt-kernel/operators/common.hpp:42-160]()

## Quantization Formats Comparison

| Format | Precision | CPU Backend | Target Hardware | Typical Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **AMXINT4** | 4-bit | `AMX_MOE_BASE` | Intel Sapphire Rapids+ | DeepSeek-V3/R1 Best Performance [kt-kernel/README_zh.md:92-92]() |
| **AMXINT8** | 8-bit | `AMX_MOE_BASE` | Intel Sapphire Rapids+ | High-accuracy MoE [kt-kernel/README_zh.md:92-92]() |
| **RAWINT4** | 4-bit | `AVX512 Kernels` | Intel Skylake-X+ | Kimi-K2 Native INT4 [kt-kernel/README_zh.md:91-91]() |
| **FP8/BF16** | 8/16-bit | `AVX512 Native` | Ice Lake Server+ | Native Precision Inference [kt-kernel/README.md:117-118]() |
| **GGUF** | Variable | `llamafile backend` | Universal CPU | General Compatibility [kt-kernel/README.md:32-32]() |

Sources: [kt-kernel/README.md:29-45, 110-122](), [kt-kernel/README_zh.md:86-98]()

## Summary of Key Entities

*   **`KTMoEWrapper`**: The primary Python interface for managing MoE layers [kt-kernel/scripts/convert_cpu_weights.py:19-19]().
*   **`CPUInfer`**: The core C++ class exposed to Python that orchestrates inference [kt-kernel/README.md:132-133]().
*   **`weight_dequant_kernel`**: A Triton kernel used during weight conversion to handle block-scaled weights [kt-kernel/scripts/convert_cpu_weights.py:33-46]().
*   **`GeneralMOEConfig`**: C++ structure defining model parameters like `hidden_size`, `num_experts`, and `intermediate_size` for the kernels [kt-kernel/operators/moe_kernel/moe.hpp:118-121]().

Sources: [kt-kernel/scripts/convert_cpu_weights.py:1-55](), [kt-kernel/README.md:124-138](), [kt-kernel/operators/moe_kernel/moe.hpp:22-122]()

---

# Page: CPU Weight Conversion

# CPU Weight Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kt-kernel/operators/common.hpp](kt-kernel/operators/common.hpp)
- [kt-kernel/operators/moe_kernel/moe.hpp](kt-kernel/operators/moe_kernel/moe.hpp)
- [kt-kernel/pytest.ini](kt-kernel/pytest.ini)
- [kt-kernel/scripts/README.md](kt-kernel/scripts/README.md)
- [kt-kernel/scripts/convert_cpu_weights.py](kt-kernel/scripts/convert_cpu_weights.py)
- [kt-kernel/scripts/convert_gpu_weights.py](kt-kernel/scripts/convert_gpu_weights.py)
- [kt-kernel/test/__init__.py](kt-kernel/test/__init__.py)
- [kt-kernel/test/ci/__init__.py](kt-kernel/test/ci/__init__.py)
- [kt-kernel/test/ci/ci_register.py](kt-kernel/test/ci/ci_register.py)
- [kt-kernel/test/ci/ci_utils.py](kt-kernel/test/ci/ci_utils.py)
- [kt-kernel/test/per_commit/__init__.py](kt-kernel/test/per_commit/__init__.py)
- [kt-kernel/test/per_commit/test_amd_placeholder.py](kt-kernel/test/per_commit/test_amd_placeholder.py)

</details>



## Purpose and Scope

This page documents the CPU weight conversion system in KTransformers, which transforms model weights from various formats (AWQ, FP8, FP16, BF16) into optimized formats for CPU inference. The conversion process handles quantization, memory layout transformation, and NUMA-aware weight distribution across CPU sockets using `convert_cpu_weights.py`.

The primary goal is to prepare "cold" experts (less frequently accessed MoE experts) for AMX-optimized execution on the CPU while keeping "hot" experts on the GPU.

**Sources:** [kt-kernel/scripts/convert_cpu_weights.py:1-50](), [kt-kernel/scripts/README.md:1-12]()

---

## Conversion Architecture

The weight conversion system is built around two main converter classes that inherit from `ConverterBase`. It supports both pre-quantized inputs (AWQ) and online quantization from high-precision formats.

```mermaid
graph TB
    subgraph "Input Formats"
        AWQ["AWQ Quantized<br/>Row-major I32<br/>Interleaved"]
        FP8["FP8 Quantized<br/>Block-wise scales<br/>weight_block_size"]
        FP16["FP16/BF16<br/>Full precision"]
    end
    
    subgraph "Converter Classes"
        Base["ConverterBase<br/>convert_cpu_weights.py:235-473"]
        AWQConv["AWQToColumnMajorConverter<br/>convert_cpu_weights.py:476-546"]
        OnlineConv["OnlineQuantConverter<br/>convert_cpu_weights.py:549-913"]
    end
    
    subgraph "Conversion Operations"
        Unpack["unpack_reverse_awq_interleaving()<br/>convert_cpu_weights.py:179-206"]
        PackCol["pack_column_major_1d()<br/>convert_cpu_weights.py:209-232"]
        DequantFP8["weight_dequant_kernel<br/>Triton Kernel<br/>convert_cpu_weights.py:34-45"]
        KTMoE["KTMoEWrapper<br/>Online quantization<br/>convert_cpu_weights.py:867-887"]
    end
    
    subgraph "Output Formats"
        SafeTensor["SafeTensor Files<br/>model.safetensors<br/>blk.{layer}.{proj}_exps"]
        LayerFolders["Layer Folder Structure<br/>_layer_{idx}/_numa_{idx}<br/>{METHOD}_{proj}_{expert}.kt"]
    end
    
    Base --> AWQConv
    Base --> OnlineConv
    
    AWQ --> AWQConv
    FP8 --> OnlineConv
    FP16 --> OnlineConv
    
    AWQConv --> Unpack
    Unpack --> PackCol
    
    OnlineConv --> DequantFP8
    OnlineConv --> KTMoE
    
    AWQConv --> SafeTensor
    OnlineConv --> SafeTensor
    OnlineConv --> LayerFolders
    
    PackCol --> SafeTensor
    KTMoE --> LayerFolders
```

### Converter Base Class Architecture

The `ConverterBase` class provides the common infrastructure for scanning models and managing the conversion loop.

| Component | Responsibility | Key Methods |
|-----------|---------------|-------------|
| **File Loading** | Load SafeTensor files and build tensor index | `_load_input_files()` [kt-kernel/scripts/convert_cpu_weights.py:235-307]() |
| **Tensor Access** | Retrieve tensors by key with renamed key handling | `_load_tensor()` [kt-kernel/scripts/convert_cpu_weights.py:308-315]() |
| **Expert Discovery** | Find all MoE layers and expert indices | `_find_expert_layers()` [kt-kernel/scripts/convert_cpu_weights.py:317-362]() |
| **Conversion Loop** | Iterate through layers with memory management | `convert()` [kt-kernel/scripts/convert_cpu_weights.py:371-456]() |
| **Config Copy** | Copy tokenizer and model config files | `_copy_config_files()` [kt-kernel/scripts/convert_cpu_weights.py:458-469]() |

**Sources:** [kt-kernel/scripts/convert_cpu_weights.py:235-474]()

---

## AWQ to Column-Major Conversion

The `AWQToColumnMajorConverter` transforms AWQ-quantized weights from row-major interleaved format to column-major format suitable for CPU inference kernels.

### AWQ Interleaving and Packing

AWQ weights use a specific interleaving pattern within each 32-bit packed integer. The converter must reverse this before re-packing for the CPU backend.

```mermaid
graph LR
    subgraph "AWQ Row-Major Packed I32"
        AWQI32["I32 Word<br/>8 x INT4 values<br/>Interleaved: 0,4,1,5,2,6,3,7"]
    end
    
    subgraph "Reverse Interleaving"
        Unpack["unpack()<br/>I32 → 8xINT4<br/>convert_cpu_weights.py:144-164"]
        Reverse["reverse_awq_interleaving()<br/>Reorder to 0,1,2,3,4,5,6,7<br/>convert_cpu_weights.py:167-176"]
    end
    
    subgraph "Column-Major Packing"
        Transpose["Transpose to<br/>Column-major"]
        Pack["pack()<br/>8xINT4 → I32<br/>convert_cpu_weights.py:122-142"]
    end
    
    subgraph "Output"
        ColMajor["Column-Major I32<br/>Sequential packing<br/>blk.{layer}.{proj}_exps.{expert}"]
    end
    
    AWQI32 --> Unpack
    Unpack --> Reverse
    Reverse --> Transpose
    Transpose --> Pack
    Pack --> ColMajor
```

**Interleaving Pattern:**
The `REVERSE_AWQ_PACK_ORDER` constant `[0, 4, 1, 5, 2, 6, 3, 7]` [kt-kernel/scripts/convert_cpu_weights.py:29]() is used to map the AWQ-specific bit layout back to a linear sequence before any further processing.

**Sources:** [kt-kernel/scripts/convert_cpu_weights.py:29](), [kt-kernel/scripts/convert_cpu_weights.py:122-206]()

---

## Online Quantization Path

The `OnlineQuantConverter` performs runtime quantization from higher-precision formats (FP8/FP16/BF16) to INT4/INT8 using CPU kernels.

### FP8 Dequantization
For FP8 input (e.g., DeepSeek-V3), weights are dequantized using a Triton kernel `weight_dequant_kernel` [kt-kernel/scripts/convert_cpu_weights.py:34-45]() which applies block-wise scaling.

**Block Size Configuration:**
FP8 quantization uses block-wise scaling (e.g., 128x128). These are extracted from the `quantization_config` in `config.json` via `load_model_config` [kt-kernel/scripts/convert_cpu_weights.py:94-119]().

### KTMoEWrapper Integration
The online quantization path leverages `KTMoEWrapper` [kt-kernel/scripts/convert_cpu_weights.py:867-887]() to perform quantization with the same AMX-optimized kernels used during inference.

| Method | Backend Kernel | Precision | Use Case |
|--------|---------------|-----------|----------|
| `int4` | `AMXINT4` | 4-bit integers | Maximum compression, Sapphire Rapids+ |
| `int8` | `AMXINT8` | 8-bit integers | Better accuracy, 4th Gen Xeon+ |
| `moe_int4` | `MOE_INT4` | 4-bit integers | Alternative INT4 kernel |
| `moe_int8` | `MOE_INT8` | 8-bit integers | Alternative INT8 kernel |

**Sources:** [kt-kernel/scripts/convert_cpu_weights.py:34-45](), [kt-kernel/scripts/convert_cpu_weights.py:867-887]()

---

## Weight File Organization

### NUMA-Aware Weight Distribution

Weights are distributed across NUMA nodes to optimize memory bandwidth. Each expert's weights are split according to the `threadpool_count` (typically 2 for dual-socket systems).

```mermaid
graph TB
    subgraph "Weight Storage Hierarchy"
        ModelDir["Model Directory<br/>output_path"]
        
        LayerDir["_layer_{layer_idx}<br/>One per transformer layer"]
        
        NumaDir0["_numa_0<br/>NUMA node 0 weights"]
        NumaDir1["_numa_1<br/>NUMA node 1 weights"]
        
        WeightFiles["Weight Files (.kt)<br/>{METHOD}_{proj}_{expert}_*Byte_{type}_.kt"]
    end
    
    ModelDir --> LayerDir
    LayerDir --> NumaDir0
    LayerDir --> NumaDir1
    NumaDir0 --> WeightFiles
    NumaDir1 --> WeightFiles
```

### File Naming Convention
The C++ backend `MOE_KERNEL_TP` expects weights in specific `.kt` files if not using SafeTensors. The `write_weights` function handles the creation of these files [kt-kernel/operators/moe_kernel/moe.hpp:63-85]().

**Example:** `INT4_gate_0_524288Byte_quant_.kt`

**Sources:** [kt-kernel/operators/moe_kernel/moe.hpp:63-85](), [kt-kernel/scripts/convert_cpu_weights.py:635-697]()

---

## Memory Management during Conversion

Converting large models (e.g., DeepSeek 671B) requires strict memory management.

1. **Low Memory Mode:** The `--no-merge-safetensor` flag [kt-kernel/scripts/README.md:80-89]() prevents the script from attempting to merge all experts into a single massive SafeTensor file, keeping them as individual `.kt` files instead.
2. **Resume Layer:** The `--resume-layer` argument [kt-kernel/scripts/README.md:112-124]() allows restarting the process from a specific layer if the system crashes or runs out of memory.
3. **Periodic Cleanup:** The converter performs `gc.collect()` and `torch.cuda.empty_cache()` every 5 layers [kt-kernel/scripts/convert_cpu_weights.py:411-415]().

**Sources:** [kt-kernel/scripts/README.md:78-124](), [kt-kernel/scripts/convert_cpu_weights.py:394-415]()

---

## Conversion Workflow (C++ Integration)

This diagram shows how the Python conversion script interacts with the C++ `MOE_KERNEL_TP` operator to produce weights.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["'Quantize this model to INT4 for my dual-socket CPU'"]
    end

    subgraph "Code Entity Space: Python"
        Script["convert_cpu_weights.py"]
        Wrapper["KTMoEWrapper"]
    end

    subgraph "Code Entity Space: C++"
        TP_MOE["TP_MOE_Common<br/>moe-tp.hpp:26"]
        KernelTP["MOE_KERNEL_TP<br/>moe.hpp:22"]
        WorkerPool["WorkerPool<br/>worker_pool.h"]
    end

    UserCmd --> Script
    Script --> Wrapper
    Wrapper --> TP_MOE
    TP_MOE --> KernelTP
    KernelTP -- "write_weights()" --> Disk[".kt files on disk"]

    Disk -- "read_weights()" --> KernelTP
```

**Sources:** [kt-kernel/operators/moe-tp.hpp:26-137](), [kt-kernel/operators/moe_kernel/moe.hpp:22-112](), [kt-kernel/scripts/convert_cpu_weights.py:867-887]()

---

# Page: Supported Weight Formats

# Supported Weight Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kt-kernel/ext_bindings.cpp](kt-kernel/ext_bindings.cpp)
- [kt-kernel/pytest.ini](kt-kernel/pytest.ini)
- [kt-kernel/python/experts.py](kt-kernel/python/experts.py)
- [kt-kernel/python/utils/amx.py](kt-kernel/python/utils/amx.py)
- [kt-kernel/python/utils/loader.py](kt-kernel/python/utils/loader.py)
- [kt-kernel/scripts/README.md](kt-kernel/scripts/README.md)
- [kt-kernel/scripts/convert_gpu_weights.py](kt-kernel/scripts/convert_gpu_weights.py)
- [kt-kernel/test/__init__.py](kt-kernel/test/__init__.py)
- [kt-kernel/test/ci/__init__.py](kt-kernel/test/ci/__init__.py)
- [kt-kernel/test/ci/ci_register.py](kt-kernel/test/ci/ci_register.py)
- [kt-kernel/test/ci/ci_utils.py](kt-kernel/test/ci/ci_utils.py)
- [kt-kernel/test/per_commit/__init__.py](kt-kernel/test/per_commit/__init__.py)
- [kt-kernel/test/per_commit/test_amd_placeholder.py](kt-kernel/test/per_commit/test_amd_placeholder.py)

</details>



This document provides a complete reference of weight formats supported by `kt-kernel` for MoE expert inference. It covers input formats, quantized CPU-optimized formats, and native precision formats, along with their conversion processes and auto-detection mechanisms.

## Overview

The KTransformers framework supports multiple weight formats to accommodate different hardware backends and performance/accuracy trade-offs. Each format is loaded by a specialized loader class that handles format detection, tensor loading, and scale handling.

**Format Categories:**
- **Input Formats**: Original model weights in standard formats (SafeTensors, GGUF).
- **CPU-Optimized Formats**: Quantized formats requiring offline conversion (AMXINT4, AMXINT8) [kt-kernel/python/utils/amx.py:92-116]().
- **Native Formats**: Shared CPU-GPU formats with no conversion (RAWINT4, FP8, BF16) [kt-kernel/python/utils/loader.py:240-675]().

**Loader Classes:**
- `SafeTensorLoader`: Base loader for AMX quantized weights [kt-kernel/python/utils/loader.py:102-170]().
- `CompressedSafeTensorLoader`: Loader for RAWINT4 compressed layout [kt-kernel/python/utils/loader.py:623-675]().
- `FP8SafeTensorLoader`: Loader for FP8 weights with auto-detection for DeepSeek/Mixtral/Mistral [kt-kernel/python/utils/loader.py:240-456]().
- `BF16SafeTensorLoader`: Loader for native BF16 weights, including packed Qwen3.5 formats [kt-kernel/python/utils/loader.py:459-620]().
- `GGUFLoader`: Loader for GGUF quantized weights via `gguf_reader` [kt-kernel/python/utils/loader.py:678-963]().

Sources: [kt-kernel/python/utils/loader.py:1-17](), [kt-kernel/python/utils/amx.py:8-28](), [kt-kernel/python/experts.py:95-105]()

## Format Architecture

```mermaid
graph TB
    subgraph Input["Input Formats"]
        ST["SafeTensors<br/>(FP16/BF16/FP8)"]
        GGUF["GGUF<br/>(Pre-quantized)"]
        AWQ["AWQ<br/>(INT4 Packed)"]
    end
    
    subgraph Loaders["Loader Classes (Python)"]
        STLoader["SafeTensorLoader"]
        CompLoader["CompressedSafeTensorLoader"]
        FP8Loader["FP8SafeTensorLoader"]
        BF16Loader["BF16SafeTensorLoader"]
        GGUFLoader["GGUFLoader"]
    end
    
    subgraph Conversion["Conversion Layer"]
        Script["convert_cpu_weights.py"]
        AWQConv["AWQToColumnMajorConverter"]
        Int4Conv["INT4 Quantizer"]
    end
    
    subgraph CPUOpt["CPU-Optimized Formats"]
        AMXINT4["AMXINT4<br/>Column-Major"]
        AMXINT8["AMXINT8<br/>Column-Major"]
        GGUFCPU["GGUF<br/>(llamafile)"]
    end
    
    subgraph Native["Native Formats"]
        RAWINT4["RAWINT4<br/>Compressed SafeTensor"]
        FP8["FP8/FP8_PERCHANNEL<br/>SafeTensor FP8"]
        BF16["BF16<br/>SafeTensor BF16"]
    end
    
    ST --> Script
    ST --> FP8Loader
    ST --> BF16Loader
    ST --> CompLoader
    AWQ --> AWQConv
    GGUF --> GGUFLoader
    
    Script --> Int4Conv
    AWQConv --> AMXINT4
    Int4Conv --> AMXINT4
    
    AMXINT4 --> STLoader
    GGUFCPU --> GGUFLoader
    
    STLoader --> AMXWrap
    CompLoader --> NativeWrap
    FP8Loader --> NativeWrap
    BF16Loader --> NativeWrap
    GGUFLoader --> LlamaWrap
```

**Format Flow and Loader Architecture**

This diagram illustrates how different input formats are processed by specific loader classes and routed to the appropriate MoE wrapper implementation.

Sources: [kt-kernel/python/utils/loader.py:102-963](), [kt-kernel/python/experts.py:95-105](), [kt-kernel/python/utils/amx.py:92-167]()

## Detailed Format Specifications

### GGUF (Universal CPU Backend)

GGUF is a universal quantized format loaded by the `GGUFLoader` class. It supports direct loading of pre-quantized weights without further conversion [kt-kernel/python/utils/loader.py:678-707]().

**Loader Implementation:**
- Uses `gguf.gguf_reader.GGUFReader` for metadata and tensor access [kt-kernel/python/utils/loader.py:16]().
- Translates PyTorch tensor names to GGUF format via `translate_name_to_gguf()` [kt-kernel/python/utils/loader.py:53-99]().
- Supports sharded GGUF files (e.g., `model-00001-of-00002.gguf`) [kt-kernel/python/utils/loader.py:690-705]().

**Quantization Types:**
The backend supports various GGML types, including `Q4_K`, `Q5_K`, `Q8_0`, and `IQ4_XS` [kt-kernel/python/utils/loader.py:19-51]().

Sources: [kt-kernel/python/utils/loader.py:678-963](), [kt-kernel/ext_bindings.cpp:71-75]()

### Native Formats (Shared CPU-GPU)

Native formats enable zero-copy weight sharing between CPU and GPU. These are loaded directly from SafeTensors with automatic detection of model families (DeepSeek, Mixtral, Qwen).

#### RAWINT4 (Native INT4)
- **Loader**: `CompressedSafeTensorLoader` [kt-kernel/python/utils/loader.py:623]().
- **Characteristics**: Loads weights with `weight_packed` and `weight_scale` suffixes [kt-kernel/python/utils/loader.py:657-658]().
- **Backend**: `AMXInt4_KGroup_MOE` [kt-kernel/python/utils/amx.py:20](). The `_select_rawint4_backend` function in `kt-kernel/python/utils/amx.py` handles the selection of the appropriate RAWINT4 backend based on available CPU features (AMX, AVX-VNNI, AVX2) and environment variables (`KT_RAWINT4_BACKEND`) [kt-kernel/python/utils/amx.py:103-136]().

#### FP8 / FP8_PERCHANNEL
- **Loader**: `FP8SafeTensorLoader` [kt-kernel/python/utils/loader.py:240]().
- **Auto-Detection**: Detects block-wise (`weight_scale_inv`) vs. per-channel (`weight_scale`) scaling by inspecting tensor shapes [kt-kernel/python/utils/loader.py:314-353]().
- **Backend**: `AMXFP8_MOE` or `AMXFP8PerChannel_MOE` [kt-kernel/python/utils/amx.py:21-23](). The `AMXMoEWrapper` class supports these FP8 backends [kt-kernel/python/utils/amx.py:139-162]().

#### BF16
- **Loader**: `BF16SafeTensorLoader` [kt-kernel/python/utils/loader.py:459]().
- **Packed Format Support**: Specialized logic for Qwen3.5 MoE where experts are fused into a single 3D tensor (`gate_up_proj`) [kt-kernel/python/utils/loader.py:596-620]().
- **Backend**: `AMXBF16_MOE` [kt-kernel/python/utils/amx.py:22](). The `AMXMoEWrapper` class supports the BF16 backend [kt-kernel/python/utils/amx.py:139-162]().

Sources: [kt-kernel/python/utils/loader.py:240-675](), [kt-kernel/python/utils/amx.py:18-38](), [kt-kernel/python/utils/amx.py:103-136](), [kt-kernel/python/utils/amx.py:139-162]()

## Loader-Wrapper-Backend Integration

The `KTMoEWrapper` factory selects the appropriate Python wrapper, which in turn instantiates the optimized C++ backend.

```mermaid
graph TB
    subgraph Python["Python Layer"]
        Factory["KTMoEWrapper<br/>(experts.py)"]
        AMXW["AMXMoEWrapper<br/>(utils/amx.py)"]
        NativeW["NativeMoEWrapper<br/>(utils/amx.py)"]
        LlamaW["LlamafileMoEWrapper<br/>(utils/llamafile.py)"]
    end
    
    subgraph CPP["C++ Backend (ext_bindings.cpp)"]
        AMX4["AMXInt4_MOE"]
        AMX8["AMXInt8_MOE"]
        AMXRaw["AMXInt4_KGroup_MOE"]
        AMXFP8["AMXFP8_MOE"]
        LlamaB["MOE (llamafile)"]
        AVX2GPTQ["AVX2GPTQInt4_MOE"]
        AVXVNNI256GPTQ["AVXVNNI256GPTQInt4_MOE"]
        AVX2RawInt4["AVX2RawInt4_MOE"]
        AVXVNNI256RawInt4["AVXVNNI256RawInt4_MOE"]
    end
    
    Factory -->|"method='AMXINT4'"| AMXW
    Factory -->|"method='AMXINT8'"| AMXW
    Factory -->|"method='RAWINT4'"| AMXW
    Factory -->|"method='FP8'"| AMXW
    Factory -->|"method='BF16'"| AMXW
    Factory -->|"method='FP8_PERCHANNEL'"| AMXW
    Factory -->|"method='GPTQ_INT4'"| AMXW
    Factory -->|"method='LLAMAFILE'"| LlamaW
    
    AMXW --> AMX4
    AMXW --> AMX8
    AMXW --> AMXRaw
    AMXW --> AMXFP8
    AMXW --> AVX2GPTQ
    AMXW --> AVXVNNI256GPTQ
    AMXW --> AVX2RawInt4
    AMXW --> AVXVNNI256RawInt4
    LlamaW --> LlamaB
```

**System Integration Flow**

This diagram bridges the Python factory interface to the underlying C++ kernel implementations. The `AMXMoEWrapper` is a central component that can route to various AMX and AVX-based backends depending on the `method` and CPU capabilities.

Sources: [kt-kernel/python/experts.py:95-105](), [kt-kernel/python/utils/amx.py:139-162](), [kt-kernel/ext_bindings.cpp:44-62]()

## Auto-Detection Mechanisms

### MoE Format Detection
The `FP8SafeTensorLoader` and `BF16SafeTensorLoader` scan SafeTensor keys to identify the MoE architecture [kt-kernel/python/utils/loader.py:283-313]():

| Detected Format | Expert Path Template | Projection Names |
| :--- | :--- | :--- |
| **DeepSeek** | `{base}.mlp.experts` | `gate_proj`, `up_proj`, `down_proj` |
| **Mixtral** | `{base}.block_sparse_moe.experts` | `w1`, `w3`, `w2` |
| **Mistral** | `{base}.experts` | `w1`, `w3`, `w2` |

### Scale Format Detection
For FP8 weights, the loader automatically determines the scaling strategy [kt-kernel/python/utils/loader.py:333-353]():
- **Block-wise**: Detected if `.weight_scale_inv` exists.
- **Per-channel**: Detected if `.weight_scale` exists and has a shape of `[N]` or `[N, 1]`.

Sources: [kt-kernel/python/utils/loader.py:283-353](), [kt-kernel/python/utils/loader.py:481-509]()

## Conversion Process

### Offline Quantization
The `convert_cpu_weights.py` script is used to transform standard SafeTensors into CPU-optimized formats.
- **INT4/INT8**: Converts weights to a column-major layout required by AMX kernels [kt-kernel/scripts/README.md:10-11]().
- **AWQ**: The `AWQToColumnMajorConverter` class handles the specific unpacking and repacking logic for AWQ-quantized weights [kt-kernel/scripts/convert_cpu_weights.py:476-628]().
- **GPU Weights**: The `convert_gpu_weights.py` script quantizes weights for GPU-resident experts using GPTQ or RTN methods (W4A16/W8A16) [kt-kernel/scripts/convert_gpu_weights.py:1-26](). This is distinct from the CPU-optimized formats and is used for heterogeneous expert placement [kt-kernel/scripts/README.md:175-179]().

### Online Quantization
Backends like `GeneralMoEWrapper` (supporting `MOE_INT4` and `MOE_INT8`) can perform online quantization during weight loading [kt-kernel/python/utils/moe_kernel.py:125-181]().
- It accepts BF16/FP16 tensors directly.
- It triggers a `load_weights_task` which quantizes and saves weights to the specified `weight_path` [kt-kernel/python/utils/moe_kernel.py:179]().

Sources: [kt-kernel/scripts/convert_cpu_weights.py:1-628](), [kt-kernel/python/utils/moe_kernel.py:29-181](), [kt-kernel/scripts/README.md:10-11](), [kt-kernel/scripts/convert_gpu_weights.py:1-26](), [kt-kernel/scripts/README.md:175-179]()

---

# Page: Weight Loading Pipeline

# Weight Loading Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kt-kernel/ext_bindings.cpp](kt-kernel/ext_bindings.cpp)
- [kt-kernel/operators/llamafile/moe.hpp](kt-kernel/operators/llamafile/moe.hpp)
- [kt-kernel/python/experts.py](kt-kernel/python/experts.py)
- [kt-kernel/python/experts_base.py](kt-kernel/python/experts_base.py)
- [kt-kernel/python/utils/amx.py](kt-kernel/python/utils/amx.py)
- [kt-kernel/python/utils/llamafile.py](kt-kernel/python/utils/llamafile.py)
- [kt-kernel/python/utils/loader.py](kt-kernel/python/utils/loader.py)
- [kt-kernel/python/utils/moe_kernel.py](kt-kernel/python/utils/moe_kernel.py)

</details>



This page documents the weight loading pipeline that transfers quantized MoE expert weights from disk (or in-memory tensors) into the C++ inference backends. The pipeline handles format detection, weight loading, `MOEConfig` population, and task submission to the `CPUInfer` worker pool.

For information about quantization schemes and their trade-offs, see [Quantization Overview](). For converting weights offline, see [CPU Weight Conversion](). For supported weight formats and loader classes, see [Supported Weight Formats]().

## Overview

The weight loading pipeline consists of five main stages:

1.  **Format Detection**: Identify weight format (SafeTensors/GGUF) and quantization scheme [kt-kernel/python/utils/amx.py:169-178]().
2.  **Weight Loading**: Read weights from disk using format-specific loaders [kt-kernel/python/utils/loader.py:1-7]().
3.  **MOEConfig Population**: Configure C++ backend with weight pointers and metadata [kt-kernel/python/utils/moe_kernel.py:147-168]().
4.  **Task Submission**: Submit `load_weights_task` to `CPUInfer` queue [kt-kernel/python/utils/amx.py:305-306]().
5.  **Optional GPU Reconstruction**: Reconstruct weights for GPU with different TP counts [kt-kernel/python/utils/amx.py:522-555]().

The pipeline supports two primary paths:
*   **Online Quantization**: Quantize BF16/FP16 tensors during loading (`load_weights_from_tensors`) [kt-kernel/python/utils/moe_kernel.py:125-180]().
*   **Pre-Quantized**: Load pre-quantized weights directly from disk (`load_weights`) [kt-kernel/python/utils/amx.py:176-316]().

Sources: [kt-kernel/python/utils/amx.py:119-316](), [kt-kernel/python/experts_base.py:240-267](), [kt-kernel/python/utils/moe_kernel.py:125-180]()

## Pipeline Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User Code"]
        Format["Weight Format Detection"]
        Config["Backend Configuration"]
        Compute["Kernel Execution"]
    end

    subgraph "Code Entity Space"
        KTW["KTMoEWrapper"]
        Loader["SafeTensorLoader / GGUFLoader"]
        MConfig["MOEConfig (C++)"]
        CI["CPUInfer"]
        TPM["TP_MOE (C++)"]
        
        User -- "calls" --> KTW
        KTW -- "uses" --> Loader
        Loader -- "detects" --> Format
        KTW -- "populates" --> MConfig
        MConfig -- "defines" --> Config
        KTW -- "submits to" --> CI
        CI -- "triggers" --> TPM
        TPM -- "runs" --> Compute
    end
```

**Weight Loading Pipeline Architecture**

Sources: [kt-kernel/python/experts.py:26-120](), [kt-kernel/python/utils/amx.py:30-96](), [kt-kernel/python/utils/llamafile.py:21-137](), [kt-kernel/ext_bindings.cpp:161-200]()

## Weight Loading Paths

### Online Quantization Path

The `load_weights_from_tensors` method quantizes BF16/FP16 weights on-the-fly. This is used when weights are loaded from standard model checkpoints without pre-quantization [kt-kernel/python/utils/moe_kernel.py:125-140]().

```mermaid
graph LR
    TENSORS["BF16/FP16 Tensors<br/>gate_proj, up_proj, down_proj"]
    WRAPPER["AMXMoEWrapper.load_weights_from_tensors()"]
    CONFIG["MOEConfig<br/>save=True, load=False"]
    TASK["load_weights_task"]
    CPP["C++ Backend<br/>Quantize & Save"]
    DISK["Quantized Weights<br/>Saved to disk"]
    
    TENSORS --> WRAPPER
    WRAPPER --> CONFIG
    CONFIG --> TASK
    TASK --> CPP
    CPP --> DISK
```

**Online Quantization Flow**

The process:
1.  Receive contiguous BF16/FP16 tensors for gate/up/down projections [kt-kernel/python/utils/moe_kernel.py:142-144]().
2.  Store tensors as instance variables to keep them alive [kt-kernel/python/utils/moe_kernel.py:142-144]().
3.  Create `MOEConfig` with `save=True, load=False` [kt-kernel/python/utils/moe_kernel.py:159-160]().
4.  Set weight pointers to input tensors [kt-kernel/python/utils/moe_kernel.py:163-165]().
5.  Submit `load_weights_task` to `CPUInfer` [kt-kernel/python/utils/moe_kernel.py:179]().
6.  C++ backend quantizes weights and saves to `weight_path` [kt-kernel/python/utils/moe_kernel.py:168]().

Sources: [kt-kernel/python/utils/amx.py:119-174](), [kt-kernel/python/utils/moe_kernel.py:125-180]()

### Pre-Quantized Weight Path

The `load_weights` method loads pre-quantized weights from disk. This is the standard path for deployment, using weights converted offline [kt-kernel/python/utils/amx.py:176-185]().

```mermaid
graph LR
    DISK["Disk Files<br/>.safetensors or .gguf"]
    LOADER["Format-Specific Loader<br/>SafeTensorLoader/GGUFLoader"]
    WRAPPER["MoEWrapper.load_weights()"]
    CONFIG["MOEConfig<br/>load=True or pointers"]
    TASK["load_weights_task"]
    CPP["C++ Backend<br/>Load from disk or pointers"]
    
    DISK --> LOADER
    LOADER --> WRAPPER
    WRAPPER --> CONFIG
    CONFIG --> TASK
    TASK --> CPP
```

**Pre-Quantized Weight Loading Flow**

The process varies by backend:

*   **AMX Backend (SafeTensor format)**:
    1.  Detect if merged `.safetensors` files exist [kt-kernel/python/utils/amx.py:171-175]().
    2.  Initialize singleton `SafeTensorLoader` [kt-kernel/python/utils/amx.py:179-181]().
    3.  Load expert weights with `load_experts(base_key)` [kt-kernel/python/utils/amx.py:236]().
    4.  Extract weight and scale pointers organized by NUMA node and expert [kt-kernel/python/utils/amx.py:255-285]().
    5.  Configure `MOEConfig` with pointer arrays [kt-kernel/python/utils/amx.py:288-294]().
    6.  Submit `load_weights_task` [kt-kernel/python/utils/amx.py:305-306]().

*   **Llamafile Backend (GGUF format)**:
    1.  Initialize singleton `GGUFLoader` [kt-kernel/python/utils/llamafile.py:77-79]().
    2.  Load quantized tensors from GGUF [kt-kernel/python/utils/llamafile.py:189-203]().
    3.  Keep tensors alive in `self.weights_to_keep` [kt-kernel/python/utils/llamafile.py:140]().
    4.  Configure `MOEConfig` with weight pointers and `ggml_type` enums [kt-kernel/python/utils/llamafile.py:207-218]().
    5.  Submit `load_weights_task` [kt-kernel/python/utils/llamafile.py:222]().

Sources: [kt-kernel/python/utils/amx.py:176-316](), [kt-kernel/python/utils/llamafile.py:158-223](), [kt-kernel/python/utils/loader.py:102-170]()

## MOEConfig Structure

The `MOEConfig` struct (exposed via `kt_kernel_ext.moe`) is the central data structure that bridges Python and C++. It contains all metadata and pointers needed for MoE inference [kt-kernel/ext_bindings.cpp:502-563]().

| Category | Fields | Purpose |
| :--- | :--- | :--- |
| **Basic** | `expert_num`, `num_experts_per_tok`, `hidden_size`, `intermediate_size` | Model dimensions [kt-kernel/ext_bindings.cpp:502-510]() |
| **GPU Offloading** | `gpu_experts_mask`, `physical_to_logical_map` | Expert distribution between CPU/GPU [kt-kernel/ext_bindings.cpp:511-515]() |
| **Weight Pointers** | `gate_projs`, `up_projs`, `down_projs`, `*_scales` | 2D pointer arrays: `[numa_id][expert_id]` [kt-kernel/ext_bindings.cpp:525-545]() |
| **Mode Control** | `save`, `load`, `path` | Online quantization vs pre-quantized loading [kt-kernel/ext_bindings.cpp:518-523]() |
| **GGML Types** | `gate_type`, `up_type`, `down_type` | `ggml_type` enums for Llamafile backend [kt-kernel/ext_bindings.cpp:555-560]() |

Sources: [kt-kernel/ext_bindings.cpp:502-563](), [kt-kernel/operators/llamafile/moe.hpp:36-88]()

## Task Submission Flow

Weight loading executes asynchronously via the `CPUInfer` task queue. The submission flow uses `pybind11` wrapper functions that encapsulate C++ method calls [kt-kernel/ext_bindings.cpp:162-200]().

```mermaid
sequenceDiagram
    participant Python as Python MoEWrapper
    participant Binding as MOEBindings
    participant CPUInfer as CPUInfer Queue
    participant Backend as C++ TP_MOE

    Python->>Binding: moe.load_weights_task(map_ptr)
    Binding->>Binding: Create Args{moe, physical_to_logical_map}
    Binding-->>Python: Return (fn_ptr, args_ptr)
    
    Python->>CPUInfer: submit((fn_ptr, args_ptr))
    CPUInfer->>Backend: Enqueue & Execute TP_MOE::load_weights
    
    Python->>CPUInfer: sync()
    Note over CPUInfer: Block until loading completes
```

**Weight Loading Task Submission Sequence**

### LoadWeightsBindings Implementation

The `pybind11` binding uses a callback structure where an `inner` static function enqueues the actual method call to the `CPUInfer` instance [kt-kernel/ext_bindings.cpp:185-188]().

```cpp
// [kt-kernel/ext_bindings.cpp:190-205]
class LoadWeightsBindings {
   public:
    struct Args {
      CPUInfer* cpuinfer;
      TP_MOE<T>* moe;
    };
    static void inner(void* args) {
      Args* args_ = (Args*)args;
      args_->cpuinfer->enqueue(&TP_MOE<T>::load_weights, args_->moe);
    }
    static std::pair<intptr_t, intptr_t> cpuinfer_interface(std::shared_ptr<TP_MOE<T>> moe,
                                                            const uintptr_t physical_to_logical_map = 0) {
      Args* args = new Args{nullptr, moe.get()};
      // ...
      return std::make_pair((intptr_t)&inner, (intptr_t)args);
    }
};
```

Sources: [kt-kernel/ext_bindings.cpp:179-205]()

## Format-Specific Loaders

### SafeTensorLoader (AMX/General MoE)

Loads NUMA-sharded expert weights from `.safetensors` files [kt-kernel/python/utils/loader.py:102-114](). It maps expert IDs and NUMA IDs to specific tensor keys [kt-kernel/python/utils/loader.py:187-200]().

*   **Key Mapping**: `blk.{layer_idx}.ffn_{up|gate|down}_exps.{expert_id}.numa.{numa_id}.weight` [kt-kernel/python/utils/loader.py:187-195]().
*   **Singleton Pattern**: Often used as a singleton per model to avoid redundant file handle overhead [kt-kernel/python/utils/amx.py:179-181]().

Sources: [kt-kernel/python/utils/loader.py:102-238](), [kt-kernel/python/utils/amx.py:176-185]()

### GGUFLoader (Llamafile Backend)

Provides access to GGUF format weights. It handles the translation of PyTorch-style tensor names to GGUF-standard names (e.g., `mlp.down_proj` to `ffn_down`) [kt-kernel/python/utils/loader.py:53-99]().

```python
# [kt-kernel/python/utils/loader.py:62-64]
    name = name.replace(".mlp.down_proj", ".ffn_down")
    name = name.replace(".mlp.gate_proj", ".ffn_gate")
    name = name.replace(".mlp.up_proj", ".ffn_up")
```

Sources: [kt-kernel/python/utils/loader.py:53-99](), [kt-kernel/python/utils/llamafile.py:77-80]()

## GPU Weight Reconstruction

For heterogeneous deployment (e.g., via SGLang), weights may need to be reconstructed from CPU-optimized formats to GPU-optimized formats, especially when Tensor Parallel (TP) counts differ [kt-kernel/python/utils/amx.py:522-530]().

The `submit_write_weight_scale_to_buffer` method handles this by submitting a specialized task to the C++ backend [kt-kernel/python/utils/amx.py:542-552]().

```cpp
// [kt-kernel/ext_bindings.cpp:256-270]
struct WriteWeightScaleToBufferBindings {
    struct Args {
      CPUInfer* cpuinfer;
      MoeClass* moe;
      // ...
    };
    static void inner(void* args) {
      Args* args_ = (Args*)args;
      args_->cpuinfer->enqueue(&MoeClass::write_weight_scale_to_buffer, ...);
    }
};
```

Sources: [kt-kernel/python/utils/amx.py:522-563](), [kt-kernel/ext_bindings.cpp:256-299]()

## Summary of Loaders and Formats

| Loader Class | Format | Supported Quantization | Use Case |
| :--- | :--- | :--- | :--- |
| `SafeTensorLoader` | SafeTensors | INT4, INT8, FP8 | AMX/General MoE backends [kt-kernel/python/utils/loader.py:102]() |
| `FP8SafeTensorLoader` | SafeTensors | FP8 (Per-channel/Block) | DeepSeek-V3/R1 FP8 weights [kt-kernel/python/utils/loader.py:240]() |
| `GGUFLoader` | GGUF | Q4_K, Q8_0, IQ4_NL, etc. | Llamafile backend [kt-kernel/python/utils/llamafile.py:77]() |
| `BF16SafeTensorLoader` | SafeTensors | BF16 (Native) | High-precision CPU inference [kt-kernel/python/utils/loader.py:418]() |

Sources: [kt-kernel/python/utils/loader.py:1-850](), [kt-kernel/python/utils/amx.py:8-14]()

---

# Page: Model Deployment Guides

# Model Deployment Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/README.md](doc/README.md)
- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/en/DeepseekR1_V3_tutorial.md](doc/en/DeepseekR1_V3_tutorial.md)
- [doc/en/FAQ.md](doc/en/FAQ.md)
- [doc/en/Kimi-K2.5.md](doc/en/Kimi-K2.5.md)
- [doc/en/MiniMax-M2.5.md](doc/en/MiniMax-M2.5.md)
- [doc/en/Qwen3.5.md](doc/en/Qwen3.5.md)
- [doc/en/SFT_Installation_Guide_KimiK2.5.md](doc/en/SFT_Installation_Guide_KimiK2.5.md)
- [doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md](doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md)

</details>



This document provides a high-level overview of deploying large language models with KTransformers. It covers the general deployment workflow, configuration patterns, and key concepts that apply across all supported models. For model-specific deployment instructions, see the child pages for [DeepSeek R1, V3, and V3.2](#9.1), [Kimi-K2 and Kimi-K2-Thinking](#9.2), [Kimi-K2.5](#9.3), [FP8 Hybrid Quantization Models](#9.4), [Qwen Models (Qwen3MoE, Qwen3-Next, Qwen3.5, Qwen3-Coder-Next)](#9.5), [GLM Models (GLM-4-MoE, GLM-5, GLM-5.1)](#9.6), [MiniMax Models (M2, M2.1, M2.5)](#9.7), and [LLaMA 4 (Experimental)](#9.8).

## Deployment Workflow Overview

Deploying a model with KTransformers involves three main stages: weight acquisition, configuration (including optional quantization), and server initialization. The framework supports heterogeneous deployment where different model components run on different hardware (GPU/CPU) based on arithmetic intensity [README.md:14-16]().

### Deployment Pipeline Diagram

```mermaid
graph TD
    subgraph "Stage 1: Weight Acquisition"
        HF["HuggingFace Model<br/>model_path parameter"]
        GGUF["GGUF Quantized Weights<br/>gguf_path parameter"]
        RAW["RAWINT4/FP8 Weights<br/>Native Precision"]
    end
    
    subgraph "Stage 2: Configuration & Conversion"
        YAML["YAML Optimization Rules<br/>ktransformers/optimize/optimize_rules/"]
        Conv["Weight Conversion<br/>scripts/convert_cpu_weights.py"]
        DeviceAlloc["Device Allocation<br/>transfer_map for multi-GPU"]
    end
    
    subgraph "Stage 3: Server Initialization"
        KTCli["kt chat / kt-cli<br/>Interactive session"]
        SGLang["SGLang Integration<br/>--kt-cpuinfer flag"]
        BalanceServe["main.py --backend_type balance_serve<br/>Multi-concurrency"]
    end
    
    subgraph "Runtime Architecture"
        GPU["GPU Operations<br/>MLA attention<br/>Shared experts<br/>Hot routed experts"]
        CPU["CPU Operations<br/>Cold routed experts<br/>CPUInfer thread pool<br/>AMX/AVX kernels"]
        Cache["3-Layer KV Cache<br/>GPU/CPU/Disk<br/>prefix_cache module"]
    end
    
    HF --> YAML
    GGUF --> YAML
    RAW --> YAML
    
    YAML --> Conv
    Conv --> DeviceAlloc
    
    DeviceAlloc --> KTCli
    DeviceAlloc --> SGLang
    DeviceAlloc --> BalanceServe
    
    KTCli --> GPU
    SGLang --> GPU
    BalanceServe --> GPU
    
    GPU --> Cache
    CPU --> Cache
```
**Sources:** [README.md:14-51](), [doc/en/DeepseekR1_V3_tutorial.md:20-35](), [doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md:63-83]()

## Supported Models and Hardware Requirements

KTransformers supports multiple model families with varying hardware requirements. The table below summarizes minimum configurations for inference:

| Model Family | Parameters | Min GPU VRAM | Min CPU RAM | Quantization | Example Backend |
|--------------|------------|--------------|-------------|--------------|-----------------|
| DeepSeek-V3/R1 | 671B | 14GB | 382GB | Q4_K_M / FP8 | `local_chat.py` |
| Kimi-K2.5 | Large | 48GB (2x4090) | 600GB | RAWINT4 | SGLang + `sglang-kt` |
| GLM-5 | Large | Varies | 200GB+ | BF16 / FP8 | SGLang + `kt-kernel` |
| MiniMax-M2.5 | Large | 48GB (2x4090) | 200GB | FP8 | SGLang + `kt-kernel` |
| Qwen3.5 | 400B | 96GB (4x4090) | 800GB | BF16 | SGLang + `sglang-kt` |

**Sources:** [README.md:81-108](), [doc/en/DeepseekR1_V3_tutorial.md:73-117](), [doc/en/Kimi-K2.5.md:13-20](), [doc/en/MiniMax-M2.5.md:13-19](), [doc/en/Qwen3.5.md:18-24]()

## Core Deployment Components

### 1. YAML Configuration System
YAML optimization rules control module injection and device placement. Each rule consists of `match` patterns and `replace` specifications. The framework uses `InjectRules.apply` to iterate through the model and replace standard layers with optimized KTransformers operators.

**Common Operators:**
* `KDeepseekV2Attention`: Optimized MLA attention for GPU.
* `KTransformersExperts`: Expert offloading to CPU using optimized AMX/AVX kernels [README.md:64-68]().
* `KTransformersLinear`: Quantized linear kernels like Marlin or llamafile backends [README.md:49-51]().

### 2. Weight Conversion and Quantization
For models like DeepSeek V3.2 or Kimi-K2.5, weights often need conversion or quantization for optimal CPU inference.
* `convert_cpu_weights.py`: Used to convert FP8/BF16 weights to INT4/INT8 for CPU offloading [doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md:74-82]().
* `convert_lora.py`: Used to convert LoRA adapters for SGLang serving [doc/en/SFT_Installation_Guide_KimiK2.5.md:179-184]().

### 3. SGLang Integration
The preferred production serving path is via the `sglang-kt` integration, which uses specific `--kt-*` flags to manage the heterogeneous backend [doc/en/Kimi-K2.5.md:76-96]().

## Deployment Integration Diagram

This diagram bridges the high-level deployment concepts to the specific code entities used in the KTransformers framework.

```mermaid
graph LR
    subgraph "Python Entry Points"
        CLI["kt-cli / kt chat"]
        SGLangSrv["sglang.launch_server"]
        LF["llamafactory-cli"]
    end

    subgraph "Core Logic (kt-kernel)"
        CPUInf["kt_kernel_ext.CPUInfer<br/>Thread pool management"]
        MoEWrap["KTMoEWrapper<br/>Expert routing"]
        Scripts["scripts/convert_cpu_weights.py<br/>Weight conversion"]
    end

    subgraph "Optimization & SFT"
        Rules["optimize_rules/*.yaml"]
        SFTBackend["kt-sft backend<br/>LlamaFactory integration"]
    end

    CLI --> MoEWrap
    SGLangSrv --> CPUInf
    LF --> SFTBackend
    SFTBackend --> Rules
    MoEWrap --> CPUInf
    CPUInf --> Scripts
```
**Sources:** [README.md:57-87](), [doc/en/Kimi-K2.5.md:76-96](), [doc/en/SFT_Installation_Guide_KimiK2.5.md:147-152]()

## Model-Specific Guide Links

For detailed step-by-step guides, refer to the following sub-pages:

* **[DeepSeek R1, V3, and V3.2](#9.1)**: Deploying the 671B MoE models with various quantization levels and AMX-accelerated kernels [doc/en/DeepseekR1_V3_tutorial.md:52-61](). For details, see [DeepSeek R1, V3, and V3.2](#9.1).
* **[Kimi-K2 and Kimi-K2-Thinking](#9.2)**: Deployment of Kimi-K2 using RAWINT4 weights and SGLang [README.md:28-36](). For details, see [Kimi-K2 and Kimi-K2-Thinking](#9.2).
* **[Kimi-K2.5](#9.3)**: Deployment of Kimi-K2.5 with LoRA serving support and RAWINT4 weights [doc/en/Kimi-K2.5.md:1-11](). For details, see [Kimi-K2.5](#9.3).
* **[FP8 Hybrid Quantization Models](#9.4)**: Advanced usage of FP8 kernels for DeepSeek models [README.md:43-44](). For details, see [FP8 Hybrid Quantization Models](#9.4).
* **[Qwen Models (Qwen3MoE, Qwen3-Next, Qwen3.5, Qwen3-Coder-Next)](#9.5)**: Optimizing Qwen3.5-MoE-400B and Qwen3MoE families [doc/en/Qwen3.5.md:1-11](). For details, see [Qwen Models (Qwen3MoE, Qwen3-Next, Qwen3.5, Qwen3-Coder-Next)](#9.5).
* **[GLM Models (GLM-4-MoE, GLM-5, GLM-5.1)](#9.6)**: Deploying GLM-5 and GLM-4-MoE with native precision [README.md:23-35](). For details, see [GLM Models (GLM-4-MoE, GLM-5, GLM-5.1)](#9.6).
* **[MiniMax Models (M2, M2.1, M2.5)](#9.7)**: Deployment of MiniMax-M2.1 and M2.5 with native FP8 support [README.md:22-26](). For details, see [MiniMax Models (M2, M2.1, M2.5)](#9.7).
* **[LLaMA 4 (Experimental)](#9.8)**: Early support for Meta LLaMA 4 models [README.md:40](). For details, see [LLaMA 4 (Experimental)](#9.8).

**Sources:** [README.md:19-48](), [doc/en/DeepseekR1_V3_tutorial.md:1-63](), [doc/en/Kimi-K2.5.md:1-11](), [doc/en/MiniMax-M2.5.md:1-11](), [doc/en/Qwen3.5.md:1-11]()

---

# Page: DeepSeek R1, V3, and V3.2

# DeepSeek R1, V3, and V3.2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/README.md](doc/README.md)
- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/en/DeepseekR1_V3_tutorial.md](doc/en/DeepseekR1_V3_tutorial.md)
- [doc/en/FAQ.md](doc/en/FAQ.md)
- [doc/en/Kimi-K2.5.md](doc/en/Kimi-K2.5.md)
- [doc/en/MiniMax-M2.5.md](doc/en/MiniMax-M2.5.md)
- [doc/en/Qwen3.5.md](doc/en/Qwen3.5.md)
- [doc/en/SFT_Installation_Guide_KimiK2.5.md](doc/en/SFT_Installation_Guide_KimiK2.5.md)
- [doc/en/balance-serve.md](doc/en/balance-serve.md)
- [doc/en/fp8_kernel.md](doc/en/fp8_kernel.md)
- [doc/en/install.md](doc/en/install.md)
- [doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md](doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md)
- [doc/en/llama4.md](doc/en/llama4.md)
- [doc/zh/DeepseekR1_V3_tutorial_zh.md](doc/zh/DeepseekR1_V3_tutorial_zh.md)

</details>



## Purpose and Scope

This page provides a complete deployment guide for DeepSeek-R1 and DeepSeek-V3 models (671B parameters) and the newer DeepSeek-V3.2 using KTransformers. It covers weight preparation, server launch configurations for both the `ktransformers` and `balance_serve` backends, and integration with SGLang for AMX-accelerated INT4 inference.

## Model Architecture Overview

DeepSeek-R1 and DeepSeek-V3 are 671B parameter Mixture-of-Experts (MoE) models featuring:

- **236B total parameters**, 21B activated per token. [doc/en/DeepseekR1_V3_tutorial.md:52-52]()
- **160 experts per layer** with top-8 routing. [doc/en/DeepseekR1_V3_tutorial.md:137-140]()
- **Multi-head Latent Attention (MLA)** with compressed KV cache. [doc/en/DeepseekR1_V3_tutorial.md:97-97]()
- **60 transformer layers** including shared and routed experts. [doc/en/DeepseekR1_V3_tutorial.md:52-58]()

**Key Components:**

| Component | Placement | Quantization |
|-----------|-----------|--------------|
| MLA Attention | GPU | FP8/BF16 |
| Shared Experts | GPU | FP8/BF16 |
| Routed Experts | CPU | INT4/INT8/GGUF |
| Embeddings | CPU | GGUF |

Sources: [doc/en/DeepseekR1_V3_tutorial.md:37-60](), [doc/en/balance-serve.md:107-125]()

## Hardware Requirements

### Minimum Configuration (V3/R1 Q4_K_M)

- **GPU**: 1× 24GB VRAM (e.g., RTX 4090). [doc/en/DeepseekR1_V3_tutorial.md:86-86]()
- **CPU**: Intel Xeon with AMX support (e.g., Sapphire Rapids) or AVX512. [doc/en/DeepseekR1_V3_tutorial.md:85-85]()
- **RAM**: 382GB DRAM for single socket; 1TB for dual socket. [doc/en/DeepseekR1_V3_tutorial.md:89-93]()

### DeepSeek-V3.2 / Kimi-K2.5 Configuration

- **GPU**: NVIDIA RTX 4090s (Multi-GPU recommended for long context). [doc/en/Kimi-K2.5.md:16-16]()
- **CPU**: x86 CPU with AVX512F or AMX support. [doc/en/Kimi-K2.5.md:17-17]()
- **RAM**: ~600GB system memory for 671B models in INT4. [doc/en/Kimi-K2.5.md:18-18]()

Sources: [doc/en/DeepseekR1_V3_tutorial.md:73-93](), [doc/en/Kimi-K2.5.md:13-20]()

## Deployment Architecture

The system uses a heterogeneous architecture where the GPU handles the heavy MLA computation while the CPU handles the massive MoE expert weights.

### System Data Flow and Entity Mapping

```mermaid
graph TB
    subgraph "User Interface"
        CLI["local_chat.py"]
        SRV["server/main.py"]
    end
    
    subgraph "Model Configuration"
        MPath["--model_path<br/>config.json"]
        GPath["--gguf_path<br/>weights"]
        ORule["--optimize_config_path<br/>YAML"]
    end
    
    subgraph "Inference Engine"
        KTE["KTransformersEngine"]
        BS["balance_serve<br/>(multi-concurrency)"]
    end
    
    subgraph "Compute Backends"
        GPU["GPU: MLA + Shared Experts<br/>(Triton/FlashInfer)"]
        CPU["CPU: Routed Experts<br/>(AMX/AVX/libnuma)"]
    end
    
    CLI --> MPath
    SRV --> MPath
    MPath --> KTE
    GPath --> KTE
    ORule --> KTE
    
    KTE --> BS
    BS --> GPU
    BS --> CPU
```

Sources: [doc/en/DeepseekR1_V3_tutorial.md:133-152](), [doc/en/balance-serve.md:21-25]()

## Weight Preparation

### FP8 Hybrid Quantization (V3/R1)

For high-performance serving, KTransformers supports a hybrid mode where GPU linear layers use FP8 while MoE experts remain in GGUF/INT4. [doc/en/fp8_kernel.md:4-9]()

**Manual Merging:**
Users can merge FP8 safetensors with GGUF weights for the hybrid backend:
```shell
python merge_tensors/merge_safetensor_gguf.py \
  --safetensor_path <fp8_safetensor_path> \
  --gguf_path <gguf_folder_path> \
  --output_path <merged_output_path>
```
Sources: [doc/en/fp8_kernel.md:36-48]()

### CPU Weight Conversion

To optimize CPU inference, weights can be converted to INT4 or INT8 specifically for the CPU backend. [doc/en/SFT_Installation_Guide_KimiK2.5.md:191-194]()

```bash
python ktransformers/kt-kernel/scripts/convert_cpu_weights.py \
  --base_path /path/to/model \
  --output_dir /path/to/output_int8
```
Sources: [doc/en/SFT_Installation_Guide_KimiK2.5.md:191-200]()

## Deployment Options

### DeepSeek R1/V3 with `balance_serve`

The `balance_serve` backend (v0.2.4+) implements high-performance asynchronous concurrent scheduling in C++, including continuous batching and chunked prefill. [doc/en/balance-serve.md:5-7]()

```bash
python ktransformers/server/main.py \
  --port 10002 \
  --model_path <path_to_config> \
  --gguf_path <path_to_gguf> \
  --optimize_config_path ktransformers/optimize/optimize_rules/DeepSeek-V3-Chat-serve.yaml \
  --max_new_tokens 1024 \
  --cache_lens 32768 \
  --max_batch_size 4 \
  --backend_type balance_serve \
  --force_think
```

**Key Parameters:**
- `--cache_lens`: Total length of KV cache allocated by the scheduler (shared across requests). [doc/en/balance-serve.md:130-130]()
- `--max_batch_size`: Maximum number of concurrent requests (prefill + decode). [doc/en/balance-serve.md:131-131]()
- `--force_think`: Forces the model to output the reasoning/thinking tags for R1. [doc/en/balance-serve.md:137-137]()

Sources: [doc/en/balance-serve.md:114-137]()

### DeepSeek-V3.2 / Kimi-K2.5 via SGLang + KT-Kernel

DeepSeek-V3.2 and similar models (like Kimi-K2.5) can be served using the `sglang-kt` integration. [doc/en/Kimi-K2.5.md:76-96]()

```bash
python -m sglang.launch_server \
  --model /path/to/model \
  --kt-weight-path /path/to/weights \
  --kt-cpuinfer 96 \
  --kt-method RAWINT4 \
  --kt-num-gpu-experts 30 \
  --tensor-parallel-size 4 \
  --attention-backend flashinfer
```

**SGLang to KT-Kernel Mapping:**

```mermaid
graph LR
    subgraph "SGLang Layer"
        LS["launch_server"]
        TP["Tensor Parallel<br/>--tp"]
    end
    
    subgraph "KT-Kernel Layer"
        KTM["kt-method<br/>(RAWINT4/FP8)"]
        KTC["kt-cpuinfer<br/>(Thread Management)"]
        KTW["kt-weight-path<br/>(CPU Weights)"]
    end
    
    subgraph "Hardware Resource"
        GPU_M["GPU VRAM<br/>(Attention/Shared)"]
        CPU_M["System RAM<br/>(Routed Experts)"]
    end
    
    LS --> KTM
    LS --> KTC
    KTM --> KTW
    KTM --> GPU_M
    KTC --> CPU_M
```

Sources: [doc/en/Kimi-K2.5.md:76-96](), [doc/en/MiniMax-M2.5.md:74-94]()

## Performance Benchmarks

### V0.3 Preview (AMX-Accelerated MoE)

The V0.3-preview features an Intel AMX-accelerated kernel and selective expert activation. [doc/en/DeepseekR1_V3_tutorial.md:60-61]()

| Task | Hardware | Speed (tok/s) | Speedup vs llama.cpp |
|------|----------|---------------|----------------------|
| Prefill | Dual Xeon (64 cores) | 286.55 | ~28x |
| Decode | Dual Xeon (64 cores) | 13.69 | ~3x |

Sources: [doc/en/DeepseekR1_V3_tutorial.md:52-61]()

## Troubleshooting

### R1 No Thinking
If DeepSeek-R1 does not output reasoning tags, ensure the `--force_think` flag is used. [doc/en/balance-serve.md:124-124]()

### NUMA Performance
For dual-socket systems, use `USE_NUMA=1` during installation and run with `numactl -N 1 -m 1` (for single socket usage) or appropriate affinity to avoid cross-socket latency. [doc/en/DeepseekR1_V3_tutorial.md:151-152]()

### CUDA OOM
If running on a single 24GB GPU, ensure `--cache_lens` is not set too high (e.g., 32768) and that `optimize_config_path` correctly offloads enough experts to CPU. [doc/en/balance-serve.md:120-125]()

Sources: [doc/en/DeepseekR1_V3_tutorial.md:151-152](), [doc/en/balance-serve.md:120-137]()

---

# Page: Kimi-K2 and Kimi-K2-Thinking

# Kimi-K2 and Kimi-K2-Thinking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-sglang-kt.yml](.github/workflows/release-sglang-kt.yml)
- [.github/workflows/sync-sglang-submodule.yml](.github/workflows/sync-sglang-submodule.yml)
- [.gitmodules](.gitmodules)
- [doc/assets/MiniMax-M2_comparison.png](doc/assets/MiniMax-M2_comparison.png)
- [doc/assets/MiniMax-M2_speed.png](doc/assets/MiniMax-M2_speed.png)
- [doc/en/Kimi-K2-Thinking.md](doc/en/Kimi-K2-Thinking.md)
- [doc/en/Kimi-K2.md](doc/en/Kimi-K2.md)
- [doc/en/kt-kernel/GLM-5-Tutorial.md](doc/en/kt-kernel/GLM-5-Tutorial.md)
- [doc/en/kt-kernel/Kimi-K2-Thinking-Native.md](doc/en/kt-kernel/Kimi-K2-Thinking-Native.md)
- [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md](doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md)
- [doc/en/kt-kernel/amd_blis.md](doc/en/kt-kernel/amd_blis.md)

</details>



This page documents the deployment and optimization of the Kimi-K2 model family (including Kimi-K2-0905 and Kimi-K2-Thinking) using the KTransformers framework. These models are large-scale Mixture-of-Experts (MoE) architectures that leverage KTransformers' CPU-GPU heterogeneous inference capabilities to offload experts to system memory while maintaining high performance via Intel AMX and AVX-512 optimizations.

## 1. Deployment Overview

KTransformers supports Kimi-K2 through two primary serving backends: `balance_serve` (integrated into the KTransformers server) and the `sglang-kt` fork for high-concurrency production environments.

### 1.1 Model Variants and Resource Requirements

| Model Variant | Quantization | Backend | VRAM | DRAM | Performance (approx.) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Kimi-K2** | Q4_K_M (GGUF) | `balance_serve` | 14 GB | 600 GB | 10-14 TPS |
| **Kimi-K2-0905** | Q4_K_M (GGUF) | `balance_serve` | 14 GB | 600 GB | - |
| **Kimi-K2-Thinking** | AMX INT4 | `sglang-kt` | 48 GB+ | 650 GB | 46 total tok/s (decode) |
| **Kimi-K2-Thinking** | RAWINT4 | `sglang-kt` | 48 GB+ | 650 GB | 33-53 TPS (Prefill) |

**Sources:** [doc/en/Kimi-K2.md:6-10](), [doc/en/Kimi-K2.md:26-27](), [doc/en/Kimi-K2-Thinking.md:18-19](), [doc/en/Kimi-K2-Thinking.md:30-31](), [doc/en/kt-kernel/Kimi-K2-Thinking-Native.md:15-20](), [doc/en/kt-kernel/Kimi-K2-Thinking-Native.md:143-148]()

---

## 2. Serving Kimi-K2 with balance_serve

The `balance_serve` backend is the native KTransformers multi-concurrency solution. It is optimized for GGUF weights and utilizes `optimize_rules` to inject CPU-optimized MoE operators.

### 2.1 Configuration and Launch
To run Kimi-K2 or Kimi-K2-0905, use the `ktransformers.server.main` entry point with the following parameters:

```bash
python ktransformers/server/main.py \
  --port 10002 \
  --model_path <path_to_safetensor_config> \
  --gguf_path <path_to_gguf_files> \
  --optimize_config_path ktransformers/optimize/optimize_rules/DeepSeek-V3-Chat-serve.yaml \
  --max_new_tokens 1024 \
  --cache_lens 32768 \
  --chunk_size 256 \
  --max_batch_size 4 \
  --backend_type balance_serve
```

### 2.2 Data Flow: balance_serve Architecture
The following diagram illustrates how the `balance_serve` backend associates system components with code entities during a Kimi-K2 request.

**Diagram: Kimi-K2 balance_serve Execution Flow**
```mermaid
graph TD
    subgraph "Request Entry"
        API["ktransformers/server/main.py"]
        ROUTER["FastAPI Router"]
    end

    subgraph "Inference Core"
        BACKEND["balance_serve<br/>(BackendInterface)"]
        RULE["DeepSeek-V3-Chat-serve.yaml<br/>(OptimizeConfig)"]
        INJECT["Operator Injection<br/>(optimize_and_load_model)"]
    end

    subgraph "Operator Space"
        MOE["KTMoEWrapper<br/>(kt-kernel)"]
        GGUF_LOADER["GGUF Weight Loader<br/>(llamafile backend)"]
    end

    API --> ROUTER
    ROUTER --> BACKEND
    BACKEND --> INJECT
    INJECT --> RULE
    INJECT --> MOE
    MOE --> GGUF_LOADER
```
**Sources:** [doc/en/Kimi-K2.md:43-53]()

---

## 3. Serving Kimi-K2-Thinking with SGLang

For the "Thinking" variant, KTransformers integrates with `sglang-kt` (the kvcache-ai fork of SGLang) to provide advanced features like chunked prefill and mixed-batching.

### 3.1 Quantized vs. Native Deployment
1.  **Quantized Deployment:** Uses AMX INT4 weights specifically quantized for CPU.
    *   **CPU Weights:** `KVCache-ai/Kimi-K2-Thinking-CPU-weight`
    *   **Method:** `--kt-method AMXINT4`
2.  **Native Deployment:** Uses the same RAWINT4 weights for both CPU and GPU.
    *   **Weights:** `moonshotai/Kimi-K2-Thinking`
    *   **Method:** `--kt-method RAWINT4`

### 3.2 SGLang Launch Command (Native Example)
Native deployment allows the CPU and GPU to share the same INT4 weight files.

```bash
python -m sglang.launch_server \
  --model /path/to/kimi-k2-thinking \
  --kt-weight-path /path/to/kimi-k2-thinking \
  --kt-cpuinfer 96 \
  --kt-threadpool-count 2 \
  --kt-num-gpu-experts 8 \
  --kt-method RAWINT4 \
  --kt-gpu-prefill-token-threshold 400 \
  --mem-fraction-static 0.94 \
  --tensor-parallel-size 2 \
  --chunked-prefill-size 65536 \
  --attention-backend flashinfer
```

### 3.3 Prefill Strategy: Layerwise vs. Hybrid
The parameter `--kt-gpu-prefill-token-threshold` determines the prefill behavior:
*   **$\leq$ Threshold (Hybrid):** Uses both CPU and GPU. No extra VRAM required, but performance degrades slowly as token count increases.
*   **> Threshold (Layerwise):** Uses GPU only by processing layers sequentially. Requires significant extra VRAM (~9GB for K2-Thinking) but scales near-exponentially.

**Sources:** [doc/en/Kimi-K2-Thinking.md:6-15](), [doc/en/Kimi-K2-Thinking.md:30-34](), [doc/en/kt-kernel/Kimi-K2-Thinking-Native.md:71-92](), [doc/en/kt-kernel/Kimi-K2-Thinking-Native.md:108-114]()

---

## 4. System Architecture and Implementation

KTransformers bridges the gap between high-level Python serving frameworks and low-level C++ kernels.

**Diagram: Kimi-K2-Thinking SGLang-KT Integration**
```mermaid
graph TD
    subgraph "Serving Layer"
        SGL["sglang.launch_server"]
        WORKER["WorkerPool"]
    end

    subgraph "KTransformers Core"
        KTW["KTMoEWrapper"]
        METH["--kt-method (RAWINT4/AMXINT4)"]
    end

    subgraph "Hardware Kernels"
        AMX["AMX_MOE_BASE (Intel AMX)"]
        AVX["AVX512/AVX2 Kernels"]
        GPU["FlashInfer/CUTLASS (GPU)"]
    end

    SGL --> WORKER
    WORKER --> KTW
    KTW --> METH
    METH --> AMX
    METH --> AVX
    METH --> GPU
```

### 4.1 Key Implementation Parameters
*   **`--kt-cpuinfer`**: Number of CPU inference threads. Recommended to be set to (number of physical CPU cores - number of GPUs).
*   **`--kt-threadpool-count`**: Number of thread pools, typically set to match the NUMA node count.
*   **`--kt-num-gpu-experts`**: Number of experts retained on GPUs to accelerate decoding.
*   **`--kt-max-deferred-experts-per-token`**: Used in native mode to control how many experts are deferred for processing.

**Sources:** [doc/en/Kimi-K2-Thinking.md:38-41](), [doc/en/kt-kernel/Kimi-K2-Thinking-Native.md:76-81](), [doc/en/kt-kernel/Kimi-K2-Thinking-Native.md:120-125]()

---

## 5. Performance and Optimization

### 5.1 NUMA and Threading
For dual-socket systems, enabling NUMA optimizations increases performance from roughly 10 TPS to 14 TPS for Kimi-K2.

### 5.2 Throughput Benchmarks (Kimi-K2-Thinking)
Based on testing with 8x NVIDIA L20 and Intel Xeon Gold 6454S (Quantized AMXINT4):

| Phase | Metric | Value |
| :--- | :--- | :--- |
| **Prefill** | Input Token Throughput | 577.74 tok/s |
| **Decode** | Output Token Throughput | 45.91 tok/s |
| **Decode** | Median ITL | 797.89 ms |

For Native RAWINT4 (Single Concurrency Prefill tps):

| GPU Config | 2048 tokens | 8192 tokens | 32768 tokens |
| :--- | :--- | :--- | :--- |
| 1x RTX 4090 | 53 | 184 | 290 (qlen=30k) |
| 2x RTX 4090 | 85 | 294 | 529 |
| 8x RTX 4090 | 130 | 435 | 1055 |

**Sources:** [doc/en/Kimi-K2.md:8-9](), [doc/en/Kimi-K2-Thinking.md:63-130](), [doc/en/kt-kernel/Kimi-K2-Thinking-Native.md:143-148]()

---

# Page: Kimi-K2.5

# Kimi-K2.5

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/Kimi-K2.5.md](doc/en/Kimi-K2.5.md)
- [doc/en/MiniMax-M2.5.md](doc/en/MiniMax-M2.5.md)
- [doc/en/Qwen3.5.md](doc/en/Qwen3.5.md)
- [doc/en/SFT_Installation_Guide_KimiK2.5.md](doc/en/SFT_Installation_Guide_KimiK2.5.md)
- [doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md](doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md)

</details>



Kimi-K2.5 is a large Mixture-of-Experts (MoE) model from Moonshot AI that supports CPU-GPU heterogeneous inference through the KTransformers framework. The model features native RAWINT4 quantized weights for both CPU and GPU execution and supports LoRA fine-tuning via the `kt-sft` backend.

---

## Overview

**Key Features:**
- **Native RAWINT4 Support:** Optimized for both CPU and GPU without additional quantization steps [doc/en/Kimi-K2.5.md:61-64]().
- **Heterogeneous Inference:** Efficiently offloads MoE experts to CPU while keeping attention and hot experts on GPU [doc/en/Kimi-K2.5.md:3]().
- **SGLang Integration:** Uses a custom fork (`sglang-kt`) for high-throughput production serving [doc/en/Kimi-K2.5.md:35-43]().
- **LoRA SFT:** Supports Supervised Fine-Tuning using LlamaFactory with KTransformers as the backend [doc/en/SFT_Installation_Guide_KimiK2.5.md:1-3]().

Sources: [doc/en/Kimi-K2.5.md:1-20](), [doc/en/SFT_Installation_Guide_KimiK2.5.md:1-10]()

---

## Hardware Requirements

### Inference Configuration
| Component | Minimum Specification |
|-----------|----------------------|
| **GPU** | 2× RTX 4090 (48GB total VRAM) [doc/en/Kimi-K2.5.md:16]() |
| **CPU** | x86 with AVX512F support (e.g., Intel Sapphire Rapids) [doc/en/Kimi-K2.5.md:17]() |
| **RAM** | At least 600GB system memory [doc/en/Kimi-K2.5.md:18]() |
| **Storage** | ~600GB for native RAWINT4 weights [doc/en/Kimi-K2.5.md:19]() |

### Fine-Tuning Configuration (LoRA SFT)
| Component | Minimum Specification |
|-----------|----------------------|
| **GPU** | 4× RTX 4090 (96GB total VRAM) [doc/en/SFT_Installation_Guide_KimiK2.5.md:27]() |
| **CPU** | x86 with AMX support [doc/en/SFT_Installation_Guide_KimiK2.5.md:28]() |
| **RAM** | At least 2TB system memory (swap allowed) [doc/en/SFT_Installation_Guide_KimiK2.5.md:29-30]() |
| **Storage** | ~1.2TB (BF16 weights + checkpoints) |

Sources: [doc/en/Kimi-K2.5.md:13-20](), [doc/en/SFT_Installation_Guide_KimiK2.5.md:22-39]()

---

## Architecture and Data Flow

The Kimi-K2.5 deployment pipeline leverages `kt-kernel` for inference and `kt-sft` for training. The system bridges the gap between high-parameter MoE models and consumer/prosumer hardware by distributing expert layers.

**Deployment Architecture Diagram:**

```mermaid
graph TB
    subgraph "Weight Formats"
        HF["HuggingFace Hub<br/>moonshotai/Kimi-K2.5"]
        RAWINT4["RAWINT4 Weights<br/>Native format<br/>~600GB"]
        INT8CPU["INT8 Weights<br/>convert_cpu_weights.py<br/>Reduced memory"]
        BF16["BF16 Weights<br/>For fine-tuning<br/>~1.2TB"]
    end
    
    subgraph "Inference Pipeline (kt-kernel)"
        SGLangServer["sglang.launch_server<br/>--kt-method RAWINT4<br/>--kt-cpuinfer 96"]
        KTKernelInfer["kt_kernel module<br/>KTMoEWrapper<br/>CPUInfer thread pool"]
        
        subgraph "Heterogeneous Runtime"
            GPU["GPU Layers<br/>Attention + Hot Experts"]
            CPU["CPU Layers<br/>Cold Experts"]
        end
    end
    
    subgraph "Fine-Tuning Pipeline (kt-sft)"
        LlamaFactoryCLI["llamafactory-cli train<br/>use_kt: true"]
        KTSFTBackend["KTransformers SFT Backend<br/>Heterogeneous training"]
        LoRAAdapter["LoRA Adapter<br/>adapter.safetensors"]
        ConvertLoRA["convert_lora.py<br/>SGLang Format Conversion"]
    end
    
    HF --> RAWINT4
    RAWINT4 --> SGLangServer
    RAWINT4 --> INT8CPU
    INT8CPU --> SGLangServer
    
    SGLangServer --> KTKernelInfer
    KTKernelInfer --> GPU
    KTKernelInfer --> CPU
    
    RAWINT4 --> BF16
    BF16 --> LlamaFactoryCLI
    LlamaFactoryCLI --> KTSFTBackend
    KTSFTBackend --> LoRAAdapter
    LoRAAdapter --> ConvertLoRA
    ConvertLoRA --> SGLangServer
```

Sources: [doc/en/Kimi-K2.5.md:68-96](), [doc/en/SFT_Installation_Guide_KimiK2.5.md:1-9](), [doc/en/SFT_Installation_Guide_KimiK2.5.md:177-184]()

---

## Inference Deployment

### Step 1: Installation
The inference environment (`kt-kernel`) requires both the KTransformers core and the specialized SGLang fork.

```bash
# Install kt-kernel
git clone https://github.com/kvcache-ai/ktransformers.git
cd ktransformers
git submodule update --init --recursive
cd kt-kernel && ./install.sh

# Install sglang-kt
pip install sglang-kt
```

Sources: [doc/en/Kimi-K2.5.md:25-43]()

### Step 2: Launching the Server
Kimi-K2.5 uses the `RAWINT4` method for high-efficiency heterogeneous execution.

**Launch Command (4x RTX 4090 Example):**
```bash
python -m sglang.launch_server \
  --model /path/to/kimi-k2.5 \
  --kt-weight-path /path/to/kimi-k2.5 \
  --kt-cpuinfer 96 \
  --kt-threadpool-count 2 \
  --kt-num-gpu-experts 30 \
  --kt-method RAWINT4 \
  --kt-gpu-prefill-token-threshold 400 \
  --tensor-parallel-size 4 \
  --chunked-prefill-size 32658 \
  --max-total-tokens 50000 \
  --attention-backend flashinfer \
  --trust-remote-code
```

**Key Parameters:**
- `--kt-method RAWINT4`: Specifies the native INT4 quantization format [doc/en/Kimi-K2.5.md:84]().
- `--kt-cpuinfer 96`: Number of CPU threads for expert computation [doc/en/Kimi-K2.5.md:81]().
- `--kt-threadpool-count 2`: Number of thread pools, typically matching NUMA nodes [doc/en/Kimi-K2.5.md:82]().
- `--kt-num-gpu-experts 30`: Number of MoE experts to pin in VRAM [doc/en/Kimi-K2.5.md:83]().
- `--kt-gpu-prefill-token-threshold 400`: Prefill tokens threshold to trigger GPU acceleration [doc/en/Kimi-K2.5.md:85]().

Sources: [doc/en/Kimi-K2.5.md:76-96]()

---

## LoRA Fine-Tuning (SFT)

Kimi-K2.5 supports LoRA SFT using the `kt-sft` backend. This requires converting the native INT4 weights to BF16 first.

### Training Workflow
1. **Weight Conversion:** Convert RAWINT4 to BF16 [doc/en/SFT_Installation_Guide_KimiK2.5.md:109-112]().
2. **Environment Setup:** Use the `kt-sft` environment with LlamaFactory [doc/en/SFT_Installation_Guide_KimiK2.5.md:75-85]().
3. **YAML Configuration:** Set `use_kt: true` and define `kt_optimize_rule` [doc/en/SFT_Installation_Guide_KimiK2.5.md:122-131]().

**Training Command:**
```bash
USE_KT=1 llamafactory-cli train examples/train_lora/kimik2_lora_sft_kt.yaml
```

Sources: [doc/en/SFT_Installation_Guide_KimiK2.5.md:147-151]()

### Serving with LoRA
After training, the adapter must be converted for SGLang serving. To optimize CPU memory, base weights can optionally be converted to INT8.

**LoRA Conversion:**
```bash
python ktransformers/kt-kernel/scripts/convert_lora.py \
  --base_path /path/to/kimi-base-model \
  --lora_path /path/to/llamafactory/output_dir \
  --output_path /path/to/lora_converted
```

**Serving Command:**
```bash
python -m sglang.launch_server \
  --enable-lora \
  --lora-paths lora1=/path/to/lora_converted \
  --lora-backend triton \
  --model-path /path/to/kimi-base-model \
  --kt-weight-path /path/to/kimi-base-model-int8/int8
```

Sources: [doc/en/SFT_Installation_Guide_KimiK2.5.md:179-184](), [doc/en/SFT_Installation_Guide_KimiK2.5.md:207-217]()

---

## Code Entity Mapping

This section maps the system components to their respective code entities and file locations.

**Inference Implementation Mapping:**

```mermaid
graph LR
    subgraph "SGLang Layer (kvcache-ai fork)"
        Launch["sglang.launch_server"]
        Runner["ModelRunner"]
    end
    
    subgraph "kt-kernel (C++ & Python)"
        KTWrapper["KTMoEWrapper<br/>(kt_kernel.py)"]
        BaseMoE["BaseMoEWrapper<br/>(base_moe.h)"]
        CPUExp["CPUInfer<br/>(cpuinfer.h)"]
        Buffer["KExpertsCPUBuffer<br/>(moe_wrapper.cpp)"]
    end
    
    subgraph "Weights"
        Loader["WeightLoader<br/>(weight_loader.py)"]
    end
    
    Launch --> Runner
    Runner --> KTWrapper
    KTWrapper --> BaseMoE
    BaseMoE --> CPUExp
    CPUExp --> Buffer
    KTWrapper --> Loader
```

**Training Implementation Mapping:**

```mermaid
graph LR
    subgraph "LlamaFactory"
        LF_CLI["llamafactory-cli"]
        LF_Train["Workflow.train"]
    end
    
    subgraph "kt-sft"
        KT_SFT_Back["KTransformers SFT Backend"]
        Inject["Operator Injection System"]
        Rules["kt_optimize_rule (YAML)"]
    end
    
    LF_CLI --> LF_Train
    LF_Train --> KT_SFT_Back
    KT_SFT_Back --> Inject
    Inject --> Rules
```

Sources: [doc/en/SFT_Installation_Guide_KimiK2.5.md:1-222](), [doc/en/Kimi-K2.5.md:1-154]()

---

# Page: FP8 Hybrid Quantization Models

# FP8 Hybrid Quantization Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/assets/MiniMax-M2_comparison.png](doc/assets/MiniMax-M2_comparison.png)
- [doc/assets/MiniMax-M2_speed.png](doc/assets/MiniMax-M2_speed.png)
- [doc/en/balance-serve.md](doc/en/balance-serve.md)
- [doc/en/fp8_kernel.md](doc/en/fp8_kernel.md)
- [doc/en/install.md](doc/en/install.md)
- [doc/en/kt-kernel/Kimi-K2-Thinking-Native.md](doc/en/kt-kernel/Kimi-K2-Thinking-Native.md)
- [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md](doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md)
- [doc/en/kt-kernel/amd_blis.md](doc/en/kt-kernel/amd_blis.md)
- [doc/en/llama4.md](doc/en/llama4.md)
- [doc/zh/DeepseekR1_V3_tutorial_zh.md](doc/zh/DeepseekR1_V3_tutorial_zh.md)

</details>



This document covers the deployment of DeepSeek-V3 and DeepSeek-R1 models using FP8 hybrid quantization. This architecture optimizes computational accuracy and memory efficiency by combining FP8-quantized attention and shared-expert layers on GPU with GGUF-quantized experts on CPU. It also details native FP8 and RAWINT4 support via the SGLang integration.

## Purpose and Architecture

### Hybrid Quantization Strategy

FP8 hybrid quantization implements a split-precision architecture where different model components use different quantization formats based on their computational characteristics:

- **FP8 Components (GPU)**: Attention layers and shared-expert modules use 8-bit floating-point quantization for higher accuracy [doc/en/fp8_kernel.md:7-8]().
- **GGUF Components (CPU)**: MoE expert layers retain GGML quantization (residing in CPU memory) for extreme parameter density and memory efficiency [doc/en/fp8_kernel.md:8-9]().

This approach reduces GPU VRAM requirements to approximately 19GB for DeepSeek-V3/R1 while maintaining inference quality through higher-precision attention computations [doc/en/fp8_kernel.md:14-15]().

**Supported Models:**
- DeepSeek-V3 (671B parameters) [doc/en/fp8_kernel.md:1]().
- DeepSeek-R1 (671B parameters) [doc/en/fp8_kernel.md:1]().
- MiniMax-M2.1 (Native FP8) [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:3]().
- Kimi-K2-Thinking (Native RAWINT4) [doc/en/kt-kernel/Kimi-K2-Thinking-Native.md:3]().

Sources: [doc/en/fp8_kernel.md:1-16](), [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:1-3](), [doc/en/kt-kernel/Kimi-K2-Thinking-Native.md:1-3]()

### Architecture Diagram: Natural Language to Code Entity Space

The following diagram maps the high-level hybrid architecture to the specific code entities and loaders used in the `kt-kernel` module.

```mermaid
graph TB
    subgraph "Natural Language Concepts"
        Input["Input Tokens"]
        FP8_Attn["FP8 Attention Layer"]
        GGUF_Exp["GGUF MoE Experts"]
        SGL_Native["Native Precision (SGLang)"]
    end

    subgraph "Code Entity Space (kt-kernel)"
        direction TB
        Loader["FP8SafeTensorLoader"]
        Wrapper["NativeMoEWrapper"]
        Kernel["AMXFP8_MOE"]
        CPUBuffer["KExpertsCPUBuffer"]
        SGL_KT["sglang-kt"]
    end

    Input --> Wrapper
    FP8_Attn -- "Loaded by" --> Loader
    Loader -- "Initializes" --> Kernel
    GGUF_Exp -- "Managed by" --> CPUBuffer
    Wrapper -- "Executes" --> Kernel
    SGL_Native -- "Managed via" --> SGL_KT
    SGL_KT -- "Calls" --> Wrapper
```

Sources: [doc/en/fp8_kernel.md:1-10](), [doc/en/kt-kernel/Kimi-K2-Thinking-Native.md:39-41](), [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:53-55]()

## Weight Acquisition and Merging

### Option 1: Pre-Merged Weights

KTransformers provides pre-merged weights combining FP8 and GGUF quantization formats on HuggingFace Hub:

| Model | Repository | Size | Format |
|-------|-----------|------|--------|
| DeepSeek-V3 | `KVCache-ai/DeepSeek-V3-GGML-FP8-Hybrid` | ~350GB | Merged Safetensors |
| DeepSeek-R1 | `KVCache-ai/DeepSeek-R1-GGML-FP8-Hybrid` | ~350GB | Merged Safetensors |

Sources: [doc/en/fp8_kernel.md:18-22]()

### Option 2: Manual Weight Merging

For users with separate FP8 safetensors and GGUF weights, use the merging script:

```bash
python merge_tensors/merge_safetensor_gguf.py \
  --safetensor_path <fp8_safetensor_path> \
  --gguf_path <gguf_folder_path> \
  --output_path <merged_output_path>
```

**Parameters:**
- `--safetensor_path`: Input path of FP8 safetensor file [doc/en/fp8_kernel.md:46-46]().
- `--gguf_path`: Input path of GGUF folder (e.g., Q4_K_M) [doc/en/fp8_kernel.md:47-47]().
- `--output_path`: Output path for the merged `.safetensors` file [doc/en/fp8_kernel.md:48-48]().

Sources: [doc/en/fp8_kernel.md:36-49]()

## Deployment via SGLang (Native Precision)

The `sglang-kt` integration allows running models in their native precision (FP8, BF16, or RAWINT4) without manual merging for certain architectures.

### Native FP8 (MiniMax-M2.1)
MiniMax-M2.1 provides native FP8 weights. Use the `--kt-method FP8` parameter [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:119]().

```bash
python -m sglang.launch_server \
  --model /path/to/minimax-m2.1 \
  --kt-method FP8 \
  --kt-weight-path /path/to/minimax-m2.1 \
  --kt-cpuinfer <cores>
```

### Native RAWINT4 (Kimi-K2-Thinking)
Kimi-K2 uses the same INT4 weights for both CPU and GPU. Use `--kt-method RAWINT4` [doc/en/kt-kernel/Kimi-K2-Thinking-Native.md:79]().

```bash
python -m sglang.launch_server \
  --model /path/to/kimi-k2-thinking \
  --kt-method RAWINT4 \
  --kt-weight-path /path/to/kimi-k2-thinking
```

Sources: [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:83-119](), [doc/en/kt-kernel/Kimi-K2-Thinking-Native.md:70-79]()

## Deployment Configuration (DeepSeek-V3/R1)

### Running with local_chat.py

Deploy FP8 hybrid quantization models using the `local_chat.py` script:

```bash
python ktransformers/local_chat.py \
  --model_path deepseek-ai/DeepSeek-V3 \
  --gguf_path <merged_weights_folder> \
  --optimize_config_path ktransformers/optimize/optimize_rules/DeepSeek-V3-Chat-fp8-linear-ggml-experts.yaml \
  --cpu_infer <cpu_cores + 1>
```

**Execution Notes:**
- **`--gguf_path`**: Pass the folder containing the merged `.safetensors` [doc/en/fp8_kernel.md:75-76]().
- **`--optimize_config_path`**: Uses the specific YAML rule for FP8 linear layers and GGML experts [doc/en/fp8_kernel.md:58-58]().

Sources: [doc/en/fp8_kernel.md:53-60]()

### Multi-Concurrency (balance_serve)

For multi-concurrency with hybrid models, use the `balance_serve` backend:

```bash
python ktransformers/server/main.py \
  --model_path <config_path> \
  --gguf_path <merged_weights_path> \
  --optimize_config_path ktransformers/optimize/optimize_rules/DeepSeek-V3-Chat-fp8-linear-ggml-experts-serve.yaml \
  --backend_type balance_serve \
  --max_batch_size 4
```

Sources: [doc/zh/DeepseekR1_V3_tutorial_zh.md:133-149]()

## Hardware Requirements

### Specifications for DeepSeek-V3/R1 Hybrid

- **GPU VRAM**: Recommended minimum 19GB available for FP8 kernel [doc/en/fp8_kernel.md:66-66]().
- **GPU Architecture**: Requires hardware with native FP8 support (e.g., NVIDIA RTX 4090/5090) [doc/en/fp8_kernel.md:67-67]().
- **CPU RAM**: Approximately 382GB DRAM for the full 671B model in Q4_K_M [doc/zh/DeepseekR1_V3_tutorial_zh.md:71-71]().

Sources: [doc/en/fp8_kernel.md:65-67](), [doc/zh/DeepseekR1_V3_tutorial_zh.md:71-71]()

## Performance Characteristics

### JIT Compilation and Precision

- **First-Run Latency**: JIT compilation of FP8 GPU kernels causes a longer initial execution; subsequent runs are optimized [doc/en/fp8_kernel.md:69-70]().
- **AMX Acceleration**: For CPU experts, Intel AMX instructions significantly boost prefill performance in V0.3 [doc/zh/DeepseekR1_V3_tutorial_zh.md:111-112]().

### Throughput Comparison

| Model | Config | Prefill (tps) | Decode (tps) |
|-------|--------|---------------|--------------|
| MiniMax-M2.1 | 2x RTX 5090 + EPYC | 1847 (8K tokens) | 35.5 |
| DeepSeek-V3 | V0.3 Preview (AMX) | 286.55 | 13.69 |

Sources: [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:169](), [doc/zh/DeepseekR1_V3_tutorial_zh.md:79-104]()

## Troubleshooting

- **CUDA OOM**: Layerwise prefill for native precision models requires extra VRAM (e.g., ~3.6GB for MiniMax-M2.1). If OOM occurs, reduce `--kt-num-gpu-experts` or `--chunked-prefill-size` [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:187-194]().
- **R1 "Thinking" Missing**: Use `--force_think` to ensure reasoning tags are output when using the `balance_serve` backend [doc/en/balance-serve.md:124-137]().
- **Path Specification**: Merged weights are stored as `.safetensors`, but the directory path must be passed to the `--gguf_path` argument [doc/en/fp8_kernel.md:75-76]().

Sources: [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:187-194](), [doc/en/balance-serve.md:124-137](), [doc/en/fp8_kernel.md:75-76]()

---

# Page: Qwen Models (Qwen3MoE, Qwen3-Next, Qwen3.5, Qwen3-Coder-Next)

# Qwen Models (Qwen3MoE, Qwen3-Next, Qwen3.5, Qwen3-Coder-Next)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/Kimi-K2.5.md](doc/en/Kimi-K2.5.md)
- [doc/en/MiniMax-M2.5.md](doc/en/MiniMax-M2.5.md)
- [doc/en/Qwen3-Next.md](doc/en/Qwen3-Next.md)
- [doc/en/Qwen3.5.md](doc/en/Qwen3.5.md)
- [doc/en/SFT_Installation_Guide_KimiK2.5.md](doc/en/SFT_Installation_Guide_KimiK2.5.md)
- [doc/en/kt-kernel/Qwen3-Coder-Next-Tutorial.md](doc/en/kt-kernel/Qwen3-Coder-Next-Tutorial.md)
- [doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md](doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md)

</details>



## Purpose and Scope

This page provides technical documentation for deploying the Qwen model family using KTransformers. It covers high-performance inference for **Qwen3MoE** using Intel AMX optimizations, the linear-attention based **Qwen3-Next-80B-A3B**, the massive **Qwen3.5-MoE-400B**, and the code-specialized **Qwen3-Coder-Next**. These models leverage CPU-GPU heterogeneous computing via the `kt-kernel` and `sglang-kt` integration to offload MoE experts to system RAM while maintaining high prefill speeds through native precision (BF16/FP8) or AMX-optimized kernels.

---

## Qwen3MoE Models

### Overview

Qwen3MoE models are optimized for different hardware tiers, utilizing AMX instruction sets for significant prefill acceleration on compatible Intel CPUs.

| Model Configuration | Parameters | Activated Parameters | Target Hardware |
|---------------------|------------|---------------------|-----------------|
| Qwen3MoE-235B-A22 | 235B total | 22B per token | Local workstation (Xeon 4+ & RTX 4090) |
| Qwen3MoE-30B-A3B | 30B total | 3B per token | Consumer PC (Core i9-14900KF & RTX 4090) |

**Sources:** [doc/en/AMX.md:1-19]()

### Architecture and Operator Mapping

```mermaid
graph TB
    subgraph "Qwen3MoE Layer Structure"
        Input["Input Tokens"]
        Attn["Self-Attention (GPU)"]
        MoE["MoE Layer"]
        Output["Output"]
        
        subgraph "MoE Implementation"
            Router["Router (TopK Selection)"]
            Experts["Expert Modules (CPU/GPU)"]
        end
    end
    
    subgraph "Code Entity Mapping"
        KQwen3Attn["ktransformers.operators.attention<br/>(GPU Linear/FlashAttn)"]
        KQwen3Experts["ktransformers.operators.experts.KTransformersExperts<br/>Backend: AMXInt8/AMXBF16/llamafile"]
    end
    
    Input --> Attn
    Attn --> MoE
    MoE --> Router
    Router --> Experts
    Experts --> Output
    
    Attn -.inject.-> KQwen3Attn
    MoE -.inject.-> KQwen3Experts
```

**Sources:** [doc/en/AMX.md:20-28](), [doc/en/deepseek-v2-injection.md:76-161]()

### AMX Kernel Implementation

The AMX backend provides a specialized memory layout and compute kernel for Intel Sapphire Rapids and newer CPUs.

*   **Tiling-Aware Layout:** Expert weights are rearranged into 16×64 tile sub-matrices during load time to match AMX register dimensions.
*   **Symmetric Quantization:** Supports INT8 per-column group quantization.
*   **Dynamic Scheduling:** Uses fine-grained task splitting and work stealing to balance expert computation across CPU threads.

**Performance:** Reaches 347 tokens/s prefill on Xeon 4th Gen, roughly 4× faster than standard PyTorch AMX kernels.

**Sources:** [doc/en/AMX.md:12-19](), [doc/en/AMX.md:75-127]()

---

## Qwen3-Next-80B-A3B

### Overview
Qwen3-Next-80B-A3B-Thinking and Instruct models utilize linear attention mechanisms. KTransformers supports these models via the `balance_serve` backend.

### Deployment Requirements
*   **Memory:** Approximately 320 GB System RAM.
*   **VRAM:** Approximately 6 GB GPU memory.
*   **Optimization:** CUDA Graph is currently disabled for this architecture due to linear attention constraints [doc/en/Qwen3-Next.md:69-71]().

### Launch Command
```bash
python ktransformers/server/main.py \
  --port 10021 \
  --model_path path-to-Qwen3-Next \
  --gguf_path path-to-Qwen3-Next \
  --model_name Qwen3NextForCausalLM \
  --optimize_config_path ktransformers/optimize/optimize_rules/Qwen3Next-serve.yaml \
  --max_new_tokens 1024 \
  --cache_lens 32768 \
  --chunk_size 256 \
  --backend_type balance_serve
```

**Sources:** [doc/en/Qwen3-Next.md:1-71]()

---

## Qwen3.5-MoE-400B

### Deployment via SGLang + KT-Kernel
Qwen3.5 (400B) is deployed using the `sglang-kt` integration for efficient heterogeneous inference.

### Hardware Requirements
*   **GPU:** 4x NVIDIA RTX 4090 (96GB total VRAM).
*   **CPU:** x86 with AVX512F support (e.g., Intel Sapphire Rapids).
*   **RAM:** At least 800GB system memory.
*   **Storage:** ~800GB for model weights (BF16).

### Serving Configuration
The model is served in BF16 precision, offloading experts to CPU while keeping minimal experts on GPU to manage VRAM pressure.

```bash
python -m sglang.launch_server \
  --model /path/to/qwen3.5 \
  --kt-weight-path /path/to/qwen3.5 \
  --kt-cpuinfer 60 \
  --kt-threadpool-count 2 \
  --kt-num-gpu-experts 1 \
  --kt-method BF16 \
  --mem-fraction-static 0.98 \
  --tensor-parallel-size 4 \
  --disable-shared-experts-fusion
```

**Sources:** [doc/en/Qwen3.5.md:18-100]()

---

## Qwen3-Coder-Next (80B-A3B)

### Overview
A code-generation Mixture-of-Experts model. It supports both **FP8** and **BF16** native precision via `kt-kernel` [doc/en/kt-kernel/Qwen3-Coder-Next-Tutorial.md:3-4]().

### Key Features
*   **Dynamic Expert Update:** Enabled via `--kt-enable-dynamic-expert-update` to swap experts between CPU and GPU based on routing statistics [doc/en/kt-kernel/Qwen3-Coder-Next-Tutorial.md:106-131]().
*   **Tool Calling:** Supports `qwen3_coder` tool call parser [doc/en/kt-kernel/Qwen3-Coder-Next-Tutorial.md:105-130]().

### Deployment Comparison

| Parameter | FP8 Mode | BF16 Mode |
|-----------|----------|-----------|
| `--kt-method` | `FP8` | `BF16` |
| `--kt-num-gpu-experts` | 100 | 60 |
| Weight Memory | ~80.4 GB | ~160 GB |
| GEMM Backend | `cutlass` | Default |

**Sources:** [doc/en/kt-kernel/Qwen3-Coder-Next-Tutorial.md:82-132]()

### Implementation Flow

```mermaid
graph TD
    subgraph "SGLang Launch (sglang.launch_server)"
        Init["Initialize SGLang Runtime"]
        Load["Load Model Config"]
        Inject["Inject KT-Kernel Operators"]
    end
    
    subgraph "KT-Kernel MoE Execution"
        Router["Router (GPU)"]
        Decision{"Expert Location?"}
        GPU_Exec["GPU Expert (FlashInfer/Cutlass)"]
        CPU_Exec["CPU Expert (AMX/AVX512)"]
        Update["Dynamic Expert Update Statistics"]
    end

    Init --> Load
    Load --> Inject
    Inject --> Router
    Router --> Decision
    Decision -->|On GPU| GPU_Exec
    Decision -->|On CPU| CPU_Exec
    GPU_Exec --> Update
    CPU_Exec --> Update
```

**Sources:** [doc/en/kt-kernel/Qwen3-Coder-Next-Tutorial.md:1-151]()

---

## Installation and Setup

To support these models, ensure you are using the `kvcache-ai` fork of SGLang and the latest `kt-kernel`.

1.  **Install SGLang-KT:**
    ```bash
    pip install sglang-kt
    ```
2.  **Install KT-Kernel:**
    ```bash
    git clone https://github.com/kvcache-ai/ktransformers.git
    cd kt-kernel && ./install.sh
    ```
3.  **Verify CLI:**
    ```bash
    kt version
    ```

**Sources:** [doc/en/Kimi-K2.5.md:25-43](), [doc/en/kt-kernel/Qwen3-Coder-Next-Tutorial.md:45-53]()

---

## Troubleshooting

### OOM (Out of Memory)
Layerwise prefill requires additional VRAM. If OOM occurs:
*   Reduce `--kt-num-gpu-experts` [doc/en/kt-kernel/Qwen3-Coder-Next-Tutorial.md:143]().
*   Decrease `--chunked-prefill-size` [doc/en/kt-kernel/Qwen3-Coder-Next-Tutorial.md:147]().
*   Adjust `--mem-fraction-static` to leave more room for KV cache [doc/en/kt-kernel/Qwen3-Coder-Next-Tutorial.md:95]().

### Performance Tuning
*   **`--kt-cpuinfer`**: Recommended to be set to the number of physical cores or high-performance threads (e.g., 60 or 96) [doc/en/Qwen3.5.md:84](), [doc/en/kt-kernel/Qwen3-Coder-Next-Tutorial.md:88]().
*   **`--kt-threadpool-count`**: Should match the number of NUMA nodes on the system (typically 2 for dual-socket Xeon/EPYC) [doc/en/kt-kernel/Qwen3-Coder-Next-Tutorial.md:142]().

**Sources:** [doc/en/kt-kernel/Qwen3-Coder-Next-Tutorial.md:136-150](), [doc/en/Qwen3.5.md:79-100]()

---

# Page: GLM Models (GLM-4-MoE, GLM-5, GLM-5.1)

# GLM Models (GLM-4-MoE, GLM-5, GLM-5.1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-sglang-kt.yml](.github/workflows/release-sglang-kt.yml)
- [.github/workflows/sync-sglang-submodule.yml](.github/workflows/sync-sglang-submodule.yml)
- [.gitmodules](.gitmodules)
- [doc/en/Kimi-K2-Thinking.md](doc/en/Kimi-K2-Thinking.md)
- [doc/en/SmallThinker_and_Glm4moe.md](doc/en/SmallThinker_and_Glm4moe.md)
- [doc/en/kt-kernel/GLM-5-Tutorial.md](doc/en/kt-kernel/GLM-5-Tutorial.md)
- [doc/en/kt-kernel/GLM-5.1-Tutorial.md](doc/en/kt-kernel/GLM-5.1-Tutorial.md)

</details>



This guide covers the deployment and optimization of the GLM (General Language Model) family within the KTransformers framework. KTransformers provides specialized support for GLM-4-MoE (including GLM-4.5-Air and SmallThinker) and the latest GLM-5/5.1 series using CPU-GPU heterogeneous inference. Key features include AMX-optimized INT8 kernels for GLM-4.5, native FP8/BF16 support for GLM-5, and advanced "Thinking Mode" configurations for GLM-5.1.

## Supported Models and Precision

KTransformers supports multiple variants of the GLM family with optimized backends for different hardware capabilities.

| Model | Parameters | Supported Precisions | Key Features |
| :--- | :--- | :--- | :--- |
| **SmallThinker-21B** | 21B (MoE) | BF16 | High-speed reasoning on consumer GPUs [doc/en/SmallThinker_and_Glm4moe.md:8-8]() |
| **GLM-4.5-Air** | 110B (MoE) | BF16, AMX INT8 | 128 experts, AMX acceleration [doc/en/SmallThinker_and_Glm4moe.md:9-10]() |
| **GLM-5** | Large MoE | BF16, FP8 | Dynamic expert update, uniform placement [doc/en/kt-kernel/GLM-5-Tutorial.md:3-3]() |
| **GLM-5.1** | Large MoE | BF16, FP8 | Thinking Mode, MTP (Multi-Token Prediction) [doc/en/kt-kernel/GLM-5.1-Tutorial.md:5-5]() |

**Sources:** [doc/en/SmallThinker_and_Glm4moe.md:8-10](), [doc/en/kt-kernel/GLM-5-Tutorial.md:3-3](), [doc/en/kt-kernel/GLM-5.1-Tutorial.md:5-5]()

## System Architecture and Data Flow

The integration utilizes the `sglang-kt` fork to manage the serving layer while offloading Mixture-of-Experts (MoE) computations to the `kt-kernel` CPU backend. GLM-5.1 specifically requires `transformers==5.3.0` for compatibility [doc/en/kt-kernel/GLM-5.1-Tutorial.md:45-49]().

### Inference Data Flow (SGLang + KT-Kernel)

The following diagram illustrates how a request flows from the SGLang frontend through the KTransformers injection layer to the CPU/GPU backends.

**Title: GLM Inference Request Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Request"]
        API["OpenAI-Compatible API"]
    end

    subgraph "Code Entity Space (SGLang-KT)"
        SGL_Server["sglang.launch_server"]
        SGL_Runtime["SGLang Runtime"]
        KT_Inject["KT-Kernel Injection Layer"]
    end

    subgraph "Hardware Execution Space"
        GPU_Attn["FlashInfer/Triton Attention (GPU)"]
        CPU_MoE["AMX/AVX512 MoE Kernel (CPU)"]
        GPU_MoE["Cutlass/DeepGEMM MoE (GPU)"]
    end

    User --> API
    API --> SGL_Server
    SGL_Server --> SGL_Runtime
    SGL_Runtime --> KT_Inject
    
    KT_Inject -- "Attention/Shared Experts" --> GPU_Attn
    KT_Inject -- "--kt-num-gpu-experts" --> GPU_MoE
    KT_Inject -- "Offloaded Experts" --> CPU_MoE
```
**Sources:** [doc/en/kt-kernel/GLM-5-Tutorial.md:77-104](), [doc/en/kt-kernel/GLM-5.1-Tutorial.md:82-109](), [doc/en/SmallThinker_and_Glm4moe.md:60-85]()

## Deployment Guide: GLM-4-MoE & SmallThinker

GLM-4.5-Air and SmallThinker-21B are deployed using the `balance_serve` backend for local serving.

### 1. Resource Requirements
*   **SmallThinker-21B (BF16):** ~42GB DRAM, 14GB VRAM [doc/en/SmallThinker_and_Glm4moe.md:26-26]().
*   **GLM-4.5-Air (BF16):** ~220GB DRAM, 14GB VRAM [doc/en/SmallThinker_and_Glm4moe.md:27-27]().
*   **GLM-4.5-Air (AMX INT8):** ~220GB DRAM, 14GB VRAM. Provides ~16 TPS decode [doc/en/SmallThinker_and_Glm4moe.md:28-28]().

### 2. Launching the Server
For GLM-4.5-Air, use the following command structure:
```bash
python ktransformers/server/main.py \
  --port 10110 \
  --model_name Glm4MoeForCausalLM \
  --model_path /path/to/GLM-4-MoE-110B-bf16 \
  --optimize_config_path ktransformers/optimize/optimize_rules/Glm4Moe-serve.yaml \
  --backend_type balance_serve
```
**Sources:** [doc/en/SmallThinker_and_Glm4moe.md:75-85]()

## Deployment Guide: GLM-5 & GLM-5.1

GLM-5/5.1 deployment leverages `sglang-kt` for high-throughput serving with support for FP8 precision and Multi-Token Prediction (MTP) weights [doc/en/kt-kernel/GLM-5.1-Tutorial.md:5-5]().

### Precision Modes
*   **FP8 Precision:** Recommended for reduced memory footprint. Requires `export SGLANG_ENABLE_JIT_DEEPGEMM=0` and `--fp8-gemm-backend cutlass` [doc/en/kt-kernel/GLM-5-Tutorial.md:74-100]().
*   **BF16 Precision:** Recommended for maximum quality. Uses standard torch/flashinfer backends [doc/en/kt-kernel/GLM-5-Tutorial.md:107-135]().

### Launch Command (GLM-5.1 FP8 Example)
```bash
python -m sglang.launch_server \
  --model /path/to/GLM-5.1-FP8 \
  --kt-weight-path /path/to/GLM-5.1-FP8 \
  --kt-method FP8 \
  --kt-cpuinfer 96 \
  --kt-num-gpu-experts 30 \
  --kt-expert-placement-strategy uniform \
  --kt-enable-dynamic-expert-update \
  --attention-backend flashinfer \
  --fp8-gemm-backend cutlass \
  --reasoning-parser glm45
```
**Sources:** [doc/en/kt-kernel/GLM-5.1-Tutorial.md:82-109]()

## Thinking Mode (GLM-5.1)

GLM-5.1 introduces a native "Thinking Mode" which is enabled by default in KTransformers. It supports two primary reasoning behaviors configured via `chat_template_kwargs` in the API request [doc/en/kt-kernel/GLM-5.1-Tutorial.md:181-187]().

1.  **Interleaved Thinking:** Standard reasoning interleaved with output.
2.  **Interleaved + Preserved Thinking:** Recommended for code agents and complex multi-turn workflows [doc/en/kt-kernel/GLM-5.1-Tutorial.md:186-187]().

### Configuration via API
To enable preserved thinking:
```json
"chat_template_kwargs": {
    "enable_thinking": true,
    "clear_thinking": false
}
```
To disable thinking mode, set `enable_thinking` to `false` [doc/en/kt-kernel/GLM-5.1-Tutorial.md:199-203]().

**Sources:** [doc/en/kt-kernel/GLM-5.1-Tutorial.md:181-203]()

## Technical Implementation Details

### Weight Loading and Mapping
The GLM models use a specific expert mapping strategy. In GLM-5/5.1, the `--kt-expert-placement-strategy uniform` ensures experts are distributed evenly across available hardware to prevent NUMA bottlenecks [doc/en/kt-kernel/GLM-5-Tutorial.md:88-88](). GLM-5.1 also includes support for MTP (Multi-Token Prediction) weights [doc/en/kt-kernel/GLM-5.1-Tutorial.md:59-59]().

**Title: GLM Expert Distribution Mapping**
```mermaid
classDiagram
    class SGLangRuntime {
        +launch_server()
        +kt_weight_path
    }
    class KTMoEWrapper {
        +kt_method: FP8/BF16/AMXINT4
        +kt_num_gpu_experts
        +expert_placement_strategy
    }
    class CPUExpertBuffer {
        +mmap_weights()
        +amx_quantize()
    }
    class GPUExpertBuffer {
        +load_to_vram()
    }

    SGLangRuntime --> KTMoEWrapper : initializes
    KTMoEWrapper --> CPUExpertBuffer : offloads N experts
    KTMoEWrapper --> GPUExpertBuffer : retains M experts
```
**Sources:** [doc/en/kt-kernel/GLM-5-Tutorial.md:81-88](), [doc/en/kt-kernel/GLM-5.1-Tutorial.md:5-5]()

### Optimization Parameters

| Parameter | Description | Recommended Value |
| :--- | :--- | :--- |
| `--kt-cpuinfer` | Number of CPU threads for MoE computation | Physical Cores - 8 [doc/en/Kimi-K2-Thinking.md:38-38]() |
| `--kt-gpu-prefill-token-threshold` | Threshold to switch between CPU/GPU for prefill | 1024 (GLM-5) [doc/en/kt-kernel/GLM-5-Tutorial.md:86-86]() |
| `--kt-enable-dynamic-expert-update` | Enables hot-swapping experts based on activation | True [doc/en/kt-kernel/GLM-5-Tutorial.md:87-87]() |
| `--chunked-prefill-size` | Max tokens processed in one prefill chunk | 16384 (GLM-5) [doc/en/kt-kernel/GLM-5-Tutorial.md:96-96]() |

**Sources:** [doc/en/kt-kernel/GLM-5-Tutorial.md:86-96](), [doc/en/Kimi-K2-Thinking.md:38-38]()

---

# Page: MiniMax Models (M2, M2.1, M2.5)

# MiniMax Models (M2, M2.1, M2.5)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/assets/MiniMax-M2_comparison.png](doc/assets/MiniMax-M2_comparison.png)
- [doc/assets/MiniMax-M2_speed.png](doc/assets/MiniMax-M2_speed.png)
- [doc/en/Kimi-K2.5.md](doc/en/Kimi-K2.5.md)
- [doc/en/MiniMax-M2.5.md](doc/en/MiniMax-M2.5.md)
- [doc/en/Qwen3.5.md](doc/en/Qwen3.5.md)
- [doc/en/SFT_Installation_Guide_KimiK2.5.md](doc/en/SFT_Installation_Guide_KimiK2.5.md)
- [doc/en/kt-kernel/Kimi-K2-Thinking-Native.md](doc/en/kt-kernel/Kimi-K2-Thinking-Native.md)
- [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md](doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md)
- [doc/en/kt-kernel/amd_blis.md](doc/en/kt-kernel/amd_blis.md)
- [doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md](doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md)

</details>



This page provides technical documentation for deploying and optimizing MiniMax family models (M2, M2.1, and M2.5) using the KTransformers framework. These models leverage native FP8 precision and CPU-GPU heterogeneous inference to achieve high performance on consumer and enterprise hardware.

## Overview of MiniMax Support

KTransformers supports the MiniMax model family by integrating `kt-kernel` with a specialized fork of SGLang (`sglang-kt`). This integration allows for:
*   **Native FP8 Inference**: Utilizing the unquantized FP8 weights provided by MiniMax for high accuracy and reduced VRAM footprint [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:1-3]().
*   **Heterogeneous MoE Offloading**: Offloading Mixture-of-Experts (MoE) layers to the CPU while keeping active components on the GPU [doc/en/MiniMax-M2.5.md:1-3]().
*   **Layerwise Prefill**: A strategy to handle large prompt lengths by processing layers sequentially to manage VRAM usage [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:189-192]().

### Hardware Requirements

| Component | Minimum (M2.1) | Minimum (M2.5) |
| :--- | :--- | :--- |
| **GPU** | 1x RTX 5090 (32GB) | 2x RTX 4090 (48GB) |
| **CPU** | AVX512 Support | AVX512BF16 Support |
| **RAM** | 256GB | 200GB |
| **Storage** | >220GB | ~200GB |

Sources: [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:26-32](), [doc/en/MiniMax-M2.5.md:13-19]()

---

## MiniMax-M2.1 Deployment

The MiniMax-M2.1 model is optimized for native FP8 precision. The recommended deployment path uses the `kt` command-line interface for automated configuration.

### Launching with KT CLI
The `kt run` command automatically detects hardware (CPU cores, NUMA nodes, GPU VRAM) to apply optimal parameters [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:85-91]().

```bash
# Basic launch
kt run m2.1

# Advanced: Customizing Tensor Parallel and NUMA
kt run m2.1 --tensor-parallel-size 2 --cpu-threads 64 --numa-nodes 2
```

### Key Parameters for M2.1
When manually configuring via `sglang.launch_server`, the following parameters are critical:

| Parameter | Function |
| :--- | :--- |
| `--kt-method FP8` | Enables native FP8 inference mode [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:119](). |
| `--kt-cpuinfer` | Sets CPU inference threads; should match physical cores [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:120](). |
| `--kt-threadpool-count` | Typically set to the number of NUMA node count [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:121](). |
| `--kt-gpu-prefill-token-threshold` | Threshold for switching to layerwise prefill strategy [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:125](). |

Sources: [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:83-125]()

---

## MiniMax-M2.5 Deployment

MiniMax-M2.5 is deployed using a similar heterogeneous strategy, often requiring multiple GPUs for the 48GB VRAM footprint.

### System Data Flow: Request to Heterogeneous Execution

The following diagram illustrates how a request flows through the `sglang-kt` server and is dispatched to either the GPU or the `kt-kernel` CPU backend.

**Title: MiniMax Heterogeneous Execution Flow**
```mermaid
graph TD
    User["User Request (OpenAI API)"] --> SGL["sglang.launch_server"]
    SGL --> Scheduler["SGLang Scheduler"]
    Scheduler --> Prefill["Prefill Engine"]
    Scheduler --> Decode["Decode Engine"]
    
    subgraph "Heterogeneous Dispatch"
        Prefill -->|Token Count > Threshold| LW_Prefill["Layerwise Prefill (GPU)"]
        Prefill -->|Token Count <= Threshold| KT_MoE["kt-kernel: MOE_INT8/FP8"]
        Decode -->|Active Experts| GPU_Exp["GPU Experts"]
        Decode -->|Offloaded Experts| CPU_Exp["kt-kernel: CPU Experts"]
    end

    KT_MoE --> AMX["Intel AMX / AVX512 Kernels"]
    CPU_Exp --> AMX
```
Sources: [doc/en/MiniMax-M2.5.md:71-94](), [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:115-125](), [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:189-195]()

### Launching M2.5
```bash
python -m sglang.launch_server \
  --model /path/to/minimax-m2.5 \
  --kt-weight-path /path/to/minimax-m2.5 \
  --kt-cpuinfer 96 \
  --kt-method FP8 \
  --kt-num-gpu-experts 30 \
  --tensor-parallel-size 4 \
  --attention-backend flashinfer
```
Sources: [doc/en/MiniMax-M2.5.md:73-94]()

---

## Performance Benchmarks

### Comparison with llama.cpp
KTransformers achieves significant performance gains over `llama.cpp` by using native FP8 weights instead of GGUF-quantized weights (like Q8_0) and utilizing optimized heterogeneous kernels.

| Metric | Hardware | Result (vs llama.cpp) |
| :--- | :--- | :--- |
| **Prefill Speed** | 2x RTX 5090 + EPYC 9355 | >4.5x faster [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:183]() |
| **Decode Speed** | 2x RTX 5090 + EPYC 9355 | 30% faster [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:183]() |

### Throughput (Tokens/s) - MiniMax-M2.1
Measured with single concurrency (Prefill / Decode):

| GPU Config | 2048 Tokens | 8192 Tokens | 32768 Tokens |
| :--- | :--- | :--- | :--- |
| 1 x RTX 4090 | 129 / 21.8 | 669 / 20.9 | 1385 / 18.5 |
| 2 x RTX 5090 | 414 / 35.9 | 1847 / 35.5 | 4007 / 33.1 |

Sources: [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:160-184]()

---

## Technical Implementation: Memory and Weights

### Weight Hierarchy and Loading
KTransformers manages model weights by mapping the same weight directory to both the GPU and CPU backends. For MiniMax, unquantized FP8 weights are preferred [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:177]().

**Title: MiniMax Weight and Memory Mapping**
```mermaid
classDiagram
    class WeightLoader {
        +path: String
        +format: FP8
        +load_to_device(device)
    }
    class GPU_Memory {
        +KV_Cache: FlashInfer
        +Active_Experts: Tensor
        +Layerwise_Buffer: Extra_VRAM
    }
    class CPU_Memory {
        +Offloaded_Experts: FP8_Tensors
        +Thread_Pool: KT_ThreadPool
    }
    
    WeightLoader --> GPU_Memory : "kt-num-gpu-experts"
    WeightLoader --> CPU_Memory : "Remaining Experts"
    GPU_Memory --|> SGLang : "Inference"
    CPU_Memory --|> kt_kernel : "Inference"
```
Sources: [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:115-125](), [doc/en/MiniMax-M2.5.md:73-85]()

### Troubleshooting Out-of-Memory (OOM)
Layerwise prefill requires additional VRAM (approx. 3.6GB for M2.1 and incremental costs based on prompt length) [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:189](). To mitigate OOM:
1.  **Reduce `--kt-num-gpu-experts`**: Decreases the number of experts stored in VRAM [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:193]().
2.  **Decrease `--chunked-prefill-size`**: Lowers the memory allocated for prefill batches [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:194]().
3.  **Adjust `--max-total-tokens`**: Limits the KV cache size [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:124]().

Sources: [doc/en/kt-kernel/MiniMax-M2.1-Tutorial.md:187-195](), [doc/en/kt-kernel/Kimi-K2-Thinking-Native.md:115-123]()

---

# Page: LLaMA 4 (Experimental)

# LLaMA 4 (Experimental)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/balance-serve.md](doc/en/balance-serve.md)
- [doc/en/fp8_kernel.md](doc/en/fp8_kernel.md)
- [doc/en/install.md](doc/en/install.md)
- [doc/en/llama4.md](doc/en/llama4.md)
- [doc/zh/DeepseekR1_V3_tutorial_zh.md](doc/zh/DeepseekR1_V3_tutorial_zh.md)

</details>



KTransformers provides experimental support for Meta LLaMA 4 models, specifically the Scout and Maverick architectures. This support leverages the `balance_serve` backend introduced in v0.2.4 to handle multi-concurrency and heterogeneous expert placement for these large-scale Mixture-of-Experts (MoE) models [doc/en/llama4.md:1-5]().

## Overview and Scope

LLaMA 4 support is currently handled in a dedicated development branch (`support-llama4`) to manage dependencies on newer versions of the `transformers` library (>= 4.51.0) and to maintain stability for existing models on the main branch [doc/en/llama4.md:5-9](). The implementation focuses on the `balance_serve` backend, which provides high-performance asynchronous concurrent scheduling in C++, continuous batching, and chunked prefill [doc/en/balance-serve.md:5-7]().

### Supported Models
| Model | Architecture | Experts | RAM Requirement | VRAM Requirement |
| :--- | :--- | :--- | :--- | :--- |
| **LLaMA 4 Scout** | MoE | 16 Experts | ~65 GB | ~10 GB |
| **LLaMA 4 Maverick** | MoE | 128 Experts | ~270 GB | ~12 GB |

*Sources: [doc/en/llama4.md:28-30]()*

## System Architecture

The LLaMA 4 implementation utilizes the three-layer architecture of the `balance_serve` engine to manage high-throughput inference across CPU and GPU resources.

### Code-to-System Mapping
The following diagram illustrates how the natural language concepts of LLaMA 4 inference map to specific code entities within the `balance_serve` backend.

**LLaMA 4 Inference Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "UserRequest"["User Inference Request"]
        "ExpertRouting"["Expert Routing (MoE)"]
        "KVManagement"["KV Cache Management"]
    end

    subgraph "Code Entity Space (balance_serve)"
        "Server"["ktransformers/server/main.py"]
        "Engine"["Inference Engine (C++)"]
        "Scheduler"["Continuous Batching Scheduler (C++)"]
        "MoE_Op"["KExpertsCPU / KExpertsMarlin"]
    end

    "UserRequest" --> "Server"
    "Server" --> "Scheduler"
    "Scheduler" --> "Engine"
    "Engine" --> "MoE_Op"
    "ExpertRouting" --> "MoE_Op"
    "KVManagement" --> "Engine"
```
*Sources: [doc/en/balance-serve.md:20-25](), [doc/en/llama4.md:91-101]()*

## Implementation Details

### Custom Configuration
LLaMA 4 models require specific `config.json` modifications to be compatible with the KTransformers injection system. Users must replace the standard `config.json` in their `--model_path` with specialized versions provided in the `support-llama4` branch:
*   **Scout**: `doc/en/scout_config.json` [doc/en/llama4.md:78-78]()
*   **Maverick**: `doc/en/maverick_config.json` [doc/en/llama4.md:79-79]()

### Injection Rules
The experimental support relies on YAML-based optimization rules to replace standard LLaMA layers with KTransformers' optimized kernels. For LLaMA 4, the primary rule file is `Llama4-serve.yaml` [doc/en/llama4.md:95-95]().

**Data Flow: Model Loading and Injection**
```mermaid
graph LR
    "ModelPath"["--model_path (Local Config)"]
    "GGUFPath"["--gguf_path (Quantized Weights)"]
    "RulePath"["Llama4-serve.yaml"]

    subgraph "Injection Logic"
        "Main"["ktransformers/server/main.py"]
        "Loader"["Weight Loader"]
        "Injector"["Operator Injection System"]
    end

    "ModelPath" --> "Main"
    "RulePath" --> "Injector"
    "GGUFPath" --> "Loader"
    "Injector" -->|Replace Layers| "Main"
    "Loader" -->|Populate Weights| "Main"
```
*Sources: [doc/en/llama4.md:85-101]()*

## Execution and Deployment

To deploy LLaMA 4, the `balance_serve` backend must be explicitly selected. This backend supports `max_batch_size` for concurrent processing and `cache_lens` for global KV cache management [doc/en/balance-serve.md:127-134]().

### Deployment Commands
The following parameters are essential for LLaMA 4 experimental inference:

| Parameter | Description | Recommended Value |
| :--- | :--- | :--- |
| `--backend_type` | Selection of the multi-concurrency engine | `balance_serve` |
| `--optimize_config_path` | Path to LLaMA 4 specific injection rules | `ktransformers/optimize/optimize_rules/Llama4-serve.yaml` |
| `--cache_lens` | Total KV cache tokens allocated (shared across requests) | `32768` |
| `--chunk_size` | Max tokens processed in a single engine run | `256` |
| `--max_batch_size` | Maximum concurrent requests in one engine run | `4` |

*Sources: [doc/en/llama4.md:91-101](), [doc/en/balance-serve.md:127-134]()*

### Limitations
*   **Backend Restriction**: Only the `balance_serve` backend is supported for LLaMA 4; the legacy `ktransformers` single-concurrency engine is not compatible [doc/en/llama4.md:124-124]().
*   **Dependency**: Requires `transformers==4.51.0` or newer, which may conflict with environments tuned for older models [doc/en/llama4.md:125-125]().
*   **Modality**: Only text-based MoE models are supported; multimodal LLaMA 4 variants are currently excluded [doc/en/llama4.md:126-126]().

*Sources: [doc/en/llama4.md:1-127](), [doc/en/balance-serve.md:1-137]()*

---

# Page: Configuration and Customization

# Configuration and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/assets/DeepSeek-on-KTransformers.png](doc/assets/DeepSeek-on-KTransformers.png)
- [doc/en/Docker.md](doc/en/Docker.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md](doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md](doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md)
- [doc/en/SFT/injection_tutorial.md](doc/en/SFT/injection_tutorial.md)
- [doc/en/deepseek-v2-injection.md](doc/en/deepseek-v2-injection.md)
- [doc/en/kt-kernel/kt-kernel_intro.md](doc/en/kt-kernel/kt-kernel_intro.md)
- [doc/en/multi-gpu-tutorial.md](doc/en/multi-gpu-tutorial.md)

</details>



This document provides a comprehensive reference for configuring KTransformers through YAML injection rules and server parameters. It covers the syntax and semantics of optimization rules, server configuration options for different deployment modes, and the underlying operator injection system that enables modular customization of model behavior.

For deployment-specific guides, see [Inference Serving](#6). For hardware-specific optimizations, see [Hardware Acceleration](#7). For model-specific configurations, see [Model Deployment Guides](#9).

## Purpose and Scope

This page documents:
- **YAML Optimization Rules**: Syntax for specifying module replacement, device placement, and operator selection.
- **Server Configuration**: Parameters for `balance_serve`, `local_chat`, and SGLang integration.
- **Injection Mechanism**: How rules are matched, applied, and extended with custom operators.

---

## YAML Optimization Rules

YAML injection rules form the core configuration mechanism in KTransformers. Each rule specifies which modules in the model should be replaced with optimized operators, where they should execute (CPU/GPU), and which backend implementation to use.

### Rule Structure

Every YAML rule consists of two primary sections: `match` and `replace`.

```mermaid
graph TB
    subgraph "YAML Rule Structure"
        RULE["YAML Rule"]
        MATCH["match section<br/>Criteria to identify modules"]
        REPLACE["replace section<br/>Replacement specification"]
        
        RULE --> MATCH
        RULE --> REPLACE
    end
    
    subgraph "Match Criteria"
        NAME["name: regex pattern"]
        CLASS["class: torch.nn.Module"]
        BOTH["Both name AND class<br/>(conjunction)"]
        
        MATCH --> NAME
        MATCH --> CLASS
        MATCH --> BOTH
    end
    
    subgraph "Replace Specification"
        NEWCLASS["class: KTransformers operator"]
        KWARGS["kwargs: initialization params"]
        DEVICE["device: initial device"]
        RECURSIVE["recursive: bool"]
        
        REPLACE --> NEWCLASS
        REPLACE --> KWARGS
        REPLACE --> DEVICE
        REPLACE --> RECURSIVE
    end
    
    subgraph "Runtime Behavior"
        PREFILL["prefill_device: device for prefill"]
        GENERATE["generate_device: device for generate"]
        OUT["out_device: output device"]
        OP["prefill_op/generate_op: backend"]
        
        KWARGS --> PREFILL
        KWARGS --> GENERATE
        KWARGS --> OUT
        KWARGS --> OP
    end
```

**Sources:** [doc/en/deepseek-v2-injection.md:66-161](), [doc/en/SFT/injection_tutorial.md:18-37]()

### Match Criteria

The `match` section identifies which modules to replace using one or both of the following:

| Criterion | Type | Description | Example |
|-----------|------|-------------|---------|
| `name` | Regex string | Module name pattern in the model hierarchy | `"^model\\.layers\\..*\\.self_attn$"` |
| `class` | Python class path | Exact class type match | `torch.nn.Linear` |

When both `name` and `class` are specified, modules must satisfy **both** conditions (logical AND). [doc/en/deepseek-v2-injection.md:87-149](), [doc/en/SFT/injection_tutorial.md:32-32]()

### Replace Specification

The `replace` section defines the new operator and its configuration:

| Field | Required | Description |
|-------|----------|-------------|
| `class` | Yes | Fully-qualified class name of replacement operator |
| `device` | No | Initial device for module (e.g., `"cpu"`, `"cuda:0"`) |
| `kwargs` | No | Dictionary of initialization parameters |
| `recursive` | No | Whether to recursively inject submodules (default: `true`) |

**Sources:** [doc/en/deepseek-v2-injection.md:87-161](), [doc/en/SFT/injection_tutorial.md:33-37]()

### Device Placement Keywords

Many operators support different execution strategies for prefill and generation phases [doc/en/deepseek-v2-injection.md:99-121]():

```yaml
kwargs:
  prefill_device: "cuda"      # Device during prefill phase
  prefill_op: "KExpertsTorch" # Operator backend for prefill
  generate_device: "cpu"      # Device during generation phase
  generate_op: "KExpertsCPU"  # Operator backend for generation
  out_device: "cuda"          # Device for output tensor
```

**Common operator backends:**
- **CPU backends**: `KExpertsCPU`, `KLinearCPUInfer` (uses llamafile or AMX) [doc/en/deepseek-v2-injection.md:39-40](), [doc/en/SFT/injection_tutorial.md:67-71]()
- **GPU backends**: `KExpertsMarlin`, `KLinearMarlin`, `KLinearFP8` (uses Marlin or Triton FP8 kernels) [doc/en/deepseek-v2-injection.md:39-40](), [doc/en/SFT/injection_tutorial.md:65-70]()
- **Torch fallback**: `KExpertsTorch`, `KLinearTorch` (standard PyTorch) [doc/en/SFT/injection_tutorial.md:66-69]()

### Rule Priority and Ordering

Rules are evaluated in **sequential order** from top to bottom. The **first matching rule** is applied to each module. Subsequent rules that match the same module are ignored [doc/en/multi-gpu-tutorial.md:116-116]().

```yaml
# This rule matches layers 4-8 and will be applied first
- match:
    name: "^model\\.layers\\.([4-8])\\.mlp\\.experts$"
  replace:
    class: ktransformers.operators.experts.KTransformersExperts
    kwargs:
      generate_device: "cuda:0"
      generate_op: "KExpertsMarlin"

# This rule matches layers 0-29 but won't apply to 4-8 (already matched above)
- match:
    name: "^model\\.layers\\.(0|[1-9]|[12][0-9])\\.mlp\\.experts$"
  replace:
    class: ktransformers.operators.experts.KTransformersExperts
    kwargs:
      generate_device: "cpu"
      generate_op: "KExpertsCPU"
```

**Sources:** [doc/en/multi-gpu-tutorial.md:88-117]()

### Recursive Injection Control

The `recursive` flag controls whether injection continues into submodules. Setting `recursive: False` is essential when replacing modules like `nn.ModuleList` (e.g., MoE experts) with custom wrappers like `KTransformersExperts`, as the wrapper handles all submodules internally [doc/en/deepseek-v2-injection.md:106-121](), [doc/en/SFT/injection_tutorial.md:103-113]().

---

## Server Configuration

KTransformers supports multiple deployment backends, each with specific configuration parameters.

### Configuration File Structure

```mermaid
graph LR
    subgraph "Configuration Sources"
        CLI["Command-line Arguments"]
        YAML["YAML Config File<br/>optimize_config_path"]
        ENV["Environment Variables<br/>USE_KT, KT_KERNEL_CPU_VARIANT"]
    end
    
    subgraph "Server Backends"
        LOCAL["local_chat<br/>Single request"]
        BALANCE["balance_serve<br/>Multi-concurrency"]
        SGLANG["SGLang<br/>Production serving"]
    end
    
    subgraph "Core Parameters"
        MODEL["model_path<br/>gguf_path"]
        COMPUTE["cpu_infer<br/>max_new_tokens"]
        BATCH["chunk_size<br/>max_batch_size"]
        CACHE["cache_lens<br/>KV cache allocation"]
    end
    
    CLI --> LOCAL
    CLI --> BALANCE
    CLI --> SGLANG
    
    YAML --> LOCAL
    YAML --> BALANCE
    YAML --> SGLANG
    
    ENV --> LOCAL
    ENV --> BALANCE
    
    LOCAL --> MODEL
    LOCAL --> COMPUTE
    
    BALANCE --> MODEL
    BALANCE --> COMPUTE
    BALANCE --> BATCH
    BALANCE --> CACHE
    
    SGLANG --> MODEL
    SGLANG --> COMPUTE
    SGLANG --> BATCH
```

**Sources:** [doc/en/kt-kernel/kt-kernel_intro.md:140-148](), [doc/en/balance-serve.md:114-134]()

### Common Parameters

These parameters apply across all deployment modes [doc/en/balance-serve.md:114-125]():

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `--model_path` | Path | Local directory containing model config files | `/mnt/models/DeepSeek-V3` |
| `--gguf_path` | Path | Directory containing GGUF quantized weights | `/mnt/models/DeepSeek-V3-GGUF/` |
| `--optimize_config_path` | Path | YAML file with injection rules | `ktransformers/optimize/optimize_rules/DeepSeek-V3-Chat-serve.yaml` |
| `--cpu_infer` | Integer | Number of CPU threads for inference | `62` |
| `--max_new_tokens` | Integer | Maximum output token length | `1024` |

**Sources:** [doc/en/balance-serve.md:114-125](), [doc/en/Docker.md:28-28]()

### balance_serve Backend

The `balance_serve` backend provides multi-concurrency support through asynchronous concurrent scheduling in C++, including continuous batching and chunked prefill.

**Specific parameters [doc/en/balance-serve.md:129-134]():**
- `--backend_type`: Set to `balance_serve`.
- `--max_batch_size`: Maximum number of requests processed in a single run by the engine.
- `--chunk_size`: Maximum number of tokens processed in a single run.
- `--cache_lens`: Total length of KV cache allocated by the scheduler (shared space).

**Sources:** [doc/en/balance-serve.md:114-134]()

---

## Operator Injection System

The injection system is the core mechanism that transforms standard Transformers models into optimized KTransformers models at load time [doc/en/deepseek-v2-injection.md:66-74]().

### Injection Flow

```mermaid
graph TB
    subgraph "Model Loading"
        INIT["Model Initialization<br/>AutoModelForCausalLM"]
        META["Initialized on<br/>meta device"]
    end
    
    subgraph "Injection Phase"
        LOAD["optimize_and_load_config()"]
        TRAVERSE["Traverse model hierarchy<br/>depth-first search"]
        MATCH["Match each module<br/>against YAML rules"]
        FIRST["First matching rule wins"]
    end
    
    subgraph "Rule Application"
        REPLACE["Replace module class"]
        TRANSFER["Transfer attributes<br/>to new instance"]
        PARENT["Update parent references"]
        RECURSE{"recursive: True?"}
        CHILDREN["Inject submodules"]
    end
    
    INIT --> META
    META --> LOAD
    LOAD --> TRAVERSE
    TRAVERSE --> MATCH
    MATCH --> FIRST
    FIRST --> REPLACE
    REPLACE --> TRANSFER
    TRANSFER --> PARENT
    PARENT --> RECURSE
    RECURSE -->|Yes| CHILDREN
    RECURSE -->|No| CHILDREN
```

**Sources:** [doc/en/deepseek-v2-injection.md:66-74](), [doc/en/SFT/injection_tutorial.md:18-40]()

### Key Operators

- **`KDeepseekV2Attention`**: Optimized MLA operator that absorbs decompression matrices into weights, significantly reducing KV cache size [doc/en/deepseek-v2-injection.md:31-32](), [doc/en/SFT/injection_tutorial.md:72-72]().
- **`KTransformersExperts`**: MoE expert wrapper supporting `KExpertsCPU` (llamafile/AMX) and `KExpertsMarlin` (GPU) backends [doc/en/deepseek-v2-injection.md:39-40](), [doc/en/SFT/injection_tutorial.md:69-71]().
- **`KDeepseekV2Model`**: Top-level model wrapper that manages layer distribution across multiple GPUs via `transfer_map` [doc/en/multi-gpu-tutorial.md:16-26]().
- **`KTransformersLinearLora`**: Specialized operator for fine-tuning that inherits from both `KTransformersLinear` and `LoraLayer` to support LoRA parameters alongside high-performance paths [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-56]().

**Sources:** [doc/en/deepseek-v2-injection.md:31-40](), [doc/en/multi-gpu-tutorial.md:16-26](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-56]()

For more details on specific configuration areas, see:
- [Optimization Rules (YAML)](#10.1)
- [Server Configuration](#10.2)
- [Operator Injection System](#10.3)

---

# Page: Optimization Rules (YAML)

# Optimization Rules (YAML)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/assets/DeepSeek-on-KTransformers.png](doc/assets/DeepSeek-on-KTransformers.png)
- [doc/en/Docker.md](doc/en/Docker.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md](doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md](doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md)
- [doc/en/SFT/injection_tutorial.md](doc/en/SFT/injection_tutorial.md)
- [doc/en/deepseek-v2-injection.md](doc/en/deepseek-v2-injection.md)
- [doc/en/kt-kernel/kt-kernel_intro.md](doc/en/kt-kernel/kt-kernel_intro.md)
- [doc/en/multi-gpu-tutorial.md](doc/en/multi-gpu-tutorial.md)

</details>



This page documents the YAML-based configuration system for injecting optimized operators into models at runtime. YAML rules define how KTransformers replaces standard PyTorch modules (like `torch.nn.Linear` or attention layers) with specialized implementations optimized for heterogeneous CPU-GPU inference and fine-tuning.

## Overview of YAML Rule System

The YAML rule system enables declarative model transformation without modifying source code. When loading a model, KTransformers traverses all submodules, matches them against YAML rules, and replaces matched modules with optimized implementations. This system is core to the "Arithmetic Intensity Guided Offloading" strategy, where compute-intensive operators (like MLA) are placed on the GPU, and memory-intensive but sparse operators (like MoE experts) are placed on the CPU [doc/en/deepseek-v2-injection.md:52-60]().

### Rule Injection Flow

The following diagram illustrates the transformation process from a standard model to an optimized heterogeneous model using the `optimize_rule` YAML configuration.

```mermaid
graph TD
    Model["Model Initialization<br/>(meta device)"]
    Load["load_model()"]
    Parse["Parse YAML Rules<br/>optimize_rules/*.yaml"]
    Traverse["Traverse Model<br/>SubModules"]
    Match["Match Rule?<br/>name/class regex"]
    Replace["Replace with<br/>Operator Class"]
    Skip["Keep Original<br/>Module"]
    LoadWeights["Load Weights<br/>via load()"]
    
    Model --> Load
    Load --> Parse
    Parse --> Traverse
    Traverse --> Match
    Match -->|Yes| Replace
    Match -->|No| Skip
    Replace --> LoadWeights
    Skip --> Traverse
    LoadWeights --> Traverse
    
    Traverse -->|All modules processed| Done["Model Ready"]
```

Sources: [doc/en/deepseek-v2-injection.md:66-74](), [doc/en/SFT/injection_tutorial.md:18-31]()

## YAML Rule Structure

Each rule consists of two primary sections: `match` and `replace`.

```yaml
- match:
    name: "^model\\.layers\\..*\\.*$"  # Target module name regex
    class: torch.nn.Linear            # Target module class
  replace:
    class: "ktransformers.operators.linear.KTransformersLinear"
    kwargs:
      generate_device: "cuda:0"
      # Additional op parameters
  recursive: True                     # Whether to inject submodules
```

### Match Section

The `match` section specifies which modules to target:

| Field | Type | Description |
|-------|------|-------------|
| `name` | String (regex) | Regular expression matching module name in model hierarchy (e.g., from `.safetensors` keys) [doc/en/SFT/injection_tutorial.md:51-51]() |
| `class` | String | Fully qualified class name or imported class reference (e.g., from `modeling_deepseek.py`) [doc/en/SFT/injection_tutorial.md:52-52]() |

Both `name` and `class` can be used simultaneously. When both are specified, a module must match **both** criteria to be injected [doc/en/SFT/injection_tutorial.md:32-32]().

Sources: [doc/en/deepseek-v2-injection.md:86-98](), [doc/en/SFT/injection_tutorial.md:18-32]()

### Replace Section

The `replace` section specifies the operator to inject:

| Field | Type | Description |
|-------|------|-------------|
| `class` | String | Python class that replaces the target module. Set to `"default"` if no replacement is desired but kwargs are needed [doc/en/SFT/injection_tutorial.md:34-34]() |
| `kwargs` | Dict | List of parameters needed for module initialization, such as `generate_device` [doc/en/SFT/injection_tutorial.md:35-36]() |

Sources: [doc/en/SFT/injection_tutorial.md:33-37]()

## Operator Classes and Backends

KTransformers provides several specialized operator classes that can be targeted in the `replace.class` field.

### Common Operator Mappings

| Target Class | Replacement Class | Supported Backends (`*_op`) | Description |
|--------------|-------------------|----------------------------|-------------|
| `Linear` | `KTransformersLinear` | `KLinearMarlin`, `KLinearTorch`, `KLinearCPUInfer`, `KLinearFP8` | Marlin (GPU), Torch, llamafile (CPU), or Triton FP8 [doc/en/SFT/injection_tutorial.md:65-68]() |
| `experts` | `KTransformersExperts` | `KExpertsTorch`, `KExpertsMarlin`, `KExpertsCPU` | MoE expert wrapper supporting expert parallelism [doc/en/SFT/injection_tutorial.md:69-71]() |
| `Attention` | `KDeepseekV2Attention` | `KDeepseekV2Attention` | Optimized MLA implementation with matrix absorption [doc/en/SFT/injection_tutorial.md:72-72]() |
| `MoE` | `KDeepseekV2MoE` | `KDeepseekV2MoE` | MoE block for DeepSeek-V2/V3 [doc/en/SFT/injection_tutorial.md:74-74]() |
| `RoPE` | `YarnRotaryEmbedding` | `YarnRotaryEmbedding` | RoPE/YaRN implementation [doc/en/SFT/injection_tutorial.md:78-78]() |

Sources: [doc/en/SFT/injection_tutorial.md:63-79]()

### Device Configuration Keywords

Operators like `KTransformersExperts` and `KTransformersLinear` use `kwargs` to define execution strategy:

- **`generate_device`**: The device used during the decoding/generation phase (e.g., `"cpu"`, `"cuda:0"`) [doc/en/SFT/injection_tutorial.md:36-36]().
- **`generate_op`**: Specifies the backend implementation to use (e.g., `"KExpertsCPU"` for llamafile-based CPU inference) [doc/en/multi-gpu-tutorial.md:52-52]().
- **`out_device`**: The device where output tensors are placed, critical for multi-GPU layer chaining [doc/en/multi-gpu-tutorial.md:53-53]().

## Recursive Injection Control

The `recursive` field (default `True`) determines whether KTransformers should continue matching rules against submodules of the current replaced module [doc/en/SFT/injection_tutorial.md:37-37]().

**When to use `recursive: False`:**
- **MoE Experts**: In DeepSeek models, experts are implemented as an `nn.ModuleList`. Setting `recursive: False` on the `.mlp.experts` match prevents KTransformers from traversing and individually injecting every single expert (e.g., all 160 experts), allowing the wrapper class (`KTransformersExperts`) to manage them as a single parallel block [doc/en/SFT/injection_tutorial.md:105-111]().
- **Self-Attention**: If replacing a full attention block, setting this to `False` prevents internal linear layers (Q/K/V/O) from being accidentally matched by general linear replacement rules [doc/en/SFT/injection_tutorial.md:39-39]().

Sources: [doc/en/SFT/injection_tutorial.md:37-40](), [doc/en/SFT/injection_tutorial.md:105-111]()

## Multi-GPU Layer Distribution

### Transfer Map and Model Injection

For multi-GPU setups, you must first inject a model-level operator (e.g., `KDeepseekV2Model`) and define a `transfer_map` to partition layers across GPUs [doc/en/multi-gpu-tutorial.md:16-16]().

```yaml
- match:
    name: "^model$"
  replace:
    class: "ktransformers.operators.models.KDeepseekV2Model"
    kwargs:
      transfer_map: 
        30: "cuda:1"  # Layers 30 and above move to cuda:1
```

### Layer-Specific Device Rules

Rules can use regex to target specific layer ranges for different GPU assignments:

```yaml
# Layers 0-29 output to cuda:0
- match:
    name: "^model\\.layers\\.(0|[1-9]|[12][0-9])\\.mlp\\.experts$"
  replace:
    class: ktransformers.operators.experts.KTransformersExperts
    kwargs:
      generate_device: "cpu"
      generate_op:  "KExpertsCPU"
      out_device: "cuda:0"

# Layers 30-59 output to cuda:1
- match:
    name: "^model\\.layers\\.([345][0-9])\\.mlp\\.experts$"
  replace:
    class: ktransformers.operators.experts.KTransformersExperts
    kwargs:
      generate_device: "cpu"
      generate_op:  "KExpertsCPU"
      out_device: "cuda:1"
```

Sources: [doc/en/multi-gpu-tutorial.md:16-65]()

## Rule Precedence and VRAM Optimization

Rules are evaluated in the order they appear in the YAML file. The **first matched rule** is applied [doc/en/multi-gpu-tutorial.md:116-116]().

### Strategy: "Hot" Expert Offloading
To utilize extra VRAM, you can place specific "hot" layers on the GPU while leaving the rest on the CPU by ordering rules from specific to general:

```yaml
# 1. Specific rule for layers 4-8 (High priority - GPU)
- match:
    name: "^model\\.layers\\.([4-8])\\.mlp\\.experts$"
  replace:
    class: ktransformers.operators.experts.KTransformersExperts  
    kwargs:
      generate_device: "cuda:0"
      generate_op:  "KExpertsMarlin"

# 2. General rule for all layers (Low priority - CPU)
- match:
    name: "^model\\.layers\\..*\\.mlp\\.experts$"
  replace:
    class: ktransformers.operators.experts.KTransformersExperts     
    kwargs:
      generate_device: "cpu"
      generate_op:  "KExpertsCPU"
```

Sources: [doc/en/multi-gpu-tutorial.md:90-116]()

## Integration with Fine-Tuning (kt-sft)

In the `kt-sft` module, YAML rules are used to inject specialized LoRA-capable modules.

### LoRA Injection Mapping

```mermaid
graph LR
    SubGraph1["Standard PyTorch"]
    SubGraph2["KTransformers Inference"]
    SubGraph3["KTransformers Fine-Tuning"]

    Linear["torch.nn.Linear"]
    KTLinear["KTransformersLinear"]
    KTLora["KTransformersLinearLora"]

    Linear -- "YAML Match" --> KTLinear
    KTLinear -- "Inheritance" --> KTLora
    LoraLayer["peft.LoraLayer"] -- "Inheritance" --> KTLora

    style KTLora stroke-width:4px
```

During fine-tuning, the framework replaces original `KTransformersLinear` layers (Q/K/V/O) with `KTransformersLinearLora`, which inherits from both `KTransformersLinear` and `LoraLayer`. This allows the model to use KTransformers' high-performance prefill/generate paths while accepting LoRA parameters (`lora_A`/`lora_B`) [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-56]().

The fine-tuning framework also uses YAML to select between different differentiable backends, such as `AMXBF16` or `llamafile`, for the MoE experts during backward passes. The backend can be switched via the `backend` keyword in the YAML [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:71-71]().

Sources: [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-71]()

---

# Page: Server Configuration

# Server Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/README.md](doc/README.md)
- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/en/DeepseekR1_V3_tutorial.md](doc/en/DeepseekR1_V3_tutorial.md)
- [doc/en/FAQ.md](doc/en/FAQ.md)
- [doc/en/balance-serve.md](doc/en/balance-serve.md)
- [doc/en/fp8_kernel.md](doc/en/fp8_kernel.md)
- [doc/en/install.md](doc/en/install.md)
- [doc/en/llama4.md](doc/en/llama4.md)
- [doc/zh/DeepseekR1_V3_tutorial_zh.md](doc/zh/DeepseekR1_V3_tutorial_zh.md)

</details>



## Purpose and Scope

This page documents server-level configuration parameters for running KTransformers inference servers. It covers runtime settings for the `ktransformers` and `balance_serve` backends, memory management across CPU and GPU, and KV cache configuration. Configuration is primarily controlled through command-line arguments and YAML rule files.

For multi-concurrency backend details, see [balance_serve Multi-Concurrency](6.1). For operator-level configuration and layer placement, see [Optimization Rules (YAML)](10.1).

---

## Configuration Architecture Overview

Server configuration in KTransformers operates through multiple layers that control different aspects of inference execution. The framework supports two primary serving backends: the original single-concurrency `ktransformers` engine and the high-performance multi-concurrency `balance_serve` engine [doc/en/balance-serve.md:134-134]().

### Configuration Flow Diagram

```mermaid
graph TB
    subgraph "User_Input"
        CLI["CLI Arguments<br/>ktransformers.server.main"]
        OptRules["Optimization Rules<br/>optimize_rules/*.yaml"]
    end
    
    subgraph "Server_Backends"
        KT_Single["ktransformers Backend<br/>Single-concurrency"]
        Balance_Multi["balance_serve Backend<br/>Continuous Batching"]
    end
    
    subgraph "Resource_Managers"
        Scheduler["C++ Scheduler<br/>FCFS Orchestration"]
        KVCache["KV Cache Pool<br/>3-Layer (GPU/CPU/Disk)"]
        KTWrapper["KTMoEWrapper<br/>Expert Dispatcher"]
    end
    
    CLI -->|"--backend_type"| KT_Single
    CLI -->|"--backend_type"| Balance_Multi
    OptRules --> KTWrapper
    
    Balance_Multi --> Scheduler
    Scheduler --> KVCache
    KT_Single --> KVCache
    
    CLI -->|"--cache_lens"| KVCache
    CLI -->|"--max_batch_size"| Scheduler
```

**Sources:** [doc/en/balance-serve.md:20-25](), [doc/en/balance-serve.md:131-134]()

---

## Server Launch Parameters

The server is typically launched via `ktransformers/server/main.py`. This script handles the initialization of the selected backend and the OpenAI-compatible API [doc/en/balance-serve.md:114-125]().

### Key Launch Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `--model_path` | string | Path to model directory containing `config.json`. Since v0.2.4, this **must** be a local directory [doc/en/balance-serve.md:135-136]() | Required |
| `--gguf_path` | string | Path to directory containing quantized `.gguf` weights [doc/en/balance-serve.md:117-117]() | Required |
| `--port` | integer | Port for the OpenAI-compatible REST API [doc/en/balance-serve.md:115-115]() | 10002 |
| `--backend_type` | string | `ktransformers` (single) or `balance_serve` (multi-concurrency) [doc/en/balance-serve.md:134-134]() | ktransformers |
| `--optimize_config_path` | string | Path to the YAML optimization rules file [doc/en/balance-serve.md:118-118]() | - |

### Performance & Memory Parameters

| Parameter | Type | Description | Backend Support |
|-----------|------|-------------|-----------------|
| `--cache_lens` | integer | Total tokens allocated for the KV cache pool. Shared across all requests [doc/en/balance-serve.md:120-120]() | Both |
| `--chunk_size` | integer | Max tokens processed in a single engine run (e.g., 256) [doc/en/balance-serve.md:132-132]() | balance_serve |
| `--max_batch_size` | integer | Max requests (prefill + decode) processed in a single run [doc/en/balance-serve.md:131-131]() | balance_serve |
| `--max_new_tokens` | integer | Maximum tokens generated per individual request [doc/en/balance-serve.md:129-129]() | Both |
| `--cpu_infer` | integer | Number of CPU threads/cores for offloaded operators [doc/zh/DeepseekR1_V3_tutorial_zh.md:133-133]() | Both |
| `--force_think` | flag | Forces DeepSeek-R1 to output reasoning tags [doc/en/balance-serve.md:137-137]() | Both |

**Sources:** [doc/en/balance-serve.md:114-137](), [doc/zh/DeepseekR1_V3_tutorial_zh.md:133-133]()

---

## Backend Comparison: ktransformers vs balance_serve

KTransformers evolved from a single-request engine to a complex multi-concurrency system. The `balance_serve` backend is the recommended choice for production-like workloads.

### Backend Capabilities

| Feature | `ktransformers` | `balance_serve` |
|---------|-----------------|-----------------|
| **Concurrency** | Single Request | Multi-Concurrency [doc/en/balance-serve.md:15-16]() |
| **Scheduling** | Sequential | Continuous Batching (FCFS) [doc/en/balance-serve.md:25-25]() |
| **Prefill Mode** | Standard | Chunked Prefill [doc/en/balance-serve.md:24-24]() |
| **Implementation** | Python-centric | C++ Scheduler + FlashInfer [doc/en/balance-serve.md:39-41]() |
| **Throughput** | Baseline | ~130% improvement (4-way) [doc/en/balance-serve.md:18-18]() |

### Code Entity Association

```mermaid
graph LR
    subgraph "Python_Entry"
        Main["ktransformers.server.main"]
    end
    
    subgraph "balance_serve_Core"
        Engine["Inference Engine<br/>(csrc/)" ]
        Sched["Continuous Batching Scheduler<br/>(C++)"]
        Op["FlashInfer Operators<br/>(custom_flashinfer)"]
    end
    
    subgraph "ktransformers_Legacy"
        LC["ktransformers.local_chat"]
        Rules["Injection Rules"]
    end
    
    Main -->|"--backend_type balance_serve"| Sched
    Sched --> Engine
    Engine --> Op
    Main -->|"--backend_type ktransformers"| Rules
```

**Sources:** [doc/en/balance-serve.md:20-27](), [doc/en/balance-serve.md:39-42]()

---

## Memory and Cache Management

KTransformers uses a tiered approach to memory, leveraging GPU VRAM for compute-intensive tasks (MLA, shared experts) and CPU DRAM for memory-intensive tasks (MoE experts) [doc/en/fp8_kernel.md:6-9]().

### KV Cache Configuration

The KV cache is managed globally based on the `--cache_lens` parameter. 

*   **Shared Pool**: All concurrent requests in `balance_serve` share the space defined by `--cache_lens`. Space is released after requests complete [doc/en/balance-serve.md:120-120]().
*   **3-Layer Cache**: Support exists for a 3-layer (GPU-CPU-Disk) prefix cache to reuse KV states for long contexts [README.md:37-37]().
*   **VRAM Constraints**: For 24GB VRAM GPUs (like 4090), a `cache_lens` of 32,768 is recommended for DeepSeek-V3/R1 to avoid OOM [doc/en/balance-serve.md:120-120]().

### Expert Offloading Configuration

The distribution of experts is defined in the optimization YAML rules, but server arguments influence the available compute resources.

*   **CPU Threading**: The `--cpu_infer` argument should typically be set to the number of physical cores + 1 for optimal performance on MoE offloading [doc/en/fp8_kernel.md:59-59]().
*   **NUMA Awareness**: On dual-socket systems, setting `USE_NUMA=1` during installation and launch is critical to prevent cross-node memory latency [doc/en/install.md:113-114]().

**Sources:** [doc/en/balance-serve.md:120-120](), [doc/en/fp8_kernel.md:59-59](), [doc/en/install.md:113-114](), [README.md:37-37]()

---

## Configuration Templates

### DeepSeek-R1 / V3 (24GB VRAM Desktop)
Optimized for single GPU (4090) with large system RAM.

```bash
python ktransformers/server/main.py \
  --model_path /path/to/DeepSeek-V3-config \
  --gguf_path /path/to/DeepSeek-V3-GGUF \
  --optimize_config_path ktransformers/optimize/optimize_rules/DeepSeek-V3-Chat-serve.yaml \
  --max_new_tokens 1024 \
  --cache_lens 32768 \
  --chunk_size 256 \
  --max_batch_size 4 \
  --backend_type balance_serve \
  --force_think
```
**Sources:** [doc/en/balance-serve.md:114-125]()

### LLaMA 4 Scout (Experimental)
Requires the `support-llama4` branch and specific config overrides.

```bash
python ktransformers/server/main.py \
  --model_path /path/to/llama4-config \
  --gguf_path /path/to/llama4-gguf \
  --optimize_config_path ktransformers/optimize/optimize_rules/Llama4-serve.yaml \
  --backend_type balance_serve \
  --max_batch_size 4
```
**Sources:** [doc/en/llama4.md:91-101]()

---

## Resource Requirements Summary

| Model | Quantization | VRAM Required | DRAM Required |
|-------|--------------|---------------|---------------|
| **DeepSeek-V3/R1** | Q4_K_M | ~14GB [doc/en/DeepseekR1_V3_tutorial.md:52-52]() | ~382GB [doc/en/DeepseekR1_V3_tutorial.md:52-52]() |
| **DeepSeek-V3/R1** | FP8 Hybrid | ~19GB [doc/en/fp8_kernel.md:15-15]() | ~382GB |
| **LLaMA 4 Scout** | GGUF | ~10GB [doc/en/llama4.md:30-30]() | ~65GB [doc/en/llama4.md:30-30]() |
| **LLaMA 4 Maverick**| GGUF | ~12GB [doc/en/llama4.md:30-30]() | ~270GB [doc/en/llama4.md:30-30]() |

**Sources:** [doc/en/DeepseekR1_V3_tutorial.md:52-52](), [doc/en/fp8_kernel.md:15-15](), [doc/en/llama4.md:30-30]()

---

# Page: Operator Injection System

# Operator Injection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/assets/DeepSeek-on-KTransformers.png](doc/assets/DeepSeek-on-KTransformers.png)
- [doc/en/Docker.md](doc/en/Docker.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md](doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md](doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md)
- [doc/en/SFT/injection_tutorial.md](doc/en/SFT/injection_tutorial.md)
- [doc/en/deepseek-v2-injection.md](doc/en/deepseek-v2-injection.md)
- [doc/en/kt-kernel/kt-kernel_intro.md](doc/en/kt-kernel/kt-kernel_intro.md)
- [doc/en/multi-gpu-tutorial.md](doc/en/multi-gpu-tutorial.md)

</details>



## Purpose and Scope

The Operator Injection System is KTransformers' core mechanism for replacing PyTorch modules with optimized implementations at runtime. This system enables heterogeneous CPU-GPU execution, advanced quantization kernels, and custom operator implementations without modifying model source code. This page documents the technical implementation of the injection mechanism, including the matching algorithm, replacement process, and base operator interfaces.

For information about writing YAML optimization rules, see [Optimization Rules (YAML)](/10.1). For deployment-specific configurations, see [Server Configuration](/10.2).

Sources: [doc/en/deepseek-v2-injection.md:66-161]()

## System Architecture

The injection system operates as a pre-processing phase during model initialization, traversing the model's module hierarchy and selectively replacing modules based on YAML-defined rules. The system maintains full compatibility with HuggingFace Transformers while enabling extensive customization.

### Injection Workflow

```mermaid
graph TD
    subgraph "Model Initialization Phase"
        A["Load Model Config<br/>(meta device)"]
        B["Parse YAML Rules<br/>(optimize_config_path)"]
        C["Initialize AutoModel<br/>on meta device"]
    end
    
    subgraph "Injection Phase"
        D["Iterate Model Modules<br/>(recursive traversal)"]
        E["Match Rules<br/>(name + class)"]
        F["Create Replacement Module<br/>(injected operator)"]
        G["Transfer Initialization Args<br/>(kwargs from YAML)"]
        H["Replace Module Reference<br/>(setattr parent)"]
    end
    
    subgraph "Weight Loading Phase"
        I["Load Weights<br/>(safetensors/GGUF)"]
        J["Module.load()<br/>(per-operator custom loading)"]
        K["Buffer Pre-computation<br/>(e.g., rotary embeddings)"]
    end
    
    subgraph "Runtime Execution"
        L["Forward Pass<br/>(optimized operators)"]
        M["Device Transfer<br/>(transfer_map)"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E -->|"Match Found"| F
    E -->|"No Match or<br/>recursive=False"| D
    F --> G
    G --> H
    H --> D
    D -->|"All Modules Processed"| I
    I --> J
    J --> K
    K --> L
    L --> M
    M --> L
```

**Diagram: Operator Injection Workflow**

The injection process consists of four distinct phases:

1.  **Initialization Phase**: Model configuration is loaded and the model is initialized on the meta device (no actual memory allocation). YAML rules are parsed into match/replace pairs.
2.  **Injection Phase**: The system performs recursive depth-first traversal of the model's module tree, matching each module against YAML rules. When a match occurs, the original module is replaced with the injected operator class.
3.  **Weight Loading Phase**: After injection, weights are loaded using operator-specific `load()` methods, enabling custom loading strategies (e.g., NUMA-sharded loading for CPU experts).
4.  **Runtime Execution**: During inference, the injected operators execute with their optimized `forward()` implementations and handle device transfers as specified.

Sources: [doc/en/deepseek-v2-injection.md:66-75](), [doc/en/deepseek-v2-injection.md:162-169](), [doc/en/SFT/injection_tutorial.md:18-40]()

## Module Matching System

The matching system supports two complementary match criteria: module name patterns and module class types. Both criteria must be satisfied for a successful match.

### Match Criteria Structure

```mermaid
graph TB
    subgraph "Match Evaluation"
        A["Module from Model Tree"]
        B["YAML Rule"]
        
        C["Name Pattern Match<br/>(regex)"]
        D["Class Type Match<br/>(isinstance check)"]
        
        E{"Both Criteria<br/>Satisfied?"}
        
        F["Apply Replacement"]
        G["Skip Module"]
    end
    
    A --> C
    B --> C
    A --> D
    B --> D
    
    C --> E
    D --> E
    
    E -->|"Yes"| F
    E -->|"No"| G
```

**Diagram: Module Matching Algorithm**

### Match Types

| Match Type | YAML Key | Format | Example |
| :--- | :--- | :--- | :--- |
| Name-based | `name` | Regular expression | `"^model\\.layers\\..*\\.self_attn$"` |
| Class-based | `class` | Fully qualified class name | `torch.nn.Linear` |
| Combined | `name` + `class` | Both specified | Match name AND class simultaneously |

### Name Pattern Matching

Name patterns use Python regular expressions to match the fully qualified module name within the model hierarchy. The module name is constructed by joining parent names with dots (`.`).

**Example**: For a module at `model.layers.0.self_attn`, the pattern `"^model\\.layers\\..*\\.self_attn$"` matches. [doc/en/SFT/injection_tutorial.md:93-99]()

**Common Pattern Techniques**:

*   `.*` - Match any number of characters
*   `[0-9]+` - Match numeric layer indices
*   `(?!.*keyword)` - Negative lookahead to exclude patterns
*   `(value1|value2)` - Alternation for multiple options

Sources: [doc/en/deepseek-v2-injection.md:87-94](), [doc/en/multi-gpu-tutorial.md:16-27](), [doc/en/SFT/injection_tutorial.md:18-31]()

### Class Type Matching

Class matching uses Python's `isinstance()` check to verify module types. This is particularly useful for:

*   Matching all instances of a base class (e.g., all `torch.nn.Linear` modules)
*   Excluding specific modules from name-based matches
*   Targeting custom model classes

**Example from DeepSeek-V2**: [doc/en/SFT/injection_tutorial.md:20-31]()
```yaml
- match:
    name: "^model\\.layers\\..*\\.*$"
    class: torch.nn.Linear
  replace:
    class: "default"
    kwargs:
      generate_device: "cuda:0"
```

Sources: [doc/en/deepseek-v2-injection.md:123-130](), [doc/en/deepseek-v2-injection.md:139-149](), [doc/en/SFT/injection_tutorial.md:18-31]()

## Module Replacement Mechanism

### Replacement Process

```mermaid
sequenceDiagram
    participant MT as "Model Tree Traversal"
    participant MC as "Match Checker"
    participant YR as "YAML Rule"
    participant RF as "Replacement Factory"
    participant OM as "Original Module"
    participant NM as "New Module (Injected)"
    participant PM as "Parent Module"
    
    MT->>MC: Check module against rules
    MC->>YR: Get match criteria
    YR-->>MC: name, class patterns
    MC->>OM: Get module name, type
    
    alt Match Found
        MC->>RF: Create replacement
        RF->>YR: Get replace.class, kwargs
        RF->>NM: Instantiate(device, **kwargs)
        NM-->>RF: Initialized instance
        RF->>PM: setattr(child_name, new_module)
        
        alt recursive != False
            MT->>NM: Recurse into submodules
        else recursive == False
            MT->>MT: Skip submodules
        end
    else No Match
        MT->>OM: Continue to next module
    end
```

**Diagram: Module Replacement Sequence**

### Replacement Rule Structure

Each replacement rule in YAML specifies:

| Field | Purpose | Required | Default |
| :--- | :--- | :--- | :--- |
| `class` | Fully qualified class name of replacement | Yes | N/A |
| `device` | Initial device for module | No | Inherited from original |
| `kwargs` | Additional initialization arguments | No | `{}` |
| `recursive` | Whether to inject into submodules | No | `True` |

Sources: [doc/en/deepseek-v2-injection.md:99-121](), [doc/en/SFT/injection_tutorial.md:18-40]()

### Device Assignment

Replacement modules can specify device placement through two mechanisms:

1.  **Initialization Device**: The `device` key in the YAML rule specifies where the module should be initially loaded.
2.  **Execution Devices**: For modules with different prefill/generation behavior, use `generate_device` and `out_device` kwargs: [doc/en/SFT/injection_tutorial.md:27-36]()

```yaml
replace:
  class: ktransformers.operators.experts.KTransformersExperts
  kwargs:
    generate_device: "cpu"
    out_device: "cuda:0"
```

Sources: [doc/en/deepseek-v2-injection.md:99-121](), [doc/en/SFT/injection_tutorial.md:32-37]()

### Recursive Injection Control

The `recursive` flag controls whether the injection system continues to traverse into submodules of a replaced module:

*   `recursive: True` (default) - Continue injecting into child modules
*   `recursive: False` - Stop traversal at this module

**Use Case**: When replacing `nn.ModuleList` (e.g., expert lists), set `recursive: False` to prevent individual experts from being processed separately: [doc/en/SFT/injection_tutorial.md:105-115]()

```yaml
- match:
    name: "^model\\.layers\\..*\\.mlp\\.experts$"
  replace:
    class: ktransformers.operators.experts.KTransformersExperts
  recursive: False
```

Sources: [doc/en/deepseek-v2-injection.md:99-121](), [doc/en/SFT/injection_tutorial.md:39-40]()

## Base Operator Interface

All injected operators should inherit from a base operator class (often `BaseInjectedModule` in the context of fine-tuning) that defines the required interfaces.

### Required Methods

```mermaid
classDiagram
    class BaseOperator {
        <<abstract>>
        +__init__(key, gguf_loader, config, orig_module, device, **kwargs)
        +forward(*args, **kwargs) Tensor
        +load(w, device_map, **kwargs) void
    }
    
    class KDeepseekV2Attention {
        +__init__(...)
        +forward(hidden_states, attention_mask, ...) Tensor
        +load(w, device_map, **kwargs) void
        -absorb_to_qk_proj() void
    }
    
    class KTransformersExperts {
        +__init__(...)
        +forward(hidden_states, router_logits) Tensor
        +load(w, device_map, **kwargs) void
        -select_implementation() void
    }
    
    class KTransformersLinear {
        +__init__(...)
        +forward(x) Tensor
        +load(w, device_map, **kwargs) void
    }
    
    BaseOperator <|-- KDeepseekV2Attention
    BaseOperator <|-- KTransformersExperts
    BaseOperator <|-- KTransformersLinear
```

**Diagram: Base Operator Class Hierarchy**

### Method Specifications

#### `__init__(key, gguf_loader, config, orig_module, device, **kwargs)`

Initializes the operator with injection context.

**Parameters**:

*   `key`: Fully qualified module name in the model hierarchy
*   `gguf_loader`: Optional GGUF weight loader instance
*   `config`: Model configuration object
*   `orig_module`: Reference to the original module being replaced
*   `device`: Target device for initialization
*   `**kwargs`: Additional arguments from YAML `replace.kwargs`

Sources: [doc/en/deepseek-v2-injection.md:162-169](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-62]()

#### `forward(*args, **kwargs) -> Tensor`

Implements the optimized inference logic.

**Implementation Requirements**:

*   Must accept the same arguments as the original module's forward method
*   Should implement optimized computation (quantized kernels, fused operations, etc.)
*   In fine-tuning, may utilize custom Autograd Functions to encapsulate CPU operations. [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:70-74]()

Sources: [doc/en/deepseek-v2-injection.md:162-169](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:70-74]()

#### `load(w, device_map, **kwargs) -> void`

Custom weight loading implementation.

**Parameters**:

*   `w`: Weight loader interface (SafeTensors, GGUF, etc.)
*   `device_map`: Dictionary mapping weight names to target devices
*   `**kwargs`: Additional loading options

**Implementation Requirements**:

*   Default implementation calls `load()` on all submodules recursively
*   Override to implement custom loading strategies:
    *   NUMA-aware sharded loading for CPU operators
    *   Quantized weight formats
    *   Weight transformations (e.g., matrix absorption in MLA). [doc/en/deepseek-v2-injection.md:31-32]()

Sources: [doc/en/deepseek-v2-injection.md:162-169](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:77-79]()

## Special Injection Patterns

### Multi-GPU Layer Distribution

For multi-GPU inference, the injection system supports layer-wise device assignment through transfer maps and per-layer device specification.

**Transfer Map Pattern**:

The `KDeepseekV2Model` operator (or similar model-level wrappers) accepts a `transfer_map` that specifies layer boundaries for device transitions: [doc/en/multi-gpu-tutorial.md:16-26]()

```yaml
- match:
    name: "^model$"
  replace:
    class: "ktransformers.operators.models.KDeepseekV2Model"
    kwargs:
      transfer_map: 
        30: "cuda:1"  # Layers 30+ execute on cuda:1
```

**Per-Layer Device Assignment**:

Use regex patterns to assign different devices to different layer ranges: [doc/en/multi-gpu-tutorial.md:44-66]()

```yaml
# Layers 0-29 output to cuda:0
- match:
    name: "^model\\.layers\\.(0|[1-9]|[12][0-9])\\.mlp\\.experts$"
  replace:
    class: ktransformers.operators.experts.KTransformersExperts
    kwargs:
      generate_device: "cpu"
      out_device: "cuda:0"
  recursive: False
```

Sources: [doc/en/multi-gpu-tutorial.md:16-67]()

### Selective GPU Expert Placement

When multiple GPUs provide additional VRAM, specific expert layers can be moved to GPU while others remain on CPU: [doc/en/multi-gpu-tutorial.md:90-117]()

```yaml
# Higher priority rule: Layers 4-8 experts on GPU
- match:
    name: "^model\\.layers\\.([4-8])\\.mlp\\.experts$"
  replace:
    class: ktransformers.operators.experts.KTransformersExperts  
    kwargs:
      generate_device: "cuda:0"
      generate_op: "KExpertsMarlin"
  recursive: False
```

**Important**: Rules are processed in order - the first matching rule is applied. Place more specific patterns before general patterns. [doc/en/multi-gpu-tutorial.md:116-116]()

Sources: [doc/en/multi-gpu-tutorial.md:69-117]()

### Parent Module Replacement

When injecting a child module changes the parent's interface or control flow, both must be replaced. For example, replacing a MoE block to handle sharded experts: [doc/en/SFT/injection_tutorial.md:85-87]()

```yaml
# Replace MoE layer (parent) to use new expert interface
- match:
    name: "^model\\.layers\\..*\\.mlp$"
  replace:
    class: ktransformers.operators.experts.KDeepseekV2MoE
```

Sources: [doc/en/deepseek-v2-injection.md:123-130](), [doc/en/SFT/injection_tutorial.md:80-87]()

---

**Document Sources**: [doc/en/deepseek-v2-injection.md:1-170](), [doc/en/multi-gpu-tutorial.md:1-117](), [doc/en/SFT/injection_tutorial.md:1-115](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:1-88]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [kt-kernel/pytest.ini](kt-kernel/pytest.ini)
- [kt-kernel/scripts/README.md](kt-kernel/scripts/README.md)
- [kt-kernel/scripts/convert_gpu_weights.py](kt-kernel/scripts/convert_gpu_weights.py)
- [kt-kernel/test/__init__.py](kt-kernel/test/__init__.py)
- [kt-kernel/test/ci/__init__.py](kt-kernel/test/ci/__init__.py)
- [kt-kernel/test/ci/ci_register.py](kt-kernel/test/ci/ci_register.py)
- [kt-kernel/test/ci/ci_utils.py](kt-kernel/test/ci/ci_utils.py)
- [kt-kernel/test/per_commit/__init__.py](kt-kernel/test/per_commit/__init__.py)
- [kt-kernel/test/per_commit/test_amd_placeholder.py](kt-kernel/test/per_commit/test_amd_placeholder.py)

</details>



This page provides an overview of KTransformers' development architecture and workflows for contributors. It covers the core extension patterns, Python-C++ interface design, and development practices needed to add new features or backends to the project.

For detailed guides on specific topics, see:
- C++ operator development: [C++ Extension Development](#11.1)
- Testing infrastructure: [Testing Framework](#11.2)
- Release automation: [CI/CD Pipeline](#11.3)
- Contribution process: [Contributing Guidelines](#11.4)

---

## Project Architecture for Developers

KTransformers follows a dual-language architecture where performance-critical kernels are implemented in C++ and exposed to Python via `pybind11`. The system uses a factory pattern to support multiple backend implementations while maintaining a unified Python API.

### Module Structure

```mermaid
graph TB
    subgraph "Python Layer (kt-kernel/python/)"
        Factory["experts.py<br/>KTMoEWrapper Factory"]
        Base["experts_base.py<br/>BaseMoEWrapper"]
        AMX["utils/amx.py<br/>AMXMoEWrapper<br/>NativeMoEWrapper"]
        Llama["utils/llamafile.py<br/>LlamafileMoEWrapper"]
        Kernel["utils/moe_kernel.py<br/>GeneralMoEWrapper"]
        Loader["utils/loader.py<br/>SafeTensorLoader<br/>GGUFLoader<br/>CompressedSafeTensorLoader"]
    end
    
    subgraph "C++ Extension (kt-kernel/)"
        Bindings["ext_bindings.cpp<br/>PYBIND11_MODULE"]
        CPUInfer["cpu_backend/cpuinfer.h<br/>CPUInfer worker pool"]
        Interface["operators/common.hpp<br/>MoE_Interface<br/>TP_MOE template"]
        
        subgraph "Backend Implementations"
            AMXImpl["operators/amx/<br/>k2-moe.hpp<br/>awq-moe.hpp<br/>fp8-moe.hpp"]
            LlamaImpl["operators/llamafile/<br/>moe.hpp<br/>linear.h"]
            KernelImpl["operators/moe_kernel/<br/>moe.hpp"]
        end
    end
    
    Factory --> Base
    Factory --> AMX
    Factory --> Llama
    Factory --> Kernel
    
    AMX --> Loader
    Llama --> Loader
    
    AMX --> Bindings
    Llama --> Bindings
    Kernel --> Bindings
    
    Bindings --> CPUInfer
    Bindings --> Interface
    
    Interface --> AMXImpl
    Interface --> LlamaImpl
    Interface --> KernelImpl
    
    CPUInfer --> AMXImpl
    CPUInfer --> LlamaImpl
    CPUInfer --> KernelImpl
```

**Sources:** [kt-kernel/python/experts.py:1-155](), [kt-kernel/python/experts_base.py:1-50](), [kt-kernel/ext_bindings.cpp:1-739]()

---

## Python-C++ Interface Design

The Python-C++ boundary uses `pybind11` with a carefully designed interface that supports asynchronous task submission, NUMA-aware threading, and zero-copy memory access.

### Binding Architecture

```mermaid
graph LR
    subgraph "Python Side"
        PyAPI["KTMoEWrapper.__new__()"]
        PyBackend["AMXMoEWrapper"]
        PyMoE["self.moe instance"]
        PyTask["moe.forward_task()"]
    end
    
    subgraph "pybind11 Bridge"
        Module["PYBIND11_MODULE<br/>kt_kernel_ext"]
        ClassBind["py::class_<TP_MOE<T>>"]
        MethodBind["def('forward_task')"]
    end
    
    subgraph "C++ Side"
        SharedPtr["std::shared_ptr<TP_MOE<T>>"]
        TaskStruct["MOEBindings::ForwardBindings::Args"]
        InnerFunc["ForwardBindings::inner()"]
        CPPMoE["TP_MOE<T>::forward_binding()"]
    end
    
    PyAPI --> PyBackend
    PyBackend --> PyMoE
    PyMoE --> PyTask
    
    PyTask --> Module
    Module --> ClassBind
    ClassBind --> MethodBind
    
    MethodBind --> SharedPtr
    SharedPtr --> TaskStruct
    TaskStruct --> InnerFunc
    InnerFunc --> CPPMoE
```

**Key Binding Patterns:**

| Pattern | Purpose | Implementation |
|---------|---------|----------------|
| **Task Pattern** | Deferred execution on worker threads | [kt-kernel/ext_bindings.cpp:198-227]() |
| **Pointer Conversion** | Zero-copy tensor access | [kt-kernel/ext_bindings.cpp:143-153]() |
| **Shared Ownership** | Lifetime management across languages | [kt-kernel/ext_bindings.cpp:235-240]() |
| **Property Macros** | Pointer property exposure | [kt-kernel/ext_bindings.cpp:143-153]() |

**Sources:** [kt-kernel/ext_bindings.cpp:143-227](), [kt-kernel/ext_bindings.cpp:302-739]()

---

## Testing and Quality Assurance

KTransformers uses a hardware-aware testing framework adapted from SGLang. This system allows developers to register tests for specific backends (CPU, CUDA, AMD) and manage execution with timeouts.

### Test Registration System

Tests are registered using decorators or function calls that the CI registry parses to build a test suite.

```mermaid
graph TD
    TestFile["test_moe_amx_accuracy_int8.py"]
    Register["register_cpu_ci(est_time=120, suite='default')"]
    Registry["CIRegistry Object"]
    Collector["collect_tests()"]
    Runner["run_unittest_files()"]
    
    TestFile --> Register
    Register --> Registry
    Registry --> Collector
    Collector --> Runner
    Runner --> Process["subprocess.Popen('python3 ...')"]
```

**Key Testing Components:**
- **CI Registry**: Manages hardware-specific test metadata via `CIRegistry` [kt-kernel/test/ci/ci_register.py:15-20]().
- **Hardware Mapping**: Maps backends like `CPU`, `CUDA`, and `AMD` to specific registration functions like `register_amd_ci` [kt-kernel/test/ci/ci_register.py:34-38]().
- **Timeout Control**: The `run_with_timeout` utility ensures long-running kernels do not hang the CI pipeline [kt-kernel/test/ci/ci_utils.py:54-75]().
- **Test Discovery**: `RegistryVisitor` uses Python's `ast` module to parse test files and collect CI metadata [kt-kernel/test/ci/ci_register.py:41-88]().
- **Placeholder Support**: The framework supports placeholders for upcoming backends like AMD/ROCm [kt-kernel/test/per_commit/test_amd_placeholder.py:1-37]().

For details, see [Testing Framework](#11.2).

**Sources:** [kt-kernel/test/ci/ci_register.py:1-113](), [kt-kernel/test/ci/ci_utils.py:1-171](), [kt-kernel/test/per_commit/test_amd_placeholder.py:1-37](), [kt-kernel/pytest.ini:1-28]()

---

## Factory Pattern and Backend Selection

The `KTMoEWrapper` class uses `__new__()` to implement a factory pattern that returns different backend implementations based on the `method` parameter.

### Factory Implementation

```mermaid
graph TD
    Input["KTMoEWrapper(method='RAWINT4')"]
    Factory["KTMoEWrapper.__new__()"]
    
    Decision{"method type?"}
    
    AMXBackend["AMXMoEWrapper<br/>AMXINT4, AMXINT8"]
    NativeBackend["NativeMoEWrapper<br/>RAWINT4, FP8, BF16"]
    LlamaBackend["LlamafileMoEWrapper<br/>LLAMAFILE"]
    KernelBackend["GeneralMoEWrapper<br/>MOE_INT4, MOE_INT8"]
    
    Input --> Factory
    Factory --> Decision
    
    Decision -->|"AMXINT4/AMXINT8"| AMXBackend
    Decision -->|"RAWINT4/FP8/BF16"| NativeBackend
    Decision -->|"LLAMAFILE"| LlamaBackend
    Decision -->|"MOE_INT4/MOE_INT8"| KernelBackend
```

**Implementation Details:**
[kt-kernel/python/experts.py:53-120]() shows the factory logic:
```python
def __new__(cls, ..., method: str = "AMXINT4"):
    if method in ["AMXINT4", "AMXINT8"]:
        backend_cls = AMXMoEWrapper
    elif method in ["RAWINT4", "FP8", "BF16", "FP8_PERCHANNEL"]:
        backend_cls = NativeMoEWrapper
    # ...
    return backend_cls(layer_idx, num_experts, ..., method=method)
```

**Sources:** [kt-kernel/python/experts.py:53-120]()

---

## Release and Contribution

### CI/CD Pipeline
The project utilizes GitHub Actions for automated building and testing. The pipeline handles multi-variant wheel building for different CPU architectures and manages Docker image releases. For details, see [CI/CD Pipeline](#11.3).

### Contributing Guidelines
Contributors are expected to follow the standard pull request process, including writing new tests for features and adhering to the project's code style. A `PULL_REQUEST_TEMPLATE` is provided to ensure all requirements are met before submission [.github/PULL_REQUEST_TEMPLATE.md:1-8]().

The community follows a Code of Conduct to ensure a healthy environment [.github/CODE_OF_CONDUCT.md:1-85](). For details, see [Contributing Guidelines](#11.4).

**Sources:** [.github/PULL_REQUEST_TEMPLATE.md:1-8](), [.github/CODE_OF_CONDUCT.md:1-85]()

---

# Page: C++ Extension Development

# C++ Extension Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kt-kernel/ext_bindings.cpp](kt-kernel/ext_bindings.cpp)
- [kt-kernel/operators/amx/k2-moe.hpp](kt-kernel/operators/amx/k2-moe.hpp)
- [kt-kernel/operators/amx/la/amx_buffers.hpp](kt-kernel/operators/amx/la/amx_buffers.hpp)
- [kt-kernel/operators/amx/la/amx_kernels.hpp](kt-kernel/operators/amx/la/amx_kernels.hpp)
- [kt-kernel/operators/amx/la/amx_quantization.hpp](kt-kernel/operators/amx/la/amx_quantization.hpp)
- [kt-kernel/operators/amx/la/utils.hpp](kt-kernel/operators/amx/la/utils.hpp)
- [kt-kernel/operators/moe-tp.hpp](kt-kernel/operators/moe-tp.hpp)
- [kt-kernel/python/experts.py](kt-kernel/python/experts.py)
- [kt-kernel/python/utils/amx.py](kt-kernel/python/utils/amx.py)
- [kt-kernel/python/utils/loader.py](kt-kernel/python/utils/loader.py)

</details>



This document provides a detailed technical guide for developers aiming to extend the KTransformers codebase with new C++ MoE (Mixture of Experts) operators and kernel implementations. It emphasizes the pybind11 binding system that connects the C++ backend with Python, describes the CRTP architecture used for zero-cost abstractions, covers template specializations for various hardware-optimized kernels, and guides on creating new MoE operators.

This page is a LEAF in the documentation hierarchy and assumes familiarity with KTransformers' overall architecture, including inference and fine-tuning modules.

---

## Overview

The KTransformers C++ extension is primarily implemented in the `kt-kernel` module and exposed to Python through pybind11 bindings declared in `ext_bindings.cpp`. The core design goals are:

- Provide **high-performance inference kernels** with CPU (including AMX and AVX) acceleration.
- Use a **CRTP (Curiously Recurring Template Pattern)** architecture allowing compile-time polymorphism for specialization by quantization type and model format.
- Support **heterogeneous inference and fine-tuning** modes transparently.
- Manage **asynchronous task execution and NUMA-aware thread pools** for scalable parallelism.
- Enable **easy extension** with new operator implementations via a layered design.

In Python, the main user-facing API is `KTMoEWrapper` (in `python/experts.py`), which dispatches calls to specialized backend wrappers implemented as thin layers over C++ MoE operators.

Sources: [kt-kernel/ext_bindings.cpp:1-740](), [kt-kernel/python/experts.py:26-123](), [kt-kernel/python/utils/amx.py:139-299]()

---

## Extension Architecture

### System Layers and Code Entity Mapping

```mermaid
graph TB
    subgraph "Python Layer (Natural Language Space)"
        KTMoEWrapper["KTMoEWrapper<br/>(python/experts.py)"]
        AMXMoEWrapper["AMXMoEWrapper<br/>(python/utils/amx.py)"]
        BaseMoEWrapper["BaseMoEWrapper<br/>(python/experts_base.py)"]
        SafeTensorLoader["SafeTensorLoader<br/>(python/utils/loader.py)"]
    end
    
    subgraph "pybind11 Bindings (C++ Interface)"
        PYBIND["PYBIND11_MODULE<br/>(kt_kernel_ext/ext_bindings.cpp)"]
        MOEBindings["MOEBindings&lt;T&gt;<br/>(template<class T>)"]
        bind_moe_module["bind_moe_module&lt;MoeTP&gt;<br/>(template binding helper)"]
    end
    
    subgraph "C++ MoE Operators"
        MoE_Interface["MoE_Interface<br/>(interface/base)"]
        TP_MOE["TP_MOE&lt;T&gt;<br/>(tensor parallel wrapper)"]
        AMX_MOE_BASE["AMX_MOE_BASE&lt;T, Derived&gt;<br/>(CRTP base class)"]
        AMX_K2_MOE_TP["AMX_K2_MOE_TP&lt;T&gt;<br/>(Kimi-K2 Int4 operator)"]
        AMX_AWQ_MOE_TP["AMX_AWQ_MOE_TP&lt;T&gt;<br/>(AWQ Int4 operator)"]
        LLAMA_MOE_TP["LLAMA_MOE_TP<br/>(Llamafile backend)"]
    end
    
    subgraph "AMX Kernel Layer"
        GemmKernel224Int4["GemmKernel224Int4SmallKGroup<br/>"]
        BufferA["BufferAImpl&lt;K&gt;<br/>"]
        BufferB["BufferBInt4KGroupImpl&lt;K&gt;<br/>"]
        BufferC["BufferCImpl&lt;K&gt;<br/>"]
    end
    
    subgraph "Concurrency Layer"
        CPUInfer["CPUInfer<br/>(cpu_backend/cpuinfer.h)"]
        WorkerPool["WorkerPool<br/>(cpu_backend/worker_pool.h)"]
    end
    
    KTMoEWrapper --> AMXMoEWrapper
    AMXMoEWrapper --> BaseMoEWrapper
    AMXMoEWrapper --> SafeTensorLoader
    BaseMoEWrapper --> CPUInfer
    
    AMXMoEWrapper --> PYBIND
    PYBIND --> bind_moe_module
    bind_moe_module --> MOEBindings
    MOEBindings --> TP_MOE
    
    TP_MOE --> MoE_Interface
    TP_MOE --> AMX_K2_MOE_TP
    TP_MOE --> AMX_AWQ_MOE_TP
    TP_MOE --> LLAMA_MOE_TP
    
    AMX_K2_MOE_TP --> AMX_MOE_BASE
    AMX_AWQ_MOE_TP --> AMX_MOE_BASE
    
    AMX_MOE_BASE --> BufferA
    AMX_MOE_BASE --> BufferB
    AMX_MOE_BASE --> BufferC
    AMX_MOE_BASE --> GemmKernel224Int4
    
    CPUInfer --> WorkerPool
```

This diagram shows the hierarchy and interaction between the main components:

- **Python Layer:** Users instantiate `KTMoEWrapper` which selects the appropriate backend wrapper.
- **pybind11 Bindings:** C++ classes and templates are exposed to Python here.
- **C++ Operators:** CRTP-based MoE operator templates specialized per quantization technique or model.
- **Kernel Layer:** Low-level AMX and AVX optimized GEMM kernels and data buffers.
- **Concurrency Layer:** Task dispatch to NUMA-aware thread pools via `CPUInfer`.

Sources: [kt-kernel/ext_bindings.cpp:302-740](), [kt-kernel/python/experts.py:60-120](), [kt-kernel/python/utils/amx.py:139-270]()

---

## Pybind11 Bindings

### Module and Export Definition (`ext_bindings.cpp`)

- `PYBIND11_MODULE(kt_kernel_ext, m)` defines the Python extension module exposing:
  - The `CPUInfer` concurrency and worker pool API.
  - The `moe` submodule that hosts MoE operator bindings.
  - The `mla` submodule (not detailed here).

- Bindings for MoE operators are registered via a templated function `bind_moe_module<MoeTP>(moe_module, "ClassName")`.
- This pattern allows multiple backend implementations to be bound uniformly.

Sources: [kt-kernel/ext_bindings.cpp:302-370]()

### MOEBindings Template

The `MOEBindings<T>` class wraps a concrete `TP_MOE<T>` operator instance with the following:

- Nested static classes per binding method:
  - `WarmUpBindings` — to warm up the operator asynchronously.
  - `LoadWeightsBindings` — to enqueue asynchronous weight loading.
  - `ForwardBindings` — to execute the forward pass.
  - Optional bindings for advanced features like writing weight scales if implemented by the operator class.

- These bindings expose methods that return a pair `(function pointer, argument pointer)` for task submission to `CPUInfer`.

- Helper functions convert between pointers and opaque types to support safe Python binding.

Sources: [kt-kernel/ext_bindings.cpp:160-230]()

### Binding Registration Pattern

```cpp
template <typename MoeTP>
void bind_moe_module(py::module_& moe_module, const char* name) {
    py::class_<TP_MOE<MoeTP>, std::shared_ptr<TP_MOE<MoeTP>>>(moe_module, name)
        .def("warm_up_task", &WarmUpBindings::cpuinfer_interface)
        .def("load_weights_task", &LoadWeightsBindings::cpuinfer_interface)
        .def("forward_task", &ForwardBindings::cpuinfer_interface);

    // If the operator supports write_weight_scale_to_buffer, bind it conditionally.
    if constexpr (requires { &MoeTP::write_weight_scale_to_buffer; }) {
        moe_cls.def("write_weight_scale_to_buffer_task", &WriteWeightScaleBindings::cpuinfer_interface);
    }
}
```

This pattern simplifies adding new operators by implementing the binding class template methods and registering them with `bind_moe_module`.

Sources: [kt-kernel/ext_bindings.cpp:230-300]()

---

## CRTP-Based MoE Operator Pattern

To enable specialized implementations without virtual overhead, KTransformers uses the **Curiously Recurring Template Pattern (CRTP)**:

- `AMX_MOE_BASE<T, Derived>` provides the generic framework for MoE operators.
- Derived classes (`AMX_K2_MOE_TP`, `AMX_AWQ_MOE_TP`, etc.) implement quantization-specific methods like `do_gate_up_gemm` and `do_down_gemm`.
- Compile-time dispatch is done through calls to `derived().<method>()`.

### Example: `AMX_K2_MOE_TP`

- Implements K2's native INT4 MoE operator, using group-wise scale quantization ("KGroup").
- Specialized kernels `amx::mat_mul_kgroup` or `amx::vec_mul_kgroup` are dispatched based on sequence length.
- Loads quantized weights and scale parameters from contiguous memory.
- Emits detailed logging and enforces constraints on quantization configuration.

```mermaid
graph TD
    BASE["AMX_MOE_BASE&lt;T, Derived&gt;"]
    K2["AMX_K2_MOE_TP&lt;T&gt;"]
    AWQ["AMX_AWQ_MOE_TP&lt;T&gt;"]
  
    BASE -- "Calls derived().do_gate_up_gemm()" --> K2
    BASE -- "Calls derived().do_down_gemm()" --> AWQ
    K2 -- "Implements AMX KGroup Int4 GEMM" --> GEMM["amx::mat_mul_kgroup / amx::vec_mul_kgroup"]
```

Sources: [kt-kernel/operators/amx/k2-moe.hpp:27-112](), [kt-kernel/operators/amx/moe_base.hpp:25-90]()

---

## Buffer Management

The AMX kernel layer requires specialized buffers for input activations (A), weights (B), and outputs (C).

- **Buffer A (BufferAImpl):** Handles quantization of BF16 inputs to INT8 for AMX, manages scale vectors and blocked memory layout for tiled matrix multiplication.
- **Buffer B (BufferBInt4KGroupImpl):** Manages INT4 weights with group-wise scales. Supports loading packed weights from raw memory buffers.
- **Buffer C (BufferCImpl):** Stores FP32 accumulation results of GEMM.

Buffers enforce 64-byte alignment and block sizes consistent with AMX tile registers for optimal throughput.

Sources: [kt-kernel/operators/amx/la/amx_buffers.hpp:10-115]()

---

## Pybind11 Binding Data Flow (Forward Pass)

The following sequence diagram describes the flow of a forward inference request:

```mermaid
sequenceDiagram
    participant Py as Python AMXMoEWrapper
    participant Ext as kt_kernel_ext C++ bindings
    participant Infer as CPUInfer scheduler
    participant Pool as WorkerPool
    participant MoE as AMX_K2_MOE_TP operator

    Py->>Ext: Call forward_task(ptr_input, ptr_output, expert_ids, weights, qlen, ...)
    Ext-->>Py: Returns (function pointer, args pointer) for async task
    Py->>Infer: Submit task(func_ptr, args)
    Infer->>Pool: Enqueue task on NUMA-aware threadpool
    Pool->>MoE: Invoke forward_binding()
    Note right of MoE: 1. Quantize input (BufferA)\n2. Dispatch GEMM calls\n3. Store output (BufferC)
    MoE-->>Infer: Task complete
    Py->>Infer: Optionally wait and synchronize
```

Sources: [kt-kernel/ext_bindings.cpp:185-220](), [kt-kernel/python/utils/amx.py:543-580]()

---

## Creating a New MoE Operator

To add support for a new MoE operator (e.g., implementing a novel quantization method or optimized kernel):

1. **Implement Kernel Functions:**
   - Create or reuse GEMM kernel implementations adhering to AMX/AVX intrinsics in `operators/amx/la/amx_kernels.hpp`.
   - Implement buffer classes if new data layouts are required.

2. **Define MoE Operator Class:**
   - Create a new header in `operators/amx` (e.g., `new_moe.hpp`).
   - Inherit from `AMX_MOE_BASE<YourKernel, Derived>` and implement:
     - `do_gate_up_gemm()`
     - `do_down_gemm()`
     - `load_weights()`
     - Buffer size calculations as needed.

3. **Add pybind11 Binding:**
   - Register the operator with `bind_moe_module` in `ext_bindings.cpp`.
   - Provide necessary static binding wrappers in the `MOEBindings<T>` template if new methods exist.

4. **Python Wrapper:**
   - Add a Python class in `python/utils/amx.py` that wraps the new C++ operator.
   - Extend `KTMoEWrapper` factory logic in `python/experts.py` to instantiate your new backend when selected by `method`.

5. **Testing and Integration:**
   - Write unit and performance tests as per [Testing Framework](#11.2).
   - Validate correctness against existing baselines.

Sources: [kt-kernel/ext_bindings.cpp:569-585](), [kt-kernel/python/experts.py:95-105](), [kt-kernel/operators/amx/k2-moe.hpp:20-120]()

---

## Summary

This page has presented a comprehensive look at the KTransformers C++ extension development infrastructure:

- The **pybind11 binding layer** serves as a bridge between Python API and high-performance C++ kernels.
- The **CRTP-based MoE operator pattern** enables highly optimized, specialization-friendly kernels without runtime overhead.
- The **buffer system** efficiently manages memory layouts tailored to AMX tile registers and quantization schemes.
- The **task submission framework** (`CPUInfer` + `WorkerPool`) guarantees NUMA-aware parallelism.
- A **clear development path** for introducing new MoE operators.

This architecture facilitates rapid integration of state-of-the-art quantization algorithms and hardware-accelerated kernels while maintaining an extensible Python API for experimenters and deployers.

---

# References and Sources

- `kt-kernel/ext_bindings.cpp:1-740`  
- `kt-kernel/python/experts.py:26-123`  
- `kt-kernel/python/utils/amx.py:139-299`  
- `kt-kernel/operators/amx/k2-moe.hpp:1-112`  
- `kt-kernel/operators/amx/moe_base.hpp:10-90`  
- `kt-kernel/operators/amx/la/amx_buffers.hpp:10-115`  
- `kt-kernel/cpu_backend/cpuinfer.h`  
- `kt-kernel/cpu_backend/worker_pool.h`

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/kt-kernel-tests.yml](.github/workflows/kt-kernel-tests.yml)
- [.gitignore](.gitignore)
- [kt-kernel/examples/bench_moe_amx_int8.py](kt-kernel/examples/bench_moe_amx_int8.py)
- [kt-kernel/examples/test_fp8_moe.py](kt-kernel/examples/test_fp8_moe.py)
- [kt-kernel/pytest.ini](kt-kernel/pytest.ini)
- [kt-kernel/scripts/README.md](kt-kernel/scripts/README.md)
- [kt-kernel/scripts/convert_gpu_weights.py](kt-kernel/scripts/convert_gpu_weights.py)
- [kt-kernel/test/__init__.py](kt-kernel/test/__init__.py)
- [kt-kernel/test/ci/__init__.py](kt-kernel/test/ci/__init__.py)
- [kt-kernel/test/ci/ci_register.py](kt-kernel/test/ci/ci_register.py)
- [kt-kernel/test/ci/ci_utils.py](kt-kernel/test/ci/ci_utils.py)
- [kt-kernel/test/per_commit/__init__.py](kt-kernel/test/per_commit/__init__.py)
- [kt-kernel/test/per_commit/test_amd_placeholder.py](kt-kernel/test/per_commit/test_amd_placeholder.py)
- [kt-kernel/test/per_commit/test_moe_amx_accuracy_int4.py](kt-kernel/test/per_commit/test_moe_amx_accuracy_int4.py)
- [kt-kernel/test/per_commit/test_moe_amx_accuracy_int4_1.py](kt-kernel/test/per_commit/test_moe_amx_accuracy_int4_1.py)
- [kt-kernel/test/per_commit/test_moe_amx_accuracy_int4_1k.py](kt-kernel/test/per_commit/test_moe_amx_accuracy_int4_1k.py)
- [kt-kernel/test/per_commit/test_moe_amx_accuracy_int8.py](kt-kernel/test/per_commit/test_moe_amx_accuracy_int8.py)
- [kt-kernel/test/per_commit/test_moe_amx_bench_int4.py](kt-kernel/test/per_commit/test_moe_amx_bench_int4.py)
- [kt-kernel/test/per_commit/test_moe_amx_bench_int4_1.py](kt-kernel/test/per_commit/test_moe_amx_bench_int4_1.py)
- [kt-kernel/test/per_commit/test_moe_amx_bench_int4_1k.py](kt-kernel/test/per_commit/test_moe_amx_bench_int4_1k.py)
- [kt-kernel/test/per_commit/test_moe_amx_bench_int8.py](kt-kernel/test/per_commit/test_moe_amx_bench_int8.py)
- [kt-kernel/test/run_suite.py](kt-kernel/test/run_suite.py)

</details>



The KTransformers testing framework provides a structured system for validating the correctness and performance of CPU-optimized inference kernels. The framework supports multiple hardware backends (CPU, CUDA, AMD), automated CI/CD integration, and systematic benchmarking of AMX/AVX operations.

For information about the C++ extension development process, see [C++ Extension Development](11.1). For CI/CD pipeline details, see [CI/CD Pipeline](11.3).

## Test Suite Organization

The testing framework is organized into a hierarchical structure with hardware-specific test suites and registration metadata.

```mermaid
graph TB
    subgraph "Test Directory Structure"
        TestRoot["kt-kernel/test/"]
        PerCommit["per_commit/"]
        CIModule["ci/"]
        
        TestRoot --> PerCommit
        TestRoot --> CIModule
        TestRoot --> RunSuite["run_suite.py"]
    end
    
    subgraph "Test Categories"
        BenchTests["Benchmark Tests<br/>test_moe_amx_bench_*.py"]
        AccTests["Accuracy Tests<br/>test_moe_amx_accuracy_*.py"]
    end
    
    subgraph "Quantization Variants"
        INT4["INT4<br/>test_*_int4.py"]
        INT4_1["INT4_1<br/>test_*_int4_1.py"]
        INT4_1K["INT4_1K Group<br/>test_*_int4_1k.py"]
        INT8["INT8<br/>test_*_int8.py"]
        BF16["BF16<br/>test_*_bf16.py"]
    end
    
    subgraph "CI System"
        Register["ci_register.py<br/>Registration decorators"]
        Utils["ci_utils.py<br/>Execution utilities"]
        Registry["CIRegistry<br/>Test metadata"]
    end
    
    PerCommit --> BenchTests
    PerCommit --> AccTests
    
    BenchTests --> INT4
    BenchTests --> INT4_1
    BenchTests --> INT4_1K
    BenchTests --> INT8
    
    AccTests --> INT4
    AccTests --> INT4_1
    AccTests --> INT4_1K
    AccTests --> INT8
    AccTests --> BF16
    
    CIModule --> Register
    CIModule --> Utils
    Register --> Registry
    
    RunSuite --> Register
    RunSuite --> Utils
```

**Test Directory Layout**

| Directory/File | Purpose |
|---------------|---------|
| `kt-kernel/test/per_commit/` | Tests executed on every commit |
| `kt-kernel/test/ci/` | CI registration and execution utilities |
| `kt-kernel/test/run_suite.py` | Main test orchestrator script |
| `test_moe_amx_bench_*.py` | Performance benchmark tests |
| `test_moe_amx_accuracy_*.py` | Numerical accuracy validation tests |

Sources: [kt-kernel/test/run_suite.py:1-73](), [kt-kernel/test/per_commit/test_moe_amx_bench_int4_1k.py:1-10]()

## CI Registration System

The framework uses a registration-based approach to declare test metadata and enable selective test execution based on hardware backends and test suites.

```mermaid
graph LR
    subgraph "Test_File"
        Import["import ci.ci_register"]
        Decorator["register_cpu_ci<br/>est_time=300<br/>suite='default'"]
        TestFunc["@pytest.mark.cpu<br/>test_moe_amx_int4_benchmark"]
    end
    
    subgraph "CI_Registry"
        CollectTests["collect_tests<br/>files: List[str]"]
        CIRegistry["CIRegistry<br/>filename<br/>backend<br/>est_time<br/>suite"]
        HWBackend["HWBackend enum<br/>CPU/CUDA/AMD"]
    end
    
    subgraph "Test_Runner"
        RunSuite["run_suite.py<br/>--hw cpu<br/>--suite default"]
        Filter["_filter_tests<br/>Filter by backend & suite"]
        Execute["run_unittest_files<br/>Execute with timeout"]
    end
    
    Import --> Decorator
    Decorator --> TestFunc
    
    Decorator --> CIRegistry
    CollectTests --> CIRegistry
    CIRegistry --> HWBackend
    
    RunSuite --> CollectTests
    CollectTests --> Filter
    Filter --> Execute
```

**Registration API**

The `register_cpu_ci()` function declares test metadata at module import time:

```python
# From test file
from ci.ci_register import register_cpu_ci

register_cpu_ci(est_time=300, suite="default")
```

**Key Components**

| Class/Function | Purpose | Location |
|---------------|---------|----------|
| `register_cpu_ci()` | Register test for CPU backend with estimated runtime | [kt-kernel/test/per_commit/test_moe_amx_bench_int4_1k.py:22]() |
| `HWBackend` | Enum for hardware backends (CPU, CUDA, AMD) | [kt-kernel/test/run_suite.py:9-13]() |
| `CIRegistry` | Dataclass storing test metadata (filename, backend, est_time, suite) | [kt-kernel/test/run_suite.py:6]() |
| `collect_tests()` | Collect registered tests from Python files | [kt-kernel/test/run_suite.py:38]() |

**Suite Configuration**

The framework supports multiple test suites per hardware backend:

| Backend | Supported Suites |
|---------|-----------------|
| CPU | `default` |
| CUDA | `stage-a-test-1` |
| AMD | `stage-a-test-1` |

Sources: [kt-kernel/test/run_suite.py:15-19](), [kt-kernel/test/per_commit/test_moe_amx_bench_int4_1k.py:17-22]()

## Test Types and Structure

### Benchmark Tests

Benchmark tests measure performance metrics (bandwidth and FLOPS) of AMX/AVX kernel implementations.

```mermaid
graph TD
    subgraph "Benchmark_Test_Workflow"
        Setup["Test Setup<br/>Create kt_kernel_ext.CPUInfer<br/>Initialize MOE layers<br/>Generate test data"]
        WarmUp["Warm-up Phase<br/>1000 iterations<br/>Stabilize caches"]
        Measure["Measurement Phase<br/>2000 iterations<br/>Time with perf_counter"]
        Metrics["Calculate Metrics<br/>Bandwidth GB/s<br/>FLOPS TFLOPS<br/>Time per iteration"]
        Record["Record Results<br/>JSONL format<br/>Git commit info<br/>System info"]
    end
    
    subgraph "System_Metadata"
        GitInfo["get_git_commit<br/>commit hash<br/>commit message<br/>dirty status"]
        SysInfo["get_system_info<br/>CPU model<br/>memory size<br/>core count<br/>socket count"]
    end
    
    Setup --> WarmUp
    WarmUp --> Measure
    Measure --> Metrics
    Metrics --> GitInfo
    Metrics --> SysInfo
    GitInfo --> Record
    SysInfo --> Record
```

**Benchmark Test Structure**

Each benchmark test follows this pattern:

1. **Configuration** ([kt-kernel/test/per_commit/test_moe_amx_bench_int4_1k.py:37-55]()):
   - Test parameters (expert_num, hidden_size, intermediate_size, qlen)
   - Worker configuration (subpool_count, NUMA mapping, thread count)

2. **CPUInfer Initialization** ([kt-kernel/test/per_commit/test_moe_amx_bench_int4_1k.py:152-158]()):
   - Create `kt_kernel_ext.WorkerPoolConfig` with NUMA-aware settings
   - Initialize `kt_kernel_ext.CPUInfer` thread pool

3. **MOE Layer Setup** ([kt-kernel/test/per_commit/test_moe_amx_bench_int4_1k.py:163-198]()):
   - Create random weight tensors (gate_proj, up_proj, down_proj)
   - Configure `kt_kernel_ext.moe.MOEConfig` with quantization settings
   - Initialize specific MOE variant (e.g., `kt_kernel_ext.moe.AMXInt4_1KGroup_MOE`)
   - Load weights via `load_weights_task()`

4. **Warm-up Phase** ([kt-kernel/test/per_commit/test_moe_amx_bench_int4_1k.py:219-233]()):
   - Execute 1000 iterations to stabilize CPU caches and branch predictors

5. **Measurement Phase** ([kt-kernel/test/per_commit/test_moe_amx_bench_int4_1k.py:235-251]()):
   - Execute 2000 timed iterations using `time.perf_counter()`

6. **Metrics Calculation** ([kt-kernel/test/per_commit/test_moe_amx_bench_int4_1k.py:254-269]()):
   - Bandwidth: `(hidden_size * intermediate_size * 3 * num_experts_per_tok * cache_factor * bytes_per_elem * iterations) / time / 1e9` GB/s
   - FLOPS: `(hidden_size * intermediate_size * qlen * 3 * num_experts_per_tok * 2 * iterations) / time / 1e12` TFLOPS

7. **Results Recording** ([kt-kernel/test/per_commit/test_moe_amx_bench_int4_1k.py:278-305]()):
   - Append JSONL entry with metrics, test parameters, git commit, system info

**Quantization Variants**

| Variant | Bytes/Element | Class Name | Accuracy Threshold |
|---------|--------------|------------|-------------------|
| INT8 | 1.0 | `kt_kernel_ext.moe.AMXInt8_MOE` | < 0.05 |
| INT4 | 0.5 | `kt_kernel_ext.moe.AMXInt4_MOE` | < 0.35 |
| INT4_1 | 0.5 | `kt_kernel_ext.moe.AMXInt4_1_MOE` | < 0.35 |
| INT4_1K | 0.5 | `kt_kernel_ext.moe.AMXInt4_1KGroup_MOE` | < 0.35 |

Sources: [kt-kernel/test/per_commit/test_moe_amx_bench_int4_1k.py:37-305](), [kt-kernel/test/per_commit/test_moe_amx_bench_int8.py:143-144]()

### Accuracy Tests

Accuracy tests validate kernel outputs against PyTorch reference implementations using relative error metrics.

```mermaid
graph TB
    subgraph "Accuracy_Test_Workflow"
        Setup["Test Setup<br/>Initialize CPUInfer<br/>Create MOE layer<br/>Load weights"]
        GenData["Generate Test Data<br/>Random expert_ids<br/>Random weights<br/>Random input tensors"]
        RunKernel["Execute Kernel<br/>forward_task<br/>CPUInfer.sync"]
        RunRef["PyTorch Reference<br/>moe_torch<br/>mlp_torch<br/>act_fn"]
        Compare["Calculate Diff<br/>mean(abs(output - t_output))<br/>/ mean(abs(t_output))"]
        Assert["Assert Threshold<br/>INT8: diff < 0.05<br/>INT4: diff < 0.35"]
    end
    
    subgraph "Reference_Implementation"
        MoETorch["moe_torch<br/>Token routing<br/>Expert assignment<br/>Weighted aggregation"]
        MLPTorch["mlp_torch<br/>gate_proj matmul<br/>up_proj matmul<br/>down_proj matmul"]
        ActFn["act_fn<br/>SwiGLU activation<br/>x / (1 + exp(-x))"]
        
        MoETorch --> MLPTorch
        MLPTorch --> ActFn
    end
    
    Setup --> GenData
    GenData --> RunKernel
    GenData --> RunRef
    RunKernel --> Compare
    RunRef --> Compare
    Compare --> Assert
    
    RunRef -.-> MoETorch
```

**PyTorch Reference Implementation**

The reference implementation provides ground truth for accuracy validation:

**Activation Function** ([kt-kernel/test/per_commit/test_moe_amx_accuracy_int8.py:42-44]()):
```python
def act_fn(x):
    """Activation function for MoE."""
    return x / (1.0 + torch.exp(-x))
```

**MLP Reference** ([kt-kernel/test/per_commit/test_moe_amx_accuracy_int8.py:47-53]()):
```python
def mlp_torch(input, gate_proj, up_proj, down_proj):
    """PyTorch reference implementation of MLP."""
    gate_buf = torch.mm(input, gate_proj.t())
    up_buf = torch.mm(input, up_proj.t())
    intermediate = act_fn(gate_buf) * up_buf
    ret = torch.mm(intermediate, down_proj.t())
    return ret
```

**MoE Reference** ([kt-kernel/test/per_commit/test_moe_amx_accuracy_int8.py:56-88]()):
The `moe_torch()` function implements:
1. Token-to-expert assignment via scatter operation.
2. Expert workload calculation (`tokens_per_expert`).
3. Token sorting by expert ID.
4. Per-expert MLP computation.
5. Output reordering and weighted aggregation.

**Accuracy Validation Flow**

1. **Generate Random Test Data** ([kt-kernel/test/per_commit/test_moe_amx_accuracy_int8.py:147-155]()):
   - Expert IDs: Random permutations per token.
   - Weights: Random float32 values.
   - Input: Random bfloat16 tensors scaled by 1/100.

2. **Execute Optimized Kernel** ([kt-kernel/test/per_commit/test_moe_amx_accuracy_int8.py:157-169]()):
   - Submit `forward_task()` to `kt_kernel_ext.CPUInfer`.
   - Synchronize to wait for completion.

3. **Execute Reference Implementation** ([kt-kernel/test/per_commit/test_moe_amx_accuracy_int8.py:172]()):
   - Call `moe_torch()` with same inputs.

4. **Calculate Relative Difference** ([kt-kernel/test/per_commit/test_moe_amx_accuracy_int8.py:175]()):
   - `diff = torch.mean(torch.abs(output - t_output)) / torch.mean(torch.abs(t_output))`

5. **Assert Threshold** ([kt-kernel/test/per_commit/test_moe_amx_accuracy_int8.py:179]()):
   - INT8: `diff < 0.05` (5% relative error).
   - INT4/INT4_1/INT4_1K: `diff < 0.35` (35% relative error).

Sources: [kt-kernel/test/per_commit/test_moe_amx_accuracy_int8.py:42-179](), [kt-kernel/test/per_commit/test_moe_amx_accuracy_int4.py:92-181]()

## Test Execution Framework

The test execution framework provides command-line orchestration, timeout management, and error handling.

```mermaid
graph TB
    subgraph "Command_Line_Interface"
        CLI["run_suite.py<br/>--hw cpu/cuda/amd<br/>--suite default"]
        Parse["argparse<br/>Validate args"]
    end
    
    subgraph "Test_Collection"
        Glob["glob.glob<br/>per_commit/**/*.py"]
        Filter["_filter_tests<br/>by backend & suite"]
        Map["Create TestFile objects<br/>filename, est_time"]
    end
    
    subgraph "Test_Execution"
        Runner["run_unittest_files<br/>timeout_per_file=1200<br/>continue_on_error=False"]
        Subprocess["Execute pytest<br/>per test file"]
        Monitor["Monitor timeout<br/>Kill if exceeded"]
        ExitCode["Return exit code<br/>0: success<br/>-1: failure"]
    end
    
    CLI --> Parse
    Parse --> Glob
    Glob --> Filter
    Filter --> Map
    Map --> Runner
    Runner --> Subprocess
    Subprocess --> Monitor
    Monitor --> ExitCode
```

**Test Runner Implementation**

**Main Entry Point** ([kt-kernel/test/run_suite.py:48-68]()):
```python
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--hw", type=str, choices=["cpu", "cuda", "amd"], 
                        required=True)
    parser.add_argument("--suite", type=str, required=True)
    args = parser.parse_args()
    hw = HW_MAPPING[args.hw]
    exit_code = run_per_commit(hw, args.suite)
    sys.exit(0 if exit_code == 0 else 1)
```

**Test Collection and Filtering** ([kt-kernel/test/run_suite.py:34-45]()):
```python
def run_per_commit(hw: HWBackend, suite: str):
    files = glob.glob("per_commit/**/*.py", recursive=True)
    files = [f for f in files if not f.endswith("__init__.py")]
    ci_tests = _filter_tests(collect_tests(files), hw, suite)
    test_files = [TestFile(t.filename, t.est_time) for t in ci_tests]
    
    return run_unittest_files(
        test_files,
        timeout_per_file=1200,
        continue_on_error=False,
    )
```

**Filter Logic** ([kt-kernel/test/run_suite.py:22-31]()):
- Filter by `HWBackend` (CPU/CUDA/AMD).
- Filter by suite name (must be in `LABEL_MAPPING`).
- Validate suite assignment for backend.

**Dependency Management**

Tests use a common pattern for handling missing dependencies ([kt-kernel/test/per_commit/test_moe_amx_bench_int4_1k.py:24-35]()):

```python
try:
    import torch
    import kt_kernel
    kt_kernel_ext = kt_kernel.kt_kernel_ext
    from tqdm import tqdm
    HAS_DEPS = True
except ImportError as e:
    HAS_DEPS = False
    import_error = str(e)

@pytest.mark.cpu
def test_moe_amx_int4_1k_benchmark():
    if not HAS_DEPS:
        pytest.skip(f"Dependencies not available: {import_error}")
    # ... test implementation
```

**Standalone Execution**

Each test file supports standalone execution ([kt-kernel/test/per_commit/test_moe_amx_bench_int4_1k.py:308-329]()):

```python
def run_all_tests():
    """Run all tests in this file (for standalone execution)."""
    if not HAS_DEPS:
        print(f"Dependencies not available: {import_error}")
        return
    
    try:
        print("Running AMX MOE INT4 1K Group benchmark test...")
        test_moe_amx_int4_1k_benchmark()
        print("All tests passed!")
    except Exception as e:
        print(f"Test failed: {e}")
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    run_all_tests()
```

Sources: [kt-kernel/test/run_suite.py:1-73](), [kt-kernel/test/per_commit/test_moe_amx_bench_int4_1k.py:308-329]()

## GitHub Actions Integration

The CI/CD pipeline automates test execution on pull requests with hardware-specific runners.

```mermaid
graph TB
    subgraph "Workflow_Triggers"
        PR["Pull Request<br/>branches: main, develop<br/>types: synchronize, labeled"]
        Manual["workflow_dispatch<br/>Manual trigger"]
    end
    
    subgraph "Validation_Gates"
        CheckLabel["Check 'run-ci' label<br/>Fail if missing"]
        CheckDraft["Check draft status<br/>Fail if draft"]
        CheckChanges["dorny/paths-filter<br/>Detect kt-kernel changes"]
    end
    
    subgraph "Test_Execution"
        Runner["runs-on: kt-cpu<br/>Self-hosted runner"]
        Checkout["Checkout code<br/>with submodules"]
        Install["Install KT-Kernel<br/>bash install.sh build"]
        RunTests["python3 run_suite.py<br/>--hw cpu --suite default<br/>timeout: 60min"]
    end
    
    subgraph "Result_Collection"
        CheckStatus["Check all job statuses<br/>via needs context"]
        Finish["pr-test-kt-kernel-finish<br/>Report final status"]
    end
    
    PR --> CheckLabel
    Manual --> CheckLabel
    CheckLabel --> CheckDraft
    CheckDraft --> CheckChanges
    CheckChanges --> Runner
    Runner --> Checkout
    Checkout --> Install
    Install --> RunTests
    RunTests --> CheckStatus
    CheckStatus --> Finish
```

**Workflow Configuration**

The workflow is defined in `.github/workflows/kt-kernel-tests.yml`.

**Trigger Conditions** ([.github/workflows/kt-kernel-tests.yml:3-14]()):
- Pull requests to `main` or `develop` branches.
- Manual dispatch via GitHub UI.
- Concurrency control: cancel in-progress runs for same PR.

**Validation Gates** ([.github/workflows/kt-kernel-tests.yml:17-45]()):

| Gate | Purpose | Failure Action |
|------|---------|---------------|
| `run-ci` label | Prevent accidental CI runs | Fail workflow |
| Draft status | Skip CI for draft PRs | Fail workflow |
| File changes | Detect `kt-kernel/**` modifications | Skip if unchanged |

**Job: per-commit-kt-kernel-cpu** ([.github/workflows/kt-kernel-tests.yml:47-73]()):
- **Runner**: `runs-on: kt-cpu` (self-hosted runner with AMX support).
- **Installation**: Executes `bash install.sh build`.
- **Execution**: Runs `run_suite.py --hw cpu --suite default`.

Sources: [.github/workflows/kt-kernel-tests.yml:1-105]()

## Writing New Tests

### Benchmark Test Template

1. **Create Test File**: `kt-kernel/test/per_commit/test_moe_amx_bench_<variant>.py`
2. **Register and Import**:
   ```python
   from ci.ci_register import register_cpu_ci
   register_cpu_ci(est_time=300, suite="default")
   ```
3. **Initialize CPUInfer**:
   ```python
   worker_config = kt_kernel_ext.WorkerPoolConfig()
   CPUInfer = kt_kernel_ext.CPUInfer(worker_config)
   ```
4. **Implement Helper Functions**: `get_git_commit()`, `get_system_info()`, `record_results()`.

### Accuracy Test Template

1. **Create Test File**: `kt-kernel/test/per_commit/test_moe_amx_accuracy_<variant>.py`
2. **Register**: `register_cpu_ci(est_time=120, suite="default")`.
3. **Implement PyTorch Reference**: `moe_torch()`, `mlp_torch()`, `act_fn()`.
4. **Define Accuracy Threshold**: 
   - INT8: `diff < 0.05` ([kt-kernel/test/per_commit/test_moe_amx_accuracy_int8.py:179]())
   - INT4: `diff < 0.35` ([kt-kernel/test/per_commit/test_moe_amx_accuracy_int4.py:181]())

Sources: [kt-kernel/test/per_commit/test_moe_amx_bench_int4_1k.py:1-329](), [kt-kernel/test/per_commit/test_moe_amx_accuracy_int8.py:1-204]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/book-ci.yml](.github/workflows/book-ci.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [.github/workflows/release-fake-tag.yml](.github/workflows/release-fake-tag.yml)
- [.github/workflows/release-pypi.yml](.github/workflows/release-pypi.yml)
- [book.toml](book.toml)
- [doc/basic/note1.md](doc/basic/note1.md)
- [doc/basic/note2.md](doc/basic/note2.md)
- [doc/en/V3-success.md](doc/en/V3-success.md)
- [kt-kernel/CMakeLists.txt](kt-kernel/CMakeLists.txt)
- [kt-kernel/README.md](kt-kernel/README.md)
- [kt-kernel/README_zh.md](kt-kernel/README_zh.md)
- [kt-kernel/install.sh](kt-kernel/install.sh)
- [kt-kernel/setup.py](kt-kernel/setup.py)

</details>



## Purpose and Scope

This document describes the automated Continuous Integration and Continuous Deployment (CI/CD) pipeline for KTransformers. The pipeline handles building, testing, and distributing both Python wheels (`kt-kernel` and `sglang-kt` packages) and Docker images across multiple CPU architectures and configurations. 

The system is designed to produce "fat wheels" that include multiple optimized CPU variants (AMX, AVX512, AVX2) and statically linked CUDA runtimes to ensure maximum compatibility across different Linux environments without requiring local compilation by the end user.

---

## GitHub Actions Workflow Overview

The CI/CD pipeline consists of several primary GitHub Actions workflows that automate releases, submodule synchronization, and container builds.

### Workflow Trigger Flow

```mermaid
graph TD
    ["version.py modified<br/>(push to main)"] -- "Triggers" --> [".github/workflows/release-pypi.yml"]
    ["version.py modified<br/>(push to main)"] -- "Triggers" --> [".github/workflows/release-fake-tag.yml"]
    
    [".github/workflows/release-fake-tag.yml"] -- "Action" --> ["Create git tag v{version}"]
    ["Create git tag v{version}"] -- "Action" --> ["Push tag to GitHub"]
    
    ["GitHub Release<br/>(published)"] -- "Triggers" --> [".github/workflows/docker-image.yml"]
    ["workflow_dispatch<br/>(manual trigger)"] -- "Triggers" --> [".github/workflows/docker-image.yml"]
    ["workflow_dispatch<br/>(manual trigger)"] -- "Triggers" --> [".github/workflows/release-pypi.yml"]
    
    [".github/workflows/release-pypi.yml"] -- "Job 1" --> ["build-and-publish-sglang-kt"]
    ["build-and-publish-sglang-kt"] -- "Job 2" --> ["build-kt-kernel"]
    ["build-kt-kernel"] -- "Job 3" --> ["publish-pypi"]
    
    [".github/workflows/docker-image.yml"] -- "Job 1" --> ["test"]
    ["test"] -- "Job 2" --> ["build-and-push"]
    
    ["publish-pypi"] -- "Output" --> ["PyPI Repository<br/>pypi.org/project/kt-kernel"]
    ["build-and-push"] -- "Output" --> ["DockerHub Repository<br/>ktransformers"]
```

**Sources:** [.github/workflows/release-pypi.yml:1-180](), [.github/workflows/docker-image.yml:1-34]()

---

## PyPI Release Workflow

The `release-pypi.yml` workflow builds multi-variant Python wheels for the `kt-kernel` package and the specialized `sglang-kt` fork, publishing them to PyPI.

### Workflow Configuration

| Workflow Component | Value |
|--------------|-------------------|
| **Triggers** | `push` to `main` (when `version.py` changes), `workflow_dispatch` [[.github/workflows/release-pypi.yml:3-10]()] |
| **Runner** | `[self-hosted, linux, x64, gpu]` [[.github/workflows/release-pypi.yml:78-78]()] |
| **Python Versions** | 3.11, 3.12 [[.github/workflows/release-pypi.yml:82-82]()] |
| **Environment** | `prod` (for OIDC publishing) [[.github/workflows/release-pypi.yml:29-29]()] |

### SGLang-KT Build Process
Before `kt-kernel` is published, the workflow builds `sglang-kt` from the `third_party/sglang/python` directory [[.github/workflows/release-pypi.yml:51-51]()]. It synchronizes the version with the main KTransformers version by reading `version.py` [[.github/workflows/release-pypi.yml:53-54]()].

### Multi-Variant Wheel Build Process

The `kt-kernel` build process creates wheels containing **6 progressive CPU variants** in a single package, allowing automatic runtime selection.

```mermaid
graph TB
    subgraph "Build Environment"
        ["Checkout repository<br/>actions/checkout@v4"] -- "recursive" --> ["Setup Python"]
        ["Setup Python"] --> ["Install dependencies<br/>cmake, libhwloc-dev, pkg-config"]
    end
    
    subgraph "kt-kernel/setup.py Driving CMake"
        ["Environment Variables"] -- "CPUINFER_BUILD_ALL_VARIANTS=1" --> ["CMakeBuild.run()"]
        ["Environment Variables"] -- "CPUINFER_USE_CUDA=1" --> ["CMakeBuild.run()"]
        ["Environment Variables"] -- "CPUINFER_CUDA_STATIC_RUNTIME=1" --> ["CMakeBuild.run()"]
    end
    
    subgraph "Compilation Outputs"
        ["CMakeBuild.run()"] --> ["_kt_kernel_ext_amx.so"]
        ["CMakeBuild.run()"] --> ["_kt_kernel_ext_avx512_bf16.so"]
        ["CMakeBuild.run()"] --> ["_kt_kernel_ext_avx512_vbmi.so"]
        ["CMakeBuild.run()"] --> ["_kt_kernel_ext_avx512_vnni.so"]
        ["CMakeBuild.run()"] --> ["_kt_kernel_ext_avx512_base.so"]
        ["CMakeBuild.run()"] --> ["_kt_kernel_ext_avx2.so"]
    end
    
    subgraph "Post-Processing"
        ["Repair wheel<br/>auditwheel repair"] -- "--plat manylinux_2_17_x86_64" --> ["Final Wheel Artifact"]
    end
```

**Sources:** [.github/workflows/release-pypi.yml:76-170](), [kt-kernel/setup.py:10-48](), [kt-kernel/README.md:110-122]()

### CPU Variant Selection Logic

The wheel includes 6 optimized variants that are **automatically selected at runtime** based on the host CPU capabilities detected by `kt_kernel`.

| Variant | Target CPUs | Performance | Selection Trigger |
|---------|-------------|-------------|-------------------|
| **AMX** | Intel Sapphire Rapids+ (2023+) | ⚡⚡⚡ Best | AMX instructions detected |
| **AVX512+BF16** | Ice Lake server, Zen 4+ (2021+) | ⚡⚡⚡ Excellent | AVX512 + BF16 detected |
| **AVX512+VBMI** | Ice Lake client (2019+) | ⚡⚡ Great | AVX512 + VBMI detected |
| **AVX512+VNNI** | Cascade Lake+ (2019+) | ⚡⚡ Great | AVX512 + VNNI detected |
| **AVX512 Base** | Skylake-X+ (2017+) | ⚡⚡ Good | AVX512 base detected |
| **AVX2** | Haswell+ (2013+), AMD Zen+ | ⚡ Good | Fallback for maximum compatibility |

**Sources:** [kt-kernel/README.md:112-121](), [kt-kernel/setup.py:153-169]()

---

## Docker Image Build Workflow

The `docker-image.yml` workflow builds and publishes Docker images to DockerHub. It supports custom CUDA versions and mirror settings.

### Docker Build Configuration

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `cuda_version` | `12.8.1` | Target CUDA version for the image [[.github/workflows/docker-image.yml:16]()] |
| `ubuntu_mirror` | `0` | Toggle for using Tsinghua Ubuntu mirror (0/1) [[.github/workflows/docker-image.yml:26]()] |
| `DOCKERHUB_REPO` | `kvcache-ai/ktransformers` | Target repository [[.github/workflows/docker-image.yml:33]()] |

### Build and Push Strategy
The workflow executes a build script `push-to-dockerhub.sh` located in the `docker` directory [[.github/workflows/docker-image.yml:136]()]. 
1. **Testing**: Before building for push, it runs a test build using `docker/Dockerfile` [[.github/workflows/docker-image.yml:45]()].
2. **Multi-Variant Support**: The images are built to support the same multi-variant CPU features as the wheels.
3. **Simplified Tagging**: Optionally pushes a simplified tag like `v0.2.0-cu121` alongside the full timestamped tag [[.github/workflows/docker-image.yml:116-118]()].

---

## Build System Integration

### Runtime CPU Variant Selection

The `kt-kernel` package implements automatic variant selection at import time. This is verified during the CI process to ensure the wheel contains all necessary shared objects. End-users can override this via the `KT_KERNEL_CPU_VARIANT` environment variable [[kt-kernel/README.md:143]()].

```mermaid
graph TD
    subgraph "Import Time"
        ["import kt_kernel"] -- "Triggers" --> ["detect_cpu_info()"]
    end
    
    subgraph "CPU Detection Logic"
        ["detect_cpu_info()"] -- "Check Flags" --> ["AMX detected?"]
        ["AMX detected?"] -- "Yes" --> ["Load _kt_kernel_ext_amx"]
        ["AMX detected?"] -- "No" --> ["AVX512 detected?"]
        ["AVX512 detected?"] -- "Yes" --> ["Check BF16/VBMI/VNNI"]
        ["AVX512 detected?"] -- "No" --> ["Fallback to AVX2"]
    end
    
    subgraph "Validation"
        ["Load Variant"] -- "Verify" --> ["kt_kernel.__cpu_variant__"]
    end
```

**Sources:** [kt-kernel/README.md:124-148](), [kt-kernel/setup.py:153-190]()

---

## Verification and Quality Gates

### CI Verification Steps
The project uses a set of automated checks in `release-pypi.yml` to ensure package integrity:

1. **Static Linking Check**: Verifies that the wheel does not depend on `libcudart.so` by using `ldd` on the extracted `.so` files [[.github/workflows/release-pypi.yml:151-159]()].
2. **Variant Existence**: Checks the wheel contents using `python -m zipfile -l` for the presence of AMX, AVX512, and AVX2 `.so` variants [[.github/workflows/release-pypi.yml:144-149]()].
3. **CUDA Functionality**: Installs the wheel and verifies that `submit_with_cuda_stream` is present in the `kt_kernel_ext.CPUInfer` class [[.github/workflows/release-pypi.yml:135-142]()].
4. **Manylinux Repair**: Uses `auditwheel` to ensure compatibility with `manylinux_2_17_x86_64` and excludes `libcuda.so.1` from being bundled [[.github/workflows/release-pypi.yml:161-170]()].

**Sources:** [.github/workflows/release-pypi.yml:124-170](), [kt-kernel/README.md:123-138]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/-bug-.yaml](.github/ISSUE_TEMPLATE/-bug-.yaml)
- [.github/ISSUE_TEMPLATE/-feature-.yaml](.github/ISSUE_TEMPLATE/-feature-.yaml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/SECURITY.md](.github/SECURITY.md)
- [LICENSE](LICENSE)
- [kt-kernel/.githooks/pre-commit](kt-kernel/.githooks/pre-commit)
- [kt-kernel/cpu_backend/shared_mem_buffer.cpp](kt-kernel/cpu_backend/shared_mem_buffer.cpp)
- [kt-kernel/examples/repro_llamafile_re.py](kt-kernel/examples/repro_llamafile_re.py)
- [kt-kernel/scripts/convert_kimi_k2_fp8_to_bf16_cpu.py](kt-kernel/scripts/convert_kimi_k2_fp8_to_bf16_cpu.py)
- [kt-kernel/scripts/convert_moe_to_bf16.py](kt-kernel/scripts/convert_moe_to_bf16.py)
- [kt-kernel/scripts/install-git-hooks.sh](kt-kernel/scripts/install-git-hooks.sh)

</details>



This document provides guidelines for contributing to KTransformers, including development setup, coding standards, pull request workflow, and review processes. KTransformers is an open-source framework focused on efficient CPU-GPU heterogeneous inference and fine-tuning for large language models.

## Purpose and Scope

Contributions are welcome from the community in the following areas:
- **Core Framework**: Improvements to `kt-kernel` (inference) and `kt-sft` (fine-tuning) modules.
- **Hardware Acceleration**: New CPU/GPU kernels (AMX, AVX512, llamafile integration) and optimizations.
- **Model Support**: Adding support for new LLM architectures via YAML rules or custom operators.
- **Documentation**: Tutorials, guides, and API documentation.
- **Bug Fixes**: Addressing issues and improving stability.

## Development Environment Setup

### Prerequisites
- **Python**: 3.8 or higher.
- **C++ Compiler**: GCC 9+ or Clang 10+ with C++17 support.
- **Build Tools**: CMake 3.18+, Make.
- **CUDA Toolkit**: 11.8+ or 12.1+ (for GPU support).
- **Git**: With submodule support.

### Initial Setup
```bash
# Clone repository with submodules
git clone https://github.com/kvcache-ai/ktransformers.git
cd ktransformers
git submodule init
git submodule update

# Create development environment
conda create -n ktransformers-dev python=3.11
conda activate ktransformers-dev

# Install development dependencies
pip install -r requirements.txt

# Install Git Hooks for automated formatting
./kt-kernel/scripts/install-git-hooks.sh
```

### Git Hooks and Formatting
KTransformers uses automated hooks to ensure code quality. The script `kt-kernel/scripts/install-git-hooks.sh` sets up symlinks from `kt-kernel/.githooks` to the local `.git/hooks` directory [kt-kernel/scripts/install-git-hooks.sh:1-58]().

The `pre-commit` hook automatically runs:
- **Black**: For Python code formatting [kt-kernel/.githooks/pre-commit:59-62]().
- **Clang-format**: For C/C++ files (`.c`, `.cc`, `.cpp`, `.h`, `.hpp`, `.cu`, etc.) [kt-kernel/.githooks/pre-commit:51-56]().

If formatting changes are detected, the hook will stage them and abort the commit so the user can review the changes [kt-kernel/.githooks/pre-commit:66-71]().

**Development Setup and Build Flow**

```mermaid
graph TB
    subgraph "Repository_Structure"
        Repo["ktransformers/"]
        KTKernel["kt-kernel/"]
        KTSFT["kt-sft/"]
    end
    
    subgraph "Environment_Config"
        HookScript["kt-kernel/scripts/install-git-hooks.sh"]
        PreCommit["kt-kernel/.githooks/pre-commit"]
    end
    
    subgraph "Build_System"
        EnvSetup["conda create -n ktransformers-dev<br/>pip install requirements"]
        BuildKTK["cd kt-kernel<br/>make dev_install"]
        BuildMulti["export CPUINFER_BUILD_ALL_VARIANTS=1<br/>make dev_install"]
    end
    
    subgraph "Build_Artifacts"
        KTExt["_kt_kernel_ext.so<br/>_kt_kernel_ext_amx.so<br/>_kt_kernel_ext_avx512.so"]
        Wheel["ktransformers-X.Y.Z.whl"]
    end
    
    HookScript --> PreCommit
    EnvSetup --> BuildKTK
    EnvSetup --> BuildMulti
    
    BuildKTK --> KTExt
    BuildMulti --> KTExt
    KTExt --> Wheel
```

Sources: [kt-kernel/scripts/install-git-hooks.sh:1-58](), [kt-kernel/.githooks/pre-commit:1-75](), [.github/PULL_REQUEST_TEMPLATE.md:7-8]().

## Project Structure and Code Organization

### Module Architecture

**Code Architecture with Concrete Classes**

```mermaid
graph TB
    subgraph "Python_Operators"
        KTransformersExperts["ktransformers.operators.experts.KTransformersExperts"]
        KDeepseekV2Attention["ktransformers.operators.attention.KDeepseekV2Attention"]
        KTransformersLinear["ktransformers.operators.linear.KTransformersLinear"]
    end
    
    subgraph "CPP_Extension"
        KTMoEWrapper["KTMoEWrapper<br/>(kt_kernel/kt_kernel_ext/ext_bindings.cpp)"]
        CPUInfer["CPUInfer<br/>(kt_kernel/cpu_backend/cpuinfer.cpp)"]
        SharedMemBuffer["SharedMemBuffer<br/>(kt_kernel/cpu_backend/shared_mem_buffer.cpp)"]
    end
    
    subgraph "Memory_Management"
        MemoryRequest["MemoryRequest"]
        SharedMemBufferNuma["SharedMemBufferNuma"]
    end
    
    subgraph "Model_Injection"
        YAMLRules["optimize_rules/*.yaml"]
        InjectionEngine["ktransformers.optimize.optimize.optimize_and_load_gguf"]
    end
    
    KTransformersExperts --> KTMoEWrapper
    KTMoEWrapper --> CPUInfer
    CPUInfer --> SharedMemBuffer
    SharedMemBufferNuma --> SharedMemBuffer
    MemoryRequest --> SharedMemBuffer
    
    YAMLRules --> InjectionEngine
    InjectionEngine --> KTransformersExperts
```

Sources: [kt-kernel/cpu_backend/shared_mem_buffer.cpp:17-85](), [kt-kernel/examples/repro_llamafile_re.py:96-109](), `ktransformers/operators/`, `kt-kernel/kt_kernel_ext/`.

## Contributing Workflow

### Fork and Branch Strategy
1. **Fork the repository** on GitHub.
2. **Clone your fork** locally and add the upstream remote: `git remote add upstream https://github.com/kvcache-ai/ktransformers.git`.
3. **Create a feature branch**: `git checkout -b feature/my-new-feature`.
4. **Make changes and commit**: Use descriptive commit messages.
5. **Rebase on upstream**: `git fetch upstream && git rebase upstream/main`.
6. **Push and Open PR**: Push to your fork and open a Pull Request against the `main` branch.

### PR Requirements
Before submitting a PR, ensure you have completed the checklist in the PR template [.github/PULL_REQUEST_TEMPLATE.md:1-8]():
- Read the contributor guidelines.
- Wrote new necessary tests.
- Linked the PR to a relevant issue (e.g., `Fixes # (issue)` [.github/PULL_REQUEST_TEMPLATE.md:3-3]()).

### Testing and Validation
For kernel-level changes, contributors should use reproduction scripts to validate stability. For example, `kt-kernel/examples/repro_llamafile_re.py` is used to catch intermittent `RuntimeError` issues in the `LLAMAFILE` backend by running high-iteration stress tests [kt-kernel/examples/repro_llamafile_re.py:1-31]().

Key validation steps in the repro script:
- Initialize `KTMoEWrapper` with specific hardware parameters (threads, threadpools, etc.) [kt-kernel/examples/repro_llamafile_re.py:96-109]().
- Run a warmup iteration [kt-kernel/examples/repro_llamafile_re.py:128-132]().
- Execute a main loop with `submit_forward` and `sync_forward` to test async stream integration [kt-kernel/examples/repro_llamafile_re.py:135-160]().

## Coding Standards

### Python Standards
- Follow PEP 8.
- Use type hints for all public function signatures.
- Document classes and methods using Google-style docstrings.
- **Naming**: `PascalCase` for classes, `snake_case` for functions/variables.

### C++ Standards
- Use 2 spaces for indentation (enforced by `clang-format`).
- Use `snake_case` for functions, `PascalCase` for classes.
- Use `SharedMemBuffer` and `MemoryRequest` for NUMA-aware memory allocation [kt-kernel/cpu_backend/shared_mem_buffer.cpp:49-85]().
- Ensure all new C++ functionality is bound via `pybind11` in `ext_bindings.cpp`.

## Issue Reporting

When reporting bugs or requesting features, use the provided GitHub templates:
- **Bug Reports**: Include system info (output of `lscpu`, `nvidia-smi`), reproduction steps, and stack traces [.github/ISSUE_TEMPLATE/-bug-.yaml:23-43]().
- **Feature Requests**: Provide a clear description of the proposed feature and mention if a PR is already in progress [.github/ISSUE_TEMPLATE/-feature-.yaml:23-41]().

## Code of Conduct

All contributors are expected to uphold the **Contributor Covenant Code of Conduct**, which pledges a harassment-free experience for everyone [.github/CODE_OF_CONDUCT.md:2-8](). Unacceptable behavior includes trolling, personal attacks, or sexualized language [.github/CODE_OF_CONDUCT.md:20-27](). Violations can result in warnings or bans [.github/CODE_OF_CONDUCT.md:48-70]().

## Security

To report security vulnerabilities, do not open a public issue. Use the GitHub Security Advisory ["Report a Vulnerability"](https://github.com/kvcache-ai/ktransformers/security/advisories/new) tab [.github/SECURITY.md:1-3]().

## License

By contributing to KTransformers, you agree that your contributions will be licensed under the **Apache License, Version 2.0** [LICENSE:1-3]().

Sources: [LICENSE:1-130](), [kt-kernel/scripts/install-git-hooks.sh:1-58](), [kt-kernel/.githooks/pre-commit:1-75](), [.github/ISSUE_TEMPLATE/-bug-.yaml:1-55](), [.github/ISSUE_TEMPLATE/-feature-.yaml:1-41](), [.github/CODE_OF_CONDUCT.md:1-85](), [.github/PULL_REQUEST_TEMPLATE.md:1-8](), [.github/SECURITY.md:1-7](), [kt-kernel/cpu_backend/shared_mem_buffer.cpp:1-86](), [kt-kernel/examples/repro_llamafile_re.py:1-169]().

---

# Page: API and Usage Examples

# API and Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-pypi.yml](.github/workflows/release-pypi.yml)
- [doc/en/balance-serve.md](doc/en/balance-serve.md)
- [doc/en/fp8_kernel.md](doc/en/fp8_kernel.md)
- [doc/en/install.md](doc/en/install.md)
- [doc/en/llama4.md](doc/en/llama4.md)
- [doc/zh/DeepseekR1_V3_tutorial_zh.md](doc/zh/DeepseekR1_V3_tutorial_zh.md)
- [kt-kernel/CMakeLists.txt](kt-kernel/CMakeLists.txt)
- [kt-kernel/README.md](kt-kernel/README.md)
- [kt-kernel/README_zh.md](kt-kernel/README_zh.md)
- [kt-kernel/install.sh](kt-kernel/install.sh)
- [kt-kernel/setup.py](kt-kernel/setup.py)

</details>



This page provides practical examples demonstrating common use cases for KTransformers. It covers both basic testing scenarios and production deployment patterns, with concrete command-line examples and configuration guidance.

For detailed step-by-step tutorials on specific deployment scenarios, see:
- Running production inference servers: [Running Inference Server](#12.1)
- Fine-Tuning Models: [Fine-Tuning Models](#12.2)
- Python API usage: [Python API Usage](#12.3)
- OpenAI API Integration: [OpenAI API Integration](#12.4)

For installation instructions, see [Installation](#2.1). For model-specific deployment guides, see [Model Deployment Guides](#9).

---

## Quick Start Examples

### Basic Local Chat

The simplest way to test KTransformers is using the `local_chat.py` script for single-turn inference:

```bash
# Download model weights (example with DeepSeek-V2-Lite)
mkdir DeepSeek-V2-Lite-Chat-GGUF
cd DeepSeek-V2-Lite-Chat-GGUF
wget https://huggingface.co/mradermacher/DeepSeek-V2-Lite-GGUF/resolve/main/DeepSeek-V2-Lite.Q4_K_M.gguf
cd ..

# Run local chat
python -m ktransformers.local_chat \
  --model_path deepseek-ai/DeepSeek-V2-Lite-Chat \
  --gguf_path ./DeepSeek-V2-Lite-Chat-GGUF \
  --cpu_infer 10 \
  --max_new_tokens 1000
```

**Key Parameters:**
- `--model_path`: Hugging Face model name or local path (only config files needed, not `.safetensors`) [doc/en/install.md:164-165]()
- `--gguf_path`: Directory containing quantized GGUF weight files [doc/en/install.md:168-170]()
- `--cpu_infer`: Number of CPU workers for expert inference (typically total cores - 2) [doc/en/install.md:172-172]()
- `--max_new_tokens`: Maximum tokens to generate per request [doc/en/install.md:171-171]()

**Sources:** [doc/en/install.md:134-172]()

---

### Production Server Deployment

For production workloads with OpenAI-compatible API using the `balance_serve` backend:

```bash
python ktransformers/server/main.py \
  --model_path /path/to/DeepSeek-V3 \
  --gguf_path /path/to/DeepSeek-V3-GGUF \
  --optimize_config_path ktransformers/optimize/optimize_rules/DeepSeek-V3-Chat-serve.yaml \
  --port 10002 \
  --cpu_infer 62 \
  --chunk_size 256 \
  --max_new_tokens 1024 \
  --max_batch_size 4 \
  --cache_lens 32768 \
  --backend_type balance_serve \
  --force_think
```

**Key Parameters:**
- `--optimize_config_path`: YAML rules defining layer placement and operator injection [doc/en/balance-serve.md:118-118]()
- `--chunk_size`: Maximum tokens processed per engine iteration (for chunked prefill) [doc/en/balance-serve.md:132-132]()
- `--cache_lens`: Total KV cache pool size shared across all concurrent requests [doc/en/balance-serve.md:130-130]()
- `--max_batch_size`: Maximum concurrent requests processed simultaneously [doc/en/balance-serve.md:131-131]()
- `--backend_type`: Use `balance_serve` for multi-concurrency (v0.2.4+) or `ktransformers` for single-request [doc/en/balance-serve.md:134-134]()
- `--force_think`: Force responding with the reasoning tag for DeepSeek-R1 [doc/en/balance-serve.md:137-137]()

**Sources:** [doc/en/balance-serve.md:113-138](), [doc/zh/DeepseekR1_V3_tutorial_zh.md:133-152]()

---

### Code-Level Entry Point Diagram

**Title: From Command Line to Kernel Execution**

```mermaid
graph LR
    subgraph "CLI_Layer"
        cmd1["python -m ktransformers.local_chat"]
        cmd2["python ktransformers/server/main.py"]
        cmd3["kt chat / kt bench / kt quant"]
    end
    
    subgraph "Python_Entry_Functions"
        lc_main["local_chat.py:main()<br/>ArgumentParser"]
        srv_main["server/main.py:main()<br/>uvicorn.run()"]
        cli_main["kt_cli/cli.py<br/>click commands"]
    end
    
    subgraph "Core_Classes"
        ktmoe["KTMoEWrapper<br/>operators/experts.py"]
        cpuinfer["CPUInfer<br/>Python binding to C++"]
        optimize["OptimizeContext<br/>optimize/optimize.py"]
    end
    
    subgraph "C++_Kernel_Layer"
        ext_cpp["kt_kernel_ext.cpython*.so<br/>pybind11 module"]
        moe_impl["AMX_*_MOE_TP<br/>csrc/moe/*.cpp"]
        worker["WorkerPool<br/>csrc/cpu_backend/worker_pool.cpp"]
    end
    
    cmd1 --> lc_main
    cmd2 --> srv_main
    cmd3 --> cli_main
    
    lc_main --> ktmoe
    srv_main --> optimize
    cli_main --> ktmoe
    
    ktmoe --> cpuinfer
    optimize --> ktmoe
    
    cpuinfer --> ext_cpp
    ext_cpp --> moe_impl
    ext_cpp --> worker
```

**Sources:** [doc/en/install.md:134-294](), [doc/en/balance-serve.md:113-157](), [kt-kernel/README.md:35-37]()

---

## Model-Specific Examples

### DeepSeek-R1 / V3 (671B Parameters)

**Single-Socket Configuration (382GB RAM, 14GB VRAM):**
Requires `USE_BALANCE_SERVE=1` during installation [doc/en/install.md:119-119](). Use `--cpu_infer 33` and `numactl -N 1 -m 1` to avoid cross-NUMA data transfer [doc/zh/DeepseekR1_V3_tutorial_zh.md:151-165]().

**Dual-Socket Configuration (1TB RAM, 14GB VRAM):**
Requires `USE_NUMA=1` and `USE_BALANCE_SERVE=1` during installation [doc/en/install.md:124-124](). Use `--cpu_infer 65` [doc/zh/DeepseekR1_V3_tutorial_zh.md:181-185]().

**Sources:** [doc/en/balance-serve.md:107-138](), [doc/zh/DeepseekR1_V3_tutorial_zh.md:156-183]()

---

### LLaMA 4 (Experimental - support-llama4 branch)

LLaMA 4 support targets the Meta LLaMA 4 Scout (17B-16E) and Maverick (17B-128E) models [doc/en/llama4.md:5-15]().

```bash
# Clone support branch and install
git checkout support-llama4
USE_BALANCE_SERVE=1 bash ./install.sh

# Use custom config (required)
cp doc/en/scout_config.json <model_path>/config.json

# Launch server
python ktransformers/server/main.py \
  --model_path ./Llama-4-Scout-17B-16E-Instruct \
  --gguf_path ./Llama-4-Scout-17B-16E-GGUF \
  --optimize_config_path ktransformers/optimize/optimize_rules/Llama4-serve.yaml \
  --backend_type balance_serve
```

**Resources:**
- Scout (16 Experts): ~65GB RAM, 10GB VRAM [doc/en/llama4.md:30-30]().
- Maverick (128 Experts): ~270GB RAM, 12GB VRAM [doc/en/llama4.md:30-30]().

**Sources:** [doc/en/llama4.md:34-118]()

---

## Deployment Workflow Diagram

**Title: Complete Deployment Pipeline from Setup to Inference**

```mermaid
graph TB
    subgraph "Preparation_Phase"
        download_config["Download/Clone Model Config<br/>GIT_LFS_SKIP_SMUDGE=1 git clone"]
        download_gguf["Download GGUF Weights<br/>Hugging Face GGUF repos"]
        convert_weights["Optional: Convert Weights<br/>convert_cpu_weights.py<br/>merge_safetensor_gguf.py"]
        select_yaml["Select Optimization Rules<br/>optimize_rules/*.yaml"]
    end
    
    subgraph "Installation_Phase"
        check_deps["Check Dependencies<br/>CUDA 12.1+, gcc 11+<br/>cmake 3.25+"]
        install_kt["Build KTransformers<br/>install.sh or<br/>USE_BALANCE_SERVE=1 install.sh"]
        verify_build["Verify Installation<br/>kt version<br/>kt doctor"]
    end
    
    subgraph "Launch_Phase"
        choose_mode{"Choose Mode"}
        test_mode["Testing Mode<br/>ktransformers/local_chat.py<br/>Single-turn inference"]
        serve_mode["Production Mode<br/>ktransformers/server/main.py<br/>OpenAI API server"]
    end
    
    subgraph "Execution_Phase"
        interactive["Interactive CLI<br/>Input prompts directly"]
        http_server["HTTP Server<br/>POST /v1/chat/completions<br/>curl or OpenAI client"]
    end
    
    subgraph "Monitoring_Phase"
        check_perf["Monitor Performance<br/>nvidia-smi, htop<br/>API latency metrics"]
        tune_params["Tune Parameters<br/>--cpu_infer, --chunk_size<br/>--max_batch_size"]
    end
    
    download_config --> install_kt
    download_gguf --> install_kt
    convert_weights --> download_gguf
    select_yaml --> install_kt
    
    check_deps --> install_kt
    install_kt --> verify_build
    
    verify_build --> choose_mode
    choose_mode -->|"Quick Test"| test_mode
    choose_mode -->|"Production"| serve_mode
    
    test_mode --> interactive
    serve_mode --> http_server
    
    interactive --> check_perf
    http_server --> check_perf
    
    check_perf --> tune_params
    tune_params -.->|"Re-launch"| choose_mode
```

**Sources:** [doc/en/install.md:12-294](), [doc/en/balance-serve.md:44-157]()

---

## Advanced Examples

### FP8 Hybrid Quantization (DeepSeek-V3/R1)

Use FP8 precision for Attention/Shared-Experts and GGML for Experts to balance performance and memory (~19GB VRAM) [doc/en/fp8_kernel.md:4-15]().

```bash
# Merge local weights
python merge_tensors/merge_safetensor_gguf.py \
  --safetensor_path <fp8_safetensor_path> \
  --gguf_path <gguf_folder_path> \
  --output_path <merged_output_path>

# Launch local_chat with hybrid rules
python ktransformers/local_chat.py \
  --model_path deepseek-ai/DeepSeek-V3 \
  --gguf_path <merged_weights_folder> \
  --optimize_config_path ktransformers/optimize/optimize_rules/DeepSeek-V3-Chat-fp8-linear-ggml-experts.yaml
```

**Sources:** [doc/en/fp8_kernel.md:1-76]()

---

### SGLang Integration with kt-kernel

KT-Kernel can be integrated into SGLang for high-performance production serving using specific `--kt-*` parameters [kt-kernel/README.md:12-15]().

```bash
python -m sglang.launch_server \
  --model /path/to/model \
  --kt-method AMXINT8 \
  --kt-weight-path /path/to/cpu-weights \
  --kt-cpuinfer 64 \
  --kt-threadpool-count 2 \
  --kt-num-gpu-experts 32 \
  --kt-max-deferred-experts-per-token 2
```

**Key Integration Parameters:**
- `--kt-method`: Backend type (`AMXINT4`, `AMXINT8`, or `LLAMAFILE`) [kt-kernel/README_zh.md:172-172]().
- `--kt-weight-path`: Path to converted CPU experts [kt-kernel/README_zh.md:173-173]().
- `--kt-cpuinfer`: Number of CPU inference threads [kt-kernel/README_zh.md:174-174]().
- `--kt-num-gpu-experts`: Number of experts kept on GPU [kt-kernel/README_zh.md:176-176]().

**Sources:** [kt-kernel/README.md:12-18](), [kt-kernel/README_zh.md:110-191]()

---

## Troubleshooting Common Issues

- **DeepSeek-R1 No Thinking**: Use `--force_think` to prevent the model from skipping reasoning steps [doc/zh/DeepseekR1_V3_tutorial_zh.md:152-152]().
- **CUDA OOM on Long Context**: Adjust `--cache_lens` and `--chunk_size`. Chunked prefill helps manage memory overhead [doc/en/balance-serve.md:120-133]().
- **CPU Variant Selection**: Use `KT_KERNEL_CPU_VARIANT` to override automatic detection (e.g., `export KT_KERNEL_CPU_VARIANT=avx2`) [kt-kernel/README.md:141-143]().
- **Build Failures**: Ensure `libhwloc-dev` and `pkg-config` are installed [kt-kernel/README.md:23-23]().

**Sources:** [doc/en/balance-serve.md:113-138](), [kt-kernel/README.md:21-24](), [kt-kernel/README.md:140-149]()

---

# Page: Running Inference Server

# Running Inference Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/README.md](doc/README.md)
- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/en/DeepseekR1_V3_tutorial.md](doc/en/DeepseekR1_V3_tutorial.md)
- [doc/en/FAQ.md](doc/en/FAQ.md)
- [doc/en/balance-serve.md](doc/en/balance-serve.md)
- [doc/en/fp8_kernel.md](doc/en/fp8_kernel.md)
- [doc/en/install.md](doc/en/install.md)
- [doc/en/llama4.md](doc/en/llama4.md)
- [doc/zh/DeepseekR1_V3_tutorial_zh.md](doc/zh/DeepseekR1_V3_tutorial_zh.md)

</details>



This page provides complete examples for starting and configuring inference servers with KTransformers. It covers three main deployment methods: SGLang integration for production serving, balance_serve backend for multi-concurrency, and local_chat for quick testing.

For fine-tuning workflows, see [LLaMA-Factory Integration](#5.2). For direct Python API usage without a server, see [Python API Usage](#12.3). For client-side API integration, see [OpenAI API Integration](#12.4).

## Server Deployment Options

KTransformers provides three primary methods for running inference:

### Deployment Architecture
The following diagram illustrates how different serving frontends interact with the underlying KTransformers engines and hardware.

```mermaid
graph TB
    subgraph "Deployment Options"
        SGLang["SGLang Integration<br/>Production Serving"]
        BalanceServe["balance_serve<br/>Multi-Concurrency"]
        LocalChat["local_chat.py<br/>Quick Testing"]
    end
    
    subgraph "Use Cases"
        Prod["Production API<br/>High concurrency<br/>OpenAI-compatible"]
        MultiReq["Multiple concurrent requests<br/>Continuous batching<br/>Chunked prefill"]
        Test["Single conversation<br/>Testing/debugging<br/>Command-line"]
    end
    
    subgraph "Backend Selection"
        KTKernel["kt-kernel<br/>CPUInfer + KTMoEWrapper"]
        GPULayer["GPU Attention<br/>FlashInfer/custom_flashinfer"]
    end
    
    SGLang --> Prod
    BalanceServe --> MultiReq
    LocalChat --> Test
    
    SGLang --> KTKernel
    BalanceServe --> KTKernel
    LocalChat --> KTKernel
    
    SGLang --> GPULayer
    BalanceServe --> GPULayer
    LocalChat --> GPULayer
```
Sources: [README.md:14-118](), [doc/en/balance-serve.md:1-31](), [doc/en/install.md:134-160]()

## SGLang Integration Server

SGLang provides a production-ready serving framework with OpenAI-compatible APIs. KTransformers integrates as a backend for CPU-GPU heterogeneous inference [README.md:32-32]().

### Installation Prerequisites

Install SGLang and kt-kernel before launching:

```bash
# Install SGLang
git clone https://github.com/sgl-project/sglang.git
cd sglang
pip install -e "python[all]"

# Install kt-kernel
cd kt-kernel
pip install .
```
Sources: [README.md:71-74](), [doc/en/balance-serve.md:32-42]()

## Balance Serve Backend

The `balance_serve` backend (introduced in v0.2.4) provides multi-concurrency support with continuous batching and chunked prefill [doc/en/balance-serve.md:5-7]().

### Architecture Overview

The `balance_serve` engine utilizes `custom_flashinfer` for high-performance attention operations and a C++ based scheduler for task orchestration [doc/en/balance-serve.md:39-41]().

```mermaid
graph TB
    subgraph "Server [ktransformers.server.main]"
        APIServer["OpenAI API Endpoint<br/>/v1/chat/completions"]
    end
    
    subgraph "Scheduler [C++ Continuous Batching]"
        Scheduler["FCFS Scheduler<br/>Continuous Batching"]
        KVCache["KV Cache Pool<br/>--cache_lens"]
    end
    
    subgraph "Engine [balance_serve]"
        Engine["Chunked Prefill Engine<br/>--chunk_size"]
        FlashInfer["custom_flashinfer<br/>Variable Batch Size CUDA Graph"]
    end
    
    APIServer --> Scheduler
    Scheduler --> KVCache
    Scheduler --> Engine
    Engine --> FlashInfer
```
Sources: [doc/en/balance-serve.md:20-25](), [doc/en/balance-serve.md:39-41]()

### Launch Command

```bash
python ktransformers/server/main.py \
  --port 10002 \
  --model_path /path/to/config \
  --gguf_path /path/to/gguf_weights \
  --optimize_config_path ktransformers/optimize/optimize_rules/DeepSeek-V3-Chat-serve.yaml \
  --max_new_tokens 1024 \
  --cache_lens 32768 \
  --chunk_size 256 \
  --max_batch_size 4 \
  --backend_type balance_serve \
  --force_think
```
Sources: [doc/en/balance-serve.md:113-125]()

### Parameter Details

| Parameter | Description | Source |
|-----------|-------------|--------|
| `--max_new_tokens` | Maximum number of tokens generated per request. | [doc/en/balance-serve.md:129-129]() |
| `--cache_lens` | Total length of kvcache allocated by the scheduler. | [doc/en/balance-serve.md:130-130]() |
| `--max_batch_size` | Max requests (prefill + decode) processed in a single run. | [doc/en/balance-serve.md:131-131]() |
| `--chunk_size` | Maximum number of tokens processed in a single run. | [doc/en/balance-serve.md:132-132]() |
| `--backend_type` | Set to `balance_serve` for multi-concurrency. | [doc/en/balance-serve.md:134-134]() |
| `--force_think` | Force responding with reasoning tags for DeepSeek-R1. | [doc/en/balance-serve.md:137-137]() |

## Local Chat (Quick Testing)

The `local_chat.py` script provides a simple command-line interface for testing inference without a full server setup [doc/en/install.md:134-138]().

### Basic Usage Example

```bash
python -m ktransformers.local_chat \
  --model_path deepseek-ai/DeepSeek-V2-Lite-Chat \
  --gguf_path ./DeepSeek-V2-Lite-Chat-GGUF \
  --cpu_infer 33
```
Sources: [doc/en/install.md:155-155](), [doc/zh/DeepseekR1_V3_tutorial_zh.md:165-165]()

### DeepSeek-R1 Thinking Mode
DeepSeek-R1 models may skip the reasoning process in some configurations. Use the following to ensure thinking output:

```bash
python -m ktransformers.local_chat \
  --model_path /path/to/DeepSeek-R1 \
  --gguf_path /path/to/R1-GGUF \
  --force_think true \
  --cpu_infer 65
```
Sources: [doc/en/DeepseekR1_V3_tutorial.md:152-152](), [doc/zh/DeepseekR1_V3_tutorial_zh.md:181-181]()

## LLaMA 4 Experimental Support

KTransformers provides experimental support for LLaMA 4 models using the `balance_serve` backend [doc/en/llama4.md:3-5]().

### Launch Command for LLaMA 4 Scout

```bash
python ktransformers/server/main.py \
  --port 10002 \
  --model_path <path_to_custom_config> \
  --gguf_path <path_to_gguf_files> \
  --optimize_config_path ktransformers/optimize/optimize_rules/Llama4-serve.yaml \
  --max_new_tokens 1024 \
  --cache_lens 32768 \
  --chunk_size 256 \
  --max_batch_size 4 \
  --backend_type balance_serve
```
Sources: [doc/en/llama4.md:90-101]()

### Verification
You can verify the server is running by sending a request to the completions endpoint:

```bash
curl -X POST http://localhost:10002/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "hello"}],
    "model": "Llama4",
    "stream": true
  }'
```
Sources: [doc/en/llama4.md:105-118]()

---

# Page: Fine-Tuning Models

# Fine-Tuning Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/Kimi-K2.5.md](doc/en/Kimi-K2.5.md)
- [doc/en/MiniMax-M2.5.md](doc/en/MiniMax-M2.5.md)
- [doc/en/Qwen3.5.md](doc/en/Qwen3.5.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md](doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md](doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md)
- [doc/en/SFT/injection_tutorial.md](doc/en/SFT/injection_tutorial.md)
- [doc/en/SFT_Installation_Guide_KimiK2.5.md](doc/en/SFT_Installation_Guide_KimiK2.5.md)
- [doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md](doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md)
- [doc/en/kt-kernel/kt-kernel_intro.md](doc/en/kt-kernel/kt-kernel_intro.md)

</details>



This page provides complete technical documentation for fine-tuning workflows using the `kt-sft` module integrated with **LLaMA-Factory**. It covers the architecture of heterogeneous training, configuration of LoRA adapters, and deployment of fine-tuned ultra-large MoE models.

---

## Overview

KTransformers fine-tuning enables LoRA-based training of ultra-large MoE models (e.g., DeepSeek-V3 671B, Kimi-K2.5) on consumer hardware (e.g., 2–4x RTX 4090s) by offloading the heavyweight MoE experts to the CPU while keeping Attention and KV cache on the GPU [[doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:18-24]]().

The workflow follows this pipeline:
1. **Environment Setup**: Installing `kt-sft` and `LLaMA-Factory` in a dedicated environment [[doc/en/SFT_Installation_Guide_KimiK2.5.md:42-50]]().
2. **Weight Preparation**: Converting models to BF16 (required for SFT) [[doc/en/SFT_Installation_Guide_KimiK2.5.md:101-101]]().
3. **Configuration**: Defining YAML files with `use_kt: true` and specific `kt_optimize_rule` files [[doc/en/SFT_Installation_Guide_KimiK2.5.md:120-131]]().
4. **Training Execution**: Running `llamafactory-cli train` with the KTransformers backend [[doc/en/SFT_Installation_Guide_KimiK2.5.md:147-152]]().
5. **Adapter Management**: Converting LoRA adapters for optimized serving with SGLang [[doc/en/SFT_Installation_Guide_KimiK2.5.md:177-184]]().

Sources: [[doc/en/SFT_Installation_Guide_KimiK2.5.md:1-9]](), [[doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:18-28]]()

---

## Architecture of kt-sft

The `kt-sft` framework replaces standard PyTorch operators with high-performance heterogeneous versions during the LLaMA-Factory training loop [[doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:45-47]]().

### Core Components and Data Flow

```mermaid
flowchart TD
    subgraph "LLaMA-Factory Orchestration"
        CLI["llamafactory-cli"]
        Data["Dataset Loader"]
        Trainer["KTrainer"]
    end

    subgraph "kt-sft Operator Injection"
        direction TB
        BaseInj["BaseInjectedModule"]
        LinearLora["KTransformersLinearLora"]
        MoE_SFT["KSFTExpertsCPU"]
    end

    subgraph "Hardware Backend"
        GPU["GPU (cuda:0, cuda:1...)<br/>Attention + KV Cache"]
        CPU["CPU (AMX/AVX512)<br/>MoE Experts + Gradients"]
    end

    CLI --> Trainer
    Trainer -- "injects" --> BaseInj
    Trainer --> Data
    
    BaseInj -- "replaces Linear" --> LinearLora
    BaseInj -- "replaces Experts" --> MoE_SFT
    
    LinearLora -- "executes on" --> GPU
    MoE_SFT -- "executes on" --> CPU
    
    CPU -- "Gradients" --> Trainer
    GPU -- "Gradients" --> Trainer
```
Sources: [[doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:45-58]](), [[doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:81-88]]()

### 1. Attention (LoRA + KT Coexistence)
To support fine-tuning, `kt-sft` introduces `KTransformersLinearLora`, which inherits from both `KTransformersLinear` and `LoraLayer` [[doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-54]](). This allows the model to retain KTransformers' high-performance prefill/generate paths while training `lora_A` and `lora_B` parameters [[doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:55-57]]().

### 2. MoE (Differentiable Operator)
The MoE layer is encapsulated as a differentiable black-box operator [[doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:66-68]](). 
- **Forward Pass**: Uses `pybind11` to call C++ extensions (AMX BF16/INT8 or llamafile) [[doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:70-71]]().
- **Backward Pass**: Implements custom Autograd functions. To optimize performance, $W^\top$ (transposed weights) are precomputed at load time [[doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:76-77]](). Intermediate activations (expert projections) are cached to reduce recomputation [[doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:77-78]]().

### 3. Multi-GPU Placement
Instead of standard DataParallel (which duplicates the model), `kt-sft` uses **model parallelism + explicit placement** [[doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:81-84]](). `KTrainer` takes over the `.to(device)` call to construct layers directly on target GPUs as defined in the `kt_optimize_rule` YAML [[doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:87-88]]().

---

## Step-by-Step Fine-Tuning Example

### 1. Environment Setup
It is recommended to separate environments for inference (`kt-kernel`) and training (`kt-sft`) [[doc/en/SFT_Installation_Guide_KimiK2.5.md:42-50]]().

```bash
# Training Environment: kt-sft
conda create -n kt-sft python=3.11
conda activate kt-sft

# Install LLaMA-Factory
git clone https://github.com/hiyouga/LlamaFactory.git
cd LlamaFactory
pip install -e .

# Install KTransformers SFT Dependencies
pip install ktransformers  # Ensure AMX/AVX512 support
```
Sources: [[doc/en/SFT_Installation_Guide_KimiK2.5.md:75-84]](), [[doc/en/SFT_Installation_Guide_KimiK2.5.md:88-95]]()

### 2. Configuration (YAML)
The key to enabling KTransformers is the `use_kt: true` parameter and the optimization rule [[doc/en/SFT_Installation_Guide_KimiK2.5.md:120-131]]().

**Example: `kimik2_lora_sft_kt.yaml`**
```yaml
stage: sft
finetuning_type: lora
bf16: true

# KTransformers Backend Config
use_kt: true
kt_optimize_rule: <rule.yaml>
cpu_infer: 32
chunk_size: 8192
```
Sources: [[doc/en/SFT_Installation_Guide_KimiK2.5.md:113-131]]()

### 3. Running Training
Execute the training using the `llamafactory-cli` with the `USE_KT=1` environment variable [[doc/en/SFT_Installation_Guide_KimiK2.5.md:147-152]]().

```bash
conda activate kt-sft
cd LlamaFactory
USE_KT=1 llamafactory-cli train examples/train_lora/kimik2_lora_sft_kt.yaml
```

---

## LoRA Adapter Serving

Once training is complete, the LoRA adapter must be converted for optimal performance in serving frameworks like SGLang [[doc/en/SFT_Installation_Guide_KimiK2.5.md:173-176]]().

### 1. Adapter Conversion
KTransformers provides a script to convert the LLaMA-Factory output into a format compatible with the inference backend [[doc/en/SFT_Installation_Guide_KimiK2.5.md:177-184]]().

```bash
python ktransformers/kt-kernel/scripts/convert_lora.py \
  --base_path /path/to/base-model \
  --lora_path /path/to/llamafactory/output_dir \
  --output_path /path/to/lora_converted
```

### 2. Serving with SGLang
Launch the SGLang server with the `--enable-lora` flag and the converted path [[doc/en/SFT_Installation_Guide_KimiK2.5.md:204-217]]().

```bash
conda activate kt-kernel
python -m sglang.launch_server \
  --enable-lora \
  --lora-paths lora1=/path/to/lora_converted \
  --lora-backend triton \
  --model-path /path/to/base-model \
  --kt-weight-path /path/to/base-model-int8/int8 \
  --kt-method AMXINT4 
```

---

## Performance and Resource Benchmarks

Fine-tuning ultra-large models with `kt-sft` significantly reduces GPU memory requirements compared to standard backends [[doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:28-39]]().

| Model | Backend | Throughput | GPU Memory (Peak) |
| :--- | :--- | :--- | :--- |
| **DeepSeek-V2-Lite (14B)** | HuggingFace | 303.58 token/s | 32.12 GB |
| | **KTransformers** | **530.38 token/s** | **6.08 GB** |
| **DeepSeek-V3 (671B)** | HuggingFace | <font color='red'>Too Huge</font> | ~1400 GB (Theoretical) |
| | **KTransformers** | **40.35 token/s** | **70 GB** |

Sources: [[doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:30-39]](), [[doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:30-39]]()

### Hardware Requirements for Kimi-K2.5 SFT
- **GPU**: 4 * NVIDIA RTX 4090 (24GB) [[doc/en/SFT_Installation_Guide_KimiK2.5.md:27]]().
- **CPU**: x86 with AMX support [[doc/en/SFT_Installation_Guide_KimiK2.5.md:28]]().
- **RAM**: At least 2TB system memory (Swap can be used) [[doc/en/SFT_Installation_Guide_KimiK2.5.md:29-30]]().

---

## Optimization Rule Reference

The `kt_optimize_rule` YAML allows users to specify exactly which operators are offloaded to CPU and which precision is used [[doc/en/SFT/injection_tutorial.md:18-31]]().

### System Entity Mapping

```mermaid
graph LR
    subgraph "Injection Rules"
        Match["match: name/class"]
        Replace["replace: class"]
    end

    subgraph "kt-sft Entities"
        KLinear["KTransformersLinearLora"]
        KExperts["KSFTExpertsCPU"]
        KAttn["KDeepseekV2Attention"]
    end

    Match -- "identifies" --> TorchLinear["torch.nn.Linear"]
    Match -- "identifies" --> TorchExperts["RoutedExperts"]
    
    Replace -- "injects" --> KLinear
    Replace -- "injects" --> KExperts
    Replace -- "injects" --> KAttn

    KLinear -- "inherits" --> LoraLayer["peft.tuners.lora.LoraLayer"]
    KExperts -- "calls" --> CPUInfer["kt_kernel_ext.CPUInfer"]
```
Sources: [[doc/en/SFT/injection_tutorial.md:61-79]](), [[doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-54]](), [[doc/en/SFT/injection_tutorial.md:103-113]]()

| Layer Type | Match Class | Replace Class | Backend |
| :--- | :--- | :--- | :--- |
| **Linear** | `torch.nn.Linear` | `KTransformersLinearLora` | `KLinearCPUInfer` |
| **Experts** | `RoutedExperts` | `KSFTExpertsCPU` | `KExpertsCPU` |
| **Attention** | `Attention` | `KDeepseekV2Attention` | `MLA Implementation` |

Sources: [[doc/en/SFT/injection_tutorial.md:61-79]](), [[doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-54]]()

---

# Page: Python API Usage

# Python API Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kt-kernel/ext_bindings.cpp](kt-kernel/ext_bindings.cpp)
- [kt-kernel/operators/llamafile/moe.hpp](kt-kernel/operators/llamafile/moe.hpp)
- [kt-kernel/python/experts.py](kt-kernel/python/experts.py)
- [kt-kernel/python/experts_base.py](kt-kernel/python/experts_base.py)
- [kt-kernel/python/utils/amx.py](kt-kernel/python/utils/amx.py)
- [kt-kernel/python/utils/llamafile.py](kt-kernel/python/utils/llamafile.py)
- [kt-kernel/python/utils/loader.py](kt-kernel/python/utils/loader.py)
- [kt-kernel/python/utils/moe_kernel.py](kt-kernel/python/utils/moe_kernel.py)

</details>



## Purpose and Scope

This page documents the direct Python API for `kt-kernel`, covering programmatic usage of `KTMoEWrapper`, `CPUInfer`, and related classes for custom CPU-GPU heterogeneous MoE inference and fine-tuning (SFT) integration. This API allows developers to integrate KTransformers optimized kernels into custom inference pipelines or training loops.

For SGLang-based production serving, see [SGLang Integration](#4.3). For fine-tuning with LLaMA-Factory, see [LLaMA-Factory Integration](#5.2).

---

## API Architecture Overview

The Python API serves as a high-level factory and management layer around the C++ extension (`kt_kernel_ext`). It provides a unified interface (`KTMoEWrapper`) that abstracts different backend implementations (AMX, Llamafile, Native, SFT) and manages the lifecycle of CPU inference worker pools.

### Code Entity Relationship Diagram

```mermaid
graph TB
    subgraph "Public API (kt_kernel package)"
        KTMoE["KTMoEWrapper<br/>(experts.py)"]
        GenMasks["generate_gpu_experts_masks()<br/>(experts_base.py)"]
        KTExt["kt_kernel_ext<br/>(C++ extension)"]
    end
    
    subgraph "Base Infrastructure"
        BaseMoE["BaseMoEWrapper<br/>(experts_base.py)"]
        KExpBuf["KExpertsCPUBuffer<br/>(experts_base.py)"]
        CPUInferPy["CPUInfer (Python Property)<br/>(experts_base.py)"]
    end
    
    subgraph "Backend Implementations"
        AMXWrap["AMXMoEWrapper<br/>(utils/amx.py)"]
        LlamaWrap["LlamafileMoEWrapper<br/>(utils/llamafile.py)"]
        NativeWrap["NativeMoEWrapper<br/>(utils/amx.py)"]
        GeneralWrap["GeneralMoEWrapper<br/>(utils/moe_kernel.py)"]
        SFTWrap["BaseSFTMoEWrapper<br/>(sft/experts.py)"]
    end
    
    subgraph "C++ Layer (kt-kernel/ext_bindings.cpp)"
        CPUInferCPP["CPUInfer (C++ Class)<br/>(cpu_backend/cpuinfer.h)"]
        WorkerPool["WorkerPool<br/>(cpu_backend/worker_pool.h)"]
        MOEKernel["TP_MOE&lt;T&gt; / LLAMA_MOE_TP<br/>(operators/)"]
    end
    
    KTMoE -->|"instantiates based on method/mode"| AMXWrap
    KTMoE -->|"instantiates based on method/mode"| LlamaWrap
    KTMoE -->|"instantiates based on method/mode"| NativeWrap
    KTMoE -->|"instantiates based on method/mode"| GeneralWrap
    KTMoE -->|"instantiates for SFT"| SFTWrap
    
    AMXWrap --|> BaseMoE
    LlamaWrap --|> BaseMoE
    NativeWrap --|> BaseMoE
    GeneralWrap --|> BaseMoE
    
    BaseMoE -->|"manages"| KExpBuf
    BaseMoE -->|"references"| CPUInferPy
    
    CPUInferPy -->|"wraps"| CPUInferCPP
    CPUInferCPP -->|"manages"| WorkerPool
    BaseMoE -->|"submits tasks to"| MOEKernel
    
    GenMasks -.->|"generates masks for"| KTMoE
```

**Sources:** [kt-kernel/python/experts.py:68-116](), [kt-kernel/python/experts_base.py:156-198](), [kt-kernel/ext_bindings.cpp:172-205](), [kt-kernel/python/utils/amx.py:139-163]()

---

## Core Classes

### KTMoEWrapper

`KTMoEWrapper` is the primary factory interface. It automatically selects the appropriate backend implementation based on the `mode` and `method` parameters [kt-kernel/python/experts.py:68-74]().

**Key Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `layer_idx` | `int` | Layer index (0-based) [kt-kernel/python/experts.py:149]() |
| `num_experts` | `int` | Total number of experts in this layer [kt-kernel/python/experts.py:150]() |
| `num_experts_per_tok` | `int` | Top-k experts per token [kt-kernel/python/experts.py:151]() |
| `hidden_size` | `int` | Hidden dimension size [kt-kernel/python/experts.py:152]() |
| `moe_intermediate_size` | `int` | Intermediate dimension (expert FFN width) [kt-kernel/python/experts.py:153]() |
| `gpu_experts_mask` | `Optional[torch.Tensor]` | Boolean mask for experts on GPU (Inference) [kt-kernel/python/experts.py:155]() |
| `cpuinfer_threads` | `int` | Total CPU inference threads [kt-kernel/python/experts.py:160]() |
| `threadpool_count` | `int` | Number of NUMA subpools [kt-kernel/python/experts.py:161]() |
| `weight_path` | `str` | Path to quantized weights [kt-kernel/python/experts.py:162]() |
| `method` | `str` | Backend method (e.g., `"AMXINT4"`, `"LLAMAFILE"`, `"AMXBF16_SFT"`) [kt-kernel/python/experts.py:167]() |
| `mode` | `str` | Operation mode: `"inference"` or `"sft"` [kt-kernel/python/experts.py:168]() |

**Backend Selection Logic:**

| Mode | Method String | Python Class | C++ Operator Type |
|------|---------------|--------------|-------------------|
| `inference` | `AMXINT4`, `AMXINT8` | `AMXMoEWrapper` | `AMXInt4_MOE`, `AMXInt8_MOE` |
| `inference` | `LLAMAFILE` | `LlamafileMoEWrapper` | `LLAMA_MOE_TP` |
| `inference` | `RAWINT4`, `FP8`, `BF16` | `NativeMoEWrapper` | `AMXInt4_KGroup_MOE`, `AMXFP8_MOE`, `AMXBF16_MOE` |
| `inference` | `MOE_INT4`, `MOE_INT8` | `GeneralMoEWrapper` | `Int4_KERNEL_MOE`, `Int8_KERNEL_MOE` |
| `sft` | `AMXBF16_SFT`, `AMXINT8_SFT` | `BaseSFTMoEWrapper` | `SFT_MOE<T>` |

**Sources:** [kt-kernel/python/experts.py:34-65](), [kt-kernel/python/experts.py:118-177](), [kt-kernel/python/utils/amx.py:18-24](), [kt-kernel/python/utils/moe_kernel.py:11-24]()

---

### CPUInfer Worker Pool

The `CPUInfer` class (defined in C++) manages the `WorkerPool` and `TaskQueue`. In Python, it is instantiated as a singleton within `_MoEBase` [kt-kernel/python/experts_base.py:156-158]().

**C++ Interaction Diagram:**

```mermaid
graph LR
    subgraph "Python (experts_base.py)"
        BaseMoE["BaseMoEWrapper"]
        CPUMeth["_get_cpu_infer()"]
    end
    
    subgraph "C++ Extension (cpu_backend/)"
        CPUI["CPUInfer Class"]
        WP["WorkerPool"]
        TQ["TaskQueue"]
    end
    
    BaseMoE --> CPUMeth
    CPUMeth -->|"instantiates"| CPUI
    CPUI --> WP
    CPUI --> TQ
    TQ -->|"worker() threads"| WP
```

**Key Implementation Details:**
- **NUMA Awareness**: `CPUInfer` can be configured with a `subpool_numa_map` to pin threads to specific NUMA nodes [kt-kernel/python/experts_base.py:179-195]().
- **Task Submission**: Python wrappers submit tasks like `load_weights_task` or `forward_task` to the `CPUInfer` instance for asynchronous execution [kt-kernel/python/utils/moe_kernel.py:179-180]().

**Sources:** [kt-kernel/python/experts_base.py:158-198](), [kt-kernel/python/utils/moe_kernel.py:171-180]()

---

## Weight Loading Workflow

### Loading from Disk (SafeTensor/GGUF)

Backends use specific loaders to read weights. `AMXMoEWrapper` and `GeneralMoEWrapper` use `SafeTensorLoader` [kt-kernel/python/utils/loader.py:102](), while `LlamafileMoEWrapper` uses `GGUFLoader` [kt-kernel/python/utils/loader.py:240]().

**Loader Features:**
- **NUMA Sharding**: `SafeTensorLoader` supports loading tensors with `.numa.{id}` suffixes to distribute weights across memory nodes [kt-kernel/python/utils/loader.py:180-181]().
- **Name Translation**: `GGUFLoader` translates PyTorch tensor names to GGUF format using `translate_name_to_gguf` [kt-kernel/python/utils/loader.py:53-99]().

**Sources:** [kt-kernel/python/utils/loader.py:102-181](), [kt-kernel/python/utils/loader.py:240-270]()

### Online Quantization (From Tensors)

`GeneralMoEWrapper` and `AMXMoEWrapper` support quantizing raw BF16/FP16 tensors at runtime using `load_weights_from_tensors` [kt-kernel/python/utils/moe_kernel.py:125-131]().

**Example Workflow:**
1. The wrapper receives contiguous BF16 tensors for gate, up, and down projections [kt-kernel/python/utils/moe_kernel.py:142-144]().
2. `MOEConfig` is initialized with `save=True` to trigger the quantization and save task [kt-kernel/python/utils/moe_kernel.py:158-159]().
3. The quantization task is submitted to `cpu_infer` and synchronized [kt-kernel/python/utils/moe_kernel.py:179-180]().

**Sources:** [kt-kernel/python/utils/moe_kernel.py:125-180]()

---

## Buffer Management

### KExpertsCPUBuffer

This class manages pinned memory buffers to optimize data transfer between GPU and CPU [kt-kernel/python/experts_base.py:75-80]().

**Buffer Structure:**
It maintains a circular buffer of depth 2 (defined by `buffer_depth`) to support pipelining [kt-kernel/python/experts_base.py:86]().

| Buffer Component | Data Type | Purpose |
|------------------|-----------|---------|
| `input_tensor_cpu` | `bfloat16` | Hidden states copied from GPU [kt-kernel/python/experts_base.py:100-101]() |
| `immediate_experts_ids_cpu` | `int64` | Expert IDs for immediate CPU computation [kt-kernel/python/experts_base.py:104-105]() |
| `deferred_experts_ids_cpu` | `int64` | Expert IDs for deferred computation [kt-kernel/python/experts_base.py:108-109]() |
| `output_cpu` | `bfloat16` | Results from CPU experts [kt-kernel/python/experts_base.py:116-117]() |
| `output_gpu` | `hidden_states.dtype` | GPU destination for expert outputs [kt-kernel/python/experts_base.py:124-125]() |

**Sources:** [kt-kernel/python/experts_base.py:82-142]()

---

## Advanced Features

### GPU Expert Placement

The `generate_gpu_experts_masks()` utility generates boolean masks for expert placement based on activation frequency [kt-kernel/python/experts_base.py:21-24]().

**Mechanism:**
- It takes an `activation_freq` table of shape `(num_layers, num_experts)` [kt-kernel/python/experts_base.py:32]().
- It identifies the global top-K most active experts [kt-kernel/python/experts_base.py:63]().
- It returns a mask where `True` indicates the expert should be placed on GPU for optimal performance [kt-kernel/python/experts_base.py:66-72]().

**Sources:** [kt-kernel/python/experts_base.py:21-72]()

### Instruction Set Selection

The `kt-kernel` package includes logic to automatically select the best CPU instruction set for a given quantization method [kt-kernel/python/utils/amx.py:74]().

**Selection Logic for GPTQ_INT4:**
- Prefers `AVXVNNI256GPTQInt4_MOE` if `avx_vnni` is supported and group size is a multiple of 32 [kt-kernel/python/utils/amx.py:96-97]().
- Falls back to `AVX2GPTQInt4_MOE` [kt-kernel/python/utils/amx.py:98-99]().
- Supports environment variable overrides via `KT_GPTQ_INT4_BACKEND` [kt-kernel/python/utils/amx.py:75]().

**Sources:** [kt-kernel/python/utils/amx.py:47-100]()

---

# Page: OpenAI API Integration

# OpenAI API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/Kimi-K2.5.md](doc/en/Kimi-K2.5.md)
- [doc/en/MiniMax-M2.5.md](doc/en/MiniMax-M2.5.md)
- [doc/en/Qwen3.5.md](doc/en/Qwen3.5.md)
- [doc/en/SFT_Installation_Guide_KimiK2.5.md](doc/en/SFT_Installation_Guide_KimiK2.5.md)
- [doc/en/balance-serve.md](doc/en/balance-serve.md)
- [doc/en/fp8_kernel.md](doc/en/fp8_kernel.md)
- [doc/en/install.md](doc/en/install.md)
- [doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md](doc/en/kt-kernel/deepseek-v3.2-sglang-tutorial.md)
- [doc/en/llama4.md](doc/en/llama4.md)
- [doc/zh/DeepseekR1_V3_tutorial_zh.md](doc/zh/DeepseekR1_V3_tutorial_zh.md)

</details>



This document describes how to use KTransformers' OpenAI-compatible API endpoint for chat completions and streaming responses. Once a KTransformers server is running (via `balance_serve` backend or SGLang integration), you can interact with it using any OpenAI-compatible client library or HTTP requests.

For information about starting the inference server itself, see [Running Inference Server](#12.1). For details on the underlying serving architecture, see [balance_serve Multi-Concurrency](#6.1).

---

## API Overview

KTransformers exposes an HTTP API compatible with the OpenAI Chat Completions API at `/v1/chat/completions`. This allows seamless integration with existing tools, SDKs, and workflows that support OpenAI's API format.

**Key Features:**
- Full OpenAI Chat Completions API compatibility.
- Streaming and non-streaming responses.
- Support for temperature, top_p, and other sampling parameters.
- Multi-turn conversation support.
- Special features for thinking models (DeepSeek-R1, Kimi-K2-Thinking).

**Supported Backends:**
- `balance_serve` (multi-concurrency, v0.2.4+): Implements a three-layer architecture (Server, Scheduler, Inference Engine) [doc/en/balance-serve.md:21-25]().
- SGLang with KTransformers integration: Provides production serving with optimized MLA kernels [doc/en/DeepseekR1_V3_tutorial_zh.md:118-121]().
- Legacy `ktransformers` backend: Original single-concurrency engine [doc/en/balance-serve.md:134-134]().

### OpenAI API Request Flow

```mermaid
graph TB
    subgraph "Client_Layer"
        ["cURL/HTTP_Client"]
        ["OpenAI_Python_SDK"]
        ["Custom_HTTP_Client"]
    end
    
    subgraph "KTransformers_Server"
        APIEndpoint["/v1/chat/completions_HTTP_POST_Endpoint"]
        
        subgraph "Backend_Engines"
            BalanceServe["balance_serve_Multi-concurrency_Scheduler"]
            SGLangBackend["SGLang_Integration_--kt-cpuinfer"]
            KTBackend["ktransformers_Backend_Legacy_Single-concurrency"]
        end
        
        RequestHandler["Request_Parser_OpenAI_Format_Validator"]
        ResponseFormatter["Response_Formatter_SSE/JSON_Serializer"]
    end
    
    subgraph "Inference_Layer"
        Model["Model_Inference_CPU/GPU_Heterogeneous"]
        KVCache["KV_Cache_Manager"]
        Scheduler["Continuous_Batching_Chunked_Prefill"]
    end
    
    ["cURL/HTTP_Client"] --> APIEndpoint
    ["OpenAI_Python_SDK"] --> APIEndpoint
    ["Custom_HTTP_Client"] --> APIEndpoint
    
    APIEndpoint --> RequestHandler
    RequestHandler --> BalanceServe
    RequestHandler --> SGLangBackend
    RequestHandler --> KTBackend
    
    BalanceServe --> Model
    SGLangBackend --> Model
    KTBackend --> Model
    
    Model --> KVCache
    Model --> Scheduler
    
    Model --> ResponseFormatter
    ResponseFormatter --> APIEndpoint
```

Sources: [doc/en/balance-serve.md:1-158](), [doc/en/llama4.md:1-127](), [doc/en/install.md:134-165]()

---

## Server Configuration and Startup

Before using the API, you must start a KTransformers server. The server listens on a specified port (default: 10002 or 30000 depending on backend) and processes inference requests.

### Starting with balance_serve Backend

The `balance_serve` backend provides multi-concurrency support introduced in v0.2.4 [doc/en/balance-serve.md:3-7]():

```bash
python ktransformers/server/main.py \
  --port 10002 \
  --model_path <path_to_safetensor_config> \
  --gguf_path <path_to_gguf_files> \
  --optimize_config_path ktransformers/optimize/optimize_rules/DeepSeek-V3-Chat-serve.yaml \
  --max_new_tokens 1024 \
  --cache_lens 32768 \
  --chunk_size 256 \
  --max_batch_size 4 \
  --backend_type balance_serve \
  --force_think # useful for R1
```

### Key Server Parameters

| Parameter | Description | Source |
|-----------|-------------|--------|
| `--port` | HTTP server port (e.g., 10002, 31245, 30005) | [doc/en/balance-serve.md:115-115](), [doc/en/Kimi-K2.5.md:78-78]() |
| `--backend_type` | Engine type: `balance_serve` or `ktransformers` | [doc/en/balance-serve.md:134-134]() |
| `--max_batch_size` | Max concurrent requests (prefill + decode) | [doc/en/balance-serve.md:131-131]() |
| `--max_new_tokens` | Maximum tokens generated per request | [doc/en/balance-serve.md:129-129]() |
| `--cache_lens` | Total length of kvcache allocated by scheduler | [doc/en/balance-serve.md:130-130]() |
| `--chunk_size` | Max tokens processed in a single engine run | [doc/en/balance-serve.md:132-132]() |
| `--force_think` | Force responding with reasoning tags for R1 | [doc/en/balance-serve.md:137-137]() |
| `--kt-cpuinfer` | (SGLang) Number of CPU cores for expert inference | [doc/en/Kimi-K2.5.md:81-81]() |

Sources: [doc/en/balance-serve.md:107-140](), [doc/en/Kimi-K2.5.md:76-96](), [doc/en/Qwen3.5.md:79-100]()

---

## API Endpoint Reference

### POST /v1/chat/completions

The primary endpoint for chat completions follows the OpenAI API specification.

**Endpoint URL Examples:**
- `balance_serve`: `http://localhost:10002/v1/chat/completions` [doc/en/llama4.md:106-106]()
- SGLang/Kimi: `http://localhost:31245/v1/chat/completions` [doc/en/Kimi-K2.5.md:109-109]()

**Request Body Format:**

```json
{
  "messages": [
    {"role": "user", "content": "hi, who are you?"}
  ],
  "model": "Kimi-K2.5",
  "temperature": 0.3,
  "top_p": 1.0,
  "stream": false
}
```

**Request Parameters:**

| Field | Type | Description |
|-------|------|-------------|
| `messages` | array | Array of message objects with `role` and `content` [doc/en/Kimi-K2.5.md:114-116]() |
| `model` | string | Model identifier (e.g., "Kimi-K2.5", "qwen3.5") [doc/en/Kimi-K2.5.md:112-112]() |
| `temperature` | float | Sampling temperature [doc/en/llama4.md:114-114]() |
| `top_p` | float | Nucleus sampling parameter [doc/en/llama4.md:115-115]() |
| `stream` | boolean | Enable streaming responses via SSE [doc/en/llama4.md:116-116]() |

Sources: [doc/en/Kimi-K2.5.md:107-118](), [doc/en/llama4.md:105-118]()

---

## Response Formats

### Streaming Response

When `stream: true`, the API returns Server-Sent Events (SSE) with incremental tokens. This is the recommended way to interact with the server for interactive applications [doc/en/llama4.md:116-116]().

### Standard JSON Response

When `stream: false`, the server returns a complete JSON object including usage statistics and reasoning content (if applicable).

**Example Response Structure:**
```json
{
    "id": "2a4e83f8a79b4b57b103b0f298fbaa7d",
    "object": "chat.completion",
    "created": 1769333912,
    "model": "Kimi-K2.5",
    "choices": [
        {
            "index": 0,
            "message": {
                "role": "assistant",
                "content": "Hi! I'm Kimi...",
                "reasoning_content": null
            },
            "finish_reason": "stop"
        }
    ],
    "usage": {
        "prompt_tokens": 32,
        "completion_tokens": 285,
        "total_tokens": 317
    }
}
```

Sources: [doc/en/Kimi-K2.5.md:122-153](), [doc/en/Qwen3.5.md:124-155]()

---

## Special Features for Thinking Models

### Force Think Mode (DeepSeek-R1)

DeepSeek-R1 models use a reasoning process that can sometimes be skipped in standard inference. KTransformers provides the `--force_think` flag to ensure the model outputs its internal reasoning process [doc/en/balance-serve.md:137-137]().

### Hybrid Precision Architecture

When serving DeepSeek-V3 or R1, the server can use a hybrid quantization architecture to balance performance and memory [doc/en/fp8_kernel.md:6-9]():
- **Attention/Shared-Experts**: Use FP8 precision for computational accuracy.
- **MoE Experts**: Retain GGML/GGUF quantization on CPU to save VRAM.

This configuration allows running 671B models on desktop hardware with as little as 14GB-19GB VRAM [doc/en/fp8_kernel.md:15-15](), [doc/zh/DeepseekR1_V3_tutorial_zh.md:41-41]().

Sources: [doc/en/balance-serve.md:123-125](), [doc/en/fp8_kernel.md:4-15](), [doc/zh/DeepseekR1_V3_tutorial_zh.md:151-153]()

---

## Performance Configuration Trade-offs

The following diagram illustrates how server parameters impact the OpenAI API performance characteristics.

```mermaid
graph TD
    Config["Configuration_Parameters"]
    
    Config --> BatchSize["--max_batch_size_Higher=More_Throughput"]
    Config --> ChunkSize["--chunk_size_Lower=Lower_Latency"]
    Config --> CacheLen["--cache_lens_Higher=More_Concurrency"]
    
    BatchSize --> TPHigh["Throughput:_High_Latency:_High"]
    ChunkSize --> TPLow["Throughput:_Lower_Latency:_Low"]
    CacheLen --> TPMed["Throughput:_Medium_Memory:_High"]
    
    TPHigh --> UseCase1["Use_Case:_Batch_Processing_Background_Jobs"]
    TPLow --> UseCase2["Use_Case:_Interactive_Chat_Real-time_Apps"]
    TPMed --> UseCase3["Use_Case:_Multi-user_Serving_Shared_Contexts"]
```

### Concurrency and Throughput

With the `balance_serve` backend, KTransformers supports **Continuous Batching** and **Chunked Prefill** [doc/en/balance-serve.md:7-7](). In benchmarks, overall throughput improved by approximately 130% under 4-way concurrency [doc/en/balance-serve.md:18-18]().

| Backend | Max Batch Size | Feature Support | Source |
|---------|----------------|-----------------|--------|
| `balance_serve` | 4+ | Continuous Batching, Chunked Prefill | [doc/en/balance-serve.md:7-7]() |
| `ktransformers` | 1 | Single request processing | [doc/en/balance-serve.md:134-134]() |
| `sglang-kt` | Configurable | Mixed Chunk, P2P Check, TP support | [doc/en/Kimi-K2.5.md:87-90]() |

Sources: [doc/en/balance-serve.md:1-42](), [doc/en/Kimi-K2.5.md:76-96](), [doc/en/Qwen3.5.md:79-100]()

---

## Summary

The OpenAI API integration in KTransformers provides:

1.  **Drop-in Compatibility**: Works with standard OpenAI client libraries [doc/en/balance-serve.md:87-87]().
2.  **Multi-Concurrency**: High-performance asynchronous concurrent scheduling in C++ via `balance_serve` [doc/en/balance-serve.md:7-7]().
3.  **Heterogeneous Optimization**: Strategic offloading of MoE experts to CPU while keeping intensive MLA operators on GPU via `sglang-kt` integration [doc/en/Kimi-K2.5.md:3-3]().
4.  **Flexible Precision**: Support for RAWINT4, AMXINT4, FP8, and BF16 methods [doc/en/Kimi-K2.5.md:84-84](), [doc/en/kt-kernel/deepseek-v3-sglang-tutorial.md:112-112]().

Sources: [doc/en/balance-serve.md:1-158](), [doc/en/Kimi-K2.5.md:1-153](), [doc/en/llama4.md:1-127](), [doc/en/fp8_kernel.md:1-76]()

---

# Page: Troubleshooting and FAQ

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/README.md](doc/README.md)
- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/en/DeepseekR1_V3_tutorial.md](doc/en/DeepseekR1_V3_tutorial.md)
- [doc/en/FAQ.md](doc/en/FAQ.md)
- [kt-kernel/python/cli/commands/version.py](kt-kernel/python/cli/commands/version.py)
- [kt-kernel/python/cli/i18n.py](kt-kernel/python/cli/i18n.py)
- [kt-kernel/python/cli/utils/environment.py](kt-kernel/python/cli/utils/environment.py)
- [kt-kernel/python/cli/utils/sglang_checker.py](kt-kernel/python/cli/utils/sglang_checker.py)

</details>



This page provides solutions to common issues encountered when installing, building, and running KTransformers. It covers both `kt-kernel` (inference) and `kt-sft` (fine-tuning) modules, addressing installation failures, runtime errors, performance problems, and model-specific issues.

---

## Installation and Environment Issues

### Unified CLI Diagnostics (`kt doctor`)

The `kt-cli` provides a built-in diagnostic tool to identify environment mismatches, missing dependencies, or hardware incompatibilities.

**Command**:
```bash
kt doctor
```

**Functionality**:
- **Python Check**: Verifies the current Python environment and version [kt-kernel/python/cli/i18n.py:122-122]().
- **Hardware Detection**: Identifies GPUs, VRAM, CPU cores, and NUMA topology [kt-kernel/python/cli/i18n.py:124-127]().
- **ISA Verification**: Specifically checks for `AVX2`, `AVX512`, and `AMX` which are critical for `kt-kernel` performance [kt-kernel/python/cli/i18n.py:138-139]().
- **Package Audit**: Checks versions of `kt-kernel`, `sglang-kt`, `torch`, and `transformers` [kt-kernel/python/cli/i18n.py:38-41]().

**Sources**: [kt-kernel/python/cli/i18n.py:120-142](), [kt-kernel/python/cli/utils/environment.py:63-72]()

---

### SGLang Installation Issues

KTransformers requires a specific fork of SGLang (`sglang-kt`) for optimal integration, particularly for features like the Triton MLA kernel [doc/en/DeepseekR1_V3_tutorial.md:96-97]().

**Problem**: `ImportError: No module named 'sglang'` or version mismatch.

**Diagnosis**:
The `kt-cli` checks for `sglang-kt` specifically to ensure the `kvcache-ai` fork is present [kt-kernel/python/cli/utils/sglang_checker.py:18-42](). It verifies if the package was installed from the fork's repository or as the `sglang-kt` package [kt-kernel/python/cli/utils/sglang_checker.py:51-53]().

**Solutions**:
1. **One-click install**: Run `./install.sh` from the root directory [kt-kernel/python/cli/utils/sglang_checker.py:195-197]().
2. **Pip install**: `pip install sglang-kt` [kt-kernel/python/cli/utils/sglang_checker.py:199-200]().
3. **Source install**: 
   ```bash
   pip install "third_party/sglang/python[all]"
   ```

**Sources**: [kt-kernel/python/cli/utils/sglang_checker.py:18-205](), [kt-kernel/python/cli/commands/version.py:18-50]()

---

### CPU Variant Detection and Overrides

`kt-kernel` uses runtime detection to load the most optimized C++ extension for your CPU.

**Logic Flow (Natural Language to Code Entities)**:

```mermaid
graph TD
    "Start_Import"["import kt_kernel"]
    "Detect_ISA"["environment.py: detect_cpu_info()"]
    "Env_Override"["Check KT_KERNEL_CPU_VARIANT"]
    "Load_Ext"["__init__.py: Load _kt_kernel_ext_{variant}"]
    "Doctor_Tool"["doctor.py: doctor_check_cpu_isa"]
    
    "Start_Import" --> "Detect_ISA"
    "Detect_ISA" --> "Env_Override"
    "Env_Override" --> |"None"| "Auto_Select"["Select based on AMX/AVX512/AVX2"]
    "Env_Override" --> |"Set"| "Manual_Select"["Force specific variant"]
    "Auto_Select" --> "Load_Ext"
    "Manual_Select" --> "Load_Ext"
    "Load_Ext" -.-> "Doctor_Tool"
```

**Common Variant Issues**:
| Symptom | Cause | Fix |
| :--- | :--- | :--- |
| `Illegal Instruction` | Binary uses AMX on non-AMX CPU | `export KT_KERNEL_CPU_VARIANT=avx512` |
| `Slow Inference` | Loaded `avx2` on `amx` CPU | Check BIOS for AMX/AVX512 enablement |
| `ModuleNotFound` | `.so` file missing for variant | Use `kt doctor` to check detected features [kt-kernel/python/cli/i18n.py:95-97]() |

**Sources**: [kt-kernel/python/cli/utils/environment.py:40-49](), [kt-kernel/python/cli/i18n.py:94-107](), [README.md:65-68]()

---

## Runtime and Performance Troubleshooting

### CUDA Out of Memory (OOM)

When running large models like DeepSeek-V3/R1 (671B) on limited VRAM (e.g., 24GB), memory pressure is high.

**Memory Optimization Rules**:
- **Expert Offloading**: KTransformers allows running the 671B model using as little as 14GB VRAM by offloading experts to DRAM [doc/en/DeepseekR1_V3_tutorial.md:52-52]().
- **KV Cache Fraction**: Adjust the proportion of VRAM allocated to the KV cache. V0.2.1 supports longer context (8K) in 24GB VRAM by integrating the Triton MLA kernel [doc/en/DeepseekR1_V3_tutorial.md:63-63]().
- **Multi-GPU**: If a single GPU OOMs, distribute the model across multiple GPUs using the multi-GPU configuration [doc/en/DeepseekR1_V3_tutorial.md:69-71]().

**Sources**: [doc/en/DeepseekR1_V3_tutorial.md:52-72](), [README.md:43-46]()

---

### Performance Bottlenecks

**Problem**: Inference speed is significantly lower than benchmarks.

**Diagnosis Tree**:

```mermaid
graph TD
    "Slow_Speed"["Low tokens/s"]
    "Check_CPU"["environment.py: CPUInfo.cores"]
    "Check_NUMA"["environment.py: CPUInfo.numa_nodes"]
    "Check_ISA"["environment.py: CPUInfo.instruction_sets"]
    
    "Slow_Speed" --> "Check_CPU"
    "Slow_Speed" --> "Check_NUMA"
    "Slow_Speed" --> "Check_ISA"
    
    "Check_CPU" --> |"Suboptimal"| "Fix: Align threads with physical cores"
    "Check_NUMA" --> |"Remote Memory Access"| "Fix: Use NUMA-aware allocation"
    "Check_ISA" --> |"AVX2 Fallback"| "Fix: Enable AMX/AVX512 in BIOS"
```

**Key Performance Factors**:
- **CPU Architecture**: AMX-based MoE kernels (V0.3+) provide significant speedups over standard implementations [doc/en/DeepseekR1_V3_tutorial.md:54-54]().
- **NUMA Topology**: On dual-socket systems, performance improves when utilizing both NUMA nodes correctly [doc/en/DeepseekR1_V3_tutorial.md:54-58]().
- **Memory Bandwidth**: Performance is often constrained by CPU memory bandwidth; ensure high-speed DRAM (e.g., DDR5-4800) is used [doc/en/DeepseekR1_V3_tutorial.md:65-78]().

**Sources**: [doc/en/DeepseekR1_V3_tutorial.md:52-78](), [kt-kernel/python/cli/utils/environment.py:40-61]()

---

## Model and Quantization FAQ

### Supported Quantization Methods

KTransformers supports multiple backends depending on hardware capabilities:

| Method | Target Hardware | Precision | Feature |
| :--- | :--- | :--- | :--- |
| **AMX-INT8** | Intel Sapphire Rapids+ | 8-bit | High-speed CPU MoE [README.md:39-39]() |
| **AMX-BF16** | Intel Sapphire Rapids+ | BF16 | Native precision [README.md:39-39]() |
| **IQ1_S/FP8** | Modern GPUs / CPUs | Mixed | Hybrid weights [README.md:43-43]() |
| **GGUF (Q4_K_M)** | General CPU | 4-bit | llama.cpp compatibility [doc/en/DeepseekR1_V3_tutorial.md:52-52]() |

**Sources**: [README.md:39-51](), [doc/en/DeepseekR1_V3_tutorial.md:52-60]()

---

### R1 "No Thinking" Issue

**Problem**: DeepSeek-R1 does not produce the `<think>` block or reasoning steps.

**Solution**:
This is often related to the prompt format or the specific quantization used. Ensure you are using the correct chat template and that the model has not been over-quantized in a way that affects its reasoning capabilities [doc/en/DeepseekR1_V3_tutorial.md:33-35]().

**Sources**: [doc/en/DeepseekR1_V3_tutorial.md:33-35]()

---

## kt-sft (Fine-Tuning) Troubleshooting

### Training Speed and Memory

**FAQ**: Why is KTransformers SFT faster than ZeRO-Offload?
**Answer**: KTransformers uses a heterogeneous training architecture that is 6-12x faster than ZeRO-Offload for large MoE models while using about half the CPU memory [README.md:100-101]().

**Common Issues**:
- **LLaMA-Factory Integration**: Ensure the environment is correctly set up using `kt-sft` mode in the CLI [kt-kernel/python/cli/i18n.py:59-59]().
- **Quantization in Training**: KTransformers supports INT8/INT4 quantization for CPU/GPU hybrid fine-tuning to fit ultra-large models [README.md:98-99]().

**Sources**: [README.md:91-103](), [kt-kernel/python/cli/i18n.py:58-60]()

---

## Common Error Messages and Solutions

| Error Message | Meaning | Solution |
| :--- | :--- | :--- |
| `SGLang is not installed` | Missing serving dependency | Run `pip install sglang-kt` or `install.sh` [kt-kernel/python/cli/utils/sglang_checker.py:191-200](). |
| `CUDA Version: Not found` | NVIDIA drivers or toolkit missing | Check `nvidia-smi` and ensure drivers are installed [kt-kernel/python/cli/utils/environment.py:192-207](). |
| `version_not_installed` | A required package is missing | Use `kt doctor` to identify the missing component [kt-kernel/python/cli/i18n.py:42-42](). |
| `Failed to install system deps` | OS package manager error | Manually install required system libraries (e.g., `libnuma-dev`) [kt-kernel/python/cli/i18n.py:90-93](). |

**Sources**: [kt-kernel/python/cli/utils/sglang_checker.py:155-205](), [kt-kernel/python/cli/i18n.py:32-107](), [kt-kernel/python/cli/utils/environment.py:192-218]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-pypi.yml](.github/workflows/release-pypi.yml)
- [README.md](README.md)
- [doc/README.md](doc/README.md)
- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/en/DeepseekR1_V3_tutorial.md](doc/en/DeepseekR1_V3_tutorial.md)
- [doc/en/FAQ.md](doc/en/FAQ.md)
- [doc/en/kt-kernel/experts-sched-Tutorial.md](doc/en/kt-kernel/experts-sched-Tutorial.md)
- [kt-kernel/CMakeLists.txt](kt-kernel/CMakeLists.txt)
- [kt-kernel/README.md](kt-kernel/README.md)
- [kt-kernel/README_zh.md](kt-kernel/README_zh.md)
- [kt-kernel/ext_bindings.cpp](kt-kernel/ext_bindings.cpp)
- [kt-kernel/install.sh](kt-kernel/install.sh)
- [kt-kernel/python/__init__.py](kt-kernel/python/__init__.py)
- [kt-kernel/python/cli/__init__.py](kt-kernel/python/cli/__init__.py)
- [kt-kernel/python/experts.py](kt-kernel/python/experts.py)
- [kt-kernel/python/utils/amx.py](kt-kernel/python/utils/amx.py)
- [kt-kernel/python/utils/loader.py](kt-kernel/python/utils/loader.py)
- [kt-kernel/setup.py](kt-kernel/setup.py)
- [version.py](version.py)

</details>



This glossary provides definitions and technical details for terms, jargon, and domain-specific concepts used within the KTransformers codebase. It is intended to help onboarding engineers navigate the hybrid CPU-GPU architecture and the specialized high-performance kernels.

## Core Concepts & Architecture

### MoE (Mixture of Experts)
A model architecture where only a subset of parameters (experts) are activated for each input token. KTransformers specializes in heterogeneous MoE inference, where "hot" experts are placed on the GPU and "cold" experts are placed on the CPU or Disk [README.md:14-17]().

### MLA (Multi-head Latent Attention)
An attention mechanism used in models like DeepSeek-V3/R1 that reduces KV cache memory usage by compressing keys and values into a latent vector. KTransformers integrates Triton-based MLA kernels for efficient processing [doc/en/DeepseekR1_V3_tutorial.md:96-97]().

### NUMA (Non-Uniform Memory Access)
A memory design used in multi-socket systems where memory access time depends on the memory location relative to the processor. KTransformers implements NUMA-aware memory management and thread pools to minimize cross-socket latency [kt-kernel/README.md:45](), [kt-kernel/ext_bindings.cpp:22-23]().

### GGUF
A binary file format for storing models for inference with `llama.cpp` and `llamafile`. KTransformers uses GGUF for its universal CPU backend and provides loaders to map GGUF tensors to internal structures [kt-kernel/python/utils/loader.py:6-7](), [kt-kernel/README.md:32]().

### KGroup
A quantization technique where weights are grouped, and each group has its own scale factor. Specifically used in the `AMXInt4_KGroup_MOE` operator for models like Kimi-K2 [kt-kernel/python/utils/amx.py:20-21]().

## Module Definitions

| Term | Definition |
| :--- | :--- |
| **kt-kernel** | The core C++/CUDA module containing high-performance inference kernels (AMX, AVX, etc.) [README.md:55-57](). |
| **kt-sft** | The fine-tuning module that integrates with LLaMA-Factory for resource-efficient training [README.md:89-91](). |
| **sglang-kt** | A specialized build of the SGLang frontend optimized for KTransformers integration [README.md:30](), [.github/workflows/release-pypi.yml:25-26](). |
| **balance_serve** | A multi-concurrency backend engine supporting continuous batching and chunked prefill [README.md:41](). |
| **CPUInfer** | The C++ class responsible for managing CPU-side execution threads and task enqueuing [kt-kernel/ext_bindings.cpp:22](). |
| **WorkerPool** | A thread pool management system, often divided into NUMA-specific subpools for parallel execution [kt-kernel/ext_bindings.cpp:23](). |

**Sources:** [README.md:14-17](), [kt-kernel/README.md:55-57](), [kt-kernel/ext_bindings.cpp:22-23]().

## Hardware Acceleration & Kernels

### AMX (Advanced Matrix Extensions)
Intel's hardware acceleration for matrix operations (found in Sapphire Rapids and newer). KTransformers provides several AMX-specific operators:
*   **AMXINT4 / AMXINT8**: Quantized integer backends for MoE experts [kt-kernel/python/utils/amx.py:18-19]().
*   **AMXBF16**: Native Brain Floating Point 16-bit support [kt-kernel/python/utils/amx.py:22]().
*   **RAWINT4**: An AMX-based backend specifically for KGroup-style weights [kt-kernel/python/utils/amx.py:31]().

### llamafile Backend
A universal CPU backend built on `llamafile` that supports AVX2 and AVX512. It is used as a fallback for non-AMX CPUs or for models provided in GGUF format [kt-kernel/README.md:44](), [kt-kernel/ext_bindings.cpp:72-75]().

### CRTP (Curiously Recurring Template Pattern)
A C++ design pattern used in the kernel implementation to achieve compile-time polymorphism without the overhead of virtual functions. This is used in the native BF16 MoE implementation [kt-kernel/ext_bindings.cpp:46]().

### TP_MOE
The C++ template class representing a Tensor Parallel MoE operator. It handles the logic for distributing expert computation across threads and NUMA nodes [kt-kernel/ext_bindings.cpp:179]().

**Sources:** [kt-kernel/python/utils/amx.py:18-31](), [kt-kernel/ext_bindings.cpp:46-75]().

## System Data Flow & Logic

### Physical-to-Logical Map
A mapping used during weight loading to associate physical expert indices in a file with the logical expert IDs used by the model architecture. This is critical for Tensor Parallelism where different nodes handle different expert subsets [kt-kernel/ext_bindings.cpp:201-205]().

### Deferred Experts
An optimization strategy where certain expert computations are delayed or scheduled differently to balance load between CPU and GPU [kt-kernel/python/utils/amx.py:160]().

### Prefill Strategies
*   **Layerwise Prefill**: Processing the prefill stage one layer at a time.
*   **Chunked Prefill**: Breaking large input prompts into smaller "chunks" to prevent OOM and improve scheduling in multi-concurrency scenarios [README.md:41]().

### Continuous Batching
A scheduling technique implemented in the `balance_serve` backend that allows new requests to be added to a batch as soon as others finish [README.md:41]().

### System Architecture: Request to Kernel
The following diagram bridges the high-level serving concepts to the low-level C++ entities.

**Diagram: Inference Request Lifecycle**
```mermaid
graph TD
    subgraph "Natural Language / User Space"
        A["User Prompt (OpenAI API)"] --> B["ktransformers.server.main"]
    end

    subgraph "Python Logic Space"
        B --> C["Inference Engine (balance_serve)"]
        C --> D["KTMoEWrapper (Factory)"]
        D --> E["AMXMoEWrapper / BaseMoEWrapper"]
    end

    subgraph "C++ Entity Space (kt-kernel)"
        E -- "calls" --> F["CPUInfer::enqueue"]
        F -- "schedules" --> G["WorkerPool"]
        G -- "executes" --> H["TP_MOE<T>::forward"]
        H -- "dispatches" --> I["Native BF16 / FP8 Kernels"]
    end
```
**Sources:** [README.md:41](), [kt-kernel/python/utils/amx.py:139-163](), [kt-kernel/ext_bindings.cpp:22-23](), [kt-kernel/ext_bindings.cpp:179]().

## Memory & Buffers

### KExpertsCPUBuffer
A Python-side wrapper for managing CPU memory buffers used during MoE inference. It handles allocation and ensures memory is aligned for high-performance kernels.

### Injection Rules
YAML-based configuration files that define how standard PyTorch modules (like `Linear` or `MoE`) should be replaced by KTransformers' optimized kernels during model loading [README.md:48]().

### MTP Weights
Multi-Token Prediction weights, supported in newer models like GLM-5.1, allowing the model to predict multiple future tokens in a single forward pass [README.md:23]().

**Diagram: Weight Loading Pipeline**
```mermaid
graph LR
    subgraph "Weight Source"
        ST[".safetensors / .gguf files"]
    end

    subgraph "Loaders (Python)"
        L["SafeTensorLoader / GGUFReader"]
    end

    subgraph "Kernel Buffers (C++)"
        B["load_weights interface"]
    end

    ST --> L
    L -- "physical_to_logical_map" --> B
    B -- "NUMA-sharded" --> TP["TP_MOE Weights"]
```
**Sources:** [kt-kernel/python/utils/loader.py:102-115](), [kt-kernel/ext_bindings.cpp:201-205]().

## Quantization Formats

| Format | Description |
| :--- | :--- |
| **FP8** | 8-bit floating point, used for high-performance DeepSeek-V3/R1 inference [kt-kernel/python/utils/amx.py:21](). |
| **BF16** | Bfloat16, native precision for many modern LLMs, supported via AVX512-BF16 or AMX [kt-kernel/python/utils/amx.py:22](). |
| **INT4 / INT8** | Standard integer quantization, optimized via AMX VNNI instructions [kt-kernel/python/utils/amx.py:18-19](). |
| **RAWINT4** | KTransformers-specific format for KGroup weights where scales are handled separately from the 4-bit integer payload [kt-kernel/python/utils/amx.py:31](). |
| **GPTQ_INT4** | GPTQ 4-bit integer quantization, supported via AVX2 and AVX-VNNI backends [kt-kernel/python/utils/amx.py:26-28](). |

**Sources:** [kt-kernel/python/utils/amx.py:18-31](), [kt-kernel/README.md:30-33]().