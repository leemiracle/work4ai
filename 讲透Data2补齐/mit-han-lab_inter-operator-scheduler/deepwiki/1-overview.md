<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/inter-operator-scheduler · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the IOS (Inter-Operator Scheduler) system, a CNN acceleration framework that achieves performance improvements through inter-operator parallelism. IOS addresses the performance gap between peak hardware capabilities and actual utilization, particularly under smaller batch sizes, by automatically scheduling multiple operators to execute in parallel.

For detailed installation instructions, see [Installation and Build](#2.1). For hands-on usage examples, see [Quick Start Guide](#2.2). For comprehensive performance analysis, see [Performance Analysis](#7).

**Sources:** [README.md:1-34]()

## System Architecture

IOS consists of a Python frontend for graph definition and optimization, integrated with a high-performance C++ CUDA runtime for execution. The system uses dynamic programming to find optimal execution schedules that partition computation graphs into parallel stages.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Python Frontend Layer"
        A["ios.__init__.py<br/>Main API"] --> B["ios.ir<br/>Graph IR System"]
        A --> C["ios.optimizer<br/>DP Optimization"]
        D["ios.models<br/>Model Library"] --> B
        E["ios.cost_model<br/>IOSCostModel"] --> C
    end
    
    subgraph "Runtime Integration"
        F["ios_runtime.py<br/>Python Bridge"] --> G["ctypes_utils.py<br/>C++ Interface"]
        H["trt_runtime.py<br/>TensorRT Bridge"] --> G
    end
    
    subgraph "C++ Execution Engine"
        I["libios_runtime.so<br/>Core Runtime"] --> J["ops.cu<br/>CUDA Operations"]
        I --> K["profile.cu<br/>CUPTI Profiling"]
        L["libtrt_runtime.so<br/>TensorRT Runtime"] --> M["TensorRT Libraries"]
    end
    
    subgraph "Build System"
        N["CMakeLists.txt<br/>Main Build"] --> O["config.cmake<br/>User Config"]
        N --> P["FindCUDA.cmake<br/>CUDA Detection"]
    end
    
    A --> F
    C --> F
    F --> I
    H --> L
    N --> I
    N --> L
```

**Sources:** [README.md:93-136](), system architecture diagrams from prompt

## Core Methodology

### Inter-Operator Parallelism Concept

IOS partitions computation graphs into multiple *stages*, where each stage contains one or more operators and has an associated *parallelization strategy*. The key strategies are:

- **Sequential**: Operators execute one after another
- **Parallel**: Independent operators execute simultaneously  
- **Merge**: Multiple operators are fused and executed together

### Schedule Optimization Process

```mermaid
flowchart TD
    subgraph "Graph Definition"
        A["ios.placeholder()"] --> B["ios.Graph"]
        C["ios.conv2d()"] --> B
        D["ios.pool2d()"] --> B  
        B --> E["graph.init_weights()"]
    end
    
    subgraph "Dynamic Programming Optimization"
        E --> F["ios.optimize()"]
        F --> G["optimizer.py<br/>dp_parallel_merge"]
        F --> H["optimizer.py<br/>dp_parallel"]
        F --> I["optimizer.py<br/>dp_merge"]
        
        G --> J["IOSCostModel<br/>Hardware Execution"]
        H --> J
        I --> J
    end
    
    subgraph "Runtime Execution"
        J --> K["ios_runtime.graph_latency()"]
        J --> L["ios_runtime.graph_inference()"]
        K --> M["libios_runtime.so"]
        L --> M
        M --> N["ops.cu<br/>CUDA Kernels"]
    end
```

The dynamic programming algorithm exploits common sub-schedules among different possible schedules to efficiently search the exponentially large space of feasible schedules.

**Sources:** [README.md:43-58](), [README.md:115-136]()

## Key System Components

### Python IR System

The `ios.ir` module provides the intermediate representation for defining computation graphs:

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| `Graph` | Computation graph container | Holds `Block` and `Node` objects |
| `Block` | Stage grouping | Contains multiple `Node` objects |
| `Node` | Individual operators | Conv2d, Pool2d, Identity, etc. |
| `Value` | Data flow representation | Connects nodes with tensor shapes |

### Optimization Engine

The `ios.optimizer` module implements the core scheduling algorithm:

- `dp_parallel_merge`: Full optimization with both parallel and merge strategies
- `dp_parallel`: Parallel-only optimization
- `dp_merge`: Merge-only optimization  
- `sequential`: Baseline sequential scheduling

### Runtime Integration

```mermaid
graph LR
    subgraph "Python Bridge Layer"
        A["ios_runtime.py"] --> B["ctypes_utils.py"] 
        C["trt_runtime.py"] --> B
        D["tvm_utils.py"] --> E["External Frameworks"]
        F["taso_utils.py"] --> E
    end
    
    subgraph "Native Runtime"
        B --> G["libios_runtime.so"]
        B --> H["libtrt_runtime.so"]
        G --> I["ops.cu<br/>CUDA Kernels"]
        G --> J["profile.cu<br/>CUPTI Profiling"]  
        H --> K["TensorRT Engine"]
    end
    
    subgraph "Hardware Layer"
        I --> L["cuDNN Libraries"]
        I --> M["CUDA Runtime"]
        K --> L
        J --> N["CUPTI APIs"]
    end
```

**Sources:** [README.md:99-136](), Python package structure from system diagrams

## Performance Characteristics

IOS achieves **1.1 to 1.5x** performance improvements over state-of-the-art frameworks like TensorRT across modern CNN benchmarks. Key performance benefits include:

### Framework Comparison Results

| Framework | Inception V3 | RandWire | NasNet | SqueezeNet | GeoMean |
|-----------|--------------|----------|---------|------------|---------|
| TensorRT | 5.21ms | 8.33ms | 24.66ms | 0.80ms | 5.41ms |
| TVM-cuDNN | 4.88ms | 6.86ms | 26.87ms | 0.90ms | 5.54ms |
| TASO | 5.70ms | 8.42ms | 21.29ms | 0.82ms | 5.37ms |
| **IOS** | **4.03ms** | **6.02ms** | **16.04ms** | **0.73ms** | **4.11ms** |

### Optimization Benefits

- **Hardware Specialization**: Schedules can be optimized for specific GPU architectures (V100, K80) and batch sizes
- **Consistent Improvement**: Performance gains maintained across different batch sizes (1-128)
- **Efficient Search**: Dynamic programming reduces optimization time compared to exhaustive search
- **Higher GPU Utilization**: Inter-operator parallelism increases active warps and device utilization

**Sources:** [README.md:27-41](), [README.md:369-378](), [README.md:439-505]()

## Experimental Framework

IOS includes a comprehensive experimental framework for performance evaluation and comparison:

- **Latency Benchmarking** ([experiments/latency/](#6.1)): Compares scheduling strategies and frameworks
- **Utilization Analysis** ([experiments/utilization/](#6.2)): Profiles GPU utilization using CUPTI
- **Specialization Studies** ([experiments/specialization/](#6.3)): Evaluates device and batch size specialization
- **Framework Comparisons**: Integrates TensorRT, TVM, TASO, TensorFlow, and PyTorch for evaluation

The system supports multiple CNN models including Inception V3, RandWire, NASNet, and SqueezeNet through the `ios.models` library.

**Sources:** [README.md:169-607](), experimental framework diagrams from prompt

---

