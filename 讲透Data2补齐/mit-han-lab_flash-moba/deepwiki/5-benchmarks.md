<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/flash-moba · page 5 Benchmarks · fetched 2026-11-22 -->

# Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_flash_moba.py](benchmarks/bench_flash_moba.py)
- [benchmarks/bench_flash_moba_attn.py](benchmarks/bench_flash_moba_attn.py)
- [benchmarks/bench_flash_moba_memory.py](benchmarks/bench_flash_moba_memory.py)
- [benchmarks/bench_flash_topk.py](benchmarks/bench_flash_topk.py)
- [benchmarks/bench_triton_mean_pool.py](benchmarks/bench_triton_mean_pool.py)
- [benchmarks/bench_varlen_sort.py](benchmarks/bench_varlen_sort.py)

</details>



The `benchmarks/` directory contains a suite of performance measurement scripts designed to evaluate FlashMoBA's throughput, memory efficiency, and the performance of its individual CUDA/Triton components. These benchmarks facilitate comparison against baselines like FlashAttention-2 and the official MoBA implementation.

### Performance Measurement Overview

FlashMoBA utilizes a custom benchmarking harness to ensure high-fidelity measurements. The core logic relies on `flash_moba.utils.benchmark`, which provides utilities for isolated forward and backward pass timing [flash_moba/utils/benchmark.py:1-100]().

The system primarily measures efficiency in **TFLOPs/s**, calculated based on the theoretical FLOPs for dense attention scaled by the actual execution time [benchmarks/bench_flash_moba.py:23-29]().

### Benchmark Categories

The benchmarks are divided into end-to-end performance comparisons and isolated component micro-benchmarks.

#### End-to-End and Attention Benchmarks
These scripts measure the performance of the full MoBA pipeline (Pattern Discovery + Sparse Attention) or the sparse attention kernel in isolation.

*   **`bench_flash_moba.py`**: Compares `flash_moba_varlen_func` against `flash_attn_varlen_func` (FlashAttention-2) [benchmarks/bench_flash_moba.py:113-137](). It sweeps across sequence lengths from 4k to 512k [benchmarks/bench_flash_moba.py:69-69]().
*   **`bench_flash_moba_attn.py`**: Benchmarks the sparse attention execution kernel (`flash_moba_attn_varlen_func`) using pre-computed block indices to isolate kernel performance from the Top-K selection overhead [benchmarks/bench_flash_moba_attn.py:128-142]().
*   **`bench_flash_moba_memory.py`**: Tracks peak GPU memory allocation using `torch.cuda.max_memory_allocated()` to demonstrate the memory savings of the sparse implementation compared to dense baselines [benchmarks/bench_flash_moba_memory.py:111-155]().

For detailed analysis and usage instructions, see [End-to-End and Attention Benchmarks](#5.1).

#### Component Benchmarks
These scripts evaluate the performance of specific stages in the MoBA pipeline.

*   **`bench_flash_topk.py`**: Measures the throughput of the fused Top-K selection kernel (`flash_topk_varlen_func`) [benchmarks/bench_flash_topk.py:70-75]().
*   **`bench_triton_mean_pool.py`**: Compares the Triton-based mean pooling kernel (`flash_topk_mean_pool`) against a vectorized PyTorch reference [benchmarks/bench_triton_mean_pool.py:89-92]().
*   **`bench_varlen_sort.py`**: Benchmarks the segmented sorting utility (`varlen_sort`) used for block organization [benchmarks/bench_varlen_sort.py:35-47]().

For details on interpreting these results, see [Component Benchmarks](#5.2).

### Relationship Between Benchmarks and Code Entities

The following diagram illustrates how the benchmark scripts map to specific functions within the `flash_moba` API and their underlying implementations.

**Benchmark to API Mapping**
```mermaid
graph TD
    subgraph "Benchmark Scripts"
        B1["bench_flash_moba.py"]
        B2["bench_flash_topk.py"]
        B3["bench_triton_mean_pool.py"]
        B4["bench_varlen_sort.py"]
    end

    subgraph "Python API Entities"
        F1["flash_moba_varlen_func"]
        F2["flash_topk_varlen_func"]
        F3["flash_topk_mean_pool"]
        F4["varlen_sort"]
    end

    subgraph "Implementation Space"
        C1["csrc/flash_moba/flash_fwd_kernel.h"]
        C2["csrc/flash_topk/flash_topk_api.cpp"]
        C3["flash_moba/triton_mean_pool.py"]
    end

    B1 --> F1
    B2 --> F2
    B3 --> F3
    B4 --> F4

    F1 --> C1
    F2 --> C2
    F3 --> C3
    F4 --> C2
```
**Sources:** [benchmarks/bench_flash_moba.py:14-15](), [benchmarks/bench_flash_topk.py:8-8](), [benchmarks/bench_triton_mean_pool.py:4-4](), [benchmarks/bench_varlen_sort.py:36-36]().

### Performance Flow Architecture

This diagram shows how data flows through the entities measured by the benchmarks, from input pooling to the final sparse attention result.

**Data Flow in Benchmarked Components**
```mermaid
graph LR
    subgraph "Pattern Discovery"
        IN["Input Q, K"] --> MP["flash_topk_mean_pool"]
        MP --> TK["flash_topk_varlen_func"]
    end

    subgraph "Sorting & Organization"
        TK --> VS["varlen_sort"]
    end

    subgraph "Sparse Execution"
        VS --> ATTN["flash_moba_attn_varlen_func"]
    end

    ATTN --> OUT["Output O"]
```
**Sources:** [benchmarks/bench_flash_moba_attn.py:110-142](), [benchmarks/bench_triton_mean_pool.py:6-61](), [benchmarks/bench_varlen_sort.py:36-36]().

### Benchmark Summary Table

| Script | Measured Entity | Primary Metric | Baseline |
| :--- | :--- | :--- | :--- |
| `bench_flash_moba.py` | `flash_moba_varlen_func` | TFLOPs/s | FlashAttention-2 |
| `bench_flash_moba_attn.py` | `flash_moba_attn_varlen_func` | TFLOPs/s | FlashAttention-2 |
| `bench_flash_moba_memory.py` | Memory Footprint | MiB | FlashAttention-2 / MoBA |
| `bench_flash_topk.py` | `flash_topk_varlen_func` | Latency (ms) | N/A |
| `bench_triton_mean_pool.py` | `flash_topk_mean_pool` | GB/s | PyTorch `index_add_` |
| `bench_varlen_sort.py` | `varlen_sort` | Items/s | `torch.sort` |

**Sources:** [benchmarks/bench_flash_moba.py:23-29](), [benchmarks/bench_flash_moba_memory.py:111-121](), [benchmarks/bench_triton_mean_pool.py:64-75](), [benchmarks/bench_varlen_sort.py:45-62]().

---

