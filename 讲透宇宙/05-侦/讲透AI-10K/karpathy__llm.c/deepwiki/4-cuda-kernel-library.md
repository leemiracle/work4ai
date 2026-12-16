<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/llm.c · page 4 CUDA Kernel Library · fetched 2026-11-19 -->

# CUDA Kernel Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/cuda/Makefile](dev/cuda/Makefile)
- [dev/cuda/README.md](dev/cuda/README.md)
- [dev/cuda/benchmark_on_modal.py](dev/cuda/benchmark_on_modal.py)
- [dev/cuda/common.h](dev/cuda/common.h)
- [dev/cuda/global_norm.cu](dev/cuda/global_norm.cu)
- [dev/cuda/layernorm_backward.cu](dev/cuda/layernorm_backward.cu)
- [llmc/cuda_common.h](llmc/cuda_common.h)
- [llmc/cuda_utils.cuh](llmc/cuda_utils.cuh)

</details>



This page provides an overview of the CUDA Kernel Library in the `llm.c` codebase, which is responsible for the GPU acceleration that powers the efficient training of language models. This library includes highly optimized implementations of all the necessary neural network operations used in transformer architectures.

## Purpose and Design Philosophy

The CUDA Kernel Library provides the foundation for GPU-accelerated training in `llm.c` with these core design principles:

1.  **Performance-focused**: Each kernel is optimized for modern NVIDIA GPUs, often progressing from naive implementations to highly vectorized versions.
2.  **Educational Progression**: The `dev/cuda/` directory maintains a history of kernel optimizations (e.g., version 1 naive vs version 2 shared memory) to help developers understand the performance gains.
3.  **Precision Flexibility**: Native support for FP32, FP16, and BF16 (bfloat16) through the `floatX` abstraction.
4.  **Hardware Awareness**: Uses device properties (e.g., `cuda_num_SMs`, `cuda_threads_per_SM`) to calculate optimal grid sizes and fill the GPU efficiently.
5.  **128-bit Vectorization**: Extensive use of `Packed128` to force the compiler to use `LDG.128` and `STS.128` instructions for maximum bandwidth.

Sources: [dev/cuda/layernorm_backward.cu:7-12](), [dev/cuda/common.h:89-93](), [llmc/cuda_common.h:75-92]()

## Library Architecture

### Kernel Organization

The library is split between educational/development kernels and production-ready headers:

*   **Development Kernels (`dev/cuda/`)**: Standalone `.cu` files (e.g., `layernorm_forward.cu`, `matmul_forward.cu`) that include CPU references and multiple GPU kernel versions for benchmarking.
*   **Production Headers (`llmc/`)**: Optimized, reusable components like `llmc/cuda_common.h` and `llmc/cuda_utils.cuh` that are included in the main training orchestrator.

### Kernel Support Infrastructure

```mermaid
graph TD
    subgraph "Global Utilities [llmc/cuda_common.h]"
        Precision["PrecisionMode (FP32/FP16/BF16)"]
        ErrorCheck["cudaCheck / cublasCheck"]
        Nvtx["NvtxRange Profiling"]
    end
    
    subgraph "Device Utilities [llmc/cuda_utils.cuh]"
        Vector["Packed128 / load128 / store128"]
        Redux["warpReduceSum / blockReduce"]
        Cast["copy_and_cast_kernel"]
    end
    
    subgraph "Kernel Families"
        Attn["Attention Mechanisms (#4.1)"]
        LN["Layer Normalization (#4.2)"]
        MatMul["Matrix Multiplication (#4.3)"]
        Act["Activation Functions (#4.4)"]
    end

    Precision --> Vector
    Vector --> Attn
    Vector --> LN
    Redux --> LN
    Redux --> Act
    ErrorCheck --> MatMul
```

Sources: [llmc/cuda_common.h:75-79](), [llmc/cuda_utils.cuh:14-50](), [llmc/cuda_utils.cuh:146-184]()

## Core Components and Utilities

### Common Utilities (`common.h` / `cuda_common.h`)
These files provide the boilerplate for CUDA execution. Key features include:
*   **Warp/Block Reductions**: `warpReduceSum` uses `__shfl_xor_sync` for high-speed intra-warp communication, while `blockReduce` manages cross-warp synchronization via shared memory.
*   **Packed128**: A template struct `Packed128<ElementType>` aligned to 16 bytes. It forces 128-bit memory transactions, which is critical for saturating memory bandwidth in kernels like `layernorm` or `gelu`.
*   **Precision Abstraction**: `floatX` is used throughout the kernels to allow switching between `float`, `half`, and `__nv_bfloat16` without rewriting kernel logic.

### Global Norm and Reductions
For operations like gradient clipping, the library implements `global_norm.cu`. It demonstrates "grid-stride loops" where a fixed number of blocks (matching the GPU's SM count) iterate over the data to minimize tail effect and maximize occupancy.

```mermaid
flowchart TD
    subgraph "Reduction Hierarchy"
        T["Thread Accumulation"] --> W["Warp Reduce (__shfl_xor_sync)"]
        W --> B["Block Reduce (Shared Mem)"]
        B --> G["Global Atomic (atomicAdd)"]
    end
    
    subgraph "Code Entities"
        K1["norm_kernel1"] -- "Uses" --> CG["cooperative_groups"]
        K3["norm_kernel3"] -- "Uses" --> BR["blockReduce<warpReduceSum>"]
    end
```

Sources: [dev/cuda/common.h:16-54](), [llmc/cuda_utils.cuh:15-50](), [dev/cuda/global_norm.cu:94-106]()

## Kernel Families

The library is organized into specialized families, each covered in detail in their respective child pages:

*   **[Attention Mechanisms](#4.1)**: Covers `attention_forward.cu` and `attention_backward.cu`, including integration with cuDNN Flash Attention for production performance.
*   **[Layer Normalization](#4.2)**: Details the progression from naive `layernorm_forward` to optimized versions using shared memory and vectorized `f128` loads.
*   **[Matrix Multiplication](#4.3)**: Focuses on `matmul_forward` and `matmul_backward`, primarily leveraging `cuBLAS` and `cuBLASLt` for high-performance GEMM operations.
*   **[Activation Functions](#4.4)**: Includes element-wise operations like `gelu_forward`, `softmax_forward` (implementing the online softmax algorithm), and fused kernels like `fused_residual_forward`.

Sources: [dev/cuda/Makefile:33-73]()

## Benchmarking and Development

The library includes a `Makefile` in `dev/cuda/` to build individual kernel tests. These tests typically compare GPU results against a CPU reference (e.g., `layernorm_forward_cpu`) and report execution time in milliseconds.

For developers without local high-end GPUs, the `benchmark_on_modal.py` script allows running these kernels on cloud-based H100 or A100 instances using the Modal platform.

Sources: [dev/cuda/Makefile:1-33](), [dev/cuda/layernorm_backward.cu:27-67](), [dev/cuda/benchmark_on_modal.py:37-46]()

---

