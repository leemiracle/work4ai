<!-- source: DeepWiki mcp.deepwiki.com · repo kvcache-ai/ktransformers · page 1 Overview · fetched 2026-11-19 -->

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

