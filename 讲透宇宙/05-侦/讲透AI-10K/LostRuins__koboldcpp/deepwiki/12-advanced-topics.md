<!-- source: DeepWiki mcp.deepwiki.com · repo LostRuins/koboldcpp · page 12 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-cpu.h](ggml/include/ggml-cpu.h)
- [ggml/include/ggml.h](ggml/include/ggml.h)
- [ggml/src/ggml-alloc.c](ggml/src/ggml-alloc.c)
- [ggml/src/ggml-cpu/ggml-cpu.c](ggml/src/ggml-cpu/ggml-cpu.c)
- [ggml/src/ggml-cpu/ggml-cpu.cpp](ggml/src/ggml-cpu/ggml-cpu.cpp)
- [ggml/src/ggml-cpu/ops.cpp](ggml/src/ggml-cpu/ops.cpp)
- [ggml/src/ggml-cpu/ops.h](ggml/src/ggml-cpu/ops.h)
- [ggml/src/ggml-impl.h](ggml/src/ggml-impl.h)
- [ggml/src/ggml.c](ggml/src/ggml.c)

</details>



This section covers advanced features and optimization techniques in KoboldCpp designed for power users, developers, and those seeking to maximize performance or customize behavior. These topics dive into the internal mechanics of the `llama.cpp` core and the KoboldCpp orchestration layer.

The advanced topics include:
- **Graph Optimization and Reuse** ([Graph Optimization and Reuse](#12.1)) — Computation graph caching and topology matching for improved performance.
- **Custom Sampling Pipelines** ([Custom Sampling Pipelines](#12.2)) — Building and configuring custom token sampling chains including DRY, XTC, and Mirostat.
- **Flash Attention Implementation** ([Flash Attention Implementation](#12.3)) — High-performance attention kernels across CUDA, Vulkan, and Metal backends.
- **Quantized Matrix Multiplication (MMQ)** ([Quantized Matrix Multiplication (MMQ)](#12.4)) — Specialized kernels for quantization-aware matrix math on various hardware.

For information about basic model loading, see [Quick Start Guide](#1.2). For hardware acceleration configuration, see [Hardware Acceleration](#5).

## Inference Graph and Memory Management

KoboldCpp leverages a sophisticated computation graph system where operations are organized into a `ggml_cgraph` [ggml/include/ggml.h:61](). The system optimizes execution by reusing graph structures and input tensors when possible.

### Graph Reuse Optimization

To minimize the overhead of rebuilding computation graphs for every request, KoboldCpp implements logic to determine if an existing graph can be reused. This is handled by the `ggml_graph_plan` function [ggml/include/ggml-cpu.h:66-69]() which prepares a `ggml_cplan` [ggml/include/ggml-cpu.h:12-25]() for computation. The `ggml_graph_next_uid` function [ggml/src/ggml.c:61-74]() generates unique IDs for graph nodes, aiding in tracking and reuse.

**Diagram: Graph Component Architecture**

```mermaid
graph TD
    subgraph "Graph Control"
        CTX["ggml_context"]
        CGRAPH["ggml_cgraph"]
        CPLAN["ggml_cplan"]
    end

    subgraph "Graph Operations"
        OP_DUP["GGML_OP_DUP"]
        OP_ADD["GGML_OP_ADD"]
        OP_MUL_MAT["GGML_OP_MUL_MAT"]
    end

    subgraph "Optimization Logic"
        GRAPH_PLAN["ggml_graph_plan()"]
        GRAPH_COMPUTE["ggml_graph_compute()"]
        CAN_INPLACE["ggml_op_can_inplace()"]
    end

    CTX --> CGRAPH
    CGRAPH --> GRAPH_PLAN
    GRAPH_PLAN --> CPLAN
    CPLAN --> GRAPH_COMPUTE
    CGRAPH --> OP_DUP
    CGRAPH --> OP_ADD
    CGRAPH --> OP_MUL_MAT
    OP_DUP --> CAN_INPLACE
    OP_ADD --> CAN_INPLACE
```
Sources: [ggml/include/ggml.h:61-62](), [ggml/include/ggml-cpu.h:12-25](), [ggml/include/ggml-cpu.h:66-70](), [ggml/src/ggml-alloc.c:22-51]()

For details on how the scheduler optimizes these graphs, see [Graph Optimization and Reuse](#12.1).

### KV Cache Architecture

The KV (Key-Value) cache is central to efficient inference. KoboldCpp supports multiple implementation variants, managed by the `ggml_alloc` system [ggml/src/ggml-alloc.c:1-4](). The allocator can handle dynamic tensor allocation and manage free blocks within memory chunks [ggml/src/ggml-alloc.c:110-119]().

Sources: [ggml/src/ggml-alloc.c:1-4](), [ggml/src/ggml-alloc.c:110-119]()

## Advanced Sampling Control

KoboldCpp provides a highly configurable sampling system that transforms raw logits into a probability distribution. The sampling pipeline is defined in `llama_context` and can include a chain of specialized samplers.

### Sampler Chain and Order

The sampling order is critical for output quality. Users can configure the `sampler_order` to determine when filters like `Top-K`, `Min-P`, or `XTC` are applied. The system uses `llama_sampler_chain` to manage these sequences.

**Diagram: Logit to Token Pipeline**

```mermaid
graph LR
    subgraph "Raw Output"
        LOGITS["Logits Tensor"]
    end

    subgraph "Sampler Chain"
        TEMP["Temperature"]
        TOPK["Top-K"]
        MINP["Min-P"]
        XTC["XTC Sampler"]
        DRY["DRY Sampler"]
    end

    subgraph "Constraints"
        GBNF["GBNF Grammar"]
    end

    LOGITS --> TEMP
    TEMP --> TOPK
    TOPK --> MINP
    MINP --> XTC
    XTC --> DRY
    DRY --> GBNF
    GBNF --> TOKEN["Selected Token ID"]
```

For a deep dive into configuring these algorithms, see [Custom Sampling Pipelines](#12.2).

## Hardware Optimization Kernels

To achieve maximum performance on modern GPUs, KoboldCpp utilizes specialized kernels for attention and matrix multiplication.

### Flash Attention

Flash Attention significantly reduces memory bandwidth requirements during the self-attention phase. The `ggml_compute_forward_flash_attn_ext` function [ggml/src/ggml-cpu/ops.h:89]() is responsible for computing this operation.

For algorithm details and backend-specific implementation, see [Flash Attention Implementation](#12.3).

### Quantized Matrix Multiplication (MMQ)

MMQ kernels allow for direct multiplication of quantized tensors (e.g., `Q4_K` or `Q8_0`) without full dequantization to 16-bit floats. This is essential for maintaining high throughput on memory-constrained devices. The `ggml_type_traits_cpu` structure [ggml/include/ggml-cpu.h:117-122]() defines traits for different data types, including `vec_dot` functions for vectorized dot products, which are crucial for MMQ. The `ggml_vec_dot_q1_0_q8_0` function [ggml/src/ggml-cpu/ggml-cpu.c:231]() is an example of a quantized dot product implementation.

For details on tile-based computation and tensor core usage, see [Quantized Matrix Multiplication (MMQ)](#12.4).

Sources: [ggml/src/ggml-cpu/ops.h:89](), [ggml/include/ggml-cpu.h:117-122](), [ggml/src/ggml-cpu/ggml-cpu.c:231]()

---

