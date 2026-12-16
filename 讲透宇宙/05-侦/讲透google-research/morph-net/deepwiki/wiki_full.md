# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [g3doc/MorphNet_GTC2019.pdf](g3doc/MorphNet_GTC2019.pdf)

</details>



## Purpose and Scope

MorphNet is a framework for learning deep neural network structure during training through continuous relaxation of the network-structure learning problem. It automatically adjusts the number of neurons or filters in each layer of a neural network to optimize for resource constraints while maintaining performance. MorphNet doesn't change the network's topology (number of layers or connectivity pattern), but rather focuses on modifying the width of layers.

For detailed information on the theoretical concepts behind MorphNet, see [Core Concepts](#2). For system architecture details, see [System Architecture](#3).

## Key Features

MorphNet provides a systematic approach to neural network architecture optimization with the following key features:

- **Resource-Constrained Optimization**: Targets specific resources like FLOPs, model size, or inference latency
- **Structure Learning During Training**: Learns which neurons/filters to keep or remove while training for the primary task
- **Continuous Relaxation**: Uses continuous relaxation techniques rather than discrete pruning decisions
- **Automatic Architecture Design**: Replaces manual trial-and-error in selecting layer sizes
- **Two-Phase Approach**: Structure learning phase followed by retraining with the optimized structure

Sources: [README.md:13-33]()

## How MorphNet Works

MorphNet works by adding regularizers that target the consumption of specific resources to the training loss. When both losses are minimized together via gradient descent, the network learns to reduce resource usage while maintaining task performance.

```mermaid
flowchart TD
    A["Seed Network"] --> B["Add Resource Regularizer"]
    B --> C["Train with Combined Loss"]
    C --> D["Extract Optimized Structure"]
    D --> E["Retrain Network from Scratch"]

    subgraph "Regularization Process"
        F["Task Loss"] --> G["Combined Loss"]
        H["Resource Regularization Loss"] --> G
    end

    C --> F
    C --> H
```

The regularizer works by gradually reducing the influence of less important filters or neurons. Once their contribution becomes small enough (below a threshold), they're marked for removal from the network.

Sources: [README.md:15-19](), [README.md:93-121]()

## Main Components

MorphNet consists of several key components that work together to enable structure learning:

```mermaid
classDiagram
    class NetworkRegularizer {
        <<interface>>
        +get_regularization_term()
        +get_cost()
    }
    
    class OpRegularizerManager {
        -Manages op regularizers
        -Tracks op grouping
        -Processes network graph
    }
    
    class StructureExporter {
        -Extracts learned structure
        -Saves structure to JSON
    }
    
    class RegularizerFactory {
        -Creates appropriate regularizers
        -Supports different algorithms
        -Targets different resources
    }
    
    NetworkRegularizer <|-- FLOPRegularizer
    NetworkRegularizer <|-- ModelSizeRegularizer
    NetworkRegularizer <|-- LatencyRegularizer
    
    NetworkRegularizer --> OpRegularizerManager
    OpRegularizerManager --> StructureExporter
    RegularizerFactory --> NetworkRegularizer
```

1. **Network Regularizers**: Different regularizers target specific resources (FLOPs, model size, latency)
2. **OpRegularizerManager**: Manages operation regularizers and their grouping
3. **Structure Exporter**: Extracts and saves the learned network structure
4. **Op Handlers**: Determine how different operations are regularized

Sources: [README.md:130-154]()

## Regularization Methods

MorphNet supports three main regularization algorithms:

1. **LogisticSigmoid** (recommended): A probabilistic approach to channel regularization that requires adding gating layers to the model
2. **Gamma**: Designed for models with batch normalization layers (requires batch norm scale to be enabled)
3. **GroupLasso**: Designed for models without batch normalization

Each regularization method can target different resource constraints:

| Regularizer Target | Description | Use Case |
|-------------------|-------------|----------|
| FLOPs | Targets computational cost | Resource-constrained inference (e.g., mobile devices) |
| Model Size | Targets number of parameters | Memory-constrained deployment |
| Latency | Optimizes for inference time | Real-time applications |

Sources: [README.md:132-154]()

## Typical Workflow

Using MorphNet involves the following steps:

```mermaid
flowchart TD
    A["1. Choose a regularizer"] --> B["2. Initialize regularizer with\nthreshold and boundary ops"]
    B --> C["3. Add regularization term to loss"]
    C --> D["4. Train model (structure learning)"]
    D --> E["5. Export proposed structure"]
    E --> F["6. Modify model using exported structure"]
    F --> G["7. Retrain model from scratch\nwithout MorphNet regularizer"]
```

1. **Choose a regularizer** based on your target cost and model architecture
2. **Initialize the regularizer** with a threshold and boundary operations
3. **Add the regularization term** to your training loss
4. **Train the model** for structure learning
5. **Save the proposed structure** with the `StructureExporter`
6. **Modify your model** using the exported structure
7. **Retrain the model** from scratch without the MorphNet regularizer

The key hyperparameters for MorphNet are:
- **Regularization strength**: Controls the trade-off between task performance and resource usage
- **Alive threshold**: Determines when an activation is considered alive or dead

Sources: [README.md:36-121]()

## Code Example

Here's an example of how to use MorphNet to reduce the number of FLOPs in a model:

1. Add gated activations to your model
2. Create a FLOPs regularizer targeting the model's output
3. Add the regularization term to your loss
4. Train the model and export the learned structure

The regularizer traverses the graph, starting from the output, and applies regularization to operations it encounters.

Sources: [README.md:166-202]()

## Summary

MorphNet offers a principled approach to neural network structure optimization by introducing resource-targeted regularization during training. By regularizing for specific resources like FLOPs, model size, or latency, MorphNet can automatically adjust the width of network layers to find efficient architectures without changing the overall network topology.

The two-phase approach (structure learning followed by retraining) allows for effective exploration of network architectures while maintaining performance on the primary task. This makes MorphNet a valuable tool for efficiently deploying neural networks in resource-constrained environments.

Sources: [README.md:120-131]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [g3doc/MorphNet_GTC2019.pdf](g3doc/MorphNet_GTC2019.pdf)
- [morph_net/network_regularizers/BUILD](morph_net/network_regularizers/BUILD)

</details>



This page explains the fundamental concepts of MorphNet, focusing on its approaches to neural network structure learning through regularization. It covers the key ideas that drive MorphNet's operation, the regularization methods used, and the overall structure learning process. For implementation details of specific components, see [Framework Components](#5) and [Network Regularizers](#4).

## Structure Learning in MorphNet

MorphNet learns neural network structure during training by applying regularization to push the influence of certain filters or neurons toward zero. Once these elements are sufficiently small, they are marked for removal, creating a more efficient network structure.

The key principle is **continuous relaxation** of the structure learning problem. Rather than making discrete decisions about network structure, MorphNet reformulates it as a continuous optimization problem that can be solved using standard gradient-based methods.

```mermaid
flowchart TD
    A["Seed Network"] --> B["Apply Regularization"]
    B --> C["Structure Learning Phase"]
    C --> D["Mark Channels for Removal"]
    D --> E["Export Structure"]
    E --> F["Rebuild & Retrain Network"]
    F --> G["Optimized Network"]

    subgraph "Core Concept: Continuous Relaxation"
        B
        C
        D
    end
```

Sources: [README.md:15-19]()

## Regularization Methods

MorphNet offers three primary regularization methods, each with different characteristics and use cases:

| Method | Description | Use Case | Code Implementation |
|--------|-------------|----------|---------------------|
| **Gamma** | Uses BatchNorm gamma parameters to identify important channels | Networks with BatchNorm | `GammaFlopsRegularizer`, `GammaModelSizeRegularizer` |
| **Group Lasso** | Applies group sparsity to identify groups of weights to remove | Networks without BatchNorm | `GroupLassoFlopsRegularizer`, `GroupLassoModelSizeRegularizer` |
| **Logistic Sigmoid** | Uses probabilistic gating to learn structure | Any network type (requires adding gating layers) | `LogisticSigmoidFlopsRegularizer`, `LogisticSigmoidModelSizeRegularizer` |

The Logistic Sigmoid method (also known as FiGS - Fine-Grained Stochastic Architecture Search) is the newest and recommended approach, offering better performance and more flexibility. It requires adding "gating layers" to the model which probabilistically turn channels on or off during training.

```mermaid
classDiagram
    class NetworkRegularizer {
        <<interface>>
        +get_regularization_term()
        +get_cost()
    }
    
    class GammaFlopsRegularizer {
        +threshold
        +regularization_vector
        +get_regularization_term()
        +get_cost()
    }
    
    class GroupLassoFlopsRegularizer {
        +threshold
        +regularization_vector
        +get_regularization_term()
        +get_cost()
    }
    
    class LogisticSigmoidFlopsRegularizer {
        +threshold
        +regularization_vector
        +get_regularization_term()
        +get_cost()
    }
    
    NetworkRegularizer <|-- GammaFlopsRegularizer
    NetworkRegularizer <|-- GroupLassoFlopsRegularizer
    NetworkRegularizer <|-- LogisticSigmoidFlopsRegularizer
```

Sources: [README.md:132-147](), [morph_net/network_regularizers/BUILD:70-87](), [morph_net/network_regularizers/BUILD:147-164](), [morph_net/network_regularizers/BUILD:205-217]()

## Resource Targeting Regularization

MorphNet can target different computational resources based on application requirements:

1. **FLOP Regularizer**: Targets the computational cost (floating-point operations) of the network
2. **Model Size Regularizer**: Targets the number of weights/parameters in the network
3. **Latency Regularizer**: Targets the inference time based on hardware characteristics
4. **Activation Regularizer**: Targets the number of activations in the network

Each regularizer type has implementations for the different regularization methods (Gamma, Group Lasso, and Logistic Sigmoid).

```mermaid
flowchart LR
    A["Network Model"] --> B["Resource Calculation"]
    B --> C["Regularization Term"]
    C --> D["Loss Function"]
    D --> E["Parameter Updates"]
    E --> A

    subgraph "Resource Functions"
        F["flop_function()"]
        G["model_size_function()"]
        H["latency_function()"]
        I["activation_count_function()"]
    end

    B --- F
    B --- G
    B --- H
    B --- I
```

Sources: [morph_net/network_regularizers/BUILD:12-26](), [morph_net/network_regularizers/BUILD:70-87](), [morph_net/network_regularizers/BUILD:110-126](), [morph_net/network_regularizers/BUILD:147-164](), [morph_net/network_regularizers/BUILD:180-188]()

## Structure Learning Workflow

The MorphNet structure learning process follows a two-phase approach:

### Phase 1: Structure Learning
1. Start with a fully-trained or randomly initialized "seed network"
2. Add a MorphNet regularizer to the loss function
3. Train the network with this regularized loss
4. As training progresses, some channels/filters become less important and have their regularization values pushed toward zero
5. Export the learned structure using the `StructureExporter`

### Phase 2: Retraining
1. Rebuild the network according to the exported structure (removing unimportant channels)
2. Retrain this network from scratch without the MorphNet regularizer
3. Optionally, uniformly expand the network to adjust the accuracy vs. cost trade-off

```mermaid
sequenceDiagram
    participant Model as "Neural Network"
    participant Reg as "NetworkRegularizer"
    participant ORM as "OpRegularizerManager"
    participant SE as "StructureExporter"
    
    Model->>Reg: Create with output_boundary
    Reg->>ORM: Create with input/output boundaries
    Model->>Reg: get_regularization_term()
    Reg->>ORM: Process operations
    ORM->>ORM: Build regularization graph
    ORM->>Reg: Return regularization values
    Reg->>Model: Add to training loss
    
    Note over Model,Reg: Training iterations
    
    Model->>SE: Create with ORM
    SE->>ORM: Extract regularization values
    SE->>SE: Determine alive channels
    SE->>Model: Export learned structure
```

Sources: [README.md:120-121](), [README.md:98-111]()

## Key Parameters

Two critical hyperparameters control MorphNet's behavior:

1. **Regularization Strength**: Controls how aggressively to sparsify the network. Higher values lead to more pruning.
   - Recommended range: search on a logarithmic scale around `1/(initial cost)` 
   - For example, if the seed network has 1e9 FLOPs, try strengths around 1e-9

2. **Alive Threshold**: Determines when a channel/filter is considered "alive" or retained in the final structure.
   - Default value of 0.1 works well for most cases
   - Represents a value in range [0, 1]

```mermaid
graph TD
    A["Higher Regularization Strength"] -->|Leads to| B["More Aggressive Pruning"]
    B -->|Results in| C["Smaller Network"]
    C -->|May cause| D["Lower Accuracy"]
    
    E["Lower Regularization Strength"] -->|Leads to| F["Less Aggressive Pruning"]
    F -->|Results in| G["Larger Network"]
    G -->|May provide| H["Higher Accuracy"]
    
    I["Higher Alive Threshold"] -->|Leads to| J["Fewer Channels Retained"]
    I["Higher Alive Threshold"] -->|More conservative| K["Only Keeps Strongly Active Channels"]
    
    L["Lower Alive Threshold"] -->|Leads to| M["More Channels Retained"]
    L["Lower Alive Threshold"] -->|Less conservative| N["Keeps Marginally Active Channels"]
```

Sources: [README.md:80-84](), [README.md:123-130](), [README.md:192-193]()

## Monitoring Structure Learning

During structure learning, it's important to monitor progress through:

1. **Regularization Loss**: Indicates how well the model is adapting to the resource constraints
2. **Estimated Cost**: Shows the projected resource usage if the current structure is adopted

```python
tf.summary.scalar('RegularizationLoss', regularizer_loss)
tf.summary.scalar(network_regularizer.cost_name, network_regularizer.get_cost())
```

These metrics can be visualized in TensorBoard to determine when structure learning has converged. The regularization loss typically stabilizes when the network has learned an efficient structure.

Sources: [README.md:209-212]()

## Core Implementation Components

MorphNet is built around several key code components:

1. **NetworkRegularizer Interface**: Defines the contract for all regularizers with methods:
   - `get_regularization_term()`: Returns the regularization loss to add to training
   - `get_cost()`: Estimates the cost of the network if the current structure is adopted

2. **OpRegularizerManager**: Central component that:
   - Manages operation regularizers
   - Processes network operations to build the regularization graph
   - Tracks dependencies between operations

3. **Op Handlers**: Process specific operation types:
   - `Conv2DSourceOpHandler`: Handles convolutional layers
   - `BatchNormSourceOpHandler`: Handles batch normalization
   - `MatMulSourceOpHandler`: Handles matrix multiplication
   - And many others for different operation types

4. **Structure Exporter**: Extracts the learned structure:
   - `populate_tensor_values()`: Collects regularization values
   - `get_alive_counts()`: Determines channels to keep
   - `save_alive_counts()`: Exports structure to JSON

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
        +get_regularizer(op)
        +process_ops(ops)
        +is_source_op(op)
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
    
    NetworkRegularizer ..> OpRegularizerManager : uses
    OpRegularizerManager ..> OpHandler : uses
    StructureExporter ..> OpRegularizerManager : uses
```

Sources: [README.md:94-102]()

## Summary

MorphNet's core concepts revolve around structure learning through regularization, with:

1. **Continuous relaxation** enabling gradient-based optimization of network structure
2. **Multiple regularization methods** (Gamma, Group Lasso, Logistic Sigmoid) for different use cases
3. **Resource targeting** for specific constraints (FLOPs, latency, model size)
4. **Two-phase workflow** of structure learning followed by retraining
5. **Key parameters** (regularization strength and alive threshold) controlling the pruning process

Understanding these core concepts provides the foundation for using MorphNet effectively to optimize neural network architectures for specific resource constraints.

---

# Page: Regularization Methods

# Regularization Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [g3doc/MorphNet_GTC2019.pdf](g3doc/MorphNet_GTC2019.pdf)
- [morph_net/framework/conv_source_op_handler.py](morph_net/framework/conv_source_op_handler.py)
- [morph_net/framework/group_lasso_base_op_handler.py](morph_net/framework/group_lasso_base_op_handler.py)
- [morph_net/framework/op_handler_decorator_test.py](morph_net/framework/op_handler_decorator_test.py)
- [morph_net/network_regularizers/flop_regularizer.py](morph_net/network_regularizers/flop_regularizer.py)
- [morph_net/network_regularizers/flop_regularizer_test.py](morph_net/network_regularizers/flop_regularizer_test.py)

</details>



## Purpose and Scope
This page details the three regularization methods in MorphNet that enable neural network structure learning: Gamma Regularization, Group Lasso Regularization, and Logistic Sigmoid Regularization (FiGS). Each method has specific use cases depending on your model architecture. For information about how these methods are incorporated into the overall structure learning workflow, see [Structure Learning Workflow](#2.2).

## Overview of Regularization Methods

In MorphNet, regularization is used to induce sparsity in neural networks by penalizing certain parameters. The regularizer pushes the influence of filters down, and once they are small enough, the corresponding output channels are marked for removal.

### Diagram: Regularization Methods and Their Usage

```mermaid
flowchart TD
    subgraph "MorphNet_Regularization_Methods"
        gamma["Gamma Regularization"]
        groupLasso["Group Lasso Regularization"]
        logisticSigmoid["Logistic Sigmoid Regularization (FiGS)"]
    end
    
    subgraph "Model_Compatibility"
        withBN["Models with BatchNorm"]
        withoutBN["Models without BatchNorm"]
        anyModel["Any Model Type"]
    end
    
    subgraph "Implementation_Mechanism"
        gammaImpl["Penalizes BatchNorm gamma parameters"]
        groupLassoImpl["Applies group lasso to conv/FC weights"]
        logisticSigmoidImpl["Uses probabilistic gating layers"]
    end
    
    gamma --> withBN
    groupLasso --> withoutBN
    logisticSigmoid --> anyModel
    
    gamma --> gammaImpl
    groupLasso --> groupLassoImpl
    logisticSigmoid --> logisticSigmoidImpl
```

Sources: [README.md:10-33](), [README.md:132-140]()

## Regularization Method Details

### Gamma Regularization

Gamma Regularization targets the scale (gamma) parameters in batch normalization layers.

* **Usage**: Models with batch normalization layers
* **Requirements**: Batch norm scale must be enabled (`scale=True`)
* **How it works**: Applies regularization to the batch norm gamma parameters, driving some toward zero. Channels with gamma values below a threshold are considered removable.

The implementation is primarily in the `GammaFlopsRegularizer` class, which creates a `BatchNormSourceOpHandler` to process batch normalization operations and apply regularization to their gamma parameters.

Sources: [morph_net/network_regularizers/flop_regularizer.py:39-109](), [README.md:62-64]()

### Group Lasso Regularization

Group Lasso Regularization applies regularization directly to the weights of operations.

* **Usage**: Models without batch normalization layers
* **Requirements**: No special requirements
* **How it works**: Applies group lasso regularization to groups of weights corresponding to individual output channels or filters, encouraging entire groups to become small.

The implementation uses a combination of specialized handlers for different operation types:
- `ConvSourceOpHandler` for convolution operations
- `Conv2DTransposeSourceOpHandler` for transposed convolutions
- `MatMulSourceOpHandler` for matrix multiplication operations

Each handler applies group lasso regularization with a configurable mix of L1 and L2 norms via the `l1_fraction` parameter.

Sources: [morph_net/network_regularizers/flop_regularizer.py:112-191](), [morph_net/framework/group_lasso_base_op_handler.py:19-161](), [morph_net/framework/conv_source_op_handler.py:1-32](), [README.md:60]()

### Logistic Sigmoid Regularization (FiGS)

Logistic Sigmoid Regularization, also known as Fine-Grained Stochastic Architecture Search (FiGS), is the newest and recommended method.

* **Usage**: Any model type (recommended approach)
* **Requirements**: Requires adding probabilistic gating operations to your model
* **How it works**: Adds learnable gating operations that decide which channels are active using logistic sigmoid functions, providing a differentiable approach to structure learning.

The implementation requires adding gating layers to your model using the `gated_relu_activation()` function and then creating a `LogisticSigmoidFlopsRegularizer` to apply regularization.

Sources: [README.md:5-11](), [README.md:55-57](), [morph_net/network_regularizers/flop_regularizer.py:22-36]()

## Comparison of Regularization Methods

| Method | Target Models | Requirements | Advantages | Disadvantages |
|--------|---------------|--------------|------------|---------------|
| Gamma | With BatchNorm | BatchNorm `scale=True` | Simple to use with existing models | Only works with BatchNorm models |
| Group Lasso | Without BatchNorm | None | Works with models lacking BatchNorm | Generally less effective than other methods |
| Logistic Sigmoid (FiGS) | Any | Add gating layers | Better performance, works with any model | Requires model modification |

Sources: [README.md:132-140]()

## Integration with Cost Targets

Each regularization method can be combined with different cost targets to optimize for specific resource constraints:

### Diagram: Regularization Methods and Cost Targets in Code

```mermaid
flowchart LR
    subgraph "Regularization_Method_Classes"
        gamma["GammaRegularizer"]
        groupLasso["GroupLassoRegularizer"]
        logisticSigmoid["LogisticSigmoidRegularizer"]
    end
    
    subgraph "Cost_Target_Classes"
        flopsGamma["GammaFlopsRegularizer"]
        flopsGroupLasso["GroupLassoFlopsRegularizer"]
        flopsLogisticSigmoid["LogisticSigmoidFlopsRegularizer"]
        
        modelSizeGamma["GammaModelSizeRegularizer"]
        modelSizeGroupLasso["GroupLassoModelSizeRegularizer"]
        modelSizeLogisticSigmoid["LogisticSigmoidModelSizeRegularizer"]
        
        latencyGamma["GammaLatencyRegularizer"]
        latencyGroupLasso["GroupLassoLatencyRegularizer"]
        latencyLogisticSigmoid["LogisticSigmoidLatencyRegularizer"]
    end
    
    gamma --> flopsGamma
    gamma --> modelSizeGamma
    gamma --> latencyGamma
    
    groupLasso --> flopsGroupLasso
    groupLasso --> modelSizeGroupLasso
    groupLasso --> latencyGroupLasso
    
    logisticSigmoid --> flopsLogisticSigmoid
    logisticSigmoid --> modelSizeLogisticSigmoid
    logisticSigmoid --> latencyLogisticSigmoid
```

This diagram shows how the three regularization methods are implemented as concrete classes for different cost targets in the MorphNet codebase. Each combination of regularization method and cost target forms a specific regularizer class.

Sources: [morph_net/network_regularizers/flop_regularizer.py:22-191]()

## Regularization Strength and Threshold

Two key hyperparameters control the behavior of MorphNet regularizers:

1. **Regularization Strength**: Controls how strongly the regularization influences the model training. Recommended to search along a logarithmic scale around `1/(initial cost)`. For example, if your model starts with 1e9 FLOPs, explore regularization strength around 1e-9.

2. **Threshold** (`gamma_threshold`, `threshold`, or `alive_threshold` depending on the regularizer): Determines which output channels are considered "alive" or "dead" based on the regularized values. Channels with values below the threshold are considered removable.

Sources: [README.md:80-84](), [README.md:123-127]()

## Usage in Practice

To use a regularization method in MorphNet:

1. Choose the appropriate regularization method based on your model architecture
2. Initialize the regularizer with:
   - Output boundary operations
   - Input boundary operations (optional)
   - Appropriate threshold
3. Add the regularization term to your training loss
4. Monitor the regularization effect using TensorBoard

MorphNet provides monitoring capabilities through the `get_cost()` and `get_regularization_term()` methods of regularizers. The former estimates the resource cost of the network if the current structure were applied, while the latter provides the regularization loss to add to training.

Sources: [README.md:78-94](), [README.md:209-212]()

## Decorator Support

All regularization methods support an optional `regularizer_decorator` parameter that allows applying additional transformations to the regularization values. This can be useful for customizing the regularization behavior without modifying the core implementation.

The `OpHandlerDecorator` class provides this functionality, which can be seen in test files like `op_handler_decorator_test.py`.

Sources: [morph_net/framework/op_handler_decorator_test.py:15-39]()

---

# Page: Structure Learning Workflow

# Structure Learning Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [g3doc/MorphNet_GTC2019.pdf](g3doc/MorphNet_GTC2019.pdf)
- [morph_net/tools/structure_exporter.py](morph_net/tools/structure_exporter.py)
- [morph_net/tools/structure_exporter_test.py](morph_net/tools/structure_exporter_test.py)

</details>



## Purpose and Scope

This document explains the end-to-end workflow for learning optimal neural network structure using MorphNet. It covers the process from initial model setup through regularization, structure learning, exporting the learned structure, and retraining. For information about the specific regularization methods used in this process, see [Regularization Methods](#2.1).

## Workflow Overview

```mermaid
flowchart TD
    A["Seed Network"] --> B["Apply MorphNet Regularizer"]
    B --> C["Structure Learning Phase"]
    C --> D["Export Learned Structure"]
    D --> E["Retrain Model with New Structure"]
    E --> F["Optimized Network"]
    
    subgraph "Regularization Options"
        R1["Target Cost: FLOPs/Latency/Model Size"]
        R2["Method: Gamma/Group Lasso/LogisticSigmoid"]
        R3["Regularization Strength"]
        R4["Threshold"]
    end
    
    R1 --> B
    R2 --> B
    R3 --> B
    R4 --> B
```

MorphNet employs a two-phase approach to neural network structure optimization:

1. **Structure Learning Phase**: The model is trained with a MorphNet regularizer to learn which neurons/filters are important.
2. **Retraining Phase**: The model is retrained from scratch using the learned structure.

Sources: [README.md:119-121]()

## Setting Up for Structure Learning

### 1. Choose a Regularizer

Select a regularizer based on your resource constraints and network architecture:

| Regularizer Type | Target Resource | Network Requirements |
|------------------|-----------------|----------------------|
| LogisticSigmoid (recommended) | FLOPs, Latency, Model Size | Requires adding probabilistic gating operations |
| Gamma | FLOPs, Latency, Model Size | Requires BatchNorm with scale=True |
| GroupLasso | FLOPs, Latency, Model Size | Works with any network architecture |

Sources: [README.md:50-60](), [README.md:132-148]()

### 2. Prepare Your Model

If using the recommended LogisticSigmoid approach, you'll need to add gating operations to your model:

```mermaid
flowchart LR
    A["Conv Layer"] --> B["Gated ReLU"] --> C["Next Layer"]
    
    subgraph "Gated ReLU Implementation"
        G1["Input"] --> G2["Apply Gates"]
        G2 --> G3["ReLU Activation"]
        G3 --> G4["Output"]
    end
```

The gating operation allows MorphNet to probabilistically turn off filters during training.

Sources: [README.md:170-180]()

### 3. Initialize the Regularizer

The regularizer is initialized with:

```mermaid
classDiagram
    class NetworkRegularizer {
        +output_boundary: List[Operations]
        +input_boundary: List[Operations]
        +alive_threshold: float
        +get_regularization_term()
        +get_cost()
    }
```

Key parameters include:
- **Output boundary ops**: Typically your model's output operations
- **Input boundary ops**: Typically your model's input operations
- **Alive threshold**: Value determining which outputs are considered "alive" (default is 0.1)

Sources: [README.md:190-193]()

### 4. Add Regularization to Loss

```mermaid
flowchart LR
    ML["Model Loss"] --> TL["Total Loss"]
    RL["Regularization Loss"] --> TL
    
    subgraph "Regularization Calculation"
        RT["network_regularizer.get_regularization_term()"]
        RS["Regularization Strength"]
        RT --> |"×"| RL
        RS --> |"×"| RL
    end
```

The regularization strength is a critical hyperparameter. A good starting point is `1/(initial cost)`, where "initial cost" is the resource being targeted (e.g., FLOPs).

Sources: [README.md:195-201]()

## Structure Learning Phase

During this phase, you train your model with the added regularization term:

```mermaid
flowchart TD
    Train["Train Model"] --> RegLoss["Regularization Loss"]
    RegLoss --> PushDown["Push Down Unimportant Filters"]
    PushDown --> BelowThreshold["Filters Below Threshold"]
    BelowThreshold --> MarkedRemoval["Marked for Removal"]
```

Best practices for the structure learning phase:
1. Use a fixed learning rate (no decay) if possible
2. Monitor the regularization loss and estimated cost through TensorBoard
3. Train until the regularization loss stabilizes

Sources: [README.md:94-97](), [README.md:209-214]()

## Exporting the Learned Structure

After the structure learning phase, you export the learned structure using the `StructureExporter` class:

```mermaid
classDiagram
    class StructureExporter {
        +tensors: Dict[op_name, alive_vector_tensor]
        +populate_tensor_values(values)
        +get_alive_counts()
        +save_alive_counts(file)
        +create_file_and_save_alive_counts(base_dir, global_step)
    }
    
    class OpRegularizerManager {
        +get_regularizer(op)
        +ops
    }
    
    OpRegularizerManager --> StructureExporter: provides regularizers for
```

The exporting process follows these steps:

1. Create a `StructureExporter` with your regularizer's `OpRegularizerManager`
2. Run your model and collect the tensor values using `exporter.tensors`
3. Populate the exporter with these values using `populate_tensor_values()`
4. Save the alive counts to a file using `save_alive_counts()` or `create_file_and_save_alive_counts()`

Example code:

```python
exporter = structure_exporter.StructureExporter(
    network_regularizer.op_regularizer_manager)

with tf.Session() as sess:
  tf.global_variables_initializer().run()
  for step in range(max_steps):
    _, structure_exporter_tensors = sess.run([train_op, exporter.tensors])
    if (step % 1000 == 0):
      exporter.populate_tensor_values(structure_exporter_tensors)
      exporter.create_file_and_save_alive_counts(train_dir, step)
```

The exported file is a JSON mapping from operation names to their alive counts, representing the number of output units or filters that should be kept in each layer.

Sources: [morph_net/tools/structure_exporter.py:23-47](), [README.md:231-241]()

## Retraining with the New Structure

The final step is to retrain your model from scratch using the learned structure:

```mermaid
flowchart LR
    LoadStructure["Load Exported Structure"] --> ModifyModel["Modify Model Architecture"]
    ModifyModel --> RetrainFromScratch["Retrain from Scratch"]
    RetrainFromScratch --> EvaluateModel["Evaluate Model Performance"]
```

Key points for retraining:
1. Modify your model architecture according to the exported JSON file
2. Retrain the model from scratch without the MorphNet regularizer
3. Use standard hyperparameters for training (e.g., learning rate schedule)

Sources: [README.md:111-112]()

## Hyperparameter Considerations

The key hyperparameters for MorphNet are:

| Hyperparameter | Description | Guidance |
|----------------|-------------|----------|
| Regularization strength | Controls pruning aggressiveness | Start with 1/(initial cost) |
| Alive threshold | Determines which outputs are kept | Default of 0.1 works well in most cases |

Larger values of regularization strength will result in more aggressive pruning. You may need to experiment with different values to find the optimal trade-off between model size/speed and accuracy.

Sources: [README.md:123-130](), [README.md:216-222]()

## Advanced Workflow Patterns

### Iterative Application

```mermaid
flowchart LR
    SeedNetwork["Seed Network"] --> Shrink["Apply MorphNet to Shrink"]
    Shrink --> Retrain1["Retrain"]
    Retrain1 --> Expand["Uniformly Expand"]
    Expand --> Shrink
```

Apply MorphNet multiple times, iteratively shrinking and expanding the network to find an optimal structure.

### Targeting Multiple Resources

```mermaid
flowchart LR
    Start["Initial Network"] --> FlopReg["Apply FLOP Regularizer"]
    FlopReg --> Retrain1["Retrain"]
    Retrain1 --> SizeReg["Apply Model Size Regularizer"]
    SizeReg --> Retrain2["Retrain"] 
    Retrain2 --> Final["Final Optimized Network"]
```

Apply different regularizers in sequence to optimize for multiple resources.

Sources: [README.md:116-118]()

## Implementation Details

The structure exporter works by:
1. Collecting alive vectors for supported ops (Conv2D, Conv2DBackpropInput, Conv3D)
2. Computing how many outputs/filters are "alive" for each operation
3. Saving this information to a JSON file

The file is saved in the format:
```json
{
  "conv1/Conv2D": 32,
  "conv2/Conv2D": 64,
  ...
}
```

Where each key is an operation name and each value is the count of alive filters.

Sources: [morph_net/tools/structure_exporter.py:103-125]()

The exporter can be configured to save files at regular intervals during training, allowing you to track how the structure evolves over time:

```mermaid
flowchart TD
    Train["Training Steps"] --> Save1["Save at Step 1000"]
    Save1 --> Save2["Save at Step 2000"]
    Save2 --> Save3["Save at Step 3000"]
    Save3 --> Final["Final Structure"]
    
    subgraph "File Structure"
        Dir["learned_structure/"]
        File1["alive_1000"]
        File2["alive_2000"]
        File3["alive_3000"]
        Dir --> File1
        Dir --> File2
        Dir --> File3
    end
```

Sources: [morph_net/tools/structure_exporter.py:127-147]()

---

# Page: System Architecture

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

# Page: Network Regularizers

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

# Page: FLOP Regularizer

# FLOP Regularizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [morph_net/framework/conv_source_op_handler.py](morph_net/framework/conv_source_op_handler.py)
- [morph_net/framework/group_lasso_base_op_handler.py](morph_net/framework/group_lasso_base_op_handler.py)
- [morph_net/framework/op_handler_decorator_test.py](morph_net/framework/op_handler_decorator_test.py)
- [morph_net/network_regularizers/flop_regularizer.py](morph_net/network_regularizers/flop_regularizer.py)
- [morph_net/network_regularizers/flop_regularizer_test.py](morph_net/network_regularizers/flop_regularizer_test.py)

</details>



The FLOP (Floating Point Operations) Regularizer is a specialized component in MorphNet that targets computational cost by regularizing the number of floating point operations a neural network performs during inference. This regularizer helps produce more efficient models by penalizing computationally expensive operations while preserving model accuracy.

## Overview

FLOP Regularizer is one of several network regularizers in MorphNet (others include the [Model Size Regularizer](#4.2), [Latency Regularizer](#4.3), and [Activation Regularizer](#4.4)). While those focus on different resource constraints, the FLOP Regularizer specifically optimizes for computational efficiency measured in terms of floating-point operations.

```mermaid
graph TD
    subgraph "NetworkRegularizer Interface"
        netReg["generic_regularizers.NetworkRegularizer"]
    end
    
    subgraph "FLOP Regularizer Implementations"
        gamma["GammaFlopsRegularizer"]
        groupLasso["GroupLassoFlopsRegularizer"]
        logSig["LogisticSigmoidFlopsRegularizer"]
    end
    
    subgraph "Core Components"
        opRegManager["orm.OpRegularizerManager"]
        costCalc["cost_calculator.CostCalculator"]
        resourceFunc["resource_function.flop_function"]
    end
    
    netReg --> gamma
    netReg --> groupLasso
    netReg --> logSig
    
    gamma --> opRegManager
    groupLasso --> opRegManager
    logSig --> costCalc
    
    gamma --> costCalc
    groupLasso --> costCalc
    
    costCalc --> resourceFunc
```

Sources: [morph_net/network_regularizers/flop_regularizer.py:1-2](), [morph_net/network_regularizers/flop_regularizer.py:39-41](), [morph_net/network_regularizers/flop_regularizer.py:112-114](), [morph_net/network_regularizers/flop_regularizer.py:22-24]()

## Regularization Variants

MorphNet provides three implementations of FLOP regularizers, each using a different regularization approach:

### GammaFlopsRegularizer

This regularizer targets FLOPs using batch normalization gamma parameters. It identifies and regularizes channels by looking at their gamma values, which, when below a threshold, can be considered candidates for removal.

### GroupLassoFlopsRegularizer

This regularizer directly targets the weights of convolutional and matrix multiplication operations using group lasso regularization. It's more general and can be applied to networks without batch normalization.

### LogisticSigmoidFlopsRegularizer

This regularizer employs probabilistic pruning with sigmoid functions, offering a smoother way to determine which channels to keep or prune.

```mermaid
flowchart TD
    A["Model Output Operations"] --> B["Create FLOP Regularizer"]
    B --> C["OpRegularizerManager Creation"]
    C --> D["Op Handler Assignment"]
    D --> E["Regularizer Creation for Op Slices"]
    E --> F["Cost Calculation with FLOP Function"]
    F --> G["Regularization Term Calculation"]
    G --> H["Add to Model Loss Function"]
    H --> I["Training with Regularization"]
    I --> J["Structure Extraction"]
    J --> K["Model Retraining with New Structure"]
```

Sources: [morph_net/network_regularizers/flop_regularizer.py:39-109](), [morph_net/network_regularizers/flop_regularizer.py:112-191](), [morph_net/network_regularizers/flop_regularizer.py:22-36]()

## Comparison of FLOP Regularizers

| Regularizer Type | Regularization Method | Primary Target | Source Op Types |
|------------------|----------------------|----------------|----------------|
| GammaFlopsRegularizer | Gamma L1 | Batch normalization gamma parameters | BatchNorm ops |
| GroupLassoFlopsRegularizer | Group Lasso | Operation weights | Conv2D, Conv3D, MatMul, Conv2DBackpropInput |
| LogisticSigmoidFlopsRegularizer | Logistic Sigmoid | Probabilistic channel gating | All ops supported by LogisticSigmoidRegularizer |

Sources: [morph_net/network_regularizers/flop_regularizer.py:39-40](), [morph_net/network_regularizers/flop_regularizer.py:112-113](), [morph_net/network_regularizers/flop_regularizer.py:22-23]()

## GammaFlopsRegularizer

### Implementation

The `GammaFlopsRegularizer` uses batch normalization gamma parameters to identify and regulate channels:

1. It creates a `BatchNormSourceOpHandler` which processes batch normalization operations
2. It registers this handler along with other operation handlers in an `OpRegularizerManager`
3. It uses a `CostCalculator` with the FLOP resource function to calculate costs

```python
GammaFlopsRegularizer(
    output_boundary,
    gamma_threshold,
    regularizer_decorator=None,
    decorator_parameters=None,
    input_boundary=None,
    force_group=None,
    regularizer_blacklist=None
)
```

Key parameters:
- `output_boundary`: List of TensorFlow operations marking the output boundary
- `gamma_threshold`: Threshold value for determining if a channel is "alive"
- `input_boundary`: Optional list of operations marking the input boundary

Sources: [morph_net/network_regularizers/flop_regularizer.py:42-71](), [morph_net/network_regularizers/flop_regularizer.py:72-91]()

## GroupLassoFlopsRegularizer

### Implementation

The `GroupLassoFlopsRegularizer` directly targets operation weights:

1. It creates custom handlers for Conv2D, Conv3D, Conv2DBackpropInput, and MatMul operations
2. It registers these handlers in an `OpRegularizerManager`
3. It uses a `CostCalculator` with the FLOP resource function

```python
GroupLassoFlopsRegularizer(
    output_boundary,
    threshold,
    l1_fraction=0,
    regularizer_decorator=None,
    decorator_parameters=None,
    input_boundary=None,
    force_group=None,
    regularizer_blacklist=None
)
```

Key parameters:
- `output_boundary`: List of TensorFlow operations marking the output boundary
- `threshold`: Threshold for group norms to determine "alive" channels
- `l1_fraction`: Relative weight of L1 in L1 + L2 regularization

Sources: [morph_net/network_regularizers/flop_regularizer.py:115-146](), [morph_net/network_regularizers/flop_regularizer.py:147-173]()

## LogisticSigmoidFlopsRegularizer

### Implementation

The `LogisticSigmoidFlopsRegularizer` inherits from `LogisticSigmoidRegularizer` and adds FLOP-specific functionality:

```python
class LogisticSigmoidFlopsRegularizer(
    logistic_sigmoid_regularizer.LogisticSigmoidRegularizer):
  """A LogisticSigmoidRegularizer that targets FLOPs."""

  def get_calculator(self):
    return cost_calculator.CostCalculator(
        self._manager, resource_function.flop_function)

  @property
  def name(self):
    return 'LogisticSigmoidFlops'

  @property
  def cost_name(self):
    return 'FLOPs'
```

It overrides the `get_calculator` method to use the FLOP resource function and provides FLOP-specific names.

Sources: [morph_net/network_regularizers/flop_regularizer.py:22-36]()

## Operation Handler Integration

FLOP regularizers use specialized operation handlers to process different types of operations:

```mermaid
graph TD
    subgraph "FLOP Regularizers"
        gamma["GammaFlopsRegularizer"]
        groupLasso["GroupLassoFlopsRegularizer"]
    end
    
    subgraph "Operation Handlers"
        bnHandler["BatchNormSourceOpHandler"]
        convHandler["ConvSourceOpHandler"]
        matmulHandler["MatMulSourceOpHandler"]
        convTHandler["Conv2DTransposeSourceOpHandler"]
    end
    
    gamma --> bnHandler
    groupLasso --> convHandler
    groupLasso --> matmulHandler
    groupLasso --> convTHandler
    
    bnHandler --> |"Processes"|bn["BatchNorm Ops"]
    convHandler --> |"Processes"|conv["Conv2D/Conv3D Ops"]
    matmulHandler --> |"Processes"|matmul["MatMul Ops"]
    convTHandler --> |"Processes"|convT["Conv2DBackpropInput Ops"]
```

- `GammaFlopsRegularizer` primarily uses `BatchNormSourceOpHandler`
- `GroupLassoFlopsRegularizer` uses specialized handlers for different operation types
- Operation handlers determine how regularization is applied to different operations

Sources: [morph_net/network_regularizers/flop_regularizer.py:72-82](), [morph_net/network_regularizers/flop_regularizer.py:147-164](), [morph_net/framework/group_lasso_base_op_handler.py:19-26]()

## FLOP Calculation

The FLOP resource function calculates computational cost for different operations:

- For Conv2D: 2 × H × W × Cin × Cout × Kh × Kw
- For MatMul: 2 × M × N × K 
- For other operations: Custom calculations based on operation type

Where:
- H, W: Feature map height and width
- Cin, Cout: Input and output channels
- Kh, Kw: Kernel height and width
- M, N, K: Matrix dimensions

These calculations determine the computational cost of operations and guide the regularization process.

Sources: [morph_net/network_regularizers/flop_regularizer.py:90-91](), [morph_net/network_regularizers/flop_regularizer.py:172-173]()

## Core Methods

All FLOP regularizers provide two essential methods:

1. `get_regularization_term(ops=None)`: Calculates the regularization term to add to the loss function
   ```python
   def get_regularization_term(self, ops=None):
     return self._calculator.get_regularization_term(ops)
   ```

2. `get_cost(ops=None)`: Calculates the computational cost in FLOPs
   ```python
   def get_cost(self, ops=None):
     return self._calculator.get_cost(ops)
   ```

These methods can be applied to specific operations or to the entire network.

Sources: [morph_net/network_regularizers/flop_regularizer.py:93-97](), [morph_net/network_regularizers/flop_regularizer.py:175-179]()

## Usage Example

Here's how to use the `GroupLassoFlopsRegularizer` in practice:

```python
import tensorflow as tf
from morph_net.network_regularizers import flop_regularizer
from morph_net.tools import structure_exporter

# Create your model
model = create_model()

# Define output boundary
output_ops = [model.output.op]

# Create FLOP regularizer
flop_reg = flop_regularizer.GroupLassoFlopsRegularizer(
    output_ops,
    threshold=0.01,
    l1_fraction=0.2
)

# Get regularization term
regularization_term = flop_reg.get_regularization_term()

# Add to model loss
loss = original_loss + regularization_strength * regularization_term

# Train model with regularization
# ...

# After training, export learned structure
exporter = structure_exporter.StructureExporter(
    flop_reg.op_regularizer_manager)
alive_counts = exporter.get_alive_counts()
```

This example shows how to integrate FLOP regularization into model training and extract the learned structure afterward.

Sources: [morph_net/network_regularizers/flop_regularizer.py:112-173](), [morph_net/network_regularizers/flop_regularizer.py:175-179]()

## Decorator Support

All FLOP regularizers support decorator patterns through the `regularizer_decorator` and `decorator_parameters` arguments. Decorators can modify regularizer behavior without changing the core implementation.

```python
# Example with decorator
flop_reg = flop_regularizer.GammaFlopsRegularizer(
    output_ops,
    gamma_threshold=0.45,
    regularizer_decorator=custom_decorator.CustomDecorator,
    decorator_parameters={'param1': value1, 'param2': value2}
)
```

This allows for flexible customization of regularization behavior.

Sources: [morph_net/network_regularizers/flop_regularizer.py:45-47](), [morph_net/network_regularizers/flop_regularizer.py:74-76](), [morph_net/network_regularizers/flop_regularizer_test.py:165-169]()

## Special Network Architecture Support

The FLOP regularizers support various network architectures, including:

1. **Residual connections**: Handles connections that bypass operations
2. **Depthwise convolutions**: Supports specialized convolution operations
3. **3D convolutions**: Supports volumetric data processing

This allows regularization to be applied to modern architectures like ResNet, MobileNet, and 3D-CNNs.

Sources: [morph_net/network_regularizers/flop_regularizer_test.py:459-581](), [morph_net/network_regularizers/flop_regularizer_test.py:243-457](), [morph_net/network_regularizers/flop_regularizer_test.py:584-656]()

## Summary

The FLOP Regularizer provides a flexible mechanism for reducing the computational complexity of neural networks while preserving performance. By choosing the appropriate variant and configuring its parameters, you can achieve an optimal balance between model accuracy and efficiency.

This regularizer is particularly valuable for:
- Mobile and edge device deployment
- Real-time applications
- Battery-constrained environments
- Cloud deployments where computational resources are costly

When combined with MorphNet's structure learning workflow, the FLOP Regularizer enables efficient model optimization through the "train-prune-retrain" cycle described in the [Structure Learning Workflow](#2.2).

---

# Page: Model Size Regularizer

# Model Size Regularizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [morph_net/network_regularizers/model_size_regularizer.py](morph_net/network_regularizers/model_size_regularizer.py)
- [morph_net/op_regularizers/BUILD](morph_net/op_regularizers/BUILD)

</details>



## Purpose and Scope

The Model Size Regularizer is a component within the MorphNet framework that specifically targets the reduction of model size, measured by the number of parameters (weights) in the neural network. While the [FLOP Regularizer](#4.1) targets computational complexity and the [Latency Regularizer](#4.3) focuses on inference time, the Model Size Regularizer helps optimize models for memory footprint - a critical consideration for deployment on memory-constrained devices.

This regularizer encourages neural networks to learn more efficient representations by removing unnecessary parameters during training, leading to more compact models without significant performance degradation.

Sources: [morph_net/network_regularizers/model_size_regularizer.py:1-2]()

## Overview and Architecture

The Model Size Regularizer is integrated into the MorphNet framework as one of the core network regularizers. It identifies and targets parameters across various layer types, calculating a regularization term that penalizes the model based on its size.

```mermaid
flowchart TD
    subgraph "Model Size Regularizer"
        MSR["ModelSizeRegularizer"]
        LSMSR["LogisticSigmoidModelSizeRegularizer"]
        GMSR["GammaModelSizeRegularizer"]
        GLMSR["GroupLassoModelSizeRegularizer"]
        CC["CostCalculator"]
        MSF["model_size_function"]
        ORM["OpRegularizerManager"]
    end

    subgraph "Source Op Handlers"
        BNOH["BatchNormSourceOpHandler"]
        COH["ConvSourceOpHandler"]
        CTOH["Conv2DTransposeSourceOpHandler"]
        MOH["MatMulSourceOpHandler"]
    end

    MSR --> LSMSR
    MSR --> GMSR
    MSR --> GLMSR
    
    LSMSR --> CC
    GMSR --> CC
    GLMSR --> CC
    
    CC --> MSF
    CC --> ORM
    
    ORM --> BNOH
    ORM --> COH
    ORM --> CTOH
    ORM --> MOH
```

Sources: [morph_net/network_regularizers/model_size_regularizer.py:22-191]()

## Implementations

The Model Size Regularizer comes in three variants, each implementing a different regularization approach:

### 1. LogisticSigmoidModelSizeRegularizer

This regularizer uses logistic sigmoid functions for probabilistic gating of weights. It smoothly transitions parameters between active and inactive states during training.

```python
# Create a logistic sigmoid model size regularizer
regularizer = LogisticSigmoidModelSizeRegularizer(
    output_boundary=output_ops,
    threshold=0.01,
    regularization_factor=1e-2)
```

Sources: [morph_net/network_regularizers/model_size_regularizer.py:22-36]()

### 2. GammaModelSizeRegularizer

This regularizer targets batch normalization gamma parameters to identify and regularize the size of the network. It's particularly effective for networks with batch normalization layers.

```python
# Create a gamma model size regularizer
regularizer = GammaModelSizeRegularizer(
    output_boundary=output_ops,
    gamma_threshold=0.01)
```

Sources: [morph_net/network_regularizers/model_size_regularizer.py:39-108]()

### 3. GroupLassoModelSizeRegularizer

This regularizer uses group lasso regularization to promote group sparsity, targeting groups of weights that contribute to the same output channel or feature.

```python
# Create a group lasso model size regularizer
regularizer = GroupLassoModelSizeRegularizer(
    output_boundary=output_ops,
    threshold=0.01,
    l1_fraction=0.05)
```

Sources: [morph_net/network_regularizers/model_size_regularizer.py:111-191]()

## Internal Components

The Model Size Regularizer consists of several key components:

```mermaid
classDiagram
    class NetworkRegularizer {
        <<interface>>
        +get_regularization_term()
        +get_cost()
    }
    
    class LogisticSigmoidModelSizeRegularizer {
        -manager: OpRegularizerManager
        -calculator: CostCalculator
        +get_calculator()
        +name: string
        +cost_name: string
    }
    
    class GammaModelSizeRegularizer {
        -manager: OpRegularizerManager
        -calculator: CostCalculator
        +get_regularization_term()
        +get_cost()
        +name: string
        +cost_name: string
    }
    
    class GroupLassoModelSizeRegularizer {
        -manager: OpRegularizerManager
        -calculator: CostCalculator
        +get_regularization_term()
        +get_cost()
        +name: string
        +cost_name: string
    }
    
    class CostCalculator {
        -manager: OpRegularizerManager
        -resource_function: Function
        +get_regularization_term()
        +get_cost()
    }
    
    class OpRegularizerManager {
        -op_handlers: dict
        +process_ops()
        +get_regularizer()
    }
    
    NetworkRegularizer <|-- LogisticSigmoidModelSizeRegularizer
    NetworkRegularizer <|-- GammaModelSizeRegularizer
    NetworkRegularizer <|-- GroupLassoModelSizeRegularizer
    
    LogisticSigmoidModelSizeRegularizer --> CostCalculator
    GammaModelSizeRegularizer --> CostCalculator
    GroupLassoModelSizeRegularizer --> CostCalculator
    
    CostCalculator --> OpRegularizerManager
```

Sources: [morph_net/network_regularizers/model_size_regularizer.py:22-191]()

### 1. Cost Calculator

The `CostCalculator` calculates the cost and regularization term using the `model_size_function`. This function estimates the number of parameters associated with each operation.

Sources: [morph_net/network_regularizers/model_size_regularizer.py:26-28](), [morph_net/network_regularizers/model_size_regularizer.py:89-90](), [morph_net/network_regularizers/model_size_regularizer.py:172-173]()

### 2. Operation Handlers

Each regularizer implementation uses specific operation handlers for different types of operations:

| Regularizer Type | Primary Handlers |
|------------------|-----------------|
| LogisticSigmoid  | Various op handlers that support logistic sigmoid regularization |
| Gamma            | BatchNormSourceOpHandler targeting gamma parameters |
| GroupLasso       | ConvSourceOpHandler, Conv2DTransposeSourceOpHandler, MatMulSourceOpHandler |

Sources: [morph_net/network_regularizers/model_size_regularizer.py:74-84](), [morph_net/network_regularizers/model_size_regularizer.py:147-164]()

## Usage in MorphNet Workflow

Here's how the Model Size Regularizer fits into the typical MorphNet workflow:

```mermaid
flowchart LR
    subgraph "1. Define Network"
        A[Original Network Model]
    end
    
    subgraph "2. Apply Regularization"
        B1[Create Model Size Regularizer]
        B2[Add Regularization Term to Loss]
        B3[Train with Regularization]
    end
    
    subgraph "3. Extract Structure"
        C1[Export Network Structure]
        C2[Get Alive Counts]
    end
    
    subgraph "4. Retrain"
        D[Retrain with New Structure]
    end
    
    A --> B1
    B1 --> B2
    B2 --> B3
    B3 --> C1
    C1 --> C2
    C2 --> D
```

Sources: [morph_net/network_regularizers/model_size_regularizer.py:22-191]()

## Implementation Details

### Initialization and Configuration

All three regularizer variants take similar parameters:

- `output_boundary`: The operations to regularize and all ops they depend on
- `threshold` (or `gamma_threshold`): Threshold for considering a parameter as alive
- `input_boundary` (optional): Operations marking the input boundary of the subgraph
- `regularizer_blacklist` (optional): Operations to exclude from regularization
- `force_group` (optional): Patterns for operations that should be force-grouped

For the Group Lasso variant, there's an additional `l1_fraction` parameter to control the balance between L1 and L2 regularization.

Sources: [morph_net/network_regularizers/model_size_regularizer.py:42-72](), [morph_net/network_regularizers/model_size_regularizer.py:114-146]()

### Resource Function

The Model Size Regularizer uses the `model_size_function` from the resource_function module to calculate the cost of a model in terms of the number of parameters. This function estimates the parameter count for each operation and aggregates it.

Sources: [morph_net/network_regularizers/model_size_regularizer.py:28](), [morph_net/network_regularizers/model_size_regularizer.py:90](), [morph_net/network_regularizers/model_size_regularizer.py:173]()

## Example Usage

Here's an example of how to use the Model Size Regularizer in a training setup:

```python
# Define network output operations
output_ops = [network.output_op]

# Create a model size regularizer (using Group Lasso as an example)
regularizer = GroupLassoModelSizeRegularizer(
    output_boundary=output_ops,
    threshold=0.01,
    l1_fraction=0.05)

# Get the regularization term
regularization_term = regularizer.get_regularization_term()

# Add regularization term to the network loss
regularized_loss = original_loss + regularization_strength * regularization_term

# Train with the regularized loss
train_op = optimizer.minimize(regularized_loss)

# After training, get the model size cost
model_size = regularizer.get_cost()
```

Sources: [morph_net/network_regularizers/model_size_regularizer.py:175-179]()

## Comparison with Other Regularizers

| Regularizer | Target | Use Case |
|-------------|--------|----------|
| Model Size | Number of parameters | Memory-constrained devices |
| [FLOP](#4.1) | Computational complexity | Computation-constrained environments |
| [Latency](#4.3) | Inference time | Real-time applications |
| [Activation](#4.4) | Activation counts | Intermediate memory usage |

Sources: [morph_net/network_regularizers/model_size_regularizer.py:1-2]()

---

# Page: Latency Regularizer

# Latency Regularizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [morph_net/network_regularizers/cost_calculator.py](morph_net/network_regularizers/cost_calculator.py)
- [morph_net/network_regularizers/cost_calculator_test.py](morph_net/network_regularizers/cost_calculator_test.py)
- [morph_net/network_regularizers/latency_regularizer.py](morph_net/network_regularizers/latency_regularizer.py)
- [morph_net/network_regularizers/resource_function.py](morph_net/network_regularizers/resource_function.py)

</details>



The Latency Regularizer is a specialized component in MorphNet that optimizes neural networks specifically for inference latency on target hardware platforms. Unlike other regularizers that focus on FLOPs, model size, or activation counts, the Latency Regularizer considers both computational complexity and memory access patterns to model realistic inference time.

For other network regularizers, see [Network Regularizers](#4), [FLOP Regularizer](#4.1), [Model Size Regularizer](#4.2), or [Activation Regularizer](#4.4).

## Overview

The Latency Regularizer models hardware-specific characteristics by considering two primary bottlenecks in neural network inference:

1. **Compute time**: Time required for mathematical operations (primarily determined by FLOPs)
2. **Memory access time**: Time required to move data between memory and compute units

It uses the maximum of these two costs to determine the overall latency, simulating how real hardware typically has overlapping compute and memory operations where the slower of the two becomes the bottleneck.

```mermaid
flowchart TD
    subgraph "Latency Regularization"
        A["Neural Network Operations"] --> B["Compute Cost Estimation"]
        A --> C["Memory Cost Estimation"]
        B --> D["Max(Compute, Memory)"]
        C --> D
        D --> E["Latency Estimate"]
        E --> F["Regularization Term"]
    end
```

Sources: [morph_net/network_regularizers/latency_regularizer.py](), [morph_net/network_regularizers/resource_function.py:265-321]()

## Implementations

The Latency Regularizer is available in three different regularization methods, each targeting latency but using different approaches to regularize the network structure:

```mermaid
classDiagram
    class NetworkRegularizer {
        <<interface>>
        +get_regularization_term()
        +get_cost()
    }
    
    class LogisticSigmoidLatencyRegularizer {
        -_hardware
        -_batch_size
        +get_calculator()
        +name
        +cost_name
    }
    
    class GammaLatencyRegularizer {
        -_manager
        -_calculator
        -_hardware
        +get_regularization_term()
        +get_cost()
        +op_regularizer_manager
        +name
        +cost_name
    }
    
    class GroupLassoLatencyRegularizer {
        -_manager
        -_calculator
        -_hardware
        +get_regularization_term()
        +get_cost()
        +op_regularizer_manager
        +name
        +cost_name
    }
    
    NetworkRegularizer <|-- LogisticSigmoidLatencyRegularizer
    NetworkRegularizer <|-- GammaLatencyRegularizer
    NetworkRegularizer <|-- GroupLassoLatencyRegularizer
```

Sources: [morph_net/network_regularizers/latency_regularizer.py:20-265]()

### Gamma Latency Regularizer

This regularizer uses the BatchNorm gamma parameters to determine which output channels to keep or prune. It's based on the observation that when a gamma value is close to zero, the corresponding output channel has little impact on the network.

Key characteristics:
- Works with BatchNorm layers in the network
- Requires a gamma threshold to determine when a channel is considered "dead"
- Generates a regularization term that encourages gamma values to go to zero

```python
# Example initialization
latency_reg = GammaLatencyRegularizer(
    output_boundary=output_ops,
    gamma_threshold=0.1,
    hardware='V100',
    batch_size=32
)
```

Sources: [morph_net/network_regularizers/latency_regularizer.py:97-177]()

### Group Lasso Latency Regularizer

This regularizer applies group Lasso regularization to encourage entire groups of weights (corresponding to input or output channels) to become zero.

Key characteristics:
- Works directly with convolution and matmul operations
- Can blend L1 and L2 regularization through the `l1_fraction` parameter
- More flexible than gamma regularization since it doesn't require BatchNorm

```python
# Example initialization
latency_reg = GroupLassoLatencyRegularizer(
    output_boundary=output_ops,
    threshold=0.01,
    hardware='TPUv2',
    batch_size=32,
    l1_fraction=0.5
)
```

Sources: [morph_net/network_regularizers/latency_regularizer.py:180-265]()

### Logistic Sigmoid Latency Regularizer

This regularizer uses stochastic gating with a logistic sigmoid to determine which channels to keep. It's more compatible with differentiable approaches.

Key characteristics:
- Provides a probabilistic framework for structure learning
- Can regularize based on binary mask or probabilities
- Offers greater flexibility in how channels are considered "alive"

```python
# Example initialization
latency_reg = LogisticSigmoidLatencyRegularizer(
    output_boundary=output_ops,
    hardware='P100',
    batch_size=16,
    regularize_on_mask=True,
    alive_threshold=0.1
)
```

Sources: [morph_net/network_regularizers/latency_regularizer.py:20-94]()

## Latency Calculation

The latency regularizer estimates the inference time by combining compute and memory costs:

```mermaid
flowchart TD
    subgraph "Latency Function"
        A["Operation"] --> B["Calculate FLOPs"]
        A --> C["Calculate Memory Transfer"]
        B --> D["Compute Time = FLOPs / Peak Compute"]
        C --> E["Memory Time = Bytes / Memory Bandwidth"]
        D --> F["Latency = max(Compute Time, Memory Time)"]
        E --> F
    end
```

Sources: [morph_net/network_regularizers/resource_function.py:265-321]()

The calculation varies based on whether regularization is enabled:
- For cost calculation (evaluation): Simple maximum of compute and memory costs
- For regularization (training): Uses a differentiable conditional to decide whether to regularize compute or memory

The latency function uses:
1. The number of alive input and output channels
2. Hardware-specific characteristics (peak compute and memory bandwidth)
3. Batch size
4. Regularization vectors to guide the learning process

Sources: [morph_net/network_regularizers/resource_function.py:323-351]()

## Supported Hardware Platforms

The Latency Regularizer comes with pre-configured parameters for various hardware platforms, making it easy to target specific deployment environments:

| Hardware | Peak Compute (GFLOP/s) | Memory Bandwidth (GB/s) | Description |
|----------|------------------------|-------------------------|-------------|
| K80      | 8,740                  | 480                     | NVIDIA Tesla K80 GPU |
| P4       | 5,500                  | 192                     | NVIDIA Tesla P4 GPU |
| T4       | 8,100                  | 300                     | NVIDIA Tesla T4 GPU |
| P100     | 9,300                  | 732                     | NVIDIA Tesla P100 GPU |
| V100     | 125,000                | 900                     | NVIDIA Tesla V100 GPU |
| TPUv2    | 22,500                 | 300                     | Google TPU v2 |
| FLOP_LATENCY | 1                  | 1e20                    | Simulates infinite memory bandwidth (compute-bound) |
| MEMORY_LATENCY | 1e20             | 1                       | Simulates infinite compute (memory-bound) |

Sources: [morph_net/network_regularizers/resource_function.py:12-48]()

The `FLOP_LATENCY` and `MEMORY_LATENCY` options provide special scenarios for analyzing networks under extreme conditions.

## Integration with Cost Calculator

The Latency Regularizer relies on the `CostCalculator` to compute both the cost and the regularization term. The `CostCalculator` iterates through operations in the network and applies the appropriate resource function (in this case, the latency function).

```mermaid
sequenceDiagram
    participant LR as "LatencyRegularizer"
    participant CC as "CostCalculator"
    participant RF as "LatencyFunction"
    participant ORM as "OpRegularizerManager"
    
    LR->>CC: get_regularization_term() / get_cost()
    CC->>ORM: Access operations and their regularizers
    loop For each operation
        CC->>ORM: get_regularizer(op)
        ORM-->>CC: Return OpRegularizer
        CC->>CC: Count alive inputs/outputs
        CC->>RF: Calculate latency
        RF-->>CC: Return latency cost/regularization
    end
    CC-->>LR: Return total cost/regularization
```

Sources: [morph_net/network_regularizers/cost_calculator.py:19-113]()

## Usage Example

Here's how to apply a Latency Regularizer to a TensorFlow model:

```python
# Define the output boundary operations of your model
output_ops = [tf.get_default_graph().get_operation_by_name('output')]

# Create a regularizer targeting V100 GPU latency
latency_regularizer = GammaLatencyRegularizer(
    output_boundary=output_ops,
    gamma_threshold=0.01,
    hardware='V100',
    batch_size=32
)

# Get the regularization term
regularization_term = latency_regularizer.get_regularization_term()

# Add it to your training loss with a coefficient to control strength
model_loss = original_loss + 0.01 * regularization_term

# Train as usual
train_op = optimizer.minimize(model_loss)
```

After training, you can use the regularizer to get the estimated latency of your model:

```python
# Estimate latency (in arbitrary units)
estimated_latency = latency_regularizer.get_cost()
```

## Hardware-Specific Considerations

When using the Latency Regularizer, consider these hardware-specific factors:

1. **Compute-bound vs Memory-bound operations**: Different operations may be bottlenecked by either compute or memory depending on the hardware.

2. **Batch size impact**: Larger batch sizes tend to amortize overhead costs but increase memory requirements.

3. **Hardware selection**: Choose the hardware platform that most closely matches your deployment target.

4. **Regularization strength**: May need to be adjusted based on the hardware platform - GPUs with different compute/memory ratios might require different regularization strengths.

Sources: [morph_net/network_regularizers/resource_function.py:265-321]()

## Internal Implementation

The Latency Regularizer creates and configures its internal components:

1. **OpRegularizerManager**: Manages the regularizers for each operation in the network.
2. **CostCalculator**: Uses a latency function to calculate the cost and regularization term.
3. **Latency Function**: Considers both compute and memory costs based on hardware specifications.

The hardware-specific latency function is created using the `latency_function_factory`, which configures the function with the appropriate peak compute and memory bandwidth values.

Sources: [morph_net/network_regularizers/latency_regularizer.py:83-86](), [morph_net/network_regularizers/latency_regularizer.py:156-158](), [morph_net/network_regularizers/latency_regularizer.py:244-247]()

---

# Page: Activation Regularizer

# Activation Regularizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [morph_net/network_regularizers/activation_regularizer.py](morph_net/network_regularizers/activation_regularizer.py)
- [morph_net/network_regularizers/cost_calculator.py](morph_net/network_regularizers/cost_calculator.py)
- [morph_net/network_regularizers/cost_calculator_test.py](morph_net/network_regularizers/cost_calculator_test.py)
- [morph_net/network_regularizers/resource_function.py](morph_net/network_regularizers/resource_function.py)

</details>



## Purpose and Overview

The Activation Regularizer is a specialized network regularizer in MorphNet that targets the number of activations in a neural network. Unlike other regularizers that focus on FLOPs ([FLOP Regularizer](#4.1)), model parameters ([Model Size Regularizer](#4.2)), or inference time ([Latency Regularizer](#4.3)), the Activation Regularizer specifically optimizes for the total number of activations (feature maps) in the network. This is useful when you want to reduce memory usage during inference or limit the total activation count for hardware with constrained memory bandwidth.

Sources: [morph_net/network_regularizers/activation_regularizer.py:1-5]()

## Architecture and Components

The Activation Regularizer integrates into the MorphNet framework like other network regularizers, using the same underlying mechanisms but with a focus on activation count as the cost function.

```mermaid
flowchart TD
    subgraph "Activation Regularizer Components"
        AR["NetworkRegularizer Interface"] --> GammaAR["GammaActivationRegularizer"]
        AR --> GroupLassoAR["GroupLassoActivationRegularizer"]
        
        GammaAR --> ORM["OpRegularizerManager"]
        GroupLassoAR --> ORM
        
        ORM --> OpHandlers["Op Handlers"]
        ORM --> RegBlacklist["Regularizer Blacklist"]
        
        GammaAR --> CC["CostCalculator"]
        GroupLassoAR --> CC
        
        CC --> RF["activation_count_function"]
    end
    
    subgraph "External Interactions"
        TFModel["TensorFlow Model"] --> AR
        AR --> RegTerm["Regularization Term"]
        AR --> Cost["Activation Count Cost"]
    end
```

Sources: [morph_net/network_regularizers/activation_regularizer.py:23-93](), [morph_net/network_regularizers/activation_regularizer.py:96-178]()

## How Activation Regularization Works

The Activation Regularizer works by:

1. Identifying operations in the network that produce activations
2. Adding regularization to encourage sparsity in these activations
3. Computing the total number of activations as a cost
4. Providing a regularization term to be added to the model's loss function

The core difference between the Activation Regularizer and other regularizers lies in the resource function used - specifically `activation_count_function` which measures the number of activations rather than FLOPs, model size, or latency.

```mermaid
sequenceDiagram
    participant User
    participant ActivationReg as "Activation Regularizer"
    participant OpRegManager as "OpRegularizerManager"
    participant CostCalc as "CostCalculator"
    participant ResourceFunc as "activation_count_function"
    
    User->>ActivationReg: Create(output_boundary, threshold)
    ActivationReg->>OpRegManager: Initialize(output_boundary, op_handler_dict)
    ActivationReg->>CostCalc: Initialize(manager, activation_count_function)
    
    User->>ActivationReg: get_regularization_term()
    ActivationReg->>CostCalc: get_regularization_term()
    CostCalc->>OpRegManager: Get regularizers for ops
    CostCalc->>ResourceFunc: Calculate regularization for each op
    ResourceFunc-->>CostCalc: Return regularization values
    CostCalc-->>ActivationReg: Sum of regularization values
    ActivationReg-->>User: Regularization term to add to loss
    
    User->>ActivationReg: get_cost()
    ActivationReg->>CostCalc: get_cost()
    CostCalc->>OpRegManager: Get regularizers for ops  
    CostCalc->>ResourceFunc: Calculate cost for each op
    ResourceFunc-->>CostCalc: Return cost values
    CostCalc-->>ActivationReg: Sum of cost values
    ActivationReg-->>User: Activation count cost
```

Sources: [morph_net/network_regularizers/activation_regularizer.py:77-85](), [morph_net/network_regularizers/cost_calculator.py:19-111]()

## Implementation Types

The Activation Regularizer comes in two flavors that use different regularization techniques:

### 1. Gamma Activation Regularizer

This implementation targets activation count using L1 regularization on batch normalization gamma parameters. It primarily works with batch normalization layers, applying a threshold to determine which activations are considered "alive".

```python
# Example usage
gamma_regularizer = GammaActivationRegularizer(
    output_boundary=[final_op],
    gamma_threshold=0.01
)
```

### 2. Group Lasso Activation Regularizer

This implementation uses group lasso regularization to target activation count. It works with convolutional and fully connected layers, applying regularization to weights to encourage entire channels/neurons to become zero.

```python
# Example usage
group_lasso_regularizer = GroupLassoActivationRegularizer(
    output_boundary=[final_op],
    threshold=0.01,
    l1_fraction=0.25
)
```

Sources: [morph_net/network_regularizers/activation_regularizer.py:23-93](), [morph_net/network_regularizers/activation_regularizer.py:96-178]()

## Activation Count Function

The key component that makes the Activation Regularizer focus on activation count is the `activation_count_function`. This function, defined in `resource_function.py`, calculates the number of output activations of an operation.

```mermaid
classDiagram
    class activation_count_function {
        +Calculate(op, is_regularization, num_alive_inputs, num_alive_outputs, reg_inputs, reg_outputs, batch_size)
        -Only considers output activations
        -Ignores input activations
        -Returns num_alive_outputs or reg_outputs
    }
    
    class CostCalculator {
        -op_regularizer_manager
        -resource_function
        +get_cost(ops)
        +get_regularization_term(ops)
    }
    
    class NetworkRegularizer {
        <<interface>>
        +get_regularization_term()
        +get_cost()
    }
    
    NetworkRegularizer --> CostCalculator
    CostCalculator --> activation_count_function
```

The `activation_count_function` has a simple implementation - unlike other resource functions that perform complex calculations based on both input and output dimensions, it only considers the number of output activations:

1. For cost calculation: it returns `num_alive_outputs`
2. For regularization calculation: it returns `reg_outputs`

This means the Activation Regularizer specifically targets reducing the total number of activation channels/feature maps in the network.

Sources: [morph_net/network_regularizers/resource_function.py:386-416]()

## Under the Hood

### OpRegularizerManager Configuration

Both Activation Regularizer implementations create an `OpRegularizerManager` with specific op handlers to process different types of operations in the network.

#### Gamma Activation Regularizer

Uses batch norm source op handlers as the primary regularization source:

```
- FusedBatchNorm
- FusedBatchNormV2
- FusedBatchNormV3
```

#### Group Lasso Activation Regularizer

Uses weights from convolutional and fully connected layers as the regularization source:

```
- Conv2D
- Conv2DBackpropInput (transposed convolution)
- MatMul
```

Sources: [morph_net/network_regularizers/activation_regularizer.py:55-76](), [morph_net/network_regularizers/activation_regularizer.py:131-151]()

### Cost Calculation

The Activation Regularizer uses the `CostCalculator` to compute both:

1. The current activation count cost via `get_cost()`
2. The regularization term to be added to the loss via `get_regularization_term()`

The `CostCalculator` iterates through the network operations and calculates the resource cost or regularization term for each operation based on the provided resource function (in this case, `activation_count_function`).

Sources: [morph_net/network_regularizers/cost_calculator.py:19-111]()

## Comparison with Other Regularizers

| Regularizer | Target Resource | Primary Application |
|-------------|----------------|---------------------|
| Activation Regularizer | Number of activations | Memory-constrained devices |
| FLOP Regularizer | Computational operations | Computation-constrained devices |
| Model Size Regularizer | Number of parameters | Storage-constrained devices |
| Latency Regularizer | Inference time | Real-time applications |

Sources: [morph_net/network_regularizers/activation_regularizer.py:1-5](), [morph_net/network_regularizers/resource_function.py:386-416]()

## Usage Example

Here's how to use the Activation Regularizer in a MorphNet training pipeline:

```python
# 1. Define your model
model = create_your_model()
output_op = model.outputs[0].op

# 2. Create the activation regularizer
activation_regularizer = GammaActivationRegularizer(
    output_boundary=[output_op],
    gamma_threshold=0.01
)

# 3. Get the regularization term and add it to your loss
regularization_strength = 1e-9
regularization_term = activation_regularizer.get_regularization_term()
loss = original_loss + regularization_strength * regularization_term

# 4. Train your model with the regularized loss
# After training, you can get the total activation count
activation_count = activation_regularizer.get_cost()
```

## Additional Options

Both Activation Regularizer implementations support additional options:

- `regularizer_decorator`: A class of OpRegularizer decorator to use
- `decorator_parameters`: Parameters to pass to the decorator factory
- `input_boundary`: Operations that represent the input boundary (not regularized)
- `force_group`: List of regex for operations that should be force-grouped
- `regularizer_blacklist`: List of regex for operations that should not be regularized

For the Group Lasso implementation, there's also:
- `l1_fraction`: Relative weight of L1 in L1 + L2 regularization (default is 0)

Sources: [morph_net/network_regularizers/activation_regularizer.py:27-54](), [morph_net/network_regularizers/activation_regularizer.py:99-129]()

---

# Page: Framework Components

# Framework Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [morph_net/framework/BUILD](morph_net/framework/BUILD)
- [morph_net/framework/op_regularizer_manager_test.py](morph_net/framework/op_regularizer_manager_test.py)

</details>



The MorphNet framework components provide the core infrastructure for analyzing neural network models, applying regularization, and learning efficient network structures. These components form the backbone of MorphNet's ability to automatically transform neural network architectures during training to meet specified resource constraints.

This page provides an overview of the key framework components and how they work together. For more specific details on individual components, see the dedicated pages for [OpRegularizerManager](#5.1), [Op Handlers](#5.2), and [Op Handler Utilities](#5.3).

## Core Framework Architecture

MorphNet's framework architecture consists of several interconnected components that work together to enable neural network structure learning.

### Framework Component Relationships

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
    
    class OpRegularizer {
        <<interface>>
        +regularization_vector
        +alive_vector
    }
    
    class ResourceCalculator {
        +calculate_cost()
    }
    
    NetworkRegularizer --> OpRegularizerManager: uses
    OpRegularizerManager --> OpHandler: delegates to
    OpHandler --> OpRegularizer: creates
    NetworkRegularizer --> ResourceCalculator: uses
```

Sources: [morph_net/framework/BUILD:243-253](), [morph_net/framework/op_regularizer_manager_test.py:15-16]()

The framework components integrate with TensorFlow models through a process of graph traversal, operation analysis, and regularization application.

### Framework Data Flow

```mermaid
flowchart TD
    A["TensorFlow Model Graph"] --> B["OpRegularizerManager"]
    B --> C["Op Traversal & Analysis"]
    C --> D["Op Slicing & Grouping"]
    D --> E["Regularizer Creation"]
    E --> F["Network Regularization Term"]
    F --> G["Loss Function"]
    G --> H["Structure Learning"]
    H --> I["Structure Export"]
```

Sources: [morph_net/framework/op_regularizer_manager_test.py:81-96](), [morph_net/framework/op_regularizer_manager_test.py:439-444]()

## Key Concepts

### OpSlices and OpGroups

MorphNet decomposes operations in a TensorFlow graph into "slices" that can be regularized independently. This is particularly important for operations with multiple input or output channels, which may be affected differently by regularization.

```mermaid
graph TD
    subgraph "OpSlice Concept"
        Op["TensorFlow Operation"]
        Op --> |"Sliced by Channel"| OS1["OpSlice 1 (channels 0-4)"]
        Op --> |"Sliced by Channel"| OS2["OpSlice 2 (channels 5-8)"]
        Op --> |"Sliced by Channel"| OS3["OpSlice 3 (channels 9-15)"]
    end
    
    subgraph "OpGroup Concept"
        OSA["OpSlice A1"] --- OSB["OpSlice B1"]
        OSA --- OSC["OpSlice C1"]
        
        OSA2["OpSlice A2"] --- OSB2["OpSlice B2"] 
        OSA2 --- OSC2["OpSlice C2"]
    end
```

OpSlices from different operations can be grouped together when they should be regularized as a unit (for example, when they correspond to the same channels in connected layers).

Sources: [morph_net/framework/op_regularizer_manager_test.py:63-76](), [morph_net/framework/op_regularizer_manager_test.py:1286-1323]()

### Source vs. Non-Source Operations

Operations in MorphNet are classified as either:

- **Source Operations**: Generate regularization (e.g., convolutional layers, batch normalization)
- **Non-Source Operations**: Pass regularization through from other operations

This distinction is crucial for determining where regularization should be applied in the network.

### Passthrough vs. Non-Passthrough Operations

Operations are also classified based on how they handle channel information:

- **Passthrough Operations**: Preserve channel structure (e.g., ReLU, identity)
- **Non-Passthrough Operations**: Transform channel structure (e.g., convolution, fully connected)

This classification helps MorphNet understand how regularization should propagate through the network.

Sources: [morph_net/framework/op_regularizer_manager_test.py:1513-1528]()

## OpRegularizerManager

The `OpRegularizerManager` is the central component of MorphNet's framework. It manages operation regularizers and their grouping, and is responsible for:

1. Traversing the TensorFlow graph to identify operations
2. Slicing operations into groups that can be regularized together
3. Applying appropriate Op Handlers to create regularizers
4. Managing dependencies between operations

```mermaid
flowchart TD
    subgraph "OpRegularizerManager"
        A["DFS Graph Traversal"] --> B["Operation Analysis"]
        B --> C["OpSlice Creation"]
        C --> D["OpGroup Management"]
        D --> E["Regularizer Assignment"]
    end
    
    OpHandlers["Op Handlers"] --> B
    OpHandlers --> E
    
    E --> RegTerm["Regularization Term"]
```

Sources: [morph_net/framework/op_regularizer_manager_test.py:91-95](), [morph_net/framework/op_regularizer_manager_test.py:243-253]()

For detailed information about the OpRegularizerManager, see [OpRegularizerManager](#5.1).

## Op Handlers

Op Handlers determine how different types of TensorFlow operations should be handled for regularization. Each handler is specialized for a particular operation type and knows:

1. How to create an appropriate regularizer for its operation
2. How to establish grouping between related operations

MorphNet includes handlers for various operations:

| Handler Type | Purpose | Target Operations |
|--------------|---------|-------------------|
| ConvSourceOpHandler | Handles convolutional layers | Conv2D |
| BatchNormSourceOpHandler | Handles batch norm as regularization source | FusedBatchNorm |
| DepthwiseConvolutionOpHandler | Handles depthwise convolutions | DepthwiseConv2dNative |
| ConcatOpHandler | Manages concatenation operations | ConcatV2 |
| GroupingOpHandler | General-purpose handler for grouped ops | Add, Mul, etc. |
| OutputNonPassthroughOpHandler | Handles ops that transform channels | Various |

Sources: [morph_net/framework/BUILD:20-467](), [morph_net/framework/op_regularizer_manager_test.py:42-53]()

For detailed information about the individual Op Handlers, see [Op Handlers](#5.2).

## OpRegularizers

OpRegularizers are responsible for providing regularization information for specific operations or operation slices. Each regularizer provides:

1. A `regularization_vector`: The regularization values for each output channel
2. An `alive_vector`: A boolean vector indicating which channels should be kept

These vectors drive the structure learning process in MorphNet.

```mermaid
classDiagram
    class OpRegularizer {
        <<interface>>
        +regularization_vector
        +alive_vector
    }
    
    class GammaL1Regularizer {
        +regularization_vector
        +alive_vector
        -gamma_threshold
    }
    
    class GroupLassoRegularizer {
        +regularization_vector
        +alive_vector
        -threshold
    }
    
    class ConcatRegularizer {
        +regularization_vector
        +alive_vector
        -concatenated_regularizers
    }
    
    OpRegularizer <|-- GammaL1Regularizer
    OpRegularizer <|-- GroupLassoRegularizer
    OpRegularizer <|-- ConcatRegularizer
```

Sources: [morph_net/framework/op_regularizer_manager_test.py:1845-1860](), [morph_net/framework/op_regularizer_manager_test.py:1880-1907]()

## Structure Learning Flow

The framework components enable MorphNet's structure learning process through the following flow:

```mermaid
sequenceDiagram
    participant Model as TensorFlow Model
    participant ORM as OpRegularizerManager
    participant OH as Op Handlers
    participant Reg as Regularizers
    participant Loss as Loss Function
    participant Train as Training Loop
    
    Model->>ORM: Graph Operations
    ORM->>OH: Process Operations
    OH->>Reg: Create Regularizers
    Reg->>ORM: Register Regularizers
    ORM->>Loss: Provide Regularization Term
    Loss->>Train: Regularized Loss
    Train->>Model: Update Weights
    Train->>Reg: Update Regularizer Status
    Reg->>Model: Inform Structure Changes
```

The framework maintains a continuous feedback loop between the regularization process and the model structure, allowing the network to learn an efficient structure during training.

Sources: [morph_net/framework/op_regularizer_manager_test.py:682-731]()

## Integration with TensorFlow Models

MorphNet's framework components integrate with TensorFlow models through a modular approach:

```mermaid
graph TD
    subgraph "TensorFlow Model"
        Inputs["Input Tensors"] --> Layers["Model Layers"]
        Layers --> Outputs["Output Tensors"]
    end
    
    subgraph "MorphNet Framework"
        ORM["OpRegularizerManager"] --> NR["Network Regularizer"]
        ORM --> OH["Op Handlers"]
        OH --> Regs["Op Regularizers"]
        NR --> RT["Regularization Term"]
    end
    
    Outputs --> ORM
    RT --> Loss["Model Loss"]
```

The framework components analyze the model's graph and provide regularization that guides the model toward a more efficient structure during training.

Sources: [morph_net/framework/op_regularizer_manager_test.py:32-76](), [morph_net/framework/op_regularizer_manager_test.py:682-731]()

## Summary

MorphNet's framework components work together to enable automatic structure learning in neural networks:

1. The `OpRegularizerManager` traverses and analyzes the TensorFlow graph
2. `Op Handlers` specialize in handling different operation types
3. `OpRegularizers` provide regularization information for each operation slice
4. Operations are sliced and grouped to enable fine-grained regularization
5. The resulting regularization term guides the model toward an efficient structure

These components form the foundation of MorphNet's ability to automatically optimize neural network structures during training.

---

# Page: OpRegularizerManager

# OpRegularizerManager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [morph_net/framework/op_regularizer_manager.py](morph_net/framework/op_regularizer_manager.py)
- [morph_net/framework/op_regularizer_manager_test.py](morph_net/framework/op_regularizer_manager_test.py)

</details>



The `OpRegularizerManager` is a core component of the MorphNet framework responsible for managing operation regularizers. It serves as the central coordination system that tracks operations in a neural network, manages their grouping, and assigns appropriate regularizers to them. This component enables MorphNet to determine which parts of a neural network should be pruned (or expanded) during the structure learning phase.

For information about the overall regularization framework, see [Framework Components](#5). For details about specific operation handlers, see [Op Handlers](#5.2).

Sources: [morph_net/framework/op_regularizer_manager.py:44-717]()

## Overview

```mermaid
flowchart TD
    subgraph "OpRegularizerManager"
        OpSliceDict["_op_slice_dict<br>Maps ops to OpSlice lists"]
        OpGroupDict["_op_group_dict<br>Maps OpSlice to OpGroup"]
        OpRegDict["_op_regularizer_dict<br>Maps OpSlice to Regularizer"]
        OpHandlerDict["_op_handler_dict<br>Maps op types to OpHandlers"]
        
        OpSliceDict --> OpGroupDict
        OpGroupDict --> OpRegDict
        OpHandlerDict --> OpRegDict
    end
    
    subgraph "External Components"
        NetworkReg["NetworkRegularizer"]
        OpHandlers["Op Handlers"]
        StructureExp["Structure Exporter"]
    end
    
    NetworkReg --> OpRegularizerManager
    OpRegularizerManager --> OpHandlers
    StructureExp --> OpRegularizerManager
```

The OpRegularizerManager maintains several key data structures:
- `_op_slice_dict`: Maps TensorFlow operations to their constituent slices (OpSlice objects)
- `_op_group_dict`: Maps OpSlice objects to their operation groups (OpGroup objects)
- `_op_regularizer_dict`: Maps OpSlice objects to their regularizers (OpRegularizer objects)
- `_op_handler_dict`: Maps operation types to their appropriate OpHandler classes
- `_op_deque`: Queue of operations to process
- `_all_ops`: Set of all operations to regularize

Sources: [morph_net/framework/op_regularizer_manager.py:99-116]()

## Core Concepts

### OpSlice and Slice

The OpRegularizerManager introduces two fundamental data structures:

1. **OpSlice**: Represents a slice of a TensorFlow operation
2. **Slice**: Defines the start index and size of a slice

```mermaid
classDiagram
    class OpSlice {
        +op: tf.Operation
        +slice: Slice
        +__str__()
    }
    
    class Slice {
        +start_index: int
        +size: int
        +__str__()
    }
    
    OpSlice --> Slice
```

An operation can be divided into multiple OpSlice objects. For example, a convolution with 10 output channels might be represented as a single OpSlice with size 10, or it could be sliced into multiple OpSlice objects (e.g., [OpSlice(0, 4), OpSlice(4, 6)]).

Sources: [morph_net/framework/op_regularizer_manager.py:25-40]()

### OpGroup

An OpGroup tracks which OpSlice objects belong together. The grouping is essential because when one slice is regularized, all slices in the same group should be regularized similarly.

```mermaid
classDiagram
    class OpGroup {
        -_op_slices: List[OpSlice]
        -_source_op_slices: List[OpSlice]
        -_index: int
        +op_slices: List[OpSlice]
        +source_op_slices: List[OpSlice]
    }
    
    OpGroup --> "many" OpSlice
```

The `OpGroup` class maintains:
- `_op_slices`: List of OpSlice objects in the group
- `_source_op_slices`: List of OpSlice objects that are regularization sources
- `_index`: A unique index for the group

Sources: [morph_net/framework/op_regularizer_manager.py:661-716]()

## Initialization and Workflow

When initializing the OpRegularizerManager, a depth-first search (DFS) is performed starting from the output boundary operations. This process identifies all source operations that will be used to create regularizers.

```mermaid
flowchart TD
    Init["Initialize OpRegularizerManager"] --> DFS["DFS from output boundary"]
    DFS --> ProcessOps["Process operations with their OpHandlers"]
    ProcessOps --> AssignGroups["Assign operations to groups"]
    AssignGroups --> ForceGroup["Apply force grouping (if specified)"]
    ForceGroup --> CreateReg["Create regularizers for all groups"]
    
    subgraph "Optional Parameters"
        ForceGroupParam["force_group: List of regex patterns"]
        BlacklistParam["regularizer_blacklist: List of regex patterns"]
    end
    
    ForceGroupParam --> ForceGroup
    BlacklistParam --> CreateReg
```

The initialization process includes these key steps:

1. Perform DFS to find all operations and their dependencies
2. Process operations using the appropriate OpHandler
3. Group operations based on their dependencies
4. Apply force grouping (if specified)
5. Create regularizers for all groups with sources
6. Apply regularizer blacklist (if specified)

Sources: [morph_net/framework/op_regularizer_manager.py:47-192]()

## Key Methods

### get_regularizer(op)

Returns an OpRegularizer for the specified operation. If no regularizer exists for any slice in the operation, returns None.

```mermaid
flowchart LR
    GetReg["get_regularizer(op)"] --> GetOpSlices["Get OpSlice objects for op"]
    GetOpSlices --> CheckRegularizers["Check if regularizers exist"]
    CheckRegularizers -->|"None exist"| ReturnNone["Return None"]
    CheckRegularizers -->|"Some exist"| CreateMissing["Create constant regularizers for missing slices"]
    CreateMissing --> ReturnSingle{{"Single slice?"}}
    ReturnSingle -->|"Yes"| ReturnSlice["Return single regularizer"]
    ReturnSingle -->|"No"| ReturnConcat["Return ConcatRegularizer"]
```

Sources: [morph_net/framework/op_regularizer_manager.py:199-235]()

### slice_op(op, sizes)

Slices an operation into specified sizes, which is crucial for fine-grained regularization.

```mermaid
flowchart TD
    SliceOp["slice_op(op, sizes)"] --> GetOldSlices["Get old OpSlice objects"]
    GetOldSlices --> CheckSizes["Check if sizes already match"]
    CheckSizes -->|"Yes"| Return["Return (no change)"]
    CheckSizes -->|"No"| AlignSizes["Check if sizes can be aligned"]
    AlignSizes -->|"Cannot align"| RaiseError["Raise ValueError"]
    AlignSizes -->|"Can align"| IterateSlices["Iterate through slices"]
    IterateSlices --> FindGroupsToSlice["Find groups that need reslicing"]
    FindGroupsToSlice --> SliceGroups["Slice each group accordingly"]
    SliceGroups --> RegroupSlices["Regroup new slices appropriately"]
```

The slicing process ensures that operations are divided correctly while maintaining proper grouping relationships.

Sources: [morph_net/framework/op_regularizer_manager.py:300-384]()

### group_op_slices(op_slices, omit_source_op_slices=None)

Groups operation slices together, which is essential for maintaining consistency between related operations.

```mermaid
flowchart TD
    GroupOpSlices["group_op_slices(op_slices)"] --> FindExistingGroups["Find existing OpGroups"]
    FindExistingGroups --> FindOpSlicesToUpdate["Find OpSlice objects to update"]
    FindOpSlicesToUpdate --> CreateNewGroup["Create new OpGroup"]
    CreateNewGroup --> UpdateMapping["Update OpSlice to OpGroup mapping"]
```

This method ensures that related operation slices (e.g., from a Conv2D operation and its following BatchNorm) are grouped together, so they'll be regularized consistently.

Sources: [morph_net/framework/op_regularizer_manager.py:258-298]()

## Working with Source Operations

A source operation is one that provides a regularization signal (typically a trainable variable). The OpRegularizerManager identifies and manages these source operations.

```mermaid
flowchart TD
    DFS["_dfs_for_source_ops(output_boundary)"] --> VisitOps["Visit operations in DFS order"]
    VisitOps --> CheckSource["Check if op is a source op"]
    CheckSource -->|"Yes"| AddToQueue["Add to processing queue"]
    CheckSource -->|"No"| ContinueDFS["Continue DFS"]
    
    IsSourceOp["is_source_op(op)"] --> CheckHandler["Check OpHandler for op"]
    CheckHandler --> ReturnIsSource["Return is_source_op property"]
```

The `_dfs_for_source_ops` method performs a depth-first search to find all source operations in the network.

Sources: [morph_net/framework/op_regularizer_manager.py:588-620](), [morph_net/framework/op_regularizer_manager.py:408-418]()

## Force Grouping and Blacklisting

The OpRegularizerManager provides mechanisms to force group operations or blacklist them from regularization:

```mermaid
flowchart TD
    ForceGroup["_force_group_ops(force_group)"] --> IterateRegex["Iterate through regex patterns"]
    IterateRegex --> FindMatchingOps["Find matching operations"]
    FindMatchingOps --> CheckSliceCount["Check slice count"]
    CheckSliceCount -->|"Multiple slices"| RaiseError["Raise ValueError"]
    CheckSliceCount -->|"Single slice"| CheckSizes["Check sizes match"]
    CheckSizes -->|"Sizes differ"| RaiseError2["Raise ValueError"]
    CheckSizes -->|"Sizes match"| GroupOps["Group operations"]
    
    Blacklist["(regularizer_blacklist)"] --> CheckBlacklist["Check if group matches blacklist"]
    CheckBlacklist -->|"Matches"| AssignNoneReg["Assign None regularizer"]
    CheckBlacklist -->|"Doesn't match"| CreateReg["Create regularizer"]
```

- **Force Grouping**: Forces operations matching a regex pattern to be grouped together, which is useful for ensuring certain operations are regularized together.
- **Blacklisting**: Prevents operations matching a regex pattern from being regularized.

Sources: [morph_net/framework/op_regularizer_manager.py:621-659](), [morph_net/framework/op_regularizer_manager.py:152-183]()

## Integration with OpHandlers

The OpRegularizerManager delegates operation-specific logic to OpHandlers, which determine how different types of operations should be regularized.

```mermaid
flowchart LR
    OpRegManager["OpRegularizerManager"] -->|"Uses"| OpHandlerDict["_op_handler_dict"]
    OpHandlerDict -->|"Maps op type to"| OpHandler["OpHandler"]
    OpHandler -->|"Implements"| AssignGrouping["assign_grouping(op, manager)"]
    OpHandler -->|"Implements"| CreateRegularizer["create_regularizer(op_slice)"]
    
    OpRegManager -->|"Calls"| AssignGrouping
    OpRegManager -->|"Calls"| CreateRegularizer
    
    AssignGrouping -->|"Modifies"| OpRegManager
    CreateRegularizer -->|"Creates"| OpRegularizer["OpRegularizer"]
    OpRegManager -->|"Stores"| OpRegularizer
```

The OpHandlers perform two crucial functions:
1. **Assign grouping**: Determines how operations should be grouped together
2. **Create regularizer**: Creates an appropriate regularizer for a given operation slice

Sources: [morph_net/framework/op_regularizer_manager.py:127-131](), [morph_net/framework/op_regularizer_manager.py:166-169]()

## Practical Examples

### Regularizing a Convolution Network

When regularizing a convolutional network, the OpRegularizerManager identifies source operations (typically batch normalization operations or convolutions) and creates regularizers for them:

```mermaid
flowchart TD
    Input["Input"] --> Conv1["Conv2D"]
    Conv1 --> BN1["BatchNorm"]
    BN1 --> ReLU1["ReLU"]
    ReLU1 --> Conv2["Conv2D"]
    Conv2 --> BN2["BatchNorm"]
    BN2 --> ReLU2["ReLU"]
    ReLU2 --> Output["Output"]
    
    subgraph "Group 1"
        Conv1
        BN1
        ReLU1
    end
    
    subgraph "Group 2"
        Conv2
        BN2
        ReLU2
    end
    
    RegSource1["Regularizer Source: BN1"] -->|"Creates"| Reg1["Regularizer for Group 1"]
    RegSource2["Regularizer Source: BN2"] -->|"Creates"| Reg2["Regularizer for Group 2"]
```

In this example, the batch norm operations (BN1, BN2) are identified as source operations. The OpRegularizerManager creates regularizers for these sources and ensures that all operations in the same group (e.g., Conv1, BN1, ReLU1) are regularized consistently.

Sources: [morph_net/framework/op_regularizer_manager_test.py:65-102]()

### Handling Skip Connections

Skip connections (e.g., in ResNet architectures) present a challenge because they create dependencies between different parts of the network. The OpRegularizerManager handles these correctly:

```mermaid
flowchart TD
    Input["Input"] --> Conv0["Conv0"]
    Conv0 --> BN0["BatchNorm0"]
    BN0 --> ReLU["ReLU"]
    ReLU --> Conv1["Conv1"]
    Conv0 --> Add["Add"]
    Conv1 --> Add
    Add --> BN1["BatchNorm1"]
    BN1 --> Output["Output"]
    
    subgraph "Source operations"
        BN0
        BN1
    end
```

In this example with a skip connection, both BatchNorm operations are identified as sources, and the operations are grouped appropriately to ensure consistent regularization.

Sources: [morph_net/framework/op_regularizer_manager_test.py:1810-1827]()

## Summary

The OpRegularizerManager is the cornerstone of MorphNet's regularization framework. It:

1. Identifies source operations in a neural network
2. Groups related operations to ensure consistent regularization
3. Creates appropriate regularizers for each group
4. Manages the slicing of operations for fine-grained regularization
5. Provides mechanisms for force grouping and blacklisting operations

By coordinating these functions, the OpRegularizerManager enables MorphNet to learn efficient neural network structures through regularization.

Sources: [morph_net/framework/op_regularizer_manager.py:44-717]()

---

# Page: Op Handlers

# Op Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [morph_net/framework/batch_norm_source_op_handler_test.py](morph_net/framework/batch_norm_source_op_handler_test.py)
- [morph_net/framework/grouping_op_handler_test.py](morph_net/framework/grouping_op_handler_test.py)
- [morph_net/framework/leaf_op_handler_test.py](morph_net/framework/leaf_op_handler_test.py)
- [morph_net/framework/op_handlers.py](morph_net/framework/op_handlers.py)
- [morph_net/framework/op_handlers_test.py](morph_net/framework/op_handlers_test.py)

</details>



## Purpose and Scope

Op Handlers are essential components in the MorphNet framework that determine how different TensorFlow operations are regularized during network structure learning. They serve two primary functions:

1. **Assign grouping** - Determine how operations in the TensorFlow graph should be grouped together to ensure consistent regularization
2. **Create regularizers** - Generate the appropriate regularizer for a specific operation or slice of an operation

This page explains the different types of Op Handlers in MorphNet, how they work, and how they integrate with the OpRegularizerManager. For information about the OpRegularizerManager itself, see [OpRegularizerManager](#5.1). For utilities that help with operation handling, see [Op Handler Utilities](#5.3).

Sources: [morph_net/framework/op_handlers.py:1-71]()

## Op Handler Types Hierarchy

```mermaid
classDiagram
    class OpHandler {
        <<interface>>
        +assign_grouping(op, op_reg_manager)
        +create_regularizer(op_slice)
    }
    
    class GroupingOpHandler {
        +inputs_to_process
        +assign_grouping()
        +create_regularizer()
        -_get_input_output_op_slices()
        -_is_broadcast()
    }
    
    class LeafOpHandler {
        +assign_grouping()
        +create_regularizer()
    }
    
    class OutputNonPassthroughOpHandler {
        +assign_grouping()
        +create_regularizer()
    }
    
    class DepthwiseConvolutionOpHandler {
        +assign_grouping()
        +create_regularizer()
    }
    
    class ConcatOpHandler {
        +assign_grouping()
        +create_regularizer()
    }
    
    class BatchNormSourceOpHandler {
        +gamma_threshold
        +assign_grouping()
        +create_regularizer()
    }
    
    OpHandler <|-- GroupingOpHandler
    OpHandler <|-- LeafOpHandler
    OpHandler <|-- OutputNonPassthroughOpHandler
    OpHandler <|-- DepthwiseConvolutionOpHandler
    OpHandler <|-- ConcatOpHandler
    OpHandler <|-- BatchNormSourceOpHandler
```

The diagram shows the hierarchy of Op Handler types in MorphNet. Each handler implements the OpHandler interface with methods for assigning grouping and creating regularizers, but with specialized behavior for different operation types.

Sources: [morph_net/framework/op_handlers.py:10-14](), [morph_net/framework/batch_norm_source_op_handler_test.py:98-321](), [morph_net/framework/grouping_op_handler_test.py:92-385](), [morph_net/framework/leaf_op_handler_test.py:91-260]()

## Op Handler Registration

Op Handlers are registered in dictionaries that map operation types to their corresponding handlers. MorphNet provides two main dictionaries:

1. **Gamma-based regularizers** - Used for regularization methods based on batch normalization's gamma parameter
2. **Group-lasso based regularizers** - Used for group lasso regularization methods

```mermaid
flowchart TD
    subgraph "Base Op Handler Dictionary"
        base_dict["_get_base_op_hander_dicts()"]
        base_dict --> |default| grouping["GroupingOpHandler"]
        base_dict --> |"ConcatV2"| concat["ConcatOpHandler"]
        base_dict --> |"DepthwiseConv2dNative"| depthwise["DepthwiseConvolutionOpHandler"]
        base_dict --> |"Leaf operations"| leaf["LeafOpHandler"]
        base_dict --> |"Non-passthrough operations"| non_pass["OutputNonPassthroughOpHandler"]
        base_dict --> |"Resize operations"| resize["GroupingOpHandler with input restrictions"]
    end
    
    subgraph "Specialized Dictionaries"
        gamma["get_gamma_op_handler_dict()"]
        group_lasso["get_group_lasso_op_handler_dict()"]
    end
    
    base_dict --> gamma
    base_dict --> group_lasso
    
    gamma --> |"Conv2D, Conv3D, MatMul, Conv2DBackpropInput"| non_pass
```

The diagram shows how Op Handlers are registered in MorphNet. The base dictionary provides handlers for common operations, and specialized dictionaries extend this for specific regularization methods.

Sources: [morph_net/framework/op_handlers.py:20-71](), [morph_net/framework/op_handlers_test.py:14-23]()

## Op Handler Functions

Each Op Handler implements two key methods:

### 1. assign_grouping(op, op_reg_manager)

This method determines how an operation should be grouped with other operations in the graph. It handles:

- Finding related operations (inputs and outputs)
- Determining which operations should be processed together
- Creating or updating operation groups
- Managing reslicing when necessary

### 2. create_regularizer(op_slice)

This method creates the appropriate regularizer for a given operation slice. Different handlers may create different types of regularizers depending on the operation and regularization method.

Sources: [morph_net/framework/batch_norm_source_op_handler_test.py:313-341](), [morph_net/framework/grouping_op_handler_test.py:87-127]()

## Operation Grouping Flow

```mermaid
sequenceDiagram
    participant Manager as OpRegularizerManager
    participant Handler as OpHandler
    participant OpGroup as OpGroup
    
    Manager->>Handler: assign_grouping(op, manager)
    Handler->>Manager: get_op_slices(op)
    Manager-->>Handler: op_slices
    
    Handler->>Handler: Find input/output ops
    
    loop For each related op
        Handler->>Manager: get_op_slices(related_op)
        Manager-->>Handler: related_op_slices
    end
    
    Handler->>Handler: Determine grouping strategy
    
    alt No existing groups
        Handler->>Manager: create_op_group_for_op_slice(op_slice)
        Handler->>Manager: process_ops(related_ops)
        Handler->>Manager: process_ops_last([op])
    else Some related ops have groups
        Handler->>Manager: group_op_slices([op_slice, related_slice1, related_slice2, ...])
    else All related ops in same group
        Handler->>Handler: No additional grouping needed
    end
```

This diagram illustrates the flow of the assign_grouping method in an Op Handler. The handler first finds related operations, then determines the appropriate grouping strategy based on existing groups, and finally manages the grouping through the OpRegularizerManager.

Sources: [morph_net/framework/batch_norm_source_op_handler_test.py:84-161](), [morph_net/framework/grouping_op_handler_test.py:87-327]()

## Op Handler Mapping Table

The following table shows which Op Handler is used for different TensorFlow operations based on the regularization method:

| Operation | Gamma-based Regularizers | Group-Lasso Regularizers |
|-----------|--------------------------|--------------------------|
| Conv2D | OutputNonPassthroughOpHandler | GroupingOpHandler |
| Conv3D | OutputNonPassthroughOpHandler | GroupingOpHandler |
| MatMul | OutputNonPassthroughOpHandler | GroupingOpHandler |
| Conv2DBackpropInput | OutputNonPassthroughOpHandler | GroupingOpHandler |
| ConcatV2 | ConcatOpHandler | ConcatOpHandler |
| DepthwiseConv2dNative | DepthwiseConvolutionOpHandler | DepthwiseConvolutionOpHandler |
| DepthToSpace, ExpandDims, Transpose | OutputNonPassthroughOpHandler | OutputNonPassthroughOpHandler |
| RandomUniform, Reshape, Shape, etc. | LeafOpHandler | LeafOpHandler |
| ResizeArea, ResizeBicubic, etc. | GroupingOpHandler (input 0 only) | GroupingOpHandler (input 0 only) |
| Other operations | GroupingOpHandler | GroupingOpHandler |

Sources: [morph_net/framework/op_handlers.py:20-71]()

## Specialized Op Handlers

### GroupingOpHandler

The default handler that groups an operation with its inputs and outputs. It supports optional input restrictions to process only specific inputs.

Key behaviors:
- Creates operation slices for consistent grouping
- Ensures operations are grouped with their related operations
- Handles broadcast operations specially
- Creates pass-through regularizers by default

Sources: [morph_net/framework/grouping_op_handler_test.py:92-426]()

### LeafOpHandler

Handles operations that don't propagate regularization backward. It only groups the operation with its outputs (not its inputs).

Key behaviors:
- Creates operation groups for leaf operations
- Only groups with output operations that are passthrough
- Doesn't process input operations

Sources: [morph_net/framework/leaf_op_handler_test.py:91-260]()

### BatchNormSourceOpHandler

A specialized handler for batch normalization operations that acts as a regularization source through the gamma parameter.

Key behaviors:
- Groups the batch norm operation with inputs and outputs
- Creates a gamma regularizer for the batch norm operation
- Uses a threshold to determine when weights should be considered zero

Sources: [morph_net/framework/batch_norm_source_op_handler_test.py:98-342]()

## Integration with OpRegularizerManager

```mermaid
flowchart LR
    subgraph "MorphNet Regularization"
        NetworkReg["NetworkRegularizer"]
        Manager["OpRegularizerManager"]
        OpDict["Op Handler Dictionaries"]
        
        NetworkReg --> Manager
        OpDict --> Manager
        
        subgraph "Operation Processing"
            Manager --> |"get_op_handler(op)"| Handler["Op Handler"]
            Handler --> |"assign_grouping(op, manager)"| Manager
            Handler --> |"create_regularizer(op_slice)"| OpReg["Op Regularizer"]
            OpReg --> Cost["Cost Calculation"]
        end
    end
```

This diagram shows how Op Handlers integrate with the OpRegularizerManager in the MorphNet regularization process. The manager uses the appropriate handler for each operation, which then assigns grouping and creates regularizers that contribute to the overall cost calculation.

Sources: [morph_net/framework/batch_norm_source_op_handler_test.py:65-85](), [morph_net/framework/grouping_op_handler_test.py:63-85]()

## Default Op Handler Dictionaries

MorphNet provides two main functions for getting Op Handler dictionaries:

1. **get_gamma_op_handler_dict()** - Returns an Op Handler dictionary for gamma-based regularizers, which includes special handlers for Conv2D, Conv3D, MatMul, and Conv2DBackpropInput.

2. **get_group_lasso_op_handler_dict()** - Returns the base Op Handler dictionary without specialized handlers for convolution and matrix multiplication operations.

These dictionaries are typically passed to the OpRegularizerManager during initialization to determine how different operations are handled.

Sources: [morph_net/framework/op_handlers.py:53-71](), [morph_net/framework/op_handlers_test.py:14-23]()

## Best Practices

When working with Op Handlers in MorphNet:

1. Use the provided Op Handler dictionaries for standard regularization methods
2. Extend or customize the dictionaries for specialized network architectures
3. Ensure that operations that should be regularized together are grouped properly
4. Consider the differences between gamma-based and group-lasso based regularization when choosing handlers

Custom Op Handlers can be created by implementing the OpHandler interface with the assign_grouping and create_regularizer methods. This allows for specialized handling of custom operations or unique regularization requirements.

---

# Page: Op Handler Utilities

# Op Handler Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [morph_net/framework/conv_source_op_handler.py](morph_net/framework/conv_source_op_handler.py)
- [morph_net/framework/group_lasso_base_op_handler.py](morph_net/framework/group_lasso_base_op_handler.py)
- [morph_net/framework/op_handler_decorator_test.py](morph_net/framework/op_handler_decorator_test.py)
- [morph_net/framework/op_handler_util_test.py](morph_net/framework/op_handler_util_test.py)
- [morph_net/network_regularizers/flop_regularizer_test.py](morph_net/network_regularizers/flop_regularizer_test.py)

</details>



## Purpose and Scope

Op Handler Utilities provide essential helper functions that support the creation and management of operation handlers within the MorphNet framework. These utilities facilitate traversing the TensorFlow computation graph, manipulating operations, and managing how operations are grouped and regularized. They serve as the foundation for implementing various operation handlers such as those for convolutions, batch normalization, and other layer types discussed in [Op Handlers](#5.2).

The utilities in this module primarily focus on:
- Graph traversal (finding input and output operations)
- Operation slicing and grouping
- Handling concatenation and alignment of operations
- Supporting operation size determination and compatibility checks

Sources: [morph_net/framework/op_handler_util_test.py:1-10]()

## Core Components

```mermaid
classDiagram
    class "OpHandlerUtil Functions" {
        +get_input_ops()
        +get_output_ops()
        +get_op_slices()
        +group_op_with_inputs_and_outputs()
        +reslice_ops()
        +get_op_size()
        +separate_same_size_ops()
    }
    
    class "OpRegularizerManager" {
        -op_slice_dict
        -op_group_dict
        -op_regularizer_dict
        +get_regularizer()
        +slice_op()
        +process_ops()
    }
    
    class "OpHandler" {
        <<interface>>
        +assign_grouping()
        +create_regularizer()
    }
    
    "OpHandlerUtil Functions" --> "OpRegularizerManager" : uses
    "OpHandler" --> "OpHandlerUtil Functions" : uses
```

Sources: [morph_net/framework/op_handler_util_test.py:8-14](), [morph_net/framework/group_lasso_base_op_handler.py:14-15]()

## Graph Traversal Functions

The utilities provide several functions for navigating the TensorFlow graph structure:

### Input and Output Operations

```mermaid
flowchart LR
    subgraph "Graph Traversal"
        A["get_input_ops()"] --> B["Filter relevant inputs"]
        C["get_output_ops()"] --> D["Filter relevant outputs"]
        E["remove_non_passthrough_ops()"] --> F["Filter passthrough ops"]
        G["get_ops_without_groups()"] --> H["Find ungrouped ops"]
    end
```

- **get_input_ops**: Retrieves the operations that provide inputs to a given operation, excluding scalar inputs
- **get_output_ops**: Identifies operations that consume the outputs of the specified operation
- **remove_non_passthrough_ops**: Filters a list of operations to only include those that are marked as passthrough
- **get_ops_without_groups**: Returns a list of operations that do not yet have assigned OpGroups

Sources: [morph_net/framework/op_handler_util_test.py:116-168]()

## Operation Slicing and Grouping

The MorphNet framework uses operation slicing to manage regularization at a fine-grained level. These utilities help manipulate and align those slices.

### OpSlice Management

```mermaid
flowchart TD
    A["Operation"] --> B["get_op_slices()"]
    B --> C["OpSlice Collection"]
    C --> D["get_op_slice_sizes()"]
    D --> E["Slice Size Information"]
    E --> F["get_aligned_sizes()"]
    F --> G["Aligned Slice Sizes"]
    G --> H["reslice_ops()"]
    H --> I["Resliced Operations"]
```

- **get_op_slices**: Retrieves the OpSlices for a list of operations
- **get_op_slice_sizes**: Extracts the sizes of OpSlices
- **get_aligned_sizes**: Computes sizes that align across different operations
- **reslice_ops**: Reslices operations according to specified sizes

Sources: [morph_net/framework/op_handler_util_test.py:284-321](), [morph_net/framework/op_handler_util_test.py:363-470]()

## Concatenation Utilities

Special utilities exist for handling concatenation operations, which require careful management of multiple input tensors.

### Concat Operation Handling

```mermaid
flowchart LR
    subgraph "Concatenation Handling"
        A["get_concat_input_op_slices()"] --> B["Collect input slices"]
        C["reslice_concat_ops()"] --> D["Align and reslice"]
        E["get_total_slice_size()"] --> F["Calculate slice dimensions"]
    end
```

- **get_concat_input_op_slices**: Collects OpSlices from all inputs to a concatenation operation
- **reslice_concat_ops**: Reslices the inputs to a concatenation operation to ensure alignment
- **get_total_slice_size**: Computes the total size of a range of slices

Sources: [morph_net/framework/op_handler_util_test.py:262-283](), [morph_net/framework/op_handler_util_test.py:407-443]()

## Grouping Operations

A key functionality is grouping operations based on their relationships and compatibility.

### Operation Grouping

```mermaid
flowchart TD
    A["Operation"] --> B["group_op_with_inputs_and_outputs()"]
    B --> C["group_aligned_input_output_slices()"]
    C --> D["OpRegularizerManager.group_op_slices()"]
    E["separate_same_size_ops()"] --> F["Compatible Ops"]
    F --> B
```

- **group_op_with_inputs_and_outputs**: Groups an operation with its compatible input and output operations
- **group_aligned_input_output_slices**: Groups operation slices that have been aligned across operations
- **separate_same_size_ops**: Separates operations into those with the same size as a reference operation and those with different sizes

Sources: [morph_net/framework/op_handler_util_test.py:170-259](), [morph_net/framework/op_handler_util_test.py:486-583](), [morph_net/framework/op_handler_util_test.py:594-613]()

## Usage in Op Handlers

The utilities are used extensively by operation handlers to implement their functionality. For example, the `GroupLassoBaseSourceOpHandler` uses these utilities in its `assign_grouping` method.

### Grouping Algorithm

```mermaid
flowchart TB
    A["assign_grouping()"] --> B["Get OpSlices"]
    B --> C["Get input/output ops"]
    C --> D["Separate same-size ops"]
    D --> E["Align slice sizes"]
    E --> F["Reslice ops"]
    F --> G["Group aligned slices"]
    G --> H["Process ungrouped ops"]
```

The algorithm for assigning grouping typically follows these steps:
1. Get the OpSlices for the current operation
2. Identify input and output operations
3. Separate operations by size compatibility
4. Align slice sizes across operations
5. Reslice operations as needed
6. Group aligned slices
7. Process any operations that couldn't be grouped

Sources: [morph_net/framework/group_lasso_base_op_handler.py:47-102]()

## Constants and Assumptions

The utilities module maintains important constants that define how different TensorFlow operations should be handled.

### Weights Index Dictionary

The `WEIGHTS_INDEX_DICT` constant maps operation types to the index where their weights input can be found:

| Operation Type | Weights Index |
|----------------|---------------|
| Conv2D         | 1             |
| MatMul         | 1             |
| DepthwiseConv2dNative | 1     |
| Conv2DBackpropInput | 1       |
| Conv3D         | 1             |

This information is critical for correctly identifying weight tensors for regularization.

Sources: [morph_net/framework/op_handler_util_test.py:615-654]()

## Integration with OpRegularizerManager

The utilities work closely with the OpRegularizerManager, which maintains the grouping state and processes operations in the correct order.

```mermaid
sequenceDiagram
    participant OH as OpHandler
    participant Util as OpHandlerUtil
    participant Manager as OpRegularizerManager
    
    OH->>Util: assign_grouping(op)
    Util->>Manager: get_op_slices(op)
    Manager-->>Util: op_slices
    Util->>Manager: get_op_group(op_slice)
    Manager-->>Util: op_group
    Util->>Util: align_op_slice_sizes()
    Util->>Manager: slice_op()
    Util->>Manager: group_op_slices()
    Util->>Manager: process_ops()
```

The utilities help implement the communication between operation handlers and the OpRegularizerManager, ensuring that operations are processed in the correct sequence and grouped appropriately.

Sources: [morph_net/framework/op_handler_util_test.py:17-96]()

## Pattern Matching Utilities

The utilities provide functions to match operations against patterns, which is useful for identifying operations that should be handled in specific ways.

### Group Matching

- **group_match**: Determines if any operation in a group matches a regular expression pattern

This is particularly useful for identifying operations that need special handling, such as batch normalization or convolution operations.

Sources: [morph_net/framework/op_handler_util_test.py:656-675]()

## Example Usage in MorphNet

The following example shows how these utilities might be used in the process of regularizing a convolutional neural network:

1. A convolution operation is identified for regularization
2. `get_input_ops` and `get_output_ops` identify relevant connected operations
3. `separate_same_size_ops` determines which operations can be grouped together
4. `get_aligned_op_slice_sizes` calculates how operations should be sliced
5. `reslice_ops` adjusts the slicing of operations if necessary
6. `group_op_with_inputs_and_outputs` creates groups of related operations
7. The OpRegularizerManager processes any remaining operations

This process is repeated for each operation in the network, enabling MorphNet to apply regularization consistently and efficiently.

Sources: [morph_net/framework/group_lasso_base_op_handler.py:47-102](), [morph_net/network_regularizers/flop_regularizer_test.py:68-73]()

---

# Page: Tools

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [morph_net/BUILD](morph_net/BUILD)
- [morph_net/tools/BUILD](morph_net/tools/BUILD)

</details>



This document provides an overview of the tools that MorphNet offers for extracting learned network structures and reconfiguring models. These tools serve as the bridge between the structure learning phase and the model retraining phase in the MorphNet workflow.

For information about the regularization framework that drives structure learning, see [Network Regularizers](#4). For details on how these tools fit into the overall workflow, see [Structure Learning Workflow](#2.2).

## Overview of MorphNet Tools

MorphNet includes two primary tools to support its network morphing capabilities:

1. **Structure Exporter** - Extracts and saves the learned network structure
2. **Configurable Ops** - Provides operations that can be dynamically configured based on the exported structure

```mermaid
flowchart LR
    subgraph "Structure Learning"
        regModel["Regularized Model"]
        regManager["OpRegularizerManager"]
    end
    
    subgraph "MorphNet Tools"
        exporter["Structure Exporter"]
        confOps["Configurable Ops"]
    end
    
    subgraph "Model Retraining"
        newModel["Optimized Model"]
        training["Training Process"]
    end
    
    regModel --> regManager
    regManager --> exporter
    exporter --> confOps
    confOps --> newModel
    newModel --> training
```

Sources: [morph_net/tools/BUILD:12-20](), [morph_net/tools/BUILD:37-49]()

## Structure Exporter

The Structure Exporter is responsible for extracting the learned network structure from a regularized model. It analyzes the regularization state of each operation to determine which filters/neurons should be kept or pruned.

### Structure Exporter Architecture

```mermaid
classDiagram
    class StructureExporter {
        -op_regularizer_manager
        +tensors
        +populate_tensor_values()
        +get_alive_counts()
        +save_alive_counts()
    }
    
    class OpRegularizerManager {
        -op_regularizer_dict
        +get_regularizer(op)
    }
    
    StructureExporter --> OpRegularizerManager : uses
```

The Structure Exporter works with the `OpRegularizerManager` to access information about operations in the network and determine their regularization status. It provides methods to calculate "alive counts" (elements that should be preserved) and export this information to a structured format.

Sources: [morph_net/tools/BUILD:12-20]()

### Structure Exporting Process

```mermaid
flowchart TD
    A["Initialize StructureExporter with OpRegularizerManager"] --> B["Populate Tensor Values"]
    B --> C["Calculate Alive Counts Based on Threshold"]
    C --> D["Export Structure to JSON File"]
    
    E["OpRegularizerManager"] --> A
    F["TensorFlow Session"] --> B
    G["Threshold Value"] --> C
```

The typical workflow for using the Structure Exporter:

1. Create an instance with an `OpRegularizerManager`
2. Populate tensor values by evaluating the regularized network
3. Calculate alive counts using a threshold to determine which elements are kept
4. Export the structure to a JSON file for later use

Sources: [morph_net/tools/BUILD:22-35]()

## Configurable Ops

Configurable Ops are TensorFlow operations that can be dynamically configured based on the structure exported by the Structure Exporter. They allow creating new models with the optimized structure learned during regularization.

### Configurable Ops Architecture

```mermaid
graph LR
    subgraph "Input"
        struct["Structure Information (JSON)"]
        model["TensorFlow Model Definition"]
    end
    
    subgraph "Configurable Ops"
        conv["Configurable Conv2D"]
        fc["Configurable FC Layer"]
        custom["Other Configurable Ops"]
    end
    
    subgraph "Output"
        newModel["Reconfigured Model"]
    end
    
    struct --> conv
    struct --> fc
    struct --> custom
    
    model --> conv
    model --> fc
    model --> custom
    
    conv --> newModel
    fc --> newModel
    custom --> newModel
```

Configurable Ops serve as drop-in replacements for standard TensorFlow operations, reading the structure information to determine how many filters/neurons should be used in each layer.

Sources: [morph_net/tools/BUILD:37-49]()

### Framework Integration

```mermaid
graph LR
    subgraph "Structure Information"
        json["Structure JSON"]
    end
    
    subgraph "TensorFlow Framework"
        slim["TF-Slim Layers"]
        keras["Keras Layers"]
        tf["TensorFlow Core"]
    end
    
    subgraph "MorphNet Tools"
        confOps["Configurable Ops"]
    end
    
    json --> confOps
    confOps --> slim
    confOps --> keras
    confOps --> tf
```

Configurable Ops integrate with TensorFlow frameworks like TF-Slim and Keras, providing configurability while maintaining compatibility with the original frameworks.

Sources: [morph_net/tools/BUILD:37-49](), [morph_net/tools/BUILD:51-70]()

## Tools in the MorphNet Workflow

The Structure Exporter and Configurable Ops play essential roles in the overall MorphNet workflow:

```mermaid
flowchart TD
    A["Original Network"] --> B["Apply MorphNet Regularization"]
    B --> C["Train with Regularization<br>(Structure Learning Phase)"]
    C --> D["Export Learned Structure<br>(Structure Exporter)"]
    D --> E["Build New Network<br>(Configurable Ops)"]
    E --> F["Train New Network from Scratch<br>(Retraining Phase)"]
    F --> G["Optimized Network"]
    
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
```

1. **Structure Learning Phase**:
   - Train the original network with MorphNet regularization
   - Use the Structure Exporter to extract the learned structure

2. **Model Retraining Phase**:
   - Use Configurable Ops to build a new network with the optimized structure
   - Train the new network from scratch to achieve optimal performance

This two-phase approach enables MorphNet to learn efficient network structures during training and apply them to create optimized models that meet specific resource constraints.

Sources: [morph_net/tools/BUILD:12-20](), [morph_net/tools/BUILD:37-49]()

## Summary

The tools provided by MorphNet (Structure Exporter and Configurable Ops) enable the practical application of neural network structure learning. They form a bridge between the regularization framework that drives structure learning and the actual creation of optimized models with improved efficiency.

These tools make it possible to:
- Extract learned structures from regularized models
- Apply these structures to create new, optimized models
- Integrate MorphNet's structure learning capabilities with existing TensorFlow frameworks

For more details on how to use these tools in practice, see the examples in [TF-Slim Example](#9.1) and [Keras Example](#9.2).

---

# Page: Structure Exporter

# Structure Exporter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [morph_net/tools/structure_exporter.py](morph_net/tools/structure_exporter.py)
- [morph_net/tools/structure_exporter_test.py](morph_net/tools/structure_exporter_test.py)

</details>



The Structure Exporter is a critical tool in the MorphNet framework responsible for extracting and saving the learned network structure after regularization. It captures which filters/activations remain "alive" in the network and exports this information in a format that can be used to build new, optimized model architectures.

## Overview

When training with a network regularizer in MorphNet, some filters/activations are gradually "pruned" based on the regularization objectives. The learned structure (which parts remain active) is encoded in the `alive_vector`s managed by the `OpRegularizerManager`. The Structure Exporter provides an interface to extract this information and save it for later use in the retraining phase of the MorphNet workflow, as described in [Structure Learning Workflow](#2.2).

```mermaid
flowchart LR
    A["Training with Regularization"] --> B["OpRegularizerManager"]
    B --> C["alive_vector for each op"]
    C --> D["StructureExporter"]
    D --> E["JSON Structure Export"]
    E --> F["Retrain with Optimized Structure"]
    
    style A stroke-width:2
    style F stroke-width:2
```

Sources: [morph_net/tools/structure_exporter.py:1-6]()

## Supported Operations

The Structure Exporter currently supports the following TensorFlow operations:

- `Conv2D`
- `Conv2DBackpropInput` (used in transposed convolutions)
- `Conv3D`

For each supported operation, the exporter extracts information about which output channels (filters) remain alive after regularization.

Sources: [morph_net/tools/structure_exporter.py:19]()

## Core Components

The main component of the Structure Exporter system is the `StructureExporter` class, which works with the data from an `OpRegularizerManager` to extract and format the learned structure.

```mermaid
classDiagram
    class StructureExporter {
        -alive_vectors_as_tensors: Dict
        -alive_vectors_as_values: Dict
        +__init__(op_regularizer_manager, remove_common_prefix)
        +tensors: property
        +populate_tensor_values(values)
        +get_alive_counts()
        +save_alive_counts(file)
        +create_file_and_save_alive_counts(base_dir, global_step)
    }
    
    class OpRegularizerManager {
        +get_regularizer(op)
        +ops: List
    }
    
    class OpRegularizer {
        +alive_vector: Tensor
    }
    
    StructureExporter --> OpRegularizerManager: uses
    OpRegularizerManager --> OpRegularizer: provides
```

Sources: [morph_net/tools/structure_exporter.py:23-147]()

## Usage Workflow

The Structure Exporter is typically used as follows in the MorphNet pipeline:

```mermaid
sequenceDiagram
    participant User
    participant Model as "TensorFlow Model"
    participant NetworkReg as "Network Regularizer"
    participant Exporter as "Structure Exporter"
    participant FileSystem as "File System"
    
    User->>Model: 1. Build model
    User->>NetworkReg: 2. Create network regularizer with model ops
    User->>Exporter: 3. Create StructureExporter with regularizer.op_regularizer_manager
    User->>Exporter: 4. Get tensors to evaluate (exporter.tensors)
    User->>Model: 5. Run model with TF session
    User->>Exporter: 6. Populate tensor values
    User->>Exporter: 7. Get/save alive counts
    Exporter->>FileSystem: 8. Write JSON structure file
    User->>FileSystem: 9. Use exported structure for model rebuilding
```

Here's the detailed step-by-step process:

1. Build your model
2. Create a network regularizer (e.g., `GammaFlopsRegularizer`) with the model's output operations
3. Create a `StructureExporter` with the network regularizer's `op_regularizer_manager`
4. Gather tensors to evaluate using `exporter.tensors`
5. Evaluate these tensors within a TensorFlow session
6. Populate tensor values with `exporter.populate_tensor_values(evaluated_tensors)`
7. Export the structure with `exporter.save_alive_counts()` or `exporter.create_file_and_save_alive_counts()`

Sources: [morph_net/tools/structure_exporter.py:29-42]()

## API Reference

### StructureExporter Class

The `StructureExporter` class is the main interface for extracting and saving the learned network structure.

#### Constructor

```python
StructureExporter(op_regularizer_manager, remove_common_prefix=False)
```

- `op_regularizer_manager`: An `OpRegularizerManager` object that contains information about operations and their regularizers
- `remove_common_prefix`: If True, removes common prefixes from operation names to make output cleaner

Sources: [morph_net/tools/structure_exporter.py:44-72]()

#### Key Methods

| Method | Description |
|--------|-------------|
| `tensors` (property) | Returns a dictionary mapping operation names to their alive vector tensors |
| `populate_tensor_values(values)` | Populates the exporter with evaluated tensor values from a session |
| `get_alive_counts()` | Returns a dictionary mapping operation names to their count of alive activations |
| `save_alive_counts(f)` | Saves alive counts to a provided file object |
| `create_file_and_save_alive_counts(base_dir, global_step)` | Creates a file in the specified directory and saves alive counts with the global step as suffix |

Sources: [morph_net/tools/structure_exporter.py:74-147]()

### Helper Functions

The Structure Exporter also provides several helper functions:

- `get_remove_common_prefix_fn(iterable)`: Creates a function that removes common prefixes from operation names
- `_compute_alive_counts(alive_vectors)`: Computes the count of alive activations for each operation
- `format_structure(structure)`: Formats the structure as a JSON string

Sources: [morph_net/tools/structure_exporter.py:152-197]()

## Output Format

The Structure Exporter saves the learned structure as a JSON file where:
- Each key is an operation name (e.g., 'conv1/Conv2D')
- Each value is an integer representing the number of alive filters for that operation

Example output:
```json
{
  "conv1/Conv2D": 32,
  "conv2/Conv2D": 64,
  "conv3/Conv2D": 48
}
```

This output can then be used to create a new model with the optimized structure, where each layer is sized according to the number of alive filters.

Sources: [morph_net/tools/structure_exporter.py:196-197](), [morph_net/tools/structure_exporter_test.py:134-157]()

## Integration with MorphNet Workflow

The Structure Exporter is a key component in the MorphNet workflow, bridging the structure learning phase and the retraining phase:

```mermaid
flowchart TD
    subgraph "MorphNet Workflow"
        A["Initial Network"] --> B["Apply Regularization"]
        B --> C["Train with Regularization"]
        C --> D["Structure Learning Phase"]
        D --> E["StructureExporter"]
        E --> F["Learned Structure (JSON)"]
        F --> G["Build Optimized Network"]
        G --> H["Retrain from Scratch"]
        H --> I["Final Optimized Network"]
    end
    
    subgraph "StructureExporter Process"
        E1["Extract alive_vector from each op"]
        E2["Count alive activations"]
        E3["Format as JSON"]
        E4["Save to file"]
        
        E --> E1 --> E2 --> E3 --> E4
        E4 --> F
    end
```

Sources: [morph_net/tools/structure_exporter.py:23-42]()

## Example Usage

Here's an example of how to use the Structure Exporter in a typical MorphNet workflow:

```python
# 1. Build model
logits = build_model(params)

# 2. Create network regularizer
network_regularizer = flop_regularizer.GammaFlopsRegularizer([logits.op])

# 3. Create Structure Exporter
exporter = structure_exporter.StructureExporter(network_regularizer.op_regularizer_manager)

# 4. Get tensors to evaluate
tensors_to_eval = exporter.tensors

# 5. In a TensorFlow session:
with tf.Session() as sess:
    # Initialize variables and train model...
    
    # 6. Evaluate and populate tensors at the end of training
    tensor_values = sess.run(tensors_to_eval)
    exporter.populate_tensor_values(tensor_values)
    
    # 7. Export structure
    exporter.create_file_and_save_alive_counts('output_dir', global_step)
```

Sources: [morph_net/tools/structure_exporter.py:29-42]()

## Best Practices

1. **When to Export**: Export the structure after the model has been trained with regularization for a sufficient number of steps.

2. **Directory Structure**: The Structure Exporter creates a directory called `learned_structure` within the provided base directory, and saves files with the format `alive_{global_step}`.

3. **Prefix Removal**: Use the `remove_common_prefix` option to make the output more readable if all your operations share a common prefix.

4. **Multiple Checkpoints**: Consider exporting the structure at multiple checkpoints during training to observe how the structure evolves.

Sources: [morph_net/tools/structure_exporter.py:127-147]()

## Limitations

- Currently only supports `Conv2D`, `Conv2DBackpropInput`, and `Conv3D` operations.
- Requires running in a TensorFlow session to evaluate the tensors.
- The structure export only captures the number of alive filters, not their specific indices.

Sources: [morph_net/tools/structure_exporter.py:19]()

---

# Page: Configurable Ops

# Configurable Ops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [morph_net/tools/configurable_ops.py](morph_net/tools/configurable_ops.py)
- [morph_net/tools/configurable_ops_test.py](morph_net/tools/configurable_ops_test.py)
- [morph_net/tools/test_module.py](morph_net/tools/test_module.py)

</details>



## Purpose and Scope

The Configurable Ops module provides tools for creating and manipulating neural networks with dynamically configurable structures. It enables centralized parameterization of network architecture, allowing parts of a network to be "turned off" or resized during training or inference. This is a critical component for implementing the structure learning capabilities of MorphNet, working alongside the [Network Regularizers](#4) and [Structure Exporter](#6.1) to enable efficient neural architecture modification.

Unlike traditional approaches that require manual modification of network architectures, Configurable Ops provides a programmatic way to adjust network structure based on learned parameters or external specifications.

Sources: [morph_net/tools/configurable_ops.py:1-41]()

## Key Concepts

### Parameterization

Parameterization is a dictionary that maps operation names to their target output dimensions (number of filters/units). It serves as a configuration map that determines the size of each layer in a network.

Example parameterization:
```python
{
  'conv1/Conv2D': 64,       # First convolutional layer should have 64 filters
  'conv2/Conv2D': 32,       # Second convolutional layer should have 32 filters
  'dense/MatMul': 128       # Dense layer should have 128 units
}
```

This parameterization can be generated by MorphNet's [Structure Exporter](#6.1) after the structure learning phase or manually created.

### VANISHED Sentinel

A core concept in Configurable Ops is the handling of operations with zero outputs. When a layer is configured to have zero outputs (e.g., `'conv1/Conv2D': 0`), its output is replaced with a special sentinel value called `VANISHED`. This sentinel is represented as `0.0` but is treated specially by supported operations:

- Operations with a `VANISHED` input will produce a `VANISHED` output
- Concatenation operations will ignore `VANISHED` inputs
- If all inputs to a concatenation are `VANISHED`, the output is also `VANISHED`

This behavior ensures that when a layer is removed from the network (by setting its output dimension to 0), downstream operations behave correctly without creating unnecessary nodes in the computation graph.

Sources: [morph_net/tools/configurable_ops.py:9-35](), [morph_net/tools/configurable_ops.py:114-128]()

## Architecture Overview

```mermaid
classDiagram
    class ConfigurableOps {
        -parameterization
        -function_dict
        -fallback_rule
        -constructed_ops
        +conv2d()
        +fully_connected()
        +separable_conv2d()
        +concat()
        +add_n()
        +avg_pool2d()
        +max_pool2d()
        +batch_norm()
    }
    
    class ConfigurableKerasLayers {
        <<interface>>
        +build()
        +__call__()
    }
    
    class ConfigurableConv2D {
        -parameterization
        -constructed_ops
        -is_strict
        -is_null_op
        +build()
        +__call__()
    }
    
    class ConfigurableSeparableConv2D {
        -parameterization
        -constructed_ops
        -is_strict
        -is_null_op
        +build()
        +__call__()
    }
    
    class ConfigurableDense {
        -parameterization
        -constructed_ops
        -is_strict
        -is_null_op
        +build()
        +__call__()
    }
    
    class PassThroughKerasLayerWrapper {
        -keras_layer_class
        -args_for_keras_layer
        -kwargs_for_keras_layer
        +__call__()
    }
    
    class FallbackRule {
        <<enumeration>>
        pass_through
        strict
        zero
    }
    
    ConfigurableKerasLayers <|-- ConfigurableConv2D
    ConfigurableKerasLayers <|-- ConfigurableSeparableConv2D
    ConfigurableKerasLayers <|-- ConfigurableDense
    ConfigurableOps --> FallbackRule
    ConfigurableOps ..> ConfigurableKerasLayers: can be used with
```

Sources: [morph_net/tools/configurable_ops.py:131-136](), [morph_net/tools/configurable_ops.py:194-379](), [morph_net/tools/configurable_ops.py:382-428](), [morph_net/tools/configurable_ops.py:543-888]()

## Core Components

### ConfigurableOps Class

The `ConfigurableOps` class is the primary interface for creating configurable networks. It wraps TensorFlow operations and allows their output dimensions to be controlled by a parameterization dictionary.

Key features:
- Maps operation names to their configured output dimensions
- Handles operations with zero outputs by replacing with the `VANISHED` sentinel
- Collects information about constructed operations for later analysis
- Provides wrappers for common TensorFlow operations like `conv2d`, `fully_connected`, `concat`, etc.

```mermaid
flowchart TB
    subgraph "ConfigurableOps Workflow"
        A["Input Tensor"] --> B["ConfigurableOps.conv2d()"]
        B --> C{"Is input VANISHED?"}
        C -->|"Yes"| D["Return VANISHED"]
        C -->|"No"| E["Get op name from scope"]
        E --> F{"Is op in parameterization?"}
        F -->|"Yes"| G["Use parameterized num_outputs"]
        F -->|"No"| H{"Fallback rule?"}
        H -->|"pass_through"| I["Use original num_outputs"]
        H -->|"strict"| J["Raise error"]
        H -->|"zero"| K["Use 0 for num_outputs"]
        G --> L{"num_outputs == 0?"}
        I --> L
        K --> L
        L -->|"Yes"| D
        L -->|"No"| M["Call wrapped function\nwith parameterized num_outputs"]
        M --> N["Return result"]
    end
```

Sources: [morph_net/tools/configurable_ops.py:543-888]()

### Configurable Keras Layers

For Keras-based models, Configurable Ops provides configurable versions of common Keras layers:

- `ConfigurableConv2D`: A configurable version of `keras.layers.Conv2D`
- `ConfigurableSeparableConv2D`: A configurable version of `keras.layers.SeparableConv2D`
- `ConfigurableDense`: A configurable version of `keras.layers.Dense`

These layers read from the same parameterization dictionary format and modify their output dimensions accordingly.

Sources: [morph_net/tools/configurable_ops.py:194-379]()

### PassThroughKerasLayerWrapper

The `PassThroughKerasLayerWrapper` is a utility class that wraps standard Keras layers to handle `VANISHED` inputs properly. This is particularly useful for layers that don't modify the number of channels/units but need to propagate the `VANISHED` sentinel correctly.

Example layers that benefit from this wrapper:
- `BatchNormalization`
- `Activation`
- `Add`
- `Concatenate`

Sources: [morph_net/tools/configurable_ops.py:382-428]()

## Integration Methods

Configurable Ops provides several ways to integrate with existing models:

```mermaid
flowchart TD
    subgraph "Integration Methods"
        A["TensorFlow Model"] --> B{"Integration Method"}
        
        B -->|"Method 1: Direct Use"| C["Create ConfigurableOps\nwith parameterization"]
        C --> D["Replace tf.layers.conv2d with\nconfigurable_ops.conv2d"]
        
        B -->|"Method 2: Keras Layers"| E["Create ConfigurableConv2D\nwith parameterization"]
        E --> F["Replace keras.layers.Conv2D\nwith ConfigurableConv2D"]
        
        B -->|"Method 3: Module Hijacking"| G["Call hijack_keras_module() or\nhijack_module_functions()"]
        G --> H["Original module functions are\nreplaced with configurable versions"]
        
        D --> I["Run model with configurable ops"]
        F --> I
        H --> I
        
        I --> J["Extract constructed_ops\nfor analysis"]
    end
```

Sources: [morph_net/tools/configurable_ops.py:431-530](), [morph_net/tools/configurable_ops.py:905-978]()

### Direct Use with TensorFlow Ops

The most straightforward approach is to create a `ConfigurableOps` instance and use its methods directly in place of TensorFlow operations:

```python
# Create a ConfigurableOps instance with a parameterization
ops = ConfigurableOps(parameterization)

# Use configurable operations instead of TensorFlow operations
net = ops.conv2d(inputs, num_outputs=64, kernel_size=3, scope='conv1')
net = ops.fully_connected(net, num_outputs=128, scope='fc')
```

This method works well for new models or when you have full control over the model definition.

Sources: [morph_net/tools/configurable_ops.py:543-888]()

### Using Configurable Keras Layers

For Keras-based models, you can use the configurable Keras layers directly:

```python
# Create configurable layers with a parameterization
conv = ConfigurableConv2D(parameterization=parameterization, filters=64, kernel_size=3)
dense = ConfigurableDense(parameterization=parameterization, units=128)

# Build model using configurable layers
x = conv(inputs)
x = dense(x)
```

This method is ideal for Keras Sequential or Functional API models.

Sources: [morph_net/tools/configurable_ops.py:194-379]()

### Hijacking Existing Modules

For existing models that you can't modify directly, Configurable Ops provides functions to "hijack" modules, replacing their standard operations with configurable versions:

```python
# Hijack a module's Keras layers
constructed_ops, original_layers = hijack_keras_module(parameterization, module)

# The module now uses configurable operations
outputs = module.build_model(inputs)

# Optionally restore original functions
recover_module_functions(original_layers, module)
```

This method is particularly useful for applying Configurable Ops to pre-existing model libraries like ResNet, Inception, etc.

Sources: [morph_net/tools/configurable_ops.py:431-530](), [morph_net/tools/configurable_ops.py:905-978]()

## Fallback Mechanisms

When an operation is not found in the parameterization dictionary, Configurable Ops provides three fallback options controlled by the `fallback_rule` parameter:

1. **Pass-through** (default): Use the original output dimension provided in the function call
2. **Strict**: Raise an error if an operation is not found in the parameterization
3. **Zero**: Set the output dimension to zero (effectively removing the operation)

These fallback rules allow for different behaviors when working with incomplete parameterizations.

```mermaid
flowchart LR
    subgraph "Fallback Rules"
        A["Operation not in\nparameterization"] --> B{"fallback_rule?"}
        
        B -->|"pass_through"| C["Use original num_outputs"]
        C --> F["Continue execution"]
        
        B -->|"strict"| D["Raise KeyError"]
        D --> G["Execution halts"]
        
        B -->|"zero"| E["Set num_outputs to 0"]
        E --> H["Operation becomes VANISHED"]
        H --> F
    end
```

Sources: [morph_net/tools/configurable_ops.py:131-136](), [morph_net/tools/configurable_ops.py:567-596](), [morph_net/tools/configurable_ops.py:832-842]()

## Advanced Features

### Common Prefix Removal

When working with parameterizations exported from different models or scopes, the `remove_common_prefix` option can be used to ignore outer-level scopes in operation names:

```python
# Original parameterization with common prefix
parameterization = {
    'model/conv1/Conv2D': 64,
    'model/conv2/Conv2D': 32
}

# With remove_common_prefix=True, 'model/' is removed
hijack_keras_module(parameterization, module, remove_common_prefix=True)
```

This feature makes parameterizations more portable between different models.

Sources: [morph_net/tools/configurable_ops.py:466-493]()

### Keep First Channel Alive

The `keep_first_channel_alive` option ensures that all operations have at least one output channel:

```python
# Original parameterization with zero channels
parameterization = {
    'conv1/Conv2D': 0,  # Would completely remove this operation
    'conv2/Conv2D': 32
}

# With keep_first_channel_alive=True, 'conv1/Conv2D' gets 1 channel
hijack_keras_module(parameterization, module, keep_first_channel_alive=True)
```

This is useful when you want to ensure that the network remains connected even when the parameterization would otherwise completely remove some operations.

Sources: [morph_net/tools/configurable_ops.py:495-496]()

## Usage Examples

### Basic Usage with ConfigurableOps

```python
# Create a parameterization that modifies network structure
parameterization = {
    'conv1/Conv2D': 32,      # First conv layer has 32 filters
    'conv2/Conv2D': 0,       # Second conv layer is removed
    'conv3/Conv2D': 64       # Third conv layer has 64 filters
}

# Create a ConfigurableOps instance
ops = ConfigurableOps(parameterization)

# Build network with configurable operations
net = inputs
net_1 = ops.conv2d(net, num_outputs=256, kernel_size=1, scope='conv1')
net_2 = ops.conv2d(net_1, num_outputs=64, kernel_size=3, scope='conv2')
net_3 = ops.conv2d(net_2, num_outputs=128, kernel_size=1, scope='conv3')

# Since conv2 has 0 outputs, net_2 will be VANISHED
# This means net_3 will also be VANISHED
```

In this example, the second convolutional layer is completely removed from the network, and all downstream operations that depend on it will also be effectively removed.

Sources: [morph_net/tools/configurable_ops.py:24-41]()

### Working with Keras Models

```python
# Load parameterization from a file saved by the Structure Exporter
with tf.gfile.Open('parameterization.json', 'r') as f:
    parameterization = json.loads(f.read())

# Hijack the keras.layers module in a model file
import my_keras_model
constructed_ops, original_layers = hijack_keras_module(
    parameterization, my_keras_model.keras.layers)

# Build the model - it will now use the parameterized structure
model = my_keras_model.build_model(input_shape)
outputs = model(inputs)

# Restore original functions when done
recover_module_functions(original_layers, my_keras_model.keras.layers)
```

This approach is particularly useful when working with existing Keras models that you don't want to modify.

Sources: [morph_net/tools/configurable_ops.py:431-530]()

## Integration with MorphNet

Configurable Ops plays a crucial role in the MorphNet framework, particularly in the retraining phase of the structure learning workflow:

```mermaid
flowchart LR
    subgraph "MorphNet Structure Learning Workflow"
        A["Initial Network"] --> B["Apply Network Regularizer"]
        B --> C["Train with Regularization"]
        C --> D["Export Learned Structure\n(Structure Exporter)"]
        D --> E["Create parameterization.json"]
        E --> F["Load parameterization with\nConfigurable Ops"]
        F --> G["Retrain Network with\nLearned Structure"]
        G --> H["Final Optimized Network"]
    end
```

The typical workflow involves:

1. Training a network with MorphNet regularizers to learn an efficient structure
2. Using the Structure Exporter to create a parameterization file
3. Using Configurable Ops with this parameterization to rebuild the network with the learned structure
4. Retraining the reshaped network from scratch

Configurable Ops enables the seamless transition from the structure learning phase to the retraining phase, without requiring manual modification of the network architecture.

Sources: [morph_net/tools/configurable_ops.py:1-41]()

## Summary

Configurable Ops provides a flexible and powerful way to dynamically configure neural network structures. By centralizing the parameterization of network architecture, it enables:

- Easy modification of network structure without changing model code
- Seamless handling of removed operations through the VANISHED sentinel
- Integration with existing models through multiple approaches
- Support for the MorphNet structure learning workflow

These capabilities make Configurable Ops an essential component of the MorphNet framework, enabling efficient neural architecture optimization.

---

# Page: Probabilistic Gating

# Probabilistic Gating

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [morph_net/framework/op_handler_util.py](morph_net/framework/op_handler_util.py)
- [morph_net/probabilistic_gating/BUILD](morph_net/probabilistic_gating/BUILD)
- [morph_net/probabilistic_gating/activation_gating.py](morph_net/probabilistic_gating/activation_gating.py)
- [morph_net/probabilistic_gating/activation_gating_test.py](morph_net/probabilistic_gating/activation_gating_test.py)

</details>



## Purpose and Scope

This document explains the Probabilistic Gating component in MorphNet, which implements stochastic activation gating for neural network structure learning. Probabilistic Gating enables the network to learn which neurons or filters to keep active during training through trainable gating probabilities. This is one of the key regularization methods used in MorphNet for structure learning. For information about other regularization methods, see [Regularization Methods](#2.1).

```mermaid
flowchart LR
    subgraph "MorphNet Structure Learning"
        direction TB
        A["Input Network"] --> B["Apply Probabilistic Gating"]
        B --> C["Training with Regularization"]
        C --> D["Learn Channel Importance"]
        D --> E["Output Pruned Structure"]
    end
    
    subgraph "Probabilistic Gating Details"
        direction TB
        F["LogisticSigmoidGating"] --> G["Sample Gate Values"]
        G --> H["Apply Gates to Activations"]
        H --> I["Backpropagate Through Gates"]
        I --> J["Update Gate Probabilities"]
    end
    
    B --> F
```

Sources: [morph_net/probabilistic_gating/activation_gating.py:1-12]()

## Core Concepts

Probabilistic Gating in MorphNet implements stochastic activation gating using sampling techniques based on the Logistic-Sigmoid reparameterization trick. This approach allows the network to learn which neurons are important during training by associating a trainable probability with each channel.

### Key Features

- **Stochastic Binary Gating**: Channels are either fully on or off based on sampling from learned probabilities
- **Differentiable Approximation**: Uses the Logistic-Sigmoid trick to maintain differentiability
- **Channel-wise Operation**: Gates are applied at the channel level (typically the last dimension)
- **Training/Inference Modes**: Different behavior during training (stochastic) vs. inference (deterministic)
- **Integration with Common Ops**: Can be applied to batch normalization, ReLU, and other operations

Sources: [morph_net/probabilistic_gating/activation_gating.py:1-19]()

## LogisticSigmoidGating

The core implementation is the `LogisticSigmoidGating` Keras layer which provides the gating functionality.

```mermaid
classDiagram
    class LogisticSigmoidGating {
        +axis
        +temperature
        +straight_through
        +log_odds_init
        +soft_mask_for_inference
        +keep_first_channel_alive
        +annealing_rate
        +global_step
        +logits
        +build(activation_shape)
        +call(activation, is_training)
    }
    
    class logistic_sigmoid_gating {
        <<function>>
        +activation
        +axis
        +is_training
        +temperature
        +straight_through
        +log_odds_init
        +soft_mask_for_inference
        +keep_first_channel_alive
        +annealing_rate
        +global_step
        +scope
    }
    
    class _logistic_sigmoid_sample {
        <<function>>
        +logits
        +tau
        +straight_through
    }
    
    LogisticSigmoidGating --> _logistic_sigmoid_sample : "uses"
    logistic_sigmoid_gating --> LogisticSigmoidGating : "instantiates"
```

Sources: [morph_net/probabilistic_gating/activation_gating.py:30-141](), [morph_net/probabilistic_gating/activation_gating.py:144-166](), [morph_net/probabilistic_gating/activation_gating.py:169-230]()

### Implementation Details

The `LogisticSigmoidGating` layer:

1. Creates trainable parameters (logits) that represent the log odds ratio (`log(p/(1-p))`) of keeping each channel active
2. During training, samples from these probabilities to create binary masks
3. Applies these masks to the activations to effectively "turn off" certain channels
4. During inference, can either use deterministic thresholding or soft masks based on configuration

Key parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `axis` | The axis on which to gate (typically channel axis) | 3 |
| `temperature` | Controls the "sharpness" of sampling | 0.001 |
| `straight_through` | Whether to use Straight Through estimator for gradients | False |
| `log_odds_init` | Initial value for log odds | 2.5 (≈92% on) |
| `soft_mask_for_inference` | Whether to use soft mask during inference | True |
| `keep_first_channel_alive` | Whether to always keep first channel active | True |
| `annealing_rate` | Rate for temperature annealing (optional) | None |

Sources: [morph_net/probabilistic_gating/activation_gating.py:43-86]()

### Sampling Mechanism

The core of the probabilistic gating is the sampling mechanism implemented in `_logistic_sigmoid_sample`:

1. Uses a logistic distribution to generate samples
2. Adds these samples to the logits
3. Applies sigmoid function (or hard thresholding if using straight-through)
4. Returns binary or continuous masks based on configuration

```mermaid
flowchart TD
    A["Logits (log odds)"] --> B["Add Logistic Sample"]
    B --> C{"straight_through?"}
    C -->|"Yes"| D["Hard Binary Mask\n(Forward Pass)"]
    C -->|"No"| E["Soft Mask\nσ((logits + sample)/τ)"]
    D --> F["Soft Gradient\n(Backward Pass)"]
    E --> G["Same Gradient\n(Backward Pass)"]
    F --> H["Apply to Activation"]
    G --> H
```

Sources: [morph_net/probabilistic_gating/activation_gating.py:169-230]()

## Integration with Neural Networks

MorphNet provides several utilities to easily add gating to common neural network operations.

### Helper Functions

| Function | Description |
|----------|-------------|
| `gated_batch_norm` | Adds gating to batch normalization operations |
| `gated_relu_activation` | Adds gating to ReLU activation functions |
| `add_gating_to_fn` | General utility to add gating to any TensorFlow function |

Examples of usage:

```python
# Add gating to batch normalization
gated_bn = activation_gating.gated_batch_norm()
gated_activation = gated_bn(activation, is_training=True)

# Add gating to ReLU
gated_relu = activation_gating.gated_relu_activation()
gated_activation = gated_relu(activation, is_training=True)
```

Sources: [morph_net/probabilistic_gating/activation_gating.py:233-307]()

## Usage in MorphNet Framework

Within the MorphNet framework, Probabilistic Gating serves as one of the regularization methods for structure learning. It works by:

1. Adding trainable gate parameters to key operations in the network
2. During training, these gates learn which channels are important
3. After training, channels with low gate probabilities can be pruned
4. The pruned structure can then be used to define a new, more efficient network architecture

```mermaid
flowchart TD
    subgraph "Neural Network"
        Conv1["Conv2D Layer"] --> BN1["BatchNorm"]
        BN1 --> Act1["ReLU"]
        Act1 --> Conv2["Conv2D Layer"]
        Conv2 --> BN2["BatchNorm"]
        BN2 --> Act2["ReLU"]
    end
    
    subgraph "Gated Network"
        GConv1["Conv2D Layer"] --> GBN1["gated_batch_norm()"]
        GBN1 --> GAct1["ReLU"]
        GAct1 --> GConv2["Conv2D Layer"]
        GConv2 --> GBN2["gated_batch_norm()"]
        GBN2 --> GAct2["ReLU"]
    end
    
    Original["Original Network"] --> Gated["Add Probabilistic Gating"]
    Gated --> Train["Train with Regularization"]
    Train --> Extract["Extract Channel Importance\n(gate probabilities)"]
    Extract --> Prune["Prune Low-Probability Channels"]
    Prune --> Retrain["Retrain Pruned Network"]
```

Sources: [morph_net/probabilistic_gating/activation_gating.py:1-12](), [morph_net/probabilistic_gating/activation_gating.py:233-307]()

## Integration with OpRegularizerManager

The Probabilistic Gating mechanism integrates with MorphNet's `OpRegularizerManager` framework. When using Logistic Sigmoid Gating, special handling is provided by the framework:

1. The `op_handler_util.py` detects gating operations with checks like `'GumbelPrefix' in op.type`
2. This allows the regularization framework to properly account for these operations when calculating costs and applying regularization

Sources: [morph_net/framework/op_handler_util.py:34-35]()

## Technical Implementation Notes

### Custom TensorFlow Operations

The `_logistic_sigmoid_sample` function defines a custom TensorFlow operation using `function.Defun` to properly handle both forward and backward passes. This is crucial for maintaining differentiability during training while implementing stochastic binary behavior.

### Temperature Parameter

The `temperature` parameter (tau) controls the sharpness of the sigmoid function during sampling:
- Lower values (closer to 0) make the sigmoid more like a step function
- Higher values make the sigmoid smoother
- The temperature can be annealed during training to gradually increase the discreteness of the gates

### Straight-Through Estimator

When `straight_through=True`, the implementation uses the Straight-Through estimator:
- Forward pass: Uses hard binary thresholding (completely on/off)
- Backward pass: Uses gradients from a differentiable approximation (sigmoid)

This technique allows using truly binary values while still allowing gradient flow during backpropagation.

Sources: [morph_net/probabilistic_gating/activation_gating.py:169-230]()

## Testing and Verification

The `activation_gating_test.py` file contains unit tests that verify the correct behavior of the probabilistic gating mechanisms, including:

1. Testing mask generation with different logit values
2. Verifying the proper graph construction
3. Testing integration with operations like batch normalization
4. Verifying behavior in training vs. inference modes

Sources: [morph_net/probabilistic_gating/activation_gating_test.py:20-115]()

---

# Page: TPU Support

# TPU Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [morph_net/framework/tpu_util.py](morph_net/framework/tpu_util.py)
- [morph_net/framework/tpu_util_test.py](morph_net/framework/tpu_util_test.py)

</details>



This document explains how MorphNet enables Tensor Processing Unit (TPU) compatibility. TPUs require special handling due to their execution model, where intermediate values in a computation graph may not be directly accessible during training. MorphNet's TPU utilities address these challenges by providing mechanisms to transfer and persist tensor values between CPU and TPU execution contexts.

## TPU Execution Challenges

TPUs execute operations in an XLA (Accelerated Linear Algebra) compiled environment, creating challenges for frameworks like MorphNet that need to analyze intermediate tensors. When running on TPUs:

1. Tensor values inside TPU execution contexts are not directly accessible from the CPU
2. Variables behave differently on TPUs than on CPUs
3. Intermediate tensor values may be optimized away during XLA compilation

MorphNet addresses these challenges with dedicated TPU utilities.

```mermaid
flowchart TB
    subgraph "TPU Execution Context"
        tpu_graph["TPU Computation Graph"]
        tpu_variables["TPU Variables"]
        tpu_tensors["Intermediate Tensors"]
    end
    
    subgraph "CPU Execution Context"
        morph_net["MorphNet Analysis Code"]
        cpu_variables["CPU Variables"]
        structure_learning["Structure Learning Logic"]
    end
    
    tpu_graph --> tpu_variables
    tpu_graph --> tpu_tensors
    
    tpu_variables <-.-> |"Variable Access"| cpu_variables
    tpu_tensors <-.-> |"Tensor Persistence"| morph_net
    
    cpu_variables --> structure_learning
    morph_net --> structure_learning
```

Sources: [morph_net/framework/tpu_util.py:1-138]()

## Core TPU Utilities

MorphNet provides several key utilities for TPU compatibility, implemented in the `tpu_util.py` module:

### CPU/TPU Context Management

The module provides utilities to explicitly mark code that needs to run on the CPU:

- `run_on_cpu()`: A context manager that sets a flag indicating CPU execution
- `is_on_cpu()`: A function that returns the current execution context state

```python
# Example usage
with tpu_util.run_on_cpu():
    # Code here will be marked as running on CPU
    tensor = tpu_util.maybe_convert_to_variable(some_tensor)
```

Sources: [morph_net/framework/tpu_util.py:9-28]()

### Variable Access and Conversion

TPU execution changes how variables are accessed. MorphNet provides utilities to handle these differences:

- `get_variable_name()`: Extracts the actual variable name from a `ReadVariableOp`
- `maybe_convert_to_variable()`: Attempts to convert a tensor to its source variable reference

This is particularly important when accessing batch normalization parameters (like gamma) which are critical for MorphNet's regularization.

```mermaid
flowchart LR
    subgraph "TPU Graph"
        tensor_a["Tensor A"]
        read_var_op["ReadVariableOp"]
        identity_op["Identity Op"]
        var_handle["VarHandleOp"]
    end
    
    subgraph "MorphNet Conversion"
        maybe_convert["maybe_convert_to_variable()"]
        get_var_name["get_variable_name()"]
    end
    
    subgraph "CPU Access"
        variable["TF Variable"]
    end
    
    tensor_a --> read_var_op
    read_var_op --> identity_op
    var_handle --> read_var_op
    
    identity_op --> maybe_convert
    maybe_convert --> get_var_name
    get_var_name --> variable
```

Sources: [morph_net/framework/tpu_util.py:31-94](), [morph_net/framework/tpu_util_test.py:27-78]()

### Tensor Value Persistence

A key challenge with TPUs is accessing intermediate tensor values. MorphNet provides utilities to persist these values:

- `write_to_variable()`: Saves a tensor to a variable for later retrieval
- `read_from_variable()`: Retrieves a previously stored tensor value
- `var_store`: A global dictionary mapping tensors to their storage variables

```python
# Example: Persisting an intermediate tensor for later analysis
activation_tensor = some_activation_function(inputs)
persisted_tensor = tpu_util.write_to_variable(activation_tensor)

# Later, possibly in CPU context:
tensor_value = tpu_util.read_from_variable(persisted_tensor)
```

When running on TPU, the persisted value is written to a non-trainable variable that can be accessed later in the CPU context.

Sources: [morph_net/framework/tpu_util.py:97-133](), [morph_net/framework/tpu_util_test.py:80-109]()

## Integration with MorphNet Workflow

The TPU utilities integrate with MorphNet's regularization framework to enable structure learning on TPUs. Here's how they fit into the overall MorphNet workflow:

```mermaid
flowchart TB
    subgraph "TPU Execution"
        network["Neural Network on TPU"]
        gamma["Batch Norm Gamma Parameters"]
        activations["Intermediate Activations"]
    end
    
    subgraph "MorphNet Components"
        op_manager["OpRegularizerManager"]
        network_reg["NetworkRegularizer"]
        structure_exp["StructureExporter"]
    end
    
    subgraph "TPU Utilities"
        var_conversion["maybe_convert_to_variable()"]
        tensor_persistence["write_to_variable() / read_from_variable()"]
        cpu_context["run_on_cpu() Context"]
    end
    
    network --> gamma
    network --> activations
    
    gamma --> var_conversion
    activations --> tensor_persistence
    
    var_conversion --> op_manager
    tensor_persistence --> op_manager
    
    cpu_context --> network_reg
    cpu_context --> structure_exp
    
    op_manager --> network_reg
    network_reg --> structure_exp
```

The TPU utilities ensure that:

1. MorphNet can access model parameters (weights, gamma values) in batch norm layers
2. Intermediate activation values can be persisted for analysis
3. Structure learning components can run in CPU contexts while the model trains on TPU

Sources: [morph_net/framework/tpu_util.py:1-138]()

## Usage Examples

### Accessing Batch Normalization Parameters

One common use case is accessing batch normalization gamma parameters, which are crucial for MorphNet's regularization:

```python
# In TPU context
gamma_tensor = batch_norm_output.op.inputs[1]  # The gamma tensor from batch norm
# Convert to variable reference that works in both contexts
gamma_var = tpu_util.maybe_convert_to_variable(gamma_tensor)
```

### Persisting Activation Values

For analyzing intermediate activations:

```python
# In TPU context 
activation = relu_layer(inputs)
# Persist the activation tensor
persisted_activation = tpu_util.write_to_variable(activation)

# Later, in CPU context:
with tpu_util.run_on_cpu():
    # Access the persisted value
    activation_value = tpu_util.read_from_variable(persisted_activation)
    # Analyze activation patterns
    # ...
```

Sources: [morph_net/framework/tpu_util_test.py:15-78]()

## Limitations and Considerations

When using MorphNet with TPUs, consider these limitations:

1. **Stale Values**: When reading persisted tensors in CPU context, the values may be from a previous iteration (stale)
2. **Memory Usage**: Persisting intermediate values increases memory usage
3. **Variable Types**: Different handling for ResourceVariable vs. VariableV2 types
4. **Performance Impact**: Additional variable assignments may impact performance

## Related Pages

For more information about integrating MorphNet with specific model frameworks:
- For Keras integration, see [Keras Example](#9.2)
- For TF-Slim integration, see [TF-Slim Example](#9.1)
- For regularization methods that work with TPUs, see [Regularization Methods](#2.1)

Sources: [morph_net/framework/tpu_util.py:1-138](), [morph_net/framework/tpu_util_test.py:1-114]()

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/keras/Dockerfile](examples/keras/Dockerfile)
- [examples/keras/README.md](examples/keras/README.md)
- [examples/keras/main.py](examples/keras/main.py)
- [examples/keras/model.py](examples/keras/model.py)
- [examples/keras/test_configs.py](examples/keras/test_configs.py)
- [examples/keras/utils.py](examples/keras/utils.py)
- [examples/slim/BUILD](examples/slim/BUILD)
- [examples/slim/nets/resnet_v1_test.py](examples/slim/nets/resnet_v1_test.py)
- [morph_net/testing/BUILD](morph_net/testing/BUILD)

</details>



This page provides an overview of the example implementations included with MorphNet to help users get started with applying the framework to their own models. We cover two main integration paths: TF-Slim examples for TensorFlow's higher-level Slim API and Keras examples for the Keras API.

For information about the core concepts and regularization methods in MorphNet, see [Core Concepts](#2).

## Overview of MorphNet Examples

MorphNet provides examples for applying network structure learning to models built with two different TensorFlow high-level APIs:

1. **TF-Slim Examples** - For applying MorphNet to models built with the TF-Slim library
2. **Keras Examples** - For applying MorphNet to models built with the Keras API

Both examples demonstrate how to:
- Apply MorphNet regularization to existing models
- Configure different resource constraints (FLOPs, latency, model size)
- Use different regularization methods (Group Lasso, Gamma)
- Export and analyze the learned structure
- Retrain pruned models with the optimized structure

Sources: [examples/slim/BUILD](), [examples/keras/main.py](), [examples/keras/README.md]()

## MorphNet Example Workflow

```mermaid
flowchart TD
    subgraph "TF-Slim and Keras Examples"
        A["Original Pre-trained Model"] --> B["Apply MorphNet Regularizer"]
        B --> C["Train with Regularization"]
        C --> D["Export Learned Structure"]
        D --> E["Create New Model with Learned Structure"]
        E --> F["Train New Model from Scratch"]
    end

    subgraph "Configuration Options"
        R1["Resource Constraint: <br>FLOPs/Latency/Model Size"]
        R2["Regularization Method: <br>Group Lasso/Gamma"]
        R3["Regularization Strength"]
        R4["Threshold"]
    end

    R1 --> B
    R2 --> B
    R3 --> B
    R4 --> B
```

Sources: [examples/keras/model.py:61-69](), [examples/keras/main.py:70-97]()

## TF-Slim Example

The TF-Slim example demonstrates how to apply MorphNet to various image classification models available in the TF-Slim library, such as ResNet, Inception, MobileNet, and VGG.

### Key Components

```mermaid
classDiagram
    class SlimExample {
        train_image_classifier.py
        eval_image_classifier.py
        export_inference_graph.py
        nets_factory.py
        preprocessing_factory.py
    }

    class Models {
        resnet_v1.py
        inception_v3.py
        mobilenet_v1.py
        vgg.py
        ...
    }

    class MorphNetIntegration {
        network_regularizers
        structure_exporter
        cost_calculator
    }

    SlimExample --> Models: uses
    SlimExample --> MorphNetIntegration: integrates with
    Models --> MorphNetIntegration: regularized by
```

Sources: [examples/slim/BUILD:234-254](), [examples/slim/BUILD:750-799]()

### Using TF-Slim Example

The TF-Slim example leverages TensorFlow's Slim framework to define the base models and integrates MorphNet regularizers during the training process. The typical workflow involves:

1. Select a base model from TF-Slim's model zoo
2. Configure MorphNet regularization parameters
3. Train the model with the regularizer
4. Export the learned structure
5. Retrain a new model with the optimized structure

The Slim example provides several scripts for this workflow:
- `train_image_classifier.py` - For training with MorphNet regularization
- `eval_image_classifier.py` - For evaluating model performance
- `export_inference_graph.py` - For exporting the trained model

Sources: [examples/slim/BUILD:750-799]()

## Keras Example

The Keras example demonstrates applying MorphNet to various Keras models, including ResNet, MobileNet, DenseNet, and VGG, to optimize their structure during training.

### Components and Architecture

```mermaid
classDiagram
    class KerasExample {
        main.py
        model.py
        utils.py
    }

    class MorphNetModel {
        initialize_model()
        initialize_morphnet()
        initialize_training_instance()
        train()
        validate()
        export_model_config_with_inputs()
    }

    class BaseModels {
        ResNet50
        MobileNet
        VGG16
        DenseNet121
        ...
    }

    class MorphNetComponents {
        network_regularizers
        structure_exporter
    }

    KerasExample --> MorphNetModel: creates
    MorphNetModel --> BaseModels: uses
    MorphNetModel --> MorphNetComponents: integrates
```

Sources: [examples/keras/model.py:18-23](), [examples/keras/utils.py:16-68]()

### MorphNet Integration in Keras

The Keras example provides a clean interface for applying MorphNet to Keras models through the `MorphNetModel` class, which wraps the base model and adds MorphNet regularization. The regularization can target different resources (FLOPs, latency, model size) using different methods (Group Lasso, Gamma).

#### Key Files:

- `main.py` - Entry point script that handles command-line arguments and training workflow
- `model.py` - Contains the `MorphNetModel` class that integrates MorphNet with Keras models
- `utils.py` - Utility functions for model selection, training, and evaluation

Sources: [examples/keras/model.py](), [examples/keras/main.py](), [examples/keras/utils.py]()

### Using the Keras Example

To use the Keras example, you need to:

1. Select a base model from Keras applications
2. Configure MorphNet parameters:
   - Regularization algorithm (Group Lasso or Gamma)
   - Target cost (FLOPs, Latency, or Model Size)
   - Regularization strength
   - Threshold
3. Run training with MorphNet regularization
4. Export the optimized model structure

#### Example Command:

```
python main.py --base-model-name ResNet50 --morphnet-regularizer-algorithm GroupLasso --morphnet-target-cost FLOPs --morphnet-regularization-multiplier 1000.0
```

The example can be run with various configuration options through command-line arguments:

| Parameter | Description | Options |
|-----------|-------------|---------|
| base-model-name | Base model architecture | ResNet50, MobileNet, VGG16, etc. |
| morphnet-regularizer-algorithm | Regularization method | GroupLasso, Gamma |
| morphnet-target-cost | Resource constraint | FLOPs, Latency, ModelSize |
| morphnet-hardware | Hardware for latency estimates | V100, P100 |
| morphnet-regularizer-threshold | Threshold for pruning | Float value (default: 1e-2) |
| morphnet-regularization-multiplier | Regularization strength | Float value |

Sources: [examples/keras/main.py:19-117](), [examples/keras/README.md:60-111]()

## MorphNet Regularization Flow in Examples

```mermaid
flowchart TD
    subgraph "MorphNet Integration Flow"
        A["Create Network<br>TF-Slim/Keras Model"] --> B["Initialize Network Regularizer"]
        B --> C["Configure Regularization<br>Method and Target"]
        C --> D["Add Regularization Loss<br>to Training Objective"]
        D --> E["Train Model with<br>Regularization"]
        E --> F["Export Learned Structure<br>using StructureExporter"]
    end

    subgraph "Keras Implementation"
        K1["MorphNetModel.initialize_morphnet()"]
        K2["model.train()"]
        K3["model.export_model_config_with_inputs()"]
    end

    K1 -.- B
    K1 -.- C
    K2 -.- D
    K2 -.- E
    K3 -.- F
```

Sources: [examples/keras/model.py:107-182](), [examples/keras/model.py:317-351](), [examples/keras/model.py:388-398]()

## Example Outputs

Both examples export the learned network structure as JSON files that contain information about which neurons or filters should be kept or pruned. The output structure files map operation names to the number of "alive" neurons or filters.

### Example Output Format

```json
{
  "conv1_conv/Conv2D": 13,
  "conv2_block1_0_conv/Conv2D": 64,
  "conv2_block1_1_conv/Conv2D": 25,
  "conv2_block1_2_conv/Conv2D": 4,
  "conv2_block1_3_conv/Conv2D": 64,
  ...
}
```

This output shows the number of filters to keep for each layer in the network after MorphNet optimization.

Sources: [examples/keras/README.md:129-246]()

## Supported Models

The example implementations support a range of model architectures:

### Keras Example

| Model | Supported | Notes |
|-------|-----------|-------|
| ResNet | ✓ | ResNet50, ResNet101, ResNet152, ResNet50V2, ResNet101V2, ResNet152V2 |
| DenseNet | ✓ | DenseNet121, DenseNet169, DenseNet201 |
| MobileNet | ✓ | MobileNet, MobileNetV2 |
| VGG | ✓ | VGG16, VGG19 |
| Xception | ✓ | |
| Inception | ✗ | InceptionResNetV2, InceptionV3 |
| NASNet | ✗ | NASNetLarge, NASNetMobile |

### TF-Slim Example

Supports various models from the TF-Slim library, including:
- ResNet (V1, V2)
- Inception (V1, V2, V3, V4)
- MobileNet
- VGG
- NASNet

Sources: [examples/keras/README.md:329-328](), [examples/slim/BUILD:235-254]()

## Implementation Details

### Keras MorphNetModel Implementation

The `MorphNetModel` class in the Keras example encapsulates the integration between Keras models and MorphNet regularizers. Here's a breakdown of its core functionality:

1. **Initialization**: Creates a Keras model with the specified base architecture
2. **MorphNet Integration**: Adds MorphNet regularization to the model
3. **Training**: Provides methods for training with regularization and exporting results

#### Key Methods:

- `initialize_model()`: Creates the base model and adds necessary output layers
- `initialize_morphnet()`: Sets up the MorphNet regularizer with specified parameters
- `train()`: Trains the model with MorphNet regularization
- `export_model_config_with_inputs()`: Exports the learned structure to a JSON file

Sources: [examples/keras/model.py:82-98](), [examples/keras/model.py:107-182](), [examples/keras/model.py:317-351](), [examples/keras/model.py:388-398]()

### Multi-GPU Training Support

The Keras example includes support for multi-GPU training with a data parallelism approach:

```mermaid
flowchart TD
    subgraph "Multi-GPU Training"
        A["Batch of Training Data"] --> B["Split into N Mini-batches"]
        B --> C1["GPU 1"]
        B --> C2["GPU 2"]
        B --> C3["..."]
        B --> C4["GPU N"]
        C1 --> D["Average Gradients"]
        C2 --> D
        C3 --> D
        C4 --> D
        D --> E["Update Model Parameters"]
    end
```

Sources: [examples/keras/model.py:199-234](), [examples/keras/model.py:236-294]()

## Summary

The MorphNet examples demonstrate how to integrate the framework with both TF-Slim and Keras models to perform neural network structure learning. They provide a complete workflow from applying regularization to training models with the optimized structures.

Key takeaways:
- Examples are provided for both TF-Slim and Keras integration paths
- Various regularization methods and resource constraints can be configured
- The examples export the learned structure for creating optimized models
- Multi-GPU training is supported in the Keras example
- A wide range of model architectures are compatible with MorphNet

To get started with your own models, use the examples as templates and adapt them to your specific requirements.

---

# Page: TF-Slim Example

# TF-Slim Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/slim/BUILD](examples/slim/BUILD)
- [examples/slim/nets/resnet_v1_test.py](examples/slim/nets/resnet_v1_test.py)
- [morph_net/testing/BUILD](morph_net/testing/BUILD)

</details>



## Purpose and Scope

This document explains how to use MorphNet with TensorFlow-Slim (TF-Slim) models to automatically optimize network structures while maintaining performance. TF-Slim is a lightweight library for defining, training, and evaluating neural networks in TensorFlow. The integration allows applying MorphNet's resource-constrained structure learning to popular TF-Slim architectures like ResNet, Inception, MobileNet, and VGG.

For general information about MorphNet's regularization methods, see [Regularization Methods](#2.1). For details about the complete structure learning workflow, see [Structure Learning Workflow](#2.2).

## MorphNet and TF-Slim Integration

TF-Slim provides a collection of pre-defined model architectures that can serve as seed networks for MorphNet optimization. MorphNet analyzes these models' computation graphs and applies regularization to encourage sparsity in specific dimensions, primarily the output channels of convolutional layers.

### Architecture Overview

```mermaid
flowchart TD
    subgraph "TF-Slim Model"
        tfSlim["TF-Slim API"]
        models["Pre-defined Models\n(ResNet, Inception, etc.)"]
        layers["Layers\n(Conv2D, BatchNorm, etc.)"]
    end
    
    subgraph "MorphNet Components"
        networkReg["Network Regularizer"]
        regMethods["Regularization Methods\n(Gamma, Group Lasso)"]
        opRegManager["OpRegularizerManager"]
        opHandlers["Op Handlers"]
        structExp["Structure Exporter"]
    end
    
    subgraph "Workflow"
        train["Train with Regularization"]
        export["Export Structure"]
        retrain["Retrain Optimized Model"]
    end
    
    tfSlim --> models
    models --> layers
    layers --> opRegManager
    opRegManager --> opHandlers
    opHandlers --> networkReg
    networkReg --> regMethods
    regMethods --> train
    train --> export
    export --> structExp
    structExp --> retrain
```

Sources: [examples/slim/BUILD:1-823]()

## Supported TF-Slim Models

The examples/slim directory includes various model architectures that can be used with MorphNet:

| Model Family | Variants | File Location |
|--------------|----------|---------------|
| ResNet | v1, v2 | nets/resnet_v1.py, nets/resnet_v2.py |
| Inception | v1, v2, v3, v4, ResNet-v2 | nets/inception_*.py |
| MobileNet | v1, v2 | nets/mobilenet_v1.py, nets/mobilenet/ |
| VGG | - | nets/vgg.py |
| AlexNet | - | nets/alexnet.py |
| NASNet | - | nets/nasnet/nasnet.py |
| PNASNet | - | nets/nasnet/pnasnet.py |

Sources: [examples/slim/BUILD:234-254](), [examples/slim/BUILD:358-402](), [examples/slim/BUILD:472-509](), [examples/slim/BUILD:544-602](), [examples/slim/BUILD:604-728]()

## MorphNet and TF-Slim Workflow

The workflow for applying MorphNet to TF-Slim models follows the standard MorphNet approach but with TF-Slim-specific model definitions.

```mermaid
sequenceDiagram
    participant Developer
    participant TFSlim as "TF-Slim"
    participant MorphNet
    participant Trainer
    
    Developer->>TFSlim: 1. Define model architecture
    Developer->>MorphNet: 2. Create network regularizer
    Developer->>MorphNet: 3. Add regularization to loss
    Developer->>Trainer: 4. Train model with regularization
    Trainer-->>MorphNet: Structure learning occurs
    Developer->>MorphNet: 5. Export learned structure
    Developer->>TFSlim: 6. Create new model with learned structure
    Developer->>Trainer: 7. Retrain optimized model
```

Sources: [examples/slim/BUILD:750-770](), [examples/slim/BUILD:773-789]()

## Applying MorphNet to a TF-Slim Model

### Step 1: Define Your TF-Slim Model

Use one of the pre-defined architectures from the TF-Slim library. For example, to create a ResNet-v1 model:

```python
with slim.arg_scope(resnet_utils.resnet_arg_scope()):
    logits, end_points = resnet_v1.resnet_v1_50(inputs, num_classes=1000,
                                               is_training=True)
```

### Step 2: Create a Network Regularizer

Choose a regularizer based on your optimization target (FLOPs, model size, latency).

```python
from morph_net.network_regularizers import flop_regularizer

network_regularizer = flop_regularizer.GammaFlopsRegularizer(
    output_boundary=[logits.op],
    gamma_threshold=0.001,
    regularization_strength=1e-9)
```

### Step 3: Add Regularization to the Loss

```python
loss = cross_entropy_loss + network_regularizer.get_regularization_term()
```

### Step 4: Train the Model with Regularization

Use the standard TF-Slim training procedure with the modified loss.

### Step 5: Export the Learned Structure

```python
from morph_net.tools import structure_exporter

structure_exporter = structure_exporter.StructureExporter(
    network_regularizer.op_regularizer_manager)

# Run a session with the structure exporter to capture the learned structure
structure_exporter.populate_tensor_values(sess)
alive_counts = structure_exporter.get_alive_counts()
```

### Step 6: Create a New Model with the Learned Structure

Use the exported structure to define a new TF-Slim model with the optimized channel counts.

### Step 7: Retrain the Optimized Model

Train the new model from scratch using standard TF-Slim training procedures.

Sources: [examples/slim/BUILD:750-770](), [examples/slim/BUILD:773-789]()

## Key Components for TF-Slim Integration

### Integration Points

The main integration points between MorphNet and TF-Slim are:

1. **Model Definition**: TF-Slim models provide the architecture that MorphNet will optimize
2. **Graph Analysis**: MorphNet's `OpRegularizerManager` analyzes the TF-Slim model's computation graph
3. **Regularization Application**: Network regularizers apply sparsity-inducing regularization to model parameters
4. **Structure Export**: After training, the learned structure is exported to create an optimized model

```mermaid
flowchart LR
    subgraph "TF-Slim Layer Operations"
        conv["slim.conv2d"]
        bn["slim.batch_norm"]
        pool["slim.max_pool2d"]
        fc["slim.fully_connected"]
    end
    
    subgraph "MorphNet Op Handlers"
        convHandler["Conv2DOpHandler"]
        bnHandler["BatchNormOpHandler"]
        gmHandler["GroupMergingHandler"]
    end
    
    subgraph "MorphNet Regularization"
        regManager["OpRegularizerManager"]
        flop["FLOPRegularizer"]
        modelSize["ModelSizeRegularizer"]
        latency["LatencyRegularizer"]
    end
    
    conv --> convHandler
    bn --> bnHandler
    convHandler --> regManager
    bnHandler --> regManager
    bnHandler --> gmHandler
    gmHandler --> regManager
    regManager --> flop
    regManager --> modelSize
    regManager --> latency
```

Sources: [morph_net/testing/BUILD:10-41]()

## Best Practices and Considerations

### Best Practices

1. **Start with a pre-trained model**: This can speed up convergence and lead to better results.
2. **Use appropriate regularization strength**: Adjust based on your resource constraints and performance requirements.
3. **Try different regularization targets**: Experiment with FLOPs, model size, and latency regularizers to find the best trade-off.
4. **Retrain from scratch**: For best results, retrain the pruned model from scratch rather than continuing from the regularized model.
5. **Validate on a representative dataset**: Ensure your evaluation captures the model's real-world performance.

### Limitations and Considerations

- MorphNet primarily works with convolutional layers and their associated batch normalization layers.
- Different TF-Slim architectures may require different regularization strengths.
- Some complex operations or custom layers may not be supported by MorphNet's default op handlers.
- When using `GammaFlopsRegularizer` with batch normalization, ensure the batch norm scale parameters are trainable.

## Example Scenario: Optimizing ResNet-50

This example demonstrates how MorphNet can be applied to optimize a TF-Slim ResNet-50 model for reduced FLOPs while maintaining accuracy.

1. Start with TF-Slim's pre-trained ResNet-50 model
2. Apply `GammaFlopsRegularizer` with appropriate regularization strength
3. Train for 10-20 epochs with regularization
4. Export the learned structure
5. Create a new ResNet-50 model with the optimized channel counts
6. Retrain the optimized model from scratch
7. Compare the FLOPs and accuracy of the original and optimized models

Typical results might show a 30-50% reduction in FLOPs with minimal loss in accuracy (less than 1%).

Sources: [examples/slim/nets/resnet_v1_test.py:312-337](), [examples/slim/BUILD:647-668]()

---

# Page: Keras Example

# Keras Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/keras/Dockerfile](examples/keras/Dockerfile)
- [examples/keras/README.md](examples/keras/README.md)
- [examples/keras/main.py](examples/keras/main.py)
- [examples/keras/model.py](examples/keras/model.py)
- [examples/keras/test_configs.py](examples/keras/test_configs.py)
- [examples/keras/utils.py](examples/keras/utils.py)

</details>



## Purpose and Scope

This page documents the Keras integration example for MorphNet, which demonstrates how to use MorphNet to optimize the structure of Keras models during training. The example provides a complete implementation that wraps Keras models with MorphNet functionality, allowing them to be trained with structural regularization to meet resource constraints such as FLOPs, latency, or model size.

For general information about MorphNet's regularization methods, see [Regularization Methods](#2.1). For information about the TF-Slim example, see [TF-Slim Example](#9.1).

## Architecture Overview

The Keras example implements a wrapper class (`MorphNetModel`) that integrates Keras models with MorphNet's regularization framework. This enables MorphNet to analyze and modify the structure of standard Keras models during training.

### Component Diagram

```mermaid
graph TD
    subgraph "Keras Example Components"
        baseModel["Keras Base Model\n(ResNet50, MobileNet, etc.)"]
        morphNetModel["MorphNetModel Class"]
        utils["Utility Functions"]
        trainLoop["Training & Validation Loop"]
        structExp["Structure Exporter"]
    end
    
    subgraph "MorphNet Framework"
        networkReg["Network Regularizers"]
        opRegManager["OpRegularizerManager"]
        regMethods["Regularization Methods"]
    end
    
    baseModel --> morphNetModel
    morphNetModel --> networkReg
    morphNetModel --> structExp
    utils --> morphNetModel
    morphNetModel --> trainLoop
    
    networkReg --> opRegManager
    networkReg --> regMethods
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [examples/keras/model.py:18-43](). [examples/keras/main.py:150-164]().

### MorphNetModel Workflow

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Model as "MorphNetModel"
    participant MorphNet as "MorphNet Framework"
    participant Exporter as "StructureExporter"
    
    Main->>Model: Initialize with base_model
    Model->>Model: initialize_model()
    Model->>Model: initialize_training_instance()
    Model->>Model: initialize_evaluation_instance()
    Model->>MorphNet: initialize_morphnet()
    MorphNet-->>Model: Return network_regularizer, cost
    
    loop For each epoch
        Main->>Model: train(inputs, labels)
        Model->>MorphNet: Apply regularization
        MorphNet-->>Model: Return optimized layers
        Main->>Model: validate(inputs, labels)
        Main->>Model: export_model_config_with_inputs(inputs)
        Model->>Exporter: Save learned structure
    end
```

Sources: [examples/keras/main.py:179-193](). [examples/keras/model.py:317-351]().

## MorphNetModel Implementation

The `MorphNetModel` class is the central component that wraps a Keras model and adds MorphNet functionality.

### Key Features of MorphNetModel

- Supports various Keras application models (ResNet, MobileNet, VGG, etc.)
- Integrates with MorphNet network regularizers (FLOP, Latency, Model Size)
- Supports different regularization algorithms (GroupLasso, Gamma)
- Implements multi-GPU training
- Provides methods for exporting the learned model structure

### Class Structure

```mermaid
classDiagram
    class MorphNetModel {
        +__init__(base_model, num_classes, ...)
        +initialize_model(input_tensor)
        +initialize_morphnet(input_boundary, output_boundary, ...)
        +initialize_loss(logits, labels)
        +initialize_training_instance()
        +initialize_evaluation_instance()
        +train(inputs, labels)
        +validate(inputs, labels)
        +test(inputs)
        +export_model_config_with_inputs(inputs)
        +get_model_cost(inputs)
        +set_morphnet_regularization_strength(strength)
    }
```

Sources: [examples/keras/model.py:18-443]().

### Initialization Process

The initialization of `MorphNetModel` involves several key steps:

1. Creating the Keras model
2. Setting up MorphNet regularization components
3. Initializing training and evaluation operations
4. Setting up TensorBoard logging

```mermaid
graph TD
    init["__init__()"] --> initModel["initialize_model()"]
    initModel --> initTrain["initialize_training_instance()"]
    initTrain --> initMorphNet["initialize_morphnet()"]
    initTrain --> initLoss["initialize_loss()"]
    initTrain --> avgGrad["average_gradients()"]
    initTrain --> initEval["initialize_evaluation_instance()"]
    
    subgraph "MorphNet Integration"
        initMorphNet --> regFLOP["Create FLOP Regularizer"]
        initMorphNet --> regLatency["Create Latency Regularizer"]
        initMorphNet --> regModelSize["Create Model Size Regularizer"]
        initMorphNet --> createExporter["Create Structure Exporter"]
    end
```

Sources: [examples/keras/model.py:18-81](). [examples/keras/model.py:107-182]().

## Usage and Workflow

### Setting Up a MorphNet Training Job

The main script (`main.py`) demonstrates how to:

1. Set up command-line arguments for configuring MorphNet
2. Load a dataset (CIFAR-10 in this example)
3. Select a base model 
4. Initialize the MorphNetModel
5. Configure the regularization strength
6. Train and validate the model
7. Export the optimized structure

Sources: [examples/keras/main.py:18-208]().

### Example Command

```
python main.py --base-model-name ResNet50 --morphnet-regularizer-algorithm GroupLasso --morphnet-target-cost FLOPs --num-cuda-device 4 --batch-size 1024
```

Sources: [examples/keras/README.md:114-121]().

### Training Process

During training, the example:

1. Applies MorphNet regularization to the model
2. Trains the model with the combined loss (original loss + regularization loss)
3. Periodically exports the model structure
4. Logs regularization loss and target cost to TensorBoard

Sources: [examples/keras/main.py:179-193](). [examples/keras/model.py:317-351]().

### Model Structure Export

The example exports the learned model structure to JSON files, which show the number of surviving filters/channels in each layer after MorphNet regularization is applied.

Sources: [examples/keras/model.py:388-398](). [examples/keras/README.md:127-246]().

## Supported Models and Configuration

### Supported Base Models

The example supports various models from Keras applications:

| Model Type | Supported Models |
|------------|------------------|
| ResNet     | ResNet50, ResNet101, ResNet152, ResNet50V2, ResNet101V2, ResNet152V2 |
| DenseNet   | DenseNet121, DenseNet169, DenseNet201 |
| MobileNet  | MobileNet, MobileNetV2 |
| VGG        | VGG16, VGG19 |
| Xception   | Xception |
| Inception  | InceptionV3, InceptionResNetV2 (Not fully supported) |
| NASNet     | NASNetLarge, NASNetMobile (Not fully supported) |

Sources: [examples/keras/utils.py:17-68](). [examples/keras/README.md:317-328]().

### MorphNet Configuration Options

The example supports various MorphNet configuration options:

| Configuration Type | Available Options |
|--------------------|-------------------|
| Regularizer Algorithm | GroupLasso, Gamma |
| Target Cost | FLOPs, Latency, ModelSize |
| Hardware (for Latency) | V100, P100 |

Sources: [examples/keras/main.py:45-47](). [examples/keras/model.py:121-172]().

## Implementation Details

### MorphNet Regularization Integration

The `initialize_morphnet` method demonstrates how to integrate MorphNet regularizers into a Keras model:

```mermaid
graph TD
    subgraph "initialize_morphnet()"
        checkAlgo["Check regularizer algorithm"]
        checkCost["Check target cost"]
        createReg["Create appropriate regularizer"]
        createLoss["Create regularization loss"]
        createExp["Create structure exporter"]
        getCost["Get cost metric"]
    end
    
    checkAlgo --> |"GroupLasso"| groupLasso["Group Lasso Options"]
    checkAlgo --> |"Gamma"| gamma["Gamma Options"]
    
    groupLasso --> |"FLOPs"| gfr["GroupLassoFlopsRegularizer"]
    groupLasso --> |"Latency"| glr["GroupLassoLatencyRegularizer"]
    groupLasso --> |"ModelSize"| gmsr["GroupLassoModelSizeRegularizer"]
    
    gamma --> |"FLOPs"| gfr2["GammaFlopsRegularizer"]
    gamma --> |"Latency"| glr2["GammaLatencyRegularizer"]
    gamma --> |"ModelSize"| gmsr2["GammaModelSizeRegularizer"]
    
    gfr --> createLoss
    glr --> createLoss
    gmsr --> createLoss
    gfr2 --> createLoss
    glr2 --> createLoss
    gmsr2 --> createLoss
    
    createLoss --> createExp
    createExp --> getCost
```

Sources: [examples/keras/model.py:107-182]().

### Multi-GPU Training Support

The example supports multi-GPU training through a custom implementation that:

1. Distributes the model across multiple GPUs
2. Computes gradients on each GPU
3. Averages the gradients across GPUs
4. Applies the averaged gradients to update the model parameters

Sources: [examples/keras/model.py:199-234](). [examples/keras/model.py:236-294]().

## Testing and Evaluation

The example includes a test script (`test_configs.py`) that:

1. Tests different combinations of base models and MorphNet configurations
2. Records which combinations are successful
3. Provides a way to verify compatibility across the model zoo

Sources: [examples/keras/test_configs.py:1-115]().