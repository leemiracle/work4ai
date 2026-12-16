<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · page 3 Device Backends and Native Operations · fetched 2026-11-17 -->

# Device Backends and Native Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aten/src/ATen/native/BatchLinearAlgebra.cpp](aten/src/ATen/native/BatchLinearAlgebra.cpp)
- [aten/src/ATen/native/Distributions.h](aten/src/ATen/native/Distributions.h)
- [aten/src/ATen/native/mps/kernels/BinaryKernel.metal](aten/src/ATen/native/mps/kernels/BinaryKernel.metal)
- [aten/src/ATen/native/mps/kernels/Distributions.metal](aten/src/ATen/native/mps/kernels/Distributions.metal)
- [aten/src/ATen/native/mps/kernels/LinearAlgebra.h](aten/src/ATen/native/mps/kernels/LinearAlgebra.h)
- [aten/src/ATen/native/mps/kernels/LinearAlgebra.metal](aten/src/ATen/native/mps/kernels/LinearAlgebra.metal)
- [aten/src/ATen/native/mps/operations/BinaryKernel.mm](aten/src/ATen/native/mps/operations/BinaryKernel.mm)
- [aten/src/ATen/native/mps/operations/BinaryOps.mm](aten/src/ATen/native/mps/operations/BinaryOps.mm)
- [aten/src/ATen/native/mps/operations/Distributions.mm](aten/src/ATen/native/mps/operations/Distributions.mm)
- [aten/src/ATen/native/mps/operations/LinearAlgebra.mm](aten/src/ATen/native/mps/operations/LinearAlgebra.mm)
- [aten/src/ATen/native/native_functions.yaml](aten/src/ATen/native/native_functions.yaml)
- [c10/core/CachingDeviceAllocator.h](c10/core/CachingDeviceAllocator.h)
- [c10/cuda/CUDAAllocatorConfig.cpp](c10/cuda/CUDAAllocatorConfig.cpp)
- [c10/cuda/CUDAAllocatorConfig.h](c10/cuda/CUDAAllocatorConfig.h)
- [c10/cuda/CUDACachingAllocator.cpp](c10/cuda/CUDACachingAllocator.cpp)
- [c10/cuda/CUDACachingAllocator.h](c10/cuda/CUDACachingAllocator.h)
- [c10/cuda/CUDAMallocAsyncAllocator.cpp](c10/cuda/CUDAMallocAsyncAllocator.cpp)
- [c10/metal/error.h](c10/metal/error.h)
- [c10/metal/random.h](c10/metal/random.h)
- [test/distributions/test_distributions.py](test/distributions/test_distributions.py)
- [test/test_cuda.py](test/test_cuda.py)
- [test/test_mps.py](test/test_mps.py)
- [torch/_C/__init__.pyi.in](torch/_C/__init__.pyi.in)
- [torch/_dynamo/polyfills/__init__.py](torch/_dynamo/polyfills/__init__.py)
- [torch/csrc/cuda/CUDAPluggableAllocator.cpp](torch/csrc/cuda/CUDAPluggableAllocator.cpp)
- [torch/csrc/cuda/CUDAPluggableAllocator.h](torch/csrc/cuda/CUDAPluggableAllocator.h)
- [torch/csrc/cuda/Module.cpp](torch/csrc/cuda/Module.cpp)
- [torch/cuda/memory.py](torch/cuda/memory.py)
- [torch/testing/_internal/common_methods_invocations.py](torch/testing/_internal/common_methods_invocations.py)
- [torch/testing/_internal/common_mps.py](torch/testing/_internal/common_mps.py)
- [torch/testing/_internal/opinfo/definitions/linalg.py](torch/testing/_internal/opinfo/definitions/linalg.py)

</details>



## Purpose and Scope

This document provides a high-level overview of PyTorch's device backend infrastructure and the ATen native operation system. It describes how operations are defined, dispatched, and executed across different hardware accelerators including NVIDIA GPUs (CUDA), Apple Silicon (MPS), Intel GPUs (XPU), and custom accelerators (MTIA).

Key components covered include:
- The **ATen Native Function System** for operator registration and dispatch [aten/src/ATen/native/native_functions.yaml:1-50]().
- **Device Backends** (CUDA, MPS, XPU) and their specific implementations [c10/cuda/CUDACachingAllocator.cpp:103-127](), [aten/src/ATen/native/mps/operations/LinearAlgebra.mm:29-77]().
- **Memory Management** via caching allocators for various devices [c10/cuda/CUDACachingAllocator.cpp:115-166](), [test/test_mps.py:102-127]().
- **High-performance Operations** such as BLAS, Attention mechanisms, and the Autograd engine [torch/testing/_internal/common_methods_invocations.py:36-38]().

For deep technical details on specific subsystems, refer to the following child pages:
- [ATen Native Function System](#3.1) — Operator registration, `native_functions.yaml`, dispatch keys, and the dispatcher.
- [CUDA Backend](#3.2) — Caching allocator (`CUDACachingAllocator`), CUDA graphs, and cuBLAS/cuDNN integration.
- [MPS Backend (Metal Performance Shaders)](#3.3) — Metal Performance Shaders and Objective-C++ implementations for Apple hardware.
- [XPU Backend (Intel GPU)](#3.4) — Intel GPU support via SYCL/oneAPI, caching allocator, and Inductor/Triton integration.
- [Attention Mechanisms and Transformers](#3.5) — SDPA, FlashAttention, FlexAttention, and compiler backends.
- [Autograd Engine and torch.nn](#3.6) — Autograd node graph, engine execution, activation checkpointing, compiled autograd, and `torch.nn`.

Sources: [aten/src/ATen/native/native_functions.yaml:1-50](), [c10/cuda/CUDACachingAllocator.cpp:103-127](), [aten/src/ATen/native/mps/operations/LinearAlgebra.mm:29-77](), [test/test_mps.py:102-127](), [torch/testing/_internal/common_methods_invocations.py:36-38]()

---

## ATen Native Function System

The ATen ("A Tensor") library is the low-level C++ tensor library that powers PyTorch’s operator implementations. All operators are defined centrally in the `native_functions.yaml` file, which serves as the authoritative schema for operator signatures, variants, type dispatch, and backend bindings [aten/src/ATen/native/native_functions.yaml:1-50]().

Operators are registered with metadata specifying function signatures, allowed variants (e.g., `function`, `method`), and dispatch keys indicating which backend implementations are available or prioritized, such as `CompositeExplicitAutograd`, `CPU`, or `CUDA` [aten/src/ATen/native/native_functions.yaml:9-10](), [aten/src/ATen/native/native_functions.yaml:43-43](), [aten/src/ATen/native/native_functions.yaml:98-104](). The core runtime dispatch system, `c10::Dispatcher`, uses this metadata to route an operation call to the appropriate backend kernel based on the current tensor’s `DispatchKey` [aten/src/ATen/native/native_functions.yaml:150-155]().

### Operator Routing Architecture

```mermaid
graph TD
    subgraph "CodeGeneration"
        YAML["native_functions.yaml"] --> Gen["torchgen code generator"]
        Gen --> Reg["Backend Registration<br/>(RegisterCUDA.cpp, RegisterMPS.mm, RegisterXPU.cpp)"]
    end

    subgraph "RuntimeDispatch"
        Call["Tensor.add() (Python/C++)"] --> Dispatcher["c10::Dispatcher"]
        Dispatcher --> Key["DispatchKey (CUDA, CPU, MPS, XPU)"]
        Key --> Impl["Backend Implementation<br/>(e.g., at::native::add_cuda)"]
    end

    Reg --> Dispatcher
```

Sources: [aten/src/ATen/native/native_functions.yaml:1-160](), [torch/_C/__init__.pyi.in:31-45]()

For details, see [ATen Native Function System](#3.1).

---

## Device Backends

PyTorch supports multiple hardware backends, each with specialized implementations for native operations and memory management.

### CUDA Backend (NVIDIA GPUs)

PyTorch’s CUDA backend provides efficient GPU computation on NVIDIA hardware. It features the `CUDACachingAllocator`, a caching allocator designed to reduce costly `cudaMalloc`/`cudaFree` calls by reusing memory blocks [c10/cuda/CUDACachingAllocator.cpp:103-127](). Key aspects include block-based pools separating large and small allocations, `expandable_segments` to reduce fragmentation, stream safety via `recordStream()`, and private memory pools during CUDA graph capture [c10/cuda/CUDACachingAllocator.cpp:115-166]().

Sources: [c10/cuda/CUDACachingAllocator.cpp:1-170](), [torch/cuda/memory.py:103-153](), [test/test_cuda.py:205-210]()

For details, see [CUDA Backend](#3.2).

### MPS Backend (Apple Silicon Metal Performance Shaders)

The MPS backend enables PyTorch to run on Apple's GPUs via the Metal Performance Shaders framework. Native operations like linear algebra and reductions are implemented in Objective-C++ using `MPSGraph` or custom Metal kernels managed by `MetalShaderLibrary` [aten/src/ATen/native/mps/operations/LinearAlgebra.mm:29-77](). The backend also incorporates memory leak detection comparing driver and allocator metrics [test/test_mps.py:102-127]().

Sources: [aten/src/ATen/native/mps/operations/LinearAlgebra.mm:1-184](), [test/test_mps.py:84-117](), [torch/testing/_internal/common_mps.py:10-25]()

For details, see [MPS Backend (Metal Performance Shaders)](#3.3).

### XPU Backend (Intel GPU)

The XPU backend provides support for Intel GPU devices via SYCL and oneAPI build integrations. It provides caching allocators, module bindings, and device/stream/event APIs, integrating closely with `torch.xpu` and compiler targets like Triton-XPU [torch/_C/__init__.pyi.in:77-77]().

Sources: [torch/_C/__init__.pyi.in:77-77]()

For details, see [XPU Backend (Intel GPU)](#3.4).

---

## Native Operations and BLAS

Linear algebra operations are routed to backend-specific high-performance libraries (such as cuBLAS/cuBLASLt for CUDA, Metal/MPSGraph for MPS, and oneMKL for XPU) via the `c10::Dispatcher` [aten/src/ATen/native/mps/operations/LinearAlgebra.mm:29-51]().

### Cross-Backend BLAS Dispatch

```mermaid
graph LR
    Frontend["torch.mm(mat1, mat2)"] --> Dispatcher["c10::Dispatcher"]

    Dispatcher -->|DispatchKey::CUDA| CUDAImpl["at::native::cuda::mm"]
    Dispatcher -->|DispatchKey::MPS| MPSImpl["at::native::mps::mm"]
    Dispatcher -->|DispatchKey::XPU| XPUImpl["at::native::xpu::mm"]

    CUDAImpl --> cuBLAS["cuBLAS / cuBLASLt Library"]
    MPSImpl --> Metal["Metal / MPSGraph"]
    XPUImpl --> oneMKL["oneMKL / SYCL"]
```

Sources: [aten/src/ATen/native/native_functions.yaml:150-162](), [aten/src/ATen/native/mps/operations/LinearAlgebra.mm:87-100]()

---

## Attention Mechanisms and Transformers

PyTorch provides specialized high-performance attention implementations (such as Scaled Dot Product Attention, Flash Attention 2/3, and memory-efficient attention) that target specific hardware capabilities [torch/testing/_internal/common_methods_invocations.py:36-38](). These layers interact with meta kernels, export pipelines, and compiler backends like Inductor [torch/_C/__init__.pyi.in:31-45]().

For details, see [Attention Mechanisms and Transformers](#3.5).

---

## Autograd Engine and torch.nn

The autograd engine manages the dynamic computation graph through node structures and `engine.cpp`, supporting forward-mode and reverse-mode automatic differentiation as well as activation checkpointing and compiled autograd [torch/_C/__init__.pyi.in:47-47](). Built on top of these lower-level primitives are the `torch.nn` modules and functional APIs.

For details, see [Autograd Engine and torch.nn](#3.6).

---

## Testing and OpInfo Framework

Correctness across backends is maintained by the `OpInfo` system, which defines a database of operators (`op_db`) and their expected behaviors [torch/testing/_internal/common_methods_invocations.py:66-102](). Operators provide sample inputs and reference implementations (`torch._refs`, `torch._prims`) to systematically validate correctness across devices and dtypes [torch/testing/_internal/common_methods_invocations.py:56-60](), [torch/testing/_internal/opinfo/definitions/linalg.py:83-90]().

Sources: [torch/testing/_internal/common_methods_invocations.py:63-116](), [torch/testing/_internal/opinfo/definitions/linalg.py:49-61]()

---

## Summary Diagram: Device Backends and Dispatcher

```mermaid
graph TD
    subgraph "OperatorMetadata"
        YAML["native_functions.yaml"] --> TorchGen["torchgen Codegen"]
    end

    subgraph "BackendRegistration"
        TorchGen --> Register["Register* Backend Files"]
    end

    subgraph "RuntimeExecution"
        Call["User Tensor Operation (e.g., add, mm)"] --> Dispatcher["c10::Dispatcher"]
        Dispatcher --> CUDAKey["DispatchKey::CUDA"]
        Dispatcher --> MPSKey["DispatchKey::MPS"]
        Dispatcher --> XPUKey["DispatchKey::XPU"]

        CUDAKey --> CUDAImpl["at::native::cuda::* Operations"]
        MPSKey --> MPSImpl["at::native::mps::* Operations"]
        XPUKey --> XPUImpl["at::native::xpu::* Operations"]

        CUDAImpl --> cuBLASLib["cuBLAS/cuBLASLt/cuDNN"]
        MPSImpl --> MetalLib["Metal Performance Shaders"]
        XPUImpl --> oneMKLLib["oneMKL / SYCL Runtime"]
    end
```

Sources:  
- [aten/src/ATen/native/native_functions.yaml:1-104]()  
- [c10/cuda/CUDACachingAllocator.cpp:1-141]()  
- [torch/cuda/memory.py:103-136]()  
- [aten/src/ATen/native/mps/operations/LinearAlgebra.mm:1-190]()  
- [test/test_mps.py:178-182]()  
- [torch/testing/_internal/common_methods_invocations.py:63-112]()  
- [torch/testing/_internal/opinfo/definitions/linalg.py:45-57]()

---

