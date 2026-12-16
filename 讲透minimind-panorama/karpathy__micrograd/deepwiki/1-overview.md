<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/micrograd · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



MicroGrad is a tiny autograd engine and neural network library designed for educational purposes. This document provides a high-level overview of the system's architecture, components, and functionality.

For detailed information about the automatic differentiation engine, see [Autograd Engine](#2).
For information about the neural network implementation, see [Neural Network Library](#3).

## Purpose and Scope

MicroGrad serves as an educational tool to understand:

1. How automatic differentiation works through a dynamically built computational graph
2. How backpropagation computes gradients through reverse-mode autodiff
3. How neural networks can be implemented on top of an autograd engine

The system operates exclusively on scalar values (decomposing operations into individual scalar computations), yet supports building and training multi-layer neural networks for tasks like binary classification.

Sources: [README.md:6-6]()

## System Architecture

MicroGrad is organized into two primary modules with supporting visualization tools:

### Core System Components

```mermaid
graph TD
    subgraph "MicroGrad System"
        Engine["micrograd.engine<br>Autograd Engine"]
        NN["micrograd.nn<br>Neural Network Library"]
        Viz["Visualization Tools<br>(draw_dot)"]
        Demo["Demo Applications"]
    end
    
    Engine -->|"provides foundation for"| NN
    Engine -->|"visualized by"| Viz
    NN -->|"used in"| Demo
    Viz -->|"used in"| Demo
    
    subgraph "Core Components"
        Value["engine.Value<br>Scalar with autograd"]
        Module["nn.Module<br>Base neural network class"]
        Neuron["nn.Neuron<br>Single neural unit"]
        Layer["nn.Layer<br>Collection of neurons"]
        MLP["nn.MLP<br>Multi-layer perceptron"]
    end
    
    Engine -.->|"contains"| Value
    NN -.->|"contains"| Module
    NN -.->|"contains"| Neuron
    NN -.->|"contains"| Layer
    NN -.->|"contains"| MLP
```

Sources: [README.md:6-6]()

## Key Components

### 1. Autograd Engine (`micrograd.engine`)

The core of MicroGrad is the `Value` class in `engine.py`, which:
- Wraps scalar values and tracks computation history
- Automatically builds a computational DAG during operations
- Implements backpropagation for computing gradients
- Supports operations like addition, multiplication, power, and ReLU activation

Sources: [README.md:19-37]()

### 2. Neural Network Library (`micrograd.nn`)

Built on top of the autograd engine, the neural network library provides:
- A `Module` base class for all neural network components
- `Neuron` class implementing a single neural unit with weights, bias, and activation
- `Layer` class representing a collection of neurons
- `MLP` (Multi-Layer Perceptron) class for building complete neural networks

Sources: [README.md:39-43](), [README.md:50-55]()

### 3. Visualization Tools

MicroGrad includes tools for visualizing the computational graph:
- Functions to trace through all nodes in the graph
- `draw_dot` function to render computation graphs using graphviz
- Helpful for understanding how gradients flow during backpropagation

Sources: [README.md:45-57]()

## Computational Graph and Automatic Differentiation

```mermaid
graph LR
    V1["Value(-4.0)"]
    V2["Value(2.0)"]
    Add["+ Operation"]
    Mul["* Operation"]
    Pow["** Operation"]
    ReLU["ReLU Operation"]
    Result["Result Value"]
    
    V1 --> Add
    V2 --> Add
    Add --> Result
    
    V1 --> Mul
    V2 --> Mul
    Mul --> Result
    
    V2 --> Pow
    Pow --> Result
    
    Result --> ReLU
    ReLU --> Result
    
    subgraph "Backward Pass"
        Result -->|"backward()"| GradFlow["Gradient Computation"]
        GradFlow -->|"dg/da"| V1Grad["a.grad"]
        GradFlow -->|"dg/db"| V2Grad["b.grad"]
    end
```

Sources: [README.md:15-37]()

## Workflow

The typical workflow for using MicroGrad involves:

```mermaid
sequenceDiagram
    participant User
    participant Value as "engine.Value"
    participant Model as "nn.MLP"
    participant Loss as "Loss Function"
    participant Viz as "draw_dot()"
    
    User->>Value: Create input values
    User->>Model: Create neural network
    User->>Model: Forward pass (model(x))
    Model->>Value: Track operations in DAG
    Value-->>Model: Return output values
    Model-->>User: Return predictions
    User->>Loss: Calculate loss
    Loss->>Value: Build computation graph
    User->>Value: Compute gradients (loss.backward())
    Value-->>Model: Update parameter gradients
    User->>Model: Update parameters (SGD)
    User->>Viz: Visualize computation graph
    Viz-->>User: Show graph structure
```

Sources: [README.md:15-37](), [README.md:39-43](), [README.md:45-57]()

## Example Usage

### Creating Computational Graphs

MicroGrad supports creating computational graphs through operations on `Value` objects:

```python
from micrograd.engine import Value

a = Value(-4.0)
b = Value(2.0)
c = a + b
d = a * b + b**3
# More operations
g.backward()  # Compute gradients
```

### Building Neural Networks

```python
from micrograd import nn
model = nn.MLP(2, [16, 16, 1])  # 2 inputs, 2 hidden layers, 1 output
# Train model with data
```

Sources: [README.md:15-37](), [README.md:39-43]()

## Repository Structure

| File | Description |
|------|-------------|
| `micrograd/engine.py` | Core autograd engine with the `Value` class |
| `micrograd/nn.py` | Neural network library built on top of the autograd engine |
| `demo.ipynb` | Jupyter notebook demonstrating neural network training |
| `trace_graph.ipynb` | Jupyter notebook for visualizing computation graphs |
| `test_*.py` | Unit tests verifying correctness against PyTorch |

Sources: [README.md:6-65]()

---

