<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.cpp · page 4 GGML Tensor Library · fetched 2026-11-26 -->

# GGML Tensor Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml.h](ggml/include/ggml.h)
- [ggml/src/ggml-alloc.c](ggml/src/ggml-alloc.c)
- [ggml/src/ggml-cpu/ggml-cpu.c](ggml/src/ggml-cpu/ggml-cpu.c)
- [ggml/src/ggml-cpu/ops.cpp](ggml/src/ggml-cpu/ops.cpp)
- [ggml/src/ggml-cpu/ops.h](ggml/src/ggml-cpu/ops.h)
- [ggml/src/ggml-impl.h](ggml/src/ggml-impl.h)
- [ggml/src/ggml.c](ggml/src/ggml.c)
- [tests/test-alloc.cpp](tests/test-alloc.cpp)

</details>



## Purpose and Scope

This page provides a high-level overview of the GGML library (`ggml/`), which serves as the foundation tensor computation engine and runtime substrate for `llama.cpp`. GGML enables efficient multi-dimensional tensor operations, computation graph orchestration, and backend hardware abstraction critical for high-performance large language model (LLM) inference.

As a parent page, this documentation covers the architecture, core components, and integration approach of GGML. Deep dives into its internal mechanics and backend implementations are delegated to child pages:

- **[GGML Core Architecture](#4.1)** — Explores tensors (`ggml_tensor`), operations, computation graphs (`ggml_cgraph`), memory allocators (`ggml-alloc`), the GGUF binary format, and the optimizer (`ggml-opt`).
- **[Backend System and Registration](#4.2)** — Describes the unified backend plugin framework, dynamic backend loading, device management, and registration mechanics (`ggml-backend-reg`).
- **[CPU Backend Implementation](#4.3)** — Details the CPU backend across diverse architectures (x64, ARM, RISC-V, s390x, LoongArch), SIMD optimizations, KleidiAI support, weight repacking strategies, and specialized SGEMM in llamafile.
- **[Quantization in GGML](#4.4)** — Covers the type system for quantized tensors, various quant formats, dequantization techniques, and tooling (`gguf-py` quants.py).

Sources: `ggml/include/ggml.h:1-30`(), `ggml/src/ggml.c:1-15`()

---

## What GGML Is

GGML is a lightweight C library, augmented with C++ backend implementations, designed to provide a minimal yet powerful tensor computation substrate primarily for machine learning inference. Its core capabilities include:

- **Multi-dimensional tensors** (`ggml_tensor`): Supports up to 4-dimensional tensors with native floating-point types like FP32, FP16, BF16, as well as an extensive set of block quantized formats optimized for memory and compute efficiency `[ggml/include/ggml.h:49-71]()`, `[ggml/src/ggml-cpu/ggml-cpu.c:215-240]()`.

- **Tensor operations**: Implements a broad range of tensor operators (`enum ggml_op`) including element-wise arithmetic, matrix multiplication, transpositions, convolutions, and advanced fused ops for neural network primitives `[ggml/src/ggml-cpu/ops.h:29-93]()`, `[ggml/src/ggml-cpu/ops.cpp:15-44]()`.

- **Computation graphs** (`ggml_cgraph`): Graph-based representation where tensors and operations form nodes in a directed acyclic graph. This allows controlled, reusable forward and backward computations with pre-planned memory allocations `[ggml/include/ggml.h:50-60]()`.

- **Hardware abstraction**: Defines a modular backend interface to support execution on CPUs, GPUs, and accelerators. It manages devices, memory buffers, and scheduling uniformly across diverse hardware `[ggml/src/ggml.c:5-9]()`.

### GGML Role in llama.cpp

GGML acts as the core numeric foundation underneath `llama.cpp`, powering model loading, inference execution, efficient memory management, and quantized tensor operations. Its design aligns with `llama.cpp`'s goals of low latency, cross-platform portability, and small memory footprint.

Sources: `ggml/include/ggml.h:1-190`(), `ggml/src/ggml-cpu/ggml-cpu.c:215-240`()

---

## Core Architecture and Compute Model

The GGML core runtime operates around context-based computation graph evaluation:

1. **Context** (`ggml_context`): A pre-allocated memory arena managing all tensor and graph metadata allocations to avoid runtime heap overhead.

2. **Tensors** (`ggml_tensor`): Multi-dimensional arrays storing data pointers, shape dimensions (`ne`), strides (`nb`), data type, and links to input tensors forming computational dependencies `[ggml/include/ggml.h:117-170]()`.

3. **Operations and Graphs**: Users build computation graphs by connecting operations producing tensors. Each tensor node holds references to its source tensors to maintain the graph structure (`ggml_cgraph`).

4. **Execution**: Graphs are planned for memory usage and parallel execution across available threads and devices. Execution happens via graph compute routines managed by backend allocators like `ggml_tallocr` and `ggml_dyn_tallocr` `[ggml/src/ggml-alloc.c:58-130]()`.

### GGML Compute Flow

```mermaid
sequenceDiagram
    participant User as "UserCode"
    participant CTX as "ggml_context"
    participant T as "ggml_tensor"
    participant G as "ggml_cgraph"
    participant B as "ggml_backend_t"

    User->>CTX: "ggml_init(params)"
    Note over CTX: "Allocates memory buffer."

    User->>T: "ggml_new_tensor_1d(ctx, type, size)"
    Note over T: "Creates tensor header and data."

    User->>T: "ggml_mul(ctx, a, b)"
    Note over T: "Returns new tensor node for multiplication."

    User->>G: "ggml_new_graph(ctx)"
    User->>G: "ggml_build_forward_expand(gf, output_tensor)"
    Note over G: "Expands computation graph from output."

    User->>B: "ggml_graph_compute_with_ctx(ctx, &gf, n_threads)"
    Note over B: "Plans and executes graph."

    B-->>User: "Computed output tensor."
```

Sources: `ggml/include/ggml.h:35-190`(), `ggml/src/ggml-alloc.c:58-130`()

For detailed discussion on tensor layout, graph planning, autodiff support, and memory management, see the [GGML Core Architecture](#4.1) child page.

---

## Backend System and Registration

GGML provides a unified, extensible backend framework abstracting hardware specifics to support multiple devices and buffer types:

- **Backend Devices** (`ggml_backend_dev_t`): Represent physical or virtual compute units such as CPUs or GPUs. Provide methods to query device type and capabilities `[tests/test-alloc.cpp:115-128]()`.

- **Backend Buffer Types** (`ggml_backend_buffer_type_t`): Describe buffer allocation semantics, alignment, maximum sizes, and memory management for tensor data on devices `[tests/test-alloc.cpp:37-88]()`.

- **Backend Buffers** (`ggml_backend_buffer_t`): Concrete memory allocations on devices used to store tensor data `[tests/test-alloc.cpp:43-48]()`.

- **Backends** (`ggml_backend_t`): Encapsulate execution logic including graph planning and computation tailored to the underlying device and buffer types `[tests/test-alloc.cpp:130-173]()`.

### GGML Backend Abstraction

```mermaid
classDiagram
    class ggml_backend_dev_t {
        +"iface.get_type()"
        +"iface.supports_op()"
    }

    class ggml_backend_buffer_type_t {
        +"iface.alloc_buffer()"
        +"iface.get_alignment()"
        +"iface.get_max_size()"
    }

    class ggml_backend_buffer_t {
        +size_t size
        +void* base
    }

    class ggml_backend_t {
        +"iface.graph_compute()"
    }

    ggml_backend_dev_t "1" -- "*" ggml_backend_buffer_type_t : "supports"
    ggml_backend_buffer_type_t "1" -- "*" ggml_backend_buffer_t : "creates"
    ggml_backend_t "1" -- "1" ggml_backend_dev_t : "executes on"
```

Sources: `tests/test-alloc.cpp:35-173`()

Dynamic backend registration allows built-in and external backends to be discovered and integrated at runtime, enabling support for emerging accelerators or specialized hardware without modifying the core codebase. For implementation details, see the [Backend System and Registration](#4.2) child page.

---

## CPU Backend Implementation

The CPU backend is the primary reference execution engine in GGML, providing multi-threaded and SIMD-optimized computation:

- **Multi-Architecture Support**: Supports diverse architectures including x86_64, ARM (with NEON and SVE), RISC-V, s390x, and LoongArch processors `[ggml/src/ggml-cpu/ggml-cpu.c:46-56]()`.

- **Thread Pool and Scheduling**: Implements a thread pool abstraction and compute configuration to schedule parallel execution across CPU cores efficiently `[ggml/src/ggml-cpu/ggml-cpu.c:207-213]()`.

- **SIMD-Optimized Kernels**: Provides highly optimized routines for vector operations, quantized dot-products, and matrix multiplications leveraging architecture-specific instruction sets via `ggml_vec_dot_t` and related traits `[ggml/src/ggml-cpu/ggml-cpu.c:218-240]()`.

- **Third-Party Integrations**: Supports integration with KleidiAI optimizations, llamafile SGEMM algorithms (`ggml/src/ggml-cpu/llamafile/sgemm.h`), and weight repacking strategies to maximize performance `[ggml/src/ggml-cpu/ggml-cpu.c:50-52]()`.

### CPU Backend Key Components

```mermaid
classDiagram
    class ggml_backend_cpu_context {
        +int n_threads
        +ggml_threadpool_t threadpool
    }

    class ggml_type_traits_cpu {
        +ggml_from_float_t from_float
        +ggml_vec_dot_t vec_dot
        +enum ggml_type vec_dot_type
        +int nrows
    }

    ggml_type_traits_cpu "1" -- "*" ggml_backend_cpu_context : "processed by"
```

Sources: `ggml/src/ggml-cpu/ggml-cpu.c:46-240`()

Comprehensive details on CPU backend ISA variants, SIMD utilization, threading control, and backend-internal optimizations appear in the [CPU Backend Implementation](#4.3) child page.

---

## Quantization in GGML

GGML employs an advanced block quantization framework to compress tensor data for memory reduction and faster inference:

- **Quantization Formats**: Supports a variety of quantized types such as `Q4_0`, `Q2_0`, `Q8_0`, and K-quant variants. These formats pack multiple values into efficient blocks using scale factors and bit packing `[ggml/src/ggml-cpu/ggml-cpu.c:218-240]()`.

- **Dequantization and Accelerated Dot Products**: Registered CPU type traits (`ggml_type_traits_cpu`) provide conversion functions and fused dot-product kernels that operate directly on quantized representations to avoid expensive runtime conversions `[ggml/src/ggml-cpu/ggml-cpu.c:218-240]()`.

- **Quantization Tooling**: Python tools under `gguf-py` enable analysis and conversion of quantized data formats facilitating usage and experimentation.

### Quantization Conceptual Flow

```mermaid
flowchart LR
    RawFP32Weights["Raw FP32 Weights"]
    Quantization["Block Quantization"]
    QuantizedWeights["Quantized Weights"]
    Dequantization["Dequantization or Fused Dot Product"]
    Execution["Efficient Tensor Operations"]

    RawFP32Weights --> Quantization --> QuantizedWeights --> Dequantization --> Execution
```

Sources: `ggml/src/ggml-cpu/ggml-cpu.c:218-240`()

A complete explanation of the quantization type system, numeric properties, and implementation techniques is available in the [Quantization in GGML](#4.4) child page.

---

## Summary Diagram: From Natural Language Space to Code Entity Space in GGML

This diagram maps key conceptual components of GGML to major code entities and files, bridging the user's understanding from natural language descriptions to concrete code elements.

```mermaid
graph TB
    NL_TensorOps["Tensor Operations"]
    NL_Tensors["Multi-dimensional Tensors"]
    NL_Graphs["Computation Graphs"]
    NL_Backends["Hardware Backends"]
    NL_Quantization["Quantization System"]

    Code_ggml_h["ggml/include/ggml.h"]
    Code_ggml_c["ggml/src/ggml.c"]
    Code_ggml_cpu_c["ggml/src/ggml-cpu/ggml-cpu.c"]
    Code_ggml_alloc_c["ggml/src/ggml-alloc.c"]
    Code_test_alloc_cpp["tests/test-alloc.cpp"]

    NL_TensorOps --> Code_ggml_h : "Defines struct ggml_tensor, enum ggml_op"
    NL_Tensors --> Code_ggml_h : "Tensors and memory layout"
    NL_Graphs --> Code_ggml_c : "Graph execution, planning"
    NL_Backends --> Code_test_alloc_cpp : "Backend buffer and device abstractions"
    NL_Quantization --> Code_ggml_cpu_c : "Quant types and kernels"

    Code_ggml_h --> Code_ggml_c : "Implements core tensor & graph"
    Code_ggml_alloc_c --> Code_ggml_c : "Memory allocator"
```

Sources: `ggml/include/ggml.h:1-190`(), `ggml/src/ggml.c:1-75`(), `ggml/src/ggml-cpu/ggml-cpu.c:215-240`(), `ggml/src/ggml-alloc.c:50-130`(), `tests/test-alloc.cpp:35-173`()

---

For deep technical insights into GGML’s internals, please follow the links to the child pages:

- [GGML Core Architecture](#4.1)
- [Backend System and Registration](#4.2)
- [CPU Backend Implementation](#4.3)
- [Quantization in GGML](#4.4)

---

