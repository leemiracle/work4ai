<!-- source: DeepWiki mcp.deepwiki.com · repo google/gemmlowp · page 8 Development and Testing · fetched 2026-11-17 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eight_bit_int_gemm/eight_bit_int_gemm.h](eight_bit_int_gemm/eight_bit_int_gemm.h)
- [internal/block_params.h](internal/block_params.h)
- [internal/common.h](internal/common.h)
- [internal/compute.h](internal/compute.h)
- [profiling/instrumentation.h](profiling/instrumentation.h)
- [profiling/profiler.h](profiling/profiler.h)
- [profiling/pthread_everywhere.h](profiling/pthread_everywhere.h)
- [test/benchmark.cc](test/benchmark.cc)
- [test/test.cc](test/test.cc)

</details>



This document covers the tools and frameworks available for testing, profiling, and developing with gemmlowp. It includes the comprehensive test suite for validating GEMM operations, profiling instrumentation for performance analysis, and benchmarking utilities for evaluating performance.

For information about the core GEMM APIs being tested, see [Public APIs](#7). For details about the underlying mathematical validation, see [Mathematical Foundation](#5).

## Testing Framework Architecture

The gemmlowp testing framework provides comprehensive validation of GEMM operations across different implementations, matrix layouts, and parameter combinations. The framework is built around wrapper classes that provide uniform interfaces to different GEMM implementations.

### Test Implementation Wrappers

```mermaid
graph TB
    subgraph "Test Wrapper System"
        TW["Test Wrapper Interface"]
        STW["SingleThreadGemmWrapper"]
        MTW["MultiThreadGemmWrapper"] 
        PGW["PublicGemmWrapper"]
        EBIW["EightBitIntGemmWrapper"]
        REF["ReferenceEightBitIntGemmWrapper"]
    end
    
    subgraph "GEMM Implementations Under Test"
        STG["SingleThreadGemm"]
        MTG["MultiThreadGemm"]
        PUB["public::Gemm"]
        EBI["eight_bit_int_gemm::EightBitIntGemm"]
        REFIMPL["ReferenceEightBitIntGemm"]
    end
    
    subgraph "Test Infrastructure"
        TEST["test_gemm()"]
        STATS["ResultStats"]
        BOUNDS["ResultStatsBounds"]
        VALID["GetResultStats()"]
    end
    
    TW --> STW
    TW --> MTW
    TW --> PGW
    TW --> EBIW
    TW --> REF
    
    STW --> STG
    MTW --> MTG
    PGW --> PUB
    EBIW --> EBI
    REF --> REFIMPL
    
    TEST --> TW
    TEST --> STATS
    STATS --> VALID
    VALID --> BOUNDS
```

The testing system uses several wrapper classes that implement a common interface for testing different GEMM implementations:

- `SingleThreadGemmWrapper` - Tests the single-threaded GEMM engine
- `MultiThreadGemmWrapper` - Tests the multi-threaded GEMM engine  
- `PublicGemmWrapper` - Tests the public API interface
- `EightBitIntGemmWrapper` - Tests the specialized 8-bit integer API
- `ReferenceEightBitIntGemmWrapper` - Provides reference implementation for validation

Sources: [test/test.cc:117-281]()

### Test Parameter Combinations

```mermaid
graph LR
    subgraph "Test Parameters"
        ORDER["Matrix Orders<br/>LhsOrder × RhsOrder × ResultOrder"]
        PARAMS["Offset Parameters<br/>lhs_offset, rhs_offset<br/>result_offset, result_mult_int"]
        SHIFT["Result Shift Values<br/>Adaptive Bisection Algorithm"]
    end
    
    subgraph "Test Scenarios"
        BASIC["Basic Cases<br/>WhatParamsToTest::All"]
        GENERIC["Generic Cases<br/>WhatParamsToTest::OnlyGenericCase"]
        RCC["RCC Layout<br/>WhatOrdersToTest::OnlyRCC"]
        ALL_ORDERS["All Layouts<br/>WhatOrdersToTest::All"]
    end
    
    ORDER --> BASIC
    ORDER --> GENERIC
    PARAMS --> BASIC
    SHIFT --> BASIC
    
    BASIC --> RCC
    BASIC --> ALL_ORDERS
    GENERIC --> RCC
```

The framework tests combinations of:
- **Matrix Orders**: All 8 combinations of `ColMajor`/`RowMajor` for LHS, RHS, and Result matrices
- **Offset Parameters**: Various offset, multiplier, and shift values for quantization
- **Shift Values**: Adaptive algorithm finds appropriate shift values to avoid excessive saturation

Sources: [test/test.cc:390-499](), [test/test.cc:501-534]()

### Result Validation System

The testing framework includes sophisticated statistical analysis to validate GEMM results:

```mermaid
graph TB
    subgraph "Statistical Analysis Pipeline"
        ACTUAL["Actual Results<br/>std::uint8_t* actual"]
        EXPECTED["Expected Results<br/>std::uint8_t* expected"]
        STATS["ResultStats<br/>count, med_val<br/>mean_signed_diff, med_signed_diff<br/>med_unsigned_diff, max_unsigned_diff"]
        BOUNDS["ResultStatsBounds<br/>Tolerance Thresholds"]
        VALID["CheckResultStatsBounds()"]
    end
    
    subgraph "Error Distribution Analysis"
        POT["count_diff_by_pot_slice[]<br/>Error buckets: 2^0, 2^1, ..., 2^8"]
        REPORT["ReportResultStats()"]
    end
    
    ACTUAL --> STATS
    EXPECTED --> STATS
    STATS --> VALID
    BOUNDS --> VALID
    STATS --> POT
    POT --> REPORT
```

The `ResultStats` class computes comprehensive statistics comparing actual vs expected results:
- **Central Tendencies**: Median values and mean differences
- **Error Metrics**: Signed and unsigned differences with median and maximum values  
- **Distribution Analysis**: Error counts binned by powers-of-two ranges

Sources: [test/test.cc:287-388]()

## Profiling and Instrumentation System

The profiling system provides lightweight, portable performance analysis using pseudo-stack sampling rather than traditional call-stack profiling.

### Profiling Architecture

```mermaid
graph TB
    subgraph "Instrumentation Layer"
        SPL["ScopedProfilingLabel<br/>RAII Profiling Labels"]
        REGTHREAD["RegisterCurrentThreadForProfiling()"]
        STACK["ProfilingStack<br/>labels[kMaxSize]<br/>size, lock"]
    end
    
    subgraph "Profiler Core"
        PROFTHREAD["ProfilerThread<br/>pthread_t"]
        PROFUNC["ProfilerThreadFunc()"]
        RECORD["RecordStack()"]
        SAMPLE["WaitOneProfilerTick()"]
    end
    
    subgraph "Data Analysis"
        STACKS["std::vector<ProfilingStack>"]
        TREEVIEW["ProfileTreeView"]
        NODE["Node<br/>children, label, weight"]
        PRINT["Print()"]
    end
    
    subgraph "Thread Management"
        THREADS["ThreadsUnderProfiling()<br/>std::set<ThreadInfo*>"]
        THREADINFO["ThreadInfo<br/>pthread_key_t key<br/>ProfilingStack stack"]
        MUTEX["GlobalMutexes::Profiler()"]
    end
    
    SPL --> STACK
    REGTHREAD --> THREADS
    STACK --> THREADINFO
    
    PROFTHREAD --> PROFUNC
    PROFUNC --> RECORD
    PROFUNC --> SAMPLE
    RECORD --> STACKS
    
    STACKS --> TREEVIEW
    TREEVIEW --> NODE
    NODE --> PRINT
    
    THREADS --> MUTEX
    THREADINFO --> MUTEX
```

### Profiling Label System

The profiling system uses `ScopedProfilingLabel` for RAII-based instrumentation:

```cpp
// Example usage pattern found throughout gemmlowp:
void SomeFunction() {
  ScopedProfilingLabel label("SomeFunction");
  // Function implementation
  // Label automatically removed when scope exits
}
```

When profiling is disabled (default), `ScopedProfilingLabel` compiles to zero overhead. When enabled, it maintains a pseudo-stack of string labels per thread.

Sources: [profiling/instrumentation.h:207-219](), [profiling/instrumentation.h:232-235]()

### Sampling Profiler Implementation

```mermaid
graph LR
    subgraph "Profiler Control Flow"
        START["StartProfiling()"]
        THREAD_CREATE["pthread_create()"]
        SAMPLE_LOOP["Sampling Loop"]
        FINISH["FinishProfiling()"]
        JOIN["pthread_join()"]
    end
    
    subgraph "Sample Collection"
        TICK["WaitOneProfilerTick()<br/>1ms interval (desktop)<br/>10ms interval (mobile)"]
        LOCK["ScopedLock"]
        COLLECT["Collect from all<br/>registered threads"]
        RECORD["RecordStack()"]
    end
    
    START --> THREAD_CREATE
    THREAD_CREATE --> SAMPLE_LOOP
    SAMPLE_LOOP --> TICK
    TICK --> LOCK
    LOCK --> COLLECT
    COLLECT --> RECORD
    RECORD --> SAMPLE_LOOP
    FINISH --> JOIN
```

The profiler runs in a separate thread, sampling all registered threads at regular intervals. It uses different sampling frequencies for different platforms to balance accuracy with overhead.

Sources: [profiling/profiler.h:323-346](), [profiling/profiler.h:259-275]()

## Benchmarking System

The benchmarking system provides systematic performance evaluation with realistic workloads and statistical analysis.

### Benchmark Architecture

```mermaid
graph TB
    subgraph "Benchmark Types"
        BASIC["benchmark()<br/>Standard sizes"]
        GOOGLENET["benchmark_googlenet()<br/>Real CNN workload"]
        SMALL["benchmark_small_model()<br/>Large batch sizes"]
    end
    
    subgraph "Matrix Pool System"
        POOL["Matrix Pool<br/>std::vector<LhsType> lhs<br/>std::vector<RhsType> rhs<br/>std::vector<ResultType> result"]
        WORKING_SET["min_working_set_size<br/>16MB minimum"]
        ROTATION["Pool Rotation<br/>Avoid cache effects"]
    end
    
    subgraph "Timing System"
        TIMING["time_for_gemms()"]
        ADAPTIVE["Adaptive Iteration Count"]
        MIN_TIME["min_accurate_duration<br/>0.1 seconds minimum"]
        GFLOPS["gflops_for_gemms()"]
    end
    
    BASIC --> POOL
    GOOGLENET --> POOL  
    SMALL --> POOL
    
    POOL --> WORKING_SET
    POOL --> ROTATION
    
    ROTATION --> TIMING
    TIMING --> ADAPTIVE
    ADAPTIVE --> MIN_TIME
    TIMING --> GFLOPS
```

### Performance Measurement Methodology

The benchmarking system uses several techniques to ensure accurate performance measurement:

1. **Matrix Pool**: Pre-allocates matrices larger than L2 cache to avoid allocation overhead during timing
2. **Adaptive Iteration**: Doubles iteration count until minimum duration is reached for statistical significance  
3. **Pool Rotation**: Cycles through different matrix instances to prevent unrealistic cache behavior
4. **Multiple Repetitions**: Records multiple runs and reports best performance to minimize noise

Sources: [test/benchmark.cc:70-136](), [test/benchmark.cc:138-148]()

### Benchmark Workloads

```mermaid
graph LR
    subgraph "Standard Benchmarks"
        SQUARE["Square Matrices<br/>10×10 to 1000×1000"]
        RECT["Rectangular Cases<br/>100×5000×100<br/>1×1000×1000"]
        THREADING["Threading Comparison<br/>Single vs Multi-thread"]
    end
    
    subgraph "Real Workloads"
        GN["GoogleNet GEMM Sizes<br/>12544×64×147<br/>3136×64×64<br/>...48 total operations"]
        SM["Small Model<br/>Large batch sizes<br/>29232×16×25"]
    end
    
    subgraph "Performance Metrics"
        LATENCY["Graph Latency<br/>min, max, mean<br/>trimmed mean, best mean"]
        GFLOPS["GFLOPS/second<br/>Peak throughput"]
    end
    
    SQUARE --> GFLOPS
    RECT --> GFLOPS
    THREADING --> GFLOPS
    
    GN --> LATENCY
    SM --> LATENCY
```

The system includes both synthetic benchmarks for basic performance characterization and real-world workloads extracted from production neural networks. GoogleNet workloads provide realistic GEMM size distributions from computer vision applications.

Sources: [test/benchmark.cc:279-313](), [test/benchmark.cc:315-335]()

---

