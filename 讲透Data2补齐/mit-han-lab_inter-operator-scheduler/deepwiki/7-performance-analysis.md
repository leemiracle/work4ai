<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/inter-operator-scheduler · page 7 Performance Analysis · fetched 2026-11-22 -->

# Performance Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/frameworks_comparison.png](figures/frameworks_comparison.png)
- [figures/large_batchsize.png](figures/large_batchsize.png)
- [figures/schedules.png](figures/schedules.png)
- [figures/utilization.png](figures/utilization.png)

</details>



This document covers the comprehensive performance analysis framework in IOS, including experimental methodologies, benchmarking infrastructure, and key performance insights. For information about the optimization algorithms that drive performance improvements, see [Optimization Engine](#3.3). For details about hardware profiling tools, see [Hardware Profiling](#8.3).

## Overview

The IOS system includes an extensive performance analysis framework designed to evaluate inter-operator scheduling effectiveness across different models, hardware configurations, and execution strategies. The analysis encompasses latency measurements, GPU utilization profiling, and comprehensive comparisons with state-of-the-art frameworks including TensorRT, TVM, TASO, and TensorFlow.

The performance analysis demonstrates that IOS consistently outperforms existing frameworks by 1.1 to 1.5x on modern CNN benchmarks, with particularly significant improvements at small batch sizes where traditional frameworks fail to fully utilize available GPU parallelism.

## Experimental Framework Architecture

The experimental infrastructure is organized into specialized modules for different types of performance analysis:

```mermaid
flowchart TD
    A[experiments/] --> B["latency/"]
    A --> C["utilization/"]
    A --> D["specialization/"]
    
    B --> E["main.py<br/>Primary benchmark runner"]
    B --> F["run_expr_schedules.sh<br/>Schedule comparison"]
    B --> G["run_expr_frameworks.sh<br/>Framework comparison"]
    B --> H["run_expr_batchsize.sh<br/>Batch size analysis"]
    
    C --> I["run_expr_utilization.sh<br/>GPU utilization profiling"]
    C --> J["active_warps.png<br/>Utilization visualization"]
    
    D --> K["run_expr_spec_batchsize.sh<br/>Batch size specialization"]
    D --> L["run_expr_spec_device.sh<br/>Device specialization"]
    D --> M["schedules/<br/>Pre-computed schedules"]
    
    E --> N["ios.optimize()<br/>Schedule optimization"]
    E --> O["ios.ios_runtime.graph_latency()<br/>Latency measurement"]
    E --> P["ios.trt_runtime.graph_latency()<br/>TensorRT comparison"]
    
    I --> Q["CUPTI Profiling<br/>Active warps tracking"]
    Q --> R["profile.cu<br/>GPU profiling implementation"]
```

Sources: [README.md:169-607](), [experiments/latency/main.py](), [src/profile.cu]()

## Performance Measurement Infrastructure

The system provides multiple measurement modalities through different runtime interfaces:

```mermaid
graph LR
    A["Performance<br/>Measurement"] --> B["ios_runtime.graph_latency()"]
    A --> C["trt_runtime.graph_latency()"]
    A --> D["CUPTI Profiling"]
    A --> E["TVM Integration"]
    
    B --> F["Native CUDA<br/>Execution Timing"]
    C --> G["TensorRT<br/>Baseline Comparison"]
    D --> H["GPU Utilization<br/>Active Warps"]
    E --> I["AutoTVM<br/>Kernel Optimization"]
    
    F --> J["profile.cu<br/>CUDA Events"]
    G --> K["contrib/trt_runtime.py<br/>ctypes Bridge"]
    H --> L["experiments/utilization/<br/>Visualization"]
    I --> M["contrib/tvm_utils.py<br/>TVM Integration"]
```

Sources: [README.md:122-136](), [contrib/ios_runtime.py](), [contrib/trt_runtime.py](), [src/profile.cu]()

## Key Performance Metrics

### Latency Analysis

The primary performance metric is end-to-end inference latency measured across different scheduling strategies:

| Schedule Type | Inception V3 | RandWire | NasNet | SqueezeNet |
|---------------|--------------|----------|---------|------------|
| Sequential    | 6.51 ms     | 8.49 ms  | 22.95 ms| 0.86 ms    |
| Greedy        | 4.62 ms     | 6.27 ms  | 16.78 ms| 0.98 ms    |
| IOS-Merge     | 5.39 ms     | 8.54 ms  | 22.94 ms| 0.74 ms    |
| IOS-Parallel  | 4.11 ms     | 6.02 ms  | 16.04 ms| 0.82 ms    |
| IOS-Both      | 4.03 ms     | 6.02 ms  | 16.04 ms| 0.73 ms    |

The `IOS-Both` strategy combining both parallel execution and operator merging achieves the best performance across all tested models, with geometric mean speedup of 1.4x over sequential execution.

Sources: [README.md:321-327]()

### Framework Comparison Results

IOS demonstrates consistent advantages over state-of-the-art frameworks:

| Framework      | Inception V3 | RandWire | NasNet  | SqueezeNet |
|----------------|--------------|----------|---------|------------|
| TensorFlow     | 7.95 ms     | 12.06 ms | 24.73 ms| 2.63 ms    |
| TensorFlow-XLA | 9.95 ms     | 16.61 ms | 34.66 ms| 4.08 ms    |
| TASO           | 5.70 ms     | 8.42 ms  | 21.29 ms| 0.82 ms    |
| TVM-cuDNN      | 4.88 ms     | 6.86 ms  | 26.87 ms| 0.90 ms    |
| TensorRT       | 5.21 ms     | 8.33 ms  | 24.66 ms| 0.80 ms    |
| **IOS**        | **4.03 ms** | **6.02 ms**| **16.04 ms**| **0.73 ms** |

IOS achieves geometric mean speedup of 2.16x over TensorFlow and 1.32x over TensorRT, with particularly strong improvements on complex architectures like NasNet.

Sources: [README.md:371-377]()

## GPU Utilization Analysis

### Active Warps Profiling

The system includes CUPTI-based profiling to measure GPU utilization through active warps tracking:

```mermaid
sequenceDiagram
    participant E as "Experiment Runner"
    participant P as "profile.cu"
    participant C as "CUPTI API"
    participant G as "GPU Hardware"
    
    E->>P: "Initialize profiling"
    P->>C: "cuptiActivityEnable()"
    C->>G: "Start activity tracking"
    
    E->>P: "Execute schedule"
    loop "During execution"
        G->>C: "Active warp events"
        C->>P: "Collect metrics"
    end
    
    P->>E: "Return utilization data"
    E->>E: "Generate visualization"
```

The utilization analysis reveals that IOS achieves significantly higher GPU utilization compared to sequential scheduling, with sustained higher active warp counts throughout execution.

Sources: [README.md:408-433](), [src/profile.cu](), [experiments/utilization/run_expr_utilization.sh]()

### Utilization Visualization Results

The active warps profiling demonstrates IOS's superior hardware utilization:

- **Sequential scheduling**: Lower peak utilization with significant idle periods
- **IOS scheduling**: Sustained higher utilization through parallel operator execution
- **Measurement interval**: ~2.1 ms between timestamps on average
- **Hardware metric**: Active warps representing actually executed instructions (1 warp = 32 instructions)

Sources: [README.md:415-419](), [figures/utilization.png]()

## Specialization Analysis

### Batch Size Specialization

IOS supports hardware-specific and batch-size-specific optimization, with schedules specialized for target configurations achieving optimal performance:

```mermaid
graph TD
    A["Schedule<br/>Specialization"] --> B["Batch Size<br/>Optimization"]
    A --> C["Device<br/>Optimization"]
    
    B --> D["BS=1<br/>4.04 ms"]
    B --> E["BS=32<br/>27.62 ms"]
    B --> F["BS=128<br/>102.96 ms"]
    
    C --> G["V100<br/>4.02 ms"]
    C --> H["K80<br/>13.93 ms"]
    
    D --> I["schedules/<br/>Precomputed"]
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J["experiments/specialization/<br/>Validation"]
```

Specialized schedules show 28% improvement when optimized for batch size 1 versus generic schedules, and 8% improvement when optimized for batch size 32.

Sources: [README.md:435-505]()

## Search Time Optimization

### Schedule Pruning Analysis

The system includes schedule pruning strategies to balance optimization time with solution quality:

```mermaid
graph LR
    A["Schedule Pruning<br/>Parameters"] --> B["r = recursion depth"]
    A --> C["s = search width"]
    
    B --> D["r=1: 5-17 sec"]
    B --> E["r=2: 17-360 sec"]
    B --> F["r=3: 29-641 sec"]
    
    C --> G["s=3: Lower cost"]
    C --> H["s=8: Higher quality"]
    
    D --> I["Trade-off Analysis<br/>Time vs Quality"]
    E --> I
    F --> I
    G --> I
    H --> I
```

The analysis shows diminishing returns beyond r=2, s=8 parameters, with optimization costs ranging from seconds to hours depending on model complexity and search parameters.

Sources: [README.md:507-537]()

## Batch Size Scaling Analysis

### Throughput Across Batch Sizes

IOS demonstrates consistent improvements across different batch sizes, particularly excelling at smaller batch sizes where traditional frameworks struggle:

The throughput analysis for Inception V3 across batch sizes 1, 16, 32, 64, and 128 shows:

- **Batch Size 1**: IOS achieves 22% improvement over TensorRT
- **Batch Size 16**: 18% improvement over TensorRT  
- **Batch Size 32**: 11% improvement over TensorRT
- **Batch Size 64**: 9% improvement over TensorRT
- **Batch Size 128**: 4% improvement over TensorRT

The diminishing relative advantage at larger batch sizes reflects increased GPU utilization from larger batch processing, reducing the impact of inter-operator parallelism optimizations.

Sources: [README.md:539-572](), [figures/large_batchsize.png]()

## Orthogonal Optimization Comparison

### Intra vs Inter-Operator Parallelism

The system includes analysis comparing inter-operator parallelism (IOS) with intra-operator parallelism (AutoTVM):

```mermaid
flowchart TD
    A["Parallelism<br/>Strategies"] --> B["Inter-Operator<br/>(IOS)"]
    A --> C["Intra-Operator<br/>(AutoTVM)"]
    
    B --> D["Schedule multiple<br/>operators in parallel"]
    B --> E["Dynamic programming<br/>optimization"]
    B --> F["Minutes to hours<br/>optimization time"]
    
    C --> G["Optimize individual<br/>kernel performance"]
    C --> H["Auto-tuning<br/>search space"]
    C --> I["Hours to days<br/>optimization time"]
    
    D --> J["Complementary<br/>Approaches"]
    G --> J
    
    J --> K["Combined optimization<br/>potential"]
```

AutoTVM optimization times are two orders of magnitude higher than IOS (26 hours vs minutes), while providing orthogonal benefits that could be combined for further performance improvements.

Sources: [README.md:574-606]()

## Performance Analysis Tools Integration

The experimental framework integrates multiple external tools for comprehensive analysis:

- **TensorRT Integration**: `contrib/trt_runtime.py` provides baseline comparisons
- **TVM Integration**: `contrib/tvm_utils.py` enables AutoTVM analysis  
- **TASO Integration**: External framework comparison capabilities
- **CUPTI Profiling**: Hardware utilization measurement through `profile.cu`
- **Visualization Tools**: Automated plot generation for results analysis

Sources: [contrib/trt_runtime.py](), [contrib/tvm_utils.py](), [src/profile.cu]()

---

