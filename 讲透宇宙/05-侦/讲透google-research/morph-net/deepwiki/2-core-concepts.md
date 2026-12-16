<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/morph-net · page 2 Core Concepts · fetched 2026-11-24 -->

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

