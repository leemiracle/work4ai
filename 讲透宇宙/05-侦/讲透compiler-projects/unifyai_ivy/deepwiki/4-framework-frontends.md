<!-- source: DeepWiki mcp.deepwiki.com · repo unifyai/ivy · page 4 Framework Frontends · fetched 2026-11-19 -->

# Framework Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ivy/data_classes/container/conversions.py](ivy/data_classes/container/conversions.py)
- [ivy/functional/frontends/__init__.py](ivy/functional/frontends/__init__.py)
- [ivy/functional/frontends/jax/__init__.py](ivy/functional/frontends/jax/__init__.py)
- [ivy/functional/frontends/jax/func_wrapper.py](ivy/functional/frontends/jax/func_wrapper.py)
- [ivy/functional/frontends/jax/numpy/__init__.py](ivy/functional/frontends/jax/numpy/__init__.py)
- [ivy/functional/frontends/jax/numpy/scalars.py](ivy/functional/frontends/jax/numpy/scalars.py)
- [ivy/functional/frontends/numpy/__init__.py](ivy/functional/frontends/numpy/__init__.py)
- [ivy/functional/frontends/numpy/data_type_routines/creating_data_types.py](ivy/functional/frontends/numpy/data_type_routines/creating_data_types.py)
- [ivy/functional/frontends/numpy/func_wrapper.py](ivy/functional/frontends/numpy/func_wrapper.py)
- [ivy/functional/frontends/numpy/linalg/matrix_and_vector_products.py](ivy/functional/frontends/numpy/linalg/matrix_and_vector_products.py)
- [ivy/functional/frontends/numpy/scalars/scalars.py](ivy/functional/frontends/numpy/scalars/scalars.py)
- [ivy/functional/frontends/onnx/func_wrapper.py](ivy/functional/frontends/onnx/func_wrapper.py)
- [ivy/functional/frontends/paddle/__init__.py](ivy/functional/frontends/paddle/__init__.py)
- [ivy/functional/frontends/paddle/func_wrapper.py](ivy/functional/frontends/paddle/func_wrapper.py)
- [ivy/functional/frontends/tensorflow/__init__.py](ivy/functional/frontends/tensorflow/__init__.py)
- [ivy/functional/frontends/tensorflow/dtypes.py](ivy/functional/frontends/tensorflow/dtypes.py)
- [ivy/functional/frontends/tensorflow/func_wrapper.py](ivy/functional/frontends/tensorflow/func_wrapper.py)
- [ivy/functional/frontends/torch/__init__.py](ivy/functional/frontends/torch/__init__.py)
- [ivy/functional/frontends/torch/func_wrapper.py](ivy/functional/frontends/torch/func_wrapper.py)
- [ivy/functional/frontends/torch/utils/__init__.py](ivy/functional/frontends/torch/utils/__init__.py)
- [ivy/functional/frontends/torch/utils/dlpack.py](ivy/functional/frontends/torch/utils/dlpack.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_dtypes.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_dtypes.py)

</details>



Ivy's frontend layer provides a compatibility interface that allows code written for specific ML frameworks (PyTorch, NumPy, TensorFlow, JAX, Paddle, etc.) to run seamlessly on any Ivy-supported backend. This is achieved by mapping native framework APIs onto the unified `ivy.functional` namespace.

### Architecture Overview

The frontend system consists of two primary components:
1.  **Frontend Functions**: Re-implementations of framework-specific APIs (e.g., `torch.matmul`, `np.add`) that internally call Ivy functions.
2.  **Function Wrappers**: A set of decorators that handle the conversion of inputs/outputs between framework-specific tensor classes and `ivy.Array`.

The following diagram illustrates the translation flow:

**Frontend Translation Pipeline**
```mermaid
graph TD
    subgraph "Framework Space (e.g., PyTorch)"
        A["torch.Tensor"] --> B["torch.add(x, y)"]
    end

    subgraph "Frontend Layer"
        B --> C["@to_ivy_arrays_and_back"]
        C --> D["ivy.functional.frontends.torch.add"]
    end

    subgraph "Ivy Core"
        D --> E["ivy.add"]
        E --> F["Backend Dispatch"]
    end

    subgraph "Backend Space"
        F --> G["torch.add (Native)"]
        F --> H["jax.lax.add (Native)"]
    end

    G --> I["Result"]
    H --> I
    I --> J["Wrap as torch.Tensor"]
```
**Sources:** [ivy/functional/frontends/torch/func_wrapper.py:127-130](), [ivy/functional/frontends/numpy/func_wrapper.py:223-227]()

---

### Core Decorator Patterns

Every frontend function is typically decorated with a combination of wrappers found in its respective `func_wrapper.py`. The most critical decorator is `to_ivy_arrays_and_back`, which composes two other decorators:

*   `inputs_to_ivy_arrays`: Recursively searches positional and keyword arguments, converting any frontend-specific tensor (like `torch_frontend.Tensor`) or native array into an `ivy.Array` [ivy/functional/frontends/torch/func_wrapper.py:131-150]().
*   `outputs_to_frontend_arrays`: Converts the `ivy.Array` returned by the function back into the framework-specific wrapper class (e.g., `torch.Tensor` or `np.ndarray`) [ivy/functional/frontends/torch/func_wrapper.py:168-208]().

| Decorator | Role |
| :--- | :--- |
| `handle_out_argument` | Manages the `out=` parameter common in NumPy and PyTorch to ensure in-place updates [ivy/functional/frontends/numpy/func_wrapper.py:307-336](). |
| `handle_numpy_casting` | Implements framework-specific casting rules (e.g., "safe", "same_kind") [ivy/functional/frontends/numpy/func_wrapper.py:378-410](). |
| `from_zero_dim_arrays_to_scalar` | Converts 0-D arrays to Python scalars to match NumPy's behavior in specific ops [ivy/functional/frontends/numpy/func_wrapper.py:227-254](). |

**Sources:** [ivy/functional/frontends/torch/func_wrapper.py:97-124](), [ivy/functional/frontends/numpy/func_wrapper.py:168-221]()

---

### Data Type Promotion

Each frontend maintains its own promotion table to strictly adhere to the original framework's behavior, which often differs between JAX, PyTorch, and NumPy.

**DType Management Logic**
```mermaid
graph LR
    subgraph "DType Mapping"
        [torch_promotion_table] -- "Defines" --> [promote_types_torch]
        [numpy_promotion_table] -- "Defines" --> [promote_types_numpy]
        [jax_promotion_table] -- "Defines" --> [promote_types_jax]
    end

    subgraph "Implementation Entities"
        [ivy/functional/frontends/torch/__init__.py]
        [ivy/functional/frontends/numpy/__init__.py]
        [ivy/functional/frontends/jax/numpy/__init__.py]
    end

    [promote_types_torch] -.-> [ivy/functional/frontends/torch/__init__.py:194-222]
    [torch_promotion_table] -.-> [ivy/functional/frontends/torch/__init__.py:40-185]
    [numpy_promotion_table] -.-> [ivy/functional/frontends/numpy/__init__.py:35-212]
    [jax_promotion_table] -.-> [ivy/functional/frontends/jax/numpy/__init__.py:150-266]
```

Frontends also handle version-specific function aliases using the `set_frontend_to_specific_version` utility, which updates the frontend module's dictionary to point to the correct implementation based on the detected framework version [ivy/functional/frontends/__init__.py:70-98]().

---

### Frontend Modules

Ivy supports a wide range of frontends, each implemented in its own sub-package under `ivy.functional.frontends`.

#### [PyTorch Frontend](#4.1)
Wraps `torch.Tensor` and implements `torch.nn.functional`, `torch.linalg`, and `torch.random`. It includes complex logic for `GradFn` and `AccumulateGrad` to support PyTorch-style autograd during transpilation [ivy/functional/frontends/torch/func_wrapper.py:20-91]().

#### [NumPy Frontend](#4.2)
Provides the `np.ndarray` wrapper and exhaustive implementations of `numpy.linalg`, `numpy.fft`, and mathematical routines. It includes strict handling for NumPy's unique casting and `out` argument behaviors [ivy/functional/frontends/numpy/func_wrapper.py:17-112]().

#### [TensorFlow Frontend](#4.3)
Implements `tf.EagerTensor`, `tf.math`, `tf.nn`, and `tf.raw_ops`. It maps TensorFlow's integer-based DType enums to Ivy DTypes [ivy/functional/frontends/tensorflow/__init__.py:15-31]().

#### [JAX Frontend](#4.4)
Covers `jax.numpy` and `jax.lax`. It features special handling for `weak_type` arrays and the `jax_enable_x64` configuration toggle [ivy/functional/frontends/jax/func_wrapper.py:132-165]().

#### [PaddlePaddle Frontend](#4.5)
Maps `paddle.Tensor` and its functional API, including activations, convolution, and pooling operations [ivy/functional/frontends/paddle/__init__.py:1-20]().

#### [Other Frontends: SciPy, sklearn, pandas, ONNX, MindSpore, TorchVision](#4.6)
Includes specialized support for:
*   **SciPy**: Signal processing and linear algebra routines.
*   **ONNX**: Mapping ONNX operators to Ivy for model ingestion.
*   **Pandas**: Experimental `Series` and `DataFrame` wrappers.
*   **Scikit-learn**: Tree-based models and metrics.

**Sources:** [ivy/functional/frontends/torch/__init__.py:1-38](), [ivy/functional/frontends/numpy/__init__.py:1-33](), [ivy/functional/frontends/tensorflow/__init__.py:88-116](), [ivy/functional/frontends/jax/__init__.py:1-19]()

---

