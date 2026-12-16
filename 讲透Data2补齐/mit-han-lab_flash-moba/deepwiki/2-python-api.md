<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/flash-moba · page 2 Python API · fetched 2026-11-22 -->

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [csrc/flash_moba_binding.cpp](csrc/flash_moba_binding.cpp)

</details>



The `flash_moba` package provides a high-level Python interface for executing Mixture-of-Blocks Attention (MoBA). This interface is designed to be familiar to users of FlashAttention while exposing specific controls for the MoBA sparse pattern discovery and execution phases. The API primarily operates on variable-length sequences packed into single tensors to eliminate padding overhead.

### Overview of the Public Interface

The public API is exposed through the root `flash_moba` package and is implemented across several specialized modules. The core functionality is divided into three primary functions that handle the end-to-end attention pipeline or its constituent parts.

| Function | Purpose |
| :--- | :--- |
| `flash_moba_varlen_func` | The primary entry point. Combines pattern discovery (Top-K selection) and sparse attention execution in one call. |
| `flash_topk_varlen_func` | The "Pattern Discovery" phase. Computes which blocks of keys should be attended to by which blocks of queries. |
| `flash_moba_attn_varlen_func` | The "Execution" phase. Performs the actual sparse attention computation given a pre-computed block pattern. |

**System Entry Points and Code Entities**

The following diagram illustrates how the Python API functions map to the underlying C++ bindings and CUDA subsystems.

```mermaid
graph TD
    subgraph "Python API Space"
        A["flash_moba_varlen_func"]
        B["flash_topk_varlen_func"]
        C["flash_moba_attn_varlen_func"]
        D["flash_topk_mean_pool"]
    end

    subgraph "C++ Binding Space (flash_moba_cuda)"
        E["moba_fused_topk"]
        F["moba_fwd"]
        G["moba_bwd"]
    end

    A --> B
    A --> C
    B --> E
    C --> F
    C --> G
    B -.-> D
```
Sources: [flash_moba/flash_moba_interface.py:42-166](), [csrc/flash_moba_binding.cpp:6-10]()

---

### Core Attention Functions

The core of the library consists of three functions defined in `flash_moba/flash_moba_interface.py`. These functions manage the lifecycle of a MoBA attention operation, including handling the `cu_seqlens` (cumulative sequence lengths) packing format and dispatching to the `flash_moba_cuda` extension.

*   **End-to-End Execution**: `flash_moba_varlen_func` simplifies the user experience by wrapping the pattern discovery and attention execution. It automatically manages intermediate tensors like `moba_col_offsets` and `moba_row_indices`.
*   **Pattern Discovery**: `flash_topk_varlen_func` isolates the selection logic, allowing users to inspect or reuse the sparse attention mask.
*   **Sparse Execution**: `flash_moba_attn_varlen_func` is an autograd-enabled function that performs the high-performance CUDA kernels for the sparse forward and backward passes.

For details, see [Core Attention Functions](#2.1).

Sources: [flash_moba/flash_moba_interface.py:42-166](), [README.md:37-166]()

---

### Triton Mean Pooling Kernel

Before the Top-K selection can occur, the library must condense the key sequence into block-level representatives. This is handled by `flash_topk_mean_pool`, a specialized Triton kernel.

*   **Aggregation**: It performs mean-pooling on key vectors within each `moba_chunk_size` block.
*   **Variable Length Support**: It utilizes `cu_seqlens` to ensure pooling does not cross sequence boundaries in a packed batch.
*   **Optimization**: The kernel is autotuned to ensure maximum throughput across different hardware configurations and block sizes.

For details, see [Triton Mean Pooling Kernel](#2.2).

Sources: [flash_moba/triton_mean_pool.py:1-10]() (referenced via architectural design)

---

### Utility Modules

The `flash_moba.utils` sub-package contains supporting logic for benchmarking, testing, and integrating FlashMoBA into larger training frameworks.

**Component Interaction Map**

The following diagram shows how utility modules support the main API functions.

```mermaid
graph LR
    subgraph "Utilities"
        U1["utils.bert_padding"]
        U2["utils.distributed"]
        U3["utils.benchmark"]
        U4["utils.testing"]
    end

    subgraph "Core API"
        API["flash_moba_varlen_func"]
    end

    U1 -- "pad/unpad_input" --> API
    U4 -- "generate_qkv" --> API
    API -- "latency/flops" --> U3
```

*   **Distributed**: Provides `all_gather_raw` and `reduce_scatter_raw` for sequence-parallel training.
*   **Data Handling**: `bert_padding` provides helpers to convert between padded tensors and the `varlen` format required by the kernels.
*   **Validation**: `testing` and `benchmark` provide the standard harness for verifying numerical correctness against reference implementations and measuring TFLOPS.

For details, see [Utility Modules](#2.3).

Sources: [flash_moba/utils/distributed.py:1-20](), [flash_moba/utils/bert_padding.py:1-20](), [flash_moba/utils/benchmark.py:1-20]()

---

