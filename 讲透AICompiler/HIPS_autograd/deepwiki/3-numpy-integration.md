<!-- source: DeepWiki mcp.deepwiki.com · repo HIPS/autograd · page 3 NumPy Integration · fetched 2026-11-17 -->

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

