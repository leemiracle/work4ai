<!-- source: DeepWiki mcp.deepwiki.com · repo ARM-software/ComputeLibrary · page 6 Graph API · fetched 2026-11-17 -->

# Graph API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [filelist.json](filelist.json)
- [src/BUILD.bazel](src/BUILD.bazel)

</details>



## Purpose and Scope

The Graph API provides a high-level interface for building and executing computational graphs in the Arm Compute Library. It simplifies the process of constructing neural networks by offering a declarative approach that abstracts away the complexities of memory management, operation sequencing, and backend-specific optimizations. For lower-level control over individual operations, see the [Core Library Components](#3).

## Overview

The Graph API sits on top of the core computational kernels and runtime components, providing a frontend for users to build and execute neural network graphs efficiently. It consists of components for graph construction, optimization, and execution across different hardware backends.

```mermaid
graph TD
    Client["Client Application"] -->|"Creates"| Graph["Graph API"]
    
    subgraph "Graph API Components"
        Graph -->|"Contains"| Nodes["Layer Nodes"]
        Graph -->|"Uses"| GraphBuilder["Graph Builder"]
        Graph -->|"Managed by"| GraphManager["Graph Manager"]
        Graph -->|"Optimized by"| PassManager["Pass Manager"]
        
        PassManager -->|"Applies"| Mutators["Graph Mutators"]
        
        GraphManager -->|"Creates"| Workloads["Workload"]
        Workloads -->|"Scheduled on"| Backend["Backend"]
    end
    
    Backend -->|"Validates with"| Validator["Node Validator"]
    Backend -->|"Creates functions via"| FunctionFactory["Function Factory"]
    Backend -->|"Executes on"| Runtime["ACL Runtime"]
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Graph,GraphBuilder,GraphManager,PassManager,Mutators,Workloads,Backend component;
```

Sources: [src/BUILD.bazel:23-105](), [src/graph/Graph.cpp](), [src/graph/GraphManager.cpp](), [src/graph/GraphBuilder.cpp](), [src/graph/PassManager.cpp]()

## Core Components

The Graph API consists of several key components that work together to provide the functionality for building and executing neural network graphs.

### Graph

The `Graph` class is the central component that represents a computational graph. It contains a collection of nodes representing operations and the connections between them.

```mermaid
classDiagram
    class Graph {
        -std::vector~INode*~ _nodes
        -GraphContext _ctx
        -std::unique_ptr~PassManager~ _pass_manager
        +add_node(INode*)
        +add_connection(INode*, INode*)
        +finalize()
        +run()
    }
    
    class INode {
        <<interface>>
        +type()
        +forward_descriptors()
        +backward_descriptors()
    }
    
    class GraphContext {
        -Target _target
        -Configuration _config
    }
    
    class GraphManager {
        +execute_graph(Graph&)
        +configure_graph(Graph&)
    }
    
    Graph --> INode : contains
    Graph --> GraphContext : has
    Graph --> GraphManager : uses
```

Sources: [src/graph/Graph.cpp](), [src/graph/INode.cpp](), [src/graph/GraphContext.cpp](), [src/graph/GraphManager.cpp]()

### GraphBuilder

The `GraphBuilder` provides a simplified interface for constructing graphs by adding nodes and connections. It abstracts away the complexity of creating and connecting individual nodes.

```mermaid
flowchart TD
    Client["Client Code"] -->|"Uses"| Builder["GraphBuilder"]
    Builder -->|"Creates"| Graph["Graph"]
    
    subgraph "Node Creation Methods"
        Builder -->|"Creates"| Conv["add_convolution_layer()"]
        Builder -->|"Creates"| Pool["add_pooling_layer()"]
        Builder -->|"Creates"| Act["add_activation_layer()"]
        Builder -->|"Creates"| FC["add_fully_connected_layer()"]
        Builder -->|"Creates"| More["...other layers"]
    end
    
    Conv --> Graph
    Pool --> Graph
    Act --> Graph
    FC --> Graph
    More --> Graph
```

Sources: [src/graph/GraphBuilder.cpp]()

### Nodes

Nodes represent operations in the graph. Each node type corresponds to a specific neural network operation, such as convolution, pooling, or activation.

```mermaid
classDiagram
    class INode {
        <<interface>>
        +type()
        +forward_descriptors()
        +backward_descriptors()
    }
    
    INode <|-- ActivationLayerNode
    INode <|-- ConvolutionLayerNode
    INode <|-- PoolingLayerNode
    INode <|-- FullyConnectedLayerNode
    INode <|-- SoftmaxLayerNode
    INode <|-- BatchNormalizationLayerNode
    INode <|-- EltwiseLayerNode
    INode <|-- InputNode
    INode <|-- OutputNode
```

Sources: [src/graph/INode.cpp](), [src/graph/nodes/ActivationLayerNode.cpp](), [src/graph/nodes/ConvolutionLayerNode.cpp](), [src/graph/nodes/PoolingLayerNode.cpp]()

### Pass Manager

The `PassManager` handles optimization passes on the graph, such as node fusion, in-place operations, and execution method selection.

```mermaid
flowchart TD
    Graph["Graph"] -->|"Submits to"| PassManager["PassManager"]
    
    subgraph "Optimization Passes"
        PassManager -->|"Applies"| Fusion["NodeFusionMutator"]
        PassManager -->|"Applies"| InPlace["InPlaceOperationMutator"]
        PassManager -->|"Applies"| ExecMethod["NodeExecutionMethodMutator"]
        PassManager -->|"Applies"| GroupedConv["GroupedConvolutionMutator"]
        PassManager -->|"Applies"| Other["Other Mutators..."]
    end
    
    Fusion -->|"Optimizes"| OptGraph["Optimized Graph"]
    InPlace -->|"Optimizes"| OptGraph
    ExecMethod -->|"Optimizes"| OptGraph
    GroupedConv -->|"Optimizes"| OptGraph
    Other -->|"Optimizes"| OptGraph
```

Sources: [src/graph/PassManager.cpp](), [src/graph/mutators/NodeFusionMutator.cpp](), [src/graph/mutators/InPlaceOperationMutator.cpp](), [src/graph/mutators/NodeExecutionMethodMutator.cpp]()

### Backend and Execution

The Graph API supports different backends, with the NEON backend for CPU execution being the primary focus in the provided code. The backend handles validation and execution of the graph on the specific hardware.

```mermaid
flowchart TD
    Graph["Graph"] -->|"Executed by"| GraphManager["GraphManager"]
    GraphManager -->|"Creates"| Workload["Workload"]
    
    subgraph "Backend"
        Workload -->|"Configures"| NEDeviceBackend["NEDeviceBackend"]
        NEDeviceBackend -->|"Uses"| NENodeValidator["NENodeValidator"]
        NEDeviceBackend -->|"Uses"| NEFunctionFactory["NEFunctionFactory"]
    end
    
    NEFunctionFactory -->|"Creates"| Functions["Functions"]
    Functions -->|"Execute on"| Runtime["ACL Runtime"]
```

Sources: [src/graph/GraphManager.cpp](), [src/graph/Workload.cpp](), [src/graph/backends/NEON/NEDeviceBackend.cpp](), [src/graph/backends/NEON/NENodeValidator.cpp](), [src/graph/backends/NEON/NEFunctionFactory.cpp]()

## Using the Graph API

### Basic Graph Construction

Here's an example of how the Graph API is used to construct a simple neural network graph:

```mermaid
flowchart LR
    Input["Input"] --> Conv["Convolution\nLayer"] --> Act["Activation\nLayer"] --> Pool["Pooling\nLayer"] --> FC["Fully Connected\nLayer"] --> Softmax["Softmax\nLayer"] --> Output["Output"]
```

This kind of network can be built using the GraphBuilder as follows:

```cpp
// Create graph context and graph
GraphContext ctx;
Graph graph(ctx);

// Create graph builder
GraphBuilder builder(graph);

// Add input node
auto input = builder.add_input_node(TensorDescriptor(TensorShape(28, 28, 1), DataType::F32));

// Build network
auto conv   = builder.add_convolution_layer(input, 32, Size2D(5, 5), PadStrideInfo(1, 1, 2, 2));
auto act1   = builder.add_activation_layer(conv, ActivationLayerInfo(ActivationLayerInfo::ActivationFunction::RELU));
auto pool   = builder.add_pooling_layer(act1, PoolingLayerInfo(PoolingType::MAX, Size2D(2, 2), PadStrideInfo(2, 2, 0, 0)));
auto fc     = builder.add_fully_connected_layer(pool, 10);
auto softmax = builder.add_softmax_layer(fc);
auto output = builder.add_output_layer(softmax);

// Finalize graph
graph.finalize();
```

Sources: [src/graph/GraphBuilder.cpp]()

### Execution Flow

Once a graph is constructed, it goes through several stages before execution:

```mermaid
sequenceDiagram
    participant Client as Client Code
    participant Graph as Graph
    participant PassManager as PassManager
    participant GraphManager as GraphManager
    participant Backend as Backend
    participant Runtime as Runtime
    
    Client->>Graph: finalize()
    Graph->>PassManager: run_passes()
    PassManager-->>Graph: optimized graph
    Client->>Graph: run()
    Graph->>GraphManager: execute_graph()
    GraphManager->>GraphManager: prepare_workload()
    GraphManager->>Backend: configure_node()
    Backend->>Backend: validate_node()
    Backend->>Runtime: create_function()
    GraphManager->>Runtime: execute_workload()
    Runtime-->>GraphManager: execution results
    GraphManager-->>Graph: results
    Graph-->>Client: output tensors
```

Sources: [src/graph/Graph.cpp](), [src/graph/GraphManager.cpp](), [src/graph/detail/ExecutionHelpers.cpp]()

## Graph Optimization

The Graph API includes several optimizations to improve performance:

### Node Fusion

Combines multiple nodes into a single, more efficient operation when possible.

```mermaid
flowchart LR
    subgraph "Before Fusion"
        Conv1["Convolution"] --> BN1["Batch\nNormalization"] --> Act1["Activation"]
    end
    
    Arrow["⟹"]
    
    subgraph "After Fusion"
        FusedNode["Fused Convolution\n+ Batch Normalization\n+ Activation"]
    end
```

Sources: [src/graph/mutators/NodeFusionMutator.cpp]()

### In-Place Operations

Modifies tensors in-place to reduce memory usage when possible.

```mermaid
flowchart LR
    subgraph "Before Optimization"
        A["Tensor A"] --> Op1["Operation"] --> B["Tensor B"] --> Op2["In-place\nOperation"] --> C["Tensor C"]
    end
    
    Arrow["⟹"]
    
    subgraph "After Optimization"
        A2["Tensor A"] --> Op1_2["Operation"] --> B2["Tensor B"] --> Op2_2["In-place\nOperation"]
        Op2_2 -.-> B2
    end
```

Sources: [src/graph/mutators/InPlaceOperationMutator.cpp]()

### Memory Management

The Graph API implements memory optimizations through tensor handle allocators and cross-layer memory management.

```mermaid
flowchart TD
    Graph["Graph"] --> MemoryManager["Cross-Layer\nMemory Manager"]
    MemoryManager --> TensorHandles["Tensor Handles"]
    TensorHandles --> Allocators["Allocators"]
    
    subgraph "Memory Optimizations"
        Allocators --> Pool["Memory Pool"]
        Allocators --> Reuse["Tensor Reuse"]
        Allocators --> Overlap["Memory Overlap"]
    end
```

Sources: [src/graph/detail/CrossLayerMemoryManagerHelpers.cpp]()

## Graph Visualization

The Graph API includes a DotGraphPrinter for visualizing the constructed graph, which can be useful for debugging and understanding complex networks.

```mermaid
flowchart LR
    Graph["Graph"] --> DotGraphPrinter["DotGraphPrinter"]
    DotGraphPrinter --> DotFile["DOT File"]
    DotFile --> Graphviz["Graphviz"]
    Graphviz --> Visualization["Graph Visualization"]
```

Sources: [src/graph/printers/DotGraphPrinter.cpp]()

## Backend Support

The Graph API primarily supports the NEON backend for CPU execution in the provided codebase, but is designed to be extensible to other backends.

```mermaid
flowchart TD
    Graph["Graph API"] --> BackendRegistry["Backend Registry"]
    
    BackendRegistry --> NEDeviceBackend["NEON Device Backend"]
    
    NEDeviceBackend --> NEFunctionFactory["NEON Function Factory"]
    NEDeviceBackend --> NENodeValidator["NEON Node Validator"]
    NEDeviceBackend --> NETensorHandle["NEON Tensor Handle"]
    
    NEFunctionFactory --> NEFunctions["NEON Functions"]
    NEFunctions --> Runtime["ACL Runtime"]
```

Sources: [src/graph/backends/BackendRegistry.cpp](), [src/graph/backends/NEON/NEDeviceBackend.cpp](), [src/graph/backends/NEON/NEFunctionFactory.cpp](), [src/graph/backends/NEON/NENodeValidator.cpp]()

## Supported Layer Types

The Graph API supports a wide range of neural network layer types:

| Layer Type | Description | Node Class |
|------------|-------------|------------|
| Input | Input to the network | InputNode |
| Output | Output from the network | OutputNode |
| Convolution | Convolutional layer | ConvolutionLayerNode |
| Depthwise Convolution | Depthwise separable convolution | DepthwiseConvolutionLayerNode |
| Pooling | Max or average pooling | PoolingLayerNode |
| Activation | Activation functions like ReLU | ActivationLayerNode |
| Fully Connected | Dense/fully connected layer | FullyConnectedLayerNode |
| Softmax | Softmax normalization | SoftmaxLayerNode |
| Batch Normalization | Batch normalization | BatchNormalizationLayerNode |
| Concatenate | Tensor concatenation | ConcatenateLayerNode |
| Elementwise | Element-wise operations | EltwiseLayerNode |
| Normalization | Local response normalization | NormalizationLayerNode |
| Reshape | Tensor reshaping | ReshapeLayerNode |
| ... | And many more | ... |

Sources: [src/graph/nodes/]() directory with various node implementations

## Integration with the Arm Compute Library

The Graph API integrates with the broader Arm Compute Library ecosystem:

```mermaid
flowchart TD
    subgraph "Application"
        Client["Client Application"]
    end
    
    Client -->|"High-level API"| GraphAPI["Graph API"]
    Client -->|"Low-level API"| DirectAPI["Direct C++ API"]
    
    subgraph "Arm Compute Library"
        GraphAPI --> Runtime["Runtime"]
        DirectAPI --> Runtime
        Runtime --> Core["Core Kernels"]
    end
    
    subgraph "Hardware"
        Core --> CPU["CPU (NEON/SVE)"]
        Core --> GPU["GPU (OpenCL)"]
    end
```

The Graph API builds on top of the runtime and core components, offering a higher level of abstraction for neural network construction and execution.

Sources: [src/graph/Graph.cpp](), [src/graph/GraphManager.cpp](), [src/graph/backends/NEON/NEFunctionFactory.cpp]()

---

