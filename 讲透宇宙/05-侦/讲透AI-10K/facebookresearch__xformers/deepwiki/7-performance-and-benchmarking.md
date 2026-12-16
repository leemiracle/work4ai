<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/xformers · page 7 Performance and Benchmarking · fetched 2026-11-19 -->

# Performance and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xformers/benchmarks/benchmark_attn_decoding.py](xformers/benchmarks/benchmark_attn_decoding.py)
- [xformers/benchmarks/benchmark_mem_eff_attention.py](xformers/benchmarks/benchmark_mem_eff_attention.py)
- [xformers/benchmarks/utils.py](xformers/benchmarks/utils.py)
- [xformers/profiler/__init__.py](xformers/profiler/__init__.py)
- [xformers/profiler/api.py](xformers/profiler/api.py)
- [xformers/profiler/device_limits.py](xformers/profiler/device_limits.py)
- [xformers/profiler/find_slowest.py](xformers/profiler/find_slowest.py)
- [xformers/profiler/profile_analyzer.py](xformers/profiler/profile_analyzer.py)
- [xformers/profiler/profiler.py](xformers/profiler/profiler.py)

</details>



xFormers provides a comprehensive performance measurement infrastructure consisting of systematic benchmarking frameworks and advanced profiling utilities. These tools enable developers to evaluate operator performance across different hardware, detect regressions, and analyze runtime behavior for optimization.

The benchmarking framework ([Benchmarking Framework](#7.1)) provides utilities for comparing operator implementations and validating optimizations. The profiling tools ([Profiling Tools](#7.2)) leverage PyTorch's native profiling and Nsight integration to analyze kernel execution, memory usage, and hardware utilization.

## Performance Measurement Architecture

The xFormers performance suite bridges high-level test case definitions with low-level hardware metrics.

### System Overview Diagram

```mermaid
graph TB
    subgraph "Benchmarking Framework"
        BENCH_MAIN["benchmark_main_helper()"]
        BENCH_UTILS["xformers.benchmarks.utils"]
        BENCH_CASES["LLM_CASES / VISION_CASES"]
    end
    
    subgraph "Profiling Infrastructure"
        X_PROF["xformers.profiler.profile"]
        PYT_PROF["PyTorchProfiler"]
        NSYS_PROF["NsightProfiler"]
        MEM_PROF["MemSnapshotsProfiler"]
    end
    
    subgraph "Hardware Metrics"
        DEV_LIM["get_device_limits()"]
        ANALYZER["AnalyzedTrace"]
        HFU_MFU["HFU / MFU Calculation"]
    end
    
    subgraph "Outputs"
        CSV_DATA["CSV Serialization"]
        PLOTS["pretty_plot() / pretty_barplot()"]
        TRACES["Chrome Traces / NVTX"]
    end
    
    BENCH_MAIN --> BENCH_UTILS
    BENCH_UTILS --> BENCH_CASES
    BENCH_CASES --> CSV_DATA
    BENCH_UTILS --> PLOTS
    
    X_PROF --> PYT_PROF
    X_PROF --> NSYS_PROF
    X_PROF --> MEM_PROF
    
    PYT_PROF --> ANALYZER
    ANALYZER --> DEV_LIM
    ANALYZER --> HFU_MFU
    HFU_MFU --> TRACES
```

Sources: [xformers/benchmarks/utils.py:123-151](), [xformers/profiler/profiler.py:52-73](), [xformers/profiler/api.py:30-84](), [xformers/profiler/device_limits.py:104-113]()

## Benchmarking Framework Overview

The benchmarking framework provides systematic evaluation tools for comparing operator implementations (e.g., CUTLASS vs. Flash Attention) across diverse shapes and data types.

### Key Components

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Execution Helper** | `benchmark_main_helper` | Orchestrates multi-case benchmarks with CLI support. [xformers/benchmarks/utils.py:438-461]() |
| **Shape Definitions** | `VISION_SHAPES`, `LLM_SHAPES` | Standardized workloads for Transformers. [xformers/benchmarks/benchmark_mem_eff_attention.py:25-69]() |
| **Result Visualization** | `pretty_plot`, `pretty_barplot` | Generates PNG charts for performance comparison. [xformers/benchmarks/utils.py:79-119]() |
| **Persistence** | `_benchmark_results_to_csv` | Stores historical data for regression detection. [xformers/benchmarks/utils.py:284-304]() |

### Command-Line Interface
The framework uses a standardized argument parser to control execution, comparison, and output formatting.
*   `--fn`: Run a specific benchmark function.
*   `--compare`: Compare current results against a baseline (e.g., `pytorch`).
*   `--fail_if_regression`: Enforce performance thresholds in CI.

For detailed information on creating test cases and detecting regressions, see [Benchmarking Framework](#7.1).

Sources: [xformers/benchmarks/utils.py:403-436](), [xformers/benchmarks/benchmark_mem_eff_attention.py:72-77]()

## Profiling Tools Overview

The profiling system provides deep visibility into kernel execution, memory allocation history, and hardware efficiency metrics (HFU/MFU).

### Profiling Tool Mapping

```mermaid
graph LR
    subgraph "User API"
        STEP["xformers.profiler.step()"]
        START["xformers.profiler.profile()"]
    end

    subgraph "Profilers"
        P_PYT["PyTorchProfiler"]
        P_MEM["MemSnapshotsProfiler"]
        P_NSYS["NsightProfiler"]
    end

    subgraph "Analysis Logic"
        K_RES["kineto_results"]
        A_TRACE["AnalyzedTrace"]
        H_LIMITS["DeviceLimit"]
    end

    START --> P_PYT
    START --> P_MEM
    START --> P_NSYS
    STEP --> P_PYT
    
    P_PYT --> K_RES
    K_RES --> A_TRACE
    A_TRACE --> H_LIMITS
```

Sources: [xformers/profiler/api.py:19-27](), [xformers/profiler/profiler.py:65-73](), [xformers/profiler/profile_analyzer.py:119-124]()

### Key Profiling Capabilities

*   **HFU/MFU Analysis**: `AnalyzedTrace` calculates Hardware Flops Utilization (HFU) and Model Flops Utilization (MFU) by comparing trace events against known hardware limits defined in `DEVICE_LIMITS`. [xformers/profiler/profile_analyzer.py:135-153]()
*   **Memory Snapshots**: `MemSnapshotsProfiler` captures allocation history using `torch.cuda.memory._record_memory_history` to identify leaks or fragmentation. [xformers/profiler/profiler.py:160-186]()
*   **Distributed Analysis**: `find_slowest.py` provides utilities to identify stragglers and standard deviation in NCCL vs. computation kernels across ranks. [xformers/profiler/find_slowest.py:44-58]()

### Profiling Usage Example

```python
import xformers.profiler

with xformers.profiler.profile(output_dir="profiles"):
    for i in range(steps):
        train_step()
        xformers.profiler.step()
```

For detailed guidance on interpreting traces and calculating flops utilization, see [Profiling Tools](#7.2).

Sources: [xformers/profiler/api.py:30-63](), [xformers/profiler/device_limits.py:25-101](), [xformers/profiler/profiler.py:113-135]()

---

