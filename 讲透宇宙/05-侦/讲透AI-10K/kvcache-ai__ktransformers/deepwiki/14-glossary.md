<!-- source: DeepWiki mcp.deepwiki.com · repo kvcache-ai/ktransformers · page 14 Glossary · fetched 2026-11-19 -->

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