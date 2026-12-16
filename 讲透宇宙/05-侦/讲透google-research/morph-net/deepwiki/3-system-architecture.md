<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/morph-net · page 3 System Architecture · fetched 2026-11-24 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [morph_net/BUILD](morph_net/BUILD)
- [morph_net/framework/BUILD](morph_net/framework/BUILD)
- [morph_net/network_regularizers/BUILD](morph_net/network_regularizers/BUILD)
- [morph_net/tools/BUILD](morph_net/tools/BUILD)

</details>



This page provides a comprehensive overview of MorphNet's system architecture, detailing how the various components fit together to enable neural network structure learning. It explains the core components, their interactions, and the flow of operations that make structure learning possible.

For an introduction to MorphNet concepts, see [Core Concepts](#2). For details about regularization methods, see [Regularization Methods](#2.1).

## High-Level Architecture

MorphNet's architecture consists of several interconnected components that work together to enable neural network structure optimization. The high-level architecture is designed around a regularization-based approach to structure learning.

```mermaid
classDiagram
    class NetworkRegularizer {
        <<interface>>
        +get_regularization_term()
        +get_cost()
    }
    
    class OpRegularizerManager {
        -op_slice_dict
        -op_group_dict
        -op_regularizer_dict
        +get_regularizer()
        +slice_op()
        +process_ops()
        +is_source_op()
    }
    
    class OpHandler {
        <<interface>>
        +assign_grouping()
        +create_regularizer()
    }
    
    class StructureExporter {
        -op_regularizer_manager
        +tensors
        +populate_tensor_values()
        +get_alive_counts()
        +save_alive_counts()
    }
    
    class CostCalculator {
        -op_regularizer_manager
        -resource_function
        +get_cost()
        +get_regularization_term()
    }
    
    class ResourceFunction {
        <<function>>
        +flop_function()
        +latency_function()
        +model_size_function()
        +activation_count_function()
    }
    
    NetworkRegularizer <|-- FLOPRegularizer
    NetworkRegularizer <|-- ModelSizeRegularizer
    NetworkRegularizer <|-- LatencyRegularizer
    NetworkRegularizer <|-- ActivationRegularizer
    
    NetworkRegularizer --> OpRegularizerManager
    NetworkRegularizer --> CostCalculator
    OpRegularizerManager --> OpHandler
    StructureExporter --> OpRegularizerManager
    CostCalculator --> ResourceFunction
    CostCalculator --> OpRegularizerManager
```

Sources:
- [morph_net/framework/op_regularizer_manager.py]()
- [morph_net/network_regularizers/cost_calculator.py]()
- [morph_net/tools/structure_exporter.py]()
- [morph_net/network_regularizers/resource_function.py]()

## MorphNet Workflow

The diagram below illustrates the typical workflow when using MorphNet for structure learning. It shows how different components interact during the process.

```mermaid
flowchart TD
    A["Seed Network"] --> B["Apply Network Regularizer"]
    B --> C["Structure Learning Phase"]
    C --> D["Export Learned Structure"]
    D --> E["Retrain Model with New Structure"]
    
    subgraph "Regularization Options"
        R1["Target Cost: FLOPs/Latency/Model Size"]
        R2["Method: Gamma/Group Lasso/Logistic Sigmoid"]
        R3["Regularization Strength"]
        R4["Threshold"]
    end
    
    R1 --> B
    R2 --> B
    R3 --> B
    R4 --> B
    
    subgraph "OpRegularizerManager"
        ORM1["Process Network Operations"]
        ORM2["Create Op Regularizers"]
        ORM3["Group Related Ops"]
    end
    
    B --> ORM1 --> ORM2 --> ORM3
    
    subgraph "Structure Exporter"
        SE1["Extract Alive Filters"]
        SE2["Format Structure"]
        SE3["Save JSON"]
    end
    
    D --> SE1 --> SE2 --> SE3
```

Sources:
- [morph_net/network_regularizers/flop_regularizer.py]()
- [morph_net/network_regularizers/model_size_regularizer.py]()
- [morph_net/network_regularizers/latency_regularizer.py]()
- [morph_net/tools/structure_exporter.py]()

## Core Framework Components

### OpRegularizerManager

The `OpRegularizerManager` is the central component of MorphNet's architecture. It manages operation regularizers and their grouping, maintaining dictionaries that track information about operations, their regularizers, and their grouping.

```mermaid
classDiagram
    class OpRegularizerManager {
        -op_slice_dict: dict
        -op_group_dict: dict
        -op_regularizer_dict: dict
        +get_regularizer(op)
        +slice_op(op, slice_index)
        +process_ops(ops)
        +is_source_op(op)
        +get_source_op_handler(op)
        +get_op_slices(op)
        +group_op_slices(op_slices, omit_source_op_slices)
    }
    
    class OpSlice {
        -op: tf.Operation
        -slice_index: int
        -size: int
    }
    
    class OpGroup {
        -op_slices: list
        -omit_source_op_slices: bool
    }
    
    OpRegularizerManager --> OpSlice: "creates and manages"
    OpRegularizerManager --> OpGroup: "creates and manages"
```

The `OpRegularizerManager` maintains three critical dictionaries:
- `op_slice_dict`: Maps operations to their slices
- `op_group_dict`: Maps operation slices to their groups
- `op_regularizer_dict`: Maps operation slices to their regularizers

Sources:
- [morph_net/framework/op_regularizer_manager.py]()

### Op Handlers

Op handlers are responsible for determining how different types of operations in the neural network should be regularized and grouped. They implement the `OpHandler` interface and provide specific behavior for different operation types.

```mermaid
classDiagram
    class OpHandler {
        <<interface>>
        +assign_grouping(op_slice, op_group_dict, op_slice_dict)
        +create_regularizer(op_slice)
    }
    
    class GroupingOpHandler {
        +assign_grouping(op_slice, op_group_dict, op_slice_dict)
        +create_regularizer(op_slice)
    }
    
    class GroupLassoBaseOpHandler {
        +assign_grouping(op_slice, op_group_dict, op_slice_dict)
        +create_regularizer(op_slice)
    }
    
    class ConvSourceOpHandler {
        +assign_grouping(op_slice, op_group_dict, op_slice_dict)
        +create_regularizer(op_slice)
    }
    
    class BatchNormSourceOpHandler {
        +assign_grouping(op_slice, op_group_dict, op_slice_dict)
        +create_regularizer(op_slice)
    }
    
    OpHandler <|-- GroupingOpHandler
    OpHandler <|-- GroupLassoBaseOpHandler
    GroupLassoBaseOpHandler <|-- ConvSourceOpHandler
    OpHandler <|-- BatchNormSourceOpHandler
```

Some key op handlers include:
- `ConvSourceOpHandler`: Handles convolutional operations
- `BatchNormSourceOpHandler`: Handles batch normalization operations
- `MatMulSourceOpHandler`: Handles matrix multiplication operations
- `GroupingOpHandler`: Base class for handlers that primarily assign grouping

Sources:
- [morph_net/framework/op_handler.py]()
- [morph_net/framework/conv_source_op_handler.py]()
- [morph_net/framework/batch_norm_source_op_handler.py]()
- [morph_net/framework/grouping_op_handler.py]()

## Network Regularizers

Network regularizers are the high-level components that define what aspects of the neural network to optimize. They implement the `NetworkRegularizer` interface and work with the `OpRegularizerManager` and `CostCalculator` to compute regularization terms.

```mermaid
classDiagram
    class NetworkRegularizer {
        <<interface>>
        +get_regularization_term()
        +get_cost()
    }
    
    class FLOPRegularizer {
        -op_regularizer_manager
        -cost_calculator
        +get_regularization_term()
        +get_cost()
    }
    
    class ModelSizeRegularizer {
        -op_regularizer_manager
        -cost_calculator
        +get_regularization_term()
        +get_cost()
    }
    
    class LatencyRegularizer {
        -op_regularizer_manager
        -cost_calculator
        +get_regularization_term()
        +get_cost()
    }
    
    class ActivationRegularizer {
        -op_regularizer_manager
        -cost_calculator
        +get_regularization_term()
        +get_cost()
    }
    
    NetworkRegularizer <|-- FLOPRegularizer
    NetworkRegularizer <|-- ModelSizeRegularizer
    NetworkRegularizer <|-- LatencyRegularizer
    NetworkRegularizer <|-- ActivationRegularizer
```

Each network regularizer type targets different aspects of the neural network:
- `FLOPRegularizer`: Targets floating-point operations (computational cost)
- `ModelSizeRegularizer`: Targets number of parameters
- `LatencyRegularizer`: Targets inference time
- `ActivationRegularizer`: Targets number of activations

Sources:
- [morph_net/network_regularizers/flop_regularizer.py]()
- [morph_net/network_regularizers/model_size_regularizer.py]()
- [morph_net/network_regularizers/latency_regularizer.py]()
- [morph_net/network_regularizers/activation_regularizer.py]()

### Regularization Methods

Each network regularizer can use different regularization methods to encourage sparsity in the network:

```mermaid
flowchart TD
    NetworkRegularizer --> GammaRegularization
    NetworkRegularizer --> GroupLassoRegularization
    NetworkRegularizer --> LogisticSigmoidRegularization
    
    subgraph "Gamma Regularization"
        GammaRegularization --> BatchNormOps
    end
    
    subgraph "Group Lasso Regularization"
        GroupLassoRegularization --> ConvOps
        GroupLassoRegularization --> MatMulOps
    end
    
    subgraph "Logistic Sigmoid Regularization"
        LogisticSigmoidRegularization --> ProbabilisticGating
        ProbabilisticGating --> ActivationGating
    end
```

Sources:
- [morph_net/op_regularizers/gamma_l1_regularizer.py]()
- [morph_net/op_regularizers/group_lasso_regularizer.py]()
- [morph_net/network_regularizers/logistic_sigmoid_regularizer.py]()

## Cost Calculator and Resource Functions

The `CostCalculator` works with resource functions to compute the cost of the network based on the regularization applied.

```mermaid
classDiagram
    class CostCalculator {
        -op_regularizer_manager
        -resource_function
        +get_cost()
        +get_regularization_term()
    }
    
    class ResourceFunction {
        <<function>>
    }
    
    class FLOPFunction {
        +__call__(op_slice, is_regularization)
    }
    
    class LatencyFunction {
        +__call__(op_slice, is_regularization)
    }
    
    class ModelSizeFunction {
        +__call__(op_slice, is_regularization)
    }
    
    class ActivationCountFunction {
        +__call__(op_slice, is_regularization)
    }
    
    ResourceFunction <|-- FLOPFunction
    ResourceFunction <|-- LatencyFunction
    ResourceFunction <|-- ModelSizeFunction
    ResourceFunction <|-- ActivationCountFunction
    
    CostCalculator --> ResourceFunction: "uses"
```

Resource functions calculate the cost of operations based on their type and the regularization being applied:
- `flop_function`: Calculates FLOPs for operations
- `latency_function`: Calculates latency for operations
- `model_size_function`: Calculates parameter count for operations
- `activation_count_function`: Calculates activation count for operations

Sources:
- [morph_net/network_regularizers/cost_calculator.py]()
- [morph_net/network_regularizers/resource_function.py]()

## Structure Exporter

The `StructureExporter` is responsible for extracting and saving the learned network structure after regularization has been applied.

```mermaid
classDiagram
    class StructureExporter {
        -op_regularizer_manager: OpRegularizerManager
        +tensors: list
        +populate_tensor_values(session)
        +get_alive_counts()
        +save_alive_counts(filename)
    }
    
    class OpRegularizerManager {
        -op_slice_dict: dict
        -op_group_dict: dict
        -op_regularizer_dict: dict
    }
    
    StructureExporter --> OpRegularizerManager: "uses"
```

The `StructureExporter` works as follows:
1. Collects tensor values from the network
2. Determines "alive" (non-regularized) outputs for each operation
3. Formats and saves this information for use in retraining

Sources:
- [morph_net/tools/structure_exporter.py]()

## Configurable Operations

The `ConfigurableOps` module provides operations that can modify the network's structure based on the learned parameters, particularly useful with probabilistic methods like Logistic Sigmoid regularization.

```mermaid
flowchart TD
    subgraph "Configurable Ops"
        configConv2D["configurable_conv2d"]
        configFC["configurable_fully_connected"]
        configBN["configurable_batch_norm"]
    end
    
    StructureExporter --> configConv2D
    StructureExporter --> configFC
    StructureExporter --> configBN
    
    configConv2D --> NewModel["Reconfigured Model"]
    configFC --> NewModel
    configBN --> NewModel
```

Sources:
- [morph_net/tools/configurable_ops.py]()

## Integration with TensorFlow Models

MorphNet integrates with TensorFlow models through its regularization framework and operation handlers. The diagram below shows how MorphNet components interact with TensorFlow model operations.

```mermaid
flowchart LR
    subgraph "TensorFlow Model"
        Conv2D["tf.nn.conv2d"]
        BatchNorm["tf.nn.batch_normalization"]
        MatMul["tf.matmul"]
        DepthwiseConv["tf.nn.depthwise_conv2d"]
    end
    
    subgraph "MorphNet OpHandlers"
        ConvHandler["ConvSourceOpHandler"]
        BNHandler["BatchNormSourceOpHandler"]
        MatMulHandler["MatMulSourceOpHandler"]
        DepthwiseHandler["DepthwiseConvolutionOpHandler"]
    end
    
    subgraph "OpRegularizerManager"
        ORM["OpRegularizerManager"]
    end
    
    subgraph "Network Regularizers"
        NR["FLOPRegularizer/ModelSizeRegularizer/etc."]
    end
    
    Conv2D --> ConvHandler
    BatchNorm --> BNHandler
    MatMul --> MatMulHandler
    DepthwiseConv --> DepthwiseHandler
    
    ConvHandler --> ORM
    BNHandler --> ORM
    MatMulHandler --> ORM
    DepthwiseHandler --> ORM
    
    ORM --> NR
```

Sources:
- [morph_net/framework/op_regularizer_manager.py]()
- [morph_net/framework/conv_source_op_handler.py]()
- [morph_net/framework/batch_norm_source_op_handler.py]()
- [morph_net/framework/matmul_source_op_handler.py]()
- [morph_net/framework/depthwise_convolution_op_handler.py]()

## End-to-End System Flow

This diagram represents the end-to-end flow of operations in MorphNet, from creating a neural network to exporting its optimized structure.

```mermaid
sequenceDiagram
    participant TF as TensorFlow Model
    participant NR as Network Regularizer
    participant ORM as OpRegularizerManager
    participant OH as Op Handlers
    participant CC as Cost Calculator
    participant SE as Structure Exporter
    
    TF->>NR: Create Neural Network
    NR->>ORM: Initialize Manager
    ORM->>OH: Register Op Handlers
    NR->>ORM: Process Network Ops
    ORM->>OH: Assign Grouping
    ORM->>OH: Create Regularizers
    NR->>CC: Calculate Costs
    CC->>ORM: Get Regularizers
    NR->>TF: Add Regularization Term
    TF->>TF: Train Network
    TF->>SE: Export Structure
    SE->>ORM: Get Alive Counts
    SE->>TF: Save Structure for Retraining
```

Sources:
- [morph_net/framework/op_regularizer_manager.py]()
- [morph_net/network_regularizers/flop_regularizer.py]()
- [morph_net/tools/structure_exporter.py]()

## Summary Table of Key Components

| Component | Purpose | Key Classes | Source Files |
|-----------|---------|-------------|-------------|
| Operation Regularizer Manager | Manages op regularizers and grouping | `OpRegularizerManager` | [morph_net/framework/op_regularizer_manager.py]() |
| Op Handlers | Handle different operation types | `OpHandler`, `ConvSourceOpHandler`, etc. | [morph_net/framework/op_handler.py](), [morph_net/framework/conv_source_op_handler.py]() |
| Network Regularizers | Apply regularization to networks | `FLOPRegularizer`, `ModelSizeRegularizer`, etc. | [morph_net/network_regularizers/flop_regularizer.py](), [morph_net/network_regularizers/model_size_regularizer.py]() |
| Cost Calculator | Calculate regularization costs | `CostCalculator` | [morph_net/network_regularizers/cost_calculator.py]() |
| Resource Functions | Define cost metrics | `flop_function`, `latency_function`, etc. | [morph_net/network_regularizers/resource_function.py]() |
| Structure Exporter | Export learned structure | `StructureExporter` | [morph_net/tools/structure_exporter.py]() |
| Configurable Ops | Create networks with learned structure | `configurable_conv2d`, etc. | [morph_net/tools/configurable_ops.py]() |

---

