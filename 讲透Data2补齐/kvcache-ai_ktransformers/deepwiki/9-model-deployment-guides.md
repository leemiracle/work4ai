<!-- source: DeepWiki mcp.deepwiki.com · repo kvcache-ai/ktransformers · page 9 Model Deployment Guides · fetched 2026-11-22 -->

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

