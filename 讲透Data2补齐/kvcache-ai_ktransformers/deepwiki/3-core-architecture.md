<!-- source: DeepWiki mcp.deepwiki.com · repo kvcache-ai/ktransformers · page 3 Core Architecture · fetched 2026-11-22 -->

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

