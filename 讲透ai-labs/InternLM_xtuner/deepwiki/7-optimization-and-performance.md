<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/xtuner · page 7 Optimization and Performance · fetched 2026-11-19 -->

# Optimization and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/checkpoint-engine.md](docs/design/checkpoint-engine.md)
- [tests/utils/test_internal_metrics.py](tests/utils/test_internal_metrics.py)
- [xtuner/v1/float8/float8_ops.py](xtuner/v1/float8/float8_ops.py)
- [xtuner/v1/ops/__init__.py](xtuner/v1/ops/__init__.py)
- [xtuner/v1/ops/attn_imp.py](xtuner/v1/ops/attn_imp.py)
- [xtuner/v1/ops/comm/__init__.py](xtuner/v1/ops/comm/__init__.py)
- [xtuner/v1/ops/comm/sequence_parallel.py](xtuner/v1/ops/comm/sequence_parallel.py)
- [xtuner/v1/profiler/__init__.py](xtuner/v1/profiler/__init__.py)
- [xtuner/v1/profiler/cuda_profile.py](xtuner/v1/profiler/cuda_profile.py)
- [xtuner/v1/profiler/npu_profile.py](xtuner/v1/profiler/npu_profile.py)
- [xtuner/v1/utils/__init__.py](xtuner/v1/utils/__init__.py)
- [xtuner/v1/utils/internal_metrics.py](xtuner/v1/utils/internal_metrics.py)
- [xtuner/v1/utils/loader.py](xtuner/v1/utils/loader.py)
- [xtuner/v1/utils/misc.py](xtuner/v1/utils/misc.py)

</details>



XTuner is engineered for high-performance training of Large Language Models (LLMs) and Vision-Language Models (VLMs). This page provides a high-level overview of the optimization strategies employed to achieve superior training efficiency, including the legacy module dispatch system, advanced attention implementations, Float8 training and custom ops, runtime patches, profiling, and telemetry metrics.

## Optimization Strategy Overview

XTuner's performance architecture combines memory-efficient precision, custom communication and attention kernels, and runtime profiling hooks.

```mermaid
graph TD
    subgraph "Natural Language / Design Space"
        A["Module Dispatch Strategy"]
        B["Attention & Communication"]
        C["Precision & Quantization"]
        D["Profiling & Telemetry"]
    end

    subgraph "Code Entity Space"
        A --> A1["dispatch_modules()"]
        A1 --> A2["ATTN_DISPATCH_MAPPING"]
        
        B --> B1["flash_attn_varlen_func"]
        B --> B2["ulysses_all_to_all"]
        
        C --> C1["TileWiseFloat8GroupedLinear"]
        C --> C2["ScalingGranularity.TILEWISE"]
        
        D --> D1["TimeProfiler"]
        D --> D2["MemoryProfiler"]
        D --> D3["InternalMetricsRecorder"]
    end

    A1 -.->|"injects"| B1
    C1 -.->|"quantizes"| C2
    D1 -.->|"captures"| D3
```
Sources: [xtuner/v1/ops/__init__.py:1-12](), [xtuner/v1/ops/attn_imp.py:22-29](), [xtuner/v1/utils/internal_metrics.py:80-92](), [xtuner/v1/profiler/cuda_profile.py:33-90]()

## Module Dispatch System

The legacy module dispatch system dynamically replaces standard model components in HuggingFace `transformers` architectures with optimized versions during model initialization without altering original model codebases.

*   **Mappings and Replacements**: Uses `ATTN_DISPATCH_MAPPING`, `VARLEN_ATTN_DISPATCH_MAPPING`, `RMS_DISPATCH_MAPPING`, and `ROTE_DISPATCH_MAPPING` to dynamically inject optimized forward methods and custom kernels.
*   **Per-Model Optimizations**: Tailored integration hooks for Llama, Qwen2, InternLM2, and InternLM3 families.

For details, see [Module Dispatch System](#7.1).

Sources: [xtuner/v1/utils/__init__.py:1-28]()

## Attention Implementations and Optimizations

XTuner provides multiple attention backends, context management tools, and sequence-level parallelism primitives.

*   **Attention Backends**: Supports flash, flex, and eager attention implementations (`attn_impl_mapping`, `get_attn_impl_fn`), along with variable-length attention (`flash_attn_varlen_func`) and GatedDeltaNet.
*   **Sequence Parallelism**: Implements Ulysses all-to-all communication primitives (`ulysses_all_to_all`, `all_to_all_single_autograd`) and sequence sharding utilities (`split_for_sequence_parallel`, `gather_for_sequence_parallel`).
*   **Positional Encodings**: Supports various RoPE variants including yarn, FoPE, and MRoPE.

For details, see [Attention Implementations and Optimizations](#7.2).

Sources: [xtuner/v1/ops/__init__.py:1-22](), [xtuner/v1/ops/attn_imp.py:1-52](), [xtuner/v1/ops/comm/sequence_parallel.py:1-39]()

## Float8 Training and Advanced Optimizers

To drastically lower memory footprints and boost training throughput, XTuner integrates FP8 training workflows and high-performance optimizers.

```mermaid
graph LR
    subgraph "Precision Scaling"
        F8["Float8Tensor"]
        SG["ScalingGranularity.TILEWISE"]
        SB["ScalingGranularity.BLOCKWISE"]
    end

    subgraph "Operations"
        TW["TileWiseFloat8GroupedLinear"]
        FH["Float8Handler"]
    end

    FH --> F8
    F8 --> SG
    F8 --> SB
    TW --> F8
```
Sources: [xtuner/v1/float8/float8_ops.py:6-12](), [tests/utils/test_internal_metrics.py:18-19]()

*   **Float8 System**: Features `TileWiseFloat8Linear`, `TileWiseFloat8GroupedLinear`, and `Float8Handler` supporting `TILEWISE`, `BLOCKWISE`, and `TENSORWISE` scaling granularities with FSDP integration.
*   **Advanced Optimizers**: Includes specialized configurations for Muon and `SwapAdamW` alongside gradient norm utilities.

For details, see [Float8 Training and Advanced Optimizers](#7.3).

Sources: [xtuner/v1/float8/float8_ops.py:1-168](), [tests/utils/test_internal_metrics.py:18-19]()

## Runtime Patches, Profiling, and Metrics

XTuner offers robust developer tools for performance analysis, telemetry recording, and runtime stability enforcement.

*   **Profiling and Diagnostics**: Built-in CUDA and NPU profilers (`TimeProfiler`, `MemoryProfiler`, `profiling_time`, `profiling_memory`) for tracking execution time and CUDA memory snapshots.
*   **Telemetry and Metrics**: `InternalMetricsRecorder` monitors weight RMS norms, attention logits stats, router logits, and load balancing metrics during training loops.
*   **Deterministic Execution**: Environment flags and utilities (`set_deterministic`, `XTUNER_DETERMINISTIC`) enforce deterministic algorithm behavior across distributed ranks.

```mermaid
graph TD
    subgraph "Profiling & Telemetry"
        TP["TimeProfiler"]
        MP["MemoryProfiler"]
        IMR["InternalMetricsRecorder"]
    end

    subgraph "Execution Control"
        SD["set_deterministic()"]
        XD["XTUNER_DETERMINISTIC"]
    end

    TP -->|"dumps trace"| JSON["Chrome Trace JSON"]
    MP -->|"dumps snapshot"| PICKLE["Memory Snapshot Pickle"]
    IMR -->|"records"| METRICS["weight_rms / router_logits"]
    XD --> SD
```
Sources: [xtuner/v1/utils/misc.py:27-60](), [xtuner/v1/utils/internal_metrics.py:80-136](), [xtuner/v1/profiler/cuda_profile.py:33-118]()

For details, see [Runtime Patches, Profiling, and Metrics](#7.4).

Sources: [xtuner/v1/utils/misc.py:27-60](), [xtuner/v1/utils/internal_metrics.py:80-136](), [xtuner/v1/profiler/cuda_profile.py:33-145]()

---

