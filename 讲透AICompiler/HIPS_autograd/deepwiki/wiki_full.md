# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autograd/__init__.py](autograd/__init__.py)
- [autograd/test_util.py](autograd/test_util.py)
- [docs/tutorial.md](docs/tutorial.md)
- [examples/define_gradient.py](examples/define_gradient.py)
- [examples/logistic_regression.py](examples/logistic_regression.py)
- [examples/sinusoid.py](examples/sinusoid.py)
- [examples/tanh.png](examples/tanh.png)
- [examples/tanh.py](examples/tanh.py)
- [tests/check_examples_run.sh](tests/check_examples_run.sh)
- [tests/test_core.py](tests/test_core.py)
- [tests/test_wrappers.py](tests/test_wrappers.py)

</details>



Autograd is a library that automatically differentiates native Python and NumPy code. It enables users to compute derivatives of functions with respect to their inputs, which is essential for gradient-based optimization tasks like training machine learning models. This page provides a high-level overview of what Autograd is, its key components, and how the system works together.

For detailed information about the core automatic differentiation system, see [Core System](#2).

Sources: [README.md:11-19](), [docs/tutorial.md:4-16]()

## Purpose and Capabilities

Autograd is designed to:

1. Automatically compute derivatives of functions written in Python and NumPy
2. Support reverse-mode differentiation (backpropagation) for efficiently computing gradients of scalar-valued functions with respect to array-valued arguments
3. Support forward-mode differentiation and the composition of both modes
4. Work with Python control structures (loops, conditionals, recursion, closures)
5. Handle derivatives of derivatives (higher-order derivatives)
6. Operate with Python containers (lists, tuples, dictionaries)

The main use case is gradient-based optimization, particularly for machine learning, but it's also useful for scientific computing and numerical methods that require derivatives.

Sources: [README.md:11-19](), [docs/tutorial.md:95-118]()

## System Architecture

### High-Level Architecture

```mermaid
graph TD
    UserCode["User Code"] --> ConvenienceWrappers["Convenience Wrappers (grad, jacobian, etc)"]
    ConvenienceWrappers --> CoreDiff["Core Differentiation Engine"]
    CoreDiff --> NumPyIntegration["NumPy Integration"]
    CoreDiff --> ScipyIntegration["SciPy Integration"]
    CoreDiff --> Primitives["Primitive Operations"]
    
    NumPyIntegration --> NumPyVJPs["NumPy Vector-Jacobian Products"]
    NumPyIntegration --> NumPyJVPs["NumPy Jacobian-Vector Products"]
    NumPyIntegration --> NumPyBoxes["NumPy Boxes"]
    
    ScipyIntegration --> ScipyStats["SciPy Stats"]
    ScipyIntegration --> ScipyLinalg["SciPy Linalg"]
    ScipyIntegration --> ScipySpecial["SciPy Special"]
    ScipyIntegration --> ScipySignal["SciPy Signal"]
    
    Primitives --> VSpace["Vector Spaces"]
    Primitives --> Containers["Container Types"]
```

Sources: [autograd/__init__.py:1-24]()

### Differentiation Process

```mermaid
sequenceDiagram
    participant User["User"]
    participant grad["grad()"]
    participant make_vjp["make_vjp()"]
    participant Box["Box class"]
    participant Primitive["Primitive operations"]
    
    User->>grad: Call grad(f)
    grad->>make_vjp: Call make_vjp(f)
    make_vjp-->>grad: Return vjp_maker
    grad-->>User: Return gradient function
    
    User->>User: Call df(x)
    User->>grad: Execute gradient function
    grad->>make_vjp: Call vjp_maker(x)
    make_vjp->>Box: Wrap input in Box
    Box->>Primitive: Execute primitive operations
    Primitive->>Box: Record operations in computational graph
    Box-->>make_vjp: Return result and vjp function
    make_vjp->>Primitive: Execute backward pass
    Primitive-->>make_vjp: Return gradient
    make_vjp-->>grad: Return gradient
    grad-->>User: Return gradient
```

Sources: [docs/tutorial.md:95-118](), [tests/test_core.py:1-13]()

## Key Components

### Convenience Wrappers

Autograd provides user-friendly functions for computing derivatives:

| Function | Purpose |
|----------|---------|
| `grad` | Computes gradient of a function with respect to specified arguments |
| `value_and_grad` | Computes both function value and gradient |
| `jacobian` | Computes the Jacobian matrix (all partial derivatives) |
| `hessian` | Computes the Hessian matrix (second derivatives) |
| `elementwise_grad` | Computes elementwise gradient for vectorized functions |

These wrappers are the primary interface most users interact with.

Sources: [autograd/__init__.py:4-24](), [tests/test_wrappers.py:8-21]()

### Core Differentiation Engine

The core of Autograd traces operations during function evaluation to build a computational graph and then applies the chain rule to compute gradients through:

- **Primitives**: Functions marked with the `primitive` decorator that have defined differentiation rules
- **Vector-Jacobian Products (VJPs)**: Implement reverse-mode differentiation
- **Jacobian-Vector Products (JVPs)**: Implement forward-mode differentiation
- **Box**: Wraps values to track operations during function evaluation

Sources: [docs/tutorial.md:95-103](), [tests/test_core.py:10-13]()

### NumPy and SciPy Integration

Autograd provides wrapped versions of NumPy and SciPy for automatic differentiation:

```python
import autograd.numpy as np  # Instead of import numpy as np
import autograd.scipy as sp  # Instead of import scipy as sp
```

These wrapped modules preserve the API of the original libraries while enabling automatic differentiation.

Sources: [README.md:24-25](), [docs/tutorial.md:138-150]()

## Basic Usage Example

```python
import autograd.numpy as np
from autograd import grad

def tanh(x):
    return (1.0 - np.exp((-2 * x))) / (1.0 + np.exp(-(2 * x)))

grad_tanh = grad(tanh)       # Obtain the gradient function
grad_tanh(1.0)               # Evaluate gradient at x = 1.0
```

Sources: [README.md:23-34](), [examples/tanh.py:20-23]()

## Higher-Order Derivatives

Autograd can compute derivatives of derivatives to any order:

```python
from autograd import elementwise_grad as egrad

first_derivative = egrad(tanh)
second_derivative = egrad(first_derivative)
third_derivative = egrad(second_derivative)
```

Sources: [README.md:37-49](), [examples/tanh.py:28-34]()

## Advanced Features

### Custom Gradients

Define custom differentiation rules for new functions:

```python
from autograd.extend import primitive, defvjp

@primitive
def logsumexp(x):
    max_x = np.max(x)
    return max_x + np.log(np.sum(np.exp(x - max_x)))

def logsumexp_vjp(ans, x):
    x_shape = x.shape
    return lambda g: np.full(x_shape, g) * np.exp(x - np.full(x_shape, ans))

defvjp(logsumexp, logsumexp_vjp)
```

Sources: [examples/define_gradient.py:12-42](), [docs/tutorial.md:185-242]()

### Checkpointing

Trade computation for memory by recomputing parts of the forward pass during backpropagation:

```python
from autograd import checkpoint

checkpointed_f = checkpoint(f)  # Uses less memory but recomputes during gradient
```

Sources: [tests/test_wrappers.py:287-301](), [autograd/__init__.py:5-6]()

### Complex Number Differentiation

Autograd supports complex numbers with a convention that correctly handles holomorphic functions and provides useful gradients for real-valued loss functions of complex parameters.

Sources: [docs/tutorial.md:244-302]()

## How Autograd Works Under the Hood

When you call a function like `grad(f)`, Autograd:

1. Creates a function that wraps your original function
2. When the wrapped function is called with input `x`:
   - Wraps `x` in a `Box` object
   - Executes your function, tracking all operations using primitives
   - Builds a computational graph during the forward pass
   - Performs the backward pass using the chain rule
   - Returns the gradient

This approach allows Autograd to differentiate through complex control flow, higher-order functions, and recursion.

Sources: [docs/tutorial.md:95-126]()

## Testing Framework

Autograd has a comprehensive testing framework that ensures correct gradient computation:

```python
from autograd.test_util import check_grads

# Test that gradients are computed correctly
check_grads(my_function)(input_value)
```

This framework verifies gradients by comparing them to numerical approximations.

Sources: [tests/test_wrappers.py:22](), [tests/test_util.py:62-78]()

## Usage Patterns

Common applications of Autograd include:

1. **Neural Networks**: Building and training neural networks from scratch
2. **Statistical Models**: Parameter estimation in statistical models
3. **Optimization Problems**: Solving general optimization problems
4. **Physical Simulations**: Optimizing parameters in physical simulations
5. **Custom Algorithms**: Incorporating gradient-based optimization into custom algorithms

Sources: [README.md:60-73](), [examples/logistic_regression.py:1-38]()

---

# Page: Core System

# Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autograd/__init__.py](autograd/__init__.py)
- [autograd/core.py](autograd/core.py)
- [autograd/test_util.py](autograd/test_util.py)
- [tests/test_core.py](tests/test_core.py)
- [tests/test_wrappers.py](tests/test_wrappers.py)

</details>



The Core System is the foundational automatic differentiation engine powering Autograd. It provides the essential mechanisms for computing derivatives of arbitrary Python functions with respect to their inputs. This document explains the architecture and components of this system, which implements both forward-mode and reverse-mode automatic differentiation.

For user-facing API details built on this core, see [Convenience Wrappers](#2.2). For details about vector spaces and container handling, see [Vector Spaces](#2.3) and [Containers and Boxes](#2.4).

## Architecture Overview

The Core System consists of several key components that work together to provide automatic differentiation capabilities:

### Core System Architecture Diagram

```mermaid
graph TD
    User["User Code"] --> CoreSystem["Core System"]
    CoreSystem --> ReverseModeAD["Reverse-Mode AD\n(VJP - Vector-Jacobian Products)"]
    CoreSystem --> ForwardModeAD["Forward-Mode AD\n(JVP - Jacobian-Vector Products)"]
    CoreSystem --> Primitives["Primitive Operations"]
    CoreSystem --> VSpaceAbs["VSpace Abstraction"]
    
    ReverseModeAD --> MakeVJP["make_vjp"]
    ReverseModeAD --> BackwardPass["backward_pass"]
    ReverseModeAD --> VJPNode["VJPNode"]
    ReverseModeAD --> DefVJP["defvjp functions"]
    
    ForwardModeAD --> MakeJVP["make_jvp"]
    ForwardModeAD --> JVPNode["JVPNode"]
    ForwardModeAD --> DefJVP["defjvp functions"]
    
    Primitives --> PrimitiveVJPs["primitive_vjps dictionary"]
    Primitives --> PrimitiveJVPs["primitive_jvps dictionary"]
    
    VSpaceAbs --> VSpaceClass["VSpace class"]
    VSpaceAbs --> VSpaceFn["vspace function"]
```

Sources: [autograd/core.py:7-417]()

## Differentiation Modes

### Reverse-Mode Differentiation (VJP)

Reverse-mode differentiation computes gradients by working backward through the computational graph. This is more efficient for functions with many inputs but few outputs, making it the standard choice for most machine learning applications.

```mermaid
graph LR
    Function["User Function\nf(x)"] --> |"make_vjp"| ForwardPass["Forward Pass\n(Tracing)"]
    ForwardPass --> |"builds"| CompGraph["Computational Graph\nwith VJP Nodes"]
    CompGraph --> |"returns"| VJPFunction["VJP Function\nvjp(g)"] 
    VJPFunction --> |"backward_pass"| BackwardPass["Backward Pass"]
    BackwardPass --> |"accumulates"| Gradients["Gradient\nwrt Input"]
```

Sources: [autograd/core.py:10-22](), [autograd/core.py:25-32]()

#### Key Components:

- **make_vjp**: Function that takes a user function and its inputs, builds a computational graph by tracing the execution, and returns a VJP function and the original output value.
- **VJPNode**: Node class for the computational graph that stores VJP functions for primitive operations.
- **backward_pass**: Function that performs the backward pass through the graph, accumulating gradients.
- **primitive_vjps**: Dictionary mapping primitive functions to their VJP functions.
- **defvjp** and related functions: Used to define VJP rules for primitive operations.

### Forward-Mode Differentiation (JVP)

Forward-mode differentiation computes directional derivatives by propagating derivatives forward through the computation. It's more efficient for functions with few inputs but many outputs.

```mermaid
graph LR
    Function["User Function\nf(x)"] --> |"make_jvp"| JVPFunction["JVP Function\njvp(g)"]
    JVPFunction --> |"trace"| ForwardPass["Forward Pass\nwith derivative propagation"]
    ForwardPass --> Derivatives["Function Value\nand Derivatives"]
```

Sources: [autograd/core.py:113-122]()

#### Key Components:

- **make_jvp**: Function that takes a user function and its inputs and returns a function that computes both the original function value and its directional derivative.
- **JVPNode**: Node class that propagates derivatives during the forward pass.
- **primitive_jvps**: Dictionary mapping primitive functions to their JVP functions.
- **defjvp** and related functions: Used to define JVP rules for primitive operations.

## Core Implementation Details

### Primitive Operations

Primitive operations are the basic building blocks of differentiation in Autograd. Each primitive operation must have differentiation rules defined using the `defvjp` and `defjvp` functions.

```mermaid
graph TD
    UserFun["User Function"] --> |"decomposed into"| PrimOps["Primitive Operations"]
    
    PrimOps --> |"require"| DiffRules["Differentiation Rules"]
    
    DiffRules --> VJPRules["VJP Rules\n(Reverse-Mode)"]
    DiffRules --> JVPRules["JVP Rules\n(Forward-Mode)"]
    
    VJPRules --> |"defined by"| DefVJP["defvjp/defvjp_argnums"]
    JVPRules --> |"defined by"| DefJVP["defjvp/defjvp_argnums"]
    
    DefVJP --> PrimVJPs["primitive_vjps dictionary"]
    DefJVP --> PrimJVPs["primitive_jvps dictionary"]
```

Sources: [autograd/core.py:51-108](), [autograd/core.py:141-173]()

### VJP Implementation

The `make_vjp` function is the entry point for reverse-mode differentiation:

```python
def make_vjp(fun, x):
    start_node = VJPNode.new_root()
    end_value, end_node = trace(start_node, fun, x)
    if end_node is None:
        def vjp(g):
            return vspace(x).zeros()
    else:
        def vjp(g):
            return backward_pass(g, end_node)
    return vjp, end_value
```

The `backward_pass` function implements the actual gradient accumulation:

```python
def backward_pass(g, end_node):
    outgrads = {end_node: (g, False)}
    for node in toposort(end_node):
        outgrad = outgrads.pop(node)
        ingrads = node.vjp(outgrad[0])
        for parent, ingrad in zip(node.parents, ingrads):
            outgrads[parent] = add_outgrads(outgrads.get(parent), ingrad)
    return outgrad[0]
```

Sources: [autograd/core.py:10-22](), [autograd/core.py:25-32]()

### JVP Implementation

The `make_jvp` function implements forward-mode differentiation:

```python
def make_jvp(fun, x):
    def jvp(g):
        start_node = JVPNode.new_root(g)
        end_value, end_node = trace(start_node, fun, x)
        if end_node is None:
            return end_value, vspace(end_value).zeros()
        else:
            return end_value, end_node.g
    return jvp
```

Sources: [autograd/core.py:113-122]()

## Vector Space Abstraction

The VSpace abstraction provides a uniform interface for handling different types of data (arrays, lists, dictionaries, etc.), allowing Autograd to work consistently with various data structures.

```mermaid
graph TD
    Data["Input Data"] --> |"vspace function"| VSpaceObj["VSpace Object"]
    
    VSpaceObj --> Operations["Vector Space Operations"]
    
    Operations --> AddOp["add/mut_add\n(Vector Addition)"]
    Operations --> MulOp["scalar_mul\n(Scalar Multiplication)"]
    Operations --> InnerOp["inner_prod\n(Inner Product)"]
    Operations --> ZerosOp["zeros\n(Zero Vector)"]
    
    subgraph "VSpace Class Hierarchy"
        BaseVSpace["VSpace (base class)"]
        BaseVSpace --> ArrayVS["ArrayVSpace"]
        BaseVSpace --> ContainerVS["Container VSpaces\n(Lists, Tuples, Dicts)"]
    end
```

Sources: [autograd/core.py:217-315]()

The `VSpace` class defines the interface for vector space operations:

| Method | Description |
|--------|-------------|
| `zeros()` | Creates a zero vector in the space |
| `ones()` | Creates a vector of ones |
| `add(x, y)` | Adds two vectors |
| `mut_add(x, y)` | Adds two vectors, modifying the first one |
| `scalar_mul(x, a)` | Multiplies a vector by a scalar |
| `inner_prod(x, y)` | Computes the inner product of two vectors |

## Core System API

The main functions exposed by the Core System:

| Function | Description |
|----------|-------------|
| `make_vjp(fun, x)` | Creates a VJP function for reverse-mode differentiation |
| `backward_pass(g, end_node)` | Performs the backward pass through the computational graph |
| `make_jvp(fun, x)` | Creates a JVP function for forward-mode differentiation |
| `defvjp(fun, *vjpmakers, **kwargs)` | Defines VJP rules for a primitive function |
| `defjvp(fun, *jvpfuns, **kwargs)` | Defines JVP rules for a primitive function |
| `vspace(value)` | Returns the appropriate VSpace for a given value |

Sources: [autograd/core.py:10-22](), [autograd/core.py:113-122](), [autograd/core.py:55-107](), [autograd/core.py:144-162](), [autograd/core.py:288-299]()

## Integration with Other Components

The Core System interfaces with other parts of Autograd:

```mermaid
graph TD
    User["User Code"] --> ConvWrap["Convenience Wrappers\n(grad, value_and_grad, etc.)"]
    ConvWrap --> CoreSys["Core System\n(make_vjp, make_jvp)"]
    CoreSys --> Tracer["Tracer\n(trace, Box, Node)"]
    CoreSys --> NumPyInt["NumPy Integration\n(wrapped NumPy functions)"]
    CoreSys <--> VSpace["Vector Space\nAbstraction"]
    
    NumPyInt --> NumPyVJPs["NumPy VJPs"]
    NumPyInt --> NumPyJVPs["NumPy JVPs"]
```

Sources: [autograd/core.py:4](), [autograd/__init__.py:4-24]()

The Core System relies on the tracer module for building computational graphs and uses the VSpace abstraction for handling different data types. It's accessed by convenience wrappers that provide a user-friendly interface and extends to NumPy and SciPy through their respective integration modules.

---

# Page: Automatic Differentiation Core

# Automatic Differentiation Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autograd/core.py](autograd/core.py)
- [autograd/tracer.py](autograd/tracer.py)
- [tests/test_vspaces.py](tests/test_vspaces.py)

</details>



This document describes the internal architecture of Autograd's core automatic differentiation engine. It explains how automatic differentiation is implemented, the key abstractions used, and how the system tracks and differentiates operations to compute gradients.

For information about the user-facing API functions, see [Convenience Wrappers](#2.2). For details on how vector spaces are implemented, see [Vector Spaces](#2.3), and for container types and boxing mechanism, see [Containers and Boxes](#2.4).

## Overview

Autograd's core differentiation engine enables computation of derivatives of Python functions using either forward-mode or reverse-mode automatic differentiation. The system builds computational graphs of operations, tracks dependencies, and applies the chain rule to compute derivatives efficiently.

```mermaid
graph TB
    subgraph "Core Differentiation System"
        Trace["Tracing Mechanism<br>(trace)"] --> CompGraph["Computational Graph<br>(Node hierarchy)"]
        CompGraph --> RevMode["Reverse Mode (VJP)<br>make_vjp, backward_pass"]
        CompGraph --> FwdMode["Forward Mode (JVP)<br>make_jvp"]
        
        RevMode --> Gradients["Computed Gradients"]
        FwdMode --> Gradients
    end
    
    subgraph "Primitive Operations"
        PrimOps["Primitive Operations<br>(primitive decorator)"]
        VJPDefs["VJP Definitions<br>(defvjp functions)"]
        JVPDefs["JVP Definitions<br>(defjvp functions)"]
    end
    
    subgraph "Abstractions"
        VSpace["Vector Spaces<br>(VSpace class)"]
        BoxNode["Boxes and Nodes<br>(Box, Node classes)"]
    end
    
    PrimOps --> Trace
    VJPDefs --> RevMode
    JVPDefs --> FwdMode
    VSpace --- RevMode
    VSpace --- FwdMode
    BoxNode --- Trace
```

Sources: [autograd/core.py](), [autograd/tracer.py]()

## Core Concepts

### Tracing and Computational Graphs

Autograd builds computational graphs by tracing operations performed on inputs. This is achieved through:

1. **Boxes**: Special wrappers that track operations on values
2. **Nodes**: Elements in the computational graph that store information about operations
3. **Primitive Operations**: Functions marked with the `primitive` decorator that tell Autograd how to handle them

When a function is evaluated, Autograd wraps inputs in boxes, traces operations to build a computational graph, and then uses this graph to compute derivatives.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Wrap as "make_vjp/make_jvp"
    participant Trace as "Tracer (trace)"
    participant Prim as "Primitive Operations"
    participant Graph as "Computational Graph"
    
    User->>Wrap: Call with function f and input x
    Wrap->>Trace: trace(start_node, f, x)
    Trace->>Trace: new_box(x, trace, start_node)
    Trace->>Prim: f(boxed_x)
    
    loop For each operation in f
        Prim->>Graph: Create node for operation
        Prim->>Prim: Apply operation to values
        Prim->>Trace: new_box(result, trace, node)
    end
    
    Trace->>Wrap: Return end_value, end_node
    Wrap->>User: Return vjp/jvp function and result
```

Sources: [autograd/tracer.py:9-17](), [autograd/tracer.py:36-58]()

### Primitive Operations

Primitive operations are the building blocks of Autograd. They are functions marked with the `primitive` decorator that define how to:

1. Execute the operation (forward pass)
2. Compute its derivatives (reverse or forward pass)

```mermaid
graph TB
    Function["Python Function"] -->|"primitive decorator"| PrimFun["Primitive Function"]
    PrimFun --> ForwardBehavior["Forward Behavior<br>(original function)"]
    PrimFun --> |"defvjp"| ReverseBehavior["Reverse Mode Derivatives<br>(VJPs)"]
    PrimFun --> |"defjvp"| ForwardBehavior2["Forward Mode Derivatives<br>(JVPs)"]
    
    subgraph "During Execution"
        BoxedInputs["Boxed Inputs"] --> CheckTrace["Find Top Trace"]
        CheckTrace --> CreateNode["Create Node"]
        CreateNode --> ExecuteForward["Execute Forward Pass"]
        ExecuteForward --> BoxResult["Box Result"]
    end
```

Sources: [autograd/tracer.py:36-58](), [autograd/core.py:52-107](), [autograd/core.py:141-173]()

## Differentiation Modes

Autograd supports two main modes of automatic differentiation:

### Reverse Mode (VJP)

Reverse mode differentiation computes Vector-Jacobian Products (VJPs), which is more efficient when a function has many inputs and few outputs. This is typically used for gradient calculation.

Key components:
- `make_vjp`: Creates a VJP function for a given function and input
- `backward_pass`: Traverses the computational graph backwards to accumulate gradients
- `VJPNode`: Nodes in the computational graph for reverse mode
- `defvjp` and related functions: Define VJPs for primitive operations

```mermaid
graph TD
    makeVJP["make_vjp(fun, x)"] --> Trace["trace(start_node, fun, x)"]
    Trace --> EndValue["end_value, end_node"]
    
    EndValue --> CreateVJP["Create VJP function"]
    
    subgraph "When VJP is called with g"
        CallVJP["vjp(g)"] --> BackwardPass["backward_pass(g, end_node)"]
        BackwardPass --> TopoSort["toposort(end_node)"]
        TopoSort --> |"For each node"| NodeVJP["node.vjp(outgrad)"]
        NodeVJP --> UpdateGrads["Update outgrads"]
        UpdateGrads --> FinalGrad["Return final gradient"]
    end
```

Sources: [autograd/core.py:10-22](), [autograd/core.py:25-32](), [autograd/core.py:35-46]()

### Forward Mode (JVP)

Forward mode differentiation computes Jacobian-Vector Products (JVPs), which is more efficient when a function has many outputs and few inputs.

Key components:
- `make_jvp`: Creates a JVP function for a given function and input 
- `JVPNode`: Nodes in the computational graph for forward mode
- `defjvp` and related functions: Define JVPs for primitive operations

```mermaid
graph TD
    makeJVP["make_jvp(fun, x)"] --> CreateJVP["Create JVP function"]
    
    subgraph "When JVP is called with g"
        CallJVP["jvp(g)"] --> Trace["trace(start_node, fun, x)"]
        Trace --> EndValue["end_value, end_node"]
        EndValue --> |"If end_node exists"| ReturnGrad["Return end_value, end_node.g"]
        EndValue --> |"If end_node is None"| ReturnZero["Return end_value, zeros()"]
    end
```

Sources: [autograd/core.py:113-122](), [autograd/core.py:125-138]()

## Key Components and Classes

### Node and Box Hierarchy

Autograd uses a hierarchy of `Node` and `Box` classes to track operations and build computational graphs:

```mermaid
classDiagram
    class Node {
        <<abstract>>
        +parents
        +initialize_root()
        +new_root()
    }
    
    class VJPNode {
        +parents
        +vjp
        +initialize_root()
    }
    
    class JVPNode {
        +g
        +initialize_root(g)
    }
    
    class Box {
        <<abstract>>
        +_value
        +_trace
        +_node
        +register()
    }
    
    class SparseBox {
    }
    
    Node <|-- VJPNode
    Node <|-- JVPNode
    Box <|-- SparseBox
```

Sources: [autograd/tracer.py:20-33](), [autograd/tracer.py:108-132](), [autograd/core.py:35-46](), [autograd/core.py:125-138](), [autograd/core.py:302-304]()

### Vector Space Abstraction

The `VSpace` abstraction provides a uniform interface for vector operations across different data types:

```mermaid
classDiagram
    class VSpace {
        <<abstract>>
        +zeros()
        +ones()
        +standard_basis()
        +randn()
        +mut_add()
        +add()
        +scalar_mul()
        +inner_prod()
        +covector()
        +register()
    }
    
    class ArrayVSpace {
        +size
        +zeros()
        +ones()
        +standard_basis()
        ...
    }
    
    class ContainerVSpace {
        +size
        +zeros()
        +ones()
        +standard_basis()
        ...
    }
    
    VSpace <|-- ArrayVSpace
    VSpace <|-- ContainerVSpace
    ContainerVSpace <|-- ListVSpace
    ContainerVSpace <|-- TupleVSpace
    ContainerVSpace <|-- DictVSpace
```

Sources: [autograd/core.py:217-277](), [tests/test_vspaces.py]()

## Workflow for Gradient Computation

The following diagram illustrates the workflow for computing gradients with Autograd:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant API as "Convenience Wrappers"
    participant Core as "Core Differentiation"
    participant Trace as "Tracer"
    participant VJP as "VJP Computation"
    
    User->>API: Call grad(f)(x)
    API->>Core: make_vjp(f, x)
    Core->>Trace: trace(start_node, f, x)
    
    Trace->>Trace: Build computational graph
    Trace-->>Core: Return end_value, end_node
    
    Core->>User: Return vjp function (closure)
    
    User->>VJP: Call vjp(g) (implicitly)
    VJP->>VJP: backward_pass(g, end_node)
    VJP->>VJP: Traverse graph backwards
    VJP->>VJP: Compute gradients via chain rule
    VJP-->>User: Return gradients
```

Sources: [autograd/core.py:10-22](), [autograd/core.py:25-32]()

## Defining Primitives and their Derivatives

Autograd allows defining new primitive operations and their derivatives:

```mermaid
graph TD
    DefPrim["Define function"] --> ApplyPrim["Apply @primitive decorator"]
    ApplyPrim --> DefVJPs["Define VJPs with defvjp"]
    ApplyPrim --> DefJVPs["Define JVPs with defjvp"]
    
    subgraph "VJP Definition Methods"
        DefVJP["defvjp"] 
        DefVJPArgnum["defvjp_argnum"]
        DefVJPArgnums["defvjp_argnums"]
    end
    
    subgraph "JVP Definition Methods"
        DefJVP["defjvp"]
        DefJVPArgnum["defjvp_argnum"]
        DefJVPArgnums["defjvp_argnums"]
    end
```

Sources: [autograd/core.py:55-173]()

## Examples of Primitive Derivatives

The core file defines derivatives for vector space operations like addition, scalar multiplication, and inner products:

```
# Vector-Jacobian Products (VJPs)
defvjp(sparse_add, None, identity_vjp, identity_vjp)
defvjp(func(VSpace.add), None, identity_vjp, identity_vjp)
defvjp(func(VSpace.scalar_mul),
       None,
       lambda ans, vs, x, a: lambda g: vs.covector(vs.scalar_mul(vs.covector(g), a)),
       lambda ans, vs, x, a: lambda g: vs.inner_prod(g, vs.covector(x)))

# Jacobian-Vector Products (JVPs)
defjvp(sparse_add, None, identity_jvp, identity_jvp)
defjvp(func(VSpace.add), None, identity_jvp, identity_jvp)
defjvp(func(VSpace.scalar_mul), None, "same", "same")
```

Sources: [autograd/core.py:318-346]()

## Sparse Gradient Support

Autograd includes special handling for sparse gradients:

```mermaid
graph TD
    AddOutgrads["add_outgrads(prev_g, g)"] --> CheckSparse["Check if g is sparse"]
    CheckSparse --> |"If sparse"| SparseAdd["sparse_add(vs, prev_g, g)"]
    CheckSparse --> |"If not sparse"| RegularAdd["vs.add/mut_add(prev_g, g)"]
    
    SparseObj["SparseObject class"] --> SparseVSpace["Uses original value's VSpace"]
    SparseObj --> CustomMutAdd["Custom mut_add method"]
```

Sources: [autograd/core.py:184-204](), [autograd/core.py:302-316]()

## Integration with Other Components

The core differentiation engine integrates with other parts of the Autograd system:

```mermaid
graph TB
    CoreEngine["Core Differentiation Engine"] --> |"Used by"| ConvWrap["Convenience Wrappers<br>(grad, value_and_grad, etc.)"]
    CoreEngine --> |"Builds on"| VSpaceAbs["Vector Space Abstraction"]
    CoreEngine --> |"Traces"| PrimOps["Primitive Operations"]
    
    subgraph "NumPy Integration"
        PrimOps --> NumpyOps["NumPy Operations"]
        NumpyOps --> NumVJPs["NumPy VJPs"]
        NumpyOps --> NumJVPs["NumPy JVPs"]
    end
    
    subgraph "SciPy Integration"
        PrimOps --> ScipyOps["SciPy Operations"]
        ScipyOps --> ScipyVJPs["SciPy VJPs"]
    end
```

Sources: [autograd/core.py](), [autograd/tracer.py]()

## Key Functions and APIs

| Function | Purpose | File |
|----------|---------|------|
| `make_vjp(fun, x)` | Creates a VJP function for reverse-mode differentiation | [autograd/core.py:10-22]() |
| `backward_pass(g, end_node)` | Performs backward pass to compute gradients | [autograd/core.py:25-32]() |
| `make_jvp(fun, x)` | Creates a JVP function for forward-mode differentiation | [autograd/core.py:113-122]() |
| `trace(start_node, fun, x)` | Traces function execution to build computational graph | [autograd/tracer.py:9-17]() |
| `primitive(f_raw)` | Decorator to mark a function as primitive | [autograd/tracer.py:36-58]() |
| `defvjp(fun, *vjpmakers)` | Defines VJPs for a primitive function | [autograd/core.py:67-98]() |
| `defjvp(fun, *jvpfuns)` | Defines JVPs for a primitive function | [autograd/core.py:155-162]() |
| `vspace(value)` | Returns the vector space for a value | [autograd/core.py:288-299]() |

Sources: [autograd/core.py](), [autograd/tracer.py]()

## Conclusion

The Automatic Differentiation Core is the foundation of Autograd's ability to compute derivatives of arbitrary Python functions. It uses computational graph tracing, primitive operations with defined derivatives, and vector space abstractions to implement both forward-mode and reverse-mode automatic differentiation efficiently.

The core system is extensible, allowing new primitives and their derivatives to be defined, and flexible, handling different data types through the vector space abstraction.

---

# Page: Convenience Wrappers

# Convenience Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autograd/__init__.py](autograd/__init__.py)
- [autograd/test_util.py](autograd/test_util.py)
- [docs/tutorial.md](docs/tutorial.md)
- [examples/define_gradient.py](examples/define_gradient.py)
- [examples/logistic_regression.py](examples/logistic_regression.py)
- [tests/check_examples_run.sh](tests/check_examples_run.sh)
- [tests/test_core.py](tests/test_core.py)
- [tests/test_wrappers.py](tests/test_wrappers.py)

</details>



This document describes the user-facing API functions in autograd that provide a clean interface for computing derivatives of functions. These wrappers make automatic differentiation accessible without requiring deep knowledge of the internal mechanics. For information about the underlying automatic differentiation engine, see [Automatic Differentiation Core](#2.1).

## Overview

Autograd's convenience wrappers transform a function into another function that computes its derivatives. These wrappers handle the complexity of building computational graphs, tracking operations, and computing gradients through various methods like reverse-mode or forward-mode differentiation.

```mermaid
graph TD
    subgraph "User Code"
        UserF["User-Defined Function"]
    end

    subgraph "Convenience Wrappers"
        Grad["grad"]
        ValGrad["value_and_grad"]
        ElemGrad["elementwise_grad"]
        Jac["jacobian"]
        Hess["hessian"]
        HVP["make_hvp"]
        JVP["make_jvp"]
        VJP["make_vjp"]
    end

    subgraph "Core Engine"
        TraceOps["Trace Operations"]
        BuildGraph["Build Computational Graph"]
        Differentiate["Compute Derivatives"]
    end

    UserF --> Grad & ValGrad & ElemGrad & Jac & Hess & HVP & JVP & VJP
    Grad & ValGrad & ElemGrad & Jac & Hess & HVP & JVP & VJP --> TraceOps
    TraceOps --> BuildGraph --> Differentiate
```

Sources: [autograd/__init__.py:4-24](), [tests/test_wrappers.py:8-21]()

## Primary Gradient Functions

The most commonly used convenience wrappers are those that compute gradients of functions.

### grad

`grad` is the most fundamental wrapper, transforming a function into one that computes its gradient. It takes a function that maps from Rⁿ → R (must return a scalar) and returns a function that computes its gradient.

```mermaid
graph LR
    subgraph "Before Transformation"
        Input1["x"] --> Function["f(x)"] --> Output1["scalar output"]
    end
    
    subgraph "After grad Transformation"
        Input2["x"] --> GradFunction["grad(f)(x)"] --> Output2["gradient ∇f(x)"]
    end
```

Parameters:
- `fun`: Function to be differentiated
- `argnum`: Optional index or list of indices of arguments to differentiate with respect to (default: 0)
- `has_aux`: Whether the function returns a tuple where the first element is the value and the second is auxiliary data

Example:
```python
def f(x):
    return np.sum(np.sin(x))
    
df = grad(f)
x = np.array([1.0, 2.0, 3.0])
gradient = df(x)  # Computes the gradient of f at x
```

Sources: [tests/test_core.py:10-13](), [tests/test_wrappers.py:28-36](), [docs/tutorial.md:18-38]()

### value_and_grad

`value_and_grad` returns a function that computes both the value of the original function and its gradient, which is useful for optimization algorithms that need both.

Parameters:
- `fun`: Function to be differentiated
- `argnum`: Optional index or list of indices of arguments to differentiate with respect to (default: 0)
- `has_aux`: Whether the function returns auxiliary data alongside its output

Example:
```python
def f(x):
    return np.sum(np.sin(x)**2)
    
f_and_df = value_and_grad(f)
x = np.array([1.0, 2.0, 3.0])
value, gradient = f_and_df(x)  # Computes both f(x) and ∇f(x)
```

Sources: [tests/test_wrappers.py:39-51](), [tests/test_wrappers.py:88-105]()

### grad_and_aux

Similar to `value_and_grad`, but for functions that already return auxiliary data alongside their primary output.

Parameters:
- `fun`: Function that returns (value, auxiliary_data)
- `argnum`: Optional index of the argument to differentiate with respect to

Example:
```python
def f(x):
    return np.sum(np.dot(A, x)), x**2  # Returns value and aux data
    
grad_f, aux = grad_and_aux(f)(x)  # Returns gradient and aux data
```

Sources: [tests/test_wrappers.py:383-393]()

### elementwise_grad

Computes the gradient element-wise for each component of the input, which is useful for vectorized operations.

Parameters:
- `fun`: Function to be differentiated
- `argnum`: Optional index of the argument to differentiate with respect to

Example:
```python
def f(a):
    return a + np.sin(a) + np.cosh(a)
    
df = elementwise_grad(f)
a = np.array([1.0, 2.0, 3.0])
gradients = df(a)  # Computes gradient for each element separately
```

Sources: [tests/test_wrappers.py:115-136]()

## Higher-Order Derivatives

Autograd supports higher-order derivatives through dedicated convenience wrappers.

### hessian

Computes the Hessian matrix (matrix of second derivatives) of a function.

Parameters:
- `fun`: Function to be differentiated (must return a scalar)
- `argnum`: Optional index of the argument to differentiate with respect to

Example:
```python
def f(x):
    return np.dot(np.dot(x, H), x)  # Quadratic function
    
hess_f = hessian(f)
x = np.array([1.0, 2.0, 3.0])
hess_matrix = hess_f(x)  # Computes the Hessian matrix at x
```

Sources: [tests/test_wrappers.py:54-64]()

### hessian_tensor_product and hessian_vector_product

These functions compute Hessian-vector products without explicitly forming the full Hessian matrix, which is more efficient for high-dimensional inputs.

```mermaid
graph LR
    subgraph "Direct Hessian Computation"
        X1["x"] --> H["hessian(f)(x)"] --> HM["H: n×n matrix"]
        HM --> MV["H·v"] --> HVP1["Hessian-vector product"]
    end
    
    subgraph "Efficient HVP Computation"
        X2["x"] --> |"input"| HVPF["hessian_vector_product(f)"]
        V["v"] --> |"vector"| HVPF
        HVPF --> HVP2["H·v directly"]
    end
```

Parameters:
- `fun`: Function to be differentiated
- `argnum`: Optional index of the argument to differentiate with respect to

Example:
```python
def f(a):
    return np.sum(np.sin(a))
    
a = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
v = np.array([0.1, 0.2, 0.3, 0.4, 0.5])

# Full Hessian computation and then product
H = hessian(f)(a)
hvp1 = np.dot(H, v)

# Direct Hessian-vector product
hvp2 = hessian_tensor_product(f)(a, v)
# These should be the same
```

Sources: [tests/test_wrappers.py:139-169]()

## Jacobian Computations

For functions that map vectors to vectors, Jacobian matrices and related operations are essential.

### jacobian

Computes the Jacobian matrix of a function that maps from Rⁿ → Rᵐ.

Parameters:
- `fun`: Vector-valued function
- `argnum`: Optional index of the argument to differentiate with respect to

Example:
```python
def f(x):
    return np.array([x[0]**2, x[1]**3, x[0]*x[1]])
    
J = jacobian(f)
x = np.array([2.0, 3.0])
jac_matrix = J(x)  # Computes the Jacobian at x
```

Sources: [tests/test_wrappers.py:172-194]()

### tensor_jacobian_product

Computes the product of a tensor with a Jacobian matrix without explicitly forming the matrix, which is more efficient.

Parameters:
- `fun`: Vector-valued function
- `argnum`: Optional index of the argument to differentiate with respect to

Example:
```python
def f(a):
    return np.roll(np.sin(a), 1)
    
a = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
v = np.array([0.1, 0.2, 0.3, 0.4, 0.5])

# Compute tensor-Jacobian product
tjp = tensor_jacobian_product(f)(a, v)
```

Sources: [tests/test_wrappers.py:172-194]()

## Low-Level Operators

These functions provide more direct access to the underlying automatic differentiation machinery.

### make_vjp and make_jvp

Create functions that compute vector-Jacobian products (VJPs) and Jacobian-vector products (JVPs), which are the building blocks of reverse-mode and forward-mode automatic differentiation, respectively.

```mermaid
graph TD
    subgraph "Forward Mode (JVP)"
        F1["f(x)"] --> JVP["make_jvp(f)(x)(v)"]
        JVP --> JVPout["(f(x), J·v)"]
    end
    
    subgraph "Reverse Mode (VJP)"
        F2["f(x)"] --> VJP["make_vjp(f, x)"]
        VJP --> |"returns"| VJPout["(vjp_function, f(x))"]
        VJPout --> |"call with v"| FinalVJP["v·J"]
    end
```

Example:
```python
def f(x):
    return np.tanh(np.dot(A, x))
    
x = np.array([1.0, 2.0, 3.0, 4.0])
v = np.array([0.1, 0.2, 0.3, 0.4])

# Forward-mode (JVP)
jvp_fun = make_jvp(f)
_, jvp_result = jvp_fun(x)(v)  # Computes f(x) and the JVP at x in direction v

# Reverse-mode (VJP)
vjp_fun, f_x = make_vjp(f, x)
vjp_result = vjp_fun(v)  # Computes the VJP of f at x with covector v
```

Sources: [tests/test_wrappers.py:332-341](), [autograd/test_util.py:17-45]()

### make_hvp and make_ggnvp

Create functions that compute Hessian-vector products (HVPs) and generalized Gauss-Newton vector products (GGNVPs) without forming the full matrices.

Example:
```python
def f(x):
    return np.sum(np.sin(x))
    
x = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
v = np.array([0.1, 0.2, 0.3, 0.4, 0.5])

# Get HVP operator
hvp_operator = make_hvp(f)(x)[0]
hvp_result = hvp_operator(v)  # Compute Hessian-vector product
```

Sources: [tests/test_wrappers.py:147-153](), [tests/test_wrappers.py:357-380]()

## Memory Optimization

### checkpoint

The `checkpoint` wrapper allows for trading computation for memory in gradient calculations, which is useful for training large models with limited memory.

Parameters:
- `fun`: Function to be checkpointed

Example:
```python
def expensive_function(x, y):
    # Some computation intensive function
    return result
    
checkpointed_function = checkpoint(expensive_function)
# Using the checkpointed function saves memory during gradient computation
result = checkpointed_function(x, y)
```

Sources: [tests/test_wrappers.py:287-329]()

## Usage Patterns

### Optimization Example

A common use case for these convenience wrappers is in optimization algorithms:

```python
def objective(weights):
    # Your objective function
    return loss
    
# Get a function that computes both value and gradient
value_and_grad_fn = value_and_grad(objective)

# Optimization loop
weights = initialize_weights()
for i in range(num_iterations):
    value, gradient = value_and_grad_fn(weights)
    weights = weights - learning_rate * gradient
```

### Custom Gradient Example

When defining custom operations with known gradients:

```python
@primitive
def custom_op(x):
    # Your custom operation
    return result
    
def custom_op_vjp(ans, x):
    # Define the VJP for your custom operation
    return lambda g: grad_formula(g, x, ans)
    
defvjp(custom_op, custom_op_vjp)

# Now you can use grad with your custom operation
f = lambda x: custom_op(x) + np.sin(x)
df = grad(f)
```

Sources: [docs/tutorial.md:184-242](), [examples/define_gradient.py:1-57]()

## Relationship with Core System

The convenience wrappers are built on top of the core automatic differentiation engine, providing a simpler interface for common operations.

```mermaid
graph TD
    subgraph "User-Facing API Layer"
        GradAPI["grad()"]
        ValueGradAPI["value_and_grad()"]
        JacobianAPI["jacobian()"]
        HessianAPI["hessian()"]
    end
    
    subgraph "Mid-Level Operators"
        MakeVJP["make_vjp()"]
        MakeJVP["make_jvp()"]
        MakeHVP["make_hvp()"]
    end
    
    subgraph "Core Primitives Layer"
        Primitive["@primitive"]
        DefVJP["defvjp()"]
        DefJVP["defjvp()"]
        Box["Box class"]
        VSpace["Vector Space Abstraction"]
    end
    
    GradAPI & ValueGradAPI & JacobianAPI & HessianAPI --> MakeVJP & MakeJVP
    MakeVJP & MakeJVP & MakeHVP --> Primitive & DefVJP & DefJVP & Box & VSpace
```

Sources: [autograd/__init__.py:1-24](), [docs/tutorial.md:95-117]()

## Summary

Autograd's convenience wrappers provide a powerful yet simple interface for computing derivatives of functions written in Python and NumPy. They handle the complexity of tracing operations, building computational graphs, and computing derivatives efficiently, allowing users to focus on defining their mathematical models rather than deriving and implementing gradients manually.

| Wrapper | Purpose | Returns |
|---------|---------|---------|
| `grad` | Compute gradient of scalar-output function | Gradient function |
| `value_and_grad` | Compute both value and gradient | Function returning (value, gradient) |
| `elementwise_grad` | Compute gradient element-wise | Elementwise gradient function |
| `jacobian` | Compute Jacobian matrix | Jacobian function |
| `hessian` | Compute Hessian matrix | Hessian function |
| `make_vjp` | Create VJP operator | (vjp_function, output) |
| `make_jvp` | Create JVP operator | Function returning (output, jvp) |
| `checkpoint` | Memory-efficient computation | Checkpointed function |

Sources: [autograd/__init__.py:4-24](), [tests/test_wrappers.py:8-21]()

---

# Page: Vector Spaces

# Vector Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autograd/core.py](autograd/core.py)
- [autograd/numpy/numpy_boxes.py](autograd/numpy/numpy_boxes.py)
- [autograd/numpy/numpy_vspaces.py](autograd/numpy/numpy_vspaces.py)
- [autograd/tracer.py](autograd/tracer.py)
- [tests/test_vspaces.py](tests/test_vspaces.py)

</details>



## Purpose and Scope

This page explains the Vector Space abstraction (VSpace) in autograd, which provides a unified interface for mathematical operations on different types of values during automatic differentiation. VSpace enables autograd to handle diverse data types (scalars, arrays, containers) with the same core differentiation algorithm by defining how vector operations work for each type. For information about how these spaces interact with the container and box system, see [Containers and Boxes](#2.4).

## VSpace Abstraction

The Vector Space abstraction in autograd defines a set of operations that can be performed on vectors, allowing the automatic differentiation engine to work consistently across different data types. The `VSpace` class provides a generic interface for these operations.

```mermaid
classDiagram
    class VSpace {
        +zeros()
        +ones()
        +standard_basis()
        +randn()
        +mut_add(x_prev, x_new)
        +add(x_prev, x_new)
        +scalar_mul(x, a)
        +inner_prod(x, y)
        +covector(x)
    }
    VSpace <|-- ArrayVSpace
    VSpace <|-- ComplexArrayVSpace
    VSpace <|-- ContainerVSpace
    ContainerVSpace <|-- ListVSpace
    ContainerVSpace <|-- TupleVSpace
    ContainerVSpace <|-- DictVSpace
    VSpace <|-- NamedTupleVSpace
```

Sources: [autograd/core.py:217-279](), [autograd/numpy/numpy_vspaces.py:7-69]()

The `VSpace` class is an abstract base class with these key methods:

| Method | Purpose |
|--------|---------|
| `zeros()` | Creates a zero vector |
| `ones()` | Creates a vector of ones |
| `standard_basis()` | Generates standard basis vectors |
| `randn()` | Creates a random vector |
| `mut_add(x_prev, x_new)` | Mutably adds two vectors |
| `add(x_prev, x_new)` | Adds two vectors |
| `scalar_mul(x, a)` | Multiplies vector x by scalar a |
| `inner_prod(x, y)` | Computes the inner product of vectors |
| `covector(x)` | Converts a vector to its covector form |

Sources: [autograd/core.py:217-279]()

## Vector Space Registration and Lookup

Each value type in autograd needs a corresponding VSpace implementation. The system uses a registry pattern to map value types to their appropriate VSpace classes.

```mermaid
flowchart TD
    A["Value (e.g., NumPy array)"] --> B["vspace(value)"]
    B --> C{"Is type in\nVSpace.mappings?"}
    C -->|"Yes"| D["Return appropriate\nVSpace instance"]
    C -->|"No"| E{"Is value\na Box?"}
    E -->|"Yes"| F["vspace(getval(value))"]
    E -->|"No"| G["TypeError"]
```

Sources: [autograd/core.py:288-299]()

The registration of VSpace implementations happens through the `register` class method:

```python
@classmethod
def register(cls, value_type, vspace_maker=None):
    if vspace_maker:
        VSpace.mappings[value_type] = vspace_maker
    else:
        VSpace.mappings[value_type] = cls
```

And the lookup occurs in the `vspace` function:

```python
def vspace(value):
    try:
        return VSpace.mappings[type(value)](value)
    except KeyError:
        if isbox(value):
            return vspace(getval(value))
        else:
            raise TypeError(
                "Can't find vector space for value {} of type {}. Valid types are {}".format(
                    value, type(value), VSpace.mappings.keys()
                )
            )
```

Sources: [autograd/core.py:280-299]()

## Concrete VSpace Implementations

Autograd provides several concrete implementations of the VSpace abstraction for different types of values.

### Array Vector Spaces

The most common implementations are for NumPy arrays:

```mermaid
classDiagram
    class VSpace {
        +zeros()
        +ones()
        +standard_basis()
        +randn()
        +mut_add(x_prev, x_new)
        +add(x_prev, x_new)
        +scalar_mul(x, a)
        +inner_prod(x, y)
        +covector(x)
    }
    
    class ArrayVSpace {
        +shape
        +dtype
        +size
        +ndim
        -_inner_prod(x, y)
    }
    
    class ComplexArrayVSpace {
        +iscomplex = true
        -_inner_prod(x, y)
        -_covector(x)
    }
    
    VSpace <|-- ArrayVSpace
    ArrayVSpace <|-- ComplexArrayVSpace
```

Sources: [autograd/numpy/numpy_vspaces.py:7-67]()

`ArrayVSpace` handles real-valued NumPy arrays, implementing:
- `zeros()`: Returns `np.zeros(self.shape, dtype=self.dtype)`
- `ones()`: Returns `np.ones(self.shape, dtype=self.dtype)`
- `standard_basis()`: Yields unit vectors for each element in the array
- `randn()`: Returns a random array with the same shape and dtype
- `_inner_prod(x, y)`: Computes `np.dot(np.ravel(x), np.ravel(y))`

`ComplexArrayVSpace` extends `ArrayVSpace` for complex-valued arrays, with:
- Modified `_inner_prod` to use `np.real(np.dot(np.conj(np.ravel(x)), np.ravel(y)))`
- Implements `_covector` to return `np.conj(x)`
- Doubles the effective `size` since complex numbers have real and imaginary parts

Sources: [autograd/numpy/numpy_vspaces.py:7-67]()

## Vector Space Operations and Properties

Vector spaces in autograd must satisfy standard mathematical vector space axioms. The test suite verifies these properties:

1. **Associativity of addition**: `(a + b) + c = a + (b + c)`
2. **Commutativity of addition**: `a + b = b + a` 
3. **Identity element of addition**: `0 + a = a`
4. **Inverse elements of addition**: `a + (-a) = 0`
5. **Compatibility with scalar multiplication**: `a(bx) = (ab)x`
6. **Identity element of scalar multiplication**: `1x = x`
7. **Distributivity**: `a(x + y) = ax + ay` and `(a + b)x = ax + bx`

Additionally, inner product spaces require:
1. **Symmetry**: `⟨x, y⟩ = ⟨y, x⟩`
2. **Linearity**: `⟨ax, y⟩ = a⟨x, y⟩`
3. **Positive definiteness**: `⟨x, x⟩ > 0` for x ≠ 0

Sources: [tests/test_vspaces.py:10-134]()

## Role in Automatic Differentiation

Vector spaces play a crucial role in automatic differentiation by providing the necessary operations for gradient computation.

```mermaid
flowchart TD
    A["User Function"] --> B["Trace (build graph)"]
    B --> C["Forward Pass"]
    C --> D["Backward Pass"]
    
    subgraph "Vector Space Operations"
        E["zeros() - Initialize gradients"]
        F["add() - Accumulate gradients"]
        G["scalar_mul() - Scale gradients"]
        H["inner_prod() - Inner products"]
    end
    
    D --> E
    D --> F
    D --> G
    D --> H
```

Sources: [autograd/core.py:10-22](), [autograd/core.py:25-32](), [autograd/core.py:184-208]()

Key roles of VSpace in automatic differentiation:

1. **Zero initialization**: When a value doesn't contribute to the output, its gradient is initialized as zeros using `vspace(x).zeros()`.

2. **Gradient accumulation**: When multiple paths in the computational graph lead to the same variable, gradients are accumulated using `add_outgrads` which uses vector space addition.

3. **Scaling gradients**: When operations involve scalar multiplication, gradients are scaled accordingly using `scalar_mul`.

4. **Inner products**: Inner products are used in various gradient calculations, especially for operations involving dot products.

Sources: [autograd/core.py:10-22](), [autograd/core.py:25-32](), [autograd/core.py:184-208]()

## Integration with Primitive Operations

Autograd defines gradients for the VSpace operations themselves using the primitive operation system:

```mermaid
flowchart LR
    A["VSpace Methods\n(add, scalar_mul, etc.)"] --> B["Define as Primitives"]
    B --> C["Define VJPs/JVPs\nfor these primitives"]
    C --> D["Enable differentiation\nof vector operations"]
```

Sources: [autograd/core.py:318-346]()

For example, the Vector-Jacobian Products (VJPs) for vector space operations are defined:

```python
defvjp(func(VSpace.add), None, identity_vjp, identity_vjp)
defvjp(func(VSpace.mut_add), None, identity_vjp, identity_vjp)
defvjp(
    func(VSpace.inner_prod),
    None,
    lambda ans, vs, x, y: lambda g: vs.covector(vs.scalar_mul(y, g)),
    lambda ans, vs, x, y: lambda g: vs.covector(vs.scalar_mul(x, g)),
)
defvjp(func(VSpace.covector), None, lambda ans, vs, x: lambda g: vs.covector(g))
defvjp(
    func(VSpace.scalar_mul),
    None,
    lambda ans, vs, x, a: lambda g: vs.covector(vs.scalar_mul(vs.covector(g), a)),
    lambda ans, vs, x, a: lambda g: vs.inner_prod(g, vs.covector(x)),
)
```

Similarly, Jacobian-Vector Products (JVPs) are defined:

```python
defjvp(func(VSpace.mut_add), None, identity_jvp, identity_jvp)
defjvp(func(VSpace.add), None, identity_jvp, identity_jvp)
defjvp(func(VSpace.scalar_mul), None, "same", "same")
defjvp(func(VSpace.inner_prod), None, "same", "same")
defjvp(func(VSpace.covector), None, "same")
```

Sources: [autograd/core.py:318-346]()

## Relationship with Boxes

Vector spaces work closely with the Box system in autograd's tracing mechanism:

```mermaid
flowchart TD
    A["User Value"] -->|"Wrapped during tracing"| B["Box"]
    A -->|"Used for operations"| C["VSpace"]
    B -->|"Unwrapped to get value"| D["getval()"]
    D --> C
    
    subgraph "During Differentiation"
        E["Box tracks operations\nfor building computation graph"]
        F["VSpace provides operations\nfor gradient calculations"]
    end
    
    B --> E
    C --> F
```

Sources: [autograd/core.py:292-294](), [autograd/tracer.py:108-146]()

When a value is boxed during tracing, it maintains a reference to the original value. When looking up the appropriate vector space for a boxed value, autograd first unwraps the box using `getval` and then finds the vector space for the unwrapped value.

```python
def vspace(value):
    try:
        return VSpace.mappings[type(value)](value)
    except KeyError:
        if isbox(value):
            return vspace(getval(value))
        else:
            raise TypeError(...)
```

Sources: [autograd/core.py:288-299]()

## Extending with Custom Vector Spaces

To add support for a new data type in autograd, you need to:

1. Create a subclass of `VSpace` that implements the required methods
2. Register the VSpace implementation for your data type

For example, to add support for a custom matrix type:

```python
class MyMatrixVSpace(VSpace):
    def __init__(self, value):
        self.shape = value.shape
        
    def zeros(self):
        return MyMatrix.zeros(self.shape)
        
    def ones(self):
        return MyMatrix.ones(self.shape)
    
    # Implement other methods...

# Register the VSpace
MyMatrixVSpace.register(MyMatrix)
```

Sources: [autograd/core.py:217-279](), [autograd/core.py:280-286]()

## Summary

Vector spaces in autograd provide a unified interface for mathematical operations on different types of values, enabling the automatic differentiation engine to work consistently across various data types. By defining how operations like addition, scalar multiplication, and inner products work for different value types, VSpace makes it possible to compute gradients through complex computations involving diverse data structures.

---

# Page: Containers and Boxes

# Containers and Boxes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autograd/builtins.py](autograd/builtins.py)
- [tests/test_dict.py](tests/test_dict.py)
- [tests/test_list.py](tests/test_list.py)
- [tests/test_tuple.py](tests/test_tuple.py)

</details>



## Purpose

This document explains how autograd handles Python container types (lists, tuples, dictionaries) and how values are wrapped in "boxes" for operation tracing during automatic differentiation. Containers and boxes enable autograd to differentiate functions that use container types while preserving their structure in gradient computations. For information about the underlying vector space abstraction that these components rely on, see [Vector Spaces](#2.3).

## Box System Overview

In autograd, "boxes" are wrappers around values that enable operation tracing. When a function is evaluated with boxed inputs, operations on those inputs are recorded to build a computational graph for automatic differentiation.

```mermaid
graph TD
    InputValue["Input Value"] --> BoxedValue["Boxed Value"]
    BoxedValue --> Operation["Operation (e.g., indexing)"]
    Operation --> TracedOperation["Traced Operation in Graph"]
    TracedOperation --> BackPropagation["Backpropagation"]
```

Sources: [autograd/builtins.py:37-96]()

## Box Classes for Containers

For container types, autograd provides specialized box classes that implement container-specific operations:

```mermaid
graph TD
    BoxClass["Box (Base Class)"] --> SequenceBox["SequenceBox"]
    BoxClass --> DictBox["DictBox"]
    SequenceBox -. "registers" .-> TupleType["tuple_"]
    SequenceBox -. "registers" .-> ListType["list_"]
    DictBox -. "registers" .-> DictType["dict_"]
```

Sources: [autograd/builtins.py:37-96]()

The box classes implement container-specific methods that redirect to primitive operations:

| Box Class | Methods | Purpose |
|-----------|---------|---------|
| SequenceBox | `__getitem__`, `__len__`, `__add__` | Sequence operations |
| DictBox | `__getitem__`, `__len__`, `__iter__`, `items()` | Dictionary operations |

For example, when you index into a boxed sequence, the `__getitem__` method calls the `container_take` primitive, which can be traced and differentiated:

```python
class SequenceBox(Box):
    __slots__ = []
    __getitem__ = container_take
    # ... other methods
```

Sources: [autograd/builtins.py:37-56]()

## Container Operations as Primitives

Container operations are implemented as primitive operations with defined forward and gradient behavior:

```mermaid
graph LR
    ContainerOp["Container Operation (e.g., container[idx])"] --> PrimitiveFunction["Primitive Function (e.g., container_take)"]
    PrimitiveFunction --> ForwardImpl["Forward Implementation"]
    PrimitiveFunction --> GradientImpl["Gradient Implementation (VJP/JVP)"]
```

The core primitives for container operations are:

| Primitive | Purpose | Definition | Gradient |
|-----------|---------|------------|----------|
| `container_take` | Access container elements | [autograd/builtins.py:24-33]() | [autograd/builtins.py:29-33]() |
| `container_untake` | Update gradients during backpropagation | [autograd/builtins.py:99-113]() | [autograd/builtins.py:112-113]() |
| `sequence_extend_right` | Append to a sequence | [autograd/builtins.py:116-126]() | [autograd/builtins.py:121-126]() |
| `sequence_extend_left` | Prepend to a sequence | [autograd/builtins.py:129-139]() | [autograd/builtins.py:134-139]() |
| `make_sequence` | Create a new sequence | [autograd/builtins.py:142-154]() | [autograd/builtins.py:147-154]() |
| `_make_dict` | Create a new dictionary | [autograd/builtins.py:190-195]() | [autograd/builtins.py:195]() |

Sources: [autograd/builtins.py:24-195]()

## Custom Container Types

Autograd provides custom implementations of Python container types that integrate with the automatic differentiation system:

```mermaid
graph TD
    NativeTypes["Python Built-ins (tuple_, list_, dict_)"] --> CustomTypes["Autograd Types (tuple, list, dict)"]
    CustomTypes --> MakeSequence["make_sequence / _make_dict primitives"]
    MakeSequence --> Tracing["Traced Operations"]
```

For example, the custom `list` class calls the `make_sequence` primitive during initialization:

```python
class list(list_, metaclass=ListMeta):
    def __new__(cls, xs):
        return make_sequence(list_, *xs)
```

Sources: [autograd/builtins.py:157-196]()

## Vector Spaces for Containers

Each container type has a corresponding vector space implementation that defines operations like addition and multiplication:

```mermaid
graph TD
    VSpaceClass["VSpace"] --> ContainerVSpace["ContainerVSpace"]
    ContainerVSpace --> SequenceVSpace["SequenceVSpace"]
    SequenceVSpace --> TupleVSpace["TupleVSpace"]
    SequenceVSpace --> ListVSpace["ListVSpace"]
    ContainerVSpace --> DictVSpace["DictVSpace"]
    
    TupleVSpace -. "registers" .-> TupleType["tuple_"]
    ListVSpace -. "registers" .-> ListType["list_"]
    DictVSpace -. "registers" .-> DictType["dict_"]
```

Sources: [autograd/builtins.py:198-277]()

`ContainerVSpace` defines common operations for all container types:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `zeros` | Create a container of zeros | [autograd/builtins.py:207-208]() |
| `_add` | Add two containers | [autograd/builtins.py:222-223]() |
| `_scalar_mul` | Multiply container by scalar | [autograd/builtins.py:228-229]() |
| `_inner_prod` | Compute inner product | [autograd/builtins.py:231-232]() |

Specialized implementations (`SequenceVSpace`, `DictVSpace`) handle the specific structure of their container types:

```python
class SequenceVSpace(ContainerVSpace):
    def _map(self, f, *args):
        return self.seq_type(map(f, self.shape, *args))

class DictVSpace(ContainerVSpace):
    def _map(self, f, *args):
        return {k: f(vs, *[x[k] for x in args]) for k, vs in self.shape.items()}
```

Sources: [autograd/builtins.py:238-273]()

## Tracing and Gradient Flow

During automatic differentiation, the container and box system follows this flow:

```mermaid
graph TD
    InputContainer["Input Container (list, tuple, dict)"] --> BoxedContainer["Boxed Container"]
    BoxedContainer --> Function["Function Evaluation"]
    Function --> Operations["Container Operations (e.g., indexing)"]
    Operations --> Primitives["Primitive Operations"]
    Primitives --> Result["Function Result"]
    Result --> BackProp["Backpropagation"]
    BackProp --> GradContainer["Gradient Container (same structure as input)"]
```

Sources: [autograd/builtins.py:24-113]()

This flow ensures that:
1. Container operations are properly traced during the forward pass
2. Gradients flow correctly through container operations during backpropagation
3. The structure of the input container is preserved in the gradient output

## Examples

### Differentiating a Function with a List Input

```python
def fun(input_list):
    A = np.sum(np.sin(input_list[0]))
    B = np.sum(np.cos(input_list[1]))
    return A + B

grad_fun = grad(fun)
input_list = [np.array([1.0, 2.0]), np.array([3.0, 4.0])]
gradients = grad_fun(input_list)
# gradients[0] contains gradient w.r.t. input_list[0]
# gradients[1] contains gradient w.r.t. input_list[1]
```

Sources: [tests/test_list.py:27-43]()

### Differentiating a Function with a Dict Input

```python
def fun(input_dict):
    A = np.sum(np.sin(input_dict["item_1"]))
    B = np.sum(np.cos(input_dict["item_2"]))
    return A + B

grad_fun = grad(fun)
input_dict = {"item_1": np.array([1.0, 2.0]), "item_2": np.array([3.0, 4.0])}
gradients = grad_fun(input_dict)
# gradients["item_1"] contains gradient w.r.t. input_dict["item_1"]
# gradients["item_2"] contains gradient w.r.t. input_dict["item_2"]
```

Sources: [tests/test_dict.py:29-45]()

### Handling Container Methods

Autograd also supports container methods like `items()`, `values()`, and `keys()` for dictionaries:

```python
def fun(input_dict):
    A = 0.0
    for k, v in input_dict.items():
        A = A + np.sum(np.sin(v))
    return A

grad_fun = grad(fun)
input_dict = {"item_1": np.array([1.0, 2.0]), "item_2": np.array([3.0, 4.0])}
gradients = grad_fun(input_dict)
```

Sources: [tests/test_dict.py:70-93]()

## Summary

- Autograd's container and box system enables automatic differentiation to work with Python container types (lists, tuples, dictionaries)
- Boxes wrap values to enable operation tracing during the forward pass
- Container operations are implemented as primitive operations with defined gradient behavior
- Vector spaces for containers define mathematical operations needed for gradient computation
- Gradients of functions with container inputs preserve the structure of the inputs

This system allows users to write natural Python code with containers while still being able to compute gradients automatically.

---

# Page: NumPy Integration

# NumPy Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autograd/extend.py](autograd/extend.py)
- [autograd/numpy/numpy_jvps.py](autograd/numpy/numpy_jvps.py)
- [autograd/numpy/numpy_vjps.py](autograd/numpy/numpy_vjps.py)
- [autograd/numpy/numpy_wrapper.py](autograd/numpy/numpy_wrapper.py)

</details>



This page documents how autograd integrates with NumPy, enabling automatic differentiation of NumPy operations. This integration is a core component of autograd, allowing users to compute gradients of functions that use NumPy's numerical computing capabilities. For information about the core automatic differentiation system, see [Core System](#2).

## Architecture Overview

The NumPy integration in autograd consists of three main components that work together to make NumPy functions differentiable:

```mermaid
graph TD
    NumpyFunctions["NumPy Functions"] --> NumpyWrapper["numpy_wrapper.py\nWraps functions as primitives"]
    NumpyWrapper --> Primitives["Primitive Operations"]
    
    Primitives --> VJPDefs["numpy_vjps.py\nVector-Jacobian Products"]
    Primitives --> JVPDefs["numpy_jvps.py\nJacobian-Vector Products"]
    
    VJPDefs --> BackwardMode["Reverse Mode Differentiation"]
    JVPDefs --> ForwardMode["Forward Mode Differentiation"]
    
    subgraph "NumPy Integration"
        NumpyWrapper
        VJPDefs
        JVPDefs
    end
    
    BackwardMode --> Gradients["Computed Gradients"]
    ForwardMode --> Gradients
```

Sources: [autograd/numpy/numpy_wrapper.py](), [autograd/numpy/numpy_vjps.py](), [autograd/numpy/numpy_jvps.py]()

## Function Wrapping Mechanism

The NumPy integration begins with wrapping NumPy functions to make them traceable by autograd's differentiation engine.

```mermaid
flowchart LR
    NumpyModule["numpy module"] --> WrapNamespace["wrap_namespace()"]
    WrapNamespace --> Categorize["Categorize functions"]
    
    Categorize --> Traceable["Traceable functions"]
    Categorize --> NonTraceable["Non-traceable functions"]
    Categorize --> IntTypes["Integer types"]
    
    Traceable --> PrimitiveDecorator["primitive decorator"]
    NonTraceable --> NotraceDecorator["notrace_primitive decorator"]
    IntTypes --> WrapIntdtype["wrap_intdtype()"]
    
    PrimitiveDecorator --> WrappedFunctions["Differentiable NumPy functions"]
    NotraceDecorator --> NonDiffFunctions["Non-differentiable functions"]
    WrapIntdtype --> CustomIntTypes["Custom integer types"]
```

The wrapping happens in `numpy_wrapper.py`, which uses the `wrap_namespace` function to wrap all functions in the NumPy namespace. Functions are categorized as:

1. **Traceable functions**: Most NumPy functions that can be differentiated
2. **Non-traceable functions**: Functions like `ndim`, `shape` that don't need differentiation
3. **Integer types**: Special handling for NumPy integer types

Sources: [autograd/numpy/numpy_wrapper.py:23-36]()

### Special Handling for List-Input Functions

Some NumPy functions that take lists of arrays (like `concatenate`, `vstack`) need special handling:

```python
@primitive
def concatenate_args(axis, *args):
    return _np.concatenate(args, axis).view(ndarray)

concatenate = lambda arr_list, axis=0: concatenate_args(axis, *arr_list)
vstack = row_stack = lambda tup: concatenate([atleast_2d(_m) for _m in tup], axis=0)
```

These functions are reimplemented using a primitive operation `concatenate_args` that can handle variable numbers of arguments.

Sources: [autograd/numpy/numpy_wrapper.py:39-55]()

## Vector-Jacobian Products (VJPs)

Vector-Jacobian Products (VJPs) are the core of reverse-mode differentiation, which is more efficient for functions with many inputs and few outputs.

```mermaid
flowchart TD
    Function["NumPy Function"] --> DefVJP["defvjp(function, vjp_maker1, vjp_maker2, ...)"]
    
    DefVJP --> VJPFunctions["VJP Functions"]
    VJPFunctions --> SimpleOps["Simple Operations\ne.g., sin, exp, log"]
    VJPFunctions --> BinaryOps["Binary Operations\ne.g., add, multiply"]
    VJPFunctions --> Reductions["Reductions\ne.g., sum, mean, var"]
    VJPFunctions --> ReshapeOps["Reshaping Operations\ne.g., reshape, transpose"]
    VJPFunctions --> ComplexOps["Complex Operations\ne.g., dot, tensordot"]
    
    NoGrad["nograd_functions list"] --> RegisterNoTrace["register_notrace(VJPNode, fun)"]
```

The `numpy_vjps.py` file defines VJPs for NumPy functions using the `defvjp` function. VJPs specify how to compute partial derivatives during the backward pass.

For example, a simple VJP for the `sin` function:

```python
defvjp(anp.sin, lambda ans, x: lambda g: g * anp.cos(x))
```

This VJP states that the derivative of `sin(x)` with respect to `x` is `cos(x)`.

Sources: [autograd/numpy/numpy_vjps.py:154-169](), [autograd/numpy/numpy_vjps.py:12-66]()

### Non-Differentiable Functions

Some NumPy functions don't have meaningful derivatives and are explicitly marked as non-differentiable:

```python
nograd_functions = [
    anp.floor, anp.ceil, anp.round, anp.rint, anp.around, anp.fix, anp.trunc,
    anp.all, anp.any, anp.argmax, anp.argmin, ... 
]

for fun in nograd_functions:
    register_notrace(VJPNode, fun)
```

Sources: [autograd/numpy/numpy_vjps.py:12-66]()

### VJP Categories

VJPs in autograd's NumPy integration fall into several categories:

| Category | Description | Examples | Implementation Pattern |
|----------|-------------|----------|------------------------|
| Simple operations | Basic unary operations | `sin`, `exp`, `log` | Single lambda function |
| Binary operations | Operations with two inputs | `add`, `multiply`, `divide` | Two lambda functions for each input |
| Reductions | Dimension-reducing operations | `sum`, `mean`, `var` | Handle broadcasting in backward pass |
| Reshaping | Change array shapes | `reshape`, `transpose` | Inverse reshaping in backward pass |
| Linear algebra | Matrix operations | `dot`, `matmul`, `tensordot` | Complex VJPs with special handling |

Sources: [autograd/numpy/numpy_vjps.py:72-151](), [autograd/numpy/numpy_vjps.py:250-290](), [autograd/numpy/numpy_vjps.py:439-507]()

## Jacobian-Vector Products (JVPs)

Jacobian-Vector Products (JVPs) are used for forward-mode differentiation, which is more efficient for functions with few inputs and many outputs.

```mermaid
flowchart TD
    Function["NumPy Function"] --> DefJVP["defjvp(function, jvp_maker1, jvp_maker2, ...)"]
    
    DefJVP --> JVPFunctions["JVP Functions"]
    
    JVPFunctions --> Same["'same' JVPs\nJVP is same as function"]
    JVPFunctions --> Custom["Custom JVPs\nSpecial handling required"]
    
    NoGrad["nograd_functions list"] --> RegisterNoTrace["register_notrace(JVPNode, fun)"]
    
    DefLinear["def_linear(function)"] --> LinearOps["Linear Operations\ne.g., dot, matmul"]
```

The `numpy_jvps.py` file defines JVPs for NumPy functions. Many functions have a JVP that is the same as applying the function to the tangent, indicated by the "same" JVP:

```python
defjvp(anp.reshape, "same")
defjvp(anp.ravel, "same")
defjvp(anp.expand_dims, "same")
```

For functions requiring custom JVPs:

```python
defjvp(anp.sin, lambda g, ans, x: g * anp.cos(x))
```

Linear operations have a special handling:

```python
def_linear(anp.dot)
def_linear(anp.matmul)
def_linear(anp.tensordot)
```

Sources: [autograd/numpy/numpy_jvps.py:18-21](), [autograd/numpy/numpy_jvps.py:76-105](), [autograd/numpy/numpy_jvps.py:224-234]()

## ArrayBox: Tracing NumPy Operations

For autograd to trace operations, NumPy arrays need to be wrapped in a special container called `ArrayBox`:

```mermaid
flowchart LR
    NumpyArray["NumPy Array"] --> ArrayBox["ArrayBox\nWraps array for tracing"]
    ArrayBox --> WrappedFunctions["Wrapped NumPy Functions"]
    
    WrappedFunctions --> Tracing["Operation Tracing"]
    Tracing --> ComputationalGraph["Computational Graph"]
    
    ComputationalGraph --> ForwardMode["Forward Mode (JVPs)"]
    ComputationalGraph --> ReverseMode["Reverse Mode (VJPs)"]
```

When a NumPy function receives an `ArrayBox` as input, the operation is traced and added to the computational graph, enabling automatic differentiation.

Sources: [autograd/numpy/numpy_vjps.py:767]()

## Special Case: Linear Algebra Operations

Linear algebra operations such as matrix multiplication have complex VJP and JVP implementations:

```python
def matmul_vjp_0(ans, A, B):
    A_meta = anp.metadata(A)
    B_ndim = anp.ndim(B)
    return lambda g: matmul_adjoint_0(B, g, A_meta, B_ndim)

def matmul_vjp_1(ans, A, B):
    A_ndim = anp.ndim(A)
    B_meta = anp.metadata(B)
    return lambda g: matmul_adjoint_1(A, g, A_ndim, B_meta)

defvjp(anp.matmul, matmul_vjp_0, matmul_vjp_1)
```

For JVPs, linear operations have a simplified approach:

```python
def_linear(anp.matmul)
def_linear(anp.dot)
def_linear(anp.tensordot)
```

Sources: [autograd/numpy/numpy_vjps.py:595-608](), [autograd/numpy/numpy_jvps.py:224-234]()

## Integration Flow

The overall flow of NumPy integration in autograd:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant API as "Autograd API"
    participant Wrap as "NumPy Wrapper"
    participant Tracer as "Operation Tracer"
    participant VJP as "VJP Mechanism"
    participant JVP as "JVP Mechanism"
    
    User->>API: Call grad(f)(x)
    API->>Tracer: Initialize tracing
    Tracer->>Wrap: Call wrapped NumPy functions
    Wrap->>Tracer: Record operations
    
    alt Reverse Mode
        Tracer->>VJP: Build VJP nodes
        VJP->>API: Return gradient
    else Forward Mode
        Tracer->>JVP: Apply JVPs
        JVP->>API: Return gradient
    end
    
    API->>User: Return result
```

## Helper Functions

The NumPy integration uses various helper functions to support gradient computation:

1. **Unbroadcasting**: Functions like `unbroadcast`, `unbroadcast_f` handle the reversal of broadcasting in backward pass
2. **Complex number handling**: `match_complex` ensures proper handling of complex numbers
3. **Zero replacement**: `replace_zero` prevents division by zero in gradient calculations

Sources: [autograd/numpy/numpy_vjps.py:868-913]()

## Extension Points

To add support for additional NumPy functions:

1. Wrap the function using the `primitive` decorator
2. Define VJPs using `defvjp`
3. Define JVPs using `defjvp`

For functions that don't have meaningful derivatives, add them to the `nograd_functions` list.

Sources: [autograd/extend.py:1-17]()

---

# Page: NumPy Wrappers

# NumPy Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autograd/numpy/__init__.py](autograd/numpy/__init__.py)
- [autograd/numpy/numpy_wrapper.py](autograd/numpy/numpy_wrapper.py)
- [autograd/numpy/random.py](autograd/numpy/random.py)

</details>



## Purpose and Scope

This document explains how Autograd wraps NumPy functions to enable automatic differentiation. NumPy wrappers serve as the interface between Autograd's core differentiation engine and NumPy's mathematical functions, allowing users to write NumPy code that can be automatically differentiated.

For information about how Vector-Jacobian Products (VJPs) are defined for these wrapped functions, see [Vector-Jacobian Products (VJPs)](#3.2). For information about Jacobian-Vector Products (JVPs), see [Jacobian-Vector Products (JVPs)](#3.3).

Sources: [autograd/numpy/numpy_wrapper.py:1-186](), [autograd/numpy/__init__.py:1-3]()

## Overview of NumPy Wrapping

The following diagram illustrates how Autograd wraps NumPy functions to make them differentiable:

```mermaid
graph TD
    subgraph "Autograd NumPy Integration"
        User["User Code"] --> AutogradNumPy["autograd.numpy"]
        AutogradNumPy --> NumPyWrapper["numpy_wrapper.py"]
        NumPyWrapper --> |"wrap_namespace()"| WrappedFunctions["Wrapped NumPy Functions"]
        WrappedFunctions --> |"@primitive"| CoreAD["Autograd Core"]
        NumPyWrapper --> |"@notrace_primitive"| NoTraceFunc["Non-traced Functions<br>shape, ndim, etc."]
    end
    
    subgraph "Actual NumPy"
        WrappedFunctions --> Numpy["numpy"]
        NoTraceFunc --> Numpy
    end
```

Autograd creates a wrapped version of NumPy's API that enables automatic differentiation. When users import `autograd.numpy`, they get access to wrapped versions of standard NumPy functions that can be differentiated using Autograd's differentiation primitives.

Sources: [autograd/numpy/numpy_wrapper.py:23-37](), [autograd/numpy/__init__.py:1-3]()

## Core Wrapping Mechanism

### Function Wrapping Process

```mermaid
flowchart TD
    subgraph "wrap_namespace Function"
        A["NumPy Functions"] --> B{"Is it in<br>notrace_functions?"}
        B -->|"Yes"| C["Wrap with<br>notrace_primitive"]
        B -->|"No"| D{"Is it callable but<br>not a type?"}
        D -->|"Yes"| E["Wrap with<br>primitive decorator"]
        D -->|"No"| F{"Is it an integer<br>type?"}
        F -->|"Yes"| G["Wrap with<br>wrap_intdtype"]
        F -->|"No"| H["Leave unchanged<br>if primitive type"]
    end
    
    C --> Z["Wrapped NumPy API"]
    E --> Z
    G --> Z
    H --> Z
```

The core mechanism for wrapping NumPy functions is the `wrap_namespace` function, which processes each object in the NumPy namespace and applies the appropriate wrapper:

1. Functions that shouldn't be traced (e.g., shape/dimension queries) are wrapped with `notrace_primitive`
2. Callable objects (functions) are wrapped with the `primitive` decorator
3. Integer types are wrapped with `wrap_intdtype`
4. Primitive Python types are left unchanged

Sources: [autograd/numpy/numpy_wrapper.py:23-36]()

### Primitive Decorator

The `primitive` decorator is the key element in making NumPy functions differentiable. When applied to a function:

1. It registers the function as a primitive operation in Autograd's system
2. It allows defining custom Vector-Jacobian Products (VJPs) and Jacobian-Vector Products (JVPs) for the function
3. It enables tracing function calls in the computational graph

```python
# Example from code (simplified)
@primitive
def array_from_args(array_args, array_kwargs, *args):
    return _np.array(args, *array_args, **array_kwargs)
```

Sources: [autograd/numpy/numpy_wrapper.py:30](), [autograd/numpy/numpy_wrapper.py:85-92]()

### Non-traced Functions

Some NumPy functions are wrapped with `notrace_primitive` instead of `primitive`:

```python
notrace_functions = [_np.ndim, _np.shape, _np.iscomplexobj, _np.result_type]
```

These functions don't need to be differentiated because they only query metadata about arrays rather than perform calculations. The `notrace_primitive` decorator prevents Autograd from trying to trace through these functions.

Sources: [autograd/numpy/numpy_wrapper.py:13](), [autograd/numpy/numpy_wrapper.py:27-28]()

## Special Handling for List-Input Functions

NumPy functions that take lists of arrays as input require special handling in Autograd. This is because Autograd needs to trace through operations on each array in the list individually.

```mermaid
flowchart TD
    subgraph "List-Input Function Handling"
        Input["Arrays [A, B, C]"] --> CustomImpl["Custom Implementation<br>e.g., concatenate"]
        CustomImpl --> PrimitiveFunc["@primitive<br>concatenate_args"]
        PrimitiveFunc --> Output["Wrapped Result"]
    end
```

### Concatenation Functions

Autograd implements custom versions of functions like `concatenate`, `vstack`, `hstack`, and `column_stack`:

1. `concatenate` is implemented using a primitive function `concatenate_args`
2. Other stacking functions like `vstack` and `hstack` are implemented in terms of `concatenate`
3. These implementations ensure that gradients flow correctly through the operations

```python
# Example: concatenate implementation
@primitive
def concatenate_args(axis, *args):
    return _np.concatenate(args, axis).view(ndarray)

concatenate = lambda arr_list, axis=0: concatenate_args(axis, *arr_list)
```

Sources: [autograd/numpy/numpy_wrapper.py:39-65]()

### Array Creation

The `array` function receives special treatment to handle both scalar inputs and list/tuple inputs:

```python
def array(A, *args, **kwargs):
    t = builtins.type(A)
    if t in (list, tuple):
        return array_from_args(args, kwargs, *map(array, A))
    else:
        return _array_from_scalar_or_array(args, kwargs, A)
```

This recursive implementation ensures that arrays containing other arrays are properly traced. The implementation uses two primitive functions:
- `_array_from_scalar_or_array` for scalar or array inputs
- `array_from_args` for list/tuple inputs

Sources: [autograd/numpy/numpy_wrapper.py:68-92]()

### Stack and Append

Functions like `stack` and `append` are also given custom implementations that ensure they work with Autograd's tracing mechanism:

```python
def stack(arrays, axis=0):
    arrays = [array(arr) for arr in arrays]
    # ... validation code ...
    sl = (slice(None),) * axis + (None,)
    return concatenate([arr[sl] for arr in arrays], axis=axis)
```

These functions are implemented in terms of the primitive functions described above.

Sources: [autograd/numpy/numpy_wrapper.py:100-131]()

## Additional Utility Functions

### Indexing Functions

Autograd provides implementations of NumPy's indexing functions `r_` and `c_`:

```python
class r_class:
    def __getitem__(self, args):
        raw_array = _np.r_[args]
        return wrap_if_boxes_inside(raw_array, slow_op_name="r_")

r_ = r_class()
```

These implementations use the `wrap_if_boxes_inside` helper function to handle any Autograd box objects that may be inside the resulting arrays.

Sources: [autograd/numpy/numpy_wrapper.py:136-152]()

### Support Functions

Additional support functions are provided for operations not directly available in NumPy:

1. `make_diagonal`: Creates a diagonal array (complement to `np.diagonal`)
2. `metadata`: Extracts array metadata (shape, ndim, type, etc.)
3. `parse_einsum_input`: Wraps NumPy's internal einsum input parser

```python
@primitive
def make_diagonal(D, offset=0, axis1=0, axis2=1):
    # Implementation...
    return new_array
```

Sources: [autograd/numpy/numpy_wrapper.py:156-186]()

## Integration with Other NumPy Modules

Autograd also wraps NumPy's random module using the same wrapping mechanism:

```python
# In autograd/numpy/random.py
import numpy.random as npr
from .numpy_wrapper import wrap_namespace
wrap_namespace(npr.__dict__, globals())
```

This makes NumPy's random functions available in Autograd's NumPy namespace, allowing them to be used in differentiable code.

Sources: [autograd/numpy/random.py:1-6]()

## Relationship to Autograd's Core Systems

```mermaid
flowchart TD
    subgraph "Autograd Architecture"
        User["User Code"] --> AutogradNumPy["autograd.numpy"]
        AutogradNumPy --> NumPyWrappers["NumPy Wrappers"]
        NumPyWrappers --> Primitive["@primitive"]
        Primitive --> VJPs["Vector-Jacobian Products<br>(VJPs)"]
        Primitive --> JVPs["Jacobian-Vector Products<br>(JVPs)"]
        VJPs --> Gradient["Gradient Computation"]
        JVPs --> Gradient
    end
```

The NumPy wrappers form a crucial part of Autograd's architecture:

1. They provide the API that users interact with directly
2. They transform regular NumPy operations into differentiable primitives
3. They connect to the VJP and JVP definitions that provide the actual differentiation rules
4. They enable transparent computation of gradients through NumPy operations

When a user computes gradients of a function that uses NumPy operations, the wrapped functions allow Autograd to build a computational graph and apply the chain rule automatically.

Sources: [autograd/numpy/numpy_wrapper.py:1-186](), [autograd/numpy/__init__.py:1-3]()

---

# Page: Vector-Jacobian Products (VJPs)

# Vector-Jacobian Products (VJPs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autograd/extend.py](autograd/extend.py)
- [autograd/numpy/numpy_jvps.py](autograd/numpy/numpy_jvps.py)
- [autograd/numpy/numpy_vjps.py](autograd/numpy/numpy_vjps.py)
- [tests/test_numpy.py](tests/test_numpy.py)

</details>



## Purpose and Scope

This document describes Vector-Jacobian Products (VJPs) as implemented in autograd. VJPs form the foundation of reverse-mode automatic differentiation, allowing efficient computation of gradients by propagating derivative information backwards through computational graphs. For information about Jacobian-Vector Products used in forward-mode differentiation, see [Jacobian-Vector Products (JVPs)](#3.3).

Sources: [autograd/numpy/numpy_vjps.py:1-973]()

## Mathematical Background

A Vector-Jacobian Product computes the product of a vector with the Jacobian matrix of a function. For a function f: ℝⁿ → ℝᵐ, the Jacobian J is an m×n matrix of partial derivatives. The VJP at point x with vector v is defined as v^T·J.

In reverse-mode autodiff, VJPs are crucial because they allow efficient gradient computation when the output is low-dimensional (often scalar) and the input is high-dimensional - the typical case in machine learning.

```mermaid
graph LR
    subgraph "Forward Pass"
        X["Input x"] --> F["Function f"]
        F --> Y["Output y"]
    end
    
    subgraph "Backward Pass (using VJPs)"
        G["Gradient at output ∇y"] --> VJP["Vector-Jacobian Product"]
        VJP --> GX["Gradient at input ∇x"]
    end
    
    Y -.-> G
    F -.-> VJP
    X -.-> GX
```

Sources: [autograd/extend.py:1-17](), [autograd/numpy/numpy_vjps.py:73-151]()

## VJP Registration System

VJPs in autograd are defined for primitive operations using the `defvjp` function from the `autograd.extend` module. This function registers how gradients flow backwards through a particular operation.

```mermaid
graph TD
    P["Primitive Operation"] -->|"defvjp"| R["VJP Registration"]
    
    subgraph "VJP Definition"
        R --> VR["VJP Rules"]
        VR --> AR1["Rule for Arg 1"]
        VR --> AR2["Rule for Arg 2"] 
        VR --> ARN["..."]
    end
    
    subgraph "Autodiff Core"
        BP["Backward Pass"] -->|"lookup"| VR
        BP -->|"apply rule"| BP2["Gradient Propagation"]
    end
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class P,R,VR,AR1,AR2,ARN,BP,BP2 process;
```

The VJP rules are typically defined as nested functions that:
1. Take the function output and input arguments 
2. Return a function that transforms upstream gradients

Sources: [autograd/extend.py:1-17](), [autograd/numpy/numpy_vjps.py:65-146]()

## VJP Definition Patterns

### Basic Pattern

The fundamental pattern for defining VJPs is:

```python
defvjp(primitive_function, 
       lambda ans, *args, **kwargs: lambda g: vjp_formula_for_arg1,
       lambda ans, *args, **kwargs: lambda g: vjp_formula_for_arg2,
       ...)
```

Where:
- `primitive_function` is the function being differentiated
- `ans` is the output of the original function
- `args` and `kwargs` are the inputs
- `g` is the upstream gradient
- Each lambda returns a function that transforms the upstream gradient according to the chain rule

Sources: [autograd/numpy/numpy_vjps.py:73-151](), [autograd/extend.py:11-15]()

### VJP Examples by Operation Type

#### Unary Operations

```mermaid
graph LR
    subgraph "Unary Operation Example (sin)"
        X["Input x"] --> |"sin"| Y["sin(x)"]
        UG["Upstream Gradient g"] --> |"VJP: g * cos(x)"| DX["Gradient w.r.t x"]
    end
    
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class X,Y,UG,DX data;
```

For unary operations like `sin`, VJPs are defined based on the derivative:

```python
defvjp(anp.sin, lambda ans, x: lambda g: g * anp.cos(x))
```

Other examples:
```python
defvjp(anp.exp, lambda ans, x: lambda g: ans * g)
defvjp(anp.log, lambda ans, x: lambda g: g / x)
defvjp(anp.square, lambda ans, x: lambda g: g * 2 * x)
```

Sources: [autograd/numpy/numpy_vjps.py:154-185]()

#### Binary Operations

For operations with two arguments, separate VJP rules are defined for each:

```python
defvjp(
    anp.add, 
    lambda ans, x, y: unbroadcast_f(x, lambda g: g), 
    lambda ans, x, y: unbroadcast_f(y, lambda g: g)
)

defvjp(
    anp.multiply,
    lambda ans, x, y: unbroadcast_f(x, lambda g: y * g),
    lambda ans, x, y: unbroadcast_f(y, lambda g: x * g),
)
```

The `unbroadcast_f` utility handles cases where broadcasting occurred in the forward pass.

Sources: [autograd/numpy/numpy_vjps.py:73-151]()

#### Matrix Operations

For matrix operations like dot product, the VJP rules are more complex:

```python
defvjp(anp.dot, dot_vjp_0, dot_vjp_1)
```

Where specialized helper functions handle the transpositions and adjoint operations needed:

```python
def dot_vjp_0(ans, A, B):
    A_meta, B_meta = anp.metadata(A), anp.metadata(B)
    return lambda g: match_complex(A, dot_adjoint_0(B, g, A_meta, B_meta))
```

Sources: [autograd/numpy/numpy_vjps.py:646-659]()

## Handling Broadcasting and Shapes

Broadcasting is a key feature of NumPy operations where arrays of different shapes are automatically aligned. VJPs must account for this by "unbroadcasting" gradients. The `unbroadcast_f` function takes care of summing gradients across broadcast dimensions:

```python
def unbroadcast_f(target, f):
    target_meta = anp.metadata(target)
    return lambda g: unbroadcast(f(g), target_meta)
```

Sources: [autograd/numpy/numpy_vjps.py:890-893]()

## VJP Implementation Details

### Non-Differentiable Functions

Some NumPy functions are non-differentiable (e.g., `floor`, `round`). These are registered in a `nograd_functions` list:

```python
nograd_functions = [
    anp.floor, anp.ceil, anp.round, anp.rint, anp.around, anp.fix, anp.trunc,
    anp.all, anp.any, anp.argmax, anp.argmin, ...
]

for fun in nograd_functions:
    register_notrace(VJPNode, fun)
```

Sources: [autograd/numpy/numpy_vjps.py:13-66]()

### Special Cases

#### Maximum and Minimum

Special care is needed for operations like `maximum` where derivatives are undefined when inputs are equal. Autograd resolves this with the `balanced_eq` function:

```python
defvjp(
    anp.maximum,
    lambda ans, x, y: unbroadcast_f(x, lambda g: g * balanced_eq(x, ans, y)),
    lambda ans, x, y: unbroadcast_f(y, lambda g: g * balanced_eq(y, ans, x)),
)
```

Sources: [autograd/numpy/numpy_vjps.py:93-111](), [autograd/numpy/numpy_vjps.py:907-908]()

#### Reduction Operations

For operations that reduce dimensions, like `sum` or `mean`, gradients need to be repeated along the reduced dimensions:

```python
def grad_np_sum(ans, x, axis=None, keepdims=False, dtype=None):
    shape, dtype = anp.shape(x), anp.result_type(x)
    return lambda g: repeat_to_match_shape(g, shape, dtype, axis, keepdims)[0]
```

Sources: [autograd/numpy/numpy_vjps.py:439-445]()

## VJP Flow During Backwards Pass

During autodiff, VJPs are used to propagate gradients from outputs back to inputs:

```mermaid
graph TD
    F["Forward Pass <br> Build Computation Graph"] --> OP["Output Gradient (typically 1.0 for scalar output)"]
    OP --> N1["Apply VJP at Node 1"]
    N1 --> N2["Apply VJP at Node 2"]
    N2 --> N3["Apply VJP at Node 3"]
    N3 --> NN["..."]
    NN --> IG["Input Gradients"]
    
    subgraph "Node VJP Application"
        VN["VJP Node"] --> LU["Look Up VJP Rule"]
        LU --> TR["Transform Upstream Gradient"]
        TR --> PD["Propagate Downstream"]
    end
    
    classDef state fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class F,OP,N1,N2,N3,NN,IG,VN,LU,TR,PD state;
```

The VJP nodes are created during the forward pass, while the actual VJP calculations occur during the backward pass.

Sources: [autograd/numpy/numpy_vjps.py:1-973]()

## Relationship With Core Autodiff System

VJPs form a critical part of autograd's reverse-mode differentiation. The process works as follows:

1. During forward computation, a computational graph of operations is built
2. Each node in the graph has an associated VJP rule
3. During backward pass, these VJP rules are applied in reverse order
4. Each VJP transforms upstream gradients to downstream gradients according to the chain rule

```mermaid
graph LR
    subgraph "Autograd System"
        CV["Convenience <br> Wrappers"] --> CD["Core <br> Differentiation"]
        
        subgraph "Core Components"
            CD --> T["Tracer"]
            T --> BO["BoxedOperations"]
            BO --> N["Nodes"]
            N --> VP["Vector-Jacobian <br> Products"]
            N --> VJ["Jacobian-Vector <br> Products"]
        end
        
        VP --> BP["Backward Pass"]
        VJ --> FP["Forward Pass"]
    end
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class CV,CD,T,BO,N,VP,VJ,BP,FP component;
```

Sources: [autograd/extend.py:1-17](), [autograd/numpy/numpy_vjps.py:1-973]()

## Custom VJP Definition

To define a custom VJP for your own primitive function, use:

```python
@primitive
def my_function(x):
    # Implementation
    
defvjp(my_function, lambda ans, x: lambda g: g * some_derivative(x))
```

This pattern allows extending autograd's differentiation capabilities to custom operations.

Sources: [autograd/extend.py:1-17](), [autograd/numpy/numpy_vjps.py:611-621]()

## Conclusion

Vector-Jacobian Products are the foundation of reverse-mode automatic differentiation in autograd. By defining how gradients flow backward through each primitive operation, autograd can automatically differentiate arbitrary compositions of these operations. This approach:

1. Avoids explicitly constructing the Jacobian matrix
2. Has O(1) complexity with respect to the number of inputs
3. Makes it efficient for computing gradients of scalar outputs with respect to many inputs

This makes VJPs particularly well-suited for gradient-based optimization in deep learning and other machine learning applications.

Sources: [autograd/numpy/numpy_vjps.py:1-973](), [autograd/extend.py:1-17]()

---

# Page: Jacobian-Vector Products (JVPs)

# Jacobian-Vector Products (JVPs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autograd/extend.py](autograd/extend.py)
- [autograd/numpy/numpy_jvps.py](autograd/numpy/numpy_jvps.py)
- [autograd/numpy/numpy_vjps.py](autograd/numpy/numpy_vjps.py)

</details>



This page documents the implementation and use of Jacobian-Vector Products (JVPs) in Autograd. JVPs form the foundation of forward-mode automatic differentiation in the library. For information about Vector-Jacobian Products (VJPs) used in reverse-mode differentiation, see [Vector-Jacobian Products (VJPs)](#3.2).

## What are JVPs?

Jacobian-Vector Products calculate directional derivatives by multiplying the Jacobian matrix of a function by a tangent vector. In mathematical terms, for a function f: Rⁿ → Rᵐ, a JVP computes J·v where J is the m×n Jacobian matrix and v is an n-dimensional tangent vector.

```mermaid
graph LR
    subgraph "Forward Mode Differentiation (JVP)"
        Input["Input x"] --> Function["Function f"]
        TangentVector["Tangent Vector v"] --> JVP["JVP Calculation\n(J·v)"]
        Function --> Output["Output f(x)"]
        Function -.-> Jacobian["Jacobian J"]
        Jacobian --> JVP
        JVP --> DirectionalDerivative["Directional Derivative\ndf(x) in direction v"]
    end
```

Sources: [autograd/numpy/numpy_jvps.py:1-298]()

## Core Implementation

JVPs in Autograd are implemented through the `JVPNode` class and a set of registration functions. The core infrastructure for JVPs is exposed through the `extend.py` module.

```mermaid
graph TD
    subgraph "JVP Implementation Architecture"
        Primitive["primitive decorator\nin tracer.py"] --> Operation["NumPy/SciPy\nOperation"]
        Operation --> |"decorated with"| JVPRegistration["JVP Registration\ndefjvp/defjvp_argnum/def_linear"]
        JVPRegistration --> JVPNode["JVPNode class"]
        JVPNode --> ForwardPass["Forward Pass\nTracing"]
        ForwardPass --> DirectionalDerivative["Directional\nDerivative"]
    end
```

Sources: [autograd/extend.py:1-17](), [autograd/numpy/numpy_jvps.py:1-35]()

## JVP Registration Methods

Autograd provides three main methods to register JVPs for operations:

1. **defjvp**: Defines JVPs for all arguments of a function
2. **defjvp_argnum**: Defines JVPs for specific argument positions
3. **def_linear**: Special case for linear operations (JVP is the same operation)

| Registration Method | Usage | Example Operations |
|---------------------|-------|-------------------|
| `defjvp` | General operations with standard JVPs | `sin`, `exp`, `log` |
| `defjvp_argnum` | Operations with position-specific JVPs | `concatenate_args` |
| `def_linear` | Operations that are linear transformations | `dot`, `matmul`, `reshape` |

Sources: [autograd/numpy/numpy_jvps.py:20-40](), [autograd/extend.py:1-17]()

## JVP Categories in NumPy Implementation

The NumPy JVP implementations in Autograd can be categorized into several types:

### 1. Linear Operations

Linear operations like `reshape`, `transpose`, and matrix operations simply pass through the tangent vector. They're registered using `def_linear`.

```python
def_linear(anp.multiply)
def_linear(anp.cross)
def_linear(anp.inner)
def_linear(anp.matmul)
def_linear(anp.dot)
def_linear(anp.tensordot)
def_linear(anp.outer)
def_linear(anp.einsum)
```

Sources: [autograd/numpy/numpy_jvps.py:38-106](), [autograd/numpy/numpy_jvps.py:224-281]()

### 2. Elementary Operations

These are basic operations with well-defined differential rules:

```mermaid
graph TD
    subgraph "JVP Rules for Elementary Operations"
        Sin["sin(x)"] -->|"JVP"| CosDot["g · cos(x)"]
        Exp["exp(x)"] -->|"JVP"| ExpDot["g · exp(x)"]
        Log["log(x)"] -->|"JVP"| InvDot["g / x"]
        Pow["x^y"] -->|"JVP"| PowRules["g · y · x^(y-1) for x\ng · log(x) · x^y for y"]
    end
```

Sources: [autograd/numpy/numpy_jvps.py:109-149]()

### 3. Special Cases

Some operations require special handling:

- **Choosers** (max, min): Calculate derivatives at the chosen points
- **Statistical functions** (var, std): Apply specific mathematical derivations
- **Array manipulation** (sort, concatenate): Handle rearrangement of the tangent vector

Sources: [autograd/numpy/numpy_jvps.py:150-279]()

### 4. Non-differentiable Functions

Some NumPy functions are marked as non-differentiable using `register_notrace`:

```python
for fun in nograd_functions:
    register_notrace(JVPNode, fun)
```

This list includes functions like `floor`, `ceil`, `sign`, etc.

Sources: [autograd/numpy/numpy_jvps.py:20-21](), [autograd/numpy/numpy_vjps.py:11-66]()

## JVP vs. VJP: Implementation Comparison

```mermaid
graph TB
    subgraph "Forward vs. Reverse Mode"
        FunctionF["Function f: R^n → R^m"]
        
        subgraph "Forward Mode (JVP)"
            InputX["Input x (n-dim)"] -->|"Function f"| OutputY["Output y (m-dim)"]
            TangentV["Tangent v (n-dim)"] -->|"J·v"| DirectionalDeriv["Directional Derivative (m-dim)"]
        end
        
        subgraph "Reverse Mode (VJP)"
            InputX2["Input x (n-dim)"] -->|"Function f"| OutputY2["Output y (m-dim)"]
            Cotangent["Cotangent y* (m-dim)"] -->|"y*·J"| Gradient["Gradient (n-dim)"]
        end
        
        FunctionF --> InputX
        FunctionF --> InputX2
    end
```

Sources: [autograd/numpy/numpy_jvps.py:1-298](), [autograd/numpy/numpy_vjps.py:1-972]()

## Common JVP Implementations

Here are examples of JVP implementations for different types of operations:

### Binary Operations

```python
defjvp(anp.add, lambda g, ans, x, y: broadcast(g, ans), lambda g, ans, x, y: broadcast(g, ans))
defjvp(anp.subtract, lambda g, ans, x, y: broadcast(g, ans), lambda g, ans, x, y: broadcast(-g, ans))
defjvp(anp.divide, "same", lambda g, ans, x, y: -g * x / y**2)
```

The first argument function handles JVP with respect to the first input, and the second function handles JVP with respect to the second input.

### Unary Operations

```python
defjvp(anp.sin, lambda g, ans, x: g * anp.cos(x))
defjvp(anp.exp, lambda g, ans, x: ans * g)
defjvp(anp.log, lambda g, ans, x: g / x)
```

For unary operations, a single JVP function is provided.

### Special Notation

Several operations use the special notation `"same"` for their JVP, indicating that the JVP is the same operation applied to the tangent vector:

```python
defjvp(anp.reshape, "same")
defjvp(anp.transpose, "same")
defjvp(anp.sum, "same")
```

Sources: [autograd/numpy/numpy_jvps.py:41-149]()

## Broadcasting in JVPs

The `broadcast` function is used in many JVP implementations to handle broadcasting of arrays:

```python
def broadcast(x, target):
    target_shape, target_ndim, target_dtype, target_iscomplex = anp.metadata(target)
    while anp.ndim(x) < target_ndim:
        x = anp.expand_dims(x, 0)
    # More implementation details...
    return x
```

This ensures that tangent vectors are correctly shaped to match the function output.

Sources: [autograd/numpy/numpy_jvps.py:285-294]()

## When to Use JVPs vs. VJPs

JVPs (forward-mode) are more efficient when:
- The function has many outputs but few inputs
- Computing directional derivatives in specific input directions

VJPs (reverse-mode) are more efficient when:
- The function has many inputs but few outputs
- Computing full gradients

Most deep learning applications use VJPs (reverse-mode) because neural networks typically have more parameters (inputs) than outputs.

Sources: [autograd/numpy/numpy_jvps.py:1-298](), [autograd/numpy/numpy_vjps.py:1-972]()

## Utility Functions

Several utility functions support JVP calculations:

| Function | Purpose |
|----------|---------|
| `broadcast` | Ensures tangent vector has correct shape |
| `match_complex` | Handles complex number differentiation |
| `replace_zero` | Prevents division by zero |
| `balanced_eq` | Handles non-differentiable points in min/max |

Sources: [autograd/numpy/numpy_jvps.py:8-18](), [autograd/numpy/numpy_jvps.py:285-294]()

---

# Page: Linear Algebra Operations

# Linear Algebra Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autograd/numpy/linalg.py](autograd/numpy/linalg.py)
- [tests/test_linalg.py](tests/test_linalg.py)

</details>



This page documents how Autograd handles differentiation of various linear algebra operations from NumPy. These operations are essential for numerical computing, optimization algorithms, and machine learning. This document focuses specifically on the differentiation rules implemented for operations like matrix decompositions, matrix inverse, determinants, and norms.

For general information about NumPy integration with Autograd, see [NumPy Integration](#3).

## Overview of Linear Algebra Operations

Autograd provides differentiation support for the core linear algebra operations from NumPy's `linalg` module. The implementation wraps NumPy's linear algebra functions and defines custom vector-Jacobian products (VJPs) and Jacobian-vector products (JVPs) for each operation.

```mermaid
graph TD
    LinAlgModule["numpy.linalg"]
    AGLinAlg["autograd.numpy.linalg"]
    
    LinAlgModule --> |"wrapped by"| AGLinAlg
    
    AGLinAlg --> MatrixDecompositions["Matrix Decompositions"]
    AGLinAlg --> MatrixOperations["Matrix Operations"]
    AGLinAlg --> MatrixProperties["Matrix Properties"]
    
    MatrixDecompositions --> SVD["svd"]
    MatrixDecompositions --> Cholesky["cholesky"]
    MatrixDecompositions --> Eig["eig/eigh"]
    
    MatrixOperations --> Inv["inv"]
    MatrixOperations --> PInv["pinv"]
    MatrixOperations --> Solve["solve"]
    
    MatrixProperties --> Det["det/slogdet"]
    MatrixProperties --> Norm["norm"]
```

Sources: [autograd/numpy/linalg.py:1-11]()

## Implementation Approach

The linear algebra operations are implemented in Autograd using the following approach:

1. NumPy's `linalg` functions are wrapped using the `wrap_namespace` function
2. For each operation, vector-Jacobian products (VJPs) are defined using `defvjp`
3. For some operations, Jacobian-vector products (JVPs) are defined using `defjvp`
4. Mathematical formulas for derivatives are implemented based on matrix calculus

Many of the formulas used in the implementation are derived from the paper "An extended collection of matrix derivative results for forward and reverse mode algorithmic differentiation" by Mike Giles.

Sources: [autograd/numpy/linalg.py:12-16]()

## Matrix Decompositions

### Singular Value Decomposition (SVD)

The SVD decomposes a matrix A into U·Σ·V*, where U and V are orthogonal matrices and Σ is a diagonal matrix of singular values.

```mermaid
graph LR
    Matrix["Matrix A"] --> SVD["svd(A)"]
    SVD --> U["U (left singular vectors)"]
    SVD --> S["Σ (singular values)"]
    SVD --> Vt["V* (right singular vectors)"]
```

Autograd supports differentiation of SVD with respect to the input matrix. The implementation handles three cases:
- Wide matrices (m < n)
- Square matrices (m = n)
- Tall matrices (m > n)

The VJP implementation is based on the paper "Differentiating through a SVD" (https://j-towns.github.io/papers/svd-derivative.pdf).

Sources: [autograd/numpy/linalg.py:270-338](), [tests/test_linalg.py:356-537]()

### Cholesky Decomposition

Cholesky decomposition factorizes a positive-definite matrix A as A = LL*, where L is a lower triangular matrix.

The VJP for Cholesky decomposition is implemented based on Iain Murray's paper "Differentiation of the Cholesky decomposition".

Sources: [autograd/numpy/linalg.py:247-266](), [tests/test_linalg.py:336-353]()

### Eigendecomposition

Autograd supports differentiation through both `eigh` (for Hermitian matrices) and `eig` (for general matrices).

For `eigh`, the VJP implementation handles special cases for degenerate eigenvalues. For `eig`, the VJP handles complex eigenvalues and eigenvectors.

Sources: [autograd/numpy/linalg.py:180-245](), [tests/test_linalg.py:236-334]()

## Matrix Operations

### Matrix Inverse

The VJP for matrix inverse follows the mathematical formula:

∂(X⁻¹)/∂X = -X⁻ᵀ·G·X⁻ᵀ

where G is the gradient flowing back from downstream operations.

```python
def grad_inv(ans, x):
    return lambda g: -_dot(_dot(T(ans), g), T(ans))
```

Sources: [autograd/numpy/linalg.py:48-52](), [tests/test_linalg.py:37-82]()

### Pseudo-Inverse

The pseudo-inverse (Moore-Penrose inverse) generalizes matrix inverse for non-square matrices. Its VJP is more complex and follows the formula:

∂(X⁺)/∂X = -(X⁺)ᵀ·G·(X⁺)ᵀ + (X⁺)ᵀ·(X⁺)ᵀ·G·(I - X·X⁺) + (I - X⁺·X)·G·(X⁺)ᵀ·(X⁺)ᵀ

Sources: [autograd/numpy/linalg.py:55-64](), [tests/test_linalg.py:47-70]()

### Linear Solve

Autograd supports differentiation of `solve(a, b)` with respect to both `a` and `b`. The VJPs handle both the standard case and batched inputs.

Sources: [autograd/numpy/linalg.py:67-75](), [tests/test_linalg.py:84-133]()

## Matrix Properties

### Determinant

For matrix determinant, Autograd implements VJPs for both `det` and `slogdet` (sign and log-determinant). The gradient of determinant follows the formula:

∂det(X)/∂X = det(X)·(X⁻¹)ᵀ

Sources: [autograd/numpy/linalg.py:44-45](), [tests/test_linalg.py:136-166]()

### Matrix Norm

Autograd supports differentiation of several matrix norms:
- Frobenius norm (default)
- Nuclear norm (sum of singular values)
- Spectral norm
- p-norms for p > 1

The implementation handles both vectors and matrices, with optional axis arguments.

```mermaid
graph TD
    Norm["norm(x, ord, axis)"]
    Norm --> |"ord=None or 2"| Frobenius["Frobenius norm"]
    Norm --> |"ord='nuc'"| Nuclear["Nuclear norm"]
    Norm --> |"ord>1"| PNorm["p-norm"]
    
    Frobenius --> VJPFrob["g/ans * x"]
    Nuclear --> SVD["Compute SVD"] --> VJPNuc["g * u·v*"]
    PNorm --> VJPPNorm["g/ans^(ord-1) * x * |x|^(ord-2)"]
```

Sources: [autograd/numpy/linalg.py:78-177](), [tests/test_linalg.py:169-234]()

## Handling Special Cases

### Complex-Valued Matrices

Autograd correctly handles differentiation of complex-valued matrices, taking care of conjugation where necessary. This is especially important for operations like eigendecomposition and SVD where results can be complex even for real inputs.

Sources: [tests/test_linalg.py:284-301](), [tests/test_linalg.py:367-375]()

### Batched Operations

All linear algebra operations in Autograd support broadcasting and batched processing, allowing efficient computation on multiple matrices simultaneously.

Sources: [tests/test_linalg.py:259-278](), [tests/test_linalg.py:378-399]()

## Usage Examples

Here's how you can compute the gradient of a function involving linear algebra operations:

```python
import autograd.numpy as np
from autograd import grad

# Compute gradient of determinant
def f(x):
    return np.linalg.det(x)

x = np.array([[1.0, 2.0], [3.0, 4.0]])
grad_f = grad(f)
gradient = grad_f(x)  # Should be [[4.0, -3.0], [-2.0, 1.0]]

# Compute gradient of matrix norm
def g(x):
    return np.linalg.norm(x)

grad_g = grad(g)
gradient = grad_g(x)  # Should be x/norm(x)
```

## Mathematical Resources

The implementation of VJPs for linear algebra operations is based on several mathematical resources:

1. "An extended collection of matrix derivative results for forward and reverse mode algorithmic differentiation" by Mike Giles
2. "Differentiating through a SVD" by James Townsend
3. "Differentiation of the Cholesky decomposition" by Iain Murray

These resources provide the formulas used in the implementation and explain the mathematical derivations in detail.

Sources: [autograd/numpy/linalg.py:12-16](), [autograd/numpy/linalg.py:56-57](), [autograd/numpy/linalg.py:248-249]()

---

# Page: FFT Operations

# FFT Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autograd/numpy/fft.py](autograd/numpy/fft.py)
- [tests/test_fft.py](tests/test_fft.py)

</details>



This document explains how Autograd handles automatic differentiation for Fast Fourier Transform (FFT) operations. The FFT functionality in Autograd wraps NumPy's FFT module, enabling gradient-based optimization for algorithms that utilize FFT operations.

For information about other NumPy operations, see [NumPy Integration](#3), and for linear algebra operations specifically, see [Linear Algebra Operations](#3.4).

## Supported FFT Functions

Autograd supports differentiation for all standard NumPy FFT functions:

| Function Type | 1D | 2D | N-dimensional | Description |
|---------------|----|----|---------------|-------------|
| Standard FFT | `fft` | `fft2` | `fftn` | Forward Fast Fourier Transform |
| Inverse FFT | `ifft` | `ifft2` | `ifftn` | Inverse Fast Fourier Transform |
| Real FFT | `rfft` | `rfft2` | `rfftn` | FFT for real-valued input (more efficient) |
| Inverse Real FFT | `irfft` | `irfft2` | `irfftn` | Inverse FFT with real-valued output |
| Shift Operations | `fftshift` | - | - | Shifts zero-frequency component to center |
| Inverse Shift | `ifftshift` | - | - | Inverse of fftshift |

Sources: [autograd/numpy/fft.py:5-9](), [autograd/numpy/fft.py:21-94]()

## FFT Differentiation Architecture

The following diagram illustrates how FFT operations are integrated into Autograd's differentiation system:

```mermaid
graph TD
    subgraph "User Code"
        UF["User Function"]
    end
    
    subgraph "Autograd NumPy"
        UF --> FFTOp["np.fft.fft/ifft/etc"]
        FFTOp --> Primitive["primitive decorator"]
    end
    
    subgraph "Differentiation"
        Primitive --> VJP["defvjp (Vector-Jacobian Products)"]
        VJP --> |"Standard FFT"| FFTGrad["fft_grad function"]
        VJP --> |"Real FFT"| RFFTGrad["rfft_grad function"]
        VJP --> |"Inverse Real FFT"| IRFFTGrad["irfft_grad function"]
        VJP --> |"Shift Operations"| ShiftGrad["fftshift/ifftshift gradient"]
    end
    
    subgraph "Helper Functions"
        FFTGrad --> TruncPad["truncate_pad"]
        RFFTGrad --> MatchComplex["match_complex"]
        IRFFTGrad --> MakeFactors["make_rfft_factors"]
    end
```

Sources: [autograd/numpy/fft.py:14-18](), [autograd/numpy/fft.py:31-51](), [autograd/numpy/fft.py:54-74]()

## Gradient Implementation for FFT Operations

### Standard FFT Gradients

For standard FFT operations (`fft`, `ifft`, `fft2`, `ifft2`, `fftn`, `ifftn`), the gradient is implemented uniformly through the `fft_grad` function. This function works on the principle that the gradient of an FFT operation is the same FFT operation applied to the gradient of the output.

```mermaid
flowchart LR
    subgraph "Forward Pass"
        X["Input x"] --> FFT["fft(x)"] --> Y["Output y"]
    end
    
    subgraph "Backward Pass"
        dY["Gradient dy"] --> |"Same FFT function"| FFTdY["fft(dy)"] --> dX["Gradient dx"]
        TruncPad["truncate_pad"] --> dX
    end
```

The implementation handles potential size differences between input and output using the `truncate_pad` helper function, which either truncates or pads the gradient to match the shape of the original input.

Sources: [autograd/numpy/fft.py:14-28]()

### Real FFT Gradients

For real FFT operations (`rfft`, `irfft`, `rfft2`, `irfft2`, `rfftn`, `irfftn`), the gradient implementation is more complex due to the asymmetric nature of these operations (real input → complex output or complex input → real output).

#### RFFT Gradients

```mermaid
flowchart LR
    subgraph "Forward Pass"
        X["Real Input x"] --> RFFT["rfft(x)"] --> Y["Complex Output y"]
    end
    
    subgraph "Backward Pass"
        dY["Complex Gradient dy"] --> |"Apply irfft"| IRFFTdY["irfft(dy)"] --> |"Scale + Match type"| dX["Real Gradient dx"]
    end
```

The `rfft_grad` function computes the VJP for an `rfft` operation using the corresponding `irfft` function, along with appropriate scaling factors computed by `make_rfft_factors`.

Sources: [autograd/numpy/fft.py:31-51](), [autograd/numpy/fft.py:139-161]()

#### IRFFT Gradients

```mermaid
flowchart LR
    subgraph "Forward Pass"
        X["Complex Input x"] --> IRFFT["irfft(x)"] --> Y["Real Output y"]
    end
    
    subgraph "Backward Pass"
        dY["Real Gradient dy"] --> |"Apply rfft"| RFFTdY["rfft(dy)"] --> |"Scale + Match type"| dX["Complex Gradient dx"]
    end
```

The `irfft_grad` function computes the VJP for an `irfft` operation using the corresponding `rfft` function, along with appropriate scaling factors.

Sources: [autograd/numpy/fft.py:54-74](), [autograd/numpy/fft.py:139-161]()

### FFT Shift Operations

The gradients for `fftshift` and `ifftshift` are defined in a straightforward manner:

- The gradient of `fftshift` is `ifftshift` applied to the gradient
- The gradient of `ifftshift` is `fftshift` applied to the gradient

Both operations also ensure type matching with the input using the `match_complex` function.

Sources: [autograd/numpy/fft.py:89-94]()

## Helper Functions and Utilities

### truncate_pad

The `truncate_pad` function handles mismatches between input and output shapes, ensuring that gradients are properly aligned with the original input tensors. It either truncates or pads the data as needed.

```python
# truncate/pad x to have the appropriate shape
@primitive
def truncate_pad(x, shape):
    slices = [slice(n) for n in shape]
    pads = tuple(
        zip(anp.zeros(len(shape), dtype=int), anp.maximum(0, anp.array(shape) - anp.array(x.shape)))
    )
    return anp.pad(x, pads, "constant")[tuple(slices)]
```

Sources: [autograd/numpy/fft.py:97-107]()

### make_rfft_factors

The `make_rfft_factors` function computes scaling factors needed for real FFT gradients. These factors account for the compression that occurs in real FFT operations, where the output has a different shape than the input.

Sources: [autograd/numpy/fft.py:139-161]()

## Limitations and Edge Cases

The current implementation has several documented limitations:

1. **Repeated Axes**: The FFT gradient is not implemented for cases where the same axis appears multiple times in the `axes` parameter. This is checked by the `check_no_repeated_axes` function.

    ```
    ## TODO: could be made less stringent, to fail only when repeated axis has different values of s
    def check_no_repeated_axes(axes):
        axes_set = set(axes)
        if len(axes) != len(axes_set):
            raise NotImplementedError("FFT gradient for repeated axes not implemented.")
    ```

    Sources: [autograd/numpy/fft.py:110-114]()

2. **Odd-length Dimensions**: For real FFT operations, the gradient is not implemented for cases where the last dimension has odd length. This is checked by the `check_even_shape` function.

    ```
    def check_even_shape(shape):
        if shape[-1] % 2 != 0:
            raise NotImplementedError("Real FFT gradient for odd lengthed last axes is not implemented.")
    ```

    Sources: [autograd/numpy/fft.py:117-119]()

## Testing

The FFT differentiation implementation is thoroughly tested in `tests/test_fft.py`. The tests verify that the gradients computed by Autograd match numerical approximations for various FFT operations and edge cases.

Key test categories include:
- Basic functionality for all FFT types
- Operations with different normalization options (e.g., `norm="ortho"`)
- Operations on different axes
- Operations with different input/output sizes
- Edge cases and error conditions

Sources: [tests/test_fft.py:15-371]()

## Integration with Autograd

The FFT module is integrated into Autograd's NumPy wrapper system, which allows it to be used seamlessly with other Autograd functions. The following diagram illustrates how FFT operations fit into the overall Autograd architecture:

```mermaid
graph TD
    subgraph "User Code"
        UserFunc["User Function with FFT operations"]
    end

    subgraph "Autograd System"
        UserFunc --> Grad["grad (from convenience_wrappers)"]
        Grad --> MakeVJP["make_vjp"]
        MakeVJP --> TraceFFT["Traced FFT Operations"]
        
        TraceFFT --> FFTVJPs["FFT VJPs (fft.py)"]
        TraceFFT --> OtherVJPs["Other NumPy VJPs"]
        
        FFTVJPs --> BackProp["Backward Pass (core.py)"]
        OtherVJPs --> BackProp
        
        BackProp --> GradResult["Gradient Result"]
    end
```

The FFT operations are wrapped using the primitive decorator, and their VJPs are defined using the defvjp function. This allows Autograd to trace FFT operations during the forward pass and compute their gradients during the backward pass.

Sources: [autograd/numpy/fft.py:3-9]()

---

# Page: SciPy Integration

# SciPy Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autograd/scipy/__init__.py](autograd/scipy/__init__.py)
- [autograd/scipy/integrate.py](autograd/scipy/integrate.py)
- [autograd/scipy/signal.py](autograd/scipy/signal.py)
- [autograd/scipy/stats/__init__.py](autograd/scipy/stats/__init__.py)
- [autograd/scipy/stats/beta.py](autograd/scipy/stats/beta.py)
- [autograd/scipy/stats/chi2.py](autograd/scipy/stats/chi2.py)
- [autograd/scipy/stats/gamma.py](autograd/scipy/stats/gamma.py)
- [autograd/scipy/stats/poisson.py](autograd/scipy/stats/poisson.py)
- [tests/test_scipy.py](tests/test_scipy.py)

</details>



This document describes how Autograd integrates with SciPy libraries, enabling automatic differentiation for a wide range of scientific computing functions. This integration allows users to compute gradients of functions that use SciPy operations, making it possible to incorporate these operations in machine learning models and optimization algorithms.

For information about NumPy integration, see [NumPy Integration](#3).

## Overview

Autograd's SciPy integration provides automatic differentiation support for selected modules from the SciPy library, including:

- Statistical distributions (`scipy.stats`)
- Signal processing functions (`scipy.signal`)
- Special mathematical functions (`scipy.special`)
- Differential equation solvers (`scipy.integrate`)
- Linear algebra functions (`scipy.linalg`)

The integration follows the same pattern as NumPy integration but focuses on specialized scientific computing operations.

Sources: [autograd/scipy/__init__.py:1-1]()

## Architecture

The SciPy integration is organized into separate modules that mirror the structure of SciPy itself:

```mermaid
graph TD
    subgraph "Autograd SciPy Integration"
        AutogradScipy["autograd.scipy"]
        Stats["autograd.scipy.stats"]
        Signal["autograd.scipy.signal"]
        Special["autograd.scipy.special"]
        Integrate["autograd.scipy.integrate"]
        Linalg["autograd.scipy.linalg"]
        
        AutogradScipy --> Stats
        AutogradScipy --> Signal
        AutogradScipy --> Special
        AutogradScipy --> Integrate
        AutogradScipy --> Linalg
    end
    
    subgraph "Statistical Distributions"
        Stats --> Beta["beta.py"]
        Stats --> Chi2["chi2.py"]
        Stats --> Gamma["gamma.py"]
        Stats --> Norm["norm.py"]
        Stats --> Poisson["poisson.py"]
        Stats --> T["t.py"]
        Stats --> MVN["multivariate_normal.py"]
        Stats --> Dirichlet["dirichlet.py"]
    end
    
    Core["Autograd Core"] --- AutogradScipy
    User["User Code"] --> AutogradScipy
```

Sources: [autograd/scipy/__init__.py:1-1](), [autograd/scipy/stats/__init__.py:1-13]()

## Implementation Approach

The SciPy integration follows a consistent pattern across all modules:

1. Import the original SciPy function
2. Wrap it with the `primitive` decorator to mark it for differentiation
3. Define vector-Jacobian products (VJPs) using `defvjp` to specify how gradients propagate

This pattern is demonstrated in the following diagram:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Wrapper as "Autograd SciPy Wrapper"
    participant Original as "Original SciPy Function"
    participant VJP as "VJP Definition"
    
    User->>Wrapper: Call function with parameters
    Wrapper->>Original: Forward to original function
    Original-->>Wrapper: Return result
    Wrapper-->>User: Return result
    
    User->>Wrapper: Request gradient
    Wrapper->>VJP: Compute VJP for parameters
    VJP-->>Wrapper: Return gradient information
    Wrapper-->>User: Return gradient
```

Sources: [autograd/scipy/stats/chi2.py:1-25](), [autograd/scipy/stats/poisson.py:1-20]()

## Module Details

### SciPy Stats

The `scipy.stats` integration provides gradient support for various statistical distributions. Each distribution has primitives for its PDF (probability density function), log-PDF, and CDF (cumulative distribution function).

Supported distributions include:

| Distribution | Functions | File |
|--------------|-----------|------|
| Beta | pdf, logpdf, cdf | stats/beta.py |
| Chi-square | pdf, logpdf, cdf | stats/chi2.py |
| Gamma | pdf, logpdf, cdf | stats/gamma.py |
| Normal | pdf, logpdf, cdf, sf, logcdf, logsf | stats/norm.py |
| Poisson | pmf, logpmf, cdf | stats/poisson.py |
| Student's t | pdf, logpdf, cdf, logcdf | stats/t.py |
| Multivariate normal | pdf, logpdf, entropy | stats/multivariate_normal.py |
| Dirichlet | pdf, logpdf | stats/dirichlet.py |

Example implementation pattern for a distribution:

```mermaid
graph TD
    subgraph "Chi-square Distribution Implementation"
        OrigFunc["Original scipy.stats.chi2 functions"]
        Primitives["Primitives: cdf, logpdf, pdf"]
        GradFuncs["Gradient functions"]
        VJPs["Vector-Jacobian Products"]
        
        OrigFunc --> Primitives
        GradFuncs --> VJPs
        Primitives --> VJPs
    end
```

The implementation typically defines gradient functions specific to each statistical distribution, as seen in the Chi-square example:

```python
def grad_chi2_logpdf(x, df):
    return np.where(df % 1 == 0, (df - x - 2) / (2 * x), 0)
```

Sources: [autograd/scipy/stats/__init__.py:1-13](), [autograd/scipy/stats/chi2.py:1-25](), [autograd/scipy/stats/gamma.py:1-35](), [autograd/scipy/stats/beta.py:1-43](), [autograd/scipy/stats/poisson.py:1-20](), [tests/test_scipy.py:49-226]()

### SciPy Signal

The signal processing module currently focuses on the convolution operation, which is crucial for many signal processing and machine learning applications.

```mermaid
graph TD
    subgraph "Signal Module Implementation"
        Convolve["convolve function"]
        GradConvolve["grad_convolve function"]
        Helper["Helper functions:
        - einsum_tensordot
        - pad_to_full
        - parse_axes
        - compute_conv_size
        - flipped_idxs"]
        
        Convolve --> GradConvolve
        Helper --> Convolve
        Helper --> GradConvolve
    end
```

The convolution implementation is quite sophisticated, supporting:
- Multi-dimensional convolution
- Different convolution modes (full, valid)
- Arbitrary axes for convolution
- Custom dot axes for tensor operations

Sources: [autograd/scipy/signal.py:1-162](), [tests/test_scipy.py:268-327]()

### SciPy Integrate

The integration module provides differentiation support for ordinary differential equation (ODE) solvers, specifically the `odeint` function.

```mermaid
graph TD
    subgraph "Integrate Module"
        Odeint["odeint function"]
        GradOdeint["grad_odeint function"]
        ArgnumsUnpack["argnums_unpack helper"]
        
        Odeint --> GradOdeint
        ArgnumsUnpack --> Odeint
    end
```

The implementation of the gradient for `odeint` is particularly complex as it requires solving an augmented ODE system backward in time to compute the gradient. This approach is based on the adjoint sensitivity method for ODEs.

Sources: [autograd/scipy/integrate.py:1-80](), [tests/test_scipy.py:417-422]()

### SciPy Special

The special module provides differentiation for a wide range of special mathematical functions such as:
- Beta and gamma functions
- Bessel functions
- Error functions
- Polygamma functions
- Logarithm of the sum of exponentials (logsumexp)

Testing for the special functions is particularly thorough, using both the `combo_check` methodology for multiple argument functions and `unary_ufunc_check` for functions with a single argument.

Sources: [tests/test_scipy.py:229-416]()

### SciPy Linalg

The linear algebra module provides differentiation for matrix operations such as:
- Square root of a matrix (`sqrtm`)
- Sylvester equation solver (`solve_sylvester`)
- Banded matrix solver (`solve_banded`)

Because many linear algebra operations require symmetric matrices, a helper function `symmetrize_matrix_arg` is provided to ensure matrix symmetry.

Sources: [tests/test_scipy.py:424-437]()

## Testing Framework

The SciPy integration has a comprehensive testing framework that verifies the correctness of the gradients for all the implemented functions.

```mermaid
graph TD
    subgraph "SciPy Testing Framework"
        Test["test_scipy.py"]
        ComboCheck["combo_check function"]
        UnaryUfuncCheck["unary_ufunc_check function"]
        CheckGrads["check_grads function"]
        
        Test --> ComboCheck
        Test --> UnaryUfuncCheck
        Test --> CheckGrads
        
        subgraph "Test Categories"
            StatsTests["Statistical distribution tests"]
            SignalTests["Signal processing tests"]
            SpecialTests["Special function tests"]
            IntegrateTests["ODE integration tests"]
            LinalgTests["Linear algebra tests"]
        end
        
        ComboCheck --> StatsTests
        ComboCheck --> SignalTests
        ComboCheck --> SpecialTests
        ComboCheck --> IntegrateTests
        ComboCheck --> LinalgTests
    end
```

The testing utilizes several key testing utilities:

1. `combo_check`: Tests functions across various combinations of arguments
2. `unary_ufunc_check`: Tests unary universal functions
3. `check_grads`: Verifies gradient calculations against numerical approximations

Currently, the tests for SciPy functions focus on reverse-mode differentiation (VJPs) as noted in the code comment "Fwd mode not yet implemented for scipy functions".

Sources: [tests/test_scipy.py:1-33](), [tests/test_scipy.py:49-437]()

## Usage Example

Here's a simple example of how the SciPy integration might be used in practice:

```python
import autograd.numpy as np
import autograd.scipy.stats as stats
from autograd import grad

# Define a function that uses a SciPy stats distribution
def neg_log_likelihood(params, data):
    mu, sigma = params
    return -np.sum(stats.norm.logpdf(data, mu, sigma))

# Get the gradient function
grad_neg_log_likelihood = grad(neg_log_likelihood)

# Sample data and initial parameters
data = np.random.randn(100)
initial_params = np.array([0.0, 1.0])

# Compute the gradient
gradient = grad_neg_log_likelihood(initial_params, data)
```

This example demonstrates how users can leverage automatic differentiation with SciPy statistical functions for optimization problems like maximum likelihood estimation.

## Limitations

There are a few limitations to be aware of when using the SciPy integration:

1. Not all SciPy functions are supported yet - only those with defined VJPs
2. Forward-mode differentiation (JVPs) is not yet implemented for SciPy functions
3. Some functions have special constraints (e.g., certain statistical functions require positive parameters)

For functions requiring symmetric matrices, like multivariate normal distributions, use the provided `symmetrize_matrix_arg` helper to ensure proper gradient behavior.

Sources: [tests/test_scipy.py:30-33](), [tests/test_scipy.py:35-47]()

---

# Page: SciPy Stats

# SciPy Stats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autograd/scipy/__init__.py](autograd/scipy/__init__.py)
- [autograd/scipy/integrate.py](autograd/scipy/integrate.py)
- [autograd/scipy/signal.py](autograd/scipy/signal.py)
- [autograd/scipy/stats/__init__.py](autograd/scipy/stats/__init__.py)
- [autograd/scipy/stats/beta.py](autograd/scipy/stats/beta.py)
- [autograd/scipy/stats/chi2.py](autograd/scipy/stats/chi2.py)
- [autograd/scipy/stats/gamma.py](autograd/scipy/stats/gamma.py)
- [autograd/scipy/stats/poisson.py](autograd/scipy/stats/poisson.py)
- [tests/test_scipy.py](tests/test_scipy.py)

</details>



## Purpose and Scope

The SciPy Stats module in Autograd provides differentiable versions of statistical distribution functions from `scipy.stats`. It enables automatic differentiation of probability density functions (PDFs), cumulative distribution functions (CDFs), and log-PDFs for various statistical distributions. This allows for gradient-based optimization involving statistical models, which is essential for many machine learning applications.

This page explains how Autograd wraps SciPy's statistical distributions to make them differentiable. For information about other SciPy modules integrated with Autograd, see [SciPy Signal](#4.2), [SciPy Special Functions](#4.3), and [SciPy Linear Algebra](#4.4).

Sources: [autograd/scipy/stats/__init__.py:1-13]()

## Architecture Overview

The SciPy Stats module in Autograd provides differentiable wrappers around SciPy's statistical distribution functions. The architecture follows a consistent pattern across different distributions.

```mermaid
graph TD
    subgraph "Autograd SciPy Stats Module"
        A["autograd.scipy.stats"] --> B["beta"]
        A --> C["chi2"]
        A --> D["gamma"]
        A --> E["norm"]
        A --> F["poisson"]
        A --> G["t"]
        A --> H["multivariate_normal"]
        A --> I["dirichlet"]
    end

    subgraph "Distribution Implementation Pattern"
        P1["Import scipy.stats distribution"] --> P2["Define primitive wrappers"]
        P2 --> P3["Define gradient functions"]
        P3 --> P4["Register VJPs with defvjp"]
    end

    subgraph "Core Autograd System"
        AA["primitive decorator"] --> BB["defvjp"]
        BB --> CC["Automatic differentiation engine"]
    end
```

Each distribution module follows the same implementation pattern, importing the original SciPy distribution, wrapping its functions with the `primitive` decorator, defining custom gradient functions, and registering them with `defvjp`.

Sources: [autograd/scipy/stats/__init__.py:1-13](), [autograd/scipy/stats/chi2.py:1-25](), [autograd/scipy/stats/gamma.py:1-35]()

## Distribution Implementation Pattern

Each statistical distribution is implemented with a consistent pattern to enable automatic differentiation:

```mermaid
sequenceDiagram
    participant Original as "scipy.stats.distribution"
    participant Primitive as "primitive wrapper"
    participant Gradient as "gradient function"
    participant Register as "defvjp registration"
    participant User as "User Code"
    
    Original->>Primitive: Wrap functions (pdf, cdf, logpdf)
    Gradient->>Register: Define custom gradients
    Register->>Primitive: Register VJPs for primitives
    User->>Primitive: Call distribution functions
    Primitive->>Original: Forward pass
    User->>Primitive: Request gradient
    Primitive->>Gradient: Compute gradient
    Gradient->>User: Return gradient
```

The implementation typically involves three key steps:
1. Define primitive wrappers for distribution functions
2. Define gradient computation for these functions 
3. Register the gradients with `defvjp`

Sources: [autograd/scipy/stats/chi2.py:1-25](), [autograd/scipy/stats/beta.py:1-43](), [autograd/scipy/stats/gamma.py:1-35](), [autograd/scipy/stats/poisson.py:1-20]()

## Supported Distributions and Functions

The table below shows the supported distributions and their differentiable functions:

| Distribution | Supported Functions | Implementation File |
|--------------|---------------------|---------------------|
| Beta | pdf, logpdf, cdf | autograd/scipy/stats/beta.py |
| Chi-squared | pdf, logpdf, cdf | autograd/scipy/stats/chi2.py |
| Gamma | pdf, logpdf, cdf | autograd/scipy/stats/gamma.py |
| Normal | pdf, logpdf, cdf, sf, logcdf, logsf | autograd/scipy/stats/norm.py |
| Poisson | pmf, logpmf, cdf | autograd/scipy/stats/poisson.py |
| Student's t | pdf, logpdf, cdf, logcdf | autograd/scipy/stats/t.py |
| Multivariate Normal | pdf, logpdf, entropy | autograd/scipy/stats/multivariate_normal.py |
| Dirichlet | pdf, logpdf | autograd/scipy/stats/dirichlet.py |

Sources: [autograd/scipy/stats/__init__.py:1-13](), [tests/test_scipy.py:49-195]()

## Implementation Examples

Let's look at specific examples of how distributions are implemented in Autograd.

### Chi-squared Distribution

The Chi-squared distribution is implemented by wrapping the original SciPy functions and defining gradients:

```mermaid
graph TD
    subgraph "Chi-squared Implementation"
        A["scipy.stats.chi2"] --> |"wrap with primitive"| B["cdf"]
        A --> |"wrap with primitive"| C["logpdf"]
        A --> |"wrap with primitive"| D["pdf"]
        E["grad_chi2_logpdf function"] --> |"provides gradient for"| C
        E --> |"provides gradient for"| D
        F["custom gradient function"] --> |"provides gradient for"| B
        B --> |"register with"| G["defvjp"]
        C --> |"register with"| G
        D --> |"register with"| G
    end
```

The Chi-squared module defines a custom gradient function `grad_chi2_logpdf` which computes the derivative of the log probability density with respect to the input. This gradient function is then used when registering vector-Jacobian products (VJPs) for both `logpdf` and `pdf` functions.

Sources: [autograd/scipy/stats/chi2.py:1-25]()

### Beta Distribution

The Beta distribution implementation shows how gradients are defined for multiple parameters:

```mermaid
graph TD
    subgraph "Beta Distribution Implementation"
        A["scipy.stats.beta"] --> |"wrap with primitive"| B["cdf"]
        A --> |"wrap with primitive"| C["logpdf"]
        A --> |"wrap with primitive"| D["pdf"]
        
        E["grad_beta_logpdf_arg0"] --> |"gradient w.r.t. x"| C
        F["grad_beta_logpdf_arg1"] --> |"gradient w.r.t. a"| C
        G["grad_beta_logpdf_arg2"] --> |"gradient w.r.t. b"| C
        
        E --> |"gradient for"| D
        F --> |"gradient for"| D
        G --> |"gradient for"| D
        
        H["custom cdf gradient"] --> |"gradient for"| B
    end
```

The Beta distribution defines three separate gradient functions, one for each argument (x, a, b). This allows differentiation with respect to all parameters of the distribution.

Sources: [autograd/scipy/stats/beta.py:1-43]()

## Testing Framework

The SciPy Stats module is thoroughly tested using Autograd's testing utilities. Tests verify that gradients computed by automatic differentiation match numerical approximations.

```mermaid
graph TD
    subgraph "SciPy Stats Testing"
        A["combo_check"] --> B["Tests across multiple args"]
        C["check_grads"] --> D["Validates gradients"]
        E["Test cases for each distribution"] --> F["pdf, cdf, logpdf tests"]
        E --> G["Broadcasts tests"]
        E --> H["Edge case tests"]
    end
```

The testing framework uses several key components:
- `combo_check`: Tests functions over a range of argument combinations
- `check_grads`: Verifies automatic gradients against numerical approximations
- Broadcast testing: Ensures functions work correctly with array broadcasting
- Edge case testing: Tests distributions with specific parameter values

Sources: [tests/test_scipy.py:49-195]()

## Practical Applications

The differentiable statistical distributions enable a variety of applications:

1. **Maximum Likelihood Estimation**: Gradient-based optimization of likelihood functions
2. **Variational Inference**: Optimization of variational lower bounds for Bayesian models
3. **Probabilistic Programming**: Building differentiable probabilistic models
4. **Statistical Modeling**: Gradient-based parameter estimation in statistical models

## Implementation Details

### VJP Registration Pattern

Each distribution follows a common pattern for registering vector-Jacobian products (VJPs):

```mermaid
graph TD
    subgraph "VJP Registration Pattern"
        A["defvjp for cdf"] --> B["Registers gradient for x"]
        C["defvjp for logpdf"] --> D["Registers gradient for all arguments"]
        E["defvjp for pdf"] --> F["Registers gradient for all arguments"]
        
        G["unbroadcast_f"] --> H["Handles array broadcasting"]
        
        I["lambda functions"] --> J["Compose gradients"]
    end
```

The VJP registration uses `unbroadcast_f` to handle array broadcasting, and lambda functions to compose gradients in a way that works with Autograd's reverse-mode differentiation.

Sources: [autograd/scipy/stats/beta.py:25-43](), [autograd/scipy/stats/chi2.py:16-25](), [autograd/scipy/stats/gamma.py:21-35](), [autograd/scipy/stats/poisson.py:16-20]()

### Gradient Function Implementation

The gradient functions implement analytical derivatives of log-probability density functions:

```mermaid
graph TD
    subgraph "Gradient Function Implementation"
        A["grad_beta_logpdf_arg0"] --> B["Derivative w.r.t. x"]
        C["grad_beta_logpdf_arg1"] --> D["Derivative w.r.t. a"]
        E["grad_beta_logpdf_arg2"] --> F["Derivative w.r.t. b"]
        
        G["Special functions"] --> H["psi (digamma)"]
        G --> I["beta function"]
        
        J["Mathematical operations"] --> K["log, power, etc."]
    end
```

The gradient functions use mathematical operations and special functions from Autograd's NumPy and SciPy implementations. Many gradients involve digamma functions (psi) and other special functions.

Sources: [autograd/scipy/stats/beta.py:13-22](), [autograd/scipy/stats/gamma.py:13-18](), [autograd/scipy/stats/chi2.py:13-14]()

## Conclusion

The SciPy Stats module in Autograd provides differentiable versions of statistical distributions from SciPy, enabling gradient-based optimization involving probability distributions. This is achieved through a consistent pattern of wrapping original SciPy functions, defining custom gradient functions, and registering them with Autograd's differentiation system.

The module supports a wide range of distributions and is thoroughly tested to ensure correctness of gradients. It's an essential component for many machine learning applications that involve statistical modeling.

---

# Page: SciPy Signal

# SciPy Signal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autograd/scipy/signal.py](autograd/scipy/signal.py)
- [tests/test_scipy.py](tests/test_scipy.py)

</details>



## Purpose and Scope

This document describes the automatic differentiation capabilities provided for `scipy.signal` functions in the autograd library. The module enables computing gradients of signal processing operations, particularly convolution. For information about other SciPy module integrations in autograd, see [SciPy Stats](#4.1), [SciPy Special Functions](#4.3), and [SciPy Linear Algebra](#4.4).

Sources: [autograd/scipy/signal.py:1-163]()

## Overview

The `autograd.scipy.signal` module implements automatic differentiation for signal processing operations from SciPy. Currently, it primarily focuses on a generalized N-dimensional convolution operation that supports various modes and axis configurations.

```mermaid
graph TD
    subgraph "autograd.scipy.signal"
        convolve["convolve()"]
        grad_convolve["grad_convolve()"]
        supporting["Supporting Functions"]
    end
    
    convolve -->|"uses"| supporting
    grad_convolve -->|"computes gradient of"| convolve
    
    subgraph "Supporting Functions"
        einsum_tensordot["einsum_tensordot()"]
        pad_to_full["pad_to_full()"]
        parse_axes["parse_axes()"]
        compute_conv_size["compute_conv_size()"]
        flipped_idxs["flipped_idxs()"]
    end
    
    subgraph "Core System"
        primitive["@primitive decorator"]
        defvjp["defvjp()"]
    end
    
    primitive -->|"marks as"| convolve
    defvjp -->|"defines gradient for"| convolve
```

Sources: [autograd/scipy/signal.py:1-163]()

## Convolution Implementation

The central function in this module is `convolve`, which performs a generalized N-dimensional convolution operation with configurable axes for convolution and dot product. It supports both "full" and "valid" convolution modes.

### Key Features

- **Generalized N-dimensional convolution**: Can convolve along any specified axes
- **Flexible axis specification**: Separate axes can be specified for convolution and dot product
- **Multiple modes**: Supports "full" and "valid" convolution modes
- **Automatic handling of array order**: Automatically determines the optimal order for convolution

```mermaid
flowchart TD
    start["convolve(A, B, axes, dot_axes, mode)"]
    check_mode["Check if mode is valid"]
    check_order["Check if arrays need to be swapped"]
    swap["Swap A and B, and call convolve recursively"]
    pad["Pad B to full size if mode='full'"]
    create_view["Create strided view of B"]
    flip_A["Flip A along convolution axes"]
    tensordot["Perform tensor dot product using einsum"]
    result["Return result"]
    
    start --> check_mode
    check_mode --> check_order
    check_order -->|"Yes"| swap
    check_order -->|"No"| pad
    pad --> create_view
    create_view --> flip_A
    flip_A --> tensordot
    tensordot --> result
    swap --> result
```

Sources: [autograd/scipy/signal.py:10-43]()

### Implementation Details

1. **Array Views**: The implementation uses NumPy's `as_strided` to create views of the input arrays without copying data.

2. **Tensor Dot Product**: The core computation is performed using `einsum_tensordot`, which efficiently computes tensor dot products using NumPy's `einsum`.

3. **Padding**: For "full" convolution mode, the `pad_to_full` function pads the arrays appropriately.

4. **Axis Parsing**: The `parse_axes` function organizes the convolution, dot product, and ignored axes.

Sources: [autograd/scipy/signal.py:46-116]()

## Gradient Computation

The module defines vector-Jacobian products (VJPs) for the `convolve` function, enabling reverse-mode automatic differentiation. The gradient computation function `grad_convolve` calculates the gradient with respect to either the first or second argument of `convolve`.

### Gradient Implementation

The gradient of a convolution operation is itself a convolution operation, but with specific transformations:

1. **For gradient w.r.t. first input**: Convolve the gradient with a flipped version of the second input
2. **For gradient w.r.t. second input**: Convolve the gradient with a flipped version of the first input
3. **Mode transformation**: The mode of the convolution changes between the forward and backward passes:
   - "full" mode in forward pass becomes "valid" mode in backward pass
   - "valid" mode in forward pass becomes either "full" or "valid" mode in backward pass, depending on input sizes

```mermaid
flowchart TD
    subgraph "Forward Pass"
        conv["convolve(A, B, mode='full' or 'valid')"]
    end
    
    subgraph "Backward Pass (grad wrt A)"
        grad_A["convolve(gradient, flipped(B), mode=new_mode)"]
    end
    
    subgraph "Backward Pass (grad wrt B)"
        grad_B["convolve(gradient, flipped(A), mode=new_mode)"]
    end
    
    conv -->|"compute gradient"| grad_A
    conv -->|"compute gradient"| grad_B
```

Sources: [autograd/scipy/signal.py:126-162]()

## Usage Examples

The `convolve` function supports a variety of use cases, from simple 1D convolution to complex multi-dimensional operations with custom axis configurations.

### Basic Convolution

```python
import autograd.numpy as np
import autograd.scipy.signal as signal

# 1D convolution
a = np.array([1, 2, 3, 4])
b = np.array([0.5, 0.5])
result = signal.convolve(a, b, mode="full")  # [0.5, 1.5, 2.5, 3.5, 2.0]
```

### Multi-dimensional Convolution

The function can handle convolution along any specified axes of multi-dimensional arrays.

```python
# 2D convolution
a = np.array([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
b = np.array([[0.5, 0.5], [0.5, 0.5]])
result = signal.convolve(a, b, mode="valid")  # 2D convolution result
```

### Custom Axis Convolution

You can specify which axes to convolve along and which axes to use for dot products.

```python
# Convolve along specific axes
a = np.array([[[1, 2], [3, 4]], [[5, 6], [7, 8]]])  # Shape: (2, 2, 2)
b = np.array([[[0.1, 0.2], [0.3, 0.4]], [[0.5, 0.6], [0.7, 0.8]]])  # Shape: (2, 2, 2)
result = signal.convolve(a, b, axes=([0], [1]), mode="valid")
```

Sources: [tests/test_scipy.py:269-327]()

## Testing

The module is thoroughly tested with a variety of test cases in `tests/test_scipy.py`. The tests verify:

1. Basic convolution functionality in 1D and 2D
2. Generalized convolution with custom axis specifications
3. Gradient correctness via finite difference checks

| Test Function | Description |
|---------------|-------------|
| `test_convolve_generalization` | Tests complex convolution scenarios with custom axes |
| `test_convolve` | Tests basic 1D convolution |
| `test_convolve_2d` | Tests 2D convolution |
| `test_convolve_ignore` | Tests convolution with ignored axes |
| `test_convolve_ignore_dot` | Tests convolution with custom dot axes |

Sources: [tests/test_scipy.py:269-327]()

## Limitations

The current implementation has some limitations:

1. Only "full" and "valid" convolution modes are supported; "same" mode is defined but not fully implemented
2. Forward-mode differentiation is not supported for SciPy functions, only reverse-mode differentiation is available

Sources: [autograd/scipy/signal.py:12-13](), [tests/test_scipy.py:30-33]()

---

# Page: SciPy Special Functions

# SciPy Special Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autograd/scipy/signal.py](autograd/scipy/signal.py)
- [autograd/scipy/special.py](autograd/scipy/special.py)
- [tests/test_scipy.py](tests/test_scipy.py)

</details>



## Purpose and Scope

This page documents the integration of SciPy's special mathematical functions into Autograd's automatic differentiation framework. It covers how these functions are wrapped, how their derivatives are defined, and how they're tested. This implementation allows users to differentiate mathematical expressions that include special functions like Bessel functions, error functions, gamma functions, and others.

For information about other SciPy integrations, see related pages for [SciPy Stats](#4.1), [SciPy Signal](#4.2), and [SciPy Linear Algebra](#4.4).

## Overview of SciPy Special Functions in Autograd

The Autograd library provides differentiable versions of many SciPy special functions by wrapping the original functions and defining their vector-jacobian products (VJPs) for reverse-mode differentiation. This enables automatic differentiation through complex mathematical expressions involving these special functions.

```mermaid
graph TD
    subgraph "Autograd Core"
        Core["Core Differentiation Engine"]
        Primitives["Primitive Operations"]
        VJPDefinitions["VJP Definitions"]
    end

    subgraph "SciPy Integration"
        ScipySpecial["scipy.special Functions"]
        WrappedFunctions["Wrapped Special Functions"]
        CustomVJPs["Custom VJPs for Special Functions"]
    end

    User["User Code"] --> WrappedFunctions
    WrappedFunctions --> Primitives
    ScipySpecial --> WrappedFunctions
    Primitives --> Core
    CustomVJPs --> VJPDefinitions
    VJPDefinitions --> Core
```

Sources: [autograd/scipy/special.py:1-148]()

## Supported Functions

Autograd implements differentiable versions of many special functions from SciPy's special module. These functions are organized into several categories:

```mermaid
graph TD
    SpecialFunctions["SciPy Special Functions"]
    
    SpecialFunctions --> BetaFunctions["Beta Functions"]
    SpecialFunctions --> GammaFunctions["Gamma Functions"]
    SpecialFunctions --> BesselFunctions["Bessel Functions"]
    SpecialFunctions --> ErrorFunctions["Error Functions"]
    SpecialFunctions --> LogitExpit["Logit/Expit Functions"]
    SpecialFunctions --> LogSumExp["LogSumExp"]
    
    BetaFunctions --> beta["beta"]
    BetaFunctions --> betainc["betainc"]
    BetaFunctions --> betaln["betaln"]
    
    GammaFunctions --> polygamma["polygamma"]
    GammaFunctions --> psi["psi/digamma"]
    GammaFunctions --> gamma["gamma"]
    GammaFunctions --> gammaln["gammaln"]
    GammaFunctions --> gammainc["gammainc"]
    GammaFunctions --> gammaincc["gammaincc"]
    GammaFunctions --> gammasgn["gammasgn"]
    GammaFunctions --> rgamma["rgamma"]
    GammaFunctions --> multigammaln["multigammaln"]
    
    BesselFunctions --> FirstKind["First Kind (j)"]
    BesselFunctions --> SecondKind["Second Kind (y)"]
    BesselFunctions --> Modified["Modified Bessel"]
    
    FirstKind --> j0["j0"]
    FirstKind --> j1["j1"]
    FirstKind --> jn["jn"]
    
    SecondKind --> y0["y0"]
    SecondKind --> y1["y1"]
    SecondKind --> yn["yn"]
    
    Modified --> i0["i0"]
    Modified --> i1["i1"]
    Modified --> iv["iv"]
    Modified --> ive["ive"]
    
    ErrorFunctions --> erf["erf"]
    ErrorFunctions --> erfc["erfc"]
    ErrorFunctions --> erfinv["erfinv"]
    ErrorFunctions --> erfcinv["erfcinv"]
    
    LogitExpit --> logit["logit"]
    LogitExpit --> expit["expit"]
```

Sources: [autograd/scipy/special.py:7-134]()

### Beta Functions

| Function | Description | Implementation |
|----------|-------------|----------------|
| `beta` | Beta function | [autograd/scipy/special.py:8]() |
| `betainc` | Incomplete beta function | [autograd/scipy/special.py:9]() |
| `betaln` | Natural logarithm of the beta function | [autograd/scipy/special.py:10]() |

Sources: [autograd/scipy/special.py:8-28]()

### Gamma Functions

| Function | Description | Implementation |
|----------|-------------|----------------|
| `polygamma` | Polygamma function | [autograd/scipy/special.py:31]() |
| `psi`/`digamma` | Psi (digamma) function - derivative of gammaln | [autograd/scipy/special.py:32-33]() |
| `gamma` | Gamma function | [autograd/scipy/special.py:34]() |
| `gammaln` | Natural logarithm of the gamma function | [autograd/scipy/special.py:35]() |
| `gammainc` | Incomplete gamma function | [autograd/scipy/special.py:36]() |
| `gammaincc` | Complemented incomplete gamma function | [autograd/scipy/special.py:37]() |
| `gammasgn` | Sign of the gamma function | [autograd/scipy/special.py:38]() |
| `rgamma` | Reciprocal gamma function | [autograd/scipy/special.py:39]() |
| `multigammaln` | Logarithm of the multivariate gamma function | [autograd/scipy/special.py:40]() |

Sources: [autograd/scipy/special.py:31-65]()

### Bessel Functions

| Function | Description | Implementation |
|----------|-------------|----------------|
| `j0`, `j1`, `jn` | Bessel functions of the first kind | [autograd/scipy/special.py:69-74]() |
| `y0`, `y1`, `yn` | Bessel functions of the second kind | [autograd/scipy/special.py:70-74]() |
| `i0`, `i1`, `iv`, `ive` | Modified Bessel functions | [autograd/scipy/special.py:85-93]() |

Sources: [autograd/scipy/special.py:69-93]()

### Error Functions

| Function | Description | Implementation |
|----------|-------------|----------------|
| `erf` | Error function | [autograd/scipy/special.py:97]() |
| `erfc` | Complementary error function | [autograd/scipy/special.py:98]() |
| `erfinv` | Inverse error function | [autograd/scipy/special.py:106]() |
| `erfcinv` | Inverse complementary error function | [autograd/scipy/special.py:107]() |

Sources: [autograd/scipy/special.py:96-110]()

### Logit and Expit Functions

| Function | Description | Implementation |
|----------|-------------|----------------|
| `logit` | Logit function: log(x/(1-x)) | [autograd/scipy/special.py:113]() |
| `expit` | Expit function: 1/(1+exp(-x)) (logistic sigmoid) | [autograd/scipy/special.py:114]() |

Sources: [autograd/scipy/special.py:113-117]()

### LogSumExp Function

The `logsumexp` function computes the log of the sum of exponentials of input elements. It's implemented with both forward-mode and reverse-mode differentiation support.

Sources: [autograd/scipy/special.py:120-147]()

## Implementation Mechanism

### Primitive Wrapping Pattern

Each special function from SciPy is wrapped using Autograd's `primitive` decorator, which marks it as a primitive operation in the computational graph. Then, vector-jacobian products (VJPs) are defined for reverse-mode differentiation using `defvjp`.

```mermaid
graph LR
    subgraph "SciPy Special Function Integration"
        Original["Original SciPy Function"]
        Primitive["Apply primitive decorator"]
        VJP["Define VJP using defvjp"]
        Differentiable["Differentiable Function"]
        
        Original --> Primitive
        Primitive --> VJP
        VJP --> Differentiable
    end
```

Sources: [autograd/scipy/special.py:8-10](), [autograd/scipy/special.py:12-28]()

### Example: Beta Function Implementation

Here's how the beta function and its derivatives are implemented:

```
beta = primitive(scipy.special.beta)

defvjp(
    beta,
    lambda ans, a, b: unbroadcast_f(a, lambda g: g * ans * (psi(a) - psi(a + b))),
    lambda ans, a, b: unbroadcast_f(b, lambda g: g * ans * (psi(b) - psi(a + b))),
)
```

The implementation:
1. Wraps the original SciPy function with `primitive`
2. Defines VJPs for both arguments using `defvjp`
3. Uses mathematical formulas for derivatives (e.g., using psi functions for the beta function derivative)

Sources: [autograd/scipy/special.py:8](), [autograd/scipy/special.py:12-16]()

## Special Case: LogSumExp

The `logsumexp` function is unique among the special functions as it has both reverse-mode (VJP) and forward-mode (JVP) implementations:

```
logsumexp = primitive(scipy.special.logsumexp)

defvjp(logsumexp, make_grad_logsumexp)  # Reverse-mode
defjvp(logsumexp, fwd_grad_logsumexp)   # Forward-mode
```

This makes it one of the few SciPy special functions that supports both differentiation modes.

Sources: [autograd/scipy/special.py:120](), [autograd/scipy/special.py:134](), [autograd/scipy/special.py:147]()

## Testing Framework

The special functions are tested using the `combo_check` and `unary_ufunc_check` utilities, which verify that the gradients calculated by Autograd match numerical approximations.

```mermaid
graph TD
    subgraph "Testing Special Functions"
        Test["Test Function"]
        ComboCheck["combo_check"]
        UnaryCheck["unary_ufunc_check"]
        AutogradGrad["Autograd Gradient"]
        NumericGrad["Numerical Gradient"]
        Compare["Compare Results"]
        
        Test --> ComboCheck
        Test --> UnaryCheck
        ComboCheck --> AutogradGrad
        ComboCheck --> NumericGrad
        UnaryCheck --> AutogradGrad
        UnaryCheck --> NumericGrad
        AutogradGrad --> Compare
        NumericGrad --> Compare
    end
```

Sources: [tests/test_scipy.py:329-415]()

### Testing Examples

For example, the beta function is tested with:

```python
def test_beta():
    combo_check(special.beta, [0, 1])([R(4) ** 2 + 1.1], [R(4) ** 2 + 1.1])
```

This tests the gradients with respect to both arguments of the beta function, using randomly generated positive values.

Unary functions like the error function are tested with:

```python
def test_erf():
    unary_ufunc_check(special.erf, lims=[-3.0, 3.0], test_complex=True)
```

This checks the gradient of the error function across a range of input values.

Sources: [tests/test_scipy.py:330-332](), [tests/test_scipy.py:399-401]()

## Usage Considerations

When using SciPy special functions with Autograd:

1. Special functions can be imported from `autograd.scipy.special`
2. These functions can be used in the same way as their SciPy counterparts
3. Currently, only reverse-mode differentiation is fully supported for most functions (with logsumexp as an exception)
4. The gradient implementations handle broadcasting automatically

Sources: [tests/test_scipy.py:30-33](), [autograd/scipy/special.py:120-147]()

---

# Page: SciPy Linear Algebra

# SciPy Linear Algebra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autograd/scipy/linalg.py](autograd/scipy/linalg.py)
- [autograd/scipy/signal.py](autograd/scipy/signal.py)
- [autograd/scipy/stats/dirichlet.py](autograd/scipy/stats/dirichlet.py)
- [autograd/scipy/stats/norm.py](autograd/scipy/stats/norm.py)
- [autograd/scipy/stats/t.py](autograd/scipy/stats/t.py)
- [tests/test_scipy.py](tests/test_scipy.py)

</details>



This document covers the integration of SciPy's linear algebra functions with Autograd, providing automatic differentiation capabilities for advanced matrix operations. For information about NumPy's linear algebra functions, see [NumPy Linear Algebra Operations](#3.4).

## Overview

The SciPy linear algebra module (`scipy.linalg`) provides specialized matrix operations beyond what's available in NumPy's standard linear algebra package. Autograd extends these functions with automatic differentiation support, enabling gradient computation through complex linear algebraic operations in computational graphs.

### Key Features

- Automatic differentiation for matrix decompositions and equation solvers
- Support for reverse-mode differentiation (VJPs) for all functions
- Forward-mode differentiation (JVPs) for selected functions
- Custom gradient implementations for specialized matrix operations

## Integration Architecture

Autograd's SciPy linear algebra integration follows a pattern similar to other library integrations in the codebase:

```mermaid
graph TD
    subgraph "SciPy Linear Algebra Integration"
        A["scipy.linalg Module"] --> B["wrap_namespace"]
        B --> C["Wrapped Functions"]
        C --> D["Custom VJP/JVP Definitions"]
        
        E["User Code"] --> F["Autograd API"]
        F --> G["Core Differentiation"]
        G --> H["SciPy linalg Operators"]
        H --> I["Matrix Operations"]
    end
    
    I --> J["Matrix Square Root\n(sqrtm)"]
    I --> K["Triangular Solver\n(solve_triangular)"]
    I --> L["Banded Solver\n(solve_banded)"]
    I --> M["Sylvester Solver\n(solve_sylvester)"]
```

Sources: [autograd/scipy/linalg.py:1-10]()

## Implementation Details

The SciPy linear algebra integration is implemented in `autograd/scipy/linalg.py` and follows these key patterns:

1. **Namespace Wrapping**: The entire `scipy.linalg` namespace is wrapped to make all functions compatible with Autograd's tracing mechanism
2. **Custom Derivative Rules**: Specific Vector-Jacobian Products (VJPs) and Jacobian-Vector Products (JVPs) are defined for key matrix operations
3. **Numerical Stability**: Care is taken to ensure stable gradient computation for potentially ill-conditioned matrices

### Function Wrapping Mechanism

```mermaid
graph LR
    A["scipy.linalg"] --> B["wrap_namespace"]
    B --> C["Wrapped Function"]
    C --> D["primitive decorator\n(implicit)"]
    D --> E["Define VJP/JVP"]
    E --> F["Differentiable Function"]
    
    subgraph "For Key Functions"
        G["Custom VJP Implementation"] --> E
        H["Custom JVP Implementation"] --> E
    end
```

Sources: [autograd/scipy/linalg.py:1-10]()

## Key Supported Functions

The following SciPy linear algebra functions have custom differentiation rules defined:

| Function | Description | Differentiation Modes | Implementation |
|----------|-------------|----------------------|----------------|
| `sqrtm` | Matrix square root | Forward & Reverse | Uses Sylvester equation for gradients |
| `solve_triangular` | Triangular system solver | Reverse | Handles different triangular formats |
| `solve_banded` | Banded matrix solver | Reverse | Implements specialized matrix operations |
| `solve_sylvester` | Sylvester equation solver | Forward & Reverse | Solves AX + XB = Q for X |

Sources: [autograd/scipy/linalg.py:11-148]()

### Matrix Square Root (sqrtm)

The matrix square root function computes a matrix X such that X²=A for a given matrix A. Its differentiation is implemented using the solution to a Sylvester equation.

```mermaid
graph LR
    subgraph "Forward Mode (JVP)"
        A["Input Matrix A"] --> B["Matrix Perturbation dA"]
        A --> C["sqrtm(A)"]
        C --> D["solve_sylvester"]
        B --> D
        D --> E["JVP Result"]
    end
    
    subgraph "Reverse Mode (VJP)"
        F["Output Gradient g"] --> G["solve_sylvester"]
        H["sqrtm(A)ᵀ"] --> G
        G --> I["VJP Result"]
    end
```

Sources: [autograd/scipy/linalg.py:12-22](), [autograd/scipy/linalg.py:107-112]()

Implementation details:
- VJP implements `solve_sylvester(ans_transp, ans_transp, g)` 
- JVP implements `solve_sylvester(ans, ans, dA)`
- Currently only supports `disp=True` option

### Solve Triangular

The triangular solver differentiates solutions to triangular linear systems Ax=b:

```mermaid
graph TD
    A["solve_triangular(a, b, ...)"] --> B["Determine Matrix Structure"]
    B --> C["Handle Transpose Flag"]
    C --> D["Compute VJP"]
    D --> E["Return Gradient"]
    
    subgraph "VJP Implementation"
        F["Solve Triangular System\nwith Transposed Inputs"] --> G["Apply Matrix Masking\n(triu/tril)"]
        G --> H["Matrix Multiplication"]
    end
```

Sources: [autograd/scipy/linalg.py:32-50]()

### Solve Banded

This function differentiates solutions to banded matrix systems. The implementation handles the band structure during backpropagation:

```mermaid
graph TD
    A["solve_banded(l_and_u, a, b)"] --> B["Transpose Banded Matrix"]
    B --> C["Compute Banded Dot Product"]
    C --> D["Return Gradient"]
```

Sources: [autograd/scipy/linalg.py:53-104]()

### Sylvester Equation Solver

The Sylvester equation solver differentiates solutions to AX + XB = Q:

```mermaid
graph TD
    A["solve_sylvester(a, b, q)"] --> B["Forward/Reverse Mode"]
    
    subgraph "Reverse Mode (VJP)"
        B --> C["Solve Transposed System"]
        C --> D["Apply Chain Rule"]
        D --> E["Return Gradients for a, b, q"]
    end
    
    subgraph "Forward Mode (JVP)"
        B --> F["Compute Updated RHS"]
        F --> G["Solve New Sylvester Equation"]
    end
```

Sources: [autograd/scipy/linalg.py:115-148]()

## Testing

SciPy linear algebra functions are tested in the `tests/test_scipy.py` file. The tests verify that gradients computed by Autograd match numerical approximations using finite differences.

Key test functions include:

```python
def test_sqrtm():
    # Tests both forward and reverse mode differentiation
    combo_check(symmetrize_matrix_arg(spla.sqrtm, 0), modes=["fwd", "rev"], order=2)([R(3, 3)])

def test_solve_sylvester():
    combo_check(spla.solve_sylvester, [0, 1, 2], modes=["rev", "fwd"], order=2)(
        [R(3, 3)], [R(3, 3)], [R(3, 3)]
    )

def test_solve_banded():
    combo_check(spla.solve_banded, [1, 2], modes=["rev"], order=1)([(1, 1)], [R(3, 5)], [R(5)])
```

Sources: [tests/test_scipy.py:425-437]()

## Limitations

The current implementation has several limitations:

1. While most SciPy functions in Autograd are limited to reverse-mode differentiation, some linear algebra functions like `sqrtm` and `solve_sylvester` support both forward and reverse modes.

2. The `sqrtm` function only supports differentiation when `disp=True` (the default):
   ```python
   assert disp, "sqrtm vjp not implemented for disp=False"
   ```

3. Some advanced matrix decompositions and factorizations from SciPy do not have custom differentiation rules defined, which may lead to suboptimal performance or numerical instability when differentiating through them.

Sources: [tests/test_scipy.py:30-33](), [autograd/scipy/linalg.py:13](), [autograd/scipy/linalg.py:108]()

## Usage Example

To use SciPy linear algebra functions with Autograd's automatic differentiation:

```python
import autograd.numpy as np
import autograd.scipy.linalg as spla
from autograd import grad

def matrix_function(x):
    # Create a matrix from the input
    matrix = np.array([[x, np.sin(x)], 
                        [np.cos(x), x**2]])
    # Compute the matrix square root
    sqrt_matrix = spla.sqrtm(matrix)
    # Return a scalar value
    return np.sum(sqrt_matrix)

# Compute the gradient of the function
grad_func = grad(matrix_function)
x = 0.5
gradient = grad_func(x)
```

In this example, Autograd automatically differentiates through the `sqrtm` operation, computing the correct gradient with respect to the input `x`.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [noxfile.py](noxfile.py)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/numpy_utils.py](tests/numpy_utils.py)
- [tests/test_systematic.py](tests/test_systematic.py)

</details>



## Purpose and Scope

This document describes the testing framework used in the Autograd codebase. Autograd employs a comprehensive testing strategy to ensure the accuracy of automatic differentiation across a wide variety of NumPy and SciPy functions. The testing framework verifies both forward-mode (Jacobian-vector products) and reverse-mode (vector-Jacobian products) differentiation with a focus on numerical accuracy.

For details about specific components within the testing framework, see the following sub-pages:
- [Systematic Testing](#5.1)
- [Gradient Verification](#5.2)
- [SciPy Testing](#5.3)

Sources: [tests/test_systematic.py:1-631](), [.github/workflows/test.yml:1-80](), [noxfile.py:1-60]()

## Testing Architecture Overview

The Autograd testing framework uses a layered approach to verify the correctness of gradients computed by automatic differentiation.

```mermaid
graph TD
    subgraph "Test Execution Framework"
        NoxSession["nox sessions"]
        PyTest["pytest"]
        CI["GitHub Actions"]
    end

    subgraph "Test Utilities"
        ComboCheck["combo_check()"]
        CheckGrads["check_grads()"]
        StatCheck["stat_check()"]
        UfuncChecks["unary_ufunc_check()/binary_ufunc_check()"]
    end

    subgraph "Test Types"
        Systematic["Systematic Tests"]
        GradientTests["Gradient Verification Tests"]
        SciPyTests["SciPy Tests"]
        NumpyTests["NumPy Tests"]
    end

    CI --> NoxSession
    NoxSession --> PyTest
    PyTest --> Systematic
    PyTest --> GradientTests
    PyTest --> SciPyTests
    PyTest --> NumpyTests
    
    Systematic --> ComboCheck
    GradientTests --> CheckGrads
    SciPyTests --> ComboCheck
    NumpyTests --> StatCheck
    NumpyTests --> UfuncChecks
    
    ComboCheck --> CheckGrads
    StatCheck --> ComboCheck
    UfuncChecks --> ComboCheck
```

Sources: [tests/test_systematic.py:1-15](), [.github/workflows/test.yml:23-51](), [noxfile.py:28-37]()

## Core Testing Components

### Systematic Testing Approach

Autograd uses a systematic combinatorial testing approach to thoroughly test the differentiation of NumPy functions across a wide range of inputs and configurations.

```mermaid
graph TD
    TestFunction["Test Function (e.g., test_sin)"] --> CheckFunction["Helper Check Function\n(e.g., unary_ufunc_check)"]
    CheckFunction --> ComboCheck["combo_check(function, argnum)"]
    ComboCheck --> InputCombinations["Generate Input Combinations"]
    InputCombinations --> CheckGrads["Check Gradients"]
    CheckGrads --> CompareResults["Compare Autograd vs Numerical Gradients"]
    
    subgraph "Input Types Tested"
        Scalars["Scalars"]
        Vectors["Vectors"]
        Matrices["Matrices"]
        ComplexNumbers["Complex Numbers"]
    end
    
    InputCombinations --> Scalars
    InputCombinations --> Vectors
    InputCombinations --> Matrices
    InputCombinations --> ComplexNumbers
```

The framework systematically tests:
1. **Array statistics functions** (sum, mean, min, max, etc.)
2. **Unary universal functions** (sin, cos, exp, log, etc.)
3. **Binary universal functions** (add, multiply, divide, etc.)
4. **Miscellaneous operations** (transpose, dot, matmul, etc.)

Sources: [tests/test_systematic.py:13-45](), [tests/test_systematic.py:48-184](), [tests/test_systematic.py:187-239]()

### Test Utility Functions

The testing framework provides several utility functions to simplify testing of different types of operations:

| Utility Function | Purpose | Source |
|-----------------|---------|--------|
| `combo_check` | Generates combinations of inputs and tests a function on each | [autograd/test_util.py]() |
| `stat_check` | Tests statistical functions (sum, mean, etc.) | [tests/numpy_utils.py:5-21]() |
| `unary_ufunc_check` | Tests unary operations (sin, exp, log, etc.) | [tests/numpy_utils.py:23-33]() |
| `binary_ufunc_check` | Tests binary operations (add, multiply, etc.) | [tests/numpy_utils.py:36-51]() |
| `binary_ufunc_check_no_same_args` | Tests binary operations where arguments must differ | [tests/numpy_utils.py:54-78]() |

These utility functions systematically generate test cases with different input shapes, data types, and parameters to thoroughly test each operation.

Sources: [tests/numpy_utils.py:1-82]()

### Testing Input Patterns

The testing framework uses helper functions to generate diverse input patterns for testing different NumPy functions:

```mermaid
flowchart LR
    subgraph "Input Generators"
        R["R() - Real Arrays"]
        C["C() - Complex Arrays"]
    end

    subgraph "Function Types"
        StatFuncs["Statistical Functions"]
        UnaryUfuncs["Unary Universal Functions"]
        BinaryUfuncs["Binary Universal Functions"]
        MiscOps["Miscellaneous Operations"]
    end

    subgraph "Test Patterns"
        Scalar["Scalar Values"]
        Vector["1D Arrays"]
        Matrix["2D Arrays"]
        Tensor["ND Arrays"]
        AxisParams["Axis Parameters"]
        KeepdimsParams["keepdims Parameters"]
        ShapeBroadcasting["Shape Broadcasting"]
    end

    R --> Scalar
    R --> Vector
    R --> Matrix
    R --> Tensor
    C --> Scalar
    C --> Vector
    C --> Matrix
    C --> Tensor

    Scalar --> StatFuncs
    Vector --> StatFuncs
    Matrix --> StatFuncs
    Tensor --> StatFuncs
    AxisParams --> StatFuncs
    KeepdimsParams --> StatFuncs

    Scalar --> UnaryUfuncs
    Vector --> UnaryUfuncs
    Matrix --> UnaryUfuncs
    Tensor --> UnaryUfuncs

    Scalar --> BinaryUfuncs
    Vector --> BinaryUfuncs
    Matrix --> BinaryUfuncs
    Tensor --> BinaryUfuncs
    ShapeBroadcasting --> BinaryUfuncs

    Vector --> MiscOps
    Matrix --> MiscOps
    Tensor --> MiscOps
```

Sources: [tests/test_systematic.py:244-245](), [tests/test_systematic.py:248-631]()

## Testing Infrastructure

### Continuous Integration

Autograd uses GitHub Actions for automated testing across multiple platforms and Python versions:

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflow"
        TriggerEvents["Triggers:\n- Pull Requests\n- Push to master\n- Daily Schedule\n- Manual"]
        
        subgraph "Regular Tests Job"
            RegularTests["Regular Tests"]
            RegularMatrix["Test Matrix:\n- Platforms: Ubuntu, macOS, Windows\n- Python: 3.9-3.13, PyPy"]
            RegTestCmd["Command: uvx nox -s tests"]
        end
        
        subgraph "Nightly Tests Job"
            NightlyTests["Nightly Tests"]
            NightlyMatrix["Test Matrix:\n- Platforms: Ubuntu, macOS, Windows\n- Python: 3.x"]
            NightlyTestCmd["Command: uvx nox -s nightly-tests"]
        end
    end
    
    TriggerEvents --> RegularTests
    TriggerEvents --> NightlyTests
    RegularTests --> RegularMatrix
    RegularMatrix --> RegTestCmd
    NightlyTests --> NightlyMatrix
    NightlyMatrix --> NightlyTestCmd
```

The CI system runs tests on:
- Multiple platforms (Ubuntu, macOS, Windows, including ARM architecture)
- Multiple Python versions (3.9, 3.10, 3.11, 3.12, 3.13, PyPy 3.9, PyPy 3.10)
- Both regular dependency versions and nightly builds of NumPy and SciPy

Sources: [.github/workflows/test.yml:1-80]()

### Nox Sessions

Autograd uses Nox to manage test environments and run test sessions locally and in CI:

| Nox Session | Purpose | Command |
|-------------|---------|---------|
| tests | Run regular tests with installed dependencies | `nox -s tests` |
| nightly-tests | Run tests against nightly builds of NumPy and SciPy | `nox -s nightly-tests` |
| lint | Run linting checks | `nox -s lint` |
| validate-package | Validate package distribution | `nox -s validate-package` |

The test sessions handle differences between regular Python and PyPy implementations, installing appropriate dependencies for each.

Sources: [noxfile.py:17-59](), [CONTRIBUTING.md:1-35]()

### Test Configuration

Autograd uses pytest with specific configurations to run tests effectively:

```mermaid
flowchart LR
    subgraph "pytest Configuration"
        PytestConfig["pytest.ini_options in pyproject.toml"]
        CoverageConfig["coverage Configuration"]
        Fixtures["Fixtures in conftest.py"]
    end
    
    subgraph "Key Features"
        Parallelism["Parallel Testing (pytest-xdist)"]
        Coverage["Coverage Reporting"]
        FixedSeed["Fixed Random Seed"]
    end
    
    PytestConfig --> Parallelism
    PytestConfig --> Coverage
    CoverageConfig --> Coverage
    Fixtures --> FixedSeed
```

Key pytest configuration includes:
- Parallel test execution with pytest-xdist
- Coverage reporting with pytest-cov
- Fixed random seed for reproducible tests

Sources: [pyproject.toml:64-74](), [tests/conftest.py:1-8]()

## Running Tests Locally

To run Autograd tests locally, developers can use the following approaches:

1. **Using Nox (recommended)**:
   ```
   # Install Nox
   pip install nox
   
   # Run all tests
   nox -s tests
   
   # Run specific test files
   nox -s tests -- tests/test_systematic.py
   ```

2. **Using pytest directly** (after installing dependencies):
   ```
   pytest tests/
   ```

3. **Running against nightly dependencies**:
   ```
   nox -s nightly-tests
   ```

Sources: [CONTRIBUTING.md:1-35](), [noxfile.py:28-59]()

## Summary

The Autograd testing framework provides comprehensive verification of the library's automatic differentiation capabilities using:

1. **Systematic testing** that covers a wide range of NumPy and SciPy functions
2. **Gradient verification** that compares Autograd's gradients with numerical approximations
3. **Diverse input patterns** from scalars to multi-dimensional arrays, including complex numbers
4. **CI/CD infrastructure** that tests across multiple platforms and Python versions
5. **Testing utilities** that simplify testing of different types of operations

This testing architecture ensures that Autograd can reliably compute derivatives for a wide range of mathematical operations used in scientific computing, machine learning, and optimization.

---

# Page: Systematic Testing

# Systematic Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/numpy_utils.py](tests/numpy_utils.py)
- [tests/test_numpy.py](tests/test_numpy.py)
- [tests/test_systematic.py](tests/test_systematic.py)

</details>



This page documents the systematic testing approach used in Autograd to ensure that gradients are correctly computed for a wide range of NumPy functions. The framework provides automated testing of gradient correctness across various input types, shapes, and function arguments. For information about how gradients are verified using numerical approximations, see [Gradient Verification](#5.2).

## Testing Framework Overview

Autograd employs a comprehensive testing strategy to ensure that automatic differentiation works correctly for all supported NumPy operations. The core of this strategy is systematic generation of test cases using the `combo_check` function, which tests functions with different combinations of arguments.

```mermaid
flowchart TD
    A["User Defined Function"] --> B["combo_check"]
    B --> C["Argument Combinations"]
    C --> D["check_grads"]
    D --> E["Numerical Gradient"]
    D --> F["Autograd Gradient"]
    E --> G["Compare"]
    F --> G
    G --> H["Test Passes/Fails"]
    
    subgraph "Key Testing Functions"
        I["stat_check"] --> B
        J["unary_ufunc_check"] --> B
        K["binary_ufunc_check"] --> B
    end
```

Sources: [tests/test_systematic.py:1-10](), [tests/numpy_utils.py:1-4](), [tests/test_numpy.py:7-8]()

## Test Utility Functions

Autograd's systematic testing framework uses several utility functions to test different types of NumPy operations:

### stat_check

The `stat_check` function tests statistical functions like `sum`, `mean`, `min`, `max`, etc. It generates test cases with:
- Scalar values
- 1D arrays
- 2D arrays
- Complex numbers (optional)
- Different axis and keepdims arguments

```mermaid
flowchart TD
    A["stat_check"] --> B["Generate Test Cases"]
    B --> C["Single Value"]
    B --> D["1D Array"]
    B --> E["2D Array"]
    B --> F["Complex Numbers"]
    
    C --> G["combo_check"]
    D --> G
    E --> G
    F --> G
    
    G --> H["Test with axis=None"]
    G --> I["Test with axis=0"]
    G --> J["Test with axis=1"]
    
    H --> K["Test with keepdims=True"]
    H --> L["Test with keepdims=False"]
    I --> K
    I --> L
    J --> K
    J --> L
```

Sources: [tests/numpy_utils.py:5-21]()

### unary_ufunc_check

The `unary_ufunc_check` function tests unary operations like `sin`, `cos`, `abs`, etc. It generates test cases with:
- Scalar values
- Vectors
- Matrices
- Complex numbers (optional)

Sources: [tests/numpy_utils.py:23-34]()

### binary_ufunc_check

The `binary_ufunc_check` function tests binary operations like `add`, `multiply`, etc. It generates test cases with combinations of:
- Scalar values
- Vectors
- Matrices
- Complex numbers (optional)

There's also a variant `binary_ufunc_check_no_same_args` for functions where the arguments must be different.

Sources: [tests/numpy_utils.py:36-79]()

## Test Case Generation

Autograd's testing framework generates a variety of test cases to thoroughly test each function. The following table shows the different input types and shapes used in testing:

| Input Type | Examples | Used In |
|------------|----------|---------|
| Scalars | `1.5`, `0.4 + 0.3j` | All test utilities |
| Vectors | `npr.rand(2)` | All test utilities |
| Matrices | `npr.rand(3, 2)` | All test utilities |
| Row vectors | `npr.rand(1, 2)` | All test utilities |
| Complex numbers | `0.6 + 0.3j` | When `test_complex=True` |

For each supported function, the test framework varies other arguments as well:
- `axis` parameter (None, 0, 1, etc.)
- `keepdims` parameter (True, False)
- Other function-specific parameters

Sources: [tests/numpy_utils.py:5-79](), [tests/test_systematic.py:13-80]()

## Test Organization

The tests in `test_systematic.py` are organized by function category:

### Array Statistics Tests

Tests for statistical functions like `max`, `min`, `mean`, `sum`, `prod`, `var`, and `std`.

```python
def test_max():
    stat_check(np.max)

def test_mean():
    stat_check(np.mean)

def test_min():
    stat_check(np.min)
```

Sources: [tests/test_systematic.py:13-46]()

### Unary Operation Tests

Tests for unary operations like `sin`, `cos`, `abs`, `exp`, `log`, etc.

```python
def test_sin():
    unary_ufunc_check(np.sin)

def test_cos():
    unary_ufunc_check(np.cos)

def test_exp():
    unary_ufunc_check(np.exp)
```

Sources: [tests/test_systematic.py:48-184]()

### Binary Operation Tests

Tests for binary operations like `add`, `multiply`, `logaddexp`, `remainder`, etc.

```python
def test_add():
    binary_ufunc_check(np.add)

def test_logaddexp():
    binary_ufunc_check(np.logaddexp, test_complex=False)
```

Sources: [tests/test_systematic.py:188-242]()

### Miscellaneous Tests

Tests for other NumPy operations like `transpose`, `repeat`, `diff`, `gradient`, etc.

```python
def test_transpose():
    combo_check(np.transpose, [0])(
        [R(2, 3, 4)], axes=[None, [0, 1, 2], [0, 2, 1], [2, 0, 1], [2, 1, 0], [1, 0, 2], [1, 2, 0]]
    )
```

Sources: [tests/test_systematic.py:244-631]()

## Implementation Details

```mermaid
flowchart TD
    A["test_systematic.py"] --> B["Test Functions"]
    B --> C["Array Statistics Tests"]
    B --> D["Unary Operation Tests"]
    B --> E["Binary Operation Tests"]
    B --> F["Misc Tests"]
    
    G["numpy_utils.py"] --> H["Test Utilities"]
    H --> I["stat_check"]
    H --> J["unary_ufunc_check"]
    H --> K["binary_ufunc_check"]
    
    I --> L["combo_check"]
    J --> L
    K --> L
    
    L --> M["check_grads"]
    
    C --> I
    D --> J
    E --> K
    F --> L
```

The systematic testing framework in Autograd has several important implementation details:

1. **Random seed initialization**: Tests use a fixed random seed (`npr.seed(0)`) to ensure reproducibility.

2. **Helper functions for array generation**:
   - `R = npr.randn`: Generates random arrays with normal distribution
   - `C = lambda *shape: npr.randn(*shape) + 1j * npr.randn(*shape)`: Generates random complex arrays

3. **Input value transformation**: The `transform` function is used to transform random values to a specific range:
   ```python
   def transform(lims, x):
       return x * (lims[1] - lims[0]) + lims[0]
   ```

4. **Special cases handling**: Some tests include special handling for functions with specific requirements:
   - Functions that don't accept complex inputs use `test_complex=False`
   - Functions where identical arguments cause problems use `binary_ufunc_check_no_same_args`
   - Functions with specific parameter limits use the `lims` parameter

Sources: [tests/test_systematic.py:10-11](), [tests/test_systematic.py:244-247](), [tests/numpy_utils.py:81-82]()

## Integration with the Test Suite

The systematic tests integrate with Autograd's broader testing framework:

1. Each test function defined in `test_systematic.py` becomes a unit test that can be discovered and executed by test runners like pytest.

2. The `check_grads` function verifies gradients by comparing Autograd's analytical gradients with numerical gradients computed using finite differences.

3. The systematic tests complement other specialized tests in files like `test_numpy.py`, which test specific edge cases and more complex behaviors.

Sources: [tests/test_systematic.py:1-631](), [tests/test_numpy.py:1-988]()

## Extending the Tests

To add tests for new functions, you can follow these patterns:

1. For array statistical functions:
   ```python
   def test_new_stat_function():
       stat_check(np.new_stat_function)
   ```

2. For unary operations:
   ```python
   def test_new_unary_function():
       unary_ufunc_check(np.new_unary_function, lims=[0.1, 2.0])
   ```

3. For binary operations:
   ```python
   def test_new_binary_function():
       binary_ufunc_check(np.new_binary_function)
   ```

4. For more complex functions, use `combo_check` directly:
   ```python
   def test_complex_function():
       combo_check(np.complex_function, [0, 1])(
           [input_set1], [input_set2], optional_param=[value1, value2]
       )
   ```

Sources: [tests/test_systematic.py:13-631](), [tests/numpy_utils.py:5-82]()

---

# Page: Gradient Verification

# Gradient Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autograd/wrap_util.py](autograd/wrap_util.py)
- [tests/test_binary_ops.py](tests/test_binary_ops.py)
- [tests/test_complex.py](tests/test_complex.py)
- [tests/test_direct.py](tests/test_direct.py)
- [tests/test_graphs.py](tests/test_graphs.py)
- [tests/test_logic.py](tests/test_logic.py)
- [tests/test_scalar_ops.py](tests/test_scalar_ops.py)
- [tests/test_tests.py](tests/test_tests.py)

</details>



## Purpose and Scope

This document describes the gradient verification system in Autograd, which ensures that the gradients computed by automatic differentiation are correct. The verification process compares analytically computed gradients with numerical approximations to validate the core differentiation machinery. This is a critical component of Autograd's testing framework.

For information about how SciPy-specific gradients are tested, see [SciPy Testing](#5.3).

## Overview of Gradient Verification

Gradient verification is implemented primarily through the `check_grads` function in `autograd.test_util`. This function compares gradients computed by Autograd with numerical approximations using finite differences.

```mermaid
graph TD
    Function["Function f(x)"] --> AnalyticGradient["autograd.grad(f)(x)"]
    Function --> NumericalGradient["Numerical Approximation via Finite Differences"]
    AnalyticGradient --> CompareGradients["check_grads function"]
    NumericalGradient --> CompareGradients
    CompareGradients --> VerificationResult["AssertionError if gradients don't match"]
```

Sources: [tests/test_scalar_ops.py:1-5](), [tests/test_graphs.py:1-8](), [tests/test_binary_ops.py:1-8]()

## How `check_grads` Works

The `check_grads` function works by:

1. Computing the analytical gradient using Autograd
2. Computing a numerical approximation using finite differences
3. Comparing both results within a tolerance threshold

```mermaid
graph TD
    Input["Input x"] --> FunctionEval["Evaluate f(x)"]
    Input --> GradEval["Evaluate grad(f)(x)"]
    Input --> NumApprox["Calculate (f(x+h) - f(x-h))/(2h)"]
    GradEval --> Compare["Compare gradients"]
    NumApprox --> Compare
    Compare -- "Match within tolerance" --> Pass["Test Passes"]
    Compare -- "Exceed tolerance" --> Fail["AssertionError"]
```

Sources: [tests/test_tests.py:8-16](), [tests/test_binary_ops.py:7]()

## Usage of `check_grads`

The `check_grads` function is a higher-order function that takes a function to test and returns another function that performs the actual verification when called with arguments.

```mermaid
graph LR
    Function["lambda x: np.sin(x)"] --> CheckGrads["check_grads"]
    CheckGrads --> VerificationFunction["check_grads(fun)"]
    VerificationFunction --> Arguments["(1.0)"]
    Arguments --> VerificationResult["Assertion or Success"]
```

Sources: [tests/test_scalar_ops.py:9-13](), [tests/test_binary_ops.py:21-25]()

### Basic Usage Pattern

The typical usage pattern in tests is:

```python
from autograd.test_util import check_grads

def test_sin():
    fun = lambda x: 3.0 * np.sin(x)
    check_grads(fun)(npr.randn())
```

Sources: [tests/test_scalar_ops.py:16-18](), [tests/test_binary_ops.py:21-25]()

### Parameters

The `check_grads` function accepts parameters to control verification:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `modes` | Differentiation modes to check ("rev" for reverse, "fwd" for forward) | `check_grads(fun, modes=["rev"])(1.0)` |
| `order` | Order of derivatives to check | `check_grads(fun, order=1)(0.0)` |

Sources: [tests/test_scalar_ops.py:13](), [tests/test_binary_ops.py:72-73]()

## Types of Functions Verified

Autograd verifies various types of functions using `check_grads`:

| Function Type | Example | File |
|---------------|---------|------|
| Scalar Operations | `lambda x: 3.0 * np.sin(x)` | [tests/test_scalar_ops.py]() |
| Binary Operations | `lambda x, y: x + y` | [tests/test_binary_ops.py]() |
| Complex Graphs | `lambda x: np.sin(np.sin(x) + np.sin(x))` | [tests/test_graphs.py]() |
| Complex Numbers | `lambda x: np.abs(x)` | [tests/test_complex.py]() |

Sources: [tests/test_scalar_ops.py:1-223](), [tests/test_binary_ops.py:1-109](), [tests/test_graphs.py:1-207](), [tests/test_complex.py:1-49]()

### Scalar Operations

Scalar operations are tested by applying the operation and checking its gradients:

```python
def test_sin():
    fun = lambda x: 3.0 * np.sin(x)
    check_grads(fun)(npr.randn())

def test_exp():
    fun = lambda x: 3.0 * np.exp(x)
    check_grads(fun)(npr.randn())
```

Sources: [tests/test_scalar_ops.py:16-18](), [tests/test_scalar_ops.py:27-29]()

### Binary Operations

Binary operations are tested with inputs of various shapes:

```python
def test_add():
    fun = lambda x, y: x + y
    for arg1, arg2 in arg_pairs():
        check_grads(fun)(arg1, arg2)
```

The `arg_pairs()` function generates combinations of scalars, vectors, and matrices.

Sources: [tests/test_binary_ops.py:12-18](), [tests/test_binary_ops.py:27-30]()

### Complex Graphs

More complex computational graphs with multiple operations and fanout (where a value is used multiple times) are tested:

```python
def test_grad_fanout():
    fun = lambda x: np.sin(np.sin(x) + np.sin(x))
    df = grad(fun)
    check_grads(fun)(npr.randn())
    check_grads(df)(npr.rand())
```

Sources: [tests/test_graphs.py:13-17]()

### Complex Numbers

Gradient verification works with complex numbers, ensuring proper handling of real and imaginary parts:

```python
def test_abs_complex():
    fun = lambda x: np.abs(x)
    d_fun = lambda x: grad(fun)(x)
    check_grads(fun)(1.1 + 1.2j)
    check_grads(d_fun)(1.1 + 1.3j)
```

Sources: [tests/test_complex.py:44-48]()

## Testing Higher-Order Derivatives

Autograd verifies higher-order derivatives by applying the gradient operation multiple times:

```mermaid
graph TD
    Function["lambda x: np.sin(x)"] --> FirstDerivative["df = grad(fun)"]
    FirstDerivative --> SecondDerivative["ddf = grad(df)"]
    SecondDerivative --> ThirdDerivative["dddf = grad(ddf)"]
    
    Function --> Check1["check_grads(fun)(x)"]
    FirstDerivative --> Check2["check_grads(df)(x)"]
    SecondDerivative --> Check3["check_grads(ddf)(x)"]
    ThirdDerivative --> Check4["check_grads(dddf)(x)"]
```

Sources: [tests/test_graphs.py:121-129](), [tests/test_graphs.py:132-140]()

Example of third-derivative testing:

```python
def test_third_derivative():
    fun = lambda x: np.sin(np.sin(x) + np.sin(x))
    df = grad(fun)
    ddf = grad(df)
    dddf = grad(ddf)
    check_grads(fun)(npr.randn())
    check_grads(df)(npr.rand())
    check_grads(ddf)(npr.rand())
    check_grads(dddf)(npr.rand())
```

Sources: [tests/test_graphs.py:121-129]()

## Meta-Testing

The gradient verification system itself is tested to ensure it correctly identifies incorrect gradient implementations:

```python
def test_check_vjp_1st_order_fail():
    @primitive
    def foo(x):
        return x * 2.0

    defvjp(foo, lambda ans, x: lambda g: g * 2.001)  # Deliberately wrong gradient

    with raises(AssertionError, match="\\(VJP\\) check of foo failed"):
        check_grads(foo, modes=["rev"])(1.0)
```

This test intentionally defines a primitive with an incorrect gradient (2.001 instead of 2.0) and verifies that `check_grads` catches the error.

Sources: [tests/test_tests.py:8-16]()

## Direct Testing

To ensure the test utilities themselves are correct, there are direct tests that don't rely on the `check_grads` function:

```python
def test_grad():
    def fun(x):
        return (x + np.sin(x**2)) * x

    assert 3.190948746871 - 1e-6 < grad(fun)(1.3) < 3.190948746871 + 1e-6
```

Sources: [tests/test_direct.py:13-17]()

## Edge Case Handling

The `check_grads` system handles various edge cases:

### Special Values

Special care is taken for functions with potential numerical issues:

```python
def test_power_arg0():
    # the +1.'s here are to avoid regimes where numerical diffs fail
    make_fun = lambda y: lambda x: np.power(x, y)
    fun = make_fun(npr.randn() ** 2 + 1.0)
    check_grads(fun)(npr.rand() ** 2 + 1.0)
```

Sources: [tests/test_scalar_ops.py:127-131]()

### Non-Differentiable Points

Some functions are tested away from points where they're not differentiable:

```python
def test_abs():
    fun = lambda x: 3.0 * np.abs(x)
    check_grads(fun)(1.1)
    check_grads(fun)(-1.1)
    check_grads(fun, order=1)(0.0)  # Only first derivative at x=0
```

Sources: [tests/test_scalar_ops.py:9-13]()

## Conclusion

Gradient verification is a crucial component of Autograd's testing framework. By comparing analytical gradients with numerical approximations, `check_grads` ensures the correctness of gradient implementations for a wide range of operations, from simple scalar functions to complex computational graphs and higher-order derivatives.

This verification system provides confidence in the reliability of Autograd's automatic differentiation machinery, which is essential for applications like machine learning where accurate gradients are necessary for optimization algorithms.

---

# Page: SciPy Testing

# SciPy Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autograd/scipy/signal.py](autograd/scipy/signal.py)
- [tests/test_scipy.py](tests/test_scipy.py)

</details>



This page documents how Autograd tests its integration with SciPy, including the testing framework, approach, and specific test suites for various SciPy modules. For information about the general testing framework and gradient verification, see [Systematic Testing](#5.1) and [Gradient Verification](#5.2).

## Overview of SciPy Testing

Autograd provides automatic differentiation for many functions from SciPy modules, allowing users to compute gradients of functions that use SciPy operations. The testing framework ensures these gradients are calculated correctly by comparing them against numerical approximations.

```mermaid
graph TD
    A["SciPy Testing Suite"] --> B["Stats Testing"]
    A --> C["Special Functions Testing"]
    A --> D["Signal Processing Testing"]
    A --> E["ODE Integration Testing"]
    A --> F["Linear Algebra Testing"]
    
    B --> G["Distributions<br>(Normal, Beta, etc.)"]
    C --> H["Mathematical Functions<br>(gamma, beta, etc.)"]
    D --> I["Convolution Testing"]
    E --> J["ODE Solver Testing"]
    F --> K["Matrix Operations<br>(sqrtm, solve_sylvester)"]
    
    L["Testing Utilities"] --> M["combo_check"]
    L --> N["check_grads"]
    L --> O["unary_ufunc_check"]
    
    M --> A
    N --> A
    O --> A
```

Sources: [tests/test_scipy.py:5-34]()

## Testing Utilities and Configuration

SciPy testing relies on three main testing utilities:

| Utility | Purpose | Usage in SciPy Testing |
|---------|---------|------------------------|
| `combo_check` | Tests function with various combinations of arguments | Primary testing utility for most SciPy functions |
| `check_grads` | Verifies gradients by comparing with numerical approximations | Used for direct gradient checking |
| `unary_ufunc_check` | Tests unary universal functions | Used for testing special functions |

For SciPy testing, these utilities are configured to use only reverse mode differentiation, as forward mode is not yet implemented for all SciPy functions:

```python
# Fwd mode not yet implemented for scipy functions
combo_check = partial(combo_check, modes=["rev"])
unary_ufunc_check = partial(unary_ufunc_check, modes=["rev"])
check_grads = partial(check_grads, modes=["rev"])
```

Random test inputs are generated using helper functions:
- `R`: Generates random normally distributed values
- `U`: Generates random uniformly distributed values

Sources: [tests/test_scipy.py:24-33]()

## SciPy Stats Testing

The Stats module testing covers various statistical distributions and their related functions:

```mermaid
flowchart TD
    subgraph "SciPy Stats Testing"
        A["stats.chi2"] --> B["pdf/cdf/logpdf"]
        C["stats.beta"] --> D["pdf/cdf/logpdf"]
        E["stats.gamma"] --> F["pdf/cdf/logpdf"]
        G["stats.norm"] --> H["pdf/cdf/sf/logpdf/logcdf/logsf"]
        I["stats.poisson"] --> J["pmf/cdf/logpmf"]
        K["stats.t"] --> L["pdf/cdf/logpdf/logcdf"]
        M["stats.multivariate_normal"] --> N["pdf/logpdf/entropy"]
        O["stats.dirichlet"] --> P["pdf/logpdf"]
    end
```

Testing for these distributions involves:

1. **Function evaluation**: Testing that the function produces correct outputs
2. **Gradient computation**: Verifying that gradients with respect to various parameters are correct
3. **Broadcasting**: Testing that functions work correctly with broadcasted inputs

For example, Normal distribution testing checks gradients with respect to all three parameters (x, loc, scale) and includes broadcasting scenarios:

```python
def test_norm_pdf():
    combo_check(stats.norm.pdf, [0, 1, 2])([R(4)], [R(4)], [R(4) ** 2 + 1.1])

def test_norm_pdf_broadcast():
    combo_check(stats.norm.pdf, [0, 1, 2])([R(4, 3)], [R(1, 3)], [R(4, 1) ** 2 + 1.1])
```

Special handling is implemented for distributions with constraints:
- Dirichlet distribution: Inputs are normalized to sum to one
- Multivariate normal: Covariance matrices are symmetrized

Sources: [tests/test_scipy.py:49-226]()

## SciPy Special Functions Testing

Special function testing covers mathematical functions from the `scipy.special` module:

| Function Type | Examples | Testing Approach |
|---------------|----------|-----------------|
| Beta functions | beta, betainc, betaln | Parameter combinations using `combo_check` |
| Gamma functions | gamma, gammaln, gammainc | Unary function checks or parameter combinations |
| Bessel functions | j0, j1, y0, y1, jn, yn | Unary checks and parameter combinations |
| Error functions | erf, erfc, erfinv, erfcinv | Unary function checks |
| Logistic functions | logit, expit | Unary function checks |
| Other functions | logsumexp, polygamma, etc. | Mixed approaches |

The `logsumexp` function receives particularly thorough testing:
- Testing with various array dimensions (1D, 2D, 3D)
- Testing with different axis parameters
- Testing with and without keepdims parameter
- Testing with and without weight parameter b

Sources: [tests/test_scipy.py:229-415]()

## SciPy Signal Processing Testing

Signal processing testing focuses on the convolution operation with various configurations:

```mermaid
flowchart LR
    A["Convolution Testing"] --> B["Mode Testing<br>(full/valid)"]
    A --> C["Dimension Testing<br>(1D/2D arrays)"]
    A --> D["Axes Testing<br>(different axis configurations)"]
    A --> E["Dot Axes Testing<br>(tensor contractions)"]
    
    F["Implementation<br>autograd.scipy.signal.convolve"] --> G["Forward Pass<br>(result computation)"]
    F --> H["Backward Pass<br>(gradient computation)"]
    
    G --> I["Generalized N-dimensional<br>convolution"]
    H --> J["VJP through grad_convolve"]
```

The testing includes:
1. **Generalization testing**: Verifying that the generalized n-dimensional convolution produces the same results as SciPy's version for specific cases
2. **1D convolution**: Testing with various 1D array sizes
3. **2D convolution**: Testing with various 2D array sizes
4. **Axis specification**: Testing convolution along specific axes
5. **Tensor dot product**: Testing combined convolution and tensor dot product

The implementation in `autograd/scipy/signal.py` supports:
- Arbitrary dimensional convolution
- Different convolution modes ("full", "valid")
- Custom axes for convolution
- Additional dot axes for tensor contraction

Sources: [tests/test_scipy.py:269-327](), [autograd/scipy/signal.py:10-162]()

## SciPy Integration Testing

The Ordinary Differential Equation (ODE) integration testing is relatively concise:

```python
def func(y, t, arg1, arg2):
    return -np.sqrt(t) - y + arg1 - np.mean((y + arg2) ** 2)

def test_odeint():
    combo_check(integrate.odeint, [1, 2, 3])([func], [R(3)], [np.linspace(0.1, 0.2, 4)], [(R(3), R(3))])
```

This test verifies that:
1. Gradients with respect to initial conditions (arg 1)
2. Gradients with respect to time points (arg 2)
3. Gradients with respect to additional arguments (arg 3)

are all computed correctly.

Sources: [tests/test_scipy.py:418-422]()

## SciPy Linear Algebra Testing

Linear algebra testing covers a small selection of functions from `scipy.linalg`:

```mermaid
flowchart TD
    A["SciPy Linear Algebra Testing"] --> B["sqrtm<br>(Matrix Square Root)"]
    A --> C["solve_sylvester<br>(Sylvester Equation)"]
    A --> D["solve_banded<br>(Banded Matrix Solver)"]
    
    B --> E["Forward mode testing<br>(modes=['fwd'])"]
    B --> F["Reversed mode testing<br>(modes=['rev'])"]
    B --> G["Order 2 testing<br>(order=2)"]
    
    C --> H["Multiple argument testing<br>[0, 1, 2]"]
    C --> I["Forward and reverse mode<br>modes=['rev', 'fwd']"]
    
    D --> J["Arguments 1, 2 testing<br>[1, 2]"]
    D --> K["Reverse mode only<br>modes=['rev']"]
```

Key aspects of the linear algebra testing:
1. **Matrix square root** (`sqrtm`): Tested with both forward and reverse mode differentiation, with special handling to ensure symmetric inputs
2. **Sylvester equation solver** (`solve_sylvester`): Tests gradients with respect to all three arguments (A, B, C matrices)
3. **Banded matrix solver** (`solve_banded`): Tests gradients with respect to the band matrix and right-hand side

The `symmetrize_matrix_arg` helper function is used to ensure that matrix arguments are symmetric when needed.

Sources: [tests/test_scipy.py:425-437]()

## Testing Approach and Workflow

The general workflow for testing SciPy functions in Autograd follows these steps:

1. **Import the SciPy function** wrapped by Autograd
2. **Define test functions** for each SciPy function to be tested
3. **Generate test inputs** using the random generators R and U
4. **Call `combo_check`** or other testing utilities with appropriate arguments
5. **Specify which parameters** to differentiate with respect to
6. **Specify testing modes** (reverse mode for SciPy functions)

For complex functions or those with special requirements, additional helper functions are defined:
- `symmetrize_matrix_arg`: Makes matrices symmetric for functions requiring symmetric inputs
- `make_psd`: Creates positive semi-definite matrices for testing
- `normalize`: Normalizes inputs to sum to one for Dirichlet distribution

The SciPy testing is designed to be thorough while handling the special constraints and requirements of different SciPy functions.

Sources: [tests/test_scipy.py:35-47](), [tests/test_scipy.py:159-208]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorial.md](docs/tutorial.md)
- [examples/define_gradient.py](examples/define_gradient.py)
- [examples/logistic_regression.py](examples/logistic_regression.py)
- [examples/lstm.py](examples/lstm.py)
- [examples/neural_net.py](examples/neural_net.py)
- [examples/rnn.py](examples/rnn.py)
- [examples/rosenbrock.py](examples/rosenbrock.py)
- [tests/check_examples_run.sh](tests/check_examples_run.sh)

</details>



## Purpose and Scope

This page demonstrates practical examples of using Autograd for automatic differentiation in various machine learning applications and optimization problems. It showcases how to use Autograd's core functionality to easily compute derivatives for everything from simple mathematical functions to complex neural networks. For details about how the core automatic differentiation system works internally, see [Core System](#2).

## Basic Usage Pattern

The most common pattern for using Autograd follows these steps:

1. Import Autograd's NumPy wrapper and gradient function
2. Define a function that returns a scalar value
3. Create a gradient function using `grad()`
4. Apply the gradient function to inputs

```mermaid
graph LR
    A["Define Function<br>with autograd.numpy"] --> B["Create Gradient Function<br>with grad()"]
    B --> C["Apply Gradient Function<br>to Inputs"]
    C --> D["Use Gradients<br>for Optimization"]
```

### Simple Example: Taylor Series Sine Function

This example shows how Autograd can differentiate a function that uses a loop, demonstrating its ability to handle arbitrary Python control flow:

```mermaid
graph LR
    F["taylor_sine(x)"] --> G["grad(taylor_sine)"]
    G --> H["grad_sine(np.pi)"]
```

Sources: [docs/tutorial.md:18-40]()

## Optimization Examples

### Logistic Regression

A complete example of training a logistic regression model for binary classification:

```mermaid
graph TD
    A["Define Model<br>logistic_predictions()"] --> B["Define Loss Function<br>training_loss()"]
    B --> C["Create Gradient Function<br>grad(training_loss)"]
    C --> D["Optimize with Gradient Descent"]
    D --> |"update weights"| B
```

The key steps are:
1. Define the sigmoid function and logistic model
2. Create a loss function based on negative log-likelihood
3. Compute the gradient of the loss function using Autograd
4. Update the weights using gradient descent

Sources: [docs/tutorial.md:42-82](), [examples/logistic_regression.py:1-38]()

### Rosenbrock Function Optimization

Autograd integrates with SciPy's optimization routines through the `value_and_grad` function:

```mermaid
graph TD
    A["Define Objective<br>rosenbrock(x)"] --> B["Create Value+Gradient Function<br>value_and_grad(rosenbrock)"]
    B --> C["Optimize with scipy.optimize.minimize"]
```

This example shows how to optimize the Rosenbrock function using conjugate gradient descent with automatically computed gradients.

Sources: [examples/rosenbrock.py:1-16]()

## Neural Network Examples

Autograd excels at neural network applications, where automatic differentiation removes the need to manually derive complex gradients.

### Multi-layer Perceptron

Implementation of a multi-layer perceptron for MNIST digit classification:

```mermaid
graph TD
    A["Define Network Architecture<br>neural_net_predict()"] --> B["Define Loss Function<br>log_posterior()"]
    B --> C["Define Training Objective<br>objective()"]
    C --> D["Create Gradient Function<br>grad(objective)"]
    D --> E["Optimize with Adam"]
    E --> |"update params"| A
    
    subgraph "Network Structure"
    Layer1["Input Layer<br>(784)"] --> Layer2["Hidden Layer 1<br>(200)"]
    Layer2 --> Layer3["Hidden Layer 2<br>(100)"]
    Layer3 --> Layer4["Output Layer<br>(10)"]
    end
```

Key components:
- Network initialization with random parameters
- Forward propagation with matrix multiplications and tanh activations
- Log posterior objective with L2 regularization
- Gradient computation and optimization using Adam

Sources: [examples/neural_net.py:1-99]()

### Recurrent Neural Network

Implementation of a character-level RNN for text generation:

```mermaid
graph TD
    A["Input Sequence"] --> B["RNN Cell<br>update_rnn()"]
    B --> |"Hidden State"| B
    B --> C["Output Probabilities<br>hiddens_to_output_probs()"]
    
    D["Define RNN Predict<br>rnn_predict()"] --> E["Define Log Likelihood<br>rnn_log_likelihood()"]
    E --> F["Define Training Loss<br>training_loss()"]
    F --> G["Create Gradient Function<br>grad(training_loss)"]
    G --> H["Optimize with Adam"]
    H --> |"update params"| D
```

The RNN implementation features:
- A recurrent cell that maintains hidden state
- Text processing utilities for one-hot encoding
- Log likelihood objective function
- Training with automatically computed gradients

Sources: [examples/rnn.py:1-129]()

### LSTM Network

Long Short-Term Memory implementation for better handling of long-range dependencies:

```mermaid
graph TD
    A["Input Sequence"] --> B["LSTM Cell<br>update_lstm()"]
    B --> |"Hiddens & Cells"| B
    B --> C["Output Probabilities<br>hiddens_to_output_probs()"]
    
    subgraph "LSTM Cell Internals"
    Input["Input"] --> Change["Change Gate"]
    Input --> Forget["Forget Gate"]
    Input --> Ingate["Input Gate"]
    Input --> Outgate["Output Gate"]
    Change --> CellUpdate["Cell Update"]
    Forget --> CellUpdate
    Ingate --> CellUpdate
    CellUpdate --> HiddenUpdate["Hidden Update"]
    Outgate --> HiddenUpdate
    end
```

The LSTM implementation includes:
- Four gates: change, forget, input, and output
- Cell and hidden state management
- Character-level text prediction

Sources: [examples/lstm.py:1-105]()

## Advanced Usage

### Custom Gradient Definitions

For cases requiring special handling, Autograd allows defining custom gradients:

```mermaid
graph TD
    A["Define Function<br>@primitive"] --> B["Define VJP Function<br>function_vjp()"]
    B --> C["Register Gradient<br>defvjp()"]
    C --> D["Use in Larger Functions"]
    D --> E["Compute Gradients<br>grad()"]
```

This approach is useful for:
- Improving numerical stability
- Optimizing performance
- Integrating external library functions
- Implementing specialized mathematical operations

The example implements a numerically stable `logsumexp` function with a custom gradient:

Sources: [examples/define_gradient.py:1-56](), [docs/tutorial.md:185-242]()

### Table of Example Applications

| Example | Description | Key Autograd Features | Source File |
|---------|-------------|----------------------|-------------|
| Logistic Regression | Binary classification | Basic gradient computation | [examples/logistic_regression.py]() |
| Rosenbrock Optimization | Function minimization | Integration with SciPy | [examples/rosenbrock.py]() |
| Neural Network | Multi-layer perceptron for MNIST | Gradient-based training of deep networks | [examples/neural_net.py]() |
| RNN | Recurrent neural network for text | Handling computation graphs with loops | [examples/rnn.py]() |
| LSTM | Long Short-Term Memory network | Complex neural architectures | [examples/lstm.py]() |
| Custom Gradient | Numerically stable logsumexp | Extending Autograd with custom VJPs | [examples/define_gradient.py]() |
| Fluid Simulation | Differentiable physics | Backpropagation through simulations | Referenced in [docs/tutorial.md:92]() |

## Compatibility Notes

When using Autograd, keep these important points in mind:

1. Use Autograd's NumPy wrapper: `import autograd.numpy as np`
2. Functions must return scalar values when using `grad()`
3. For vector outputs, use `elementwise_grad()` or `jacobian()`
4. Control flow (if, for, while) works normally
5. In-place operations on arrays being differentiated are not supported
6. Use `np.dot(A, B)` instead of `A.dot(B)`

```mermaid
graph TD
    A["Compatible Patterns"] --> A1["np.dot(A, B)"]
    A --> A2["A = A + B"]
    A --> A3["x = A[i, j]"]
    A --> A4["A = np.array([x, y])"]
    
    B["Incompatible Patterns"] --> B1["A.dot(B)"]
    B --> B2["A += B"]
    B --> B3["A[i, j] = x"]
    B --> B4["np.sum([x, y])"]
```

Sources: [docs/tutorial.md:138-182]()

---

# Page: Neural Networks

# Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lstm.py](examples/lstm.py)
- [examples/neural_net.py](examples/neural_net.py)
- [examples/rnn.py](examples/rnn.py)
- [examples/rosenbrock.py](examples/rosenbrock.py)

</details>



This document demonstrates how to implement neural networks using Autograd. It covers three types of neural network architectures: Multi-Layer Perceptrons (MLPs), Recurrent Neural Networks (RNNs), and Long Short-Term Memory (LSTM) networks. For information about custom gradients that might be useful in neural network implementations, see [Custom Gradients](#6.3).

## Introduction

Autograd's automatic differentiation capabilities make it well-suited for implementing neural networks. The library allows users to define neural networks in pure NumPy, with Autograd handling all gradient computation automatically. This document examines three example implementations from the repository.

Sources: [examples/neural_net.py:1-100](), [examples/rnn.py:1-130](), [examples/lstm.py:1-106]()

## Multi-Layer Perceptron

The MLP implementation demonstrates how to create a feedforward neural network for classification tasks, specifically for MNIST handwritten digits.

### Architecture

The MLP consists of multiple fully-connected layers with tanh activation functions. The final layer outputs class probabilities.

```mermaid
flowchart LR
    I["Input Layer (784)"] --> H1["Hidden Layer (200)"]
    H1 --> H2["Hidden Layer (100)"]
    H2 --> O["Output Layer (10)"]
    T["tanh()"] -.-> H1
    T -.-> H2
    L["logsumexp()"] -.-> O
    
    subgraph "neural_net_predict function"
        I
        H1
        H2
        O
    end
```

Sources: [examples/neural_net.py:25-33](), [examples/neural_net.py:56-57]()

### Implementation Details

The implementation consists of the following key components:

1. **Parameter Initialization**: Random initialization of weights and biases for each layer.

```mermaid
flowchart TD
    I["init_random_params()"] --> P1["Scale * Random weights"]
    I --> P2["Scale * Random biases"]
    P1 --> R["List of (weights, biases) tuples"]
    P2 --> R
```

Sources: [examples/neural_net.py:13-22]()

2. **Forward Pass**: The `neural_net_predict` function implements the forward pass through the network.

```mermaid
flowchart LR
    I["Inputs"] --> L1["Layer 1"]
    L1 --> A1["tanh"]
    A1 --> L2["Layer 2"]
    L2 --> A2["tanh"]
    A2 --> L3["Output Layer"]
    L3 --> N["Normalize (logsumexp)"]
    N --> O["Log-probabilities"]
    
    subgraph "neural_net_predict Function"
        L1
        A1
        L2
        A2
        L3
        N
    end
```

Sources: [examples/neural_net.py:25-33]()

3. **Loss Function**: The loss combines negative log-likelihood and L2 regularization.

| Component | Function | Purpose |
|-----------|----------|---------|
| Log-likelihood | `neural_net_predict` | Measure prediction accuracy |
| L2 norm | `l2_norm` | Regularization term |
| Log posterior | `log_posterior` | Combined objective function |

Sources: [examples/neural_net.py:36-45]()

4. **Training Loop**: Uses Autograd's Adam optimizer to train the network.

```mermaid
flowchart TD
    I["Initialize parameters"] --> B["Define batch_indices()"]
    B --> O["Define objective()"]
    O --> G["Get gradient using autograd.grad()"]
    G --> A["Optimize with adam()"]
    A --> P["Print performance"]
    
    subgraph "Training Process"
        B
        O
        G
        A
        P
    end
```

Sources: [examples/neural_net.py:67-99]()

## Recurrent Neural Networks

The RNN implementation demonstrates character-level text generation using a simple recurrent architecture.

### Basic RNN Architecture

```mermaid
flowchart LR
    X["Input (one-hot char)"] --> C["Concatenate"]
    H["Previous hidden state"] --> C
    C --> T["tanh"]
    T --> H'["New hidden state"]
    H' --> O["Output layer"]
    O --> L["logsumexp"]
    L --> P["Character probabilities"]
    
    subgraph "update_rnn Function"
        C
        T
    end
    
    subgraph "hiddens_to_output_probs Function"
        O
        L
    end
```

Sources: [examples/rnn.py:36-42]()

### RNN Implementation Details

1. **Parameter Structure**: The RNN parameters consist of:

```mermaid
flowchart TD
    P["RNN Parameters"] --> I["init_hiddens: Initial hidden state"]
    P --> C["change: Input-to-hidden and hidden-to-hidden weights"]
    P --> O["predict: Hidden-to-output weights"]
```

Sources: [examples/rnn.py:28-33]()

2. **Forward Propagation**: The `rnn_predict` function processes sequences of characters:

```mermaid
flowchart TD
    I["Initialize hidden state"] --> L["Loop over time steps"]
    L --> U["Update hidden state (tanh)"]
    U --> OP["Convert to output probabilities"]
    OP --> O["Return sequence of outputs"]
    
    subgraph "rnn_predict Function"
        I
        L
        U
        OP
    end
```

Sources: [examples/rnn.py:36-51]()

3. **Text Generation**: After training, new text is generated by sampling from the predicted character distribution:

```mermaid
flowchart LR
    S["Start with empty string"] --> C["Convert to one-hot encoding"]
    C --> P["Get predictions from RNN"]
    P --> L["Sample next character"]
    L --> A["Append to string"]
    A -->|Repeat| C
```

Sources: [examples/rnn.py:122-129]()

## Long Short-Term Memory Networks

The LSTM implementation demonstrates a more sophisticated recurrent architecture for text generation.

### LSTM Architecture

```mermaid
flowchart LR
    X["Input (one-hot char)"] --> CA["Concatenate"]
    H["Previous hidden state"] --> CA
    CA --> G["Gates computation"]
    G --> F["Forget gate"]
    G --> I["Input gate"]
    G --> C["Cell candidate"]
    G --> O["Output gate"]
    P["Previous cell state"] --> M1["Multiply"]
    F --> M1
    C --> M2["Multiply"]
    I --> M2
    M1 --> A["Add"]
    M2 --> A
    A --> N["New cell state"]
    N --> T["tanh"]
    T --> M3["Multiply"]
    O --> M3
    M3 --> NH["New hidden state"]
    NH --> OP["Output layer"]
    OP --> L["logsumexp"]
    L --> PR["Character probabilities"]
```

Sources: [examples/lstm.py:31-43]()

### LSTM Implementation Details

1. **Parameter Structure**: The LSTM parameters are more complex:

| Parameter | Purpose |
|-----------|---------|
| init cells | Initial cell state |
| init hiddens | Initial hidden state |
| change | Cell candidate computation |
| forget | Forget gate computation |
| ingate | Input gate computation |
| outgate | Output gate computation |
| predict | Hidden-to-output weights |

Sources: [examples/lstm.py:16-28]()

2. **Update Function**: The LSTM update function maintains both hidden states and cell states:

```mermaid
flowchart TD
    I["Input + Hidden"] --> CH["Compute change (tanh)"]
    I --> FG["Compute forget gate (sigmoid)"]
    I --> IG["Compute input gate (sigmoid)"]
    I --> OG["Compute output gate (sigmoid)"]
    
    C["Previous cell"] --> M1["Multiply"]
    FG --> M1
    
    CH --> M2["Multiply"]
    IG --> M2
    
    M1 --> A["Add"]
    M2 --> A
    
    A --> NC["New cell state"]
    NC --> T["tanh"]
    T --> M3["Multiply"]
    OG --> M3
    M3 --> NH["New hidden state"]
    
    subgraph "update_lstm Function"
        CH
        FG
        IG
        OG
        M1
        M2
        A
        NC
        T
        M3
        NH
    end
```

Sources: [examples/lstm.py:32-39]()

## Common Patterns and Autograd Features Used

All three neural network implementations share common patterns and make use of several key Autograd features:

1. **NumPy Integration**: All implementations use `autograd.numpy` as a drop-in replacement for NumPy.

```mermaid
flowchart LR
    A["Import autograd.numpy as np"] --> N["Use np functions for computation"]
    N --> G["Automatic gradient tracking"]
```

Sources: [examples/neural_net.py:5-10](), [examples/rnn.py:7-12](), [examples/lstm.py:9-13]()

2. **Gradient Computation**: The `grad` function is used to compute gradients of the loss function with respect to parameters.

```mermaid
flowchart LR
    D["Define objective function"] --> G["objective_grad = grad(objective)"]
    G --> O["Use in optimizer"]
```

Sources: [examples/neural_net.py:82](), [examples/rnn.py:115](), [examples/lstm.py:91]()

3. **Optimization**: All examples use the `adam` optimizer from `autograd.misc.optimizers`.

```mermaid
flowchart TD
    G["objective_grad"] --> A["adam optimizer"]
    P["initial_params"] --> A
    S["step_size"] --> A
    I["num_iters"] --> A
    C["callback function"] --> A
    A --> O["optimized_params"]
```

Sources: [examples/neural_net.py:93-99](), [examples/rnn.py:118](), [examples/lstm.py:94]()

4. **Numerical Stability**: `logsumexp` from `autograd.scipy.special` is used for numerical stability in computing normalized probabilities.

| Function | Usage | Benefit |
|----------|-------|---------|
| logsumexp | Normalize log-probabilities | Prevents numerical underflow/overflow |

Sources: [examples/neural_net.py:33](), [examples/rnn.py:42](), [examples/lstm.py:43]()

## Conclusion

Autograd provides a flexible foundation for implementing various neural network architectures. The examples demonstrate how to build MLPs, RNNs, and LSTMs using Autograd's automatic differentiation capabilities, with minimal boilerplate code.

The core advantage of using Autograd for neural networks is the ability to define arbitrary computational graphs in pure NumPy and automatically compute gradients, without the need for manual derivation of backward passes or specialized layer abstractions.

Sources: [examples/neural_net.py:1-100](), [examples/rnn.py:1-130](), [examples/lstm.py:1-106]()

---

# Page: Fluid Simulation

# Fluid Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/sinusoid.py](examples/sinusoid.py)
- [examples/tanh.png](examples/tanh.png)
- [examples/tanh.py](examples/tanh.py)

</details>



This page explains how Autograd is used for optimizing fluid dynamics simulations. By leveraging automatic differentiation, Autograd allows developers to compute gradients through complex physics simulations, enabling gradient-based optimization of fluid dynamics parameters, initial conditions, or target states. This demonstrates the power of Autograd beyond traditional machine learning applications.

For information about other usage examples, see [Neural Networks](#6.1) and [Custom Gradients](#6.3).

## Overview and Purpose

The fluid simulation example demonstrates how Autograd can differentiate through the complex numerical calculations required for fluid dynamics. This enables several powerful capabilities:

1. Optimizing simulation parameters to achieve desired fluid behaviors
2. Solving inverse problems (finding initial conditions that lead to specific outcomes)
3. Differentiating through iterative, time-dependent physics simulations

The key insight is that by implementing the entire fluid simulation using Autograd's NumPy interface, every step of the simulation becomes automatically differentiable, allowing efficient computation of gradients through backpropagation.

Sources: [README.md:67-69]()

## Architecture and Workflow

The fluid simulation system consists of several interconnected components that work together to implement differentiable fluid dynamics:

```mermaid
graph TD
    subgraph "Simulation Components"
        FluidState["Fluid State Arrays"] --> PhysicsUpdate["Physics Update Functions"]
        PhysicsUpdate --> SimulationLoop["Simulation Loop"]
        SimulationLoop --> FinalState["Final State"]
    end
    
    subgraph "Optimization Components"
        FinalState --> ObjectiveFunction["Objective Function"]
        ObjectiveFunction --> GradCalculation["Gradient Calculation"]
        GradCalculation --> ParameterUpdate["Parameter Update"]
        ParameterUpdate --> FluidState
    end
    
    subgraph "Autograd Core"
        ObjectiveFunction --> GradFunc["grad() Function"]
        GradFunc --> AutoDiff["Automatic Differentiation"]
        AutoDiff --> GradCalculation
    end
```

The typical workflow for optimizing fluid simulations follows these steps:

1. **Define the simulation**: Implement fluid dynamics using Autograd's NumPy
2. **Set up optimization**: Define an objective function that evaluates simulation quality
3. **Compute gradients**: Use Autograd to calculate gradients of the objective with respect to parameters
4. **Update parameters**: Apply gradient-based optimization to improve the simulation

Sources: [README.md:67-69](), [examples/tanh.py:20-34]()

## Implementation Components

A differentiable fluid simulation consists of these core components:

```mermaid
flowchart TD
    subgraph "Fluid Simulation System"
        IC["Initial Conditions\n(velocity, density fields)"] --> SimFunc["run_simulation()"]
        Params["Simulation Parameters\n(viscosity, forces, etc.)"] --> SimFunc
        SimFunc --> States["Time-evolved States"]
        States --> ObjFunc["objective_function()"]
        ObjFunc --> Loss["Loss Value"]
        
        Loss --> |"grad(objective_function)"| Gradients["Parameter Gradients"]
        Gradients --> Optimizer["Optimization Algorithm"]
        Optimizer --> |"Updated"| IC
        Optimizer --> |"Updated"| Params
    end
```

### Key Components:

1. **Fluid State Representation**: NumPy arrays storing velocity fields, pressure, and other quantities
2. **Physics Update Functions**: Implement discretized versions of fluid dynamics equations
3. **Simulation Loop**: Iteratively applies physics updates to evolve the system
4. **Objective Function**: Evaluates simulation quality based on desired outcomes
5. **Gradient Calculation**: Uses Autograd's `grad()` to calculate parameter gradients

Sources: [examples/tanh.py:20-34](), [examples/sinusoid.py:7-15]()

## Computational Graph and Differentiation

Autograd's ability to differentiate through the simulation relies on building a computational graph that captures every operation:

| Simulation Step | Computational Graph Element | Gradient Calculation |
|-----------------|---------------------------|---------------------|
| Initial state setup | Input nodes (parameters) | Leaf nodes for backpropagation |
| Physics calculations | Mathematical operations | Chain rule applied automatically |
| Timestep iterations | Nested function compositions | Reverse-mode differentiation |
| Objective evaluation | Final output calculation | Starting point for backpropagation |

The entire simulation becomes one large differentiable function that maps from input parameters to the output objective value. Autograd's reverse-mode differentiation efficiently computes gradients even when the simulation has many timesteps and parameters.

Sources: [examples/tanh.py:20-34](), [examples/sinusoid.py:25-35]()

## Challenges and Solutions

Implementing differentiable fluid simulations presents several challenges:

### Memory Requirements

For long simulations, storing the entire computational graph can require significant memory. Solutions include:

- Checkpointing techniques that trade computation for memory
- Carefully designed simulation architectures that limit graph size

### Numerical Stability

Fluid simulations can involve operations that cause gradient instabilities:

- Using appropriate discretization schemes
- Implementing smooth approximations to non-differentiable operations
- Carefully handling boundary conditions

### Computational Efficiency

Optimizing performance requires:

- Vectorized operations to leverage NumPy's efficiency
- Careful design of the simulation loop to avoid redundant calculations
- Balancing simulation accuracy with computational requirements

Sources: [examples/sinusoid.py:25-35]()

## Application Examples

The fluid simulation demonstrates several powerful applications:

1. **Parameter Optimization**: Finding optimal fluid parameters (viscosity, density, etc.)
2. **Control Optimization**: Determining forces or boundary conditions to achieve desired flows
3. **Inverse Design**: Working backward from a target state to find initial conditions
4. **System Identification**: Inferring physical parameters from observed dynamics

Sources: [README.md:67-69]()

## Visualization and Analysis

The fluid simulation example includes visualization capabilities to help understand the optimization process:

- Rendering the evolving fluid state as an animation
- Tracking optimization progress through objective function values
- Visualizing gradient fields to understand sensitivity to parameters

Sources: [README.md:67-69]()

## Implementation Insights

To implement a differentiable fluid simulation with Autograd:

1. **Use autograd.numpy consistently**: Replace all NumPy operations with their Autograd equivalents
2. **Vectorize operations**: Prefer vectorized operations over explicit loops
3. **Ensure differentiability**: Avoid non-differentiable operations or implement smooth approximations
4. **Design appropriate objectives**: Craft objective functions that effectively capture desired behaviors

By leveraging Autograd's automatic differentiation capabilities, complex fluid dynamics simulations become amenable to gradient-based optimization techniques, opening up powerful new applications in physics-based simulation.

Sources: [examples/tanh.py:20-34](), [examples/sinusoid.py:38-42]()

---

# Page: Custom Gradients

# Custom Gradients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorial.md](docs/tutorial.md)
- [examples/define_gradient.py](examples/define_gradient.py)
- [examples/logistic_regression.py](examples/logistic_regression.py)
- [tests/check_examples_run.sh](tests/check_examples_run.sh)

</details>



## Purpose

This document explains how to define custom gradient functions in Autograd. Custom gradients are useful when you need to differentiate functions that depend on external library calls, C code, or when you want to optimize the gradient computation for speed or numerical stability. This capability allows users to extend Autograd's functionality beyond its built-in differentiation rules.

For information on the general differentiation mechanism, see [Automatic Differentiation Core](#2.1). For implementing neural networks using these primitives, see [Neural Networks](#6.1).

## Overview

Autograd computes gradients by tracking operations during function execution and applying the chain rule during backward propagation. Sometimes, you may need to define your own gradient rules for functions that:

1. Call external libraries not understood by Autograd
2. Require special numerical stability considerations
3. Would benefit from hand-optimized gradient implementations

Custom gradients integrate into Autograd's system via three key components:

```mermaid
flowchart TD
    subgraph "Custom Gradient Flow"
        A["@primitive Decorator"] --> B["VJP Function Definition"]
        B --> C["defvjp Registration"]
    end
    
    A -->|"Makes function\na primitive op"| D["Autograd Primitive Registry"]
    C -->|"Associates primitive\nwith gradient rule"| E["VJP Registry"]
    
    D --> F["Computational Graph"]
    E --> G["Backward Pass"]
    
    F --> G
    G --> H["Computed Gradient"]
```

Sources: [docs/tutorial.md:186-227](). [examples/define_gradient.py:12-42]().

## Defining a Primitive Function

The first step is to create a function that Autograd treats as a "primitive" or atomic operation. This tells Autograd not to look inside the function but instead to use a custom rule for computing its gradient.

```mermaid
flowchart LR
    A["Normal Python Function"] -->|"@primitive\ndecorator"| B["Primitive Function"]
    B -->|"During execution"| C["Adds to computational graph\nwithout looking inside"]
```

To define a primitive function, use the `@primitive` decorator from `autograd.extend`:

Sources: [examples/define_gradient.py:12-20](). [docs/tutorial.md:196-205]().

## Vector-Jacobian Product (VJP) Functions

After defining a primitive function, you need to specify how to compute its gradient. In Autograd, this is done by defining a Vector-Jacobian Product (VJP) function.

### Understanding VJPs

The VJP function defines how to multiply a gradient vector with the Jacobian of your primitive function without explicitly forming the Jacobian matrix.

```mermaid
flowchart TD
    subgraph "VJP Function Structure"
        A["def my_vjp(ans, x):"] --> B["return lambda g: ..."]
    end
    
    C["Output y=f(x)"] -->|"Stored in"| D["ans parameter"]
    E["Input x"] -->|"Stored in"| F["x parameter"]
    G["Upstream gradient g"] -->|"Passed to"| H["lambda function"]
    H -->|"Computes"| I["g * df/dx"]
```

The VJP function:
1. Takes two parameters: `ans` (the output of your primitive function) and `x` (the input to your primitive function)
2. Returns a function that takes a gradient vector `g` and multiplies it with the Jacobian of your primitive function

Sources: [examples/define_gradient.py:23-38](). [docs/tutorial.md:213-221]().

## Registering Custom Gradients

Once you've defined your primitive function and its VJP function, you need to register them with Autograd using `defvjp`:

```mermaid
flowchart LR
    A["Primitive Function"] -->|"defvjp"| C["Autograd VJP Registry"]
    B["VJP Function"] -->|"defvjp"| C
```

Sources: [docs/tutorial.md:225-226](). [examples/define_gradient.py:41-42]().

## Complete Example: Custom Gradient for logsumexp

Here's a complete example from the Autograd documentation, showing how to implement a numerically stable `logsumexp` function with a custom gradient:

### Step 1: Define the primitive function

The function is decorated with `@primitive` to tell Autograd to treat it as a black box:

Sources: [examples/define_gradient.py:16-20](). [docs/tutorial.md:196-205]().

### Step 2: Define the VJP function

The VJP function computes how gradients flow through this operation:

Sources: [examples/define_gradient.py:29-38](). [docs/tutorial.md:213-221]().

### Step 3: Register the VJP

Connect the primitive function with its gradient rule:

Sources: [examples/define_gradient.py:41-42](). [docs/tutorial.md:225-226]().

### Step 4: Use the custom function in differentiable code

After defining your custom gradient, you can use the function in any larger computation that you want to differentiate:

Sources: [examples/define_gradient.py:47-53](). [docs/tutorial.md:228-240]().

## Integration with Autograd's Architecture

Custom gradients integrate seamlessly with Autograd's reverse-mode differentiation system:

```mermaid
flowchart TD
    subgraph "User Code"
        A["User Function"]
        B["Custom Primitive"]
        C["Custom VJP"]
    end
    
    subgraph "Autograd Core"
        D["Primitive Registry"]
        E["VJP Registry"]
        F["Tracing Engine"]
        G["Computational Graph"]
        H["Backward Pass"]
    end
    
    A -->|"Uses"| B
    A -->|"Differentiable with grad()"| I["Gradient Function"]
    
    B -->|"Registered via @primitive"| D
    C -->|"Registered via defvjp"| E
    
    I -->|"Initiates"| F
    F -->|"Records operations"| G
    D -->|"Operations tracked in"| G
    
    G -->|"Traversed during"| H
    E -->|"Rules used in"| H
    H -->|"Produces"| J["Computed Gradient"]
```

Sources: [docs/tutorial.md:95-107](). [docs/tutorial.md:186-227]().

## VJP Function Details

Understanding how to write an effective VJP function is key to creating custom gradients:

```mermaid
flowchart LR
    subgraph "Forward Computation"
        A["Input x"] -->|"f(x)"| B["Output y"]
    end
    
    subgraph "Backward Computation (VJP)"
        C["Output gradient g"] -->|"VJP(g, y, x)"| D["Input gradient"]
        B -->|"Used in"| E["VJP calculation"]
        A -->|"Used in"| E
        E -->|"Computes"| D
    end
```

### Key Properties of VJP Functions:

1. **Closure Structure**: Takes the output (`ans`) and input (`x`) of the original function
2. **Returns a Function**: This inner function takes the upstream gradient (`g`) and returns the product of `g` with the Jacobian of the original function
3. **Differentiability**: For higher-order derivatives, the VJP function itself must be differentiable by Autograd
4. **Efficiency**: Computes the Vector-Jacobian product without explicitly forming the full Jacobian matrix

Sources: [examples/define_gradient.py:29-38](). [docs/tutorial.md:213-221]().

## Best Practices

When implementing custom gradients, consider these guidelines:

1. **Ensure Numerical Stability**: Like the `logsumexp` example, prioritize numerical stability in both the forward and backward computations
2. **Support Higher-Order Derivatives**: Use Autograd-compatible operations inside your VJP function if you need higher-order derivatives
3. **Avoid In-Place Operations**: Don't modify inputs in-place inside your primitive function
4. **Verify Correctness**: Use Autograd's testing utilities to verify your gradients:

```python
from autograd.test_util import check_grads
check_grads(your_function, modes=["rev"])(example_input)
```

5. **Memory Efficiency**: Avoid closing over large arrays in your VJP function that aren't needed

Sources: [examples/define_gradient.py:55-56](). [docs/tutorial.md:183-184]().

## Common Use Cases

Custom gradients are particularly useful for:

1. **Numerically Stable Operations**: Mathematical functions that need special handling for stability
2. **External Library Integration**: Wrapping non-Autograd functions from external libraries
3. **Performance Optimization**: Hand-optimizing gradient computation for computationally intensive operations
4. **Special Mathematical Operations**: Defining gradients for special functions not included in Autograd

Sources: [docs/tutorial.md:187-191](). [examples/define_gradient.py:1-3]().

## Limitations and Considerations

When using custom gradients, be aware of these limitations:

1. Custom gradients need to be carefully tested for correctness
2. For higher-order derivatives, the VJP function must itself be differentiable
3. There is a tradeoff between performance optimization and code complexity

Sources: [examples/define_gradient.py:30-36](). [docs/tutorial.md:183-184]().

## Conclusion

Custom gradients provide the flexibility to extend Autograd's capabilities while maintaining the simplicity of its API. By defining your own primitive functions and their corresponding VJP functions, you can integrate external code, optimize performance, and ensure numerical stability while still benefiting from Autograd's automatic differentiation system.