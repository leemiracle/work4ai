<!-- source: DeepWiki mcp.deepwiki.com · repo HIPS/autograd · page 1 Overview · fetched 2026-11-17 -->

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

