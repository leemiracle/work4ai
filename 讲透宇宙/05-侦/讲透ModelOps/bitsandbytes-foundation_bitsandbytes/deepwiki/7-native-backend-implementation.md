<!-- source: DeepWiki mcp.deepwiki.com · repo bitsandbytes-foundation/bitsandbytes · page 7 Native Backend Implementation · fetched 2026-11-28 -->

# Native Backend Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/kernels.cu](csrc/kernels.cu)
- [csrc/ops.cu](csrc/ops.cu)

</details>



## Purpose and Scope

The native backend implementation layer of bitsandbytes provides high-performance C++, CUDA, SYCL, and CPU routines that execute core quantization primitives, low-precision matrix multiplications, and memory-efficient optimizer updates. This layer forms the computational engine behind PyTorch-facing tensor operations and parameter modules.

This is a parent page providing a high-level architectural overview. For deep technical details, see the child pages:
- For CUDA kernel implementations, blockwise quantization, and 4-bit/8-bit GEMM variants, see [CUDA Kernel Architecture](#7.1).
- For how native operators are registered and exposed to Python via PyTorch dispatcher and `ctypes`, see [Operator Registration and Python-C Interface](#7.2).
- For CPU vectorization and Intel XPU/SYCL native acceleration paths, see [CPU and XPU Native Kernels](#7.3).

---

## Native Code Architecture and Compilation

The native codebase is structured around host-side operation wrappers and device-side compute kernels located in the `csrc/` directory. These components are compiled dynamically depending on the active hardware backend.

Diagram: Native Backend Directory Structure to Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    direction TB
    NativeImpl["Native Implementation Layer"]
    KernelLayer["Device Kernel Layer"]
    OpsLayer["Host Operation Layer"]
    end

    subgraph "CodeEntitySpace"
    direction TB
    CSRC["csrc/"]
    KernelsCU["csrc/kernels.cu"]
    OpsCU["csrc/ops.cu"]
    CommonCUH["csrc/common.cuh"]
    QuantFunc["kQuantizeBlockwise<T, blocksize, ...>() [csrc/ops.cu:43-81]"]
    OptFunc["optimizer32bit<T, OPTIMIZER>() [csrc/ops.cu:103-158]"]
    end

    NativeImpl --> CSRC
    KernelLayer --> KernelsCU
    OpsLayer --> OpsCU
    CSRC --> CommonCUH
    KernelsCU --> QuantFunc
    OpsCU --> OptFunc
```

**Sources:** [csrc/kernels.cu:1-12](), [csrc/ops.cu:31-81]()

The compilation workflow targets different hardware backends (CUDA, ROCm, XPU, CPU) by selecting appropriate compiler toolchains via CMake and `setup.py`. Host-side dispatch routines invoke specific device kernel templates compiled specifically for the target architecture.

**Sources:** [csrc/ops.cu:13-37]()

---

## CUDA Kernel Architecture

The CUDA backend implements optimized device kernels for quantization, dequantization, matrix multiplication, and optimizer updates. These kernels leverage NVIDIA CUB primitives for cooperative block reduction and thread-level vector loads.

Diagram: CUDA Kernel Execution Pipeline to Code Entities
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
    direction TB
    QuantizationStep["Blockwise Quantization"]
    OptimizerStep["32-bit/8-bit Optimizer Update"]
    end

    subgraph "CodeEntitySpace"
    direction TB
    QuantKernel["kQuantizeBlockwise() [csrc/ops.cu:43-81]"]
    DequantKernel["kDequantizeBlockwise() [csrc/ops.cu:83-100]"]
    Opt32Kernel["kOptimizer32bit2State() [csrc/ops.cu:120-124]"]
    OptPrecond["kPreconditionOptimizer32bit2State() [csrc/ops.cu:115-118]"]
    end

    QuantizationStep --> QuantKernel
    QuantizationStep --> DequantKernel
    OptimizerStep --> Opt32Kernel
    OptimizerStep --> OptPrecond
```

For comprehensive documentation on thread block dimensions, shared memory usage, memory alignment rules, and low-level quantization lookup tables (`fp4_dequantization_lut`, `nf4_dequantization_lut`), see [CUDA Kernel Architecture](#7.1).

**Sources:** [csrc/kernels.cu:15-44](), [csrc/ops.cu:43-158]()

---

## Operator Registration and Python-C Interface

Native operations are bridged to PyTorch through custom C++ extension bindings. Operations are exposed using PyTorch's native operator registration framework (`torch.ops.bitsandbytes`) and dynamic library loading via `ctypes`.

Diagram: Python to C++ Operator Dispatch to Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    direction TB
    PythonDispatcher["PyTorch Dispatcher"]
    CInterface["Dynamic Library Loader"]
    end

    subgraph "CodeEntitySpace"
    direction TB
    TorchOps["torch.ops.bitsandbytes"]
    CtypesLoader["ctypes.CDLL()"]
    OpsCU["csrc/ops.cu"]
    end

    PythonDispatcher --> TorchOps
    CInterface --> CtypesLoader
    TorchOps --> OpsCU
```

For details on how shared libraries are loaded at runtime, function symbol resolution, and Python bindings, see [Operator Registration and Python-C Interface](#7.2).

**Sources:** [csrc/ops.cu:1-12]()

---

## CPU and XPU Native Kernels

In addition to CUDA and ROCm, bitsandbytes supports non-CUDA hardware via CPU-optimized C++ implementations and Intel XPU/SYCL native kernels.

Diagram: Alternative Backends to Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    direction TB
    CPUBackend["CPU Vectorization"]
    XPUBackend["Intel XPU Acceleration"]
    end

    subgraph "CodeEntitySpace"
    direction TB
    CPUSrc["csrc/cpu/"]
    XPUSrc["csrc/xpu/"]
    SYCLKernels["SYCL Native Kernels"]
    end

    CPUBackend --> CPUSrc
    XPUBackend --> XPUSrc
    XPUSrc --> SYCLKernels
```

For details regarding AVX512-BF16 support, weight repacking, Intel SYCL kernel execution, and Triton-based XPU operator paths, see [CPU and XPU Native Kernels](#7.3).

**Sources:** [csrc/ops.cu:13-37]()

---

