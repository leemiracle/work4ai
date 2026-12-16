<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/micrograd · page 3 Neural Network Library · fetched 2026-11-26 -->

# Neural Network Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [micrograd/nn.py](micrograd/nn.py)

</details>



## Purpose and Scope

This document covers the neural network library implemented in `micrograd/nn.py`, which provides a minimal but complete framework for building and training neural networks. This library is built on top of the autograd engine (see [Autograd Engine](#2)) and provides a PyTorch-like API with approximately 50 lines of code.

The neural network library consists of four main classes:
- `Module`: Base class for all neural network components
- `Neuron`: Implements a single neuron with weights, bias, and activation
- `Layer`: Collection of neurons acting on the same input
- `MLP` (Multi-Layer Perceptron): Neural network composed of multiple layers

For details on the underlying automatic differentiation implementation, see [Value Class](#2.1) and [Backpropagation](#2.2).

## Architecture Overview

The neural network library provides a hierarchical structure of components that build upon each other:

```mermaid
classDiagram
    class "Module" {
        +zero_grad()
        +parameters()
    }
    class "Neuron" {
        +w
        +b
        +nonlin
        +__call__(x)
        +parameters()
    }
    class "Layer" {
        +neurons
        +__call__(x)
        +parameters()
    }
    class "MLP" {
        +layers
        +__call__(x)
        +parameters()
    }
    
    Module <|-- Neuron
    Module <|-- Layer
    Module <|-- MLP
    
    Neuron --o Layer : contains
    Layer --o MLP : contains
```

The diagram shows inheritance relationships (solid lines) and composition relationships (dotted lines). All neural network components inherit from the `Module` base class, and higher-level components are composed of lower-level ones.

Sources: [micrograd/nn.py:4-60]()

## Module Base Class

The `Module` class serves as the base class for all neural network components. It provides two essential methods:

1. `zero_grad()`: Resets gradients of all parameters to zero (used before backpropagation)
2. `parameters()`: Returns a list of all learnable parameters (Value objects)

```python
def zero_grad(self):
    for p in self.parameters():
        p.grad = 0

def parameters(self):
    return []
```

This pattern enables consistent parameter management and gradient zeroing across all types of neural network components.

Sources: [micrograd/nn.py:4-11]()

## Neuron Implementation

The `Neuron` class represents a single artificial neuron, the fundamental building block of neural networks.

### Structure and Initialization

```mermaid
flowchart LR
    subgraph "Neuron"
        X[["x1, x2, ..., xn"]] --> Weights[["w1, w2, ..., wn"]]
        Weights --> Sum(("∑"))
        Bias[["b"]] --> Sum
        Sum --> Act["Activation<br>(ReLU or Identity)"]
        Act --> Output[["Output"]]
    end
```

A neuron takes multiple inputs, applies weights to them, adds a bias, and optionally applies a non-linear activation function (ReLU).

Key attributes:
- `w`: List of weight values (randomly initialized)
- `b`: Bias value (initialized to 0)
- `nonlin`: Boolean flag indicating whether to apply ReLU activation

Sources: [micrograd/nn.py:13-19]()

### Forward Pass

The forward pass is implemented in the `__call__` method:

```python
def __call__(self, x):
    act = sum((wi*xi for wi,xi in zip(self.w, x)), self.b)
    return act.relu() if self.nonlin else act
```

This computes the weighted sum of inputs plus bias, then optionally applies the ReLU activation function.

Sources: [micrograd/nn.py:20-22]()

## Layer Implementation

A `Layer` composes multiple neurons that operate in parallel on the same input.

```mermaid
flowchart TD
    Input[["Input [x1, x2, ..., xn]"]] --> N1["Neuron 1"]
    Input --> N2["Neuron 2"]
    Input --> ND["..."]
    Input --> NM["Neuron m"]
    
    N1 --> O1[["Output 1"]]
    N2 --> O2[["Output 2"]]
    ND --> OD[["..."]]
    NM --> OM[["Output m"]]
    
    O1 --> Output[["Layer Output<br>[o1, o2, ..., om]"]]
    O2 --> Output
    OD --> Output
    OM --> Output
```

### Initialization and Structure

The `Layer` class initializes multiple neurons with the same input size:

```python
def __init__(self, nin, nout, **kwargs):
    self.neurons = [Neuron(nin, **kwargs) for _ in range(nout)]
```

- `nin`: Number of inputs to each neuron
- `nout`: Number of neurons in the layer
- `**kwargs`: Additional arguments passed to each neuron (e.g., `nonlin`)

Sources: [micrograd/nn.py:30-33]()

### Forward Pass

When called, a layer passes the input to each neuron and collects their outputs:

```python
def __call__(self, x):
    out = [n(x) for n in self.neurons]
    return out[0] if len(out) == 1 else out
```

If the layer has only one neuron, it returns a single output value; otherwise, it returns a list of outputs.

Sources: [micrograd/nn.py:35-37]()

## MLP (Multi-Layer Perceptron)

The `MLP` class implements a multi-layer neural network by composing multiple layers sequentially.

```mermaid
flowchart LR
    Input[["Input"]] --> L1["Layer 1<br>(with ReLU)"]
    L1 --> L2["Layer 2<br>(with ReLU)"]
    L2 --> LN["...<br>More layers"]
    LN --> LO["Output Layer<br>(without ReLU)"]
    LO --> Output[["Output"]]
```

### Initialization and Structure

The MLP is initialized with an input size and a list of output sizes for each layer:

```python
def __init__(self, nin, nouts):
    sz = [nin] + nouts
    self.layers = [Layer(sz[i], sz[i+1], nonlin=i!=len(nouts)-1) for i in range(len(nouts))]
```

- `nin`: Number of inputs to the first layer
- `nouts`: List of output sizes for each layer
- Note that all layers except the last one use ReLU activation (`nonlin=i!=len(nouts)-1`)

Sources: [micrograd/nn.py:45-49]()

### Forward Pass

The forward pass sequentially processes the input through each layer:

```python
def __call__(self, x):
    for layer in self.layers:
        x = layer(x)
    return x
```

Each layer's output becomes the input to the next layer.

Sources: [micrograd/nn.py:51-54]()

## Parameter Management

Each component provides a `parameters()` method that returns all learnable parameters:

```mermaid
flowchart TD
    subgraph "Parameter Collection"
        MLP_params["MLP.parameters()"] --> Layer_params["Layer.parameters()"]
        Layer_params --> Neuron_params["Neuron.parameters()"]
        Neuron_params --> Values["Value objects<br>(weights and biases)"]
    end
```

- `Neuron.parameters()`: Returns weights and bias of the neuron
- `Layer.parameters()`: Collects parameters from all neurons in the layer
- `MLP.parameters()`: Collects parameters from all layers

This parameter collection mechanism enables:
1. Gradient zeroing before backpropagation
2. Parameter updates during optimization
3. Easy access to all learnable parameters for serialization or analysis

Sources: [micrograd/nn.py:24-25](), [micrograd/nn.py:39-40](), [micrograd/nn.py:56-57]()

## Usage Example

Here's how the components work together to create and use a neural network:

```mermaid
sequenceDiagram
    participant App as Application
    participant MLP as MLP Model
    participant Layer as Layers
    participant Neuron as Neurons
    participant Value as Value Objects
    
    App->>MLP: Create MLP(nin=2, nouts=[16, 16, 1])
    MLP->>Layer: Create layers
    Layer->>Neuron: Create neurons
    Neuron->>Value: Initialize weights & bias
    
    App->>MLP: Forward pass: mlp([x1, x2])
    MLP->>Layer: Process through layers
    Layer->>Neuron: Process through neurons
    Neuron->>Value: Perform operations (*, +, ReLU)
    Value-->>Neuron: Return result
    Neuron-->>Layer: Return neuron output
    Layer-->>MLP: Return layer output
    MLP-->>App: Return final prediction
    
    App->>Value: Compute loss & call backward()
    Value->>Value: Backpropagate gradients
    App->>MLP: zero_grad()
    MLP->>Layer: zero_grad()
    Layer->>Neuron: zero_grad()
    Neuron->>Value: Set grad=0
    
    App->>MLP: Update parameters (SGD)
```

This workflow illustrates the complete process of:
1. Creating a neural network
2. Performing a forward pass
3. Computing gradients via backpropagation
4. Zeroing gradients
5. Updating parameters

For a complete example of training a neural network, see [Training a Neural Network](#5.1).

Sources: [micrograd/nn.py:4-60](), [README.md:39-43]()

## Relationship to Value Class

The neural network library relies on the `Value` class from the autograd engine for:

1. **Parameter Storage**: Weights and biases are stored as `Value` objects
2. **Forward Computation**: Mathematical operations use Value's overloaded operators
3. **Gradient Computation**: Backpropagation is handled by Value's backward method
4. **Computational Graph**: Operations on Value objects build the computational graph

This design allows the neural network to focus on its architecture while leveraging the automatic differentiation capabilities of the Value class.

Sources: [micrograd/nn.py:2](), [micrograd/nn.py:16-17]()

---

