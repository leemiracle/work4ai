<!-- source: DeepWiki mcp.deepwiki.com · repo jax-ml/jax · page 3 High-Level APIs · fetched 2026-11-17 -->

# High-Level APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/jax.numpy.rst](docs/jax.numpy.rst)
- [docs/jax.random.rst](docs/jax.random.rst)
- [jax/_src/dtypes.py](jax/_src/dtypes.py)
- [jax/_src/numpy/lax_numpy.py](jax/_src/numpy/lax_numpy.py)
- [jax/_src/numpy/reductions.py](jax/_src/numpy/reductions.py)
- [jax/_src/numpy/ufuncs.py](jax/_src/numpy/ufuncs.py)
- [jax/_src/numpy/util.py](jax/_src/numpy/util.py)
- [jax/_src/prng.py](jax/_src/prng.py)
- [jax/_src/public_test_util.py](jax/_src/public_test_util.py)
- [jax/_src/random.py](jax/_src/random.py)
- [jax/dtypes.py](jax/dtypes.py)
- [jax/numpy/__init__.py](jax/numpy/__init__.py)
- [jax/numpy/__init__.pyi](jax/numpy/__init__.pyi)
- [jax/random.py](jax/random.py)
- [jax/test_util.py](jax/test_util.py)
- [tests/array_extensibility_test.py](tests/array_extensibility_test.py)
- [tests/dtypes_test.py](tests/dtypes_test.py)
- [tests/lax_numpy_operators_test.py](tests/lax_numpy_operators_test.py)
- [tests/lax_numpy_reducers_test.py](tests/lax_numpy_reducers_test.py)
- [tests/lax_numpy_test.py](tests/lax_numpy_test.py)
- [tests/random_lax_test.py](tests/random_lax_test.py)
- [tests/random_test.py](tests/random_test.py)

</details>



## Purpose and Scope

This page provides an overview of JAX's high-level user-facing APIs. These APIs form the primary interface through which users interact with JAX, providing NumPy-compatible array operations, random number generation, and other high-level functionality. All high-level APIs are implemented by composing primitive operations from `jax.lax` (documented in [LAX Primitives](#2.2)), which enables automatic differentiation and other transformations.

The high-level API layer consists of:
- **`jax.numpy`** - NumPy-compatible array operations including ufuncs, linear algebra, FFT, and array manipulation
- **`jax.random`** - Functional pseudo-random number generation with explicit key management
- **Additional utilities** - Scipy-compatible APIs, testing utilities, and array protocols

This page focuses on the overall organization and design principles of these APIs. For implementation details, see:
- [NumPy API Implementation](#3.1) - How `jax.numpy` reimplements NumPy using LAX primitives
- [Random Number Generation](#3.2) - PRNG system architecture and key management

**Sources:** [jax/numpy/__init__.py:1-498](), [jax/random.py:1-256](), [jax/_src/numpy/lax_numpy.py:15-25](), [docs/jax.numpy.rst:1-50]()

## API Architecture Overview

High-level APIs in JAX follow a layered design that separates user-facing functionality from underlying primitives:

**High-Level API Architecture**

```mermaid
graph TB
    subgraph "User Interface Layer"
        JNP["jax.numpy<br/>NumPy-compatible operations"]
        JRAND["jax.random<br/>PRNG operations"]
        JSCIPY["jax.scipy<br/>SciPy-compatible operations"]
    end
    
    subgraph "API Implementation Layer"
        UFUNC["ufuncs.py<br/>Universal functions"]
        CREATION["array_creation.py<br/>Array constructors"]
        REDUCE["reductions.py<br/>Aggregations"]
        LINALG["linalg/<br/>Linear algebra"]
        RANDOM_IMPL["random.py<br/>Sampling functions"]
        PRNG["prng.py<br/>PRNG infrastructure"]
    end
    
    subgraph "Type & Shape Handling"
        DTYPE["dtypes.py<br/>Type system & promotion"]
        UTIL["util.py<br/>Shape broadcasting"]
    end
    
    subgraph "Primitive Layer"
        LAX["jax.lax<br/>Primitive operations"]
    end
    
    JNP --> UFUNC
    JNP --> CREATION
    JNP --> REDUCE
    JNP --> LINALG
    JRAND --> RANDOM_IMPL
    RANDOM_IMPL --> PRNG
    
    UFUNC --> DTYPE
    CREATION --> DTYPE
    REDUCE --> DTYPE
    UFUNC --> UTIL
    REDUCE --> UTIL
    
    DTYPE --> LAX
    UTIL --> LAX
    UFUNC --> LAX
    CREATION --> LAX
    REDUCE --> LAX
    LINALG --> LAX
    PRNG --> LAX
```

**Sources:** [jax/numpy/__init__.py:1-498](), [jax/random.py:1-256](), [jax/_src/numpy/lax_numpy.py:1-50](), [jax/_src/random.py:1-120](), [jax/_src/prng.py:78-103]()

## Module Organization

### jax.numpy: NumPy API Compatibility

The `jax.numpy` module reimplements the NumPy API using JAX primitives. It is organized into functional categories:

| Category | Module Location | Example Functions |
|----------|----------------|-------------------|
| **Array Construction** | `array_creation.py` | `zeros()`, `ones()`, `arange()`, `linspace()` |
| **Universal Functions** | `ufuncs.py` | `sin()`, `cos()`, `exp()`, `add()`, `multiply()` |
| **Reductions** | `reductions.py` | `sum()`, `mean()`, `max()`, `min()`, `all()`, `any()` |
| **Linear Algebra** | `linalg/` | `matmul()`, `dot()`, `svd()`, `eig()`, `inv()` |
| **FFT Operations** | `fft/` | `fft()`, `ifft()`, `fft2()`, `rfft()` |
| **Indexing** | `indexing.py` | `take()`, `put()`, `take_along_axis()` |
| **Shape Manipulation** | `lax_numpy.py` | `reshape()`, `transpose()`, `stack()`, `concatenate()` |

The module provides two sub-namespaces:
- **`jax.numpy.fft`** - Fast Fourier Transform operations
- **`jax.numpy.linalg`** - Linear algebra routines

**Sources:** [jax/numpy/__init__.py:18-308](), [docs/jax.numpy.rst:1-100]()

### jax.random: Functional PRNG

The `jax.random` module provides functional pseudo-random number generation with explicit key management:

| Category | Example Functions |
|----------|-------------------|
| **Key Management** | `key()`, `split()`, `fold_in()`, `key_data()` |
| **Uniform Sampling** | `uniform()`, `randint()`, `choice()`, `permutation()` |
| **Normal Distributions** | `normal()`, `truncated_normal()`, `multivariate_normal()` |
| **Discrete Distributions** | `bernoulli()`, `categorical()`, `poisson()` |
| **Continuous Distributions** | `exponential()`, `gamma()`, `beta()`, `cauchy()` |

Unlike NumPy's stateful random number generator, JAX requires explicit PRNG keys, enabling reproducibility and parallel sampling.

**Sources:** [jax/random.py:1-256](), [jax/_src/random.py:1-150](), [docs/jax.random.rst:1-100]()

## Relationship to Lower Layers

High-level APIs are implemented entirely in terms of LAX primitives, enabling transformations to work uniformly:

**NumPy to LAX Lowering Examples**

```mermaid
graph LR
    subgraph "jax.numpy"
        ADD["jnp.add(x, y)"]
        SIN["jnp.sin(x)"]
        SUM["jnp.sum(x, axis=0)"]
        DOT["jnp.dot(A, b)"]
    end
    
    subgraph "Type/Shape Processing"
        PROMO["promote_dtypes()<br/>promote_shapes()"]
    end
    
    subgraph "jax.lax Primitives"
        ADD_P["lax.add"]
        SIN_P["lax.sin"]
        REDUCE["lax.reduce"]
        DOT_GEN["lax.dot_general"]
    end
    
    ADD --> PROMO
    SIN --> PROMO
    SUM --> PROMO
    DOT --> PROMO
    
    PROMO --> ADD_P
    PROMO --> SIN_P
    PROMO --> REDUCE
    PROMO --> DOT_GEN
```

Common lowering patterns:
- **Element-wise operations** → Direct LAX primitive calls after type promotion
- **Reductions** → `lax.reduce()` with appropriate combining functions
- **Matrix operations** → `lax.dot_general()` with dimension specifications
- **Indexing** → `lax.gather()` or `lax.dynamic_slice()`
- **Updates** → `lax.scatter()` variants for functional array updates

This layered design means that:
1. Transformations (JIT, grad, vmap) only need to understand LAX primitives
2. New primitives automatically work with all transformations
3. High-level APIs inherit optimization and compilation benefits from LAX

**Sources:** [jax/_src/numpy/lax_numpy.py:15-25](), [jax/_src/numpy/ufuncs.py:66-82](), [jax/_src/numpy/reductions.py:1-100]()

## Core Design Principles

### Functional Programming Model

JAX's high-level APIs follow functional programming principles to enable transformations and compilation:

**Immutability**: JAX arrays are immutable. Updates create new arrays rather than modifying in place:

```python
# NumPy (in-place mutation)
x[i] = y

# JAX (functional update)
x_new = x.at[i].set(y)
```

The `.at` property provides functional update operations: `set()`, `add()`, `mul()`, `min()`, `max()`.

**Pure Functions**: Operations have no side effects and produce the same output for the same input, enabling:
- Safe parallelization and reordering
- Caching and memoization (JIT compilation)
- Reproducible random number generation

**Explicit State**: State that would be implicit in NumPy must be explicit in JAX:
- Random number generation requires explicit keys (no global state)
- Device placement is explicit (no default device)
- Sharding specifications are explicit when needed

**Sources:** [jax/_src/ops/scatter.py:42-88](), [docs/jax.numpy.rst:14-23]()

### Type Promotion and Broadcasting

High-level APIs handle type promotion and shape broadcasting automatically:

**Type Promotion**: JAX uses configurable type promotion rules via `jax_numpy_dtype_promotion`:
- `"standard"` - Array API compliant, less aggressive than NumPy
- `"strict"` - Minimal implicit promotion
- Legacy mode for NumPy compatibility

**Shape Broadcasting**: Arrays are automatically broadcast to compatible shapes following NumPy rules. The `jax_numpy_rank_promotion` flag controls implicit rank promotion:
- `"allow"` - Permit rank promotion (NumPy-like)
- `"warn"` - Allow but warn
- `"raise"` - Disallow rank promotion

These features are implemented in the type/shape handling layer and applied before calling LAX primitives.

**Sources:** [jax/_src/numpy/util.py:46-117](), [jax/_src/dtypes.py:248-510]()

### Device Placement

Arrays can be explicitly placed on devices using `device` or `out_sharding` parameters:

```python
# Place on specific device
x = jnp.array([1, 2, 3], device=jax.devices()[0])

# Place with sharding specification
from jax.sharding import NamedSharding, PartitionSpec as P
x = jnp.arange(8, out_sharding=NamedSharding(mesh, P('x')))
```

Device placement is handled at array construction time and preserved through operations.

**Sources:** [jax/_src/numpy/lax_numpy.py:60-72](), [jax/_src/sharding_impls.py]() (referenced)

## API Surface Overview

### jax.numpy Categories

The `jax.numpy` API covers approximately 450 functions organized into categories:

| Category | Count | Examples |
|----------|-------|----------|
| **Array Creation** | ~40 | `array()`, `zeros()`, `ones()`, `arange()`, `linspace()`, `eye()` |
| **Universal Functions** | ~100 | `sin()`, `cos()`, `exp()`, `add()`, `multiply()`, `abs()`, `sqrt()` |
| **Array Manipulation** | ~60 | `reshape()`, `transpose()`, `concatenate()`, `stack()`, `split()` |
| **Indexing** | ~20 | `take()`, `put()`, `where()`, `compress()`, `extract()` |
| **Reductions** | ~30 | `sum()`, `mean()`, `max()`, `min()`, `all()`, `any()`, `std()` |
| **Linear Algebra** | ~30 | `dot()`, `matmul()`, `svd()`, `eig()`, `inv()`, `solve()` |
| **FFT** | ~15 | `fft()`, `ifft()`, `rfft()`, `fft2()`, `fftn()` |
| **Statistical** | ~25 | `mean()`, `median()`, `std()`, `var()`, `corrcoef()`, `histogram()` |
| **Sorting** | ~10 | `sort()`, `argsort()`, `partition()`, `searchsorted()` |
| **Logic** | ~20 | `all()`, `any()`, `isnan()`, `isinf()`, `allclose()` |
| **Other** | ~100 | Type handling, I/O, polynomial operations, window functions |

**Sources:** [jax/numpy/__init__.py:18-493](), [docs/jax.numpy.rst:44-437]()

### jax.random Categories  

The `jax.random` API provides approximately 40 functions:

| Category | Count | Examples |
|----------|-------|----------|
| **Key Management** | ~7 | `key()`, `split()`, `fold_in()`, `key_data()`, `wrap_key_data()` |
| **Continuous Distributions** | ~15 | `uniform()`, `normal()`, `exponential()`, `gamma()`, `beta()` |
| **Discrete Distributions** | ~8 | `bernoulli()`, `categorical()`, `poisson()`, `randint()`, `choice()` |
| **Specialized** | ~10 | `multivariate_normal()`, `truncated_normal()`, `ball()`, `orthogonal()` |

**Sources:** [jax/random.py:207-255](), [docs/jax.random.rst:9-70]()

## Differences from NumPy

JAX's NumPy implementation differs from standard NumPy in several important ways to support functional programming and JIT compilation:

### Core Differences

| Aspect | NumPy | JAX NumPy | Reason |
|--------|-------|-----------|--------|
| **Mutability** | Arrays are mutable: `x[i] = y` | Arrays are immutable: `x = x.at[i].set(y)` | Functional programming model |
| **Out Parameter** | Supported: `np.add(x, y, out=z)` | Not supported | Arrays are immutable |
| **Views** | `reshape()`, `transpose()` return views | Always return copies (optimized by XLA) | Simplifies memory model |
| **Dynamic Shapes** | `nonzero()`, `unique()` work directly | Require `size` parameter for JIT | Static shape requirement |
| **Type Promotion** | Aggressive float64 promotion | Configurable, less aggressive by default | Performance and compatibility |
| **Random State** | Global state: `np.random.seed()` | Explicit keys: `jax.random.key()` | Reproducibility and purity |

### Type Promotion Behavior

JAX's type promotion can be configured via `jax_numpy_dtype_promotion`:
- **`"standard"`** (recommended) - Follows Array API standard, less aggressive promotion
- **`"strict"`** - Strict type checking, minimal implicit promotion  
- Legacy mode available for NumPy compatibility

Example difference:
```python
import numpy as np
import jax.numpy as jnp

# NumPy promotes to float64 by default
np.array([1, 2, 3]).mean()  # dtype: float64

# JAX promotes to float32 by default (unless jax_enable_x64=True)
jnp.array([1, 2, 3]).mean()  # dtype: float32
```

### Data-Dependent Shapes

Operations with output shapes depending on input *values* require explicit `size` parameter:

```python
# NumPy - works fine
np_result = np.nonzero(x)  # shape depends on x values

# JAX - needs size for JIT
jax_result = jnp.nonzero(x, size=10)  # must specify max size
```

Affected functions: `nonzero()`, `where()`, `unique()`, `argwhere()`, `flatnonzero()`

### Extended Dtypes

JAX supports additional dtypes for hardware acceleration:
- **`bfloat16`** - Brain floating point (TPU-optimized)
- **`float8_e4m3fn`, `float8_e5m2`** - 8-bit floating point types
- **`int4`, `uint4`** - 4-bit integer types
- **`int2`, `uint2`** - 2-bit integer types

**Sources:** [docs/jax.numpy.rst:8-32](), [jax/_src/numpy/lax_numpy.py:15-25](), [jax/_src/dtypes.py:1-250]()

## Array API Standard Compatibility

Starting with JAX v0.4.32, `jax.Array` and `jax.numpy` are compatible with the Python Array API Standard. Access the Array API namespace via:

```python
def f(x):
    nx = x.__array_namespace__()
    return nx.sin(x) ** 2 + nx.cos(x) ** 2
```

JAX departs from the standard in areas related to mutability, as JAX arrays are immutable.

**Sources:** [docs/jax.numpy.rst:536-568]()

---

