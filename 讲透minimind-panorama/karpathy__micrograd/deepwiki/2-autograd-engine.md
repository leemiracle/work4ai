<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/micrograd · page 2 Autograd Engine · fetched 2026-11-26 -->

# Autograd Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [micrograd/engine.py](micrograd/engine.py)

</details>



## Purpose and Scope

The Autograd Engine is the core component of MicroGrad, providing automatic differentiation capabilities that power the neural network library. This document explains how the engine implements automatic differentiation through the `Value` class, which enables tracking computations and calculating gradients. For information about the neural network components built on top of this engine, see [Neural Network Library](#3).

The Autograd Engine's implementation is extremely minimal (about 100 lines of code) yet powerful enough to support training neural networks. It operates exclusively on scalar values, constructing computational graphs where each mathematical operation becomes a node in a directed acyclic graph (DAG).

Sources: [micrograd/engine.py:1-95](), [README.md:6-6]()

## Core Concept: Automatic Differentiation

Automatic differentiation is a technique for computing derivatives of functions efficiently and with machine precision. MicroGrad implements *reverse-mode autodiff* (also known as backpropagation), which is particularly efficient for functions with many inputs and few outputs, making it ideal for neural networks.

```mermaid
flowchart LR
    subgraph "Forward Pass"
        Input["Input Values"] --> Operations["Mathematical Operations"] --> Output["Output Values"]
    end
    
    subgraph "Backward Pass (Autodiff)"
        OutputGrad["Output Gradients"] --> ChainRule["Apply Chain Rule"] --> InputGrad["Input Gradients"]
    end
    
    Output --> OutputGrad
    InputGrad --> ParameterUpdate["Parameter Updates"]
```

The engine works by:
1. **Building a computational graph** during the forward pass as operations are performed
2. **Tracking relationships** between values through their operations
3. **Computing gradients** during the backward pass by applying the chain rule recursively

Sources: [micrograd/engine.py:2-94](), [README.md:6-6]()

## Value Class

The `Value` class is the fundamental building block of the Autograd Engine, representing a scalar value that tracks its own gradient.

```mermaid
classDiagram
    class Value {
        +data: float
        +grad: float
        -_backward: function
        -_prev: set
        -_op: string
        +__init__(data, _children, _op)
        +__add__(other)
        +__mul__(other)
        +__pow__(other)
        +relu()
        +backward()
        +other operations...
    }
```

### Key Attributes

- `data`: Stores the actual scalar value
- `grad`: Stores the gradient of the output with respect to this value (initialized to 0)
- `_backward`: A function that computes this value's contribution to its children's gradients
- `_prev`: A set containing the value's dependencies (parent nodes in the computational graph)
- `_op`: A string describing the operation that produced this value (used for visualization)

### Core Methods

- `__init__`: Initializes a Value with data and optional children and operation name
- `backward()`: Performs backpropagation to compute gradients throughout the graph
- Operation methods (`__add__`, `__mul__`, etc.): Define how values interact and construct the computational graph

Sources: [micrograd/engine.py:2-12](), [micrograd/engine.py:93-94]()

## Computational Graph Construction

When operations are performed on `Value` objects, MicroGrad automatically constructs a computational graph by creating new `Value` objects that track their relationship to their operands.

```mermaid
flowchart TD
    subgraph "Computational Graph Construction"
        A["Value(data=a)"] 
        B["Value(data=b)"]
        C["Value(data=a+b, _op='+')"]
        D["Value(data=a*b, _op='*')"]
        E["Value(data=relu(a), _op='ReLU')"]
        
        A --> C
        B --> C
        A --> D
        B --> D
        A --> E
    end
```

### Operation Implementation Pattern

Each operation follows a consistent pattern:

1. Create a new `Value` object with:
   - The result of the operation as `data`
   - The operands as `_children`
   - An operation identifier as `_op`
   
2. Define a `_backward` function that implements the local gradient computation (applying the chain rule for that specific operation)

3. Return the new `Value` object

For example, in the `__add__` method:

```python
def __add__(self, other):
    other = other if isinstance(other, Value) else Value(other)
    out = Value(self.data + other.data, (self, other), '+')
    
    def _backward():
        self.grad += out.grad
        other.grad += out.grad
    out._backward = _backward
    
    return out
```

Sources: [micrograd/engine.py:13-22](), [micrograd/engine.py:24-33](), [micrograd/engine.py:35-43](), [micrograd/engine.py:45-52]()

## Supported Operations

The Autograd Engine supports several basic operations that are sufficient to build neural networks:

| Operation | Method | Implementation | Gradient Computation |
|-----------|--------|---------------|---------------------|
| Addition | `__add__`, `__radd__` | `self.data + other.data` | `self.grad += out.grad`, `other.grad += out.grad` |
| Multiplication | `__mul__`, `__rmul__` | `self.data * other.data` | `self.grad += other.data * out.grad`, `other.grad += self.data * out.grad` |
| Power | `__pow__` | `self.data ** other` | `self.grad += (other * self.data**(other-1)) * out.grad` |
| Negation | `__neg__` | `self * -1` | (via multiplication) |
| Subtraction | `__sub__`, `__rsub__` | `self + (-other)` | (via addition and negation) |
| Division | `__truediv__`, `__rtruediv__` | `self * other**-1` | (via multiplication and power) |
| ReLU | `relu()` | `0 if self.data < 0 else self.data` | `self.grad += (out.data > 0) * out.grad` |

The implementation elegantly handles scalar operations by automatically converting Python numbers to `Value` objects when they're used with existing `Value` objects.

Sources: [micrograd/engine.py:13-91]()

## Backpropagation

The `backward()` method implements reverse-mode automatic differentiation (backpropagation) through the computation graph. This is done in two main steps:

```mermaid
flowchart TB
    subgraph "Backpropagation Process"
        direction TB
        Build["1. Build Topological Order"] --> Gradients["2. Compute Gradients"]
        
        subgraph "Topological Sorting"
            direction LR
            Visit["Visit nodes"] --> Children["Process children"] --> Append["Append to ordered list"]
        end
        
        subgraph "Gradient Computation"
            direction LR
            InitGrad["Initialize output grad=1"] --> Reverse["Reverse through nodes"] --> Apply["Apply _backward functions"]
        end
    end
    
    Build --> Topological
    Gradients --> Gradient
```

### Topological Sorting

Before computing gradients, the backward method needs to visit nodes in the right order - from outputs to inputs. This is done using a depth-first topological sort:

1. Start from the output value
2. Recursively visit all children (dependencies) of each node
3. Append each node to the topological order list after its children have been visited

### Gradient Computation

After establishing the proper order:

1. Set the gradient of the output to 1.0
2. Process each node in reverse topological order
3. Call each node's `_backward()` function to accumulate gradients to its parents
4. Each parent's gradient gets updated according to the chain rule

This approach ensures that when a node's gradient is computed, the gradients of all its dependent nodes have already been calculated.

Sources: [micrograd/engine.py:54-70]()

## Usage Example

Here's how the Autograd Engine can be used to compute gradients:

```python
from micrograd.engine import Value

# Create Value objects
a = Value(-4.0)
b = Value(2.0)

# Perform operations (builds computation graph)
c = a + b
d = a * b + b**3
e = c - d
f = e**2
g = f / 2.0

# Compute gradients
g.backward()

# Access gradients
print(a.grad)  # Gradient of g with respect to a
print(b.grad)  # Gradient of g with respect to b
```

The result is a completely dynamic computational graph that automatically tracks gradients through arbitrary operations, making it possible to implement and train neural networks with this minimal engine.

```mermaid
flowchart LR
    subgraph "Computation Graph"
        A["Value(-4.0)"] 
        B["Value(2.0)"]
        C["Value(-2.0, _op='+')"]
        D["Value(0.0, _op='*+**')"]
        E["Value(-2.0, _op='-')"]
        F["Value(4.0, _op='**2')"]
        G["Value(2.0, _op='/')"]
        
        A --> C
        B --> C
        A --> D
        B --> D
        C --> E
        D --> E
        E --> F
        F --> G
    end
```

Sources: [micrograd/engine.py:2-94](), [README.md:18-36]()

## Connection to Neural Networks

While the Autograd Engine operates on scalar values, it provides the foundation for building neural networks by:

1. Representing weights and biases as `Value` objects
2. Tracking computational graphs for forward passes
3. Computing gradients for parameter updates during training

The neural network components (covered in [Neural Network Library](#3)) build upon this engine to provide higher-level abstractions for creating and training neural networks.

Sources: [README.md:6-6](), [README.md:39-43]()

---

