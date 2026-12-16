<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/morph-net · page 1 Overview · fetched 2026-11-24 -->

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

