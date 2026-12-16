<!-- source: DeepWiki mcp.deepwiki.com · repo unifyai/ivy · page 3 Unified Functional API · fetched 2026-11-19 -->

# Unified Functional API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/data_classes/array/creation.py](ivy/data_classes/array/creation.py)
- [ivy/data_classes/container/creation.py](ivy/data_classes/container/creation.py)
- [ivy/functional/backends/jax/creation.py](ivy/functional/backends/jax/creation.py)
- [ivy/functional/backends/jax/general.py](ivy/functional/backends/jax/general.py)
- [ivy/functional/backends/mxnet/creation.py](ivy/functional/backends/mxnet/creation.py)
- [ivy/functional/backends/mxnet/general.py](ivy/functional/backends/mxnet/general.py)
- [ivy/functional/backends/numpy/creation.py](ivy/functional/backends/numpy/creation.py)
- [ivy/functional/backends/numpy/general.py](ivy/functional/backends/numpy/general.py)
- [ivy/functional/backends/paddle/creation.py](ivy/functional/backends/paddle/creation.py)
- [ivy/functional/backends/paddle/general.py](ivy/functional/backends/paddle/general.py)
- [ivy/functional/backends/tensorflow/creation.py](ivy/functional/backends/tensorflow/creation.py)
- [ivy/functional/backends/tensorflow/general.py](ivy/functional/backends/tensorflow/general.py)
- [ivy/functional/backends/torch/creation.py](ivy/functional/backends/torch/creation.py)
- [ivy/functional/backends/torch/general.py](ivy/functional/backends/torch/general.py)
- [ivy/functional/ivy/creation.py](ivy/functional/ivy/creation.py)
- [ivy/functional/ivy/general.py](ivy/functional/ivy/general.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_creation.py](ivy_tests/test_ivy/test_functional/test_core/test_creation.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_general.py](ivy_tests/test_ivy/test_functional/test_core/test_general.py)

</details>



The Unified Functional API is the core of Ivy, providing a framework-agnostic namespace (`ivy.functional.ivy`) that standardizes operations across PyTorch, TensorFlow, JAX, NumPy, and PaddlePaddle. It serves as a superset of the [Array API Standard](https://data-apis.org/array-api/latest/), extending it with neural network layers, gradients, and specialized mathematical operations.

### The Dispatch Pattern
Every function in the unified API follows a dispatch pattern. When an Ivy function is called, it delegates the execution to the currently active backend. This is achieved through a pipeline of decorators that handle array conversion, device placement, and nestable container support.

For example, `ivy.asarray` uses several specialized decorators to ensure the input object is correctly transformed for the backend:
- `_asarray_to_native_arrays_and_back` [ivy/functional/ivy/creation.py:135-157]()
- `_asarray_infer_dtype` [ivy/functional/ivy/creation.py:160-181]()
- `_asarray_handle_nestable` [ivy/functional/ivy/creation.py:42-74]()

### System Architecture: API to Backend Mapping

The following diagram illustrates how a high-level call to the Unified API is dispatched to specific backend implementations.

**Functional Dispatch Flow**
```mermaid
graph TD
    User["User Code"] -- "calls" --> IvyAPI["ivy.functional.ivy (e.g., arange)"]
    IvyAPI -- "decorated by" --> Wrap["Function Wrapping Pipeline"]
    Wrap -- "calls" --> BackendHandler["ivy.utils.backend.current_backend"]
    
    subgraph Backends ["Backend Implementations"]
        Torch["ivy.functional.backends.torch.creation.arange"]
        TF["ivy.functional.backends.tensorflow.creation.arange"]
        JAX["ivy.functional.backends.jax.creation.arange"]
        NP["ivy.functional.backends.numpy.creation.arange"]
    end
    
    BackendHandler -- "dispatches to" --> Torch
    BackendHandler -- "dispatches to" --> TF
    BackendHandler -- "dispatches to" --> JAX
    BackendHandler -- "dispatches to" --> NP
```
Sources: [ivy/functional/ivy/creation.py:51-60](), [ivy/functional/backends/torch/creation.py:51-79](), [ivy/functional/backends/tensorflow/creation.py:37-75](), [ivy/functional/backends/jax/creation.py:31-50](), [ivy/functional/backends/numpy/creation.py:25-43]()

---

## 3.1 Array Creation & Manipulation
This domain covers the fundamental operations for generating new arrays and changing their structure. It includes standard creators like `zeros`, `ones`, and `arange`, as well as manipulation ops like `reshape`, `stack`, and `roll`. Ivy also supports `DLPack` for zero-copy memory sharing between frameworks via `to_dlpack` and `from_dlpack`.

For details, see [Array Creation & Manipulation](#3.1).

**Key Entities:**
- `ivy.asarray`: The primary entry point for creating Ivy arrays from various inputs [ivy/functional/ivy/creation.py:110-143]().
- `ivy.eye`: Creates identity matrices with support for batch shapes and diagonal offsets [ivy/functional/backends/torch/creation.py:176-231]().

Sources: [ivy/functional/ivy/creation.py:1-203](), [ivy/functional/backends/torch/creation.py:105-143]()

---

## 3.2 Elementwise & Statistical Operations
These operations perform computations on individual array elements or aggregate values across specified axes. This category includes basic arithmetic, trigonometric functions, logical comparisons, and statistical reductions like `mean`, `std`, and `sum`.

For details, see [Elementwise & Statistical Operations](#3.2).

**Key Entities:**
- `ivy.elementwise`: Logic for pointwise operations.
- `ivy.statistical`: Aggregation logic.

Sources: [ivy_tests/test_ivy/test_functional/test_core/test_general.py:24-25]()

---

## 3.3 Linear Algebra
Ivy provides a comprehensive set of linear algebra operations, including matrix multiplication (`matmul`), decompositions (`svd`, `qr`, `cholesky`), and solvers. It also includes experimental extensions for advanced tensor factorizations (e.g., CP and Tucker decompositions).

For details, see [Linear Algebra](#3.3).

**Key Entities:**
- `ivy.matmul`: Standard matrix multiplication [ivy_tests/test_ivy/test_functional/test_core/test_general.py:71-72]().
- `ivy.vecdot`: Vector dot product [ivy_tests/test_ivy/test_functional/test_core/test_general.py:76-77]().

Sources: [ivy_tests/test_ivy/test_functional/test_core/test_general.py:71-77]()

---

## 3.4 Neural Network Layers, Activations & Losses
This section defines the functional building blocks of neural networks. It includes convolution (`conv2d`), linear transformations, activation functions (`relu`, `gelu`), and loss functions (`cross_entropy`). These are framework-agnostic functions that form the basis for Ivy's stateful `Module` system.

For details, see [Neural Network Layers, Activations & Losses](#3.4).

**Key Entities:**
- `ivy.relu`: Standard rectified linear unit [ivy_tests/test_ivy/test_functional/test_core/test_general.py:63-64]().
- `ivy.conv2d`: 2D convolution operation.

Sources: [ivy_tests/test_ivy/test_functional/test_core/test_general.py:63-64]()

---

## 3.5 Gradients, Searching, Sorting & Utility
This domain encompasses higher-order functions and utility operations. It includes automatic differentiation tools (`execute_with_gradients`), array searching (`argmax`, `where`), and sorting. It also contains the `ivy.nest` namespace for operating on recursive `ivy.Container` structures.

For details, see [Gradients, Searching, Sorting & Utility](#3.5).

**Key Entities:**
- `ivy.Container`: A recursive dictionary-like structure for handling groups of arrays [ivy/functional/ivy/general.py:229-233]().
- `ivy.gather`: Dispatches to backend-specific gathering logic [ivy/functional/backends/tensorflow/general.py:143-155]().
- `ivy.inplace_update`: Handles in-place modifications, ensuring compatibility with functional backends like JAX [ivy/functional/backends/numpy/general.py:209-241]().

**Entity Mapping: Nestable Operations**
```mermaid
graph LR
    subgraph NestableLogic ["ivy.func_wrapper.handle_nestable"]
        direction LR
        Entry["Function Call"] --> IsCont{Is Input Container?}
        IsCont -- "Yes" --> Map["ivy.Container.static_fn"]
        IsCont -- "No" --> Native["Backend Implementation"]
    end
    
    Map --> Leaf1["Leaf 1: ivy.Array"]
    Map --> Leaf2["Leaf 2: ivy.Array"]
```
Sources: [ivy/functional/ivy/general.py:35-50](), [ivy/functional/ivy/creation.py:42-74]()

Sources: [ivy/functional/ivy/general.py:187-233](), [ivy/functional/backends/tensorflow/general.py:143-155](), [ivy/functional/backends/numpy/general.py:209-244]()

---

