<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/inter-operator-scheduler · page 3 Core Architecture · fetched 2026-11-22 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/ios/ir.py](python/ios/ir.py)
- [src/ios/ios_runtime.cu](src/ios/ios_runtime.cu)

</details>



This document describes the core architecture of the Inter-Operator Scheduler (IOS) system, including the relationship between its Python frontend and C++ runtime components, and how they work together to enable CNN acceleration through inter-operator parallelism.

For information about building and installing the system, see [Installation and Build](#2.1). For details about running experiments and performance evaluation, see [Experimental Framework](#6).

## System Overview

IOS consists of three main architectural layers that work together to optimize and execute CNN computations:

**System Architecture Overview**
```mermaid
graph TB
    subgraph "Python Frontend Layer"
        A[ios.ir.Graph] --> B["Graph Definition<br/>(Conv, Pool, Sequential)"]
        C["ios.models<br/>(ResNet, RandWire)"] --> B
        D[ios.optimize] --> E["Cost Models<br/>(IOSCostModel, RandomCostModel)"]
    end
    
    subgraph "Integration Layer"
        F["ios_runtime.py"] --> G["ctypes Interface"]
        H["trt_runtime.py<br/>tvm_utils.py"] --> G
    end
    
    subgraph "C++ Runtime Layer"
        I["ios_runtime.cu<br/>Graph struct"] --> J["Operations<br/>(ConvOP, PoolOP)"]
        I --> K["CudnnContext<br/>CUDA Streams"]
        L["profile.cu<br/>CUPTI Integration"] --> I
    end
    
    A --> F
    D --> F
    F --> I
    G --> I
```

Sources: [README.md:27-58](), [src/ios/ios_runtime.cu:1-50](), [python/ios/ir.py:1-20]()

The architecture enables a clear separation between graph definition (Python), optimization (Python), and execution (C++ CUDA), while providing seamless integration between these layers.

## Python IR System Architecture

The Python IR (Intermediate Representation) system provides the foundation for defining and manipulating computation graphs. The core abstractions are designed around a hierarchical structure:

**Python IR Class Hierarchy**
```mermaid
graph TD
    A["Graph"] --> B["Block[]"]
    B --> C["enter_node: Node"]
    B --> D["inner_nodes: Node[]"]
    B --> E["exit_node: Node"]
    B --> F["stages: List[List[List[str]]]"]
    
    G["Node (base class)"] --> H["Conv"]
    G --> I["Pool"] 
    G --> J["Sequential"]
    G --> K["Identity"]
    G --> L["Placeholder"]
    
    M["Value"] --> N["node: Node"]
    M --> O["begin: int"]
    M --> P["end: int"]
    
    H --> Q["inputs: Sequence[Sequence[Value]]"]
    H --> R["weight: ndarray"]
    H --> S["bias: ndarray"]
```

Sources: [python/ios/ir.py:980-1133](), [python/ios/ir.py:84-243](), [python/ios/ir.py:800-978]()

### Core IR Classes

The IR system is built around several key classes:

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `Graph` | Top-level computation graph container | `name`, `input`, `blocks` |
| `Block` | DAG of operators with execution schedule | `enter_node`, `exit_node`, `inner_nodes`, `stages` |
| `Node` | Base class for all operators | `type`, `name`, `inputs`, `output_shape` |
| `Value` | Tensor slice reference | `node`, `begin`, `end` |

Sources: [python/ios/ir.py:980-1003](), [python/ios/ir.py:800-831](), [python/ios/ir.py:84-116](), [python/ios/ir.py:19-51]()

### Operator Implementations

Each operator type extends the base `Node` class with specific functionality:

**Operator Type Mapping**
```mermaid
graph LR
    A["Conv<br/>(python/ios/ir.py:280)"] --> B["ConvOP<br/>(src/ios/ios_runtime.cu:207)"]
    C["Pool<br/>(python/ios/ir.py:464)"] --> D["PoolOP<br/>(src/ios/ios_runtime.cu:488)"]
    E["Sequential<br/>(python/ios/ir.py:399)"] --> F["Sequential<br/>(src/ios/ios_runtime.cu:912)"]
    G["Identity<br/>(python/ios/ir.py:632)"] --> H["Identity<br/>(src/ios/ios_runtime.cu:1012)"]
```

Sources: [python/ios/ir.py:280-397](), [python/ios/ir.py:464-565](), [src/ios/ios_runtime.cu:207-348](), [src/ios/ios_runtime.cu:488-574]()

## C++ Runtime Architecture

The C++ runtime layer handles the actual execution of computation graphs on GPU hardware using CUDA and cuDNN. The architecture is designed around efficient GPU resource management and parallel execution.

**C++ Runtime Components**
```mermaid
graph TB
    subgraph "Execution Context"
        A["CudnnContext[MAX_NUM_GROUPS]<br/>contexts[10]"] --> B["cudnnHandle_t dnn"]
        A --> C["cudaStream_t stream"] 
        A --> D["data_type* space<br/>(workspace memory)"]
    end
    
    subgraph "Graph Execution"
        E["Graph struct<br/>(ios_runtime.cu:1091)"] --> F["stages[MAX_NUM_NODES][MAX_NUM_GROUPS][MAX_GROUP_SIZE]<br/>NodeBase* stages"]
        E --> G["Placeholder inputs[MAX_NUM_NODES]"]
        E --> H["Conv convs[MAX_NUM_NODES]"]
        E --> I["Pool pools[MAX_NUM_NODES]"]
    end
    
    subgraph "Operation Structs"
        J["ConvOP"] --> K["cudnnConvolutionDescriptor_t"]
        J --> L["cudnnFilterDescriptor_t"]
        M["PoolOP"] --> N["cudnnPoolingDescriptor_t"]
        O["ElementOP"] --> P["cudnnOpTensorDescriptor_t"]
    end
    
    A --> E
    J --> A
    M --> A
    O --> A
```

Sources: [src/ios/ios_runtime.cu:127-148](), [src/ios/ios_runtime.cu:1091-1183](), [src/ios/ios_runtime.cu:207-348]()

### Memory and Stream Management

The runtime uses a sophisticated memory and stream management system to enable parallel execution:

- **Multiple CUDA Streams**: Up to `MAX_NUM_GROUPS` (10) concurrent execution streams for parallel operator execution
- **Workspace Memory**: Pre-allocated workspace of `CONTEXT_WORKSPACE_SIZE` (128MB) per context for cuDNN operations  
- **Algorithm Caching**: `ConvAlgMap` caches optimal cuDNN algorithms for different convolution configurations

Sources: [src/ios/ios_runtime.cu:45-50](), [src/ios/ios_runtime.cu:91-125](), [src/ios/ios_runtime.cu:127-148]()

### Graph Execution Model

The C++ runtime executes graphs using a three-level hierarchy that maps directly to the Python IR structure:

```mermaid
graph TB
    A["Graph.forward()"] --> B["Stage Execution Loop<br/>(num_stages iterations)"]
    B --> C["Group Execution<br/>(stage_num_seq[i] parallel groups)"]
    C --> D["Sequential Execution<br/>(stage_seq_num_op[i][j] operators)"]
    D --> E["NodeBase->forward()<br/>(Individual operator execution)"]
    
    F["Synchronization Points"] --> G["cudaDeviceSynchronize()<br/>(Between stages when needed)"]
    F --> H["cudaEventRecord()<br/>(For profiling stage latency)"]
```

Sources: [src/ios/ios_runtime.cu:1297-1315](), [src/ios/ios_runtime.cu:1418-1447]()

## Integration Architecture

The integration layer bridges the Python frontend and C++ runtime through a ctypes-based interface that enables seamless communication while maintaining performance.

**Python-C++ Integration Flow**
```mermaid
graph TB
    subgraph "Python Layer"
        A["ios.optimize()"] --> B["Graph.export_config()"]
        B --> C["JSON serialization"]
    end
    
    subgraph "Integration Bridge" 
        D["ios_runtime.py<br/>ctypes interface"] --> E["graph_latency()<br/>extern C function"]
        D --> F["graph_inference()<br/>extern C function"]
        G["ctypes_utils.py<br/>memory management"] --> D
    end
    
    subgraph "C++ Runtime"
        H["graph_latency(graph_json, ...)"] --> I["Json::Value parsing"]
        I --> J["Graph.init_graph()"] 
        J --> K["Graph.measure_latency()"]
    end
    
    C --> D
    E --> H
    F --> H
```

Sources: [README.md:99-136](), [src/ios/ios_runtime.cu:1478-1520]()

### External Framework Integration

IOS provides integration with multiple external frameworks for performance comparison and alternative execution paths:

| Framework | Integration Module | Runtime Library | Purpose |
|-----------|-------------------|-----------------|---------|
| TensorRT | `trt_runtime.py` | `libtrt_runtime.so` | High-performance inference engine |
| TVM | `tvm_utils.py` | Direct Python binding | Tensor compiler framework |  
| TASO | `taso_utils.py` | Direct Python binding | Graph optimization framework |

Sources: [README.md:174-181](), [README.md:205-233]()

## Execution Flow Architecture

The complete execution flow demonstrates how all architectural components work together to process a computation graph from definition to execution:

**Complete Execution Pipeline**
```mermaid
graph TD
    subgraph "Graph Definition Phase"
        A["User Code<br/>ios.conv2d(), ios.pool2d()"] --> B["Graph Construction<br/>ios.ir.Graph"]
        B --> C["Block Creation<br/>ios.ir.Block"] 
        C --> D["Node Creation<br/>Conv, Pool, etc."]
    end
    
    subgraph "Optimization Phase"
        E["ios.optimize()<br/>optimizer.py"] --> F["Dynamic Programming<br/>dp_parallel, dp_merge"]
        F --> G["Cost Model Evaluation<br/>IOSCostModel.latency()"]
        G --> H["Schedule Generation<br/>stages assignment"]
    end
    
    subgraph "Runtime Phase"
        I["ios_runtime.graph_latency()"] --> J["JSON Config Parsing<br/>json_from_cstr()"]
        J --> K["C++ Graph.init_graph()<br/>NodeBase construction"]
        K --> L["Resource Allocation<br/>map() functions"]
        L --> M["Execution<br/>forward() functions"]
        M --> N["Result Collection<br/>measure_latency()"]
    end
    
    D --> E
    H --> I
```

Sources: [README.md:94-136](), [src/ios/ios_runtime.cu:1480-1484](), [src/ios/ios_runtime.cu:1153-1182]()

This architecture enables IOS to achieve its primary goal of inter-operator parallelism by providing:

1. **Flexible Graph Representation**: Python IR system allows easy graph construction and manipulation
2. **Efficient Parallel Execution**: C++ runtime with multi-stream CUDA execution  
3. **Optimized Scheduling**: Dynamic programming-based optimization finds optimal execution strategies
4. **Seamless Integration**: ctypes bridge maintains performance while enabling Python-C++ communication

Sources: [README.md:43-58](), [README.md:27-33]()

---

