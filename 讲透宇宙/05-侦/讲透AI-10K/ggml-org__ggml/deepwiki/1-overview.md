<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/ggml · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [cmake/GitVars.cmake](cmake/GitVars.cmake)
- [cmake/common.cmake](cmake/common.cmake)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/gpt-2/README.md](examples/gpt-2/README.md)
- [examples/gpt-2/download-ggml-model.sh](examples/gpt-2/download-ggml-model.sh)
- [examples/gpt-j/README.md](examples/gpt-j/README.md)
- [examples/gpt-j/download-ggml-model.sh](examples/gpt-j/download-ggml-model.sh)
- [examples/magika/README.md](examples/magika/README.md)
- [examples/sam/README.md](examples/sam/README.md)
- [examples/sam/convert-pth-to-ggml.py](examples/sam/convert-pth-to-ggml.py)
- [examples/sam/example.jpg](examples/sam/example.jpg)
- [include/ggml-webgpu.h](include/ggml-webgpu.h)
- [include/ggml.h](include/ggml.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/ggml-backend-reg.cpp](src/ggml-backend-reg.cpp)
- [src/ggml-cpu/ggml-cpu.c](src/ggml-cpu/ggml-cpu.c)
- [src/ggml-cpu/ops.cpp](src/ggml-cpu/ops.cpp)
- [src/ggml-cpu/ops.h](src/ggml-cpu/ops.h)
- [src/ggml-cuda/CMakeLists.txt](src/ggml-cuda/CMakeLists.txt)
- [src/ggml-hip/CMakeLists.txt](src/ggml-hip/CMakeLists.txt)
- [src/ggml-impl.h](src/ggml-impl.h)
- [src/ggml-musa/CMakeLists.txt](src/ggml-musa/CMakeLists.txt)
- [src/ggml-quants.c](src/ggml-quants.c)
- [src/ggml-quants.h](src/ggml-quants.h)
- [src/ggml.c](src/ggml.c)
- [tests/test-quantize-fns.cpp](tests/test-quantize-fns.cpp)
- [tests/test-quantize-perf.cpp](tests/test-quantize-perf.cpp)

</details>



GGML is a tensor library for machine learning designed to run large language models and other ML workloads efficiently on diverse hardware. This library provides tensor operations, automatic differentiation, quantization formats, and a multi-backend execution system that transparently distributes computation across CPUs, GPUs, and specialized accelerators [include/ggml.h:11-31]().

This page provides a high-level architectural overview of the GGML system. For detailed information about specific subsystems, see:
- Core tensor operations and computation graphs: [Tensor Operations and Computation Graphs]()
- Quantization formats and implementations: [Quantization System]()
- Memory allocation strategies: [Memory Management and Allocation]()
- Backend abstraction layer: [Backend Interface and Abstraction]()
- Individual hardware backends: [Hardware Backends]()

Sources: [include/ggml.h:11-31]()

## System Architecture

GGML is organized into a layered architecture separating user-facing APIs from hardware-specific implementations [include/ggml.h:11-31](), [src/ggml.c:4-11]():

Title: GGML System Layers
```mermaid
graph TB
    subgraph "Application Layer"
        UserCode["User Application Code"]
        ggml_h["include/ggml.h<br/>Main API"]
    end
    
    subgraph "Core Library Layer"
        ggml_c["src/ggml.c<br/>Tensor Operations"]
        ggml_quants["src/ggml-quants.c<br/>Quantization Reference"]
        ggml_alloc["src/ggml-alloc.c<br/>Memory Allocator"]
        ggml_threading["src/ggml-threading.cpp<br/>Thread Management"]
    end
    
    subgraph "Backend Abstraction Layer"
        backend_h["include/ggml-backend.h<br/>Backend Interface"]
        backend_impl["src/ggml-backend-impl.h<br/>Interface Definition"]
        backend_reg["src/ggml-backend-reg.cpp<br/>Registration"]
    end
    
    subgraph "Hardware Backends"
        cpu_backend["src/ggml-cpu/<br/>CPU Backend"]
        cuda_backend["src/ggml-cuda/<br/>NVIDIA GPUs"]
        vulkan_backend["src/ggml-vulkan/<br/>Cross-platform GPUs"]
        metal_backend["src/ggml-metal/<br/>Apple Silicon"]
        other_backends["SYCL, CANN, OpenCL, etc."]
    end
    
    UserCode --> ggml_h
    ggml_h --> ggml_c
    ggml_h --> ggml_quants
    ggml_c --> ggml_alloc
    ggml_c --> ggml_threading
    
    ggml_c --> backend_h
    backend_h --> backend_impl
    backend_impl --> backend_reg
    
    backend_reg --> cpu_backend
    backend_reg --> cuda_backend
    backend_reg --> vulkan_backend
    backend_reg --> metal_backend
    backend_reg --> other_backends
```

Sources: [include/ggml.h:11-31](), [src/ggml.c:4-11](), [src/ggml-cpu/ggml-cpu.c:4-16](), [src/ggml-backend-reg.cpp:1-40]()

The architecture separates concerns into distinct layers:

1. **Application Layer**: User code interacts with GGML through `include/ggml.h`, which defines the tensor API, operation functions, and data structures like `ggml_tensor` and `ggml_context` [include/ggml.h:40-53]().
2. **Core Library Layer**: Implements hardware-agnostic tensor operations (`src/ggml.c`), reference quantization functions (`src/ggml-quants.c`), and internal threading logic [src/ggml.c:6-11]().
3. **Backend Abstraction Layer**: Provides polymorphic interfaces (`ggml_backend_t`, `ggml_backend_buffer_t`) that allow operations to execute on different hardware [src/ggml-backend-reg.cpp:110-117]().
4. **Hardware Backends**: Platform-specific implementations that optimize operations for specific ISAs (AVX, NEON, SVE) or accelerator APIs (CUDA, Metal) [src/ggml-cpu/ggml-cpu.c:214-260]().

Sources: [include/ggml.h:40-53](), [src/ggml.c:6-11](), [src/ggml-backend-reg.cpp:110-117](), [src/ggml-cpu/ggml-cpu.c:214-260]()

## Core Components

### Tensor System and Computation Graph

GGML uses a lazy evaluation model where the user defines a function as a computation graph before executing it [include/ggml.h:32-76]().

Title: From NL Space to Code: Tensor Life Cycle
```mermaid
graph LR
    subgraph "Graph Definition (Natural Language Space)"
        Define["Define f(x) = a*x^2 + b"]
        Build["Build Computation Graph"]
    end

    subgraph "Code Entity Space"
        ggml_init["ggml_init()<br/>Create context"]
        ggml_new_tensor["ggml_new_tensor_1d()<br/>Allocate descriptors"]
        ggml_mul["ggml_mul()<br/>Define multiplication node"]
        ggml_add["ggml_add()<br/>Define addition node"]
        ggml_cgraph["struct ggml_cgraph<br/>The graph container"]
        ggml_graph_compute["ggml_graph_compute()<br/>Trigger execution"]
    end

    Define --> ggml_init
    ggml_init --> ggml_new_tensor
    ggml_new_tensor --> ggml_mul
    ggml_mul --> ggml_add
    ggml_add --> Build
    Build --> ggml_cgraph
    ggml_cgraph --> ggml_graph_compute
```

Sources: [include/ggml.h:32-76](), [src/ggml.c:56-69]()

Tensors are represented by `struct ggml_tensor`, which tracks:
* `ne[4]`: Dimension sizes (up to 4D) [include/ggml.h:125-129]().
* `nb[4]`: Strides in bytes, allowing for non-contiguous views [include/ggml.h:125-129]().
* `type`: The `ggml_type` (e.g., `GGML_TYPE_F32`, `GGML_TYPE_Q4_0`) [src/ggml-cpu/ggml-cpu.c:214-240]().
* `op`: The `ggml_op` that produced this tensor [src/ggml-impl.h:90-101]().

Sources: [include/ggml.h:112-149](), [src/ggml-impl.h:90-101]()

### Quantization System

GGML features a comprehensive quantization system to reduce model size and improve inference speed [README.md:38]().

| Category | Types | Implementation Detail |
| :--- | :--- | :--- |
| **Legacy** | `Q4_0`, `Q4_1`, `Q8_0` | Block-based quantization with block size definitions [src/ggml-quants.c:113-185](). |
| **I-Quants** | `IQ2_XXS`, `IQ3_S`, `IQ1_S` | Importance-matrix based quantization with specialized epsilon values [src/ggml-quants.c:20-25](). |
| **CPU Traits** | `type_traits_cpu` | Maps types to optimized `vec_dot` kernels [src/ggml-cpu/ggml-cpu.c:214-260](). |

The CPU backend uses `type_traits_cpu` to map these types to optimized SIMD dot-product routines [src/ggml-cpu/ggml-cpu.c:214-260]().

Sources: [src/ggml-cpu/ggml-cpu.c:214-260](), [src/ggml-quants.c:113-185]()

## Backend Ecosystem

The backend system decouples core tensor logic from hardware acceleration via a polymorphic interface [src/ggml-backend-reg.cpp:110-120]().

Title: Backend Abstraction and Device Mapping
```mermaid
graph TD
    subgraph "Interface (Code Entity Space)"
        ggml_backend_t["ggml_backend_t<br/>Polymorphic handle"]
        ggml_backend_i["struct ggml_backend_i<br/>Function table"]
        ggml_backend_buffer_t["ggml_backend_buffer_t<br/>Device memory"]
        ggml_backend_dev_t["ggml_backend_dev_t<br/>Device handle"]
    end

    subgraph "Implementations (Natural Language Space)"
        CPU["CPU (SIMD/Threading)"]
        CUDA["NVIDIA GPU (Kernels)"]
        Metal["Apple Silicon (Shaders)"]
    end

    ggml_backend_t --> ggml_backend_i
    ggml_backend_i --> CPU
    ggml_backend_i --> CUDA
    ggml_backend_i --> Metal
    ggml_backend_t --> ggml_backend_buffer_t
    ggml_backend_dev_t --> ggml_backend_t
```

Sources: [src/ggml-backend-reg.cpp:110-120](), [src/ggml-cpu/ggml-cpu.c:45-51]()

* **CPU Backend**: Features multi-threading and SIMD optimizations for AVX, NEON, and SVE [src/ggml-cpu/ggml-cpu.c:45-51](). It supports `llamafile` SGEMM kernels for matrix multiplication [src/ggml-cpu/ggml-cpu.c:49-51]().
* **Hardware Features**: The CPU backend includes feature detection for architectures like ARM and RISC-V [src/ggml-cpu/ggml-cpu.c:89-98]().
* **Dynamic Loading**: Backends can be compiled as shared libraries (`GGML_BACKEND_DL`) and dynamically discovered and registered at runtime via `ggml_backend_registry` [src/ggml-backend-reg.cpp:115-174]().

Sources: [src/ggml-backend-reg.cpp:115-174](), [src/ggml-cpu/ggml-cpu.c:45-98]()

## Build and Infrastructure

GGML uses a CMake-based build system that manages hardware-specific flags, compile definitions, and backend registration [CMakeLists.txt:1-130]().

* **Build Options**: Options like `BUILD_SHARED_LIBS`, `GGML_BACKEND_DL`, and backend-specific toggles control compilation [CMakeLists.txt:85-88]().
* **Optimization Flags**: `GGML_NATIVE` tunes optimization flags for the host compiler and processor architecture [CMakeLists.txt:123]().
* **Compiler Warnings & Sanitizers**: The build configuration enables strict compiler warnings, error policies, and sanitizer support (ThreadSanitizer, AddressSanitizer) [src/CMakeLists.txt:12-35]().

Sources: [CMakeLists.txt:85-123](), [src/CMakeLists.txt:12-35]()

---

