<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · extra page edgellmKernels Library · fetched 2026-11-22 -->

# edgellmKernels Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/cudaMacros.h](cpp/common/cudaMacros.h)
- [cpp/common/cudaUtils.h](cpp/common/cudaUtils.h)

</details>



## Purpose and Scope

The `edgellmKernels` library is a foundational static library that provides CUDA kernel implementations and common utilities shared across the TensorRT-Edge-LLM codebase. This library serves as a low-level compute layer, containing optimized CUDA kernels for attention mechanisms (FMHA, XQA, QSA, and the specialized Gemma4 Audio Attention), Mixture of Experts (MoE), Mamba architectures, Gated Delta Net (GDN), and speculative decoding kernels, alongside hardware configuration and memory management utilities.

Starting in version 0.10.0, the library heavily utilizes the **CuTe DSL** (Domain Specific Language) for generating high-performance kernels for Blackwell (SM100/101/110) and Hopper architectures, replacing legacy cubin-based implementations for FMHA-v2 [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.h:58-59]().

Sources: [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.h:58-59]()

## Common CUDA Utilities and Feature Macros

The library provides central infrastructure headers for CUDA feature detection, device querying, and execution context management.

### CUDA Feature Detection (`cudaMacros.h`)
To prevent scattering conditional compilation checks across the codebase, `cpp/common/cudaMacros.h` normalizes host `CUDA_VERSION` and `__CUDACC_VER_MAJOR__`/`__CUDACC_VER_MINOR__` into `EDGELLM_CUDA_VERSION`, defining compile-time feature gates:
- `SUPPORTS_FP8`: Enabled when `EDGELLM_CUDA_VERSION >= 11080`, automatically including `<cuda_fp8.h>` [cpp/common/cudaMacros.h:52-57]().
- `SUPPORTS_CLUSTER_LAUNCH` and `SUPPORTS_PROGRAMMATIC_DEPENDENT_LAUNCH`: Configured for CUDA 11.8+ architectures [cpp/common/cudaMacros.h:59-69]().
- `SUPPORTS_FP4`: Enabled for CUDA 12.8+ (`EDGELLM_CUDA_VERSION >= 12080`), including `<cuda_fp4.h>` for NVFP4 operations [cpp/common/cudaMacros.h:71-76]().

### Runtime CUDA Utilities (`cudaUtils.h`)
The `cpp/common/cudaUtils.h` header supplies lightweight host and device execution helpers:
- `divUp(a, n)`: Computes ceiling division `(a + n - 1) / n` [cpp/common/cudaUtils.h:39-45]().
- `getSMVersion()`: Queries and caches the compute capability as an integer (e.g., `89` for SM 8.9) [cpp/common/cudaUtils.h:55-68]().
- `getDeviceMultiProcessorCount()`: Queries the hardware multiprocessor count once, used for sizing persistent grid layouts in CuTe DSL kernels [cpp/common/cudaUtils.h:82-97]().
- `instantiateCudaGraph()`: Abstracts API differences between pre-12.0 and post-12.0 `cudaGraphInstantiate` signatures [cpp/common/cudaUtils.h:110-117]().
- `CudaDeviceGuard`: RAII scope guard that switches the active CUDA thread device and safely restores the previous device on destruction [cpp/common/cudaUtils.h:167-200]().

Sources: [cpp/common/cudaMacros.h:27-76](), [cpp/common/cudaUtils.h:39-200]()

## Data Vectorization and Memory Access

A core utility within the library is the `DVec` template, which provides efficient vectorized memory load/store operations for CUDA kernels. This abstraction is specialized for various data types to ensure optimal memory coalescing and bandwidth utilization on edge platforms.

| Specialization | Vector Size | Hardware Instruction / Type | Primary Use Case |
| :--- | :--- | :--- | :--- |
| `DVec<float>` | 8 | 2x `float4` (32 bytes) | Cos/Sin cache loading [cpp/kernels/common/vectorizedTypes.cuh:71-74]() |
| `DVec<half>` | 8 | `uint4` (16 bytes) | Half-precision KV cache access [cpp/kernels/common/vectorizedTypes.cuh:118-121]() |
| `DVec<__nv_bfloat16>` | 8 | `uint4` (16 bytes) | BF16 memory access [cpp/kernels/common/vectorizedTypes.cuh:162-165]() |
| `DVec<uint8_t>` | 16 | `uint4` (16 bytes) | Byte-granularity copies / FP8 KV [cpp/kernels/common/vectorizedTypes.cuh:202-205]() |

Sources: [cpp/kernels/common/vectorizedTypes.cuh:39-218]()

### Component Interaction and Dispatch

The library provides high-level "Runner" classes that encapsulate the complexity of CUDA kernel configuration, resource management, and dispatch.

Diagram: Natural Language to Code Entity Space for Kernel Dispatch
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Prefill["PrefillPhaseAttention"]
        AudioAttn["Gemma4AudioAttention"]
        VectorOps["VectorizedMemoryAccess"]
        Argmax["GreedyTokenSelection"]
    end

    subgraph "CodeEntitySpace"
        Prefill --> CFH["CuteDslFMHARunner"]
        AudioAttn --> GAA["gemma4AudioAttentionForward"]
        VectorOps --> DV["DVec<T>"]
        Argmax --> IR["invokeRowwiseArgmax"]
        
        CFH --> LKM["LazyKernelModule"]
        GAA --> FCK["fusedChunkKernel"]
    end
```

Sources: [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:51-52](), [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.h:69-71](), [cpp/kernels/common/vectorizedTypes.cuh:40-41](), [cpp/kernels/common/argmaxKernel.h:47-48]()

## CuTe DSL FMHA Runners

The library provides unified runners for CuTe DSL compiled FMHA kernels, specialized for different hardware generations and attention variants.

### CuteDslFMHARunner (Blackwell SM100+)
This runner targets NVIDIA Blackwell architectures. It supports two primary modes:
1. **LLM Mode**: Batched Q + combined/paged KV cache with causal masking and optional sliding window [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:43-44]().
2. **ViT Mode**: Packed variable-length separate Q/K/V with bidirectional attention [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:46-47]().

It includes specialized support for **FP8 input** with FP16 output, as well as **skip-softmax (BLASST)** variants which approximate the attention calculation by skipping negligible KV tiles [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:94-98]().

### CuteDslFMHAV2Runner (SM80 to SM121)
The `CuteDslFMHAV2Runner` provides a broader compatibility range, covering Ampere through Blackwell. It implements several mask contracts:
* `kCAUSAL` and `kSLIDING_CAUSAL` for standard LLM prefill [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.h:47-48]().
* `kPADDING` for dense non-causal attention [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.h:49]().
* `kVISION_BLOCK` for Gemma4 vision-block attention, supporting same-image-block logic [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.h:50](), [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.h:109-112]().

#### Implementation Detail: Lazy Module Loading
Both runners utilize `LazyKernelModule` to manage AOT-compiled kernel variants. Kernels are only loaded into the CUDA context when `preflightLlm()` or `preflightPaged()` is called, ensuring minimal memory footprint for unused variants [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.cpp:44-48](), [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.cpp:80-84]().

Sources: [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:39-140](), [cpp/kernels/contextAttentionKernels/cuteDslFMHAV2Runner.h:44-116](), [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.cpp:57-98]()

## Gemma4 Audio Attention

The library includes a highly specialized fused kernel for the Gemma 4 audio-encoder tower. This kernel handles chunked local attention with query-dependent relative-position scores.

### Kernel Features
- **Fused Operations**: Fuses Q/K scaling, content scores, relative-position scores (with Transformer-XL style shift), tanh soft-cap, masking, softmax, and value mixing into a single kernel [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.cu:19-58]().
- **Shared Memory Staging**: Uses shared memory to stage scaled Q, K, V, and P (relative key) tensors. It utilizes a padded row stride (`LDS = D + 2`) to avoid bank conflicts [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.cu:143-162]().
- **Specialized Configuration**: Optimized for Gemma 4 audio defaults: `chunkSize=12`, `leftHorizon=12`, `contextSize=24`, and `headDim=128` [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.h:36-42]().

Diagram: Data Flow for Gemma4 Audio Fused Kernel
```mermaid
graph TD
    subgraph "Gemma4AudioAttentionLogic"
        IN["Input: qRaw, kRaw, v, relKey, gamma"]
        SC["Scaling: Q = qRaw * softplus(gamma), K = kRaw * kScale"]
        CS["Content Score: AC = Q * K.T"]
        RS["Relative-Pos Score: BD = RelShift(Q * P.T)"]
        CAP["Soft-Cap: S = tanh((AC + BD) / cap)"]
        SMX["Softmax: A = exp(S) / sum(exp(S))"]
        OUT["Value Mix: O = A * V"]
    end
    
    IN --> SC
    SC --> CS
    CS --> CAP
    RS --> CAP
    CAP --> SMX
    SMX --> OUT
```

Sources: [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.cu:19-58](), [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.h:36-71]()

## Common Utility Kernels

### Argmax Kernel
The library provides a bit-stable row-wise `argmax` implementation (`invokeRowwiseArgmax`).
* **Tie-breaking**: Resolves ties to the **lowest** column index to match PyTorch greedy reference behavior [cpp/kernels/common/argmaxKernel.h:31-33]().
* **Precision**: Performs comparisons in `float` even for `half` inputs to ensure stability across different launch shapes [cpp/kernels/common/argmaxKernel.h:35-37]().
* **Implementation**: Uses one block per row with intra-warp shuffle and shared-memory reduction [cpp/kernels/common/argmaxKernel.cu:64-98]().

### Attention Scaling
The library includes utilities to validate and resolve the `QK^T` multiplier (`attentionScale`). If no scale is provided, it defaults to `1.0 / sqrt(headSize)` [cpp/kernels/contextAttentionKernels/attentionScaleUtils.h:37-47]().

Sources: [cpp/kernels/common/argmaxKernel.h:28-48](), [cpp/kernels/common/argmaxKernel.cu:46-98](), [cpp/kernels/contextAttentionKernels/attentionScaleUtils.h:29-47]()

## Kernel Categories

### Attention Kernels
- **FMHA (Flash Multi-Head Attention)**: Memory-efficient attention for context phase, driven by CuTe DSL runners [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:51-52]().
- **XQA (eXtended Query Attention)**: Optimized for generation phase (decoding) across various precisions and cache layouts.
- **QSA Attention**: Specialized attention mechanisms for QSA architecture variants.
- **Gemma4 Audio Attention**: Specialized chunked attention for audio encoders [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.h:44-58]().
- **DFlash Kernels**: Support for target KV cache updates and speculative decoding tree attention.

### Specialized Architecture Kernels
- **MoE (Mixture of Experts)**: Kernels for gated activation, expert routing, and INT4/NVFP4 MoE quantization support.
- **Mamba / SSD**: Support for State Space Models (SSM) and Selective State Space models.
- **Gated Delta Net (GDN)**: Specialized kernels for linear attention variants.

### Sampling and Speculative Decoding Kernels
- Implements `Top-K`, `Top-P`, and `Temperature` scaling for token selection during the generation phase, along with tree verification kernels for speculative decoding strategies.

Sources: [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:51-52](), [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.h:44-58]()

## Build and Integration

### Precision Support
The library supports multiple precision types, including `half`, `__nv_bfloat16`, `float`, FP8 (`__nv_fp8_e4m3`), and NVFP4. For critical operations like Gemma4 audio attention, internal accumulation (scores and softmax) is performed in `fp32` to maintain numerical accuracy [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.h:54-56]().

### Runtime Integration
The `edgellmCore` library links `edgellmKernels` to provide the computational backbone for its high-level components. For instance, the `Decoder` coordinates the dispatch of FMHA/XQA runners, and the `Sampler` invokes sampling kernels or `invokeRowwiseArgmax` for final token selection.

Sources: [cpp/kernels/audioAttentionKernels/gemma4AudioAttention.h:52-58](), [cpp/kernels/contextAttentionKernels/cuteDslFMHARunner.h:51-52](), [cpp/kernels/common/argmaxKernel.h:47-48]()

---

