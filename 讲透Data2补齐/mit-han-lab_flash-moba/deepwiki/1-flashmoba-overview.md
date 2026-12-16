<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/flash-moba · page 1 FlashMoBA Overview · fetched 2026-11-22 -->

# FlashMoBA Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/efficiency.png](assets/efficiency.png)
- [assets/flash_moba_attention.png](assets/flash_moba_attention.png)

</details>



FlashMoBA is a memory-efficient sparse attention mechanism designed to accelerate the training and inference of long-sequence models. It is based on **FlashAttention 2.8.3** and implements the **Mixture-of-Blocks Attention (MoBA)** algorithm [README.md:1-10](). FlashMoBA optimizes attention by partitioning sequences into blocks and selecting only the most relevant blocks for computation, significantly reducing the quadratic complexity of standard attention.

## Core Concepts

FlashMoBA operates on variable-length sequences packed into single tensors, which eliminates wasted computation on padding tokens [README.md:33-35]().

### Mixture-of-Blocks Attention (MoBA)
The MoBA algorithm treats attention as a sparse selection problem. Instead of computing a full dense attention matrix, the system:
1.  Partitions the sequence into blocks of size `moba_chunk_size` [README.md:69]().
2.  Identifies the top-k most important key blocks for each query block using `moba_topk` [README.md:70]().
3.  Executes a specialized sparse attention kernel that only computes interactions for these selected blocks.

### Top-K Block Selection
The selection process involves a two-phase pipeline:
*   **Pattern Discovery:** Using `flash_topk_varlen_func` to compute sparse indices [README.md:88-120]().
*   **Sparse Execution:** Using `flash_moba_attn_varlen_func` to perform the actual scaled dot-product attention using the pre-computed pattern [README.md:122-166]().

For more details on the algorithmic implementation and partitioning, see [Algorithm: Mixture-of-Blocks Attention (MoBA)](#1.2).

## Hardware & Software Requirements

FlashMoBA requires modern NVIDIA hardware and specific software versions to support advanced features like 64-bit offsets in segmented sorting.

| Requirement | Minimum Version | Reason |
| :--- | :--- | :--- |
| **CUDA Toolkit** | 12.9+ | Support for 64-bit offsets in `DeviceSegmentedSort` [README.md:18](). |
| **PyTorch** | 2.8+ | Core framework compatibility [README.md:19](). |
| **OS** | Linux | Supported operating system [README.md:22](). |
| **Build Tools** | `ninja`, `packaging` | Required for efficient parallel compilation [README.md:20-24](). |

For detailed installation instructions, including environment variable configurations, see [Getting Started: Installation & Configuration](#1.1).

## System Architecture

The following diagram illustrates how high-level Python calls map to the underlying CUDA and Triton implementations.

### Component Mapping: API to Implementation
```mermaid
graph TD
    subgraph "Python API (flash_moba/)"
        A["flash_moba_varlen_func"] --> B["flash_topk_varlen_func"]
        A --> C["flash_moba_attn_varlen_func"]
        B --> D["flash_topk_mean_pool (Triton)"]
    end

    subgraph "CUDA C++ Subsystems (csrc/)"
        B --> E["moba_fused_topk (flash_topk_api.cpp)"]
        C --> F["moba_fwd / moba_bwd (flash_moba_api.cpp)"]
        E --> G["DeviceSegmentedSort (CUB/CCCL)"]
        F --> H["Flash_moba_fwd_kernel (flash_fwd_kernel.h)"]
    end

    subgraph "Data Structures"
        I["Flash_moba_fwd_params"]
        J["Fused_topk_params"]
    end

    F -.-> I
    E -.-> J
```
**Sources:** [README.md:37-81](), [flash_moba/flash_moba_interface.py:1-200](), [flash_moba/triton_mean_pool.py:1-50]().

## Code Structure Overview

FlashMoBA is organized into a high-level Python interface and a high-performance CUDA/Triton backend.

### Logical Flow of Data
The diagram below shows the data flow from raw Query/Key/Value tensors to the final sparse attention output.

```mermaid
graph LR
    Q["Q, K, V (Packed Varlen)"] --> Pool["Triton Mean Pooling"]
    Pool --> TopK["Fused Top-K Selection"]
    TopK --> Pattern["Sparse Pattern (Offsets/Indices)"]
    Pattern --> SparseAttn["FlashMoBA Sparse Kernel"]
    Q --> SparseAttn
    SparseAttn --> Out["Output Tensor"]

    subgraph "Pattern Discovery Phase"
        Pool
        TopK
    end

    subgraph "Execution Phase"
        SparseAttn
    end
```
**Sources:** [README.md:37-83](), [flash_moba/flash_moba_interface.py:31-76]().

## Child Page Map

For deep dives into specific areas of the codebase, refer to the following pages:

*   **[Getting Started: Installation & Configuration](#1.1)**: Detailed guide on environment setup, PyPI wheels, and the `setup.py` build system.
*   **[Algorithm: Mixture-of-Blocks Attention (MoBA)](#1.2)**: Comprehensive explanation of the mathematical and algorithmic foundations, including block partitioning and causal masking.
*   **Python API**: Reference for `flash_moba_varlen_func`, Triton kernels, and utility modules.
*   **CUDA Kernel Architecture**: Deep dive into the `csrc/` directory, template instantiations, and CUTLASS integration.
*   **Testing**: Guide to the `tests/` suite and numerical verification against reference implementations.
*   **Benchmarks**: Instructions for running performance and memory benchmarks.

**Sources:** [README.md:1-200](), [LICENSE:1-29]().

---

