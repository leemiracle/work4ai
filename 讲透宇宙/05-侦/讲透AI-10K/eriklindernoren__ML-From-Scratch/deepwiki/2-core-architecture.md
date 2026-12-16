<!-- source: DeepWiki mcp.deepwiki.com · repo eriklindernoren/ML-From-Scratch · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mlfromscratch/deep_learning/loss_functions.py](mlfromscratch/deep_learning/loss_functions.py)
- [mlfromscratch/deep_learning/neural_network.py](mlfromscratch/deep_learning/neural_network.py)
- [mlfromscratch/examples/perceptron.py](mlfromscratch/examples/perceptron.py)

</details>



This page describes the high-level design and architecture of the ML-From-Scratch library, including how different components interact to create a coherent system. For details about specific algorithm implementations, see the respective pages for [Supervised Learning](#3), [Unsupervised Learning](#4), and [Reinforcement Learning](#5).

## Overview

ML-From-Scratch is designed with a focus on transparency and education rather than computational efficiency. The architecture follows key principles:

1. **Modularity**: Each algorithm is implemented independently
2. **Educational Clarity**: Implementations prioritize readability over optimization
3. **Consistent API**: Most algorithms follow a scikit-learn-like interface with `fit()` and `predict()` methods
4. **Structured Organization**: The codebase is organized by machine learning paradigms

Sources: [README.md:3-7]()

## Repository Organization

The repository is structured according to machine learning paradigms:

```mermaid
graph TD
    A["ML-From-Scratch"] --> B["supervised_learning"]
    A --> C["unsupervised_learning"]
    A --> D["reinforcement_learning"]
    A --> E["deep_learning"]
    A --> F["utils"]
    A --> G["examples"]
    
    B --> B1["Regression Models"]
    B --> B2["Classification Models"]
    B --> B3["Ensemble Methods"]
    
    C --> C1["Clustering"]
    C --> C2["Dimensionality Reduction"]
    C --> C3["Association Analysis"]
    C --> C4["Generative Models"]
    
    D --> D1["Deep Q-Network"]
    
    E --> E1["neural_network.py"]
    E --> E2["layers.py"]
    E --> E3["loss_functions.py"]
    E --> E4["activation_functions.py"]
```

Sources: [README.md:269-329]()

## Core Components

The library is built around several core components that interact to implement various machine learning algorithms:

```mermaid
graph LR
    A["NeuralNetwork Class"] --> B["Layers"]
    A --> C["Loss Functions"]
    A --> D["Optimizers"]
    
    E["Algorithm Implementations"] --> A
    E --> F["Utils"]
    
    G["Example Scripts"] --> E
    G --> F
```

Sources: [mlfromscratch/deep_learning/neural_network.py:9-124](), [mlfromscratch/deep_learning/loss_functions.py:6-41]()

### Neural Network Framework

The central component of the library architecture is the `NeuralNetwork` class, which serves as the foundation for deep learning and many other algorithms. This class manages layers, forward/backward propagation, and the training process.

```mermaid
flowchart TD
    A["NeuralNetwork"] --> B["_forward_pass()"]
    A --> C["_backward_pass()"]
    A --> D["add()"]
    A --> E["fit()"]
    A --> F["predict()"]
    
    B --> B1["Layer 1.forward_pass()"]
    B1 --> B2["Layer 2.forward_pass()"]
    B2 --> B3["..."]
    B3 --> B4["Layer n.forward_pass()"]
    
    C --> C1["Layer n.backward_pass()"]
    C1 --> C2["..."]
    C2 --> C3["Layer 2.backward_pass()"]
    C3 --> C4["Layer 1.backward_pass()"]
```

Sources: [mlfromscratch/deep_learning/neural_network.py:9-124]()

Key methods in the `NeuralNetwork` class:
- `add()`: Adds a layer to the network
- `_forward_pass()`: Propagates input data through all layers
- `_backward_pass()`: Propagates gradients backward to update weights
- `train_on_batch()`: Performs a single gradient update on a batch
- `fit()`: Trains the model through multiple epochs
- `predict()`: Generates predictions with the trained model

### Loss Functions

Loss functions measure model performance and provide gradients for optimization:

```mermaid
graph TD
    A["Loss"] --> B["loss()"]
    A --> C["gradient()"]
    A --> D["acc()"]
    
    E["SquareLoss"] --> A
    F["CrossEntropy"] --> A
```

Sources: [mlfromscratch/deep_learning/loss_functions.py:6-41]()

The base `Loss` class defines the interface, and specific implementations like `SquareLoss` (for regression) and `CrossEntropy` (for classification) provide the actual calculations.

### Layers

Layers are the building blocks of neural networks. Each layer implements:
- `forward_pass()`: Transforms input data
- `backward_pass()`: Computes gradients and updates parameters

The library includes various layer types:
- Dense (Fully-Connected)
- Convolutional
- Pooling (Max and Average)
- Recurrent
- Batch Normalization
- Dropout
- Reshape/Flatten

Sources: [README.md:311-324]()

## Data Flow Architecture

The data flow in ML-From-Scratch follows a typical machine learning workflow:

```mermaid
flowchart LR
    A["Data Input"] --> B["Preprocessing"]
    B --> C["Model Initialization"]
    C --> D["Training"]
    D --> E["Evaluation"]
    E --> F["Prediction"]
    
    subgraph "Training Process"
        G["Forward Pass"] --> H["Loss Calculation"]
        H --> I["Backward Pass"]
        I --> J["Parameter Update"]
        J --> G
    end
    
    D --> G
```

Sources: [mlfromscratch/examples/perceptron.py:13-35](), [mlfromscratch/deep_learning/neural_network.py:73-88]()

### Example Data Flow Implementation

The perceptron example demonstrates this flow:
1. Load and preprocess data
2. Initialize the model with hyperparameters
3. Train the model (`fit()`)
4. Make predictions and evaluate performance

## Component Interactions

All components interact in a consistent pattern:

```mermaid
graph TD
    A["Example Script"] --> B["Algorithm Implementation"]
    B --> C["NeuralNetwork"]
    B --> D["Utils"]
    
    C --> E["Layers"]
    C --> F["Loss Functions"]
    C --> G["Optimizers"]
```

Sources: [mlfromscratch/examples/perceptron.py:1-42]()

## Class Structure and Hierarchy

The library follows a consistent class structure that encourages extensibility:

| Component | Base Class | Common Methods | Examples |
|-----------|------------|----------------|----------|
| Algorithms | Varies by type | `fit()`, `predict()` | `Perceptron`, `LinearRegression` |
| Neural Network | `NeuralNetwork` | `add()`, `fit()`, `predict()` | - |
| Layers | Layer (implicit) | `forward_pass()`, `backward_pass()` | `Dense`, `Dropout` |
| Loss Functions | `Loss` | `loss()`, `gradient()` | `SquareLoss`, `CrossEntropy` |

Sources: [mlfromscratch/deep_learning/neural_network.py:9-124](), [mlfromscratch/deep_learning/loss_functions.py:6-41]()

## Design for Extensibility

The modular architecture makes it straightforward to extend the library with new components:

1. **New algorithms**: Implement with consistent API methods (`fit()`, `predict()`)
2. **New layers**: Implement `forward_pass()` and `backward_pass()` methods
3. **New loss functions**: Extend the `Loss` class with specific implementations
4. **New optimizers**: Create new optimizer classes for different update rules

## Example Usage Architecture

The typical usage pattern bridges the library architecture to practical applications:

```mermaid
flowchart TD
    A["Import ML Algorithm"] --> B["Import Utils"]
    A --> C["Load Data"]
    B --> C
    C --> D["Preprocess Data"]
    D --> E["Initialize Model"]
    E --> F["Train Model"]
    F --> G["Make Predictions"]
    G --> H["Evaluate Results"]
    H --> I["Visualize Outcomes"]
```

Sources: [mlfromscratch/examples/perceptron.py:1-42]()

## Summary

The ML-From-Scratch architecture prioritizes educational clarity through:
- Clean separation of concerns across components
- Consistent APIs inspired by scikit-learn
- Transparent implementation of algorithms
- Modular design that makes extensions straightforward

This architecture enables users to understand machine learning algorithms by examining straightforward implementations that highlight the core mathematical and computational principles, rather than optimizing for performance.

Sources: [README.md:3-7](), [mlfromscratch/deep_learning/neural_network.py:9-124]()

---

