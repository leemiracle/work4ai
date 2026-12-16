<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/ggml · page 2 Core Architecture · fetched 2026-11-19 -->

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

