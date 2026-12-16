<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MSA · page 3 CuTe-DSL Stack: Block-Sparse Attention · fetched 2026-12-14 -->

# CuTe-DSL Stack: Block-Sparse Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/fmha_sm100/cute/README.md](python/fmha_sm100/cute/README.md)
- [python/fmha_sm100/cute/interface.py](python/fmha_sm100/cute/interface.py)
- [python/fmha_sm100/cute/src/sm100/__init__.py](python/fmha_sm100/cute/src/sm100/__init__.py)
- [python/fmha_sm100/cute/src/sm100/fwd/__init__.py](python/fmha_sm100/cute/src/sm100/fwd/__init__.py)

</details>



The **CuTe-DSL Stack** is a specialized high-performance path within the MSA library designed for block-sparse attention patterns on NVIDIA SM100 architecture. Unlike the dense JIT stack, this stack utilizes NVIDIA's CuTe library and a Domain Specific Language (DSL) approach to implement complex sparse data movement and warp-specialized scheduling. It supports a variety of numerical formats including BF16, FP8, and experimental 4-bit (NVFP4/FP4) quantization for KV caches.

The stack is optimized for both **prefill** (large query chunks) and **decode** (single query per head) scenarios, utilizing a Compressed Sparse Row (CSR) metadata model to map queries to their relevant KV blocks.

### System Architecture Overview

The following diagram illustrates the relationship between the high-level Python interface and the underlying CuTe-DSL components.

**CuTe-DSL Component Map**
```mermaid
graph TD
    subgraph "Public API Layer"
        SAF["sparse_atten_func"]
        SDP["SparseDecodePagedAttentionWrapper"]
        SNAF["sparse_atten_nvfp4_kv_func"]
    end

    subgraph "Metadata & Scheduling"
        CSR["build_k2q_csr"]
        DS["build_decode_schedule"]
        TS["Tile Schedulers (LPT/Varlen/CLC)"]
    end

    subgraph "Kernel Layer (CuTe-DSL)"
        FWD["SparseAttentionForwardSm100"]
        NVFWD["SparseAttentionForwardNvfp4KvSm100"]
        DEC["atten_fwd.py (Decode)"]
        IDX["FP4 Indexer"]
    end

    SAF --> CSR
    SAF --> FWD
    SNAF --> NVFWD
    SDP --> DS
    SDP --> DEC
    FWD --> TS
    NVFWD --> TS
```
Sources: [python/fmha_sm100/cute/interface.py:9-43](), [python/fmha_sm100/cute/README.md:14-24]()

---

### Supported Configurations and Dtypes

The CuTe-DSL stack is highly specialized for specific hardware and tensor shapes.

| Feature | Support Specification |
| :--- | :--- |
| **Head Dimension** | Fixed at `D=128` |
| **GQA Ratios** | `qhead_per_kv` in `{1, 2, 4, 8, 16}` |
| **Sparse TopK** | `topK` in `{4, 8, 16, 32}` with `blk_kv=128` |
| **Prefill Dtypes** | BF16, FP8 (E4M3), NVFP4 (4-bit) |
| **Decode Dtypes** | FP8 (E4M3) |

Sources: [python/fmha_sm100/cute/interface.py:51-54](), [python/fmha_sm100/cute/README.md:30-41]()

---

### CSR Metadata Model

The stack operates on a block-sparse basis where the sparsity is defined by mapping query blocks to KV blocks. This is represented using a CSR (Compressed Sparse Row) format:
- **`q2k_indices`**: The initial mapping (usually from a proxy pass) of query blocks to their top-K KV blocks.
- **`k2q_row_ptr` & `k2q_q_indices`**: The inverted CSR metadata that the kernels consume to efficiently iterate over queries that need to attend to specific KV tiles.

For details on building and utilizing these indices, see [CSR Metadata: Building and Using Sparse Indices](#3.5).

Sources: [python/fmha_sm100/cute/interface.py:17-21](), [python/fmha_sm100/cute/README.md:147-152]()

---

### Prefill vs. Decode Split

The stack differentiates between prefill and decode through distinct entrypoints and scheduling logic:

1.  **Prefill (Forward)**: Handled by `sparse_atten_func`. It supports variable-length sequences (`cu_seqlens_q`) and uses a tile-based scheduler to distribute work across the GPU. It can process large query spans attending to sparse KV blocks.
2.  **Decode**: Managed by the `SparseDecodePagedAttentionWrapper`. This path is optimized for the low-latency requirements of single-token generation, supporting paged FP8 KV caches and a specialized Split-KV "combine" pass to maximize throughput.

For details on the public entrypoints, see [Public Interface: sparse_atten_func and SparseDecodePagedAttentionWrapper](#3.1).

Sources: [python/fmha_sm100/cute/interface.py:10-12](), [python/fmha_sm100/cute/README.md:137-175]()

---

### Core Components (Child Pages)

#### [Public Interface: sparse_atten_func and SparseDecodePagedAttentionWrapper](#3.1)
The primary Python entrypoints. Covers the contract for `sparse_atten_func` (prefill) and the lifecycle of the `SparseDecodePagedAttentionWrapper` (plan/run).

#### [Sparse Forward Kernels: BF16, FP8, and NVFP4](#3.2)
Deep dive into the `SparseAttentionForwardSm100` classes. Details on warp specialization, TMA (Tensor Memory Accelerator) usage, and the pipeline stages for different dtypes.

#### [Paged FP8 Decode Kernel and Decode Schedule](#3.3)
Focuses on the decode-specific path, including the `build_decode_schedule` logic and the `combine` kernel used for Split-KV reduction.

#### [Tile Schedulers: Static, Persistent, and CLC](#3.4)
Explains how work is partitioned across CTAs. Covers the `SingleTileVarlenScheduler` and the hardware-accelerated Cluster Launch Control (CLC).

#### [CSR Metadata: Building and Using Sparse Indices](#3.5)
Details the `build_k2q_csr` process, which converts `q2k` mappings into the CSR format required by the SM100 kernels.

#### [FP4 Indexer: Block-Score Computation](#3.6)
Covers the `fp4_indexer_block_scores` kernel, which computes the importance scores for KV blocks using 4-bit quantization.

#### [Quantization Utilities: NVFP4 and FP8](#3.7)
Helpers for managing quantized tensors, including the `Nvfp4QuantizedTensor` dataclass and swizzling logic for scale layouts.

#### [CuTe-DSL Common Utilities](#3.8)
Low-level shared infrastructure such as `PagedKVManager`, mbarrier wrappers, and fast math intrinsics.

---

