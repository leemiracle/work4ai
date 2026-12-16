# Page: Overview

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

# Page: Autograd Engine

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

# Page: Value Class

# Value Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [micrograd/engine.py](micrograd/engine.py)

</details>



The `Value` class is the core component of micrograd's automatic differentiation engine. It represents a scalar value that tracks operations and enables gradient calculation through backpropagation. This document explains the structure, functionality, and implementation details of the `Value` class.

For information about how backpropagation is implemented at a higher level, see [Backpropagation](#2.2).

## Class Overview

The `Value` class encapsulates a scalar value and provides the infrastructure to build a computational graph that tracks all operations performed on it. This enables automatic differentiation through reverse-mode autodiff (backpropagation).

```mermaid
classDiagram
    class Value {
        +data float
        +grad float
        -_prev set
        -_op str
        -_backward function
        +__init__(data, _children, _op)
        +__add__(other)
        +__mul__(other)
        +__pow__(other)
        +relu()
        +backward()
        +__neg__()
        +__radd__(other)
        +__sub__(other)
        +Other arithmetic operations
    }
```

Sources: [micrograd/engine.py:2-94]()

## Attributes and Initialization

The `Value` class has the following attributes:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `data` | float | Stores the actual scalar value |
| `grad` | float | Stores the gradient (derivative) |
| `_prev` | set | Contains reference to the Value objects that created this one |
| `_op` | string | Indicates the operation that created this Value |
| `_backward` | function | Function that computes gradients during backpropagation |

The class is initialized with the following parameters:
- `data`: The scalar value
- `_children`: Optional tuple of Value objects that were used to create this one
- `_op`: Optional string describing the operation that created this Value

```python
def __init__(self, data, _children=(), _op=''):
    self.data = data
    self.grad = 0
    self._backward = lambda: None
    self._prev = set(_children)
    self._op = _op  # the op that produced this node
```

Sources: [micrograd/engine.py:5-11]()

## Supported Operations

The `Value` class implements various operations that enable it to behave like a regular numeric type while building a computational graph.

```mermaid
graph TD
    subgraph MathOps["Mathematical Operations"]
        Add["Addition (a + b)"]
        Mul["Multiplication (a * b)"]
        Pow["Power (a ^ n)"]
        Relu["ReLU (max(0, x))"]
    end
    
    subgraph CodeImpl["Value Class Implementation"]
        AddImpl["__add__(self, other)"]
        MulImpl["__mul__(self, other)"]
        PowImpl["__pow__(self, other)"]
        ReluImpl["relu(self)"]
    end
    
    Add -->|"Implemented by"| AddImpl
    Mul -->|"Implemented by"| MulImpl
    Pow -->|"Implemented by"| PowImpl
    Relu -->|"Implemented by"| ReluImpl
    
    subgraph BackProp["Backpropagation Formulas"]
        AddBack["∂z/∂x = 1, ∂z/∂y = 1"]
        MulBack["∂z/∂x = y, ∂z/∂y = x"]
        PowBack["∂z/∂x = n·x^(n-1)"]
        ReluBack["∂z/∂x = 1 if x > 0 else 0"]
    end
    
    AddImpl -->|"Implements"| AddBack
    MulImpl -->|"Implements"| MulBack
    PowImpl -->|"Implements"| PowBack
    ReluImpl -->|"Implements"| ReluBack
```

Sources: [micrograd/engine.py:13-53](), [micrograd/engine.py:72-91]()

### Key Operations

1. **Addition (`__add__`)**: Adds two Values and creates a new Value with the result.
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

2. **Multiplication (`__mul__`)**: Multiplies two Values and creates a new Value with the result.
   ```python
   def __mul__(self, other):
       other = other if isinstance(other, Value) else Value(other)
       out = Value(self.data * other.data, (self, other), '*')

       def _backward():
           self.grad += other.data * out.grad
           other.grad += self.data * out.grad
       out._backward = _backward

       return out
   ```

3. **Power (`__pow__`)**: Raises a Value to a power and creates a new Value with the result.
   ```python
   def __pow__(self, other):
       assert isinstance(other, (int, float)), "only supporting int/float powers for now"
       out = Value(self.data**other, (self,), f'**{other}')

       def _backward():
           self.grad += (other * self.data**(other-1)) * out.grad
       out._backward = _backward

       return out
   ```

4. **ReLU activation (`relu`)**: Applies the ReLU function and creates a new Value with the result.
   ```python
   def relu(self):
       out = Value(0 if self.data < 0 else self.data, (self,), 'ReLU')

       def _backward():
           self.grad += (out.data > 0) * out.grad
       out._backward = _backward

       return out
   ```

The class also implements several other operations through composition of these basic operations:
- Negation (`__neg__`)
- Subtraction (`__sub__`, `__rsub__`)
- Division (`__truediv__`, `__rtruediv__`)
- Right-side addition and multiplication (`__radd__`, `__rmul__`)

Sources: [micrograd/engine.py:13-91]()

## Building the Computational Graph

As operations are performed on `Value` objects, they automatically build a directed acyclic graph (DAG) that represents the computation history.

```mermaid
graph TD
    A["a = Value(2.0)"] --> C["c = a + b"]
    B["b = Value(3.0)"] --> C
    C --> E["e = c * d"]
    D["d = Value(3.0)"] --> E
    
    subgraph InsideObjects["Inside Value Objects"]
        C1["c._prev = {a, b}"]
        C2["c._op = '+'"]
        C3["c._backward = lambda for +"]
        E1["e._prev = {c, d}"]
        E2["e._op = '*'"]
        E3["e._backward = lambda for *"]
    end
    
    C -.-> C1
    C -.-> C2
    C -.-> C3
    E -.-> E1
    E -.-> E2
    E -.-> E3
```

Each operation:
1. Creates a new `Value` object with the result of the operation
2. Sets `_prev` to reference the operands (parents in the computational graph)
3. Sets `_op` to identify the operation performed
4. Defines a `_backward` function that knows how to propagate gradients back to the operands

This graph structure enables automatic differentiation by providing the necessary information to compute gradients through the chain rule.

Sources: [micrograd/engine.py:5-53]()

## Backpropagation

The `backward()` method implements reverse-mode automatic differentiation to compute gradients of an output with respect to all input variables.

```mermaid
flowchart TD
    A["e.backward()"] --> B["e.grad = 1.0"]
    B --> C["build_topo(e)"]
    C --> D["Reverse traversal"]
    D --> E["v._backward() for each node"]
    
    subgraph BackwardImpl["backward() Implementation"]
        Code1["1. Create empty topo list"]
        Code2["2. Recursively traverse graph"]
        Code3["3. Append nodes in topo order"]
        Code4["4. Set output grad to 1.0"]
        Code5["5. Process nodes in reverse"]
        Code6["6. Call _backward() on each"]
    end
    
    C -.-> Code1
    C -.-> Code2
    C -.-> Code3
    B -.-> Code4
    D -.-> Code5
    E -.-> Code6
```

The `backward()` method:
1. Performs a topological sort of the computation graph to identify the correct order for gradient calculations
2. Sets the gradient of the output node to 1.0
3. Visits each node in reverse topological order
4. Calls each node's `_backward()` function to update gradients of its parent nodes

```python
def backward(self):
    # topological order all of the children in the graph
    topo = []
    visited = set()
    def build_topo(v):
        if v not in visited:
            visited.add(v)
            for child in v._prev:
                build_topo(child)
            topo.append(v)
    build_topo(self)

    # go one variable at a time and apply the chain rule to get its gradient
    self.grad = 1
    for v in reversed(topo):
        v._backward()
```

Sources: [micrograd/engine.py:54-70]()

## Operation Creation and Gradient Flow

When an operation is performed, it sets up the forward computation and defines a custom `_backward()` function for gradient calculation.

```mermaid
graph LR
    V1["a = Value(2.0)"] --> Op["a.__add__(b)"]
    V2["b = Value(3.0)"] --> Op
    Op --> V3["c = Value(5.0)"]
    V3 -->|"Has"| BF["c._backward()"]
    BF -->|"Updates"| G1["a.grad"]
    BF -->|"Updates"| G2["b.grad"]
    
    subgraph AddImpl["__add__ Implementation"]
        Add1["1. Create new Value with a.data + b.data"]
        Add2["2. Store references to parents: (a, b)"]
        Add3["3. Define _backward to update gradients"]
        Add4["4. Return new Value object"]
    end
    
    Op -.-> Add1
    Op -.-> Add2
    BF -.-> Add3
    Op -.-> Add4
```

The backward functions accumulate gradients in the parent nodes according to the chain rule of calculus:
- For addition: parent gradients increase by the gradient of the output
- For multiplication: parent gradients increase by the output gradient times the other parent's value
- For power: parent gradient increases by the output gradient times the derivative of the power function
- For ReLU: parent gradient increases by the output gradient if the input was positive, otherwise by 0

Sources: [micrograd/engine.py:13-53]()

## Usage Example

Here's a simple example demonstrating the use of the `Value` class for forward computation and backward gradient propagation:

```python
from micrograd.engine import Value

a = Value(-4.0)
b = Value(2.0)
c = a + b
d = a * b + b**3
c += c + 1
c += 1 + c + (-a)
d += d * 2 + (b + a).relu()
d += 3 * d + (b - a).relu()
e = c - d
f = e**2
g = f / 2.0
g += 10.0 / f

# Forward pass result
print(f'{g.data:.4f}')  # 24.7041

# Compute gradients
g.backward()

# Backward pass results
print(f'{a.grad:.4f}')  # 138.8338, i.e. dg/da
print(f'{b.grad:.4f}')  # 645.5773, i.e. dg/db
```

Sources: [README.md:18-36]()

## Conclusion

The `Value` class is the foundation of micrograd's automatic differentiation engine. By overloading arithmetic operations and tracking computation history, it enables the construction of computational graphs and efficient gradient calculation through backpropagation.

This design follows the same principles as larger automatic differentiation systems like PyTorch and TensorFlow, but with a minimalist approach focusing on scalar operations for educational clarity.

---

# Page: Backpropagation

# Backpropagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [micrograd/engine.py](micrograd/engine.py)

</details>



This document explains the backpropagation algorithm implemented within micrograd's autograd engine. It details how gradients are computed through the computational graph that is built during forward operations. For information about the `Value` class itself, see [Value Class](#2.1).

## Overview of Backpropagation in micrograd

Backpropagation is the algorithm used to calculate gradients in a computational graph for automatic differentiation. In micrograd, the `backward()` method of the `Value` class implements this algorithm, enabling gradient computation for any arbitrary computation expressed as operations on `Value` objects.

The core principle is to apply the chain rule of calculus recursively through the computational graph, calculating how each parameter influences the final output.

```mermaid
flowchart LR
    subgraph "Backpropagation Process"
        A["Create computational graph<br>(forward pass)"] --> B["Initialize output gradient<br>to 1.0"]
        B --> C["Topologically sort<br>all nodes"]
        C --> D["Traverse sorted nodes<br>in reverse order"]
        D --> E["Apply chain rule<br>at each node"]
        E --> F["Accumulated gradients<br>in .grad attributes"]
    end
```

Sources: [micrograd/engine.py:54-70]()

## Computational Graph and Gradient Flow

When operations are performed on `Value` objects, micrograd automatically constructs a computational graph (directed acyclic graph or DAG). Each node in this graph is a `Value` object, and each edge represents a computational dependency.

### Graph Construction During Forward Pass

During the forward pass, each operation (addition, multiplication, etc.) creates a new `Value` object with:
1. A resulting data value
2. References to its input operands (stored in `_prev`)
3. A custom `_backward` function that defines how to propagate gradients

```mermaid
flowchart TD
    subgraph "Forward Pass Example"
        A["a = Value(2.0)"] --> C["c = a + b"]
        B["b = Value(-4.0)"] --> C
        C --> D["d = c * a"]
        
        A1["a.data = 2.0<br>a.grad = 0<br>a._prev = ()"] -.-> A
        B1["b.data = -4.0<br>b.grad = 0<br>b._prev = ()"] -.-> B
        C1["c.data = -2.0<br>c.grad = 0<br>c._prev = (a, b)<br>c._op = '+'<br>c._backward = ..."] -.-> C
        D1["d.data = -4.0<br>d.grad = 0<br>d._prev = (c, a)<br>d._op = '*'<br>d._backward = ..."] -.-> D
    end
```

Sources: [micrograd/engine.py:13-33]()

### Topological Sorting

For backpropagation to work correctly, nodes must be processed in an order that ensures all dependencies are handled before a node itself. Micrograd implements a depth-first search to build this topological ordering:

```mermaid
flowchart LR
    subgraph "Topological Sorting"
        A["Start at output node"] --> B["DFS traversal to<br>find dependencies"]
        B --> C["Build ordered list<br>(topo array)"]
        C --> D["Reverse list for<br>backward pass order"]
    end
```

The `backward()` method in the `Value` class implements this sorting logic:

Sources: [micrograd/engine.py:56-65]()

## Backpropagation Implementation

### Initializing the Backward Pass

Backpropagation begins at the output node of the computational graph, typically a loss value in neural networks. The gradient of the output with respect to itself is set to 1.0:

```
self.grad = 1
```

Sources: [micrograd/engine.py:68]()

### Traversing the Graph Backwards

After topological sorting, the algorithm traverses nodes in reverse order, applying each node's `_backward` function:

```mermaid
flowchart TB
    subgraph "Backwards Pass Flow"
        A["Set output.grad = 1.0"]
        A --> B["For each node in<br>reversed topological order"]
        B --> C["Call node._backward()"]
        C --> D["This updates gradients<br>of parent nodes"]
        D --> E["Continue until all<br>nodes are processed"]
    end
```

Sources: [micrograd/engine.py:69-70]()

### Operation-Specific Gradient Computation

Each operation in the computational graph defines its own backward function that computes how gradients flow through it. Here's how gradients flow through key operations:

#### Addition Operation

When `c = a + b`, the backward function updates both parents' gradients equally:

```mermaid
flowchart LR
    subgraph "Addition Backward Pass"
        C["c (result)<br>grad = C'"] --> A["a (input)<br>grad += C'"]
        C --> B["b (input)<br>grad += C'"]
    end
```

Sources: [micrograd/engine.py:17-20]()

#### Multiplication Operation

When `c = a * b`, the backward function distributes gradients based on the other operand's value:

```mermaid
flowchart LR
    subgraph "Multiplication Backward Pass"
        C["c (result)<br>grad = C'"] --> A["a (input)<br>grad += b.data * C'"]
        C --> B["b (input)<br>grad += a.data * C'"]
    end
```

Sources: [micrograd/engine.py:28-31]()

#### Power Operation

When `c = a**n`, the backward function applies the power rule:

```mermaid
flowchart LR
    subgraph "Power Backward Pass"
        C["c (result)<br>grad = C'"] --> A["a (input)<br>grad += (n * a^(n-1)) * C'"]
    end
```

Sources: [micrograd/engine.py:39-41]()

#### ReLU Operation

When `c = a.relu()`, the backward function only allows gradient flow when input was positive:

```mermaid
flowchart LR
    subgraph "ReLU Backward Pass"
        C["c (result)<br>grad = C'"] --> A["a (input)<br>grad += (a.data > 0) * C'"]
    end
```

Sources: [micrograd/engine.py:48-50]()

## The Chain Rule in Action

The chain rule is implicitly applied through the backward pass. When calling `_backward()` on each node, it updates the gradients of its parent nodes by applying the local derivative and multiplying by the current node's gradient.

```mermaid
flowchart TD
    subgraph "Chain Rule Application"
        direction TB
        A["Output node<br>grad = 1.0"] --> B1["Node 1<br>Local derivative = d1"]
        A --> B2["Node 2<br>Local derivative = d2"]
        B1 --> C1["Input 1<br>grad += d1 * output.grad"]
        B2 --> C2["Input 2<br>grad += d2 * output.grad"]
    end
```

Sources: [micrograd/engine.py:28-31](), [micrograd/engine.py:39-41]()

## Complete Backpropagation Example

Here's a complete view of the backpropagation process for a simple computation:

```mermaid
flowchart TD
    subgraph "Computational Graph for c = a + b, d = c * a"
        direction TB
        A["a = Value(2.0)"] --> C["c = a + b"]
        B["b = Value(-4.0)"] --> C
        C --> D["d = c * a"]
        
        subgraph "Backward Pass"
            D1["1. d.grad = 1.0"] --> C1["2. c.grad += a.data * d.grad = 2.0"]
            D1 --> A1["2. a.grad += c.data * d.grad = -2.0"]
            C1 --> A2["3. a.grad += c.grad = 2.0 + (-2.0) = 0.0"]
            C1 --> B1["3. b.grad += c.grad = 2.0"]
        end
    end
```

Sources: [micrograd/engine.py:54-70]()

## Integration with Neural Networks

The backpropagation mechanism in micrograd is the foundation for training neural networks defined in the `nn` module. When a neural network makes a prediction and computes a loss, calling `backward()` on the loss propagates gradients to all parameters, which can then be updated using gradient descent.

```mermaid
flowchart LR
    subgraph "Neural Network Training Flow"
        A["Forward pass<br>through network"] --> B["Compute loss"]
        B --> C["Call loss.backward()"]
        C --> D["Update parameters<br>using gradients"]
        D --> A
    end
```

Sources: [micrograd/engine.py:54-70]()

## Summary

Micrograd's backpropagation implementation is a clear and concise example of reverse-mode automatic differentiation. By:

1. Building a computational graph during forward operations
2. Tracking how each operation affects gradients via custom `_backward` functions
3. Topologically sorting nodes to ensure correct dependency handling
4. Applying the chain rule recursively through the graph

The system provides a foundation for building and training neural networks with automatic gradient computation. This enables gradient-based optimization techniques like stochastic gradient descent (SGD) to work effectively.

---

# Page: Neural Network Library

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

# Page: Module Class

# Module Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [micrograd/nn.py](micrograd/nn.py)

</details>



The Module class serves as the foundation for all neural network components in micrograd. It defines a common interface that all neural network building blocks implement, providing essential methods for parameter management and gradient operations.

For information about specific neural network components that inherit from Module, see [Neuron and Layer Classes](#3.2) and [MLP Class](#3.3).

## Overview

The Module class is a minimal base class defined in the neural network library (`nn.py`). It provides two core methods that are essential for the training process:

1. `zero_grad()`: Resets gradients of all parameters to zero before each backpropagation step
2. `parameters()`: Returns a list of trainable parameters (implemented by subclasses)

### Neural Network Class Hierarchy

```mermaid
graph TD
    ModuleBase["Module (Base Class)"]
    NeuronClass["Neuron"]
    LayerClass["Layer"]
    MLPClass["MLP"]
    
    ModuleBase -->|"inherited by"| NeuronClass
    ModuleBase -->|"inherited by"| LayerClass
    ModuleBase -->|"inherited by"| MLPClass
    
    NeuronClass -->|"used by"| LayerClass
    LayerClass -->|"used by"| MLPClass
```

Sources: [micrograd/nn.py:4-11](), [micrograd/nn.py:13-28](), [micrograd/nn.py:30-43](), [micrograd/nn.py:45-60]()

### Relationship to Autograd Engine

```mermaid
graph TD
    ValueClass["Value (Autograd Engine)"]
    ModuleBase["Module (Base Class)"]
    NeuronClass["Neuron"]
    
    ModuleBase -->|"parent of"| NeuronClass
    NeuronClass -->|"contains"| ValueClass
    ValueClass -->|"enables gradients for"| NeuronClass
```

Sources: [micrograd/nn.py:2](), [micrograd/nn.py:4-11](), [micrograd/nn.py:13-28]()

## Implementation Details

The Module class is remarkably simple, consisting of just two methods that establish the interface for all neural network components.

### Class Definition

```mermaid
classDiagram
    class Module {
        +zero_grad()
        +parameters() : List[Value]
    }
    class Neuron {
        +w: List[Value]
        +b: Value
        +nonlin: bool
        +__call__(x) : Value
        +parameters() : List[Value]
    }
    class Layer {
        +neurons: List[Neuron]
        +__call__(x) : List[Value]
        +parameters() : List[Value]
    }
    class MLP {
        +layers: List[Layer]
        +__call__(x) : Value
        +parameters() : List[Value]
    }
    
    Module <|-- Neuron
    Module <|-- Layer
    Module <|-- MLP
```

Sources: [micrograd/nn.py:4-11](), [micrograd/nn.py:13-28](), [micrograd/nn.py:30-43](), [micrograd/nn.py:45-60]()

### Method: `zero_grad()`

The `zero_grad()` method iterates through all the parameters returned by the `parameters()` method and sets their `grad` attribute to 0.

```
def zero_grad(self):
    for p in self.parameters():
        p.grad = 0
```

This is essential before computing gradients for the next batch or iteration in training, as it prevents gradient accumulation between batches that would lead to incorrect parameter updates.

Sources: [micrograd/nn.py:6-8]()

### Method: `parameters()`

The `parameters()` method in the base Module class returns an empty list, as the base class itself doesn't have any parameters:

```
def parameters(self):
    return []
```

This method is meant to be overridden by subclasses to return their specific trainable parameters. For example, the Neuron class overrides it to return its weights and bias.

Sources: [micrograd/nn.py:10-11]()

## Role in Neural Network Training

The Module class plays a critical role in the neural network training process through its parameter management capabilities.

### Training Workflow

```mermaid
sequenceDiagram
    participant User
    participant Network as "Neural Network"
    participant ModuleClass as "Module"
    participant Optimizer
    
    User->>Network: "forward pass (input data)"
    Network->>ModuleClass: "parameters()"
    ModuleClass-->>Network: "return parameters"
    Network-->>User: "return prediction"
    User->>Network: "compute loss"
    User->>Network: "loss.backward()"
    Network->>ModuleClass: "zero_grad()"
    ModuleClass->>ModuleClass: "reset gradients"
    User->>Optimizer: "update parameters"
    Optimizer->>ModuleClass: "parameters()"
    ModuleClass-->>Optimizer: "return parameters"
    Optimizer->>ModuleClass: "update parameter values"
```

Sources: [micrograd/nn.py:4-11]()

During a typical training loop:

1. Forward pass: The model uses its parameters to make predictions
2. Loss calculation: The prediction is compared to the target to compute a loss
3. Backpropagation: `loss.backward()` is called to compute gradients
4. Gradient reset: `zero_grad()` is called to prepare for the next iteration
5. Parameter update: An optimizer uses the parameters returned by `parameters()` to update them based on their gradients

## Parameter Collection Hierarchy

One of the key aspects of the Module class design is how it enables hierarchical parameter collection in complex neural networks.

### Parameter Collection Flow

```mermaid
graph TD
    MLPParams["MLP.parameters()"]
    LayerParams["Layer.parameters()"]
    NeuronParams["Neuron.parameters()"]
    Parameters["List of Value objects"]
    
    MLPParams -->|"collects from all"| LayerParams
    LayerParams -->|"collects from all"| NeuronParams
    NeuronParams -->|"returns"| Parameters
```

Each subclass implements its own version of `parameters()`:

| Class | Implementation | Returns |
|-------|---------------|---------|
| Module | Base implementation | Empty list `[]` |
| Neuron | Returns weights and bias | `self.w + [self.b]` |
| Layer | Collects from all neurons | `[p for n in self.neurons for p in n.parameters()]` |
| MLP | Collects from all layers | `[p for layer in self.layers for p in layer.parameters()]` |

Sources: [micrograd/nn.py:10-11](), [micrograd/nn.py:24-25](), [micrograd/nn.py:39-40](), [micrograd/nn.py:56-57]()

This hierarchical collection allows complex neural networks to be built from simpler components while maintaining a clean API for parameter management.

## Summary

The Module class is a minimal yet powerful foundation for micrograd's neural network library. By defining just two methods, it establishes:

1. A common interface for all neural network components
2. A mechanism for resetting gradients during training
3. A system for hierarchical parameter collection

This simple, elegant design enables the implementation of more complex neural network structures like neurons, layers, and multi-layer perceptrons while maintaining clean separation of concerns.

Sources: [micrograd/nn.py:4-11]()

---

# Page: Neuron and Layer Classes

# Neuron and Layer Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [micrograd/nn.py](micrograd/nn.py)

</details>



## Purpose and Scope

This document covers the Neuron and Layer classes in micrograd, which are fundamental building blocks for creating neural networks. These classes provide the computational units and organizational structure needed to build neural architectures. For information about the base Module class that these classes inherit from, see [Module Class](#3.1). For details on building multi-layer networks, see [MLP Class](#3.3).

## Neuron Class

The Neuron class represents a single artificial neuron - the fundamental computational unit in neural networks. In micrograd, a neuron performs a weighted sum of its inputs followed by an optional non-linear activation function.

### Structure and Implementation

```mermaid
classDiagram
    class Module {
        +zero_grad()
        +parameters()
    }
    class Neuron {
        +w: List[Value]
        +b: Value
        +nonlin: bool
        +__init__(nin, nonlin)
        +__call__(x)
        +parameters()
        +__repr__()
    }
    Module <|-- Neuron
```

The Neuron class takes the following parameters during initialization:
- `nin`: Number of inputs to the neuron
- `nonlin`: Boolean flag indicating whether to apply ReLU activation (default: True)

Key attributes:
- `w`: List of weight values, randomly initialized between -1 and 1
- `b`: Bias term, initialized to 0
- `nonlin`: Flag determining whether to apply ReLU activation

Sources: [micrograd/nn.py:13-19]()

### Forward Pass

When a Neuron instance is called with an input `x`, it performs these operations:

```mermaid
flowchart LR
    subgraph "Neuron Forward Pass"
        X["Inputs (x)"] --> WS["Weighted Sum"]
        W["Weights (w)"] --> WS
        B["Bias (b)"] --> WS
        WS --> ACT["act = Σ(w_i * x_i) + b"]
        ACT --> COND{"nonlin?"}
        COND -->|"Yes"| RELU["ReLU(act)"]
        COND -->|"No"| LIN["act"]
        RELU --> OUT["Output"]
        LIN --> OUT
    end
```

The implementation of the forward pass is concise:
1. Compute weighted sum of inputs plus bias: `act = sum((wi*xi for wi,xi in zip(self.w, x)), self.b)`
2. Apply ReLU activation if `nonlin` is True: `return act.relu() if self.nonlin else act`

Sources: [micrograd/nn.py:20-22]()

### Parameters

The `parameters()` method returns all trainable parameters of the neuron, which includes all weights and the bias:

```python
def parameters(self):
    return self.w + [self.b]
```

Sources: [micrograd/nn.py:24-25]()

## Layer Class

The Layer class represents a collection of neurons operating in parallel, all receiving the same input. This corresponds to a single fully-connected layer in neural network terminology.

### Structure and Implementation

```mermaid
classDiagram
    class Module {
        +zero_grad()
        +parameters()
    }
    class Layer {
        +neurons: List[Neuron]
        +__init__(nin, nout, **kwargs)
        +__call__(x)
        +parameters()
        +__repr__()
    }
    class Neuron {
        +w: List[Value]
        +b: Value
        +nonlin: bool
    }
    Module <|-- Layer
    Layer *-- "1..*" Neuron : contains
```

The Layer class takes the following parameters during initialization:
- `nin`: Number of inputs to each neuron in the layer
- `nout`: Number of neurons in the layer
- `**kwargs`: Additional keyword arguments passed to each Neuron constructor

The implementation creates `nout` Neuron instances, each with `nin` inputs:
```python
def __init__(self, nin, nout, **kwargs):
    self.neurons = [Neuron(nin, **kwargs) for _ in range(nout)]
```

Sources: [micrograd/nn.py:30-33]()

### Forward Pass

When a Layer is called with input `x`, it applies each neuron to the input and collects their outputs:

```mermaid
flowchart TD
    subgraph "Layer Forward Pass"
        X["Inputs (x)"] --> N1["Neuron 1"]
        X --> N2["Neuron 2"]
        X --> NM["Neuron nout"]
        
        N1 --> O1["Output 1"]
        N2 --> O2["Output 2"]
        NM --> OM["Output nout"]
        
        O1 --> C["Collect outputs"]
        O2 --> C
        OM --> C
        
        C --> CHK{"len(out) == 1?"}
        CHK -->|"Yes"| SO["Return scalar: out[0]"]
        CHK -->|"No"| LO["Return list: out"]
    end
```

The implementation is:
```python
def __call__(self, x):
    out = [n(x) for n in self.neurons]
    return out[0] if len(out) == 1 else out
```

This design has a useful property: if the layer has only one neuron, it returns a scalar value instead of a single-item list, making it more convenient for use in simple networks.

Sources: [micrograd/nn.py:35-37]()

### Parameters

The Layer's `parameters()` method aggregates parameters from all its neurons:

```python
def parameters(self):
    return [p for n in self.neurons for p in n.parameters()]
```

This flattened list includes all weights and biases from all neurons in the layer, making it easy to access all trainable parameters.

Sources: [micrograd/nn.py:39-40]()

## Relationship Between Neuron and Layer

The following diagram illustrates how Neuron and Layer classes are related in micrograd's architecture:

```mermaid
flowchart TD
    subgraph "Layer Structure"
        L["Layer(nin=3, nout=4)"] --> N1["Neuron(nin=3)"]
        L --> N2["Neuron(nin=3)"]
        L --> N3["Neuron(nin=3)"]
        L --> N4["Neuron(nin=3)"]
        
        subgraph "Neuron Components"
            N1 --> W11["w[0]: Value"]
            N1 --> W12["w[1]: Value"]
            N1 --> W13["w[2]: Value"]
            N1 --> B1["b: Value"]
        end
    end
```

Key aspects:
1. A Layer contains multiple Neurons
2. All Neurons in a Layer have the same number of inputs (`nin`)
3. All Neurons in a Layer share the same configuration (e.g., all use ReLU or all are linear)
4. Each Neuron maintains its own weights and bias, initialized independently

Sources: [micrograd/nn.py:13-43]()

## Usage Examples

### Creating and Using a Neuron

```python
from micrograd.engine import Value
from micrograd.nn import Neuron

# Create a neuron with 2 inputs
neuron = Neuron(nin=2)

# Create input values
x = [Value(1.0), Value(-2.0)]

# Perform forward pass
output = neuron(x)  # output is a Value object with ReLU activation applied

# Access neuron parameters
params = neuron.parameters()  # List containing weights and bias
```

### Creating and Using a Layer

```python
from micrograd.engine import Value
from micrograd.nn import Layer

# Create a layer with 2 inputs and 3 neurons
layer = Layer(nin=2, nout=3)

# Create input values
x = [Value(1.0), Value(-2.0)]

# Perform forward pass
outputs = layer(x)  # outputs is a list of 3 Value objects

# Create a layer with 2 inputs and 1 neuron
single_neuron_layer = Layer(nin=2, nout=1)
output = single_neuron_layer(x)  # output is a single Value object, not a list
```

Sources: [micrograd/nn.py:13-43]()

## Integration with Neural Network Architecture

The Neuron and Layer classes form the building blocks for creating more complex neural networks through the MLP (Multi-Layer Perceptron) class:

```mermaid
flowchart TD
    subgraph "Neural Network Component Hierarchy"
        M["Module (Base Class)"] --> N["Neuron"]
        M --> L["Layer"]
        M --> MLP["MLP"]
        
        N --> L
        L --> MLP
    end
    
    subgraph "Data Flow in Neural Network"
        I["Input Data"] --> L1["Layer 1"]
        L1 --> L2["Layer 2"]
        L2 --> O["Output Layer"]
    end
```

A complete neural network is built by:
1. Creating multiple Layer instances
2. Connecting them sequentially (the output of one layer becomes the input to the next)
3. Configuring the final layer appropriately for the task (e.g., linear activation for regression)

Sources: [micrograd/nn.py:13-60]()

## Summary

The Neuron and Layer classes in micrograd provide the fundamental building blocks for neural networks:

- **Neuron**: A single computational unit with weights, bias, and optional ReLU activation
- **Layer**: A collection of neurons operating in parallel on the same input

Both classes inherit from the Module base class, ensuring consistent interfaces for parameter access and gradient zeroing. These classes enable the construction of more complex neural network architectures through the MLP class.

The implementation prioritizes simplicity and educational clarity over performance, making these classes excellent tools for understanding how neural networks function at a fundamental level.

Sources: [micrograd/nn.py:13-43]()

---

# Page: MLP Class

# MLP Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [micrograd/nn.py](micrograd/nn.py)

</details>



## Purpose and Scope

This document describes the `MLP` (Multi-Layer Perceptron) class, which represents a complete neural network in micrograd. The MLP is the highest-level neural network component, composed of multiple `Layer` objects arranged sequentially. It handles the construction of the network architecture and manages the forward pass through all layers.

For information about the individual components that make up an MLP, see [Neuron and Layer Classes](#3.2). For the base functionality inherited by all network components, see [Module Class](#3.1).

Sources: [micrograd/nn.py:45-60]()

## Class Overview

The `MLP` class creates a multi-layer neural network by stacking layers together. It inherits from the `Module` base class and provides mechanisms for organizing layers, forward propagation of inputs, and aggregation of network parameters.

```mermaid
classDiagram
    class "Module" {
        +zero_grad()
        +parameters()
    }
    class "Neuron" {
        +w[]
        +b
        +nonlin
        +__call__(x)
        +parameters()
    }
    class "Layer" {
        +neurons[]
        +__call__(x)
        +parameters()
    }
    class "MLP" {
        +layers[]
        +__init__(nin, nouts)
        +__call__(x)
        +parameters()
    }
    Module <|-- Neuron
    Module <|-- Layer
    Module <|-- MLP
    Layer *-- Neuron: contains
    MLP *-- Layer: contains
```

Sources: [micrograd/nn.py:4-11](), [micrograd/nn.py:13-29](), [micrograd/nn.py:30-43](), [micrograd/nn.py:45-60]()

## Initialization and Architecture

The `MLP` constructor takes two arguments:
- `nin`: Number of input features
- `nouts`: A list of integers specifying the number of neurons in each layer

The architecture is created by constructing a series of `Layer` objects with appropriate input and output dimensions. The final layer typically has no nonlinearity (i.e., `nonlin=False`), making it suitable for regression tasks or as logits for classification.

```mermaid
graph TD
    subgraph "MLP Constructor"
        Input["Input: nin, nouts"]
        CreateSizes["sz = [nin] + nouts"]
        CreateLayers["Create layers array"]
        SetNonlin["Set nonlinearity<br>(last layer linear, others ReLU)"]
    end
    
    Input --> CreateSizes
    CreateSizes --> CreateLayers
    CreateLayers --> SetNonlin
    
    subgraph "Example: MLP(2, [3, 4, 1])"
        ex_nin["nin = 2"]
        ex_nouts["nouts = [3, 4, 1]"]
        ex_sz["sz = [2, 3, 4, 1]"]
        ex_layers["layers = [
            Layer(2, 3, nonlin=True),
            Layer(3, 4, nonlin=True),
            Layer(4, 1, nonlin=False)
        ]"]
    end
```

Sources: [micrograd/nn.py:47-49]()

## Layer Construction Details

The constructor creates layers with the appropriate dimensions and nonlinearity settings:

```python
def __init__(self, nin, nouts):
    sz = [nin] + nouts
    self.layers = [Layer(sz[i], sz[i+1], nonlin=i!=len(nouts)-1) for i in range(len(nouts))]
```

The code works as follows:
1. It creates a combined list `sz` with the input dimension followed by all output dimensions
2. It iterates through the list indices and creates a `Layer` for each adjacent pair of sizes
3. All layers except the last one use ReLU nonlinearity (`nonlin=True`)
4. The last layer uses linear activation (`nonlin=False`)

Sources: [micrograd/nn.py:47-49]()

## Forward Propagation

The forward pass is implemented in the `__call__` method, which allows MLP instances to be called like functions:

```python
def __call__(self, x):
    for layer in self.layers:
        x = layer(x)
    return x
```

When an MLP is called with an input `x`, the data flows sequentially through each layer, with each layer's output becoming the input to the next layer.

```mermaid
sequenceDiagram
    participant "Input x" as Input
    participant "MLP" as MLP
    participant "Layer 1" as L1
    participant "Layer 2" as L2
    participant "Layer n" as Ln
    
    Input->>MLP: x
    MLP->>L1: x
    L1-->>MLP: output_1
    MLP->>L2: output_1
    L2-->>MLP: output_2
    Note over MLP: Process continues...
    MLP->>Ln: output_(n-1)
    Ln-->>MLP: final_output
    MLP-->>Input: final_output
```

Sources: [micrograd/nn.py:51-54]()

## Parameter Management

The `parameters` method collects all trainable parameters (weights and biases) from all layers in the MLP:

```python
def parameters(self):
    return [p for layer in self.layers for p in layer.parameters()]
```

This method implements a flattened list comprehension that:
1. Iterates through all layers in the MLP
2. For each layer, collects all parameters using the layer's `parameters()` method
3. Returns a single flat list of all parameters

This method is crucial for training as it provides access to all trainable parameters for gradient updates. It's also used by the inherited `zero_grad()` method to reset gradients before each backpropagation pass.

Sources: [micrograd/nn.py:56-57]()

## MLP Architecture Visualization

Below is a visualization of an example MLP architecture with multiple layers:

```mermaid
graph TD
    subgraph "MLP Architecture"
        Input[/"Input Vector [x₁, x₂, ..., xₙ]"/]
        
        subgraph "Layer 1 (ReLU)"
            N11["Neuron 1.1"]
            N12["Neuron 1.2"]
            N13["..."]
            N1m["Neuron 1.m"]
        end
        
        subgraph "Layer 2 (ReLU)"
            N21["Neuron 2.1"]
            N22["Neuron 2.2"]
            N23["..."]
            N2k["Neuron 2.k"]
        end
        
        subgraph "Output Layer (Linear)"
            O1["Output Neuron 1"]
            O2["Output Neuron 2"]
            O3["..."]
            Op["Output Neuron p"]
        end
        
        Output[/"Output Vector [y₁, y₂, ..., yₚ]"/]
    end
    
    Input --> N11
    Input --> N12
    Input --> N13
    Input --> N1m
    
    N11 --> N21
    N11 --> N22
    N11 --> N23
    N11 --> N2k
    N12 --> N21
    N12 --> N22
    N12 --> N23
    N12 --> N2k
    N13 --> N21
    N13 --> N22
    N13 --> N23
    N13 --> N2k
    N1m --> N21
    N1m --> N22
    N1m --> N23
    N1m --> N2k
    
    N21 --> O1
    N21 --> O2
    N21 --> O3
    N21 --> Op
    N22 --> O1
    N22 --> O2
    N22 --> O3
    N22 --> Op
    N23 --> O1
    N23 --> O2
    N23 --> O3
    N23 --> Op
    N2k --> O1
    N2k --> O2
    N2k --> O3
    N2k --> Op
    
    O1 --> Output
    O2 --> Output
    O3 --> Output
    Op --> Output
```

Sources: [micrograd/nn.py:45-60]()

## Example Usage

To create and use an MLP for a binary classification task, you would:

```python
# Create an MLP with 2 input features, two hidden layers (16 neurons each), and 1 output
model = MLP(2, [16, 16, 1])

# Forward pass with a single example
x = [Value(0.5), Value(-0.3)]  # Input features as Value objects
output = model(x)  # Returns a single Value object

# For multi-class classification, the output layer would have multiple neurons
multiclass_model = MLP(2, [16, 16, 4])  # 4 output classes
multiclass_output = multiclass_model(x)  # Returns a list of 4 Value objects
```

The returned output(s) can be used to compute a loss function, then backpropagation can be performed by calling `backward()` on the loss. The gradients will automatically populate all the way back to the weights and biases in the MLP, which can then be used for optimization.

Sources: [micrograd/nn.py:45-60](), [README.md:39-43]()

## String Representation

The MLP class includes a `__repr__` method that produces a human-readable string description of the network structure:

```python
def __repr__(self):
    return f"MLP of [{', '.join(str(layer) for layer in self.layers)}]"
```

For an MLP with architecture [2, 3, 1], this would produce something like:
```
MLP of [Layer of [ReLUNeuron(2), ReLUNeuron(2), ReLUNeuron(2)], Layer of [LinearNeuron(3)]]
```

This representation recursively includes the string representations of all contained layers and neurons, making it easy to inspect the complete network structure.

Sources: [micrograd/nn.py:59-60]()

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gout.svg](gout.svg)
- [trace_graph.ipynb](trace_graph.ipynb)

</details>



## Purpose and Scope

The Visualization Tools in micrograd provide functionality to visually represent computational graphs generated during forward and backward passes through the automatic differentiation engine. These tools help users understand how values and gradients propagate through operations in the computational graph, making it easier to debug and comprehend the mechanics of automatic differentiation.

For detailed information about the autograd engine that generates these computational graphs, see [Autograd Engine](#2). For neural network components built on this foundation, see [Neural Network Library](#3).

Sources: [trace_graph.ipynb:1-124]()

## Installation Requirements

Before using the visualization tools, you need to install the required dependencies:

1. GraphViz system package (for rendering the graphs)
2. GraphViz Python package (for interfacing with the system package)

```
# System package installation (for macOS)
brew install graphviz

# Python package installation
pip install graphviz
```

Sources: [trace_graph.ipynb:8-11]()

## Core Visualization Functions

The visualization functionality is built around two key functions: `trace()` and `draw_dot()`.

```mermaid
flowchart TD
    subgraph "Visualization Process"
        V["Value object<br>(root of computation)"] --> T["trace(root)"]
        T --> |"generates"| NG["nodes, edges sets"]
        NG --> D["draw_dot(root)"]
        D --> |"generates"| DOT["Graphviz Digraph object"]
        DOT --> |"renders as"| SVG["SVG/PNG visualization"]
    end
```

Title: Visualization Process Flow

Sources: [trace_graph.ipynb:29-58]()

### Tracing the Computational Graph

The `trace()` function is responsible for traversing the computational graph starting from a root `Value` object and collecting all nodes and edges.

```python
def trace(root):
    nodes, edges = set(), set()
    def build(v):
        if v not in nodes:
            nodes.add(v)
            for child in v._prev:
                edges.add((child, v))
                build(child)
    build(root)
    return nodes, edges
```

The function:
1. Initializes empty sets for nodes and edges
2. Defines a recursive `build()` helper function that:
   - Adds the current node to the nodes set if not already present
   - For each predecessor node (`_prev` attribute of `Value`), adds an edge and recursively processes the predecessor
3. Returns the collected nodes and edges

Sources: [trace_graph.ipynb:29-38]()

### Drawing the Graph with GraphViz

The `draw_dot()` function takes the collected nodes and edges from `trace()` and creates a visual representation using GraphViz.

```python
def draw_dot(root, format='svg', rankdir='LR'):
    """
    format: png | svg | ...
    rankdir: TB (top to bottom graph) | LR (left to right)
    """
    # Implementation details
    # ...
```

The function:
1. Takes a root `Value` object, output format (default: 'svg'), and graph direction (default: 'LR' for left-to-right)
2. Calls `trace()` to get all nodes and edges
3. Creates a GraphViz Digraph object
4. For each node:
   - Creates a record-shaped node showing data and gradient values
   - If the node has an operation (`_op`), creates an operation node and connects it
5. For each edge, creates a connection in the graph
6. Returns the GraphViz Digraph object, which can be rendered or displayed

```mermaid
flowchart LR
    subgraph "Value Node Structure in Visualization"
        VN["Value Node"]
        OP["Operation Node<br>(+, *, ReLU, etc.)"]
        D["Data: value.data"]
        G["Grad: value.grad"]
        
        OP -->|"creates"| VN
        VN -->|"contains"| D
        VN -->|"contains"| G
    end
```

Title: Value Node Representation in the Visualization

Sources: [trace_graph.ipynb:40-58]()

## Visualization Example Usage

The visualization tools can be used with any computational graph built using the `Value` class. Here are typical usage patterns:

### Simple Computation Example

```python
x = Value(1.0)
y = (x * 2 + 1).relu()
y.backward()
draw_dot(y)
```

This example:
1. Creates a Value object
2. Performs operations (multiplication, addition, ReLU)
3. Runs backpropagation
4. Visualizes the resulting computational graph

### Neural Network Example

```python
import random
from micrograd import nn

random.seed(1337)
n = nn.Neuron(2)  # 2D neuron
x = [Value(1.0), Value(-2.0)]  # Input values
y = n(x)  # Forward pass
y.backward()  # Backward pass

dot = draw_dot(y)  # Create visualization
dot.render('gout')  # Save visualization to file
```

This more complex example:
1. Creates a neuron from the neural network module
2. Performs a forward pass with input values
3. Runs backpropagation
4. Visualizes and saves the computational graph

Sources: [trace_graph.ipynb:67-100]()

## Understanding the Visualization Output

The visualization output is a directed graph representing the computational graph of operations.

```mermaid
graph LR
    subgraph "Computation Graph Components"
        I1["Input Value<br>{ data value | grad value }"]
        I2["Input Value<br>{ data value | grad value }"]
        OP1["Operation<br>(e.g., *)"]
        V1["Intermediate Value<br>{ data value | grad value }"]
        OP2["Operation<br>(e.g., +)"]
        V2["Intermediate Value<br>{ data value | grad value }"]
        OP3["Operation<br>(e.g., ReLU)"]
        O["Output Value<br>{ data value | grad value }"]
        
        I1 --> OP1
        I2 --> OP1
        OP1 --> V1
        V1 --> OP2
        OP2 --> V2
        V2 --> OP3
        OP3 --> O
    end
```

Title: Structure of the Visualized Computation Graph

Key elements in the visualization:
1. **Nodes with rectangular shape**: Represent `Value` objects, displaying:
   - **Data**: The scalar value of the node
   - **Grad**: The gradient value (after running backward())
2. **Nodes with elliptical shape**: Represent operations (e.g., +, *, ReLU)
3. **Edges**: Show data flow direction in the computational graph

The visualization flows from left to right (or top to bottom, depending on the `rankdir` parameter):
- Left side (inputs) → operations → right side (outputs)
- The backward pass computes gradients from right to left (following the edges in reverse)

By examining the graph, you can:
- Trace how values flow through the network
- Understand how operations combine values
- See how gradients propagate backward during backpropagation
- Debug issues in neural network behavior

Sources: [trace_graph.ipynb:29-58](), [gout.svg:1-208]()

## Relationship to Automatic Differentiation

The visualization tools directly expose the internal structure that enables micrograd's automatic differentiation.

```mermaid
flowchart TD
    subgraph "Relationship to Autograd Engine"
        V1["Value Objects<br>(from engine.py)"]
        OPS["Operations<br>(+, *, relu, etc.)"]
        DAG["Computation DAG<br>(Directed Acyclic Graph)"]
        BP["Backpropagation<br>(backward method)"]
        VIZ["Visualization<br>(trace, draw_dot)"]
        
        V1 -->|"combine via"| OPS
        OPS -->|"build"| DAG
        DAG -->|"enables"| BP
        DAG -->|"visualized by"| VIZ
    end
```

Title: Visualization Tools in Relation to Autograd Engine

Understanding these visualization tools helps in comprehending:
1. How the automatic differentiation engine represents computations
2. The relationships between operations and values
3. The structure that enables efficient gradient computation

Sources: [trace_graph.ipynb:1-124]()

---

# Page: Tracing and Drawing Graphs

# Tracing and Drawing Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gout.svg](gout.svg)
- [trace_graph.ipynb](trace_graph.ipynb)

</details>



## Purpose and Scope

This page documents the graph visualization tools in MicroGrad that allow users to visually represent computational graphs created during forward and backward passes. These tools are essential for understanding how automatic differentiation works in practice and for debugging neural networks. For information about the actual implementation of automatic differentiation, see [Backpropagation](#2.2).

Sources: [trace_graph.ipynb:1-60]()

## Overview

MicroGrad includes visualization capabilities that transform computational graphs from abstract data structures into clear, visual diagrams. These diagrams show how `Value` objects connect to each other through operations and how gradients flow during backpropagation.

```mermaid
flowchart TD
    subgraph "Visualization Process"
        A["Create computational graph<br>(operations on Value objects)"] --> B["Call trace() to identify nodes and edges"]
        B --> C["Call draw_dot() to create visual representation"]
        C --> D["Render graph as SVG/PNG"]
    end
```

Sources: [trace_graph.ipynb:1-60]()

## Core Visualization Functions

MicroGrad implements two main functions for visualization:

1. **`trace(root)`**: Builds a collection of all nodes and edges in a computational graph
2. **`draw_dot(root, format='svg', rankdir='LR')`**: Creates a visual representation of the graph using the Graphviz library

These functions work together to transform the internal computational graph into a human-readable diagram.

Sources: [trace_graph.ipynb:29-58]()

### The `trace` Function

The `trace` function is responsible for traversing the computational graph starting from a specified root node (typically the final output of a computation). It collects all nodes and the connections between them.

```mermaid
flowchart LR
    subgraph "trace() Function"
        A["Initialize empty<br>nodes and edges sets"] --> B["Start recursive traversal<br>from root node"]
        B --> C["For each unvisited node:"]
        C --> D["Add node to nodes set"]
        D --> E["Add connections to edges set"]
        E --> F["Recursively process<br>each child node"]
        F --> G["Return complete<br>nodes and edges sets"]
    end
```

Implementation details:

- The function takes a root node (a `Value` object) as input
- It uses a recursive helper function `build()` to traverse the graph
- It maintains sets of unique nodes and edges to avoid duplicates
- Edges are represented as pairs of `(child, parent)` nodes
- The traversal follows the `_prev` attribute in each `Value` object, which stores references to the inputs used to create that value

Sources: [trace_graph.ipynb:29-38]()

### The `draw_dot` Function

The `draw_dot` function creates a visual representation of the computational graph using the Graphviz library. It takes the root node, calls `trace()` to get the nodes and edges, and then creates a directed graph visualization.

```mermaid
flowchart TD
    subgraph "draw_dot() Function"
        A["Call trace() to get<br>nodes and edges"] --> B["Create Digraph object<br>with specified format"]
        B --> C["Create node for each Value<br>with data and grad info"]
        C --> D["Create node for each<br>operation (_op)"]
        D --> E["Connect operation<br>nodes to result nodes"]
        E --> F["Connect input nodes<br>to operation nodes"]
        F --> G["Return completed<br>graph visualization"]
    end
```

Important features:

- Takes optional parameters for output format (`svg`, `png`, etc.) and graph direction (`LR` for left-to-right, `TB` for top-to-bottom)
- Displays both the value (`data`) and gradient (`grad`) for each node
- Creates special nodes for operations (like `+`, `*`, `ReLU`) to show how values are computed
- Connects input values to operation nodes and operation nodes to their resulting values

Sources: [trace_graph.ipynb:40-58]()

## Visualization Node Structure

The visualization represents each `Value` object and operation in the computational graph with specific formatting:

```mermaid
flowchart LR
    subgraph "Node Structure in Visualization"
        V1["Value Node<br>{data: X | grad: Y}"] --> Op["Operation Node<br>(+, *, ReLU, etc.)"]
        Op --> V2["Result Value Node<br>{data: Z | grad: W}"]
    end
```

Each node in the visualization has the following characteristics:

| Node Type | Visual Representation | Information Displayed |
|-----------|----------------------|----------------------|
| Value | Rectangular box with two sections | Left: data value (to 4 decimal places)<br>Right: gradient value (to 4 decimal places) |
| Operation | Ellipse | Operation symbol (+, *, ReLU, etc.) |

Sources: [trace_graph.ipynb:49-53](), [gout.svg:1-207]()

## Example Visualizations

### Simple Expression Example

For a basic expression like `y = (x * 2 + 1).relu()`, the visualization shows the complete computational graph with all intermediate values:

```mermaid
flowchart LR
    x["Value<br>{data: 1.0 | grad: 2.0}"] --> mul["*"]
    const["Value<br>{data: 2.0 | grad: 1.0}"] --> mul
    mul --> mulres["Value<br>{data: 2.0 | grad: 1.0}"]
    mulres --> add["+"]
    bias["Value<br>{data: 1.0 | grad: 1.0}"] --> add
    add --> addres["Value<br>{data: 3.0 | grad: 1.0}"]
    addres --> relu["ReLU"]
    relu --> result["Value<br>{data: 3.0 | grad: 1.0}"]
```

This visualization clearly shows:
- How the initial input flows through operations
- The intermediate values at each step
- The gradient values after calling `backward()`

Sources: [trace_graph.ipynb:67-71]()

### Neural Network Example

For more complex structures like neural networks, the visualization becomes more elaborate. For example, visualizing a 2D neuron:

```mermaid
flowchart LR
    subgraph "2D Neuron Visualization"
        x1["Value<br>{data: 1.0 | grad: w1}"] --> mul1["*"]
        w1["Weight 1<br>{data: w1 | grad: 1.0}"] --> mul1
        mul1 --> res1["Value<br>{data: w1 | grad: 1.0}"]
        
        x2["Value<br>{data: -2.0 | grad: w2}"] --> mul2["*"]
        w2["Weight 2<br>{data: w2 | grad: -2.0}"] --> mul2
        mul2 --> res2["Value<br>{data: -2w2 | grad: 1.0}"]
        
        res1 --> add1["+"]
        res2 --> add1
        add1 --> addres1["Value<br>{data: w1-2w2 | grad: 1.0}"]
        
        bias["Bias<br>{data: b | grad: 1.0}"] --> add2["+"]
        addres1 --> add2
        add2 --> addres2["Value<br>{data: w1-2w2+b | grad: 1.0}"]
        
        addres2 --> relu["ReLU"]
        relu --> output["Output<br>{data: max(0,w1-2w2+b) | grad: 1.0}"]
    end
```

The neuron visualization shows:
- Input values and weights
- How inputs are multiplied by weights
- The addition of all weighted inputs
- The addition of a bias term
- The application of the ReLU activation function

Sources: [trace_graph.ipynb:80-92](), [gout.svg:1-207]()

## Using the Visualization Tools

Using these visualization tools involves three simple steps:

1. Create a computational graph by performing operations on `Value` objects
2. Call `backward()` if you want to see gradients
3. Call `draw_dot(y)` on the output node to visualize the graph

Example usage pattern:

```python
from micrograd.engine import Value
from trace_graph import draw_dot

# Create a simple computation
x = Value(1.0)
y = (x * 2 + 1).relu()

# Compute gradients
y.backward()

# Visualize the computational graph
dot = draw_dot(y)

# Optionally render and save the visualization
dot.render('output_filename')
```

Sources: [trace_graph.ipynb:67-101]()

## Technical Implementation Details

The visualization tools rely on the Graphviz library, which must be installed separately:

```bash
# System dependency
brew install graphviz  # for macOS users

# Python package
pip install graphviz
```

The `draw_dot` function returns a Graphviz `Digraph` object, which can be displayed directly in Jupyter notebooks or saved to a file using the `.render()` method.

For complex neural networks, the visualizations can become quite large. In these cases, it may be preferable to visualize only specific parts of the network or to adjust the `rankdir` parameter to control the layout direction.

Sources: [trace_graph.ipynb:9-11](), [trace_graph.ipynb:99-101]()

---

# Page: Demonstrations and Examples

# Demonstrations and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.ipynb](demo.ipynb)
- [moon_mlp.png](moon_mlp.png)
- [puppy.jpg](puppy.jpg)

</details>



This page provides practical examples and demonstrations of how to use the MicroGrad library for building and training neural networks. These examples serve as a bridge between the theoretical concepts covered in previous sections and their practical application. For information about the neural network architecture implementation details, see [Neural Network Library](#3).

## Overview of the Demo Notebook

The primary demonstration of MicroGrad's capabilities is contained in the `demo.ipynb` notebook, which showcases a complete end-to-end example of building, training, and evaluating a simple neural network on a classification task. This notebook demonstrates how the core components of MicroGrad work together in practice.

```mermaid
flowchart TD
    subgraph "Demo Notebook Flow"
        A["Data Generation<br>Moons Dataset"]
        B["Model Initialization<br>MLP with 2 hidden layers"]
        C["Loss Function<br>SVM max-margin loss"]
        D["Training Loop<br>Manual gradient descent"]
        E["Visualization<br>Decision boundary"]
        
        A --> B --> C --> D --> E
    end
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
```

Sources: [demo.ipynb:16-20](), [demo.ipynb:69-77]()

## Dataset Generation

The demo begins by generating a synthetic dataset using scikit-learn's `make_moons` function to create a non-linear binary classification problem. This dataset provides a good test case for neural networks as it cannot be solved with a linear classifier.

```mermaid
flowchart LR
    subgraph "Dataset Generation"
        A["scikit-learn<br>make_moons"]
        B["Dataset<br>100 samples, noise 0.1"]
        C["Labels<br>Converted to -1/+1"]
        D["Visualization<br>2D scatter plot"]
        
        A --> B --> C --> D
    end
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
```

Sources: [demo.ipynb:69-77]()

## Model Architecture

The demo creates a Multi-Layer Perceptron (MLP) with two hidden layers, each containing 16 neurons using the ReLU activation function. The output layer has a single neuron with linear activation for binary classification. This showcases how the `MLP`, `Layer`, and `Neuron` classes work together.

```mermaid
graph TD
    subgraph "Neural Network Architecture"
        Input["Input Layer<br>2 neurons"]
        Hidden1["Hidden Layer 1<br>16 neurons + ReLU"]
        Hidden2["Hidden Layer 2<br>16 neurons + ReLU"]
        Output["Output Layer<br>1 neuron (Linear)"]
        
        Input --> Hidden1
        Hidden1 --> Hidden2
        Hidden2 --> Output
    end
    
    classDef layer fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Input,Hidden1,Hidden2,Output layer;
```

Sources: [demo.ipynb:96-98]()

## Loss Function Implementation

The demo implements an SVM "max-margin" loss with L2 regularization. This showcases how MicroGrad's automatic differentiation works with complex, compound operations.

```mermaid
flowchart TD
    subgraph "Loss Function Components"
        A["Model Predictions"]
        B["Ground Truth Labels"]
        C["Max-Margin Loss<br>(1 + -yi*scorei).relu()"]
        D["L2 Regularization<br>alpha * sum(p*p)"]
        E["Total Loss<br>Data Loss + Reg Loss"]
        F["Accuracy Calculation"]
        
        A --> C
        B --> C
        C --> E
        D --> E
        E --> F
    end
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
```

Sources: [demo.ipynb:116-142]()

## Training Loop

The training loop demonstrates the core workflow of MicroGrad: forward pass, backward pass, and parameter updates. This is a manual implementation of gradient descent, showcasing how MicroGrad's `backward()` method computes gradients that can be used for optimization.

```mermaid
sequenceDiagram
    participant Model as "MLP Model"
    participant Loss as "Loss Function"
    participant Optimizer as "Manual GD Optimizer"
    
    Note over Model,Optimizer: Training Loop (100 iterations)
    loop For 100 iterations
        Loss->>Model: Forward pass (compute predictions)
        Loss->>Loss: Compute loss & accuracy
        Loss->>Model: Backward pass (compute gradients)
        Note right of Loss: total_loss.backward()
        Model->>Model: Zero gradients
        Optimizer->>Model: Update parameters
        Note right of Optimizer: p.data -= learning_rate * p.grad
    end
```

Sources: [demo.ipynb:258-274]()

## Key Components of the Demo

The demo notebook illustrates several key aspects of MicroGrad:

1. **Building Neural Networks**: Demonstrates how to use the `MLP`, `Layer`, and `Neuron` classes to build a neural network architecture.

2. **Value Class Usage**: Shows how the `Value` class enables automatic differentiation by tracking operations in a computational graph.

3. **Forward and Backward Passes**: Illustrates the forward pass for computing predictions and the backward pass for computing gradients.

4. **Parameter Management**: Shows how to access and update model parameters using the `parameters()` method.

5. **Gradient Descent**: Implements manual gradient descent by updating parameters based on their gradients.

## Code Breakdown

### Creating the Model

The demo creates a Multi-Layer Perceptron with an input layer of size 2, two hidden layers of size 16, and an output layer of size 1:

```python
model = MLP(2, [16, 16, 1])  # 2-layer neural network
```

This instantiates a neural network with 337 parameters:

```
MLP of [Layer of [ReLUNeuron(2), ... ReLUNeuron(2)], 
        Layer of [ReLUNeuron(16), ... ReLUNeuron(16)], 
        Layer of [LinearNeuron(16)]]
number of parameters 337
```

Sources: [demo.ipynb:96-98]()

### Loss Function

The loss function demonstrates how MicroGrad handles complex operations:

```python
def loss(batch_size=None):
    # Get batch of data
    if batch_size is None:
        Xb, yb = X, y
    else:
        ri = np.random.permutation(X.shape[0])[:batch_size]
        Xb, yb = X[ri], y[ri]
    inputs = [list(map(Value, xrow)) for xrow in Xb]
    
    # Forward pass
    scores = list(map(model, inputs))
    
    # SVM "max-margin" loss
    losses = [(1 + -yi*scorei).relu() for yi, scorei in zip(yb, scores)]
    data_loss = sum(losses) * (1.0 / len(losses))
    
    # L2 regularization
    alpha = 1e-4
    reg_loss = alpha * sum((p*p for p in model.parameters()))
    total_loss = data_loss + reg_loss
    
    # Calculate accuracy
    accuracy = [(yi > 0) == (scorei.data > 0) for yi, scorei in zip(yb, scores)]
    return total_loss, sum(accuracy) / len(accuracy)
```

Sources: [demo.ipynb:116-142]()

### Training Loop

The training loop shows the optimization process:

```python
for k in range(100):
    # Forward pass
    total_loss, acc = loss()
    
    # Backward pass
    model.zero_grad()
    total_loss.backward()
    
    # Update (sgd)
    learning_rate = 1.0 - 0.9*k/100
    for p in model.parameters():
        p.data -= learning_rate * p.grad
    
    if k % 1 == 0:
        print(f"step {k} loss {total_loss.data}, accuracy {acc*100}%")
```

Sources: [demo.ipynb:258-274]()

## Common Use Cases and Extensions

The demo showcases a binary classification task, but MicroGrad can be applied to other tasks with minimal modifications:

```mermaid
flowchart TD
    subgraph "Possible MicroGrad Applications"
        BC["Binary Classification<br>Demonstrated in demo.ipynb"]
        MC["Multiclass Classification<br>Use multiple output neurons"]
        REG["Regression<br>Linear output without threshold"]
        FEAT["Feature Learning<br>Extract hidden layer activations"]
        
        BC --> MC
        BC --> REG
        BC --> FEAT
    end
    
    style BC fill:#f9f9f9,stroke:#333
    style MC fill:#f9f9f9,stroke:#333
    style REG fill:#f9f9f9,stroke:#333
    style FEAT fill:#f9f9f9,stroke:#333
```

Sources: [demo.ipynb:1-276]()

## Connection to Core Components

The demo illustrates how MicroGrad's core components interact in a practical scenario:

```mermaid
flowchart TD
    subgraph "MicroGrad Components in Demo"
        Engine["engine.Value<br>Automatic differentiation"]
        NN["nn.MLP, Layer, Neuron<br>Neural network building blocks"]
        Demo["demo.ipynb<br>Example usage"]
        
        Engine -->|"Used by"| NN
        Engine -->|"Used for gradients"| Demo
        NN -->|"Model creation"| Demo
    end
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Engine,NN,Demo component;
```

Sources: [demo.ipynb:28-29]()

## Summary

The demo notebook provides a comprehensive example of using MicroGrad to build and train a neural network from scratch. It illustrates the entire workflow from data preparation to model training and evaluation, showcasing the core functionality of the MicroGrad library.

This demonstration serves as a practical guide for understanding how MicroGrad's automatic differentiation engine powers neural network training, and how the neural network components can be used to build custom architectures.

Sources: [demo.ipynb:1-276]()

---

# Page: Training a Neural Network

# Training a Neural Network

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.ipynb](demo.ipynb)
- [moon_mlp.png](moon_mlp.png)

</details>



This page explains how to train a neural network using the micrograd library. We'll cover the key components of the training process, including setting up a dataset, defining a loss function, implementing a training loop, and updating model parameters. For information about the neural network architecture itself, see [Neural Network Library](#3).

## Overview of Training Process

Training a neural network in micrograd follows these key steps:
1. Prepare a dataset
2. Initialize a neural network model
3. Define a loss function
4. Implement a training loop
   - Forward pass through the network
   - Compute loss
   - Backward propagation to calculate gradients
   - Update parameters using gradient descent

The training process optimizes the parameters of the network to minimize the loss function, which measures how well the model is performing on the given task.

Sources: [demo.ipynb:258-274]()

## Preparing a Dataset

Before training, you need to prepare a dataset. The example in micrograd uses the `make_moons` function from scikit-learn to create a simple binary classification dataset:

```python
from sklearn.datasets import make_moons
X, y = make_moons(n_samples=100, noise=0.1)
y = y*2 - 1  # make y be -1 or 1
```

The dataset consists of feature vectors (X) and labels (y). The labels are converted to -1 and 1 for compatibility with the loss function used in training.

Sources: [demo.ipynb:70-74]()

## Creating the Model

A neural network model is initialized using the `MLP` class from the nn module. The constructor takes the input dimension, a list of hidden layer sizes, and automatically creates the network architecture:

```python
from micrograd.nn import MLP
model = MLP(2, [16, 16, 1])  # 2-dimensional input, two hidden layers of size 16, 1-dimensional output
```

This creates a multi-layer perceptron with two input neurons, two hidden layers with 16 neurons each, and one output neuron.

Sources: [demo.ipynb:96-98]()

## Defining the Loss Function

The loss function measures how well the model is performing. In micrograd, you can define a custom loss function. The example uses a "max-margin" loss (similar to SVM loss) with L2 regularization:

```python
def loss(batch_size=None):
    # Get batch of data
    if batch_size is None:
        Xb, yb = X, y
    else:
        ri = np.random.permutation(X.shape[0])[:batch_size]
        Xb, yb = X[ri], y[ri]
    inputs = [list(map(Value, xrow)) for xrow in Xb]
    
    # Forward pass
    scores = list(map(model, inputs))
    
    # Loss calculation
    losses = [(1 + -yi*scorei).relu() for yi, scorei in zip(yb, scores)]
    data_loss = sum(losses) * (1.0 / len(losses))
    
    # L2 regularization
    alpha = 1e-4
    reg_loss = alpha * sum((p*p for p in model.parameters()))
    total_loss = data_loss + reg_loss
    
    # Calculate accuracy
    accuracy = [(yi > 0) == (scorei.data > 0) for yi, scorei in zip(yb, scores)]
    return total_loss, sum(accuracy) / len(accuracy)
```

This function:
1. Takes an optional batch size for mini-batch training
2. Converts input data to Value objects
3. Passes the inputs through the model
4. Calculates the loss based on model predictions and true labels
5. Adds L2 regularization to prevent overfitting
6. Returns both the loss and accuracy for monitoring training progress

Sources: [demo.ipynb:116-142]()

## Training Loop

The training loop is where the neural network learns from the data. Each iteration involves:

```python
for k in range(100):
    # Forward pass to compute loss
    total_loss, acc = loss()
    
    # Backward pass to compute gradients
    model.zero_grad()
    total_loss.backward()
    
    # Update parameters (SGD)
    learning_rate = 1.0 - 0.9*k/100
    for p in model.parameters():
        p.data -= learning_rate * p.grad
    
    if k % 1 == 0:
        print(f"step {k} loss {total_loss.data}, accuracy {acc*100}%")
```

This loop:
1. Computes the forward pass and calculates the loss
2. Zeros out the gradients from the previous step
3. Performs backpropagation to compute gradients
4. Updates each parameter using stochastic gradient descent (SGD)
5. Monitors progress by printing loss and accuracy

The learning rate is annealed (reduced over time) using the formula `1.0 - 0.9*k/100` to help convergence.

Sources: [demo.ipynb:258-274]()

## Neural Network Training Flow

```mermaid
flowchart TD
    A["Prepare Dataset"] --> B["Initialize Model (MLP)"]
    B --> C["Define Loss Function"]
    C --> D["Start Training Loop"]
    D --> E["Forward Pass: Compute Loss"]
    E --> F["Zero Gradients: model.zero_grad()"]
    F --> G["Backward Pass: total_loss.backward()"]
    G --> H["Update Parameters: p.data -= learning_rate * p.grad"]
    H --> I["Check Convergence"]
    I -->|"Not Converged"| D
    I -->|"Converged"| J["Trained Model"]
```

Sources: [demo.ipynb:258-274]()

## Forward and Backward Pass Interaction

This diagram shows how the different components interact during the forward and backward passes:

```mermaid
sequenceDiagram
    participant Training as "Training Loop"
    participant Model as "MLP Model"
    participant Loss as "Loss Function"
    participant Value as "Value Objects"
    
    Training->>Model: Pass inputs (Value objects)
    Model->>Model: Process through layers
    Model->>Training: Return outputs (Value objects)
    Training->>Loss: Calculate loss
    Loss-->>Training: Return loss (Value object)
    Training->>Model: zero_grad()
    Model->>Value: Reset gradients
    Training->>Loss: loss.backward()
    Loss->>Value: Propagate gradients
    Value-->>Model: Gradients updated
    Training->>Model: Update parameters using gradients
```

Sources: [demo.ipynb:116-142](), [demo.ipynb:258-274]()

## Components Involved in Training

```mermaid
graph TD
    A["Value Class<br>engine.py"] --> B["Neuron<br>nn.py"]
    A --> C["Layer<br>nn.py"]
    B --> C
    C --> D["MLP<br>nn.py"]
    D --> E["Training Loop<br>demo.ipynb"]
    F["Loss Function<br>demo.ipynb"] --> E
    
    A -->|"Used in"| F
    D -->|"Provides parameters"| G["Parameters<br>nn.Module.parameters()"]
    G --> E
    
    H["SGD<br>Parameter Update"] --> E
```

Sources: [demo.ipynb:116-142](), [demo.ipynb:258-274]()

## Parameter Updates with SGD

The parameter update step uses Stochastic Gradient Descent (SGD), a simple optimization algorithm:

```python
# Update (SGD)
learning_rate = 1.0 - 0.9*k/100
for p in model.parameters():
    p.data -= learning_rate * p.grad
```

Each parameter is updated by subtracting the gradient multiplied by the learning rate. The learning rate is annealed (decreased) over time, starting at 1.0 and decreasing to 0.1.

Sources: [demo.ipynb:268-271]()

## Visualizing Training Results

After training, you can visualize the decision boundary of the model to see how well it has learned to classify the data:

```python
# Visualize decision boundary
h = 0.25
x_min, x_max = X[:, 0].min() - 1, X[:, 0].max() + 1
y_min, y_max = X[:, 1].min() - 1, X[:, 1].max() + 1
xx, yy = np.meshgrid(np.arange(x_min, x_max, h), np.arange(y_min, y_max, h))
Xmesh = np.c_[xx.ravel(), yy.ravel()]
inputs = [list(map(Value, xrow)) for xrow in Xmesh]
scores = list(map(model, inputs))
Z = np.array([s.data > 0 for s in scores])
Z = Z.reshape(xx.shape)

plt.contourf(xx, yy, Z, cmap=plt.cm.Spectral, alpha=0.8)
plt.scatter(X[:, 0], X[:, 1], c=y, s=40, cmap=plt.cm.Spectral)
```

This generates a plot showing the decision boundary of the trained model, as seen in the binary classification example.

![Decision boundary of a trained MLP on the moons dataset](moon_mlp.png)

Sources: [demo.ipynb:304-321]()

## Training Process Complexity

The training time and complexity depend on several factors:

| Factor | Impact on Training |
|--------|-------------------|
| Dataset size | Larger datasets take longer to train but often lead to better generalization |
| Model size | More parameters (larger layers) increase training time and memory usage |
| Number of epochs | More iterations through the dataset improve results but increase training time |
| Learning rate | Too high: unstable training; Too low: slow convergence |
| Regularization | Prevents overfitting but may require more training iterations |

In the micrograd example, a simple model with 337 parameters is trained on a small synthetic dataset of 100 samples for 100 epochs, which is very quick on modern hardware.

Sources: [demo.ipynb:97-98](), [demo.ipynb:258-274]()

## Summary

Training a neural network with micrograd involves:

1. Preparing a dataset
2. Creating a model (`MLP` class)
3. Defining a loss function
4. Running a training loop with:
   - Forward pass (model evaluation)
   - Loss calculation
   - Backward pass (gradient computation with `backward()`)
   - Parameter updates (SGD)

This process leverages micrograd's automatic differentiation capabilities to compute gradients for optimization. The `Value` class tracks operations and builds a computational graph that enables backpropagation, while the neural network classes (`Neuron`, `Layer`, `MLP`) provide the structure for the model.

Sources: [demo.ipynb:258-274]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [micrograd/__init__.py](micrograd/__init__.py)
- [setup.py](setup.py)

</details>



This page provides comprehensive instructions for installing and setting up MicroGrad, a minimal autograd engine with a PyTorch-like neural network library built on top. For an overview of what MicroGrad is and its capabilities, see [Overview](#1).

## Prerequisites

Before installing MicroGrad, ensure your system meets the following requirements:

- Python 3.6 or higher
- Git (if installing directly from the repository)

MicroGrad is designed to be lightweight with minimal dependencies, making it ideal for educational purposes.

Sources: [setup.py:21-21]()

## Installation Methods

MicroGrad can be installed using several methods, depending on your needs:

### Diagram: MicroGrad Installation Methods

```mermaid
flowchart TD
    Start["Start Installation"]
    
    subgraph "Installation Methods"
        PyPI["PyPI Installation"]
        GitHub["GitHub Installation"]
        Dev["Development Installation"]
    end
    
    Start --> PyPI
    Start --> GitHub
    Start --> Dev
    
    PyPI --> pip["pip install micrograd"]
    GitHub --> Clone["git clone https://github.com/karpathy/micrograd"]
    GitHub --> Install["pip install ."]
    Dev --> CloneDev["git clone https://github.com/karpathy/micrograd"]
    Dev --> InstallDev["pip install -e ."]
    
    pip --> Verify["Verify Installation"]
    Install --> Verify
    InstallDev --> Verify
    
    Verify --> End["Installation Complete"]
```

Sources: [setup.py:6-22]()

### Installation via PyPI

The simplest way to install MicroGrad is via pip:

```bash
pip install micrograd
```

### Installation from GitHub Repository

For the latest version or if you want to examine the code:

1. Clone the repository:
   ```bash
   git clone https://github.com/karpathy/micrograd
   ```

2. Navigate to the cloned directory:
   ```bash
   cd micrograd
   ```

3. Install the package:
   ```bash
   pip install .
   ```

### Development Installation

If you plan to modify the code or contribute to the project:

1. Clone the repository:
   ```bash
   git clone https://github.com/karpathy/micrograd
   ```

2. Navigate to the cloned directory:
   ```bash
   cd micrograd
   ```

3. Install in development mode:
   ```bash
   pip install -e .
   ```

Sources: [setup.py:6-22]()

## Package Structure

Understanding the package structure is helpful when setting up and using MicroGrad.

### Diagram: MicroGrad Package Structure

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["karpathy/micrograd"]
        Setup["setup.py"]
        MicrogradPkg["micrograd/"]
        InitPy["__init__.py"]
        EnginePy["engine.py"]
        NnPy["nn.py"]
        DemosExamples["Demos & Examples"]
    end
    
    Root --> Setup
    Root --> MicrogradPkg
    Root --> DemosExamples
    MicrogradPkg --> InitPy
    MicrogradPkg --> EnginePy
    MicrogradPkg --> NnPy
    
    Setup -.->|"Defines package info"| PackageInfo["Package Information"]
    
    subgraph "Package Information"
        Name["name: micrograd"]
        Version["version: 0.1.0"]
        Author["author: Andrej Karpathy"]
        Description["description: Autograd engine with NN library"]
        URL["url: github.com/karpathy/micrograd"]
        PythonReq["python_requires: >=3.6"]
    end
```

Sources: [setup.py:6-22](), [micrograd/__init__.py:1-1]()

## Verification

After installation, you should verify that MicroGrad is working correctly.

### Basic Import Test

```python
# Test if the package can be imported
from micrograd.engine import Value
from micrograd.nn import MLP

# Create a simple Value
x = Value(2.0)
y = x + Value(3.0)
print(y.data)  # Should output 5.0

# Backward pass test
y.backward()
print(x.grad)  # Should output 1.0
```

### Component Relationships

The following diagram illustrates the relationship between the components you'll be using after installation:

```mermaid
graph TD
    subgraph "MicroGrad Components"
        Value["Value Class<br>(micrograd.engine)"]
        Module["Module Class<br>(micrograd.nn)"]
        Neuron["Neuron Class<br>(micrograd.nn)"]
        Layer["Layer Class<br>(micrograd.nn)"]
        MLP["MLP Class<br>(micrograd.nn)"]
    end
    
    subgraph "Usage Flow"
        Import["Import Components"]
        Create["Create Network"]
        Forward["Forward Pass"]
        Backward["Backward Pass"]
        Update["Update Parameters"]
    end
    
    Value -->|"Provides autograd"| Module
    Module -->|"Base for"| Neuron
    Module -->|"Base for"| Layer
    Module -->|"Base for"| MLP
    Neuron -->|"Used in"| Layer
    Layer -->|"Used in"| MLP
    
    Import -->|"From micrograd"| Create
    Create -->|"Using nn classes"| Forward
    Forward -->|"Get predictions"| Backward
    Backward -->|"Compute gradients"| Update
```

Sources: [setup.py:11-11]()

## Common Issues and Troubleshooting

### Python Version Issues

If you encounter errors during installation related to Python version, verify your Python version:

```bash
python --version
```

Remember that MicroGrad requires Python 3.6 or higher as specified in the `setup.py` file.

Sources: [setup.py:21-21]()

### Package Not Found

If you receive a "No module named 'micrograd'" error after installation:

1. Verify that the installation completed successfully
2. Check that you're using the same Python environment for installation and execution
3. Try reinstalling with `pip install --force-reinstall micrograd`

### Import Errors

If you encounter import errors for specific submodules:

1. Ensure you're using the correct import statements:
   ```python
   from micrograd.engine import Value
   from micrograd.nn import MLP, Layer, Neuron
   ```
2. Check that all files were properly installed by examining the installation directory

## Next Steps

After successfully installing MicroGrad, you may want to:

1. Understand the autograd engine - see [Autograd Engine](#2)
2. Learn about the neural network components - see [Neural Network Library](#3)
3. Try the demonstration examples - see [Demonstrations and Examples](#5)

Sources: [setup.py:6-22]()