<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/ggml · page 7 Glossary · fetched 2026-11-18 -->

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