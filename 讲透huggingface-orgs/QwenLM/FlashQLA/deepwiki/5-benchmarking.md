<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/FlashQLA · page 5 Benchmarking · fetched 2026-11-18 -->

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/bench_gated_delta_rule.py](benchmark/bench_gated_delta_rule.py)
- [benchmark/benchmark_results_5090.txt](benchmark/benchmark_results_5090.txt)
- [benchmark/benchmark_results_GB200.txt](benchmark/benchmark_results_GB200.txt)
- [benchmark/benchmark_results_H200.txt](benchmark/benchmark_results_H200.txt)
- [benchmark/benchmark_results_pro6000.txt](benchmark/benchmark_results_pro6000.txt)
- [profile/profile_gdr.py](profile/profile_gdr.py)

</details>



This page provides an overview of the FlashQLA benchmark suite, covering the performance measurement methodology and high-level results for the Gated Delta Rule operator. The suite evaluates FlashQLA against industry-standard baselines across a variety of model configurations and sequence lengths typical of the Qwen3.5 family, including the latest Blackwell-based hardware (GB200, RTX 5090, and RTX PRO 6000).

FlashQLA consistently demonstrates significant performance improvements over baseline implementations, particularly in Tensor Parallel (TP) configurations where the number of heads per GPU is small but sequence lengths are large.

### Performance Overview

The benchmarking suite measures the execution time of both forward and backward passes (where supported by hardware). It compares FlashQLA against two primary baselines:
1.  **FLA (Flash Linear Attention)**: A high-quality implementation of linear attention operators.
2.  **FlashInfer**: A high-performance inference library for LLMs.

On NVIDIA H200 GPUs, FlashQLA achieves up to **5.16× speedup** over FlashInfer and **2.81× speedup** over FLA in forward pass scenarios for large-scale models like Qwen3.5-397B under TP8 configurations [benchmark/benchmark_results_H200.txt:11-11](). On the next-generation NVIDIA GB200 (Blackwell SM100) hardware, FlashQLA reaches up to **5.82× speedup** over FlashInfer and **3.95× speedup** over FLA [benchmark/benchmark_results_GB200.txt:11-11](). 

For Blackwell SM120 hardware (RTX 5090 and RTX PRO 6000), FlashQLA provides specialized forward-only kernels. On the RTX 5090, speedups reach **8.01× vs FlashInfer** and **2.26× vs FLA** for TP8 workloads [benchmark/benchmark_results_5090.txt:11-11](). On the RTX PRO 6000, speedups reach **6.31× vs FlashInfer** and **2.58× vs FLA** [benchmark/benchmark_results_pro6000.txt:11-11]().

### Benchmark Suite Structure

The benchmarking infrastructure is designed to simulate production workloads for the Qwen3.5 model family, ranging from 0.8B to 397B parameters [benchmark/bench_gated_delta_rule.py:72-82](). It utilizes `tilelang.profiler.do_bench` to ensure accurate CUDA timing by handling warmups and multiple repetitions [benchmark/bench_gated_delta_rule.py:321-321]().

#### System Components Association

The following diagram illustrates how the benchmarking script interacts with the core FlashQLA library and external baselines.

**Benchmarking Entity Map**
```mermaid
graph TD
    subgraph "Benchmark_Harness"
        B["bench_gated_delta_rule.py"]
        PC["prepare_tensors"]
        BF["bench_fwd"]
        BB["bench_bwd"]
    end

    subgraph "FlashQLA_Target"
        QLAF["qla_fwd"]
        QLAB["qla_bwd"]
    end

    subgraph "Baselines"
        FLAF["fla_fwd"]
        FLAB["fla_bwd"]
        FIF["fi_fwd"]
    end

    B --> PC
    B --> BF
    B --> BB
    BF --> QLAF
    BF --> FLAF
    BF --> FIF
    BB --> QLAB
    BB --> FLAB
    
    QLAF -- "calls" --> f1["chunk_gated_delta_rule_fwd"]
    QLAB -- "calls" --> f2["chunk_gated_delta_rule_bwd"]
    FIF -- "calls" --> f3["flashinfer.gdn_prefill"]
```
Sources: [benchmark/bench_gated_delta_rule.py:18-34](), [benchmark/bench_gated_delta_rule.py:250-255](), [benchmark/bench_gated_delta_rule.py:333-338]()

### Key Benchmarking Features

*   **Variable Length Support**: Benchmarks use `cu_seqlens` and random sequence length generation to handle batches with sequences of different lengths, reflecting real-world inference and training scenarios [benchmark/bench_gated_delta_rule.py:54-69]().
*   **SWA Masking**: The suite simulates Sliding Window Attention (SWA) by applying a ratio-based mask to the gate tensor `g`, ensuring the kernels are tested under representative sparsity patterns [benchmark/bench_gated_delta_rule.py:236-240]().
*   **TP Configuration Scaling**: Tests cover configurations from TP1 (full heads on one card) to TP8 (heads split across 8 cards), which is critical for understanding the operator's efficiency as the number of heads per GPU decreases [benchmark/bench_gated_delta_rule.py:72-80]().
*   **Hardware Specificity**: The suite distinguishes between SM90/SM100 (forward and backward) and SM120 (forward-only) capabilities [benchmark/benchmark_results_5090.txt:8-8]().

### Performance Data Flow

The benchmark script orchestrates data preparation and execution, then aggregates results into a comparative format.

**Data Flow in Performance Measurement**
```mermaid
graph LR
    subgraph "Data_Preparation"
        M["ModelConfig"] --> T["prepare_tensors"]
        S["SeqLenConfig"] --> T
    end

    subgraph "Execution_Profiling"
        T --> DB["tilelang.profiler.do_bench"]
        DB --> Q["qla_fwd/bwd"]
        DB --> F["fla_fwd/bwd"]
        DB --> FI["fi_fwd"]
    end

    subgraph "Reporting"
        Q --> R["Speedup_vs_Baselines"]
        F --> R
        FI --> R
    end
```
Sources: [benchmark/bench_gated_delta_rule.py:185-187](), [benchmark/bench_gated_delta_rule.py:321-321](), [benchmark/benchmark_results_H200.txt:9-11]()

---

### Detailed Documentation

For more specific information on the benchmarking process and the full dataset, refer to the following child pages:

#### [Benchmark Script (bench_gated_delta_rule.py)](#5.1)
Details the implementation of the benchmark harness in `benchmark/bench_gated_delta_rule.py`, including tensor preparation using `prepare_tensors` [benchmark/bench_gated_delta_rule.py:184-186](), the comparison logic for forward and backward passes, and the specific Qwen3.5 model configurations used for evaluation.

#### [Performance Results: H200, GB200, RTX 5090, and RTX PRO 6000](#5.2)
A comprehensive breakdown of performance metrics collected across multiple GPU architectures. This includes results for H200 [benchmark/benchmark_results_H200.txt:1-50](), GB200 [benchmark/benchmark_results_GB200.txt:1-50](), RTX 5090 [benchmark/benchmark_results_5090.txt:1-50](), and RTX PRO 6000 [benchmark/benchmark_results_pro6000.txt:1-50](). It covers speedup ratios, latency measurements for various sequence lengths (up to 256k), and the library versions (torch, fla, flashinfer, tilelang) used for each environment.

Sources: [benchmark/bench_gated_delta_rule.py:1-400](), [benchmark/benchmark_results_H200.txt:1-100](), [benchmark/benchmark_results_GB200.txt:1-100](), [benchmark/benchmark_results_5090.txt:1-100](), [benchmark/benchmark_results_pro6000.txt:1-100]()

---

