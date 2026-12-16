<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/morph-net · page 4 Network Regularizers · fetched 2026-11-24 -->

# Network Regularizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [morph_net/network_regularizers/BUILD](morph_net/network_regularizers/BUILD)
- [morph_net/network_regularizers/logistic_sigmoid_regularizer.py](morph_net/network_regularizers/logistic_sigmoid_regularizer.py)
- [morph_net/network_regularizers/logistic_sigmoid_regularizers_test.py](morph_net/network_regularizers/logistic_sigmoid_regularizers_test.py)

</details>



Network Regularizers are a core component of the MorphNet framework that enable targeted optimization of neural networks based on specific resource constraints. They compute regularization terms that penalize resource usage during training, driving the network structure toward a more efficient configuration. 

For information about specific regularization methods (Gamma, Group Lasso, etc.), see [Regularization Methods](#2.1). For details on the overall structure learning workflow, see [Structure Learning Workflow](#2.2).

## Overview

Network Regularizers analyze a neural network's operations to calculate costs and apply appropriate penalties during training. Each regularizer targets a specific resource constraint, allowing users to optimize networks for different deployment scenarios.

```mermaid
graph LR
    subgraph "NetworkRegularizers"
        FLOP["FLOPRegularizer"]
        ModelSize["ModelSizeRegularizer"]
        Latency["LatencyRegularizer"]
        Activation["ActivationRegularizer"]
    end
    
    subgraph "Resources Targeted"
        compCost["Computational Cost"]
        paramCount["Parameter Count"]
        inferTime["Inference Time"]
        activCount["Activation Count"]
    end
    
    FLOP --> compCost
    ModelSize --> paramCount
    Latency --> inferTime
    Activation --> activCount
    
    subgraph "Implementation Classes"
        nrInterface["NetworkRegularizer<br>(Interface)"]
        lsReg["LogisticSigmoidRegularizer<br>(Abstract Base)"]
        flop["flop_regularizer.py"]
        model["model_size_regularizer.py"]
        latency["latency_regularizer.py"]
        act["activation_regularizer.py"]
    end
    
    nrInterface --> lsReg
    lsReg --> flop
    lsReg --> model
    lsReg --> latency
    nrInterface --> act
```

*Diagram: Network Regularizer Types and Their Targets*

Sources: [morph_net/network_regularizers/BUILD:71-87](), [morph_net/network_regularizers/BUILD:110-126](), [morph_net/network_regularizers/BUILD:148-164](), [morph_net/network_regularizers/BUILD:12-27]()

## Types of Network Regularizers

MorphNet provides four primary network regularizers, each targeting a different resource constraint:

| Regularizer | Target Resource | Description | Implementation |
|-------------|----------------|-------------|----------------|
| FLOP Regularizer | Computational cost | Reduces the number of floating-point operations required by the model | [flop_regularizer.py]() |
| Model Size Regularizer | Memory usage | Reduces the number of parameters in the model | [model_size_regularizer.py]() |
| Latency Regularizer | Inference time | Optimizes the model for faster prediction time | [latency_regularizer.py]() |
| Activation Regularizer | Activation memory | Reduces the number of activations in the network | [activation_regularizer.py]() |

Sources: [morph_net/network_regularizers/BUILD:71-87](), [morph_net/network_regularizers/BUILD:110-126](), [morph_net/network_regularizers/BUILD:148-164](), [morph_net/network_regularizers/BUILD:12-27]()

## Network Regularizer Architecture

Network Regularizers follow a common architecture pattern, leveraging several key components to analyze and regularize deep neural networks.

```mermaid
classDiagram
    class NetworkRegularizer {
        <<interface>>
        +get_regularization_term()
        +get_cost()
        +op_regularizer_manager
    }
    
    class LogisticSigmoidRegularizer {
        <<abstract>>
        -_manager: OpRegularizerManager
        -_calculator: CostCalculator
        +get_calculator()* 
        +get_regularization_term()
        +get_cost()
        +op_regularizer_manager
    }
    
    class FLOPRegularizer {
        +get_calculator() 
    }
    
    class ModelSizeRegularizer {
        +get_calculator()
    }
    
    class LatencyRegularizer {
        +get_calculator()
    }
    
    class ActivationRegularizer {
        +get_calculator()
    }
    
    class OpRegularizerManager {
        +get_regularizer()
        +slice_op()
        +process_ops()
        +is_source_op()
    }
    
    class CostCalculator {
        -op_regularizer_manager
        -resource_function
        +get_cost()
        +get_regularization_term()
    }
    
    NetworkRegularizer <|-- LogisticSigmoidRegularizer
    NetworkRegularizer <|-- ActivationRegularizer
    LogisticSigmoidRegularizer <|-- FLOPRegularizer
    LogisticSigmoidRegularizer <|-- ModelSizeRegularizer
    LogisticSigmoidRegularizer <|-- LatencyRegularizer
    
    LogisticSigmoidRegularizer --> OpRegularizerManager
    LogisticSigmoidRegularizer --> CostCalculator
```

*Diagram: Network Regularizer Class Hierarchy and Component Relationships*

Sources: [morph_net/network_regularizers/logistic_sigmoid_regularizer.py:21-96](), [morph_net/network_regularizers/BUILD:71-87](), [morph_net/network_regularizers/BUILD:110-126](), [morph_net/network_regularizers/BUILD:148-164](), [morph_net/network_regularizers/BUILD:12-27]()

## Core Components

Network Regularizers are built upon several key components:

### NetworkRegularizer Interface

The base interface that all network regularizers implement, providing methods to get the regularization term and cost.

### OpRegularizerManager

Manages the regularization of individual operations in the network, including:
- Tracking regularizer instances for each op
- Coordinating between ops through op handlers
- Identifying source ops (those that directly affect the network structure)

### CostCalculator

Calculates the resource cost and regularization term based on the network structure and a specific resource function.

### Resource Functions

Functions that calculate the resource usage of specific operations:
- FLOP functions
- Latency functions
- Model size functions
- Activation count functions

Sources: [morph_net/network_regularizers/BUILD:44-48](), [morph_net/network_regularizers/BUILD:181-189]()

## LogisticSigmoidRegularizer

The `LogisticSigmoidRegularizer` is a specialized base class for network regularizers that use probabilistic sampling. It allows for more flexible regularization approaches, particularly when combined with the Logistic Sigmoid regularization method.

Key features:
- Supports regularization on binary masks or probability vectors
- Configurable threshold for determining "alive" values 
- Works with the LogisticSigmoidSourceOpHandler for handling probabilistic gating operations

```mermaid
graph TD
    subgraph "LogisticSigmoidRegularizer"
        init["__init__()"]
        getCalc["get_calculator()"]
        getReg["get_regularization_term()"]
        getCost["get_cost()"]
    end
    
    subgraph "Dependencies"
        lsHandler["LogisticSigmoidSourceOpHandler"]
        opHandlerDict["op_handlers.get_gamma_op_handler_dict()"]
        oprManager["OpRegularizerManager"]
        pgReg["ProbabilisticGroupingRegularizer"]
        calc["CostCalculator"]
    end
    
    init --> lsHandler
    init --> opHandlerDict
    init --> oprManager
    init --> pgReg
    getCalc --> calc
    getReg --> calc
    getCost --> calc
```

*Diagram: LogisticSigmoidRegularizer Component Relationships*

Sources: [morph_net/network_regularizers/logistic_sigmoid_regularizer.py:21-96]()

## Network Regularizer Usage Flow

To use a network regularizer in MorphNet, you typically follow these steps:

```mermaid
flowchart TD
    A["Define model in TensorFlow"]
    B["Select Network Regularizer type\nbased on target resource"]
    C["Create Network Regularizer instance\nwith model's output ops"]
    D["Add regularization term\nto training loss"]
    E["Train model with\nregularization"]
    F["Export learned structure\nusing StructureExporter"]
    
    A --> B --> C --> D --> E --> F
    
    subgraph "Example Code Flow"
        C1["output_ops = [model.output.op]"]
        C2["regularizer = flop_regularizer.GammaFlopsRegularizer(\n    output_ops, gamma=1e-8)"]
        C3["reg_loss = regularizer.get_regularization_term()"]
        C4["total_loss = loss + reg_loss"]
    end
    
    C --> C1 --> C2 --> C3 --> C4
```

*Diagram: Network Regularizer Usage Flow*

Sources: [morph_net/network_regularizers/logistic_sigmoid_regularizers_test.py:24-71]()

## Implementation Details

### Constructor Parameters

Network regularizers typically accept the following parameters:

- `output_boundary`: List of operations that define the output boundary of the subgraph to regularize
- `input_boundary`: Optional list of operations that define the input boundary (not regularized)
- `regularization_strength`: Controls how strongly the regularization is applied
- `alive_threshold`: Threshold below which values are considered "dead"
- Other regularizer-specific parameters

### Key Methods

- `get_regularization_term()`: Returns a tensor that can be added to the loss function during training
- `get_cost()`: Calculates the current resource cost of the network or specific operations
- `op_regularizer_manager`: Property providing access to the underlying OpRegularizerManager

Sources: [morph_net/network_regularizers/logistic_sigmoid_regularizer.py:25-81](), [morph_net/network_regularizers/logistic_sigmoid_regularizer.py:88-96]()

## Relationship with Other MorphNet Components

Network Regularizers work closely with other components in the MorphNet framework:

1. **Op Handlers**: Determine how different operations (Conv2D, BatchNorm, etc.) are handled during regularization
2. **Regularization Methods**: Provide the mathematical approach to regularization (Gamma, Group Lasso, etc.)
3. **Structure Exporter**: Uses the regularized network to export a new, optimized structure
4. **TPU Utilities**: Special support for running on TPUs

For a complete picture of how these components work together, see [System Architecture](#3).

Sources: [morph_net/network_regularizers/BUILD:71-87](), [morph_net/network_regularizers/BUILD:110-126](), [morph_net/network_regularizers/BUILD:148-164](), [morph_net/network_regularizers/BUILD:12-27]()

---

