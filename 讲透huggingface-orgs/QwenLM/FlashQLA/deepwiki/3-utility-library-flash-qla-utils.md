<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/FlashQLA · page 3 Utility Library (flash_qla/utils) · fetched 2026-11-18 -->

# Utility Library (flash_qla/utils)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_qla/utils/__init__.py](flash_qla/utils/__init__.py)
- [flash_qla/utils/index.py](flash_qla/utils/index.py)

</details>



The `flash_qla/utils` directory contains a suite of shared utility modules that support the core Gated Delta Rule (GDR) operator and its associated testing infrastructure. These utilities handle essential tasks such as variable-length sequence packing, chunk-based indexing for memory management, mathematical normalization, and performance profiling.

By centralizing these helpers, the codebase ensures consistency between the high-level PyTorch autograd interface and the low-level TileLang kernels.

### Module Relationship Overview

The following diagram illustrates how the utility modules bridge the gap between raw input tensors and the structured data required by the GDR kernels.

**Utility Library Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        A["Raw Tensors (B, L, H, D)"]
        B["cu_seqlens / indices"]
    end

    subgraph "flash_qla/utils"
        direction TB
        subgraph "Tensor Helpers"
            C["pack / unpack (pack.py)"]
            D["prepare_chunk_indices (index.py)"]
            E["tensor_cache (index.py)"]
            F["input_guard (contiguous.py)"]
        end
        subgraph "Math"
            G["l2norm (math.py)"]
        end
        subgraph "Profiling"
            H["profile() (profiler.py)"]
        end
    end

    subgraph "Core Operator (flash_qla/ops)"
        I["fused_chunk_gdr_fwd"]
        J["fused_chunk_gdr_bwd"]
    end

    A --> F
    F --> C
    B --> D
    C --> I
    D --> E
    E --> I
    G --> I
    I --> H
    J --> H
```
Sources: [flash_qla/utils/__init__.py:4-24]()

---

### Tensor Helpers: Packing, Indexing, and Math

The operator relies on specific data layouts to achieve high performance on SM90, SM100, and SM120 hardware, particularly when dealing with variable-length sequences and chunked computation.

*   **Sequence Handling**: The `pack.py` module provides functions like `pack`, `unpack`, and `pad_and_reshape` to transform tensors between standard batch formats and the packed formats required for efficient kernel execution [flash_qla/utils/__init__.py:5](). It also includes specialized logic like `fill_last_chunk_of_g` to handle boundary conditions in gated sequences [flash_qla/utils/__init__.py:16]().
*   **Chunk Bookkeeping**: The `index.py` module manages the complexity of chunked processing. It provides `prepare_chunk_indices` and `prepare_chunk_offsets` to calculate memory offsets for each chunk in a sequence [flash_qla/utils/index.py:85-96](), [flash_qla/utils/index.py:99-107](). A `tensor_cache` decorator is utilized to avoid redundant allocations and speed up metadata calculation during repeated iterations or CUDA graph capture [flash_qla/utils/index.py:11-76]().
*   **Mathematical Ops**: The `math.py` module provides the `l2norm` function along with its forward and backward variants (`l2norm_fwd`, `l2norm_bwd`), which are used for query and key normalization within the attention mechanism [flash_qla/utils/__init__.py:6](), [flash_qla/utils/__init__.py:17-19]().
*   **Memory Safety**: The `contiguous.py` module provides the `input_guard` helper to ensure input tensors meet the alignment and contiguity requirements of the underlying kernels [flash_qla/utils/__init__.py:8](), [flash_qla/utils/__init__.py:23]().

**Indexing Logic for Variable Length Sequences**
```mermaid
graph LR
    subgraph "index.py Entities"
        CU["cu_seqlens"]
        PL["prepare_lens"]
        PCI["prepare_chunk_indices"]
        PCO["prepare_chunk_offsets"]
        TC["@tensor_cache"]
    end

    CU --> PL
    PL --> PCI
    PL --> PCO
    TC -. "wraps" .-> PCI
    TC -. "wraps" .-> PCO
    
    PCI --> OUT1["[BatchIdx, ChunkIdxInSeq]"]
    PCO --> OUT2["[ChunkOffsets, TotalChunks]"]
```
Sources: [flash_qla/utils/index.py:79-107]()

For detailed documentation on these functions and their parameters, see **[Tensor Helpers: Packing, Indexing, and Math](#3.1)**.

Sources: [flash_qla/utils/__init__.py:5-8](), [flash_qla/utils/__init__.py:13-23](), [flash_qla/utils/index.py:11-107]()

---

### Profiling Utilities

To maintain the performance advantages of the optimized kernels, the library includes a unified profiling interface in `profiler.py`.

*   **Unified Profiling**: The `profile()` function acts as a wrapper around both `torch.profiler` and `tilelang.profiler.do_bench` [flash_qla/utils/__init__.py:4](), [flash_qla/utils/__init__.py:12]().
*   **Kernel Breakdown**: This utility is used extensively in `test_gdr_unit.py` and the `profile/profile_gdr.py` scripts to produce per-kernel timing breakdowns, allowing developers to identify bottlenecks in specific stages like the KKT solve or the fused forward pass.

For details on how to use the profiling tools and interpret their output, see **[Profiling Utilities](#3.2)**.

Sources: [flash_qla/utils/__init__.py:4](), [flash_qla/utils/__init__.py:12]()

---

### Exported Symbols Reference

The following table summarizes the primary entities exported by the `flash_qla.utils` package:

| Symbol | File | Purpose |
| :--- | :--- | :--- |
| `pack` / `unpack` | `pack.py` | Converts between padded and packed sequence formats. |
| `pad_and_reshape` | `pack.py` | Prepares tensors for chunked processing by ensuring compatible shapes. |
| `fill_last_chunk_of_g` | `pack.py` | Handles gate tensor padding for partial chunks. |
| `prepare_chunk_indices`| `index.py` | Computes indexing metadata for variable-length chunking. |
| `prepare_chunk_offsets`| `index.py` | Calculates global chunk offsets for flat memory access. |
| `tensor_cache` | `index.py` | Decorator to cache tensor outputs and support CUDA graph capture. |
| `l2norm` | `math.py` | Standard L2 normalization for Q/K tensors. |
| `input_guard` | `contiguous.py` | Validates tensor contiguity and memory layout. |
| `profile` | `profiler.py` | Main entry point for benchmarking and kernel profiling. |

Sources: [flash_qla/utils/__init__.py:11-24](), [flash_qla/utils/index.py:11-107]()

---

