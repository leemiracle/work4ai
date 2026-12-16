<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/inter-operator-scheduler · page 4 Model Library · fetched 2026-11-22 -->

# Model Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ios/models/randwire.py](python/ios/models/randwire.py)
- [python/ios/models/randwire_graphs/generated/ws-320-20-0.75-x.txt](python/ios/models/randwire_graphs/generated/ws-320-20-0.75-x.txt)
- [python/ios/models/resnet.py](python/ios/models/resnet.py)

</details>



This document describes the pre-built neural network models available in the IOS system, including ResNet and RandWire architectures. These models serve as test cases for the inter-operator scheduling optimization and demonstrate the system's capabilities across different network topologies.

For information about the underlying IR system used to define these models, see [Python IR System](#3.2). For details about model optimization and scheduling, see [Optimization Engine](#3.3).

## Overview

The IOS Model Library provides implementations of popular CNN architectures optimized for inter-operator parallelism evaluation. All models are implemented using the IOS IR system and can be optimized using various scheduling strategies.

### Model Library Architecture

```mermaid
graph TB
    subgraph "python/ios/models/"
        A["common.py<br/>Shared Utilities"] --> B["resnet.py<br/>ResNet Family"]
        A --> C["randwire.py<br/>RandWire Family"]
        
        subgraph "randwire_graphs/generated/"
            D["ws-16-4-0.75-2.txt<br/>Small Topology"]
            E["ws-32-4-0.75-3.txt<br/>Medium Topology"]
            F["ws-32-4-0.75-4.txt<br/>Large Topology"]
            G["ws-32-4-0.75-5.txt<br/>XLarge Topology"]
            H["ws-320-20-0.75-x.txt<br/>XLarge Single Stage"]
        end
        
        C --> D
        C --> E
        C --> F
        C --> G
        C --> H
    end
    
    subgraph "Available Models"
        I["resnet18()<br/>18-layer ResNet"]
        J["resnet34()<br/>34-layer ResNet"]
        K["resnet50()<br/>50-layer ResNet"]
        L["randwire_large()<br/>Multi-stage RandWire"]
        M["randwire_xlarge()<br/>Single-stage RandWire"]
    end
    
    B --> I
    B --> J
    B --> K
    C --> L
    C --> M
    
    subgraph "IOS IR System"
        N["Graph<br/>Top-level container"]
        O["Block<br/>Execution units"]
        P["Value<br/>Tensor connections"]
    end
    
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
```

**Sources:** [python/ios/models/resnet.py:1-84](), [python/ios/models/randwire.py:1-103]()

## ResNet Models

The ResNet implementation provides three standard variants: ResNet-18, ResNet-34, and ResNet-50. Each model follows the standard ResNet architecture with residual connections.

### ResNet Construction Components

| Component | Function | Purpose |
|-----------|----------|---------|
| `resnet_front` | Initial convolution and pooling | Feature extraction frontend |
| `basic_block` | 2-layer residual block | Building block for ResNet-18/34 |
| `bottleneck` | 3-layer residual block | Building block for ResNet-50+ |
| `resnet_block` | Multi-layer stage | Groups multiple residual blocks |

### ResNet Model Construction Flow

```mermaid
flowchart TD
    A["reset_name()<br/>Initialize naming"] --> B["placeholder()<br/>Input tensor (3,224,224)"]
    
    B --> C["resnet_front()<br/>Conv7x7 + MaxPool"]
    
    C --> D["resnet_block()<br/>Stage 1"]
    D --> E["resnet_block()<br/>Stage 2"] 
    E --> F["resnet_block()<br/>Stage 3"]
    F --> G["resnet_block()<br/>Stage 4"]
    
    subgraph "Stage Details"
        H["basic_block/bottleneck<br/>Residual computation"]
        I["conv2d + addition<br/>Skip connections"]
    end
    
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I
    
    G --> J["Graph()<br/>Model container"]
    J --> K["init_weights()<br/>Weight initialization"]
    K --> L["sequential_schedule()<br/>Default scheduling"]
```

**Sources:** [python/ios/models/resnet.py:3-84]()

### ResNet Variants

Each ResNet variant uses different configurations:

- **ResNet-18**: Uses `basic_block` with [2,2,2,2] layers per stage
- **ResNet-34**: Uses `basic_block` with [3,4,6,3] layers per stage  
- **ResNet-50**: Uses `bottleneck` with [3,4,6,3] layers per stage and 4x expansion

The models differ in the `block_func` parameter and `layers` count passed to `resnet_block()`.

**Sources:** [python/ios/models/resnet.py:40-84]()

## RandWire Models

RandWire networks use randomly wired graph topologies instead of traditional sequential architectures. The IOS implementation includes two variants optimized for different evaluation scenarios.

### RandWire Construction Components

| Component | Function | Purpose |
|-----------|----------|---------|
| `randwire_small_front` | Downsampling frontend | Reduces spatial dimensions |
| `randwire_regular_front` | Standard frontend | Single downsampling step |
| `randwire_stage` | Graph-based stage | Implements random connectivity |
| `randwire_tail` | Classification head | Global pooling + final conv |
| `read_graph` | Graph parser | Loads topology from files |

### RandWire Graph Processing

```mermaid
graph TD
    A["Graph File<br/>ws-*.txt"] --> B["read_graph()<br/>Parse topology"]
    
    B --> C["n nodes, m edges<br/>Adjacency list"]
    C --> D["Topological Sort<br/>Dependency ordering"]
    
    D --> E["Node Processing Loop"]
    
    subgraph "Node Types"
        F["Input Nodes<br/>in_degree[u] == 0"]
        G["Internal Nodes<br/>in_degree[u] > 0"]
        H["Output Nodes<br/>out_degree[u] == 0"]
    end
    
    E --> F
    E --> G
    E --> H
    
    F --> I["rwconv2d()<br/>stride=(2,2)"]
    G --> J["rwconv2d()<br/>stride=(1,1)"]
    H --> K["identity()<br/>Aggregation"]
    
    I --> L["outputs[u]<br/>Node result"]
    J --> L
    K --> M["Stage Output<br/>Merged tensors"]
```

**Sources:** [python/ios/models/randwire.py:8-70]()

### Graph Topology Format

The graph files use a simple text format:

```
n          # Number of nodes
m          # Number of edges  
u1 v1      # Edge from node u1 to v1
u2 v2      # Edge from node u2 to v2
...
```

For example, `ws-320-20-0.75-x.txt` defines a 320-node graph with 3200 edges representing a complex random topology.

**Sources:** [python/ios/models/randwire_graphs/generated/ws-320-20-0.75-x.txt:1-3203]()

## Model Instantiation API

All models follow a consistent instantiation pattern:

```python
# ResNet models
graph = resnet18()    # Returns Graph object
graph = resnet34()    # Returns Graph object  
graph = resnet50()    # Returns Graph object

# RandWire models
graph = randwire_large()   # Multi-stage variant
graph = randwire_xlarge()  # Single-stage variant
```

Each function returns a `Graph` object with:
- Initialized weights via `init_weights()`
- Default sequential scheduling
- Ready for optimization and execution

### Model Specifications

| Model | Input Shape | Stages | Parameters | Graph File |
|-------|-------------|--------|------------|------------|
| `resnet18` | (3,224,224) | 5 blocks | ~11M | N/A |
| `resnet34` | (3,224,224) | 5 blocks | ~21M | N/A |
| `resnet50` | (3,224,224) | 5 blocks | ~25M | N/A |
| `randwire_large` | (3,224,224) | 6 blocks | Variable | 4 graph files |
| `randwire_xlarge` | (3,224,224) | 3 blocks | Variable | 1 graph file |

**Sources:** [python/ios/models/resnet.py:40-84](), [python/ios/models/randwire.py:72-102]()

## Integration with IOS System

Models integrate seamlessly with the IOS optimization and runtime systems:

### Model-to-Runtime Flow

```mermaid
flowchart LR
    A["Model Function<br/>resnet18()"] --> B["Graph Object<br/>Blocks + IR nodes"]
    
    B --> C["Optimizer<br/>Schedule generation"]
    C --> D["Runtime Selection"]
    
    subgraph "Runtime Options"
        E["ios_runtime<br/>CUDA execution"]
        F["trt_runtime<br/>TensorRT execution"]
        G["TVM/TASO<br/>Alternative backends"]
    end
    
    D --> E
    D --> F
    D --> G
    
    E --> H["Performance Results<br/>Latency + utilization"]
    F --> H
    G --> H
```

The models serve as standardized benchmarks for evaluating different scheduling strategies and runtime optimizations across the IOS system.

**Sources:** [python/ios/models/resnet.py:52-53](), [python/ios/models/randwire.py:86-87](), [python/ios/models/randwire.py:100-101]()

---

