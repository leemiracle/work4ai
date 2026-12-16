<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fouroversix · page 6 Implementation Details · fetched 2026-11-22 -->

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_build.yml](.github/workflows/_build.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [scripts/hadamard_code_gen.py](scripts/hadamard_code_gen.py)
- [setup.py](setup.py)
- [src/fouroversix/csrc/include/fp4_quant.h](src/fouroversix/csrc/include/fp4_quant.h)
- [src/fouroversix/csrc/include/fp4_quant_kernel.h](src/fouroversix/csrc/include/fp4_quant_kernel.h)
- [src/fouroversix/csrc/include/kernel_traits.h](src/fouroversix/csrc/include/kernel_traits.h)
- [src/fouroversix/csrc/include/utils.h](src/fouroversix/csrc/include/utils.h)
- [src/fouroversix/csrc/quantize/fp4_quant.cu](src/fouroversix/csrc/quantize/fp4_quant.cu)

</details>



## Purpose and Scope

This page provides a technical overview of fouroversix's internal implementation architecture, covering the build system, kernel generation, compilation pipeline, and runtime execution flow. This document focuses on the mechanics of how the system is built and executed, bridging from high-level backend abstractions to low-level kernel implementations.

For information about using the APIs, see [API Reference](#3). For backend selection logic and feature support, see [Backend Architecture](#4). For detailed information about specific implementation aspects, see the child pages: [Build System](#6.1), [Kernel Generation](#6.2), [CUDA Kernel Implementation](#6.3), [Python Bindings](#6.4), and [CUTLASS Integration](#6.5).

## Implementation Architecture Overview

The fouroversix implementation consists of four primary layers:

```mermaid
graph TB
    subgraph "Layer 1: Python API Layer"
        API["Python Package<br/>src/fouroversix/*.py"]
        ApplyPTQ["apply_ptq()"]
        QuantizeFunc["quantize_to_fp4()"]
        MatmulFunc["fp4_matmul()"]
    end
    
    subgraph "Layer 2: Backend Abstraction"
        BackendPy["backend.py"]
        MatmulEnum["MatmulBackend enum"]
        QuantizeEnum["QuantizeBackend enum"]
        AutoSelect["Auto-selection logic"]
    end
    
    subgraph "Layer 3: Kernel Implementations"
        CUDAKernels["CUDA Kernels<br/>csrc/quantize/*.cu<br/>csrc/include/*.h"]
        TritonKernels["Triton Kernels<br/>src/fouroversix/triton/*.py"]
        PyTorchImpl["PyTorch Reference<br/>src/fouroversix/pytorch_backend.py"]
        CUTLASSKernels["CUTLASS GEMM<br/>csrc/gemm/*.cu"]
    end
    
    subgraph "Layer 4: Build Infrastructure"
        SetupPy["setup.py<br/>NinjaBuildExtension"]
        GenScript["scripts/generate_kernels.py"]
        CUTLASSLib["third_party/cutlass"]
        CompiledExt["fouroversix._C<br/>Compiled Extension Module"]
    end
    
    API --> ApplyPTQ
    API --> QuantizeFunc
    API --> MatmulFunc
    
    ApplyPTQ --> BackendPy
    QuantizeFunc --> BackendPy
    MatmulFunc --> BackendPy
    
    BackendPy --> MatmulEnum
    BackendPy --> QuantizeEnum
    BackendPy --> AutoSelect
    
    AutoSelect --> CUDAKernels
    AutoSelect --> TritonKernels
    AutoSelect --> PyTorchImpl
    AutoSelect --> CUTLASSKernels
    
    GenScript --> CUDAKernels
    SetupPy --> CompiledExt
    CUTLASSLib --> CUTLASSKernels
    CUDAKernels --> CompiledExt
    CUTLASSKernels --> CompiledExt
```

**Sources:** [setup.py:15-16](), [src/fouroversix/csrc/quantize/fp4_quant.cu:1-15]()

### Layer Responsibilities

| Layer | Components | Purpose | Key Files |
|-------|------------|---------|-----------|
| **Python API** | User-facing functions | Provides simple interface for quantization and matrix operations | `src/fouroversix/__init__.py`, `src/fouroversix/ptq.py` |
| **Backend Abstraction** | Enum types, selection logic | Routes operations to optimal backend based on hardware and features | `src/fouroversix/backend.py` |
| **Kernel Implementations** | CUDA, Triton, PyTorch, CUTLASS | Executes actual quantization and matmul operations | `src/fouroversix/csrc/**/*.cu`, `src/fouroversix/triton/*.py` |
| **Build Infrastructure** | Compilation, code generation | Builds optimized kernels for target architecture | `setup.py`, `scripts/generate_kernels.py` |

**Sources:** [setup.py:127-175](), [src/fouroversix/csrc/quantize/fp4_quant.cu:20-98]()

## Compilation and Execution Pipeline

The following diagram illustrates the complete flow from source code to runtime execution, including the specialized handling for Blackwell (SM100) and Thor (SM110) architectures.

```mermaid
graph TB
    subgraph "Build Time"
        SetupScript["setup.py"]
        GetGencodes["get_cuda_gencodes()"]
        NinjaExt["NinjaBuildExtension<br/>Parallel compilation"]
        NVCC["NVCC compilation<br/>-gencode arch=compute_100a<br/>-std=c++17 -O3"]
        
        SetupScript --> GetGencodes
        GetGencodes --> NinjaExt
        NinjaExt --> NVCC
    end
    
    subgraph "Runtime"
        UserCode["User Code<br/>quantize_to_fp4(tensor)"]
        QuantizeFunc["fouroversix.quantize()"]
        CheckGPU["get_compute_capability()"]
        CUDABackend["run_fp4_quant()"]
        
        UserCode --> QuantizeFunc
        QuantizeFunc --> CheckGPU
        CheckGPU -->|CC >= 10.0| CUDABackend
    end
```

**Sources:** [setup.py:52-91](), [src/fouroversix/csrc/quantize/fp4_quant.cu:127-132]()

## Kernel Generation System

The system uses specialized kernels to handle the 4-over-6 adaptive block scaling logic. The implementation switches between different configurations using template parameters and static switches.

### Kernel Traits and Configuration

The `FP4_quant_kernel_traits` struct defines the hardware-specific constants and layouts for the kernels, such as block sizes and shared memory layouts.

| Field | Purpose | Values |
|-------|---------|--------|
| `kBlockM` | Block size in M dimension | e.g., 128 [src/fouroversix/csrc/include/kernel_traits.h:68]() |
| `kGroupN` | Elements per quantization group | 16 (NVFP4) or 32 (MXFP4) [src/fouroversix/csrc/include/kernel_traits.h:67]() |
| `ScaleFactor` | Data type for scale factors | `float_e4m3_t` or `uint8_t` [src/fouroversix/csrc/include/kernel_traits.h:27]() |

**Sources:** [src/fouroversix/csrc/include/kernel_traits.h:44-139]()

### Adaptive Block Scaling (4-over-6)

The `AdaptiveBlockScalingRuleType` enum defines the selection rules for the 4-over-6 algorithm, which are processed inside the CUDA kernels to determine the optimal scaling factors.

| Rule | Description | Enum Value |
|------|-------------|------------|
| `MAE_4o6` | Mean Absolute Error selection | 2 [src/fouroversix/csrc/include/fp4_quant.h:15]() |
| `MSE_4o6` | Mean Squared Error selection | 3 [src/fouroversix/csrc/include/fp4_quant.h:16]() |
| `ABS_MAX_4o6` | Absolute Max selection | 4 [src/fouroversix/csrc/include/fp4_quant.h:17]() |

**Sources:** [src/fouroversix/csrc/include/fp4_quant.h:11-18](), [src/fouroversix/csrc/include/fp4_quant_kernel.h:49-52]()

## Build System Architecture

The build system in `setup.py` orchestrates compilation of C++ and CUDA source files into the `fouroversix._C` extension module, with specific logic for managing hardware-specific flags.

### NinjaBuildExtension and Resource Management

The `NinjaBuildExtension` class manages parallel jobs based on available system memory to prevent OOM during heavy template instantiation.

```mermaid
graph TB
    CalcCores["max_num_jobs_cores =<br/>cpu_count() // 2"]
    CalcMemory["max_num_jobs_memory =<br/>free_memory_gb / 9"]
    SetMaxJobs["MAX_JOBS = min(cores, memory)"]
    
    CalcCores --> SetMaxJobs
    CalcMemory --> SetMaxJobs
```

**Sources:** [setup.py:170-205]()

### CUDA Gencode Mapping

The `get_cuda_gencodes()` function maps target architectures to specific `nvcc` flags based on the CUDA toolkit version.

| Target | CUDA Version | Flag |
|--------|--------------|------|
| Blackwell (100) | >= 12.8 | `-gencode arch=compute_100a,code=sm_100a` [setup.py:70]() |
| Thor (110) | >= 13.0 | `-gencode arch=compute_110f,code=sm_110` [setup.py:78]() |
| Thor (110) | 12.9 | `-gencode arch=compute_101f,code=sm_101` [setup.py:81]() |

**Sources:** [setup.py:52-91]()

## Backend Implementation Overview

### CUDA Quantization Entrypoint

The `run_fp4_quant` function acts as the main dispatcher, using static switches to select the correct template instantiation based on runtime parameters like `is_nvfp4` and `is_rht`.

```cpp
void run_fp4_quant(FP4_quant_params &params, cudaStream_t stream)
{
    FP16_SWITCH(!params.is_bf16, [&]
                { BOOL_SWITCH(params.is_nvfp4, Is_nvfp4, [&]
                              { BOOL_SWITCH(params.is_rht, Is_rht, [&]
                                            { BOOL_SWITCH(params.is_transpose, Is_transpose, [&]
                                                          { run_fp4_quant_<fp16_type, Is_nvfp4, Is_rht, Is_transpose>(params, stream); }); }); }); });
}
```

**Sources:** [src/fouroversix/csrc/quantize/fp4_quant.cu:90-97]()

### Random Hadamard Transform (RHT)

RHT is implemented as a device-side transformation using pre-generated Hadamard matrices. The `hadamard_code_gen.py` script generates optimized unrolled code for these transforms.

**Sources:** [scripts/hadamard_code_gen.py:58-70](), [src/fouroversix/csrc/include/fp4_quant_kernel.h:144-156]()

## Child Pages

For detailed information about specific implementation aspects:

- **[Build System](#6.1)** - Detailed build configuration, wheel distribution, and `setup.py` logic.
- **[Kernel Generation](#6.2)** - Documentation on how kernels are specialized for different data types and architectures.
- **[CUDA Kernel Implementation](#6.3)** - Deep dive into `fp4_quant_kernel.h` and the adaptive block scaling implementation.
- **[Python Bindings](#6.4)** - Details on the `fouroversix.quantize` entrypoint and PyTorch integration.
- **[CUTLASS Integration](#6.5)** - Integration of CUTLASS for FP4 GEMM operations on Blackwell GPUs.

---

