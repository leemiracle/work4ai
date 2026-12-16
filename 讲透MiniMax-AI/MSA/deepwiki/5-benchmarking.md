<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MSA · page 5 Benchmarking · fetched 2026-12-14 -->

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_sparse_attention_ops.py](benchmarks/bench_sparse_attention_ops.py)
- [python/fmha_sm100/bench_utils.py](python/fmha_sm100/bench_utils.py)
- [python/fmha_sm100/cute/example.py](python/fmha_sm100/cute/example.py)

</details>



The MSA library provides a comprehensive benchmarking infrastructure designed to measure the performance of its dual JIT-compiled stacks on SM100 hardware. This infrastructure allows for detailed performance sweeps across different attention modes (dense, paged, sparse), data types (BF16, FP8, NVFP4), and sequence lengths.

The benchmarking suite is primarily divided into a high-level sweep script for the **csrc JIT stack** and specialized benchmark entry points for the **CuTe-DSL stack**.

### Infrastructure Overview

The benchmarking system relies on a set of core utilities to ensure accurate and reproducible results on high-performance GPUs.

*   **`bench_utils.py`**: Contains the foundational `bench_gpu_time` function, which uses CUDA events for timing and implements L2 cache flushing to simulate "cold" cache conditions [python/fmha_sm100/bench_utils.py:23-47](). It also provides `attention_tflops` to calculate throughput based on sequence lengths and causality [python/fmha_sm100/bench_utils.py:115-133]().
*   **Metrics**: The library tracks performance using **TFLOPS** (Tera-floating point operations per second) for compute-bound prefill kernels and **MBU** (Memory Bandwidth Utilization) for memory-bound decode kernels [benchmarks/bench_sparse_attention_ops.py:110-121]().

### Core Benchmarking Entities

The following diagram illustrates the relationship between the benchmarking scripts and the underlying code entities they measure.

**Benchmarking Architecture**
```mermaid
graph TD
    subgraph "Benchmarking Entrypoints"
        B1["bench_sparse_attention_ops.py"]
        B2["test_sparse_atten.py --benchmark"]
        B3["test_fp4_indexer.py"]
    end

    subgraph "Core API Layer"
        API1["fmha_sm100_plan"]
        API2["fmha_sm100"]
        API3["sparse_atten_func"]
        API4["SparseDecodePagedAttentionWrapper"]
    end

    subgraph "Backend Stacks"
        S1["csrc JIT (Dense/Paged)"]
        S2["CuTe-DSL (Sparse/NVFP4)"]
    end

    B1 --> API1
    B1 --> API2
    B1 --> API3
    
    B2 --> API3
    B2 --> API4
    
    API1 & API2 --> S1
    API3 & API4 --> S2
```
Sources: [benchmarks/bench_sparse_attention_ops.py:41-43](), [python/fmha_sm100/cute/example.py:42-43]().

---

### Main Sweep Benchmark: `bench_sparse_attention_ops.py`

This script serves as the primary tool for performance regression and comparison. It mirrors the layout of reference implementations to allow for row-for-row validation [benchmarks/bench_sparse_attention_ops.py:5-9]().

The benchmark is organized into several functional sections:
*   **Prefill**: Ragged dense attention with support for various Tensor Parallel (TP) head configurations [benchmarks/bench_sparse_attention_ops.py:14-14]().
*   **Paged Prefill**: Dense attention using page-table indirection [benchmarks/bench_sparse_attention_ops.py:15-15]().
*   **Sparse Prefill**: Block-sparse attention focusing on the top-K pages, supporting BF16, FP8, and NVFP4 [benchmarks/bench_sparse_attention_ops.py:16-16]().
*   **Decode Paths**: Includes standard, paged, and sparse decode variants, primarily measured via MBU [benchmarks/bench_sparse_attention_ops.py:17-19]().

For a detailed guide on CLI flags, output formats (TSV), and preset CI invocations, see **[bench_sparse_attention_ops.py: Full Sweep Benchmark](#5.1)**.

---

### CuTe-DSL and Indexer Benchmarks

Specialized benchmarks are integrated directly into the test suite for the CuTe-DSL stack to verify performance during development.

*   **Sparse Attention**: `test_sparse_atten.py` includes a CLI for benchmarking `sparse_atten_func`. It covers specific patterns like sink tokens and evaluates the impact of quantization (NVFP4/FP8) on performance.
*   **FP4 Indexer**: `test_fp4_indexer.py` measures the TFLOPS of the block-score computation kernels, sweeping through different FP4 formats and scale layouts.
*   **End-to-End Flow**: The `example.py` script provides an NVTX-instrumented flow, allowing developers to capture detailed Nsight Systems profiles of the `SparseDecodePagedAttentionWrapper` and CSR metadata building [python/fmha_sm100/cute/example.py:4-30]().

**CuTe-DSL Benchmarking Flow**
```mermaid
graph LR
    subgraph "Input Generation"
        IG1["make_sink_q2k"]
        IG2["build_k2q_csr"]
    end

    subgraph "Execution"
        EX1["sparse_atten_func"]
        EX2["SparseDecodePagedAttentionWrapper.run"]
    end

    subgraph "Profiling"
        P1["NVTX Ranges"]
        P2["bench_gpu_time"]
    end

    IG1 --> IG2
    IG2 --> EX1
    EX1 --> P1
    EX2 --> P1
    P1 --> P2
```
Sources: [python/fmha_sm100/cute/example.py:124-129](), [python/fmha_sm100/cute/example.py:139-184](), [python/fmha_sm100/bench_utils.py:23-32]().

For details on profiling and specialized CuTe-DSL benchmarks, see **[CuTe-DSL Benchmarks: Sparse Attention and FP4 Indexer](#5.2)**.

---
Sources: [benchmarks/bench_sparse_attention_ops.py:1-22](), [python/fmha_sm100/cute/example.py:1-30](), [python/fmha_sm100/bench_utils.py:1-20]().

---

