# Page: Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ggml-backend.h](include/ggml-backend.h)
- [include/ggml-rpc.h](include/ggml-rpc.h)
- [include/ggml.h](include/ggml.h)
- [src/ggml-alloc.c](src/ggml-alloc.c)
- [src/ggml-backend-impl.h](src/ggml-backend-impl.h)
- [src/ggml-backend-meta.cpp](src/ggml-backend-meta.cpp)
- [src/ggml-backend.cpp](src/ggml-backend.cpp)
- [src/ggml-cpu/ggml-cpu.c](src/ggml-cpu/ggml-cpu.c)
- [src/ggml-cpu/ops.cpp](src/ggml-cpu/ops.cpp)
- [src/ggml-cpu/ops.h](src/ggml-cpu/ops.h)
- [src/ggml-impl.h](src/ggml-impl.h)
- [src/ggml-quants.c](src/ggml-quants.c)
- [src/ggml-quants.h](src/ggml-quants.h)
- [src/ggml-rpc/ggml-rpc.cpp](src/ggml-rpc/ggml-rpc.cpp)
- [src/ggml.c](src/ggml.c)
- [tests/test-quantize-fns.cpp](tests/test-quantize-fns.cpp)
- [tests/test-quantize-perf.cpp](tests/test-quantize-perf.cpp)

</details>



This document describes GGML's fundamental architectural components: the tensor data model, type system, computation graphs, memory management, and backend abstraction layer. These components form the foundation upon which all hardware backends and operations are built.

For information about specific hardware backend implementations, see [Hardware Backends](#3). For details on the multi-backend scheduler and graph execution, see [Graph Scheduler and Multi-Backend Execution](#2.5).

---

## Tensor Data Model

GGML's tensor system is built around the `struct ggml_tensor` data structure, which represents multi-dimensional arrays with support for up to 4 dimensions. Tensors store metadata such as dimensions (`ne`), byte strides (`nb`), data types (`enum ggml_type`), and pointers to their data buffer and source operations [include/ggml.h:112-146]().

Title: Tensor Data Structure Components
```mermaid
graph TB
    subgraph "Code Entity Space: struct ggml_tensor"
        tensors["struct ggml_tensor"]
        type["enum ggml_type type"]
        ne["int64_t ne[4]"]
        nb["size_t nb[4]"]
        data["void * data"]
        op["enum ggml_op op"]
        src["struct ggml_tensor * src[10]"]
        buffer["ggml_backend_buffer_t buffer"]
    end
    
    tensors --> type
    tensors --> ne
    tensors --> nb
    tensors --> data
    tensors --> op
    tensors --> src
    tensors --> buffer
```

**Diagram: Mapping natural tensor concepts to `struct ggml_tensor` fields**

The `ne` array holds element counts per dimension [include/ggml.h:125-127](), while `nb` holds byte strides, enabling non-contiguous memory layouts required for operations like transposition and permutation without data duplication [include/ggml.h:128-130]().

Sources: [include/ggml.h:112-146](), [src/ggml-impl.h:75-88]()

---

## Type System and Quantization

GGML implements a comprehensive type system supporting unquantized types (F32, F16, BF16) and numerous quantization schemes. The CPU backend maps these types using `struct ggml_type_traits_cpu` [src/ggml-cpu/ggml-cpu.c:214-252](), dispatching to optimized routines in `src/ggml-quants.c` [src/ggml-quants.c:36-258]().

Title: CPU Type Traits and Quantization Functions
```mermaid
graph TB
    subgraph "Code Entity Space: Type Traits & Quants"
        traits["struct ggml_type_traits_cpu"]
        from_float["ggml_from_float_t from_float"]
        vec_dot["ggml_vec_dot_t vec_dot"]
        qref["quantize_row_q4_0_ref()"]
        deq["dequantize_row_q4_0()"]
    end
    
    traits --> from_float
    traits --> vec_dot
    from_float -.-> qref
    vec_dot -.-> deq
```

**Diagram: CPU type traits binding to quantization functions**

For detailed coverage of legacy formats, K-quants, I-quants, importance matrices (`imatrix`), and the type traits architecture, see [Quantization System](#2.2).

Sources: [src/ggml-cpu/ggml-cpu.c:214-252](), [src/ggml-quants.c:36-258](), [src/ggml-quants.h:17-42]()

---

## Computation Graphs

GGML uses computation graphs (`struct ggml_cgraph`) to represent machine learning models [include/ggml.h:55-76](). Nodes correspond to tensors produced by operations (`enum ggml_op`), while leafs represent input variables or model parameters [include/ggml.h:26-30]().

Computation follows a lazy evaluation model: building the graph via functions like `ggml_build_forward_expand()` records operations without executing them, deferring actual computation until explicitly invoked via `ggml_graph_compute()` [include/ggml.h:55-76]().

For detailed coverage of tensor data structures, graph construction, and lazy evaluation, see [Tensor Operations and Computation Graphs](#2.1).

Sources: [include/ggml.h:55-76](), [src/ggml-impl.h:90-101]()

---

## Memory Management and Allocation

GGML decouples tensor definition from memory allocation. The graph allocator (`ggml_gallocr`) analyzes tensor lifetimes within a `struct ggml_cgraph` to minimize memory usage through aggressive buffer reuse [src/ggml-alloc.c:58-91](). 

Linear allocations are handled by `struct ggml_tallocr` [src/ggml-alloc.c:60-73](), while dynamic or fragmented allocations rely on `struct ggml_dyn_tallocr` which manages free blocks across multiple chunks [src/ggml-alloc.c:120-132]().

For detailed documentation on virtual buffers, memory reuse strategies, and zero-allocation runtime design, see [Memory Management and Allocation](#2.3).

Sources: [src/ggml-alloc.c:58-91](), [src/ggml-alloc.c:120-132]()

---

## Backend Abstraction Layer

The backend abstraction layer provides a polymorphic interface for executing operations across diverse hardware accelerators (CPU, CUDA, Metal, Vulkan, etc.) [include/ggml-backend.h:24-31](). 

Title: Backend and Buffer Interface Structures
```mermaid
graph TB
    subgraph "Code Entity Space: Backend Abstraction"
        backend["struct ggml_backend"]
        backend_i["struct ggml_backend_i"]
        buffer["struct ggml_backend_buffer"]
        buffer_i["struct ggml_backend_buffer_i"]
        copy_fn["ggml_backend_tensor_copy()"]
    end
    
    backend --> backend_i
    buffer --> buffer_i
    backend_i -.-> copy_fn
```

**Diagram: Backend and buffer interface structures**

The `struct ggml_backend_i` defines device capabilities and graph execution hooks [src/ggml-backend-impl.h:122-129](), while `struct ggml_backend_buffer_i` manages device memory allocation and tensor data transfers [src/ggml-backend-impl.h:50-71]().

For detailed coverage of device enumeration, buffer types, and dynamic loading, see [Backend Interface and Abstraction](#2.4).

Sources: [include/ggml-backend.h:24-31](), [src/ggml-backend-impl.h:17-79](), [src/ggml-backend-impl.h:122-129]()

---

## Child Pages

- [Tensor Operations and Computation Graphs](#2.1) — Explain GGML's tensor data structures, computation graph construction, and the operation system for building machine learning models. Covers `ggml_tensor`, `ggml_cgraph`, `ggml_op`, and the lazy evaluation model.
- [Quantization System](#2.2) — Document GGML's comprehensive quantization system including legacy formats (Q4_0, Q8_0), K-quants, I-quants, and special types, with type traits architecture. Covers block-based quantization, imatrix, and dequantization pipelines.
- [Memory Management and Allocation](#2.3) — Explain the graph allocator (`ggml_gallocr`), dynamic allocator, virtual buffers, memory reuse strategies, and zero-allocation runtime design. Covers `ggml_alloc.c` and the backend buffer lifecycle.
- [Backend Interface and Abstraction](#2.4) — Document the backend abstraction layer including `ggml_backend`, `ggml_backend_buffer`, device enumeration, and the polymorphic interface design. Covers `ggml-backend-impl.h`, `ggml-backend-reg.cpp`, and dynamic loading.
- [Graph Scheduler and Multi-Backend Execution](#2.5) — Explain the multi-backend scheduler, graph splitting algorithm, pipeline parallelism, and automatic tensor copying between backends.
- [GGUF File Format](#2.6) — Document the GGUF binary file format used for model serialization, including header structure, key-value metadata, tensor descriptors, alignment rules, and the `gguf.cpp` implementation.

---

# Page: Tensor Operations and Computation Graphs

# Tensor Operations and Computation Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ggml-opt.h](include/ggml-opt.h)
- [include/ggml.h](include/ggml.h)
- [src/ggml-cpu/ggml-cpu.c](src/ggml-cpu/ggml-cpu.c)
- [src/ggml-cpu/ops.cpp](src/ggml-cpu/ops.cpp)
- [src/ggml-cpu/ops.h](src/ggml-cpu/ops.h)
- [src/ggml-impl.h](src/ggml-impl.h)
- [src/ggml-opt.cpp](src/ggml-opt.cpp)
- [src/ggml-quants.c](src/ggml-quants.c)
- [src/ggml-quants.h](src/ggml-quants.h)
- [src/ggml.c](src/ggml.c)
- [tests/test-opt.cpp](tests/test-opt.cpp)
- [tests/test-quantize-fns.cpp](tests/test-quantize-fns.cpp)
- [tests/test-quantize-perf.cpp](tests/test-quantize-perf.cpp)

</details>



This page documents GGML's core tensor representation, the operation system for building machine learning models, and the computation graph abstraction that links operations together. For information about how these graphs are executed across different hardware backends, see [Graph Scheduler and Multi-Backend Execution](#2.5). For details on memory allocation strategies for tensors, see [Memory Management and Allocation](#2.3).

## Overview

GGML provides a computation graph abstraction where users define mathematical operations on multi-dimensional tensors. Each operation creates a new tensor node in the graph, maintaining references to its source tensors (`src`). This design enables:

- **Deferred execution**: Operations are defined first, computed only when explicitly requested [include/ggml.h:55-57]().
- **Automatic differentiation**: The graph structure supports gradient computation via adjoints [include/ggml.h:103-109]().
- **Backend flexibility**: The same graph can execute on CPU, GPU, or specialized accelerators [include/ggml.h:18-30]().
- **Memory efficiency**: The library avoids runtime allocation overhead by using pre-allocated memory buffers for the graph [include/ggml.h:87-89]().

Sources: [include/ggml.h:1-174]()

## Tensor Structure

### Core Tensor Representation

The `ggml_tensor` structure is the fundamental data container in GGML. It stores metadata about the tensor's shape and type, as well as pointers to the actual data, memory buffers, and the operations that produced it.

Title: ggml_tensor Structure and Relationships
```mermaid
graph TB
    subgraph "ggml_tensor [include/ggml.h]"
        Type["type [enum ggml_type]"]
        Backend["buffer [ggml_backend_buffer_t]"]
        Data["data [void*]"]
        
        subgraph "Shape Information"
            Ne["ne[GGML_MAX_DIMS]<br/>Number of elements"]
            Nb["nb[GGML_MAX_DIMS]<br/>Stride in bytes"]
        end
        
        subgraph "Graph Relationships"
            Op["op [enum ggml_op]"]
            OpParams["op_params[GGML_MAX_OP_PARAMS]<br/>Operation-specific parameters"]
            Src["src[GGML_MAX_SRC]<br/>Source tensor pointers"]
            View["view_src, view_offs<br/>View relationships"]
        end
        
        subgraph "Computation State"
            Grad["grad [ggml_tensor*]"]
            Extra["extra [void*]<br/>Backend-specific data"]
        end
    end
    
    Type --> Data
    Ne --> Nb
    Op --> Src
    Src --> View
```

**Key Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `type` | `enum ggml_type` | Data type (F32, F16, Q4_0, etc.) [include/ggml.h:623]() |
| `ne[4]` | `int64_t` | Number of elements in each dimension (`ne0`, `ne1`, `ne2`, `ne3`) [include/ggml.h:625]() |
| `nb[4]` | `size_t` | Stride in bytes for each dimension [include/ggml.h:626]() |
| `op` | `enum ggml_op` | Operation that produced this tensor [include/ggml.h:628]() |
| `src[10]` | `ggml_tensor*` | Input tensors for this operation [include/ggml.h:633]() |
| `data` | `void*` | Pointer to actual tensor data [include/ggml.h:645]() |
| `buffer` | `ggml_backend_buffer_t` | Backend buffer managing memory [include/ggml.h:652]() |

Sources: [include/ggml.h:621-697](), [src/ggml-impl.h:39-42]()

### Tensor Layout and Strides

GGML tensors support non-contiguous memory layouts through the stride system (`nb` array). This enables zero-copy operations like transpose and permute. Tensors are stored in row-major order [include/ggml.h:125-127]().

Title: Row-Major Stride Interpretation
```mermaid
graph LR
    subgraph "ContiguousTensor"
        C0[""(0,0)""] --> C1[""(0,1)""]
        C1 --> C2[""(0,2)""]
        C2 --> C3[""(1,0)""]
        C3 --> C4[""(1,1)""]
        C4 --> C5[""(1,2)""]
    end
    
    subgraph "StrideInterpretation"
        NE[""ne[0]=3, ne[1]=2""]
        NB[""nb[0]=4, nb[1]=12""]
    end
    
    subgraph "TransposedView"
        T0[""(0,0)""] --> T1[""(1,0)""]
        T1 --> T2[""(0,1)""]
        T2 --> T3[""(1,1)""]
        T3 --> T4[""(0,2)""]
        T4 --> T5[""(1,2)""]
    end
    
    C0 -. "same memory" .-> T0
```

Element at position `[i0, i1, i2, i3]` is located at: `data + i0*nb[0] + i1*nb[1] + i2*nb[2] + i3*nb[3]` [include/ggml.h:139-143]().

Sources: [include/ggml.h:125-147](), [src/ggml.c:1226-1243]()

## Operation System

### Operation Types

GGML defines a wide range of operation types in `enum ggml_op` covering arithmetic, linear algebra, and specialized neural network layers.

Title: GGML Operation Categories
```mermaid
graph TB
    subgraph "OperationCategories"
        subgraph "Element-wise"
            Unary[""GGML_OP_UNARY"""]
            Binary[""ADD, SUB, MUL, DIV""]
        end
        
        subgraph "Linear Algebra"
            MatMul[""GGML_OP_MUL_MAT""]
            MatMulID[""GGML_OP_MUL_MAT_ID""]
            OutProd[""GGML_OP_OUT_PROD""]
        end
        
        subgraph "Reduction"
            Sum[""SUM, MEAN, ARGMAX""]
            SumRows[""SUM_ROWS""]
        end
        
        subgraph "Transformation"
            ViewOp[""VIEW, RESHAPE, TRANSPOSE""]
            Concat[""CONCAT, REPEAT""]
        end
    end
```

**Operation Function Pattern:**
Most operations follow the pattern of accepting a context and source tensors, returning a new tensor that points back to the inputs [include/ggml.h:119-123]().

Sources: [include/ggml.h:469-567](), [src/ggml.c:943-1159]()

### Lazy Evaluation Model

Calling an operation function like `ggml_add` does not perform computation immediately. Instead, it allocates a result tensor, sets its operation type, and links it to source tensors within the context graph [include/ggml.h:55-57]().

Title: Operation Construction Sequence
```mermaid
sequenceDiagram
    participant User as "User"
    participant Ctx as "ggml_context"
    participant OpFunc as "ggml_add"
    
    User->>OpFunc: ggml_add(ctx, a, b)
    OpFunc->>Ctx: ggml_new_tensor()
    Ctx-->>OpFunc: result tensor
    Note over OpFunc: result->op = GGML_OP_ADD
    OpFunc-->>User: return result
```

When an operation is created, `ggml_set_op_params` is used to store extra metadata (like strides or indices) inside the tensor's `op_params` buffer [src/ggml-impl.h:147-151]().

Sources: [src/ggml.c:2748-2776](), [src/ggml-impl.h:147-151]()

### View Operations

View operations create new tensors that share underlying data with source tensors without duplicating memory. `ggml_impl_is_view` checks if a tensor is a view by evaluating if `view_src` is non-NULL [src/ggml-impl.h:103-105]().

Sources: [src/ggml.c:6110-6267](), [src/ggml-impl.h:103-105]()

## Computation Graph Construction

### Graph Structure

The `ggml_cgraph` structure represents a directed acyclic graph (DAG) of operations. It contains arrays of `nodes` (computational operations) and `leafs` (constants, weights, and input tensors) [include/ggml.h:818-843]().

Title: ggml_cgraph Code Entity Mapping
```mermaid
graph TB
    subgraph "ggml_cgraph"
        Nodes["nodes[n_nodes]"]
        Leafs["leafs[n_leafs]"]
    end
    
    subgraph "Operations"
        N2["GGML_OP_MUL_MAT"]
        N3["GGML_OP_ADD"]
    end
    
    Nodes -.-> N2
    Nodes -.-> N3
    N2 --> N3
```

Sources: [include/ggml.h:818-843](), [src/ggml.c:8115]()

### Graph Building Process

The graph is built using `ggml_build_forward_expand()`, which traverses source pointers starting from the output tensor and populates the node list in topological order [src/ggml.c:8115]().

Title: Forward Graph Expansion Logic
```mermaid
graph TB
    Start["ggml_new_graph()"]
    Expand["ggml_build_forward_expand()"]
    Visit["ggml_visit_parents()"]
    Add["Add to nodes[]"]
    
    Start --> Expand
    Expand --> Visit
    Visit -- "New Node" --> Add
    Add --> Visit
```

Sources: [src/ggml.c:8115](), [src/ggml-impl.h:216-292]()

## Execution and Compute Kernels

### CPU Forward Pass

For the CPU backend, graph execution iterates through `cgraph->nodes` and dispatches operation-specific kernels. Functions like `ggml_compute_forward_dup` and other compute dispatchers execute the math across threads [src/ggml-cpu/ops.cpp:17-44]().

| Op Category | Example Kernel Function | Parallelization Strategy |
|-------------|-------------------------|--------------------------|
| Element-wise | `ggml_compute_forward_add` | Split rows across threads [src/ggml-cpu/ops.cpp:58-67]() |
| Matrix Mul | `ggml_compute_forward_mul_mat` | SIMD optimized (AVX/NEON) and tiled |
| Normalization | `ggml_compute_forward_rms_norm` | Parallel row reduction [src/ggml-cpu/ops.h:45]() |
| Data Copy | `ggml_compute_forward_dup` | Parallel block-based `memcpy` [src/ggml-cpu/ops.cpp:17-44]() |

Sources: [src/ggml-cpu/ggml-cpu.c:3942](), [src/ggml-cpu/ops.cpp:17-266](), [src/ggml-cpu/ops.h:29-93]()

### In-place Operations

To optimize memory usage, certain operations can be performed in-place. Functions verify whether input buffers can be safely overwritten without invalidating other dependency chains [src/ggml-alloc.c:22-50]().

Sources: [src/ggml-alloc.c:22-50]()

### Correctness Validation

Correctness is verified by comparing backend results against reference CPU implementations in test suites such as `tests/test-quantize-fns.cpp` and operational validation tests [tests/test-quantize-fns.cpp:1-61]().

Title: Validation Pipeline
```mermaid
graph LR
    subgraph "Validation"
        Init["generate_data()"]
        Quantize["qfns_cpu->from_float()"]
        Dequantize["qfns->to_float()"]
        Compare["array_rmse()"]
    end
    
    Init --> Quantize
    Quantize --> Dequantize
    Dequantize --> Compare
```

Sources: [tests/test-quantize-fns.cpp:1-78](), [tests/test-quantize-perf.cpp:63-108]()

---

# Page: Quantization System

# Quantization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ggml.h](include/ggml.h)
- [src/ggml-common.h](src/ggml-common.h)
- [src/ggml-cpu/ggml-cpu.c](src/ggml-cpu/ggml-cpu.c)
- [src/ggml-cpu/ops.cpp](src/ggml-cpu/ops.cpp)
- [src/ggml-cpu/ops.h](src/ggml-cpu/ops.h)
- [src/ggml-impl.h](src/ggml-impl.h)
- [src/ggml-quants.c](src/ggml-quants.c)
- [src/ggml-quants.h](src/ggml-quants.h)
- [src/ggml.c](src/ggml.c)
- [tests/test-quantize-fns.cpp](tests/test-quantize-fns.cpp)
- [tests/test-quantize-perf.cpp](tests/test-quantize-perf.cpp)

</details>



## Purpose and Scope
GGML's quantization system provides efficient model compression by reducing tensor precision from 32-bit floating-point (`GGML_TYPE_F32`) down to low-bit integers and specialized formats (1-bit to 8-bit). This subsystem encompasses legacy block-based formats (`block_q4_0`, `block_q8_0`), super-block K-quants, extreme compression I-quants driven by importance matrices (`imatrix`), and special architectures like `block_mxfp4` and `block_nvfp4`. It relies on a polymorphic type traits architecture (`ggml_type_traits`, `ggml_type_traits_cpu`) to dispatch quantization, dequantization, and matrix-vector dot product kernels (`vec_dot`) [src/ggml-quants.c:36-242](), [src/ggml-cpu/ggml-cpu.c:214-252](), [src/ggml-quants.h:46-89]().

Sources: [src/ggml-quants.c:36-242](), [src/ggml-cpu/ggml-cpu.c:214-252](), [src/ggml-quants.h:46-89]()

---

## Quantization Format Hierarchy

```mermaid
graph TB
    subgraph "Full Precision Types"
        F32["GGML_TYPE_F32"]
        F16["GGML_TYPE_F16"]
    end
    
    subgraph "Legacy Quantization"
        Q4_0["GGML_TYPE_Q4_0<br/>block_q4_0"]
        Q4_1["GGML_TYPE_Q4_1<br/>block_q4_1"]
        Q5_0["GGML_TYPE_Q5_0<br/>block_q5_0"]
        Q8_0["GGML_TYPE_Q8_0<br/>block_q8_0"]
    end
    
    subgraph "K-Quants"
        Q2_K["GGML_TYPE_Q2_K<br/>block_q2_K"]
        Q4_K["GGML_TYPE_Q4_K<br/>block_q4_K"]
        Q6_K["GGML_TYPE_Q6_K<br/>block_q6_K"]
    end
    
    subgraph "I-Quants"
        IQ2_XXS["GGML_TYPE_IQ2_XXS<br/>block_iq2_xxs"]
        IQ3_S["GGML_TYPE_IQ3_S<br/>block_iq3_s"]
        IQ4_NL["GGML_TYPE_IQ4_NL<br/>block_iq4_nl"]
    end

    subgraph "Special Types"
        MXFP4["GGML_TYPE_MXFP4<br/>block_mxfp4"]
        NVFP4["GGML_TYPE_NVFP4<br/>block_nvfp4"]
        TQ1_0["GGML_TYPE_TQ1_0<br/>block_tq1_0"]
    end
```
*Diagram 1: Quantization Type Hierarchy*

Sources: [src/ggml-common.h:180-255](), [src/ggml-quants.h:17-44]()

---

## Quantization Format Details

### Legacy Block-Based Formats
Legacy formats divide rows into fixed blocks of 32 or 128 elements (`QK4_0 = 32`, `QK1_0 = 128`). Each block packs quantized integers alongside scaling metadata (`ggml_half d`) or minimum bounds (`ggml_half m`) [src/ggml-common.h:180-255]().
- `block_q4_0`: 32 values per block, stored as 4-bit nibbles with an `fp16` scale `d` [src/ggml-common.h:194-199]().
- `block_q8_0`: 32 values per block, stored as 8-bit signed integers with an `fp16` scale `d` [src/ggml-common.h:251-255]().

Sources: [src/ggml-common.h:180-255](), [src/ggml-quants.c:113-148]()

### K-Quants (Super-Block Formats)
K-quants utilize super-blocks (`QK_K = 256`) containing sub-blocks with mixed-precision allocation (e.g., `block_q2_K`, `block_q4_K`, `block_q6_K`), distributing bits where precision matters most.

Sources: [src/ggml-common.h:89-90](), [src/ggml-quants.h:29-34]()

### I-Quants and Importance Matrix Quantization
I-quants (`IQ1_S`, `IQ2_XXS`, `IQ3_S`, `IQ4_NL`) utilize importance matrices (`imatrix`) computed during calibration passes. Functions like `quantize_iq4_nl` and `dequantize_row_iq4_nl` use these weights to minimize quantization distortion on sensitive model layers [src/ggml-quants.h:74-87]().

Sources: [src/ggml-quants.h:68-87](), [tests/test-quantize-fns.cpp:54-77]()

---

## Type Traits Architecture

The type traits architecture links runtime types to functional implementations via `ggml_type_traits` and `ggml_type_traits_cpu` [src/ggml-cpu/ggml-cpu.c:215-220]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        TTCPU["type_traits_cpu[GGML_TYPE_COUNT] (src/ggml-cpu/ggml-cpu.c)"]
        FF["from_float (ggml_from_float_t)"]
        VD["vec_dot (ggml_vec_dot_t)"]
        VDT["vec_dot_type (ggml_type)"]
        QR4["quantize_row_q4_0 (src/ggml-quants.c)"]
        DQ4["dequantize_row_q4_0 (src/ggml-quants.h)"]
        
        TTCPU --> FF
        TTCPU --> VD
        TTCPU --> VDT
        FF --> QR4
        VD --> DQ4
    end

    subgraph "Natural Language Concepts"
        NLPQuant["Block Quantization Pipeline"]
        NLPDot["Direct Dot Product Math"]
        NLPType["Quantization Type Dispatch"]
        
        NLPQuant --- FF
        NLPDot --- VD
        NLPType --- TTCPU
    end
```
*Diagram 2: Type Traits Architecture mapping Natural Language to Code Entities*

Sources: [src/ggml-cpu/ggml-cpu.c:215-252](), [src/ggml-quants.h:46-52]()

---

## Dequantization and Quantization Pipelines

Quantization and dequantization are executed through reference functions (`quantize_row_q4_0_ref`, `dequantize_row_q4_0`) or hardware-accelerated SIMD routines [src/ggml-quants.h:17-77]().

```mermaid
sequenceDiagram
    participant App as "test-quantize-fns.cpp"
    participant Traits as "ggml_get_type_traits_cpu(type)"
    participant CPU as "quantize_row_q8_0 / ggml_vec_dot"
    
    App->>Traits: "Query cpu type traits"
    Traits-->>App: "Return ggml_type_traits_cpu struct"
    App->>CPU: "Invoke from_float() & vec_dot()"
    CPU->>CPU: "Execute block SIMD / scalar loop"
    CPU-->>App: "Return float dot product / tensor output"
```
*Diagram 3: Quantization Pipeline Execution Flow*

Sources: [tests/test-quantize-fns.cpp:54-77](), [src/ggml-cpu/ggml-cpu.c:215-252]()

---

## Importance Matrix (`imatrix`) and Activation-Aware Quantization

Activation-aware quantization leverages an importance matrix (`imatrix`) passed to routines such as `quantize_iq4_nl` or `quantize_iq3_s`. The `imatrix` stores activation sensitivities per weight column, guiding the quantization search to preserve high-magnitude activation paths [src/ggml-quants.h:78-88]().

Sources: [src/ggml-quants.h:78-88](), [src/ggml-quants.c:1-15]()

---

# Page: Memory Management and Allocation

# Memory Management and Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ggml-backend.h](include/ggml-backend.h)
- [include/ggml-rpc.h](include/ggml-rpc.h)
- [src/ggml-alloc.c](src/ggml-alloc.c)
- [src/ggml-backend-impl.h](src/ggml-backend-impl.h)
- [src/ggml-backend-meta.cpp](src/ggml-backend-meta.cpp)
- [src/ggml-backend.cpp](src/ggml-backend.cpp)
- [src/ggml-rpc/ggml-rpc.cpp](src/ggml-rpc/ggml-rpc.cpp)

</details>



## Purpose and Scope

This document details GGML's memory management and allocation systems, which enable efficient execution of large neural network models by minimizing memory footprint and overhead through sophisticated reuse strategies. The system is designed around a zero-allocation runtime model operating across three primary layers: context-level tensor metadata definitions (`no_alloc` mode), graph-level liveness analysis and planning (`ggml_gallocr`), and dynamic virtual/physical chunked buffer allocation (`ggml_dyn_tallocr` and backend buffers).

For information about how computation graphs are constructed and executed, see [Tensor Operations and Computation Graphs](2.1). For backend-specific buffer implementations, see [Backend Interface and Abstraction](2.4).

Sources: `[src/ggml-alloc.c:1-5]`, `[include/ggml-backend.h:1-5]()`

## Architecture Overview

GGML employs a **zero-allocation runtime design**: tensors are defined during graph construction without allocating physical memory for their data payloads. A graph allocator (`ggml_gallocr`) then performs liveness analysis to compute an optimal memory reuse layout across the computation graph. Physical memory is allocated once before execution begins via backend buffer types (`ggml_backend_buffer_type_t`) and dynamic chunk allocators (`ggml_dyn_tallocr`).

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Layer_1_Tensor_Definition"
        Context["ggml_context<br/>(no_alloc=true)"]
        TensorDef["Tensor Definitions<br/>Shapes, Types, Operations"]
    end
    
    subgraph "Layer_2_Memory_Planning"
        GAlloc["ggml_gallocr<br/>Graph Allocator"]
        Liveness["Liveness Analysis"]
        MemPlan["Memory Reuse Plan"]
    end
    
    subgraph "Layer_3_Physical_Allocation"
        DynAlloc["ggml_dyn_tallocr<br/>Dynamic Allocator"]
        Chunks["tallocr_chunk<br/>Chunk Management"]
        FreeBlocks["free_block<br/>Free Block Lists"]
    end
    
    subgraph "Layer_4_Backend_Buffers"
        BufType["ggml_backend_buffer_type_t"]
        Buffer["ggml_backend_buffer_t"]
        PhysMem["Physical Memory<br/>CPU/GPU/Unified"]
    end
    
    Context --> TensorDef
    TensorDef --> GAlloc
    GAlloc --> Liveness
    Liveness --> MemPlan
    MemPlan --> DynAlloc
    DynAlloc --> Chunks
    Chunks --> FreeBlocks
    FreeBlocks --> BufType
    BufType --> Buffer
    Buffer --> PhysMem
```

Sources: `[src/ggml-alloc.c:1-11]`, `[include/ggml-backend.h:24-30]`, `[src/ggml-backend.cpp:49-89]()`

## Context and No-Allocation Mode

### ggml_context Structure

The `ggml_context` serves as the primary container for defining tensor structures. When initialized with `no_alloc=true`, it allocates memory exclusively for tensor metadata (the `ggml_tensor` structures), leaving the data pointers uninitialized.

| Field | Type | Purpose |
|-------|------|---------|
| `mem_size` | `size_t` | Size of metadata buffer |
| `mem_buffer` | `void*` | Metadata storage (NULL for internal allocation) |
| `no_alloc` | `bool` | If true, skips physical data allocation |

### Tensor Metadata Lifecycle

```mermaid
graph LR
    subgraph "User_Code"
        UserCall["ggml_new_tensor_2d<br/>(ctx, type, nx, ny)"]
    end
    
    subgraph "ggml_context"
        MetaBuf["Metadata Buffer<br/>(ggml_tensor structs)"]
        NoAlloc["no_alloc flag"]
    end
    
    subgraph "Tensor_Structure"
        TensorMeta["ggml_tensor<br/>type, ne[], nb[]<br/>data = NULL"]
    end
    
    UserCall --> NoAlloc
    NoAlloc -->|"true"| MetaBuf
    MetaBuf --> TensorMeta
    TensorMeta -.->|"data pointer<br/>uninitialized"| DataLater["Data allocated later<br/>by graph allocator"]
```

Sources: `[src/ggml-alloc.c:73-89]`, `[src/ggml-backend.cpp:113-136]()`

## Graph Allocator (`ggml_gallocr`) and Sequential Allocator (`ggml_tallocr`)

The graph allocator (`ggml_gallocr`) is responsible for analyzing computation graphs (`ggml_cgraph`) to determine precise tensor lifespans. By tracking when each tensor is first and last used during graph execution, it constructs an allocation plan that safely aliases memory buffers between tensors whose lifetimes do not overlap.

For static allocations and weights where dynamic graph reuse is unnecessary, `ggml_tallocr` provides sequential bump-pointer allocation from a pre-allocated physical buffer `[src/ggml-alloc.c:56-71]()`:
- `ggml_tallocr_new()`: Initializes the tallocr structure with buffer base, size, and alignment constraints `[src/ggml-alloc.c:58-71]()`.
- `ggml_tallocr_alloc()`: Sequentially advances the buffer offset, applying alignment padding via `aligned_offset()`, and registers the tensor memory address via `ggml_backend_tensor_alloc()` `[src/ggml-alloc.c:50-89]()`.

Sources: `[src/ggml-alloc.c:50-92]`, `[src/ggml-backend.cpp:109-120]()`

## Dynamic Allocator (`ggml_dyn_tallocr`)

The dynamic tensor allocator (`ggml_dyn_tallocr`) manages a virtual address space partitioned into chunks (`tallocr_chunk`), where each chunk maintains an array of free memory blocks (`free_block`) `[src/ggml-alloc.c:96-130]()`.

### Chunk and Free Block Management

```mermaid
graph TB
    subgraph "ggml_dyn_tallocr"
        Align["alignment<br/>(buffer alignment)"]
        MaxChunk["max_chunk_size<br/>(per-chunk limit)"]
        Chunks["chunks[GGML_VBUFFER_MAX_CHUNKS]<br/>(array of tallocr_chunk ptrs)"]
    end
    
    subgraph "tallocr_chunk"
        C0MaxSize["max_size"]
        C0Blocks["free_blocks[MAX_FREE_BLOCKS]"]
        FB0["free_block 0<br/>offset: 0<br/>size: 1024"]
        FB1["free_block 1<br/>offset: 2048<br/>size: 512"]
    end
    
    subgraph "Allocation_Process"
        Request["ggml_dyn_tallocr_alloc<br/>size + alignment"]
        Search["Search Free Blocks<br/>Best-fit algorithm"]
        Split["Split Block or<br/>Use Entire Block"]
        Merge["Merge on Free<br/>ggml_dyn_tallocr_insert_block"]
    end
    
    Chunks --> C0MaxSize
    C0MaxSize --> C0Blocks
    C0Blocks --> FB0
    C0Blocks --> FB1
    
    Request --> Search
    Search --> C0Blocks
    Split --> C0Blocks
    Merge --> C0Blocks
```

Sources: `[src/ggml-alloc.c:96-147]`, `[src/ggml-alloc.c:160-174]()`

### Best-Fit Allocation Algorithm

The dynamic allocator implements block management via helper functions:
- `ggml_dyn_tallocr_insert_block()`: Inserts a freed block into the `free_blocks` array while maintaining address-sorted order to optimize coalescing `[src/ggml-alloc.c:132-147]()`.
- `ggml_dyn_tallocr_new_chunk()`: Allocates a new chunk when existing chunks lack sufficient contiguous space, enforcing `max_chunk_size` limits `[src/ggml-alloc.c:157-174]()`.

Sources: `[src/ggml-alloc.c:132-178]()`

## Backend Buffer Lifecycle and Abstraction

Backend buffers bridge memory allocation planning to physical hardware devices (CPU, CUDA, Metal, etc.). The interface is polymorphic, defined via function pointer structures (`ggml_backend_buffer_type_i` and `ggml_backend_buffer_i`) `[src/ggml-backend-impl.h:17-79]()`.

### Buffer Interface Operations

| Struct / Interface | Key Functions | Purpose |
|--------------------|---------------+---------|
| `ggml_backend_buffer_type_i` | `alloc_buffer()` `[src/ggml-backend-impl.h:20]()`, `get_alignment()` `[src/ggml-backend-impl.h:24]()`, `get_alloc_size()` `[src/ggml-backend-impl.h:28]()` | Defines buffer type capabilities and allocation sizing. |
| `ggml_backend_buffer_i` | `get_base()` `[src/ggml-backend-impl.h:56]()`, `init_tensor()` `[src/ggml-backend-impl.h:58]()`, `set_tensor()` `[src/ggml-backend-impl.h:62]()`, `cpy_tensor()` `[src/ggml-backend-impl.h:69]()` | Manages physical memory buffers and tensor data transfers. |

### Buffer Hierarchy and Instances

```mermaid
graph TB
    subgraph "ggml_backend_buffer_type_i"
        BufType["ggml_backend_buffer_type_t"]
        GetName["get_name()"]
        AllocBuf["alloc_buffer()"]
        GetAlign["get_alignment()"]
    end
    
    subgraph "Backend_Implementations"
        CPUType["CPU Buffer Type<br/>ggml_backend_cpu_buffer_type"]
        CUDAType["CUDA Buffer Type"]
        MetalType["Metal Buffer Type"]
    end
    
    subgraph "Buffer_Instances"
        CPUBuf["ggml_backend_buffer_t<br/>(Host RAM)"]
        GPUBuf["ggml_backend_buffer_t<br/>(Device VRAM)"]
    end
    
    BufType --> GetName
    BufType --> AllocBuf
    
    AllocBuf --> CPUType
    AllocBuf --> CUDAType
    AllocBuf --> MetalType
    
    CPUType --> CPUBuf
    CUDAType --> GPUBuf
```

Sources: `[src/ggml-backend-impl.h:17-87]`, `[src/ggml-backend.cpp:34-46]()`

## Memory Optimization Strategies

### In-Place Operations
GGML identifies operations that can safely reuse input memory for their outputs without intermediate allocations. The function `ggml_op_can_inplace()` returns true for element-wise and unary operations such as `GGML_OP_ADD`, `GGML_OP_MUL`, `GGML_OP_RMS_NORM`, and `GGML_OP_SILU_BACK` `[src/ggml-alloc.c:22-48]()`.

### View Operations
Operations like view transformations assign `view_src` and `view_offs` to reference existing tensor memory blocks without consuming additional physical storage `[src/ggml-backend.cpp:115-135]()`.

### Buffer Batching (`alloc_buffer_n`)
When allocating multiple tensors, `ggml_backend_buft_alloc_buffer_n_plan()` groups tensors into optimal buffer size partitions, avoiding allocation fragmentation and managing multiple backend buffers seamlessly `[src/ggml-backend.cpp:49-89]()`.

Sources: `[src/ggml-alloc.c:22-48]`, `[src/ggml-backend.cpp:49-89]`, `[src/ggml-backend.cpp:113-136]()`

---

# Page: Backend Interface and Abstraction

# Backend Interface and Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/common.cmake](cmake/common.cmake)
- [include/ggml-backend.h](include/ggml-backend.h)
- [include/ggml-blas.h](include/ggml-blas.h)
- [include/ggml-rpc.h](include/ggml-rpc.h)
- [include/ggml-sycl.h](include/ggml-sycl.h)
- [include/ggml-vulkan.h](include/ggml-vulkan.h)
- [include/ggml-webgpu.h](include/ggml-webgpu.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/ggml-alloc.c](src/ggml-alloc.c)
- [src/ggml-backend-impl.h](src/ggml-backend-impl.h)
- [src/ggml-backend-meta.cpp](src/ggml-backend-meta.cpp)
- [src/ggml-backend-reg.cpp](src/ggml-backend-reg.cpp)
- [src/ggml-backend.cpp](src/ggml-backend.cpp)
- [src/ggml-cuda/CMakeLists.txt](src/ggml-cuda/CMakeLists.txt)
- [src/ggml-hip/CMakeLists.txt](src/ggml-hip/CMakeLists.txt)
- [src/ggml-musa/CMakeLists.txt](src/ggml-musa/CMakeLists.txt)
- [src/ggml-rpc/ggml-rpc.cpp](src/ggml-rpc/ggml-rpc.cpp)

</details>



## Purpose and Scope

This document describes GGML's backend abstraction layer, which provides a polymorphic interface for executing tensor operations on heterogeneous hardware. The abstraction layer enables multiple backend implementations (CPU, CUDA, Vulkan, Metal, SYCL, etc.) to be used interchangeably through a common set of interfaces.

This page focuses on the interface definitions, registration mechanisms, buffer lifecycles, and dynamic loading. For information about multi-backend execution and graph scheduler logic, see [Graph Scheduler and Multi-Backend Execution](#2.5).

Sources: [include/ggml-backend.h:1-31](), [src/ggml-backend-impl.h:1-11]()

## Abstraction Layers

The backend system consists of five primary abstraction layers that build upon each other, defining a strict polymorphic hierarchy implemented via function pointer tables (`iface`) inside C structures.

Title: Backend Abstraction Hierarchy
```mermaid
graph TB
    subgraph CodeEntitySpace["Code Entity Space"]
        Reg["struct ggml_backend_reg<br/>src/ggml-backend-impl.h"]
        Dev["struct ggml_backend_device<br/>src/ggml-backend-impl.h"]
        BufT["struct ggml_backend_buffer_type<br/>src/ggml-backend-impl.h"]
        Buf["struct ggml_backend_buffer<br/>src/ggml-backend-impl.h"]
        Backend["struct ggml_backend<br/>src/ggml-backend-impl.h"]
        User["ggml_backend_load_all()<br/>src/ggml-backend-reg.cpp"]
    end
    
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Registry["Backend Registry<br/>Discovery & Registration"]
        Device["Backend Device<br/>Physical/Logical Hardware"]
        BufferType["Buffer Type<br/>Memory Properties"]
        Buffer["Backend Buffer<br/>Memory Allocation"]
        Stream["Backend Stream<br/>Execution Context"]
    end
    
    User -->|"discovers"| Reg
    Reg -->|"exposes"| Dev
    Dev -->|"provides"| BufT
    Dev -->|"creates"| Backend
    BufT -->|"allocates"| Buf
```

**Abstraction Layer Relationships**

| Layer | Structure Type | Responsibility | Lifetime |
|-------|----------------|----------------|----------|
| Registry | `ggml_backend_reg_t` | Backend discovery and enumeration | Process-wide singleton |
| Device | `ggml_backend_dev_t` | Hardware representation and properties | Static, per-device |
| Buffer Type | `ggml_backend_buffer_type_t` | Memory allocation properties | Static, per-device |
| Buffer | `ggml_backend_buffer_t` | Allocated memory instance | User-managed |
| Backend | `ggml_backend_t` | Execution stream/context | User-managed |

Sources: [include/ggml-backend.h:24-30](), [src/ggml-backend-impl.h:35-39](), [src/ggml-backend-impl.h:73-80](), [src/ggml-backend-impl.h:122-127](), [src/ggml-backend-impl.h:140-141](), [src/ggml-backend-reg.cpp:194-195]()

## Backend Registry Interface

The registry interface enables discovery and enumeration of available backends. Each backend library implements this interface to expose its devices. The registry is implemented as a singleton `ggml_backend_registry` in `src/ggml-backend-reg.cpp`.

Title: Registry Interface Architecture
```mermaid
graph LR
    subgraph CodeEntitySpace["Code Entity Space"]
        RegStruct["struct ggml_backend_reg<br/>src/ggml-backend-impl.h"]
        GetName["get_name()<br/>ggml_backend_reg_i"]
        GetDevCount["get_device_count()<br/>ggml_backend_reg_i"]
        GetDevice["get_device()<br/>ggml_backend_reg_i"]
        RegisterFn["register_backend()<br/>src/ggml-backend-reg.cpp"]
    end
    
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Registry["Backend Registry"]
        Query["Device Enumeration"]
    end
    
    Registry --> RegStruct
    RegStruct --> GetName
    RegStruct --> GetDevCount
    RegStruct --> GetDevice
    RegisterFn --> RegStruct
```

**Registry Interface Methods**

The registry structure defines:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `get_name` | `const char* (*)(ggml_backend_reg_t)` | Returns backend family name (e.g., "CUDA", "CPU") |
| `get_device_count` | `size_t (*)(ggml_backend_reg_t)` | Returns number of devices in this backend |
| `get_device` | `ggml_backend_dev_t (*)(ggml_backend_reg_t, size_t)` | Returns device at specified index |
| `get_proc_address` | `void* (*)(ggml_backend_reg_t, const char*)` | Returns function pointer for backend-specific extensions |

**Global Registry Access**

The registry is managed in `src/ggml-backend-reg.cpp`. It handles both static registration (via `ggml_backend_registry` constructor) and dynamic loading.

- `register_backend(reg)` — Internal method to register a backend and its devices [src/ggml-backend-reg.cpp:186-205]().

Sources: [src/ggml-backend-impl.h:194-210](), [include/ggml-backend.h:218-231](), [src/ggml-backend-reg.cpp:115-174](), [src/ggml-backend-reg.cpp:186-205]()

## Backend Device Interface

The device interface (`ggml_backend_device_i`) represents a physical or logical compute device. Each device provides capabilities, memory information, and factory methods for creating backends and buffers.

Title: Device Interface Structure
```mermaid
graph TB
    subgraph CodeEntitySpace["Code Entity Space"]
        DevStruct["struct ggml_backend_device<br/>src/ggml-backend-impl.h"]
        InitBackend["init_backend()<br/>ggml_backend_device_i"]
        GetBufType["get_buffer_type()<br/>ggml_backend_device_i"]
        SupportsOp["supports_op()<br/>ggml_backend_device_i"]
    end
    
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Device["Hardware Device"]
        Factory["Backend Factory"]
        Caps["Capability Checking"]
    end
    
    Device --> DevStruct
    DevStruct --> InitBackend
    DevStruct --> GetBufType
    DevStruct --> SupportsOp
```

**Device Types and Capabilities**

Device types defined in `include/ggml-backend.h`:

```c
enum ggml_backend_dev_type {
    GGML_BACKEND_DEVICE_TYPE_CPU,    // CPU using system memory
    GGML_BACKEND_DEVICE_TYPE_GPU,    // GPU with dedicated VRAM
    GGML_BACKEND_DEVICE_TYPE_IGPU,   // Integrated GPU (shared memory)
    GGML_BACKEND_DEVICE_TYPE_ACCEL,  // Accelerator (BLAS, AMX)
    GGML_BACKEND_DEVICE_TYPE_META    // Meta backend (multi-device)
};
```

**Device Interface Methods**

Key methods defined in the device interface include:
- **Property Access**: `get_name`, `get_description`, `get_memory`, `get_type`, `get_props` [src/ggml-backend-meta.cpp:87-146]().
- **Backend Creation**: `init_backend(dev, params)` — Creates a backend instance.
- **Buffer Types**: `get_buffer_type`, `get_host_buffer_type`, `buffer_from_host_ptr`.
- **Capability Queries**: `supports_op`, `supports_buft`, `offload_op`.

Sources: [src/ggml-backend-impl.h:140-188](), [include/ggml-backend.h:130-186](), [src/ggml-backend-meta.cpp:87-146]()

## Backend Buffer Type Interface

The buffer type interface (`ggml_backend_buffer_type_i`) describes properties and constraints for memory allocation without actually allocating memory. Each device provides one or more buffer types.

**Buffer Type Interface Definition**

From `src/ggml-backend-impl.h`:

| Method | Required | Purpose |
|--------|----------|---------|
| `get_name` | Yes | Returns descriptive name (e.g., "CUDA", "CPU", "Vulkan") |
| `alloc_buffer` | Yes | Allocates a buffer of specified size |
| `alloc_buffer_n` | Optional | Allocates list of tensors into one or more buffers |
| `get_alignment` | Yes | Returns required tensor alignment in bytes |
| `get_max_size` | Optional | Maximum buffer size (defaults to `SIZE_MAX`) |
| `get_alloc_size` | Optional | Size needed for tensor including padding (defaults to `ggml_nbytes`) |
| `is_host` | Optional | Whether memory is in standard host address space (defaults to `false`) |

**Public Buffer Type API**

Functions implemented in `src/ggml-backend.cpp`:
- `ggml_backend_buft_name(buft)` [src/ggml-backend.cpp:34-37]()
- `ggml_backend_buft_alloc_buffer(buft, size)` [src/ggml-backend.cpp:39-46]()
- `ggml_backend_buft_get_alignment(buft)` [src/ggml-backend.cpp:180-183]()

Sources: [src/ggml-backend-impl.h:17-39](), [include/ggml-backend.h:37-45](), [src/ggml-backend.cpp:34-46](), [src/ggml-backend.cpp:180-183]()

## Backend Buffer Interface

The buffer interface (`ggml_backend_buffer_i`) represents an actual allocated memory region. Buffers manage tensor data and provide operations for data transfer.

**Buffer Interface Definition**

From `src/ggml-backend-impl.h`:

| Method | Required | Purpose |
|--------|----------|---------|
| `free_buffer` | Optional | Deallocate buffer resources |
| `get_base` | Yes* | Returns base address pointer (*optional for multi-buffer) |
| `init_tensor` | Optional | Initialize backend-specific tensor data |
| `memset_tensor` | Optional | Fill tensor region with value |
| `set_tensor` | Yes | Copy data from host to tensor |
| `get_tensor` | Yes | Copy data from tensor to host |
| `cpy_tensor` | Optional | Copy tensor between buffers |
| `clear` | Yes | Clear entire buffer to value |

**Buffer Usage Hints**

Buffers can be tagged with usage hints via `include/ggml-backend.h`:
```c
enum ggml_backend_buffer_usage {
    GGML_BACKEND_BUFFER_USAGE_ANY = 0,      // General purpose
    GGML_BACKEND_BUFFER_USAGE_WEIGHTS = 1,  // Model weights
    GGML_BACKEND_BUFFER_USAGE_COMPUTE = 2,  // Compute/intermediate tensors
};
```

Sources: [src/ggml-backend-impl.h:50-79](), [include/ggml-backend.h:51-69]()

## Backend Interface (Execution Streams)

The backend interface (`ggml_backend_i`) represents an execution stream or context for computation. A backend can execute computation graphs and manage asynchronous operations.

**Backend Interface Definition**

From `src/ggml-backend-impl.h`:

| Method | Required | Purpose |
|--------|----------|---------|
| `get_name` | Yes | Returns backend instance name |
| `free` | Yes | Destroys backend and releases resources |
| `set_tensor_async` | Optional | Asynchronously upload tensor data |
| `get_tensor_async` | Optional | Asynchronously download tensor data |
| `synchronize` | Optional | Wait for all pending async operations |
| `graph_compute` | Yes | Execute computation graph |

Sources: [src/ggml-backend-impl.h:122-180](), [include/ggml-backend.h:77-110]()

## Dynamic Backend Loading

Backends can be built as shared libraries and loaded at runtime. This is controlled by the `GGML_BACKEND_DL` CMake option.

Title: Dynamic Backend Loading Flow
```mermaid
graph TB
    subgraph CodeEntitySpace["Code Entity Space"]
        Load["ggml_backend_registry::load_backend()<br/>src/ggml-backend-reg.cpp"]
        LoadLib["dl_load_library()<br/>src/ggml-backend-reg.cpp"]
        ScoreSym["ggml_backend_score()<br/>src/ggml-backend-reg.cpp"]
        InitSym["ggml_backend_init()<br/>src/ggml-backend-reg.cpp"]
    end
    
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Scan["Scan Directory"]
        Open["Open Shared Library"]
        Verify["Score & Initialize"]
    end
    
    Scan --> Load
    Load --> LoadLib
    LoadLib --> Open
    Open --> ScoreSym
    ScoreSym --> Verify
    Verify --> InitSym
```

**Dynamic Loading Interface**

The registry implementation in `src/ggml-backend-reg.cpp` handles dynamic backends:
- **Library Loading**: `dl_load_library` wraps OS-specific loaders (`LoadLibrary` on Windows, `dlopen` on POSIX) [src/ggml-backend-reg.cpp:221-228]().
- **Symbol Discovery**: Lookups `ggml_backend_init` and `ggml_backend_score` [src/ggml-backend-reg.cpp:229-245]().

Sources: [src/ggml-backend-reg.cpp:214-258](), [CMakeLists.txt:86-87]()

## Events and Synchronization

Backend events provide fine-grained synchronization between execution streams, enabling efficient parallelism across backends.

**Event API**

Events are created per-device and used to synchronize between backends via `include/ggml-backend.h`.

Sources: [include/ggml-backend.h:117-124](), [src/ggml-backend-impl.h:114-116]()

## Multi-Buffer and Meta-Backend

GGML supports multi-buffer abstractions where a single logical buffer spans multiple physical backend buffers, paired with the `Meta` backend for multi-device operations [src/ggml-backend-meta.cpp:54-116]().

Sources: [src/ggml-backend-meta.cpp:54-116]()

---

# Page: Graph Scheduler and Multi-Backend Execution

# Graph Scheduler and Multi-Backend Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ggml-backend.h](include/ggml-backend.h)
- [include/ggml-rpc.h](include/ggml-rpc.h)
- [src/ggml-alloc.c](src/ggml-alloc.c)
- [src/ggml-backend-impl.h](src/ggml-backend-impl.h)
- [src/ggml-backend-meta.cpp](src/ggml-backend-meta.cpp)
- [src/ggml-backend.cpp](src/ggml-backend.cpp)
- [src/ggml-rpc/ggml-rpc.cpp](src/ggml-rpc/ggml-rpc.cpp)

</details>



## Purpose and Scope

This document describes the graph scheduler (`ggml_backend_sched`), which enables transparent execution of GGML computation graphs across multiple heterogeneous backend devices. The scheduler automatically:

- Assigns operations to optimal backends based on capabilities and tensor locations.
- Partitions graphs into backend-specific sub-graphs (splits).
- Manages cross-backend tensor copying.
- Allocates compute buffers across multiple backend types.
- Coordinates pipeline parallelism for overlapping execution.

For information about the backend abstraction layer that the scheduler uses, see **2.4. Backend Interface and Abstraction**. For details on memory allocation algorithms, see **2.3. Memory Management and Allocation**.

Sources: [src/ggml-backend.cpp:659-1713](), [include/ggml-backend.h:250-342]()

---

## Scheduler Architecture

The scheduler sits between user code and individual backends, coordinating multi-backend graph execution. The core data structure `ggml_backend_sched` maintains state for backend assignment, memory allocation, and split execution.

### Scheduler Data Structure

The following diagram illustrates the relationship between the scheduler and its managed code entities.

**Scheduler Entity Relationship and Code Entities**
```mermaid
graph TB
    subgraph "ggml_backend_sched"
        Backends["backends[n_backends]<br/>ggml_backend_t"]
        Bufts["bufts[n_backends]<br/>ggml_backend_buffer_type_t"]
        Galloc["galloc<br/>ggml_gallocr_t"]
        HashSet["hash_set<br/>ggml_hash_set"]
        NodeIDs["node_backend_ids[]<br/>int*"]
        Splits["splits[]<br/>ggml_backend_sched_split*"]
        Events["events[backends][copies]<br/>ggml_backend_event_t"]
    end
    
    subgraph "Split Partitioning"
        Split["ggml_backend_sched_split"]
        SplitBackend["backend_id"]
        SplitRange["i_start, i_end"]
        SplitInputs["inputs[]<br/>ggml_tensor*"]
        SplitGraph["graph<br/>ggml_cgraph"]
    end
    
    Backends --> Splits
    Splits --> Split
    Split --> SplitBackend
    Split --> SplitRange
    Split --> SplitInputs
    Split --> SplitGraph
    
    Galloc -.allocates.-> Bufts
    HashSet -.indexes.-> NodeIDs
```
Sources: [src/ggml-backend.cpp:673-737]()

The scheduler maintains:
- **`backends[]`**: Ordered list of backends (lower index = higher priority). [src/ggml-backend.cpp:684-684]()
- **`bufts[]`**: Corresponding buffer types for each backend. [src/ggml-backend.cpp:685-685]()
- **`galloc`**: Graph allocator managing memory across all buffer types. [src/ggml-backend.cpp:688-688]()
- **`hash_set`**: Hash table mapping tensors to their assigned backend IDs. [src/ggml-backend.cpp:694-694]()
- **`node_backend_ids[]`**: Backend assignment for each graph node. [src/ggml-backend.cpp:697-697]()
- **`splits[]`**: Array of split structures defining backend boundaries. [src/ggml-backend.cpp:707-707]()
- **`events[][]`**: 2D array for pipeline parallelism synchronization. [src/ggml-backend.cpp:712-712]()

### Key Configuration Constants

| Constant | Value | Purpose |
|----------|---------|---------|
| `GGML_SCHED_MAX_BACKENDS` | 16 | Maximum number of backends. [src/ggml-backend.cpp:661-661]() |
| `GGML_SCHED_MAX_SPLIT_INPUTS` | 30 | Maximum inputs per split. [src/ggml-backend.cpp:662-662]() |
| `GGML_SCHED_MAX_COPIES` | 4 | Pipeline parallelism depth. [src/ggml-backend.cpp:663-663]() |

Sources: [src/ggml-backend.cpp:659-737]()

---

## Five-Pass Graph Splitting Algorithm

The scheduler employs a five-pass algorithm in `ggml_backend_sched_split_graph` to assign operations to backends, optimizing for data locality and backend capabilities.

### Assignment Algorithm Overview

**Five-Pass Graph Splitting Algorithm (`ggml_backend_sched_split_graph`)**
```mermaid
graph TB
    Start["Input: ggml_cgraph"]
    
    subgraph "Pass 1: Pre-allocated Tensors"
        P1["Assign nodes via<br/>ggml_backend_sched_backend_id_from_cur"]
    end
    
    subgraph "Pass 2: Proximity Expansion"
        P2Down["Expand GPU down:<br/>Contiguous Forward"]
        P2Up["Expand GPU up:<br/>Contiguous Backward"]
        P2RestDown["Expand rest down:<br/>Include CPU"]
        P2RestUp["Expand rest up:<br/>Finalize"]
    end
    
    subgraph "Pass 3: Priority Upgrade"
        P3["Upgrade to higher priority<br/>if buft is supported"]
    end
    
    subgraph "Pass 4: Fallback"
        P4["Assign unassigned nodes<br/>to first capable backend"]
    end
    
    subgraph "Pass 5: Split Generation"
        P5["Create ggml_backend_sched_split<br/>at backend boundaries"]
    end
    
    End["Output: Partitioned Graph"]
    
    Start --> P1
    P1 --> P2Down
    P2Down --> P2Up
    P2Up --> P2RestDown
    P2RestDown --> P2RestUp
    P2RestUp --> P3
    P3 --> P4
    P4 --> P5
    P5 --> End
```
Sources: [src/ggml-backend.cpp:923-1181]()

### Pass 1: Pre-allocated Tensor Assignment

The first pass assigns nodes based on tensors that are already allocated in specific backends (typically model weights) or explicitly marked as inputs.

Key function: `ggml_backend_sched_backend_id_from_cur` examines each tensor's allocation status:
1. Check destination tensor buffer → use that backend. [src/ggml-backend.cpp:790-793]()
2. Check view source buffer → use that backend. [src/ggml-backend.cpp:795-798]()
3. Check if tensor has `GGML_TENSOR_FLAG_INPUT` → assign to CPU (last backend). [src/ggml-backend.cpp:800-803]()
4. Check source tensors for `GGML_BACKEND_BUFFER_USAGE_WEIGHTS` → prefer weight's backend. [src/ggml-backend.cpp:806-815]()
5. Check if higher-priority backend wants to offload via `ggml_backend_dev_offload_op`. [src/ggml-backend.cpp:823-832]()

### Pass 2: Expand Adjacent Assignments

Pass 2 performs four expansion sub-passes to assign contiguous regions to the same backend, avoiding excessive backend switches.

- **Pass 2.1 - Expand GPU Down**: Forward iteration skipping CPU to extend GPU regions. [src/ggml-backend.cpp:979-1004]()
- **Pass 2.2 - Expand GPU Up**: Backward iteration skipping CPU. [src/ggml-backend.cpp:1005-1025]()
- **Pass 2.3 - Expand Rest Down**: Forward iteration including CPU to fill gaps. [src/ggml-backend.cpp:1026-1041]()
- **Pass 2.4 - Expand Rest Up**: Backward iteration including CPU for final gap filling. [src/ggml-backend.cpp:1042-1057]()

### Pass 3: Upgrade to Higher Priority Backends

Pass 3 attempts to upgrade nodes to higher-priority backends if they support all source tensor buffer types. This is implemented by checking `ggml_backend_dev_supports_buft` for all operands. [src/ggml-backend.cpp:1059-1091]()

### Pass 5: Create Split Structures

Pass 5 identifies backend boundaries and creates `ggml_backend_sched_split` structures. A new split begins when the backend ID changes from the previous node or the split exceeds `GGML_SCHED_MAX_SPLIT_INPUTS`. [src/ggml-backend.cpp:1105-1181]()

Sources: [src/ggml-backend.cpp:780-1181]()

---

## Split Execution and Tensor Copying

After graph splitting, the scheduler executes each split sequentially via `ggml_backend_sched_graph_compute_async`, inserting tensor copies at split boundaries.

### Execution Flow

**Scheduler Execution Sequence (`ggml_backend_sched_graph_compute_async`)**
```mermaid
sequenceDiagram
    participant Sched as "ggml_backend_sched"
    participant B1 as "Backend 1 (GPU)"
    participant B2 as "Backend 2 (CPU)"
    
    Note over Sched: Split graph (5-pass)
    
    loop For each split s
        Note over Sched: Copy split inputs if needed
        Sched->>B1: ggml_backend_tensor_copy_async()
        
        Note over Sched: Compute sub-graph
        Sched->>B1: ggml_backend_graph_compute_async()
    end
    
    Sched->>Sched: ggml_backend_sched_synchronize()
```
Sources: [src/ggml-backend.cpp:1586-1705]()

### Asynchronous Copy Mechanism

The scheduler identifies which tensors need copying by checking if a split's input tensor is assigned to a different backend. It uses `ggml_backend_tensor_copy_async` for non-blocking transfers. [src/ggml-backend.cpp:1464-1525]()

If a backend does not support asynchronous copies, it falls back to `ggml_backend_tensor_copy` which synchronizes the source backend and performs a blocking copy. [src/ggml-backend.cpp:412-431]()

Sources: [src/ggml-backend.cpp:412-431](), [src/ggml-backend.cpp:1464-1525](), [src/ggml-backend.cpp:1586-1705]()

---

## Memory Management Integration

The scheduler integrates with the graph allocator (`ggml_gallocr`) to manage compute buffers.

**Graph Allocation Code Flow**
```mermaid
graph LR
    subgraph "ggml_backend_sched_alloc_graph"
        CallAlloc["ggml_gallocr_alloc_graph"]
    end
    
    subgraph "ggml-alloc.c Implementation"
        Reset["ggml_dyn_tallocr_reset"]
        Plan["ggml_gallocr_alloc_graph_inst"]
        Physical["ggml_backend_buft_alloc_buffer"]
    end
    
    CallAlloc --> Reset
    Reset --> Plan
    Plan --> Physical
```
Sources: [src/ggml-alloc.c:840-900](), [src/ggml-backend.cpp:1236-1262]()

The scheduler calls `ggml_gallocr_alloc_graph`, which:
1. Resets dynamic allocators via `ggml_dyn_tallocr_reset`. [src/ggml-alloc.c:846-848]()
2. Performs liveness analysis to reuse memory addresses. [src/ggml-alloc.c:721-826]()
3. Allocates physical backend buffers via `ggml_backend_buft_alloc_buffer`. [src/ggml-alloc.c:907-949]()

Sources: [src/ggml-alloc.c:721-949](), [src/ggml-backend.cpp:1236-1262]()

---

## Pipeline Parallelism

Pipeline parallelism allows overlapping execution across multiple graph evaluations by using multiple "slots" for intermediate tensors.

### Event-Based Synchronization

When `parallel` is enabled in `ggml_backend_sched_new`, the scheduler uses `ggml_backend_event_t` to coordinate between slots. [src/ggml-backend.cpp:1236-1262]()

1. **Wait**: Before executing a split in slot `N`, the scheduler waits for the event associated with split `S` in slot `N-1` using `ggml_backend_event_wait`. [src/ggml-backend.cpp:1603-1635]()
2. **Record**: After launching the split computation, it records a new event via `ggml_backend_event_record`. [src/ggml-backend.cpp:1636-1650]()
3. **Rotate**: The `cur_copy` index is incremented modulo `n_copies` for the next graph execution. [src/ggml-backend.cpp:1685-1690]()

Sources: [src/ggml-backend.cpp:1236-1262](), [src/ggml-backend.cpp:1603-1690]()

---

## Summary of Key Functions

| Function | File | Description |
|----------|------|-------------|
| `ggml_backend_sched_new` | [src/ggml-backend.cpp:1236]() | Initializes the scheduler with a set of backends. |
| `ggml_backend_sched_split_graph` | [src/ggml-backend.cpp:923]() | Implementation of the 5-pass splitting algorithm. |
| `ggml_backend_sched_graph_compute_async` | [src/ggml-backend.cpp:1586]() | Executes the partitioned graph asynchronously. |
| `ggml_backend_sched_reserve` | [src/ggml-backend.cpp:1407]() | Pre-allocates memory based on a measure graph. |
| `ggml_backend_sched_set_tensor_backend` | [src/ggml-backend.cpp:1372]() | Manually overrides backend assignment for a tensor. |

Sources: [src/ggml-backend.cpp:659-1713](), [include/ggml-backend.h:250-342](), [src/ggml-alloc.c:460-972]()

---

# Page: GGUF File Format

# GGUF File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [docs/gguf.md](docs/gguf.md)
- [examples/magika/convert.py](examples/magika/convert.py)
- [examples/magika/main.cpp](examples/magika/main.cpp)
- [examples/yolo/yolov3-tiny.cpp](examples/yolo/yolov3-tiny.cpp)
- [include/gguf.h](include/gguf.h)
- [src/gguf.cpp](src/gguf.cpp)
- [tests/test-customop.c](tests/test-customop.c)

</details>



GGUF is a binary file format designed for fast model loading, saving, and ease of reading. It serves as the primary serialization format for GGML-based executors, replacing legacy formats like GGJT [docs/gguf.md:3-11](). GGUF is specifically engineered to support `mmap` compatibility, extensibility, and single-file deployment, ensuring that all metadata and tensor data required for inference are contained within a single file [docs/gguf.md:13-17]().

## 1. File Structure

A GGUF file is composed of a header, a key-value metadata section, tensor descriptors, and the actual tensor data binary blob [include/gguf.h:2-24]().

### 1.1 Binary Layout Overview

The following diagram illustrates the sequential data flow and structure of a GGUF file mapped directly to code structures defined in [src/gguf.cpp]() and [include/gguf.h]().

**GGUF Serialized Layout and Code Mapping**
```mermaid
graph TD
    subgraph "Header Structure"
        Magic["Magic('GGUF')"] --> Version["Version(uint32_t)"]
        Version --> TensorCount["TensorCount(uint64_t)"]
        TensorCount --> KVCount["KVPairCount(uint64_t)"]
    end

    subgraph "Metadata Mapping"
        KVCount --> gguf_kv["struct gguf_kv"]
    end

    subgraph "Tensor Descriptors"
        gguf_kv --> gguf_tensor_info["struct gguf_tensor_info"]
    end

    subgraph "Tensor Data"
        gguf_tensor_info --> Padding["AlignmentPadding"]
        Padding --> BinaryBlob["TensorDataBinaryBlob"]
    end
```
Sources: [include/gguf.h:2-24](), [src/gguf.cpp:131-217]()

### 1.2 Alignment Rules
GGUF uses a specific alignment for tensor data to enable efficient memory mapping and SIMD access. By default, this is `GGUF_DEFAULT_ALIGNMENT` (32 bytes) [include/gguf.h:46](). However, this can be overridden by a special metadata key `general.alignment` (`GGUF_KEY_GENERAL_ALIGNMENT`) [include/gguf.h:29-30](), [include/gguf.h:44](). Tensor offsets within the data blob must be a multiple of this alignment [src/gguf.cpp:212-215]().

Sources: [include/gguf.h:29-46](), [src/gguf.cpp:212-215]()

## 2. Metadata and Key-Value Pairs

The defining feature of GGUF is its extensible key-value system. Unlike its predecessors, which used fixed-order untyped hyperparameters, GGUF uses a `gguf_kv` structure [src/gguf.cpp:131-210]().

### 2.1 Supported Types
The `gguf_type` enum defines the available data types for metadata values [include/gguf.h:53-68](). Types are mapped to internal sizes and names for serialization via `gguf_type_size()` [src/gguf.cpp:92-131]().

| Type | Description | Size (Bytes) |
| :--- | :--- | :--- |
| `GGUF_TYPE_UINT8` | Unsigned 8-bit integer | 1 |
| `GGUF_TYPE_INT8` | Signed 8-bit integer | 1 |
| `GGUF_TYPE_UINT16` | Unsigned 16-bit integer | 2 |
| `GGUF_TYPE_INT16` | Signed 16-bit integer | 2 |
| `GGUF_TYPE_UINT32` | Unsigned 32-bit integer | 4 |
| `GGUF_TYPE_INT32` | Signed 32-bit integer | 4 |
| `GGUF_TYPE_FLOAT32` | 32-bit float | 4 |
| `GGUF_TYPE_BOOL` | Boolean (stored as `int8_t`) | 1 |
| `GGUF_TYPE_STRING` | Length-prefixed string | Variable |
| `GGUF_TYPE_ARRAY` | Homogeneous array of types | Variable |
| `GGUF_TYPE_UINT64` | Unsigned 64-bit integer | 8 |
| `GGUF_TYPE_INT64` | Signed 64-bit integer | 8 |
| `GGUF_TYPE_FLOAT64` | 64-bit float | 8 |

Sources: [include/gguf.h:53-68](), [src/gguf.cpp:92-131]()

### 2.2 Key-Value Implementation and Code Entities
Metadata is managed via `gguf_kv` objects inside `gguf_context`, storing keys, types, and raw or string data vectors [src/gguf.cpp:131-140](), [src/gguf.cpp:217-228]().

**Metadata Architecture and API Flow**
```mermaid
graph LR
    gguf_context["struct gguf_context"] -->|contains vector of| gguf_kv["struct gguf_kv"]
    gguf_kv -->|specifies| gguf_type["enum gguf_type"]
    gguf_kv -->|queries via| gguf_get_val["gguf_get_val_*"]
    gguf_type -->|sizes looked up via| gguf_type_size["gguf_type_size"]
```
Sources: [include/gguf.h:53-68](), [include/gguf.h:106-118](), [src/gguf.cpp:128-140](), [src/gguf.cpp:217-228]()

## 3. Tensor Serialization and Loading

Tensors in GGUF are described by `gguf_tensor_info`, which wraps a `ggml_tensor` and adds file-specific offset metadata [src/gguf.cpp:212-215]().

### 3.1 Tensor Descriptors
The descriptor includes:
1.  **Name**: Length-prefixed string [include/gguf.h:18]().
2.  **Dimensions**: Number of dimensions (`uint32_t`) and the size of each (`int64_t`) [include/gguf.h:19-21]().
3.  **Type**: The `ggml_type` (e.g., `GGML_TYPE_F32`, `GGML_TYPE_Q4_0`) [include/gguf.h:22]().
4.  **Offset**: The relative offset of this tensor's data within the binary blob [include/gguf.h:23]().

Sources: [include/gguf.h:18-23]()

### 3.2 Loading and Allocation Flow
The `gguf_init_from_file` function reads the file header and descriptors into a `gguf_context`. If a `ggml_context` is provided in `gguf_init_params`, GGUF can automatically allocate the `ggml_tensor` objects [include/gguf.h:72-84]().

**Tensor Initialization Data Flow**
```mermaid
sequenceDiagram
    participant App as "Application"
    participant GGUF as "gguf_init_from_file"
    participant GGML as "ggml_new_tensor"

    App->>GGUF: gguf_init_from_file(fname, params)
    GGUF->>GGUF: read_header() & read_kv_pairs()
    GGUF->>GGUF: read_tensor_info()
    alt params.ctx is not NULL
        GGUF->>GGML: ggml_new_tensor(ctx, type, ne)
        Note right of GGML: Tensor objects created in ggml_context
    end
    GGUF-->>App: return struct gguf_context *
```
Sources: [include/gguf.h:72-84](), [src/gguf.cpp:1255-1350](), [examples/magika/main.cpp:95-100]()

## 4. Implementation Details (`gguf.cpp`)

The core logic for reading and writing GGUF files resides in `src/gguf.cpp`.

### 4.1 `gguf_context` Structure
The `gguf_context` is the primary handle for GGUF operations, maintaining version, metadata, and tensor information [src/gguf.cpp:217-228]().

```cpp
struct gguf_context {
    uint32_t version = GGUF_VERSION;
    std::vector<struct gguf_kv> kv;
    std::vector<struct gguf_tensor_info> info;
    size_t alignment = GGUF_DEFAULT_ALIGNMENT;
    size_t offset    = 0; // offset of data blob from file start
    size_t size      = 0; // size of data in bytes
    void * data      = nullptr;
};
```
Sources: [src/gguf.cpp:217-228]()

### 4.2 Reading and Writing Logic
The GGUF reader handles low-level file I/O using platform-independent 64-bit offsets via `gguf_fseek` and `gguf_ftell` [src/gguf.cpp:21-29](). Writing is typically executed via conversion scripts such as Python's `gguf.GGUFWriter` which invokes `write_header_to_file()`, `write_kv_data_to_file()`, and `write_tensors_to_file()` [examples/magika/convert.py:19-22]().

Sources: [src/gguf.cpp:21-29](), [examples/magika/convert.py:19-22]()

## 5. Naming Convention

GGUF files follow a standardized naming convention to allow humans to identify model properties without loading the file [docs/gguf.md:21-23]():

`[<Sidecar>]<BaseName><SizeLabel><FineTune><Version><Encoding><Type><Shard>.gguf`

*   **Sidecar**: Optional auxiliary module prefix (e.g., `mmproj-` for multimodal projectors, `mtp-` for multi-token prediction heads) [docs/gguf.md:26-28]().
*   **BaseName**: Model architecture or base type (e.g., `Llama-3`) [docs/gguf.md:29-30]().
*   **SizeLabel**: Parameter weight class using scale prefixes like `B` (Billion) or `M` (Million) (e.g., `8B`, `70B`) [docs/gguf.md:31-39]().
*   **FineTune**: Fine-tuning goal (e.g., `Instruct`, `Chat`) [docs/gguf.md:40-41]().
*   **Version**: Model version number (e.g., `v1.0`) [docs/gguf.md:42-44]().
*   **Encoding**: Weights encoding scheme (e.g., `Q4_K_M`, `F16`) [docs/gguf.md:45]().
*   **Type**: Purpose of the file (e.g., `LoRA` adapter, `vocab` only) [docs/gguf.md:46-49]().
*   **Shard**: Shard position for multi-file models (e.g., `00001-of-00009`) [docs/gguf.md:50-54]().

Sources: [docs/gguf.md:21-54]()

---

# Page: Hardware Backends

# Hardware Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/common.cmake](cmake/common.cmake)
- [include/ggml-backend.h](include/ggml-backend.h)
- [include/ggml-rpc.h](include/ggml-rpc.h)
- [include/ggml-webgpu.h](include/ggml-webgpu.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/ggml-alloc.c](src/ggml-alloc.c)
- [src/ggml-backend-impl.h](src/ggml-backend-impl.h)
- [src/ggml-backend-meta.cpp](src/ggml-backend-meta.cpp)
- [src/ggml-backend-reg.cpp](src/ggml-backend-reg.cpp)
- [src/ggml-backend.cpp](src/ggml-backend.cpp)
- [src/ggml-cuda/CMakeLists.txt](src/ggml-cuda/CMakeLists.txt)
- [src/ggml-hip/CMakeLists.txt](src/ggml-hip/CMakeLists.txt)
- [src/ggml-musa/CMakeLists.txt](src/ggml-musa/CMakeLists.txt)
- [src/ggml-rpc/ggml-rpc.cpp](src/ggml-rpc/ggml-rpc.cpp)

</details>



## Purpose and Scope

This page provides an overview of GGML's hardware backend ecosystem, which enables tensor computation across diverse accelerators including CPUs, NVIDIA GPUs, AMD GPUs, Intel devices, Apple Silicon, Qualcomm NPUs, Huawei NPUs, and other accelerators [src/ggml-backend-reg.cpp:29-87](). The backend system provides a unified abstraction layer that allows the same tensor operations to execute on different hardware platforms through polymorphic interfaces [src/ggml-backend-impl.h:122-145](). 

This page covers the backend registration mechanism, device enumeration, buffer type system, and dynamic loading capabilities. For details on specific backend implementations, see the child pages listed below:
- CPU Backend: [CPU Backend](#3.1)
- CUDA Backend: [CUDA Backend](#3.2)
  - Core Operations: [CUDA Core Operations](#3.2.1)
  - FlashAttention Implementation: [FlashAttention Implementation](#3.2.2)
- Vulkan Backend: [Vulkan Backend](#3.3)
- Metal Backend: [Metal Backend](#3.4)
- SYCL Backend: [SYCL Backend](#3.5)
- OpenCL Backend: [OpenCL Backend](#3.6)
- CANN Backend: [CANN Backend](#3.7)
- Hexagon / HTP Backend: [Hexagon / HTP Backend](#3.8)
- Additional Backends (WebGPU, OpenVINO, RPC, ZenDNN, zDNN, BLAS, etc.): [Additional Backends](#3.9)

For information about the backend abstraction layer and multi-backend scheduler, see [Backend Interface and Abstraction](#2.4) and [Graph Scheduler and Multi-Backend Execution](#2.5).

Sources: [src/ggml-backend-reg.cpp:29-87](), [src/ggml-backend-impl.h:122-145]()

---

## Backend Architecture Overview

GGML backends follow a tiered architecture consisting of **backend registration** (`ggml_backend_reg_t`), **hardware devices** (`ggml_backend_dev_t`), and **compute streams/backends** (`ggml_backend_t`) [include/ggml-backend.h:27-30](). Each tier establishes a clean separation between discovery, device properties, memory allocation, and execution.

```mermaid
graph TB
    subgraph "RegistrationLayer"
        Reg["ggml_backend_reg"]
        RegIface["ggml_backend_reg_i"]
    end
    
    subgraph "DeviceLayer"
        Dev["ggml_backend_dev"]
        DevIface["ggml_backend_device_i"]
        DevProps["ggml_backend_dev_props"]
    end
    
    subgraph "BackendInstanceLayer"
        Backend["ggml_backend"]
        BackendIface["ggml_backend_i"]
    end
    
    subgraph "BufferManagement"
        BufferType["ggml_backend_buffer_type"]
        Buffer["ggml_backend_buffer"]
    end
    
    Reg -->|"Metadata"| RegIface
    Reg -->|"Enumerates"| Dev
    Dev -->|"Interface"| DevIface
    Dev -->|"Properties"| DevProps
    Dev -->|"Initializes"| Backend
    Backend -->|"Operations"| BackendIface
    Dev -->|"Allocates"| BufferType
    BufferType -->|"Creates"| Buffer
    Backend -->|"Uses"| Buffer
```

**Backend Architecture Hierarchy**

The registration layer (`ggml_backend_reg`) provides static metadata about a backend ecosystem and enumerates available hardware units [include/ggml-backend.h:29-30](). Each device (`ggml_backend_dev`) exposes properties such as free and total memory via `ggml_backend_dev_memory` [src/ggml-backend-meta.cpp:99-110](). Backend instances (`ggml_backend`) execute computation graphs and handle asynchronous tensor transfers [include/ggml-backend.h:79-108]().

Sources: [include/ggml-backend.h:27-30](), [src/ggml-backend-meta.cpp:99-110](), [src/ggml-backend-impl.h:122-145]()

---

## Backend Registration System

The backend registration system manages static and dynamically loaded backends through the `ggml_backend_registry` singleton [src/ggml-backend-reg.cpp:115-174](). Backends register themselves either at compile-time or by loading shared libraries at runtime [src/ggml-backend-reg.cpp:186-205]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        StaticRegs["ggml_backend_cpu_reg() ggml_backend_cuda_reg() ggml_backend_metal_reg() ggml_backend_vk_reg()"]
        Registry["struct ggml_backend_registry"]
        LoadFunc["ggml_backend_registry::load_backend() dl_load_library()"]
    end
    
    subgraph "NaturalLanguageSpace"
        Init["ProgramInitializationSingletonConstruction"]
        DynamicLoad["RuntimeSharedLibraryLoading"]
    end
    
    Init -->|"RegistersStatic"| StaticRegs
    StaticRegs -->|"Populates"| Registry
    DynamicLoad -->|"LoadsDynamic"| LoadFunc
    LoadFunc -->|"AddsTo"| Registry
```

**Backend Registration Flow and Code Entities**

Static backends are registered during program initialization inside the `ggml_backend_registry` constructor [src/ggml-backend-reg.cpp:119-174](). Dynamic backends are discovered and loaded via platform-specific dynamic loading functions (`dl_load_library`) [src/ggml-backend-reg.cpp:220-227]().

| Field | Type | Purpose |
|-------|------|---------|
| `reg` | `ggml_backend_reg_t` | Backend registration interface pointer [src/ggml-backend-reg.cpp:111]() |
| `handle` | `dl_handle_ptr` | Dynamic library handle (`nullptr` for static linkage) [src/ggml-backend-reg.cpp:112]() |

Sources: [src/ggml-backend-reg.cpp:106-114](), [src/ggml-backend-reg.cpp:119-174](), [src/ggml-backend-reg.cpp:220-227]()

---

## Compile-Time Backend Selection and Registration

The build system determines which backends are compiled based on CMake configuration options [CMakeLists.txt:151-190](). Static backends are conditionally included via preprocessor definitions [src/ggml-backend-reg.cpp:29-91]().

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        RegCPU["ggml_backend_cpu_reg()"]
        RegCUDA["ggml_backend_cuda_reg()"]
        RegMetal["ggml_backend_metal_reg()"]
        RegVulkan["ggml_backend_vk_reg()"]
        RegSYCL["ggml_backend_sycl_reg()"]
    end
    
    subgraph "NaturalLanguageSpace"
        OptCPU["GGML_CPUOption"]
        OptCUDA["GGML_CUDAOption"]
        OptMetal["GGML_METALOption"]
        OptVulkan["GGML_VULKANOption"]
        OptSYCL["GGML_SYCLOption"]
    end
    
    OptCPU -->|"DefinesGGML_USE_CPU"| RegCPU
    OptCUDA -->|"DefinesGGML_USE_CUDA"| RegCUDA
    OptMetal -->|"DefinesGGML_USE_METAL"| RegMetal
    OptVulkan -->|"DefinesGGML_USE_VULKAN"| RegVulkan
    OptSYCL -->|"DefinesGGML_USE_SYCL"| RegSYCL
```

**Compile-Time Backend Inclusion and Registration**

Backends are registered in a prioritized sequence, where hardware accelerators are initialized before the CPU fallback [src/ggml-backend-reg.cpp:120-173]().

Sources: [CMakeLists.txt:151-190](), [src/ggml-backend-reg.cpp:29-91](), [src/ggml-backend-reg.cpp:120-173]()

---

## Backend Types and Device Enumeration

GGML classifies backend devices into categories reflecting their architectural characteristics [src/ggml-backend-meta.cpp:111-115]().

| Device Type | Enum Symbol | Memory Model | Typical Hardware |
|------------|-------------|--------------|------------------|
| CPU | `GGML_BACKEND_DEVICE_TYPE_CPU` | System RAM | x86, ARM, RISC-V, PowerPC |
| GPU | `GGML_BACKEND_DEVICE_TYPE_GPU` | Dedicated VRAM | NVIDIA, AMD Discrete GPUs |
| Integrated GPU | `GGML_BACKEND_DEVICE_TYPE_IGPU` | Unified System Memory | Apple Silicon, Intel iGPUs |
| Accelerator | `GGML_BACKEND_DEVICE_TYPE_ACCEL` | Specialized / Host | Hexagon DSP, Ascend NPU, BLAS |

Sources: [src/ggml-backend-meta.cpp:111-115](), [src/ggml-backend-reg.cpp:195-218]()

---

## Buffer Type System

Backend buffer types (`ggml_backend_buffer_type_t`) encapsulate memory allocation rules, alignment constraints, and device association [src/ggml-backend-impl.h:17-39](). Tensors can be allocated linearly using functions like `ggml_backend_buft_alloc_buffer` [src/ggml-backend.cpp:39-46]() or via graph allocators (`ggml_gallocr`) [src/ggml-alloc.c:61-92]().

Sources: [src/ggml-backend-impl.h:17-39](), [src/ggml-backend.cpp:39-46](), [src/ggml-alloc.c:61-92]()

---

## Dynamic Backend Loading

When `GGML_BACKEND_DL` is enabled, backends are built as separate shared libraries [CMakeLists.txt:86-87](). The registry validates dynamic libraries by calling `ggml_backend_score()` before initializing them, ensuring that incompatible or unsupported hardware backends are safely ignored [src/ggml-backend-reg.cpp:229-236]().

Sources: [CMakeLists.txt:86-87](), [src/ggml-backend-reg.cpp:213-255]()

---

## Hardware Backend Ecosystem Overview

For detailed documentation on each specific hardware backend, refer to the child pages:

- **[CPU Backend](#3.1)**: Multi-threading, NUMA support, SIMD instruction sets (AVX, AVX512, ARM NEON, SVE, SME), KleidiAI, AMX, and tiled kernels.
- **[CUDA Backend](#3.2)**: NVIDIA device management, memory pools, quantized matrix multiplication (`MMQ`), and FlashAttention implementations (`MMW`, `WMMA`, `TILE`, `VEC`) [src/ggml-cuda/CMakeLists.txt:21-140]().
- **[Vulkan Backend](#3.3)**: Shader compilation pipeline, cooperative matrices, multi-GPU operations, and comprehensive GLSL shader library.
- **[Metal Backend](#3.4)**: Apple Silicon unified memory optimizations, pipeline caching, operation fusion, and multi-threaded command encoding.
- **[SYCL Backend](#3.5)**: Intel OneAPI device management, DNNL integration, and split buffers for multi-GPU execution.
- **[OpenCL Backend](#3.6)**: Adreno GPU optimizations, profiling, and specialized GEMV/GEMM kernels for quantized formats.
- **[CANN Backend](#3.7)**: Huawei Ascend NPU integration, ACLNN operations, NZ format conversion, and ACL Graph Mode.
- **[Hexagon / HTP Backend](#3.8)**: Qualcomm FastRPC session orchestration and DSP-side HTP runtime with HVX/HMX kernels.
- **[Additional Backends](#3.9)**: WebGPU (Dawn/WASM), OpenVINO, RPC distributed execution, VirtGPU, ExecuTorch, zDNN, ZenDNN, and BLAS [src/ggml-backend-reg.cpp:65-91]().

Sources: [src/ggml-backend-reg.cpp:29-91](), [src/ggml-cuda/CMakeLists.txt:21-140](), [CMakeLists.txt:151-190]()

---

# Page: CPU Backend

# CPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/ggml-config.cmake.in](cmake/ggml-config.cmake.in)
- [include/ggml-cpu.h](include/ggml-cpu.h)
- [src/ggml-cpu/CMakeLists.txt](src/ggml-cpu/CMakeLists.txt)
- [src/ggml-cpu/amx/amx.cpp](src/ggml-cpu/amx/amx.cpp)
- [src/ggml-cpu/amx/mmq.cpp](src/ggml-cpu/amx/mmq.cpp)
- [src/ggml-cpu/arch-fallback.h](src/ggml-cpu/arch-fallback.h)
- [src/ggml-cpu/arch/arm/cpu-feats.cpp](src/ggml-cpu/arch/arm/cpu-feats.cpp)
- [src/ggml-cpu/arch/arm/quants.c](src/ggml-cpu/arch/arm/quants.c)
- [src/ggml-cpu/arch/arm/repack.cpp](src/ggml-cpu/arch/arm/repack.cpp)
- [src/ggml-cpu/arch/loongarch/quants.c](src/ggml-cpu/arch/loongarch/quants.c)
- [src/ggml-cpu/arch/powerpc/quants.c](src/ggml-cpu/arch/powerpc/quants.c)
- [src/ggml-cpu/arch/riscv/quants.c](src/ggml-cpu/arch/riscv/quants.c)
- [src/ggml-cpu/arch/riscv/repack.cpp](src/ggml-cpu/arch/riscv/repack.cpp)
- [src/ggml-cpu/arch/s390/quants.c](src/ggml-cpu/arch/s390/quants.c)
- [src/ggml-cpu/arch/s390/repack.cpp](src/ggml-cpu/arch/s390/repack.cpp)
- [src/ggml-cpu/arch/wasm/quants.c](src/ggml-cpu/arch/wasm/quants.c)
- [src/ggml-cpu/arch/x86/quants.c](src/ggml-cpu/arch/x86/quants.c)
- [src/ggml-cpu/arch/x86/repack.cpp](src/ggml-cpu/arch/x86/repack.cpp)
- [src/ggml-cpu/cmake/FindSMTIME.cmake](src/ggml-cpu/cmake/FindSMTIME.cmake)
- [src/ggml-cpu/ggml-cpu-impl.h](src/ggml-cpu/ggml-cpu-impl.h)
- [src/ggml-cpu/ggml-cpu.cpp](src/ggml-cpu/ggml-cpu.cpp)
- [src/ggml-cpu/kleidiai/CMakeLists.txt](src/ggml-cpu/kleidiai/CMakeLists.txt)
- [src/ggml-cpu/kleidiai/kernels.cpp](src/ggml-cpu/kleidiai/kernels.cpp)
- [src/ggml-cpu/kleidiai/kernels.h](src/ggml-cpu/kleidiai/kernels.h)
- [src/ggml-cpu/kleidiai/kleidiai.cpp](src/ggml-cpu/kleidiai/kleidiai.cpp)
- [src/ggml-cpu/llamafile/sgemm.cpp](src/ggml-cpu/llamafile/sgemm.cpp)
- [src/ggml-cpu/llamafile/sgemm.h](src/ggml-cpu/llamafile/sgemm.h)
- [src/ggml-cpu/quants.c](src/ggml-cpu/quants.c)
- [src/ggml-cpu/quants.h](src/ggml-cpu/quants.h)
- [src/ggml-cpu/repack.cpp](src/ggml-cpu/repack.cpp)
- [src/ggml-cpu/repack.h](src/ggml-cpu/repack.h)
- [src/ggml-cpu/simd-gemm.h](src/ggml-cpu/simd-gemm.h)
- [src/ggml-cpu/simd-mappings.h](src/ggml-cpu/simd-mappings.h)
- [src/ggml-cpu/spacemit/ime.cpp](src/ggml-cpu/spacemit/ime.cpp)
- [src/ggml-cpu/spacemit/ime.h](src/ggml-cpu/spacemit/ime.h)
- [src/ggml-cpu/spacemit/ime1_kernels.cpp](src/ggml-cpu/spacemit/ime1_kernels.cpp)
- [src/ggml-cpu/spacemit/ime2_kernels.cpp](src/ggml-cpu/spacemit/ime2_kernels.cpp)
- [src/ggml-cpu/spacemit/ime_env.cpp](src/ggml-cpu/spacemit/ime_env.cpp)
- [src/ggml-cpu/spacemit/ime_env.h](src/ggml-cpu/spacemit/ime_env.h)
- [src/ggml-cpu/spacemit/ime_kernels.h](src/ggml-cpu/spacemit/ime_kernels.h)
- [src/ggml-cpu/spacemit/repack.cpp](src/ggml-cpu/spacemit/repack.cpp)
- [src/ggml-cpu/vec.cpp](src/ggml-cpu/vec.cpp)
- [src/ggml-cpu/vec.h](src/ggml-cpu/vec.h)
- [src/ggml-et/ggml-et-ops.cpp](src/ggml-et/ggml-et-ops.cpp)
- [src/ggml-et/ggml-et.cpp](src/ggml-et/ggml-et.cpp)
- [src/ggml-feats.h](src/ggml-feats.h)
- [src/ggml-vulkan/ggml-vulkan-comm.cpp](src/ggml-vulkan/ggml-vulkan-comm.cpp)

</details>



## Purpose and Scope

The CPU backend provides GGML's reference implementation for tensor operations on CPU hardware. It serves as the foundational backend supporting all major CPU architectures (x86, ARM, PowerPC, RISC-V, s390x, LoongArch, WASM) with extensive SIMD optimizations. The backend implements multi-threading, NUMA-aware memory allocation, and dynamic variant selection to optimize performance across diverse CPU configurations.

Key features include:
- **SIMD Acceleration**: Support for AVX, AVX2, AVX512, AMX (x86), NEON, SVE, SME (ARM), RVV (RISC-V), and VSX (PowerPC).
- **Multi-threading**: A custom threadpool implementation and OpenMP support for parallel graph execution.
- **NUMA Support**: Awareness of Non-Uniform Memory Access for multi-socket systems.
- **Specialized Kernels**: Integration with **KleidiAI** for ARM, **AMX** for Intel, **SpacemiT IME** for RISC-V64, and the **llamafile SGEMM** kernel for high-performance matrix multiplication.
- **Weight Repacking**: Runtime conversion of quantized weights (e.g., Q4_0 to Q4_X_X) to match hardware-specific layout requirements.

Sources: [include/ggml-cpu.h:1-107](), [src/ggml-cpu/ggml-cpu.cpp:1-40](), [src/ggml-cpu/llamafile/sgemm.cpp:33-45]()

## Architecture Overview

The CPU backend implements the `ggml_backend_i` interface, providing a unified way for the GGML graph scheduler to interact with CPU resources.

### CPU Backend System Architecture

```mermaid
graph TB
    subgraph "Backend_Interface_Space"
        BackendI["ggml_backend_i"]
        BackendCtx["ggml_backend_cpu_context"]
        DeviceI["ggml_backend_dev_t"]
    end
    
    subgraph "Computation_Entities"
        Threadpool["ggml_threadpool_t"]
        CPlan["ggml_cplan"]
        GraphCompute["ggml_graph_compute"]
        TypeTraits["ggml_type_traits_cpu"]
    end
    
    subgraph "Hardware_Optimization_Space"
        SIMD["SIMD Kernels<br/>(vec_dot, vec_mad)"]
        Llamafile["llamafile_sgemm"]
        KleidiAI["KleidiAI Kernels"]
        AMX["AMX Tile Management"]
        SpacemiT["SpacemiT IME Kernels"]
    end
    
    subgraph "Memory_and_Layout"
        NUMA["ggml_numa_nodes"]
        Repack["ggml_cpu_repack"]
        HBM["ggml_cpu_hbm"]
    end
    
    BackendI --> BackendCtx
    BackendCtx --> Threadpool
    BackendCtx --> CPlan
    CPlan --> GraphCompute
    
    GraphCompute --> TypeTraits
    TypeTraits --> SIMD
    GraphCompute --> Llamafile
    GraphCompute --> KleidiAI
    GraphCompute --> AMX
    GraphCompute --> SpacemiT
    
    BackendCtx --> NUMA
    BackendCtx --> Repack
    BackendCtx --> HBM
    
    DeviceI --> BackendI
```

Sources: [src/ggml-cpu/ggml-cpu.cpp:99-210](), [src/ggml-cpu/traits.h:1-38](), [src/ggml-cpu/ggml-cpu.cpp:42-74]()

## Backend Interface Implementation

The CPU backend follows the polymorphic backend pattern defined in `ggml-backend-impl.h`.

### Core Entities

| Code Entity | File | Role |
|:---|:---|:---|
| `ggml_backend_cpu_context` | [src/ggml-cpu/ggml-cpu.cpp:99-110]() | Holds state for a CPU backend instance, including thread count and threadpool. |
| `ggml_backend_cpu_get_extra_buffer_types` | [src/ggml-cpu/ggml-cpu.cpp:42-74]() | Returns a list of specialized buffer types (AMX, KleidiAI, SpacemiT, Repack) supported by the CPU. |
| `ggml_type_traits_cpu` | [src/ggml-cpu/traits.h:1-38]() | A registry of CPU-specific functions (e.g., `vec_dot`, `from_float`) for each `ggml_type`. |
| `ggml_backend_cpu_reg` | [src/ggml-cpu/ggml-cpu.cpp:212-230]() | The entry point for backend registration in the global registry. |

Sources: [src/ggml-cpu/ggml-cpu.cpp:42-110](), [src/ggml-cpu/traits.h:1-38](), [src/ggml-cpu/ggml-cpu.cpp:212-230]()

### Computation Flow

When `ggml_backend_graph_compute` is called on a CPU backend, it uses `ggml_graph_compute` to execute the graph. This function utilizes the `ggml_cplan` to manage workspace memory and thread distribution via the `ggml_threadpool`.

### CPU Graph Computation Sequence

```mermaid
sequenceDiagram
    participant Sched as ggml_backend_sched
    participant BE as ggml_backend_t
    participant TP as ggml_threadpool_t
    participant Graph as ggml_graph_compute
    
    Sched->>BE: ggml_backend_cpu_graph_compute(backend, cgraph)
    BE->>BE: ggml_graph_plan(cgraph, n_threads, threadpool)
    BE->>BE: Allocate/Resize work_data in ggml_backend_cpu_context
    BE->>Graph: ggml_graph_compute(cgraph, &cplan)
    loop For each Node in cgraph
        Graph->>TP: Distribute work tasks (ith, nth)
        TP->>Graph: Worker execution
        Graph->>Graph: SIMD vec_dot / sgemm / specialized kernel
    end
    BE-->>Sched: Return ggml_status
```

Sources: [src/ggml-cpu/ggml-cpu.cpp:170-191](), [src/ggml-cpu/ggml-cpu.cpp:130-151](), [src/ggml-cpu/vec.h:71-78]()

## SIMD and Hardware Variants

The CPU backend is highly optimized for different instruction sets. When `GGML_CPU_ALL_VARIANTS` is enabled in CMake, GGML builds multiple shared libraries for different CPU generations to be loaded dynamically.

### Architecture Detection and Scoring
At runtime, the feature detection libraries check capabilities using `ggml_feats` and architecture-specific flags.

- **x86 Variants**: Includes `SSE42`, `AVX`, `AVX2`, `AVX512`, and `AMX` variants. [src/ggml-cpu/CMakeLists.txt:1-18]()
- **ARM Variants**: Includes `DOTPROD`, `I8MM`, `SVE`, and `SME` detection logic. [src/ggml-cpu/CMakeLists.txt:102-168]()

Sources: [src/ggml-cpu/CMakeLists.txt:1-18](), [src/ggml-cpu/CMakeLists.txt:102-168]()

### SIMD Mapping
The file `simd-mappings.h` provides a unified interface to map generic GGML operations to architecture-specific intrinsics. It defines macros like `GGML_CPU_FP16_TO_FP32` and `GGML_SIMD` which expand to SVE, NEON, F16C, or AVX instructions depending on the target.

Sources: [src/ggml-cpu/simd-mappings.h:170-200](), [src/ggml-cpu/arch-fallback.h:7-73]()

## Multi-Threading and NUMA

### Custom Threadpool
The CPU backend utilizes the `ggml_threadpool_t` infrastructure for parallel execution. Worker threads are managed via `ggml_compute_params` containing thread indices (`ith`, `nth`) to minimize synchronization overhead during graph evaluation.

- **`ggml_compute_params`**: Passed to node execution functions to assign work chunks. [src/ggml-cpu/ggml-cpu-impl.h:18-30]()
- **Thread Hints**: KleidiAI integration can use thread hints and SME capability capping to optimize kernel scheduling. [src/ggml-cpu/kleidiai/kleidiai.cpp:65-74]()

Sources: [src/ggml-cpu/ggml-cpu-impl.h:18-30](), [src/ggml-cpu/kleidiai/kleidiai.cpp:65-74]()

### NUMA Support
The CPU backend supports Non-Uniform Memory Access strategies to improve performance on multi-socket systems by ensuring memory is local to the executing cores.

- **NUMA Strategies**: Defined in `ggml-cpu.h`, including `DISTRIBUTE`, `ISOLATE`, `NUMA`, and `MIRROR`. [include/ggml-cpu.h:25-32]()

Sources: [include/ggml-cpu.h:25-32]()

## Specialized Kernels

### llamafile SGEMM
The llamafile SGEMM kernel is a high-performance C++ implementation for matrix multiplication ($C = A^T B$). It is designed to maximally exploit hardware for performance without imposing cache-filling overhead.

- **`madd`**: Template-based fused multiply-add supporting `__m256`, `__m512`, `float32x4_t`, and RISC-V vectors. [src/ggml-cpu/llamafile/sgemm.cpp:133-196]()
- **Vector Registers**: The implementation detects register counts (16 vs 32) to unroll loops optimally. [src/ggml-cpu/llamafile/sgemm.cpp:66-70]()

Sources: [src/ggml-cpu/llamafile/sgemm.cpp:33-45](), [src/ggml-cpu/llamafile/sgemm.cpp:133-196]()

### KleidiAI Integration
KleidiAI provides ARM-optimized kernels for quantized matrix multiplication, specifically targeting newer ARM features like I8MM, SVE, and SME.

- **`ggml_kleidiai_context`**: Manages detected CPU features and available kernels for Q4, Q8, and F32. [src/ggml-cpu/kleidiai/kleidiai.cpp:65-74]()
- **SME Support**: Detects Streaming Mode Compute Units (SMCUs) on Linux and Apple chips. [src/ggml-cpu/kleidiai/kleidiai.cpp:191-230]()

Sources: [src/ggml-cpu/kleidiai/kleidiai.cpp:62-94](), [src/ggml-cpu/kleidiai/kleidiai.cpp:191-230]()

### AMX (Advanced Matrix Extensions)
For Intel Sapphire Rapids and later, the CPU backend supports AMX for accelerated matrix multiplication.

- **`ggml_backend_amx_buffer_type`**: A specialized buffer type for AMX-compatible memory. [src/ggml-cpu/ggml-cpu.cpp:46-50]()
- **AMX Ops**: Implementation of AMX-specific kernels in `amx/amx.cpp` and `amx/mmq.cpp`. [src/ggml-cpu/CMakeLists.txt:40-43]()

Sources: [src/ggml-cpu/ggml-cpu.cpp:46-50](), [src/ggml-cpu/CMakeLists.txt:40-43]()

### SpacemiT IME
For RISC-V 64 architectures (such as SpacemiT X60 processors), the CPU backend integrates SpacemiT Matrix Extension (IME) support.

- **`ggml_backend_cpu_riscv64_spacemit_buffer_type`**: Specialized buffer allocation for SpacemiT IME operations. [src/ggml-cpu/ggml-cpu.cpp:52-56]()

Sources: [src/ggml-cpu/ggml-cpu.cpp:52-56](), [src/ggml-cpu/spacemit/ime.cpp:1-40]()

## Weight Repacking

The CPU backend can perform runtime weight conversion to optimize for specific SIMD kernels via `repack.cpp`.

- **`ggml_quantize_mat_q8_0_4x4_generic`**: Interleaves block data (e.g., `block_q8_0x4`) into interleaved layouts to optimize vector load/store patterns and reduce unpacking overhead. [src/ggml-cpu/repack.cpp:135-171]()
- **`blck_size_interleave`**: Controls the granularity of the interleaved data layout. [src/ggml-cpu/repack.cpp:143-143]()

Sources: [src/ggml-cpu/repack.cpp:34-48](), [src/ggml-cpu/repack.cpp:135-171]()

## Memory and Buffers

The CPU backend supports several specialized buffer types to handle hardware-specific requirements:

| Buffer Type | Implementation | Usage |
|:---|:---|:---|
| **Standard** | Host memory | Default allocation for CPU tensors. |
| **HBM** | `memkind` | High Bandwidth Memory support if `GGML_CPU_HBM` is enabled. [src/ggml-cpu/CMakeLists.txt:88-100]() |
| **AMX** | `ggml_backend_amx_buffer_type` | Memory aligned for Intel AMX tile instructions. [src/ggml-cpu/ggml-cpu.cpp:46-50]() |
| **KleidiAI** | `ggml_backend_cpu_kleidiai_buffer_type` | Memory optimized for ARM KleidiAI kernels. [src/ggml-cpu/ggml-cpu.cpp:58-62]() |
| **SpacemiT** | `ggml_backend_cpu_riscv64_spacemit_buffer_type` | Buffers optimized for RISC-V SpacemiT IME. [src/ggml-cpu/ggml-cpu.cpp:52-56]() |
| **Repack** | `ggml_backend_cpu_repack_buffer_type` | Buffers for interleaved/repacked weight layouts. [src/ggml-cpu/ggml-cpu.cpp:64-68]() |

Sources: [src/ggml-cpu/ggml-cpu.cpp:42-74](), [src/ggml-cpu/CMakeLists.txt:88-100]()

---

# Page: CUDA Backend

# CUDA Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ggml-cuda/common.cuh](src/ggml-cuda/common.cuh)
- [src/ggml-cuda/ggml-cuda.cu](src/ggml-cuda/ggml-cuda.cu)
- [src/ggml-cuda/mma.cuh](src/ggml-cuda/mma.cuh)
- [src/ggml-cuda/mmq-config-ampere.cuh](src/ggml-cuda/mmq-config-ampere.cuh)
- [src/ggml-cuda/mmq-config-blackwell.cuh](src/ggml-cuda/mmq-config-blackwell.cuh)
- [src/ggml-cuda/mmq-config-cdna.cuh](src/ggml-cuda/mmq-config-cdna.cuh)
- [src/ggml-cuda/mmq-config-pascal-dp4a.cuh](src/ggml-cuda/mmq-config-pascal-dp4a.cuh)
- [src/ggml-cuda/mmq-config-pascal-older.cuh](src/ggml-cuda/mmq-config-pascal-older.cuh)
- [src/ggml-cuda/mmq-config-rdna2.cuh](src/ggml-cuda/mmq-config-rdna2.cuh)
- [src/ggml-cuda/mmq-config-rdna3-5.cuh](src/ggml-cuda/mmq-config-rdna3-5.cuh)
- [src/ggml-cuda/mmq-config-rdna3.cuh](src/ggml-cuda/mmq-config-rdna3.cuh)
- [src/ggml-cuda/mmq-config-rdna4.cuh](src/ggml-cuda/mmq-config-rdna4.cuh)
- [src/ggml-cuda/mmq.cu](src/ggml-cuda/mmq.cu)
- [src/ggml-cuda/mmq.cuh](src/ggml-cuda/mmq.cuh)
- [src/ggml-cuda/mmvq.cu](src/ggml-cuda/mmvq.cu)
- [src/ggml-cuda/out-prod.cu](src/ggml-cuda/out-prod.cu)
- [src/ggml-cuda/vendors/cuda.h](src/ggml-cuda/vendors/cuda.h)
- [src/ggml-cuda/vendors/hip.h](src/ggml-cuda/vendors/hip.h)
- [src/ggml-cuda/vendors/musa.h](src/ggml-cuda/vendors/musa.h)

</details>



## Purpose and Scope

The CUDA Backend provides GPU acceleration for GGML tensor operations on NVIDIA GPUs (via CUDA), AMD GPUs (via HIP/ROCm), and Moore Threads GPUs (via MUSA) [src/ggml-cuda/common.cuh:35-41](). This page documents the CUDA backend's architecture, device management, memory pools, and quantized matrix multiplication kernels. For FlashAttention implementation details, see [FlashAttention Implementation](#3.2.2). For CUDA-specific operations and kernel dispatch, see [CUDA Core Operations](#3.2.1).

The backend implements the `ggml_backend` interface to integrate with GGML's multi-backend scheduler, handling device initialization, memory allocation, tensor operations, and optimized kernels for quantized types [src/ggml-cuda/ggml-cuda.cu:1-110]().

Sources: [src/ggml-cuda/ggml-cuda.cu:1-110](), [src/ggml-cuda/common.cuh:35-41]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Backend Interface Layer"
        BackendImpl["ggml_backend_cuda"]
        BufferType["ggml_backend_cuda_buffer_type"]
        BufferCtx["ggml_backend_cuda_buffer_context"]
    end
    
    subgraph "Device Management"
        DeviceInfo["ggml_cuda_device_info"]
        DeviceInit["ggml_cuda_init()"]
        ArchDetect["Architecture Detection<br/>compute capability cc"]
    end
    
    subgraph "Memory Management"
        PoolBase["ggml_cuda_pool (abstract)"]
        PoolLeg["ggml_cuda_pool_leg<br/>MAX_BUFFERS=256"]
        PoolVMM["ggml_cuda_pool_vmm<br/>Virtual Memory"]
        MemAlloc["ggml_cuda_device_malloc()"]
    end
    
    subgraph "Context & Streams"
        CudaCtx["ggml_backend_cuda_context"]
        Streams["stream()"]
        CuBLAS["cublas_handle()"]
    end
    
    subgraph "Operation Kernels"
        MMQ["ggml_cuda_mul_mat_q (MMQ)<br/>quantized matmul"]
        MMVQ["ggml_cuda_mul_mat_vec_q (MMVQ)<br/>quantized matvec"]
        Convert["convert.cuh"]
    end
    
    BackendImpl --> CudaCtx
    BackendImpl --> BufferType
    BufferType --> BufferCtx
    BufferCtx --> MemAlloc
    
    CudaCtx --> Streams
    CudaCtx --> CuBLAS
    CudaCtx --> PoolBase
    
    PoolBase --> PoolLeg
    PoolBase --> PoolVMM
    
    DeviceInit --> DeviceInfo
    DeviceInit --> ArchDetect
    
    CudaCtx --> MMQ
    CudaCtx --> MMVQ
    CudaCtx --> Convert
    
    DeviceInfo -.configures.-> PoolBase
    ArchDetect -.selects kernels.-> MMQ
```

**Architecture Components:**
- **Backend Interface**: Implements buffer allocation and tensor execution hooks [src/ggml-cuda/ggml-cuda.cu:1-50]().
- **Device Management**: Detects GPU count, compute capability, and hardware features [src/ggml-cuda/ggml-cuda.cu:112-140]().
- **Memory Management**: Tiered legacy and VMM allocation pools (`ggml_cuda_pool_leg`, `ggml_cuda_pool_vmm`) [src/ggml-cuda/ggml-cuda.cu:321-527]().
- **Context & Streams**: Per-device streams and cuBLAS handles managed via `ggml_backend_cuda_context` [src/ggml-cuda/out-prod.cu:51-53]().
- **Operation Kernels**: Optimized kernels for quantized matrix multiplication (`MMQ`) and vector operations (`MMVQ`) [src/ggml-cuda/mmq.cu:134-165]().

Sources: [src/ggml-cuda/ggml-cuda.cu:1-110](), [src/ggml-cuda/common.cuh:46-67](), [src/ggml-cuda/out-prod.cu:51-53]()

## Device Management and Initialization

### Device Information Structure

The backend inspects physical device properties and records them in device configuration structures [src/ggml-cuda/ggml-cuda.cu:112-140](). Compute capabilities (`cc`) are mapped using constants defined in `common.cuh` for NVIDIA, AMD, and Moore Threads architectures [src/ggml-cuda/common.cuh:50-114]().

**Key Functions:**
- `ggml_cuda_set_device()`: Sets the active CUDA device with caching to avoid redundant driver calls [src/ggml-cuda/ggml-cuda.cu:121-133]().
- `ggml_cuda_get_physical_device()`: Resolves virtualized or mapped device IDs [src/ggml-cuda/ggml-cuda.cu:113-117]().

Sources: [src/ggml-cuda/ggml-cuda.cu:112-140](), [src/ggml-cuda/common.cuh:50-114]()

## Memory Management

### Memory Pool Abstraction

Memory allocation relies on the abstract base class `ggml_cuda_pool` which provides uniform `alloc()` and `free()` semantics across different allocation backends [src/ggml-cuda/ggml-cuda.cu:321-335]().

```mermaid
classDiagram
    class ggml_cuda_pool {
        <<abstract>>
        +alloc(size_t size, size_t & actual_size) void*
        +free(void * ptr, size_t size) void
    }
    
    class ggml_cuda_pool_leg {
        -int device
        -std::vector buffer_pool
        +alloc(...) void*
        +free(...) void
    }
    
    class ggml_cuda_pool_vmm {
        -int device
        -CUdeviceptr pool_addr
        -size_t pool_size
        +alloc(...) void*
        +free(...) void
    }
    
    ggml_cuda_pool <|-- ggml_cuda_pool_leg
    ggml_cuda_pool <|-- ggml_cuda_pool_vmm
```

- **Legacy Pool (`ggml_cuda_pool_leg`)**: Maintains a pool of allocated buffers using standard `cudaMalloc` with best-fit matching [src/ggml-cuda/ggml-cuda.cu:322-385]().
- **VMM Pool (`ggml_cuda_pool_vmm`)**: Utilizes CUDA Virtual Memory Management APIs (`cuMemAddressReserve`, `cuMemCreate`, `cuMemMap`) for fine-grained virtual address mapping [src/ggml-cuda/ggml-cuda.cu:419-527]().

Sources: [src/ggml-cuda/ggml-cuda.cu:321-527]()

## Quantized Matrix Multiplication (MMQ)

### Kernel Dispatch and Layouts

Matrix multiplication for quantized weights (`GGML_MUL_MAT`) is handled by the `MMQ` subsystem (`ggml_cuda_mul_mat_q`) [src/ggml-cuda/mmq.cu:134-145](). It selects precision modes via environment variables (`GGML_CUDA_MMQ_PREC`) or op parameters [src/ggml-cuda/mmq.cu:94-132]().

```mermaid
graph TD
    Entry["ggml_cuda_mul_mat_q()"] --> CheckEnv["ggml_cuda_mmq_get_prec_src1()"]
    CheckEnv --> SwitchType["ggml_cuda_mul_mat_q_switch_type()"]
    SwitchType --> CaseTypes["mul_mat_q_case<Type, Prec>()"]
    CaseTypes --> LoadTiles["ggml_cuda_mmq_load_tiles_t"]
    CaseTypes --> VecDot["ggml_cuda_mmq_vec_dot_t"]
    CaseTypes --> WriteBack["ggml_cuda_mmq_write_back_t"]
```

- `block_q8_1_mmq`: Defines the activation data layout in shared memory, padded to prevent shared memory bank conflicts [src/ggml-cuda/mmq.cuh:27-46]().
- `block_fp4_mmq`: Supports native FP4 types on Blackwell architectures [src/ggml-cuda/mmq.cuh:51-54]().

Sources: [src/ggml-cuda/mmq.cuh:27-54](), [src/ggml-cuda/mmq.cu:94-145]()

## Vendor Abstraction

The CUDA backend uses header-based vendor abstraction layers to support alternative accelerator runtimes through conditional compilation and preprocessor remapping.

| Vendor | Header File | Runtime API | BLAS Library |
|--------|-------------|-------------|--------------|
| NVIDIA | `src/ggml-cuda/vendors/cuda.h` | CUDA Runtime | cuBLAS |
| AMD | `src/ggml-cuda/vendors/hip.h` | HIP/ROCm | hipBLAS / rocBLAS |
| Moore Threads | `src/ggml-cuda/vendors/musa.h` | MUSA Runtime | muBLAS |

Sources: [src/ggml-cuda/common.cuh:35-41](), [src/ggml-cuda/vendors/hip.h:1-50](), [src/ggml-cuda/vendors/musa.h:1-35]()

---

For detailed coverage of quantization formats, MMQ/MMVQ kernels, normalization, and reduction ops, see [CUDA Core Operations](#3.2.1).
For deep-dive documentation on MMA, WMMA, TILE, and FlashAttention stream-K optimizations, see [FlashAttention Implementation](#3.2.2).

---

# Page: CUDA Core Operations

# CUDA Core Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/yolo/README.md](examples/yolo/README.md)
- [src/ggml-cpu/unary-ops.cpp](src/ggml-cpu/unary-ops.cpp)
- [src/ggml-cpu/unary-ops.h](src/ggml-cpu/unary-ops.h)
- [src/ggml-cuda/argsort.cu](src/ggml-cuda/argsort.cu)
- [src/ggml-cuda/argsort.cuh](src/ggml-cuda/argsort.cuh)
- [src/ggml-cuda/binbcast.cu](src/ggml-cuda/binbcast.cu)
- [src/ggml-cuda/binbcast.cuh](src/ggml-cuda/binbcast.cuh)
- [src/ggml-cuda/clamp.cu](src/ggml-cuda/clamp.cu)
- [src/ggml-cuda/concat.cu](src/ggml-cuda/concat.cu)
- [src/ggml-cuda/conv2d.cu](src/ggml-cuda/conv2d.cu)
- [src/ggml-cuda/conv2d.cuh](src/ggml-cuda/conv2d.cuh)
- [src/ggml-cuda/convert.cu](src/ggml-cuda/convert.cu)
- [src/ggml-cuda/convert.cuh](src/ggml-cuda/convert.cuh)
- [src/ggml-cuda/cp-async.cuh](src/ggml-cuda/cp-async.cuh)
- [src/ggml-cuda/cpy-utils.cuh](src/ggml-cuda/cpy-utils.cuh)
- [src/ggml-cuda/cpy.cu](src/ggml-cuda/cpy.cu)
- [src/ggml-cuda/cpy.cuh](src/ggml-cuda/cpy.cuh)
- [src/ggml-cuda/cross-entropy-loss.cuh](src/ggml-cuda/cross-entropy-loss.cuh)
- [src/ggml-cuda/cumsum.cu](src/ggml-cuda/cumsum.cu)
- [src/ggml-cuda/fwht.cu](src/ggml-cuda/fwht.cu)
- [src/ggml-cuda/fwht.cuh](src/ggml-cuda/fwht.cuh)
- [src/ggml-cuda/gated_delta_net.cu](src/ggml-cuda/gated_delta_net.cu)
- [src/ggml-cuda/gated_delta_net.cuh](src/ggml-cuda/gated_delta_net.cuh)
- [src/ggml-cuda/getrows.cu](src/ggml-cuda/getrows.cu)
- [src/ggml-cuda/getrows.cuh](src/ggml-cuda/getrows.cuh)
- [src/ggml-cuda/mean.cu](src/ggml-cuda/mean.cu)
- [src/ggml-cuda/mean.cuh](src/ggml-cuda/mean.cuh)
- [src/ggml-cuda/mmf.cu](src/ggml-cuda/mmf.cu)
- [src/ggml-cuda/mmf.cuh](src/ggml-cuda/mmf.cuh)
- [src/ggml-cuda/mmid.cu](src/ggml-cuda/mmid.cu)
- [src/ggml-cuda/mmid.cuh](src/ggml-cuda/mmid.cuh)
- [src/ggml-cuda/mmq-few.cu](src/ggml-cuda/mmq-few.cu)
- [src/ggml-cuda/mmq-few.cuh](src/ggml-cuda/mmq-few.cuh)
- [src/ggml-cuda/mmq-load-tiles.cuh](src/ggml-cuda/mmq-load-tiles.cuh)
- [src/ggml-cuda/mmq-vec-dot.cuh](src/ggml-cuda/mmq-vec-dot.cuh)
- [src/ggml-cuda/mmvf.cu](src/ggml-cuda/mmvf.cu)
- [src/ggml-cuda/mmvf.cuh](src/ggml-cuda/mmvf.cuh)
- [src/ggml-cuda/norm.cu](src/ggml-cuda/norm.cu)
- [src/ggml-cuda/norm.cuh](src/ggml-cuda/norm.cuh)
- [src/ggml-cuda/quantize.cu](src/ggml-cuda/quantize.cu)
- [src/ggml-cuda/quantize.cuh](src/ggml-cuda/quantize.cuh)
- [src/ggml-cuda/reduce_rows.cuh](src/ggml-cuda/reduce_rows.cuh)
- [src/ggml-cuda/rope.cu](src/ggml-cuda/rope.cu)
- [src/ggml-cuda/rope.cuh](src/ggml-cuda/rope.cuh)
- [src/ggml-cuda/set-rows.cu](src/ggml-cuda/set-rows.cu)
- [src/ggml-cuda/softmax.cu](src/ggml-cuda/softmax.cu)
- [src/ggml-cuda/ssm-conv.cu](src/ggml-cuda/ssm-conv.cu)
- [src/ggml-cuda/ssm-conv.cuh](src/ggml-cuda/ssm-conv.cuh)
- [src/ggml-cuda/ssm-scan.cu](src/ggml-cuda/ssm-scan.cu)
- [src/ggml-cuda/ssm-scan.cuh](src/ggml-cuda/ssm-scan.cuh)
- [src/ggml-cuda/sum.cu](src/ggml-cuda/sum.cu)
- [src/ggml-cuda/sumrows.cu](src/ggml-cuda/sumrows.cu)
- [src/ggml-cuda/sumrows.cuh](src/ggml-cuda/sumrows.cuh)
- [src/ggml-cuda/template-instances/mmq-instance-mxfp4.cu](src/ggml-cuda/template-instances/mmq-instance-mxfp4.cu)
- [src/ggml-cuda/template-instances/mmq-instance-nvfp4.cu](src/ggml-cuda/template-instances/mmq-instance-nvfp4.cu)
- [src/ggml-cuda/top-k.cu](src/ggml-cuda/top-k.cu)
- [src/ggml-cuda/top-k.cuh](src/ggml-cuda/top-k.cuh)
- [src/ggml-cuda/topk-moe.cu](src/ggml-cuda/topk-moe.cu)
- [src/ggml-cuda/topk-moe.cuh](src/ggml-cuda/topk-moe.cuh)
- [src/ggml-cuda/unary.cu](src/ggml-cuda/unary.cu)
- [src/ggml-cuda/unary.cuh](src/ggml-cuda/unary.cuh)
- [src/ggml-cuda/vecdotq.cuh](src/ggml-cuda/vecdotq.cuh)
- [src/ggml-metal/ggml-metal-fusion.cpp](src/ggml-metal/ggml-metal-fusion.cpp)
- [src/ggml-metal/ggml-metal-fusion.h](src/ggml-metal/ggml-metal-fusion.h)
- [src/ggml-metal/kernels/argsort.metal](src/ggml-metal/kernels/argsort.metal)
- [src/ggml-metal/kernels/norm.metal](src/ggml-metal/kernels/norm.metal)
- [src/ggml-metal/kernels/ssm.metal](src/ggml-metal/kernels/ssm.metal)
- [src/ggml-vulkan/vulkan-shaders/gated_delta_net.comp](src/ggml-vulkan/vulkan-shaders/gated_delta_net.comp)

</details>



## Purpose and Scope

This document describes the core computational operations of the CUDA backend, including quantization type support, matrix multiplication kernels for quantized data (`MMQ`/`MMVQ`), memory management primitives, tensor copy/conversion, rotary embeddings, normalization, SSM scans, argsort/top-k, reductions, convolutions, and vendor abstraction mechanisms (HIP, MUSA). For higher-level backend architecture and device initialization, see [CUDA Backend](#3.2). For FlashAttention-specific kernels, see [FlashAttention Implementation](#3.2.2).

The CUDA backend supports three vendor platforms through abstraction headers: NVIDIA CUDA, AMD ROCm/HIP, and Moore Threads MUSA. All core operations are implemented to work across these platforms with minimal code divergence.

Sources: [src/ggml-cuda/common.cuh:1-44](), [src/ggml-cuda/common.cuh:104-106]()

---

## Vendor Abstraction Layer

The vendor abstraction layer uses preprocessor macros to map a unified API to platform-specific implementations. For example, `cudaMalloc` maps to `hipMalloc` on AMD or `musaMalloc` on Moore Threads. This allows the same kernel code to compile for all target platforms.

### Vendor Selection Diagram
"Natural Language Space" to "Code Entity Space" mapping for vendor headers and macros.

```mermaid
graph TB
    subgraph "Source Code"
        CUDACode["CUDABackendCode<br/>src/ggml-cuda/*.cu"]
    end
    
    subgraph "Vendor Headers"
        CUDAHeader["vendors/cuda.h<br/>NVIDIA CUDA"]
        HIPHeader["vendors/hip.h<br/>AMD ROCm/HIP"]
        MUSAHeader["vendors/musa.h<br/>Moore Threads MUSA"]
    end
    
    subgraph "Platform APIs"
        CUDAAPI["CUDA Runtime<br/>cuda_runtime.h<br/>cublas_v2.h"]
        HIPAPI["HIP Runtime<br/>hip_runtime.h<br/>hipblas.h"]
        MUSAAPI["MUSA Runtime<br/>musa_runtime.h<br/>mublas.h"]
    end
    
    subgraph "Compile-Time Selection"
        CUDADef["GGML_USE_CUDA"]
        HIPDef["GGML_USE_HIP"]
        MUSADef["GGML_USE_MUSA"]
    end
    
    CUDACode -->|"#include vendors/cuda.h"| CUDAHeader
    CUDACode -->|"#include vendors/hip.h"| HIPHeader
    CUDACode -->|"#include vendors/musa.h"| MUSAHeader
    
    CUDADef --> CUDAHeader
    HIPDef --> HIPHeader
    MUSADef --> MUSAHeader
    
    CUDAHeader --> CUDAAPI
    HIPHeader --> HIPAPI
    MUSAHeader --> MUSAAPI
```

**Key Abstraction Mechanisms:**

| Unified Symbol | NVIDIA CUDA | AMD HIP | Moore Threads MUSA |
|----------------|-------------|---------|-------------------|
| `cudaMalloc` | `cudaMalloc` | `hipMalloc` [src/ggml-cuda/vendors/hip.h:86]() | `musaMalloc` |
| `cublasGemmEx` | `cublasGemmEx` | `hipblasGemmEx` [src/ggml-cuda/vendors/hip.h:44]() | `mublasGemmEx` |
| `cudaStream_t` | `cudaStream_t` | `hipStream_t` [src/ggml-cuda/vendors/hip.h:147]() | `musaStream_t` |
| `__shfl_sync` | `__shfl_sync` | `__shfl` [src/ggml-cuda/vendors/hip.h:36]() | `__shfl_sync` |

Sources: [src/ggml-cuda/common.cuh:12-22](), [src/ggml-cuda/vendors/hip.h:1-150]()

---

## Architecture and Compute Capability Detection

Each device's compute capability is encoded as an integer. This value determines which kernel variants and hardware features are available (e.g., `dp4a`, `MMA`, `MFMA`).

### Architecture Hierarchy
Mapping of compute capability macros to hardware families.

```mermaid
graph LR
    subgraph "Compute Capability Constants"
        NVIDIA["NVIDIA<br/>GGML_CUDA_CC_PASCAL=600<br/>GGML_CUDA_CC_VOLTA=700<br/>GGML_CUDA_CC_TURING=750<br/>GGML_CUDA_CC_BLACKWELL=1200"]
        AMD["AMD<br/>GGML_CUDA_CC_OFFSET_AMD=0x1000000<br/>GGML_CUDA_CC_CDNA1=0x1000908<br/>GGML_CUDA_CC_CDNA3=0x1000942<br/>GGML_CUDA_CC_RDNA3=0x1001100"]
        MTHREADS["Moore Threads<br/>GGML_CUDA_CC_OFFSET_MTHREADS=0x0100000<br/>GGML_CUDA_CC_QY1=0x0100210<br/>GGML_CUDA_CC_PH1=0x0100310"]
    end
    
    subgraph "Hardware Features"
        DP4A["GGML_CUDA_CC_DP4A (610)"]
        VOLTA["GGML_CUDA_CC_VOLTA (700)"]
        BW["GGML_CUDA_CC_BLACKWELL (1200)"]
    end
    
    NVIDIA --> DP4A
    NVIDIA --> VOLTA
    NVIDIA --> BW
```

The system uses `ggml_cuda_highest_compiled_arch` to determine the best available code path based on the architectures targeted during compilation. Specialized support for Blackwell includes native FP4 Tensor Core instructions [src/ggml-cuda/common.cuh:59]().

Sources: [src/ggml-cuda/common.cuh:50-109](), [src/ggml-cuda/common.cuh:135-150]()

---

## Quantized Matrix Multiplication (MMQ) and Tile Loading

### MMQ Execution Flow
Natural Language to Code Entity mapping for the MMQ pipeline.

```mermaid
graph TB
    subgraph "Entry Point"
        Start["ggml_cuda_mul_mat_q"]
    end
    
    subgraph "Data Preparation"
        Quant["quantize_mmq_q8_1_cuda"]
        Pool["ggml_cuda_pool_alloc"]
    end
    
    subgraph "Kernel Dispatch"
        Switch["ggml_cuda_mul_mat_q_switch_type"]
        Case["mul_mat_q_case"]
    end
    
    subgraph "Tile Loading Functions"
        LoadQ1["ggml_cuda_mmq_load_tiles_q1_0"]
        LoadQ2["ggml_cuda_mmq_load_tiles_q2_0"]
    end
    
    subgraph "Hardware Kernels"
        MMA["MMA Kernels (Volta+)"]
        DP4A["DP4A Kernels (Pascal)"]
        WMMA["WMMA Kernels (RDNA3)"]
    end
    
    Start --> Pool
    Start --> Quant
    Quant --> Switch
    Switch --> Case
    Case --> LoadQ1
    Case --> LoadQ2
    LoadQ1 --> MMA
    LoadQ2 --> DP4A
    Case --> WMMA
```

MMQ kernels perform matrix multiplication where the left matrix (`src0`) is quantized and the right matrix (`src1`) is converted to an internal `block_q8_1_mmq` format on-the-fly. For Blackwell, `src1` is quantized to FP4 using `quantize_mmq_nvfp4` [src/ggml-cuda/quantize.cu:128](). Tile loading helpers such as `ggml_cuda_mmq_load_tiles_q1_0` and `ggml_cuda_mmq_load_tiles_q2_0` fetch quantized blocks into shared memory [src/ggml-cuda/mmq-load-tiles.cuh:7-121]().

**Supported Internal Layouts:**
- `MMQ_Q8_1_DS_LAYOUT_D4`: 1 scale per 32 values [src/ggml-cuda/mmq.cuh:19]().
- `MMQ_Q8_1_DS_LAYOUT_DS4`: 1 scale + 1 partial sum per 32 values [src/ggml-cuda/mmq.cuh:20]().
- `MMQ_Q8_1_DS_LAYOUT_D2S6`: 1 scale per 64 values + 1 partial sum per 16 values [src/ggml-cuda/mmq.cuh:21]().

Sources: [src/ggml-cuda/mmq.cu:79-164](), [src/ggml-cuda/mmq.cuh:18-100](), [src/ggml-cuda/mmq-load-tiles.cuh:1-140]()

### MMQ Tile Organization
MMQ uses shared memory tiles to optimize data access. Tiles are padded to avoid bank conflicts [src/ggml-cuda/mmq.cuh:114]().

| Parameter | Definition | Value |
|-----------|------------|-------|
| `MMQ_TILE_NE_K` | K dimension tile base size | 32 [src/ggml-cuda/mmq.cuh:115]() |
| `MMQ_ITER_K` | K iteration size (standard) | 256 [src/ggml-cuda/mmq.cuh:9]() |
| `MMQ_ITER_K_FP4` | K iteration size (FP4) | 512 [src/ggml-cuda/mmq.cuh:10]() |
| `MMQ_NWARPS` | Warps per block | 8 [src/ggml-cuda/mmq.cuh:11]() |

Sources: [src/ggml-cuda/mmq.cuh:9-11](), [src/ggml-cuda/mmq.cuh:115-150]()

---

## Matrix-Vector Multiplication (MMVQ)

MMVQ kernels are specialized for small batch sizes. They use a different parallelization strategy, assigning multiple warps to reduce partial products for a single row.

**Key MMVQ Logic:**
- `get_vec_dot_q_cuda(type)`: Selects the appropriate dot product implementation for the quantization type [src/ggml-cuda/mmvq.cu:10-36]().
- `get_device_table_id(cc)`: Maps compute capability to architecture-tuned parameter tables [src/ggml-cuda/mmvq.cu:89-106]().
- `get_mmvq_mmid_max_batch_pascal_older`: Thresholds for using MMVQ on older hardware [src/ggml-cuda/mmvq.cu:112-137]().

Sources: [src/ggml-cuda/mmvq.cu:1-150]()

---

## Dequantization and Copy Operations

The CUDA backend provides support for converting between formats and copying tensors across memory spaces.

### Copy Kernel Selection
The copy system dispatches to specialized kernels:
- `cpy_scalar`: General purpose copy for flattened tensors [src/ggml-cuda/cpy.cu:15-42]().
- `cpy_scalar_transpose`: Optimized transpose copy using shared memory tiles and double buffering [src/ggml-cuda/cpy.cu:45-98]().
- `cpy_blck_q8_0_f32`: Specific block dequantization during copy [src/ggml-cuda/cpy.cu:100-110]().

### Specialized Dequantization & Conversion
- `dequantize_block`: Generic block dequantizer handling various Q and IQ formats [src/ggml-cuda/convert.cu:9-41]().
- `dequantize_block_q8_0_f16`: Uses shared memory to coalesce loads for Q8_0 to FP16 conversion on Pascal+ [src/ggml-cuda/convert.cu:44-82]().
- `dequantize_block_q4_0` / `dequantize_block_q4_1`: 4-bit dequantization routines [src/ggml-cuda/convert.cu:85-137]().
- `dequantize_block_q2_K` through `dequantize_block_q6_K`: K-quant dequantization pipelines [src/ggml-cuda/convert.cu:142-174]().

Sources: [src/ggml-cuda/cpy.cu:1-165](), [src/ggml-cuda/convert.cu:1-206]()

---

## Unary, Binary Broadcast, and Get Rows Operations

- **Unary Ops**: Standard operations like `op_silu`, `op_gelu`, `op_abs`, and `op_neg` are invoked via `unary_op_kernel` or `unary_op_kernel_strided` managed by `ggml_cuda_op_unary` [src/ggml-cuda/unary.cu:4-199]().
- **Binary Broadcast Operations**: `k_bin_bcast` and `k_bin_bcast_unravel` handle broadcasting arithmetic (`op_add`, `op_mul`, `op_div`, etc.) across differently-shaped tensors [src/ggml-cuda/binbcast.cu:9-156]().
- **Get Rows**: `k_get_rows`, `k_get_rows_kq`, and `k_get_rows_float` extract rows based on index tensors for embedding layers [src/ggml-cuda/getrows.cu:5-130]().

Sources: [src/ggml-cuda/unary.cu:4-199](), [src/ggml-cuda/binbcast.cu:1-156](), [src/ggml-cuda/getrows.cu:1-150]()

---

## RoPE, Normalization, and Softmax

### RoPE (Rotary Positional Embedding)
The `rope.cu` module implements Rotary Positional Embedding, including the YaRN (Yet another RoPE Next) scaling algorithm.
- `rope_yarn_ramp`: Calculates the ramp function for YaRN [src/ggml-cuda/rope.cu:15-18]().
- `rope_yarn`: Applies frequency scaling and extrapolation factors to compute `cos_theta` and `sin_theta` [src/ggml-cuda/rope.cu:22-41]().
- `rope_norm` and `rope_neox`: Templated kernels supporting standard and Neox layout variations, along with fusion optimizations like `VIEW` and `SET_ROWS` [src/ggml-cuda/rope.cu:44-164]().

### Normalization and Softmax
- Normalization operations (`norm.cu`) and Softmax (`softmax.cu`) perform row-wise statistics and exponential reductions using warp-level primitives.

Sources: [src/ggml-cuda/rope.cu:1-164](), [src/ggml-cuda/norm.cu](), [src/ggml-cuda/softmax.cu]()

---

## State Space Models (SSM) and Gated Delta Net

The `ssm-scan.cu` module provides kernels for State Space Models (e.g., Mamba).
- `SSM_SSD_MIN_TOKENS`: Threshold (128 tokens) determining whether to use the SSD (State Space Duality) matmul path or the recurrent scan path [src/ggml-cuda/ssm-scan.cu:13]().
- `ssm_scan_f32`: Templated kernel processing sequence items using `cub::BlockLoad` and `cub::BlockStore` when `USE_CUB` is defined [src/ggml-cuda/ssm-scan.cu:33-137]().
- `ssm_scan_f32_group`: Grouped SSM scan variant [src/ggml-cuda/ssm-scan.cu:144-161]().
- `gated_delta_net_cuda`: Implements Gated Delta Net recurrence updates [src/ggml-cuda/gated_delta_net.cu:11-158]().

Sources: [src/ggml-cuda/ssm-scan.cu:1-161](), [src/ggml-cuda/gated_delta_net.cu:1-158]()

---

## Argsort, Top-K, and Mixture-of-Experts (MoE)

- **Argsort**: `argsort_f32_i32_cuda_cub` uses NVIDIA CUB (`DeviceRadixSort`, `DeviceSegmentedRadixSort`) to sort rows concurrently, supporting stream capture for CUDA Graphs [src/ggml-cuda/argsort.cu:3-135]().
- **Mixture-of-Experts (MoE) Top-K**: `topk_moe_cuda` fuses pre-softmax/sigmoid calculations, top-k argmax reductions, and expert index writes [src/ggml-cuda/topk-moe.cu:139-186](). It relies on warp-local helpers like `softmax_warp_inplace`, `sigmoid_warp_inplace`, and `sqrt_softplus_warp_inplace` [src/ggml-cuda/topk-moe.cu:18-81]().

Sources: [src/ggml-cuda/argsort.cu:3-135](), [src/ggml-cuda/topk-moe.cu:1-186]()

---

## Reductions and Conv2D

- **Reductions**: `sum.cu`, `mean.cu`, and `sumrows.cu` provide parallel reduction across tensor dimensions using shared memory and warp intrinsics, supported by `reduce_rows.cuh` [src/ggml-cuda/sum.cu](), [src/ggml-cuda/mean.cu](), [src/ggml-cuda/sumrows.cu](), [src/ggml-cuda/reduce_rows.cuh]().
- **Conv2D**: Convolutional forward and backward passes are handled in `conv2d.cu` and `ssm-conv.cu`.

Sources: [src/ggml-cuda/conv2d.cu](), [src/ggml-cuda/ssm-conv.cu]()

---

## Quantization and Conversion Pipelines

The `quantize.cu` module contains kernels for packing float data into quantized GGML formats.
- `quantize_q8_1`: Quantizes float vectors into `block_q8_1` with warp-level reductions for scale factors [src/ggml-cuda/quantize.cu:54-101]().
- `compute_e8m0_scale`: Computes E8M0 scale factors for FP4 / NVFP4 formats [src/ggml-cuda/quantize.cu:103-124]().
- `quantize_mmq_nvfp4`: Quantizes activations to NVFP4 for Blackwell Tensor Core execution paths [src/ggml-cuda/quantize.cu:128-187]().

Sources: [src/ggml-cuda/quantize.cu:1-187]()

---

# Page: FlashAttention Implementation

# FlashAttention Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ggml-cuda/fattn-common.cuh](src/ggml-cuda/fattn-common.cuh)
- [src/ggml-cuda/fattn-mma-f16.cuh](src/ggml-cuda/fattn-mma-f16.cuh)
- [src/ggml-cuda/fattn-tile.cu](src/ggml-cuda/fattn-tile.cu)
- [src/ggml-cuda/fattn-tile.cuh](src/ggml-cuda/fattn-tile.cuh)
- [src/ggml-cuda/fattn-vec.cuh](src/ggml-cuda/fattn-vec.cuh)
- [src/ggml-cuda/fattn.cu](src/ggml-cuda/fattn.cu)
- [src/ggml-cuda/lightning-indexer.cu](src/ggml-cuda/lightning-indexer.cu)
- [src/ggml-cuda/lightning-indexer.cuh](src/ggml-cuda/lightning-indexer.cuh)
- [src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_1-ncols2_8.cu](src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_1-ncols2_8.cu)
- [src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_16-ncols2_4.cu](src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_16-ncols2_4.cu)
- [src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_4.cu](src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_4.cu)
- [src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_8.cu](src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_8.cu)
- [src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_4-ncols2_4.cu](src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_4-ncols2_4.cu)
- [src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_4-ncols2_8.cu](src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_4-ncols2_8.cu)
- [src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_8-ncols2_4.cu](src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_8-ncols2_4.cu)
- [src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_8-ncols2_8.cu](src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_8-ncols2_8.cu)
- [src/ggml-cuda/template-instances/generate_cu_files.py](src/ggml-cuda/template-instances/generate_cu_files.py)
- [src/ggml-metal/kernels/fa_aux.metal](src/ggml-metal/kernels/fa_aux.metal)

</details>



This document describes the CUDA FlashAttention implementation in GGML, which provides memory-efficient attention computation for transformer models. For the broader CUDA backend architecture, see [CUDA Backend](#3.2). For other attention-related operations, see the core operation documentation in [Tensor Operations and Computation Graphs](#2.1).

## Purpose and Scope

The FlashAttention implementation provides optimized computation of the attention mechanism $\text{softmax}(Q K^T) V$ using tiled algorithms that minimize HBM (High Bandwidth Memory) traffic. The implementation includes:

- Multiple kernel variants optimized for different GPU architectures (Volta, Turing, Ampere, Ada Lovelace, Blackwell).
- Support for various head dimensions (40, 64, 72, 80, 96, 112, 128, 192, 256, 320, 512, 576).
- Quantized K/V tensor support (Q4_0, Q4_1, Q5_0, Q5_1, Q8_0, BF16, F16, F8_E4M3).
- Grouped Query Attention (GQA) optimizations for varied query/key head ratios.
- ALiBi positional bias and logit softcapping.
- Numerical stability enhancements for softmax calculations using specific thresholds and offsets.

Sources: [src/ggml-cuda/fattn.cu:1-170](), [src/ggml-cuda/fattn-common.cuh:1-43](), [src/ggml-cuda/template-instances/generate_cu_files.py:6-12]()

## Architecture Overview

The FlashAttention implementation uses a dispatcher pattern that selects the optimal kernel variant based on GPU compute capability and input characteristics.

**FlashAttention Kernel Dispatcher Architecture**
```mermaid
graph TB
    subgraph "Entry Point"
        ENTRY["ggml_cuda_flash_attn_ext()"]
    end
    
    subgraph "Kernel Selection Logic"
        MMA_S1["ggml_cuda_flash_attn_ext_mma_f16_shall_use_sparse()"]
        TILE_DISP["ggml_cuda_flash_attn_ext_tile()"]
    end
    
    subgraph "Kernel Variants"
        MMA["MMA Kernel<br/>(Turing+ Tensor Cores)<br/>fattn-mma-f16.cuh"]
        WMMA["WMMA Kernel<br/>(Volta/HIP/MUSA)<br/>fattn-wmma-f16.cu"]
        VEC["Vector Kernel<br/>(Quantized/Small Batch)<br/>fattn-vec.cuh"]
        TILE["Tile Kernel<br/>(Fallback/Generic)<br/>fattn-tile.cuh"]
    end
    
    subgraph "Common Utilities"
        COMMON["fattn-common.cuh"]
        VDOT["vec_dot_fattn_vec_KQ_*"]
    end
    
    ENTRY --> MMA_S1
    ENTRY --> TILE_DISP
    MMA_S1 --> MMA
    TILE_DISP --> TILE
    
    MMA --> COMMON
    VEC --> VDOT
    TILE --> WMMA
```
Sources: [src/ggml-cuda/fattn.cu:117-170](), [src/ggml-cuda/fattn-tile.cu:4-59](), [src/ggml-cuda/fattn-common.cuh:21-43]()

## Kernel Selection Logic

The kernel selection process prioritizes hardware-specific optimizations while providing fallbacks for edge cases.

### Selection Criteria

The dispatcher evaluates multiple factors to choose the kernel path:

| Factor | Impact on Selection |
|--------|-------------------|
| **Compute Capability** | Determines MMA vs WMMA. Turing (75) and higher use MMA paths. [src/ggml-cuda/fattn.cu:139-169]() |
| **Head Dimension (D)** | Templates are specialized for specific sizes. `DKQ` (Query/Key) and `DV` (Value) can differ (e.g., DeepSeek 576/512, MiMo 192/128). [src/ggml-cuda/fattn-tile.cu:8-55]() |
| **Batch Size** | Very small batches trigger smaller tiled MMA kernels or vector paths. [src/ggml-cuda/fattn-vec.cuh:19-21]() |
| **GQA Ratio** | Grouped Query Attention ratio determines `ncols2` (number of columns processed in parallel). [src/ggml-cuda/fattn-vec.cuh:110-112]() |
| **Quantization** | Quantized tensors fall back to `fattn-vec` or specialized tile paths if MMA is not available. [src/ggml-cuda/fattn-vec.cuh:98-99]() |

Sources: [src/ggml-cuda/fattn.cu:117-170](), [src/ggml-cuda/fattn-common.cuh:44-53]()

## MMA Implementation Architecture

The MMA (Matrix Multiply-Accumulate) kernel is the primary implementation for modern GPUs. It uses native tensor core instructions via the `ggml_cuda_mma` namespace.

### Configuration System
MMA execution is governed by `fattn_mma_config`, which tunes parameters for specific architectures (Ampere, Turing, Volta).

| Parameter | Purpose |
|-----------|---------|
| `nthreads` | Threads per CUDA block. [src/ggml-cuda/fattn-mma-f16.cuh:11]() |
| `nbatch_fa` | KV rows per softmax rescaling iteration. [src/ggml-cuda/fattn-mma-f16.cuh:13]() |
| `nstages_target`| Pipeline stages (1 for synchronous, 2 for `cp.async` preloading). [src/ggml-cuda/fattn-mma-f16.cuh:17]() |
| `Q_in_reg` | Whether to keep Query values permanently in registers. [src/ggml-cuda/fattn-mma-f16.cuh:18]() |

The kernel uses specialized configs for head sizes up to 576, including asymmetric cases where DKQ=576 and DV=512. [src/ggml-cuda/fattn-mma-f16.cuh:92-93]()

Sources: [src/ggml-cuda/fattn-mma-f16.cuh:10-37](), [src/ggml-cuda/fattn-mma-f16.cuh:92-93]()

## WMMA and Tile Kernels

The WMMA (Warp Matrix Multiply-Accumulate) implementation supports Volta architecture and non-NVIDIA backends (HIP, MUSA).

- **WMMA**: Uses `nvcuda::wmma` or `rocwmma` fragments, handling padded dimensions to reduce shared memory bank conflicts. [src/ggml-cuda/fattn-tile.cuh:10-19]()
- **Tile Kernel**: A more generic tiled implementation (`ggml_cuda_flash_attn_ext_tile`) used as a fallback or for specific head sizes like 40, 72, or 320. [src/ggml-cuda/fattn-tile.cu:4-59]()

Sources: [src/ggml-cuda/fattn-tile.cuh:10-88](), [src/ggml-cuda/fattn-tile.cu:4-59]()

## Quantization and Vector Support

The `fattn-vec` variant (`flash_attn_ext_vec`) is optimized for small batches and quantized K/V caches.

### Vector Dot Products
Specialized dot product functions are implemented for various types:

- `vec_dot_fattn_vec_KQ_f16`: Uses `half2` accumulation. [src/ggml-cuda/fattn-common.cuh:88-116]()
- `vec_dot_fattn_vec_KQ_bf16`: Supports BFloat16 via `nv_bfloat162`. [src/ggml-cuda/fattn-common.cuh:118-147]()
- `vec_dot_fattn_vec_KQ_f8_e4m3`: FP8 E4M3 dot product implementation. [src/ggml-cuda/fattn-common.cuh:149-168]()

Sources: [src/ggml-cuda/fattn-common.cuh:88-168](), [src/ggml-cuda/fattn-vec.cuh:19-43]()

## Lightning Indexer

The Lightning Indexer (`lightning-indexer.cu`) provides accelerated sparse attention index calculation using WMMA/Tensor Core operations (`lightning_indexer_kernel_mma`) to compute scores prior to full attention routing.

**Lightning Indexer Data Flow**
```mermaid
graph TB
    subgraph "Inputs"
        Q_IN["Q Tensor (Queries)"]
        K_IN["K Tensor (Keys)"]
        W_IN["W Tensor (Weights)"]
        M_IN["M Tensor (Mask)"]
    end
    
    subgraph "Kernel Processing"
        LD_SH["lightning_indexer_kernel_mma()"]
        PH1["Phase 1: Load Weights & Q Tile to Shared Memory"]
        PH2["Phase 2: Load & Dequantize K to Shared Memory"]
        PH3["Phase 3: MMA Matrix Multiplication (Q x K^T)"]
    end
    
    subgraph "Output"
        DST["Sparse Indices / Scores Output"]
    end
    
    Q_IN --> LD_SH
    K_IN --> LD_SH
    W_IN --> LD_SH
    M_IN --> LD_SH
    
    LD_SH --> PH1
    LD_SH --> PH2
    PH1 --> PH3
    PH2 --> PH3
    PH3 --> DST
```
Sources: [src/ggml-cuda/lightning-indexer.cu:19-141]()

## Stream-K Optimization and Sparse Mask Compaction

To handle varying workload distributions across highly parallel streaming multiprocessors, GGML implements mask compaction and chunked execution strategies:

- `ggml_cuda_flash_attn_ext_compact_mask`: Compacts sparse attention masks into active indices using `flash_attn_mask_to_sparse_indices` to skip fully masked blocks. [src/ggml-cuda/fattn.cu:117-137]()
- **Stream-K Load Balancing**: Workloads are distributed dynamically across CUDA thread blocks to prevent tail effects during long-context decoding phases.

Sources: [src/ggml-cuda/fattn.cu:11-137]()

## Softmax and Numerical Stability

FlashAttention in GGML implements specific offsets and thresholds to prevent `NaN` and overflow:

- `FATTN_KQ_MAX_OFFSET`: Shifts the VKQ accumulator range up by a factor of 8 (`3.0f * 0.6931f`) to reduce numerical overflow. [src/ggml-cuda/fattn-common.cuh:19]()
- `SOFTMAX_FTZ_THRESHOLD`: Flushes softmax exponents to zero if values are smaller than `-20.0f` to avoid subnormal/NaN issues. [src/ggml-cuda/fattn-common.cuh:11]()
- `HALF_MAX_HALF`: Used to initialize KQ maximums to avoid `NaN` during subtraction. [src/ggml-cuda/fattn-common.cuh:10]()

Sources: [src/ggml-cuda/fattn-common.cuh:9-20]()

## Build Infrastructure

The kernels are heavily specialized via template metaprogramming. To manage compile times and binary size, GGML uses a generation script.

**Template Instance Generation**
```mermaid
graph LR
    GEN["generate_cu_files.py"]
    HEADS["HEAD_SIZES_KQ<br/>(40, 64, 72, 80, 96, 112, 128, 192, 256, 320, 512, 576)"]
    TYPES["TYPES_KV<br/>(F16, Q4_0, Q4_1, Q5_0, Q5_1, Q8_0, BF16, F8_E4M3)"]
    
    GEN -->|Iterates| HEADS
    GEN -->|Iterates| TYPES
    GEN --> T_TILE["fattn-tile-instance-*.cu"]
    GEN --> T_VEC["fattn-vec-instance-*.cu"]
    GEN --> T_MMA["fattn-mma-f16-instance-*.cu"]
```
The script `generate_cu_files.py` creates individual `.cu` files for each required head size and quantization type combination, allowing for parallel compilation and target-specific pruning for models like DeepSeek (576) or MiMo (192). [src/ggml-cuda/template-instances/generate_cu_files.py:1-115]()

Sources: [src/ggml-cuda/template-instances/generate_cu_files.py:1-115]()

---

# Page: Vulkan Backend

# Vulkan Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ggml-cuda/im2col.cu](src/ggml-cuda/im2col.cu)
- [src/ggml-cuda/upscale.cu](src/ggml-cuda/upscale.cu)
- [src/ggml-vulkan/CMakeLists.txt](src/ggml-vulkan/CMakeLists.txt)
- [src/ggml-vulkan/ggml-vulkan-buffers.cpp](src/ggml-vulkan/ggml-vulkan-buffers.cpp)
- [src/ggml-vulkan/ggml-vulkan-common.h](src/ggml-vulkan/ggml-vulkan-common.h)
- [src/ggml-vulkan/ggml-vulkan-debug.cpp](src/ggml-vulkan/ggml-vulkan-debug.cpp)
- [src/ggml-vulkan/ggml-vulkan-push-constants.h](src/ggml-vulkan/ggml-vulkan-push-constants.h)
- [src/ggml-vulkan/ggml-vulkan-types.h](src/ggml-vulkan/ggml-vulkan-types.h)
- [src/ggml-vulkan/ggml-vulkan.cpp](src/ggml-vulkan/ggml-vulkan.cpp)
- [src/ggml-vulkan/vulkan-shaders/CMakeLists.txt](src/ggml-vulkan/vulkan-shaders/CMakeLists.txt)
- [src/ggml-vulkan/vulkan-shaders/conv2d_mm.comp](src/ggml-vulkan/vulkan-shaders/conv2d_mm.comp)
- [src/ggml-vulkan/vulkan-shaders/conv3d_mm.comp](src/ggml-vulkan/vulkan-shaders/conv3d_mm.comp)
- [src/ggml-vulkan/vulkan-shaders/copy_from_quant.comp](src/ggml-vulkan/vulkan-shaders/copy_from_quant.comp)
- [src/ggml-vulkan/vulkan-shaders/copy_to_quant.comp](src/ggml-vulkan/vulkan-shaders/copy_to_quant.comp)
- [src/ggml-vulkan/vulkan-shaders/count_experts.comp](src/ggml-vulkan/vulkan-shaders/count_experts.comp)
- [src/ggml-vulkan/vulkan-shaders/cumsum.comp](src/ggml-vulkan/vulkan-shaders/cumsum.comp)
- [src/ggml-vulkan/vulkan-shaders/cumsum_multipass1.comp](src/ggml-vulkan/vulkan-shaders/cumsum_multipass1.comp)
- [src/ggml-vulkan/vulkan-shaders/cumsum_multipass2.comp](src/ggml-vulkan/vulkan-shaders/cumsum_multipass2.comp)
- [src/ggml-vulkan/vulkan-shaders/dequant_funcs.glsl](src/ggml-vulkan/vulkan-shaders/dequant_funcs.glsl)
- [src/ggml-vulkan/vulkan-shaders/dequant_funcs_cm2.glsl](src/ggml-vulkan/vulkan-shaders/dequant_funcs_cm2.glsl)
- [src/ggml-vulkan/vulkan-shaders/diag.comp](src/ggml-vulkan/vulkan-shaders/diag.comp)
- [src/ggml-vulkan/vulkan-shaders/fa_types.glsl](src/ggml-vulkan/vulkan-shaders/fa_types.glsl)
- [src/ggml-vulkan/vulkan-shaders/feature-tests/float_e2m1.comp](src/ggml-vulkan/vulkan-shaders/feature-tests/float_e2m1.comp)
- [src/ggml-vulkan/vulkan-shaders/feature-tests/float_e4m3.comp](src/ggml-vulkan/vulkan-shaders/feature-tests/float_e4m3.comp)
- [src/ggml-vulkan/vulkan-shaders/flash_attn.comp](src/ggml-vulkan/vulkan-shaders/flash_attn.comp)
- [src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl](src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl)
- [src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp](src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp)
- [src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp](src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp)
- [src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_1.comp](src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_1.comp)
- [src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_2.comp](src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_2.comp)
- [src/ggml-vulkan/vulkan-shaders/flash_attn_dequant.glsl](src/ggml-vulkan/vulkan-shaders/flash_attn_dequant.glsl)
- [src/ggml-vulkan/vulkan-shaders/flash_attn_mmq_funcs.glsl](src/ggml-vulkan/vulkan-shaders/flash_attn_mmq_funcs.glsl)
- [src/ggml-vulkan/vulkan-shaders/flash_attn_prefill.comp](src/ggml-vulkan/vulkan-shaders/flash_attn_prefill.comp)
- [src/ggml-vulkan/vulkan-shaders/flash_attn_sparse_compact.comp](src/ggml-vulkan/vulkan-shaders/flash_attn_sparse_compact.comp)
- [src/ggml-vulkan/vulkan-shaders/flash_attn_split_k_reduce.comp](src/ggml-vulkan/vulkan-shaders/flash_attn_split_k_reduce.comp)
- [src/ggml-vulkan/vulkan-shaders/generic_binary_head.glsl](src/ggml-vulkan/vulkan-shaders/generic_binary_head.glsl)
- [src/ggml-vulkan/vulkan-shaders/generic_unary_head.glsl](src/ggml-vulkan/vulkan-shaders/generic_unary_head.glsl)
- [src/ggml-vulkan/vulkan-shaders/get_rows_quant.comp](src/ggml-vulkan/vulkan-shaders/get_rows_quant.comp)
- [src/ggml-vulkan/vulkan-shaders/ggml_type_ids.glsl](src/ggml-vulkan/vulkan-shaders/ggml_type_ids.glsl)
- [src/ggml-vulkan/vulkan-shaders/glu_head.glsl](src/ggml-vulkan/vulkan-shaders/glu_head.glsl)
- [src/ggml-vulkan/vulkan-shaders/glu_main.glsl](src/ggml-vulkan/vulkan-shaders/glu_main.glsl)
- [src/ggml-vulkan/vulkan-shaders/im2col.comp](src/ggml-vulkan/vulkan-shaders/im2col.comp)
- [src/ggml-vulkan/vulkan-shaders/im2col_3d.comp](src/ggml-vulkan/vulkan-shaders/im2col_3d.comp)
- [src/ggml-vulkan/vulkan-shaders/iq_shmem_init.glsl](src/ggml-vulkan/vulkan-shaders/iq_shmem_init.glsl)
- [src/ggml-vulkan/vulkan-shaders/l2_norm.comp](src/ggml-vulkan/vulkan-shaders/l2_norm.comp)
- [src/ggml-vulkan/vulkan-shaders/lightning_indexer.comp](src/ggml-vulkan/vulkan-shaders/lightning_indexer.comp)
- [src/ggml-vulkan/vulkan-shaders/log.comp](src/ggml-vulkan/vulkan-shaders/log.comp)
- [src/ggml-vulkan/vulkan-shaders/mul_mat_vec.comp](src/ggml-vulkan/vulkan-shaders/mul_mat_vec.comp)
- [src/ggml-vulkan/vulkan-shaders/mul_mat_vec_base.glsl](src/ggml-vulkan/vulkan-shaders/mul_mat_vec_base.glsl)
- [src/ggml-vulkan/vulkan-shaders/mul_mat_vec_iface.glsl](src/ggml-vulkan/vulkan-shaders/mul_mat_vec_iface.glsl)
- [src/ggml-vulkan/vulkan-shaders/mul_mat_vec_nc.comp](src/ggml-vulkan/vulkan-shaders/mul_mat_vec_nc.comp)
- [src/ggml-vulkan/vulkan-shaders/mul_mat_vec_p021.comp](src/ggml-vulkan/vulkan-shaders/mul_mat_vec_p021.comp)
- [src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q2_k.comp](src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q2_k.comp)
- [src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q3_k.comp](src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q3_k.comp)
- [src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q4_k.comp](src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q4_k.comp)
- [src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q5_k.comp](src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q5_k.comp)
- [src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q6_k.comp](src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q6_k.comp)
- [src/ggml-vulkan/vulkan-shaders/mul_mat_vecq.comp](src/ggml-vulkan/vulkan-shaders/mul_mat_vecq.comp)
- [src/ggml-vulkan/vulkan-shaders/mul_mat_vecq_funcs.glsl](src/ggml-vulkan/vulkan-shaders/mul_mat_vecq_funcs.glsl)
- [src/ggml-vulkan/vulkan-shaders/mul_mm.comp](src/ggml-vulkan/vulkan-shaders/mul_mm.comp)
- [src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp](src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp)
- [src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl](src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl)
- [src/ggml-vulkan/vulkan-shaders/mul_mm_id_funcs.glsl](src/ggml-vulkan/vulkan-shaders/mul_mm_id_funcs.glsl)
- [src/ggml-vulkan/vulkan-shaders/mul_mmq.comp](src/ggml-vulkan/vulkan-shaders/mul_mmq.comp)
- [src/ggml-vulkan/vulkan-shaders/mul_mmq_cm1.comp](src/ggml-vulkan/vulkan-shaders/mul_mmq_cm1.comp)
- [src/ggml-vulkan/vulkan-shaders/mul_mmq_funcs.glsl](src/ggml-vulkan/vulkan-shaders/mul_mmq_funcs.glsl)
- [src/ggml-vulkan/vulkan-shaders/mul_mmq_shmem_types.glsl](src/ggml-vulkan/vulkan-shaders/mul_mmq_shmem_types.glsl)
- [src/ggml-vulkan/vulkan-shaders/norm.comp](src/ggml-vulkan/vulkan-shaders/norm.comp)
- [src/ggml-vulkan/vulkan-shaders/rms_norm.comp](src/ggml-vulkan/vulkan-shaders/rms_norm.comp)
- [src/ggml-vulkan/vulkan-shaders/rms_norm_back.comp](src/ggml-vulkan/vulkan-shaders/rms_norm_back.comp)
- [src/ggml-vulkan/vulkan-shaders/rope_funcs.glsl](src/ggml-vulkan/vulkan-shaders/rope_funcs.glsl)
- [src/ggml-vulkan/vulkan-shaders/rope_head.glsl](src/ggml-vulkan/vulkan-shaders/rope_head.glsl)
- [src/ggml-vulkan/vulkan-shaders/rope_multi.comp](src/ggml-vulkan/vulkan-shaders/rope_multi.comp)
- [src/ggml-vulkan/vulkan-shaders/rope_neox.comp](src/ggml-vulkan/vulkan-shaders/rope_neox.comp)
- [src/ggml-vulkan/vulkan-shaders/rope_norm.comp](src/ggml-vulkan/vulkan-shaders/rope_norm.comp)
- [src/ggml-vulkan/vulkan-shaders/rope_params.glsl](src/ggml-vulkan/vulkan-shaders/rope_params.glsl)
- [src/ggml-vulkan/vulkan-shaders/rope_vision.comp](src/ggml-vulkan/vulkan-shaders/rope_vision.comp)
- [src/ggml-vulkan/vulkan-shaders/sum_rows.comp](src/ggml-vulkan/vulkan-shaders/sum_rows.comp)
- [src/ggml-vulkan/vulkan-shaders/sum_rows.glsl](src/ggml-vulkan/vulkan-shaders/sum_rows.glsl)
- [src/ggml-vulkan/vulkan-shaders/topk_moe.comp](src/ggml-vulkan/vulkan-shaders/topk_moe.comp)
- [src/ggml-vulkan/vulkan-shaders/tri.comp](src/ggml-vulkan/vulkan-shaders/tri.comp)
- [src/ggml-vulkan/vulkan-shaders/types.glsl](src/ggml-vulkan/vulkan-shaders/types.glsl)
- [src/ggml-vulkan/vulkan-shaders/upscale.comp](src/ggml-vulkan/vulkan-shaders/upscale.comp)
- [src/ggml-vulkan/vulkan-shaders/utils.glsl](src/ggml-vulkan/vulkan-shaders/utils.glsl)
- [src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp](src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp)
- [tests/test-backend-ops.cpp](tests/test-backend-ops.cpp)

</details>



## Purpose and Scope

The Vulkan backend provides cross-platform GPU acceleration for GGML tensor operations through the Vulkan compute API. This backend supports NVIDIA, AMD, Intel, and other GPU vendors through a unified interface, leveraging vendor-specific extensions (cooperative matrices, subgroup operations) where available for optimal performance. It includes a sophisticated shader compilation pipeline that generates hundreds of SPIR-V variants for different quantization formats and hardware architectures.

For CPU-specific optimizations, see [CPU Backend](#3.1). For CUDA-specific features, see [CUDA Backend](#3.2). For backend abstraction concepts, see [Backend Interface and Abstraction](#2.4).

**Sources:** [src/ggml-vulkan/ggml-vulkan.cpp:1-150]()

---

## Architecture Overview

The Vulkan backend implements a layered architecture centered around device management, pipeline compilation, and compute dispatch. The system dynamically selects shader variants based on tensor types and hardware capabilities.

### Component Architecture

```mermaid
graph TB
    subgraph "DeviceLayer"
        DEVICE["vk_device_struct<br/>Physical/Logical Device<br/>Properties & Capabilities"]
        COMPUTE_Q["vk_queue<br/>Compute Commands"]
        TRANSFER_Q["vk_queue<br/>Transfer Commands"]
        CMD_POOL["vk_command_pool<br/>Command Buffers<br/>Per-Context Pool"]
    end
    
    subgraph "PipelineSystem"
        PIPELINE["vk_pipeline_struct<br/>Shader Module<br/>Pipeline Layout<br/>Compiled State"]
        MATMUL_PL["vk_matmul_pipeline<br/>L/M/S Variants<br/>Aligned Variants"]
        COOPMAT["CoopMat Pipelines<br/>16x16x16 Tiles<br/>f32acc/f16acc"]
        COOPMAT2["CoopMat2 Pipelines<br/>BM x BN x BK Tiles<br/>Vulkan 1.3"]
    end
    
    subgraph "MemoryManagement"
        BUFFER["vk_buffer_struct<br/>VkBuffer<br/>VkDeviceMemory<br/>Memory Properties"]
        SUBBUFFER["vk_subbuffer<br/>Offset + Size<br/>Descriptor Info"]
    end
    
    subgraph "ShaderGeneration"
        GEN["vulkan-shaders-gen.cpp<br/>Shader Variant Generation<br/>Preprocessor Defines"]
        GLSLC["glslc<br/>GLSL -> SPIR-V<br/>Target vulkan1.2/1.3"]
        SPV["*.spv Files<br/>Compiled Shaders<br/>Embedded in Binary"]
    end
    
    DEVICE --> COMPUTE_Q
    DEVICE --> TRANSFER_Q
    COMPUTE_Q --> CMD_POOL
    TRANSFER_Q --> CMD_POOL
    
    DEVICE --> PIPELINE
    PIPELINE --> MATMUL_PL
    PIPELINE --> COOPMAT
    PIPELINE --> COOPMAT2
    
    DEVICE --> BUFFER
    BUFFER --> SUBBUFFER
    
    GEN --> GLSLC
    GLSLC --> SPV
    SPV --> EMBED
```

**Diagram: Vulkan Backend Core Architecture**

The architecture separates concerns into device management (hardware interface), pipeline system (compute kernels), memory management (buffer allocation), and shader compilation (offline code generation).

**Sources:** [src/ggml-vulkan/ggml-vulkan.cpp:138-214](), [src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:1-69]()

---

## Device Initialization and Capability Detection

The `vk_device_struct` encapsulates a physical and logical Vulkan device with associated capabilities. Device initialization queries hardware properties and enables relevant extensions like `VK_KHR_cooperative_matrix` or `VK_NV_cooperative_matrix2`.

### Device Structure

| Field | Type | Purpose |
|-------|------|---------|
| `physical_device` | `vk::PhysicalDevice` | GPU hardware handle |
| `device` | `vk::Device` | Logical device |
| `properties` | `vk::PhysicalDeviceProperties` | Device properties (vendor, name, limits) |
| `compute_queue` | `vk_queue` | Queue for compute operations |
| `transfer_queue` | `vk_queue` | Queue for memory transfers |
| `architecture` | `vk_device_architecture` | Detected GPU architecture (AMD, NVIDIA, Intel) |
| `coopmat_support` | `bool` | Cooperative matrix available |
| `coopmat2` | `bool` | CoopMat2 (Vulkan 1.3) support |

**Sources:** [src/ggml-vulkan/ggml-vulkan.cpp:517-589]()

### Architecture Detection

```mermaid
graph TB
    DETECT["get_device_architecture(const vk::PhysicalDevice& device)"]
    VENDOR_ID["props.vendorID"]
    
    AMD_PATH["enumerateDeviceExtensionProperties()"]
    AMD_RDNA3["integerDotProduct4x8BitPackedMixedSignednessAccelerated<br/>→ vk_device_architecture::AMD_RDNA3"]
    
    INTEL_PATH["minSubgroupSize check"]
    INTEL_XE2["subgroup_size_control_props.minSubgroupSize == 16<br/>→ vk_device_architecture::INTEL_XE2"]
    
    NVIDIA_PATH["Check VK_KHR_cooperative_matrix"]
    NVIDIA_PRE["No CoopMat<br/>→ vk_device_architecture::NVIDIA_PRE_TURING"]
    
    QUALCOMM_PATH["Check VK_QCOM_cooperative_matrix_conversion"]
    QUALCOMM_ADRENO["CoopMat & Conversion Supported<br/>→ vk_device_architecture::QUALCOMM_ADRENO"]

    DETECT --> VENDOR_ID
    VENDOR_ID -->|0x1002| AMD_PATH
    VENDOR_ID -->|0x8086| INTEL_PATH
    VENDOR_ID -->|0x10de| NVIDIA_PATH
    VENDOR_ID -->|0x5143| QUALCOMM_PATH
    
    AMD_PATH --> AMD_RDNA3
    INTEL_PATH --> INTEL_XE2
    NVIDIA_PATH --> NVIDIA_PRE
    QUALCOMM_PATH --> QUALCOMM_ADRENO
```

**Diagram: Device Architecture Detection Flow**

Architecture detection determines GPU-specific optimizations by invoking `get_device_architecture()` in `src/ggml-vulkan/ggml-vulkan.cpp`. For example, AMD RDNA3 uses accelerated integer dot products, while Intel Xe2 uses SIMD16 subgroups [src/ggml-vulkan/ggml-vulkan.cpp:3-144]().

**Sources:** [src/ggml-vulkan/ggml-vulkan.cpp:3-144]()

---

## Shader Compilation Pipeline

Shaders are compiled offline using `glslc` during build time. The `vulkan-shaders-gen.cpp` tool generates hundreds of shader variants for different data types, quantization formats, and hardware capabilities.

### Compilation Process

```mermaid
graph LR
    BASE["Base Shaders<br/>mul_mm.comp<br/>mul_mm_cm2.comp<br/>flash_attn.comp"] --> GEN["vulkan-shaders-gen.cpp"]
    GEN --> TYPE_NAMES["type_names vector<br/>(f32, q4_0, iq1_s...)"]
    TYPE_NAMES --> CMAKE["CMakeLists.txt<br/>test_shader_extension_support()"]
    CMAKE --> GLSLC["Vulkan_GLSLC_EXECUTABLE<br/>(--target-env=vulkan1.3)"]
    GLSLC --> SPV["Compiled SPIR-V Binaries"]
    SPV --> EMBED["ggml-vulkan-shaders.hpp"]
```

**Diagram: Shader Compilation Pipeline**

The system compiles shader variants for precision types (`f32`, `f16`, `bf16`), quantization formats (`q4_0`, `q8_0`, K-quants, IQ variants), and matrix paths (`mul_mm.comp`, `mul_mm_cm2.comp`). Extension support is verified via `test_shader_extension_support()` in `src/ggml-vulkan/CMakeLists.txt` [src/ggml-vulkan/CMakeLists.txt:38-57]().

**Sources:** [src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:45-78](), [src/ggml-vulkan/CMakeLists.txt:38-120]()

---

## Matrix Multiplication Implementation

Matrix multiplication has multiple code paths depending on data types and hardware. The system selects the optimal pipeline variant (Large, Medium, Small) and alignment (Aligned vs. Unaligned) at runtime.

### Matrix Paths

1.  **CoopMat Path (`mul_mm.comp`):** Uses `GL_KHR_cooperative_matrix` for hardware-accelerated matrix operations on NVIDIA Tensor Cores and AMD WMMA. It supports FP32 and FP16 accumulators [src/ggml-vulkan/vulkan-shaders/mul_mm.comp:20-28]().
2.  **CoopMat2 Path (`mul_mm_cm2.comp`):** Leverages `GL_NV_cooperative_matrix2` for optimized memory layouts and bounds checking via `tensorLayoutNV`. This path also includes support for `GGML_VULKAN_COOPMAT2_DECODE_VECTOR` for vectorized decoding of quantized types [src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:12-16]().
3.  **MMQ Path (`mul_mmq.comp`):** Optimized path for quantized A and quantized B (Q8_1) matrices using integer dot product extensions. This shader uses shared memory caches (`buf_a`, `buf_b`) and register caches (`cache_a`, `cache_b`) for performance.

### Matrix Tile Configuration

Pipelines use specialization constants to configure tile sizes without recompilation [src/ggml-vulkan/vulkan-shaders/mul_mm.comp:161-170]():

| Constant | ID | Purpose |
| :--- | :--- | :--- |
| `BLOCK_SIZE` | 0 | Workgroup size (e.g., 64, 256) |
| `BM` | 1 | Tile M dimension |
| `BN` | 2 | Tile N dimension |
| `BK` | 3 | Tile K dimension |
| `WM` | 4 | Warp tile M dimension |
| `WN` | 5 | Warp tile N dimension |

**Sources:** [src/ggml-vulkan/vulkan-shaders/mul_mm.comp:161-170](), [src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:38-47]()

---

## FlashAttention Implementation

The Vulkan backend provides a comprehensive FlashAttention implementation across several shader variants:

*   **`flash_attn.comp`:** Base implementation using subgroup shuffle and shared memory reductions. This shader defines constants like `HSK_per_thread`, `HSV_per_thread`, `rows_per_thread`, `cols_per_iter`, and `cols_per_thread` [src/ggml-vulkan/vulkan-shaders/flash_attn.comp:28-33]().
*   **`flash_attn_cm1.comp`:** Uses `GL_KHR_cooperative_matrix` for QK^T and PV matrix multiplications with `MatBr` and `MatBc` sizing [src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:17-27]().
*   **`flash_attn_cm2.comp`:** Advanced variant using `GL_NV_cooperative_matrix2` with support for grouped query attention (GQA), split-K reductions, and `buffer_reference` callbacks (`faDecodeK`, `faDecodeV`) [src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:39-78]().

**Key Features:**
- **ALiBi Support:** Integrated slope computation for Attention with Linear Biases via `perElemOpComputeSlope` [src/ggml-vulkan/vulkan-shaders/flash_attn.comp:171-174]().
- **Logit Softcapping:** Support for softcapping attention scores using the `LOGIT_SOFTCAP` flag.
- **Masking:** Optimized mask handling with `MASK_OPT_ALL_NEG_INF` and `MASK_OPT_ALL_ZERO` flags [src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:166-170]().

**Sources:** [src/ggml-vulkan/vulkan-shaders/flash_attn.comp:1-35](), [src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:13-32](), [src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:39-78]()

---

## Memory and Command Management

### Buffer Suballocation
The `vk_subbuffer` structure allows GGML tensors to view slices of larger `vk_buffer_struct` allocations. This reduces active `VkDeviceMemory` objects and improves allocation efficiency [src/ggml-vulkan/ggml-vulkan.cpp:848-856]().

### Command Buffers
Command buffers are managed via `vk_command_pool`. Each pool tracks a deque of `vk_command_buffer` objects, cycling through them using fences to ensure execution completion before reuse [src/ggml-vulkan/ggml-vulkan.cpp:192-214]().

**Sources:** [src/ggml-vulkan/ggml-vulkan.cpp:192-214](), [src/ggml-vulkan/ggml-vulkan.cpp:848-856]()

---

## Quantization Support

The backend supports all GGML quantization formats. Dequantization is performed inline within compute kernels using specialized functions defined in `dequant_funcs.glsl` and `dequant_funcs_cm2.glsl`.

**IQ Format Support:**
Importance Quantization (IQ) formats use lookup tables stored in shared memory. The `init_iq_shmem()` function initializes these tables from the global codebook. The `mul_mm_funcs.glsl` file implements inline dequantization for formats such as `DATA_A_IQ1_S`, `DATA_A_IQ1_M`, `DATA_A_IQ2_XXS`, and `DATA_A_IQ2_XS` [src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl:73-165]().

**Sources:** [src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:73-160](), [src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:51-114](), [src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl:73-165]()

---

# Page: Metal Backend

# Metal Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ggml-metal/CMakeLists.txt](src/ggml-metal/CMakeLists.txt)
- [src/ggml-metal/ggml-metal-common.cpp](src/ggml-metal/ggml-metal-common.cpp)
- [src/ggml-metal/ggml-metal-common.h](src/ggml-metal/ggml-metal-common.h)
- [src/ggml-metal/ggml-metal-context.m](src/ggml-metal/ggml-metal-context.m)
- [src/ggml-metal/ggml-metal-device.cpp](src/ggml-metal/ggml-metal-device.cpp)
- [src/ggml-metal/ggml-metal-device.h](src/ggml-metal/ggml-metal-device.h)
- [src/ggml-metal/ggml-metal-device.m](src/ggml-metal/ggml-metal-device.m)
- [src/ggml-metal/ggml-metal-impl.h](src/ggml-metal/ggml-metal-impl.h)
- [src/ggml-metal/ggml-metal-ops.cpp](src/ggml-metal/ggml-metal-ops.cpp)
- [src/ggml-metal/ggml-metal-ops.h](src/ggml-metal/ggml-metal-ops.h)
- [src/ggml-metal/ggml-metal-tuning.cpp](src/ggml-metal/ggml-metal-tuning.cpp)
- [src/ggml-metal/ggml-metal-tuning.h](src/ggml-metal/ggml-metal-tuning.h)
- [src/ggml-metal/ggml-metal.cpp](src/ggml-metal/ggml-metal.cpp)
- [src/ggml-metal/kernels/binbcast.metal](src/ggml-metal/kernels/binbcast.metal)
- [src/ggml-metal/kernels/common.h](src/ggml-metal/kernels/common.h)
- [src/ggml-metal/kernels/dequantize.h](src/ggml-metal/kernels/dequantize.h)
- [src/ggml-metal/kernels/misc.metal](src/ggml-metal/kernels/misc.metal)
- [src/ggml-metal/kernels/mul_mm.metal](src/ggml-metal/kernels/mul_mm.metal)
- [src/ggml-metal/kernels/mul_mv.metal](src/ggml-metal/kernels/mul_mv.metal)
- [src/ggml-metal/kernels/pool.metal](src/ggml-metal/kernels/pool.metal)
- [src/ggml-metal/kernels/unary.metal](src/ggml-metal/kernels/unary.metal)

</details>



## Purpose and Scope

The Metal Backend provides GPU acceleration for GGML tensor operations on Apple devices using the Metal API. This backend implements compute kernels in Metal Shading Language (MSL), manages device resources, and coordinates computation through command buffers and encoders. It supports all Apple Silicon (M-series) and Intel-based Mac GPUs.

For information about the backend abstraction layer that Metal plugs into, see [Backend Interface and Abstraction](2.4). For details on other hardware backends, see [Hardware Backends](3).

Sources: [src/ggml-metal/ggml-metal.cpp:1-177](), [src/ggml-metal/ggml-metal-device.m:1-40]()

---

## Architecture Overview

The Metal backend consists of several interconnected components that bridge GGML's computational graph to Metal's GPU programming model:

```mermaid
graph TB
    subgraph "Backend Interface Layer"
        BACKEND["ggml_backend_metal"]
        BUFT_SHARED["Buffer Type: Metal (Shared) <br/> src/ggml-metal/ggml-metal.cpp:31-136"]
        BUFT_PRIVATE["Buffer Type: Metal_Private <br/> src/ggml-metal/ggml-metal.cpp:140-179"]
    end
    
    subgraph "Context Management"
        CTX["ggml_metal_t <br/> src/ggml-metal/ggml-metal-context.m:27-85"]
        SYNC["Synchronization <br/> ggml_metal_synchronize"]
    end
    
    subgraph "Device Resources"
        DEVICE["ggml_metal_device_t <br/> src/ggml-metal/ggml-metal-device.cpp:22-28"]
        LIBRARY["ggml_metal_library_t <br/> src/ggml-metal/ggml-metal-device.m:163-184"]
    end
    
    subgraph "Buffer Management"
        BUFFER["ggml_metal_buffer_t <br/> src/ggml-metal/ggml-metal.cpp:32"]
    end
    
    subgraph "Execution Layer"
        CMDBUF["ggml_metal_command_buffer <br/> src/ggml-metal/ggml-metal-context.m:23-25"]
        ENCODER["ggml_metal_encoder_t <br/> src/ggml-metal/ggml-metal-device.h:73"]
        OP["ggml_metal_op <br/> src/ggml-metal/ggml-metal-ops.cpp:34-125"]
    end
    
    subgraph "Kernel Layer"
        SHADERS["kernels/*.metal <br/> src/ggml-metal/CMakeLists.txt:39-76"]
        PIPELINE["ggml_metal_pipeline_t <br/> src/ggml-metal/ggml-metal-device.m:79-81"]
    end
    
    BACKEND --> CTX
    BACKEND --> BUFT_SHARED
    BACKEND --> BUFT_PRIVATE
    
    CTX --> DEVICE
    CTX --> LIBRARY
    CTX --> CMDBUF
    
    LIBRARY --> PIPELINE
    
    BUFT_SHARED --> BUFFER
    BUFT_PRIVATE --> BUFFER
    
    BUFFER --> DEVICE
    
    CMDBUF --> ENCODER
    ENCODER --> OP
    OP --> PIPELINE
    PIPELINE --> SHADERS
    
    CTX --> SYNC
```

**Key Design Principles:**

1. **Single Global Command Queue**: All Metal backends share one `MTLCommandQueue` per device to enable discrete GPU support while maintaining unified memory semantics [src/ggml-metal/ggml-metal-context.m:106-110]().
2. **Pipeline Caching**: Compiled compute pipelines are cached in `ggml_metal_pipelines` to avoid recompilation [src/ggml-metal/ggml-metal-device.cpp:30-62]().
3. **Concurrent Encoding**: Operations can be encoded concurrently when memory dependencies allow [src/ggml-metal/ggml-metal-ops.cpp:34-125]().
4. **Buffer Type Flexibility**: Shared and private buffer types optimize for different access patterns [src/ggml-metal/ggml-metal.cpp:29-177]().

Sources: [src/ggml-metal/ggml-metal-device.cpp:30-62](), [src/ggml-metal/ggml-metal-ops.cpp:34-125](), [src/ggml-metal/ggml-metal-context.m:106-110](), [src/ggml-metal/ggml-metal.cpp:29-177]()

---

## Device Management

### Device Initialization and Properties

The `ggml_metal_device_t` struct manages the Metal device and its resources. It is typically accessed via `ggml_metal_device_get` [src/ggml-metal/ggml-metal-device.cpp:22-28]().

**Device Properties Detection:**

The backend queries the `MTLDevice` to detect hardware capabilities and set feature flags, including GPU family checks like `MTLGPUFamilyMetal3_GGML` [src/ggml-metal/ggml-metal-device.m:28-30]().

Residency sets (`GGML_METAL_HAS_RESIDENCY_SETS`) are created on macOS >= 15.0 and iOS >= 18.0 to pin memory resources in the GPU address space [src/ggml-metal/ggml-metal-device.m:19-25]().

Sources: [src/ggml-metal/ggml-metal-device.m:19-30](), [src/ggml-metal/ggml-metal-device.cpp:22-28]()

---

## Buffer Types and Memory Management

### Buffer Type Hierarchy

The Metal backend provides distinct buffer types implemented via `ggml_backend_buffer_t` interfaces [src/ggml-metal/ggml-metal.cpp:29-179]():

| Buffer Type | Storage Mode | CPU Access | GPU Access | Use Case |
|-------------|-------------|-----------|-----------|----------|
| **Shared** | `MTLResourceStorageModeShared` | Direct read/write | Coherent | Default, unified memory devices [src/ggml-metal/ggml-metal.cpp:29-103]() |
| **Private** | `MTLResourceStorageModePrivate` | Indirect via blit | Fastest | GPU-only data, discrete GPUs [src/ggml-metal/ggml-metal.cpp:105-179]() |

Sources: [src/ggml-metal/ggml-metal.cpp:29-103](), [src/ggml-metal/ggml-metal.cpp:105-179]()

---

## Shader Library and Pipeline System

### Library Loading Strategy

The Metal backend organizes shaders into per-kind source files under `src/ggml-metal/kernels/` (e.g., `mul_mv.metal`, `softmax.metal`, `norm.metal`, `fa_f16.metal`) enumerated via `GGML_METAL_LIBS` [src/ggml-metal/ggml-metal-device.m:107-148](). These are compiled either ahead-of-time or embedded into the binary via assembly (`GGML_METAL_EMBED_LIBRARY`) [src/ggml-metal/CMakeLists.txt:39-145]().

```mermaid
graph TD
    START["ggml_metal_library_init(dev)"]
    
    EMBED{"GGML_METAL_EMBED_LIBRARY <br/> defined?"}
    LOAD_EMBED["Load embedded libs per kind <br/> src/ggml-metal/CMakeLists.txt:130-135"]
    
    SOURCE{"Fallback: Load source <br/> newLibraryWithSource"}
    
    SUCCESS["Create ggml_metal_library_t <br/> src/ggml-metal/ggml-metal-device.m:163-184"]
    
    START --> EMBED
    EMBED -->|Yes| LOAD_EMBED
    EMBED -->|No| SOURCE
    
    LOAD_EMBED --> INDEX["ggml_metal_library_build_index <br/> src/ggml-metal/ggml-metal-device.m:188-198"]
    SOURCE --> INDEX
    
    INDEX --> SUCCESS
```

Sources: [src/ggml-metal/ggml-metal-device.m:107-198](), [src/ggml-metal/CMakeLists.txt:39-145]()

### Pipeline Compilation and Caching

Pipelines are compiled on-demand and cached in `ggml_metal_pipelines` (`struct ggml_metal_pipelines`) to avoid repeated pipeline state object creation overhead [src/ggml-metal/ggml-metal-device.cpp:30-62]().

Function constants (`ggml_metal_cv_t`) allow parameterizing kernels at pipeline creation time:
- `ggml_metal_cv_init` / `ggml_metal_cv_free` [src/ggml-metal/ggml-metal-device.m:50-61]()
- `ggml_metal_cv_set_int16` [src/ggml-metal/ggml-metal-device.m:63-65]()
- `ggml_metal_cv_set_int32` [src/ggml-metal/ggml-metal-device.m:67-69]()
- `ggml_metal_cv_set_bool` [src/ggml-metal/ggml-metal-device.m:71-73]()

Sources: [src/ggml-metal/ggml-metal-device.cpp:30-62](), [src/ggml-metal/ggml-metal-device.m:50-73]()

### Kernel Parameter Configuration

Tiling parameters and group sizes are defined in `ggml-metal-impl.h` [src/ggml-metal/ggml-metal-impl.h:1-127]():

```cpp
// Kernel parameters for matrix multiplication threadgroups
#define SZ_SIMDGROUP 16
#define N_MM_NK 2
#define N_MM_BLOCK_X 4
#define N_MM_BLOCK_Y 2

// Function constant offsets
#define FC_FLASH_ATTN_EXT          300
#define FC_MUL_MV                  600
#define FC_MUL_MM                  700
#define FC_ROPE                    800
```

Sources: [src/ggml-metal/ggml-metal-impl.h:1-127]()

---

## Command Encoding and Execution

### Encoder Lifecycle and Concurrency

The `ggml_metal_op` struct manages command encoding, graph node iteration, fusion detection, and dependency tracking across computational nodes [src/ggml-metal/ggml-metal-ops.cpp:34-125]().

```cpp
struct ggml_metal_op {
    ggml_metal_device_t  dev;
    ggml_metal_library_t lib;
    ggml_metal_encoder_t enc;
    ggml_mem_ranges_t    mem_ranges;
    bool use_concurrency;
    bool use_capture;
    int debug_graph;
};
```

Concurrency is governed by memory range checks (`ggml_mem_ranges_check`) to insert memory barriers only when buffer hazards occur between operations [src/ggml-metal/ggml-metal-ops.cpp:159-185]().

Sources: [src/ggml-metal/ggml-metal-ops.cpp:34-185]()

---

## Operation Implementation

### Matrix Multiplication and FlashAttention

Matrix multiplication operations dispatch specialized kernels depending on tensor shape and backend configuration. For matrix-matrix multiplication (`mul_mm`), Metal uses Metal Performance Primitives or cooperative tensor instructions defined in `src/ggml-metal/kernels/mul_mm.metal` [src/ggml-metal/kernels/mul_mm.metal:20-147]().

```mermaid
graph TD
    OP["ggml_metal_op_mul_mat <br/> src/ggml-metal/ggml-metal-ops.cpp"] --> CHECK_MM{Has Simdgroup MM <br/> & dims align?}
    CHECK_MM -->|Yes| DISPATCH_MM["kernel_mul_mm <br/> src/ggml-metal/kernels/mul_mm.metal:19"]
    CHECK_MM -->|No| CHECK_MMA{Few-row MMA supported?}
    CHECK_MMA -->|Yes| DISPATCH_MMA_SK["kernel_mul_mv_mma <br/> src/ggml-metal/kernels/mul_mv_mma.metal"]
    CHECK_MMA -->|No| DISPATCH_MV["kernel_mul_mv_<type> <br/> src/ggml-metal/kernels/mul_mv.metal"]
```

Sources: [src/ggml-metal/ggml-metal-common.cpp:35-158](), [src/ggml-metal/kernels/mul_mm.metal:20-147]()

---

## Performance Optimizations

### Operation Fusion and Kernel Tuning

1. **Operation Fusion**: Consecutive operations are checked via `can_fuse` against predefined pattern matching tables in `ggml-metal-fusion.cpp` to reduce command submission overhead [src/ggml-metal/ggml-metal-ops.cpp:84-91]().
2. **Kernel Tuning**: The tuner (`ggml-metal-tuning.cpp`) indexes hardware features and tensor shapes (such as `fa_vec_ne11_bucket`) to select optimal threadgroup block sizes and register counts for FlashAttention and quantization variants [src/ggml-metal/ggml-metal-tuning.cpp:7-69]().

Sources: [src/ggml-metal/ggml-metal-ops.cpp:84-91](), [src/ggml-metal/ggml-metal-tuning.cpp:7-69]()

---

# Page: SYCL Backend

# SYCL Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ggml-metal/kernels/quantize.h](src/ggml-metal/kernels/quantize.h)
- [src/ggml-sycl/CMakeLists.txt](src/ggml-sycl/CMakeLists.txt)
- [src/ggml-sycl/backend.hpp](src/ggml-sycl/backend.hpp)
- [src/ggml-sycl/binbcast.cpp](src/ggml-sycl/binbcast.cpp)
- [src/ggml-sycl/binbcast.hpp](src/ggml-sycl/binbcast.hpp)
- [src/ggml-sycl/common.cpp](src/ggml-sycl/common.cpp)
- [src/ggml-sycl/common.hpp](src/ggml-sycl/common.hpp)
- [src/ggml-sycl/concat.cpp](src/ggml-sycl/concat.cpp)
- [src/ggml-sycl/conv.cpp](src/ggml-sycl/conv.cpp)
- [src/ggml-sycl/convert.cpp](src/ggml-sycl/convert.cpp)
- [src/ggml-sycl/convert.hpp](src/ggml-sycl/convert.hpp)
- [src/ggml-sycl/count-equal.cpp](src/ggml-sycl/count-equal.cpp)
- [src/ggml-sycl/count-equal.hpp](src/ggml-sycl/count-equal.hpp)
- [src/ggml-sycl/cpy.cpp](src/ggml-sycl/cpy.cpp)
- [src/ggml-sycl/cpy.hpp](src/ggml-sycl/cpy.hpp)
- [src/ggml-sycl/cumsum.cpp](src/ggml-sycl/cumsum.cpp)
- [src/ggml-sycl/cumsum.hpp](src/ggml-sycl/cumsum.hpp)
- [src/ggml-sycl/dequantize.hpp](src/ggml-sycl/dequantize.hpp)
- [src/ggml-sycl/diag.cpp](src/ggml-sycl/diag.cpp)
- [src/ggml-sycl/diag.hpp](src/ggml-sycl/diag.hpp)
- [src/ggml-sycl/dmmv.cpp](src/ggml-sycl/dmmv.cpp)
- [src/ggml-sycl/dpct/helper.hpp](src/ggml-sycl/dpct/helper.hpp)
- [src/ggml-sycl/element_wise.cpp](src/ggml-sycl/element_wise.cpp)
- [src/ggml-sycl/element_wise.hpp](src/ggml-sycl/element_wise.hpp)
- [src/ggml-sycl/esimd.hpp](src/ggml-sycl/esimd.hpp)
- [src/ggml-sycl/fattn-common.hpp](src/ggml-sycl/fattn-common.hpp)
- [src/ggml-sycl/fattn-mkl.cpp](src/ggml-sycl/fattn-mkl.cpp)
- [src/ggml-sycl/fattn-onednn.cpp](src/ggml-sycl/fattn-onednn.cpp)
- [src/ggml-sycl/fattn-onednn.hpp](src/ggml-sycl/fattn-onednn.hpp)
- [src/ggml-sycl/fattn-sparse.cpp](src/ggml-sycl/fattn-sparse.cpp)
- [src/ggml-sycl/fattn-sparse.hpp](src/ggml-sycl/fattn-sparse.hpp)
- [src/ggml-sycl/fattn-tile.cpp](src/ggml-sycl/fattn-tile.cpp)
- [src/ggml-sycl/fattn-tile.hpp](src/ggml-sycl/fattn-tile.hpp)
- [src/ggml-sycl/fattn-vec.hpp](src/ggml-sycl/fattn-vec.hpp)
- [src/ggml-sycl/fattn.cpp](src/ggml-sycl/fattn.cpp)
- [src/ggml-sycl/fattn.hpp](src/ggml-sycl/fattn.hpp)
- [src/ggml-sycl/fill.cpp](src/ggml-sycl/fill.cpp)
- [src/ggml-sycl/fill.hpp](src/ggml-sycl/fill.hpp)
- [src/ggml-sycl/fused-gemm.cpp](src/ggml-sycl/fused-gemm.cpp)
- [src/ggml-sycl/fused-gemm.hpp](src/ggml-sycl/fused-gemm.hpp)
- [src/ggml-sycl/fusion.cpp](src/ggml-sycl/fusion.cpp)
- [src/ggml-sycl/fwht.cpp](src/ggml-sycl/fwht.cpp)
- [src/ggml-sycl/fwht.hpp](src/ggml-sycl/fwht.hpp)
- [src/ggml-sycl/gated_delta_net.cpp](src/ggml-sycl/gated_delta_net.cpp)
- [src/ggml-sycl/gated_delta_net.hpp](src/ggml-sycl/gated_delta_net.hpp)
- [src/ggml-sycl/gemm.hpp](src/ggml-sycl/gemm.hpp)
- [src/ggml-sycl/getrows.cpp](src/ggml-sycl/getrows.cpp)
- [src/ggml-sycl/getrows.hpp](src/ggml-sycl/getrows.hpp)
- [src/ggml-sycl/ggml-sycl.cpp](src/ggml-sycl/ggml-sycl.cpp)
- [src/ggml-sycl/gla.cpp](src/ggml-sycl/gla.cpp)
- [src/ggml-sycl/im2col.cpp](src/ggml-sycl/im2col.cpp)
- [src/ggml-sycl/im2col.hpp](src/ggml-sycl/im2col.hpp)
- [src/ggml-sycl/memtrace.cpp](src/ggml-sycl/memtrace.cpp)
- [src/ggml-sycl/memtrace.hpp](src/ggml-sycl/memtrace.hpp)
- [src/ggml-sycl/mmq.cpp](src/ggml-sycl/mmq.cpp)
- [src/ggml-sycl/mmvq.cpp](src/ggml-sycl/mmvq.cpp)
- [src/ggml-sycl/mmvq.hpp](src/ggml-sycl/mmvq.hpp)
- [src/ggml-sycl/norm.cpp](src/ggml-sycl/norm.cpp)
- [src/ggml-sycl/norm.hpp](src/ggml-sycl/norm.hpp)
- [src/ggml-sycl/outprod.cpp](src/ggml-sycl/outprod.cpp)
- [src/ggml-sycl/pad.hpp](src/ggml-sycl/pad.hpp)
- [src/ggml-sycl/presets.hpp](src/ggml-sycl/presets.hpp)
- [src/ggml-sycl/quants.hpp](src/ggml-sycl/quants.hpp)
- [src/ggml-sycl/roll.cpp](src/ggml-sycl/roll.cpp)
- [src/ggml-sycl/roll.hpp](src/ggml-sycl/roll.hpp)
- [src/ggml-sycl/rope.cpp](src/ggml-sycl/rope.cpp)
- [src/ggml-sycl/rope.hpp](src/ggml-sycl/rope.hpp)
- [src/ggml-sycl/set_rows.cpp](src/ggml-sycl/set_rows.cpp)
- [src/ggml-sycl/set_rows.hpp](src/ggml-sycl/set_rows.hpp)
- [src/ggml-sycl/softmax.cpp](src/ggml-sycl/softmax.cpp)
- [src/ggml-sycl/softmax.hpp](src/ggml-sycl/softmax.hpp)
- [src/ggml-sycl/solve_tri.cpp](src/ggml-sycl/solve_tri.cpp)
- [src/ggml-sycl/solve_tri.hpp](src/ggml-sycl/solve_tri.hpp)
- [src/ggml-sycl/ssm_conv.cpp](src/ggml-sycl/ssm_conv.cpp)
- [src/ggml-sycl/ssm_conv.hpp](src/ggml-sycl/ssm_conv.hpp)
- [src/ggml-sycl/template-instances/fattn-vec-instance-f16-f16.cpp](src/ggml-sycl/template-instances/fattn-vec-instance-f16-f16.cpp)
- [src/ggml-sycl/template-instances/fattn-vec-instance-f16-q4_0.cpp](src/ggml-sycl/template-instances/fattn-vec-instance-f16-q4_0.cpp)
- [src/ggml-sycl/template-instances/fattn-vec-instance-f16-q4_1.cpp](src/ggml-sycl/template-instances/fattn-vec-instance-f16-q4_1.cpp)
- [src/ggml-sycl/template-instances/fattn-vec-instance-f16-q5_0.cpp](src/ggml-sycl/template-instances/fattn-vec-instance-f16-q5_0.cpp)
- [src/ggml-sycl/template-instances/fattn-vec-instance-f16-q5_1.cpp](src/ggml-sycl/template-instances/fattn-vec-instance-f16-q5_1.cpp)
- [src/ggml-sycl/template-instances/fattn-vec-instance-f16-q8_0.cpp](src/ggml-sycl/template-instances/fattn-vec-instance-f16-q8_0.cpp)
- [src/ggml-sycl/tsembd.cpp](src/ggml-sycl/tsembd.cpp)
- [src/ggml-sycl/upscale.hpp](src/ggml-sycl/upscale.hpp)
- [src/ggml-sycl/vecdotq.hpp](src/ggml-sycl/vecdotq.hpp)

</details>



## Purpose and Scope

The SYCL backend implements GGML operations using SYCL queues and kernels. This page covers the implementation areas identifiable in the supplied source excerpts: device initialization, backend organization, memory-related configuration, element-wise and normalization kernels, quantized matrix-vector computation, flash-attention and oneDNN integration points, and build configuration. The available excerpts do not include the implementation bodies for device allocation, split-buffer handling, softmax, or flash-attention dispatch, so those details are limited to the declarations and integration points visible here [src/ggml-sycl/ggml-sycl.cpp:35-48](), [src/ggml-sycl/ggml-sycl.cpp:94-145](), [src/ggml-sycl/backend.hpp:16-49](), [src/ggml-sycl/CMakeLists.txt:1-33]().

The backend is organized around a main translation unit that includes operation modules, shared SYCL definitions in `common.hpp`, and kernel headers grouped through `backend.hpp`. Its implementation includes element-wise operations, normalization, quantized matrix-vector kernels, FlashAttention modules, and optional oneDNN support [src/ggml-sycl/ggml-sycl.cpp:54-89](), [src/ggml-sycl/backend.hpp:16-49](), [src/ggml-sycl/common.hpp:31-49]().

Sources: [src/ggml-sycl/ggml-sycl.cpp:35-48](), [src/ggml-sycl/ggml-sycl.cpp:54-89](), [src/ggml-sycl/ggml-sycl.cpp:94-145](), [src/ggml-sycl/backend.hpp:16-49](), [src/ggml-sycl/common.hpp:31-49](), [src/ggml-sycl/CMakeLists.txt:1-33]()

---

## SYCL Backend Architecture Overview

### System to Code Mapping

This mapping connects backend responsibilities to code entities visible in the supplied excerpts. Device discovery is performed by `ggml_sycl_init()`; kernel families are included by `backend.hpp`; the main translation unit includes those modules and owns global SYCL configuration flags [src/ggml-sycl/ggml-sycl.cpp:54-89](), [src/ggml-sycl/ggml-sycl.cpp:94-145](), [src/ggml-sycl/ggml-sycl.cpp:183-191](), [src/ggml-sycl/backend.hpp:16-49]().

**SYCL Responsibilities to Code Entities**
```mermaid
graph LR
    DeviceDiscovery["SYCL device discovery"] --> Init["ggml_sycl_init"]
    Init --> DeviceManager["dpct::dev_mgr::instance"]
    DeviceManager --> DeviceCount["device_count"]

    KernelDispatch["SYCL operation kernels"] --> Main["ggml-sycl.cpp"]
    Main --> BackendHeaders["backend.hpp"]
    BackendHeaders --> ElementWise["element_wise.hpp"]
    BackendHeaders --> Norm["norm.hpp"]
    BackendHeaders --> Softmax["softmax.hpp"]
    BackendHeaders --> MMVQ["mmvq.hpp"]
    BackendHeaders --> FlashAttention["fattn.hpp"]

    RuntimeConfig["SYCL runtime configuration"] --> Globals["g_ggml_sycl_*"]
    Globals --> DNNLFlag["g_ggml_sycl_enable_dnn"]
    Globals --> FAFlag["g_ggml_sycl_enable_flash_attention"]
    Globals --> VMMFlag["g_ggml_sycl_enable_vmm"]
```
Sources: [src/ggml-sycl/ggml-sycl.cpp:54-89](), [src/ggml-sycl/ggml-sycl.cpp:94-145](), [src/ggml-sycl/ggml-sycl.cpp:183-191](), [src/ggml-sycl/backend.hpp:16-49]()

### Kernel Data Flow

The visible kernel implementations follow a common pattern: compute indices from the SYCL work-item, read tensor values using shape and stride information, perform per-element or per-row math, then write results to the destination. For normalization, work-items first accumulate partial statistics and reduce them before writing normalized values. For quantized matrix-vector work, the kernel dequantizes packed weights and accumulates dot products against the input vector [src/ggml-sycl/element_wise.cpp:6-10](), [src/ggml-sycl/norm.cpp:5-57](), [src/ggml-sycl/dmmv.cpp:42-113]().

**Kernel Data Flow**
```mermaid
flowchart LR
    Tensor["GGML tensor inputs"] --> WorkItem["SYCL work-item indices"]
    WorkItem --> Address["Shape and stride address calculation"]
    Address --> Load["Load input values"]
    Load --> Compute["Element-wise math or reduction"]
    Compute --> Store["Write destination tensor"]

    QuantizedWeights["Quantized weights"] --> Dequantize["dequantize_kernel"]
    InputVector["Input vector"] --> DotProduct["dequantize_mul_mat_vec"]
    Dequantize --> DotProduct
    DotProduct --> Reduction["Sub-group reduction"]
    Reduction --> Output["dst row"]
```
Sources: [src/ggml-sycl/element_wise.cpp:6-10](), [src/ggml-sycl/norm.cpp:5-57](), [src/ggml-sycl/dmmv.cpp:42-113]()

---

## Device Architecture and Initialization

### Device Discovery

`ggml_sycl_init()` obtains the device count from `dpct::dev_mgr::instance().device_count()`. The visible code explicitly guards this query with exception handling so that a build containing SYCL support can still be used when no SYCL device is available [src/ggml-sycl/ggml-sycl.cpp:183-191]().

The backend imports SYCL APIs and optionally includes Level Zero headers when `GGML_SYCL_SUPPORT_LEVEL_ZERO_API` is enabled. The build configuration separately detects and links the Level Zero loader and headers when that option is requested [src/ggml-sycl/ggml-sycl.cpp:35-40](), [src/ggml-sycl/CMakeLists.txt:108-129]().

**Device Initialization: Code Path**
```mermaid
flowchart LR
    Call["ggml_sycl_init"] --> Manager["dpct::dev_mgr::instance"]
    Manager --> Count["device_count"]
    Count --> Info["ggml_sycl_device_info"]
    Manager --> Exception["sycl::exception"]
    Exception --> NoCrash["Continue without hard crash"]
```
Sources: [src/ggml-sycl/ggml-sycl.cpp:35-40](), [src/ggml-sycl/ggml-sycl.cpp:183-191](), [src/ggml-sycl/CMakeLists.txt:108-129]()

---

## Memory Management

### Memory-Related Configuration

The main translation unit declares configuration flags for asynchronous memory operations, VMM, host-pinned memory, upload staging slots, memory tracing, and device-to-device copies. It also conditionally includes oneAPI asynchronous allocation and virtual-memory headers when the relevant compiler extensions are available [src/ggml-sycl/ggml-sycl.cpp:41-48](), [src/ggml-sycl/ggml-sycl.cpp:103-145]().

`common.hpp` declares `ggml_sycl_host_malloc()` and `ggml_sycl_host_free()` [src/ggml-sycl/common.hpp:66-67]().

| Memory concern | Visible code entity | What the excerpt establishes |
|---|---|---|
| Virtual memory | `g_ggml_sycl_enable_vmm`; `GGML_SYCL_SUPPORT_VMM` | VMM support is conditionally compiled when the SYCL virtual-memory extension is available [src/ggml-sycl/ggml-sycl.cpp:45-49](), [src/ggml-sycl/ggml-sycl.cpp:111-111](). |
| Async allocation | `GGML_SYCL_GRAPH`; `SYCL_EXT_ONEAPI_ASYNC_MEMORY_ALLOC` | The async allocation header is included only when both conditions are enabled [src/ggml-sycl/ggml-sycl.cpp:42-44](). |
| Host allocation | `ggml_sycl_host_malloc()`; `ggml_sycl_host_free()` | Host allocation functions are declared in the shared header [src/ggml-sycl/common.hpp:66-67](). |
| Host-pinned memory | `g_ggml_sycl_enable_host_pinned_mem`; `g_ggml_sycl_upload_staging_slots` | These runtime configuration variables are declared in the main translation unit [src/ggml-sycl/ggml-sycl.cpp:151-153](). |
| Memory tracing | `g_ggml_sycl_memtrace`; `g_ggml_sycl_memtrace_step` | Memory-tracing controls are declared [src/ggml-sycl/ggml-sycl.cpp:109-110](). |

### Multi-GPU and Split Buffers

The visible code declares a multi-GPU mode in `common.hpp` and a device-to-device copy setting in the main translation unit; these declarations alone do not establish how split buffers are laid out or transferred [src/ggml-sycl/common.hpp:102-106](), [src/ggml-sycl/ggml-sycl.cpp:148-148]().

Sources: [src/ggml-sycl/ggml-sycl.cpp:41-48](), [src/ggml-sycl/ggml-sycl.cpp:101-105](), [src/ggml-sycl/ggml-sycl.cpp:134-145](), [src/ggml-sycl/common.hpp:66-67](), [src/ggml-sycl/common.hpp:102-106]()

---

## Operation Implementation

### Element-Wise Operations

`element_wise.cpp` defines helpers for distributing work across a one-dimensional global range and calculating local/global indices. The visible operation helpers include sign, absolute value, `expm1`, ELU, error function, GELU variants, ReLU, sigmoid, square root, trigonometric functions, hard-sigmoid, hard-swish, logarithm, softplus, negation, step, and leaky ReLU [src/ggml-sycl/element_wise.cpp:6-10](), [src/ggml-sycl/element_wise.cpp:52-202]().

Several helpers specialize behavior for `sycl::ext::oneapi::bfloat16`, using experimental oneAPI math functions or converting to `float` for functions such as `expm1` and `erf` [src/ggml-sycl/element_wise.cpp:59-92](), [src/ggml-sycl/element_wise.cpp:107-127](), [src/ggml-sycl/element_wise.cpp:131-179]().

The visible `acc_f32` implementation maps a flat output index to multidimensional coordinates, applies source strides, and conditionally adds a broadcast-compatible value from the second input [src/ggml-sycl/element_wise.cpp:12-50]().

### Normalization

`norm_f32` computes per-row mean and variance from input values, reduces partial sums, computes reciprocal standard deviation using `sycl::rsqrt`, and writes normalized values using the source and destination column strides. For workgroups larger than one subgroup, it stores subgroup partials in `s_sum`, synchronizes, and reduces those partials [src/ggml-sycl/norm.cpp:5-57]().

`group_norm_f32` computes a mean and variance over a group of elements, using subgroup reductions and shared scratch storage when the block spans multiple warps. `rms_norm_f32` is a separate templated implementation with optional fused multiply and add inputs [src/ggml-sycl/norm.cpp:60-145](), [src/ggml-sycl/norm.cpp:147-173]().

### Softmax

`backend.hpp` includes `softmax.hpp`, and the main translation unit includes the SYCL backend headers through `backend.hpp` [src/ggml-sycl/backend.hpp:25-49](), [src/ggml-sycl/ggml-sycl.cpp:59-68]().

### Quantized Matrix-Vector Operations

`dmmv.cpp` implements `dequantize_mul_mat_vec`, a templated kernel that assigns rows to work-items, loads packed quantized weights, invokes a type-specific dequantization function, multiplies the resulting values by the input vector, and reduces partial sums within the subgroup. The first visible kernel supports an optional FP16 accumulation path using `sycl::half2` [src/ggml-sycl/dmmv.cpp:42-114]().

The reordered-layout variant, `dequantize_mul_mat_vec_reorder`, uses a separate pointer for packed scale data and calls a reorder-specific dequantizer [src/ggml-sycl/dmmv.cpp:116-184]().

`mmvq.cpp` provides quantized matrix-vector code using `vec_dot_q_sycl_t`-style dot-product adapters. Its reordered path assigns rows to subgroups, accumulates block dot products, reduces within the subgroup, and writes the result from the subgroup leader [src/ggml-sycl/mmvq.cpp:9-40](), [src/ggml-sycl/mmvq.cpp:60-109]().

`vecdotq.hpp` defines the dot-product function-pointer type and format-specific packed integer helpers [src/ggml-sycl/vecdotq.hpp:21-46](), [src/ggml-sycl/vecdotq.hpp:94-112](), [src/ggml-sycl/vecdotq.hpp:151-170]().

### Dequantization and Conversion

`dequantize.hpp` defines function-pointer types for dequantization kernels and contains format-specific routines. For example, `dequantize_q4_0` extracts the low and high nibbles from packed quantized values, offsets them by 8, and scales them. `dequantize_q4_K` uses the scale/minimum metadata and packed nibble values to reconstruct two values [src/ggml-sycl/dequantize.hpp:19-22](), [src/ggml-sycl/dequantize.hpp:50-71](), [src/ggml-sycl/dequantize.hpp:150-179]().

`convert.cpp` launches SYCL `parallel_for` kernels for dequantization [src/ggml-sycl/convert.cpp:5-45](), [src/ggml-sycl/convert.cpp:47-90](), [src/ggml-sycl/convert.cpp:136-166]().

### Flash Attention and oneDNN

FlashAttention is enabled at the shared-header level by `SYCL_FLASH_ATTN`; `backend.hpp` includes `fattn.hpp`; and the main translation unit declares runtime controls for FlashAttention, oneDNN FlashAttention, and MKL FlashAttention [src/ggml-sycl/common.hpp:45-49](), [src/ggml-sycl/backend.hpp:25-36](), [src/ggml-sycl/ggml-sycl.cpp:99-103](), [src/ggml-sycl/ggml-sycl.cpp:134-145]().

When `GGML_SYCL_DNNL` is enabled, `ggml_sycl_dnnl_detect_optimized_gemm()` constructs a small FP16 oneDNN matmul primitive descriptor for the selected SYCL device [src/ggml-sycl/ggml-sycl.cpp:148-180]().

The build can link oneDNN when `GGML_SYCL_DNN` is enabled [src/ggml-sycl/CMakeLists.txt:131-156]().

Sources: [src/ggml-sycl/element_wise.cpp:6-50](), [src/ggml-sycl/element_wise.cpp:52-202](), [src/ggml-sycl/norm.cpp:5-57](), [src/ggml-sycl/norm.cpp:60-173](), [src/ggml-sycl/dmmv.cpp:42-184](), [src/ggml-sycl/mmvq.cpp:9-40](), [src/ggml-sycl/mmvq.cpp:60-109](), [src/ggml-sycl/vecdotq.hpp:21-46](), [src/ggml-sycl/vecdotq.hpp:94-112](), [src/ggml-sycl/vecdotq.hpp:151-170](), [src/ggml-sycl/dequantize.hpp:19-22](), [src/ggml-sycl/dequantize.hpp:50-71](), [src/ggml-sycl/dequantize.hpp:150-179](), [src/ggml-sycl/convert.cpp:5-45](), [src/ggml-sycl/convert.cpp:47-90](), [src/ggml-sycl/convert.cpp:136-166](), [src/ggml-sycl/backend.hpp:25-36](), [src/ggml-sycl/common.hpp:45-49](), [src/ggml-sycl/ggml-sycl.cpp:99-103](), [src/ggml-sycl/ggml-sycl.cpp:134-180](), [src/ggml-sycl/CMakeLists.txt:131-156]()

---

## Configuration and Debugging

### Runtime Configuration

The main translation unit initializes global flags for optimization, graph execution, DNN enablement, oneDNN and MKL FlashAttention, memory tracing, VMM, fusion, ESIMD, MMVQ behavior, dynamic precision, and device-to-device copies [src/ggml-sycl/ggml-sycl.cpp:94-145]().

`ggml_sycl_get_env_precision()` reads an environment variable, normalizes its value to uppercase, maps recognized strings (`F16`, `BF16`, `TF32`, `F32`) to the corresponding precision enum, and warns and returns the default for an unknown value [src/ggml-sycl/ggml-sycl.cpp:127-143]().

`common.hpp` defines dynamic-precision modes and helpers for checking whether a matrix multiplication input may be converted to FP16 [src/ggml-sycl/common.hpp:114-141]().

| Concern | Code entity | Visible role |
|---|---|---|
| Dynamic precision | `ggml_sycl_get_env_precision()` | Parses precision names and falls back to a default for unknown values [src/ggml-sycl/ggml-sycl.cpp:127-143](). |
| XMX quantized paths | `g_ggml_sycl_xmx_gather_types`; `g_ggml_sycl_xmx_gather_shapes` | Configure eligible quantized formats and matrix-shape combinations [src/ggml-sycl/common.hpp:82-110](). |
| Matrix input precision | `ggml_sycl_src1_prec()`; `ggml_sycl_src1_f16_ok()` | Reads the operation precision request and checks whether FP16 conversion is allowed [src/ggml-sycl/common.hpp:131-141](). |
| FlashAttention | `g_ggml_sycl_enable_flash_attention`; `g_ggml_sycl_fa_onednn`; `g_ggml_sycl_enable_mkl_fa` | Declare runtime controls for attention paths [src/ggml-sycl/ggml-sycl.cpp:105-108](), [src/ggml-sycl/ggml-sycl.cpp:142-147](). |
| Memory features | `g_ggml_sycl_enable_vmm`; `g_ggml_sycl_enable_host_pinned_mem`; `g_ggml_sycl_memtrace` | Declare VMM, host-pinned-memory, and memory-tracing controls [src/ggml-sycl/ggml-sycl.cpp:109-111](), [src/ggml-sycl/ggml-sycl.cpp:151-151](). |

### Build Configuration

The CMake configuration accepts `GGML_SYCL_TARGET=INTEL` and checks that the C++ compiler supports `-fsycl`. It builds the `ggml-sycl` backend library from `ggml-sycl.cpp`, adds SYCL headers and sources, and includes template-instance sources for FlashAttention tile and vector kernels [src/ggml-sycl/CMakeLists.txt:1-33]().

When `IntelSYCL` is found, CMake links `IntelSYCL::SYCL_CXX`; otherwise it adds `-fsycl` to compile and link options. Optional Level Zero support is enabled only when both the loader library and development headers are found [src/ggml-sycl/CMakeLists.txt:96-129]().

`common.hpp` conditionally includes oneDNN headers when `GGML_SYCL_DNNL` is enabled. The CMake file contains a separate oneDNN package-detection and linking section gated by `GGML_SYCL_DNN` [src/ggml-sycl/common.hpp:47-51](), [src/ggml-sycl/CMakeLists.txt:131-156]().

Sources: [src/ggml-sycl/ggml-sycl.cpp:94-145](), [src/ggml-sycl/ggml-sycl.cpp:127-143](), [src/ggml-sycl/common.hpp:82-141](), [src/ggml-sycl/CMakeLists.txt:1-33](), [src/ggml-sycl/CMakeLists.txt:96-129](), [src/ggml-sycl/CMakeLists.txt:131-156]()

---

# Page: OpenCL Backend

# OpenCL Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ggml-opencl/CMakeLists.txt](src/ggml-opencl/CMakeLists.txt)
- [src/ggml-opencl/fa_tune.h](src/ggml-opencl/fa_tune.h)
- [src/ggml-opencl/ggml-opencl.cpp](src/ggml-opencl/ggml-opencl.cpp)
- [src/ggml-opencl/kernels/add.cl](src/ggml-opencl/kernels/add.cl)
- [src/ggml-opencl/kernels/add_id.cl](src/ggml-opencl/kernels/add_id.cl)
- [src/ggml-opencl/kernels/argsort.cl](src/ggml-opencl/kernels/argsort.cl)
- [src/ggml-opencl/kernels/clamp.cl](src/ggml-opencl/kernels/clamp.cl)
- [src/ggml-opencl/kernels/concat.cl](src/ggml-opencl/kernels/concat.cl)
- [src/ggml-opencl/kernels/cpy.cl](src/ggml-opencl/kernels/cpy.cl)
- [src/ggml-opencl/kernels/cvt.cl](src/ggml-opencl/kernels/cvt.cl)
- [src/ggml-opencl/kernels/div.cl](src/ggml-opencl/kernels/div.cl)
- [src/ggml-opencl/kernels/flash_attn_f16.cl](src/ggml-opencl/kernels/flash_attn_f16.cl)
- [src/ggml-opencl/kernels/flash_attn_f32.cl](src/ggml-opencl/kernels/flash_attn_f32.cl)
- [src/ggml-opencl/kernels/flash_attn_f32_f16.cl](src/ggml-opencl/kernels/flash_attn_f32_f16.cl)
- [src/ggml-opencl/kernels/flash_attn_f32_q4_0.cl](src/ggml-opencl/kernels/flash_attn_f32_q4_0.cl)
- [src/ggml-opencl/kernels/flash_attn_f32_q8_0.cl](src/ggml-opencl/kernels/flash_attn_f32_q8_0.cl)
- [src/ggml-opencl/kernels/flash_attn_pre_f16.cl](src/ggml-opencl/kernels/flash_attn_pre_f16.cl)
- [src/ggml-opencl/kernels/flash_attn_pv_direct.cl](src/ggml-opencl/kernels/flash_attn_pv_direct.cl)
- [src/ggml-opencl/kernels/gelu.cl](src/ggml-opencl/kernels/gelu.cl)
- [src/ggml-opencl/kernels/gemm_moe_mxfp4_f32_ns.cl](src/ggml-opencl/kernels/gemm_moe_mxfp4_f32_ns.cl)
- [src/ggml-opencl/kernels/gemm_moe_q4_0_f32_ns.cl](src/ggml-opencl/kernels/gemm_moe_q4_0_f32_ns.cl)
- [src/ggml-opencl/kernels/gemm_moe_q4_1_f32_ns.cl](src/ggml-opencl/kernels/gemm_moe_q4_1_f32_ns.cl)
- [src/ggml-opencl/kernels/gemm_moe_q4_k_f32_ns.cl](src/ggml-opencl/kernels/gemm_moe_q4_k_f32_ns.cl)
- [src/ggml-opencl/kernels/gemm_moe_q5_0_f32_ns.cl](src/ggml-opencl/kernels/gemm_moe_q5_0_f32_ns.cl)
- [src/ggml-opencl/kernels/gemm_moe_q5_1_f32_ns.cl](src/ggml-opencl/kernels/gemm_moe_q5_1_f32_ns.cl)
- [src/ggml-opencl/kernels/gemm_moe_q5_k_f32_ns.cl](src/ggml-opencl/kernels/gemm_moe_q5_k_f32_ns.cl)
- [src/ggml-opencl/kernels/gemm_moe_q6_k_f32_ns.cl](src/ggml-opencl/kernels/gemm_moe_q6_k_f32_ns.cl)
- [src/ggml-opencl/kernels/gemm_noshuffle_iq4_xs_f32.cl](src/ggml-opencl/kernels/gemm_noshuffle_iq4_xs_f32.cl)
- [src/ggml-opencl/kernels/gemm_noshuffle_iq4_xs_q8_1_dp4a.cl](src/ggml-opencl/kernels/gemm_noshuffle_iq4_xs_q8_1_dp4a.cl)
- [src/ggml-opencl/kernels/gemv_moe_q4_0_f32_ns.cl](src/ggml-opencl/kernels/gemv_moe_q4_0_f32_ns.cl)
- [src/ggml-opencl/kernels/gemv_moe_q4_1_f32_ns.cl](src/ggml-opencl/kernels/gemv_moe_q4_1_f32_ns.cl)
- [src/ggml-opencl/kernels/gemv_moe_q4_k_f32_ns.cl](src/ggml-opencl/kernels/gemv_moe_q4_k_f32_ns.cl)
- [src/ggml-opencl/kernels/gemv_moe_q5_0_f32_ns.cl](src/ggml-opencl/kernels/gemv_moe_q5_0_f32_ns.cl)
- [src/ggml-opencl/kernels/gemv_moe_q5_1_f32_ns.cl](src/ggml-opencl/kernels/gemv_moe_q5_1_f32_ns.cl)
- [src/ggml-opencl/kernels/gemv_moe_q5_k_f32_ns.cl](src/ggml-opencl/kernels/gemv_moe_q5_k_f32_ns.cl)
- [src/ggml-opencl/kernels/gemv_moe_q6_k_f32_ns.cl](src/ggml-opencl/kernels/gemv_moe_q6_k_f32_ns.cl)
- [src/ggml-opencl/kernels/gemv_noshuffle_iq4_nl_f32.cl](src/ggml-opencl/kernels/gemv_noshuffle_iq4_nl_f32.cl)
- [src/ggml-opencl/kernels/gemv_noshuffle_iq4_xs_f32.cl](src/ggml-opencl/kernels/gemv_noshuffle_iq4_xs_f32.cl)
- [src/ggml-opencl/kernels/gemv_noshuffle_q1_0_f32.cl](src/ggml-opencl/kernels/gemv_noshuffle_q1_0_f32.cl)
- [src/ggml-opencl/kernels/gemv_noshuffle_q4_0_f32.cl](src/ggml-opencl/kernels/gemv_noshuffle_q4_0_f32.cl)
- [src/ggml-opencl/kernels/gemv_noshuffle_q4_0_f32_spec.cl](src/ggml-opencl/kernels/gemv_noshuffle_q4_0_f32_spec.cl)
- [src/ggml-opencl/kernels/gemv_noshuffle_q4_1_f32.cl](src/ggml-opencl/kernels/gemv_noshuffle_q4_1_f32.cl)
- [src/ggml-opencl/kernels/gemv_noshuffle_q4_k_f32.cl](src/ggml-opencl/kernels/gemv_noshuffle_q4_k_f32.cl)
- [src/ggml-opencl/kernels/gemv_noshuffle_q4_k_f32_o4.cl](src/ggml-opencl/kernels/gemv_noshuffle_q4_k_f32_o4.cl)
- [src/ggml-opencl/kernels/gemv_noshuffle_q5_0_f32.cl](src/ggml-opencl/kernels/gemv_noshuffle_q5_0_f32.cl)
- [src/ggml-opencl/kernels/gemv_noshuffle_q5_1_f32.cl](src/ggml-opencl/kernels/gemv_noshuffle_q5_1_f32.cl)
- [src/ggml-opencl/kernels/gemv_noshuffle_q5_k_f32.cl](src/ggml-opencl/kernels/gemv_noshuffle_q5_k_f32.cl)
- [src/ggml-opencl/kernels/gemv_noshuffle_q6_k_f32.cl](src/ggml-opencl/kernels/gemv_noshuffle_q6_k_f32.cl)
- [src/ggml-opencl/kernels/gemv_noshuffle_q6_k_f32_o4.cl](src/ggml-opencl/kernels/gemv_noshuffle_q6_k_f32_o4.cl)
- [src/ggml-opencl/kernels/gemv_noshuffle_q8_0_f32.cl](src/ggml-opencl/kernels/gemv_noshuffle_q8_0_f32.cl)
- [src/ggml-opencl/kernels/get_rows.cl](src/ggml-opencl/kernels/get_rows.cl)
- [src/ggml-opencl/kernels/glu.cl](src/ggml-opencl/kernels/glu.cl)
- [src/ggml-opencl/kernels/group_norm.cl](src/ggml-opencl/kernels/group_norm.cl)
- [src/ggml-opencl/kernels/iq4_xs_grid.cl](src/ggml-opencl/kernels/iq4_xs_grid.cl)
- [src/ggml-opencl/kernels/moe_add_id_glu.cl](src/ggml-opencl/kernels/moe_add_id_glu.cl)
- [src/ggml-opencl/kernels/moe_combine.cl](src/ggml-opencl/kernels/moe_combine.cl)
- [src/ggml-opencl/kernels/moe_reorder_b.cl](src/ggml-opencl/kernels/moe_reorder_b.cl)
- [src/ggml-opencl/kernels/moe_sort_by_expert.cl](src/ggml-opencl/kernels/moe_sort_by_expert.cl)
- [src/ggml-opencl/kernels/mul.cl](src/ggml-opencl/kernels/mul.cl)
- [src/ggml-opencl/kernels/mul_mat_id_utils.cl](src/ggml-opencl/kernels/mul_mat_id_utils.cl)
- [src/ggml-opencl/kernels/mul_mm_f16_f32_kq_p8.cl](src/ggml-opencl/kernels/mul_mm_f16_f32_kq_p8.cl)
- [src/ggml-opencl/kernels/mul_mm_f16_f32_l4_lm.cl](src/ggml-opencl/kernels/mul_mm_f16_f32_l4_lm.cl)
- [src/ggml-opencl/kernels/mul_mm_f32_f32_l4_lm.cl](src/ggml-opencl/kernels/mul_mm_f32_f32_l4_lm.cl)
- [src/ggml-opencl/kernels/mul_mm_iq4_xs_f32_l4_lm.cl](src/ggml-opencl/kernels/mul_mm_iq4_xs_f32_l4_lm.cl)
- [src/ggml-opencl/kernels/mul_mm_q6_k_f32_l4_lm.cl](src/ggml-opencl/kernels/mul_mm_q6_k_f32_l4_lm.cl)
- [src/ggml-opencl/kernels/mul_mm_q8_0_f32_l4_lm.cl](src/ggml-opencl/kernels/mul_mm_q8_0_f32_l4_lm.cl)
- [src/ggml-opencl/kernels/mul_mm_q8_f32_kqv.cl](src/ggml-opencl/kernels/mul_mm_q8_f32_kqv.cl)
- [src/ggml-opencl/kernels/mul_mv_f16_f32_l4.cl](src/ggml-opencl/kernels/mul_mv_f16_f32_l4.cl)
- [src/ggml-opencl/kernels/mul_mv_id_mxfp4_f32_flat.cl](src/ggml-opencl/kernels/mul_mv_id_mxfp4_f32_flat.cl)
- [src/ggml-opencl/kernels/mul_mv_iq4_xs_f32.cl](src/ggml-opencl/kernels/mul_mv_iq4_xs_f32.cl)
- [src/ggml-opencl/kernels/mul_mv_iq4_xs_f32_flat.cl](src/ggml-opencl/kernels/mul_mv_iq4_xs_f32_flat.cl)
- [src/ggml-opencl/kernels/mul_mv_mxfp4_f32_flat.cl](src/ggml-opencl/kernels/mul_mv_mxfp4_f32_flat.cl)
- [src/ggml-opencl/kernels/mul_mv_q4_k_f32.cl](src/ggml-opencl/kernels/mul_mv_q4_k_f32.cl)
- [src/ggml-opencl/kernels/mul_mv_q6_k_f32.cl](src/ggml-opencl/kernels/mul_mv_q6_k_f32.cl)
- [src/ggml-opencl/kernels/mul_mv_q6_k_f32_flat.cl](src/ggml-opencl/kernels/mul_mv_q6_k_f32_flat.cl)
- [src/ggml-opencl/kernels/norm.cl](src/ggml-opencl/kernels/norm.cl)
- [src/ggml-opencl/kernels/pad.cl](src/ggml-opencl/kernels/pad.cl)
- [src/ggml-opencl/kernels/repeat.cl](src/ggml-opencl/kernels/repeat.cl)
- [src/ggml-opencl/kernels/scale.cl](src/ggml-opencl/kernels/scale.cl)
- [src/ggml-opencl/kernels/sigmoid.cl](src/ggml-opencl/kernels/sigmoid.cl)
- [src/ggml-opencl/kernels/softmax_4_f16.cl](src/ggml-opencl/kernels/softmax_4_f16.cl)
- [src/ggml-opencl/kernels/softmax_4_f32.cl](src/ggml-opencl/kernels/softmax_4_f32.cl)
- [src/ggml-opencl/kernels/softmax_f16.cl](src/ggml-opencl/kernels/softmax_f16.cl)
- [src/ggml-opencl/kernels/softmax_f32.cl](src/ggml-opencl/kernels/softmax_f32.cl)
- [src/ggml-opencl/kernels/sub.cl](src/ggml-opencl/kernels/sub.cl)
- [src/ggml-opencl/kernels/sum_rows.cl](src/ggml-opencl/kernels/sum_rows.cl)
- [src/ggml-opencl/kernels/tanh.cl](src/ggml-opencl/kernels/tanh.cl)
- [src/ggml-opencl/kernels/unary_ext.cl](src/ggml-opencl/kernels/unary_ext.cl)
- [src/ggml-opencl/kernels/upscale.cl](src/ggml-opencl/kernels/upscale.cl)

</details>



## Purpose and Scope

The OpenCL backend provides GPU acceleration for GGML operations using the OpenCL standard, enabling support for a wide range of hardware vendors including Qualcomm Adreno, Intel, and AMD GPUs. This backend is particularly optimized for Adreno mobile GPUs found in Qualcomm Snapdragon processors. It implements over 200 computational kernels covering matrix operations, element-wise operations, normalization, attention mechanisms, specialized quantization support, and Mixture of Experts (MoE) workloads.

For information about other GPU backends, see CUDA Backend ([3.2. CUDA Backend]()), Vulkan Backend ([3.3. Vulkan Backend]()), and Metal Backend ([3.4. Metal Backend]()). For the general backend abstraction layer, see Backend Interface and Abstraction ([2.4. Backend Interface and Abstraction]()).

Sources: `[src/ggml-opencl/ggml-opencl.cpp:1-87]`, `[src/ggml-opencl/CMakeLists.txt:1-231]()`

## Architecture Overview

The OpenCL backend consists of a two-level context architecture: device contexts that represent physical OpenCL devices, and backend contexts that manage computational resources for active operations.

Title: OpenCL Backend Device and Runtime Context Architecture
```mermaid
graph TB
    subgraph "Device Management"
        DeviceContext["ggml_backend_opencl_device_context"]
        DeviceRegistry["g_ggml_backend_opencl_devices"]
    end
    
    subgraph "Backend Runtime"
        BackendContext["ggml_backend_opencl_context"]
        Programs["cl_program objects"]
        Kernels["cl_kernel objects"]
        Buffers["ggml_cl_buffer"]
    end
    
    subgraph "Hardware Detection"
        GPUFamily["GPU_FAMILY"]
        AdrenoGen["ADRENO_GPU_GEN"]
        CompilerVer["ggml_cl_compiler_version"]
    end
    
    DeviceContext -->|"creates"| BackendContext
    BackendContext -->|"compiles"| Programs
    Programs -->|"creates"| Kernels
    BackendContext -->|"allocates"| Buffers
    
    DeviceContext -->|"detects"| GPUFamily
    GPUFamily -->|"for Adreno"| AdrenoGen
    AdrenoGen -->|"checks"| CompilerVer
    
    DeviceRegistry -->|"stores"| DeviceContext
```
Sources: `[src/ggml-opencl/ggml-opencl.cpp:360-376]`, `[src/ggml-opencl/ggml-opencl.cpp:113-161]()`

### Core Data Structures

| Structure | Purpose | Key Members / Implementation |
|-----------|---------|------------------------------|
| `ggml_backend_opencl_device_context` | Represents a physical OpenCL device | `cl_platform_id platform`, `cl_device_id device`, `device_name` |
| `ggml_backend_opencl_context` | Runtime execution context with compiled kernels | `cl_context context`, `cl_command_queue queue`, 200+ `cl_kernel` pointers |
| `ggml_cl_buffer` | RAII wrapper for OpenCL memory objects | `cl_mem buffer`, `size_t size` |
| `ProfilingInfo` | Kernel execution profiling data | `cmd_queued`, `cmd_start`, `cmd_end`, `global_size[3]` |

Sources: `[src/ggml-opencl/ggml-opencl.cpp:360-376]`, `[src/ggml-opencl/ggml-opencl.cpp:267-322]()`

## Device Detection and Initialization

The backend performs hardware detection to identify GPU capabilities and enable vendor-specific optimizations.

Title: Device Detection and Code Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        PlatformDetect["Platform Version Query"]
        DeviceDetect["Device Version & Name Query"]
        GPUEnum["GPU Family Classification"]
    end
    
    subgraph "Code Entity Space"
        GetPlatform["get_opencl_platform_version()"]
        GetDevice["get_opencl_device_version()"]
        GPUFamilyEnum["GPU_FAMILY enum"]
        AdrenoGenEnum["ADRENO_GPU_GEN enum"]
        CompilerStruct["ggml_cl_compiler_version struct"]
    end
    
    PlatformDetect --> GetPlatform
    DeviceDetect --> GetDevice
    GPUEnum --> GPUFamilyEnum
    GPUEnum --> AdrenoGenEnum
    GPUEnum --> CompilerStruct
```
Sources: `[src/ggml-opencl/ggml-opencl.cpp:119-238]()`

### Adreno GPU Generation Detection

The backend identifies Qualcomm Adreno GPU generations to enable generation-specific optimizations:

| Generation | Device Name Pattern | Characteristics |
|------------|---------------------|-----------------|
| `A6X` | Adreno 6xx series | Legacy mobile targets |
| `A7X` | Contains "730", "740", "750" | Adreno 7xx series |
| `A8X` | Contains "830" | Adreno 8xx series |
| `X1E` | Contains "X1" | Snapdragon X Elite |
| `X2E` | Contains "X2" | Snapdragon X Plus/Elite |

The compiler version is also detected, distinguishing between `E031`, `E17`, and `DX` compiler types. This enables workarounds for compiler-specific behavior and instruction scheduling.

Sources: `[src/ggml-opencl/ggml-opencl.cpp:119-161]`, `[src/ggml-opencl/ggml-opencl.cpp:222-264]()`

## Kernel Management System

The OpenCL backend manages over 200 kernel variants that are either embedded at compile-time or loaded at runtime.

Title: Kernel Management and Compilation Pipeline Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        SourceEmbed["Source Embedding"]
        ProgramBuild["Program Compilation"]
        KernelInst["Kernel Instance Creation"]
    end
    
    subgraph "Code Entity Space"
        EmbedScript["embed_kernel.py"]
        CMakeRule["ggml_opencl_add_kernel()"]
        ProgramCache["cl-program-cache.cpp"]
        MainCompute["ggml_cl_compute_forward()"]
    end
    
    SourceEmbed --> EmbedScript
    SourceEmbed --> CMakeRule
    ProgramBuild --> ProgramCache
    KernelInst --> MainCompute
```
Sources: `[src/ggml-opencl/CMakeLists.txt:41-61]`, `[src/ggml-opencl/ggml-opencl.cpp:77-77]`, `[src/ggml-opencl/cl-program-cache.h:1-30]()`

### Kernel Categories

| Category | Example Kernels | Count |
|----------|----------------|-------|
| **Matrix Operations** | `mul_mm_f16_f32_l4_lm`, `mul_mv_q4_0_f32` | 100+ |
| **Quantized GEMV/GEMM** | `gemv_noshuffle_q4_k_f32`, `gemm_noshuffle_q2_k_q8_1_dp4a` | 50+ |
| **Mixture of Experts (MoE)** | `gemm_moe_q4_0_f32_ns`, `moe_reorder_quant_a_q8_1` | 20+ |
| **Attention Mechanisms** | `flash_attn_f32`, `flash_attn_f16`, `flash_attn_f32_q8_0` | 20+ |
| **Activations & Norms** | `silu`, `gelu`, `group_norm` | 20+ |

Sources: `[src/ggml-opencl/CMakeLists.txt:63-231]`, `[src/ggml-opencl/kernels/cvt.cl:133-170]`, `[src/ggml-opencl/kernels/flash_attn_f32.cl:44-73]()`

## Memory Management and Addressing

The OpenCL backend handles address calculations using precomputed fast division values to avoid expensive integer division instructions in kernels.

### Fast Integer Division
The `init_fastdiv_values` function precomputes multipliers and shifts to replace division with multiplication and bit-shifts, using the `fastdiv_vals` structure:

```cpp
struct fastdiv_vals {
    uint32_t mp;
    uint32_t L;
    uint32_t d;
    uint32_t pad;
};
```
Sources: `[src/ggml-opencl/ggml-opencl.cpp:88-117]()`

## Specialized GEMV/GEMM Kernels for Quantized and MoE Formats

The OpenCL backend implements specialized matrix-vector and matrix-matrix multiplication kernels across legacy quantization formats (`Q4_0`, `Q8_0`), K-quants (`Q2_K`, `Q3_K`, `Q4_K`, `Q5_K`, `Q6_K`), I-quants (`IQ1_S`, `IQ2_XXS`, `IQ3_S`, `IQ4_NL`), and Mixture of Experts (MoE) workloads.

### Quantized Block Structures and Conversions
Kernels support Structure of Arrays (SOA) layouts for optimal memory coalescing:
- `block_q4_0`: 4-bit quants with a `half` scale (`[src/ggml-opencl/kernels/cvt.cl:54-58]()`).
- `block_q4_1`: 4-bit quants with `half` scale and `half` min (`[src/ggml-opencl/kernels/cvt.cl:63-67]()`).
- `block_q6_K`: 6-bit quants with quantized scales and super-block scale (`[src/ggml-opencl/kernels/cvt.cl:112-117]()`).
- `block_q8_0`: 32 8-bit quants with a `half` scale (`[src/ggml-opencl/kernels/cvt.cl:28-29]()`).

### GEMV and GEMM with DP4A Acceleration
For architectures supporting integer dot product extensions (`cl_khr_integer_dot_product`), specialized kernels such as `gemm_noshuffle_q4_0_q8_1_dp4a` and `gemm_noshuffle_q4_k_q8_1_dp4a` accelerate quantized matrix multiplications by leveraging hardware `dp4a` instructions.
Sources: `[src/ggml-opencl/CMakeLists.txt:107-138]`, `[src/ggml-opencl/CMakeLists.txt:220-231]()`

### Mixture of Experts (MoE) Kernels
MoE layers are supported through specialized non-shuffled and reordering kernels including `gemv_moe_q4_0_f32_ns`, `gemm_moe_q4_0_q8_1_dp4a`, `moe_reorder_quant_a_q8_1`, and `transpose_activation_q8`. These kernels handle expert routing, activation reordering, and batched sparse GEMM execution.
Sources: `[src/ggml-opencl/CMakeLists.txt:204-219]()`

## Flash Attention Implementation

The backend provides FlashAttention kernels (`flash_attn_f32`, `flash_attn_f16`, `flash_attn_f32_q8_0`, `flash_attn_f32_q4_0`, `flash_attn_f32_f16`) that utilize `__local` memory to cache K and V blocks and implement the online softmax algorithm for numerical stability.

### Online Softmax & Local Caching
Kernels such as `flash_attn_f32` allocate local memory tiles (`l_k`, `l_v`) and track running maximums (`m_i`) and normalization denominators (`l_i`) to compute attention scores iteratively across KV block partitions without materializing full attention matrices.
Sources: `[src/ggml-opencl/kernels/flash_attn_f32.cl:113-151]`, `[src/ggml-opencl/kernels/flash_attn_f32_f16.cl:187-202]()`

### Quantized Flash Attention
Specialized FlashAttention variants such as `flash_attn_f32_q8_0` and `flash_attn_f32_q4_0` perform on-the-fly dequantization or integer-dot-product acceleration (`FA_HAVE_INT_DOT`) when keys and values are stored in `q8_0` or `q4_0` formats.
Sources: `[src/ggml-opencl/kernels/flash_attn_f32_q8_0.cl:49-112]`, `[src/ggml-opencl/kernels/flash_attn_f32_q4_0.cl:51-156]()`

## Adreno GPU Optimizations and Profiling

When `GGML_OPENCL_USE_ADRENO_KERNELS` or `GGML_OPENCL_USE_ADRENO_BIN_KERNELS` is enabled, the backend applies hardware-specific tuning.

### Subgroup Size Selection and Workarounds
Adreno kernels request specific subgroup execution widths via `cl_qcom_reqd_sub_group_size` (e.g., 64-element half waves or 128-element full waves) and employ workarounds for constant-folding issues (`GGML_CL_A6X_CONSTFOLD_FIX`) on older generations like A6X.
Sources: `[src/ggml-opencl/kernels/cvt.cl:13-18]`, `[src/ggml-opencl/kernels/gemv_noshuffle_q4_k_f32.cl:16-20]()`

### Profiling
When enabled via `GGML_OPENCL_PROFILING`, the backend measures command queue execution timing and records dispatch metrics using `ProfilingInfo`.
Sources: `[src/ggml-opencl/CMakeLists.txt:14-17]`, `[src/ggml-opencl/ggml-opencl.cpp:293-322]()`

---

# Page: CANN Backend

# CANN Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [LICENSE](LICENSE)
- [include/ggml-cann.h](include/ggml-cann.h)
- [scripts/gen-authors.sh](scripts/gen-authors.sh)
- [src/ggml-cann/CMakeLists.txt](src/ggml-cann/CMakeLists.txt)
- [src/ggml-cann/acl_tensor.cpp](src/ggml-cann/acl_tensor.cpp)
- [src/ggml-cann/acl_tensor.h](src/ggml-cann/acl_tensor.h)
- [src/ggml-cann/aclnn_ops.cpp](src/ggml-cann/aclnn_ops.cpp)
- [src/ggml-cann/aclnn_ops.h](src/ggml-cann/aclnn_ops.h)
- [src/ggml-cann/common.h](src/ggml-cann/common.h)
- [src/ggml-cann/ggml-cann.cpp](src/ggml-cann/ggml-cann.cpp)

</details>



## Purpose and Scope

This document describes the CANN (Compute Architecture for Neural Networks) backend implementation for GGML, which enables execution of tensor operations on Huawei Ascend NPUs (Neural Processing Units). The backend provides device management, memory allocation, tensor operations via ACLNN (Ascend Computing Language Neural Network) operators, and supports both eager execution and graph-based execution modes.

For information about the backend abstraction layer, see [Backend Interface and Abstraction](2.4). For multi-backend scheduling, see [Graph Scheduler and Multi-Backend Execution](2.5). For other hardware backends, see [Hardware Backends](3).

Sources: [src/ggml-cann/ggml-cann.cpp:1-71](), [include/ggml-cann.h:35-120]()

---

## Architecture Overview

The CANN backend consists of several layers: device management, memory pools, tensor utilities, ACLNN operator wrappers, and the backend interface implementation.

### Component Hierarchy

Title: CANN Backend Architecture Hierarchy
```mermaid
graph TB
subgraph "BackendInterfaceLayer"
    BackendImpl["ggml_backend_cann_init()"]
    BufferType["ggml_backend_cann_buffer_type()"]
    Buffer["ggml_backend_cann_buffer"]
end

subgraph "ContextAndDeviceManagement"
    Context["ggml_backend_cann_context"]
    DeviceInfo["ggml_cann_device_info"]
    DeviceFns["ggml_cann_set_device()"]
end

subgraph "MemoryPoolLayer"
    PoolBase["ggml_cann_pool"]
    PoolVMM["ggml_cann_pool_vmm"]
    PoolBuf["ggml_cann_pool_buf"]
    PoolPrio["ggml_cann_pool_buf_prio"]
end

subgraph "TensorManagement"
    ACLTensor["ggml_cann_create_tensor()"]
    TypeMapping["ggml_cann_type_mapping()"]
    Broadcasting["ggml_cann_need_bcast()"]
end

subgraph "OperationLayer"
    ACLNNOps["aclnn_ops.cpp"]
    MatMul["ggml_cann_mul_mat()"]
    RoPE["ggml_cann_rope()"]
    RMSNorm["ggml_cann_rms_norm()"]
end

subgraph "ACLGraphMode"
    GraphCache["ggml_cann_graph_lru_cache"]
    GraphExec["aclmdlRI"]
end

BackendImpl --> Context
BufferType --> PoolBase
Buffer --> Context

Context --> DeviceInfo
Context --> DeviceFns
Context --> PoolBase
Context --> GraphCache

PoolBase --> PoolVMM
PoolBase --> PoolBuf
PoolBase --> PoolPrio

ACLNNOps --> ACLTensor
ACLNNOps --> TypeMapping
ACLNNOps --> Broadcasting

MatMul --> ACLNNOps
RoPE --> ACLNNOps
RMSNorm --> ACLNNOps

GraphCache --> GraphExec
GraphExec --> ACLNNOps
```

Sources: [src/ggml-cann/ggml-cann.cpp:549-640](), [src/ggml-cann/common.h:81-140](), [src/ggml-cann/aclnn_ops.h:23-55]()

---

## Device Management

### Device Initialization

The CANN backend initializes device information at startup through `ggml_cann_init()`, which queries the number of available Ascend devices and their properties including virtual memory support and total VRAM [src/ggml-cann/ggml-cann.cpp:147-178]().

Title: CANN Device Discovery and Initialization
```mermaid
graph LR
Init["ggml_cann_init()"] --> GetCount["aclrtGetDeviceCount()"]
GetCount --> LoopDevices["For each device"]
LoopDevices --> QueryVMM["aclrtMemGetAllocationGranularity()"]
LoopDevices --> QueryVRAM["ggml_backend_cann_get_device_memory()"]
QueryVMM --> StoreInfo["ggml_cann_device_info"]
QueryVRAM --> StoreInfo
StoreInfo --> Return["Return device_info"]
```

Sources: [src/ggml-cann/ggml-cann.cpp:147-178]()

### Device Context

Each backend instance maintains a `ggml_backend_cann_context` structure containing state for streams, memory pools, and synchronization events [src/ggml-cann/ggml-cann.cpp:549-570]().

| Field | Purpose |
|-------|---------|
| `device` | Device ID [src/ggml-cann/ggml-cann.cpp:552]() |
| `streams` | Array of `aclrtStream` for async execution [src/ggml-cann/ggml-cann.cpp:558]() |
| `pool` | Pointer to the selected `ggml_cann_pool` implementation [src/ggml-cann/ggml-cann.cpp:559]() |
| `copy_event` | `aclrtEvent` for synchronization between streams [src/ggml-cann/ggml-cann.cpp:562]() |
| `acl_graph_mode` | Flag to enable ACL Graph execution mode [src/ggml-cann/ggml-cann.cpp:565]() |

Sources: [src/ggml-cann/ggml-cann.cpp:549-570]()

### Device Switching

The backend maintains thread-local device state to minimize device switching overhead via `g_current_cann_device` [src/ggml-cann/ggml-cann.cpp:74]().

Title: Thread-Local Device Context Management
```mermaid
sequenceDiagram
participant Code as "UserCode"
participant Switch as "ggml_cann_set_device()"
participant TLS as "g_current_cann_device"
participant ACL as "aclrtSetDevice()"

Code->>Switch: "ggml_cann_set_device(device)"
Switch->>TLS: "Check g_current_cann_device"
alt "device == g_current_cann_device"
    Switch-->>Code: "Return (no-op)"
else "device != g_current_cann_device"
    Switch->>ACL: "aclrtSetDevice(device)"
    Switch->>TLS: "g_current_cann_device = device"
    Switch-->>Code: "Return"
end
```

Sources: [src/ggml-cann/ggml-cann.cpp:74-97]()

---

## Memory Management

### Memory Pool Architecture

The CANN backend supports three memory pool implementations, selected based on device capabilities and environment variables. All pools inherit from the abstract `ggml_cann_pool` base class [src/ggml-cann/common.h:112]().

Title: Memory Pool Selection Logic
```mermaid
graph TB
Factory["ggml_backend_cann_context constructor"]
EnvCheck{"GGML_CANN_MEM_POOL"}
VMMCheck{"Device supports VMM?"}

Factory --> EnvCheck
EnvCheck -->|"prio"| PrioPool["ggml_cann_pool_buf_prio"]
EnvCheck -->|"leg"| SegPool["ggml_cann_pool_buf"]
EnvCheck -->|Not set| VMMCheck

VMMCheck -->|Yes| VMMPool["ggml_cann_pool_vmm"]
VMMCheck -->|No| SegPool

PrioPool --> Interface["ggml_cann_pool"]
SegPool --> Interface
VMMPool --> Interface
```

Sources: [src/ggml-cann/ggml-cann.cpp:581-605](), [src/ggml-cann/common.h:112-137]()

### Virtual Memory Pool (`ggml_cann_pool_vmm`)

Uses Ascend's virtual memory management (VMM) capabilities for large memory allocations [src/ggml-cann/ggml-cann.cpp:600-756]().
- **Allocation Strategy:** Reserves virtual address space and maps physical memory on-demand [src/ggml-cann/ggml-cann.cpp:676-737]().
- **Granularity:** Uses `vmm_granularity` queried during initialization [src/ggml-cann/ggml-cann.cpp:168]().
- **LIFO Requirement:** Physical memory must be freed in reverse order of allocation [src/ggml-cann/ggml-cann.cpp:745]().

Sources: [src/ggml-cann/ggml-cann.cpp:600-756]()

### Segment Buffer Pool (`ggml_cann_pool_buf`)

A legacy pool implementation using a fixed-size array of buffer slots [src/ggml-cann/ggml-cann.cpp:398-592]().
- **Capacity:** Supports up to 256 buffers [src/ggml-cann/ggml-cann.cpp:402]().
- **Reuse Margin:** Reuses buffers if requested size is within 4MB of existing buffer [src/ggml-cann/ggml-cann.cpp:399]().

Sources: [src/ggml-cann/ggml-cann.cpp:398-592]()

### Priority Queue Pool (`ggml_cann_pool_buf_prio`)

A high-performance pool that uses a priority queue to manage free buffers [src/ggml-cann/ggml-cann.cpp:200-391]().
- **Efficiency:** Uses `std::priority_queue` to find the best-fit buffer for reuse [src/ggml-cann/ggml-cann.cpp:218]().
- **Tracking:** Maintains an `unordered_map` to track active buffer sizes [src/ggml-cann/ggml-cann.cpp:217]().

Sources: [src/ggml-cann/ggml-cann.cpp:200-391]()

---

## Tensor Management

### ACL Tensor Creation

GGML tensors are mapped to `aclTensor` objects via `ggml_cann_create_tensor()`, which handles dimensions, strides, layout transformations, and storage offsets [src/ggml-cann/acl_tensor.cpp:53-93]().

Title: GGML Tensor to ACL Tensor Transformation
```mermaid
graph LR
GGMLTensor["ggml_tensor"] --> Extract["Extract dimensions and strides"]
Extract --> Reverse["Reverse dimension order (WHCN to NCHW)"]
Reverse --> CalcStride["Calculate strides in elements"]
CalcStride --> CalcStorage["Calculate storage length"]
CalcStorage --> Create["aclCreateTensor()"]
Create --> ACLTensor["acl_tensor_ptr"]
```

Sources: [src/ggml-cann/acl_tensor.cpp:53-93](), [src/ggml-cann/acl_tensor.h:80-85]()

### Type Mapping

GGML data types are mapped via `ggml_cann_type_mapping()` to `aclDataType` for compatibility with ACLNN operators [src/ggml-cann/acl_tensor.cpp:28-51]().

| GGML Type | ACL Type |
|-----------|----------|
| `GGML_TYPE_F32` | `ACL_FLOAT` |
| `GGML_TYPE_F16` | `ACL_FLOAT16` |
| `GGML_TYPE_BF16` | `ACL_BF16` |
| `GGML_TYPE_I32` | `ACL_INT32` |
| `GGML_TYPE_Q4_0` | `ACL_INT4` |
| `GGML_TYPE_Q8_0` | `ACL_INT8` |

Sources: [src/ggml-cann/acl_tensor.cpp:28-51]()

### Broadcasting Support

The backend provides utility functions like `ggml_cann_need_bcast()` and `ggml_cann_get_bcast_shape()` to calculate broadcast shapes when source tensors have mismatched dimensions [src/ggml-cann/acl_tensor.cpp:105-139]().

Sources: [src/ggml-cann/acl_tensor.cpp:105-139](), [src/ggml-cann/aclnn_ops.cpp:91-117]()

---

## Operation Execution

### ACLNN Operator Wrapper Pattern

ACLNN operators are executed using a workspace-based pattern where the required workspace size is queried, allocated from the pool, and passed to the operator [src/ggml-cann/aclnn_ops.cpp:119-160]().

Title: ACLNN Operator Launch Lifecycle
```mermaid
sequenceDiagram
participant Op as "ggml_cann_<op>()"
participant Ctx as "ggml_backend_cann_context"
participant Tensor as "ggml_cann_create_tensor()"
participant Alloc as "ggml_cann_pool"
participant ACLNN as "ACLNN API"
participant Stream as "aclrtStream"

Op->>Tensor: "Create input/output tensors"
Op->>ACLNN: "aclnnXxxGetWorkspaceSize()"
ACLNN-->>Op: "workspace_size"
alt "workspace_size > 0"
    Op->>Alloc: "alloc(workspace_size)"
end
Op->>ACLNN: "aclnnXxx(..., stream)"
ACLNN->>Stream: "Queue operation"
Stream-->>Op: "Async completion"
```

Sources: [src/ggml-cann/aclnn_ops.cpp:119-160](), [src/ggml-cann/ggml-cann.cpp:2841-2891]()

### Key Operations

- **Matrix Multiplication (`mul_mat`):** Supports quantized weight execution using `aclnnWeightQuantBatchMatmulV2` [src/ggml-cann/aclnn_ops.cpp:1417]() and weight reformatting (NZ format) via `aclnnTransMatmulWeight` [src/ggml-cann/ggml-cann.cpp:32]().
- **Normalization (`RMSNorm`):** Implemented using `aclnnRmsNorm` or `aclnnAddRmsNorm` [src/ggml-cann/aclnn_ops.cpp:1284]().

Sources: [src/ggml-cann/aclnn_ops.cpp:1284-1723](), [src/ggml-cann/ggml-cann.cpp:32]()

---

## ACL Graph Execution Mode

### Graph Caching with LRU

To reduce operation launch overhead, the CANN backend can compile computation graphs into ACL Graphs managed via an LRU cache (`ggml_cann_graph_lru_cache`) [src/ggml-cann/common.h:288](), [src/ggml-cann/ggml-cann.cpp:2950-3074]().

Sources: [src/ggml-cann/common.h:288-438](), [src/ggml-cann/ggml-cann.cpp:2950-3074]()

---

## Build Configuration

### CMake Infrastructure

The build system automatically detects Ascend SOC type via `npu-smi` and configures target compile definitions and libraries [src/ggml-cann/CMakeLists.txt:1-89]().

| Option | Description |
|--------|-------------|
| `SOC_TYPE` | Explicitly set the Ascend SOC (e.g., `Ascend910B`) [src/ggml-cann/CMakeLists.txt:21]() |
| `USE_ACL_GRAPH` | Enables ACL Graph execution mode [src/ggml-cann/CMakeLists.txt:34]() |
| `CANN_INSTALL_DIR` | Path to the CANN toolkit [src/ggml-cann/CMakeLists.txt:42]() |

Sources: [src/ggml-cann/CMakeLists.txt:1-89]()

---

# Page: Hexagon / HTP Backend

# Hexagon / HTP Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ggml-backend-dl.cpp](src/ggml-backend-dl.cpp)
- [src/ggml-backend-dl.h](src/ggml-backend-dl.h)
- [src/ggml-hexagon/CMakeLists.txt](src/ggml-hexagon/CMakeLists.txt)
- [src/ggml-hexagon/ggml-hexagon.cpp](src/ggml-hexagon/ggml-hexagon.cpp)
- [src/ggml-hexagon/htp-common.h](src/ggml-hexagon/htp-common.h)
- [src/ggml-hexagon/htp-drv.cpp](src/ggml-hexagon/htp-drv.cpp)
- [src/ggml-hexagon/htp-drv.h](src/ggml-hexagon/htp-drv.h)
- [src/ggml-hexagon/htp-fusion.cpp](src/ggml-hexagon/htp-fusion.cpp)
- [src/ggml-hexagon/htp-fusion.h](src/ggml-hexagon/htp-fusion.h)
- [src/ggml-hexagon/htp-kparams.cpp](src/ggml-hexagon/htp-kparams.cpp)
- [src/ggml-hexagon/htp-kparams.h](src/ggml-hexagon/htp-kparams.h)
- [src/ggml-hexagon/htp-opnode.cpp](src/ggml-hexagon/htp-opnode.cpp)
- [src/ggml-hexagon/htp-opnode.h](src/ggml-hexagon/htp-opnode.h)
- [src/ggml-hexagon/htp-repack.cpp](src/ggml-hexagon/htp-repack.cpp)
- [src/ggml-hexagon/htp-repack.h](src/ggml-hexagon/htp-repack.h)
- [src/ggml-hexagon/htp/CMakeLists.txt](src/ggml-hexagon/htp/CMakeLists.txt)
- [src/ggml-hexagon/htp/argsort-ops.c](src/ggml-hexagon/htp/argsort-ops.c)
- [src/ggml-hexagon/htp/binary-ops.c](src/ggml-hexagon/htp/binary-ops.c)
- [src/ggml-hexagon/htp/binary-ops.h](src/ggml-hexagon/htp/binary-ops.h)
- [src/ggml-hexagon/htp/concat-ops.c](src/ggml-hexagon/htp/concat-ops.c)
- [src/ggml-hexagon/htp/concat-ops.h](src/ggml-hexagon/htp/concat-ops.h)
- [src/ggml-hexagon/htp/cpy-ops.c](src/ggml-hexagon/htp/cpy-ops.c)
- [src/ggml-hexagon/htp/cpy-ops.h](src/ggml-hexagon/htp/cpy-ops.h)
- [src/ggml-hexagon/htp/dma-queue.c](src/ggml-hexagon/htp/dma-queue.c)
- [src/ggml-hexagon/htp/dma-queue.h](src/ggml-hexagon/htp/dma-queue.h)
- [src/ggml-hexagon/htp/flash-attn-ops.c](src/ggml-hexagon/htp/flash-attn-ops.c)
- [src/ggml-hexagon/htp/flash-attn-ops.h](src/ggml-hexagon/htp/flash-attn-ops.h)
- [src/ggml-hexagon/htp/gated-delta-net-ops.c](src/ggml-hexagon/htp/gated-delta-net-ops.c)
- [src/ggml-hexagon/htp/gated-delta-net-ops.h](src/ggml-hexagon/htp/gated-delta-net-ops.h)
- [src/ggml-hexagon/htp/gather-rows.c](src/ggml-hexagon/htp/gather-rows.c)
- [src/ggml-hexagon/htp/gather-rows.h](src/ggml-hexagon/htp/gather-rows.h)
- [src/ggml-hexagon/htp/get-rows-ops.c](src/ggml-hexagon/htp/get-rows-ops.c)
- [src/ggml-hexagon/htp/get-rows-ops.h](src/ggml-hexagon/htp/get-rows-ops.h)
- [src/ggml-hexagon/htp/hex-utils.h](src/ggml-hexagon/htp/hex-utils.h)
- [src/ggml-hexagon/htp/hmx-mm-kernels-tiled.h](src/ggml-hexagon/htp/hmx-mm-kernels-tiled.h)
- [src/ggml-hexagon/htp/hmx-utils.h](src/ggml-hexagon/htp/hmx-utils.h)
- [src/ggml-hexagon/htp/htp-ctx.h](src/ggml-hexagon/htp/htp-ctx.h)
- [src/ggml-hexagon/htp/htp-ops.h](src/ggml-hexagon/htp/htp-ops.h)
- [src/ggml-hexagon/htp/htp-swiv.py](src/ggml-hexagon/htp/htp-swiv.py)
- [src/ggml-hexagon/htp/htp-tensor.h](src/ggml-hexagon/htp/htp-tensor.h)
- [src/ggml-hexagon/htp/hvx-arith.h](src/ggml-hexagon/htp/hvx-arith.h)
- [src/ggml-hexagon/htp/hvx-base.h](src/ggml-hexagon/htp/hvx-base.h)
- [src/ggml-hexagon/htp/hvx-mm-kernels-tiled.h](src/ggml-hexagon/htp/hvx-mm-kernels-tiled.h)
- [src/ggml-hexagon/htp/hvx-norm.h](src/ggml-hexagon/htp/hvx-norm.h)
- [src/ggml-hexagon/htp/hvx-quant.h](src/ggml-hexagon/htp/hvx-quant.h)
- [src/ggml-hexagon/htp/hvx-sigmoid.h](src/ggml-hexagon/htp/hvx-sigmoid.h)
- [src/ggml-hexagon/htp/hvx-utils.h](src/ggml-hexagon/htp/hvx-utils.h)
- [src/ggml-hexagon/htp/im2col-ops.c](src/ggml-hexagon/htp/im2col-ops.c)
- [src/ggml-hexagon/htp/im2col-ops.h](src/ggml-hexagon/htp/im2col-ops.h)
- [src/ggml-hexagon/htp/lightning-indexer-ops.c](src/ggml-hexagon/htp/lightning-indexer-ops.c)
- [src/ggml-hexagon/htp/lightning-indexer-ops.h](src/ggml-hexagon/htp/lightning-indexer-ops.h)
- [src/ggml-hexagon/htp/main.c](src/ggml-hexagon/htp/main.c)
- [src/ggml-hexagon/htp/matmul-ops.c](src/ggml-hexagon/htp/matmul-ops.c)
- [src/ggml-hexagon/htp/matmul-ops.h](src/ggml-hexagon/htp/matmul-ops.h)
- [src/ggml-hexagon/htp/rope-ops.c](src/ggml-hexagon/htp/rope-ops.c)
- [src/ggml-hexagon/htp/set-rows-ops.c](src/ggml-hexagon/htp/set-rows-ops.c)
- [src/ggml-hexagon/htp/softmax-ops.c](src/ggml-hexagon/htp/softmax-ops.c)
- [src/ggml-hexagon/htp/ssm-conv.c](src/ggml-hexagon/htp/ssm-conv.c)
- [src/ggml-hexagon/htp/ssm-conv.h](src/ggml-hexagon/htp/ssm-conv.h)
- [src/ggml-hexagon/htp/sum-rows-ops.c](src/ggml-hexagon/htp/sum-rows-ops.c)
- [src/ggml-hexagon/htp/unary-ops.c](src/ggml-hexagon/htp/unary-ops.c)
- [src/ggml-hexagon/htp/unary-ops.h](src/ggml-hexagon/htp/unary-ops.h)
- [src/ggml-hexagon/libdl.h](src/ggml-hexagon/libdl.h)
- [src/ggml-hexagon/libggml-htp.inf](src/ggml-hexagon/libggml-htp.inf)

</details>



## Purpose and scope

The Hexagon backend connects GGML operations to Qualcomm Hexagon hardware. This page covers the host-side configuration and FastRPC interface that are visible in the supplied source, and the DSP-side HTP operation model, runtime context, and kernel families. The DSP build includes dedicated implementations for operations such as matmul, flash attention, RoPE, copy, concat, SSM convolution, and im2col. [src/ggml-hexagon/ggml-hexagon.cpp:50-79]() [src/ggml-hexagon/htp/CMakeLists.txt:15-50]()

Sources: [src/ggml-hexagon/ggml-hexagon.cpp:50-79](), [src/ggml-hexagon/htp/CMakeLists.txt:15-50]()

## Architecture at a glance

The backend has a host-side component and a DSP-side HTP runtime. On the host, `ggml-hexagon.cpp` includes FastRPC-related headers and the shared HTP interface, driver, and operation declarations. The DSP library is built as a shared library from `main.c`, the generated interface skeleton, queue and tensor support, and per-operation kernel files. [src/ggml-hexagon/ggml-hexagon.cpp:50-79]() [src/ggml-hexagon/htp/CMakeLists.txt:15-50]()

At the DSP boundary, operations are represented by compact descriptors: `htp_tensor` carries tensor data, shape, strides, type, and buffer/tensor indices; `htp_op_desc` carries an opcode, parameters, and source/destination tensor indices. Operation handlers receive an `htp_ops_context`, which combines the operation, its tensors and parameters, scratchpad state, thread count, and status. [src/ggml-hexagon/htp/htp-ops.h:152-185]() [src/ggml-hexagon/htp/htp-ctx.h:56-82]()

### Host-to-DSP path: names in the code

This diagram connects the system boundary to the concrete identifiers visible in the supplied files. It shows the interface and DSP library components, not an inferred call sequence beyond the visible declarations and build inputs. [src/ggml-hexagon/ggml-hexagon.cpp:50-79]() [src/ggml-hexagon/htp/CMakeLists.txt:15-50]() [src/ggml-hexagon/htp/main.c:123-132]()

**Diagram: Host and DSP interface entities**

```mermaid
flowchart LR
    Host["ggml-hexagon.cpp"] --> Headers["htp_iface.h / htp-drv.h"]
    Headers --> IDL["htp_iface.idl"]
    IDL --> Skeleton["htp_iface_skel.c"]
    Skeleton --> DSP["ggml-htp-${DSP_VERSION}"]
    DSP --> Entry["htp_iface_open"]
    Entry --> Handle["htp_handle"]
    Handle --> Context["htp_context"]
```

Sources: [src/ggml-hexagon/ggml-hexagon.cpp:50-79](), [src/ggml-hexagon/htp/CMakeLists.txt:15-24](), [src/ggml-hexagon/htp/CMakeLists.txt:52-61](), [src/ggml-hexagon/htp/main.c:48-50](), [src/ggml-hexagon/htp/main.c:123-132]()

### DSP operation path: names in the code

`htp_op_code` defines operation identifiers, while `htp_context` owns runtime resources and the embedded `octx` operation context. The latter declares handler entry points such as `op_matmul`, `op_flash_attn_ext`, `op_rope`, `op_cpy`, `op_concat`, `op_ssm_conv`, and `op_im2col`. The corresponding implementation files are included in the DSP library target. [src/ggml-hexagon/htp/htp-ops.h:51-123]() [src/ggml-hexagon/htp/htp-ctx.h:84-124]() [src/ggml-hexagon/htp/htp-ctx.h:147-180]() [src/ggml-hexagon/htp/CMakeLists.txt:17-50]()

**Diagram: DSP descriptors, contexts, and operation handlers**

```mermaid
flowchart LR
    OpDesc["htp_op_desc"] --> Opcode["htp_op_code"]
    TensorDesc["htp_tensor"] --> Octx["htp_ops_context"]
    OpDesc --> Octx
    Octx --> Context["htp_context"]
    Octx --> Matmul["op_matmul"]
    Octx --> Flash["op_flash_attn_ext"]
    Octx --> Rope["op_rope"]
    Octx --> Copy["op_cpy"]
    Octx --> Concat["op_concat"]
    Octx --> SSM["op_ssm_conv"]
    Octx --> Im2col["op_im2col"]
```

Sources: [src/ggml-hexagon/htp/htp-ops.h:51-123](), [src/ggml-hexagon/htp/htp-ops.h:152-185](), [src/ggml-hexagon/htp/htp-ctx.h:56-82](), [src/ggml-hexagon/htp/htp-ctx.h:84-124](), [src/ggml-hexagon/htp/htp-ctx.h:147-180]()

## Host configuration and FastRPC boundary

The host file defines configuration state for device selection, HVX/HMX use, virtual-memory limits, profiling, buffer sizing, kernel selection, operation batching, and fusion. It allows up to 16 configured sessions; the defaults include one device, automatic architecture detection, HMX enabled, and a burst power profile. [src/ggml-hexagon/ggml-hexagon.cpp:85-111]()

Several selector settings express preferred execution paths. For matmul and flash attention, the default selector value is documented as HMX → HVX → CPU; for gated delta net it is HMX → HVX. The file also defines flash-attention head splitting, all-reduce behavior, scatter reduction, and operation-fusion flags. These are host-side defaults and do not by themselves establish which path a particular operation ultimately takes. [src/ggml-hexagon/ggml-hexagon.cpp:151-181]()

Power profiles are mapped between strings and the HTP power-mode enum. The default string maps to burst mode, and an unrecognized string maps to `-1`. [src/ggml-hexagon/ggml-hexagon.cpp:113-145]()

The DSP entry point `htp_iface_open` allocates an `htp_handle`, stores it in the returned remote handle, and returns a FastRPC status. The handle contains a pointer to `htp_context`; closing a handle checks for an open DSP queue and processes mapped memory regions before completing teardown. [src/ggml-hexagon/htp/main.c:48-50]() [src/ggml-hexagon/htp/main.c:123-132]() [src/ggml-hexagon/htp/main.c:188-210]()

| Host-side setting | Default or meaning | Source |
|---|---|---|
| `GGML_HEXAGON_MAX_SESSIONS` | Maximum configured sessions: 16 | [src/ggml-hexagon/ggml-hexagon.cpp:85-99]() |
| `opt_arch`, `opt_ndev` | Architecture autodetection; one device | [src/ggml-hexagon/ggml-hexagon.cpp:101-105]() |
| `opt_nhvx`, `opt_nhmx` | Use all HVX units by default; HMX enabled | [src/ggml-hexagon/ggml-hexagon.cpp:101-105]() |
| `opt_power_mode` | Burst profile by default | [src/ggml-hexagon/ggml-hexagon.cpp:111-123]() |
| `opt_mm_select`, `opt_fa_select` | Prefer HMX, then HVX, then CPU | [src/ggml-hexagon/ggml-hexagon.cpp:151-153]() |
| `opt_opbatch`, `opt_opqueue` | Maximum operations per batch and pending batches | [src/ggml-hexagon/ggml-hexagon.cpp:163-167]() |

Sources: [src/ggml-hexagon/ggml-hexagon.cpp:85-181](), [src/ggml-hexagon/htp/main.c:48-50](), [src/ggml-hexagon/htp/main.c:123-132](), [src/ggml-hexagon/htp/main.c:188-210]()

## DSP runtime and operation descriptors

### Descriptor and type contracts

The HTP interface defines status values for success, internal error, unsupported operations, invalid parameters, and insufficient VTCM. It duplicates selected GGML data-type values because the HTP build cannot include the full GGML header; the comments state that C++ static assertions keep those values synchronized. Internal tiled formats are assigned separate HTP type identifiers. [src/ggml-hexagon/htp/htp-ops.h:8-42]()

`htp_tensor` encodes the buffer-relative data value, byte size, flags, type, buffer and tensor indices, four dimensions, and four byte strides. `htp_buf_desc` describes a buffer base, size, flags, and file descriptor. `htp_op_desc` encodes an opcode, flags, operation parameters, kernel parameters, and indexed input and output tensors. [src/ggml-hexagon/htp/htp-ops.h:142-185]()

The operation enum includes arithmetic and matrix operations, normalization and activation operations, softmax, RoPE, flash attention, row operations, copy, sorting, SSM convolution, concat, im2col, pooling, and other operators. The first four values are explicitly reserved for `MUL`, `ADD`, `SUB`, and `DIV`; the comments also require that they not be reordered. [src/ggml-hexagon/htp/htp-ops.h:51-124]()

### Runtime contexts and resources

`htp_context` is the main DSP runtime context. It holds the DSP queue, memory mappings, per-thread DMA queues and traces, work and HMX queues, thread configuration, HMX and profiling state, VTCM allocation state, maximum virtual-memory configuration, persistent scratchpad storage, multi-device group state, and the current operation context. [src/ggml-hexagon/htp/htp-ctx.h:84-124]()

`htp_ops_context` describes the operation currently being processed. It carries the opcode and parameter arrays, source and destination tensor descriptors, source/destination scratchpad records, thread count, and status. `htp_ops_context_set_n_threads` rejects zero or excessive thread counts and maintains fast-division values for the accepted count. `htp_ops_context_set_status` records a non-success status only if the operation has not already reported one. [src/ggml-hexagon/htp/htp-ctx.h:56-82]() [src/ggml-hexagon/htp/htp-ctx.h:126-145]()

### Memory mapping

The DSP-side `htp_mmap` supports extended mappings on architectures newer than v79 through `HAP_mem_request`; on older architectures it reports extended mappings as unsupported. For ordinary mappings it uses `HAP_mmap2` on architectures newer than v73, otherwise `HAP_mmap`, with the older path enforcing a 2 GiB limit. Failed mappings are retried once. `htp_munmap` selects the corresponding extended or standard unmapping mechanism. [src/ggml-hexagon/htp/main.c:52-121]()

The runtime context provides a fixed array of mapping records. On handle close, the visible cleanup code unmaps entries with nonzero size and clears their metadata. The same close path refuses to proceed if the context still has an open DSP queue. [src/ggml-hexagon/htp/htp-ctx.h:21-30]() [src/ggml-hexagon/htp/main.c:188-210]()

Sources: [src/ggml-hexagon/htp/htp-ops.h:8-42](), [src/ggml-hexagon/htp/htp-ops.h:51-185](), [src/ggml-hexagon/htp/htp-ctx.h:21-30](), [src/ggml-hexagon/htp/htp-ctx.h:56-145](), [src/ggml-hexagon/htp/htp-ctx.h:84-124](), [src/ggml-hexagon/htp/main.c:52-121](), [src/ggml-hexagon/htp/main.c:188-210]()

## Kernel execution model

The DSP context provides per-thread work and DMA resources, a VTCM region, and an HMX queue. Individual operation contexts hold scratchpad records and a thread count. This structure supports kernels that stage data through scratchpad memory and dispatch work across DSP threads; particular kernel details are described below only where they are visible in the supplied implementation excerpts. [src/ggml-hexagon/htp/htp-ctx.h:37-44]() [src/ggml-hexagon/htp/htp-ctx.h:56-82]() [src/ggml-hexagon/htp/htp-ctx.h:84-108]()

The DSP build compiles the operation files into `ggml-htp-${DSP_VERSION}`. It includes `matmul-ops.c`, `flash-attn-ops.c`, `rope-ops.c`, `cpy-ops.c`, `concat-ops.c`, `ssm-conv.c`, and `im2col-ops.c`, alongside other kernels and queue/runtime support. [src/ggml-hexagon/htp/CMakeLists.txt:15-50]()

Sources: [src/ggml-hexagon/htp/htp-ctx.h:37-108](), [src/ggml-hexagon/htp/CMakeLists.txt:15-50]()

## Matmul

The DSP runtime declares `op_matmul`, `op_matmul_id`, `op_matmul_nx`, and `op_matmul_id_nx` as matrix-operation handlers. The host selector defaults indicate a preference order of HMX, then HVX, then CPU for matrix multiplication. [src/ggml-hexagon/htp/htp-ctx.h:147-150]() [src/ggml-hexagon/ggml-hexagon.cpp:151-152]()

In `matmul-ops.c`, `htp_mm_context` stores the operation context, activation tensor, vector-dot function pointers, row and batch partitioning values, fast-division data, quantization task ranges, optional scattered-row mappings, and VTCM pointers and sizes for weights, activations, bias, and destination. The file also defines `htp_mm_init_context`, which sets the operation’s thread count and validates the activation-thread count when HMX is requested. [src/ggml-hexagon/htp/matmul-ops.c:70-136]() [src/ggml-hexagon/htp/matmul-ops.c:138-153]()

The matmul implementation has an explicit check for extended weights, and its visible declarations include batched F16-weight/F32-activation parameters with dimensions, strides, and batch indices. These structures show that the kernel supports batched layouts and distinguishes weight and activation storage, without implying that every matmul format uses the same path. [src/ggml-hexagon/htp/matmul-ops.c:28-59]() [src/ggml-hexagon/htp/matmul-ops.c:61-68]()

Sources: [src/ggml-hexagon/ggml-hexagon.cpp:151-152](), [src/ggml-hexagon/htp/htp-ctx.h:147-150](), [src/ggml-hexagon/htp/matmul-ops.c:28-68](), [src/ggml-hexagon/htp/matmul-ops.c:70-153]()

## Flash attention

The DSP runtime declares `op_flash_attn_ext`, and the host defaults select HMX → HVX → CPU for flash attention. [src/ggml-hexagon/htp/htp-ctx.h:159-160]() [src/ggml-hexagon/ggml-hexagon.cpp:151-153]()

`flash-attn-ops.c` defines separate HVX-oriented and HMX-oriented contexts. The HMX context records Q/K/V and optional sinks, pipeline state, thread count, attention parameters, dimensions and grouped-query attention factor, data-type flags, tile sizes, and VTCM buffers. The declared buffer layout includes Q and output tiles, double-buffered K and V, score and probability tiles, rescaling data, softmax intermediates, masks, ALiBi slopes, and attention sinks. [src/ggml-hexagon/htp/flash-attn-ops.c:42-94]() [src/ggml-hexagon/htp/flash-attn-ops.c:96-164]()

The visible `flash_attn_ext_f16_thread` entry point obtains Q, K, V, mask, optional sinks, and destination tensors from the operation context, then reads their dimensions and strides. The source also defines a flash-attention block size of 64 elements, documented as a multiple of 32. [src/ggml-hexagon/htp/flash-attn-ops.c:39-40]() [src/ggml-hexagon/htp/flash-attn-ops.c:166-199]()

Sources: [src/ggml-hexagon/ggml-hexagon.cpp:151-153](), [src/ggml-hexagon/htp/htp-ctx.h:159-160](), [src/ggml-hexagon/htp/flash-attn-ops.c:39-40](), [src/ggml-hexagon/htp/flash-attn-ops.c:42-94](), [src/ggml-hexagon/htp/flash-attn-ops.c:96-164](), [src/ggml-hexagon/htp/flash-attn-ops.c:166-199]()

## RoPE

The DSP runtime declares `op_rope`, and the operation enum includes `HTP_OP_ROPE`. [src/ggml-hexagon/htp/htp-ctx.h:159-160]() [src/ggml-hexagon/htp/htp-ops.h:79-83]()

`rope-ops.c` defines parameters for the number of dimensions, offsets, mode, original context length, sections, frequency scaling, extrapolation, attention scaling, YaRN parameters, and cached frequency values. It defines several RoPE mode constants locally because the DSP code cannot include `ggml.h`. [src/ggml-hexagon/htp/rope-ops.c:23-28]() [src/ggml-hexagon/htp/rope-ops.c:51-90]()

The implementation builds cosine/sine cache values. `rope_yarn_one` computes an individual pair with optional extrapolation correction; `rope_cache_hvx_32` computes a vector of trigonometric values using HVX operations; and `rope_cache_init` uses a vectorized path when the extrapolation factor is zero, with a scalar remainder path for leftover pairs. [src/ggml-hexagon/htp/rope-ops.c:92-121]() [src/ggml-hexagon/htp/rope-ops.c:123-148]() [src/ggml-hexagon/htp/rope-ops.c:150-190]()

Sources: [src/ggml-hexagon/htp/htp-ctx.h:159-160](), [src/ggml-hexagon/htp/htp-ops.h:79-83](), [src/ggml-hexagon/htp/rope-ops.c:23-28](), [src/ggml-hexagon/htp/rope-ops.c:51-90](), [src/ggml-hexagon/htp/rope-ops.c:92-190]()

## Copy and concat

The runtime declares `op_cpy` and `op_concat`, and the operation enum includes copy, copy-fence, and concat operation codes. [src/ggml-hexagon/htp/htp-ctx.h:161-171]() [src/ggml-hexagon/htp/htp-ops.h:83-108]()

`cpy-ops.c` defines a per-operation context containing row and element ranges, per-thread partition sizes, and VTCM source and destination pointers. Its reshape-copy worker derives source and destination indices from a flattened element index, calculates addresses using tensor byte strides, and selects contiguous or chunked 2D DMA copying based on row contiguity. [src/ggml-hexagon/htp/cpy-ops.c:23-37]() [src/ggml-hexagon/htp/cpy-ops.c:63-107]()

`concat-ops.c` includes specialized transposed 2D F32 and F16 paths. The visible F32 worker partitions rows across threads, stages input data through scratchpads, uses an HVX gather/transpose operation for the second input, and schedules DMA transfers for source reads and destination writes. It uses a block of 32 rows in that path. [src/ggml-hexagon/htp/concat-ops.c:20-37]() [src/ggml-hexagon/htp/concat-ops.c:39-60]() [src/ggml-hexagon/htp/concat-ops.c:63-132]()

Sources: [src/ggml-hexagon/htp/htp-ctx.h:161-171](), [src/ggml-hexagon/htp/htp-ops.h:83-108](), [src/ggml-hexagon/htp/cpy-ops.c:23-37](), [src/ggml-hexagon/htp/cpy-ops.c:63-107](), [src/ggml-hexagon/htp/concat-ops.c:20-60](), [src/ggml-hexagon/htp/concat-ops.c:63-132]()

## SSM and im2col

The HTP operation enum contains `HTP_OP_SSM_CONV` and `HTP_OP_IM2COL`; `htp_ops_context` declares corresponding `op_ssm_conv` and `op_im2col` handlers. The DSP CMake target includes `ssm-conv.c` and `im2col-ops.c`. [src/ggml-hexagon/htp/htp-ops.h:92-109]() [src/ggml-hexagon/htp/htp-ctx.h:165-176]() [src/ggml-hexagon/htp/CMakeLists.txt:37-47]()

The supplied excerpts do not show the bodies of those two kernel implementations. The supported conclusion from the visible source is therefore limited to their operation identifiers, handler declarations, and inclusion in the DSP library build. [src/ggml-hexagon/htp/htp-ops.h:92-109]() [src/ggml-hexagon/htp/htp-ctx.h:165-176]() [src/ggml-hexagon/htp/CMakeLists.txt:37-47]()

Sources: [src/ggml-hexagon/htp/htp-ops.h:92-109](), [src/ggml-hexagon/htp/htp-ctx.h:165-176](), [src/ggml-hexagon/htp/CMakeLists.txt:37-47]()

## Build configuration

The HTP subproject requires CMake 3.22.2, enables C, C++, and assembly languages, and imports the Hexagon SDK CMake helpers. It builds a shared library named `ggml-htp-${DSP_VERSION}`. Its source list includes the DSP entry point, generated FastRPC skeleton, work/DMA/HMX queues, tensor support, and operation kernels. The IDL is passed to `build_idl`, and the library target is installed. [src/ggml-hexagon/htp/CMakeLists.txt:1-4]() [src/ggml-hexagon/htp/CMakeLists.txt:15-50]() [src/ggml-hexagon/htp/CMakeLists.txt:52-61]()

The host source includes the backend implementation interface, Hexagon public header, HTP operation headers, operation-specific headers, and HTP interface/driver headers. The visible excerpt establishes these dependencies but does not show the host backend registration or the complete dispatch implementation. [src/ggml-hexagon/ggml-hexagon.cpp:54-79]()

Sources: [src/ggml-hexagon/htp/CMakeLists.txt:1-4](), [src/ggml-hexagon/htp/CMakeLists.txt:15-61](), [src/ggml-hexagon/ggml-hexagon.cpp:54-79]()

## Profiling and power controls

The host defines three profiling settings: disabled, basic, and PMU. The DSP interface supports profiler modes including disabled, basic, PMU, and trace. In `htp_iface_profiler`, PMU mode packs event IDs into configuration registers, writes the PMU registers, enables the PMU, and records the requested mode in the DSP context. [src/ggml-hexagon/ggml-hexagon.cpp:108-109]() [src/ggml-hexagon/htp/htp-ops.h:193-198]() [src/ggml-hexagon/htp/main.c:151-185]()

The host maintains a default PMU event list and names for supported power modes. The DSP interface also exposes ETM control through `htp_iface_etm`, which invokes the HAP user ETM enable/disable functions and reports API errors. [src/ggml-hexagon/ggml-hexagon.cpp:113-145]() [src/ggml-hexagon/ggml-hexagon.cpp:158-161]() [src/ggml-hexagon/htp/main.c:134-149]()

Sources: [src/ggml-hexagon/ggml-hexagon.cpp:108-109](), [src/ggml-hexagon/ggml-hexagon.cpp:113-161](), [src/ggml-hexagon/htp/htp-ops.h:193-198](), [src/ggml-hexagon/htp/main.c:134-185]()

## Operation and type reference

| Area | Visible identifiers | Notes |
|---|---|---|
| Matrix multiply | `HTP_OP_MUL_MAT`, `HTP_OP_MUL_MAT_ID`, `op_matmul`, `op_matmul_id` | Matrix operation codes and handler declarations are present. [src/ggml-hexagon/htp/htp-ops.h:57-60]() [src/ggml-hexagon/htp/htp-ctx.h:147-150]() |
| Attention | `HTP_OP_FLASH_ATTN_EXT`, `op_flash_attn_ext` | Extended flash-attention operation and handler declaration. [src/ggml-hexagon/htp/htp-ops.h:79-83]() [src/ggml-hexagon/htp/htp-ctx.h:159-160]() |
| Rotary embeddings | `HTP_OP_ROPE`, `op_rope` | Operation code and handler declaration. [src/ggml-hexagon/htp/htp-ops.h:79-82]() [src/ggml-hexagon/htp/htp-ctx.h:159-160]() |
| Copy and concat | `HTP_OP_CPY`, `HTP_OP_CPY_FENCE`, `HTP_OP_CONCAT`, `op_cpy`, `op_concat` | Copy and concat operation identifiers and declarations. [src/ggml-hexagon/htp/htp-ops.h:83-108]() [src/ggml-hexagon/htp/htp-ctx.h:161-171]() |
| SSM and im2col | `HTP_OP_SSM_CONV`, `HTP_OP_IM2COL`, `op_ssm_conv`, `op_im2col` | Identifiers and declarations; implementation bodies are not included in the supplied excerpts. [src/ggml-hexagon/htp/htp-ops.h:92-109]() [src/ggml-hexagon/htp/htp-ctx.h:165-176]() |
| Tensor representations | `HTP_TYPE_F32`, `HTP_TYPE_F16`, `HTP_TYPE_Q4_0`, `HTP_TYPE_Q8_0`, tiled types | HTP types include GGML-aligned values and internal tiled formats. [src/ggml-hexagon/htp/htp-ops.h:16-42]() |

Sources: [src/ggml-hexagon/htp/htp-ops.h:16-42](), [src/ggml-hexagon/htp/htp-ops.h:51-123](), [src/ggml-hexagon/htp/htp-ctx.h:147-180]()

---

# Page: Additional Backends

# Additional Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/common-ggml.cpp](examples/common-ggml.cpp)
- [examples/common-ggml.h](examples/common-ggml.h)
- [include/ggml-metal.h](include/ggml-metal.h)
- [include/ggml-zdnn.h](include/ggml-zdnn.h)
- [include/ggml-zendnn.h](include/ggml-zendnn.h)
- [scripts/sync-llama-am.sh](scripts/sync-llama-am.sh)
- [scripts/sync-llama.last](scripts/sync-llama.last)
- [scripts/sync-llama.sh](scripts/sync-llama.sh)
- [scripts/sync-whisper-am.sh](scripts/sync-whisper-am.sh)
- [scripts/sync-whisper.last](scripts/sync-whisper.last)
- [scripts/sync-whisper.sh](scripts/sync-whisper.sh)
- [src/ggml-blas/CMakeLists.txt](src/ggml-blas/CMakeLists.txt)
- [src/ggml-blas/ggml-blas.cpp](src/ggml-blas/ggml-blas.cpp)
- [src/ggml-openvino/ggml-decoder.cpp](src/ggml-openvino/ggml-decoder.cpp)
- [src/ggml-openvino/ggml-decoder.h](src/ggml-openvino/ggml-decoder.h)
- [src/ggml-openvino/ggml-openvino-extra.cpp](src/ggml-openvino/ggml-openvino-extra.cpp)
- [src/ggml-openvino/ggml-openvino.cpp](src/ggml-openvino/ggml-openvino.cpp)
- [src/ggml-openvino/openvino/op/get_rows.cpp](src/ggml-openvino/openvino/op/get_rows.cpp)
- [src/ggml-openvino/openvino/op/reshape.cpp](src/ggml-openvino/openvino/op/reshape.cpp)
- [src/ggml-openvino/openvino/op/rope.cpp](src/ggml-openvino/openvino/op/rope.cpp)
- [src/ggml-openvino/openvino/op_table.cpp](src/ggml-openvino/openvino/op_table.cpp)
- [src/ggml-openvino/openvino/op_table.h](src/ggml-openvino/openvino/op_table.h)
- [src/ggml-openvino/openvino/translate_session.cpp](src/ggml-openvino/openvino/translate_session.cpp)
- [src/ggml-openvino/openvino/utils.cpp](src/ggml-openvino/openvino/utils.cpp)
- [src/ggml-openvino/openvino/utils.h](src/ggml-openvino/openvino/utils.h)
- [src/ggml-openvino/utils.cpp](src/ggml-openvino/utils.cpp)
- [src/ggml-openvino/utils.h](src/ggml-openvino/utils.h)
- [src/ggml-rpc/CMakeLists.txt](src/ggml-rpc/CMakeLists.txt)
- [src/ggml-rpc/log.cpp](src/ggml-rpc/log.cpp)
- [src/ggml-rpc/log.h](src/ggml-rpc/log.h)
- [src/ggml-rpc/transport-apple.cpp](src/ggml-rpc/transport-apple.cpp)
- [src/ggml-rpc/transport-apple.h](src/ggml-rpc/transport-apple.h)
- [src/ggml-rpc/transport.cpp](src/ggml-rpc/transport.cpp)
- [src/ggml-rpc/transport.h](src/ggml-rpc/transport.h)
- [src/ggml-webgpu/CMakeLists.txt](src/ggml-webgpu/CMakeLists.txt)
- [src/ggml-webgpu/ggml-webgpu-shader-lib.hpp](src/ggml-webgpu/ggml-webgpu-shader-lib.hpp)
- [src/ggml-webgpu/ggml-webgpu.cpp](src/ggml-webgpu/ggml-webgpu.cpp)
- [src/ggml-webgpu/pre_wgsl.hpp](src/ggml-webgpu/pre_wgsl.hpp)
- [src/ggml-webgpu/wgsl-shaders/binary.wgsl](src/ggml-webgpu/wgsl-shaders/binary.wgsl)
- [src/ggml-webgpu/wgsl-shaders/common_decls.tmpl](src/ggml-webgpu/wgsl-shaders/common_decls.tmpl)
- [src/ggml-webgpu/wgsl-shaders/concat.wgsl](src/ggml-webgpu/wgsl-shaders/concat.wgsl)
- [src/ggml-webgpu/wgsl-shaders/conv2d.wgsl](src/ggml-webgpu/wgsl-shaders/conv2d.wgsl)
- [src/ggml-webgpu/wgsl-shaders/conv2d_dw.wgsl](src/ggml-webgpu/wgsl-shaders/conv2d_dw.wgsl)
- [src/ggml-webgpu/wgsl-shaders/cpy.wgsl](src/ggml-webgpu/wgsl-shaders/cpy.wgsl)
- [src/ggml-webgpu/wgsl-shaders/cumsum.wgsl](src/ggml-webgpu/wgsl-shaders/cumsum.wgsl)
- [src/ggml-webgpu/wgsl-shaders/embed_wgsl.py](src/ggml-webgpu/wgsl-shaders/embed_wgsl.py)
- [src/ggml-webgpu/wgsl-shaders/flash_attn.wgsl](src/ggml-webgpu/wgsl-shaders/flash_attn.wgsl)
- [src/ggml-webgpu/wgsl-shaders/flash_attn_decls.tmpl](src/ggml-webgpu/wgsl-shaders/flash_attn_decls.tmpl)
- [src/ggml-webgpu/wgsl-shaders/flash_attn_staging.tmpl](src/ggml-webgpu/wgsl-shaders/flash_attn_staging.tmpl)
- [src/ggml-webgpu/wgsl-shaders/flash_attn_tile.wgsl](src/ggml-webgpu/wgsl-shaders/flash_attn_tile.wgsl)
- [src/ggml-webgpu/wgsl-shaders/flash_attn_vec_blk.wgsl](src/ggml-webgpu/wgsl-shaders/flash_attn_vec_blk.wgsl)
- [src/ggml-webgpu/wgsl-shaders/flash_attn_vec_reduce.wgsl](src/ggml-webgpu/wgsl-shaders/flash_attn_vec_reduce.wgsl)
- [src/ggml-webgpu/wgsl-shaders/flash_attn_vec_split.wgsl](src/ggml-webgpu/wgsl-shaders/flash_attn_vec_split.wgsl)
- [src/ggml-webgpu/wgsl-shaders/get_rows.wgsl](src/ggml-webgpu/wgsl-shaders/get_rows.wgsl)
- [src/ggml-webgpu/wgsl-shaders/glu.wgsl](src/ggml-webgpu/wgsl-shaders/glu.wgsl)
- [src/ggml-webgpu/wgsl-shaders/memset.wgsl](src/ggml-webgpu/wgsl-shaders/memset.wgsl)
- [src/ggml-webgpu/wgsl-shaders/mul_mat_decls.tmpl](src/ggml-webgpu/wgsl-shaders/mul_mat_decls.tmpl)
- [src/ggml-webgpu/wgsl-shaders/mul_mat_id.wgsl](src/ggml-webgpu/wgsl-shaders/mul_mat_id.wgsl)
- [src/ggml-webgpu/wgsl-shaders/mul_mat_id_gather.wgsl](src/ggml-webgpu/wgsl-shaders/mul_mat_id_gather.wgsl)
- [src/ggml-webgpu/wgsl-shaders/mul_mat_id_vec.wgsl](src/ggml-webgpu/wgsl-shaders/mul_mat_id_vec.wgsl)
- [src/ggml-webgpu/wgsl-shaders/mul_mat_reg_tile.wgsl](src/ggml-webgpu/wgsl-shaders/mul_mat_reg_tile.wgsl)
- [src/ggml-webgpu/wgsl-shaders/mul_mat_subgroup_matrix.wgsl](src/ggml-webgpu/wgsl-shaders/mul_mat_subgroup_matrix.wgsl)
- [src/ggml-webgpu/wgsl-shaders/mul_mat_vec.wgsl](src/ggml-webgpu/wgsl-shaders/mul_mat_vec.wgsl)
- [src/ggml-webgpu/wgsl-shaders/mul_mat_vec_acc.tmpl](src/ggml-webgpu/wgsl-shaders/mul_mat_vec_acc.tmpl)
- [src/ggml-webgpu/wgsl-shaders/mul_mat_vec_q_acc.tmpl](src/ggml-webgpu/wgsl-shaders/mul_mat_vec_q_acc.tmpl)
- [src/ggml-webgpu/wgsl-shaders/pad.wgsl](src/ggml-webgpu/wgsl-shaders/pad.wgsl)
- [src/ggml-webgpu/wgsl-shaders/quant_inner_loops.tmpl](src/ggml-webgpu/wgsl-shaders/quant_inner_loops.tmpl)
- [src/ggml-webgpu/wgsl-shaders/quantize_q8.wgsl](src/ggml-webgpu/wgsl-shaders/quantize_q8.wgsl)
- [src/ggml-webgpu/wgsl-shaders/repeat.wgsl](src/ggml-webgpu/wgsl-shaders/repeat.wgsl)
- [src/ggml-webgpu/wgsl-shaders/rms_norm_mul.wgsl](src/ggml-webgpu/wgsl-shaders/rms_norm_mul.wgsl)
- [src/ggml-webgpu/wgsl-shaders/rope.wgsl](src/ggml-webgpu/wgsl-shaders/rope.wgsl)
- [src/ggml-webgpu/wgsl-shaders/row_norm.wgsl](src/ggml-webgpu/wgsl-shaders/row_norm.wgsl)
- [src/ggml-webgpu/wgsl-shaders/scale.wgsl](src/ggml-webgpu/wgsl-shaders/scale.wgsl)
- [src/ggml-webgpu/wgsl-shaders/set.wgsl](src/ggml-webgpu/wgsl-shaders/set.wgsl)
- [src/ggml-webgpu/wgsl-shaders/set_rows.wgsl](src/ggml-webgpu/wgsl-shaders/set_rows.wgsl)
- [src/ggml-webgpu/wgsl-shaders/set_rows_quant.wgsl](src/ggml-webgpu/wgsl-shaders/set_rows_quant.wgsl)
- [src/ggml-webgpu/wgsl-shaders/soft_max.wgsl](src/ggml-webgpu/wgsl-shaders/soft_max.wgsl)
- [src/ggml-webgpu/wgsl-shaders/solve_tri.wgsl](src/ggml-webgpu/wgsl-shaders/solve_tri.wgsl)
- [src/ggml-webgpu/wgsl-shaders/ssm_scan.wgsl](src/ggml-webgpu/wgsl-shaders/ssm_scan.wgsl)
- [src/ggml-webgpu/wgsl-shaders/sum_rows.wgsl](src/ggml-webgpu/wgsl-shaders/sum_rows.wgsl)
- [src/ggml-webgpu/wgsl-shaders/unary.wgsl](src/ggml-webgpu/wgsl-shaders/unary.wgsl)
- [src/ggml-zdnn/.gitignore](src/ggml-zdnn/.gitignore)
- [src/ggml-zdnn/common.hpp](src/ggml-zdnn/common.hpp)
- [src/ggml-zdnn/fattn.cpp](src/ggml-zdnn/fattn.cpp)
- [src/ggml-zdnn/fattn.hpp](src/ggml-zdnn/fattn.hpp)
- [src/ggml-zdnn/ggml-zdnn.cpp](src/ggml-zdnn/ggml-zdnn.cpp)
- [src/ggml-zdnn/mmf.cpp](src/ggml-zdnn/mmf.cpp)
- [src/ggml-zdnn/mmf.hpp](src/ggml-zdnn/mmf.hpp)
- [src/ggml-zdnn/mmq.cpp](src/ggml-zdnn/mmq.cpp)
- [src/ggml-zdnn/mmq.hpp](src/ggml-zdnn/mmq.hpp)
- [src/ggml-zdnn/quantize.cpp](src/ggml-zdnn/quantize.cpp)
- [src/ggml-zdnn/quantize.hpp](src/ggml-zdnn/quantize.hpp)
- [src/ggml-zdnn/scratch.cpp](src/ggml-zdnn/scratch.cpp)
- [src/ggml-zdnn/scratch.hpp](src/ggml-zdnn/scratch.hpp)
- [src/ggml-zdnn/utils.cpp](src/ggml-zdnn/utils.cpp)
- [src/ggml-zdnn/utils.hpp](src/ggml-zdnn/utils.hpp)
- [src/ggml-zendnn/CMakeLists.txt](src/ggml-zendnn/CMakeLists.txt)
- [src/ggml-zendnn/ggml-zendnn.cpp](src/ggml-zendnn/ggml-zendnn.cpp)

</details>



This page documents the specialized hardware and distributed backends in GGML that complement the primary CPU, CUDA, and Metal implementations. These backends enable execution across diverse environments, from web browsers and enterprise mainframes to distributed clusters and virtualized hardware.

---

## 1. WebGPU Backend
The WebGPU backend enables high-performance machine learning inference directly in the browser or via WASM runtimes using the `Dawn` or `Emscripten` interfaces. It leverages WGSL (WebGPU Shading Language) for cross-platform GPU acceleration.

### Implementation Details
The backend uses a "fake" base pointer system because WebGPU buffers do not expose direct memory addresses [src/ggml-webgpu/ggml-webgpu.cpp:99-106](). It manages a pool of parameter buffers to minimize allocation overhead during command submission using a slot-based `webgpu_param_arena` [src/ggml-webgpu/ggml-webgpu.cpp:120-156]().

**Key Components:**
*   **Shader Library:** Shaders are managed via `ggml_webgpu_shader_lib_context`, which handles pipeline creation for operations like `MUL_MAT`, `GET_ROWS`, and `FlashAttention` [src/ggml-webgpu/ggml-webgpu-shader-lib.hpp:76-97]().
*   **Workgroup Optimization:** The backend dynamically calculates 2D workgroup grids via `compute_2d_workgroups` to maximize GPU occupancy while staying within hardware limits [src/ggml-webgpu/ggml-webgpu.cpp:40-43]().
*   **Matrix Multiplication Templates:** Supports multiple strategies including register tiling (`mul_mat_reg_tile.wgsl`) and subgroup matrix extensions (`mul_mat_subgroup_matrix.wgsl`), with inner-loop templates in `mul_mat_decls.tmpl` [src/ggml-webgpu/wgsl-shaders/mul_mat_decls.tmpl:1-38]().

### WebGPU Execution Flow
Title: "WebGPU Command Submission Architecture"
```mermaid
graph TD
    subgraph "HostCPP [src/ggml-webgpu/ggml-webgpu.cpp]"
        A["ggml_backend_webgpu_graph_compute"] --> B["ggml_webgpu_context"]
        B --> C["webgpu_param_arena::alloc_slot"]
        C --> D["wgpu::CommandEncoder"]
    end

    subgraph "GPUWGSL [src/ggml-webgpu/wgsl-shaders/]"
        D --> E["ComputePass"]
        E --> F["mul_mat_reg_tile.wgsl"]
        E --> G["get_rows.wgsl"]
        E --> I["flash_attn.wgsl"]
    end

    F --> H["wgpu::Queue::Submit"]
    G --> H
    I --> H
```
Sources: [src/ggml-webgpu/ggml-webgpu.cpp:40-156](), [src/ggml-webgpu/ggml-webgpu-shader-lib.hpp:76-97](), [src/ggml-webgpu/wgsl-shaders/mul_mat_decls.tmpl:1-38]()

---

## 2. OpenVINO Backend
The OpenVINO backend leverages Intel's OpenVINO toolkit to run inference across Intel CPUs, integrated GPUs, and NPUs. It uses OpenVINO's `Core` and `CompiledModel` APIs to execute computation graphs.

### Buffer and Model Integration
The backend uses a hybrid approach for memory management where weight tensors are stored as pre-built `ov::op::v0::Constant` elements in `tensor->extra`, avoiding runtime copy overhead, while KV cache and compute buffers are managed via contiguous allocations or memory-mapped files (`mmap` / `VirtualAlloc`) with optional spill directories (`GGML_OPENVINO_SPILL_DIR`) [src/ggml-openvino/ggml-openvino.cpp:64-166]().

### OpenVINO Execution Mapping
Title: "OpenVINO Backend Integration Flow"
```mermaid
graph LR
    subgraph "OpenVINOBuffer [src/ggml-openvino/ggml-openvino.cpp]"
        A["ggml_backend_openvino_buffer_context"] --> B["ov::Tensor"]
        B --> C["ov::CompiledModel"]
        C --> D["ov::InferRequest"]
    end
```
Sources: [src/ggml-openvino/ggml-openvino.cpp:64-166]()

---

## 3. RPC Backend (Distributed Execution)
The RPC backend allows GGML to offload computation to remote servers over a network. It serializes tensors and computation graphs into a custom binary protocol.

### Protocol and Communication
*   **Serialization:** Local `ggml_tensor` structures are packed into `rpc_tensor` objects for transmission [src/ggml-rpc/ggml-rpc.cpp:35-52]().
*   **Command Set:** Supports a full range of backend operations defined in `rpc_cmd`, including `RPC_CMD_ALLOC_BUFFER`, `RPC_CMD_SET_TENSOR`, and `RPC_CMD_GRAPH_COMPUTE` [src/ggml-rpc/ggml-rpc.cpp:56-83]().
*   **Optimization:** To reduce bandwidth, the backend uses FNV-1a hashing to check if tensor data already exists on the remote server via `RPC_CMD_SET_TENSOR_HASH` before sending [src/ggml-rpc/ggml-rpc.cpp:117-118]().

### Distributed Topology
Title: "RPC Backend Communication Mapping"
```mermaid
graph LR
    subgraph "ClientLocal [src/ggml-rpc/ggml-rpc.cpp]"
        CA["ggml_backend_rpc_init"] -- "TCP/IP" --> CB["send_msg"]
        CB -- "rpc_msg_graph_compute" --> CC["RemoteServer"]
    end

    subgraph "ServerRemote [include/ggml-rpc.h]"
        CC --> SA["ggml_backend_rpc_start_server"]
        SA --> SB["ggml_backend_t"]
        SB --> SC["PhysicalAccelerator"]
    end
```
Sources: [src/ggml-rpc/ggml-rpc.cpp:35-118](), [include/ggml-rpc.h:20-30]()

---

## 4. IBM zDNN and AMD ZenDNN
These backends provide specialized support for enterprise CPU architectures.

### IBM zDNN
The zDNN backend provides acceleration for IBM z-series mainframes using the NNPA (Neural Network Processing Assist) facility.
*   **Tensor Integration:** Wraps tensors and validates execution viability via `ggml_zdnn_supports_op` [src/ggml-zdnn/ggml-zdnn.cpp:102-168]().
*   **Computation Dispatch:** Dispatches matrix multiplication (`GGML_OP_MUL_MAT`) and attention (`GGML_OP_FLASH_ATTN_EXT`) through `ggml_zdnn_graph_compute` [src/ggml-zdnn/ggml-zdnn.cpp:32-52]().

### AMD ZenDNN
The ZenDNN backend provides optimized kernels for AMD EPYC CPUs, focusing on utilizing AMD-specific instruction sets and library optimizations through `src/ggml-zendnn/ggml-zendnn.cpp`.
Sources: [src/ggml-zdnn/ggml-zdnn.cpp:32-168](), [src/ggml-zendnn/ggml-zendnn.cpp]()

---

## 5. Additional Acceleration Libraries

### BLAS Backend
The BLAS backend provides a generic interface to various BLAS (Basic Linear Algebra Subprograms) implementations via `src/ggml-blas/ggml-blas.cpp`.
*   **Matrix Multiplication:** Implements `ggml_backend_blas_graph_compute` which dispatches to standard BLAS routines.
*   **Type Conversion:** Tensors are converted to `F32` when necessary to meet BLAS library requirements.
Sources: [src/ggml-blas/ggml-blas.cpp]()

### VirtGPU, ExecuTorch/ET, and Hexagon
*   **VirtGPU:** Enables GPU acceleration in virtualized environments by passing through commands to the host GPU via `virglrenderer` [scripts/sync-llama-am.sh:70-87]().
*   **ExecuTorch/ET:** Integrates with PyTorch's ExecuTorch runtime for embedded inference [scripts/sync-llama-am.sh:70-87]().
*   **Hexagon / HTP:** Targets Qualcomm Snapdragon DSPs and HTP cores using host-side session orchestration and DSP-side HVX/HMX kernels [scripts/sync-llama-am.sh:70-87]().
Sources: [scripts/sync-llama-am.sh:70-87]()

---

## Summary of Backend Capabilities

| Backend | Primary Target | Key Technology | Buffer Type |
| :--- | :--- | :--- | :--- |
| **WebGPU** | Browser / WASM | WGSL / Dawn | `wgpu::Buffer` |
| **OpenVINO**| Intel Hardware | OpenVINO API | Host/Device Mem |
| **RPC** | Network Clusters | TCP/IP Sockets | `remote_ptr` |
| **zDNN** | IBM Mainframe | NNPA | `ztensor` |
| **ZenDNN** | AMD EPYC | ZenDNN Library | Host Memory |
| **BLAS** | Generic CPU | BLAS Libraries | Host Memory |
| **VirtGPU** | Virtualized GPU | `virglrenderer` | Device Memory |
| **ExecuTorch** | Embedded PyTorch | ExecuTorch Runtime | Host/Device Mem |
| **Hexagon** | Qualcomm DSP | HVX / HTP | `rpcmem` |

Sources: [src/ggml-webgpu/ggml-webgpu.cpp:120-135](), [src/ggml-openvino/ggml-openvino.cpp:64-100](), [src/ggml-rpc/ggml-rpc.cpp:35-52](), [src/ggml-zdnn/ggml-zdnn.cpp:98-100](), [src/ggml-zendnn/ggml-zendnn.cpp](), [src/ggml-blas/ggml-blas.cpp](), [scripts/sync-llama-am.sh:70-87]()

---

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/common.cmake](cmake/common.cmake)
- [include/ggml-webgpu.h](include/ggml-webgpu.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/ggml-backend-reg.cpp](src/ggml-backend-reg.cpp)
- [src/ggml-cuda/CMakeLists.txt](src/ggml-cuda/CMakeLists.txt)
- [src/ggml-hip/CMakeLists.txt](src/ggml-hip/CMakeLists.txt)
- [src/ggml-musa/CMakeLists.txt](src/ggml-musa/CMakeLists.txt)

</details>



This page provides a high-level overview of GGML's CMake-based build system, backend configuration, compilation options, and release/packaging architecture `[CMakeLists.txt:1-182]`, `[src/CMakeLists.txt:1-195]`. 

GGML uses CMake 3.14+ to support cross-platform compilation, selective hardware acceleration `[CMakeLists.txt:95-103]`, dynamic library loading `[CMakeLists.txt:86-87]`, and fine-grained CPU instruction set targeting `[CMakeLists.txt:154-181]`.

For detailed technical specifications, target hierarchies, compiler flags, and CI/release workflows, refer to the child pages:
- [CMake Structure and Backend Options](#4.1) — Detailed breakdown of CMake targets (`ggml-base`, `ggml`), backend registration helpers, CPU variant generation, and packaging.
- [Release, CI and Packaging Workflows](#4.2) — CI pipelines, release scripts, and automated validation tooling.

---

## CMake Structure and Backend Options

GGML's build configuration centers around root settings in `[CMakeLists.txt:1-182]` and target definitions in `[src/CMakeLists.txt:1-195]`. The build system manages optional hardware backends (CUDA, Metal, Vulkan, SYCL, etc.) either as statically linked components or as dynamically loaded shared modules via `GGML_BACKEND_DL` `[CMakeLists.txt:86-87]`. Build flags and architecture detection logic are handled by shared helper functions defined in `[cmake/common.cmake:1-57]`.

### Backend Registration Architecture

The backend registration mechanism initializes available hardware devices at runtime through the global registry implemented by `ggml_backend_registry` in `[src/ggml-backend-reg.cpp:115-174]`, invoking backend registration functions such as `ggml_backend_cuda_reg()` and `ggml_backend_cpu_reg()`.

Title: "Backend Registration and Initialization Flow"
```mermaid
graph TD
    User["User CMake Flag"] -- "GGML_CUDA=ON" --> CMakeOpt["add_compile_definitions(GGML_USE_CUDA)"]
    CMakeOpt -- "Compiles" --> RegCode["struct ggml_backend_registry in src/ggml-backend-reg.cpp"]
    
    subgraph "Registry Code Space"
        RegCode --> Init["ggml_backend_registry()"]
        Init -- "Calls" --> CudaReg["ggml_backend_cuda_reg()"]
        CudaReg --> Register["register_backend()"]
        Register --> Store["devices vector"]
    end
```
Sources: [CMakeLists.txt:86-103](), [src/CMakeLists.txt:1-195](), [src/ggml-backend-reg.cpp:115-174]()

For details on target definitions, helper functions like `ggml_add_backend_library`, architecture-specific flags, and packaging rules, see [CMake Structure and Backend Options](#4.1).

---

## Release, CI and Packaging Workflows

GGML relies on continuous integration (CI) pipelines, automated packaging scripts, and cross-platform verification to maintain API/ABI compatibility and robust releases across multiple target architectures. Backends like CUDA (`[src/ggml-cuda/CMakeLists.txt:130-133]()`) and HIP (`[src/ggml-hip/CMakeLists.txt:76-79]()`) utilize specialized compilation passes to package compiled libraries cleanly.

### Packaging and Distribution Overview

The build infrastructure supports integration into downstream consumers via generated CMake configuration files, `pkg-config` (`ggml.pc`), and the Swift Package Manager for Apple ecosystems.

Title: "Build Packaging and Distribution Pipeline"
```mermaid
graph LR
    subgraph "Build Outputs"
        Base["ggml-base"]
        Core["ggml"]
        Backends["ggml-cuda / ggml-metal / ggml-cpu"]
    end
    
    subgraph "Packaging Interfaces"
        Base & Core & Backends --> CMakeConfig["find_package(ggml)"]
        Base & Core & Backends --> PkgConfig["ggml.pc"]
        Base & Core & Backends --> SPM["Swift Package Manager"]
    end
```
Sources: [CMakeLists.txt:1-182](), [src/CMakeLists.txt:1-195](), [src/ggml-cuda/CMakeLists.txt:130-133]()

For details on GitHub Actions workflows, test runner scripts, and packaging tooling, see [Release, CI and Packaging Workflows](#4.2).

---

# Page: CMake Structure and Backend Options

# CMake Structure and Backend Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/common.cmake](cmake/common.cmake)
- [cmake/ggml-config.cmake.in](cmake/ggml-config.cmake.in)
- [include/ggml-cpu.h](include/ggml-cpu.h)
- [include/ggml-webgpu.h](include/ggml-webgpu.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/ggml-backend-reg.cpp](src/ggml-backend-reg.cpp)
- [src/ggml-cpu/CMakeLists.txt](src/ggml-cpu/CMakeLists.txt)
- [src/ggml-cpu/arch/arm/cpu-feats.cpp](src/ggml-cpu/arch/arm/cpu-feats.cpp)
- [src/ggml-cpu/ggml-cpu.cpp](src/ggml-cpu/ggml-cpu.cpp)
- [src/ggml-cpu/kleidiai/CMakeLists.txt](src/ggml-cpu/kleidiai/CMakeLists.txt)
- [src/ggml-cpu/kleidiai/kernels.cpp](src/ggml-cpu/kleidiai/kernels.cpp)
- [src/ggml-cpu/kleidiai/kernels.h](src/ggml-cpu/kleidiai/kernels.h)
- [src/ggml-cpu/kleidiai/kleidiai.cpp](src/ggml-cpu/kleidiai/kleidiai.cpp)
- [src/ggml-cuda/CMakeLists.txt](src/ggml-cuda/CMakeLists.txt)
- [src/ggml-feats.h](src/ggml-feats.h)
- [src/ggml-hip/CMakeLists.txt](src/ggml-hip/CMakeLists.txt)
- [src/ggml-musa/CMakeLists.txt](src/ggml-musa/CMakeLists.txt)
- [src/ggml-vulkan/CMakeLists.txt](src/ggml-vulkan/CMakeLists.txt)
- [src/ggml-vulkan/vulkan-shaders/CMakeLists.txt](src/ggml-vulkan/vulkan-shaders/CMakeLists.txt)
- [src/ggml-vulkan/vulkan-shaders/feature-tests/float_e2m1.comp](src/ggml-vulkan/vulkan-shaders/feature-tests/float_e2m1.comp)
- [src/ggml-vulkan/vulkan-shaders/feature-tests/float_e4m3.comp](src/ggml-vulkan/vulkan-shaders/feature-tests/float_e4m3.comp)

</details>



## Purpose and scope

This page details the CMake build architecture and configuration options for GGML, covering root project initialization, core library targets (`ggml-base` and `ggml`), backend registration helpers (`ggml_add_backend_library`, `ggml_add_cpu_backend_features`), CPU variant compilation, architecture flag handling, compile-time options, and package export configurations. [CMakeLists.txt:1-11]() [src/CMakeLists.txt:186-196]() [cmake/ggml-config.cmake.in:109-149]()

Sources: [CMakeLists.txt:1-11]() [src/CMakeLists.txt:186-196]() [cmake/ggml-config.cmake.in:109-149]()

## Build-system overview

The root `CMakeLists.txt` initializes the `ggml` project supporting C, CXX, and ASM languages, configures version numbers, and populates `CMAKE_MODULE_PATH` with the repository's `cmake/` folder [CMakeLists.txt:1-11](). It detects the current git commit hash and checks for uncommitted changes to construct the `GGML_BUILD_COMMIT` string [CMakeLists.txt:13-40](). Non-Xcode, non-MSVC builds default to `Release` mode when no `CMAKE_BUILD_TYPE` is provided [CMakeLists.txt:46-49]().

Platform-specific default library types are established early: WebAssembly and MinGW default to static libraries (`BUILD_SHARED_LIBS_DEFAULT` set to `OFF`), while other platforms default to shared libraries (`ON`) [CMakeLists.txt:66-76](). Dynamic backend loading is toggled via `GGML_BACKEND_DL` (requiring `BUILD_SHARED_LIBS`), and `GGML_BACKEND_DIR` specifies the runtime load path [CMakeLists.txt:85-87]() [src/CMakeLists.txt:182-184]().

### Build and target flow

**Diagram: CMake target configuration and backend integration mapping**

Sources: [CMakeLists.txt:1-11]() [CMakeLists.txt:51-87]() [src/CMakeLists.txt:186-196]() [src/ggml-cpu/CMakeLists.txt:20-27]() [src/ggml-backend-reg.cpp:28-39]() [src/ggml-backend-reg.cpp:115-173]()

```mermaid
flowchart TD
    subcode["CMake Space"]
        root["CMakeLists.txt: project(ggml)"] --> opts["BUILD_SHARED_LIBS / GGML_BACKEND_DL"]
        root --> src["src/CMakeLists.txt"]
        src --> base["ggml-base target"]
        src --> helpers["ggml_add_backend_library helper"]
        helpers --> cpu["ggml-cpu or ggml-cpu-<tag>"]
    end
    subcode2["Code Entity Space"]
        cpu --> registry["ggml_backend_registry::ggml_backend_registry()"]
        registry --> cpuReg["ggml_backend_cpu_reg()"]
        registry --> cudaReg["ggml_backend_cuda_reg()"]
    end
```

Sources: [CMakeLists.txt:1-11]() [CMakeLists.txt:51-87]() [src/CMakeLists.txt:186-196]() [src/ggml-cpu/CMakeLists.txt:20-27]() [src/ggml-backend-reg.cpp:28-39]() [src/ggml-backend-reg.cpp:115-173]()

## Core targets and backend-library helpers

The `src/CMakeLists.txt` file defines core libraries, beginning with `ggml-base`, which encapsulates public headers (`ggml.h`, `ggml-alloc.h`, `ggml-backend.h`, `ggml-cpp.h`, `ggml-opt.h`, `gguf.h`) and fundamental sources (`ggml.c`, `ggml.cpp`, `ggml-alloc.c`, `ggml-backend.cpp`) [src/CMakeLists.txt:186-196]().

Backend directories invoke custom CMake helper functions to standardize library creation:
- `ggml_add_backend_library()`: Creates shared or static backend library targets with correct symbol visibility and output properties [src/ggml-cpu/CMakeLists.txt:20-27]() [src/ggml-vulkan/CMakeLists.txt:62-76]().
- `ggml_add_cpu_backend_features(cpu_name arch)`: Compiles architecture-specific feature detection code (`cpu-feats.cpp`) as an `OBJECT` library target (`<cpu_name>-feats`), links it privately, and disables LTO (`-fno-lto`) to prevent compiler optimizations from illegally inlining target-specific instructions into the scoring routine [src/ggml-cpu/CMakeLists.txt:1-18]().

At runtime, `ggml_backend_registry` initializes and registers available backends conditional on compile-time definitions (`GGML_USE_CPU`, `GGML_USE_CUDA`, `GGML_USE_VULKAN`, etc.) [src/ggml-backend-reg.cpp:28-174]().

**Diagram: Runtime backend registration mapping to code symbols**

Sources: [src/ggml-cpu/CMakeLists.txt:1-18]() [src/ggml-backend-reg.cpp:28-39]() [src/ggml-backend-reg.cpp:115-173]()

```mermaid
flowchart LR
    subcode["Code Entity Space"]
        reg["ggml_backend_registry"] --> useCpu["GGML_USE_CPU"]
        useCpu --> cpuReg["ggml_backend_cpu_reg()"]
        reg --> useCuda["GGML_USE_CUDA"]
        useCuda --> cudaReg["ggml_backend_cuda_reg()"]
        reg --> useVk["GGML_USE_VULKAN"]
        useVk --> vkReg["ggml_backend_vk_reg()"]
    end
```

Sources: [src/ggml-cpu/CMakeLists.txt:1-18]() [src/ggml-backend-reg.cpp:28-39]() [src/ggml-backend-reg.cpp:115-173]()

## CPU backend variants and feature detection

The function `ggml_add_cpu_backend_variant_impl(tag_name)` builds CPU backend targets (either `ggml-cpu` or `ggml-cpu-${tag_name}`) [src/ggml-cpu/CMakeLists.txt:20-27](). It gathers core C/C++ sources, quantization routines (`quants.c`), weight repacking (`repack.cpp`), and platform-specific kernels (such as AMX and tiled implementations) [src/ggml-cpu/CMakeLists.txt:29-59]().

Optional dependencies and compiler definitions are conditionally linked:
- **Accelerate:** On Apple systems when `GGML_ACCELERATE` is active, it links the `Accelerate` framework and defines `GGML_USE_ACCELERATE` [src/ggml-cpu/CMakeLists.txt:64-77]().
- **OpenMP:** Links OpenMP targets when `GGML_OPENMP_ENABLED` is set [src/ggml-cpu/CMakeLists.txt:79-82]().
- **Llamafile:** Appends `ggml-cpu/llamafile/sgemm.cpp` when `GGML_LLAMAFILE` is enabled [src/ggml-cpu/CMakeLists.txt:84-90]().
- **HBM:** Requires and links the `memkind` library when `GGML_CPU_HBM` is active [src/ggml-cpu/CMakeLists.txt:92-100]().

Sources: [src/ggml-cpu/CMakeLists.txt:20-100]()

## Architecture flags and reproducible builds

Root options control native optimization via `GGML_NATIVE`, which defaults to `OFF` if cross-compiling or if `SOURCE_DATE_EPOCH` is present, and `ON` otherwise [CMakeLists.txt:105-110](). Instruction set options (`GGML_AVX`, `GGML_AVX2`, `GGML_BMI2`, etc.) inherit their default state from `INS_ENB` [CMakeLists.txt:140-149]().

For CUDA builds (`src/ggml-cuda/CMakeLists.txt`), `CMAKE_CUDA_ARCHITECTURES` defaults to specific real and virtual architectures (e.g., `75-virtual`, `80-virtual`, `86-real`, `89-real`) or `native` if supported [src/ggml-cuda/CMakeLists.txt:21-70](). The build script automatically normalizes plain `12X` architecture identifiers to architecture-specific `12Xa` equivalents for Blackwell forward compatibility [src/ggml-cuda/CMakeLists.txt:87-104]().

Sources: [CMakeLists.txt:105-110]() [CMakeLists.txt:140-149]() [src/ggml-cuda/CMakeLists.txt:21-104]()

## Compile-time options and common build controls

The build system exposes controls for static linkage (`GGML_STATIC`), Link Time Optimization (`GGML_LTO`), compiler caching (`GGML_CCACHE`), diagnostics, and sanitizers (`GGML_SANITIZE_THREAD`, `GGML_SANITIZE_ADDRESS`, `GGML_SANITIZE_UNDEFINED`) [CMakeLists.txt:121-139]() [src/CMakeLists.txt:11-26]().

| Option | Description / Build Effect |
|---|---|
| `GGML_STATIC` | Statically links libraries; adjusts search suffixes on UNIX [src/CMakeLists.txt:116-124]() |
| `GGML_LTO` | Checks IPO support via `check_ipo_supported()` and sets `CMAKE_INTERPROCEDURAL_OPTIMIZATION` [src/CMakeLists.txt:58-65]() |
| `GGML_CCACHE` | Discovers `ccache` or `sccache` and applies it as a global compilation launcher [src/CMakeLists.txt:68-89]() |
| `GGML_FATAL_WARNINGS` | Appends `-Werror` (GNU/Clang) or `/WX` (MSVC) [src/src/CMakeLists.txt:28-35]() |

Sources: [CMakeLists.txt:121-139]() [src/CMakeLists.txt:11-35]() [src/CMakeLists.txt:58-89]() [src/CMakeLists.txt:116-124]()

## Backend-specific configuration examples

### Vulkan
The Vulkan backend (`src/ggml-vulkan/CMakeLists.txt`) locates Vulkan components and `SPIRV-Headers`, runs `glslc` feature tests to verify shader extensions (e.g., `GL_KHR_cooperative_matrix`, `GL_EXT_integer_dot_product`, `GL_EXT_bfloat16`), and compiles the `ggml-vulkan` library target [src/ggml-vulkan/CMakeLists.txt:1-123]().

### HIP / ROCm
The HIP backend (`src/ggml-hip/CMakeLists.txt`) locates `hip`, `hipblas`, and `rocblas`, sets up language properties, and links `ggml-hip` against `ggml-base` and ROCm dependencies [src/ggml-hip/CMakeLists.txt:1-58]() [src/ggml-hip/CMakeLists.txt:140-144]().

Sources: [src/ggml-vulkan/CMakeLists.txt:1-123]() [src/ggml-hip/CMakeLists.txt:1-58]() [src/ggml-hip/CMakeLists.txt:140-144]()

## Exported CMake package

The package configuration template `cmake/ggml-config.cmake.in` locates required dependencies, sets up include/library directories, and generates imported targets `ggml::ggml` and `ggml::ggml-base` [cmake/ggml-config.cmake.in:5-149](). It iterates through `GGML_AVAILABLE_BACKENDS` to export backend targets and attach appropriate CPU interface link libraries [cmake/ggml-config.cmake.in:151-180]().

Sources: [cmake/ggml-config.cmake.in:5-180]()

---

# Page: Release, CI and Packaging Workflows

# Release, CI and Packaging Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/ccache-buckets/action.yml](.github/actions/ccache-buckets/action.yml)
- [.github/workflows/build-cpu.yml](.github/workflows/build-cpu.yml)
- [.github/workflows/build-self-hosted.yml](.github/workflows/build-self-hosted.yml)
- [.github/workflows/make-release.yml](.github/workflows/make-release.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.pi/gg/APPEND_SYSTEM.md](.pi/gg/APPEND_SYSTEM.md)
- [ci/run.sh](ci/run.sh)
- [requirements.txt](requirements.txt)
- [scripts/check-apiabi-compat.sh](scripts/check-apiabi-compat.sh)
- [scripts/check-release-apiabi.sh](scripts/check-release-apiabi.sh)
- [scripts/make-release-checks.sh](scripts/make-release-checks.sh)
- [scripts/make-release-desc.sh](scripts/make-release-desc.sh)
- [scripts/release.sh](scripts/release.sh)

</details>



This page documents the continuous integration (CI), release, and packaging workflows for the GGML project. It covers the GitHub Actions workflows, the `ci/run.sh` script used for local and CI builds, release preparation scripts, API/ABI compatibility checks, and the use of self-hosted build runners.

## Continuous Integration Workflows

GGML utilizes GitHub Actions for its CI/CD pipelines. These workflows are defined in the `.github/workflows/` directory. The primary CI workflows ensure that code changes do not introduce regressions and that the project builds correctly across various platforms and configurations.

### `build-cpu.yml` Workflow

The `build-cpu.yml` workflow [`.github/workflows/build-cpu.yml`]() focuses on CPU-only builds across different architectures and performance configurations. It is triggered on `push` and `pull_request` events to the `master` branch, specifically when relevant source files are modified [`.github/workflows/build-cpu.yml:3-29`]().

This workflow defines several jobs, each targeting a specific CPU configuration:
*   `x64-cpu-low-perf`: Runs on `ubuntu-22.04` with `GG_BUILD_LOW_PERF=1` [`.github/workflows/build-cpu.yml:38-61`]().
*   `arm64-cpu-low-perf`: Runs on a self-hosted `ubuntu-22.04-arm` runner with `GG_BUILD_LOW_PERF=1` [`.github/workflows/build-cpu.yml:63-86`]().
*   `x64-cpu-high-perf`: Runs on `ubuntu-22.04` without `GG_BUILD_LOW_PERF` [`.github/workflows/build-cpu.yml:88-111`]().
*   `arm64-cpu-high-perf`: Runs on `ubuntu-22.04-arm` with specific flags like `GG_BUILD_NO_SVE=1` and `GG_BUILD_NO_BF16=1` [`.github/workflows/build-cpu.yml:113-136`]().
*   `arm64-cpu-high-perf-sve`: Runs on `ubuntu-22.04-arm` specifically testing SVE capabilities [`.github/workflows/build-cpu.yml:138-161`]().

Each job performs the following steps:
1.  **Clone**: Checks out the repository [`.github/workflows/build-cpu.yml:43-44`]().
2.  **ccache**: Utilizes `ggml-org/ccache-action` for caching build artifacts [`.github/workflows/build-cpu.yml:46-50`]().
3.  **Dependencies**: Installs necessary system packages like `build-essential` and `libcurl4-openssl-dev` [`.github/workflows/build-cpu.yml:52-56`]().
4.  **Test**: Executes the `ci/run.sh` script with specific environment variables [`.github/workflows/build-cpu.yml:58-61`]().

Sources:
* [.github/workflows/build-cpu.yml]()

### Self-Hosted Build Runners (`build-self-hosted.yml`)

The `build-self-hosted.yml` workflow [`.github/workflows/build-self-hosted.yml`]() executes heavy-duty or specialized hardware checks on self-hosted infrastructure. Triggered on pushes and pull requests to `master` [`.github/workflows/build-self-hosted.yml:3-30`](), it defines matrix jobs such as:
*   `x64-nvidia-cuda`: Runs on `"hf-jobs-t4-small:cuda13"` utilizing NVIDIA T4 GPUs with `GG_BUILD_CUDA=1` [`.github/workflows/build-self-hosted.yml:40-71`](). It integrates ccache buckets via `.github/actions/ccache-buckets` [`.github/workflows/build-self-hosted.yml:59-65`].
*   `x64-nvidia-vulkan-cm` and `x64-nvidia-vulkan-cm2`: Runs on self-hosted Linux X64 nodes with NVIDIA and Vulkan cooperative matrix extensions (`GG_BUILD_VULKAN=1`) [`.github/workflows/build-self-hosted.yml:84-172`]().
*   `mac-metal` and `mac-vulkan`: Runs on self-hosted Apple Silicon ARM64 macOS runners [`.github/workflows/build-self-hosted.yml:188-214`]().
*   `amd-vulkan`: Runs on specialized AMD GPU nodes (e.g. `gfx1201`) inside an Ubuntu container [`.github/workflows/build-self-hosted.yml:215-226`]().

Sources:
* [.github/workflows/build-self-hosted.yml]()

### `ci/run.sh` Script

The `ci/run.sh` script [ci/run.sh]() is a central component for building and testing GGML, used both in CI workflows and for local development. It orchestrates CMake configuration, compilation, and execution of tests and examples.

**Usage**:
`bash ./ci/run.sh <output-dir> <mnt-dir>` [ci/run.sh:18-20]()

**Environment Variables for Configuration**:
*   `GG_BUILD_METAL`: Enables Metal backend [ci/run.sh:39-41]().
*   `GG_BUILD_CUDA`: Enables CUDA backend. Automatically detects CUDA architecture via `nvidia-smi` or falls back to default architectures [ci/run.sh:43-58]().
*   `GG_BUILD_ROCM`: Enables HIP/ROCm backend. Requires `GG_BUILD_AMDGPU_TARGETS` [ci/run.sh:60-68]().
*   `GG_BUILD_SYCL`: Enables SYCL backend. Requires `ONEAPI_ROOT` and configures Intel compilers (`icx`, `icpx`) [ci/run.sh:70-83]().
*   `GG_BUILD_VULKAN`: Enables Vulkan backend [ci/run.sh:85-93]().
*   `GG_BUILD_WEBGPU`: Enables WebGPU backend [ci/run.sh:95-97]().
*   `GG_BUILD_MUSA`: Enables MUSA backend [ci/run.sh:99-103]().
*   `GG_BUILD_NO_SVE`: Disables SVE for ARM [ci/run.sh:105-108]().

**Execution Flow and Core Functions**:
1.  **Setup & Cleanup**: Creates directories and clears old logs [ci/run.sh:22-30]().
2.  **Helper Functions**:
    *   `gg_wget`: Downloads files conditionally using `wget -nv -N` [ci/run.sh:113-126]().
    *   `gg_printf`: Appends logs into `$OUT/README.md` [ci/run.sh:128-130]().
    *   `gg_run`: Executes specific CI routines wrapped with pipefail and status tracking [ci/run.sh:132-148]().
3.  **CI Stages**:
    *   `gg_run_ctest_debug`: Configures CMake in `Debug` mode and runs `ctest` excluding `test-opt` and `test-backend-ops` [ci/run.sh:154-178]().
    *   `gg_run_ctest_release`: Configures CMake in `Release` mode and runs all `ctest` targets [ci/run.sh:182-209]().
    *   `gg_run_gpt_2`: Downloads GPT-2 model weights and runs `gpt-2-backend`, `gpt-2-sched`, and `gpt-2-batched` [ci/run.sh:211-239]().

Sources:
* [ci/run.sh]()

```mermaid
title "CI Execution Pipeline mapping to ci/run.sh and Workflow Entities"
graph TD
    Workflow[".github/workflows/build-cpu.yml or build-self-hosted.yml"] -->|Invokes| RunScript["ci/run.sh"]
    RunScript --> SetupDirs["Directories Setup: mkdir -p $OUT $MNT"]
    RunScript --> CMakeConfig["Configure CMake: CMAKE_EXTRA flags"]
    
    CMakeConfig --> StageDebug["gg_run_ctest_debug()"]
    CMakeConfig --> StageRelease["gg_run_ctest_release()"]
    CMakeConfig --> StageModel["gg_run_gpt_2()"]

    StageDebug --> CTestExec["ctest --output-on-failure"]
    StageRelease --> CTestReleaseExec["ctest --output-on-failure"]
    StageModel --> GPT2Exec["bin/gpt-2-backend & bin/gpt-2-sched"]

    subgraph "Code Entity Space"
        RunScript
        StageDebug
        StageRelease
        StageModel
    end

    Sources: ci/run.sh, .github/workflows/build-cpu.yml
```

### `release.yml` Workflow

The `release.yml` workflow [`.github/workflows/release.yml`]() builds and tests GGML across standard operating systems and library types (shared/static).

**Jobs**:
*   Matrix strategy over `os` (`ubuntu-latest`, `macos-latest`, `windows-latest`) and `libraries` (`shared`, `static`) [`.github/workflows/release.yml:36-41`].
*   Configures CMake with Ninja/Clang on Unix and MSBuild on Windows, explicitly setting `BUILD_SHARED_LIBS=OFF/ON` and disabling Metal [`.github/workflows/release.yml:61-68`]().
*   Runs `ctest`, installs the build, and executes an integration test via `examples/test-cmake` [`.github/workflows/release.yml:74-86`]().

Sources:
* [.github/workflows/release.yml]()

---

## Release Workflows

The release process is governed by helper scripts and manual workflow dispatch events.

### Release Preparation (`scripts/release.sh`)

The `scripts/release.sh` script [scripts/release.sh]() automates version bumping for release candidates.

**Workflow**:
1.  **Validation**: Ensures execution from root, verifies clean git state, and confirms branch is `master` and up to date with remote [scripts/release.sh:25-95]().
2.  **Version Update**: Extracts major, minor, and patch variables from `CMakeLists.txt`, calculates new version based on argument (`major`, `minor`, `patch`), and updates `CMakeLists.txt` [scripts/release.sh:110-162]().
3.  **Branching**: Creates release candidate branch `ggml-rc-v<NEW_VERSION>` and commits the version bump [scripts/release.sh:137-171]().

Sources:
* [scripts/release.sh]()

### Release Finalization (`make-release.yml`)

The `make-release.yml` workflow [`.github/workflows/make-release.yml`]() is a manual workflow (`workflow_dispatch`) that finalizes releases.

**Workflow Steps**:
1.  **Checkout & Tooling**: Checks out repository at the target commit and installs API/ABI compliance tools [`.github/workflows/make-release.yml:38-47`]().
2.  **Pre-Release Checks**: Runs `scripts/make-release-checks.sh` [`.github/workflows/make-release.yml:49-57`]().
3.  **Tagging & Release**: Creates an annotated Git tag, pushes to remote, generates changelog via `scripts/make-release-desc.sh`, and creates a GitHub Release using `ggml-org/action-create-release@v1` [`.github/workflows/make-release.yml:67-104`]().

Sources:
* [.github/workflows/make-release.yml]()
* [scripts/make-release-checks.sh]()
* [scripts/make-release-desc.sh]()

---

## API/ABI Compatibility Checks

API and ABI stability are validated prior to releases.

### `check-release-apiabi.sh` and `check-apiabi-compat.sh`

The `scripts/check-release-apiabi.sh` script [scripts/check-release-apiabi.sh]() coordinates worktrees, builds old and new versions, and calls `scripts/check-apiabi-compat.sh` [scripts/check-apiabi-compat.sh]() to check compatibility.

**Mechanism**:
*   `abi-compliance-checker` analyzes C/C++ header files for API compatibility [scripts/check-apiabi-compat.sh:158-183]().
*   `abidw` / `abidiff` parses shared library ELF binaries (`libggml.so`, `libggml-base.so`) to verify ABI consistency [scripts/check-apiabi-compat.sh:185-220]().

```mermaid
title "API/ABI Compatibility Check Data Flow and Script Architecture"
graph TD
    MakeRelease["Make Release Workflow: make-release.yml"] --> CheckScript["scripts/make-release-checks.sh"]
    CheckScript --> APIABIScript["scripts/check-release-apiabi.sh"]

    APIABIScript --> WorktreeCreation["git worktree add (Previous Tag)"]
    WorktreeCreation --> BuildOld["cmake build (Old Version)"]
    APIABIScript --> BuildNew["cmake build (New Version)"]

    BuildOld --> CompatScriptGen1["scripts/check-apiabi-compat.sh --generate Old"]
    BuildNew --> CompatScriptGen2["scripts/check-apiabi-compat.sh --generate New"]

    CompatScriptGen1 --> ACC["abi-compliance-checker (API Dumps)"]
    CompatScriptGen1 --> ABIDW["abidw (ABI Dumps)"]

    CompatScriptGen2 --> ACC
    CompatScriptGen2 --> ABIDW

    ACC --> CompatCheck["scripts/check-apiabi-compat.sh --check"]
    ABIDW --> CompatCheck

    CompatCheck --> ResultDecision{Backward Compatible?}
    ResultDecision -- Yes --> Pass[Exit 0: Proceed with Release]
    ResultDecision -- No --> Fail[Exit 1: Abort Release / Report Error]

    subgraph "Code Entity Space"
        APIABIScript
        CompatScriptGen1["check-apiabi-compat.sh"]
        ACC
        ABIDW
    end

    Sources: scripts/check-release-apiabi.sh, scripts/check-apiabi-compat.sh
```

Sources:
* [scripts/check-release-apiabi.sh]()
* [scripts/check-apiabi-compat.sh]()

---

# Page: Examples and Applications

# Examples and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmake/GitVars.cmake](cmake/GitVars.cmake)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/gpt-2/README.md](examples/gpt-2/README.md)
- [examples/gpt-2/download-ggml-model.sh](examples/gpt-2/download-ggml-model.sh)
- [examples/gpt-j/README.md](examples/gpt-j/README.md)
- [examples/gpt-j/download-ggml-model.sh](examples/gpt-j/download-ggml-model.sh)
- [examples/magika/README.md](examples/magika/README.md)
- [examples/sam/README.md](examples/sam/README.md)
- [examples/sam/convert-pth-to-ggml.py](examples/sam/convert-pth-to-ggml.py)
- [examples/sam/example.jpg](examples/sam/example.jpg)

</details>



## Purpose and Scope

This page provides a high-level overview of the example applications, shared utilities, and language bindings built on top of the GGML library. These applications demonstrate how to construct computation graphs, manage memory, handle quantization, and interface with hardware backends using the core GGML API. 

Because this is a parent page, deep technical dives into individual applications and binding implementations are delegated to child pages. For exhaustive documentation on specific applications, model conversion scripts, and shared utilities in `examples/common`, see [Example Applications](#5.1). For details on the CFFI-based Python interface, tensor utilities, and stub generation, see [Python Bindings](#5.2).

Sources: [examples/CMakeLists.txt:1-34](), [README.md:28-39]()

## Application Architecture and Code Mapping

The example applications cleanly separate model definition (such as hyperparameter configuration and tensor weight mapping) from runtime execution (backend allocation and graph scheduling). 

### Natural Language Space to Code Entity Space: Configuration

The following diagram bridges high-level natural language concepts regarding application setup and configuration to the specific structures and functions defined in the codebase.

```mermaid
graph TB
    title "Natural Language Space to Code Entity Space: Configuration"
    subgraph "Natural_Language_Space"
        CLI["Command Line Arguments"]
        ParamsConfig["Model Hyperparameters"]
        Tokenizer["Vocabulary & Tokenization"]
    end

    subgraph "Code_Entity_Space"
        StructParams["struct gpt_params\nexamples/common.h"]
        FuncParse["gpt_params_parse()\nexamples/common.cpp"]
        StructHParams["struct gpt2_hparams / gptj_hparams\nexamples/gpt-2/main.cpp"]
        StructVocab["struct gpt_vocab\nexamples/common.h"]
    end

    CLI --> FuncParse
    FuncParse --> StructParams
    ParamsConfig --> StructHParams
    Tokenizer --> StructVocab
```
Sources: [examples/common.h:18-91](), [examples/common.cpp:24-88]()

### Natural Language Space to Code Entity Space: Execution Pipeline

This diagram maps high-level operations like model loading, memory graph allocation, and inference execution to their underlying GGML runtime entities.

```mermaid
graph TB
    title "Natural Language Space to Code Entity Space: Execution Pipeline"
    subgraph "Natural_Language_Space"
        ModelLoad["Model Weight Loading"]
        GraphAlloc["Memory Allocation & Reuse"]
        InferenceExec["Computation & Token Prediction"]
    end

    subgraph "Code_Entity_Space"
        FuncLoad["gpt2_model_load()\nexamples/gpt-2/main.cpp"]
        StructCGraph["struct ggml_cgraph\ninclude/ggml.h"]
        AllocGraph["ggml_gallocr_alloc_graph()\nsrc/ggml-alloc.c"]
        SchedCompute["ggml_backend_sched_graph_compute()\nsrc/ggml-backend.c"]
    end

    ModelLoad --> FuncLoad
    GraphAlloc --> StructCGraph
    GraphAlloc --> AllocGraph
    InferenceExec --> SchedCompute
```
Sources: [include/ggml.h:1-50](), [src/ggml-backend.c:1-50](), [examples/gpt-2/README.md:147-152]()

## Overview of Example Applications

The repository includes standalone reference implementations for various machine learning workloads. These include transformer language models, vision networks, and object detection pipelines.

```mermaid
graph LR
    title "Example Applications Ecosystem"
    subgraph "Example_Applications"
        GPT2["GPT-2 / Cerebras-GPT"]
        GPTJ["GPT-J 6B"]
        MNIST["MNIST Train/Eval"]
        SAM["Segment Anything Model"]
        YOLO["YOLO Object Detection"]
        Magika["Magika File Detection"]
        Simple["Simple Backend Demo"]
    end

    subgraph "Shared_Infrastructure"
        Common["examples/common"]
        Backend["ggml-backend"]
    end

    GPT2 --> Common
    GPTJ --> Common
    MNIST --> Common
    SAM --> Common
    YOLO --> Common
    Magika --> Common
    Simple --> Backend
```
Sources: [examples/CMakeLists.txt:21-30](), [examples/common.h:1-131]()

For full technical descriptions of model architectures, download workflows, conversion scripts, and execution instructions for each application, see [Example Applications](#5.1).

Sources: [examples/CMakeLists.txt:14-34](), [examples/gpt-2/README.md:1-50]()

## Common Utilities and Shared Infrastructure

Applications rely heavily on shared helper code located in `examples/common`. This directory contains utilities that abstract repetitive initialization boilerplate across different applications.

| Utility Module | Primary Responsibilities |
| :--- | :--- |
| `common.cpp` / `common.h` | Command-line argument parsing (`gpt_params`), vocabulary management, text tokenization, and audio WAV file writing. [examples/common.h:18-216]() |
| `common-ggml.cpp` / `common-ggml.h` | Shared model quantization pipelines (`ggml_common_quantize_0`) and weight serialization routines. [examples/common-ggml.h:1-18]() |

For detailed breakdowns of helper functions, audio buffer management, and quantization pipelines, see [Example Applications](#5.1).

Sources: [examples/CMakeLists.txt:14-20](), [examples/common.h:1-216](), [examples/common-ggml.h:1-18]()

## Python Bindings

For users wishing to interact with GGML from Python, lightweight bindings are provided under `examples/python`. These bindings leverage CFFI to interface directly with `ggml.h` without heavy compilation overhead.

*   **Low-Level Interface**: `examples/python/ggml/cffi.py` wraps core types and functions.
*   **NumPy Integration**: `examples/python/ggml/utils.py` handles conversion between GGML tensor memory buffers and NumPy arrays.
*   **Type Stubs**: `examples/python/ggml/__init__.pyi` ensures IDE type checking and autocomplete support.

For complete documentation on stub generation, `regenerate.py`, tensor manipulation utilities, and quantization examples using Python, see [Python Bindings](#5.2).

Sources: [examples/python/ggml/cffi.py](), [examples/python/ggml/utils.py](), [examples/python/ggml/__init__.pyi]()

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/common.cpp](examples/common.cpp)
- [examples/common.h](examples/common.h)
- [examples/gpt-2/CMakeLists.txt](examples/gpt-2/CMakeLists.txt)
- [examples/gpt-2/convert-cerebras-to-ggml.py](examples/gpt-2/convert-cerebras-to-ggml.py)
- [examples/gpt-2/convert-ckpt-to-ggml.py](examples/gpt-2/convert-ckpt-to-ggml.py)
- [examples/gpt-2/convert-h5-to-ggml.py](examples/gpt-2/convert-h5-to-ggml.py)
- [examples/gpt-2/main-alloc.cpp](examples/gpt-2/main-alloc.cpp)
- [examples/gpt-2/main-backend.cpp](examples/gpt-2/main-backend.cpp)
- [examples/gpt-2/main-batched.cpp](examples/gpt-2/main-batched.cpp)
- [examples/gpt-2/main-ctx.cpp](examples/gpt-2/main-ctx.cpp)
- [examples/gpt-2/main-sched.cpp](examples/gpt-2/main-sched.cpp)
- [examples/gpt-2/quantize.cpp](examples/gpt-2/quantize.cpp)
- [examples/gpt-j/CMakeLists.txt](examples/gpt-j/CMakeLists.txt)
- [examples/gpt-j/convert-h5-to-ggml.py](examples/gpt-j/convert-h5-to-ggml.py)
- [examples/gpt-j/main.cpp](examples/gpt-j/main.cpp)
- [examples/gpt-j/quantize.cpp](examples/gpt-j/quantize.cpp)
- [examples/mnist/CMakeLists.txt](examples/mnist/CMakeLists.txt)
- [examples/mnist/README.md](examples/mnist/README.md)
- [examples/mnist/mnist-common.cpp](examples/mnist/mnist-common.cpp)
- [examples/mnist/mnist-common.h](examples/mnist/mnist-common.h)
- [examples/mnist/mnist-eval.cpp](examples/mnist/mnist-eval.cpp)
- [examples/mnist/mnist-train.cpp](examples/mnist/mnist-train.cpp)
- [examples/mnist/server.py](examples/mnist/server.py)
- [examples/simple/README.md](examples/simple/README.md)
- [examples/simple/simple-backend.cpp](examples/simple/simple-backend.cpp)
- [examples/simple/simple-ctx.cpp](examples/simple/simple-ctx.cpp)
- [src/ggml-cuda/argmax.cu](src/ggml-cuda/argmax.cu)
- [src/ggml-cuda/argmax.cuh](src/ggml-cuda/argmax.cuh)
- [src/ggml-cuda/count-equal.cuh](src/ggml-cuda/count-equal.cuh)
- [tests/test-conv-transpose-1d.cpp](tests/test-conv-transpose-1d.cpp)
- [tests/test-conv1d.cpp](tests/test-conv1d.cpp)
- [tests/test-conv2d.cpp](tests/test-conv2d.cpp)

</details>



## Purpose and Scope

This page documents the example applications included in the GGML repository, their architecture, common utilities for application development, and practical integration patterns. For core tensor operations and computation graphs, see **2.1. Tensor Operations and Computation Graphs**. For backend initialization, see **2.4. Backend Interface and Abstraction**.

Sources: [examples/common.h:1-216](), [examples/simple/simple-backend.cpp:1-153]()

## Example Application Architecture

Example applications isolate model structure definition from backend execution and scheduling. They leverage shared CLI argument parsing, tokenization, and quantization primitives from `examples/common.h` and `examples/common.cpp`.

### Application to Code Entity Mapping

The following diagram bridges high-level application concepts to specific code entities within the example directories.

```mermaid
graph TB
    subgraph "Application_Space"
        CLI["CLI Argument Handling"]
        ModelDef["Model Definition"]
        Inference["Inference Loop"]
    end

    subgraph "Code_Entity_Space_common"
        Params["gpt_params struct<br/>examples/common.h"]
        ParseFunc["gpt_params_parse()<br/>examples/common.cpp"]
        Vocab["gpt_vocab struct<br/>examples/common.h"]
    end

    subgraph "Code_Entity_Space_Model_Implementation"
        HParams["gpt2_hparams / gptj_hparams<br/>examples/gpt-2/main-batched.cpp"]
        Layer["gpt2_layer / gptj_layer<br/>examples/gpt-j/main.cpp"]
        LoadFunc["gpt2_model_load() / gptj_model_load()<br/>examples/gpt-j/main.cpp"]
    end

    CLI --> ParseFunc
    ParseFunc --> Params
    ModelDef --> HParams
    ModelDef --> Layer
    Inference --> Vocab
    Inference --> LoadFunc
```
Sources: [examples/common.h:18-70](), [examples/common.cpp:24-88](), [examples/gpt-j/main.cpp:22-74](), [examples/gpt-2/main-batched.cpp:44-127]()

### Data Flow and Integration

```mermaid
graph TB
    subgraph "Example_Applications"
        GPT2["gpt-2 variants<br/>examples/gpt-2"]
        GPTJ["gpt-j<br/>examples/gpt-j"]
        MNIST["mnist<br/>examples/mnist"]
        SAM["sam<br/>examples/sam"]
        YOLO["yolo<br/>examples/yolo"]
        MAGIKA["magika<br/>examples/magika"]
        SIMPLE["simple<br/>examples/simple"]
    end
    
    subgraph "Common_Utilities"
        COMMON["common.cpp/h<br/>gpt_params_parse"]
    end
    
    subgraph "GGML_Core"
        API["ggml.h<br/>ggml_tensor<br/>ggml_cgraph"]
        BACKEND["ggml-backend.h<br/>ggml_backend_t"]
    end
    
    GPT2 --> COMMON
    GPTJ --> COMMON
    MNIST --> COMMON
    SAM --> COMMON
    YOLO --> COMMON
    MAGIKA --> COMMON
    SIMPLE --> COMMON
    
    COMMON --> API
    API --> BACKEND
```
Sources: [examples/common.h:1-131](), [examples/gpt-j/main.cpp:1-74](), [examples/simple/simple-backend.cpp:1-65]()

## Available Examples

### GPT-2 and GPT-J Models
Transformer-based language models implemented using raw GGML tensor operations:
* **GPT-2 Batched**: Manages multi-sequence processing via `gpt2_batch` and KV caching with `gpt2_kv_cache` [examples/gpt-2/main-batched.cpp:77-147]().
* **GPT-J**: Implements the 6B parameter GPT-J architecture, mapping weight tensors inside `gptj_model` [examples/gpt-j/main.cpp:53-74]().
* **Quantization**: Quantization scripts (`quantize.cpp`) convert floating-point model files to block-quantized formats like `GGML_TYPE_Q4_0` [examples/gpt-2/quantize.cpp](), [examples/gpt-j/quantize.cpp]().

Sources: [examples/gpt-2/main-batched.cpp:77-147](), [examples/gpt-j/main.cpp:22-74]()

### MNIST Digit Recognition
Demonstrates training and inference for fully connected (FC) and convolutional (CNN) networks using `ggml-opt` and backend schedulers:
* **Dataset Loading**: `mnist_image_load` and `mnist_label_load` ingest raw binary MNIST files, normalizing pixel float values to `[0, 1]` [examples/mnist/mnist-common.cpp:18-83]().
* **GGUF Integration**: `mnist_model_init_from_file` initializes model structures and weights from GGUF metadata [examples/mnist/mnist-common.cpp:131-149]().

Sources: [examples/mnist/mnist-common.cpp:18-149](), [examples/mnist/README.md:1-148]()

### SAM, YOLO, Magika, and Simple
* **SAM**: Demonstrates promptable object segmentation [examples/sam/sam.cpp]().
* **YOLO**: Implements YOLOv3-tiny object detection using `apply_conv2d` and custom bounding box post-processing [examples/yolo/yolov3-tiny.cpp:23-75]().
* **Magika**: Integrates Google's file type identification model via GGUF conversion [examples/magika/main.cpp]().
* **Simple Backend**: `simple-backend.cpp` provides a minimal implementation showing backend enumeration, initialization via `ggml_backend_init_best()`, and scheduler-based execution [examples/simple/simple-backend.cpp:55-112]().

Sources: [examples/sam/sam.cpp](), [examples/yolo/yolov3-tiny.cpp:23-75](), [examples/magika/main.cpp](), [examples/simple/simple-backend.cpp:55-112]()

## Common Utilities

### CLI and Vocab: common.cpp/h
The `gpt_params` structure and `gpt_params_parse()` function handle argument parsing for flags like `--threads`, `--model`, `--ctx`, and `--gpu-layers` [examples/common.h:18-42](), [examples/common.cpp:24-88](). Tokenization utilities support GPT-2/GPT-J subword tokenization [examples/common.h:61-104]().

### Audio Processing
`wav_writer` manages RIFF/WAVE header creation and normalizes floating-point PCM buffers into 16-bit integer streams [examples/common.h:138-202]().

| Function / Class | Role | Code Reference |
|------------------|------|----------------|
| `gpt_params_parse` | Parses CLI parameters into `gpt_params` | [examples/common.cpp:24-88]() |
| `gpt_tokenize` | Splits text into token ID vectors | [examples/common.h:91]() |
| `wav_writer::open` | Initializes WAV file handles and headers | [examples/common.h:204-216]() |
| `wav_writer::write_audio` | Normalizes float samples to PCM 16-bit | [examples/common.h:172-187]() |

Sources: [examples/common.cpp:24-88](), [examples/common.h:18-216]()

## Model Formats and GGUF

GGML uses the GGUF binary format for serialization.

```mermaid
graph LR
    subgraph "GGUF_Loading_Pipeline"
        File["Model File (.gguf)"] --> Init["gguf_init_from_file()"]
        Init --> Meta["gguf_find_key() / gguf_get_val_str()"]
        Init --> Tensor["ggml_get_tensor()"]
        Tensor --> Bind["ggml_backend_tensor_set()"]
    end
```
Sources: [examples/mnist/mnist-common.cpp:131-149]()

### Quantization Utilities
`common-ggml.cpp` and companion quantization tools provide helper functions to downcast weights to `GGML_TYPE_Q4_0`, `GGML_TYPE_Q8_0`, and K-quant variants.

Sources: [examples/common-ggml.cpp:1-193]()

## Python Bindings

Python bindings in `examples/python` expose CFFI-based wrappers for interoperability with NumPy:

| File | Description |
|------|-------------|
| `examples/python/ggml/cffi.py` | Low-level CFFI definitions mapping to `ggml.h` |
| `examples/python/ggml/utils.py` | Helper routines for NumPy array conversions |
| `examples/python/ggml/__init__.pyi` | Type stub definitions for IDE autocomplete |

Sources: [examples/python/ggml/cffi.py](), [examples/python/ggml/utils.py](), [examples/python/ggml/__init__.pyi]()

## Integration Patterns

### Graph Construction vs. Execution
Applications strictly separate graph definition from execution:
1. **Context Initialization**: Allocate temporary contexts (`ggml_init`) for graph construction (`ggml_new_graph`) [tests/test-conv2d.cpp:140-174]().
2. **Allocation**: Use `ggml_gallocr_alloc_graph()` or backend schedulers to bind tensors to backend buffers [tests/test-conv2d.cpp:180](), [examples/simple/simple-backend.cpp:100-101]().
3. **Computation**: Execute via `ggml_backend_graph_compute()` or `ggml_backend_sched_graph_compute()` [tests/test-conv2d.cpp:184](), [examples/simple/simple-backend.cpp:108]().

Sources: [tests/test-conv2d.cpp:140-184](), [examples/simple/simple-backend.cpp:99-112]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/magika/CMakeLists.txt](examples/magika/CMakeLists.txt)
- [examples/python/README.md](examples/python/README.md)
- [examples/python/api.h](examples/python/api.h)
- [examples/python/example_add_quant.py](examples/python/example_add_quant.py)
- [examples/python/example_test_all_quants.py](examples/python/example_test_all_quants.py)
- [examples/python/ggml/__init__.py](examples/python/ggml/__init__.py)
- [examples/python/ggml/__init__.pyi](examples/python/ggml/__init__.pyi)
- [examples/python/ggml/cffi.py](examples/python/ggml/cffi.py)
- [examples/python/ggml/ffi/__init__.pyi](examples/python/ggml/ffi/__init__.pyi)
- [examples/python/ggml/utils.py](examples/python/ggml/utils.py)
- [examples/python/regenerate.py](examples/python/regenerate.py)
- [examples/python/stubs.py](examples/python/stubs.py)
- [examples/python/test_tensor.py](examples/python/test_tensor.py)
- [examples/simple/CMakeLists.txt](examples/simple/CMakeLists.txt)

</details>



This page documents the CFFI-based Python bindings for GGML, located in the `examples/python` directory. These bindings provide a way to interact with the GGML C library from Python, enabling operations on GGML tensors, including quantized types, and facilitating integration with numerical libraries like NumPy.

The core components of the Python bindings include:
*   **Stub Generation**: Scripts to automatically generate Python interface files (`.pyi`) for autocompletion.
*   **`regenerate.py`**: The main script responsible for parsing GGML C headers and generating the CFFI bindings and Python stubs.
*   **Tensor Utilities**: Helper functions in `ggml.utils` for seamless interaction between NumPy arrays and GGML tensors, including automatic (de/re)quantization.
*   **Quantization Examples**: Demonstrations of performing operations on quantized tensors.

Sources:
*   [examples/python/README.md:1-11]()

## CFFI-based Bindings

The Python bindings leverage `cffi` (C Foreign Function Interface) to call C functions directly from Python. This approach allows for direct interaction with the GGML C library without the need for writing manual wrapper code for every function. The `ggml.cffi` module is the entry point for these bindings [examples/python/ggml/cffi.py:4-5]().

The `ggml` Python package dynamically loads the GGML shared library (`libggml_shared.so`, `libllama.so`, etc.) at runtime. The library search paths can be influenced by environment variables like `GGML_LIBRARY`, `DYLD_LIBRARY_PATH`, or `LD_LIBRARY_PATH` [examples/python/README.md:12-15]().

### Stub Generation

To provide a better developer experience with autocompletion and type hints, Python stub files (`.pyi`) are automatically generated. The `stubs.py` script is responsible for this process [examples/python/stubs.py:1-3](). It uses `pycparser` to parse the C header files and then translates C function declarations, enums, and types into their Python equivalents.

The `PythonStubFuncDeclVisitor` class [examples/python/stubs.py:36-37]() traverses the C Abstract Syntax Tree (AST) to extract function signatures and enum definitions. It then formats these into Python stub syntax, mapping C types to Python types (e.g., `int`, `float`, `ffi.CData`) [examples/python/stubs.py:24-34]().

The generated stub file, `ggml/__init__.pyi`, contains property definitions for GGML constants (like `GGML_BACKEND_CPU`, `GGML_TYPE_F32`, `GGML_OP_ADD`) and function signatures for all exposed GGML C functions [examples/python/ggml/__init__.pyi:1-233]().

#### Stub Generation Process

```mermaid
graph TD
    A["C Header Files"] --> B["pycparser.CParser"];
    B --> C["C Abstract Syntax Tree (AST)"];
    C --> D["PythonStubFuncDeclVisitor"];
    D -->|"Extracts Signatures and Enums"| E["Python Type Mapping"];
    E -->|"Formats into Python Syntax"| F["ggml/__init__.pyi (Stub File)"];

    subgraph "Code Entities"
        B -->|"parse(header)"| C;
        D -->|"visit_FuncDecl(node)"| E;
        D -->|"visit_Enum(node)"| E;
        E -->|"format_type(t)"| F;
    end
```
**Diagram 1: Python Stub Generation Process**

Sources:
*   [examples/python/stubs.py:1-128]()
*   [examples/python/ggml/__init__.pyi:1-233]()

### `regenerate.py`

The `regenerate.py` script is the primary tool for updating the Python bindings. It performs the following steps:
1.  **C Preprocessing**: It uses the C compiler (`gcc` by default) to preprocess the specified C header files (e.g., `api.h`). This resolves macros and includes, producing a single, expanded header file [examples/python/regenerate.py:9-20]().
2.  **`pycparser` Compatibility**: It applies several transformations to the preprocessed header to make it compatible with `pycparser`, such as replacing `__fp16` with `uint16_t` and removing specific Darwin-related syntax [examples/python/regenerate.py:14-16, 22]().
3.  **Constant Expression Evaluation**: It identifies and evaluates `sizeof` expressions and array dimensions within the header by compiling and running small C programs. This replaces C constant expressions with their literal integer values, which `cffi` and `pycparser` can then handle [examples/python/regenerate.py:25-35]().
4.  **CFFI Binding Generation**: It uses `cffi.FFI().cdef()` to parse the processed C header and generate the CFFI bindings. It then compiles these bindings into the `ggml.cffi` module [examples/python/regenerate.py:36-39]().
5.  **Python Stub Generation**: It calls the `generate_stubs` function from `stubs.py` to create the `ggml/__init__.pyi` stub file, enhancing IDE support [examples/python/regenerate.py:41-42]().

The `api.h` file specifies which GGML headers should be included in the Python bindings [examples/python/api.h:1-4](). By default, it includes `ggml.h`, `ggml-metal.h`, `ggml-opencl.h`, and optionally `k_quants.h`, `ggml-alloc.h`, `ggml-cuda.h`, and `ggml-mpi.h` if available [examples/python/api.h:6-13]().

#### `regenerate.py` Workflow

```mermaid
graph TD
    A["Start regenerate.py"] --> B["Read API Header (api.h)"];
    B --> C["C Preprocessing with GCC"];
    C -->|"Filter Darwin-specific syntax"| D["Preprocessed Header"];
    D -->|"Evaluate Constant Expressions"| E["Processed Header for pycparser"];
    E --> F["cffi.FFI().cdef(header)"];
    F --> G["Compile CFFI Bindings (ggml.cffi)"];
    E --> H["stubs.generate_stubs(header)"];
    H --> I["Write ggml/__init__.pyi"];
    G --> J["End"];
    I --> J;

    subgraph "Code Entities"
        B -->|"API = os.environ.get('API', 'api.h')"| C;
        C -->|"subprocess.run([CC, '-E', ...])"| D;
        D -->|"re.findall(...)"| E;
        E -->|"ffibuilder.cdef(header)"| F;
        F -->|"ffibuilder.compile()"| G;
        H -->|"generate_stubs(header)"| I;
    end
```
**Diagram 2: `regenerate.py` Execution Flow**

Sources:
*   [examples/python/regenerate.py:1-42]()
*   [examples/python/api.h:1-13]()

## Tensor Utilities (`ggml.utils`)

The `ggml.utils` module provides convenience functions for working with GGML tensors and integrating them with NumPy [examples/python/ggml/utils.py:1-3]().

### `init`

The `init` function initializes a GGML context (`ggml_context`). It takes `mem_size`, `mem_buffer`, and `no_alloc` parameters, similar to `ggml_init_params`. The returned context is automatically freed when its Python reference is garbage collected, thanks to `ffi.gc` [examples/python/ggml/utils.py:8-16]().

### `copy`

The `copy` function facilitates data transfer between GGML tensors and NumPy arrays, or between two GGML tensors. It handles automatic (de/re)quantization if necessary.
*   It checks that the source and destination tensors have the same shape and layout [examples/python/ggml/utils.py:35-40]().
*   If the types are identical, it performs a direct memory copy using `ffi.memmove` [examples/python/ggml/utils.py:45-46]().
*   If types differ, especially involving quantized types, it performs (de/re)quantization. The `allow_requantize` parameter controls whether requantization between different quantized types is permitted [examples/python/ggml/utils.py:48-49]().
*   The underlying implementation uses `__get_floats` and `__set_floats` to handle the conversion of data to/from float32 representation for (de)quantization [examples/python/ggml/utils.py:51, 135-145]().

### `numpy`

The `numpy` function converts a GGML tensor into a NumPy array.
*   If the GGML tensor is not quantized, it returns a NumPy view over the tensor's data, avoiding a copy [examples/python/ggml/utils.py:85-94]().
*   If the tensor is quantized, a copy is required because dequantization produces float32 data. The `allow_copy` parameter must be set to `True` or provided with an existing NumPy array to copy into [examples/python/ggml/utils.py:74-84]().
*   It uses internal helper functions like `__get_shape`, `__type_to_dtype`, and `__is_contiguous` to determine the NumPy array's properties [examples/python/ggml/utils.py:72-73, 86-90]().

#### Tensor Utility Functions

```mermaid
graph TD
    A["Python Code"] --> B["ggml.utils.init"];
    B -->|"Returns ggml_context*"| C["GGML Context (ffi.CData)"];

    A --> D["ggml.utils.copy"];
    D -->|"Source Tensor"| E["TensorLike"];
    D -->|"Destination Tensor"| F["TensorLike"];
    E -->|"Data Transfer & (De/Re)quantization"| F;

    A --> G["ggml.utils.numpy"];
    G -->|"GGML Tensor"| H["NumPy Array (View or Copy)"];

    subgraph "Code Entities"
        B -->|"ffi.gc(lib.ggml_init(...), lib.ggml_free)"| C;
        D -->|"copy(from_tensor, to_tensor)"| E;
        D -->|"copy(from_tensor, to_tensor)"| F;
        G -->|"numpy(tensor, allow_copy=...)"| H;
    end
```
**Diagram 3: `ggml.utils` Functions**

Sources:
*   [examples/python/ggml/utils.py:8-16]()
*   [examples/python/ggml/utils.py:20-52]()
*   [examples/python/ggml/utils.py:53-95]()
*   [examples/python/test_tensor.py:19-174]()

## Quantization Examples

The `examples/python` directory includes basic examples demonstrating operations with quantized tensors.

### `example_add_quant.py`

This example showcases a simple addition operation between a quantized tensor (`GGML_TYPE_Q5_K`) and a float32 tensor (`GGML_TYPE_F32`).
1.  A GGML context is initialized [examples/python/README.md:21]() (`init(mem_size=12*1024*1024)`).
2.  Two 1D tensors, `a` (quantized) and `b` (float32), are created [examples/python/README.md:25-26]().
3.  The `ggml_add` operation is defined, resulting in a `sum` tensor [examples/python/README.md:27]().
4.  A computation graph (`ggml_cgraph`) is built for the operations [examples/python/README.md:29-30]().
5.  NumPy arrays are used to populate `a` and `b` using the `ggml.utils.copy` function, which handles the quantization for `a` [examples/python/README.md:32-33]().
6.  The graph is computed using `ggml_graph_compute_with_ctx` [examples/python/README.md:35]().
7.  The results are retrieved and printed as NumPy arrays using `ggml.utils.numpy`, with `allow_copy=True` for the quantized tensors [examples/python/README.md:37-42]().

Sources:
*   [examples/python/README.md:14-43]()

### `example_test_all_quants.py`

This example visualizes the effect of various GGML quantization types on a 2D array.
1.  It initializes a GGML context and creates a 2D NumPy array (`orig`) representing a cosine-sine pattern [examples/python/example_test_all_quants.py:8-17]().
2.  This `orig` array is copied into a float32 GGML tensor (`orig_tensor`) [examples/python/example_test_all_quants.py:18-19]().
3.  It iterates through all available GGML quantization types (`GGML_TYPE_COUNT`) that are identified as quantized by `ggml_is_quantized` [examples/python/example_test_all_quants.py:21-25]().
4.  For each quantization type:
    *   A new GGML tensor (`quantized_tensor`) of that type is created [examples/python/example_test_all_quants.py:48]().
    *   The `orig_tensor` is copied into `quantized_tensor`, performing quantization [examples/python/example_test_all_quants.py:49]().
    *   The `quantized_tensor` is then converted back to a NumPy array (`quantized`) using `ggml.utils.numpy` (which dequantizes it) [examples/python/example_test_all_quants.py:50]().
    *   The L2 and L-infinity norms of the difference between the original and dequantized arrays are calculated, along with the compression ratio [examples/python/example_test_all_quants.py:51-57]().
    *   The original and quantized images are plotted using `matplotlib` for visual comparison [examples/python/example_test_all_quants.py:46-63]().

Sources:
*   [examples/python/example_test_all_quants.py:1-68]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/common-ggml.cpp](examples/common-ggml.cpp)
- [examples/common-ggml.h](examples/common-ggml.h)
- [include/ggml-metal.h](include/ggml-metal.h)
- [scripts/sync-llama-am.sh](scripts/sync-llama-am.sh)
- [scripts/sync-llama.last](scripts/sync-llama.last)
- [scripts/sync-llama.sh](scripts/sync-llama.sh)
- [scripts/sync-whisper-am.sh](scripts/sync-whisper-am.sh)
- [scripts/sync-whisper.last](scripts/sync-whisper.last)
- [scripts/sync-whisper.sh](scripts/sync-whisper.sh)
- [src/ggml-blas/CMakeLists.txt](src/ggml-blas/CMakeLists.txt)
- [src/ggml-blas/ggml-blas.cpp](src/ggml-blas/ggml-blas.cpp)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)

</details>



This page provides a high-level overview of development workflows for GGML, covering upstream synchronization procedures, testing frameworks, and continuous integration processes. The development workflow involves maintaining compatibility with upstream projects while ensuring robust testing across multiple hardware backends.

## Synchronization with Upstream Projects

GGML maintains bidirectional synchronization with `llama.cpp` and `whisper.cpp` repositories, where GGML serves as the core tensor computation engine. Changes made to GGML components within these projects are systematically synchronized back to the standalone GGML repository using automated patch-based workflows.

For details, see [Synchronization with Upstream Projects](#6.1).

### Synchronization Architecture

**Diagram: Upstream Synchronization Workflow**
```mermaid
graph TB
    subgraph Upstream_Repos ["Upstream Repositories"]
        LlamaRepo["../llama.cpp/ggml/"]
        WhisperRepo["../whisper.cpp/ggml/"]
    end
    
    subgraph GGML_Repo ["GGML Repository"]
        SyncLlamaLast["scripts/sync-llama.last"]
        SyncWhisperLast["scripts/sync-whisper.last"]
        SyncLlamaAm["scripts/sync-llama-am.sh"]
        SyncWhisperAm["scripts/sync-whisper-am.sh"]
        GGMLSrc["src/ggml*.c"]
        GGMLInc["include/ggml*.h"]
    end
    
    subgraph Patch_Process ["Patch Generation Process"]
        GitLog["git log --oneline"]
        FormatPatch["git format-patch"]
        GitAm["git am"]
    end
    
    LlamaRepo --> GitLog
    WhisperRepo --> GitLog
    SyncLlamaLast --> GitLog
    SyncWhisperLast --> GitLog
    
    GitLog --> FormatPatch
    FormatPatch --> GitAm
    GitAm --> GGMLSrc
    GitAm --> GGMLInc
    GitAm --> SyncLlamaLast
    GitAm --> SyncWhisperLast
    
    SyncLlamaAm --> Patch_Process
    SyncWhisperAm --> Patch_Process
```

Sources: [scripts/sync-llama-am.sh:48-49](), [scripts/sync-whisper-am.sh:34-35](), [scripts/sync-llama.last:1](), [scripts/sync-whisper.last:1]()

### Synchronization Methods

GGML provides two synchronization approaches for each upstream project. The `scripts/sync-llama-am.sh` script specifically filters out commits already containing GGML or Whisper PR tags to avoid duplicate synchronization [scripts/sync-llama-am.sh:49](). It also performs path transformation to map the upstream directory structure (e.g., `ggml/src/`) to the local repository structure [scripts/sync-llama-am.sh:135-154]().

| Method | Script | Description |
|---------|--------|-------------|
| **Direct Copy** | `scripts/sync-llama.sh` | Simple file copying using `cp -rpv` [scripts/sync-llama.sh:3-21]() |
| **Direct Copy** | `scripts/sync-whisper.sh` | Simple file copying using `cp -rpv` [scripts/sync-whisper.sh:3-17]() |
| **Git Patches** | `scripts/sync-llama-am.sh` | Advanced patch-based synchronization with `git am` and PR number rewriting [scripts/sync-llama-am.sh:11-167]() |
| **Git Patches** | `scripts/sync-whisper-am.sh` | Advanced patch-based synchronization with `git am` [scripts/sync-whisper-am.sh:11-138]() |

Sources: [scripts/sync-llama.sh:3-21](), [scripts/sync-whisper.sh:3-17](), [scripts/sync-llama-am.sh:11-167](), [scripts/sync-whisper-am.sh:11-138]()

## Testing Framework and Validation

GGML's testing infrastructure centers on `tests/test-backend-ops.cpp`, a comprehensive validation framework that tests tensor operations across all hardware backends [tests/CMakeLists.txt:165-170](). The framework supports multiple test modes, output formats, and automated backend compatibility checking.

For details, see [Testing Framework and Validation](#6.2).

### Test Framework Architecture

**Diagram: test-backend-ops.cpp Core Components**
```mermaid
graph TB
    subgraph Test_Execution ["Test Execution"]
        CTest["ctest"]
        BackendOps["test-backend-ops"]
    end
    
    subgraph Test_Suites ["Test Suites"]
        QuantFns["test-quantize-fns"]
        QuantPerf["test-quantize-perf"]
        OptTest["test-opt"]
    end
    
    subgraph GGML_Entities ["GGML Entities"]
        GGML_Backend["ggml_backend_t"]
        GGML_Graph["ggml_cgraph"]
        GGML_Quant["ggml_quantize_chunk"]
    end
    
    CTest --> BackendOps
    BackendOps --> GGML_Backend
    BackendOps --> GGML_Graph
    QuantFns --> GGML_Quant
```

Sources: [tests/CMakeLists.txt:165-191](), [examples/common-ggml.cpp:195-196]()

### Specialized Test Utilities

The codebase includes specialized testing binaries for quantization and optimization:
- `test-quantize-fns`: Validates the correctness of quantization and dequantization functions [tests/CMakeLists.txt:183-186]().
- `test-quantize-perf`: Benchmarks the performance of quantization kernels [tests/CMakeLists.txt:188-191]().
- `test-opt`: Tests optimization algorithms like L-BFGS and Adam [tests/CMakeLists.txt:175-179]().

Sources: [tests/CMakeLists.txt:175-191]()

## CI/CD Pipelines

GGML utilizes GitHub Actions for continuous integration, ensuring that changes do not break the build or introduce regressions across supported hardware including Linux, macOS, and Windows.

### CI Execution Script

The `ci/run.sh` script serves as the primary entry point for CI environments, handling various build configurations and hardware-specific flags like `CMAKE_CUDA_ARCHITECTURES` for NVIDIA GPUs.

| Environment Variable | Target Backend | CMake Flag |
|----------------------|----------------|------------|
| `GG_BUILD_CUDA` | NVIDIA CUDA | `-DGGML_CUDA=ON` |
| `GG_BUILD_METAL` | Apple Metal | `-DGGML_METAL=ON` |
| `GG_BUILD_SYCL` | Intel SYCL | `-DGGML_SYCL=1` |
| `GG_BUILD_VULKAN` | Vulkan | `-DGGML_VULKAN=1` |
| `GG_BUILD_ROCM` | AMD ROCm/HIP | `-DGGML_HIP=ON` |
| `GG_BUILD_MUSA` | Moore Threads | `-DGGML_MUSA=ON` |

### Automated Test Suites

The CI pipeline executes several automated test suites defined in `ci/run.sh`:

- **gg_run_ctest_debug**: Runs standard tests in Debug mode, excluding long-running optimization tests.
- **gg_run_ctest_release**: Runs the full test suite in Release mode for performance validation.
- **gg_run_gpt_2**: Performs functional validation using a GPT-2 model with `gpt-2-backend` and `gpt-2-sched` examples.

## Gradient Validation

For operations supporting automatic differentiation, GGML provides gradient validation through finite differences. This is primarily implemented in `tests/test-backend-ops.cpp`. The tests ensure that the analytical gradients computed by the backend match numerical approximations.

Sources: [tests/CMakeLists.txt:165-167]()

---

# Page: Synchronization with Upstream Projects

# Synchronization with Upstream Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/common-ggml.cpp](examples/common-ggml.cpp)
- [examples/common-ggml.h](examples/common-ggml.h)
- [include/ggml-metal.h](include/ggml-metal.h)
- [scripts/sync-llama-am.sh](scripts/sync-llama-am.sh)
- [scripts/sync-llama.last](scripts/sync-llama.last)
- [scripts/sync-llama.sh](scripts/sync-llama.sh)
- [scripts/sync-whisper-am.sh](scripts/sync-whisper-am.sh)
- [scripts/sync-whisper.last](scripts/sync-whisper.last)
- [scripts/sync-whisper.sh](scripts/sync-whisper.sh)
- [src/ggml-blas/CMakeLists.txt](src/ggml-blas/CMakeLists.txt)
- [src/ggml-blas/ggml-blas.cpp](src/ggml-blas/ggml-blas.cpp)

</details>



## Purpose and Scope

This document details GGML's bidirectional synchronization mechanism with upstream projects, specifically `llama.cpp` and `whisper.cpp` [scripts/sync-llama-am.sh:3](), [scripts/sync-whisper-am.sh:3](). These projects maintain their own embedded copies of GGML as subdirectories and actively develop GGML features within their repositories. Changes flow back to the standalone GGML repository through automated synchronization scripts that preserve commit history, authorship, and traceability [scripts/sync-llama-am.sh:1-167](), [scripts/sync-whisper-am.sh:1-138]().

Sources: [scripts/sync-llama-am.sh:1-167](), [scripts/sync-whisper-am.sh:1-138]()

## Repository Relationship

GGML employs a development model where the standalone library repository is synchronized from active development in downstream projects rather than receiving direct feature development first.

### Code Synchronization Architecture

The following diagram illustrates the relationship between the standalone `ggml` repository and its downstream consumers, mapping natural project relationships to specific script and tracking entities.

```mermaid
graph TB
    subgraph "StandaloneRepository[ggml]"
        GGML["ggml-org/ggml"]
        SyncLlamaAm["scripts/sync-llama-am.sh"]
        SyncWhisperAm["scripts/sync-whisper-am.sh"]
        LlamaLast["scripts/sync-llama.last"]
        WhisperLast["scripts/sync-whisper.last"]
    end
    
    subgraph "DownstreamProjects"
        LlamaCpp["ggerganov/llama.cpp"]
        LlamaGGML["llama.cpp/ggml/"]
        
        WhisperCpp["ggerganov/whisper.cpp"]
        WhisperGGML["whisper.cpp/ggml/"]
    end
    
    subgraph "SharedCodebase"
        CoreSrc["src/ggml*.c/cpp"]
        CoreInc["include/ggml*.h"]
        BuildSys["CMakeLists.txt"]
        TestFiles["tests/test-*.cpp"]
    end
    
    LlamaCpp --> LlamaGGML
    WhisperCpp --> WhisperGGML
    
    LlamaGGML -->|"active development"| CoreSrc
    WhisperGGML -->|"active development"| CoreSrc
    
    SyncLlamaAm -->|"reads hash"| LlamaLast
    SyncLlamaAm -->|"extracts via git format-patch"| LlamaGGML
    SyncLlamaAm -->|"applies via git am"| CoreSrc
    SyncLlamaAm -->|"updates hash"| LlamaLast

    SyncWhisperAm -->|"reads hash"| WhisperLast
    SyncWhisperAm -->|"extracts via git format-patch"| WhisperGGML
    SyncWhisperAm -->|"applies via git am"| CoreSrc
    SyncWhisperAm -->|"updates hash"| WhisperLast
    
    CoreSrc -->|"embedded copy"| LlamaGGML
    CoreSrc -->|"embedded copy"| WhisperGGML
```

Sources: [scripts/sync-llama-am.sh:1-167](), [scripts/sync-whisper-am.sh:1-138](), [scripts/sync-llama.last:1-1](), [scripts/sync-whisper.last:1-1]()

## Commit Tracking System

The synchronization system tracks the last successfully synced commit hash for each upstream project using plain text files containing a single Git commit hash string.

| Tracking File | Purpose | Code Reference |
|---------------|---------|----------------|
| `scripts/sync-llama.last` | Stores the head commit hash of the last successful sync from `llama.cpp`. | [scripts/sync-llama.last:1-1]() |
| `scripts/sync-whisper.last` | Stores the head commit hash of the last successful sync from `whisper.cpp`. | [scripts/sync-whisper.last:1-1]() |

These files are read at the start of each sync execution to determine the commit range [scripts/sync-llama-am.sh:24]() and are overwritten at the end with the latest commit hash from the source repository [scripts/sync-llama-am.sh:163](), [scripts/sync-whisper-am.sh:134]().

Sources: [scripts/sync-llama.last:1-1](), [scripts/sync-whisper.last:1-1](), [scripts/sync-llama-am.sh:24](), [scripts/sync-llama-am.sh:163](), [scripts/sync-whisper-am.sh:134]()

## Synchronization Process

The primary synchronization mechanism uses `git am` (apply mailbox) to preserve full commit history, including original authors, timestamps, and commit messages.

### Git Am Workflow Implementation

The following sequence diagram maps the synchronization logic to the underlying shell commands and functions executed during `scripts/sync-llama-am.sh`.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Script as "scripts/sync-llama-am.sh"
    participant LastFile as "scripts/sync-llama.last"
    participant Upstream as "llama.cpp"
    participant LocalRepo as "ggml (local)"
    
    Dev->>Script: "Execute sync script"
    Script->>LastFile: "Cat sync-llama.last"
    LastFile-->>Script: "lc = commit_hash"
    
    Script->>Upstream: "git log --oneline lc..HEAD"
    Script->>Script: "Filter commits via grep -v (ggml/NNN)"
    Script->>Script: "Write commit list to llama-commits"
    
    loop "For each commit c in llama-commits"
        Script->>Upstream: "git format-patch -U8 -k c~1..c"
        Script->>Script: "Transform PRs (#1234 -> llama/1234) via sed"
        Script->>Script: "Transform paths (ggml/src/* -> src/*) via sed"
        Script->>Script: "Append to llama-src.patch"
    end
    
    Script->>LocalRepo: "git am -C8 llama-src.patch"
    LocalRepo-->>Script: "Patches applied successfully"
    
    Script->>Upstream: "git log -1 --format=%H"
    Upstream-->>Script: "New head hash"
    Script->>LastFile: "Write new hash to sync-llama.last"
```

Sources: [scripts/sync-llama-am.sh:11-167](), [scripts/sync-whisper-am.sh:11-138]()

### Process Steps

#### 1. Commit Identification

The script identifies new commits since the last sync using Git's commit range syntax [scripts/sync-llama-am.sh:24-48]():

```bash
lc=$(cat $SRC_GGML/scripts/sync-llama.last)
git log --oneline $lc..HEAD
```

#### 2. Commit Filtering

Commits that originated inside the standalone GGML repository and were back-ported to downstream projects are filtered out by searching commit messages for project tracking tags [scripts/sync-llama-am.sh:49](), [scripts/sync-whisper-am.sh:35]():

```bash
git log --oneline $lc..HEAD --reverse | \
    grep -v "(ggml/[0-9]*)" | \
    grep -v "(whisper/[0-9]*)" | \
    cut -d' ' -f1 > $SRC_GGML/llama-commits
```

#### 3. Patch Generation

For each target commit, the script extracts changes using `git format-patch` with configurable context lines (`-U${ctx}`) and preserves commit message formatting via `-k` [scripts/sync-llama-am.sh:69-87]():

```bash
git format-patch -U${ctx} -k $c~1..$c --stdout -- \
    ggml/CMakeLists.txt \
    ggml/src/CMakeLists.txt \
    ggml/src/ggml* \
    ggml/include/ggml*.h \
    tests/test-*.cpp \
    >> $SRC_GGML/llama-src.patch
```

#### 4. PR Number Transformation

Pull request numbers in commit messages are rewritten to include the appropriate project prefix (`llama/` or `whisper/`) to preserve external PR link references within the standalone repository [scripts/sync-llama-am.sh:104-108](), [scripts/sync-whisper-am.sh:84-88]():

```bash
cat llama-src.patch | sed -e 's/^Subject: \(.*\) (#\([0-9]*\))/Subject: \1 (llama\/\2)/' > llama-src.patch.tmp
```

Sources: [scripts/sync-llama-am.sh:11-167](), [scripts/sync-whisper-am.sh:11-138]()

## Path Transformation Rules

File paths must be transformed from the upstream project structure (where GGML resides under `ggml/`) to the standalone repository layout.

### llama.cpp Path Mappings

The following diagram details path transformations applied by `scripts/sync-llama-am.sh`:

```mermaid
graph LR
    subgraph "llama.cppPathSpace"
        L1["ggml/CMakeLists.txt"]
        L2["ggml/src/CMakeLists.txt"]
        L3["ggml/cmake/BuildTypes.cmake"]
        L4["ggml/src/ggml-cpu/cmake/FindSIMD.cmake"]
        L5["ggml/src/ggml-core.c"]
        L6["ggml/include/ggml.h"]
        L7["tests/test-backend-ops.cpp"]
    end
    
    subgraph "ggmlStandalonePathSpace"
        G1["CMakeLists.txt"]
        G2["src/CMakeLists.txt"]
        G3["cmake/BuildTypes.cmake"]
        G4["src/ggml-cpu/cmake/FindSIMD.cmake"]
        G5["src/ggml-core.c"]
        G6["include/ggml.h"]
        G7["tests/test-backend-ops.cpp"]
    end
    
    L1 --> G1
    L2 --> G2
    L3 --> G3
    L4 --> G4
    L5 --> G5
    L6 --> G6
    L7 --> G7
```

Sources: [scripts/sync-llama-am.sh:135-152]()

### whisper.cpp Path Mappings

`scripts/sync-whisper-am.sh` maps whisper-specific shared utility files alongside core GGML files [scripts/sync-whisper-am.sh:110-123]():

| Source Path (`whisper.cpp`) | Target Path (`ggml`) |
|-----------------------------|----------------------|
| `ggml/CMakeLists.txt` | `CMakeLists.txt` [scripts/sync-whisper-am.sh:111]() |
| `ggml/src/CMakeLists.txt` | `src/CMakeLists.txt` [scripts/sync-whisper-am.sh:112]() |
| `ggml/cmake/FindSIMD.cmake` | `cmake/FindSIMD.cmake` [scripts/sync-whisper-am.sh:113]() |
| `ggml/src/ggml*` | `src/ggml*` [scripts/sync-whisper-am.sh:114]() |
| `ggml/include/ggml*.h` | `include/ggml*.h` [scripts/sync-whisper-am.sh:116]() |
| `examples/common-ggml.h` | `examples/common-ggml.h` [scripts/sync-whisper-am.sh:119]() |
| `examples/common-ggml.cpp` | `examples/common-ggml.cpp` [scripts/sync-whisper-am.sh:120]() |
| `LICENSE` | `LICENSE` [scripts/sync-whisper-am.sh:122]() |

Sources: [scripts/sync-whisper-am.sh:110-123]()

## Synchronized Components

The synchronization pipeline covers specific subsystem directories:

- **Core Library Sources**: `src/ggml*`, `src/gguf*` [scripts/sync-llama-am.sh:77-78](), [scripts/sync-whisper-am.sh:59-60]()
- **Public Headers**: `include/ggml*.h`, `include/gguf*.h` [scripts/sync-llama-am.sh:79-80](), [scripts/sync-whisper-am.sh:61-62]()
- **Build Infrastructure**: Root `CMakeLists.txt`, `src/CMakeLists.txt`, and helper modules under `cmake/` [scripts/sync-llama-am.sh:70-75](), [scripts/sync-whisper-am.sh:56-58]()
- **Test Suites**: `tests/test-opt.cpp`, `tests/test-quantize-fns.cpp`, `tests/test-quantize-perf.cpp`, `tests/test-backend-ops.cpp` [scripts/sync-llama-am.sh:81-84]()

Sources: [scripts/sync-llama-am.sh:70-86](), [scripts/sync-whisper-am.sh:56-66]()

## Simple Copy-Based Alternative

In addition to `git am` mailbox application, GGML provides direct file-copy scripts (`scripts/sync-llama.sh` and `scripts/sync-whisper.sh`) that use file duplication (`cp -rpv`) without commit history tracking or patch re-writing [scripts/sync-llama.sh:3-21](), [scripts/sync-whisper.sh:3-17]().

Sources: [scripts/sync-llama.sh:3-21](), [scripts/sync-whisper.sh:3-17]()

## Command-Line Options

The synchronization scripts accept parameter flags to handle merge conflicts or bypass problematic commits:

### sync-llama-am.sh Options

| Flag | Argument | Description | Code Reference |
|------|----------|-------------|----------------|
| `-skip` | `hash0,hash1,...` | Comma-separated list of commit hashes to exclude from the patch queue. | [scripts/sync-llama-am.sh:34-37]() |
| `-C` | `number` | Sets context line count for `git format-patch` and `git am` (default: `8`). | [scripts/sync-llama-am.sh:38-41]() |

Sources: [scripts/sync-llama-am.sh:34-41]()

## Development Workflow

Maintainers performing upstream synchronization execute the following protocol:

1. Ensure clean working directories for both `ggml` and upstream repositories (`llama.cpp` or `whisper.cpp`) [scripts/sync-llama-am.sh:11-22]()
2. Run the synchronization script (e.g., `./scripts/sync-llama-am.sh`) [scripts/sync-llama-am.sh:8]()
3. Resolve any patch application failures using `-skip` or `-C` flags if merge conflicts occur [scripts/sync-llama-am.sh:34-41]()
4. Verify build integrity and run test suites [scripts/sync-llama-am.sh:81-84]()

Sources: [scripts/sync-llama-am.sh:8-41]()

---

# Page: Testing Framework and Validation

# Testing Framework and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [.pi/gg/APPEND_SYSTEM.md](.pi/gg/APPEND_SYSTEM.md)
- [ci/run.sh](ci/run.sh)
- [docs/gguf.md](docs/gguf.md)
- [include/ggml-opt.h](include/ggml-opt.h)
- [src/ggml-opt.cpp](src/ggml-opt.cpp)
- [src/ggml-vulkan/ggml-vulkan.cpp](src/ggml-vulkan/ggml-vulkan.cpp)
- [src/ggml-vulkan/vulkan-shaders/count_experts.comp](src/ggml-vulkan/vulkan-shaders/count_experts.comp)
- [src/ggml-vulkan/vulkan-shaders/mul_mm.comp](src/ggml-vulkan/vulkan-shaders/mul_mm.comp)
- [src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp](src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp)
- [src/ggml-vulkan/vulkan-shaders/mul_mm_id_funcs.glsl](src/ggml-vulkan/vulkan-shaders/mul_mm_id_funcs.glsl)
- [src/ggml-vulkan/vulkan-shaders/mul_mmq.comp](src/ggml-vulkan/vulkan-shaders/mul_mmq.comp)
- [src/ggml-vulkan/vulkan-shaders/mul_mmq_cm1.comp](src/ggml-vulkan/vulkan-shaders/mul_mmq_cm1.comp)
- [src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp](src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/test-backend-ops.cpp](tests/test-backend-ops.cpp)
- [tests/test-customop.c](tests/test-customop.c)
- [tests/test-opt.cpp](tests/test-opt.cpp)

</details>



This document describes GGML's testing and validation infrastructure, which ensures correctness and performance across multiple hardware backends, quantization formats, and optimization algorithms. The testing framework validates tensor operations, gradient backpropagation, quantization accuracy, and performance characteristics through automated test suites, custom operation tests, and benchmarking scripts [tests/test-backend-ops.cpp:1-5](), [tests/test-opt.cpp:1-6](), [ci/run.sh:1-20]().

For information about backend implementation details, see [Hardware Backends](#3). For quantization system architecture, see [Quantization System](#2.2).

## Purpose and Scope

GGML's testing framework serves three primary objectives:

1.  **Correctness Validation**: Ensures operations produce consistent results across different backends (CPU, CUDA, Vulkan, Metal, SYCL, etc.) and reference implementations [tests/test-backend-ops.cpp:1-5]().
2.  **Quantization Accuracy**: Verifies quantization and dequantization functions maintain acceptable error bounds across legacy, K-quant, and I-quant formats [tests/test-quantize-fns.cpp:17-26]().
3.  **Performance Benchmarking**: Measures throughput, cycle counts, and efficiency of operations and quantization routines [tests/test-quantize-perf.cpp:22-24]().

The framework consists of several key test executables and specialized validation suites:
*   `test-backend-ops`: Multi-backend forward and backward pass operation validation [tests/test-backend-ops.cpp:1-11]()
*   `test-quantize-fns`: Quantization function correctness unit tests [tests/test-quantize-fns.cpp:1-15]()
*   `test-quantize-perf`: Quantization performance benchmarks [tests/test-quantize-perf.cpp:1-20]()
*   `test-grad0`: Gradient validation using finite differences [include/ggml.h:103-109]()
*   `test-opt`: Optimization algorithm validation for SGD and AdamW [tests/CMakeLists.txt:175-179](), [tests/test-opt.cpp:60-67]()
*   `test-customop`: Custom operation execution and thread-safety validation [tests/test-customop.c:1-7]()

Sources: [tests/test-backend-ops.cpp:1-11](), [tests/test-opt.cpp:1-7](), [tests/CMakeLists.txt:165-179](), [ci/run.sh:1-20]()

## Testing Framework Architecture

### Natural Language to Code Entity Mapping (Infrastructure)

The following diagram maps high-level testing concepts to their specific implementations in the GGML codebase.

Title: "Testing Infrastructure Mapping"
```mermaid
graph TB
    subgraph "Test Executables"
        BackendOps["test-backend-ops.cpp<br/>Multi-backend validation"]
        QuantizeFns["test-quantize-fns.cpp<br/>Unit tests"]
        QuantizePerf["test-quantize-perf.cpp<br/>Benchmarks"]
        GradTest["test-grad0.cpp<br/>Gradient checks"]
        OptTest["test-opt.cpp<br/>Optimization validation"]
        CustomOpTest["test-customop.c<br/>Custom operation validation"]
    end
    
    subgraph "Test Infrastructure Entities"
        TestCase["struct test_case<br/>Base class for ops"]
        TestResult["struct test_result<br/>SQL/CSV metadata"]
        Printer["interface printer<br/>console/sql/csv_printer"]
        Metrics["Error Metrics<br/>nmse, jdst, mean_abs_asymm"]
        GGML_OPT_DATASET["ggml_opt_dataset<br/>Dataset for optimizers"]
        GGML_OPT_CONTEXT["ggml_opt_context<br/>Optimizer state"]
    end
    
    subgraph "Validation Targets"
        Operations["ggml_op<br/>Tensor operations"]
        Quantization["ggml_type_traits<br/>Quantization logic"]
        Backends["ggml_backend<br/>Hardware interface"]
        Optimizers["ggml_opt_optimizer_type<br/>Adam, SGD, L-BFGS"]
        CustomOps["ggml_op_custom<br/>User-defined operations"]
    end
    
    subgraph "Core System Entities"
        TypeTraits["ggml_type_traits<br/>from_float/to_float"]
        TypeTraitsCPU["ggml_type_traits_cpu<br/>vec_dot/from_float"]
        Backend["ggml_backend interface"]
        GGML_OPT_PARAMS["ggml_opt_params<br/>Optimizer configuration"]
        GGML_CUSTOM_OP_IMPL["ggml_custom_op_callback<br/>Custom op function pointer"]
    end
    
    BackendOps --> TestCase
    BackendOps --> TestResult
    BackendOps --> Printer
    BackendOps --> Metrics
    
    QuantizeFns --> TypeTraits
    QuantizeFns --> TypeTraitsCPU
    
    QuantizePerf --> TypeTraits
    QuantizePerf --> TypeTraitsCPU
    
    OptTest --> GGML_OPT_DATASET
    OptTest --> GGML_OPT_CONTEXT
    OptTest --> GGML_OPT_PARAMS
    OptTest --> Optimizers
    
    CustomOpTest --> GGML_CUSTOM_OP_IMPL
    CustomOpTest --> CustomOps

    TestCase --> Operations
    TestCase --> Backends
    
    Operations --> Backend
    Quantization --> TypeTraits
    Quantization --> TypeTraitsCPU
```
Sources: [tests/test-backend-ops.cpp:1-50](), [tests/test-quantize-fns.cpp:1-30](), [tests/test-quantize-perf.cpp:1-30](), [tests/test-opt.cpp:1-42](), [src/ggml-opt.cpp:16-82](), [tests/test-customop.c:1-35]()

## Backend Operations Testing

### Test Modes and Execution

The `test-backend-ops` executable supports three primary execution modes controlled via command-line arguments and environment flags [tests/test-backend-ops.cpp:1-8]():

| Mode | Purpose | Key Validation |
| :--- | :--- | :--- |
| `MODE_TEST` | Forward pass correctness | Compares backend tensor outputs against CPU reference implementation |
| `MODE_PERF` | Performance benchmarking | Measures operation execution duration and throughput |
| `MODE_GRAD` | Backward pass gradient check | Validates backpropagation gradients via finite differences ("grad" mode) |

### Backend Validation Flow

The validation process ensures that specialized hardware backends produce results within acceptable error thresholds of the reference CPU implementation. The framework utilizes `ggml_backend_tensor_set` to initialize device memory [tests/test-backend-ops.cpp:86-132]() and executes computational graphs via `ggml_backend_graph_compute`.

Title: "Backend Operation Validation Flow"
```mermaid
graph LR
    subgraph "Test Execution"
        Input["test_case subclass<br/>(e.g. test_mul_mat)"]
        Init["init_tensor_uniform<br/>Random data generation"]
        Forward["ggml_new_graph<br/>ggml_cgraph build"]
        Compute["ggml_backend_graph_compute<br/>Execute on Device"]
        Validate["Validation Logic<br/>Reference Comparison"]
    end
    
    subgraph "Backend Entities"
        CPU["ggml-cpu.c<br/>Reference"]
        CUDA["ggml-cuda.cu<br/>Accelerator"]
        Vulkan["ggml-vulkan.cpp<br/>Accelerator"]
        Metal["ggml-metal.m<br/>Accelerator"]
    end
    
    subgraph "Validation Functions"
        NMSE["nmse()<br/>Normalized MSE"]
        JDST["jdst()<br/>Jaccard distance"]
        MAA["mean_abs_asymm()<br/>Asymmetric error"]
    end
    
    Input --> Init
    Init --> Forward
    Forward --> Compute
    
    Compute --> CPU
    Compute --> CUDA
    Compute --> Vulkan
    Compute --> Metal
    
    CPU --> Validate
    CUDA --> Validate
    Vulkan --> Validate
    Metal --> Validate
    
    Validate --> NMSE
    Validate --> JDST
    Validate --> MAA
```
Sources: [tests/test-backend-ops.cpp:1-11](), [tests/test-backend-ops.cpp:54-144](), [src/ggml-backend.cpp:215-227]()

### Error Metrics and Tensor Initialization

The framework employs multiple validation error metrics depending on the operation type:
*   **Normalized Mean Squared Error (NMSE)**: Used for continuous tensor comparison, calculating squared error normalized by reference variance.
*   **Jaccard Distance**: Used for discrete or index-based outputs (e.g., `GGML_OP_ARGSORT`, `GGML_OP_TOP_K`).
*   **Mean Absolute Asymmetry**: Used during finite difference gradient checks.

Test tensors are populated using parallel random generation routines via `init_tensor_uniform` [tests/test-backend-ops.cpp:78-111](). For quantized tensors, block-based chunk quantization is executed via `ggml_quantize_chunk` supporting optional importance matrices (`imatrix`) [tests/test-backend-ops.cpp:113-160]().

Sources: [tests/test-backend-ops.cpp:1-188]()

## Quantization Function Testing and Performance

The `test-quantize-fns` and `test-quantize-perf` suites validate the correctness and throughput of GGML's extensive quantization formats (including Q4_0, Q8_0, K-quants, and I-quants). 

*   **Round-trip Accuracy**: Verifies that dequantizing quantized blocks yields values within expected precision bounds relative to floating-point originals.
*   **Performance Benchmarking**: Measures SIMD-optimized vector dot products (`ggml_vec_dot_*`) and conversion routines across CPU instruction sets (AVX2, AVX512, ARM NEON, SVE) detected at build time [tests/CMakeLists.txt:4-119]().

Sources: [tests/test-quantize-fns.cpp:1-30](), [tests/test-quantize-perf.cpp:1-30](), [tests/CMakeLists.txt:4-119]()

## Optimization and Gradient Testing

### Gradient Validation (`test-grad0`)
GGML supports automatic differentiation [include/ggml.h:13-17](). The `test-grad0` suite validates gradient computation by comparing analytical gradients generated during graph execution against numerical estimates derived via the method of finite differences.

### Optimization Testing (`test-opt`)
The `test-opt` suite validates optimization algorithms including SGD and AdamW [tests/test-opt.cpp:60-67]() using synthetic supervised datasets (`ggml_opt_dataset_init`) [tests/test-opt.cpp:68-86](). It initializes static computation graphs, configures optimizer parameters (`ggml_opt_params`), executes training iterations, and verifies that model weights converge to minimize the loss function [tests/test-opt.cpp:100-153]().

Sources: [tests/test-opt.cpp:1-179](), [src/ggml-opt.cpp:1-190](), [include/ggml-opt.h:1-200]()

## Custom Operation Testing (`test-customop`)

The `test-customop` executable validates user-defined custom operations registered via `ggml_map_custom1`, `ggml_map_custom2`, `ggml_map_custom3`, and `ggml_map_custom` [tests/test-customop.c:185-269](). 

Key aspects validated include:
*   Correct callback invocation with matching input tensor counts and user data pointers [tests/test-customop.c:36-128]().
*   Thread-safe parallel execution (`ith`, `nth` worker partitioning) across custom compute kernels [tests/test-customop.c:50-54]().
*   Direct tensor memory access and mutation safety [tests/test-customop.c:43-44]().

Sources: [tests/test-customop.c:1-300]()

## Continuous Integration (CI) and Validation Methodologies

Continuous integration pipelines automate building and testing across diverse operating systems and hardware accelerators using GitHub Actions and shell orchestrators (`ci/run.sh`) [ci/run.sh:1-20]().

### Shader Compilation and Vulkan Verification
For GPU backends such as Vulkan, shader generation and compilation are integral parts of the test and build workflow. The `vulkan-shaders-gen.cpp` utility compiles GLSL compute shaders (e.g., `mul_mm.comp`, `mul_mmq.comp`, `mul_mm_cm2.comp`) into SPIR-V headers [src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:1-78](). The CI framework enforces strict subprocess failure checks on shader compilation to prevent malformed SPIR-V binaries from propagating [src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:38-40](). Furthermore, device architectures (such as AMD RDNA/GCN, Intel Xe, NVIDIA Turing/Ampere, and Qualcomm Adreno) are probed at runtime to select specialized cooperative matrix or subgroup execution paths [src/ggml-vulkan/ggml-vulkan.cpp:3-144]().

### CTest Orchestration
CI jobs run `ctest` in both Debug and Release configurations [ci/run.sh:154-199](). Debug builds compile with assertions enabled (`-UNDEBUG`) [tests/CMakeLists.txt:160](), while performance-intensive tests or optimization benchmarks are managed via CTest filter flags (`-E "test-opt|test-backend-ops"`) [ci/run.sh:164-196]().

Sources: [ci/run.sh:1-210](), [tests/CMakeLists.txt:159-179](), [src/ggml-vulkan/ggml-vulkan.cpp:3-144](), [src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:1-78]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ggml-backend.h](include/ggml-backend.h)
- [include/ggml-rpc.h](include/ggml-rpc.h)
- [include/ggml.h](include/ggml.h)
- [src/ggml-alloc.c](src/ggml-alloc.c)
- [src/ggml-backend-impl.h](src/ggml-backend-impl.h)
- [src/ggml-backend-meta.cpp](src/ggml-backend-meta.cpp)
- [src/ggml-backend.cpp](src/ggml-backend.cpp)
- [src/ggml-common.h](src/ggml-common.h)
- [src/ggml-cpu/ggml-cpu.c](src/ggml-cpu/ggml-cpu.c)
- [src/ggml-cpu/ops.cpp](src/ggml-cpu/ops.cpp)
- [src/ggml-cpu/ops.h](src/ggml-cpu/ops.h)
- [src/ggml-impl.h](src/ggml-impl.h)
- [src/ggml-quants.c](src/ggml-quants.c)
- [src/ggml-quants.h](src/ggml-quants.h)
- [src/ggml-rpc/ggml-rpc.cpp](src/ggml-rpc/ggml-rpc.cpp)
- [src/ggml.c](src/ggml.c)
- [tests/test-quantize-fns.cpp](tests/test-quantize-fns.cpp)
- [tests/test-quantize-perf.cpp](tests/test-quantize-perf.cpp)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the GGML library. It serves as a technical reference for onboarding engineers to understand the implementation details, data structures, and data flow of the system.

## Core Entities

### `ggml_tensor`
The fundamental multi-dimensional array structure supporting up to 4 dimensions. It stores metadata such as shape (`ne`), strides in bytes (`nb`), data type (`type`), operation type (`op`), op parameters (`op_params`), and pointers to source tensors (`src`).
*   **Implementation**: Defined in `include/ggml.h`.
*   **Code Pointer**: [include/ggml.h:43-72]()

### `ggml_cgraph` (Computation Graph)
A directed acyclic graph (DAG) representing a sequence of tensor operations. It is used to coordinate execution across backends for both forward and backward passes.
*   **Implementation**: Defined in `include/ggml.h`.
*   **Key Functions**: Graph building and execution routines in `src/ggml.c`.
*   **Code Pointer**: [src/ggml.c:57-70]()

### `ggml_backend`
A polymorphic interface abstracting hardware-specific acceleration (CPU, CUDA, Metal, Vulkan, RPC, etc.). It manages device memory via buffer types and executes computation graphs.
*   **Implementation**: Defined in `include/ggml-backend.h`.
*   **Code Pointer**: [include/ggml-backend.h:24-31]()

### `ggml_tallocr` and `ggml_dyn_tallocr`
Sequential and dynamic tensor allocators used to assign memory addresses within backend buffers (`ggml_backend_buffer_t`) with zero-allocation runtime overhead.
*   **Implementation**: Defined in `src/ggml-alloc.c`.
*   **Code Pointer**: [src/ggml-alloc.c:58-89]()

Sources: [include/ggml.h:43-72](), [src/ggml.c:57-70](), [include/ggml-backend.h:24-31](), [src/ggml-alloc.c:58-89]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **NE** | Number of Elements. Refers to the `ne` array in `ggml_tensor` representing tensor dimensions. | [include/ggml.h:125-139]() |
| **NB** | Number of Bytes (Strides). Distance in bytes between elements along each tensor dimension. | [include/ggml.h:125-139]() |
| **QK** | Quantization Block Size. The number of weights grouped into a single quantized block (e.g., QK4_0 for Q4_0). | [src/ggml-quants.c:37-43]() |
| **MMQ** | Matrix-Matrix Quantized. Specialized CUDA/GPU kernels for multiplying quantized weight matrices. | [src/ggml-cuda/mmq.cuh:1-12]() |
| **MMVQ** | Matrix-Vector Quantized. Optimized kernels for matrix-vector multiplication with quantized weights. | [src/ggml-cuda/mmvq.cu:1-10]() |
| **GGUF** | GGML Universal Format. The binary format used for model serialization, headers, and metadata. | [include/ggml.h:43-44]() |
| **Imatrix** | Importance Matrix. A tensor storing sensitivity weights used to guide optimal quantization. | [src/ggml-quants.c:90-107]() |
| **CANN** | Compute Architecture for Neural Networks. Huawei backend integration for Ascend NPUs. | [src/ggml-backend-reg.cpp:1-50]() |
| **SYCL** | Cross-platform abstraction layer for Intel OneAPI and other accelerators. | [src/ggml-backend-reg.cpp:1-50]() |
| **RPC** | Remote Procedure Call. Distributed execution backend allowing computation on remote servers. | [src/ggml-rpc/ggml-rpc.cpp:57-83]() |

Sources: [include/ggml.h:43-44](), [include/ggml.h:125-139](), [src/ggml-quants.c:37-43](), [src/ggml-rpc/ggml-rpc.cpp:57-83]()

---

## Domain Concepts

### Block-Based Quantization
GGML compresses model weights by grouping contiguous blocks of values (`QK` elements) into a shared scale (and optional offset), reducing memory bandwidth requirements during inference.

Diagram: Quantization Pipeline Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["OriginalFloatWeights"]
        B["QuantizationStrategyQ4_0"]
        C["CompressedModelBuffer"]
    end

    subgraph "Code Entity Space"
        A --> D["quantize_row_q4_0_ref()"]
        B --> E["enum ggml_type"]
        D --> F["struct block_q4_0"]
        E --> D
        F --> G["ggml_backend_tensor_set()"]
    end
```
Sources: [src/ggml-quants.c:110-145](), [src/ggml-backend.cpp:34-46]()

### Memory Management and Buffer Allocation
GGML uses static buffer planning and graph allocators (`ggml_gallocr`) to eliminate runtime allocations during graph execution. Tensors are mapped to chunks within backend buffer types (`ggml_backend_buffer_type_t`).

Diagram: Backend Buffer Allocation Planning
```mermaid
graph TD
    subgraph "Natural Language Space"
        H1["'AllocateTensorList'"]
        H2["'BufferPlanCreation'"]
    end

    subgraph "Code Entity Space"
        H1 --> B1["ggml_backend_buft_alloc_buffer_n()"]
        B1 --> B2["ggml_backend_buft_alloc_buffer_n_plan()"]
        B2 --> B3["ggml_tallocr_alloc()"]
        B3 --> B4["struct ggml_backend_buffer"]
    end
```
Sources: [src/ggml-backend.cpp:49-89](), [src/ggml-alloc.c:58-89]()

Sources for section: [src/ggml-quants.c:110-145](), [src/ggml-backend.cpp:34-89](), [src/ggml-alloc.c:58-89]()