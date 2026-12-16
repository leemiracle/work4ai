<!-- source: DeepWiki mcp.deepwiki.com · repo OpenNMT/CTranslate2 · page 6 Hardware Optimization · fetched 2026-11-17 -->

# Hardware Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [include/ctranslate2/ops/ops.h](include/ctranslate2/ops/ops.h)
- [include/ctranslate2/utils.h](include/ctranslate2/utils.h)
- [src/cpu/backend.cc](src/cpu/backend.cc)
- [src/cpu/backend.h](src/cpu/backend.h)
- [src/cpu/cpu_info.cc](src/cpu/cpu_info.cc)
- [src/cpu/cpu_info.h](src/cpu/cpu_info.h)
- [src/cpu/cpu_isa.cc](src/cpu/cpu_isa.cc)
- [src/cpu/cpu_isa.h](src/cpu/cpu_isa.h)
- [src/cuda/utils.cc](src/cuda/utils.cc)
- [src/cuda/utils.h](src/cuda/utils.h)
- [src/ops/topk_gpu.cu](src/ops/topk_gpu.cu)
- [src/utils.cc](src/utils.cc)

</details>



This page documents the hardware optimization techniques and capabilities of CTranslate2, which enable efficient model inference across different computing platforms. Understanding these optimizations will help you achieve maximum performance from the library.

## Overview

CTranslate2 implements several hardware optimization techniques to accelerate Transformer model inference, including:

1. **CPU-specific optimizations** - Support for various backends (MKL, oneDNN, OpenBLAS, Ruy, Accelerate), architecture detection, and instruction set optimizations. For details, see [CPU Backends and ISA Dispatch](#6.1).
2. **GPU acceleration** - CUDA support, cuBLAS, cuDNN integration, and Flash Attention. For details, see [GPU Acceleration](#6.2).
3. **Quantization** - Reduced precision for weights (INT8, INT16, FP16, BF16, AWQ). For details, see [Quantization](#6.3).
4. **Memory optimization** - Dynamic memory management and caching allocators.
5. **Tensor parallelism** - Ability to split large models across multiple GPUs.

### Hardware Optimization Strategy

```mermaid
flowchart TD
    subgraph "Hardware Optimization Strategy"
        ModelLoading["Model Loading"] --> OptimizationConfig["Optimization Configuration"]
        OptimizationConfig --> HardwareDetection["Hardware Detection"]
        HardwareDetection --> BackendSelection["Backend Selection"]
        BackendSelection --> |"CPU"| CPUOptimization["CPU Optimizations"]
        BackendSelection --> |"GPU"| GPUOptimization["GPU Optimizations"]
        
        CPUOptimization --> CPUISAOptimization["ISA-Specific Code<br>(AVX/AVX2/AVX512/NEON)"]
        CPUOptimization --> CPUBackendDispatch["Backend Dispatch<br>(MKL/DNNL/OpenBLAS/etc.)"]
        
        GPUOptimization --> CUDALibraries["CUDA Libraries<br>(cuBLAS/cuDNN)"]
        GPUOptimization --> TensorParallelism["Tensor Parallelism"]
        GPUOptimization --> FlashAttention["Flash Attention"]
        
        MemoryOptimization["Memory Optimization"]
        QuantizationOptimization["Quantization"]
    end
```
**Sources:** [src/utils.cc:22-72](), [CMakeLists.txt:10-26]()

## Hardware Detection and Configuration

CTranslate2 detects the underlying hardware at runtime and automatically configures itself for optimal performance. This is primarily handled in `src/utils.cc` via `log_system_config()` [src/utils.cc:28-71]().

### CPU Architecture Detection

The library automatically detects the CPU architecture and available instruction sets:
- **x86-64**: Checks for SSE4.1, AVX, AVX2, and AVX512 support [src/cpu/cpu_info.cc:14-40]().
- **ARM64**: Checks for NEON support [src/cpu/cpu_info.cc:50-58]().

When `ENABLE_CPU_DISPATCH` is enabled in CMake [CMakeLists.txt:19](), the library selects the appropriate ISA implementation at runtime using the `CPU_ISA_DISPATCH` macro [src/cpu/cpu_isa.h:42-83]().

```mermaid
flowchart LR
    CPU["cpu::get_cpu_isa()"] --> ISACheck["ISA Capabilities Check"]
    ISACheck --> |"x86-64"| X86Features["cpu_supports_avx512/avx2/avx"]
    ISACheck --> |"ARM64"| ARMFeatures["cpu_supports_neon"]
    
    X86Features --> ISASelection["Optimal CpuIsa Selection"]
    ARMFeatures --> ISASelection
    
    ISASelection --> Dispatch["CPU_ISA_DISPATCH"]
    
    subgraph "ISA-specific Kernels"
        Kernel_GENERIC["CpuIsa::GENERIC"]
        Kernel_AVX["CpuIsa::AVX"]
        Kernel_AVX2["CpuIsa::AVX2"]
        Kernel_AVX512["CpuIsa::AVX512"]
        Kernel_NEON["CpuIsa::NEON"]
    end
    
    Dispatch --> Kernel_GENERIC
    Dispatch --> Kernel_AVX
    Dispatch --> Kernel_AVX2
    Dispatch --> Kernel_AVX512
    Dispatch --> Kernel_NEON
```
**Sources:** [src/cpu/cpu_info.cc:1-62](), [src/cpu/cpu_isa.h:1-84](), [src/utils.cc:34-46]()

### Build Configuration Options

CTranslate2 provides several build-time options to enable or disable specific hardware backends in `CMakeLists.txt` [CMakeLists.txt:10-25]():

| Option | Description | Default |
|--------|-------------|---------|
| `WITH_MKL` | Compile with Intel MKL backend | ON |
| `WITH_DNNL` | Compile with oneDNN backend | OFF |
| `WITH_ACCELERATE` | Compile with Apple Accelerate backend | OFF |
| `WITH_OPENBLAS` | Compile with OpenBLAS backend | OFF |
| `WITH_RUY` | Compile with Ruy backend | OFF |
| `WITH_CUDA` | Compile with CUDA backend | OFF |
| `WITH_CUDNN` | Compile with cuDNN backend | OFF |
| `WITH_TENSOR_PARALLEL` | Compile with NCCL and MPI for distributed inference | OFF |
| `WITH_FLASH_ATTN` | Compile with Flash Attention 2 support | OFF |

## CPU Optimization

CTranslate2 supports several optimized CPU backends for matrix multiplication (GEMM). The selection logic is defined in `cpu::get_gemm_backend` [src/cpu/backend.cc:50-90]().

| Backend | Implementation | Target Hardware |
|---------|----------------|-----------------|
| **Intel MKL** | `GemmBackend::MKL` | Intel CPUs (preferred for Intel) |
| **oneDNN** | `GemmBackend::DNNL` | Intel CPUs |
| **OpenBLAS** | `GemmBackend::OPENBLAS` | Generic x86 CPUs |
| **Ruy** | `GemmBackend::RUY` | ARM CPUs (AArch64) |
| **Accelerate** | `GemmBackend::ACCELERATE` | Apple Silicon / macOS |

For more details on runtime selection and threading, see [CPU Backends and ISA Dispatch](#6.1).

**Sources:** [src/cpu/backend.cc:33-90](), [src/utils.cc:47-57]()

## GPU Acceleration

GPU acceleration is implemented via CUDA (and HIP for AMD ROCm). Key features include:

- **cuBLAS & cuDNN**: Used for GEMM and convolution operations [src/cuda/utils.cc:100-154]().
- **Flash Attention**: Optimized attention kernels for reduced memory bandwidth [src/layers/flash_attention.cc:1-151]().
- **Dynamic Loading**: Option to load CUDA libraries at runtime [CMakeLists.txt:18]().
- **Tensor Parallelism**: Distributed inference across multiple GPUs using NCCL [src/cuda/utils.h:59-66]().

For more details on device management and compute capabilities, see [GPU Acceleration](#6.2).

**Sources:** [src/cuda/utils.cc:1-203](), [src/cuda/utils.h:1-145](), [src/ops/topk_gpu.cu:1-54]()

## Quantization

CTranslate2 supports a wide range of quantization schemes to reduce memory footprint and increase throughput [README.md:29-34]().

- **Integer Quantization**: INT8, INT16, and AWQ (INT4) [src/cpu/backend.cc:51-54]().
- **Floating Point Precision**: FP16 and BF16 for GPU acceleration [src/utils.cc:65-68]().
- **Mixed Precision**: Ability to use different precisions for weights and computation (e.g., `INT8_FLOAT16`) [src/cpu/backend.cc:53]().

For detailed explanations of scaling and hardware requirements, see [Quantization](#6.3).

**Sources:** [src/cpu/backend.cc:50-60](), [src/utils.cc:48-57](), [src/cuda/utils.h:110-113]()

## Memory Optimization

CTranslate2 uses specialized allocators to manage memory dynamically and efficiently:
- **CPU Allocator**: Implemented in `src/cpu/allocator.cc` [CMakeLists.txt:118]().
- **CUDA Caching Allocator**: Implemented in `src/cuda/allocator.cc` to minimize allocation overhead [CMakeLists.txt:231]().

The library also supports **Weight Packing** [src/cpu/backend.cc:101-106]() to reorganize weights into a layout that is optimal for specific GEMM backends like Intel MKL.

**Sources:** [src/allocator.cc:1-229](), [src/cpu/backend.cc:101-106](), [src/utils.cc:33]()

---

