# Page: BitNet.cpp Overview

# BitNet.cpp Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



## Purpose

BitNet.cpp is the official inference framework for 1-bit LLMs such as BitNet b1.58. It provides optimized kernels for fast, lossless inference on CPU and GPU; NPU support is described as planned. This page gives a high-level overview. For model and hardware compatibility, see [Supported Models and Hardware](#1.1); for performance comparisons, see [Performance Benchmarks](#1.2).

Sources: [README.md:50-56]()

## Key Capabilities

BitNet.cpp focuses on efficient inference for 1-bit models, with CPU and GPU support and optimized kernels. The project also reports CPU performance and energy-efficiency gains; detailed comparisons belong on [Performance Benchmarks](#1.2). Model families, embedding models, CPU architectures, and kernel types are covered in [Supported Models and Hardware](#1.1).

| Capability | High-level description |
|---|---|
| 1-bit LLM inference | Framework for models such as BitNet b1.58 |
| CPU and GPU inference | Optimized kernels are available for both; NPU support is planned |
| Embedding models | The README announces BitNet-embedding-0.6B and BitNet-embedding-270M, including I2_S conversion support on x86 CPUs |

Sources: [README.md:20-26](), [README.md:50-56]()

## Architecture Overview

At a high level, the repository describes BitNet.cpp as an inference framework and points to separate materials for CPU optimization, GPU inference, and embedding conversion. The diagram connects these user-facing areas to the named documentation and repository paths; it does not imply a detailed internal call sequence.

### System Component Architecture

```mermaid
flowchart LR
    User["Inference user"] --> Framework["BitNet.cpp inference framework"]
    Framework --> CPU["CPU inference"]
    Framework --> GPU["GPU inference"]
    Framework --> Embedding["Embedding models"]
    CPU --> CPU_README["src/README.md"]
    GPU --> GPU_README["gpu/README.md"]
    Embedding --> EMB_GUIDE["docs/bitnet-embeddings-i2s-guide.md"]
```

Sources: [README.md:26-30](), [README.md:50-54]()

### Documentation and Code-Entity Map

```mermaid
flowchart TB
    OVERVIEW["BitNet.cpp Overview"] --> README["README.md"]
    README --> CPU["CPU inference optimization"]
    README --> GPU["GPU inference kernel"]
    README --> EMB["Embedding conversion and inference"]
    CPU --> SRC["src/README.md"]
    GPU --> GPU_PATH["gpu/README.md"]
    EMB --> GUIDE["docs/bitnet-embeddings-i2s-guide.md"]
```

Sources: [README.md:26-30](), [README.md:50-54]()

## Core Components

### Inference Framework

The README characterizes BitNet.cpp as the official inference framework for 1-bit LLMs and highlights CPU and GPU inference. Details of the implementation are outside the scope of this overview; see [Technical Architecture](#4) in the wiki for the deeper system description.

Sources: [README.md:50-56]()

### Model and Embedding Support

The README highlights BitNet-b1.58-2B-4T as an official language model and announces the BitNet-embedding-0.6B and BitNet-embedding-270M models. For the supported model list, CPU architectures, and kernel types, see [Supported Models and Hardware](#1.1).

Sources: [README.md:20-24](), [README.md:32-34](), [README.md:60-68](), [README.md:75-88]()

### CPU and GPU Optimization

The project describes optimized inference kernels for CPU and GPU. It also points to CPU inference optimization work and an official GPU inference kernel. This overview does not detail kernel internals; see [Technical Architecture](#4). For reported performance results, see [Performance Benchmarks](#1.2).

Sources: [README.md:28-30](), [README.md:50-56]()

## Supported Models

The README identifies BitNet-b1.58-2B-4T as an official BitNet b1.58 model and lists two embedding models. The child page [Supported Models and Hardware](#1.1) covers model coverage, compatible CPU architectures, and kernel types in more detail.

Sources: [README.md:32-34](), [README.md:60-68](), [README.md:75-88]()

## Typical Workflow

At a high level, users select a supported model and run it with BitNet.cpp on a supported CPU or GPU. Model preparation and inference steps are documented in the wiki’s [Getting Started](#2) and [Running Inference](#3) sections.

Sources: [README.md:50-54]()

## Key Design Principles

The README emphasizes fast, lossless inference for 1-bit models and optimized kernels for CPU and GPU. It also reports energy reductions alongside CPU speedups. The implementation details and benchmark methodology are left to the relevant child pages.

Sources: [README.md:50-56]()

## Related Documentation

- For supported models, CPU architectures, and kernel types: [Supported Models and Hardware](#1.1)
- For CPU performance and energy comparisons: [Performance Benchmarks](#1.2)
- For installation and model setup: [Getting Started](#2)
- For inference modes and deployment: [Running Inference](#3)
- For implementation details: [Technical Architecture](#4)

Sources: [README.md:50-56]()

---

# Page: Supported Models and Hardware

# Supported Models and Hardware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/header_model_release.png](assets/header_model_release.png)
- [setup_env.py](setup_env.py)

</details>



## Purpose and scope

This page lists Hugging Face repositories recognized by `setup_env.py`, including the BitNet embedding models, and describes the CPU architecture and quantization-type mappings present in the provided configuration. It distinguishes repository support from claims about per-model kernel compatibility: the configuration lists kernel types by architecture, not separately for each model. [setup_env.py:13-70]()

Sources: [setup_env.py:13-70]()

## Overview

BitNet.cpp is described as an inference framework for 1-bit LLMs, with optimized inference on CPU and GPU. The CPU configuration in `setup_env.py` maps `arm64` to `i2_s` and `tl1`, and `x86_64` to `i2_s` and `tl2`. These are architecture-level supported quantization types; the registry does not specify a separate kernel assignment for each model. [README.md:50-54]()[setup_env.py:67-70]()

Sources: [README.md:50-54](), [setup_env.py:67-70]()

## Supported Models

### Hugging Face models registered in `setup_env.py`

The `SUPPORTED_HF_MODELS` dictionary maps Hugging Face repository identifiers to local model names. The table below reproduces those registry entries. Model sizes are included only where the supplied README states them; registry membership alone does not establish a model’s parameter count or per-model kernel compatibility. [setup_env.py:13-65]()

| Hugging Face repository | Local model name | Category or size stated in README |
|---|---|---|
| `1bitLLM/bitnet_b1_58-large` | `bitnet_b1_58-large` | — |
| `1bitLLM/bitnet_b1_58-3B` | `bitnet_b1_58-3B` | — |
| `HF1BitLLM/Llama3-8B-1.58-100B-tokens` | `Llama3-8B-1.58-100B-tokens` | — |
| `tiiuae/Falcon3-7B-Instruct-1.58bit` | `Falcon3-7B-Instruct-1.58bit` | — |
| `tiiuae/Falcon3-7B-1.58bit` | `Falcon3-7B-1.58bit` | — |
| `tiiuae/Falcon3-10B-Instruct-1.58bit` | `Falcon3-10B-Instruct-1.58bit` | — |
| `tiiuae/Falcon3-10B-1.58bit` | `Falcon3-10B-1.58bit` | — |
| `tiiuae/Falcon3-3B-Instruct-1.58bit` | `Falcon3-3B-Instruct-1.58bit` | — |
| `tiiuae/Falcon3-3B-1.58bit` | `Falcon3-3B-1.58bit` | — |
| `tiiuae/Falcon3-1B-Instruct-1.58bit` | `Falcon3-1B-Instruct-1.58bit` | — |
| `microsoft/BitNet-b1.58-2B-4T` | `BitNet-b1.58-2B-4T` | Official BitNet b1.58 model; 2.4B parameters |
| `tiiuae/Falcon-E-3B-Instruct` | `Falcon-E-3B-Instruct` | — |
| `tiiuae/Falcon-E-1B-Instruct` | `Falcon-E-1B-Instruct` | — |
| `tiiuae/Falcon-E-3B-Base` | `Falcon-E-3B-Base` | — |
| `tiiuae/Falcon-E-1B-Base` | `Falcon-E-1B-Base` | — |
| `microsoft/bitnet-embedding-0.6b` | `bitnet-embedding-0.6b` | Embedding model; 0.6B parameters |
| `microsoft/bitnet-embedding-270m` | `bitnet-embedding-270m` | Embedding model; 270M parameters |

The two embedding repositories are part of the same registry as the language-model repositories. The README describes them as CPU embedding models and states that I2_S conversion is supported on x86 CPUs. [setup_env.py:59-64]()[README.md:20-24]()[README.md:75-87]()

Sources: [setup_env.py:13-65](), [README.md:20-24](), [README.md:75-87]()

### Registry lookup and model preparation flow

`get_model_name()` looks up a registered model’s local name when `args.hf_repo` is supplied. `prepare_model()` uses that name to form the model directory, downloads the repository with `huggingface-cli`, then prepares a GGUF file for the selected quantization type. For I2_S, the shown path converts to F32 GGUF first and then invokes `llama-quantize`; TL-prefixed types use the HF-to-GGUF converter with the selected output type. [setup_env.py:93-96]()[setup_env.py:115-156]()

**Diagram: Hugging Face repository to local GGUF preparation**

```mermaid
flowchart LR
    HF["Hugging Face repository"]
    REG["SUPPORTED_HF_MODELS"]
    NAME["get_model_name()"]
    PREP["prepare_model()"]
    DOWNLOAD["huggingface-cli download"]
    CONVERT["utils/convert-hf-to-gguf-bitnet.py"]
    F32["ggml-model-f32.gguf"]
    QUANT["llama-quantize"]
    I2S["ggml-model-i2_s.gguf"]
    TL["TL output GGUF"]

    HF --> REG
    REG --> NAME
    NAME --> PREP
    PREP --> DOWNLOAD
    DOWNLOAD --> CONVERT
    CONVERT --> F32
    F32 --> QUANT
    QUANT --> I2S
    CONVERT --> TL
```

Sources: [setup_env.py:93-96](), [setup_env.py:115-156]()

## Hardware Support

### CPU architecture compatibility

`ARCH_ALIAS` normalizes the machine strings shown in the table to the architecture keys used by the quantization configuration. `system_info()` returns the operating-system name and the normalized architecture. The supported types configured for those architecture keys are listed in the final column. [setup_env.py:67-70]()[setup_env.py:81-91]()

| Normalized architecture | Machine strings recognized by `ARCH_ALIAS` | Configured quantization types |
|---|---|---|
| `arm64` | `aarch64`, `arm64`, `ARM64` | `i2_s`, `tl1` |
| `x86_64` | `AMD64`, `x86`, `x86_64` | `i2_s`, `tl2` |

These mappings describe architecture names and configured quantization choices. The supplied configuration does not specify SIMD instruction requirements, minimum CPU generations, or support for architectures outside these aliases. [setup_env.py:67-70]()[setup_env.py:81-91]()

Sources: [setup_env.py:67-70](), [setup_env.py:81-91]()

### Architecture detection and configuration flow

The system obtains the raw machine identifier through `platform.machine()` and normalizes it with `ARCH_ALIAS`. `SUPPORTED_QUANT_TYPES` uses the normalized names as keys, linking architecture detection to the available quantization choices. [setup_env.py:67-70]()[setup_env.py:81-91]()

**Diagram: Machine identifier to configured quantization types**

```mermaid
flowchart LR
    MACHINE["platform.machine()"]
    INFO["system_info()"]
    ALIAS["ARCH_ALIAS"]
    ARM["arm64"]
    X86["x86_64"]
    ARM_TYPES["SUPPORTED_QUANT_TYPES: i2_s, tl1"]
    X86_TYPES["SUPPORTED_QUANT_TYPES: i2_s, tl2"]

    MACHINE --> INFO
    INFO --> ALIAS
    ALIAS --> ARM
    ALIAS --> X86
    ARM --> ARM_TYPES
    X86 --> X86_TYPES
```

Sources: [setup_env.py:67-70](), [setup_env.py:81-91]()

### Setup-time architecture and quantization flow

`prepare_model()` obtains the normalized architecture through `system_info()` and reads the requested quantization type from the arguments. The registry `SUPPORTED_QUANT_TYPES` expresses the architecture-to-type mapping; the supplied excerpt does not include the argument-parser implementation, so it does not establish parser validation behavior. [setup_env.py:67-70]()[setup_env.py:115-120]()

**Diagram: Setup configuration entities**

```mermaid
flowchart TB
    USER["Selected model repository and quantization type"]
    PREP["prepare_model()"]
    SYSTEM["system_info()"]
    ARCH["Normalized architecture"]
    TYPES["SUPPORTED_QUANT_TYPES"]
    MODEL["SUPPORTED_HF_MODELS"]
    GGUF["GGUF preparation path"]

    USER --> PREP
    PREP --> SYSTEM
    SYSTEM --> ARCH
    ARCH --> TYPES
    PREP --> MODEL
    PREP --> GGUF
```

Sources: [setup_env.py:13-70](), [setup_env.py:93-96](), [setup_env.py:115-156]()

## Quantization Kernel Types

### I2_S

I2_S is configured for both `arm64` and `x86_64`. In `prepare_model()`, the I2_S path converts the Hugging Face model to F32 GGUF and then calls `llama-quantize` with `I2_S`. When `quant_embd` is enabled, the invocation includes `--token-embedding-type f16`; otherwise it uses the non-embedding-specific invocation. The executable path differs for Windows and non-Windows platforms. [setup_env.py:67-70]()[setup_env.py:132-152]()

Sources: [setup_env.py:67-70](), [setup_env.py:132-152]()

### TL1

TL1 is configured for `arm64`. For any selected quantization type beginning with `tl`, `prepare_model()` invokes `utils/convert-hf-to-gguf-bitnet.py` with that type as `--outtype` and includes `--quant-embd`. The shown `gen_code()` logic copies TL1 preset-kernel files when the architecture is `arm64`, pretuned kernels are requested, and the selected type is `tl1`; the excerpt does not provide enough detail to characterize the kernel implementation itself. [setup_env.py:67-70]()[setup_env.py:132-137]()[setup_env.py:162-175]()

Sources: [setup_env.py:67-70](), [setup_env.py:132-137](), [setup_env.py:162-175]()

### TL2

TL2 is configured for `x86_64`. It follows the TL-prefixed conversion branch described above. The shown code-generation excerpt begins a separate `tl2` preset-kernel case, but its continuation is not included in the provided file contents. [setup_env.py:67-70]()[setup_env.py:132-137]()[setup_env.py:162-176]()

Sources: [setup_env.py:67-70](), [setup_env.py:132-137](), [setup_env.py:162-176]()

## Hardware-Kernel Compatibility Matrix

The matrix below summarizes the architecture-level quantization mappings in `SUPPORTED_QUANT_TYPES`. It does not imply that every model has been independently validated for every listed combination. [setup_env.py:67-70]()

| CPU architecture | I2_S | TL1 | TL2 |
|---|---:|---:|---:|
| `arm64` | Supported in configuration | Supported in configuration | Not listed |
| `x86_64` | Supported in configuration | Not listed | Supported in configuration |

The README specifically describes I2_S conversion support for the embedding models on x86 CPUs. It does not state that embedding-model support for TL1 or TL2 is available. [README.md:20-24]()[README.md:75-87]()

Sources: [setup_env.py:67-70](), [README.md:20-24](), [README.md:75-87]()

## Model and hardware support in code

The names used in the model list connect directly to the setup implementation: `SUPPORTED_HF_MODELS` resolves a repository to its local directory name; `prepare_model()` downloads and converts the model; architecture aliases map the host to `arm64` or `x86_64`; and `SUPPORTED_QUANT_TYPES` records the configured quantization types for those architecture keys. [setup_env.py:13-70]()[setup_env.py:81-91]()[setup_env.py:93-96]()[setup_env.py:115-156]()

**Diagram: Natural-language model and CPU concepts mapped to code entities**

```mermaid
flowchart LR
    REPOS["Supported Hugging Face models"]
    REG["SUPPORTED_HF_MODELS"]
    LOCAL["Local model name"]
    GET["get_model_name()"]
    SETUP["prepare_model()"]
    CPU["Host CPU architecture"]
    DETECT["system_info()"]
    MAP["ARCH_ALIAS"]
    QUANTS["SUPPORTED_QUANT_TYPES"]
    CONVERT["GGUF conversion and quantization"]

    REPOS --> REG
    REG --> LOCAL
    LOCAL --> GET
    GET --> SETUP
    CPU --> DETECT
    DETECT --> MAP
    MAP --> QUANTS
    SETUP --> CONVERT
    QUANTS --> CONVERT
```

Sources: [setup_env.py:13-70](), [setup_env.py:81-96](), [setup_env.py:115-156]()

## Scope notes

The model registry, architecture aliases, quantization mapping, and preparation branches described here are limited to the supplied portions of `setup_env.py`. The README excerpts supplied here identify the official `BitNet-b1.58-2B-4T` model and the two embedding models, and describe the embedding models’ x86 I2_S support. Kernel instruction details, per-model parameter data beyond the values explicitly stated above, system requirements, and complete code-generation behavior are not asserted here because they are not established by the supplied excerpts. [README.md:20-24]()[README.md:62-87]()[setup_env.py:13-176]()

Sources: [README.md:20-24](), [README.md:62-87](), [setup_env.py:13-176]()

---

# Page: Performance Benchmarks

# Performance Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/bitnet_b1.58_2b_benchmark.png](assets/bitnet_b1.58_2b_benchmark.png)
- [assets/embedding_prefill_0.6B.png](assets/embedding_prefill_0.6B.png)
- [assets/embedding_prefill_270M.png](assets/embedding_prefill_270M.png)
- [assets/performance.png](assets/performance.png)
- [src/assets/performance_comparison_amd_epyc.png](src/assets/performance_comparison_amd_epyc.png)
- [src/assets/performance_comparison_cobalt100_dotprod.png](src/assets/performance_comparison_cobalt100_dotprod.png)
- [src/assets/performance_comparison_i7-13800h.png](src/assets/performance_comparison_i7-13800h.png)
- [utils/test_power.sh](utils/test_power.sh)

</details>



This page presents comprehensive performance benchmark results for BitNet.cpp across different hardware platforms, quantization schemes, and optimization configurations. These benchmarks demonstrate the speedups, energy efficiency improvements, and throughput characteristics of 1-bit LLM inference compared to baseline implementations.

For information about the specific models tested and their hardware compatibility, see [Supported Models and Hardware](#1.1). For details on kernel implementations that enable these performance gains, see [Kernel Architecture and Code Generation](#4.4) and [CPU Optimizations](#4.5).

## Performance Overview

BitNet.cpp delivers significant performance improvements for 1-bit LLM inference through specialized kernels and optimization strategies:

| Platform | Speedup Range | Energy Reduction | Reference Speed |
|----------|---------------|------------------|-----------------|
| ARM CPUs | 1.37x - 5.07x | 55.4% - 70.0% | Larger models show greater gains |
| x86 CPUs | 2.37x - 6.17x | 71.9% - 82.2% | Larger models show greater gains |
| Latest optimizations | +1.15x - 2.1x | Additional improvement | Over original implementation |

**Large Model Capability**: BitNet.cpp can run a 100B BitNet b1.58 model on a single CPU at 5-7 tokens per second, comparable to human reading speed.

Sources: [README.md:11]()

```mermaid
graph TB
    subgraph "Benchmark Architecture"
        MODEL["Model Files<br/>(GGUF format)"]
        BENCH_SCRIPT["e2e_benchmark.py"]
        LLAMA_BENCH["llama-bench binary"]
        
        subgraph "Kernel Configurations"
            I2S["I2_S Kernels"]
            TL1["TL1 Kernels<br/>(ARM)"]
            TL2["TL2 Kernels<br/>(x86)"]
        end
        
        subgraph "Measurement Points"
            PP["Prompt Processing<br/>(pp128/pp512)"]
            TG["Token Generation<br/>(tg128)"]
            THROUGHPUT["Throughput<br/>(tokens/s)"]
            ENERGY["Energy Consumption"]
        end
        
        subgraph "Configuration Variables"
            THREADS["Thread Count<br/>(1-16)"]
            BLOCK_SIZE["Block Sizes<br/>ROW_BLOCK_SIZE<br/>COL_BLOCK_SIZE"]
            PARALLEL["Parallelism<br/>PARALLEL_SIZE"]
            EMBED_Q["Embedding Quantization"]
        end
    end
    
    MODEL --> BENCH_SCRIPT
    BENCH_SCRIPT --> LLAMA_BENCH
    LLAMA_BENCH --> I2S
    LLAMA_BENCH --> TL1
    LLAMA_BENCH --> TL2
    
    I2S --> PP
    TL1 --> PP
    TL2 --> PP
    PP --> TG
    TG --> THROUGHPUT
    TG --> ENERGY
    
    THREADS --> LLAMA_BENCH
    BLOCK_SIZE --> I2S
    BLOCK_SIZE --> TL1
    BLOCK_SIZE --> TL2
    PARALLEL --> LLAMA_BENCH
    EMBED_Q --> MODEL
```

Sources: [README.md:250-294](), [src/README.md:1-205]()

## Platform-Specific Performance

### ARM CPU Performance

ARM implementations utilize NEON SIMD instructions with optional DOTPROD extensions. The TL1 kernel provides optimized 1-bit weight operations specifically designed for ARM architectures.

**Key Characteristics**:
- Speedup range: 1.37x - 5.07x
- Energy reduction: 55.4% - 70.0%
- Kernel type: I2_S, TL1
- SIMD width: 128-bit (NEON)

Sources: [README.md:11](), [README.md:61-66](), [src/README.md:202-205]()

### x86 CPU Performance

x86 implementations leverage AVX2 instructions for 256-bit SIMD operations. The TL2 kernel is specifically tuned for x86 cache hierarchies and instruction sets.

**Key Characteristics**:
- Speedup range: 2.37x - 6.17x
- Energy reduction: 71.9% - 82.2%
- Kernel type: I2_S, TL2
- SIMD width: 256-bit (AVX2)

Sources: [README.md:11](), [README.md:56-60]()

## Recent Optimization Results

The latest optimization update introduces parallel kernel implementations, native I2_S GEMM/GEMV support, and embedding quantization. These improvements stack on top of the base performance gains.

**Optimization Features**:
- **Parallel Weight & Activation Computation**: Multiple rows/columns processed per kernel call
- **Native I2_S GEMM/GEMV**: Integrated into `ggml.c` for seamless inference pipeline
- **Configurable Tiling**: Tunable block sizes in `include/gemm-config.h`
- **Embedding Quantization**: Q6_K format reduces memory footprint

**Additional Speedup**: 1.15x to 2.1x over original implementation

Sources: [README.md:13](), [src/README.md:1-18]()

### Kernel Parallelization Strategy Performance

The parallel kernel implementation supports two strategies with measurably different performance characteristics:

```mermaid
graph LR
    subgraph "Parallelization Strategies"
        NP["No Parallel<br/>Sequential processing"]
        WP["Weight Parallel<br/>Multiple rows/cols"]
        AP["Activation Parallel<br/>Amortized unpacking"]
    end
    
    subgraph "Use Cases"
        GEMV["GEMV<br/>1×N matrices"]
        GEMM["GEMM<br/>M×N matrices"]
    end
    
    subgraph "Performance Impact"
        LAUNCH["Kernel Launch<br/>Overhead"]
        UNPACK["I2_S Unpack<br/>Cost"]
    end
    
    NP --> GEMV
    WP --> GEMV
    WP --> GEMM
    AP --> GEMM
    
    WP -.reduces.-> LAUNCH
    AP -.amortizes.-> UNPACK
```

**Test Configuration**: AMD EPYC 7V13 (x86), 1 thread, time in milliseconds (mean±std)

| Matrix Size | No Parallel | Weight Parallel | Activation Parallel |
|-------------|-------------|-----------------|---------------------|
| [1, 2048] × [2048, 2048] | 0.075±0.012 | **0.058±0.007** | 0.076±0.011 |
| [32, 2048] × [2048, 2048] | 2.400±0.041 | 1.599±0.020 | **1.202±0.018** |
| [128, 2048] × [2048, 2048] | 10.820±0.039 | 6.458±0.168 | **5.805±0.039** |
| [256, 2048] × [2048, 2048] | 21.669±0.080 | 12.739±0.183 | **11.882±0.040** |
| [512, 2048] × [2048, 2048] | 43.257±0.083 | 25.680±0.335 | **23.342±0.082** |
| [2048, 2048] × [2048, 2048] | 173.175±0.214 | 103.112±0.552 | **93.276±0.612** |
| [128, 2048] × [2048, 8192] | 43.345±0.090 | 25.541±0.239 | **23.528±0.052** |
| [128, 8192] × [8192, 2048] | 38.085±0.162 | 23.866±0.096 | **22.569±0.132** |

**Observation**: Weight Parallel performs best for GEMV operations (single row), while Activation Parallel excels for GEMM operations (multiple rows) where I2_S unpacking cost can be amortized.

Sources: [src/README.md:50-76]()

## Detailed Hardware Benchmarks

### AMD EPYC 7V13 Multi-Threading Scaling

**Test Configuration**:
- Model: `microsoft/BitNet-b1.58-2B-4T`
- Workload: 128 prompt tokens (pp128) + 128 generated tokens (tg128)
- Method: Activation Parallel
- Threads: 1, 2, 4, 8, 12, 16

The benchmark demonstrates near-linear scaling with thread count for both the original and optimized implementations, with optimized kernels maintaining 1.5-2.0x advantage across all thread counts.

```mermaid
graph TB
    subgraph "Performance Scaling Pattern"
        T1["1 Thread<br/>Baseline"]
        T2["2 Threads<br/>~1.9x speedup"]
        T4["4 Threads<br/>~3.7x speedup"]
        T8["8 Threads<br/>~7.0x speedup"]
        T12["12 Threads<br/>~9.5x speedup"]
        T16["16 Threads<br/>~11.5x speedup"]
    end
    
    T1 --> T2
    T2 --> T4
    T4 --> T8
    T8 --> T12
    T12 --> T16
    
    NOTE["Note: Optimized kernels<br/>maintain consistent<br/>advantage at all scales"]
```

Sources: [src/README.md:150-165]()

### Intel i7-13800H Performance

**Test Configuration**:
- Model: `microsoft/BitNet-b1.58-2B-4T`
- Workload: pp128 + tg128
- Method: Activation Parallel
- Threads: 1, 2, 4, 6

Consumer-grade x86 CPU showing similar scaling characteristics to server-grade processors, confirming optimization effectiveness across hardware tiers.

Sources: [src/README.md:167-178]()

### ARM Cobalt 100 with DOTPROD

**Test Configuration**:
- Model: `microsoft/BitNet-b1.58-2B-4T`
- Workload: pp128 + tg128
- Method: Activation Parallel
- Threads: 1, 2, 4, 8

ARM-based cloud instances demonstrate strong performance gains with DOTPROD extensions enabled, showing the effectiveness of the TL1 kernel implementation.

Sources: [src/README.md:180-191]()

## Embedding Quantization Impact

Embedding layer quantization trades minimal accuracy loss for improved memory efficiency and inference speed. Multiple quantization formats were evaluated to identify the optimal balance.

### Perplexity Comparison

**Test Configuration**: `microsoft/BitNet-b1.58-2B-4T`, TG128 workload

| Embedding Type | WikiText | PTB | LAMBADA | IMDB | AG NEWS |
|----------------|----------|-----|---------|------|---------|
| **F32** | 17.1090±0.1278 | 33.0858±0.4886 | 43.2850±0.6363 | 29.3016±0.2890 | 36.7686±0.3920 |
| **F16** | 17.1090±0.1278 | 33.0858±0.4886 | 43.2850±0.6363 | 29.3016±0.2890 | 36.7686±0.3920 |
| **Q8_0** | 17.1197±0.1280 | 33.1181±0.4893 | 43.2891±0.6364 | 29.3133±0.2892 | 36.7740±0.3920 |
| **Q6_K** | 17.1487±0.1282 | 33.2203±0.4914 | 43.3046±0.6362 | 29.3491±0.2897 | 36.7972±0.3921 |
| **Q5_0** | 17.2379±0.1288 | 33.2439±0.4907 | 43.4631±0.6379 | 29.5481±0.2920 | 36.8539±0.3924 |
| **Q4_0** | 17.3529±0.1300 | 33.7754±0.5001 | 44.4552±0.6559 | 30.1044±0.2978 | 37.3985±0.3997 |
| **Q3_K** | 17.6434±0.1320 | 34.3914±0.5089 | 45.4591±0.6735 | 30.8476±0.3069 | 39.5692±0.4259 |
| **I2_S** | N/A | N/A | N/A | N/A | N/A |

**Note**: I2_S quantization for embeddings causes model failure due to extreme quantization. Q6_K is recommended as the optimal format balancing accuracy and efficiency.

```mermaid
graph LR
    subgraph "Quantization Trade-offs"
        F32["F32/F16<br/>Baseline accuracy<br/>High memory"]
        Q8["Q8_0<br/>Minimal loss<br/>87.5% reduction"]
        Q6["Q6_K<br/>Small loss<br/>81.25% reduction"]
        Q5["Q5_0<br/>Noticeable loss<br/>84.375% reduction"]
        Q4["Q4_0<br/>Significant loss<br/>87.5% reduction"]
    end
    
    F32 -.0% loss.-> Q8
    Q8 -.+0.3% loss.-> Q6
    Q6 -.+0.7% loss.-> Q5
    Q5 -.+1.5% loss.-> Q4
    
    RECOMMEND["Recommended: Q6_K<br/>Best accuracy/efficiency balance"]
    Q6 --> RECOMMEND
```

Sources: [src/README.md:113-149]()

### Inference Speed with Quantized Embeddings

Embedding quantization provides measurable throughput improvements, particularly for larger batch sizes where memory bandwidth becomes a limiting factor. The throughput gains increase with more aggressive quantization, with Q6_K providing the best balance.

Sources: [src/README.md:138-148]()

## Configuration Tuning Results

The `include/gemm-config.h` file controls kernel tiling and parallelism parameters that significantly impact performance. Optimal values are hardware-dependent.

**Tunable Parameters**:
- `ROW_BLOCK_SIZE`: 2, 4, 8, 16, 32
- `COL_BLOCK_SIZE`: 32, 64, 128, 256, 512, 1024
- `PARALLEL_SIZE`: 2, 4, 8

**Example Optimal Configuration** (x86, AMD EPYC 7V13, 8 threads, pp128):
```c
#define ROW_BLOCK_SIZE 4
#define COL_BLOCK_SIZE 128
#define PARALLEL_SIZE 4
```

This configuration achieves peak throughput by balancing:
- Cache utilization (block sizes match L1/L2 cache line sizes)
- Parallelism overhead (PARALLEL_SIZE = 4 minimizes synchronization cost)
- Memory bandwidth (block sizes optimize memory access patterns)

Sources: [src/README.md:88-111](), [src/README.md:22-31]()

```mermaid
graph TB
    subgraph "Configuration Impact Flow"
        PARAMS["gemm-config.h<br/>ROW_BLOCK_SIZE=4<br/>COL_BLOCK_SIZE=128<br/>PARALLEL_SIZE=4"]
        
        subgraph "Kernel Behavior"
            CACHE["Cache Utilization<br/>L1/L2 hit rates"]
            MEMORY["Memory Access<br/>Sequential patterns"]
            PARALLEL["Thread Parallelism<br/>Work distribution"]
        end
        
        subgraph "Performance Metrics"
            THROUGHPUT_M["Throughput<br/>(tokens/s)"]
            LATENCY["Latency<br/>(ms/token)"]
        end
    end
    
    PARAMS --> CACHE
    PARAMS --> MEMORY
    PARAMS --> PARALLEL
    
    CACHE --> THROUGHPUT_M
    MEMORY --> THROUGHPUT_M
    PARALLEL --> THROUGHPUT_M
    
    THROUGHPUT_M --> LATENCY
    
    TUNE["tune_gemm_config.py<br/>Automated search"]
    PRESET["preset_kernels/<br/>Pre-tuned configs"]
    
    TUNE -.generates.-> PARAMS
    PRESET -.provides.-> PARAMS
```

Sources: [src/README.md:88-111]()

## Benchmark Methodology

### Benchmark Scripts and Binaries

The performance measurements utilize the following components:

**Primary Tools**:
- `utils/e2e_benchmark.py`: End-to-end benchmark orchestrator
- `build/bin/llama-bench`: Core benchmark binary from llama.cpp
- `utils/tune_gemm_config.py`: GEMM configuration parameter search
- `utils/kernel_tuning.py`: Individual kernel performance profiling

**Command-Line Interface**:
```bash
python utils/e2e_benchmark.py \
  -m models/BitNet-b1.58-2B-4T/ggml-model-i2_s.gguf \
  -n 128 \       # Number of generated tokens
  -p 512 \       # Prompt tokens
  -t 4           # Thread count
```

Sources: [README.md:250-294]()

### Measured Metrics

The benchmark suite captures multiple performance dimensions:

| Metric | Description | Units |
|--------|-------------|-------|
| **Prompt Processing (pp)** | Time to process input prompt | tokens/s |
| **Token Generation (tg)** | Time to generate output tokens | tokens/s |
| **Throughput** | Combined pp+tg performance | tokens/s |
| **Latency** | Per-token generation time | ms/token |
| **Energy Consumption** | Power usage during inference | Watts |
| **Memory Usage** | Peak RAM consumption | GB |

```mermaid
graph TB
    subgraph "Benchmark Execution Flow"
        START["e2e_benchmark.py<br/>--model path<br/>--n-token 128<br/>--n-prompt 512<br/>--threads 4"]
        
        SETUP["Model Loading<br/>ggml-model-i2_s.gguf"]
        
        WARMUP["Warmup Phase<br/>3 iterations"]
        
        subgraph "Measurement Phase"
            PP_MEASURE["Prompt Processing<br/>Measure pp512"]
            TG_MEASURE["Token Generation<br/>Measure tg128"]
        end
        
        COLLECT["Collect Statistics<br/>mean, std, min, max"]
        
        OUTPUT["Output Results<br/>tokens/s, latency<br/>CSV format"]
    end
    
    START --> SETUP
    SETUP --> WARMUP
    WARMUP --> PP_MEASURE
    PP_MEASURE --> TG_MEASURE
    TG_MEASURE --> COLLECT
    COLLECT --> OUTPUT
    
    LLAMA_BENCH["llama-bench binary<br/>ggml.c dispatch<br/>ggml-bitnet-mad.cpp"]
    TG_MEASURE -.calls.-> LLAMA_BENCH
```

Sources: [README.md:250-286]()

### Baseline Comparison

All speedup measurements compare against the original llama.cpp implementation running the same model with standard quantization formats (Q4_0, Q8_0). Energy measurements use hardware power monitoring on the same physical machine.

**Comparison Methodology**:
1. Baseline run with llama.cpp Q4_0 quantization
2. BitNet.cpp run with I2_S/TL1/TL2 quantization
3. Calculate speedup ratio: `bitnet_tps / baseline_tps`
4. Calculate energy reduction: `(baseline_watts - bitnet_watts) / baseline_watts * 100%`

Sources: [README.md:11]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and scope

This page outlines the setup path for BitNet.cpp: build the project, prepare a model, and run an initial inference. BitNet.cpp is an inference framework for 1-bit LLMs, with optimized inference on CPU and GPU. [README.md:50-56]()

For detailed instructions, see [Installation and Build](#2.1), [Model Preparation](#2.2), and [Running Your First Inference](#2.3).

Sources: [README.md:50-56]()

## Setup workflow

The first-use process has three linked stages: build the environment, prepare a compatible model, then pass that model to an inference entry point. The repository’s Python requirements include dependencies for its top-level Python scripts and reference llama.cpp’s conversion requirements. [requirements.txt:1-10]()

**Diagram: Setup stages and user-facing entities**

```mermaid
flowchart LR
    A["Install dependencies"] --> B["Build BitNet.cpp"]
    B --> C["Prepare GGUF model"]
    C --> D["Run first inference"]
    A -.-> E["requirements.txt"]
    B -.-> F["BitNet.cpp"]
    C -.-> G["BitNet-b1.58-2B-4T"]
    D -.-> H["CPU or GPU inference"]
```

Sources: [README.md:50-55](), [README.md:60-71](), [requirements.txt:1-10]()

## Installation and build

Begin by preparing the required dependencies and building BitNet.cpp for your platform. The project describes CPU and GPU inference as supported options; platform-specific prerequisites and build steps belong in [Installation and Build](#2.1). [README.md:50-55]()

Sources: [README.md:50-55](), [requirements.txt:1-10]()

## Model preparation

Choose a model and prepare it for inference before launching the runtime. The repository highlights `BitNet-b1.58-2B-4T` as a language model and lists `BitNet-embedding-0.6B` and `BitNet-embedding-270M` as embedding models. Download and conversion details are covered in [Model Preparation](#2.2). [README.md:60-88]()

Sources: [README.md:60-88]()

## Running your first inference

Once the build and model are ready, run inference using the prepared model. BitNet.cpp supports CPU and GPU inference; the basic invocation and its options are documented in [Running Your First Inference](#2.3). [README.md:50-55]()

**Diagram: User intent mapped to project entities**

```mermaid
flowchart LR
    A["Run a language model"] --> B["BitNet-b1.58-2B-4T"]
    B --> C["BitNet.cpp inference framework"]
    C --> D["CPU inference"]
    C --> E["GPU inference"]
    F["Generate embeddings"] --> G["BitNet-embedding-0.6B"]
    F --> H["BitNet-embedding-270M"]
```

Sources: [README.md:50-55](), [README.md:60-88]()

## Next steps

Follow the child pages in order: [Installation and Build](#2.1) for prerequisites and compilation, [Model Preparation](#2.2) for model download and preparation, and [Running Your First Inference](#2.3) to start inference. The repository overview and model listings provide context for choosing a model. [README.md:50-55](), [README.md:60-88]()

Sources: [README.md:50-55](), [README.md:60-88](), [requirements.txt:1-10]()

---

# Page: Installation and Build

# Installation and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [assets/header_model_release.png](assets/header_model_release.png)
- [run_inference_server.py](run_inference_server.py)
- [setup_env.py](setup_env.py)

</details>



This page covers the build prerequisites visible in the repository configuration, the llama.cpp submodule, and how CMake connects BitNet and llama.cpp. It also documents the platform and architecture decisions visible in `setup_env.py`. The supplied file contents do not include the complete setup script or a README, so this page does not assert unverified minimum versions or describe setup steps beyond the shown implementation.

Sources: [CMakeLists.txt:1-43](), [.gitmodules:1-4](), [setup_env.py:1-10]()

## Prerequisites

The supplied files establish these build dependencies and relationships:

| Requirement | Evidence and role |
|---|---|
| CMake | The top-level project requires CMake 3.14 or later. [CMakeLists.txt:1-2]() |
| C and C++ compilers | The project enables both C and C++ languages, requires C11, and requires the C++ standard to be set. The specific C++ standard is not shown here. [CMakeLists.txt:1-2](), [CMakeLists.txt:19-21]() |
| Threads | CMake requires the `Threads` package. [CMakeLists.txt:22-22](), [CMakeLists.txt:39-39]() |
| llama.cpp submodule | The build adds `3rdparty/llama.cpp` as a CMake subdirectory; `.gitmodules` identifies it as a submodule. [CMakeLists.txt:41-43](), [.gitmodules:1-4]() |
| Python | `setup_env.py` uses Python standard-library modules and invokes Python tools through `sys.executable`. The provided lines do not specify a minimum Python version or external Python package requirements. [setup_env.py:1-10](), [setup_env.py:98-113]() |

The shown CMake configuration does not specify a minimum compiler version. It adds `-fpermissive` when the detected C or C++ compiler is GNU. [CMakeLists.txt:35-37]()

Sources: [CMakeLists.txt:1-2](), [CMakeLists.txt:19-22](), [CMakeLists.txt:35-39](), [.gitmodules:1-4](), [setup_env.py:1-10]()

### Platform-Specific Requirements

`setup_env.py` maps machine identifiers to the architecture names it uses internally: `AMD64`, `x86`, and `x86_64` map to `x86_64`; `aarch64`, `arm64`, and `ARM64` map to `arm64`. `system_info()` returns the operating system and mapped architecture. [setup_env.py:81-91]()

The script associates `i2_s` and `tl1` with `arm64`, and `i2_s` and `tl2` with `x86_64`. It also defines architecture-specific CMake arguments that disable the corresponding optional TL kernel feature by default: `BITNET_ARM_TL1=OFF` on ARM64 and `BITNET_X86_TL2=OFF` on x86_64. [setup_env.py:67-75]()

For Windows, `setup_env.py` defines the CMake generator arguments `-T ClangCL`. Its I2_S quantization path also selects `build/bin/Release/llama-quantize` rather than the Unix-style `build/bin/llama-quantize`. [setup_env.py:77-79](), [setup_env.py:143-152]()

The supplied files do not establish OS-specific installation instructions, a required Clang version, or a required Visual Studio configuration.

Sources: [setup_env.py:67-91](), [setup_env.py:143-152]()

## Repository Structure and Dependencies

The top-level CMake project adds `src` and `3rdparty/llama.cpp` as subdirectories. The latter is a Git submodule whose configured path is `3rdparty/llama.cpp`; its `.gitmodules` entry names the repository and branch. [CMakeLists.txt:41-43](), [.gitmodules:1-4]()

### Build Dependencies Flow

**Diagram: CMake project and submodule relationships**

```mermaid
flowchart TB
    BitNet["BitNet project"]
    CMakeLists["CMakeLists.txt"]
    Src["src"]
    Submodule["3rdparty/llama.cpp"]
    Gitmodules[".gitmodules"]
    LlamaRepo["isHuangXin/llama.cpp"]
    BitNet --> CMakeLists
    CMakeLists -->|"add_subdirectory"| Src
    CMakeLists -->|"add_subdirectory"| Submodule
    Gitmodules -->|"declares submodule path"| Submodule
    Gitmodules -->|"records repository"| LlamaRepo
```

Sources: [CMakeLists.txt:1-2](), [CMakeLists.txt:41-43](), [.gitmodules:1-4]()

### Natural-Language-to-Code Map

The following maps build concepts to the names used in the files.

**Diagram: Build concepts mapped to repository entities**

```mermaid
flowchart LR
    Configure["Configure the project"]
    Root["CMakeLists.txt"]
    Options["BITNET_ARM_TL1"]
    X86Option["BITNET_X86_TL2"]
    ThreadSetup["find_package Threads REQUIRED"]
    Configure --> Root
    Root --> Options
    Root --> X86Option
    Root --> ThreadSetup
```

Sources: [CMakeLists.txt:14-39]()

## Cloning the Repository

The supplied `.gitmodules` file declares a submodule at `3rdparty/llama.cpp`, using the `release-bitnet-embedding-0.6b-270m` branch. The CMake project expects that directory to be available because it adds it as a subdirectory. [`.gitmodules:1-5]() [CMakeLists.txt:41-43]()

Initialize the submodule when acquiring the repository so that `3rdparty/llama.cpp` is populated. The exact clone command is not specified in the supplied files.

Sources: [.gitmodules:1-4](), [CMakeLists.txt:41-43]()

## Installing Python Dependencies

The supplied files do not show a `requirements.txt` or establish a general Python dependency-installation command. `setup_env.py` imports Python standard-library modules, and its `setup_gguf()` function invokes pip to install the `3rdparty/llama.cpp/gguf-py` package. [setup_env.py:1-10](), [setup_env.py:158-160]()

That GGUF package installation is a setup-script operation, not evidence of a complete list of Python dependencies for the project. The displayed portion of the script does not show when `setup_gguf()` is called.

Sources: [setup_env.py:1-10](), [setup_env.py:158-160]()

## Build Process Overview

The top-level CMake configuration selects a default `Release` build type when no build type is set and the generator is neither Xcode nor MSVC. It places runtime outputs under `${CMAKE_BINARY_DIR}/bin`, declares the BitNet TL1 and TL2 options, requires threads, and adds the BitNet and llama.cpp subdirectories. [CMakeLists.txt:7-16](), [CMakeLists.txt:39-43]()

`setup_env.py` also contains architecture detection and kernel-generation logic. The available excerpt shows that it uses `system_info()` and begins `gen_code()` by checking the architecture; it also shows an ARM64 pre-tuned-kernel branch. The remainder of `gen_code()` and the script’s build invocation are not included in the supplied content, so their details are not documented here. [setup_env.py:90-91](), [setup_env.py:162-176]()

### Build Process Flow

**Diagram: Configuration and build relationships shown in the files**

```mermaid
flowchart TB
    SystemInfo["system_info()"]
    Architecture["Architecture name"]
    GenCode["gen_code()"]
    CMake["CMakeLists.txt"]
    Threads["find_package Threads REQUIRED"]
    BitNetSrc["add_subdirectory src"]
    LlamaSrc["add_subdirectory 3rdparty/llama.cpp"]
    SystemInfo --> Architecture
    Architecture --> GenCode
    CMake --> Threads
    CMake --> BitNetSrc
    CMake --> LlamaSrc
```

Sources: [setup_env.py:90-91](), [setup_env.py:162-176](), [CMakeLists.txt:39-43]()

## Building the Project

### Automated Setup

`setup_env.py` contains setup functions for model preparation, GGUF package installation, and kernel generation. In the shown `prepare_model()` implementation, it can download a supported Hugging Face repository into a model-specific directory, convert a model to GGUF when the expected output is absent or empty, and choose conversion paths based on the requested quantization type. These are model-preparation operations; the supplied excerpt does not show the script’s command-line parser or its complete build orchestration. [setup_env.py:115-156]()

The shown `setup_gguf()` function installs the local `3rdparty/llama.cpp/gguf-py` package through pip. [setup_env.py:158-160]()

Sources: [setup_env.py:115-160]()

### Manual CMake Build

The available CMake configuration shows the project options, language requirements, thread dependency, and subdirectories. It does not include a full manual build procedure or document all generator-specific command-line arguments. [CMakeLists.txt:1-43]()

The two project options are `BITNET_ARM_TL1` and `BITNET_X86_TL2`; both default to `OFF`. When enabled, the corresponding `GGML_BITNET_ARM_TL1` or `GGML_BITNET_X86_TL2` compile definition is added. [CMakeLists.txt:14-16](), [CMakeLists.txt:24-33]()

Sources: [CMakeLists.txt:1-43]()

## CMake Build Configuration

The root `CMakeLists.txt` requires CMake 3.14, declares the C and C++ project, exports compile commands, and sets the default build type to `Release` when its stated conditions are met. It sets the runtime output directory to `${CMAKE_BINARY_DIR}/bin`. [CMakeLists.txt:1-12]()

### Key CMake Options

| CMake option | Default | Effect shown in the supplied configuration |
|---|---:|---|
| `BITNET_ARM_TL1` | `OFF` | Sets `GGML_BITNET_ARM_TL1`; when enabled, adds that compile definition. [CMakeLists.txt:14-16](), [CMakeLists.txt:24-30]() |
| `BITNET_X86_TL2` | `OFF` | Sets `GGML_BITNET_X86_TL2`; when enabled, adds that compile definition. [CMakeLists.txt:14-16](), [CMakeLists.txt:24-33]() |

**Diagram: CMake options and compile definitions**

```mermaid
flowchart LR
    ArmOption["BITNET_ARM_TL1"]
    X86Option["BITNET_X86_TL2"]
    ArmVariable["GGML_BITNET_ARM_TL1"]
    X86Variable["GGML_BITNET_X86_TL2"]
    ArmDefinition["GGML_BITNET_ARM_TL1 compile definition"]
    X86Definition["GGML_BITNET_X86_TL2 compile definition"]
    ArmOption --> ArmVariable
    X86Option --> X86Variable
    ArmVariable -->|"when enabled"| ArmDefinition
    X86Variable -->|"when enabled"| X86Definition
```

The project then requires `Threads`, adds `src`, forces `LLAMA_BUILD_SERVER` to `ON`, and adds `3rdparty/llama.cpp`. [CMakeLists.txt:39-43]()

Sources: [CMakeLists.txt:14-16](), [CMakeLists.txt:24-33](), [CMakeLists.txt:39-43]()

## Build Artifacts

The top-level CMake file sets the runtime output directory to `${CMAKE_BINARY_DIR}/bin`. It also forces `LLAMA_BUILD_SERVER` to `ON` before adding the llama.cpp subdirectory. The supplied files do not enumerate all targets produced by the build. [CMakeLists.txt:12-12](), [CMakeLists.txt:41-43]()

`run_inference_server.py` looks for `llama-server` under `build/bin/` on non-Windows platforms. On Windows, it first checks `build/bin/Release/llama-server.exe` and falls back to `build/bin/llama-server`. [run_inference_server.py:16-24]()

### Binary Location Logic

**Diagram: `run_server()` binary path selection**

```mermaid
flowchart TB
    RunServer["run_server()"]
    Platform{"platform.system()"}
    WindowsPath["build/bin/Release/llama-server.exe"]
    WindowsFallback["build/bin/llama-server"]
    UnixPath["build/bin/llama-server"]
    RunServer --> Platform
    Platform -->|"Windows"| WindowsPath
    WindowsPath -->|"if missing"| WindowsFallback
    Platform -->|"non-Windows"| UnixPath
```

Sources: [run_inference_server.py:16-24](), [CMakeLists.txt:12-12]()

## Platform-Specific Considerations

### Windows Build Environment

The supplied setup script defines `-T ClangCL` as an extra CMake argument for Windows. It also uses a `Release`-directory path when invoking `llama-quantize` for I2_S model quantization on Windows. These details indicate Windows-specific configuration and binary-path handling; the supplied files do not state Visual Studio installation steps or compiler-version requirements. [setup_env.py:77-79](), [setup_env.py:143-152]()

Sources: [setup_env.py:77-79](), [setup_env.py:143-152]()

### Linux/macOS Considerations

The shown `CMakeLists.txt` requires `Threads` and sets `THREADS_PREFER_PTHREAD_FLAG`. It does not specify Linux- or macOS-specific installation commands. [CMakeLists.txt:22-22](), [CMakeLists.txt:39-39]()

The setup script’s architecture handling recognizes ARM64 and x86_64 aliases, but the shown code does not establish which operating systems support each architecture. [setup_env.py:81-91]()

Sources: [CMakeLists.txt:22-22](), [CMakeLists.txt:39-39](), [setup_env.py:81-91]()

## Build Configuration Options

### Architecture Selection

`setup_env.py` associates `i2_s` and `tl1` with `arm64`, and `i2_s` and `tl2` with `x86_64`. Its compiler-extra-argument mapping sets the corresponding TL option to `OFF` for each architecture. The root CMake file likewise defaults both TL options to `OFF`; enabling either one adds its associated GGML compile definition. [setup_env.py:67-75](), [CMakeLists.txt:14-16](), [CMakeLists.txt:24-33]()

Sources: [setup_env.py:67-75](), [CMakeLists.txt:14-16](), [CMakeLists.txt:24-33]()

### Build Type

When `CMAKE_BUILD_TYPE` is unset and the generator is neither Xcode nor MSVC, the top-level file sets it to `Release`. It lists `Debug`, `Release`, `MinSizeRel`, and `RelWithDebInfo` as cache choices. [CMakeLists.txt:7-10]()

Sources: [CMakeLists.txt:7-10]()

## Verification

The supplied files establish the configured runtime output directory and show how `run_inference_server.py` locates `llama-server`. They do not show a general build-verification command or guarantee the presence or paths of other binaries. [CMakeLists.txt:12-12](), [run_inference_server.py:16-24]()

Sources: [CMakeLists.txt:12-12](), [run_inference_server.py:16-24]()

## Troubleshooting Common Build Issues

### Missing llama.cpp Submodule

CMake adds `3rdparty/llama.cpp` as a subdirectory, and `.gitmodules` declares that path as a submodule. If the submodule contents are unavailable, the configured dependency directory will not be populated as expected. [CMakeLists.txt:41-43](), [.gitmodules:1-4]()

Sources: [CMakeLists.txt:41-43](), [.gitmodules:1-4]()

### Architecture Alias Not Recognized

`system_info()` indexes `ARCH_ALIAS` using `platform.machine()`. The mapping shown includes `AMD64`, `x86`, `x86_64`, `aarch64`, `arm64`, and `ARM64`; an unlisted machine identifier is not handled by the shown mapping. [setup_env.py:81-91]()

Sources: [setup_env.py:81-91]()

### Windows Binary Path

The server runner checks `build/bin/Release/llama-server.exe` first on Windows and then falls back to `build/bin/llama-server`. If the server binary is not at either path, the script’s configured path will not identify an existing executable. [run_inference_server.py:16-24]()

Sources: [run_inference_server.py:16-24]()

## Next Steps

After building, model preparation can be considered separately: the shown `prepare_model()` function handles downloading a supported Hugging Face model and converting it to GGUF when needed. Server execution is handled by `run_server()`, which constructs a command for the built `llama-server` binary. [setup_env.py:115-156](), [run_inference_server.py:16-44]()

Sources: [setup_env.py:115-156](), [run_inference_server.py:16-44]()

---

# Page: Model Preparation

# Model Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/header_model_release.png](assets/header_model_release.png)
- [setup_env.py](setup_env.py)
- [utils/convert-helper-bitnet.py](utils/convert-helper-bitnet.py)
- [utils/preprocess-huggingface-bitnet.py](utils/preprocess-huggingface-bitnet.py)

</details>



## Purpose and scope

This page describes the model-preparation behavior visible in `setup_env.py`: selecting a supported Hugging Face repository or local model directory, downloading model files when requested, and producing or reusing a GGUF model for the selected quantization type. It also explains the conversion branches and the optional embedding-quantization flag. The setup script contains additional logic beyond the provided source excerpt; this page does not infer its unseen command-line parser or later workflow. [setup_env.py:13-70](), [setup_env.py:90-96](), [setup_env.py:115-160]()

Sources: [setup_env.py:13-70](), [setup_env.py:90-96](), [setup_env.py:115-160]()

## Overview

`prepare_model()` is the model-download and GGUF-preparation function. It obtains the normalized architecture through `system_info()`, reads the model directory, Hugging Face repository, quantization type, and embedding option from the script’s `args` object, then downloads the repository if `args.hf_repo` is set. Otherwise, it requires the given local model directory to exist. [setup_env.py:90-96](), [setup_env.py:115-131]()

The output filename is derived from the model directory and quantization type as `ggml-model-<quant_type>.gguf`. If that file exists and is nonempty, conversion is skipped; otherwise, the function follows the branch for the selected quantization type. [setup_env.py:132-156]()

**Diagram: From model source to prepared GGUF**

Sources: [setup_env.py:90-96](), [setup_env.py:115-156]()

```mermaid
flowchart TD
    A["User-selected model source"] --> B["prepare_model()"]
    B --> C{"args.hf_repo is set?"}
    C -->|"Yes"| D["SUPPORTED_HF_MODELS lookup"]
    D --> E["model_dir / model_name"]
    E --> F["huggingface-cli download"]
    C -->|"No"| G{"os.path.exists(model_dir)?"}
    G -->|"No"| H["Log error and exit"]
    G -->|"Yes"| I["Use local model directory"]
    F --> J["ggml-model-<quant_type>.gguf"]
    I --> J
    J --> K{"Output exists and is nonempty?"}
    K -->|"Yes"| L["Reuse GGUF"]
    K -->|"No"| M{"quant_type starts with tl?"}
    M -->|"Yes"| N["convert-hf-to-gguf-bitnet.py"]
    M -->|"No"| O["Convert to f32, then llama-quantize to I2_S"]
    N --> P["GGUF output"]
    O --> P
```

## Supported Models and Quantization Types

### Supported models

`SUPPORTED_HF_MODELS` maps repository identifiers to local directory names. The entries shown include BitNet, Llama, Falcon, and embedding repositories. When downloading, `prepare_model()` uses the mapped `model_name` as a subdirectory beneath `args.model_dir`. [setup_env.py:13-65](), [setup_env.py:115-126]()

| Hugging Face repository identifier | Local model directory name |
|---|---|
| `1bitLLM/bitnet_b1_58-large` | `bitnet_b1_58-large` |
| `1bitLLM/bitnet_b1_58-3B` | `bitnet_b1_58-3B` |
| `HF1BitLLM/Llama3-8B-1.58-100B-tokens` | `Llama3-8B-1.58-100B-tokens` |
| `tiiuae/Falcon3-7B-Instruct-1.58bit` | `Falcon3-7B-Instruct-1.58bit` |
| `tiiuae/Falcon3-7B-1.58bit` | `Falcon3-7B-1.58bit` |
| `tiiuae/Falcon3-10B-Instruct-1.58bit` | `Falcon3-10B-Instruct-1.58bit` |
| `tiiuae/Falcon3-10B-1.58bit` | `Falcon3-10B-1.58bit` |
| `tiiuae/Falcon3-3B-Instruct-1.58bit` | `Falcon3-3B-Instruct-1.58bit` |
| `tiiuae/Falcon3-3B-1.58bit` | `Falcon3-3B-1.58bit` |
| `tiiuae/Falcon3-1B-Instruct-1.58bit` | `Falcon3-1B-Instruct-1.58bit` |
| `microsoft/BitNet-b1.58-2B-4T` | `BitNet-b1.58-2B-4T` |
| `tiiuae/Falcon-E-3B-Instruct` | `Falcon-E-3B-Instruct` |
| `tiiuae/Falcon-E-1B-Instruct` | `Falcon-E-1B-Instruct` |
| `tiiuae/Falcon-E-3B-Base` | `Falcon-E-3B-Base` |
| `tiiuae/Falcon-E-1B-Base` | `Falcon-E-1B-Base` |
| `microsoft/bitnet-embedding-0.6b` | `bitnet-embedding-0.6b` |
| `microsoft/bitnet-embedding-270m` | `bitnet-embedding-270m` |

Sources: [setup_env.py:13-65]()

### Quantization types and architecture aliases

The script lists `i2_s` and `tl1` for normalized `arm64`, and `i2_s` and `tl2` for normalized `x86_64`. `system_info()` maps values returned by `platform.machine()` through `ARCH_ALIAS`; for example, `AMD64` and `x86` map to `x86_64`, while `aarch64` and `ARM64` map to `arm64`. [setup_env.py:67-91]()

The converter branch in `prepare_model()` tests whether `quant_type` starts with `tl`. Such values are passed directly as `--outtype` to `utils/convert-hf-to-gguf-bitnet.py`. The other branch converts the source model to F32 GGUF and then invokes `llama-quantize` with `I2_S`. [setup_env.py:132-152]()

| Normalized architecture | Quantization types listed by the script |
|---|---|
| `arm64` | `i2_s`, `tl1` |
| `x86_64` | `i2_s`, `tl2` |

Sources: [setup_env.py:67-91](), [setup_env.py:132-152]()

## Using `setup_env.py`

The preparation implementation centers on `prepare_model()`. The shown source reads `args.hf_repo`, `args.model_dir`, `args.quant_type`, and `args.quant_embd`; the argument parser and its defaults are not included in the provided source excerpt, so this page does not specify command-line flags or defaults. [setup_env.py:115-120]()

The script also defines `setup_gguf()`, which installs the `3rdparty/llama.cpp/gguf-py` package through `pip`, and `gen_code()`, which begins architecture-dependent kernel setup. Their presence does not, by itself, establish when or in what order the unseen remainder of the script invokes them. [setup_env.py:158-176]()

**Diagram: Natural-language preparation steps mapped to code entities**

Sources: [setup_env.py:90-126](), [setup_env.py:132-160](), [setup_env.py:162-176]()

```mermaid
flowchart LR
    A["Choose a Hugging Face model"] --> B["args.hf_repo"]
    B --> C["SUPPORTED_HF_MODELS"]
    C --> D["get_model_name()"]
    B --> E["prepare_model()"]
    E --> F["huggingface-cli download"]
    F --> G["model_dir"]
    H["Choose target format"] --> I["args.quant_type"]
    I --> E
    E --> J["ggml-model-<quant_type>.gguf"]
    K["Install GGUF Python package"] --> L["setup_gguf()"]
    L --> M["pip install 3rdparty/llama.cpp/gguf-py"]
    N["Set up architecture-specific kernels"] --> O["gen_code()"]
    O --> P["system_info()"]
    P --> Q["arm64 or x86_64"]
```

Sources: [setup_env.py:90-126](), [setup_env.py:132-160](), [setup_env.py:162-176]()

## Model Download Process

For a Hugging Face download, `prepare_model()` looks up the repository in `SUPPORTED_HF_MODELS`, appends its `model_name` to `args.model_dir`, and creates that directory, including missing parent directories. It then runs `huggingface-cli download <repo> --local-dir <model_dir>`. The download command is routed through `run_command()` with the log step `download_model`. [setup_env.py:13-65](), [setup_env.py:98-113](), [setup_env.py:115-126]()

For a local model, the function checks whether `args.model_dir` exists. If not, it logs an error and exits; if it does, it logs that it is loading the model from that directory. [setup_env.py:115-131]()

`run_command()` runs subprocesses with `check=True`. When given a `log_step`, it writes standard output and standard error to a file named `<log_step>.log` under `args.log_dir`; a subprocess failure is logged with the log-file location and exits with status 1. [setup_env.py:98-113]()

**Diagram: Download and local-directory decision**

Sources: [setup_env.py:98-131]()

```mermaid
flowchart TD
    A["prepare_model()"] --> B{"args.hf_repo"}
    B -->|"Set"| C["SUPPORTED_HF_MODELS[hf_url]['model_name']"]
    C --> D["os.path.join(model_dir, model_name)"]
    D --> E["Path(model_dir).mkdir(parents=True, exist_ok=True)"]
    E --> F["run_command()"]
    F --> G["huggingface-cli download"]
    G --> H["--local-dir model_dir"]
    B -->|"Not set"| I{"os.path.exists(model_dir)"}
    I -->|"False"| J["logging.error() and sys.exit(1)"]
    I -->|"True"| K["Load model from directory"]
```

Sources: [setup_env.py:98-131]()

## Model Conversion Process

`prepare_model()` constructs the expected output path as `ggml-model-<quant_type>.gguf` inside the model directory. If the path exists and its size is nonzero, the function reports that the GGUF already exists and skips conversion. Otherwise, conversion depends on whether `quant_type` begins with `tl`. [setup_env.py:132-156]()

- **TL-prefixed type:** The script calls `utils/convert-hf-to-gguf-bitnet.py` with the model directory and `--outtype <quant_type>`. It also passes `--quant-embd` in this branch. [setup_env.py:134-137]()
- **Other type (`i2_s` in the shown supported-type map):** The script first calls the converter with `--outtype f32`, then quantizes the resulting `ggml-model-f32.gguf` to `ggml-model-i2_s.gguf` using `llama-quantize` and the `I2_S` type. [setup_env.py:137-152]()

The `llama-quantize` executable path differs by platform: non-Windows uses `./build/bin/llama-quantize`, while Windows uses `./build/bin/Release/llama-quantize`. When `quant_embd` is enabled in the I2_S branch, the command adds `--token-embedding-type f16` and an additional trailing `1` argument. [setup_env.py:143-152]()

**Diagram: Conversion branches in `prepare_model()`**

Sources: [setup_env.py:132-156]()

```mermaid
flowchart TD
    A["prepare_model()"] --> B["gguf_path = model_dir / ggml-model-<quant_type>.gguf"]
    B --> C{"GGUF exists and size > 0?"}
    C -->|"Yes"| D["Reuse existing GGUF"]
    C -->|"No"| E{"quant_type.startswith('tl')?"}
    E -->|"Yes"| F["convert-hf-to-gguf-bitnet.py --outtype quant_type --quant-embd"]
    F --> G["GGUF output"]
    E -->|"No"| H["convert-hf-to-gguf-bitnet.py --outtype f32"]
    H --> I["ggml-model-f32.gguf"]
    I --> J["llama-quantize ... I2_S"]
    J --> K["ggml-model-i2_s.gguf"]
```

Sources: [setup_env.py:132-156]()

### Embedding quantization option

`args.quant_embd` controls additional converter or quantizer arguments in the shown implementation. For TL-prefixed quantization, `prepare_model()` passes `--quant-embd` to `convert-hf-to-gguf-bitnet.py`. For I2_S, it passes `--token-embedding-type f16` to `llama-quantize` and uses the command form with the additional trailing `1`. [setup_env.py:119-120](), [setup_env.py:135-152]()

Sources: [setup_env.py:119-120](), [setup_env.py:135-152]()

## Environment and Kernel Setup Functions

`setup_gguf()` runs the current Python interpreter with `-m pip install 3rdparty/llama.cpp/gguf-py`, logging the operation under `install_gguf`. [setup_env.py:98-113](), [setup_env.py:158-160]()

`gen_code()` calls `system_info()` to obtain the normalized architecture. The shown portion also derives a set of model names whose names begin with `Falcon` or `Llama`. On `arm64`, it checks `args.use_pretuned`; when enabled, it looks for `preset_kernels/<model-name>` and exits with an error if that directory is missing. For `tl1`, it copies the preset TL1 kernel header and configuration into `include/`. The provided excerpt ends while this function continues, so it does not establish the rest of its code-generation behavior. [setup_env.py:90-91](), [setup_env.py:162-176]()

Sources: [setup_env.py:90-91](), [setup_env.py:162-176]()

## Complete Preparation Data Flow

The model-preparation data flow shown in the provided implementation is: resolve a model source, download or validate its directory, check for the expected GGUF output, and either reuse that output or run the applicable conversion path. Separately, the script defines GGUF package installation and architecture-dependent kernel setup functions; the shown excerpt does not establish their invocation order relative to `prepare_model()`. [setup_env.py:115-160](), [setup_env.py:162-176]()

**Diagram: Data flow across setup functions**

Sources: [setup_env.py:115-160](), [setup_env.py:162-176]()

```mermaid
flowchart LR
    A["Hugging Face repository or local directory"] --> B["prepare_model()"]
    B --> C["Local model files"]
    C --> D{"Expected GGUF present?"}
    D -->|"Yes"| E["Prepared GGUF reused"]
    D -->|"No"| F{"TL-prefixed or I2_S path"}
    F -->|"TL-prefixed"| G["convert-hf-to-gguf-bitnet.py"]
    F -->|"I2_S"| H["F32 GGUF"]
    H --> I["llama-quantize"]
    G --> J["Quantized GGUF"]
    I --> J
    K["setup_gguf()"] --> L["gguf-py installed"]
    M["gen_code()"] --> N["system_info() architecture"]
    N --> O["Kernel setup branch"]
```

Sources: [setup_env.py:115-160](), [setup_env.py:162-176]()

## Notes on the legacy conversion helper

`utils/convert-helper-bitnet.py` implements a separate conversion path that is not shown as being called by `prepare_model()`. Its `main()` requires a model-directory argument, checks for `model.safetensors` and required helper files, moves the safetensors input to a backup, preprocesses it, converts it to F32 GGUF, and calls `llama-quantize` to produce an I2_S GGUF. Its `finally` block removes the preprocessed file and attempts to restore or remove the backup. [utils/convert-helper-bitnet.py:19-59](), [utils/convert-helper-bitnet.py:61-99](), [utils/convert-helper-bitnet.py:101-131]()

The helper’s preprocessing script quantizes selected projection weights: it loads each tensor, applies `quant_weight_fp16()` to names containing the listed attention or MLP projection weight substrings, and saves the tensors to the requested output file. The function converts weights to float, scales by the reciprocal of their clamped mean absolute value, rounds and clamps to `[-1, 1]`, then rescales. [utils/preprocess-huggingface-bitnet.py:5-9](), [utils/preprocess-huggingface-bitnet.py:11-33]()

Sources: [utils/convert-helper-bitnet.py:19-59](), [utils/convert-helper-bitnet.py:61-99](), [utils/convert-helper-bitnet.py:101-131](), [utils/preprocess-huggingface-bitnet.py:5-33]()

---

# Page: Running Your First Inference

# Running Your First Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_inference.py](run_inference.py)

</details>



This page explains how to launch local inference with `run_inference.py`. It covers the script’s prerequisites, arguments, command construction, and execution flow. The script invokes the built `llama-cli` binary; it does not itself implement model loading or token generation. [run_inference.py:16-36]()

For build and model-preparation instructions, see [Installation and Build](#2.1) and [Model Preparation](#2.2). For broader inference topics, see [Running Inference](#3).

Sources: [run_inference.py:16-36]()

## Prerequisites

Before running inference, the project must be built so the expected `llama-cli` binary is available, and the model argument must point to a model file. The script’s default model path is `models/bitnet_b1_58-3B/ggml-model-i2_s.gguf`; the script does not check or prepare the model file before passing its path to `llama-cli`. [run_inference.py:16-26](), [run_inference.py:46-54]()

| Requirement | Details |
|---|---|
| Executable | On Windows, the script first looks for `build/bin/Release/llama-cli.exe`, then falls back to `build/bin/llama-cli`. On other platforms, it uses `build/bin/llama-cli`. [run_inference.py:17-23]() |
| Model file | Pass a model path with `-m` / `--model`, or use the script’s default path. [run_inference.py:24-27](), [run_inference.py:46-47]() |
| Prompt | A prompt is required with `-p` / `--prompt`. [run_inference.py:48]()) |

Sources: [run_inference.py:17-27](), [run_inference.py:46-54]()

## Basic Inference Command

Run `run_inference.py` with a prompt and, optionally, a model path. For a first run, use the model path appropriate to the model you prepared and provide a short prompt. The script defaults to 128 predicted tokens, 2 threads, a context size of 2048, and a temperature of 0.8. [run_inference.py:46-52]()

For example, the command-line arguments can be arranged as: `python run_inference.py -m <path-to-model.gguf> -p "Explain what a ternary language model is."` The prompt is required; the model argument is optional if the default model file is present at its configured path. [run_inference.py:46-54]()

The Python script forwards the prompt and generation settings to `llama-cli`. Generated text is produced by that executable; the provided script does not define or guarantee particular output text. [run_inference.py:24-36]()

Sources: [run_inference.py:24-36](), [run_inference.py:46-54]()

## Execution Flow

### High-Level Process

`run_inference.py` parses its arguments, resolves a platform-specific executable path, constructs a command, and invokes it. The executable receives the model path, token limit, thread count, prompt, context size, and temperature; the wrapper also passes `-ngl 0`. [run_inference.py:16-36]()

**Diagram: Python wrapper to `llama-cli`**

```mermaid
flowchart LR
    User["User arguments"] --> Parser["argparse parser"]
    Parser --> Run["run_inference()"]
    Run --> Platform["platform.system()"]
    Platform --> Path["main_path"]
    Path --> Command["command list"]
    Command --> Execute["run_command(command)"]
    Execute --> CLI["build/bin/llama-cli"]
    CLI --> Result["Inference output"]
```

Sources: [run_inference.py:16-36](), [run_inference.py:42-55]()

### Argument Translation

The wrapper maps Python options to `llama-cli` arguments. It always supplies `-m`, `-n`, `-t`, `-p`, `-ngl 0`, `-c`, and `--temp`; it appends `-cnv` only when conversation mode is enabled. [run_inference.py:24-36]()

**Diagram: Python argument names to executable arguments**

```mermaid
flowchart TB
    Model["--model / -m"] --> CLIModel["-m model_path"]
    Predict["--n-predict / -n"] --> CLIPredict["-n token_count"]
    Prompt["--prompt / -p"] --> CLIPrompt["-p prompt_text"]
    Threads["--threads / -t"] --> CLIThreads["-t thread_count"]
    Context["--ctx-size / -c"] --> CLIContext["-c context_size"]
    Temperature["--temperature / -temp"] --> CLITemperature["--temp temperature"]
    Conversation["--conversation / -cnv"] --> CLIConversation["-cnv when enabled"]
    Fixed["Wrapper-fixed option"] --> NGL["-ngl 0"]
```

Sources: [run_inference.py:24-36](), [run_inference.py:46-53]()

## Command-Line Arguments Reference

The parser defines the following options and defaults. The prompt is the only required argument; the remaining options have defaults. [run_inference.py:45-54]()

| Argument | Short form | Type | Required | Default | Effect |
|---|---|---:|---:|---|---|
| `--model` | `-m` | String | No | `models/bitnet_b1_58-3B/ggml-model-i2_s.gguf` | Model path forwarded as `-m`. [run_inference.py:24-27](), [run_inference.py:46]() |
| `--n-predict` | `-n` | Integer | No | `128` | Number of tokens requested through `-n`. [run_inference.py:27-28](), [run_inference.py:47]() |
| `--prompt` | `-p` | String | Yes | None | Prompt forwarded as `-p`. [run_inference.py:28-29](), [run_inference.py:48]() |
| `--threads` | `-t` | Integer | No | `2` | Thread count forwarded as `-t`. [run_inference.py:28-29](), [run_inference.py:49]() |
| `--ctx-size` | `-c` | Integer | No | `2048` | Context size forwarded as `-c`. [run_inference.py:31-32](), [run_inference.py:50]() |
| `--temperature` | `-temp` | Float | No | `0.8` | Temperature forwarded as `--temp`. [run_inference.py:32-33](), [run_inference.py:51]() |
| `--conversation` | `-cnv` | Flag | No | Disabled | Appends `-cnv` when enabled. [run_inference.py:34-35](), [run_inference.py:52]() |

The wrapper hard-codes `-ngl 0` in the command. It does not add a `-b` batch-size argument. [run_inference.py:24-33]()

Sources: [run_inference.py:24-35](), [run_inference.py:45-54]()

## Example Usage Scenarios

The following examples describe argument combinations supported by the parser; choose a valid model path for your local setup. The parser requires `-p` / `--prompt` and accepts the other listed settings as optional arguments. [run_inference.py:46-53]()

### Scenario 1: Simple Text Completion

Use a short prompt with the default token limit, thread count, context size, and temperature. To override the defaults, provide `-n`, `-t`, `-c`, or `-temp`. [run_inference.py:46-51]()

### Scenario 2: Conversation Mode

For a model intended for conversational use, enable `-cnv` / `--conversation`. The wrapper’s documented behavior is to append the `-cnv` argument to the `llama-cli` command when this flag is set. The provided script does not specify how the executable interprets the prompt in conversation mode. [run_inference.py:34-35](), [run_inference.py:52]()

### Scenario 3: Custom Generation Settings

Set `-n` to change the requested token count, `-c` to change context size, `-temp` to change temperature, and `-t` to change the thread count. The wrapper forwards those values to `llama-cli` without additional transformation beyond converting them to strings. [run_inference.py:24-33](), [run_inference.py:47-51]()

Sources: [run_inference.py:24-35](), [run_inference.py:46-53]()

## Understanding the Binary Execution Path

### Platform-Specific Binary Resolution

`run_inference()` uses `platform.system()` to select the executable path. Windows checks `build/bin/Release/llama-cli.exe` first and falls back to `build/bin/llama-cli` if the first path does not exist. Other platforms use `build/bin/llama-cli`. [run_inference.py:16-23]()

**Diagram: executable path selection**

```mermaid
flowchart TD
    Start["run_inference()"] --> Check["platform.system()"]
    Check -->| "Windows" | WinRelease["build/bin/Release/llama-cli.exe"]
    WinRelease --> Exists{"os.path.exists(main_path)"}
    Exists -->| "Yes" | Selected["Selected main_path"]
    Exists -->| "No" | WinFallback["build/bin/llama-cli"]
    WinFallback --> Selected
    Check -->| "Other platform" | OtherPath["build/bin/llama-cli"]
    OtherPath --> Selected
    Selected --> BuildCommand["Construct command"]
    BuildCommand --> RunCommand["run_command(command)"]
```

The wrapper does not independently verify that the non-Windows path or the Windows fallback exists before attempting execution. Failures from the subprocess call are handled by `run_command()`. [run_inference.py:8-14](), [run_inference.py:17-36]()

Sources: [run_inference.py:8-14](), [run_inference.py:16-36]()

### Command Construction and Error Handling

After selecting the executable, `run_inference()` builds a list of command arguments and calls `run_command(command)`. `run_command()` invokes `subprocess.run()` with `check=True`; if the subprocess exits with an error, it prints an error message and exits the Python process with status `1`. [run_inference.py:8-14](), [run_inference.py:24-36]()

The wrapper also installs a `SIGINT` handler in the script entry point. When invoked, that handler prints a message and exits with status `0`. [run_inference.py:38-44]()

Sources: [run_inference.py:8-14](), [run_inference.py:24-44]()

## Internal Process Flow

### Inference Pipeline Boundary

The provided Python file documents the wrapper-side steps: parse arguments, choose an executable path, build the command, and launch a subprocess. Model loading, tokenization, kernel selection, and generation are performed by the invoked `llama-cli` executable and are not implemented in the provided `run_inference.py` contents. [run_inference.py:16-36](), [run_inference.py:42-55]()

**Diagram: wrapper responsibilities and executable boundary**

```mermaid
sequenceDiagram
    participant User
    participant Script as "run_inference.py"
    participant Parser as "argparse"
    participant Wrapper as "run_inference()"
    participant Runner as "run_command()"
    participant CLI as "llama-cli"

    User->>Script: "Supply command-line arguments"
    Script->>Parser: "parse_args()"
    Parser-->>Script: "args"
    Script->>Wrapper: "run_inference()"
    Wrapper->>Wrapper: "Resolve main_path"
    Wrapper->>Wrapper: "Build command list"
    Wrapper->>Runner: "run_command(command)"
    Runner->>CLI: "subprocess.run(check=True)"
    CLI-->>User: "Executable output"
```

Sources: [run_inference.py:8-14](), [run_inference.py:16-36](), [run_inference.py:42-55]()

## Signal Handling

The script registers `signal_handler` for `SIGINT` in its main entry point. The handler prints `Ctrl+C pressed, exiting...` and calls `sys.exit(0)`. [run_inference.py:38-44]()

**Diagram: interrupt handling**

```mermaid
flowchart LR
    Interrupt["SIGINT"] --> Handler["signal_handler(sig, frame)"]
    Handler --> Message["Print exit message"]
    Message --> Exit["sys.exit(0)"]
```

Sources: [run_inference.py:38-44]()

## Next Steps

After trying the wrapper, see [Interactive CLI Inference](#3.1) for further CLI usage, [Server Deployment](#3.2) for server deployment, and [Benchmarking Performance](#3.3) for benchmarking topics. These are navigation pointers in the wiki’s planned structure; the provided file contents do not document those features. [run_inference.py:16-36]()  

For implementation context, `run_inference.py` shows how the Python wrapper invokes `llama-cli`; details of the inference engine and quantization formats are outside the scope of the provided file contents. [run_inference.py:16-36]()

Sources: [run_inference.py:16-36]()

---

# Page: Running Inference

# Running Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_inference.py](run_inference.py)

</details>



This page provides a high-level map of BitNet.cpp inference workflows and deployment options. The `run_inference.py` entry point launches the built `llama-cli` binary for prompt-based generation, while the project also describes CPU and GPU inference paths. For model preparation and quantization, see [Model Preparation](#2.2). [run_inference.py:16-36](), [README.md:50-54]()

## Prerequisites

Inference through `run_inference.py` expects a built `llama-cli` binary and a model file supplied with `-m`; the script’s default model path is a GGUF file. For build and model-preparation steps, see [Installation and Build](#2.1) and [Model Preparation](#2.2). [run_inference.py:16-33](), [run_inference.py:45-53]()

Sources: [run_inference.py:16-33](), [run_inference.py:45-53]()

## Inference Execution Architecture

The following diagram connects the user-facing inference workflow to the concrete script and binary names used by the codebase. The CLI path is shown directly; other modes are linked to their dedicated child pages.

**Diagram: Inference entry points and code entities**

```mermaid
flowchart LR
    User["User prompt and options"] --> Run["run_inference.py"]
    Run -->|"subprocess.run"| CLI["build/bin/llama-cli"]
    CLI --> Model["GGUF model file"]
    CLI --> Output["Generated text"]
    Server["Server deployment details"] --> ServerPage["Server Deployment child page"]
    Bench["Benchmarking details"] --> BenchPage["Benchmarking Performance child page"]
    GPU["GPU inference details"] --> GPUPage["GPU Inference (Experimental) child page"]
```

`run_inference.py` builds a command for `llama-cli` using the selected model, prompt, token count, thread count, context size, and temperature; it adds conversation mode when requested. [run_inference.py:16-36]()

Sources: [run_inference.py:16-36]()

## Inference Workflow

At a high level, the CLI workflow takes a model path and prompt, passes generation settings to `llama-cli`, and returns generated text. The Python wrapper selects a platform-specific path for the executable and invokes it using `subprocess.run`. [run_inference.py:8-14](), [run_inference.py:16-36]()

**Diagram: CLI request mapped to script arguments**

```mermaid
flowchart LR
    Prompt["User prompt"] --> ArgPrompt["-p / --prompt"]
    ModelFile["GGUF model file"] --> ArgModel["-m / --model"]
    Generation["Generation settings"] --> ArgSettings["-n -t -c --temp"]
    ArgPrompt --> Wrapper["run_inference()"]
    ArgModel --> Wrapper
    ArgSettings --> Wrapper
    Wrapper --> Binary["build/bin/llama-cli"]
    Binary --> Result["Generated text"]
```

Sources: [run_inference.py:16-36](), [run_inference.py:45-53]()

## Inference Modes

BitNet.cpp documents CPU and GPU inference as deployment paths. This page also links to child pages for CLI interaction, server deployment, benchmarking, and embedding-model inference; those pages provide the mode-specific details. [README.md:50-54]()

| Mode | Entry point or focus | Details |
|---|---|---|
| Interactive CLI | `run_inference.py` → `llama-cli` | See [Interactive CLI Inference](#3.1). [run_inference.py:16-36]() |
| Server deployment | HTTP API deployment | See [Server Deployment](#3.2). |
| Benchmarking | Performance, quality, and energy measurement | See [Benchmarking Performance](#3.3). |
| GPU inference | Experimental GPU inference | See [GPU Inference (Experimental)](#3.4). [README.md:50-54]() |
| Embedding inference | BitNet embedding models and I2_S conversion | See [Embedding Model Inference](#3.5). [README.md:20-26]() |

Sources: [run_inference.py:16-36](), [README.md:20-26](), [README.md:50-54]()

### Interactive CLI Inference

`run_inference.py` invokes `llama-cli` with the model path, prompt, requested token count, thread count, context size, and temperature. The optional conversation flag enables chat mode. For argument semantics and interactive usage, see [Interactive CLI Inference](#3.1). [run_inference.py:24-36](), [run_inference.py:45-53]()

Sources: [run_inference.py:24-36](), [run_inference.py:45-53]()

### Server Deployment

Server deployment is documented separately as the HTTP API path. For the server launcher, configuration, and client integration, see [Server Deployment](#3.2).

Sources: [README.md:50-54]()

### Benchmarking Performance

Benchmarking is covered separately from interactive generation so that throughput, quality, and energy-measurement workflows can be described in detail. For the available tools and how to interpret measurements, see [Benchmarking Performance](#3.3).

Sources: [README.md:50-54]()

### GPU Inference (Experimental)

BitNet.cpp describes inference on both CPU and GPU, with the GPU path identified as an available capability. For CUDA setup, checkpoint conversion, generation, and performance details, see [GPU Inference (Experimental)](#3.4). [README.md:50-54]()

Sources: [README.md:50-54]()

### Embedding Model Inference

BitNet embedding models include `BitNet-embedding-0.6B` and `BitNet-embedding-270M`. The project announcement describes I2_S conversion support and CPU prefill performance; the conversion and inference workflow is covered in [Embedding Model Inference](#3.5). [README.md:20-26]()

Sources: [README.md:20-26]()

## Common CLI Parameters

The wrapper exposes the following primary arguments. For complete CLI guidance and usage considerations, see [Interactive CLI Inference](#3.1). [run_inference.py:45-53]()

| Argument | Default | Purpose |
|---|---:|---|
| `-m`, `--model` | `models/bitnet_b1_58-3B/ggml-model-i2_s.gguf` | Model file path |
| `-p`, `--prompt` | Required | Prompt text |
| `-n`, `--n-predict` | `128` | Number of tokens to generate |
| `-t`, `--threads` | `2` | Thread count |
| `-c`, `--ctx-size` | `2048` | Prompt context size |
| `-temp`, `--temperature` | `0.8` | Sampling temperature |
| `-cnv`, `--conversation` | Disabled | Enable conversation mode |

Sources: [run_inference.py:45-53]()

## Platform-Specific Considerations

`run_inference.py` selects `build/bin/llama-cli` on non-Windows systems. On Windows, it first checks `build/bin/Release/llama-cli.exe` and falls back to `build/bin/llama-cli`. [run_inference.py:16-23]()

Sources: [run_inference.py:16-23]()

## Error Handling

The wrapper runs the command with `subprocess.run(..., check=True)`. If the process exits unsuccessfully, `run_command()` prints an error message and exits with status 1. [run_inference.py:8-14]()

Sources: [run_inference.py:8-14]()

## Signal Handling

The CLI wrapper registers a handler for `SIGINT`; on Ctrl+C, it prints a message and exits. [run_inference.py:38-44]()

Sources: [run_inference.py:38-44]()

---

# Page: Interactive CLI Inference

# Interactive CLI Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_inference.py](run_inference.py)

</details>



This page documents `run_inference.py`, the Python wrapper that passes inference options to the built `llama-cli` executable. It covers the wrapper’s arguments, command construction, chat-mode flag, and execution behavior. [run_inference.py:8-36]()

For HTTP API deployment, see [Server Deployment](#3.2). For performance measurement, see [Benchmarking Performance](#3.3). For model preparation, see [Model Preparation](#2.2).

Sources: [run_inference.py:8-36]()

---

## Overview

`run_inference.py` parses command-line arguments, selects a `llama-cli` path based on the operating system, constructs a subprocess argument list, and runs it. The script passes the model path, prompt, generation length, thread count, context size, and temperature to `llama-cli`; it also passes `-ngl 0` and conditionally appends `-cnv` when conversation mode is enabled. [run_inference.py:16-36]()

**Diagram: Python wrapper to `llama-cli`**

```mermaid
graph LR
    User["python run_inference.py arguments"] --> Parser["argparse.ArgumentParser"]
    Parser --> RunInference["run_inference"]
    RunInference --> Command["command list"]
    Command --> RunCommand["run_command"]
    RunCommand --> LlamaCLI["build/bin/llama-cli"]
    Model["args.model"] --> LlamaCLI
    LlamaCLI --> Output["process output"]
```

Sources: [run_inference.py:8-14](), [run_inference.py:16-36](), [run_inference.py:42-55]()

---

## Command-Line Arguments

The argument parser defines the following options. `--prompt` is required; the other options have defaults. [run_inference.py:45-54]()

| Argument | Short option | Type | Default | Description |
|---|---|---:|---|---|
| `--model` | `-m` | string | `models/bitnet_b1_58-3B/ggml-model-i2_s.gguf` | Model file path passed to `llama-cli` with `-m`. |
| `--n-predict` | `-n` | integer | `128` | Number of tokens passed to `llama-cli` with `-n`. |
| `--prompt` | `-p` | string | Required | Prompt passed to `llama-cli` with `-p`. |
| `--threads` | `-t` | integer | `2` | Thread count passed to `llama-cli` with `-t`. |
| `--ctx-size` | `-c` | integer | `2048` | Context size passed to `llama-cli` with `-c`. |
| `--temperature` | `-temp` | float | `0.8` | Temperature passed to `llama-cli` as `--temp`. |
| `--conversation` | `-cnv` | flag | `False` | When set, appends `-cnv` to the `llama-cli` argument list. |

Sources: [run_inference.py:45-54]()

---

## Argument Details

### Model Path (`-m`)

The model argument defaults to `models/bitnet_b1_58-3B/ggml-model-i2_s.gguf`. `run_inference()` passes the parsed value directly after the `-m` option; the script does not otherwise inspect or validate the model file. [run_inference.py:24-27](), [run_inference.py:46]()

Sources: [run_inference.py:24-27](), [run_inference.py:46]()

### Token Generation (`-n`)

The default prediction count is `128`. The value is converted to a string and passed to `llama-cli` after `-n`. [run_inference.py:27](), [run_inference.py:47]()

Sources: [run_inference.py:27](), [run_inference.py:47]()

### Threading (`-t`)

The default thread count is `2`. The parsed integer is converted to a string and passed after `-t`. The wrapper does not select a thread count based on detected hardware. [run_inference.py:28](), [run_inference.py:49]()

Sources: [run_inference.py:28](), [run_inference.py:49]()

### Context Size (`-c`)

The default context-size value is `2048`. The wrapper passes it after `-c`; context-window behavior is handled by `llama-cli`, not implemented by this Python script. [run_inference.py:31](), [run_inference.py:50]()

Sources: [run_inference.py:31](), [run_inference.py:50]()

### Temperature (`-temp`)

The parser accepts `--temperature` or `-temp` as a float, with a default of `0.8`. The wrapper passes the value to `llama-cli` using the `--temp` option. [run_inference.py:32](), [run_inference.py:51]()

Sources: [run_inference.py:32](), [run_inference.py:51]()

---

## Single-Shot Inference Mode

If `--conversation` is not set, the wrapper does not append `-cnv` to the command. It still passes the required prompt and the other configured inference parameters to `llama-cli`. The generation and output behavior itself is performed by that executable. [run_inference.py:24-36](), [run_inference.py:48-54]()

**Diagram: single-shot argument flow**

```mermaid
sequenceDiagram
    participant User as "User"
    participant Script as "run_inference.py"
    participant CLI as "llama-cli"
    User->>Script: "Provide required -p prompt"
    Script->>Script: "parse_args"
    Script->>Script: "run_inference constructs command"
    Script->>CLI: "run_command launches subprocess"
    CLI-->>User: "Process output"
```

Sources: [run_inference.py:8-14](), [run_inference.py:16-36](), [run_inference.py:42-55]()

---

## Conversation Mode

The `--conversation` option (short form `-cnv`) is a boolean flag. When enabled, `run_inference()` appends the literal `-cnv` argument to the command passed to `llama-cli`. The Python wrapper does not implement a chat loop or manage conversation history; those behaviors, if provided, belong to `llama-cli`. [run_inference.py:34-36](), [run_inference.py:52]()

**Diagram: conversation flag mapping**

```mermaid
flowchart TD
    Args["argparse arguments"] --> Flag{"args.conversation"}
    Flag -->|"False"| Base["base command list"]
    Flag -->|"True"| Append["append -cnv"]
    Append --> Final["command passed to run_command"]
    Base --> Final
    Final --> CLI["llama-cli"]
```

Sources: [run_inference.py:24-36](), [run_inference.py:52-54]()

### Enabling Chat Mode

Set `--conversation` or `-cnv` to make the wrapper append `-cnv` to the `llama-cli` command. The prompt remains the value supplied through `-p`; the wrapper does not transform it into a system prompt. [run_inference.py:29-35](), [run_inference.py:48](), [run_inference.py:52]()

Sources: [run_inference.py:29-35](), [run_inference.py:48](), [run_inference.py:52]()

---

## Technical Architecture

### Script Structure

The wrapper has three main stages: `argparse.ArgumentParser` parses user options, `run_inference()` selects the executable and builds its arguments, and `run_command()` invokes the subprocess and handles a nonzero exit status. [run_inference.py:8-14](), [run_inference.py:16-36](), [run_inference.py:45-55]()

**Diagram: Python functions and process boundary**

```mermaid
graph TB
    Parser["argparse.ArgumentParser"] --> Args["args"]
    Args --> RunInference["run_inference"]
    RunInference --> Platform["platform.system"]
    Platform --> Path["main_path"]
    RunInference --> Command["command"]
    Command --> RunCommand["run_command"]
    RunCommand --> Subprocess["subprocess.run"]
    Subprocess --> CLI["llama-cli process"]
```

Sources: [run_inference.py:8-14](), [run_inference.py:16-36](), [run_inference.py:42-55]()

### Binary Path Resolution

The script uses `build/bin/llama-cli` on non-Windows platforms. On Windows, it first checks `build/bin/Release/llama-cli.exe`; if that path does not exist, it selects `build/bin/llama-cli`. [run_inference.py:16-23]()

| Platform | Selected path |
|---|---|
| Windows, when the Release executable exists | `build/bin/Release/llama-cli.exe` |
| Windows, otherwise | `build/bin/llama-cli` |
| Non-Windows | `build/bin/llama-cli` |

Sources: [run_inference.py:16-23]()

### Command Construction

`run_inference()` constructs a list beginning with the selected executable path. It then adds `-m`, `-n`, `-t`, and `-p` with their parsed values, followed by `-ngl 0`, `-c`, and `--temp`. If `args.conversation` is true, it appends `-cnv`. The constructed list is passed to `run_command()`. [run_inference.py:24-36]()

**Diagram: argument-to-command mapping**

```mermaid
flowchart LR
    Model["args.model"] --> M["-m"]
    Predict["args.n_predict"] --> N["-n"]
    Threads["args.threads"] --> T["-t"]
    Prompt["args.prompt"] --> P["-p"]
    Context["args.ctx_size"] --> C["-c"]
    Temperature["args.temperature"] --> Temp["--temp"]
    Fixed["literal -ngl 0"] --> Command["command list"]
    M --> Command
    N --> Command
    T --> Command
    P --> Command
    C --> Command
    Temp --> Command
    Conversation["args.conversation true"] --> CNV["append -cnv"]
    CNV --> Command
    Command --> RunCommand["run_command"]
```

Sources: [run_inference.py:24-36]()

---

## Signal Handling

The script registers `signal_handler` for `SIGINT`. The handler prints `Ctrl+C pressed, exiting...` and exits the Python process with status `0`. [run_inference.py:38-44]()

Sources: [run_inference.py:38-44]()

---

## Common Usage Patterns

The parser requires a prompt and permits the model, prediction count, thread count, context size, temperature, and conversation flag to be configured. These options are passed through as described above. [run_inference.py:24-35](), [run_inference.py:45-54]()

| Use case | Relevant options |
|---|---|
| Use the default model and other defaults | Provide required `-p` prompt. |
| Select a model file | `-m` / `--model` |
| Change the requested token count | `-n` / `--n-predict` |
| Change the thread count | `-t` / `--threads` |
| Change context size | `-c` / `--ctx-size` |
| Change temperature | `-temp` / `--temperature` |
| Enable conversation mode | `-cnv` / `--conversation` |

Sources: [run_inference.py:24-35](), [run_inference.py:45-54]()

---

## Integration with `llama-cli`

`run_inference.py` delegates execution to the `llama-cli` executable by calling `run_command()` with the constructed argument list. The wrapper explicitly supplies `-ngl 0`; it does not expose a command-line option for changing that value. Details of model loading and token generation are outside the provided Python wrapper. [run_inference.py:24-36]()

**Diagram: wrapper-to-executable boundary**

```mermaid
graph LR
    RunInference["run_inference"] --> Command["command"]
    Command --> RunCommand["run_command"]
    RunCommand --> SubprocessRun["subprocess.run"]
    SubprocessRun --> MainPath["main_path"]
    MainPath --> LlamaCLI["llama-cli"]
    Command --> ModelArg["-m args.model"]
    Command --> PromptArg["-p args.prompt"]
    Command --> PredictArg["-n args.n_predict"]
```

Sources: [run_inference.py:8-14](), [run_inference.py:16-36]()

---

## Error Handling

`run_command()` invokes `subprocess.run(command, shell=shell, check=True)`. If that call raises `subprocess.CalledProcessError`, the function prints an error message and exits with status `1`. The script also registers a separate SIGINT handler that exits with status `0`. [run_inference.py:8-14](), [run_inference.py:38-44]()

Sources: [run_inference.py:8-14](), [run_inference.py:38-44]()

---

## Parameter and Execution Notes

The wrapper’s defaults are two threads, a context size of `2048`, `128` predicted tokens, and a temperature of `0.8`. It always includes `-ngl 0`, and the parser exposes no option to override that argument. [run_inference.py:24-33](), [run_inference.py:47-52]()

Sources: [run_inference.py:24-33](), [run_inference.py:47-52]()

---

# Page: Server Deployment

# Server Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [run_inference_server.py](run_inference_server.py)

</details>



This page documents how to deploy BitNet.cpp as an HTTP server for production inference workloads. The server mode enables API-based access to BitNet models, supporting multiple concurrent clients through continuous batching.

For interactive command-line inference, see [Interactive CLI Inference](#3.1). For performance measurement, see [Benchmarking Performance](#3.3).

## Overview

The server deployment uses `llama-server`, a component from the llama.cpp submodule that provides an HTTP API for model inference. The `run_inference_server.py` script wraps the server executable with BitNet-specific configurations and provides a simplified interface for deployment [run_inference_server.py:1-64]().

**Key Capabilities:**
- HTTP REST API for inference requests
- Continuous batching (`-cb` flag) for efficient multi-client handling [run_inference_server.py:35]()
- Configurable host, port, and resource limits [run_inference_server.py:53-62]()
- Compatible with all quantized GGUF models (I2_S, TL1, TL2)

Sources: [run_inference_server.py:1-64](), [CMakeLists.txt:42]()

## Server Architecture

```mermaid
graph TB
    subgraph "Deployment_Layer"
        RUN_SERVER["run_inference_server.py"]
        CLI_ARGS["Command Line Arguments<br/>--model, --host, --port, --threads"]
    end
    
    subgraph "Server_Process"
        LLAMA_SERVER["llama-server executable<br/>build/bin/llama-server"]
        CONT_BATCH["Continuous Batching<br/>-cb flag"]
        THREAD_POOL["Thread Pool<br/>-t parameter"]
        CTX_WINDOW["Context Window<br/>-c parameter"]
    end
    
    subgraph "Model_Layer"
        GGUF_MODEL["GGUF Model File<br/>ggml-model-i2_s.gguf"]
        GGML_ENGINE["GGML Inference Engine"]
        BITNET_KERNELS["BitNet Kernels<br/>I2_S/TL1/TL2"]
    end
    
    subgraph "API_Layer"
        HTTP_LISTENER["HTTP Listener<br/>--host:--port"]
        API_ENDPOINTS["API Endpoints<br/>/completion<br/>/v1/chat/completions"]
        CLIENT_APPS["Client Applications"]
    end
    
    CLI_ARGS --> RUN_SERVER
    RUN_SERVER --> LLAMA_SERVER
    RUN_SERVER --> CONT_BATCH
    
    LLAMA_SERVER --> THREAD_POOL
    LLAMA_SERVER --> CTX_WINDOW
    LLAMA_SERVER --> HTTP_LISTENER
    
    LLAMA_SERVER --> GGUF_MODEL
    GGUF_MODEL --> GGML_ENGINE
    GGML_ENGINE --> BITNET_KERNELS
    
    HTTP_LISTENER --> API_ENDPOINTS
    API_ENDPOINTS --> CLIENT_APPS
    
    CONT_BATCH -.optimizes.-> THREAD_POOL
```

**Server Architecture Diagram**: Shows how `run_inference_server.py` orchestrates the `llama-server` executable with continuous batching enabled, threading configuration, and HTTP API exposure [run_inference_server.py:16-44]().

Sources: [run_inference_server.py:16-44]()

## Prerequisites

Before deploying the server, ensure the following steps are completed:

1. **Build System**: The project must be compiled with server support enabled via `LLAMA_BUILD_SERVER` in CMake [CMakeLists.txt:42]()
2. **Model Preparation**: At least one quantized GGUF model must be available (see [Model Preparation](#2.2))
3. **Network Configuration**: Firewall rules must allow incoming connections on the chosen port

The server executable is automatically built when compiling the project and is located at:
- Linux/macOS: `build/bin/llama-server` [run_inference_server.py:21-23]()
- Windows: `build/bin/Release/llama-server.exe` or `build/bin/llama-server` [run_inference_server.py:18-20]()

Sources: [run_inference_server.py:17-23](), [CMakeLists.txt:42]()

## Starting the Server

### Basic Server Launch

```mermaid
flowchart LR
    subgraph "Input"
        ARGS["Command Arguments"]
        MODEL["Model Path<br/>ggml-model-i2_s.gguf"]
    end
    
    subgraph "run_inference_server.py"
        PARSE["Argument Parser<br/>argparse"]
        DETECT["Platform Detection<br/>platform.system()"]
        BUILD_CMD["Command Builder<br/>List assembly"]
    end
    
    subgraph "Execution"
        SUBPROCESS["subprocess.run()<br/>shell=False"]
        SERVER_PROC["llama-server Process"]
        SIGINT["Signal Handler<br/>SIGINT/Ctrl+C"]
    end
    
    subgraph "Output"
        HTTP["HTTP Server<br/>host:port"]
        LOGS["stdout/stderr"]
    end
    
    ARGS --> PARSE
    MODEL --> PARSE
    PARSE --> DETECT
    DETECT --> BUILD_CMD
    BUILD_CMD --> SUBPROCESS
    SUBPROCESS --> SERVER_PROC
    SIGINT -.graceful shutdown.-> SERVER_PROC
    SERVER_PROC --> HTTP
    SERVER_PROC --> LOGS
```

**Server Launch Flow Diagram**: Traces the execution path from command-line arguments through `run_inference_server.py` to the running `llama-server` process [run_inference_server.py:50-64]().

The simplest way to start the server:

```bash
python run_inference_server.py -m models/BitNet-b1.58-2B-4T/ggml-model-i2_s.gguf
```

This starts the server with default configuration:
- Host: `127.0.0.1` (localhost only) [run_inference_server.py:60]()
- Port: `8080` [run_inference_server.py:61]()
- Context size: `2048` tokens [run_inference_server.py:58]()
- Threads: `2` [run_inference_server.py:57]()
- Max tokens: `4096` [run_inference_server.py:56]()

Sources: [run_inference_server.py:50-64]()

### Configuration Options

The server supports the command-line arguments parsed via `argparse` [run_inference_server.py:53-63]():

| Argument | Short | Type | Default | Description |
|----------|-------|------|---------|-------------|
| `--model` | `-m` | str | `models/bitnet_b1_58-3B/ggml-model-i2_s.gguf` | Path to quantized GGUF model file [run_inference_server.py:54]() |
| `--prompt` | `-p` | str | None | System prompt (prepended to all requests) [run_inference_server.py:55]() |
| `--n-predict` | `-n` | int | `4096` | Maximum tokens to generate per request [run_inference_server.py:56]() |
| `--threads` | `-t` | int | `2` | Number of CPU threads for inference [run_inference_server.py:57]() |
| `--ctx-size` | `-c` | int | `2048` | Context window size (prompt + generation) [run_inference_server.py:58]() |
| `--temperature` | | float | `0.8` | Sampling temperature for generation [run_inference_server.py:59]() |
| `--host` | | str | `127.0.0.1` | IP address to bind the server to [run_inference_server.py:60]() |
| `--port` | | int | `8080` | TCP port for HTTP listener [run_inference_server.py:61]() |

**Additional Server Flags** (passed internally by `run_inference_server.py`):
- `-ngl 0`: Disables GPU layer offloading (CPU-only inference) [run_inference_server.py:31]()
- `-cb`: Enables continuous batching for concurrent request handling [run_inference_server.py:35]()

Sources: [run_inference_server.py:25-36](), [run_inference_server.py:53-62]()

### Production Configuration Example

For production deployment with higher capacity:

```bash
python run_inference_server.py \
  -m models/BitNet-b1.58-2B-4T/ggml-model-i2_s.gguf \
  -t 8 \
  -c 4096 \
  -n 8192 \
  --host 0.0.0.0 \
  --port 8080 \
  --temperature 0.7
```

**Configuration Notes:**
- `--host 0.0.0.0`: Accepts connections from any network interface (required for remote access) [run_inference_server.py:33]()
- `-t 8`: Uses 8 threads (adjust based on available CPU cores) [run_inference_server.py:29]()
- `-c 4096`: Larger context window for longer conversations [run_inference_server.py:28]()
- `-n 8192`: Higher generation limit for complex tasks [run_inference_server.py:30]()

Sources: [run_inference_server.py:25-44]()

## Server Command Construction

```mermaid
graph TB
    subgraph "Python_Layer"
        ARGS_OBJ["args object<br/>argparse.Namespace"]
        PLATFORM["platform.system()"]
    end
    
    subgraph "Path_Resolution"
        BUILD_DIR["build_dir = 'build'"]
        WIN_CHECK{{"Windows?"}}
        WIN_PATH["build/bin/Release/llama-server.exe"]
        UNIX_PATH["build/bin/llama-server"]
        EXISTS{{"File exists?"}}
        FALLBACK["build/bin/llama-server"]
    end
    
    subgraph "Command_Assembly"
        CMD_LIST["command = list"]
        ADD_SERVER["server_path"]
        ADD_MODEL["-m args.model"]
        ADD_CTX["-c args.ctx_size"]
        ADD_THREADS["-t args.threads"]
        ADD_PREDICT["-n args.n_predict"]
        ADD_TEMP["--temp args.temperature"]
        ADD_HOST["--host args.host"]
        ADD_PORT["--port args.port"]
        ADD_CB["-cb"]
        ADD_NGL["-ngl 0"]
        OPT_PROMPT{{"args.prompt?"}}
        ADD_PROMPT_CMD["-p args.prompt"]
    end
    
    subgraph "Execution"
        SUBPROCESS["subprocess.run(command)"]
    end
    
    ARGS_OBJ --> CMD_LIST
    PLATFORM --> WIN_CHECK
    BUILD_DIR --> WIN_CHECK
    
    WIN_CHECK -->|"Yes"| WIN_PATH
    WIN_CHECK -->|"No"| UNIX_PATH
    WIN_PATH --> EXISTS
    EXISTS -->|"No"| FALLBACK
    EXISTS -->|"Yes"| ADD_SERVER
    UNIX_PATH --> ADD_SERVER
    FALLBACK --> ADD_SERVER
    
    ADD_SERVER --> CMD_LIST
    CMD_LIST --> ADD_MODEL
    ADD_MODEL --> ADD_CTX
    ADD_CTX --> ADD_THREADS
    ADD_THREADS --> ADD_PREDICT
    ADD_PREDICT --> ADD_NGL
    ADD_NGL --> ADD_TEMP
    ADD_TEMP --> ADD_HOST
    ADD_HOST --> ADD_PORT
    ADD_PORT --> ADD_CB
    ADD_CB --> OPT_PROMPT
    OPT_PROMPT -->|"Yes"| ADD_PROMPT_CMD
    OPT_PROMPT -->|"No"| SUBPROCESS
    ADD_PROMPT_CMD --> SUBPROCESS
```

**Command Construction Flow Diagram**: Details how `run_inference_server.py` builds the command list for `subprocess.run()`, including platform-specific path resolution and conditional argument inclusion [run_inference_server.py:16-44]().

The script performs the following operations:
1. **Platform Detection**: Determines OS via `platform.system()` to locate the correct executable path [run_inference_server.py:4](), [run_inference_server.py:17-23]()
2. **Command List Assembly**: Builds argument list for `run_command()` [run_inference_server.py:25-36]()
3. **Optional Arguments**: Conditionally adds `--prompt` if provided [run_inference_server.py:38-39]()
4. **Process Execution**: Launches server via `run_command()` utilizing `subprocess.run()` with `check=True` for error detection [run_inference_server.py:8-14](), [run_inference_server.py:44]()

Sources: [run_inference_server.py:1-44]()

## HTTP API Endpoints

The `llama-server` executable provides a REST API compatible with OpenAI's completion format. While the complete API specification is maintained by llama.cpp, the primary endpoints are:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/completion` | POST | Raw completion requests (llama.cpp format) |
| `/v1/chat/completions` | POST | Chat completion requests (OpenAI-compatible) |
| `/health` | GET | Server health check |
| `/props` | GET | Model properties and configuration |
| `/tokenize` | POST | Tokenize input text |
| `/detokenize` | POST | Detokenize token IDs |

**Note**: The server runs in continuous batching mode (`-cb` flag enabled by default) [run_inference_server.py:35](), which allows efficient handling of multiple concurrent requests by batching them during inference.

Sources: [run_inference_server.py:35]()

## Client Integration

### Python Client Example

```python
import requests
import json

# Server configuration
server_url = "http://127.0.0.1:8080"

# Basic completion request
def generate_text(prompt, max_tokens=100):
    response = requests.post(
        f"{server_url}/completion",
        json={
            "prompt": prompt,
            "n_predict": max_tokens,
            "temperature": 0.8,
            "stop": ["\n"]
        }
    )
    return response.json()

# Chat completion request (OpenAI-compatible)
def chat_completion(messages, max_tokens=100):
    response = requests.post(
        f"{server_url}/v1/chat/completions",
        json={
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": 0.8
        }
    )
    return response.json()

# Example usage
result = generate_text("The capital of France is", max_tokens=50)
print(result.get("content", ""))
```

### cURL Example

```bash
# Basic completion
curl http://127.0.0.1:8080/completion \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "The capital of France is",
    "n_predict": 50,
    "temperature": 0.8
  }'

# Health check
curl http://127.0.0.1:8080/health
```

Sources: [run_inference_server.py:25-44]()

## Process Management

### Signal Handling

The server script includes a signal handler `signal_handler()` for graceful shutdown [run_inference_server.py:46-48]():

```mermaid
graph LR
    USER["User Input<br/>Ctrl+C"]
    SIGINT["SIGINT Signal"]
    HANDLER["signal_handler()<br/>line 46-48"]
    SHUTDOWN["sys.exit(0)"]
    CLEANUP["Process Cleanup"]
    
    USER --> SIGINT
    SIGINT --> HANDLER
    HANDLER --> SHUTDOWN
    SHUTDOWN --> CLEANUP
```

**Signal Handler Flow Diagram**: Shows how `SIGINT` (Ctrl+C) is trapped and handled for clean server shutdown [run_inference_server.py:46-51]().

The signal handler is registered at script startup via `signal.signal(signal.SIGINT, signal_handler)` [run_inference_server.py:51]() and prints a shutdown message before exiting [run_inference_server.py:47]().

Sources: [run_inference_server.py:46-51]()

### Error Handling

The `run_command()` function uses `subprocess.run()` with `check=True`, which raises `subprocess.CalledProcessError` if the server exits with a non-zero status [run_inference_server.py:8-14](). This ensures:

1. Early detection of configuration errors [run_inference_server.py:12-14]()
2. Automatic error logging to stdout/stderr [run_inference_server.py:13]()
3. Clean exit with status code 1 [run_inference_server.py:14]()

Sources: [run_inference_server.py:8-14]()

## Production Deployment Considerations

### Security Configuration

**Default Configuration (Development Only):**
- Host: `127.0.0.1` - Only accepts local connections [run_inference_server.py:60]()
- No authentication or rate limiting
- No TLS/SSL encryption

**Production Recommendations:**
1. **Reverse Proxy**: Deploy behind nginx/Apache with TLS termination, authentication, rate limiting, and request logging.
2. **Network Isolation**: Use `--host 127.0.0.1` and expose only through a reverse proxy.
3. **Resource Limits**: Set appropriate `-t`, `-c`, and `-n` values based on available hardware [run_inference_server.py:56-58]()

### Resource Allocation

- **Thread Count (`-t`)**: Recommended to match the number of physical CPU cores to minimize context switching overhead while fully utilizing execution units [run_inference_server.py:57]().
- **Context Size (`-c`)**: Controls context window memory footprint [run_inference_server.py:58](). Must not exceed the model's maximum supported context length.
- **Max Tokens (`-n`)**: Dictates response length boundaries per request [run_inference_server.py:56]().

Sources: [run_inference_server.py:53-62]()

### Monitoring and Logging

The server outputs logs directly to stdout/stderr via `run_command()` [run_inference_server.py:11](). For production deployments:
1. **Redirect Output**: Capture logs for auditing and monitoring [run_inference_server.py:1-64]()
2. **Health Checks**: Poll the `/health` endpoint regularly
3. **Horizontal Scaling**: Deploy multiple stateless server instances behind a load balancer (such as HAProxy or Nginx), ensuring each instance loads its own dedicated model copy into memory [run_inference_server.py:1-64]()

Sources: [run_inference_server.py:1-64]()

## Troubleshooting

### Server Fails to Start

**Symptom**: Script exits with `Error occurred while running command` [run_inference_server.py:13]()

**Possible Causes:**
1. **Missing executable**: Server binary not built under `build/bin/llama-server` [run_inference_server.py:17-23]()
2. **Invalid model path**: The path provided via `-m` is missing or invalid [run_inference_server.py:54]()
3. **Port conflict**: Another process is already bound to the designated TCP port [run_inference_server.py:61]()

Sources: [run_inference_server.py:8-23]()

### Connection Refused

**Symptom**: Client cannot connect to the server endpoint.

**Possible Causes:**
1. **Localhost binding**: Server bound to `127.0.0.1` while requests originate externally [run_inference_server.py:60]()
   - *Solution*: Launch with `--host 0.0.0.0` [run_inference_server.py:33]()
2. **Firewall restrictions**: Port blocked by system firewall policies.

Sources: [run_inference_server.py:60-61]()

## Related Documentation

- **[Interactive CLI Inference](#3.1)**: For command-line inference without server deployment
- **[Benchmarking Performance](#3.3)**: For measuring server throughput and latency
- **[Performance Tuning Guide](#5.1)**: For optimizing GEMM configurations
- **[llama.cpp Integration](#4.2)**: For understanding the underlying server architecture

---

# Page: Benchmarking Performance

# Benchmarking Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/assets/performance_comparison_cobalt100_dotprod.png](src/assets/performance_comparison_cobalt100_dotprod.png)
- [src/assets/performance_comparison_i7-13800h.png](src/assets/performance_comparison_i7-13800h.png)
- [utils/e2e_benchmark.py](utils/e2e_benchmark.py)
- [utils/test_perplexity.py](utils/test_perplexity.py)
- [utils/test_power.sh](utils/test_power.sh)

</details>



## Purpose and Scope

This page documents three utilities for measuring BitNet.cpp inference throughput, model perplexity, and an estimated CPU power/energy figure: `utils/e2e_benchmark.py`, `utils/test_perplexity.py`, and `utils/test_power.sh`. The tools exercise different parts of the benchmark path: `e2e_benchmark.py` wraps `llama-bench`, `PerplexityTester` invokes `llama-perplexity`, and `test_power.sh` runs `llama-bench` while sampling CPU statistics. [utils/e2e_benchmark.py:25-46](), [utils/test_perplexity.py:20-34](), [utils/test_power.sh:33-44](), [utils/test_power.sh:75-123]()

Sources: [utils/e2e_benchmark.py:25-46](), [utils/test_perplexity.py:20-34](), [utils/test_power.sh:33-44](), [utils/test_power.sh:75-123]()

## Benchmarking Architecture

The three tools report different kinds of evidence. Use the throughput benchmark to compare prompt processing and generation rates, perplexity testing to evaluate model quality on text datasets, and the power script to associate a throughput result with its CPU-statistics-based power estimate. [utils/e2e_benchmark.py:36-46](), [utils/test_perplexity.py:116-177](), [utils/test_power.sh:46-57](), [utils/test_power.sh:113-123]()

**Diagram: Benchmark tools and code entities**

```mermaid
flowchart LR
    User["Benchmark operator"] --> E2E["utils/e2e_benchmark.py"]
    E2E --> RunBenchmark["run_benchmark()"]
    RunBenchmark --> LlamaBench["build/bin/llama-bench"]
    LlamaBench --> Throughput["Inference throughput"]

    User --> PPL["utils/test_perplexity.py"]
    PPL --> Tester["PerplexityTester"]
    Tester --> RunPPL["run_perplexity_test()"]
    RunPPL --> LlamaPPL["llama-perplexity"]
    LlamaPPL --> Quality["Dataset perplexity"]

    User --> Power["utils/test_power.sh"]
    Power --> RunOne["run_benchmark()"]
    RunOne --> LlamaBench
    RunOne --> Monitor["monitor_cpu()"]
    Monitor --> CpuLog["CPU usage and average frequency"]
    CpuLog --> Estimate["calculate_power()"]
    LlamaBench --> Extract["extract_throughput()"]
    Extract --> Csv["Throughput, estimated power, J/token CSV"]
    Estimate --> Csv
```

Sources: [utils/e2e_benchmark.py:8-46](), [utils/test_perplexity.py:20-23](), [utils/test_perplexity.py:116-177](), [utils/test_power.sh:33-72](), [utils/test_power.sh:75-123]()

**Diagram: Natural-language measurements mapped to code entities**

```mermaid
flowchart TB
    subgraph "Measurement goal"
        Speed["Inference throughput"]
        Quality["Text-model quality"]
        Energy["Power and energy estimate"]
    end

    subgraph "Code entity"
        E2E["run_benchmark()"]
        PPL["PerplexityTester.run_perplexity_test()"]
        Monitor["monitor_cpu()"]
        Calc["calculate_power()"]
        Parse["extract_throughput()"]
    end

    Speed --> E2E
    Quality --> PPL
    Energy --> Monitor
    Monitor --> Calc
    Speed --> Parse
    Parse --> Energy
```

Sources: [utils/e2e_benchmark.py:25-46](), [utils/test_perplexity.py:116-177](), [utils/test_power.sh:33-72](), [utils/test_power.sh:75-123]()

## End-to-End Throughput with `e2e_benchmark.py`

`utils/e2e_benchmark.py` is a Python wrapper that locates `llama-bench`, constructs a CPU-oriented benchmark invocation, and runs it. It requires a model path; its optional arguments configure generated-token count, prompt-token count, and thread count. Defaults are 128 generated tokens, 512 prompt tokens, and 2 threads. [utils/e2e_benchmark.py:25-54]()

Sources: [utils/e2e_benchmark.py:25-54]()

### Arguments and benchmark configuration

| Argument | Default | Meaning |
|---|---:|---|
| `-m`, `--model` | Required | Model file path. |
| `-n`, `--n-token` | `128` | Number of generated tokens passed to `llama-bench`. |
| `-p`, `--n-prompt` | `512` | Prompt token count passed to `llama-bench`. |
| `-t`, `--threads` | `2` | Thread count passed to `llama-bench`. |

The wrapper sets `-ngl 0` for no GPU-layer offload, `-b 1` for batch size 1, and `-r 5` for five repetitions. It locates `llama-bench` under the repository’s `build/bin` directory; on Windows it first checks `build/bin/Release/llama-bench.exe` and then `build/bin/llama-bench`. If no candidate exists, it logs an error and exits. [utils/e2e_benchmark.py:25-46](), [utils/e2e_benchmark.py:48-54]()

Sources: [utils/e2e_benchmark.py:25-54]()

### Execution flow

`parse_args()` defines the command-line interface, and the main guard stores the parsed arguments in the module-level `args` variable before calling `run_benchmark()`. `run_benchmark()` builds the command and passes it to `run_command()`, which executes it through `subprocess.run()` with `check=True`. The benchmark output is produced by `llama-bench`; the wrapper does not parse or store the metrics itself. [utils/e2e_benchmark.py:8-23](), [utils/e2e_benchmark.py:25-46](), [utils/e2e_benchmark.py:48-59]()

Sources: [utils/e2e_benchmark.py:8-23](), [utils/e2e_benchmark.py:25-59]()

**Diagram: `e2e_benchmark.py` control and data flow**

```mermaid
flowchart LR
    Args["parse_args()"] --> Main["__main__"]
    Main --> Run["run_benchmark()"]
    Run --> Locate["Locate build/bin/llama-bench"]
    Model["--model"] --> Command["Construct llama-bench command"]
    Tokens["--n-token"] --> Command
    Prompt["--n-prompt"] --> Command
    Threads["--threads"] --> Command
    Locate --> Command
    Command --> Execute["run_command()"]
    Execute --> Proc["subprocess.run()"]
    Proc --> Result["llama-bench output"]
```

Sources: [utils/e2e_benchmark.py:8-23](), [utils/e2e_benchmark.py:25-59]()

### Interpreting the workload

The script passes prompt size (`-p`) and generated-token count (`-n`) to `llama-bench`; varying these values changes the workload being measured. The invocation is CPU-only (`-ngl 0`) and uses one batch (`-b 1`), so keep those settings and the model constant when comparing runs made with different thread counts or token counts. [utils/e2e_benchmark.py:36-46]()

Sources: [utils/e2e_benchmark.py:36-46]()

## Perplexity and Model Quality with `test_perplexity.py`

`utils/test_perplexity.py` defines `PerplexityTester`, which manages model and binary paths, dataset discovery, optional quick-dataset creation, and individual `llama-perplexity` runs. Its constructor defaults to `../build/bin/llama-perplexity`, `../data`, and `perplexity_results`; it can also be configured for quick mode, embedding tests, a quantizer binary, and an optional CSV output path. [utils/test_perplexity.py:20-34]()

Sources: [utils/test_perplexity.py:20-34]()

### Dataset discovery and quick mode

`find_datasets()` searches immediate subdirectories of the configured data directory for a file named `test.txt`. For each match, it records the dataset directory name, file path, byte size, and size in megabytes. If the data directory does not exist, it prints a message and returns an empty dataset list. [utils/test_perplexity.py:63-89]()

In quick mode, `create_quick_dataset()` reads up to the first 4,096 characters of a dataset by default and writes them to a temporary UTF-8 text file. The temporary path is tracked in `temp_files`; `cleanup_temp_files()` attempts to remove tracked files and then clears that list. [utils/test_perplexity.py:91-114]()

Sources: [utils/test_perplexity.py:63-114]()

### Running and parsing a dataset test

`run_perplexity_test()` selects either a supplied model override or the tester’s configured model. It invokes `llama-perplexity` with the selected model, dataset file, thread count (default 16), context size (default 512), and `-ngl 0` for CPU-only execution. The subprocess captures standard output and standard error, has a one-hour timeout, and runs with the current working directory. [utils/test_perplexity.py:116-147]()

On a successful process exit, the method combines stdout and stderr and passes the combined text to `parse_perplexity()`. A parsed value is reported as a successful test; inability to parse it is reported as a parse error. A nonzero process return code is reported as a failed test. The returned result includes the dataset name, perplexity value, and elapsed time, along with the test status. [utils/test_perplexity.py:149-178]()

Sources: [utils/test_perplexity.py:116-178]()

**Diagram: dataset-to-perplexity data flow**

```mermaid
flowchart LR
    DataDir["data_dir"] --> Find["find_datasets()"]
    Find --> TestTxt["dataset_dir/test.txt"]
    TestTxt --> Quick{"quick_mode?"}
    Quick -->|"Yes"| Create["create_quick_dataset()"]
    Quick -->|"No"| Select["Use test.txt"]
    Create --> Select
    Select --> Run["run_perplexity_test()"]
    Model["model_path or model_override"] --> Run
    Run --> Command["llama-perplexity -m -f -t -c -ngl 0"]
    Command --> Output["stdout and stderr"]
    Output --> Parse["parse_perplexity()"]
    Parse --> Result["Per-dataset value, status, elapsed time"]
```

Sources: [utils/test_perplexity.py:63-114](), [utils/test_perplexity.py:116-178]()

### Embedding-test configuration

The constructor’s `test_embeddings` option controls whether the configured quantizer binary is required: when embedding tests are enabled, initialization checks that the quantizer exists. The class also defines candidate embedding types including `F32`, `F16`, `Q8_0`, `Q6_K`, `Q5_0`, `Q4_0`, `Q3_K`, and `TQ2_0`. [utils/test_perplexity.py:20-46](), [utils/test_perplexity.py:51-61]()

Sources: [utils/test_perplexity.py:20-61]()

## CPU Power and Energy Estimate with `test_power.sh`

`utils/test_power.sh` runs `llama-bench` for prompt-processing and token-generation workloads across caller-specified thread counts. It validates that exactly four arguments are supplied and that the model file exists, creates the output directory when needed, and writes a CSV header before running the benchmarks. [utils/test_power.sh:8-31](), [utils/test_power.sh:125-127]()

The script’s usage comment names the script `monitor_power.sh`, but the file supplied here is `utils/test_power.sh`. Its four positional arguments are model path, output CSV path, prompt-processing thread list, and token-generation thread list. [utils/test_power.sh:1-18]()

Sources: [utils/test_power.sh:1-31](), [utils/test_power.sh:125-127]()

### Workloads, sampling, and calculations

For each benchmark run, `run_benchmark()` selects `-n 0` and workload name `pp128` for prompt processing, or `-n 128` and workload name `tg128` for token generation. Both use `-p 128`, `-ngl 0`, and the selected thread count. The benchmark binary is invoked as `./build/bin/llama-bench`. [utils/test_power.sh:75-99]()

While the benchmark runs, `monitor_cpu()` samples CPU usage and average CPU frequency every 0.5 seconds and writes timestamped values to a temporary log. `calculate_power()` averages the logged CPU usage and estimates power as average CPU usage multiplied by 200 watts and divided by 100. This is an estimate derived from CPU utilization, not a direct power-meter reading. [utils/test_power.sh:33-57]()

`extract_throughput()` searches the benchmark output for the workload name and extracts the mean immediately preceding the `±` marker. The script computes joules per token by dividing the estimated power by extracted throughput when throughput is positive; otherwise it reports zero. [utils/test_power.sh:60-73](), [utils/test_power.sh:104-123]()

Sources: [utils/test_power.sh:33-73](), [utils/test_power.sh:75-123]()

**Diagram: `test_power.sh` run lifecycle**

```mermaid
flowchart TD
    Input["Model, output CSV, pp thread list, tg thread list"] --> Validate["Validate arguments and model"]
    Validate --> Header["Write CSV header"]
    Header --> PP["Iterate PP_THREADS"]
    Header --> TG["Iterate TG_THREADS"]
    PP --> Workload["run_benchmark(pp, threads)"]
    TG --> Workload2["run_benchmark(tg, threads)"]
    Workload --> Start["Start monitor_cpu()"]
    Workload2 --> Start
    Start --> Bench["Run build/bin/llama-bench"]
    Bench --> Stop["Stop CPU monitor"]
    Stop --> Throughput["extract_throughput()"]
    Stop --> Power["calculate_power()"]
    Throughput --> Energy["Compute J/token"]
    Power --> Energy
    Energy --> Row["Append workload result to CSV"]
    Row --> Cleanup["Remove temporary files"]
```

Sources: [utils/test_power.sh:75-123](), [utils/test_power.sh:125-151]()

### Output fields and interpretation

The output CSV columns are `Workload`, `Threads`, `Throughput(t/s)`, `Power(W)`, and `Energy(J/t)`. Each benchmark result records the workload label, thread count, extracted throughput, utilization-based estimated power, and the ratio of estimated power to throughput. [utils/test_power.sh:113-127]()

The script runs all comma-separated prompt-processing thread values first, followed by all comma-separated token-generation thread values. It trims whitespace around each thread value, appends each result to the CSV, removes temporary log/output/PID files, and prints the resulting CSV. [utils/test_power.sh:125-151]()

Sources: [utils/test_power.sh:113-151]()

## Comparing Results

For throughput comparisons with `e2e_benchmark.py`, hold the model and workload parameters constant while changing the thread count; the wrapper fixes batch size, GPU offload, and repetition count in its generated command. [utils/e2e_benchmark.py:36-46]()

For quality comparisons, use the same dataset files and context-size/thread settings across models. `PerplexityTester` runs each selected dataset as a separate `llama-perplexity` invocation and returns a per-dataset result, so results should be compared on matching datasets. [utils/test_perplexity.py:63-89](), [utils/test_perplexity.py:116-178]()

For energy-oriented comparisons, interpret `test_power.sh`’s `Power(W)` and `Energy(J/t)` as estimates based on sampled CPU utilization and `llama-bench` throughput. They are not independent hardware power measurements, and the script samples every 0.5 seconds while the benchmark is active. [utils/test_power.sh:33-57](), [utils/test_power.sh:92-123]()

Sources: [utils/e2e_benchmark.py:36-46](), [utils/test_perplexity.py:63-89](), [utils/test_perplexity.py:116-178](), [utils/test_power.sh:33-57](), [utils/test_power.sh:92-123]()

---

# Page: GPU Inference (Experimental)

# GPU Inference (Experimental)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gpu/README.md](gpu/README.md)
- [gpu/bitnet_kernels/bitnet_kernels.cu](gpu/bitnet_kernels/bitnet_kernels.cu)
- [gpu/convert_checkpoint.py](gpu/convert_checkpoint.py)
- [gpu/generate.py](gpu/generate.py)
- [gpu/model.py](gpu/model.py)

</details>



This page documents the experimental CUDA inference path under `gpu/`: environment setup, checkpoint conversion, generation components, W2A8 kernel dispatch, and the performance figures published for the implementation. It is distinct from the GGUF-based CPU inference workflow described elsewhere in the wiki. [gpu/README.md:1-44]()

Sources: [gpu/README.md:1-44]()

## System Architecture

The GPU workflow uses PyTorch checkpoints and a custom CUDA library rather than the CPU path’s GGUF runtime. The README’s end-to-end workflow downloads a model, converts its safetensors into a merged checkpoint, produces separate INT2 and FP16 checkpoints, and runs `generate.py`. [gpu/README.md:32-44]()

### GPU and CPU Inference Paths

**Diagram: From inference workflows to implementation entities**

```mermaid
flowchart LR
    subgraph "CPU inference context"
        CPU_GGUF["GGUF model"]
        CPU_ENGINE["llama.cpp inference"]
    end

    subgraph "GPU inference path"
        HF["microsoft/bitnet-b1.58-2B-4T-bf16"]
        SF["model.safetensors"]
        CSF["convert_safetensors.py"]
        MERGED["model_state.pt"]
        CC["gpu/convert_checkpoint.py"]
        INT2["model_state_int2.pt"]
        FP16["model_state_fp16.pt"]
        GEN["gpu/generate.py"]
        FASTGEN["FastGen"]
        MODEL["gpu/model.py: Transformer"]
        LIB["bitnet_kernels/libbitnet.so"]
        CUDA["bitlinear_int8xint2"]
    end

    HF --> SF --> CSF --> MERGED --> CC
    CC --> INT2
    CC --> FP16
    INT2 --> GEN
    FP16 --> GEN
    GEN --> FASTGEN --> MODEL --> LIB --> CUDA
```

Sources: [gpu/README.md:32-44](), [gpu/convert_checkpoint.py:14-100](), [gpu/generate.py:15-19](), [gpu/generate.py:37-77](), [gpu/model.py:18-37]()

The GPU implementation is described as W2A8 inference: 2-bit weights multiplied by 8-bit activations. The custom kernel is a GEMV implementation, and the README identifies `dp4a` as an optimization used for low-precision dot products. [gpu/README.md:1-9](), [gpu/README.md:65-71]()

| Aspect | GPU inference |
|---|---|
| Checkpoint artifacts | `model_state_int2.pt` and `model_state_fp16.pt` [gpu/convert_checkpoint.py:85-90]() |
| Runtime | PyTorch models loaded by `FastGen.build()` [gpu/generate.py:42-77]() |
| Decode linear layer | `BitLinearKernel` quantizes inputs and calls `bitnet_int8xint2_linear` [gpu/model.py:54-75]() |
| CUDA entry point | `bitlinear_int8xint2` dispatches supported matrix shapes to CUDA kernels [gpu/bitnet_kernels/bitnet_kernels.cu:3-36]() |

Sources: [gpu/README.md:1-9](), [gpu/convert_checkpoint.py:85-90](), [gpu/generate.py:42-77](), [gpu/model.py:54-75](), [gpu/bitnet_kernels/bitnet_kernels.cu:3-36]()

### Code-Entity Map

**Diagram: Generation terms mapped to symbols**

```mermaid
flowchart TD
    INPUT["Checkpoint directory: ckpt_dir"]
    BUILD["FastGen.build"]
    ARGS["GenArgs"]
    PREARGS["ModelArgs(use_kernel=False)"]
    DECARGS["ModelArgs(use_kernel=True)"]
    PRE["prefill_model: fast.Transformer"]
    DEC["decode_model: fast.Transformer"]
    FP["model_state_fp16.pt"]
    I2["model_state_int2.pt"]
    TOKENIZER["Tokenizer"]
    CACHE["fast.make_cache"]
    BIAS["AttnBias.from_seqlens"]
    CALL["forward_with_attn_bias"]
    LINEAR["BitLinearKernel.forward"]
    BRIDGE["bitnet_int8xint2_linear"]
    KERNEL["bitlinear_int8xint2"]

    INPUT --> BUILD
    BUILD --> ARGS
    BUILD --> PREARGS --> PRE
    BUILD --> DECARGS --> DEC
    FP --> PRE
    I2 --> DEC
    BUILD --> TOKENIZER
    PRE --> CACHE
    DEC --> CACHE
    CACHE --> BIAS --> CALL
    CALL --> LINEAR --> BRIDGE --> KERNEL
```

Sources: [gpu/generate.py:42-77](), [gpu/generate.py:102-131](), [gpu/model.py:18-37](), [gpu/model.py:54-75](), [gpu/bitnet_kernels/bitnet_kernels.cu:3-36]()

`FastGen.build()` creates separate `ModelArgs` and `Transformer` instances for prefill and decode, loads the corresponding checkpoint into each, and constructs a `FastGen` instance. The prefill model is configured with `use_kernel=False`; the decode model uses `use_kernel=True`. [gpu/generate.py:42-77]()

Sources: [gpu/generate.py:42-77]()

## Model Conversion Pipeline

The documented workflow converts the downloaded model’s safetensors into a merged PyTorch checkpoint, then runs `convert_checkpoint.py` to produce the INT2 and FP16 checkpoint files used by `FastGen.build()`. The supplied files do not include the implementation of `convert_safetensors.py`; its role here is limited to the command documented in the README. [gpu/README.md:34-44](), [gpu/generate.py:66-71]()

### Conversion Workflow

**Diagram: Checkpoint conversion and loading**

```mermaid
flowchart LR
    DOWNLOAD["Hugging Face model download"]
    SAFE["model.safetensors"]
    CONVERT_SF["convert_safetensors.py"]
    MERGED["model_state.pt"]
    CONVERT["convert_ts_checkpoint"]
    INT2["model_state_int2.pt"]
    FP16["model_state_fp16.pt"]
    LOAD["FastGen.build"]
    PRE["prefill_model"]
    DEC["decode_model"]

    DOWNLOAD --> SAFE --> CONVERT_SF --> MERGED --> CONVERT
    CONVERT --> INT2 --> LOAD --> DEC
    CONVERT --> FP16 --> LOAD --> PRE
```

Sources: [gpu/README.md:34-44](), [gpu/convert_checkpoint.py:14-18](), [gpu/convert_checkpoint.py:85-100](), [gpu/generate.py:63-71]()

`convert_ts_checkpoint()` loads the input checkpoint on CPU with memory mapping and `weights_only=True`. It iterates over entries, processes selected projection weights, and saves both output dictionaries next to the input file. [gpu/convert_checkpoint.py:14-18](), [gpu/convert_checkpoint.py:37-41](), [gpu/convert_checkpoint.py:85-90]()

Sources: [gpu/convert_checkpoint.py:14-18](), [gpu/convert_checkpoint.py:37-41](), [gpu/convert_checkpoint.py:85-90]()

### Quantization and Weight Processing

For the INT2 checkpoint, `quant_weight_int8()` scales each weight tensor using the reciprocal of its clamped mean absolute value, rounds and clamps the scaled values to `[-1, 1]`, converts them to `int8`, and returns a BF16 scale. The FP16-path helper `quant_weight_fp16()` applies the same scale-and-round pattern but returns the rescaled values without converting them to INT8. [gpu/convert_checkpoint.py:23-32]()

Sources: [gpu/convert_checkpoint.py:23-32]()

The conversion treats projection tensors according to their names:

| Weight key pattern | Conversion behavior |
|---|---|
| `wqkv` | Splits the tensor into query, key, and value portions; quantizes them separately for INT2, concatenates their weights and scales, and builds the corresponding FP16-path tensor. [gpu/convert_checkpoint.py:41-58]() |
| `w13` | Splits into `w1` and `w3`; quantizes and concatenates the two parts for both output dictionaries. [gpu/convert_checkpoint.py:59-72]() |
| `w2` or `wo` | Quantizes the tensor for INT2, adds padding entries to its scale, and builds the FP16-path tensor. [gpu/convert_checkpoint.py:73-80]() |
| Other keys | Copies the tensor into both output dictionaries. [gpu/convert_checkpoint.py:81-83]() |

Sources: [gpu/convert_checkpoint.py:41-83]()

The conversion delegates INT8-to-INT2 packing to `convert_weight_int8_to_int2()` through the local `convert_int8_to_int2()` wrapper. The README describes 16 two-bit values packed into a 32-bit integer and gives an interleaving pattern; it also says the weight matrix is divided into 16×32 blocks. The packing implementation itself is not included in the supplied file contents, so those layout details are attributed to the README rather than inferred from the converter. [gpu/convert_checkpoint.py:12-12](), [gpu/convert_checkpoint.py:34-35](), [gpu/README.md:48-63]()

Sources: [gpu/convert_checkpoint.py:12-12](), [gpu/convert_checkpoint.py:34-35](), [gpu/README.md:48-63]()

## Inference Execution

`FastGen.build()` sets the default device and dtype, constructs the prefill and decode `Transformer` models, loads `model_state_fp16.pt` and `model_state_int2.pt` respectively, synchronizes CUDA, and returns a configured generator. The tokenizer is instantiated from `./tokenizer.model`. [gpu/generate.py:42-77]()

Sources: [gpu/generate.py:42-77]()

### Prefill and Decode Models

The two model configurations select different linear-layer implementations. In `Attention` and `FeedForward`, `use_kernel` determines whether the layer class is `BitLinearKernel` or `BitLinear`. `BitLinearKernel.forward()` quantizes its input and calls `bitnet_int8xint2_linear`; the latter passes tensor pointers, scales, dimensions, and the current CUDA stream to the loaded shared library. [gpu/model.py:21-37](), [gpu/model.py:54-85](), [gpu/model.py:87-117](), [gpu/model.py:168-197]()

Sources: [gpu/model.py:21-37](), [gpu/model.py:54-85](), [gpu/model.py:87-117](), [gpu/model.py:168-197]()

| Component | Role shown by the implementation |
|---|---|
| `BitLinear` | Quantizes the input and uses `F.linear` with its stored weight. [gpu/model.py:77-85]() |
| `BitLinearKernel` | Stores packed INT2 weights and BF16 scales; quantizes input to INT8 before invoking the custom linear bridge. [gpu/model.py:54-75]() |
| `Attention` | Selects its linear implementation from `use_kernel`, forms Q/K/V projections, updates/uses the cache through `rope_padded`, applies memory-efficient attention, then projects the result. [gpu/model.py:87-162]() |
| `FeedForward` | Selects its linear implementation from `use_kernel`, applies the `w13` projection, squared-ReLU gating and normalization, then applies `w2`. [gpu/model.py:168-197]() |

Sources: [gpu/model.py:54-85](), [gpu/model.py:87-162](), [gpu/model.py:168-197]()

### CUDA Graph Setup for Prefill

`FastGen.compile_prefill()` creates a cache if one does not already exist, constructs an `AttnBias` from the configured batch and prompt lengths, places its sequence metadata on CUDA, and creates CUDA token inputs. It performs a warmup forward pass on a separate stream, records a CUDA graph for `prefill_model.forward_with_attn_bias()`, and returns a replay function that copies tokens, optionally updates key sequence lengths, replays the graph, and synchronizes CUDA. [gpu/generate.py:102-157]()

Sources: [gpu/generate.py:102-157]()

### Decode Setup

The supplied `generate.py` excerpt shows the start of `compile_generate()`: it creates a cache if necessary, sets query lengths to one token and key/value lengths to the prompt length, constructs and transfers the attention-bias metadata, and creates a one-token CUDA input. It then begins warmup execution of `decode_model.forward_with_attn_bias()`. The remainder of this method and the generation loop are not present in the supplied excerpt, so this page does not describe their subsequent behavior. [gpu/generate.py:159-186]()

Sources: [gpu/generate.py:159-186]()

### CUDA Kernel Dispatch

`bitnet_int8xint2_linear()` derives `M`, `N`, and `K` from the input and packed weight shapes, allocates a BF16 output tensor, and calls the shared-library function `bitlinear_int8xint2` with the current CUDA stream. [gpu/model.py:21-37]()

Sources: [gpu/model.py:21-37]()

The C++ entry point dispatches the supported `M == 1` matrix shapes to specialized `ladder_int8xint2_kernel` instantiations. If a shape does not match a listed case, it prints a message identifying the required GEMM dimensions. [gpu/bitnet_kernels/bitnet_kernels.cu:3-36]()

Sources: [gpu/bitnet_kernels/bitnet_kernels.cu:3-36]()

## W2A8 CUDA Kernel Optimizations

The README identifies three optimization topics: block-based weight layout, interleaved two-bit weight packing, and `dp4a` dot products. It describes the kernel as a low-latency W2A8 GEMV implementation with optimizations for memory access, decoding, and compute throughput. [gpu/README.md:1-9](), [gpu/README.md:46-71]()

Sources: [gpu/README.md:1-9](), [gpu/README.md:46-71]()

### Weight Layout and Packed-Value Decoding

The README says weights are divided into 16×32 blocks and permuted to improve memory access. It describes 16 two-bit values packed into a 32-bit integer with the stated interleaving pattern, intended to enable extraction of four values at a time into INT8. The supplied files do not expose the packing kernel implementation, so the description here is limited to the README’s stated format and intent. [gpu/README.md:48-63]()

Sources: [gpu/README.md:48-63]()

### `dp4a`

The README describes `dp4a` as computing a dot product of two four-element INT8 vectors and accumulating into an INT32 result, and identifies it as an accelerator for quantized GEMV. [gpu/README.md:65-71]()

Sources: [gpu/README.md:65-71]()

## Performance Characteristics

The README reports kernel and end-to-end measurements on an NVIDIA A100 40GB GPU. These are published benchmark results, not independently reproduced measurements. [gpu/README.md:74-107]()

Sources: [gpu/README.md:74-107]()

### Kernel-Level Benchmarks

| Matrix shape (N×K) | W2A8 latency (µs) | BF16 latency (µs) | Reported speedup |
|---:|---:|---:|---:|
| 2560 × 2560 | 13.32 | 18.32 | 1.38× |
| 3840 × 2560 | 14.90 | 18.87 | 1.27× |
| 13824 × 2560 | 18.75 | 59.51 | 3.17× |
| 2560 × 6912 | 14.49 | 37.78 | 2.61× |
| 3200 × 3200 | 14.61 | 19.08 | 1.31× |
| 4800 × 3200 | 13.09 | 21.84 | 1.67× |
| 3200 × 10240 | 19.64 | 60.79 | 3.10× |
| 20480 × 3200 | 30.99 | 112.39 | 3.63× |

The README labels these as kernel benchmarks on an A100 40GB. [gpu/README.md:74-90]()

Sources: [gpu/README.md:74-90]()

### End-to-End Generation Latency

The README compares BitNet-b1.58-2B using the W2A8 kernel against a similarly sized Gemma-2-2B BF16 model using vLLM, with the comparison noted as using equivalent-sized 2B models on an A100 40GB GPU. [gpu/README.md:91-107]()

Sources: [gpu/README.md:91-107]()

| Input length | Output length | BF16 latency (ms) | W2A8 latency (ms) | Reported speedup |
|---:|---:|---:|---:|---:|
| 64 | 16 | 187.64 | 57.40 | 3.27× |
| 64 | 32 | 353.50 | 112.22 | 3.15× |
| 64 | 64 | 683.23 | 221.08 | 3.09× |
| 256 | 16 | 183.14 | 61.24 | 2.99× |
| 256 | 32 | 353.14 | 115.47 | 3.06× |
| 256 | 64 | 684.24 | 224.16 | 3.05× |
| 512 | 16 | 208.99 | 68.06 | 3.07× |
| 512 | 32 | 354.33 | 122.72 | 2.89× |
| 512 | 64 | 709.65 | 231.82 | 3.06× |

Sources: [gpu/README.md:91-107]()

## Setup and Usage

The README documents a Conda environment with Python below 3.13, dependency installation from `requirements.txt`, and CUDA-kernel compilation using `bitnet_kernels/compile.sh`. It also documents running `test.py` after compilation as a kernel performance test. [gpu/README.md:13-30]()

Sources: [gpu/README.md:13-30]()

### Model Preparation

The documented model workflow downloads `microsoft/bitnet-b1.58-2B-4T-bf16`, converts `model.safetensors` to `model_state.pt` with `convert_safetensors.py`, and then invokes `convert_checkpoint.py`. The converter writes `model_state_int2.pt` and `model_state_fp16.pt` in the input checkpoint’s directory. [gpu/README.md:34-44](), [gpu/convert_checkpoint.py:85-90]()

Sources: [gpu/README.md:34-44](), [gpu/convert_checkpoint.py:85-90]()

**Diagram: Setup and checkpoint flow**

```mermaid
flowchart TD
    ENV["Conda environment: Python < 3.13"]
    REQS["gpu/requirements.txt"]
    COMPILE["bitnet_kernels/compile.sh"]
    TEST["gpu/test.py"]
    DOWNLOAD["huggingface-cli download"]
    SAFE["model.safetensors"]
    SFCONV["convert_safetensors.py"]
    MERGED["model_state.pt"]
    CKCONV["convert_checkpoint.py"]
    FP["model_state_fp16.pt"]
    INT2["model_state_int2.pt"]
    RUN["generate.py"]

    ENV --> REQS --> COMPILE --> TEST
    DOWNLOAD --> SAFE --> SFCONV --> MERGED --> CKCONV
    CKCONV --> FP --> RUN
    CKCONV --> INT2 --> RUN
```

Sources: [gpu/README.md:13-44](), [gpu/convert_checkpoint.py:85-100]()

### Running Inference

The README’s end-to-end example invokes `generate.py` with the checkpoint directory and the `--interactive` and `--chat_format` options. The supplied `generate.py` excerpt defines `GenArgs` and `FastGen.build()`, but does not include the CLI entry point or the remainder of generation behavior; therefore, additional command-line options and their semantics are not documented here. [gpu/README.md:32-44](), [gpu/generate.py:26-77]()

Sources: [gpu/README.md:32-44](), [gpu/generate.py:26-77]()

### Generation Configuration

The visible `GenArgs` defaults are:

| Field | Default |
|---|---:|
| `gen_length` | 32 |
| `gen_bsz` | 1 |
| `prompt_length` | 64 |
| `use_sampling` | `False` |
| `temperature` | 0.8 |
| `top_p` | 0.9 |

These fields are defined in the `GenArgs` dataclass. The supplied excerpt does not show how each field is consumed by the later generation code. [gpu/generate.py:26-35]()

Sources: [gpu/generate.py:26-35]()

## Limitations and Considerations

This GPU path is presented in the repository’s `gpu/README.md` as a W2A8 kernel implementation tailored to BitNet-b1.58-2B-4T. Its documented end-to-end workflow uses PyTorch checkpoint files, while the main repository workflow described elsewhere uses GGUF; the supplied GPU files do not show integration with the llama.cpp runtime. [gpu/README.md:1-4](), [gpu/README.md:32-44]()

Sources: [gpu/README.md:1-4](), [gpu/README.md:32-44]()

The CUDA dispatch shown in `bitnet_kernels.cu` contains a finite list of supported `M == 1` matrix shapes and prints a diagnostic for unmatched shapes. This is a constraint of the dispatch shown in the supplied source; it does not establish whether other kernel implementations exist elsewhere in the repository. [gpu/bitnet_kernels/bitnet_kernels.cu:3-36]()

Sources: [gpu/bitnet_kernels/bitnet_kernels.cu:3-36]()

---

# Page: Embedding Model Inference

# Embedding Model Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/embedding_prefill_performance.png](assets/embedding_prefill_performance.png)
- [assets/header_embedding_release.png](assets/header_embedding_release.png)
- [docs/bitnet-embeddings-i2s-guide.md](docs/bitnet-embeddings-i2s-guide.md)
- [docs/fig1_quant_per_task.png](docs/fig1_quant_per_task.png)
- [src/ggml-bitnet-mad.cpp](src/ggml-bitnet-mad.cpp)
- [utils/convert-bitnet-embedding-to-gguf.py](utils/convert-bitnet-embedding-to-gguf.py)
- [utils/quantize_embeddings.py](utils/quantize_embeddings.py)

</details>



## Purpose and scope

This page documents the BitNet embedding models, their conversion path to GGUF, and the I2_S inference context. It covers the model family and pooling behavior, the converter’s visible architecture and tensor-name mappings, and the CPU-side I2_S activation quantization implementation. The supplied code excerpts do not include the converter’s full command-line interface or the runtime embedding-output path, so those details are not specified here. [docs/bitnet-embeddings-i2s-guide.md:1-13]()

Sources: `docs/bitnet-embeddings-i2s-guide.md`, `utils/convert-bitnet-embedding-to-gguf.py`, `src/ggml-bitnet-mad.cpp`

## Model family and intended use

BitNet-Embeddings is a multilingual text-embedding family based on BitNet b1.58. The documented model variants are `bitnet-embedding-0.6b` and `bitnet-embedding-270m`; both use a decoder-only architecture, last-token (EOS) pooling, and L2 normalization to produce dense vectors. Listed use cases include retrieval, clustering, semantic similarity, classification, bitext mining, and reranking. [docs/bitnet-embeddings-i2s-guide.md:3-13]()

| Model | Backbone | Parameters | Embedding dimension | Maximum context |
|---|---|---:|---:|---:|
| `bitnet-embedding-0.6b` | Qwen3 | ~0.6B | 1,024 | 32,768 tokens |
| `bitnet-embedding-270m` | Gemma3 | ~270M | 640 | 32,768 tokens |

The documented architecture summary also lists 28 hidden layers, 16 attention heads and 8 KV heads for the 0.6B model, and 18 layers, 4 attention heads and 1 KV head for the 270M model. Their tokenizers and normalization details differ: Qwen3 uses a vocabulary of 151,936 tokens, while Gemma uses 262,144; the Gemma-backed variant includes post-attention and post-feed-forward norms and scales embeddings by the square root of hidden size. [docs/bitnet-embeddings-i2s-guide.md:47-60]()

Sources: `docs/bitnet-embeddings-i2s-guide.md`

## Inference data flow: text to embedding

The documented model-level flow begins with text tokenization and decoder-only processing, then uses the final token representation as the pooled embedding and applies L2 normalization. The available excerpts establish this pooling contract but do not show the code that performs tokenization or extracts and normalizes the runtime output. [docs/bitnet-embeddings-i2s-guide.md:5-8] [docs/bitnet-embeddings-i2s-guide.md:40-41]()

**Diagram: Embedding inference concepts mapped to documented model terms**

```mermaid
flowchart LR
    Text["Input text"] --> Tokenizer["Qwen3 or Gemma tokenizer"]
    Tokenizer --> Decoder["Decoder-only BitNet embedding model"]
    Decoder --> LastToken["Last-token (EOS) pooling"]
    LastToken --> L2Norm["L2 normalization"]
    L2Norm --> DenseVector["Dense text embedding"]
```

Sources: `docs/bitnet-embeddings-i2s-guide.md`

## Conversion: Hugging Face tensor names to GGUF names

The converter defines `SUPPORTED_ARCHS` for `qwen3` and `gemma3_text`, mapping them to GGUF architecture names `qwen3` and `gemma3`. Its `build_tensor_name_map(n_layers, arch)` function maps Hugging Face tensor names to GGUF names. The shared mappings include token embeddings, output normalization, attention projections, attention norms, MLP projections, and BitNet-specific per-projection input norms. [utils/convert-bitnet-embedding-to-gguf.py:26-41] [utils/convert-bitnet-embedding-to-gguf.py:43-76]()

The architecture-specific mapping is significant: `qwen3` maps `post_attention_layernorm.weight` to `blk.{i}.ffn_norm.weight`; `gemma3_text` maps post-attention, pre-feed-forward, and post-feed-forward layer norms to three separate GGUF tensors. [utils/convert-bitnet-embedding-to-gguf.py:78-85]()

| Hugging Face tensor | GGUF tensor | Mapping scope |
|---|---|---|
| `embed_tokens.weight` | `token_embd.weight` | Shared |
| `norm.weight` | `output_norm.weight` | Shared |
| `layers.{i}.self_attn.q_proj.weight` | `blk.{i}.attn_q.weight` | Shared attention projection |
| `layers.{i}.self_attn.o_proj.weight` | `blk.{i}.attn_output.weight` | Shared attention projection |
| `layers.{i}.mlp.gate_proj.weight` | `blk.{i}.ffn_gate.weight` | Shared MLP projection |
| `layers.{i}.self_attn.q_proj.norm.weight` | `blk.{i}.attn_q_norm_in.weight` | BitNet-specific input norm |
| `layers.{i}.mlp.down_proj.norm.weight` | `blk.{i}.ffn_down_norm_in.weight` | BitNet-specific input norm |
| `layers.{i}.post_attention_layernorm.weight` | `blk.{i}.ffn_norm.weight` | Qwen3 |
| `layers.{i}.pre_feedforward_layernorm.weight` | `blk.{i}.ffn_norm.weight` | Gemma3 |
| `layers.{i}.post_feedforward_layernorm.weight` | `blk.{i}.post_ffw_norm.weight` | Gemma3 |

The converter’s tokenizer handling function, `get_vocab_base_pre(tokenizer, arch)`, encodes a check string, hashes the resulting token sequence with SHA-256, and uses architecture-specific hash cases to select a GGUF pre-tokenizer identifier. The visible cases include Qwen3-Embedding-0.6B and the multilingual E5 Qwen3 tokenizer variant, as well as multilingual-e5-270m and Gemma-related cases. [utils/convert-bitnet-embedding-to-gguf.py:94-104] [utils/convert-bitnet-embedding-to-gguf.py:108-141]()

**Diagram: Converter architecture names mapped to code entities**

```mermaid
flowchart LR
    HFQwen["Hugging Face model_type qwen3"] --> Supported["SUPPORTED_ARCHS"]
    HFGemma["Hugging Face model_type gemma3_text"] --> Supported
    Supported --> GGUFQwen["GGUF architecture qwen3"]
    Supported --> GGUFGemma["GGUF architecture gemma3"]
    Supported --> NameMap["build_tensor_name_map(n_layers, arch)"]
    NameMap --> QwenTensor["blk.i.ffn_norm.weight"]
    NameMap --> GemmaTensors["blk.i.post_attention_norm.weight"]
    NameMap --> GemmaTensors
    NameMap --> GemmaTensors["blk.i.post_ffw_norm.weight"]
    Tokenizer["tokenizer.encode(chktxt)"] --> Hash["sha256(str(chktok))"]
    Hash --> PreTokenizer["tokenizer.ggml.pre identifier"]
    PreTokenizer --> GetPre["get_vocab_base_pre(tokenizer, arch)"]
```

Sources: `utils/convert-bitnet-embedding-to-gguf.py`

## I2_S embedding and activation quantization

The embedding guide describes the per-projection computation pattern as RMSNorm on the input, followed by 8-bit activation quantization and a matrix multiplication using ternary weights. It identifies seven projection types with per-projection `.norm.weight` tensors: attention `q`, `k`, `v`, and `o`, plus MLP `gate`, `up`, and `down`. The guide notes that these pre-projection norms are not part of the standard Qwen3 or Gemma3 architecture, and differ in position and purpose from the norms in standard BitNet. [docs/bitnet-embeddings-i2s-guide.md:91-104] [docs/bitnet-embeddings-i2s-guide.md:116-126]()

The C++ function `quantize_i2_s` converts a float activation buffer to the I2_S representation. In the visible SIMD branches, it finds the maximum absolute input value and uses it as `i2_scale`; values with absolute magnitude below `1e-6` are assigned the middle code, while other values are assigned one of the two signed codes according to sign. The implementation packs codes into two-bit fields and stores the scale after the packed data, with an additional 32-byte alignment allowance in its returned size. [src/ggml-bitnet-mad.cpp:51-96] [src/ggml-bitnet-mad.cpp:103-149] [src/ggml-bitnet-mad.cpp:151-194]()

On the AVX path without `ACT_PARALLEL`, the function requires `nrow` to be divisible by four and packs four rows’ values for each column into one byte. The AVX `ACT_PARALLEL` branch and the ARM NEON branch pack values using groups across the `QK_I2_S` block; the block size is defined as 128 for the shown x86 SIMD feature set and 64 for ARM NEON. [src/ggml-bitnet-mad.cpp:11-15] [src/ggml-bitnet-mad.cpp:52-96] [src/ggml-bitnet-mad.cpp:98-149] [src/ggml-bitnet-mad.cpp:151-194]()

The implementation shown is conditional on compile-time architecture macros. It demonstrates x86 SIMD and ARM NEON branches, but the provided excerpt does not establish that every possible CPU configuration has a supported path. [src/ggml-bitnet-mad.cpp:11-15] [src/ggml-bitnet-mad.cpp:51-52] [src/ggml-bitnet-mad.cpp:151-152]()

**Diagram: Per-projection embedding computation mapped to code concepts**

```mermaid
flowchart LR
    ProjectionInput["Projection input x"] --> RMSNorm["RMSNorm with projection norm.weight"]
    RMSNorm --> ActivationQuant["activation_quant to 8-bit"]
    Weight["Projection weight"] --> TernaryWeight["ternary weight quantization"]
    ActivationQuant --> MatMul["Projection matmul"]
    TernaryWeight --> MatMul
    MatMul --> AttentionOrMLP["q / k / v / o / gate / up / down"]
    ActivationQuant --> QuantizeFunction["quantize_i2_s(src, dst, nrow, n_per_row, quant_weights)"]
    QuantizeFunction --> PackedI2S["packed I2_S activation data and scale"]
```

Sources: `docs/bitnet-embeddings-i2s-guide.md`, `src/ggml-bitnet-mad.cpp`

## Conversion and quantization tools

The converter imports NumPy, PyTorch, and `gguf`, and attempts to add a local `utils/gguf-py` directory to the Python module search path unless `NO_LOCAL_GGUF` is set. The visible converter excerpt defines architecture mappings, tensor-name mappings, and tokenizer pre-tokenizer identification; it does not show enough of the file to document its full argument list, file-reading sequence, or output-writing behavior. [utils/convert-bitnet-embedding-to-gguf.py:5-24] [utils/convert-bitnet-embedding-to-gguf.py:26-41] [utils/convert-bitnet-embedding-to-gguf.py:94-104]()

`EmbeddingQuantizer` in `utils/quantize_embeddings.py` wraps `llama-quantize` and `llama-bench`. It validates that the input model and both binaries exist, creates output and statistics directories, and tracks results and newly created files. Its `quantize` method constructs an output filename using the `ggml-model-i2_s-embed-` prefix and passes the requested token-embedding type with `I2_S` to the quantization binary. [utils/quantize_embeddings.py:17-44] [utils/quantize_embeddings.py:46-75]()

Its `benchmark_model` method invokes `llama-bench` with a prompt size of 128, zero generated tokens, thread counts `1,2,4,8`, and `-ngl 0`; the shown method parses successful output through `parse_benchmark_output`. [utils/quantize_embeddings.py:127-173]()

| Component | Role shown in supplied code |
|---|---|
| `convert-bitnet-embedding-to-gguf.py` | Defines supported architecture names, HF-to-GGUF tensor mappings, and tokenizer pre-tokenizer identification |
| `EmbeddingQuantizer` | Checks tool and input paths, manages output directories, and coordinates quantization and benchmarking |
| `llama-quantize` invocation | Requests a token-embedding type and specifies `I2_S` for the model quantization argument |
| `llama-bench` invocation | Measures prefill-oriented behavior using a 128-token prompt and no generated tokens |

Sources: `utils/convert-bitnet-embedding-to-gguf.py`, `utils/quantize_embeddings.py`

## Prefill performance

The embedding guide reports a throughput comparison for BitNet Embedding 0.6B and an FP16 teacher: 870.90 versus 382.15 tokens per second, respectively. It characterizes this as 2.28× higher CPU throughput for BitNet Embedding 0.6B, with an MMTEB (eng, v2) average score of 67.60 compared with 67.95 for the teacher. These are reported guide results; the supplied excerpt does not include benchmark methodology or hardware details. [docs/bitnet-embeddings-i2s-guide.md:80-87]()

The supplied `embedding_prefill_performance.png` is an asset associated with prefill performance, but its image data is not available as readable chart labels in the provided content. No additional values are inferred from it. [assets/embedding_prefill_performance.png:1-17]()

Sources: `docs/bitnet-embeddings-i2s-guide.md`, `assets/embedding_prefill_performance.png`

## Implementation map

The following map connects the user-facing workflow to the code entities visible in the supplied excerpts. The converter portion is limited to the shown mapping and tokenizer functions; the runtime embedding extraction and output interface are not visible in the supplied source. [utils/convert-bitnet-embedding-to-gguf.py:26-41] [utils/convert-bitnet-embedding-to-gguf.py:94-104] [src/ggml-bitnet-mad.cpp:51-52] [utils/quantize_embeddings.py:17-25]()

**Diagram: User workflow mapped to code entities**

```mermaid
flowchart TD
    User["Prepare BitNet embedding model"] --> Converter["utils/convert-bitnet-embedding-to-gguf.py"]
    Converter --> ArchMap["SUPPORTED_ARCHS"]
    Converter --> TensorMap["build_tensor_name_map(n_layers, arch)"]
    Converter --> TokenizerMap["get_vocab_base_pre(tokenizer, arch)"]
    GGUFModel["I2_S GGUF model"] --> Quantizer["EmbeddingQuantizer"]
    Quantizer --> QuantizeCall["llama-quantize"]
    Quantizer --> BenchCall["llama-bench"]
    Activation["Float activation input"] --> QuantizeI2S["quantize_i2_s"]
    QuantizeI2S --> I2SData["Packed I2_S data and scale"]
    I2SData --> DotProduct["ggml_vec_dot_i2_i8_s_1x1"]
```

Sources: `utils/convert-bitnet-embedding-to-gguf.py`, `utils/quantize_embeddings.py`, `src/ggml-bitnet-mad.cpp`

`ggml_vec_dot_i2_i8_s_1x1` is defined in `src/ggml-bitnet-mad.cpp`; the supplied excerpt shows only its declaration and the beginning of its implementation, so this page does not describe its complete dot-product behavior. [src/ggml-bitnet-mad.cpp:198-217]()

Sources: `src/ggml-bitnet-mad.cpp`

---

# Page: Technical Architecture

# Technical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ggml-bitnet.h](include/ggml-bitnet.h)
- [src/README.md](src/README.md)

</details>



This page provides a high-level overview of the internal architecture of BitNet.cpp, explaining how the system coordinates Python orchestration scripts, customized CPU kernels, and the underlying llama.cpp framework to execute 1-bit (ternary) Large Language Model inference. 

As a parent page, this document summarizes key architectural domains. For exhaustive technical details, code implementations, and deep dives, refer to the corresponding child sections linked below.

Sources: [src/README.md:1-25](), [include/ggml-bitnet.h:1-25]()

---

## 4.1 System Overview

BitNet.cpp bridges high-level Python orchestration with a highly optimized C++ inference engine built on top of `llama.cpp` (`3rdparty/llama.cpp`). The end-to-end execution flow moves from environment setup (`setup_env.py`) and model conversion (`convert-hf-to-gguf-bitnet.py`) to runtime execution via command-line binaries (`llama-cli`) or HTTP servers (`llama-server`) [src/README.md:1-12]().

```mermaid
graph TD
    subgraph "Python Orchestration Space"
        A["setup_env.py"]
        B["run_inference.py"]
        C["convert-hf-to-gguf-bitnet.py"]
    end
    
    subgraph "C++ Inference Engine"
        D["src/ggml-bitnet-mad.cpp"]
        E["include/ggml-bitnet.h"]
        F["include/gemm-config.h"]
    end
    
    subgraph "3rdparty Framework"
        G["3rdparty/llama.cpp/ggml.c"]
        H["build/bin/llama-cli"]
    end
    
    A -->|"generates kernels & config"| F
    C -->|"outputs GGUF models"| H
    B -->|"invokes via subprocess"| H
    H -->|"calls compute graphs"| G
    G -->|"dispatches to"| D
    D -->|"declares types in"| E
```

For details on component interactions, execution phases, and end-to-end pipelines, see [System Overview](#4.1).

Sources: [src/README.md:1-18](), [include/ggml-bitnet.h:27-40]()

---

## 4.2 llama.cpp Integration

BitNet.cpp integrates natively with the `llama.cpp` ecosystem by extending the `ggml` tensor and compute graph framework. Rather than replacing `llama.cpp`, BitNet registers custom quantization types (such as `GGML_TYPE_I2_S`) and hooks custom matrix multiplication routines into `ggml_compute_forward_mul_mat()` [include/ggml-bitnet.h:19-38]().

```mermaid
graph LR
    subgraph "GGML Core"
        A["ggml.c"]
        B["ggml_compute_forward_mul_mat()"]
    end
    
    subgraph "BitNet Extensions"
        C["include/ggml-bitnet.h"]
        D["src/ggml-bitnet-mad.cpp"]
    end
    
    A -->|"dispatches matrix ops"| B
    B -->|"checks tensor type"| C
    C -->|"routes to custom dot product"| D
```

For details on compile definitions, GGML hook mechanisms, and backend integration, see [llama.cpp Integration](#4.2).

Sources: [include/ggml-bitnet.h:19-48](), [src/README.md:10-12]()

---

## 4.3 Quantization Schemes

Ternary weights in BitNet models require specialized bit-packing and unpacking strategies to maximize hardware utilization. BitNet.cpp implements multiple custom quantization layouts:
- **I2_S**: 2-bit signed packing for ternary weights $\{-1, 0, 1\}$ mapped to `{0, 1, 2}` with single-precision floating-point scales [include/ggml-bitnet.h:19-25]().
- **TL1 / TL2**: Lookup-table (LUT) optimized quantization formats designed specifically to map directly onto ARM NEON and x86 AVX2 vector instructions [include/ggml-bitnet.h:41-48]().

For details on bit-packing algorithms, memory layouts, and scale factor structures, see [Quantization Schemes](#4.3).

Sources: [include/ggml-bitnet.h:19-48](), [src/README.md:10-18]()

---

## 4.4 Kernel Architecture and Code Generation

To achieve maximum throughput across different CPU microarchitectures, BitNet.cpp utilizes automated code generation scripts (`codegen_tl1.py` and `codegen_tl2.py`) during environment setup [include/ggml-bitnet.h:41-48](). These scripts compute optimal block sizes ($BM$, $BK$, $bm$) and generate architecture-specific header files (`bitnet-lut-kernels.h`) containing precomputed lookup tables and SIMD intrinsics.

```mermaid
graph TD
    subgraph "Codegen Scripts"
        A["codegen_tl1.py"]
        B["codegen_tl2.py"]
    end
    
    subgraph "Generated Artifacts"
        C["include/bitnet-lut-kernels.h"]
    end
    
    subgraph "Compilation Unit"
        D["src/ggml-bitnet-mad.cpp"]
    end
    
    A -->|"generates ARM NEON LUTs"| C
    B -->|"generates x86 AVX2 LUTs"| C
    C -->|"included by"| D
```

For details on the code generation pipeline, partitioning strategies, and generated headers, see [Kernel Architecture and Code Generation](#4.4).

Sources: [include/ggml-bitnet.h:41-48](), [src/README.md:1-5](), [src/README.md:13-18]()

---

## 4.5 CPU Optimizations

CPU performance is optimized through parallel kernel implementations, configurable tiling blocks, and embedding quantization [src/README.md:1-18](). The W2A8 kernel supports both **Weight Parallel** (processing multiple weight rows) and **Activation Parallel** (amortizing weight unpacking costs across multiple activation elements) execution modes [src/README.md:50-58](). Furthermore, token embeddings can be quantized to `Q6_K` format to significantly reduce memory bandwidth bottlenecks [src/README.md:16-18]().

```mermaid
graph TB
    subgraph "Configuration Layer"
        A["include/gemm-config.h"]
        A -->|"ROW_BLOCK_SIZE"| B["Tiling Control"]
        A -->|"COL_BLOCK_SIZE"| B
        A -->|"PARALLEL_SIZE"| B
    end
    
    subgraph "Execution Strategy"
        C["src/ggml-bitnet-mad.cpp"]
        C -->|"Weight Parallel"| D["Reduce Launch Overhead"]
        C -->|"Activation Parallel"| E["Amortize Unpack Cost"]
    end
    
    B -->|"tunes"| C
```

For details on parallelization strategies, cache tiling configurations, and embedding quantization benchmarks, see [CPU Optimizations](#4.5).

Sources: [src/README.md:1-58](), [include/gemm-config.h:1-32]()

---

## 4.6 Model Conversion Pipeline

Before running inference, source models from HuggingFace (`.safetensors` or PyTorch checkpoints) must be transformed into the GGUF format expected by `llama.cpp` [src/README.md:37-46](). The conversion pipeline parses tensor graphs, handles tokenizers (SentencePiece/GPT-2), and applies 1-bit or alternative quantization formats (such as `Q6_K` for embeddings) [src/README.md:37-46]().

For details on preprocessing scripts, architecture handlers, and conversion commands, see [Model Conversion Pipeline](#4.6).

Sources: [src/README.md:33-46]()

---

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ggml-bitnet.h](include/ggml-bitnet.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/README.md](src/README.md)

</details>



## Purpose and Scope

This page describes the architecture visible in the supplied BitNet.cpp files: Python-facing model and inference workflows, the C++/GGML extension interface, and the relationship to llama.cpp. The available source supports a high-level overview; it does not include the Python scripts, top-level CMake configuration, or implementation files needed to verify specific script arguments, executable targets, or kernel call paths. [src/README.md:1-3](), [include/ggml-bitnet.h:1-48](), [src/CMakeLists.txt:1-10]()

Sources: `src/README.md`, `include/ggml-bitnet.h`, `src/CMakeLists.txt`

## Three-Layer Architecture

The system can be viewed as three cooperating layers: Python workflows for setup and user-facing tasks, llama.cpp’s inference and command-line infrastructure, and BitNet’s GGML-facing extension and CPU kernels. The supplied files document the extension interface and CPU optimizations, and mention integration with llama.cpp; they do not establish the exact Python script-to-binary call graph. [src/README.md:3-17](), [src/README.md:79-85](), [include/ggml-bitnet.h:27-48]()

**Diagram: From user workflows to BitNet’s GGML interface**

```mermaid
flowchart TB
    subgraph "Python_workflows"
        setup["setup_env.py"]
        inference["run_inference.py"]
        server["run_inference_server.py"]
        benchmark["e2e_benchmark.py"]
    end

    subgraph "llama.cpp_inference_stack"
        runtime["llama.cpp_inference_pipeline"]
        ggml["GGML_compute_graph"]
    end

    subgraph "BitNet_GGML_extension"
        api["include/ggml-bitnet.h"]
        matmul["ggml_bitnet_mul_mat"]
        transform["ggml_bitnet_transform_tensor"]
        kernels["I2_S_GEMM_and_GEMV"]
    end

    setup --> runtime
    inference --> runtime
    server --> runtime
    benchmark --> runtime
    runtime --> ggml
    ggml --> api
    api --> matmul
    api --> transform
    matmul --> kernels
```

Sources: `src/README.md:3-17`, `src/README.md:79-85`, `include/ggml-bitnet.h:27-48`

### Layer 1: Python Orchestration

The supplied documentation identifies `setup_env.py` as a way to enable embedding quantization with `--quant-embd`; it says this converts embeddings to Q6_K format. It also names `run_inference.py`, `run_inference_server.py`, and `e2e_benchmark.py` in the project documentation context, but the provided files do not contain their implementations or establish their exact subprocess behavior. [src/README.md:33-46]()

| Script | Supported statement from supplied files |
|---|---|
| `setup_env.py` | The documented `--quant-embd` option converts embeddings to Q6_K. [src/README.md:33-41]() |
| `run_inference.py` | Named in the requested architecture context, but its implementation is not included in the supplied files. |
| `run_inference_server.py` | Named in the requested architecture context, but its implementation is not included in the supplied files. |
| `e2e_benchmark.py` | Named in the requested architecture context, but its implementation is not included in the supplied files. |

Sources: `src/README.md:33-46`

### Layer 2: C++ Binaries (llama.cpp)

BitNet documents I2_S GEMM and GEMV integration into GGML and describes these operations as compatible with the llama.cpp architecture. The supplied `src/CMakeLists.txt` adds a GGML include directory and requires Clang or GCC, but does not show executable targets, linking rules, or which llama.cpp binaries are built. [src/README.md:79-85](), [src/CMakeLists.txt:5-10]()

Sources: `src/README.md:79-85`, `src/CMakeLists.txt:5-10`

### Layer 3: GGML Compute Layer

`include/ggml-bitnet.h` exposes a C-compatible interface for BitNet operations, including initialization and cleanup, matrix multiplication eligibility and workspace queries, tensor transformation, multiplication, type-bit lookup, and thread configuration. The header also declares architecture-conditional lookup-table functions for ARM TL1 and x86 TL2 builds. [include/ggml-bitnet.h:13-48]()

`src/CMakeLists.txt` lists `ggml-bitnet-lut.cpp` as a BitNet source and includes the llama.cpp GGML headers. Its earlier assignment to `GGML_SOURCES_BITNET` names `ggml-bitnet-mad.cpp`, but the following assignment sets that variable to `ggml-bitnet-lut.cpp`; the provided file alone does not show whether the first source is added elsewhere. [src/CMakeLists.txt:1-5]()

**Diagram: GGML API symbols and architecture-specific declarations**

```mermaid
flowchart LR
    ggml["ggml.h_and_ggml-backend.h"]
    header["include/ggml-bitnet.h"]
    init["ggml_bitnet_init"]
    canmul["ggml_bitnet_can_mul_mat"]
    transform["ggml_bitnet_transform_tensor"]
    mulmat["ggml_bitnet_mul_mat"]
    arm["GGML_BITNET_ARM_TL1"]
    x86["GGML_BITNET_X86_TL2"]
    lut["ggml_qgemm_lut_and_ggml_preprocessor"]

    ggml --> header
    header --> init
    header --> canmul
    header --> transform
    header --> mulmat
    header --> arm
    header --> x86
    arm --> lut
    x86 --> lut
```

Sources: `include/ggml-bitnet.h:3-4`, `include/ggml-bitnet.h:27-48`

**Key integration points documented in the supplied files:**

1. **GGML-facing interface:** `ggml_bitnet_can_mul_mat`, `ggml_bitnet_mul_mat_get_wsize`, `ggml_bitnet_transform_tensor`, and `ggml_bitnet_mul_mat` are declared for interaction with GGML tensors and compute parameters. [include/ggml-bitnet.h:33-38]()
2. **Architecture-specific functions:** ARM TL1 and x86 TL2 compile-time macros guard declarations of `ggml_qgemm_lut` and `ggml_preprocessor`. [include/ggml-bitnet.h:41-48]()
3. **Documented operation types:** The README describes native I2_S GEMM and GEMV support as integrated into GGML and compatible with llama.cpp’s architecture. [src/README.md:10-11]()

Sources: `include/ggml-bitnet.h:27-48`, `src/README.md:10-11`

## Model-to-Inference Data Flow

The supplied files describe embedding quantization and GGML compute integration, but do not include the model download, conversion, inference-script, or model-loading implementations. The diagram therefore shows only the documented workflow boundary and the GGML-facing operations, rather than asserting unverified intermediate steps. [src/README.md:33-46](), [src/README.md:79-85](), [include/ggml-bitnet.h:33-38]()

**Diagram: Documented model preparation and compute boundary**

```mermaid
flowchart TD
    source["Model_or_GGUF_input"]
    setup["setup_env.py_--quant-embd"]
    q6k["Q6_K_embedding_quantization"]
    model["Prepared_model_input"]
    llama["llama.cpp_inference_pipeline"]
    ggml["GGML_compute_graph"]
    eligibility["ggml_bitnet_can_mul_mat"]
    transform["ggml_bitnet_transform_tensor"]
    compute["ggml_bitnet_mul_mat"]
    output["Inference_result"]

    source --> setup
    setup --> q6k
    q6k --> model
    model --> llama
    llama --> ggml
    ggml --> eligibility
    ggml --> transform
    eligibility --> compute
    transform --> compute
    compute --> output
```

Sources: `src/README.md:33-46`, `src/README.md:79-85`, `include/ggml-bitnet.h:33-38`

### Stage 1: Model Acquisition

The supplied files do not describe model repositories, download commands, or local model directory contents. No acquisition procedure can be established from these sources.

Sources: `src/README.md:1-206`

### Stage 2: Conversion and Quantization

The README documents an embedding-quantization path using `setup_env.py --quant-embd`, which it says automatically converts embeddings to Q6_K. It also gives a manual example using `llama-quantize` with `--token-embedding-type Q6_K`. The supplied files do not provide general model conversion implementations or establish the full conversion flow for I2_S, TL1, or TL2. [src/README.md:33-46]()

The README recommends Q6_K for embeddings based on its stated consideration of memory footprint, perplexity preservation, and inference speed. [src/README.md:113-148]()

Sources: `src/README.md:33-46`, `src/README.md:113-148`

### Stage 3: Build and Configuration

The supplied `src/CMakeLists.txt` includes the llama.cpp GGML headers, checks that both C and C++ compilers are Clang or GCC, and emits a fatal configuration error otherwise. The file lists `ggml-bitnet-mad.cpp` and then assigns `ggml-bitnet-lut.cpp` to `GGML_SOURCES_BITNET`; the provided lines do not show subsequent target wiring or compile-definition setup. [src/CMakeLists.txt:1-10]()

The public header defines conditional declarations for ARM TL1 and x86 TL2 using `GGML_BITNET_ARM_TL1` and `GGML_BITNET_X86_TL2`. [include/ggml-bitnet.h:41-48]()

Sources: `src/CMakeLists.txt:1-10`, `include/ggml-bitnet.h:41-48`

### Stage 4: Runtime Execution

The README states that I2_S GEMM and GEMV operations are integrated into GGML and describes GEMV as useful for token generation and GEMM for prompt processing. The header declares `ggml_bitnet_can_mul_mat`, `ggml_bitnet_mul_mat_get_wsize`, `ggml_bitnet_mul_mat_task_init`, `ggml_bitnet_mul_mat_task_compute`, `ggml_bitnet_transform_tensor`, and `ggml_bitnet_mul_mat`. Their implementation and exact call sequence are not present in the supplied files. [src/README.md:79-85](), [include/ggml-bitnet.h:33-38]()

Sources: `src/README.md:79-85`, `include/ggml-bitnet.h:33-38`

## Configuration and Parameterization

The supplied files document compile-time architecture guards in the header and GEMM/GEMV tuning controls in `src/README.md`. They do not provide the Python argument parsers or runtime inference configuration.

**Diagram: Configuration inputs and documented effects**

```mermaid
flowchart TB
    config["include/gemm-config.h"]
    row["ROW_BLOCK_SIZE"]
    col["COL_BLOCK_SIZE"]
    parallel["PARALLEL_SIZE"]
    compiler["Clang_or_GCC"]
    arm["GGML_BITNET_ARM_TL1"]
    x86["GGML_BITNET_X86_TL2"]
    setup["setup_env.py_--quant-embd"]
    q6k["Q6_K_embedding_quantization"]
    kernels["GGML_GEMM_and_GEMV_behavior"]

    config --> row
    config --> col
    config --> parallel
    row --> kernels
    col --> kernels
    parallel --> kernels
    compiler --> kernels
    arm --> kernels
    x86 --> kernels
    setup --> q6k
```

Sources: `src/README.md:21-31`, `src/README.md:33-41`, `include/ggml-bitnet.h:41-48`, `src/CMakeLists.txt:7-10`

### Compile-Time: `gemm-config.h`

The README identifies `include/gemm-config.h` as controlling kernel behavior and documents `ROW_BLOCK_SIZE`, `COL_BLOCK_SIZE`, and `PARALLEL_SIZE` as tuning parameters. It recommends adjusting them based on CPU cache size and architecture. [src/README.md:21-31]()

The header separately gates ARM TL1 and x86 TL2 declarations on `GGML_BITNET_ARM_TL1` and `GGML_BITNET_X86_TL2`. [include/ggml-bitnet.h:41-48]()

Sources: `src/README.md:21-31`, `include/ggml-bitnet.h:41-48`

### Runtime: Python Script Arguments

The supplied sources document the `setup_env.py --quant-embd` option. They do not include the argument definitions for `run_inference.py` or `run_inference_server.py`, so their runtime parameters cannot be specified here. [src/README.md:33-41]()

Sources: `src/README.md:33-41`

## Integration with llama.cpp Ecosystem

The README describes I2_S GEMM and GEMV as integrated into GGML and compatible with the llama.cpp architecture. The source CMake file includes `3rdparty/llama.cpp/ggml/include`, providing a direct build-time reference to llama.cpp’s GGML headers. [src/README.md:79-85](), [src/CMakeLists.txt:5-5]()

### 1. Build Integration

`src/CMakeLists.txt` sets the GGML header include directory to `3rdparty/llama.cpp/ggml/include` and requires Clang or GCC for both C and C++ compilation. The supplied file does not show the top-level submodule setup, target definitions, or linking configuration. [src/CMakeLists.txt:5-10]()

### 2. GGML Interface

`include/ggml-bitnet.h` includes `ggml.h` and `ggml-backend.h`, and declares BitNet operations using GGML tensor and compute-parameter types. [include/ggml-bitnet.h:3-4](), [include/ggml-bitnet.h:17-18](), [include/ggml-bitnet.h:33-38]()

The header comments state that this code currently supports BitNet quantization or GPTQ-like quantization with scales only, and warns that using i-quantization GGUF models produces incorrect results. [include/ggml-bitnet.h:29-32]()

### 3. Compute Operations

The README identifies I2_S GEMV and GEMM as the operations integrated into the GGML compute graph for generation and prompt processing, respectively. The header’s public API includes `ggml_bitnet_mul_mat` and task initialization and compute functions; the supplied files do not show the dispatch implementation. [src/README.md:79-85](), [include/ggml-bitnet.h:33-38]()

Sources: `src/README.md:79-85`, `src/CMakeLists.txt:5-10`, `include/ggml-bitnet.h:3-4`, `include/ggml-bitnet.h:17-18`, `include/ggml-bitnet.h:27-48`

## Summary: Separation of Concerns

The available source supports the following architectural separation:

1. **Workflow and preparation:** `setup_env.py` is documented for embedding quantization with Q6_K. [src/README.md:33-41]()
2. **Inference integration:** The README describes I2_S GEMM and GEMV as integrated with GGML and compatible with llama.cpp. [src/README.md:79-85]()
3. **GGML-facing BitNet API:** `include/ggml-bitnet.h` declares tensor transformation, matrix multiplication, task helpers, and architecture-specific lookup functions. [include/ggml-bitnet.h:27-48]()
4. **Build boundary:** `src/CMakeLists.txt` includes llama.cpp GGML headers and enforces Clang or GCC. [src/CMakeLists.txt:5-10]()

The supplied files do not establish the full Python subprocess flow, exact llama.cpp executable targets, or internal kernel dispatch implementation. Those details require source files beyond this page’s inputs.

Sources: `src/README.md:33-41`, `src/README.md:79-85`, `include/ggml-bitnet.h:27-48`, `src/CMakeLists.txt:5-10`

---

# Page: llama.cpp Integration

# llama.cpp Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [include/ggml-bitnet.h](include/ggml-bitnet.h)

</details>



## Purpose and Scope

This document explains how BitNet.cpp integrates with the llama.cpp ecosystem to provide 1-bit LLM inference capabilities. BitNet.cpp extends llama.cpp through a carefully designed integration that adds custom quantization types, compiled definitions, and optimized GGML hooks while preserving compatibility with llama.cpp's inference infrastructure.

For information about specific quantization formats (I2_S, TL1, TL2), see [Quantization Schemes](#4.3). For details on kernel code generation, see [Kernel Architecture and Code Generation](#4.4). For build configuration details, see [Build System Details](#6.1).

Sources: [include/ggml-bitnet.h:1-52](), [.gitmodules:1-4]()

## Integration Architecture Overview

BitNet.cpp integrates with llama.cpp at multiple levels: build system, computation graph, and runtime orchestration. The integration is non-invasive, using compile-time definitions and C-language function hooks defined in `include/ggml-bitnet.h` rather than modifying llama.cpp's core code directly.

**Diagram: llama.cpp Integration Layers**

```mermaid
graph TB
    subgraph "BitNetRepository"
        PY["run_inference.py"]
        KERNELS["ggml-bitnet-mad.cpp"]
        CONFIG["gemm-config.h"]
        HEADERS["ggml-bitnet.h"]
    end
    
    subgraph "llama.cppSubmodule"
        GGML["ggml.c"]
        LLAMA_LIB["libllama.so"]
    end
    
    subgraph "IntegrationPoints"
        COMPILE_DEFS["GGML_BITNET_ARM_TL1<br/>GGML_BITNET_X86_TL2"]
        FUNC_HOOKS["ggml_bitnet_mul_mat<br/>ggml_bitnet_transform_tensor"]
        QUANT_TYPES["GGML_TYPE_I2_S<br/>GGML_TYPE_TL1<br/>GGML_TYPE_TL2"]
    end
    
    HEADERS --> FUNC_HOOKS
    KERNELS --> FUNC_HOOKS
    CONFIG --> KERNELS
    
    COMPILE_DEFS --> GGML
    FUNC_HOOKS --> GGML
    QUANT_TYPES --> GGML
    
    GGML --> LLAMA_LIB
    PY -.-> LLAMA_LIB
```

Sources: [.gitmodules:1-4](), [CMakeLists.txt:1-78](), [include/ggml-bitnet.h:1-52]()

## Submodule Structure

llama.cpp is integrated as a Git submodule located at `3rdparty/llama.cpp`. The submodule points to a fork that includes BitNet-specific modifications to handle custom types and dispatch hooks.

| Property | Value |
|----------|-------|
| **Submodule Path** | `3rdparty/llama.cpp` |
| **Repository URL** | `https://github.com/isHuangXin/llama.cpp.git` |
| **Branch** | `release-bitnet-embedding-0.6b-270m` |

Sources: [.gitmodules:1-4]()

## Build System Integration

The CMake build system coordinates integration between BitNet.cpp and llama.cpp through compile-time options that propagate BitNet-specific features into the GGML library.

**Diagram: CMake Build Flow**

```mermaid
graph LR
    subgraph "BitNetOptions"
        OPT_TL1["BITNET_ARM_TL1"]
        OPT_TL2["BITNET_X86_TL2"]
    end
    
    subgraph "GGMLCompilation"
        GGML_TL1["GGML_BITNET_ARM_TL1"]
        GGML_TL2["GGML_BITNET_X86_TL2"]
    end
    
    subgraph "BuildArtifacts"
        BITNET_SRC["ggml-bitnet-mad.cpp"]
        LLAMA_SUBDIR["3rdparty/llama.cpp"]
        GGML_LIB["libggml.a"]
    end
    
    OPT_TL1 --> GGML_TL1
    OPT_TL2 --> GGML_TL2
    GGML_TL1 --> BITNET_SRC
    GGML_TL2 --> BITNET_SRC
    BITNET_SRC --> GGML_LIB
    LLAMA_SUBDIR --> GGML_LIB
```

### CMake Configuration Options

The build system exposes two primary configuration flags:
- **`BITNET_ARM_TL1`**: Enables TL1 (Table Lookup 1) kernels for ARM platforms [CMakeLists.txt:15]().
- **`BITNET_X86_TL2`**: Enables TL2 (Table Lookup 2) kernels for x86 platforms [CMakeLists.txt:16]().

Sources: [CMakeLists.txt:1-78]()

## GGML Kernel Hooks and C API

BitNet.cpp extends GGML's computation graph through custom API structures and function hooks declared in `include/ggml-bitnet.h`. These APIs bridge standard GGML tensors with custom GEMM operations and LUT-based decompression.

**Diagram: GGML Hook & Tensor Transformation Flow**

```mermaid
graph TB
    subgraph "ggml-bitnet.h"
        EXTRA["bitnet_tensor_extra"]
        TRANSFORM["ggml_bitnet_transform_tensor"]
        MUL_MAT["ggml_bitnet_mul_mat"]
    end
    
    subgraph "Execution Pipeline"
        INIT["ggml_bitnet_init"]
        TASK_INIT["ggml_bitnet_mul_mat_task_init"]
        COMPUTE["ggml_bitnet_mul_mat_task_compute"]
    end
    
    INIT --> TRANSFORM
    TRANSFORM --> EXTRA
    EXTRA --> MUL_MAT
    MUL_MAT --> TASK_INIT
    TASK_INIT --> COMPUTE
```

### Core API Structures

The `bitnet_tensor_extra` struct stores metadata for quantized tensors, including quantization weights, scaling factors, and tile parameters [include/ggml-bitnet.h:19-25]():

```cpp
struct bitnet_tensor_extra {
    int lut_scales_size;
    int BK;
    int n_tile_num;
    uint8_t * qweights;
    bitnet_float_type * scales;
};
```

Key library functions exposed via `include/ggml-bitnet.h`:
- `ggml_bitnet_init(void)`: Initializes the BitNet runtime subsystem [include/ggml-bitnet.h:27]().
- `ggml_bitnet_transform_tensor(struct ggml_tensor * tensor)`: Transforms a standard GGML tensor into a BitNet-compatible layout [include/ggml-bitnet.h:37]().
- `ggml_bitnet_mul_mat(const struct ggml_compute_params * params, struct ggml_tensor * dst)`: Executes optimized matrix multiplication using BitNet kernels [include/ggml-bitnet.h:38]().
- `ggml_qgemm_lut(...)`: Platform-specific table lookup matrix-matrix multiplication (available under `GGML_BITNET_ARM_TL1` or `GGML_BITNET_X86_TL2`) [include/ggml-bitnet.h:41-48]().

Sources: [include/ggml-bitnet.h:1-52]()

## Custom Quantization Types

BitNet.cpp extends GGML's type system with specialized quantization formats designed for 1-bit and ternary weights:

| Type Name | Identifier | Description | Platform Availability |
|-----------|-----------|-------------|----------------------|
| `GGML_TYPE_I2_S` | `GGML_TYPE_I2_S` | I2_S format (2-bit packed) | All platforms |
| `GGML_TYPE_TL1` | `GGML_TYPE_TL1` | Table Lookup 1 | ARM platforms |
| `GGML_TYPE_TL2` | `GGML_TYPE_TL2` | Table Lookup 2 | x86 platforms |

Sources: [include/ggml-bitnet.h:1-52](), [CMakeLists.txt:1-78]()

## Runtime Orchestration

Python orchestration scripts invoke compiled llama.cpp binaries (`llama-cli`, `llama-server`, `llama-quantize`) [run_inference_server.py:16-44]() while passing arguments configured for BitNet GGUF models.

Sources: [run_inference_server.py:16-44]()

## Integration Benefits

1. **Non-Invasive Architecture**: Leverages header declarations and link-time hooks rather than rewriting the core llama.cpp execution engine.
2. **Platform-Specific Optimization**: Direct dispatch to custom ARM NEON (`TL1`) or x86 AVX (`TL2`) kernels via compile definitions [include/ggml-bitnet.h:41-48]().
3. **Ecosystem Compatibility**: Interoperates seamlessly with GGUF model storage specifications and llama.cpp runtime servers.

Sources: [include/ggml-bitnet.h:1-52](), [CMakeLists.txt:1-78]()

---

# Page: Quantization Schemes

# Quantization Schemes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/tl1.png](assets/tl1.png)
- [assets/tl2.png](assets/tl2.png)
- [src/ggml-bitnet-lut.cpp](src/ggml-bitnet-lut.cpp)
- [src/ggml-bitnet-mad.cpp](src/ggml-bitnet-mad.cpp)
- [utils/convert-bitnet-embedding-to-gguf.py](utils/convert-bitnet-embedding-to-gguf.py)

</details>



This page describes the quantization formats and runtime paths visible in the supplied BitNet.cpp sources: I2_S activation quantization and the TL1/TL2 matrix-multiplication dispatch paths. The available source excerpts do not include the conversion routines or the TL1/TL2 weight-packing and unpacking implementations, so details of those on-disk layouts are not specified here.

Sources: [src/ggml-bitnet-mad.cpp:51-196](), [src/ggml-bitnet-lut.cpp:16-192]()

---

## Overview

The code identifies three relevant GGML types: `GGML_TYPE_I2_S`, `GGML_TYPE_TL1`, and `GGML_TYPE_TL2`. The available I2_S implementation quantizes floating-point input into two-bit codes; the TL1 and TL2 excerpts show type-specific matrix-multiplication eligibility and lookup-table workspace setup, but not their serialized bit layouts. [src/ggml-bitnet-mad.cpp:51-196](), [src/ggml-bitnet-lut.cpp:44-85](), [src/ggml-bitnet-lut.cpp:159-190]()

| Scheme | What the supplied code establishes | Architecture or dispatch details |
|---|---|---|
| **I2_S** | `quantize_i2_s` maps inputs to codes `0`, `1`, or `2` and packs four 2-bit codes into each byte. [src/ggml-bitnet-mad.cpp:51-96]() | The source selects `QK_I2_S` as 128 under the listed x86 SIMD macros and 64 under `__ARM_NEON`. [src/ggml-bitnet-mad.cpp:11-15]() |
| **TL1** | `GGML_TYPE_TL1` is handled under `GGML_BITNET_ARM_TL1`; its type-bit helper returns 2. [src/ggml-bitnet-lut.cpp:20-21](), [src/ggml-bitnet-lut.cpp:77-85]() | `ggml_bitnet_can_mul_mat` accepts only single-column F32 input for the TL1 implementation shown. [src/ggml-bitnet-lut.cpp:52-61]() |
| **TL2** | `GGML_TYPE_TL2` is handled under `GGML_BITNET_X86_TL2`; its type-bit helper returns 2. [src/ggml-bitnet-lut.cpp:136-136](), [src/ggml-bitnet-lut.cpp:181-190]() | The shown TL2 eligibility check accepts F32 input and F32 output without the TL1 single-column restriction. [src/ggml-bitnet-lut.cpp:159-166]() |

Sources: [src/ggml-bitnet-mad.cpp:11-15](), [src/ggml-bitnet-mad.cpp:51-96](), [src/ggml-bitnet-lut.cpp:20-21](), [src/ggml-bitnet-lut.cpp:52-85](), [src/ggml-bitnet-lut.cpp:136-190]()

---

## Quantization Type Selection

### Natural-language concepts and code entities

The following diagram maps the format and platform names to the relevant compile-time guards, GGML type names, and runtime functions visible in the sources. [src/ggml-bitnet-mad.cpp:11-15](), [src/ggml-bitnet-mad.cpp:51-52](), [src/ggml-bitnet-lut.cpp:16-21](), [src/ggml-bitnet-lut.cpp:136-137]()

**Diagram: Format and implementation names mapped to code**

```mermaid
graph LR
    I2["I2_S runtime quantization"] --> Q["quantize_i2_s"]
    Q --> QT["GGML_TYPE_I2_S"]
    QT --> MAD["src/ggml-bitnet-mad.cpp"]
    X86["x86 SIMD macros"] --> QK128["QK_I2_S = 128"]
    ARM["__ARM_NEON"] --> QK64["QK_I2_S = 64"]
    TL1["TL1 ARM lookup path"] --> G1["GGML_BITNET_ARM_TL1"]
    G1 --> T1["GGML_TYPE_TL1"]
    G1 --> L1["ggml_bitnet_can_mul_mat"]
    TL2["TL2 x86 lookup path"] --> G2["GGML_BITNET_X86_TL2"]
    G2 --> T2["GGML_TYPE_TL2"]
    G2 --> L2["ggml_bitnet_can_mul_mat"]
```

Sources: [src/ggml-bitnet-mad.cpp:11-15](), [src/ggml-bitnet-mad.cpp:51-52](), [src/ggml-bitnet-lut.cpp:16-21](), [src/ggml-bitnet-lut.cpp:52-61](), [src/ggml-bitnet-lut.cpp:136-166]()

### Dispatch differences

The TL1 implementation shown supports multiplication when the weight type is supported, the input and output tensors are F32, and the input has at most one column (`src1->ne[1] <= 1`). The TL2 check shown tests the supported weight type and F32 input/output, without that column-count condition. [src/ggml-bitnet-lut.cpp:52-61](), [src/ggml-bitnet-lut.cpp:159-166]()

Sources: [src/ggml-bitnet-lut.cpp:52-61](), [src/ggml-bitnet-lut.cpp:159-166]()

---

## I2_S Quantization

### Format description

`quantize_i2_s` converts `float` input into three code values: `0`, `1`, and `2`. Its comments associate those codes with `-1`, `0`, and `+1`, respectively. Values whose absolute magnitude is below `1e-6` receive code `1`; other values receive code `2` or `0` according to the sign test in the implementation. [src/ggml-bitnet-mad.cpp:51-72]()

The function computes `i2_scale` as the maximum absolute input value. In the shown implementation, the sign test is `(double)src[i] * i2_scale > 0`; the computed scale is also written after the packed data. [src/ggml-bitnet-mad.cpp:58-72](), [src/ggml-bitnet-mad.cpp:90-96]()

Sources: [src/ggml-bitnet-mad.cpp:51-96]()

### Bit-packing strategy

Each code occupies two bits. The x86 SIMD and ARM NEON paths pack a block by assigning each code to a two-bit position in an output byte. In the x86 path, the code groups 32 values into each run of 32 output bytes; in the ARM path, it groups 16 values into each run of 16 output bytes. [src/ggml-bitnet-mad.cpp:81-88](), [src/ggml-bitnet-mad.cpp:178-186]()

The non-`ACT_PARALLEL` x86 branch uses a different traversal: it requires a row count divisible by four and packs four rows’ codes for each column into one byte, placing the first row’s code in the most significant two bits and the fourth row’s code in the least significant two bits. [src/ggml-bitnet-mad.cpp:97-99](), [src/ggml-bitnet-mad.cpp:121-149]()

**Diagram: I2_S code values packed into bytes**

```mermaid
graph LR
    C0["Code for value 0"] --> B["One output byte"]
    C1["Code for value 1"] --> B
    C2["Code for value 2"] --> B
    C3["Code for value 3"] --> B
    B --> S0["Bits 7:6"]
    B --> S1["Bits 5:4"]
    B --> S2["Bits 3:2"]
    B --> S3["Bits 1:0"]
```

Sources: [src/ggml-bitnet-mad.cpp:76-88](), [src/ggml-bitnet-mad.cpp:121-139](), [src/ggml-bitnet-mad.cpp:178-186]()

### Architecture-dependent blocks

The file defines `QK_I2_S` as 128 when one of the listed x86 SIMD macros is defined, and as 64 when `__ARM_NEON` is defined. The x86 and ARM packing loops use those block sizes, with different numbers of values assigned to each output-byte position. [src/ggml-bitnet-mad.cpp:11-15](), [src/ggml-bitnet-mad.cpp:81-88](), [src/ggml-bitnet-mad.cpp:178-186]()

| Path | `QK_I2_S` | Packing loop grouping |
|---|---:|---|
| Listed x86 SIMD path | 128 | `group_idx = j / 32`; `group_pos = j % 32`. [src/ggml-bitnet-mad.cpp:11-15](), [src/ggml-bitnet-mad.cpp:81-88]() |
| ARM NEON path | 64 | `group_idx = j / 16`; `group_pos = j % 16`. [src/ggml-bitnet-mad.cpp:11-15](), [src/ggml-bitnet-mad.cpp:178-186]() |

Sources: [src/ggml-bitnet-mad.cpp:11-15](), [src/ggml-bitnet-mad.cpp:81-88](), [src/ggml-bitnet-mad.cpp:178-186]()

### Runtime quantization flow and storage

The runtime flow is: scan the input for its maximum absolute value, generate an intermediate byte code for each input, pack those codes into the destination, then write the scale at an offset based on `n / 4`. The returned size uses `nrow * row_size / 4 + 32`. [src/ggml-bitnet-mad.cpp:58-96](), [src/ggml-bitnet-mad.cpp:103-149](), [src/ggml-bitnet-mad.cpp:156-194]()

The x86 non-`ACT_PARALLEL` branch asserts that `nrow` is divisible by four and packs by groups of four rows. The other shown paths pack blocks according to `QK_I2_S`. [src/ggml-bitnet-mad.cpp:97-99](), [src/ggml-bitnet-mad.cpp:121-149](), [src/ggml-bitnet-mad.cpp:178-194]()

**Diagram: `quantize_i2_s` data flow**

```mermaid
flowchart LR
    SRC["float src"] --> MAX["Find maximum absolute value"]
    MAX --> SCALE["i2_scale"]
    SRC --> CODES["Generate codes 0, 1, or 2"]
    CODES --> PACK["Pack four 2-bit codes per byte"]
    PACK --> DST["Packed destination"]
    SCALE --> STORE["Write scale at offset n / 4"]
    DST --> STORE
    STORE --> SIZE["Return nrow * row_size / 4 + 32"]
```

Sources: [src/ggml-bitnet-mad.cpp:51-96](), [src/ggml-bitnet-mad.cpp:103-149](), [src/ggml-bitnet-mad.cpp:151-194]()

---

## TL1 Quantization (ARM64)

### Format and runtime path

The supplied source identifies TL1 through `GGML_TYPE_TL1` and compiles its runtime functions under `GGML_BITNET_ARM_TL1`. `ggml_bitnet_get_type_bits` returns `2` for `GGML_TYPE_TL1`. [src/ggml-bitnet-lut.cpp:20-21](), [src/ggml-bitnet-lut.cpp:77-85]()

The available excerpt does not include the TL1 conversion routine or the code that packs or unpacks TL1 weights. Therefore, details such as value encoding, byte layout, tiling, and serialized storage cannot be established from these sources. [src/ggml-bitnet-lut.cpp:16-21](), [src/ggml-bitnet-lut.cpp:44-85]()

Sources: [src/ggml-bitnet-lut.cpp:16-21](), [src/ggml-bitnet-lut.cpp:44-85]()

### Matrix-multiplication eligibility

`ggml_bitnet_can_mul_mat` in the TL1 section accepts a matrix multiplication only when the weight type is supported, the right-hand input tensor is F32, the destination tensor is F32, and `src1->ne[1] <= 1`. [src/ggml-bitnet-lut.cpp:52-61]()

Sources: [src/ggml-bitnet-lut.cpp:52-61]()

### Runtime workspace and call flow

The TL1 `ggml_bitnet_mul_mat` implementation obtains a `bitnet_tensor_extra` from the weight tensor, calculates workspace size, and partitions workspace into `qlut`, `lut_scales`, and `lut_biases`. Thread zero calls `ggml_bitnet_mul_mat_task_init`; the implementation then synchronizes threads when `nth > 1` and calls `ggml_bitnet_mul_mat_task_compute` with the weight extras and lookup-table workspace. [src/ggml-bitnet-lut.cpp:88-133]()

The workspace calculation reserves `15` `int8_t` values per `ne10 * ne11` lookup-table entries, plus scale and bias storage, then rounds the result up to a 64-byte boundary. [src/ggml-bitnet-lut.cpp:63-75](), [src/ggml-bitnet-lut.cpp:104-109]()

**Diagram: TL1 runtime names mapped to implementation entities**

```mermaid
flowchart LR
    TYPE["GGML_TYPE_TL1"] --> SUPPORTED["is_type_supported"]
    SUPPORTED --> CHECK["ggml_bitnet_can_mul_mat"]
    CHECK --> MATMUL["ggml_bitnet_mul_mat"]
    MATMUL --> EXTRA["bitnet_tensor_extra"]
    MATMUL --> INIT["ggml_bitnet_mul_mat_task_init"]
    INIT --> LUT["qlut"]
    MATMUL --> COMPUTE["ggml_bitnet_mul_mat_task_compute"]
    LUT --> COMPUTE
```

Sources: [src/ggml-bitnet-lut.cpp:44-61](), [src/ggml-bitnet-lut.cpp:88-133]()

---

## TL2 Quantization (x86_64)

### Format and runtime path

The supplied source identifies TL2 through `GGML_TYPE_TL2` and compiles its initialization, cleanup, eligibility, workspace-size, and type-bit functions under `GGML_BITNET_X86_TL2`. `ggml_bitnet_get_type_bits` returns `2` for `GGML_TYPE_TL2`. [src/ggml-bitnet-lut.cpp:136-190]()

The available excerpt does not show TL2’s conversion code, weight packing or unpacking, or the remainder of its matrix multiplication implementation. Consequently, its serialized layout and detailed lookup-table decoding strategy are not specified here. [src/ggml-bitnet-lut.cpp:136-192]()

Sources: [src/ggml-bitnet-lut.cpp:136-192]()

### Matrix-multiplication eligibility and workspace

The TL2 `ggml_bitnet_can_mul_mat` check requires a supported weight type and F32 input and destination tensors; unlike the shown TL1 check, it does not impose a single-column condition. [src/ggml-bitnet-lut.cpp:159-166]()

`ggml_bitnet_mul_mat_get_wsize` reserves `11` `int8_t` values per `ne10 * ne11` entries, plus two groups of scale/bias storage, adds a further term when `bitnet_float_type` is two bytes, and rounds the result up to a 64-byte boundary. [src/ggml-bitnet-lut.cpp:168-179]()

Sources: [src/ggml-bitnet-lut.cpp:159-179]()

---

## TL1 and TL2 Runtime Comparison

| Property | TL1 | TL2 |
|---|---|---|
| Compile-time guard | `GGML_BITNET_ARM_TL1`. [src/ggml-bitnet-lut.cpp:16-21]() | `GGML_BITNET_X86_TL2`. [src/ggml-bitnet-lut.cpp:16-18](), [src/ggml-bitnet-lut.cpp:136-137]() |
| GGML type | `GGML_TYPE_TL1`. [src/ggml-bitnet-lut.cpp:77-85]() | `GGML_TYPE_TL2`. [src/ggml-bitnet-lut.cpp:181-190]() |
| Input-column eligibility | Requires `src1->ne[1] <= 1`. [src/ggml-bitnet-lut.cpp:52-61]() | No corresponding restriction in the shown check. [src/ggml-bitnet-lut.cpp:159-166]() |
| Lookup-table workspace coefficient | `15` `int8_t` values per `ne10 * ne11`. [src/ggml-bitnet-lut.cpp:63-74]() | `11` `int8_t` values per `ne10 * ne11`. [src/ggml-bitnet-lut.cpp:168-179]() |
| Runtime compute body visible | Yes: task initialization, barrier, then task computation. [src/ggml-bitnet-lut.cpp:88-133]() | Not in the supplied excerpt. [src/ggml-bitnet-lut.cpp:181-192]() |

Sources: [src/ggml-bitnet-lut.cpp:16-21](), [src/ggml-bitnet-lut.cpp:52-85](), [src/ggml-bitnet-lut.cpp:88-133](), [src/ggml-bitnet-lut.cpp:136-190]()

---

## Code Entity Mapping

| Format or behavior | Code entity | Role established by the supplied source |
|---|---|---|
| I2_S conversion | `quantize_i2_s` | Converts floating-point inputs into packed two-bit codes and stores a scale. [src/ggml-bitnet-mad.cpp:51-96]() |
| TL1 type-bit query | `ggml_bitnet_get_type_bits` | Returns `2` for `GGML_TYPE_TL1` in the TL1 section. [src/ggml-bitnet-lut.cpp:77-85]() |
| TL1 eligibility | `ggml_bitnet_can_mul_mat` | Checks supported weights, F32 input/output, and the single-column condition. [src/ggml-bitnet-lut.cpp:52-61]() |
| TL1 matrix multiplication | `ggml_bitnet_mul_mat` | Sets up lookup-table workspace and calls the task initialization and compute functions. [src/ggml-bitnet-lut.cpp:88-133]() |
| TL2 eligibility | `ggml_bitnet_can_mul_mat` | Checks supported weights and F32 input/output. [src/ggml-bitnet-lut.cpp:159-166]() |
| TL2 workspace sizing | `ggml_bitnet_mul_mat_get_wsize` | Computes and 64-byte-aligns the workspace size. [src/ggml-bitnet-lut.cpp:168-179]() |
| TL2 type-bit query | `ggml_bitnet_get_type_bits` | Returns `2` for `GGML_TYPE_TL2` in the TL2 section. [src/ggml-bitnet-lut.cpp:181-190]() |

Sources: [src/ggml-bitnet-mad.cpp:51-96](), [src/ggml-bitnet-lut.cpp:52-85](), [src/ggml-bitnet-lut.cpp:88-133](), [src/ggml-bitnet-lut.cpp:159-190]()

---

## Scope of the Available Packing Details

Only I2_S packing is visible in the supplied source excerpts. They establish the code mapping, architecture-dependent block sizes, byte composition, scale placement, and return-size expression. [src/ggml-bitnet-mad.cpp:11-15](), [src/ggml-bitnet-mad.cpp:51-96](), [src/ggml-bitnet-mad.cpp:97-149](), [src/ggml-bitnet-mad.cpp:151-194]()

The TL1/TL2 excerpt establishes compile-time guards, GGML type checks, matrix-multiplication eligibility, and workspace sizing. It does not establish the TL1/TL2 model-conversion routines or their serialized weight layouts, so claims about their packing density, sign-bit storage, tiling patterns, or unpacking algorithms would require additional source. [src/ggml-bitnet-lut.cpp:16-21](), [src/ggml-bitnet-lut.cpp:44-85](), [src/ggml-bitnet-lut.cpp:88-133](), [src/ggml-bitnet-lut.cpp:136-190]()

Sources: [src/ggml-bitnet-mad.cpp:11-15](), [src/ggml-bitnet-mad.cpp:51-194](), [src/ggml-bitnet-lut.cpp:16-21](), [src/ggml-bitnet-lut.cpp:44-85](), [src/ggml-bitnet-lut.cpp:88-133](), [src/ggml-bitnet-lut.cpp:136-190]()

---

# Page: Kernel Architecture and Code Generation

# Kernel Architecture and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/codegen.md](docs/codegen.md)
- [include/bitnet-lut-kernels.h](include/bitnet-lut-kernels.h)
- [include/kernel_config.ini](include/kernel_config.ini)
- [utils/codegen_tl1.py](utils/codegen_tl1.py)
- [utils/codegen_tl2.py](utils/codegen_tl2.py)

</details>



## Purpose and scope

This page describes the TL1 and TL2 kernel-generation approach documented in the repository: how matrix dimensions and tile parameters shape the generated kernels, how the generators emit architecture-specific C++ support code, and how generated kernel configuration is represented. The available source excerpts do not show the generators’ complete argument parsing or file-writing logic, so details beyond the documented examples and shown code are not inferred. [docs/codegen.md:1-6](), [utils/codegen_tl1.py:1-5](), [utils/codegen_tl2.py:1-5]()

Sources: [docs/codegen.md:1-6](), [utils/codegen_tl1.py:1-5](), [utils/codegen_tl2.py:1-5]()

---

## Generation model and architecture-specific code

The documented workflow uses `codegen_tl1.py` and `codegen_tl2.py` to generate kernels for TL1 and TL2 from parameters. Its stated strategy is to partition weights into compute blocks to use hardware capabilities. The examples associate TL1 with one parameter set and TL2 with another; the supplied excerpts do not establish a complete runtime architecture-detection or dispatch mechanism. [docs/codegen.md:4-6](), [docs/codegen.md:19-27]()

### Natural-language concepts mapped to code entities

**Documented generator and artifact relationships**

```mermaid
flowchart LR
    TL1["TL1 kernel generation"] --> codegenTL1["utils/codegen_tl1.py"]
    TL2["TL2 kernel generation"] --> codegenTL2["utils/codegen_tl2.py"]
    codegenTL1 --> genCtorTL1["gen_ctor_code()"]
    codegenTL2 --> genCtorTL2["gen_ctor_code()"]
    genCtorTL1 --> header["include/bitnet-lut-kernels.h"]
    genCtorTL2 --> header
    kernelParameters["BM, BK, bm parameters"] --> codegenTL1
    kernelParameters --> codegenTL2
    config["include/kernel_config.ini"] --> kernelParameters
```

Sources: [docs/codegen.md:4-6](), [docs/codegen.md:19-27](), [utils/codegen_tl1.py:1-6](), [utils/codegen_tl2.py:1-6](), [include/kernel_config.ini:1-21](), [include/bitnet-lut-kernels.h:1-26]()

**Generator implementation entities**

```mermaid
flowchart TB
    argparse["argparse import"] --> tl1["utils/codegen_tl1.py"]
    configParser["ConfigParser import"] --> tl1
    osModule["os import"] --> tl1
    tl1 --> ctor1["gen_ctor_code()"]
    argparse2["argparse import"] --> tl2["utils/codegen_tl2.py"]
    configParser2["ConfigParser import"] --> tl2
    osModule2["os import"] --> tl2
    tl2 --> ctor2["gen_ctor_code()"]
    ctor1 --> generatedSupport["Generated C++ support text"]
    ctor2 --> generatedSupport
```

The shown excerpts identify imports and `gen_ctor_code()` in both generator scripts. They do not show the remainder of either script, so this diagram does not assert how arguments are parsed, how configuration is consumed, or where generated output is written. [utils/codegen_tl1.py:1-6](), [utils/codegen_tl2.py:1-6]()

Sources: [utils/codegen_tl1.py:1-6](), [utils/codegen_tl2.py:1-6]()

### Generated support code

The shown TL1 generator begins a C++ support-code string containing `ggml-bitnet.h`, a `GGML_BITNET_MAX_NODES` definition, tensor-extra state, and aligned allocation/free helpers. Its shown TL2 counterpart emits similar support code and additionally includes `<cstring>` and `<immintrin.h>`, defines `BK2` as 32, and begins AVX2-specific helper code. [utils/codegen_tl1.py:5-27](), [utils/codegen_tl2.py:5-31]()

The supplied generated-header excerpt is guarded by `GGML_BITNET_X86_TL2`. It contains the corresponding tensor-extra state and aligned allocation helpers, as well as AVX2 vector-merge and transpose helpers. These lines establish the header’s TL2-specific portion; they do not show the complete header or its other guards. [include/bitnet-lut-kernels.h:1-26](), [include/bitnet-lut-kernels.h:27-71]()

Sources: [utils/codegen_tl1.py:5-27](), [utils/codegen_tl2.py:5-31](), [include/bitnet-lut-kernels.h:1-71]()

---

## Code generation parameters

The generation documentation describes model-specific matrix shapes and tile parameters. It gives `BM`, `BK`, and `bm` as generator inputs and explains divisibility requirements for TL1 and TL2. The examples use different `BK` values for TL1 and TL2, reflecting their differing tiling constraints. [docs/codegen.md:8-27]()

### TL1 tiling strategy

For TL1, the documented process partitions an `(M, K)` weight matrix into `M / BM` blocks of shape `(BM, K)`, then into K-dimension blocks of shape `(BM, BK)`. Each such block is subdivided using `bm` and `compute_num / bm`. [docs/codegen.md:29-39]()

**TL1 matrix partitioning**

```mermaid
flowchart TD
    matrix["Weight matrix (M, K)"] --> mSplit["M / BM blocks of shape (BM, K)"]
    mSplit --> kSplit["K / BK blocks of shape (BM, BK)"]
    kSplit --> computeSplit["Compute subdivision using bm and compute_num / bm"]
```

Sources: [docs/codegen.md:29-39]()

The documented TL1 constraints are `M % BM == 0`, `K % BK == 0`, and `BM % bm == 0`; `bm` is selected from 32 or 64. The example command for `bitnet_b1_58-large` supplies three values each for `BM`, `BK`, and `bm`. [docs/codegen.md:17-23](), [docs/codegen.md:32-39]()

Sources: [docs/codegen.md:17-23](), [docs/codegen.md:32-39]()

### TL2 tiling strategy

The documentation says TL2 requires `BK % 6 == 0` and splits the K dimension into `threeK` and `twoK`: the `(M, threeK)` region is computed with TL2, while `(M, twoK)` is computed with TL1. It lists `M % BM == 0`, `BM % bm == 0`, and a K/BK divisibility condition, and specifies `bm` as 32. [docs/codegen.md:40-49]()

**TL2 K-dimension split**

```mermaid
flowchart TD
    input["Weight matrix (M, K)"] --> split["Split K into threeK and twoK"]
    split --> tl2Region["(M, threeK): compute with TL2"]
    split --> tl1Region["(M, twoK): compute with TL1"]
    tileRule["BK % 6 == 0"] --> split
```

Sources: [docs/codegen.md:40-49]()

The supplied TL2 constraint text states `K % BK % 32 == 0`; it is reproduced here as documented rather than reinterpreted. The sample TL2 command uses `BM` values `256,128,256`, `BK` values `96,192,96`, and `bm` values `32,32,32`. [docs/codegen.md:25-27](), [docs/codegen.md:43-49]()

Sources: [docs/codegen.md:25-27](), [docs/codegen.md:43-49]()

### Example configuration

The checked-in `include/kernel_config.ini` excerpt contains three sections, `Kernels_0` through `Kernels_2`. Each section records `m`, `k`, `bm`, `bk`, and `bmm`; for example, `Kernels_0` has `m = 3200`, `k = 8640`, `bm = 160`, `bk = 96`, and `bmm = 32`. [include/kernel_config.ini:1-21]()

| Section | `m` | `k` | `bm` | `bk` | `bmm` |
|---|---:|---:|---:|---:|---:|
| `Kernels_0` | 3200 | 8640 | 160 | 96 | 32 |
| `Kernels_1` | 3200 | 3200 | 320 | 96 | 32 |
| `Kernels_2` | 8640 | 3200 | 320 | 96 | 32 |

Sources: [include/kernel_config.ini:1-21]()

---

## Generator implementation details

### TL1 helper generation

The shown portion of `utils/codegen_tl1.py` constructs generated C++ text in `gen_ctor_code()`. Its `per_tensor_quant` helper has NEON and AVX2 branches: the NEON branch scans four values at a time and computes a scale from the maximum absolute value; the AVX2 branch scans eight values at a time and similarly derives a scale. The shown `partial_max_reset` helper resets a single scale value. [utils/codegen_tl1.py:5-6](), [utils/codegen_tl1.py:29-61]()

The shown TL1 code also defines a NEON `Transpose_8_8` helper using vector zip operations and begins `lut_ctor<act_k>`, which loads activation values, applies the scale, converts them to integers, and constructs intermediate lookup-table vectors. The supplied excerpt ends before the full lookup-table construction is shown. [utils/codegen_tl1.py:63-98](), [utils/codegen_tl1.py:100-171]()

Sources: [utils/codegen_tl1.py:5-6](), [utils/codegen_tl1.py:29-61](), [utils/codegen_tl1.py:63-98](), [utils/codegen_tl1.py:100-171]()

### TL2 helper generation

The shown portion of `utils/codegen_tl2.py` constructs generated C++ text in `gen_ctor_code()` and includes AVX2 support headers. Its `per_tensor_quant` helper computes a scale from the maximum absolute activation value using AVX2 operations, while `partial_max_reset` sets a supplied range of scale values to zero. [utils/codegen_tl2.py:5-10](), [utils/codegen_tl2.py:78-104]()

The shown `three_lut_ctor<act_k>` begins constructing a three-value lookup table: it gathers three activation streams, scales and rounds them to integers, then forms combinations in a 16-entry vector table. The excerpt shows the setup and combination construction but does not include the remainder of the function. [utils/codegen_tl2.py:105-163]()

Sources: [utils/codegen_tl2.py:5-10](), [utils/codegen_tl2.py:78-104](), [utils/codegen_tl2.py:105-163]()

### TL2 header helpers

In the supplied header excerpt, AVX2 helper functions `_mm256_merge_epi32`, `_mm256_merge_epi64`, and `_mm256_merge_si128` combine vector lanes. `Transpose_8_8` uses these helpers to transpose eight vectors. The header also defines `per_tensor_quant`, `partial_max_reset`, and the beginning of `three_lut_ctor`, corresponding to the support code shown in the TL2 generator excerpt. [include/bitnet-lut-kernels.h:27-71](), [include/bitnet-lut-kernels.h:73-99](), [include/bitnet-lut-kernels.h:100-166]()

Sources: [include/bitnet-lut-kernels.h:27-71](), [include/bitnet-lut-kernels.h:73-99](), [include/bitnet-lut-kernels.h:100-166]()

---

## Generation examples and limits of the available excerpts

For `bitnet_b1_58-large`, the documentation shows these invocations:

| Generator | `BM` | `BK` | `bm` |
|---|---|---|---|
| `utils/codegen_tl1.py` | `256,128,256` | `128,64,128` | `32,64,32` |
| `utils/codegen_tl2.py` | `256,128,256` | `96,192,96` | `32,32,32` |

The commands and values are examples documented in `docs/codegen.md`. The supplied script excerpts show the beginning of each generator and its code-string construction, but omit the remaining implementation. Consequently, this page does not claim exact command-line parsing behavior, model-shape validation implementation, or generated-file write paths. [docs/codegen.md:8-27](), [utils/codegen_tl1.py:1-6](), [utils/codegen_tl2.py:1-6]()

Sources: [docs/codegen.md:8-27](), [utils/codegen_tl1.py:1-6](), [utils/codegen_tl2.py:1-6]()

---

## Summary

The documented design parameterizes TL1 and TL2 generation by matrix dimensions and tile sizes, then partitions weight matrices into compute blocks. TL1 uses the documented BM/BK/bm hierarchy; TL2 adds a K-dimension split between TL2 and TL1 computation. [docs/codegen.md:4-6](), [docs/codegen.md:29-49]()

The supplied generator excerpts show `gen_ctor_code()` producing C++ support text, including architecture-specific SIMD helpers and lookup-table construction. The supplied header excerpt shows TL2-specific AVX2 support, while `include/kernel_config.ini` provides concrete per-kernel dimensions and tile values. [utils/codegen_tl1.py:5-6](), [utils/codegen_tl2.py:5-6](), [include/bitnet-lut-kernels.h:1-26](), [include/kernel_config.ini:1-21]()

Sources: [docs/codegen.md:4-6](), [docs/codegen.md:29-49](), [utils/codegen_tl1.py:5-6](), [utils/codegen_tl2.py:5-6](), [include/bitnet-lut-kernels.h:1-26](), [include/kernel_config.ini:1-21]()

---

# Page: CPU Optimizations

# CPU Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/gemm-config.h](include/gemm-config.h)
- [src/README.md](src/README.md)
- [src/assets/embedding_throughput.png](src/assets/embedding_throughput.png)
- [src/assets/fine_tuning_result.png](src/assets/fine_tuning_result.png)
- [src/ggml-bitnet-mad.cpp](src/ggml-bitnet-mad.cpp)
- [utils/convert-bitnet-embedding-to-gguf.py](utils/convert-bitnet-embedding-to-gguf.py)

</details>



This page details the CPU-specific performance optimizations implemented in BitNet.cpp, covering parallel kernel implementations, weight and activation parallelism, configurable tiling strategies, embedding quantization, and architecture-specific vectorization. For parameter tuning, see [Performance Tuning Guide](#5.1). For broader kernel code generation, see [Kernel Architecture and Code Generation](#4.4).

Sources: [src/README.md:1-18]()

---

## Overview of Optimization Strategies

BitNet.cpp employs four primary categories of CPU optimizations:

1. **Parallel Weight & Activation Computation** — Simultaneously processes multiple rows or columns in `ggml_vec_dot_i2_i8_s` to reduce kernel launch overhead [src/README.md:7-9]()
2. **Native I2_S GEMM & GEMV Support** — Integrates I2_S operations directly into the `ggml` compute graph [src/README.md:10-12]()
3. **Configurable Tiling & Parallelism** — Exposes architecture-specific block sizes and parallelism degrees via `include/gemm-config.h` [src/README.md:13-15]()
4. **Embedding Quantization** — Implements Q6_K format support for token embedding layers via `utils/convert-bitnet-embedding-to-gguf.py` and `setup_env.py` [src/README.md:16-18]()

Sources: [src/README.md:1-18](), [include/gemm-config.h:1-35](), [utils/convert-bitnet-embedding-to-gguf.py:1-40]()

---

## Parallelization Strategies

### Weight Parallel vs. Activation Parallel

BitNet.cpp provides two parallelization strategies managed through compile definitions in `include/gemm-config.h`:

| Strategy | Description | Target Workload | Primary Code Entity |
|----------|-------------|-----------------|---------------------|
| **Weight Parallel** | Processes multiple weight rows/columns in a single kernel call | Single activation vectors (GEMV) | `ggml_vec_dot_i2_i8_s_1xN` [src/README.md:52-55]() |
| **Activation Parallel** | Amortizes the I2_S weight unpacking cost across multiple activation elements | Multi-token prompts (GEMM) | `ggml_vec_dot_i2_i8_s_Nx1` [src/README.md:56-59]() |

Activation parallel is recommended for I2_S quantization because it unpacks 2-bit weights once and reuses them across multiple activation rows [src/README.md:56-59]().

Sources: [src/README.md:50-59](), [include/gemm-config.h:1-11]()

### Parallelization Architecture

```mermaid
graph TB
    subgraph "Kernel_Dispatch_Layer"
        Dispatcher["ggml_vec_dot_i2_i8_s"]
        Check["Check nrc & ACT_PARALLEL"]
    end

    subgraph "Activation_Parallel_Path"
        Nx1["ggml_vec_dot_i2_i8_s_Nx1"]
        Amortize["Amortize I2_S unpacking across N cols"]
    end

    subgraph "Weight_Parallel_Path"
        1xN["ggml_vec_dot_i2_i8_s_1xN"]
        ReduceOH["Reduce kernel launch overhead for GEMV"]
    end

    subgraph "Fallback_Path"
        1x1["ggml_vec_dot_i2_i8_s_1x1"]
    end

    Dispatcher --> Check
    Check -->|"ACT_PARALLEL defined"| Nx1
    Check -->|"ACT_PARALLEL undefined"| 1xN
    Check -->|"Remainder / nrc not aligned"| 1x1
    Nx1 --> Amortize
    1xN --> ReduceOH
```

Sources: [src/README.md:50-76](), [src/ggml-bitnet-mad.cpp:1043-1056]()

---

## Kernel Implementation Details

### Vector Dot Product and Unpacking Kernels

Kernels are specialized for AVX2, ARM NEON, and LoongArch ASX architectures:

```mermaid
graph LR
    subgraph "Code_Entities"
        Quant["quantize_i2_s<br/>src/ggml-bitnet-mad.cpp"]
        Dot["ggml_vec_dot_i2_i8_s<br/>src/ggml-bitnet-mad.cpp"]
        Hsum["hsum_i32_8<br/>src/ggml-bitnet-mad.cpp"]
    end

    subgraph "SIMD_Backends"
        AVX2["AVX2 Intrinsics<br/>_mm256_maddubs_epi16"]
        NEON["ARM NEON<br/>vdotq_s32 / vmlal_s8"]
        ASX["LoongArch ASX<br/>__lasx_xvpermi_q"]
    end

    Quant -->|"Pack 2-bit weights"| Dot
    Dot --> AVX2
    Dot --> NEON
    Dot --> ASX
    AVX2 --> Hsum
    NEON --> Hsum
    ASX --> Hsum
```

**Key Function References:**
- `quantize_i2_s`: Converts F32 tensors to I2_S packed representation [src/ggml-bitnet-mad.cpp:51-196]()
- `ggml_vec_dot_i2_i8_s_1x1`: Scalar/remainder dot product handler [src/ggml-bitnet-mad.cpp:198-217]()
- `hsum_i32_8`: Horizontal vector sum helper for AVX2 and LoongArch ASX [src/ggml-bitnet-mad.cpp:20-48]()

Sources: [src/ggml-bitnet-mad.cpp:11-196]()

---

## Configurable Tiling Parameters

Tiling parameters are defined in `include/gemm-config.h` and control block dimensions and parallelism degrees [src/README.md:21-32]():

```c
#define ACT_PARALLEL
#define ROW_BLOCK_SIZE 4
#define COL_BLOCK_SIZE 128
#define PARALLEL_SIZE 4
```

| Parameter | Function | Typical Range |
|-----------|----------|---------------|
| `ROW_BLOCK_SIZE` | Number of activation rows processed per inner loop iteration | `[2, 32]` [src/README.md:98]() |
| `COL_BLOCK_SIZE` | Number of weight columns processed per block | `[32, 1024]` [src/README.md:99]() |
| `PARALLEL_SIZE` | Thread/worker parallelism chunk factor | `[2, 8]` [src/README.md:97]() |

Sources: [include/gemm-config.h:1-35](), [src/README.md:21-32]()

---

## GEMM/GEMV Integration with llama.cpp

The I2_S format is integrated directly into the `ggml` tensor framework. During graph evaluation, `ggml_compute_forward_mul_mat` delegates to custom compute kernels that invoke `ggml_vec_dot_i2_i8_s` [src/README.md:79-86]().

Sources: [src/README.md:79-86]()

---

## I2_S Quantization Process

The quantization algorithm converts F32 weights into 2-bit packed integers with an associated scale factor [src/ggml-bitnet-mad.cpp:51-196]():

1. **Scale Computation:** Finds maximum absolute value `i2_scale = max(|src|)` [src/ggml-bitnet-mad.cpp:59-63]()
2. **Ternary Mapping:** Maps values to quantized levels (0, 1, or 2 representing -1, 0, +1) [src/ggml-bitnet-mad.cpp:76-88]()
3. **Bit Packing:** Packs 4 ternary values into a single `uint8_t` byte [src/ggml-bitnet-mad.cpp:81-88]()
4. **Scale Append:** Appends the F32 scale to the end of the data buffer [src/ggml-bitnet-mad.cpp:90-91]()

Sources: [src/ggml-bitnet-mad.cpp:51-196]()

---

## Embedding Quantization

Embedding quantization compresses the token embedding layer to reduce memory consumption while preserving perplexity [src/README.md:16-18]():

- **Recommended Format:** `Q6_K` (~6 bits per weight) offers an optimal balance between memory reduction (~5x) and accuracy preservation (Wikitext perplexity increase < 0.04) [src/README.md:128]().
- **Execution via `setup_env.py`:**
  ```bash
  python setup_env.py --quant-embd
  ``` [src/README.md:37-41]()
- **Manual Conversion via `llama-quantize`:**
  ```bash
  build/bin/llama-quantize --token-embedding-type Q6_K models/BitNet-b1.58-2B-4T/ggml-model-f32.gguf models/BitNet-b1.58-2B-4T/ggml-model-i2_s-embed-q6_k.gguf I2_S 1 1
  ``` [src/README.md:43-46]()

Sources: [src/README.md:16-18](), [src/README.md:33-46](), [src/README.md:113-148]()

---

## Architecture-Specific Optimizations

- **x86-64 AVX2:** Utilizes 256-bit registers (`__m256i`) and `_mm256_maddubs_epi16` with `QK_I2_S = 128` [src/ggml-bitnet-mad.cpp:11-12]().
- **ARM NEON:** Utilizes 128-bit NEON registers with `QK_I2_S = 64` [src/ggml-bitnet-mad.cpp:13-15](). When `__ARM_FEATURE_DOTPROD` is present, it executes hardware-accelerated `vdotq_s32` instructions [src/ggml-bitnet-mad.cpp:338-342]().
- **LoongArch ASX:** Implements vector permutation and reduction routines via `__lasx_xvpermi_q` and `hsum_i32_8` [src/ggml-bitnet-mad.cpp:27-48]().

Sources: [src/ggml-bitnet-mad.cpp:11-49](), [include/gemm-config.h:1-35]()

---

# Page: Model Conversion Pipeline

# Model Conversion Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/convert-helper-bitnet.py](utils/convert-helper-bitnet.py)
- [utils/convert-hf-to-gguf-bitnet.py](utils/convert-hf-to-gguf-bitnet.py)
- [utils/convert-ms-to-gguf-bitnet.py](utils/convert-ms-to-gguf-bitnet.py)
- [utils/convert.py](utils/convert.py)
- [utils/preprocess-huggingface-bitnet.py](utils/preprocess-huggingface-bitnet.py)

</details>



This page describes the conversion paths evidenced by the supplied source excerpts: checkpoint preprocessing, loading model tensors, writing GGUF metadata, and the helper’s F32-to-I2_S workflow. The excerpts do not include the full converter implementations, so details such as TL1/TL2 packing, command-line behavior of the HuggingFace converter, and kernel-config lookup are not specified here.

Sources: [utils/convert-hf-to-gguf-bitnet.py:48-64](), [utils/convert-helper-bitnet.py:35-45](), [utils/preprocess-huggingface-bitnet.py:5-33]()

## Conversion Overview

`utils/convert-hf-to-gguf-bitnet.py` defines a `Model` abstraction that detects whether model parts are safetensors or PyTorch `.bin` files, loads model configuration, initializes a `GGUFWriter`, and creates a GGUF tensor-name map. Its `get_tensors()` method yields tensors from model parts; `set_gguf_parameters()` writes model metadata. [utils/convert-hf-to-gguf-bitnet.py:48-64]()

A separate helper script, `utils/convert-helper-bitnet.py`, orchestrates a preprocessing-and-quantization path: it backs up `model.safetensors`, invokes `preprocess-huggingface-bitnet.py`, converts the resulting model to F32 GGUF with `convert-ms-to-gguf-bitnet.py`, and invokes `llama-quantize` to produce I2_S GGUF. [utils/convert-helper-bitnet.py:35-45](), [utils/convert-helper-bitnet.py:61-97]()

The shown sources establish this helper workflow, but do not establish a complete set of supported direct conversion paths for TL1 or TL2.

**Helper conversion path: checkpoint to I2_S GGUF**

```mermaid
flowchart LR
    HF["model.safetensors"]
    Backup["model.safetensors.backup"]
    Preprocess["preprocess-huggingface-bitnet.py"]
    Prepared["Preprocessed model.safetensors"]
    Convert["convert-ms-to-gguf-bitnet.py"]
    F32["ggml-model-f32-bitnet.gguf"]
    Quantize["llama-quantize"]
    I2S["ggml-model-i2s-bitnet.gguf"]

    HF --> Backup
    Backup --> Preprocess
    Preprocess --> Prepared
    Prepared --> Convert
    Convert --> F32
    F32 --> Quantize
    Quantize --> I2S
```

Sources: [utils/convert-helper-bitnet.py:35-45](), [utils/convert-helper-bitnet.py:61-97]()

## Conversion Scripts Architecture

The supplied excerpts show two converter files and two scripts used by the helper workflow. Their evidenced roles are summarized below.

| Script or entity | Role shown in the supplied source |
|---|---|
| `Model` | Abstract base class in `convert-hf-to-gguf-bitnet.py`; holds model paths and settings, loads hyperparameters, initializes `GGUFWriter`, and creates a tensor-name map. |
| `get_tensors()` | Iterates model parts and yields named tensors, using `safe_open` for safetensors or `torch.load` for `.bin` files. |
| `set_gguf_parameters()` | Writes model name, layer count, and available architecture and file-type metadata to the GGUF writer. |
| `preprocess-huggingface-bitnet.py` | Reads a safetensors file, applies its weight preprocessing to selected projection tensors, then writes a safetensors output. |
| `convert-ms-to-gguf-bitnet.py` | The helper invokes this script to convert the prepared model directory to an F32 GGUF file. The supplied excerpt identifies its architecture as `BITNET_25`. |
| `convert-helper-bitnet.py` | Coordinates backup, preprocessing, F32 conversion, I2_S quantization, and cleanup/restoration. |

Sources: [utils/convert-hf-to-gguf-bitnet.py:48-64](), [utils/convert-hf-to-gguf-bitnet.py:82-95](), [utils/convert-hf-to-gguf-bitnet.py:116-160](), [utils/convert-ms-to-gguf-bitnet.py:27-47](), [utils/preprocess-huggingface-bitnet.py:11-33](), [utils/convert-helper-bitnet.py:35-45](), [utils/convert-helper-bitnet.py:61-129]()

### Natural-language stages and code entities

This diagram maps the helper’s operational stages to script names, functions, and output filenames visible in the source.

```mermaid
flowchart TB
    Input["Input checkpoint: model.safetensors"]
    Main["convert-helper-bitnet.py: main()"]
    Backup["Backup: model.safetensors.backup"]
    Preprocess["preprocess-huggingface-bitnet.py: quant_model()"]
    Prepared["Preprocessed: model.safetensors"]
    Convert["convert-ms-to-gguf-bitnet.py"]
    F32["Output: ggml-model-f32-bitnet.gguf"]
    Quantize["build/bin/llama-quantize"]
    I2S["Output: ggml-model-i2s-bitnet.gguf"]

    Input --> Main
    Main --> Backup
    Backup --> Preprocess
    Preprocess --> Prepared
    Prepared --> Convert
    Convert --> F32
    F32 --> Quantize
    Quantize --> I2S
```

Sources: [utils/convert-helper-bitnet.py:19-45](), [utils/convert-helper-bitnet.py:61-97](), [utils/preprocess-huggingface-bitnet.py:11-33]()

## Weight Preprocessing and Transformation

`quant_model()` reads all tensors from the input safetensors file and initially copies each tensor into an output dictionary under its existing name. For tensor names containing one of the configured projection-weight substrings—`q_proj.weight`, `k_proj.weight`, `v_proj.weight`, `o_proj.weight`, `gate_proj.weight`, `up_proj.weight`, or `down_proj.weight`—it replaces the copied value with the result of `quant_weight_fp16()`. The output dictionary is saved as a safetensors file. [utils/preprocess-huggingface-bitnet.py:11-33]()

Despite its name, `quant_weight_fp16()` converts the input to `torch.float`, computes a scale from the reciprocal of the mean absolute weight value (with a minimum clamp), rounds and clamps the scaled weights to `[-1, 1]`, and divides by the scale. [utils/preprocess-huggingface-bitnet.py:5-9]()

The shown implementation does not describe TL1/TL2 packing or GGUF tensor encoding. It is a preprocessing operation performed before the helper calls the GGUF converter. [utils/preprocess-huggingface-bitnet.py:5-33](), [utils/convert-helper-bitnet.py:68-87]()

**Preprocessing data flow**

```mermaid
flowchart LR
    Input["Input safetensors"]
    Open["safe_open"]
    Names["Iterate tensor names"]
    Match{"Name contains selected projection weight?"}
    Copy["Copy tensor unchanged"]
    Quant["quant_weight_fp16()"]
    Save["save_file(tensors, output)"]

    Input --> Open
    Open --> Names
    Names --> Match
    Match -->|"No"| Copy
    Match -->|"Yes"| Quant
    Copy --> Save
    Quant --> Save
```

Sources: [utils/preprocess-huggingface-bitnet.py:5-33]()

## GGUF Format Integration

The HuggingFace converter’s `Model` initializer creates a `gguf.GGUFWriter` using the model architecture, output path, endianness, and temporary-file setting. The supplied excerpt also shows `set_gguf_parameters()` writing model name, block count, and available metadata such as context length, embedding length, feed-forward length, head counts, RoPE frequency base, normalization epsilon, expert counts, and file type. [utils/convert-hf-to-gguf-bitnet.py:51-64](), [utils/convert-hf-to-gguf-bitnet.py:116-161]()

The converter maps the `I2_S` GGML quantization type to file-type value `40` before calling `add_file_type()`. The excerpt does not enumerate the GGUF binary layout or all metadata keys as serialized in the final file. [utils/convert-hf-to-gguf-bitnet.py:156-161]()

| Metadata value written | Source used by `set_gguf_parameters()` |
|---|---|
| Model name | Model directory name |
| Block count | Loaded hyperparameters, using supported layer-count key alternatives |
| Context length | `max_position_embeddings` or `n_ctx`, when present |
| Embedding length | `hidden_size` or `n_embd` |
| Feed-forward length | `intermediate_size` or `n_inner`, when present |
| Attention head count | `num_attention_heads` or `n_head` |
| KV head count | `num_key_value_heads`, when present |
| RoPE frequency base | `rope_theta`, when present |
| RMS normalization epsilon | `rms_norm_eps`, when present |
| Layer normalization epsilon | `layer_norm_eps`, `layer_norm_epsilon`, or `norm_epsilon`, when present |
| Expert counts | `num_local_experts` and `num_experts_per_tok`, when present |
| File type | `ftype`, with the shown `I2_S` special case |

Sources: [utils/convert-hf-to-gguf-bitnet.py:71-77](), [utils/convert-hf-to-gguf-bitnet.py:116-161]()

### Tensor loading and name mapping

`get_tensors()` processes each model part in `part_names`. Safetensors parts are opened with `safe_open(..., framework="pt", device="cpu")`; non-safetensors parts are loaded with `torch.load(..., map_location="cpu", mmap=True, weights_only=True)`. Each tensor is yielded with its original name. [utils/convert-hf-to-gguf-bitnet.py:82-95]()

The `Model` initializer obtains a tensor-name map for the model architecture and block count. `map_tensor_name()` delegates lookup to that map and raises `ValueError` when no mapped name is found. [utils/convert-hf-to-gguf-bitnet.py:61-64](), [utils/convert-hf-to-gguf-bitnet.py:110-114]()

**Natural-language tensor flow mapped to code entities**

```mermaid
flowchart LR
    Parts["Model parts: part_names"]
    Load["Model.get_tensors()"]
    Safetensors["safetensors.safe_open"]
    TorchLoad["torch.load"]
    Named["Named tensors: name, data"]
    Map["Model.map_tensor_name()"]
    TensorMap["self.tensor_map"]
    Writer["self.gguf_writer"]

    Parts --> Load
    Load --> Safetensors
    Load --> TorchLoad
    Safetensors --> Named
    TorchLoad --> Named
    Named --> Map
    Map --> TensorMap
    TensorMap --> Writer
```

Sources: [utils/convert-hf-to-gguf-bitnet.py:61-64](), [utils/convert-hf-to-gguf-bitnet.py:82-95](), [utils/convert-hf-to-gguf-bitnet.py:110-114]()

## Vocabulary and Tokenizer Conversion

The supplied HuggingFace converter excerpt imports `LlamaHfVocab` and `permute` from `convert`, and `Model.set_vocab()` calls `_set_vocab_gpt2()`. The implementations of `_set_vocab_gpt2()` and other vocabulary-handling routines are not included in the supplied excerpt, so this page does not infer tokenizer detection rules or the vocabulary metadata written to GGUF. [utils/convert-hf-to-gguf-bitnet.py:29-29](), [utils/convert-hf-to-gguf-bitnet.py:79-81]()

Sources: [utils/convert-hf-to-gguf-bitnet.py:29-29](), [utils/convert-hf-to-gguf-bitnet.py:79-81]()

## Integration with Setup Process

The supplied content does not include `setup_env.py`. The documented orchestration path below is therefore the one implemented in `convert-helper-bitnet.py`: it validates required files, backs up the input checkpoint, runs preprocessing, invokes the Microsoft converter for F32 GGUF, and runs `llama-quantize` for I2_S. [utils/convert-helper-bitnet.py:32-59](), [utils/convert-helper-bitnet.py:61-97]()

The helper uses these paths and arguments:

| Stage | Script or binary | Output or relevant arguments |
|---|---|---|
| Preprocess | `preprocess-huggingface-bitnet.py` | Input backup and output `model.safetensors` |
| Convert to F32 GGUF | `convert-ms-to-gguf-bitnet.py` | Model directory, `--vocab-type bpe`, `--outtype f32`, `--concurrency 1`, and `--outfile` |
| Quantize to I2_S | `build/bin/llama-quantize` | F32 GGUF, I2_S output, `I2_S`, and `1` |

Sources: [utils/convert-helper-bitnet.py:35-45](), [utils/convert-helper-bitnet.py:68-97]()

## Kernel Configuration Integration

The supplied excerpts do not show a kernel-configuration lookup or TL1/TL2 weight-packing implementation in the HuggingFace converter. This section therefore makes no claims about configuration filenames, parameter names, or fallback behavior. The visible Microsoft converter excerpt identifies `ARCH` as `gguf.MODEL_ARCH.BITNET_25`, but does not show its conversion or kernel-configuration logic. [utils/convert-ms-to-gguf-bitnet.py:43-47]()

Sources: [utils/convert-ms-to-gguf-bitnet.py:43-47]()

## Error Handling and Validation

The helper validates that the model directory, preprocessing script, conversion script, quantizer binary, and expected `model.safetensors` input exist before starting the conversion. It wraps the operation in exception handling and performs cleanup and checkpoint restoration in a `finally` block. [utils/convert-helper-bitnet.py:25-59](), [utils/convert-helper-bitnet.py:61-131]()

The HuggingFace converter’s visible methods raise `KeyError` when required hyperparameters are absent and `ValueError` when a tensor name cannot be mapped. `match_model_tensor_name()` returns `False` for tensor keys not included in the architecture’s registered tensor set or for incompatible block-ID cases. [utils/convert-hf-to-gguf-bitnet.py:71-77](), [utils/convert-hf-to-gguf-bitnet.py:97-114]()

| Validation or failure behavior | Source behavior |
|---|---|
| Missing model directory or required input/script/binary | Helper prints an error and exits. |
| Preprocessing or conversion command failure | `run_command()` reports the failed command and re-raises `CalledProcessError`. |
| Missing required hyperparameter | `find_hparam()` raises `KeyError`, unless the lookup is optional. |
| Unmapped tensor name | `map_tensor_name()` raises `ValueError`. |
| Failure during helper workflow | Helper reports the exception, then attempts cleanup and restoration. |

Sources: [utils/convert-helper-bitnet.py:9-17](), [utils/convert-helper-bitnet.py:25-59](), [utils/convert-helper-bitnet.py:101-131](), [utils/convert-hf-to-gguf-bitnet.py:71-77](), [utils/convert-hf-to-gguf-bitnet.py:110-114]()

## Microsoft Checkpoint Support

The supplied excerpt from `convert-ms-to-gguf-bitnet.py` identifies the GGUF architecture as `BITNET_25`, sets a default concurrency value, and defines data-type abstractions including F16, F32, BF16, I2, and Q8_0. It also defines a Python Q8_0 quantizer that operates on blocks of 32 float32 values. The excerpt does not show enough of the converter to establish its checkpoint-layout handling or complete weight-preprocessing algorithm. [utils/convert-ms-to-gguf-bitnet.py:43-47](), [utils/convert-ms-to-gguf-bitnet.py:57-108](), [utils/convert-ms-to-gguf-bitnet.py:148-170]()

**Visible Microsoft converter data-type entities**

```mermaid
flowchart TB
    Source["Safetensors data types"]
    Types["SAFETENSORS_DATA_TYPES"]
    F16["DT_F16"]
    F32["DT_F32"]
    BF16["DT_BF16"]
    I32["DT_I32"]
    Q8["DT_Q8_0"]
    Quantizer["Q8_0QuantizedDataType.quantize()"]
    Block["Blocks of 32 float32 elements"]

    Source --> Types
    Types --> F16
    Types --> F32
    Types --> BF16
    Types --> I32
    Q8 --> Quantizer
    Quantizer --> Block
```

Sources: [utils/convert-ms-to-gguf-bitnet.py:72-76](), [utils/convert-ms-to-gguf-bitnet.py:92-108](), [utils/convert-ms-to-gguf-bitnet.py:148-170]()

## Performance Considerations

The HuggingFace converter supports two input-loading branches in `get_tensors()`: safetensors are opened on CPU with `safe_open`, while `.bin` parts are loaded with `torch.load` using CPU mapping, memory mapping, and `weights_only=True`. The supplied excerpts do not provide conversion benchmarks or sufficient evidence to describe parallel tensor processing or peak-memory behavior. [utils/convert-hf-to-gguf-bitnet.py:82-95]()

The Microsoft converter excerpt defines `DEFAULT_CONCURRENCY = 16`; the helper explicitly passes `--concurrency 1` when invoking it. The supplied excerpt does not show how that option is consumed, so no throughput or scaling behavior is asserted here. [utils/convert-ms-to-gguf-bitnet.py:43-47](), [utils/convert-helper-bitnet.py:77-87]()

Sources: [utils/convert-hf-to-gguf-bitnet.py:82-95](), [utils/convert-ms-to-gguf-bitnet.py:43-47](), [utils/convert-helper-bitnet.py:77-87]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/README.md](src/README.md)
- [utils/test_gemm_kernel.sh](utils/test_gemm_kernel.sh)
- [utils/tune_gemm_config.py](utils/tune_gemm_config.py)

</details>



## Purpose and scope

This page is a high-level entry point for advanced BitNet.cpp workflows: tuning GEMM performance, changing kernel configuration, handling manual model conversion, and quantizing embeddings. It links to focused guides rather than documenting each procedure in depth. The CPU inference optimization notes describe configurable tiling and parallelism, I2_S GEMM/GEMV, and embedding quantization as related optimization areas. [src/README.md:3-17]()

Sources: [src/README.md:3-17]()

## Advanced workflow map

The advanced topics connect configuration choices to measurement and model preparation: tune kernel settings for the target workload, benchmark the resulting kernel, and consider embedding quantization as a separate memory and performance trade-off. [src/README.md:13-17] [utils/tune_gemm_config.py:37-64] [utils/test_gemm_kernel.sh:1-3]()

**Diagram: Advanced usage concepts and code entities**

```mermaid
flowchart LR
    Tuning["Performance tuning"] --> GemmTuner["GemmTuner"]
    GemmTuner --> Config["include/gemm-config.h"]
    Config --> Kernel["ggml_gemm_i2_i8_s"]
    Kernel --> Bench["test_gemm_kernel.sh"]
    Conversion["Manual model conversion"] --> ConversionGuide["Manual Model Conversion"]
    Embeddings["Embedding quantization"] --> Q6K["Q6_K"]
    Q6K --> Setup["setup_env.py --quant-embd"]
```

Sources: [utils/tune_gemm_config.py:18-24] [utils/test_gemm_kernel.sh:1-3] [utils/test_gemm_kernel.sh:130-173] [src/README.md:23-45]()

**Diagram: Natural-language goals mapped to implementation entities**

```mermaid
flowchart TD
    GoalTune["Find throughput configuration"] --> Tuner["GemmTuner.run_tuning"]
    Tuner --> Parameters["ROW_BLOCK_SIZE / COL_BLOCK_SIZE / PARALLEL_SIZE"]
    Parameters --> Header["include/gemm-config.h"]
    GoalBenchmark["Measure GEMM kernel"] --> Script["utils/test_gemm_kernel.sh"]
    Script --> Kernel["ggml_gemm_i2_i8_s"]
    GoalQuantize["Reduce embedding footprint"] --> Flag["setup_env.py --quant-embd"]
    Flag --> Format["Q6_K"]
```

Sources: [utils/tune_gemm_config.py:175-188] [utils/tune_gemm_config.py:37-50] [utils/test_gemm_kernel.sh:94-120] [utils/test_gemm_kernel.sh:130-173] [src/README.md:33-45]()

## 5.1 Performance Tuning Guide

`utils/tune_gemm_config.py` provides the `GemmTuner` workflow for trying `ACT_PARALLEL`, `ROW_BLOCK_SIZE`, `COL_BLOCK_SIZE`, and `PARALLEL_SIZE` configurations. It rebuilds the `llama-bench` target, runs a prompt-processing benchmark, parses throughput, and can save results for comparison. [utils/tune_gemm_config.py:18-25] [utils/tune_gemm_config.py:37-64] [utils/tune_gemm_config.py:110-173] [utils/tune_gemm_config.py:175-188]()

`utils/test_gemm_kernel.sh` is a separate kernel benchmark path with options for iteration count, CSV output, and skipping the build. Use the child guide for the tuning workflow, benchmark setup, and interpretation of results. For details, see [Performance Tuning Guide](#5.1). [utils/test_gemm_kernel.sh:14-37] [utils/test_gemm_kernel.sh:40-82] [utils/test_gemm_kernel.sh:94-120]()

Sources: [utils/tune_gemm_config.py:18-25] [utils/tune_gemm_config.py:37-64] [utils/tune_gemm_config.py:110-188] [utils/test_gemm_kernel.sh:14-37] [utils/test_gemm_kernel.sh:40-120]()

## 5.2 Custom Kernel Configuration

The CPU optimization notes identify `include/gemm-config.h` as the place to configure GEMM/GEMV behavior, including `ROW_BLOCK_SIZE`, `COL_BLOCK_SIZE`, and `PARALLEL_SIZE`. They also describe weight and activation parallelism; activation parallelism is the stated default for the I2_S kernel. [src/README.md:21-31] [src/README.md:50-58]()

Tuning scripts can generate candidate values for these settings, while direct edits support manual experimentation. The child page covers manual configuration, `preset_kernels`, and architecture-specific considerations. For details, see [Custom Kernel Configuration](#5.2). [utils/tune_gemm_config.py:37-50] [src/README.md:87-111]()

Sources: [src/README.md:21-31] [src/README.md:50-58] [src/README.md:87-111] [utils/tune_gemm_config.py:37-50]()

## 5.3 Manual Model Conversion

Manual conversion is a separate workflow from kernel tuning: it concerns preparing model artifacts for BitNet.cpp, rather than changing runtime kernel parameters. The child page covers the conversion tools and dummy model generation named in the advanced-usage scope. For details, see [Manual Model Conversion](#5.3).

Sources: [src/README.md:19-31]()

## 5.4 Embedding Quantization

Embedding quantization is an optional optimization alongside GEMM/GEMV tuning. The CPU optimization notes describe Q6_K embedding quantization and show both a `setup_env.py --quant-embd` route and a manual `llama-quantize` route. They recommend Q6_K based on the stated balance of memory footprint, perplexity preservation, and inference speed. [src/README.md:16-17] [src/README.md:33-46] [src/README.md:113-148]()

The child guide provides the detailed usage and quality/performance discussion, including `quantize_embeddings.py`. For details, see [Embedding Quantization](#5.4). [src/README.md:113-148]()

Sources: [src/README.md:16-17] [src/README.md:33-46] [src/README.md:113-148]()

---

# Page: Performance Tuning Guide

# Performance Tuning Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/gemm-config.h](include/gemm-config.h)
- [src/assets/embedding_throughput.png](src/assets/embedding_throughput.png)
- [src/assets/fine_tuning_result.png](src/assets/fine_tuning_result.png)
- [utils/test_gemm_kernel.sh](utils/test_gemm_kernel.sh)
- [utils/tune_gemm_config.py](utils/tune_gemm_config.py)

</details>



## Purpose and scope

This guide describes two ways to evaluate GEMM performance for a target CPU: `utils/tune_gemm_config.py`, which changes GEMM parameters, rebuilds `llama-bench`, and measures prompt-processing throughput; and `utils/test_gemm_kernel.sh`, which builds a standalone benchmark for `ggml_gemm_i2_i8_s`. The provided script contents establish these workflows and the configuration fields they use; they do not establish tuning results for particular hardware. [utils/tune_gemm_config.py:1-6]()[utils/test_gemm_kernel.sh:1-3]()

Sources: [utils/tune_gemm_config.py:1-6](), [utils/test_gemm_kernel.sh:1-3]()

## Configuration parameters

`include/gemm-config.h` defines `ACT_PARALLEL`, `ROW_BLOCK_SIZE`, `COL_BLOCK_SIZE`, and `PARALLEL_SIZE`. Its default configuration enables `ACT_PARALLEL` and selects block sizes conditionally: AVX-family builds use row/column/parallel values `4/128/4`; ARM NEON with DOTPROD uses `8/256/8`; and ARM NEON without DOTPROD uses `8/256/4`. These are conditional defaults in the header, not benchmark-derived guarantees for every CPU. [include/gemm-config.h:1-34]()

The tuning script writes these same four configuration values into the configured header. When `act_parallel` is false, it omits the `ACT_PARALLEL` define and writes only the three numeric parameters. [utils/tune_gemm_config.py:37-50]()

| Setting | What the provided code shows |
|---|---|
| `ACT_PARALLEL` | A compile-time flag; the tuner can include or omit its define. [include/gemm-config.h:1-3]()[utils/tune_gemm_config.py:37-50]() |
| `ROW_BLOCK_SIZE` | A numeric block parameter written by the tuner and consumed by the standalone benchmark. [utils/tune_gemm_config.py:45-50]()[utils/test_gemm_kernel.sh:136-145]() |
| `COL_BLOCK_SIZE` | A numeric block parameter written by the tuner and consumed by the standalone benchmark. [utils/tune_gemm_config.py:45-50]()[utils/test_gemm_kernel.sh:136-162]() |
| `PARALLEL_SIZE` | A numeric configuration parameter written by the tuner and defined in the default header. [include/gemm-config.h:4-10]()[utils/tune_gemm_config.py:45-50]() |

Sources: [include/gemm-config.h:1-34](), [utils/tune_gemm_config.py:37-50](), [utils/test_gemm_kernel.sh:136-173]()

## Automated tuning workflow

`GemmTuner` stores the configuration-header path, model path, thread count, a timestamped backup path, a build directory of `../build`, and a list for results. Its `backup_config` and `restore_config` methods copy the header to and from the backup path. [utils/tune_gemm_config.py:18-35]()

For each configuration, `test_configuration` generates a configuration header, rebuilds the `llama-bench` target, runs the benchmark, parses the output, and appends successfully parsed metrics to `results`. The benchmark command uses the selected model, `-p 128`, `-n 0`, the configured thread count, and `-ngl 0`; it has a 300-second timeout. [utils/tune_gemm_config.py:110-151]()[utils/tune_gemm_config.py:52-91]()

The parser searches for a `pp128` result row and extracts the throughput and standard deviation. `find_best_config` selects the recorded result with the highest `pp_throughput`, while `save_results` writes the collected records to CSV. [utils/tune_gemm_config.py:93-108]()[utils/tune_gemm_config.py:153-173]()

**Diagram: `GemmTuner` workflow and code entities**

```mermaid
flowchart TD
    A["GemmTuner.__init__"] --> B["GemmTuner.backup_config"]
    B --> C["GemmTuner.run_tuning"]
    C --> D["GemmTuner.test_configuration"]
    D --> E["GemmTuner.generate_config"]
    E --> F["GemmTuner.rebuild_project"]
    F --> G["GemmTuner.run_benchmark"]
    G --> H["GemmTuner.parse_throughput"]
    H --> I["GemmTuner.results"]
    I --> J["GemmTuner.find_best_config"]
    I --> K["GemmTuner.save_results"]
    C --> L["GemmTuner.restore_config"]
```

Sources: [utils/tune_gemm_config.py:18-35](), [utils/tune_gemm_config.py:37-108](), [utils/tune_gemm_config.py:110-190]()

## Using `tune_gemm_config.py`

The visible implementation defines `GemmTuner(config_path, model_path, threads=16)`. It uses the supplied paths and thread count to prepare the benchmark, and its build directory is set to `../build`. The supplied file excerpt does not include the command-line argument parser or the remainder of `run_tuning`; therefore, this guide does not specify CLI flags, preset search spaces, interactive prompts, or what happens after the loop completes. [utils/tune_gemm_config.py:18-25]()

At the method level, a tuning run should be understood as a sequence of candidate configurations passed to `test_configuration`. That method returns `None` if rebuilding fails, benchmarking fails, or throughput parsing fails; successful measurements are recorded with the configuration fields and `pp_throughput` / `pp_std_dev`. [utils/tune_gemm_config.py:110-151]()

The measured workload is specifically `pp128`: the benchmark invocation uses 128 prompt tokens and zero generation tokens. It is therefore not, by itself, a measurement of token-generation throughput or a guarantee of performance for different prompt lengths, models, or thread counts. [utils/tune_gemm_config.py:66-91]()

Sources: [utils/tune_gemm_config.py:18-25](), [utils/tune_gemm_config.py:66-91](), [utils/tune_gemm_config.py:110-151]()

## Understanding tuning results

`save_results` writes a CSV header containing `config_name`, `act_parallel`, `row_block_size`, `col_block_size`, `parallel_size`, `pp_throughput`, and `pp_std_dev`, followed by the collected result records. `find_best_config` ranks recorded results by `pp_throughput`; it does not use the standard deviation as a tie-breaker in the visible implementation. [utils/tune_gemm_config.py:153-173]()

Interpret results in the context of the tested setup: the model path and thread count are supplied to `GemmTuner`, and the benchmark uses the fixed `pp128` invocation. Compare candidates under consistent conditions, and treat the reported standard deviation as useful context for throughput measurements rather than as a separate optimization target in the implemented selection method. [utils/tune_gemm_config.py:18-25]()[utils/tune_gemm_config.py:66-91]()[utils/tune_gemm_config.py:93-108]()[utils/tune_gemm_config.py:166-173]()

Sources: [utils/tune_gemm_config.py:18-25](), [utils/tune_gemm_config.py:66-108](), [utils/tune_gemm_config.py:153-173]()

## Manual kernel testing

`utils/test_gemm_kernel.sh` is a separate benchmark path. It accepts an output CSV path, iteration count, and skip-build option; its defaults are `../build`, 1000 iterations, an empty output override, and building enabled. When no output path is supplied, it chooses `stats/gemm_kernel_test_noparal.csv` relative to the script directory, creates the output directory, and resolves the output path to an absolute path. [utils/test_gemm_kernel.sh:5-12]()[utils/test_gemm_kernel.sh:14-38]()[utils/test_gemm_kernel.sh:40-82]()

Unless `--skip-build` is set, the script selects `${CXX}` or defaults to `g++`, creates its build directory, and writes a temporary C++ benchmark source file there. The generated source includes `include/gemm-config.h` and declares `ggml_vec_dot_i2_i8_s`, which the standalone `ggml_gemm_i2_i8_s` benchmark calls. [utils/test_gemm_kernel.sh:94-135]()

This script does not follow the same measurement path as `GemmTuner`: it directly benchmarks a kernel using generated test data and configurable matrix dimensions, while `GemmTuner` rebuilds and invokes `llama-bench` with a model. Use the kernel script to inspect kernel-level behavior and the tuner to compare configurations in the `llama-bench` workload described above. [utils/test_gemm_kernel.sh:107-137]()[utils/tune_gemm_config.py:52-91]()

**Diagram: Natural-language benchmark paths mapped to code entities**

```mermaid
flowchart LR
    A["Tune configuration for a model"] --> B["GemmTuner.test_configuration"]
    B --> C["GemmTuner.generate_config"]
    C --> D["include/gemm-config.h"]
    B --> E["GemmTuner.rebuild_project"]
    E --> F["llama-bench"]
    B --> G["GemmTuner.run_benchmark"]
    G --> H["pp128 output"]
    H --> I["GemmTuner.parse_throughput"]
    I --> J["GemmTuner.find_best_config"]
    K["Isolate GEMM kernel behavior"] --> L["utils/test_gemm_kernel.sh"]
    L --> M["test_gemm_kernel_temp.cpp"]
    M --> N["ggml_gemm_i2_i8_s"]
    N --> O["ggml_vec_dot_i2_i8_s"]
    M --> P["include/gemm-config.h"]
```

Sources: [utils/tune_gemm_config.py:37-108](), [utils/tune_gemm_config.py:110-173](), [utils/test_gemm_kernel.sh:94-137]()

## Kernel benchmark data flow

The standalone source describes `n` as the embedding dimension, `r` as the number of rows in matrix `Y`, and `c` as the number of columns in matrix `X`; it states that `n` must be divisible by four. Its `BenchmarkConfig` contains `n`, `nr`, `nc`, `iterations`, and `warmup`. [utils/test_gemm_kernel.sh:107-120]()[utils/test_gemm_kernel.sh:199-206]()

The benchmark’s `ggml_gemm_i2_i8_s` uses `ROW_BLOCK_SIZE` and `COL_BLOCK_SIZE` to traverse the matrix tiles. With `ACT_PARALLEL` defined, it iterates over column blocks then row blocks and calls `ggml_vec_dot_i2_i8_s` for each column with the current row tile. Without the define, it iterates over row blocks then column blocks and calls the dot-product function for each row with the current column tile. [utils/test_gemm_kernel.sh:136-173]()

**Diagram: Standalone kernel data flow and code entities**

```mermaid
flowchart TD
    A["BenchmarkConfig: n, nr, nc, iterations, warmup"] --> B["init_matrix_i2"]
    A --> C["init_matrix_i8"]
    B --> D["vx: packed I2 values"]
    C --> E["vy: I8 values"]
    D --> F["ggml_gemm_i2_i8_s"]
    E --> F
    G["include/gemm-config.h"] --> F
    F --> H["ACT_PARALLEL tile traversal"]
    H --> I["ggml_vec_dot_i2_i8_s"]
    F --> J["non-ACT_PARALLEL tile traversal"]
    J --> I
```

Sources: [utils/test_gemm_kernel.sh:130-173](), [utils/test_gemm_kernel.sh:182-206]()

The generated source initializes I2 data as four 2-bit values per byte and initializes I8 data as signed 8-bit values. The standalone benchmark declares `get_time_ns` using a monotonic clock, and its `BenchmarkConfig` records iteration and warmup counts. [utils/test_gemm_kernel.sh:175-206]()

Sources: [utils/test_gemm_kernel.sh:175-206]()

## Practical tuning procedure

1. **Choose the measurement path.** Use `tune_gemm_config.py` when comparing configurations through `llama-bench` on a model; use `test_gemm_kernel.sh` for the standalone `ggml_gemm_i2_i8_s` benchmark. [utils/tune_gemm_config.py:66-91]()[utils/test_gemm_kernel.sh:94-137]()
2. **Keep conditions consistent.** For `GemmTuner`, keep the model and thread count fixed while comparing candidates; its benchmark command fixes the prompt and generation lengths. [utils/tune_gemm_config.py:18-25]()[utils/tune_gemm_config.py:66-91]()
3. **Record the measurements.** The tuner’s CSV contains the configuration and `pp128` throughput fields; the kernel script provides output-path and iteration controls. [utils/tune_gemm_config.py:153-164]()[utils/test_gemm_kernel.sh:14-23]()
4. **Apply conclusions cautiously.** The supplied excerpts do not establish an optimal configuration for any specific processor or workload. Confirm that a candidate is appropriate for the intended deployment before relying on it. [include/gemm-config.h:1-34]()[utils/tune_gemm_config.py:66-91]()

Sources: [include/gemm-config.h:1-34](), [utils/tune_gemm_config.py:18-25](), [utils/tune_gemm_config.py:66-91](), [utils/tune_gemm_config.py:153-164](), [utils/test_gemm_kernel.sh:14-23](), [utils/test_gemm_kernel.sh:94-137]()

---

# Page: Custom Kernel Configuration

# Custom Kernel Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bitnet-lut-kernels.h](include/bitnet-lut-kernels.h)
- [include/gemm-config.h](include/gemm-config.h)
- [include/kernel_config.ini](include/kernel_config.ini)
- [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h](preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h)
- [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini](preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini)
- [src/assets/embedding_throughput.png](src/assets/embedding_throughput.png)
- [src/assets/fine_tuning_result.png](src/assets/fine_tuning_result.png)

</details>



## Purpose and scope

This page describes the kernel configuration that can be verified from the available source: the architecture-dependent compile-time parameters in `include/gemm-config.h`, the matrix-block settings in the supplied INI files, and the ARM TL1 preset header. The supplied files do not show the code that selects or applies presets, so this page distinguishes the configuration artifacts from any workflow that would consume them.

Sources: [include/gemm-config.h:1-34](), [include/kernel_config.ini:1-20](), [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:1-24]()

## Overview

`include/gemm-config.h` defines `ACT_PARALLEL`, `ROW_BLOCK_SIZE`, `COL_BLOCK_SIZE`, and `PARALLEL_SIZE`. Its preprocessor branches select block-size defaults according to x86 SIMD macros, ARM NEON, and—on ARM—whether `__ARM_FEATURE_DOTPROD` is defined. The file sets `ACT_PARALLEL` at the top, so the activation-parallel branch is selected when one of the recognized architecture branches is active. [include/gemm-config.h:1-34]()

The INI files contain dimension-specific entries named `Kernels_0`, `Kernels_1`, and `Kernels_2`, with `m`, `k`, `bm`, `bk`, and `bmm` values. The supplied files show different settings for the general `include/kernel_config.ini` and the TL1 preset for `bitnet_b1_58-3B`. [include/kernel_config.ini:1-20](), [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20]()

These are distinct configuration artifacts: `gemm-config.h` contains compile-time architecture branches, while the INI files contain named matrix-dimension and block-size records. The supplied files do not establish how the INI entries are loaded or how a preset is installed. [include/gemm-config.h:1-34](), [include/kernel_config.ini:1-20](), [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20]()

Sources: [include/gemm-config.h:1-34](), [include/kernel_config.ini:1-20](), [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20]()

## Configuration Files

### `gemm-config.h`

The header defines the following parameters:

| Macro | Purpose indicated by its name | Defined values in the supplied header |
|---|---|---|
| `ACT_PARALLEL` | Selects the activation-parallel conditional branch | Defined unconditionally at the top of the file |
| `ROW_BLOCK_SIZE` | Row block size | `4`, `8`, `64`, or `128`, depending on branch |
| `COL_BLOCK_SIZE` | Column block size | `16`, `32`, `128`, or `256`, depending on branch |
| `PARALLEL_SIZE` | Parallel-size setting | `2`, `4`, or `8`, depending on branch |

The header’s exact branch structure is summarized below. The diagram represents the preprocessor conditions and values present in the file; it does not imply runtime hardware detection. [include/gemm-config.h:1-34]()

**Diagram: `gemm-config.h` architecture branches**

```mermaid
flowchart TD
    Start["Compile preprocessing"] --> X86{"Any of __AVX__, __AVX2__, __AVX512F__, __SSSE3__?"}
    X86 -->|"Yes"| X86Act["ACT_PARALLEL defined: ROW_BLOCK_SIZE=4, COL_BLOCK_SIZE=128, PARALLEL_SIZE=4"]
    X86 -->|"No"| Neon{"__ARM_NEON defined?"}
    Neon -->|"No"| NoBranch["No further parameter definitions shown"]
    Neon -->|"Yes"| Dot{"__ARM_FEATURE_DOTPROD defined?"}
    Dot -->|"Yes"| ArmDot["ACT_PARALLEL defined: ROW_BLOCK_SIZE=8, COL_BLOCK_SIZE=256, PARALLEL_SIZE=8"]
    Dot -->|"Yes, ACT_PARALLEL absent"| ArmDotWeight["ROW_BLOCK_SIZE=64, COL_BLOCK_SIZE=16, PARALLEL_SIZE=2"]
    Dot -->|"No"| ArmNeon["ACT_PARALLEL defined: ROW_BLOCK_SIZE=8, COL_BLOCK_SIZE=256, PARALLEL_SIZE=4"]
    Dot -->|"No, ACT_PARALLEL absent"| ArmNeonWeight["ROW_BLOCK_SIZE=128, COL_BLOCK_SIZE=32, PARALLEL_SIZE=4"]
    X86 -->|"Yes, ACT_PARALLEL absent"| X86Weight["ROW_BLOCK_SIZE=128, COL_BLOCK_SIZE=32, PARALLEL_SIZE=8"]
```

Sources: [include/gemm-config.h:1-34]()

Because `ACT_PARALLEL` is defined on line 1, the activation-parallel values are the applicable branches under the listed x86 or ARM conditions in the supplied header. The alternative values remain in the source but require `ACT_PARALLEL` not to be defined. [include/gemm-config.h:1-34]()

Sources: [include/gemm-config.h:1-34]()

### `kernel_config.ini`

The supplied `include/kernel_config.ini` contains three records. Each record pairs `m` and `k` dimensions with `bm`, `bk`, and `bmm` settings. The source provides these literal values; it does not define the fields’ consumer or prescribe a general interpretation beyond their names. [include/kernel_config.ini:1-20]()

| Section | `m` | `k` | `bm` | `bk` | `bmm` |
|---|---:|---:|---:|---:|---:|
| `Kernels_0` | 3200 | 8640 | 160 | 96 | 32 |
| `Kernels_1` | 3200 | 3200 | 320 | 96 | 32 |
| `Kernels_2` | 8640 | 3200 | 320 | 96 | 32 |

Sources: [include/kernel_config.ini:1-20]()

The `bitnet_b1_58-3B` TL1 preset contains the same three dimension pairs but different block settings for some records. For example, `Kernels_0` has `bk = 64` rather than `96`, and `Kernels_1` has `bk = 128` and `bmm = 64`. [include/kernel_config.ini:1-20](), [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20]()

Sources: [include/kernel_config.ini:1-20](), [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20]()

**Diagram: INI records mapped to their configuration files**

```mermaid
flowchart LR
    General["include/kernel_config.ini"] --> G0["Kernels_0: m=3200, k=8640, bm=160, bk=96, bmm=32"]
    General --> G1["Kernels_1: m=3200, k=3200, bm=320, bk=96, bmm=32"]
    General --> G2["Kernels_2: m=8640, k=3200, bm=320, bk=96, bmm=32"]
    Preset["preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini"] --> P0["Kernels_0: m=3200, k=8640, bm=160, bk=64, bmm=32"]
    Preset --> P1["Kernels_1: m=3200, k=3200, bm=320, bk=128, bmm=64"]
    Preset --> P2["Kernels_2: m=8640, k=3200, bm=320, bk=64, bmm=32"]
```

Sources: [include/kernel_config.ini:1-20](), [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20]()

## Configuration Parameters

### Block-size parameters

`ROW_BLOCK_SIZE`, `COL_BLOCK_SIZE`, and `PARALLEL_SIZE` are preprocessor macros whose values are selected in `gemm-config.h`. The header does not provide further declarations of their units or describe their downstream use in the supplied lines. For manual edits, preserve the conditional structure if the desired values are intended to vary by architecture or parallelism branch. [include/gemm-config.h:1-34]()

The INI fields `bm`, `bk`, and `bmm` are separately recorded alongside `m` and `k`. Their values differ between the general configuration and the supplied TL1 preset, so copying a preset’s INI contents changes those recorded settings. [include/kernel_config.ini:1-20](), [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20]()

Sources: [include/gemm-config.h:1-34](), [include/kernel_config.ini:1-20](), [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20]()

### Parallelism modes

`ACT_PARALLEL` controls which nested branch is selected in `gemm-config.h`. With the macro defined—as it is in the supplied file—the x86 branch uses `ROW_BLOCK_SIZE = 4`, `COL_BLOCK_SIZE = 128`, and `PARALLEL_SIZE = 4`; the ARM branches use `ROW_BLOCK_SIZE = 8` and `COL_BLOCK_SIZE = 256`, with `PARALLEL_SIZE` set to `8` when `__ARM_FEATURE_DOTPROD` is defined and `4` otherwise. [include/gemm-config.h:1-27]()

If `ACT_PARALLEL` is not defined, the header provides alternative values for the recognized branches: x86 uses `128, 32, 8`; ARM with DOTPROD uses `64, 16, 2`; and ARM without DOTPROD uses `128, 32, 4`, in the order row block, column block, and parallel size. [include/gemm-config.h:7-32]()

Sources: [include/gemm-config.h:1-32]()

**Diagram: Macro branch to configuration values**

```mermaid
flowchart TD
    Macro["ACT_PARALLEL"] --> X86Branch["x86 macro branch"]
    Macro --> ArmBranch["__ARM_NEON branch"]
    X86Branch --> X86Yes["Defined: 4, 128, 4"]
    X86Branch --> X86No["Not defined: 128, 32, 8"]
    ArmBranch --> DotBranch["__ARM_FEATURE_DOTPROD"]
    DotBranch --> DotYes["Defined; ACT_PARALLEL defined: 8, 256, 8"]
    DotBranch --> DotNo["Defined; ACT_PARALLEL absent: 64, 16, 2"]
    DotBranch --> NeonYes["Not defined; ACT_PARALLEL defined: 8, 256, 4"]
    DotBranch --> NeonNo["Not defined; ACT_PARALLEL absent: 128, 32, 4"]
```

In the node labels, each triple is `ROW_BLOCK_SIZE`, `COL_BLOCK_SIZE`, `PARALLEL_SIZE`. The branch conditions and values are from the header. [include/gemm-config.h:1-32]()

Sources: [include/gemm-config.h:1-32]()

## Architecture-Specific Configurations

### x86 SIMD branches

The x86 branch is enabled when any of `__AVX__`, `__AVX2__`, `__AVX512F__`, or `__SSSE3__` is defined. With `ACT_PARALLEL` defined, it sets the block parameters to `4`, `128`, and `4`. If `ACT_PARALLEL` is absent, it sets them to `128`, `32`, and `8`. [include/gemm-config.h:1-11]()

Sources: [include/gemm-config.h:1-11]()

### ARM NEON branches

The ARM branch requires `__ARM_NEON`. It then tests `__ARM_FEATURE_DOTPROD`. With `ACT_PARALLEL` defined, both ARM sub-branches use `ROW_BLOCK_SIZE = 8` and `COL_BLOCK_SIZE = 256`; DOTPROD sets `PARALLEL_SIZE = 8`, while the non-DOTPROD branch sets it to `4`. [include/gemm-config.h:12-27]()

When `ACT_PARALLEL` is absent, the DOTPROD branch uses `64`, `16`, and `2`, while the non-DOTPROD branch uses `128`, `32`, and `4`. [include/gemm-config.h:18-32]()

The supplied TL1 preset header contains an ARM NEON implementation path for `per_tensor_quant` and `lut_ctor`; the former computes a scale from the maximum absolute activation value, and the latter constructs lookup-table data using NEON operations. This is a separate architecture-specific implementation artifact from the macro values in `gemm-config.h`. [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:24-50](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:95-172]()

Sources: [include/gemm-config.h:12-32](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:24-50](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:95-172]()

## Using Preset Kernels

The supplied preset files include a TL1 kernel header under `preset_kernels/Llama3-8B-1.58-100B-tokens/` and a TL1 INI file under `preset_kernels/bitnet_b1_58-3B/`. These artifacts are in different model-named directories and demonstrate that preset kernel code and block-configuration INI files are separate files. The provided contents do not show an automatic preset-selection or installation mechanism. [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:1-24](), [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20]()

Sources: [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:1-24](), [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20]()

### Preset contents and configuration mapping

The `bitnet_b1_58-3B` TL1 INI has three entries with dimensions and block settings. The `Llama3-8B-1.58-100B-tokens` TL1 header is guarded by `GGML_BITNET_ARM_TL1` and contains an ARM NEON implementation path. These supplied files illustrate preset artifacts but do not establish that they belong together or that the code automatically pairs them. [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:1-3](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:24-50]()

**Diagram: Preset artifacts and code entities**

```mermaid
flowchart LR
    ModelConfig["bitnet_b1_58-3B"] --> Ini["kernel_config_tl1.ini"]
    Ini --> Records["Kernels_0, Kernels_1, Kernels_2"]
    ModelHeader["Llama3-8B-1.58-100B-tokens"] --> Header["bitnet-lut-kernels-tl1.h"]
    Header --> Guard["GGML_BITNET_ARM_TL1"]
    Header --> Quant["per_tensor_quant"]
    Header --> Constructor["lut_ctor"]
    Header --> TypeCheck["is_type_supported"]
```

This diagram maps human-readable preset names to the supplied file and symbol names; it does not assert a runtime selection relationship between the two directories. [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:1-3](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:24-50](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:95-181]()

Sources: [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:1-3](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:24-50](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:95-181]()

### TL1 header implementation notes

In the supplied preset header, `per_tensor_quant` has NEON and AVX2 code paths. The NEON path scans values in groups of four and derives a scale from the maximum absolute value; the AVX2 path scans groups of eight and performs the corresponding maximum calculation. [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:24-50]()

`lut_ctor` is templated on `act_k`. Its shown ARM NEON path loads and scales activation values, converts them to integer values, constructs lookup-table vectors, transposes them, and writes results into `qlut`. The same header’s `is_type_supported` returns true for `GGML_TYPE_Q4_0` and `GGML_TYPE_TL1`, and false otherwise. [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:95-172](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:174-181]()

Sources: [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:24-50](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:95-181]()

## Manual Configuration Workflow

### Step 1: Edit `gemm-config.h`

Change the macro definitions or conditional branches in `include/gemm-config.h` to express the desired compile-time settings. The supplied file defines `ACT_PARALLEL` before the architecture tests, so changing that definition affects which nested branch supplies the three block parameters. [include/gemm-config.h:1-34]()

Sources: [include/gemm-config.h:1-34]()

### Step 2: Review the INI records

Edit the `m`, `k`, `bm`, `bk`, and `bmm` entries in the relevant INI file as a coordinated record. The available general and preset files show concrete values but do not include the loader, validation rules, or a mapping from particular layer shapes to section names. [include/kernel_config.ini:1-20](), [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20]()

Sources: [include/kernel_config.ini:1-20](), [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20]()

### Step 3: Verify the selected build configuration

Verify that the build defines the architecture macros expected by the relevant branch and that the intended `ACT_PARALLEL` state is in effect. The supplied header selects values through preprocessor conditions; the available files do not document a build command or test procedure for validating custom values. [include/gemm-config.h:1-34]()

Sources: [include/gemm-config.h:1-34]()

## Code Generation Integration

The supplied materials show configuration headers and INI data, but do not include code-generator scripts, build files, or call sites that connect those files. Consequently, the relationship between `kernel_config.ini`, generated headers, and runtime kernel execution cannot be described from the available source without inferring behavior. [include/gemm-config.h:1-34](), [include/kernel_config.ini:1-20](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:1-3]()

Sources: [include/gemm-config.h:1-34](), [include/kernel_config.ini:1-20](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:1-3]()

### Configuration artifacts and code entities

The following diagram links the configuration names to the code entities visible in the supplied files. It describes the available artifacts, not an unshown execution or code-generation path. [include/gemm-config.h:1-34](), [include/kernel_config.ini:1-20](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:1-3](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:24-50]()

**Diagram: Configuration names to source entities**

```mermaid
flowchart TD
    Config["Manual kernel configuration"] --> Compile["include/gemm-config.h"]
    Compile --> Macro["ACT_PARALLEL"]
    Compile --> Blocks["ROW_BLOCK_SIZE, COL_BLOCK_SIZE, PARALLEL_SIZE"]
    Config --> Dimensions["include/kernel_config.ini"]
    Dimensions --> Sections["Kernels_0, Kernels_1, Kernels_2"]
    Config --> Preset["preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini"]
    Preset --> PresetSections["Kernels_0, Kernels_1, Kernels_2"]
    Config --> TL1["preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h"]
    TL1 --> Guard["GGML_BITNET_ARM_TL1"]
    TL1 --> Functions["per_tensor_quant, lut_ctor, is_type_supported"]
```

Sources: [include/gemm-config.h:1-34](), [include/kernel_config.ini:1-20](), [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:1-3](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:24-50](), [preset_kernels/Llama3-8B-1.58-100B-tokens/bitnet-lut-kernels-tl1.h:95-181]()

## Configuration Impact on Performance

The supplied `gemm-config.h` exposes architecture-dependent block and parallel-size values, and the INI files contain different block settings for matching `m` and `k` pairs. The provided content does not include benchmark results or enough runtime implementation to quantify the performance impact of changing these values. [include/gemm-config.h:1-34](), [include/kernel_config.ini:1-20](), [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20]()

Sources: [include/gemm-config.h:1-34](), [include/kernel_config.ini:1-20](), [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20]()

### Compare configurations

For the three dimension pairs present in both supplied INI files, the values differ as follows. This comparison reports only the literal configuration entries. [include/kernel_config.ini:1-20](), [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20]()

| Section | Dimensions (`m`, `k`) | General (`bm`, `bk`, `bmm`) | `bitnet_b1_58-3B` TL1 preset (`bm`, `bk`, `bmm`) |
|---|---|---|---|
| `Kernels_0` | `3200`, `8640` | `160`, `96`, `32` | `160`, `64`, `32` |
| `Kernels_1` | `3200`, `3200` | `320`, `96`, `32` | `320`, `128`, `64` |
| `Kernels_2` | `8640`, `3200` | `320`, `96`, `32` | `320`, `64`, `32` |

Sources: [include/kernel_config.ini:1-20](), [preset_kernels/bitnet_b1_58-3B/kernel_config_tl1.ini:1-20]()

---

# Page: Manual Model Conversion

# Manual Model Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/convert-helper-bitnet.py](utils/convert-helper-bitnet.py)
- [utils/convert-ms-to-gguf-bitnet.py](utils/convert-ms-to-gguf-bitnet.py)
- [utils/convert.py](utils/convert.py)
- [utils/generate-dummy-bitnet-model.py](utils/generate-dummy-bitnet-model.py)
- [utils/preprocess-huggingface-bitnet.py](utils/preprocess-huggingface-bitnet.py)

</details>



This page documents advanced model conversion techniques for BitNet models using `convert-ms-to-gguf-bitnet.py`, `convert-helper-bitnet.py`, `preprocess-huggingface-bitnet.py`, and `generate-dummy-bitnet-model.py`. Manual conversion gives you fine-grained control over weight quantization, tensor mapping, metadata embedding, and dummy model generation for testing and architecture validation.

For automated setup, see [Model Preparation](#2.2). For pipeline details, see [Model Conversion Pipeline](#4.6).

## Overview and Conversion Architecture

Manual conversion transforms models from HuggingFace safetensors format into GGUF binaries optimized for BitNet.cpp inference. The process incorporates weight preprocessing (`preprocess-huggingface-bitnet.py`), GGUF serialization (`convert-ms-to-gguf-bitnet.py`), post-quantization (`llama-quantize`), and synthetic structure generation (`generate-dummy-bitnet-model.py`).

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        HFSafetensors["HuggingFace Checkpoint"]
        Preprocess["Weight Preprocessing"]
        Conversion["GGUF Conversion"]
        Quantization["I2_S Quantization"]
        DummyGen["Dummy Model Gen"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        QuantModel["utils/preprocess-huggingface-bitnet.py:quant_model()"]
        QuantWeight["utils/preprocess-huggingface-bitnet.py:quant_weight_fp16()"]
        BitNetModel["utils/convert-ms-to-gguf-bitnet.py:BitNetModel"]
        LlamaQuant["llama-quantize binary"]
        DummyMain["utils/generate-dummy-bitnet-model.py:Model"]
    end
    
    HFSafetensors --> QuantModel
    Preprocess --> QuantWeight
    Conversion --> BitNetModel
    Quantization --> LlamaQuant
    DummyGen --> DummyMain
```

**Diagram: Bridging Natural Language Space to Code Entity Space for Model Conversion**

Sources: [utils/convert-helper-bitnet.py:35-38](), [utils/preprocess-huggingface-bitnet.py:5-34](), [utils/convert-ms-to-gguf-bitnet.py:45-46](), [utils/generate-dummy-bitnet-model.py:120-137]()

## Step 1: Weight Preprocessing

Weight preprocessing converts linear projection weights into the 1.58-bit ternary representation (`{-1, 0, 1}`) required by BitNet models before GGUF packaging.

### Execution

Run the preprocessing script on a safetensors file:

```bash
python utils/preprocess-huggingface-bitnet.py \
    --input /path/to/model.safetensors \
    --output /path/to/model_preprocessed.safetensors
```

### Implementation Details

The script loads tensors via `safe_open()` [utils/preprocess-huggingface-bitnet.py:14](), identifies target projection layers (`q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj`) [utils/preprocess-huggingface-bitnet.py:18-26](), and invokes `quant_weight_fp16()` [utils/preprocess-huggingface-bitnet.py:30]().

```mermaid
graph TB
    subgraph CodeFlow["quant_weight_fp16() execution"]
        InputTensor["Input Tensor (FP16/FP32)\nutils/preprocess-huggingface-bitnet.py:5"]
        ToFloat["Convert to FP32\nutils/preprocess-huggingface-bitnet.py:6"]
        Scale["Compute Scale s = 1.0 / abs().mean()\nutils/preprocess-huggingface-bitnet.py:7"]
        Clamp["Round & Clamp {-1, 0, 1} / s\nutils/preprocess-huggingface-bitnet.py:8"]
    end
    
    InputTensor --> ToFloat --> Scale --> Clamp
```

**Diagram: Weight Quantization Flow in Preprocessing**

Sources: [utils/preprocess-huggingface-bitnet.py:5-9]()

## Step 2: GGUF Conversion and Script Orchestration

Once preprocessed, models are converted to GGUF using `convert-ms-to-gguf-bitnet.py` or automated via `convert-helper-bitnet.py`.

### Using convert-helper-bitnet.py

The helper script automates backup, preprocessing, conversion to F32 GGUF, quantization to I2_S via `llama-quantize`, and cleanup [utils/convert-helper-bitnet.py:61-131]().

```bash
python utils/convert-helper-bitnet.py /path/to/model_directory
```

```mermaid
sequenceDiagram
    participant User
    participant Helper as utils/convert-helper-bitnet.py:main()
    participant Preproc as utils/preprocess-huggingface-bitnet.py:quant_model()
    participant Convert as utils/convert-ms-to-gguf-bitnet.py
    participant Quantize as llama-quantize
    
    User->>Helper: python convert-helper-bitnet.py model_dir
    Helper->>Helper: Backup model.safetensors
    Helper->>Preproc: quant_model(input, output)
    Preproc-->>Helper: Preprocessed safetensors
    Helper->>Convert: convert-ms-to-gguf-bitnet.py --outtype f32
    Convert-->>Helper: ggml-model-f32-bitnet.gguf
    Helper->>Quantize: llama-quantize f32.gguf i2s.gguf I2_S 1
    Quantize-->>Helper: ggml-model-i2s-bitnet.gguf
    Helper->>Helper: Clean intermediate files & restore backup
```

**Diagram: Helper Script Execution Sequence**

Sources: [utils/convert-helper-bitnet.py:61-134](), [utils/preprocess-huggingface-bitnet.py:11-33]()

## Step 3: Dummy Model Generation

When testing model architectures, tooling, or tokenizers without downloading multi-gigabyte checkpoints, `generate-dummy-bitnet-model.py` generates functional synthetic GGUF files based on predefined configurations.

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        DummyCLI["Dummy Model CLI"]
        HParamLookup["Hyperparameter Mapping"]
        GGUFBuild["GGUF File Writer"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        MainFunc["utils/generate-dummy-bitnet-model.py:main()"]
        ConfigDict["utils/generate-dummy-bitnet-model.py:model_config"]
        ModelBase["utils/generate-dummy-bitnet-model.py:Model"]
        WriterInst["gguf.GGUFWriter"]
    end
    
    DummyCLI --> MainFunc
    HParamLookup --> ConfigDict
    HParamLookup --> ModelBase
    GGUFBuild --> WriterInst
```

**Diagram: Dummy Model Generation Code Entity Mapping**

Sources: [utils/generate-dummy-bitnet-model.py:36-103](), [utils/generate-dummy-bitnet-model.py:120-137]()

### Model Size Presets

`generate-dummy-bitnet-model.py` defines standard architecture configurations ranging from `125M` to `100B` parameters inside `model_config` [utils/generate-dummy-bitnet-model.py:36-103]():

| Model Size | `hidden_size` | `intermediate_size` | `num_hidden_layers` | `num_attention_heads` |
|------------|---------------|---------------------|---------------------|-----------------------|
| `125M` | 768 | 3072 | 11 | 12 |
| `350M` | 1024 | 3072 | 24 | 16 |
| `1B` | 2048 | 3584 | 24 | 32 |
| `7B` | 4096 | 12032 | 32 | 32 |
| `70B` | 8192 | 24576 | 80 | 64 |

Sources: [utils/generate-dummy-bitnet-model.py:36-103]()

## Troubleshooting Manual Conversion

- **Missing Safetensors**: Ensure `model.safetensors` exists in the target directory before running `convert-helper-bitnet.py` [utils/convert-helper-bitnet.py:57-59]().
- **Preprocessing Failures**: Check that `torch` and `safetensors` packages are installed and that input tensors match expected projection names [utils/preprocess-huggingface-bitnet.py:18-26]().
- **Quantization Mismatch**: Verify that `llama-quantize` is built under `build/bin/llama-quantize` prior to invoking the helper script [utils/convert-helper-bitnet.py:38]().

Sources: [utils/convert-helper-bitnet.py:38-59](), [utils/preprocess-huggingface-bitnet.py:1-34]()

---

# Page: Embedding Quantization

# Embedding Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/bitnet-embeddings-i2s-guide.md](docs/bitnet-embeddings-i2s-guide.md)
- [docs/fig1_quant_per_task.png](docs/fig1_quant_per_task.png)
- [src/README.md](src/README.md)
- [utils/quantize_embeddings.py](utils/quantize_embeddings.py)

</details>



This page explains how BitNet.cpp quantizes token embeddings independently of its BitNet weight quantization, how to run `utils/quantize_embeddings.py`, and the documented quality and performance tradeoffs. The central recommendation is Q6_K: the project reports it as a balance of embedding memory footprint, perplexity, and inference speed. [src/README.md:113-149]()

Sources: [src/README.md:113-149]()

## Overview

Embedding quantization changes the storage format of the token embedding tensor; it does not change the I2_S format used for the model’s other quantized weights. The project reports support for embedding-layer quantization with Q6_K and describes it as reducing memory footprint and improving inference speed while maintaining high accuracy. [src/README.md:3-3](), [src/README.md:16-17]()

The reported format comparison covers F32, F16, Q8_0, Q6_K, Q5_0, Q4_0, and Q3_K. The report marks I2_S embedding perplexity as not available because of model failure due to extreme quantization. [src/README.md:113-136]()

**Natural-language concept to code entity mapping**

Diagram: Embedding quantization concepts and the codebase names that identify them.

```mermaid
flowchart LR
    "Embedding layer" --> "TOKEN_EMBD"
    "Token embedding tensor" --> "token_embd.weight"
    "Embedding format selection" --> "EmbeddingQuantizer.quantize"
    "Quantized GGUF output" --> "ggml-model-i2_s-embed-q6_k.gguf"
    "Quantization executable" --> "llama-quantize"
    "Benchmark executable" --> "llama-bench"
```

Sources: [src/README.md:33-46](), [utils/quantize_embeddings.py:17-25](), [utils/quantize_embeddings.py:46-75](), [utils/quantize_embeddings.py:127-150](), [docs/bitnet-embeddings-i2s-guide.md:129-136]()

## Supported Quantization Formats

The quality comparison below is reported for BitNet-b1.58-2B-4T with TG128. The source provides perplexity values, but does not provide embedding tensor sizes or quantified speedups for each format. [src/README.md:115-128](), [src/README.md:138-148]()

| Embedding type | Wikitext | PTB | LAMBADA | IMDB | AG NEWS |
|---|---:|---:|---:|---:|---:|
| F32 | 17.1090±0.1278 | 33.0858±0.4886 | 43.2850±0.6363 | 29.3016±0.2890 | 36.7686±0.3920 |
| F16 | 17.1090±0.1278 | 33.0858±0.4886 | 43.2850±0.6363 | 29.3016±0.2890 | 36.7686±0.3920 |
| Q8_0 | 17.1197±0.1280 | 33.1181±0.4893 | 43.2891±0.6364 | 29.3133±0.2892 | 36.7740±0.3920 |
| **Q6_K** | **17.1487±0.1282** | **33.2203±0.4914** | **43.3046±0.6362** | **29.3491±0.2897** | **36.7972±0.3921** |
| Q5_0 | 17.2379±0.1288 | 33.2439±0.4907 | 43.4631±0.6379 | 29.5481±0.2920 | 36.8539±0.3924 |
| Q4_0 | 17.3529±0.1300 | 33.7754±0.5001 | 44.4552±0.6559 | 30.1044±0.2978 | 37.3985±0.3997 |
| Q3_K | 17.6434±0.1320 | 34.3914±0.5089 | 45.4591±0.6735 | 30.8476±0.3069 | 39.5692±0.4259 |
| I2_S | N/A | N/A | N/A | N/A | N/A |

The project recommends Q6_K after evaluating memory footprint, perplexity preservation, and inference speed. Its report shows higher perplexity for increasingly low-bit formats in this comparison, while I2_S is marked as a model failure. [src/README.md:125-149]()

Sources: [src/README.md:115-149]()

## Usage

### Automatic Setup with `setup_env.py`

The project documentation describes an automatic setup option that invokes `setup_env.py` with `--quant-embd` and says this converts embeddings to Q6_K. The setup implementation is not included in the supplied file contents, so this page does not infer additional details about its conversion path or output naming. [src/README.md:33-41]()

The documented command is:

```text
python setup_env.py --quant-embd
```

Sources: [src/README.md:33-41]()

### Manual Conversion with `llama-quantize`

The documented manual workflow passes `Q6_K` as the token embedding type to `llama-quantize`, using an F32 GGUF input and an I2_S model output. The example names the output `ggml-model-i2_s-embed-q6_k.gguf`. [src/README.md:43-46]()

The example command is:

```text
build/bin/llama-quantize --token-embedding-type Q6_K models/BitNet-b1.58-2B-4T/ggml-model-f32.gguf models/BitNet-b1.58-2B-4T/ggml-model-i2_s-embed-q6_k.gguf I2_S 1 1
```

Sources: [src/README.md:43-46]()

### Using `utils/quantize_embeddings.py`

`EmbeddingQuantizer` is the script’s main class. Its initializer accepts an input model, output directory, quantizer binary, benchmark binary, statistics directory, and optional CSV output path. The binary paths default to `../build/bin/llama-quantize` and `../build/bin/llama-bench`; the initializer checks that the input model and both binaries exist, creates the output and statistics directories, and initializes result-tracking fields. [utils/quantize_embeddings.py:17-44]()

The script’s `quantize` method takes an embedding type and output suffix. It constructs an output name of the form `ggml-model-i2_s-embed-{suffix}.gguf`; if that file already exists, it skips conversion and reports success so the existing file can be benchmarked. Otherwise it invokes `llama-quantize` with `--token-embedding-type`, the input and output paths, `I2_S`, and the two trailing arguments `1` and `1`. [utils/quantize_embeddings.py:46-75]()

Conversion subprocesses have a 600-second timeout. A zero return code is treated as success, and the script records the output file size and newly created files; nonzero return codes, timeouts, and exceptions produce failure results. [utils/quantize_embeddings.py:84-125]()

**Natural-language workflow to code entity mapping**

Diagram: From a source GGUF to a quantized embedding GGUF and benchmark invocation.

```mermaid
flowchart LR
    "Input GGUF" --> "EmbeddingQuantizer.input_model"
    "EmbeddingQuantizer.quantize" --> "llama-quantize"
    "embedding_type" --> "--token-embedding-type"
    "output_suffix" --> "ggml-model-i2_s-embed-{suffix}.gguf"
    "Quantized GGUF" --> "EmbeddingQuantizer.benchmark_model"
    "EmbeddingQuantizer.benchmark_model" --> "llama-bench"
    "llama-bench output" --> "EmbeddingQuantizer.parse_benchmark_output"
```

Sources: [utils/quantize_embeddings.py:17-25](), [utils/quantize_embeddings.py:46-75](), [utils/quantize_embeddings.py:127-173](), [utils/quantize_embeddings.py:187-195]()

`benchmark_model` checks that the expected output model exists, then runs `llama-bench` with a 128-token prompt, zero generation tokens, thread counts 1, 2, 4, and 8, and `-ngl 0`. It passes successful output to `parse_benchmark_output`; benchmark subprocesses have a 300-second timeout. [utils/quantize_embeddings.py:127-185]()

The supplied script excerpt shows that `EmbeddingQuantizer` supports configurable paths and benchmarking, but does not include the remaining parser, command-line entry point, or CSV-writing implementation. Their behavior is therefore not specified here. [utils/quantize_embeddings.py:17-25](), [utils/quantize_embeddings.py:187-195]()

Sources: [utils/quantize_embeddings.py:17-25](), [utils/quantize_embeddings.py:127-195]()

## Performance Analysis

### Perplexity Comparison

The table in “Supported Quantization Formats” reports the measured perplexities for BitNet-b1.58-2B-4T at TG128. F16 matches F32 in the supplied results; Q8_0 and Q6_K show small increases, and the listed Q5_0, Q4_0, and Q3_K results are progressively higher. The report marks I2_S as N/A because the model fails under that embedding quantization. [src/README.md:121-136]()

The source recommends Q6_K based on a combined evaluation of memory footprint, perplexity preservation, and inference speed. It does not provide a numeric memory reduction or a numeric speedup for Q6_K in the supplied text. [src/README.md:115-116](), [src/README.md:138-149]()

Sources: [src/README.md:115-149]()

### Inference Speed Impact

The project includes a token-generation throughput comparison for different embedding types, described as TG128, but the supplied text does not include the underlying chart’s numeric values. Consequently, no relative throughput ratios or format-by-format speedup estimates are stated here. The project’s textual recommendation identifies Q6_K as the selected balance of memory footprint, perplexity preservation, and inference speed. [src/README.md:138-149]()

The `quantize_embeddings.py` benchmark is a separate, reproducible measurement path: it invokes `llama-bench` with a 128-token prompt, zero generated tokens, CPU execution (`-ngl 0`), and thread counts 1, 2, 4, and 8. This benchmark configuration measures prompt processing, not the TG128 generation comparison in the README. [utils/quantize_embeddings.py:143-150]()

Sources: [src/README.md:138-149](), [utils/quantize_embeddings.py:143-150]()

### Memory Footprint Reduction

The project states that Q6_K embedding quantization reduces memory footprint, but the supplied report does not give tensor dimensions, per-format file sizes, or numeric memory reduction percentages. The quantization script reports the size of each successfully generated output file, which can be used to compare actual artifacts produced from the same input model. [src/README.md:16-17](), [utils/quantize_embeddings.py:98-102]()

Sources: [src/README.md:16-17](), [utils/quantize_embeddings.py:98-102]()

## Technical Implementation

### Conversion Pipeline Flow

The supplied script implements an orchestration layer around the existing `llama-quantize` and `llama-bench` binaries. `EmbeddingQuantizer.quantize` creates or reuses an embedding-quantized GGUF; `benchmark_model` measures the resulting model; and successful benchmark output is handed to `parse_benchmark_output`. [utils/quantize_embeddings.py:46-75](), [utils/quantize_embeddings.py:127-173]()

Diagram: `EmbeddingQuantizer` data flow.

```mermaid
flowchart TD
    "input_model" --> "EmbeddingQuantizer.__init__"
    "quantize_bin" --> "EmbeddingQuantizer.__init__"
    "bench_bin" --> "EmbeddingQuantizer.__init__"
    "EmbeddingQuantizer.__init__" --> "EmbeddingQuantizer.quantize"
    "EmbeddingQuantizer.quantize" --> "llama-quantize"
    "llama-quantize" --> "ggml-model-i2_s-embed-{suffix}.gguf"
    "ggml-model-i2_s-embed-{suffix}.gguf" --> "EmbeddingQuantizer.benchmark_model"
    "EmbeddingQuantizer.benchmark_model" --> "llama-bench"
    "llama-bench" --> "EmbeddingQuantizer.parse_benchmark_output"
```

Sources: [utils/quantize_embeddings.py:17-44](), [utils/quantize_embeddings.py:46-75](), [utils/quantize_embeddings.py:127-173]()

### Code Implementation Details

**Input validation and output directories:** `EmbeddingQuantizer.__init__` converts paths to `Path` objects, verifies the input model and both executable paths, creates the output and statistics directories, and initializes `results` and `newly_created_files`. [utils/quantize_embeddings.py:17-44]()

**Quantization invocation:** `EmbeddingQuantizer.quantize` builds the output filename from the provided suffix and invokes the configured quantizer with the requested embedding type. Existing output files are reused instead of being regenerated. The method returns a boolean success status and handles subprocess errors and timeout. [utils/quantize_embeddings.py:46-75](), [utils/quantize_embeddings.py:84-125]()

**Benchmark invocation:** `EmbeddingQuantizer.benchmark_model` constructs the expected model path, checks it exists, and runs the configured benchmark executable with fixed prompt, generation, thread, and offload arguments. Successful output is passed to `parse_benchmark_output`. [utils/quantize_embeddings.py:127-173]()

**Recommended type:** The project selects Q6_K as its embedding format recommendation after evaluation of memory footprint, perplexity preservation, and inference speed. The manual command uses `--token-embedding-type Q6_K`; the script accepts an embedding type argument rather than hard-coding Q6_K in the shown method. [src/README.md:43-46](), [src/README.md:148-149](), [utils/quantize_embeddings.py:46-75]()

Sources: [utils/quantize_embeddings.py:17-44](), [utils/quantize_embeddings.py:46-75](), [utils/quantize_embeddings.py:84-125](), [utils/quantize_embeddings.py:127-173](), [src/README.md:43-46](), [src/README.md:148-149]()

## Recommendations

### Primary Recommendation: Q6_K

Use Q6_K as the general embedding quantization choice when following the project’s documented recommendation. The project selects it after considering memory footprint, perplexity preservation, and inference speed; its reported perplexities remain close to F32 and F16 in the BitNet-b1.58-2B-4T TG128 comparison. [src/README.md:121-129](), [src/README.md:148-149]()

Sources: [src/README.md:121-129](), [src/README.md:148-149]()

### Alternative Options

- **F32 or F16:** The reported TG128 perplexity values are identical for these formats. [src/README.md:123-126]()
- **Q8_0:** The reported perplexity values are slightly higher than F32/F16 in the listed datasets. [src/README.md:125-127]()
- **Q5_0, Q4_0, or Q3_K:** The reported values increase across these formats in the comparison; evaluate the quality tradeoff against the intended use case. [src/README.md:128-131]()
- **I2_S embeddings:** The report marks this combination N/A and attributes it to model failure due to extreme quantization. [src/README.md:132-134]()

Sources: [src/README.md:123-134]()

### Format Selection Table

| Scenario | Suggested choice | Basis |
|---|---|---|
| General embedding quantization | Q6_K | Project recommendation balancing memory, quality, and speed |
| Matching the reported F32/F16 perplexity | F16 or F32 | Identical reported values in the TG128 comparison |
| Testing a higher-precision quantized alternative | Q8_0 | Reported perplexity is close to F32/F16 |
| Evaluating more aggressive quantization | Q5_0, Q4_0, or Q3_K | Included in the reported format comparison; compare quality for the target workload |
| I2_S token embeddings | Not recommended | Reported as model failure / N/A |

Sources: [src/README.md:121-149]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)

</details>



## Purpose and Scope

This page is a high-level guide to contributing to BitNet.cpp or extending it. Detailed build-system guidance is covered in [Build System Details](#6.1), and model-architecture work is covered in [Adding Support for New Models](#6.2). The supplied repository guidance also establishes project conduct, security reporting, and licensing expectations. [CODE_OF_CONDUCT.md:1-9]() [SECURITY.md:9-17]() [LICENSE:1-21]()

Sources: [CODE_OF_CONDUCT.md:1-9](), [SECURITY.md:9-17](), [LICENSE:1-21]()

## Contribution and Project Guidance

Contributions should follow the Microsoft Open Source Code of Conduct adopted by the project. The repository points readers to the Code of Conduct and its FAQ, and gives `opencode@microsoft.com` as a contact for questions or concerns. [CODE_OF_CONDUCT.md:1-9]()

The project is distributed under the MIT License. Review the license terms when contributing or redistributing project code. [LICENSE:1-21]()

Sources: [CODE_OF_CONDUCT.md:1-9](), [LICENSE:1-21]()

### Project guidance mapped to repository files

This diagram links contributor-facing concepts to the files that define them.

```mermaid
flowchart LR
    Conduct["Contributor conduct"] --> CodeOfConduct["CODE_OF_CONDUCT.md"]
    Licensing["Reuse and redistribution"] --> License["LICENSE"]
    Security["Security issue reporting"] --> SecurityMd["SECURITY.md"]
```

Sources: [CODE_OF_CONDUCT.md:1-9](), [LICENSE:1-21](), [SECURITY.md:9-17]()

## Build and Model Development

Build-system changes and model-architecture support are distinct areas of development: the first concerns project configuration and compilation, while the second concerns adding model support. For the CMake configuration, compile options, and llama.cpp integration, see [Build System Details](#6.1). For the model-support workflow across setup, code generation, and converters, see [Adding Support for New Models](#6.2).

Sources: [CODE_OF_CONDUCT.md:1-9]()

### Reporting security issues

Do not report suspected security vulnerabilities through public GitHub issues. Report them to the Microsoft Security Response Center using its reporting process, or email `secure@microsoft.com`; the policy requests details such as affected source paths, relevant configuration, reproduction steps, and impact where available. [SECURITY.md:9-29]()

This diagram maps the security-reporting action to the repository policy and its stated destinations.

```mermaid
flowchart LR
    Vulnerability["Suspected security vulnerability"] --> SecurityMd["SECURITY.md"]
    SecurityMd --> MSRC["Microsoft Security Response Center"]
    SecurityMd --> SecureEmail["secure@microsoft.com"]
    PublicIssues["Public GitHub issues"] --> DoNotUse["Do not report vulnerabilities here"]
```

Sources: [SECURITY.md:9-29]()

## Contribution License

The repository contains the MIT License, which permits use, modification, distribution, and sublicensing subject to its stated conditions and warranty disclaimer. See `LICENSE` for the complete terms. [LICENSE:1-21]()

Sources: [LICENSE:1-21]()

---

# Page: Build System Details

# Build System Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [run_inference_server.py](run_inference_server.py)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



This page provides a deep dive into the BitNet.cpp build system, explaining how CMake orchestrates the compilation of BitNet-specific kernels and integrates them with the llama.cpp inference engine. This documentation is designed for developers who need to understand or modify the build process. For general development setup instructions, see [Installation and Build](#2.1).

## Overview

BitNet.cpp uses a CMake-based build system that coordinates several components: code generation for architecture-specific kernels, compilation of BitNet extensions, and integration with the llama.cpp submodule. The build system is responsible for:

- Detecting the target architecture and enabling appropriate optimizations
- Propagating compile definitions to the GGML library
- Generating and compiling BitNet-specific kernel implementations
- Building the llama.cpp inference engine with BitNet extensions
- Producing executable binaries (`llama-cli`, `llama-server`, `llama-quantize`, `llama-bench`)

```mermaid
graph TB
    subgraph "Build_Orchestration"
        SETUP["setup_env.py"]
        CODEGEN["Code_Generation"]
        CMAKE_GEN["CMake_Generation"]
        COMPILE["Compilation"]
    end

    subgraph "Build_Configuration"
        ROOT_CMAKE["CMakeLists.txt"]
        SRC_CMAKE["src/CMakeLists.txt"]
        OPTIONS["Build_Options"]
    end

    subgraph "Source_Files"
        KERNELH["bitnet-lut-kernels.h"]
        MAD_CPP["ggml-bitnet-mad.cpp"]
        LUT_CPP["ggml-bitnet-lut.cpp"]
        GGML_H["ggml-bitnet.h"]
    end

    subgraph "Build_Outputs"
        BINARIES["Binaries"]
        LIBS["Libraries"]
    end

    SETUP -->|"Detects arch"| CODEGEN
    CODEGEN -->|"Generates"| KERNELH
    SETUP -->|"Invokes"| CMAKE_GEN
    
    ROOT_CMAKE --> OPTIONS
    OPTIONS --> SRC_CMAKE
    
    CMAKE_GEN --> ROOT_CMAKE
    ROOT_CMAKE -->|"add_subdirectory"| SRC_CMAKE
    
    KERNELH --> MAD_CPP
    MAD_CPP --> COMPILE
    LUT_CPP --> COMPILE
    GGML_H --> COMPILE
    
    COMPILE --> BINARIES
    COMPILE --> LIBS
```

Sources: [CMakeLists.txt:1-78](), [src/CMakeLists.txt:1-10]()

## Root CMakeLists.txt Configuration

The top-level [CMakeLists.txt:1-78]() file defines the project and configures the overall build process. Key aspects include:

### Project Definition and Standards

```cmake
cmake_minimum_required(VERSION 3.14)
project("bitnet.cpp" C CXX)
set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED true)
```

The build system requires CMake 3.14 or higher for support of `add_link_options` and implicit target directories. The C standard is set to C11 and enforced as required [CMakeLists.txt:1-21]().

### Build Type Configuration

[CMakeLists.txt:7-10]() automatically sets the build type to `Release` if not specified and not using Xcode or MSVC:

```cmake
if (NOT XCODE AND NOT MSVC AND NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release CACHE STRING "Build type" FORCE)
    set_property(CACHE CMAKE_BUILD_TYPE PROPERTY STRINGS "Debug" "Release" "MinSizeRel" "RelWithDebInfo")
endif()
```

### Output Directory Configuration

[CMakeLists.txt:12]() sets a unified output directory for all runtime binaries:

```cmake
set(CMAKE_RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin)
```

This ensures all executables (`llama-cli`, `llama-server`, etc.) are placed in `build/bin/`, which simplifies binary location for Python scripts like [run_inference_server.py:23]().

Sources: [CMakeLists.txt:1-12](), [run_inference_server.py:16-24]()

## Build Options and Compile Definitions

The build system exposes two primary options that control architecture-specific optimizations:

| Option | Description | Target Architecture | Default |
|--------|-------------|-------------------|---------|
| `BITNET_ARM_TL1` | Enable TL1 (ternary lookup table) kernels for ARM | ARM64 | OFF |
| `BITNET_X86_TL2` | Enable TL2 (ternary lookup table) kernels for x86 | x86_64 | OFF |

These options are defined in [CMakeLists.txt:15-16]():

```cmake
option(BITNET_ARM_TL1    "bitnet.cpp: use tl1 on arm platform"    OFF)
option(BITNET_X86_TL2    "bitnet.cpp: use tl2 on x86 platform"    OFF)
```

### Propagation to GGML

The BitNet options are propagated to GGML-specific variables in [CMakeLists.txt:24-33]():

```cmake
# override ggml options
set(GGML_BITNET_ARM_TL1    ${BITNET_ARM_TL1})
set(GGML_BITNET_X86_TL2    ${BITNET_X86_TL2})

if (GGML_BITNET_ARM_TL1)
    add_compile_definitions(GGML_BITNET_ARM_TL1)
endif()
if (GGML_BITNET_X86_TL2)
    add_compile_definitions(GGML_BITNET_X86_TL2)
endif()
```

This propagation mechanism ensures that:
1. The GGML library receives the correct compile-time flags
2. Preprocessor definitions are available throughout the codebase
3. Architecture-specific code paths in GGML are enabled

Diagram: **Compile Definition Flow**

```mermaid
flowchart TD
    SETUP["setup_env.py"]
    
    subgraph "CMake_Configuration"
        OPT["Build Options"]
        GGML_VAR["GGML Variables"]
        DEFS["Compile Definitions"]
    end
    
    subgraph "Source_Files"
        MAD["ggml-bitnet-mad.cpp"]
        LUT["ggml-bitnet-lut.cpp"]
        GGML_C["ggml.c"]
    end
    
    subgraph "Kernel_Selection"
        ARM_KERN["TL1 Kernels"]
        X86_KERN["TL2 Kernels"]
    end
    
    SETUP -->|"Sets"| OPT
    OPT --> GGML_VAR
    GGML_VAR --> DEFS
    
    DEFS --> MAD
    DEFS --> LUT
    DEFS --> GGML_C
    
    MAD -->|"ARM path"| ARM_KERN
    MAD -->|"x86 path"| X86_KERN
```

Sources: [CMakeLists.txt:15-33]()

## llama.cpp Submodule Integration

BitNet.cpp extends llama.cpp through a git submodule located at `3rdparty/llama.cpp`. 

### Build Integration

The llama.cpp submodule is integrated into the build via [CMakeLists.txt:42-43]():

```cmake
set(LLAMA_BUILD_SERVER ON CACHE BOOL "Build llama.cpp server" FORCE)
add_subdirectory(3rdparty/llama.cpp)
```

This configuration:
1. Forces the server component to be built (`LLAMA_BUILD_SERVER ON`)
2. Adds llama.cpp's CMakeLists.txt to the build tree
3. Allows llama.cpp to access BitNet compile definitions set earlier

The BitNet source directory is added first via [CMakeLists.txt:41]():

```cmake
add_subdirectory(src)
```

This ordering ensures BitNet-specific sources are compiled before llama.cpp, allowing the GGML library to link against BitNet kernels.

Diagram: **Build Tree Structure**

```mermaid
graph TB
    ROOT["CMakeLists.txt"]
    
    subgraph "BitNet_Sources"
        SRC_DIR["add_subdirectory(src)"]
        SRC_CMAKE["src/CMakeLists.txt"]
        BITNET_SOURCES["BitNet Sources"]
    end
    
    subgraph "llama.cpp_Submodule"
        LLAMA_DIR["add_subdirectory(3rdparty/llama.cpp)"]
        LLAMA_CMAKE["3rdparty/llama.cpp/CMakeLists.txt"]
        GGML["ggml library"]
        LLAMA["llama library"]
        BINS["Binaries"]
    end
    
    ROOT --> SRC_DIR
    SRC_DIR --> SRC_CMAKE
    SRC_CMAKE --> BITNET_SOURCES
    
    ROOT --> LLAMA_DIR
    LLAMA_DIR --> LLAMA_CMAKE
    LLAMA_CMAKE --> GGML
    LLAMA_CMAKE --> LLAMA
    LLAMA_CMAKE --> BINS
    
    BITNET_SOURCES -.->|"Linked into"| GGML
    GGML --> LLAMA
    LLAMA --> BINS
```

Sources: [CMakeLists.txt:41-43]()

## Source Directory Build Configuration

The `src/` directory contains BitNet-specific implementations that extend GGML. Its [src/CMakeLists.txt:1-10]() file defines the BitNet sources:

```cmake
set(GGML_HEADERS_BITNET ../include/ggml-bitnet.h)
set(GGML_SOURCES_BITNET ggml-bitnet-mad.cpp)
set(GGML_SOURCES_BITNET ggml-bitnet-lut.cpp)

include_directories(3rdparty/llama.cpp/ggml/include)
```

### Compiler Requirements

[src/CMakeLists.txt:7-10]() enforces strict compiler requirements:

```cmake
if (NOT (CMAKE_C_COMPILER_ID MATCHES "Clang" OR CMAKE_C_COMPILER_ID STREQUAL "GNU") OR
    NOT (CMAKE_CXX_COMPILER_ID MATCHES "Clang" OR CMAKE_CXX_COMPILER_ID STREQUAL "GNU"))
    message(FATAL_ERROR "Clang or GCC is required for Bitnet.cpp compilation")
endif()
```

This check ensures that only Clang or GCC compilers are used, as BitNet kernels rely on compiler-specific intrinsics and optimizations.

### Key Source Files

| File | Purpose | Generated |
|------|---------|-----------|
| `ggml-bitnet-mad.cpp` | Matrix multiplication kernels (MAD = Multiply-Add) | No |
| `ggml-bitnet-lut.cpp` | Lookup table implementations | No |
| `ggml-bitnet.h` | Public API header | No |
| `bitnet-lut-kernels.h` | Architecture-specific kernel definitions | Yes (by codegen) |

Sources: [src/CMakeLists.txt:1-10]()

## Build Process Flow

The complete build process involves coordination between Python scripts, CMake, and code generation tools:

Diagram: **End-to-End Build Process**

```mermaid
flowchart TB
    subgraph "Phase_1"
        USER["setup_env.py"]
        ARCH_DET["platform.machine()"]
    end
    
    subgraph "Phase_2"
        CODEGEN_DECISION{"Architecture?"}
        GEN_TL1["codegen_tl1.py"]
        GEN_TL2["codegen_tl2.py"]
        KERNELH["bitnet-lut-kernels.h"]
    end
    
    subgraph "Phase_3"
        CMAKE_CMD["cmake -B build"]
        CMAKE_GEN["CMake Generate"]
    end
    
    subgraph "Phase_4"
        COMPILE_BITNET["Compile BitNet sources"]
        COMPILE_GGML["Compile GGML"]
        COMPILE_LLAMA["Compile llama library"]
        LINK_BINS["Link binaries"]
    end
    
    subgraph "Phase_5"
        BIN_DIR["build/bin/"]
    end
    
    USER --> ARCH_DET
    ARCH_DET --> CODEGEN_DECISION
    
    CODEGEN_DECISION -->|"ARM64"| GEN_TL1
    CODEGEN_DECISION -->|"x86_64"| GEN_TL2
    GEN_TL1 --> KERNELH
    GEN_TL2 --> KERNELH
    
    KERNELH --> CMAKE_CMD
    CMAKE_CMD --> CMAKE_GEN
    CMAKE_GEN --> COMPILE_BITNET
    
    COMPILE_BITNET --> COMPILE_GGML
    COMPILE_GGML --> COMPILE_LLAMA
    COMPILE_LLAMA --> LINK_BINS
    
    LINK_BINS --> BIN_DIR
```

Sources: [CMakeLists.txt:1-78](), [src/CMakeLists.txt:1-10]()

## Build Outputs

The build system produces several artifacts organized by type:

### Binary Output Structure

[CMakeLists.txt:12]() configures all binaries to output to `${CMAKE_BINARY_DIR}/bin`, resulting in executables such as `llama-cli`, `llama-server`, `llama-quantize`, and `llama-bench`.

### Platform-Specific Binary Names

The Python wrapper scripts account for platform differences when locating binaries. For example, [run_inference_server.py:18-23]() handles Windows executables:

```python
if platform.system() == "Windows":
    server_path = os.path.join(build_dir, "bin", "Release", "llama-server.exe")
    if not os.path.exists(server_path):
        server_path = os.path.join(build_dir, "bin", "llama-server")
else:
    server_path = os.path.join(build_dir, "bin", "llama-server")
```

Sources: [CMakeLists.txt:12](), [run_inference_server.py:18-23]()

## Compiler Flags and Optimizations

### GCC/Clang Permissive Mode

[CMakeLists.txt:35-37]() adds the `-fpermissive` flag for GCC compilers:

```cmake
if (CMAKE_C_COMPILER_ID STREQUAL "GNU" OR CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
    add_compile_options(-fpermissive)
endif()
```

### Threading Support

[CMakeLists.txt:22-39]() configures threading:

```cmake
set(THREADS_PREFER_PTHREAD_FLAG ON)
find_package(Threads REQUIRED)
```

### Standard Requirements

[CMakeLists.txt:19-21]() enforces language standards:

```cmake
set(CMAKE_CXX_STANDARD_REQUIRED true)
set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED true)
```

Sources: [CMakeLists.txt:19-39]()

---

# Page: Adding Support for New Models

# Adding Support for New Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/header_model_release.png](assets/header_model_release.png)
- [setup_env.py](setup_env.py)
- [utils/codegen_tl2.py](utils/codegen_tl2.py)
- [utils/convert-hf-to-gguf-bitnet.py](utils/convert-hf-to-gguf-bitnet.py)

</details>



## Purpose and scope

This page describes the model-support points visible in the provided code: adding a Hugging Face repository to `SUPPORTED_HF_MODELS`, how `prepare_model()` selects a conversion and quantization path, how `gen_code()` begins architecture-dependent kernel setup, and the converter’s base `Model` responsibilities. The supplied source excerpts do not show all of `setup_env.py` or the converter, so instructions below distinguish visible behavior from integration work that must be verified in the full codebase. [setup_env.py:13-70](), [setup_env.py:115-176](), [utils/convert-hf-to-gguf-bitnet.py:48-165]()

Sources: [setup_env.py:13-70](), [setup_env.py:115-176](), [utils/convert-hf-to-gguf-bitnet.py:48-165]()

---

## Overview of Model Support Architecture

Model support crosses three concerns: repository identity and local naming in `setup_env.py`; conversion from Hugging Face checkpoint files to GGUF in `prepare_model()` and `utils/convert-hf-to-gguf-bitnet.py`; and architecture-specific kernel setup initiated by `gen_code()`. The visible `prepare_model()` path downloads a registered repository or uses an existing directory, then creates a GGUF file if it is missing or empty. [setup_env.py:93-96](), [setup_env.py:115-156]()

`SUPPORTED_HF_MODELS` maps repository identifiers to `model_name`. `system_info()` normalizes the machine architecture, and `SUPPORTED_QUANT_TYPES` lists the quantization types associated with `arm64` and `x86_64`. The excerpt shows `gen_code()` identifying `Falcon`- and `Llama`-prefixed model names and beginning the ARM64 pre-tuned-kernel path; its remaining branches are not included in the supplied lines. [setup_env.py:13-88](), [setup_env.py:158-176]()

**Diagram: Model-support concepts mapped to code entities**

```mermaid
flowchart LR
    repo["Hugging Face repository"]
    registry["SUPPORTED_HF_MODELS"]
    name["model_name"]
    setup["prepare_model()"]
    converter["utils/convert-hf-to-gguf-bitnet.py"]
    base["Model"]
    writer["GGUFWriter"]
    kernels["gen_code()"]
    arch["system_info()"]

    repo --> registry
    registry --> name
    name --> setup
    setup --> converter
    converter --> base
    base --> writer
    name --> kernels
    arch --> kernels
```

Sources: [setup_env.py:13-18](), [setup_env.py:90-96](), [setup_env.py:115-176](), [utils/convert-hf-to-gguf-bitnet.py:48-64]()

**Diagram: Setup and conversion data flow**

```mermaid
flowchart TD
    input["--hf-repo or --model-dir"]
    lookup["get_model_name()"]
    download["huggingface-cli download"]
    directory["model_dir"]
    existing{"GGUF absent or empty?"}
    tl["convert-hf-to-gguf-bitnet.py --outtype tl*"]
    f32["convert-hf-to-gguf-bitnet.py --outtype f32"]
    quant["llama-quantize I2_S"]
    output["ggml-model-<quant_type>.gguf"]

    input --> lookup
    input --> download
    download --> directory
    lookup --> directory
    directory --> existing
    existing -->|"No"| output
    existing -->|"Yes and TL type"| tl
    existing -->|"Yes and not TL type"| f32
    f32 --> quant
    tl --> output
    quant --> output
```

The diagram represents the visible branches in `prepare_model()`: TL quantization types invoke the converter with `--outtype` set to that type and `--quant-embd`; other types first convert to F32 and then invoke `llama-quantize` with `I2_S`. [setup_env.py:115-156]()

Sources: [setup_env.py:115-156]()

---

## Prerequisites

Before registering a model, inspect its repository and checkpoint to determine the repository identifier, local model name, architecture, configuration keys, tensor names, and tokenizer files. These details matter because `setup_env.py` uses the repository-to-name mapping, while the converter loads model hyperparameters and checkpoint tensors and uses GGUF architecture and tensor-name mappings. The provided excerpts do not specify a universal checklist of model configuration fields or supported tokenizer types. [setup_env.py:13-18](), [utils/convert-hf-to-gguf-bitnet.py:51-64](), [utils/convert-hf-to-gguf-bitnet.py:71-95]()

| Area to inspect | Relevant code entity | Why it matters |
|---|---|---|
| Repository and local name | `SUPPORTED_HF_MODELS`, `get_model_name()` | The repository key selects the registered entry; `model_name` supplies its local name. [setup_env.py:13-65](), [setup_env.py:93-96]() |
| Host architecture | `system_info()`, `ARCH_ALIAS` | Architecture normalization is used in setup and code generation. [setup_env.py:81-91](), [setup_env.py:115-120](), [setup_env.py:162-168]() |
| Quantization choice | `SUPPORTED_QUANT_TYPES`, `prepare_model()` | The selected type determines which conversion path is invoked. [setup_env.py:67-75](), [setup_env.py:115-152]() |
| Model configuration | `Model.load_hparams()`, `find_hparam()` | The converter initializes hyperparameters and retrieves required or optional values. [utils/convert-hf-to-gguf-bitnet.py:51-64](), [utils/convert-hf-to-gguf-bitnet.py:71-77]() |
| Checkpoint layout | `_is_model_safetensors()`, `count_model_parts()`, `_get_part_names()` | The base converter determines whether checkpoint parts are safetensors or `.bin` files and enumerates them. [utils/convert-hf-to-gguf-bitnet.py:58-61]() |

Sources: [setup_env.py:13-18](), [setup_env.py:67-91](), [setup_env.py:93-96](), [utils/convert-hf-to-gguf-bitnet.py:51-77]()

---

## Adding Model Metadata

### Step 1: Register in `SUPPORTED_HF_MODELS`

Add a repository entry and its local `model_name` to `SUPPORTED_HF_MODELS`. `get_model_name()` returns the mapped name when `args.hf_repo` is set; otherwise, it derives the name from the supplied model directory. When downloading, `prepare_model()` appends the registered name to `args.model_dir` and passes the repository identifier to `huggingface-cli download`. [setup_env.py:13-65](), [setup_env.py:93-96](), [setup_env.py:115-129]()

Keep the repository identifier and `model_name` consistent with the directory and any model-specific kernel configuration lookup. The visible pre-tuned path uses `get_model_name()` to form a directory under `preset_kernels`. [setup_env.py:162-175]()

Sources: [setup_env.py:13-65](), [setup_env.py:93-96](), [setup_env.py:115-129](), [setup_env.py:162-175]()

### Step 2: Trace the model name into setup and code generation

`prepare_model()` uses the selected model directory and quantization type to decide whether conversion is needed. `gen_code()` obtains the normalized host architecture and builds a set of registered model names beginning with `Falcon` or `Llama`; the provided excerpt then shows ARM64 pre-tuned-kernel handling. Because the rest of `gen_code()` is not included, verify its complete model-selection and code-generation branches before adding or changing a model’s kernel configuration. [setup_env.py:115-156](), [setup_env.py:162-176]()

**Diagram: Natural-language model identity mapped to setup entities**

```mermaid
flowchart LR
    natural["New Hugging Face model"]
    repo["repository identifier"]
    registered["SUPPORTED_HF_MODELS"]
    mapped["model_name"]
    getter["get_model_name()"]
    setup["prepare_model()"]
    codegen["gen_code()"]
    preset["preset_kernels/<model_name>"]

    natural --> repo
    repo --> registered
    registered --> mapped
    mapped --> getter
    getter --> setup
    getter --> codegen
    codegen --> preset
```

The `preset_kernels/<model_name>` lookup is shown in the ARM64 path when `args.use_pretuned` is true; do not infer other code-generation branches from this excerpt. [setup_env.py:162-175]()

Sources: [setup_env.py:93-96](), [setup_env.py:115-129](), [setup_env.py:162-175]()

---

## Configuring Kernel Parameters

### Understand the visible architecture and quantization configuration

`SUPPORTED_QUANT_TYPES` associates `arm64` with `i2_s` and `tl1`, and `x86_64` with `i2_s` and `tl2`. `ARCH_ALIAS` maps recognized platform machine strings to `arm64` or `x86_64`, and `system_info()` returns the operating system and normalized architecture. `COMPILER_EXTRA_ARGS` and `OS_EXTRA_ARGS` provide additional configuration values, but their application is outside the supplied excerpt. [setup_env.py:67-91]()

The provided `gen_code()` excerpt shows a pre-tuned-kernel directory check for ARM64 and copies TL1 kernel and configuration files when `args.quant_type == "tl1"`. It does not show the generated-kernel parameter branches or the rest of the function; therefore, model-specific `BM`, `BK`, or `bm` values cannot be documented from the provided source. [setup_env.py:162-176]()

| Configuration | Visible behavior |
|---|---|
| `arm64` quantization types | `i2_s`, `tl1`. [setup_env.py:67-70]() |
| `x86_64` quantization types | `i2_s`, `tl2`. [setup_env.py:67-70]() |
| ARM64 pre-tuned TL1 | Copies `bitnet-lut-kernels-tl1.h` and `kernel_config_tl1.ini` from the model’s preset directory. [setup_env.py:167-175]() |
| Missing ARM64 preset | Logs an error and exits when the requested pre-tuned directory is absent. [setup_env.py:167-172]() |

Sources: [setup_env.py:67-91](), [setup_env.py:162-176]()

### Connect model selection to code-generation entities

The visible `gen_code()` implementation calls `system_info()` to determine architecture and derives `llama3_f3_models` from registered names beginning with `Falcon` or `Llama`. The ARM64 pre-tuned route uses `get_model_name()` to find a model-specific preset directory and branches on the requested quantization type. Treat these as integration points, not as a complete description of code generation: the excerpt ends before the remainder of the function. [setup_env.py:162-176]()

**Diagram: Natural-language kernel-support request mapped to code entities**

```mermaid
flowchart TD
    request["Support model on host architecture"]
    system["system_info()"]
    alias["ARCH_ALIAS"]
    quanttypes["SUPPORTED_QUANT_TYPES"]
    codegen["gen_code()"]
    name["get_model_name()"]
    preset["preset_kernels/<model_name>"]
    tl1["bitnet-lut-kernels-tl1.h"]
    config["kernel_config_tl1.ini"]

    request --> system
    system --> alias
    alias --> quanttypes
    request --> codegen
    codegen --> name
    name --> preset
    preset --> tl1
    preset --> config
```

This diagram shows the supplied ARM64/TL1 pre-tuned path only; the corresponding full architecture branches are not visible in the provided `setup_env.py` excerpt. [setup_env.py:67-91](), [setup_env.py:162-176]()

Sources: [setup_env.py:67-91](), [setup_env.py:162-176]()

---

## Converter Model Support

### Base `Model` responsibilities

The converter’s abstract `Model` class initializes checkpoint format and part information, loads hyperparameters, constructs a `GGUFWriter` using the model’s `model_arch`, and obtains a tensor-name map for that architecture and block count. Its `model_arch` property is abstract. [utils/convert-hf-to-gguf-bitnet.py:48-69]()

The base class provides `find_hparam()` for searching alternative configuration keys, `get_tensors()` for iterating checkpoint tensors, `match_model_tensor_name()` and `map_tensor_name()` for tensor-name matching and mapping, and `set_gguf_parameters()` for writing common metadata such as block count, embedding length, attention heads, and file type. [utils/convert-hf-to-gguf-bitnet.py:71-114](), [utils/convert-hf-to-gguf-bitnet.py:116-161]()

| Converter entity | Responsibility |
|---|---|
| `Model.__init__()` | Initializes model paths and format state, loads hyperparameters, creates `GGUFWriter`, and creates the tensor-name map. [utils/convert-hf-to-gguf-bitnet.py:51-64]() |
| `model_arch` | Abstract property used when constructing the GGUF writer and tensor-name map. [utils/convert-hf-to-gguf-bitnet.py:62-69]() |
| `find_hparam()` | Returns the first matching configuration key, optionally returning `None` when none is present. [utils/convert-hf-to-gguf-bitnet.py:71-77]() |
| `get_tensors()` | Iterates checkpoint parts and yields tensor names and tensors from safetensors or `.bin` files. [utils/convert-hf-to-gguf-bitnet.py:82-95]() |
| `map_tensor_name()` | Uses the architecture-specific tensor map and raises `ValueError` if no mapping is found. [utils/convert-hf-to-gguf-bitnet.py:110-114]() |
| `set_gguf_parameters()` | Writes shared model metadata and maps `I2_S` to the file-type value used by this converter. [utils/convert-hf-to-gguf-bitnet.py:116-161]() |

Sources: [utils/convert-hf-to-gguf-bitnet.py:48-77](), [utils/convert-hf-to-gguf-bitnet.py:82-114](), [utils/convert-hf-to-gguf-bitnet.py:116-161]()

### Decide whether converter-specific behavior is needed

First check whether the target architecture can use the existing converter architecture and tensor-name map. A converter extension is needed when the existing architecture mapping cannot represent the checkpoint’s tensor names or when model-specific conversion behavior is required. The supplied excerpt establishes the base mapping and metadata mechanisms, but does not include the converter’s concrete model subclasses, registration mechanism, or tensor-writing implementation; inspect those in the full file before choosing an extension point. [utils/convert-hf-to-gguf-bitnet.py:48-69](), [utils/convert-hf-to-gguf-bitnet.py:97-114](), [utils/convert-hf-to-gguf-bitnet.py:163-165]()

Sources: [utils/convert-hf-to-gguf-bitnet.py:48-69](), [utils/convert-hf-to-gguf-bitnet.py:97-114](), [utils/convert-hf-to-gguf-bitnet.py:163-165]()

---

## Model Conversion Pipeline

### Quantization path selected by `prepare_model()`

`prepare_model()` constructs the expected output filename as `ggml-model-<quant_type>.gguf`. If that file does not exist or is empty, TL-prefixed quantization types invoke `utils/convert-hf-to-gguf-bitnet.py` with the selected output type and `--quant-embd`. Other quantization types first produce an F32 GGUF and then call `llama-quantize` with `I2_S`. The I2_S invocation differs by platform path and by whether `quant_embd` is enabled. [setup_env.py:115-156]()

If the expected GGUF already exists and is non-empty, `prepare_model()` logs that it already exists rather than running conversion. For a local model directory, it exits if the directory does not exist. [setup_env.py:127-156]()

**Diagram: `prepare_model()` conversion decisions**

```mermaid
flowchart TD
    start["prepare_model()"]
    repo{"args.hf_repo provided?"}
    download["huggingface-cli download"]
    local{"model_dir exists?"}
    output["ggml-model-<quant_type>.gguf"]
    present{"output exists and non-empty?"}
    type{"quant_type starts with tl?"}
    convert_tl["convert-hf-to-gguf-bitnet.py"]
    convert_f32["convert-hf-to-gguf-bitnet.py --outtype f32"]
    quantize["llama-quantize I2_S"]
    done["GGUF ready"]

    start --> repo
    repo -->|"Yes"| download
    repo -->|"No"| local
    local -->|"No"| done
    local -->|"Yes"| output
    download --> output
    output --> present
    present -->|"Yes"| done
    present -->|"No"| type
    type -->|"Yes"| convert_tl
    type -->|"No"| convert_f32
    convert_f32 --> quantize
    convert_tl --> done
    quantize --> done
```

The missing-local-directory branch logs an error and exits; the diagram’s terminal node indicates termination rather than successful GGUF creation in that case. [setup_env.py:121-139](), [setup_env.py:132-156]()

Sources: [setup_env.py:115-156]()

### Converter input and shared metadata

The base converter determines whether the checkpoint is safetensors, counts model parts, loads hyperparameters, initializes the writer and tensor map, then exposes tensor iteration and common GGUF metadata methods. These mechanisms provide the shared path a model-specific converter must fit into; the supplied excerpt does not show the full tensor-writing or concrete model-dispatch path. [utils/convert-hf-to-gguf-bitnet.py:51-64](), [utils/convert-hf-to-gguf-bitnet.py:82-95](), [utils/convert-hf-to-gguf-bitnet.py:116-165]()

Sources: [utils/convert-hf-to-gguf-bitnet.py:51-64](), [utils/convert-hf-to-gguf-bitnet.py:82-95](), [utils/convert-hf-to-gguf-bitnet.py:116-165]()

---

## Code Generation Notes

`utils/codegen_tl2.py` defines `gen_ctor_code()`, which builds C++ source text. The shown generated source includes `ggml-bitnet.h`, alignment allocation helpers, AVX2-oriented helper functions, `per_tensor_quant()`, `partial_max_reset()`, and the beginning of the templated `three_lut_ctor()`. These are TL2 code-generation implementation details; the supplied excerpt does not show the script’s command-line handling or how `setup_env.py` invokes it. [utils/codegen_tl2.py:1-30](), [utils/codegen_tl2.py:31-77](), [utils/codegen_tl2.py:78-105]()

Do not assume a new model requires changes to `codegen_tl2.py` merely because its architecture is new. The visible setup code points to model names and pre-tuned kernel assets, while `codegen_tl2.py` contains kernel-constructor generation. Determine whether the model needs different kernel configuration, generated source, or converter behavior by tracing the full `gen_code()` implementation and the model’s tensor shapes. [setup_env.py:162-176](), [utils/codegen_tl2.py:5-30](), [utils/codegen_tl2.py:105-125]()

Sources: [setup_env.py:162-176](), [utils/codegen_tl2.py:1-30](), [utils/codegen_tl2.py:31-105]()

---

## Testing Your New Model

### Validation sequence

Validate the model registration, download or local-directory handling, conversion, and generated GGUF. The visible setup code writes command logs under `args.log_dir` when `run_command()` is called with a `log_step`; conversion and download use that mechanism. [setup_env.py:98-113](), [setup_env.py:121-156]()

| Check | Expected evidence |
|---|---|
| Repository registration | The repository identifier resolves to a `model_name` in `SUPPORTED_HF_MODELS`. [setup_env.py:13-65](), [setup_env.py:93-96]() |
| Download or local input | The Hugging Face path downloads into the model-specific directory; the local path must exist. [setup_env.py:121-131]() |
| Conversion | The selected quantization type reaches the expected conversion branch. [setup_env.py:132-152]() |
| Output | The expected `ggml-model-<quant_type>.gguf` exists and is non-empty. [setup_env.py:132-156]() |
| Pre-tuned ARM64 TL1, if used | The model-specific preset directory contains the files copied by the visible branch. [setup_env.py:167-175]() |

The supplied excerpts do not include `setup_env.py` argument parsing or inference command definitions, so this page does not prescribe a complete command sequence. Verify the available arguments and inference procedure in the full repository. [setup_env.py:1-10](), [setup_env.py:162-176]()

Sources: [setup_env.py:13-65](), [setup_env.py:93-113](), [setup_env.py:115-156](), [setup_env.py:162-176]()

---

## Common Issues and Solutions

### Repository lookup or model-name mismatch

`get_model_name()` indexes `SUPPORTED_HF_MODELS` using `args.hf_repo`; a repository identifier without a corresponding entry cannot provide the mapped `model_name`. Confirm that the repository key and local name are correct. [setup_env.py:13-65](), [setup_env.py:93-96]()

Sources: [setup_env.py:13-65](), [setup_env.py:93-96]()

### Missing local model directory

When no Hugging Face repository is supplied, `prepare_model()` checks whether `args.model_dir` exists and exits after logging an error if it does not. [setup_env.py:115-131]()

Sources: [setup_env.py:115-131]()

### Unsupported or missing pre-tuned kernel directory

In the visible ARM64 pre-tuned path, `gen_code()` looks for `preset_kernels/<model_name>` and exits if the directory is absent. For TL1, it copies the preset kernel header and INI configuration into `include/`. [setup_env.py:162-175]()

Sources: [setup_env.py:162-175]()

### Tensor mapping failure

`map_tensor_name()` raises `ValueError` if the architecture’s tensor map cannot map a checkpoint tensor name. Check the model’s tensor naming and the architecture selected for the GGUF writer before extending conversion behavior. [utils/convert-hf-to-gguf-bitnet.py:62-64](), [utils/convert-hf-to-gguf-bitnet.py:97-114]()

Sources: [utils/convert-hf-to-gguf-bitnet.py:62-64](), [utils/convert-hf-to-gguf-bitnet.py:97-114]()

---

## Summary Checklist

- [ ] Add the Hugging Face repository identifier and local `model_name` to `SUPPORTED_HF_MODELS`. [setup_env.py:13-65]()
- [ ] Confirm `get_model_name()` resolves the expected name for both repository-based and local-directory inputs. [setup_env.py:93-96]()
- [ ] Confirm the target architecture and quantization type are compatible with the host architecture mapping. [setup_env.py:67-91]()
- [ ] Trace the complete `gen_code()` implementation before adding model-specific kernel configuration; only its initial ARM64 pre-tuned path is shown here. [setup_env.py:162-176]()
- [ ] Confirm the converter’s architecture, tensor-name map, hyperparameter keys, and checkpoint tensor names handle the model. [utils/convert-hf-to-gguf-bitnet.py:51-77](), [utils/convert-hf-to-gguf-bitnet.py:97-114]()
- [ ] Run conversion and verify the expected GGUF exists and is non-empty. [setup_env.py:132-156]()
- [ ] Validate any pre-tuned ARM64 TL1 preset files when using that path. [setup_env.py:167-175]()

Sources: [setup_env.py:13-91](), [setup_env.py:93-96](), [setup_env.py:115-156](), [setup_env.py:162-176](), [utils/convert-hf-to-gguf-bitnet.py:48-77](), [utils/convert-hf-to-gguf-bitnet.py:97-114]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [include/ggml-bitnet.h](include/ggml-bitnet.h)
- [src/README.md](src/README.md)
- [src/ggml-bitnet-mad.cpp](src/ggml-bitnet-mad.cpp)
- [utils/convert-bitnet-embedding-to-gguf.py](utils/convert-bitnet-embedding-to-gguf.py)

</details>



## Purpose and scope

This page defines terms used in BitNet.cpp and its supplied CPU-kernel and embedding-conversion documentation. It distinguishes model and file-format terminology from operations and kernel strategies, and points to the code or documentation where each term appears. The available source excerpts do not define every term listed in the requested glossary; those cases are identified rather than inferred. [README.md:50-56](); [src/README.md:1-17](); [src/ggml-bitnet-mad.cpp:51-96](); [utils/convert-bitnet-embedding-to-gguf.py:26-40]()

Sources: [README.md:50-56](); [src/README.md:1-17](); [src/ggml-bitnet-mad.cpp:51-96](); [utils/convert-bitnet-embedding-to-gguf.py:26-40]()

## Terms at a glance

| Term | Meaning in this codebase | Code or documentation pointer |
|---|---|---|
| BitNet b1.58 | A ternary-weight model family described as using 1.58 bits per weight; BitNet.cpp is presented as an inference framework for these models. [README.md:50-56](); [README.md:62-68]() | [README.md:50-56](); [README.md:62-68]() |
| I2_S | A GGML quantization type with CPU quantization and dot-product support in the supplied implementation. [src/ggml-bitnet-mad.cpp:11-15](); [src/ggml-bitnet-mad.cpp:51-96](); [src/ggml-bitnet-mad.cpp:198-203]() | `quantize_i2_s`, `ggml_vec_dot_i2_i8_s_1x1` |
| TL1 / TL2 | Names for architecture-specific lookup-table kernel variants exposed through build-conditioned declarations. The supplied header does not include their kernel implementations. [include/ggml-bitnet.h:41-48]() | `GGML_BITNET_ARM_TL1`, `GGML_BITNET_X86_TL2`, `ggml_qgemm_lut`, `ggml_preprocessor` |
| GGUF | The model container format used by the embedding conversion utility; the converter maps Hugging Face tensor names to GGUF names and writes tokenizer metadata. [utils/convert-bitnet-embedding-to-gguf.py:17-22](); [utils/convert-bitnet-embedding-to-gguf.py:26-40](); [utils/convert-bitnet-embedding-to-gguf.py:94-103]() | `build_tensor_name_map`, `get_vocab_base_pre` |
| W2A8 | A weight-and-activation computation strategy named in the CPU optimization documentation. The supplied excerpt does not specify its numeric representation or implementation details. [src/README.md:7-8]() | Documentation term; implementation not shown in supplied excerpts |
| Q6_K | A GGML quantization format recommended for embedding layers in the CPU optimization documentation. [src/README.md:16-17](); [src/README.md:33-46](); [src/README.md:113-148]() | `setup_env.py --quant-embd` usage described in documentation |
| GEMM / GEMV | Matrix-matrix and matrix-vector operations, respectively; the documentation associates GEMM with prompt processing and GEMV with token generation. [src/README.md:79-85]() | I2_S operations integrated into the llama.cpp compute graph |
| ACT_PARALLEL | A compile-time selection in `quantize_i2_s` for an activation-parallel quantization path. [src/ggml-bitnet-mad.cpp:51-58]() | `#if defined(ACT_PARALLEL)` |
| Prefill | The prompt-processing workload, contrasted with token generation; embedding-model performance is reported for prefill. [src/README.md:79-85](); [README.md:20-24](); [README.md:75-83]() | Prompt-processing workload |
| T-MAC | The supplied excerpts do not define this term or identify a corresponding code entity. No implementation meaning is asserted here. | No supporting source in the supplied excerpts |

Sources: [README.md:50-56](); [README.md:62-68](); [README.md:20-24](); [README.md:75-83](); [src/README.md:7-17](); [src/README.md:33-46](); [src/README.md:79-85](); [src/README.md:113-148](); [src/ggml-bitnet-mad.cpp:11-15](); [src/ggml-bitnet-mad.cpp:51-96](); [src/ggml-bitnet-mad.cpp:198-203](); [include/ggml-bitnet.h:41-48](); [utils/convert-bitnet-embedding-to-gguf.py:17-40](); [utils/convert-bitnet-embedding-to-gguf.py:94-103]()

## Model and quantization terms

### BitNet b1.58 and ternary weights

BitNet b1.58 denotes the ternary, 1.58-bit model family described in the project overview. The README characterizes BitNet.cpp as an inference framework for 1-bit LLMs, including BitNet b1.58, and describes the official 2B model as ternary and trained on 4 trillion tokens. [README.md:50-56](); [README.md:62-68]()

The “1.58-bit” description is a model/weight representation label, not a claim that every runtime tensor or operation uses exactly 1.58 physical bits. The supplied CPU code identifies `GGML_TYPE_I2_S` as the type passed to `ggml_row_size` and packs values into two-bit fields; it also stores a scale. [src/ggml-bitnet-mad.cpp:51-55](); [src/ggml-bitnet-mad.cpp:74-96]()

Sources: [README.md:50-56](); [README.md:62-68](); [src/ggml-bitnet-mad.cpp:51-55](); [src/ggml-bitnet-mad.cpp:74-96]()

### I2_S

`I2_S` is the GGML type identifier `GGML_TYPE_I2_S` used in the supplied CPU implementation. `quantize_i2_s` calculates a maximum-magnitude scale, maps values to three code values, packs those values into bytes, stores the scale after the packed data, and returns a size including an alignment allowance. [src/ggml-bitnet-mad.cpp:51-96]()

The source comments associate the intermediate codes `0`, `1`, and `2` with `-1`, `0`, and `1`, respectively. The packing arrangement differs by branch: the AVX-family non-`ACT_PARALLEL` path packs four rows into one byte, while the AVX-family `ACT_PARALLEL` path and the NEON path pack values from groups into bytes. [src/ggml-bitnet-mad.cpp:74-87](); [src/ggml-bitnet-mad.cpp:97-149](); [src/ggml-bitnet-mad.cpp:151-194]()

The block size is architecture-conditioned in this file: `QK_I2_S` is 128 under the listed x86 SIMD feature macros and 64 under `__ARM_NEON`. The dot-product function `ggml_vec_dot_i2_i8_s_1x1` accepts the I2_S data and signed 8-bit values in the shown AVX2 branch. [src/ggml-bitnet-mad.cpp:11-15](); [src/ggml-bitnet-mad.cpp:198-203]()

Sources: [src/ggml-bitnet-mad.cpp:11-15](); [src/ggml-bitnet-mad.cpp:51-96](); [src/ggml-bitnet-mad.cpp:97-149](); [src/ggml-bitnet-mad.cpp:151-194](); [src/ggml-bitnet-mad.cpp:198-203]()

### TL1 and TL2

`TL1` and `TL2` appear in `include/ggml-bitnet.h` as architecture-conditioned interfaces. When `GGML_BITNET_ARM_TL1` is defined, the header declares `ggml_qgemm_lut` and `ggml_preprocessor` with ARM-TL1 signatures. When `GGML_BITNET_X86_TL2` is defined, it declares those names with x86-TL2 signatures, including additional parameters such as `bs`, `BK`, and separate two-/three-bit lookup tables. [include/ggml-bitnet.h:41-48]()

These declarations establish the integration points and conditional names, but the supplied header does not define the functions’ bodies or explain the full TL1/TL2 encoding and execution algorithms. [include/ggml-bitnet.h:41-48]()

Sources: [include/ggml-bitnet.h:41-48]()

### GGUF

`GGUF` is the model-file format used by the embedding conversion utility. The converter imports `gguf`, optionally adds a repository-local `gguf-py` directory to the Python import path, and defines `build_tensor_name_map` to translate Hugging Face tensor names such as `embed_tokens.weight` into GGUF names such as `token_embd.weight`. [utils/convert-bitnet-embedding-to-gguf.py:17-40]()

The utility also handles tokenizer identity: `get_vocab_base_pre` tokenizes a test string, hashes the resulting token sequence, and uses recognized hashes to select a tokenizer pre-tokenizer name for GGUF metadata. [utils/convert-bitnet-embedding-to-gguf.py:94-103](); [utils/convert-bitnet-embedding-to-gguf.py:108-141]()

Sources: [utils/convert-bitnet-embedding-to-gguf.py:17-40](); [utils/convert-bitnet-embedding-to-gguf.py:94-103](); [utils/convert-bitnet-embedding-to-gguf.py:108-141]()

### W2A8

`W2A8` is the name used by the CPU optimization documentation for a vector-dot kernel with weight and activation computation. The documentation says that parallel processing of weights and activations was implemented in this kernel, but the supplied excerpt does not define the bit widths represented by “2” and “8,” nor does it provide the kernel’s source location. [src/README.md:7-8]()

Accordingly, this glossary uses `W2A8` only as the project’s documented kernel label and does not infer a specific storage layout or arithmetic implementation from the name. [src/README.md:7-8]()

Sources: [src/README.md:7-8]()

### Q6_K and embedding quantization

`Q6_K` is the embedding quantization format selected by the CPU optimization documentation after evaluating memory footprint, perplexity, and inference speed. The documented setup path is `setup_env.py --quant-embd`; the manual path invokes `build/bin/llama-quantize` with `--token-embedding-type Q6_K`. [src/README.md:33-46](); [src/README.md:113-148]()

In this context, embedding quantization applies to the token-embedding tensor rather than changing the documented I2_S matrix-kernel format. The manual command names the embedding type separately and supplies `I2_S` as another argument to the quantizer. [src/README.md:43-46]()

Sources: [src/README.md:33-46](); [src/README.md:113-148]()

## Operations and execution workloads

### GEMM and GEMV

`GEMM` means the matrix-matrix operation used in the documentation’s description of prompt processing; `GEMV` means the matrix-vector operation associated with token generation. The documentation says I2_S GEMM and GEMV operations are integrated into the GGML library and llama.cpp compute graph, with configurable block sizes for tiling. [src/README.md:79-85]()

The CPU optimization documentation also distinguishes configurable GEMM and GEMV block sizes and parallelism levels, controlled through `include/gemm-config.h`. Its example configuration names `ROW_BLOCK_SIZE`, `COL_BLOCK_SIZE`, and `PARALLEL_SIZE`. [src/README.md:13-14](); [src/README.md:21-31]()

Sources: [src/README.md:13-14](); [src/README.md:21-31](); [src/README.md:79-85]()

### Prefill and token generation

`Prefill` is the prompt-processing phase: the CPU optimization documentation contrasts GEMM for prompt processing with GEMV for token generation. For embedding models, the README reports prefill speedups, and explicitly describes those measurements as prefill performance. [src/README.md:79-85](); [README.md:20-24](); [README.md:75-83]()

In the supplied materials, prefill is a workload label, not a function name. The excerpts do not provide a runtime function that marks the transition from prompt processing to autoregressive token generation. [src/README.md:79-85]()

Sources: [src/README.md:79-85](); [README.md:20-24](); [README.md:75-83]()

### ACT_PARALLEL

`ACT_PARALLEL` is a compile-time conditional in `quantize_i2_s`. In the AVX-family branch, defining it selects the path beginning at the `#if defined(ACT_PARALLEL)` guard; otherwise, the alternative branch asserts that `nrow` is divisible by four and packs four rows per output byte. [src/ggml-bitnet-mad.cpp:51-58](); [src/ggml-bitnet-mad.cpp:97-149]()

The optimization documentation describes activation parallelism as building on weight parallelism and amortizing I2_S weight-unpacking cost across multiple activation elements. It recommends activation parallelism for I2_S and says the current kernel defaults to it. [src/README.md:50-58]()

Sources: [src/ggml-bitnet-mad.cpp:51-58](); [src/ggml-bitnet-mad.cpp:97-149](); [src/README.md:50-58]()

### Weight parallelism and activation parallelism

The optimization documentation defines weight parallelism as processing multiple weight rows or columns in one kernel call, reducing kernel-launch overhead. It describes activation parallelism as reusing the I2_S unpacking work across multiple activation elements. [src/README.md:50-58]()

These terms describe parallelization strategies, not model formats. In the documentation’s benchmark discussion, the relative result depends on the matrix/workload size; activation parallelism is recommended for I2_S because of the unpacking cost it amortizes. [src/README.md:50-58](); [src/README.md:60-75]()

Sources: [src/README.md:50-58](); [src/README.md:60-75]()

### T-MAC

The supplied file excerpts do not contain a definition, declaration, or implementation named `T-MAC`. It is therefore listed as an unresolved term here; the available evidence does not support assigning it an algorithm, kernel role, or relationship to `TL1` or `TL2`.

Sources: No supporting source in the supplied excerpts.

## Natural-language terms mapped to code entities

The diagrams below map documentation vocabulary to names that can be searched in the supplied files. They summarize only relationships stated in those excerpts.

### I2_S conversion and CPU execution

**Diagram: I2_S glossary terms mapped to implementation identifiers**

```mermaid
flowchart LR
    A["Ternary BitNet weights"] --> B["I2_S"]
    B --> C["GGML_TYPE_I2_S"]
    C --> D["ggml_row_size"]
    B --> E["quantize_i2_s"]
    E --> F["ACT_PARALLEL"]
    E --> G["QK_I2_S"]
    B --> H["ggml_vec_dot_i2_i8_s_1x1"]
    I["Prompt processing"] --> J["GEMM"]
    K["Token generation"] --> L["GEMV"]
    J --> M["src/README.md"]
    L --> M
    H --> N["src/ggml-bitnet-mad.cpp"]
    E --> N
```

The diagram connects the documented BitNet/I2_S terminology to the type and function names in `src/ggml-bitnet-mad.cpp`, and connects the GEMM/GEMV workload terminology to the CPU optimization documentation. [README.md:50-56](); [src/ggml-bitnet-mad.cpp:51-55](); [src/ggml-bitnet-mad.cpp:198-203](); [src/README.md:79-85]()

Sources: [README.md:50-56](); [src/ggml-bitnet-mad.cpp:51-55](); [src/ggml-bitnet-mad.cpp:198-203](); [src/README.md:79-85]()

### Embedding conversion and GGUF naming

**Diagram: embedding-model vocabulary mapped to converter entities**

```mermaid
flowchart LR
    A["Hugging Face tensor names"] --> B["build_tensor_name_map"]
    B --> C["GGUF tensor names"]
    D["embed_tokens.weight"] --> B
    B --> E["token_embd.weight"]
    F["Tokenizer"] --> G["get_vocab_base_pre"]
    G --> H["tokenizer.ggml.pre"]
    I["Embedding quantization"] --> J["Q6_K"]
    K["Embedding model prefill"] --> L["Prefill workload"]
    M["utils/convert-bitnet-embedding-to-gguf.py"] --> B
    M --> G
    N["src/README.md"] --> J
```

The converter defines the Hugging Face-to-GGUF tensor mapping and tokenizer pre-tokenizer identification; the separate CPU optimization documentation names Q6_K as the recommended embedding quantization format. [utils/convert-bitnet-embedding-to-gguf.py:26-40](); [utils/convert-bitnet-embedding-to-gguf.py:94-103](); [src/README.md:113-148]()

Sources: [utils/convert-bitnet-embedding-to-gguf.py:26-40](); [utils/convert-bitnet-embedding-to-gguf.py:94-103](); [src/README.md:113-148]()

## Kernel and format reference

| Name | Category | What the supplied source establishes |
|---|---|---|
| `GGML_TYPE_I2_S` | GGML tensor type | Used by `quantize_i2_s` to obtain a row size. [src/ggml-bitnet-mad.cpp:51-55]() |
| `QK_I2_S` | Block-size macro | Defined as 128 for the listed x86 SIMD macros and 64 for NEON. [src/ggml-bitnet-mad.cpp:11-15]() |
| `quantize_i2_s` | Quantization function | Computes a scale, creates ternary-valued intermediate codes, packs values, and stores the scale. [src/ggml-bitnet-mad.cpp:51-96]() |
| `ggml_vec_dot_i2_i8_s_1x1` | Dot-product function | The shown AVX2 branch reads I2_S data as bytes and activations as signed 8-bit values. [src/ggml-bitnet-mad.cpp:198-203]() |
| `GGML_BITNET_ARM_TL1` | Build condition | Enables the ARM-TL1 `ggml_qgemm_lut` and `ggml_preprocessor` declarations. [include/ggml-bitnet.h:41-44]() |
| `GGML_BITNET_X86_TL2` | Build condition | Enables the x86-TL2 declarations for `ggml_qgemm_lut` and `ggml_preprocessor`. [include/ggml-bitnet.h:45-48]() |
| `build_tensor_name_map` | Converter function | Builds a Hugging Face tensor-name to GGUF tensor-name mapping. [utils/convert-bitnet-embedding-to-gguf.py:36-40]() |
| `get_vocab_base_pre` | Converter function | Identifies a tokenizer pre-tokenizer using a tokenized test string and its hash. [utils/convert-bitnet-embedding-to-gguf.py:94-103]() |

Sources: [src/ggml-bitnet-mad.cpp:11-15](); [src/ggml-bitnet-mad.cpp:51-96](); [src/ggml-bitnet-mad.cpp:198-203](); [include/ggml-bitnet.h:41-48](); [utils/convert-bitnet-embedding-to-gguf.py:36-40](); [utils/convert-bitnet-embedding-to-gguf.py:94-103]()