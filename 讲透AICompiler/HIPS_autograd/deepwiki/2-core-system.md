<!-- source: DeepWiki mcp.deepwiki.com · repo HIPS/autograd · page 2 Core System · fetched 2026-11-17 -->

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

