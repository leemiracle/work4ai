<!-- source: DeepWiki mcp.deepwiki.com · repo thu-ml/SageAttention · page 6 Performance and Benchmarking · fetched 2026-11-17 -->

# Performance and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/H800_hd128.png](assets/H800_hd128.png)
- [assets/H800_hd64.png](assets/H800_hd64.png)
- [bench/README.md](bench/README.md)
- [bench/bench_baseline.py](bench/bench_baseline.py)
- [bench/bench_qk_int8_pv_fp16_cuda.py](bench/bench_qk_int8_pv_fp16_cuda.py)
- [bench/bench_qk_int8_pv_fp16_triton.py](bench/bench_qk_int8_pv_fp16_triton.py)
- [bench/bench_qk_int8_pv_fp8_cuda.py](bench/bench_qk_int8_pv_fp8_cuda.py)

</details>



## Overview

The benchmarking system in SageAttention provides a comprehensive suite of tools to evaluate the performance of optimized attention kernels across multiple NVIDIA GPU architectures (Ampere, Ada Lovelace, Hopper, and Blackwell). It measures computational throughput in **TOPS** (Tera Operations Per Second) for the core attention computation, enabling direct comparisons against state-of-the-art baselines like FlashAttention2 and FlashAttention3.

For detailed information on the specific sub-topics, please refer to the following child pages:
- **[Benchmarking Setup](#6.1)**: Explains the scripts, command-line arguments, and environmental requirements.
- **[Performance Analysis](#6.2)**: Analyzes TOPS measurements, quantization overhead, and the impact of accumulation strategies.
- **[Hardware-Specific Results](#6.3)**: Provides detailed performance charts and data for RTX 4090, A100, H100, and other GPUs.

Sources: [bench/README.md:1-63]()

## Benchmarking Architecture

The benchmarking suite is structured to target specific hardware capabilities by dispatching to architecture-specific modules (e.g., `_qattn_sm80`, `_qattn_sm89`). Each script facilitates testing across varying sequence lengths, batch sizes, and head dimensions.

### System Entity Mapping

```mermaid
flowchart TD
    subgraph "Benchmark Entry Points"
        Script1["bench_qk_int8_pv_fp16_cuda.py"]
        Script2["bench_qk_int8_pv_fp8_cuda.py"]
        Script3["bench_baseline.py"]
    end

    subgraph "SageAttention Core Dispatch"
        Core["sageattention/core.py"]
        SM80["sageattention._qattn_sm80"]
        SM89["sageattention._qattn_sm89"]
        SM90["sageattention._qattn_sm90"]
    end

    subgraph "External Baselines"
        FA2["FlashAttention 2"]
        FA3["FlashAttention 3"]
        SDPA["torch.nn.functional.scaled_dot_product_attention"]
    end

    Script1 --> SM80
    Script2 --> SM89
    Script2 --> SM90
    Script3 --> FA2
    Script3 --> SDPA
    
    SM80 --> Kernel1["qk_int8_sv_f16_accum_f16_attn"]
    SM89 --> Kernel2["qk_int8_sv_f8_accum_f16_attn_inst_buf"]
```

Sources: [bench/bench_qk_int8_pv_fp16_cuda.py:4-31](), [bench/bench_qk_int8_pv_fp8_cuda.py:4-63](), [bench/bench_baseline.py:1-23]()

## Benchmarking Methodology

SageAttention benchmarks follow a standardized protocol to ensure reproducibility and accuracy:

1.  **Warm-up**: The kernel is executed 5 times to eliminate cold-start latency and trigger GPU frequency scaling [bench/bench_qk_int8_pv_fp16_cuda.py:56-56]().
2.  **Execution**: The `flash_attn.utils.benchmark.benchmark_forward` utility is used to run the kernel for 100 iterations, providing a mean execution time [bench/bench_qk_int8_pv_fp16_cuda.py:58-58]().
3.  **Throughput Calculation**: Throughput is calculated based on theoretical FLOPs for the attention operation:
    *   **Non-Causal**: $4 \times B \times H \times D \times L^2$
    *   **Causal**: $2 \times B \times H \times D \times L^2$ (halved to account for the mask)
    *   Final TOPS = $FLOPs / (Time \times 10^{12})$ [bench/bench_qk_int8_pv_fp16_cuda.py:39-59]().

For details, see **[Benchmarking Setup](#6.1)**.

## Key Performance Factors

Performance is highly dependent on the choice of quantization granularity and accumulation precision:

*   **Quantization Granularity**: Controlled via `--quant_gran`. Options include `per_warp` and `per_thread`, which affect how scale tensors are indexed and applied during the kernel execution [bench/bench_qk_int8_pv_fp16_cuda.py:12-12]().
*   **Accumulation Precision**: Controlled via `--pv_accum_dtype`. Strategies like `fp32+fp16` (SageAttention2++) utilize a two-level accumulation to balance speed and numerical stability [bench/README.md:19-19]().
*   **Fusing Operations**: On Ada/Hopper architectures, the `--fused_v` flag allows testing of kernels that fuse V-scaling directly into the attention loop [bench/bench_qk_int8_pv_fp8_cuda.py:27-27]().

For details, see **[Performance Analysis](#6.2)**.

## Performance Across Architectures

SageAttention demonstrates significant speedups over standard FP16/BF16 baselines:

| Architecture | Implementation | Target Baseline | Peak Speedup |
| :--- | :--- | :--- | :--- |
| **RTX 4090 (SM89)** | INT8 QK + FP8 PV | FlashAttention2 | ~2.1x |
| **H100 (SM90)** | INT8 QK + FP8 PV | FlashAttention3 | ~1.5x |
| **A100 (SM80)** | INT8 QK + FP16 PV | FlashAttention2 | ~2.0x |

### Throughput Calculation Logic

```mermaid
graph LR
    subgraph "Metric Calculation"
        direction TB
        A["Batch, Heads, Dim, SeqLen"] --> B["Theoretical FLOPs"]
        C["benchmark_forward()"] --> D["Mean Time (ms)"]
        B & D --> E["TOPS (TFLOPS)"]
    end

    subgraph "Kernel Inputs"
        direction TB
        Q["Int8 Q"]
        K["Int8 K"]
        V["FP8/FP16 V"]
        Scales["Q/K Scales"]
    end

    E -.-> |"Represents"| Kernel["Attention Kernel Throughput"]
```

Note that the TOPS results reported in benchmarks typically refer only to the attention kernel itself, excluding the quantization and smoothing overhead [bench/README.md:63-63]().

For details, see **[Hardware-Specific Results](#6.3)**.

Sources: [bench/README.md:30-63](), [bench/bench_qk_int8_pv_fp8_cuda.py:36-36]()

---

