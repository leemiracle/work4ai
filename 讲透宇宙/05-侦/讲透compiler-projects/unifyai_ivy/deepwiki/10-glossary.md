<!-- source: DeepWiki mcp.deepwiki.com · repo unifyai/ivy · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/overview/design.rst](docs/overview/design.rst)
- [docs/overview/design/building_blocks.rst](docs/overview/design/building_blocks.rst)
- [docs/overview/design/ivy_as_a_transpiler.rst](docs/overview/design/ivy_as_a_transpiler.rst)
- [ivy/__init__.py](ivy/__init__.py)
- [ivy/data_classes/array/creation.py](ivy/data_classes/array/creation.py)
- [ivy/data_classes/container/creation.py](ivy/data_classes/container/creation.py)
- [ivy/func_wrapper.py](ivy/func_wrapper.py)
- [ivy/functional/backends/jax/__init__.py](ivy/functional/backends/jax/__init__.py)
- [ivy/functional/backends/jax/creation.py](ivy/functional/backends/jax/creation.py)
- [ivy/functional/backends/jax/data_type.py](ivy/functional/backends/jax/data_type.py)
- [ivy/functional/backends/jax/general.py](ivy/functional/backends/jax/general.py)
- [ivy/functional/backends/jax/gradients.py](ivy/functional/backends/jax/gradients.py)
- [ivy/functional/backends/jax/linear_algebra.py](ivy/functional/backends/jax/linear_algebra.py)
- [ivy/functional/backends/mxnet/__init__.py](ivy/functional/backends/mxnet/__init__.py)
- [ivy/functional/backends/mxnet/creation.py](ivy/functional/backends/mxnet/creation.py)
- [ivy/functional/backends/mxnet/data_type.py](ivy/functional/backends/mxnet/data_type.py)
- [ivy/functional/backends/mxnet/general.py](ivy/functional/backends/mxnet/general.py)
- [ivy/functional/backends/mxnet/gradients.py](ivy/functional/backends/mxnet/gradients.py)
- [ivy/functional/backends/mxnet/linear_algebra.py](ivy/functional/backends/mxnet/linear_algebra.py)
- [ivy/functional/backends/numpy/__init__.py](ivy/functional/backends/numpy/__init__.py)
- [ivy/functional/backends/numpy/creation.py](ivy/functional/backends/numpy/creation.py)
- [ivy/functional/backends/numpy/data_type.py](ivy/functional/backends/numpy/data_type.py)
- [ivy/functional/backends/numpy/general.py](ivy/functional/backends/numpy/general.py)
- [ivy/functional/backends/numpy/gradients.py](ivy/functional/backends/numpy/gradients.py)
- [ivy/functional/backends/numpy/linear_algebra.py](ivy/functional/backends/numpy/linear_algebra.py)
- [ivy/functional/backends/paddle/creation.py](ivy/functional/backends/paddle/creation.py)
- [ivy/functional/backends/paddle/data_type.py](ivy/functional/backends/paddle/data_type.py)
- [ivy/functional/backends/paddle/general.py](ivy/functional/backends/paddle/general.py)
- [ivy/functional/backends/paddle/gradients.py](ivy/functional/backends/paddle/gradients.py)
- [ivy/functional/backends/paddle/linear_algebra.py](ivy/functional/backends/paddle/linear_algebra.py)
- [ivy/functional/backends/tensorflow/__init__.py](ivy/functional/backends/tensorflow/__init__.py)
- [ivy/functional/backends/tensorflow/creation.py](ivy/functional/backends/tensorflow/creation.py)
- [ivy/functional/backends/tensorflow/data_type.py](ivy/functional/backends/tensorflow/data_type.py)
- [ivy/functional/backends/tensorflow/general.py](ivy/functional/backends/tensorflow/general.py)
- [ivy/functional/backends/tensorflow/gradients.py](ivy/functional/backends/tensorflow/gradients.py)
- [ivy/functional/backends/tensorflow/linear_algebra.py](ivy/functional/backends/tensorflow/linear_algebra.py)
- [ivy/functional/backends/torch/__init__.py](ivy/functional/backends/torch/__init__.py)
- [ivy/functional/backends/torch/creation.py](ivy/functional/backends/torch/creation.py)
- [ivy/functional/backends/torch/data_type.py](ivy/functional/backends/torch/data_type.py)
- [ivy/functional/backends/torch/general.py](ivy/functional/backends/torch/general.py)
- [ivy/functional/backends/torch/gradients.py](ivy/functional/backends/torch/gradients.py)
- [ivy/functional/backends/torch/linear_algebra.py](ivy/functional/backends/torch/linear_algebra.py)
- [ivy/functional/frontends/numpy/ndarray/ndarray.py](ivy/functional/frontends/numpy/ndarray/ndarray.py)
- [ivy/functional/frontends/tensorflow/tensor.py](ivy/functional/frontends/tensorflow/tensor.py)
- [ivy/functional/frontends/torch/reduction_ops.py](ivy/functional/frontends/torch/reduction_ops.py)
- [ivy/functional/frontends/torch/tensor.py](ivy/functional/frontends/torch/tensor.py)
- [ivy/functional/ivy/__init__.py](ivy/functional/ivy/__init__.py)
- [ivy/functional/ivy/creation.py](ivy/functional/ivy/creation.py)
- [ivy/functional/ivy/data_type.py](ivy/functional/ivy/data_type.py)
- [ivy/functional/ivy/general.py](ivy/functional/ivy/general.py)
- [ivy/functional/ivy/gradients.py](ivy/functional/ivy/gradients.py)
- [ivy/functional/ivy/linear_algebra.py](ivy/functional/ivy/linear_algebra.py)
- [ivy/functional/ivy/nest.py](ivy/functional/ivy/nest.py)
- [ivy/stateful/activations.py](ivy/stateful/activations.py)
- [ivy/stateful/helpers.py](ivy/stateful/helpers.py)
- [ivy/stateful/initializers.py](ivy/stateful/initializers.py)
- [ivy/stateful/layers.py](ivy/stateful/layers.py)
- [ivy/stateful/module.py](ivy/stateful/module.py)
- [ivy/stateful/norms.py](ivy/stateful/norms.py)
- [ivy/stateful/optimizers.py](ivy/stateful/optimizers.py)
- [ivy/stateful/sequential.py](ivy/stateful/sequential.py)
- [ivy/utils/_importlib.py](ivy/utils/_importlib.py)
- [ivy/utils/backend/ast_helpers.py](ivy/utils/backend/ast_helpers.py)
- [ivy/utils/backend/handler.py](ivy/utils/backend/handler.py)
- [ivy/utils/backend/sub_backend_handler.py](ivy/utils/backend/sub_backend_handler.py)
- [ivy/utils/dynamic_import.py](ivy/utils/dynamic_import.py)
- [ivy/utils/einsum_parser.py](ivy/utils/einsum_parser.py)
- [ivy/utils/exceptions.py](ivy/utils/exceptions.py)
- [ivy/utils/profiler.py](ivy/utils/profiler.py)
- [ivy_tests/test_ivy/conftest.py](ivy_tests/test_ivy/conftest.py)
- [ivy_tests/test_ivy/helpers/function_testing.py](ivy_tests/test_ivy/helpers/function_testing.py)
- [ivy_tests/test_ivy/helpers/globals.py](ivy_tests/test_ivy/helpers/globals.py)
- [ivy_tests/test_ivy/helpers/hypothesis_helpers/array_helpers.py](ivy_tests/test_ivy/helpers/hypothesis_helpers/array_helpers.py)
- [ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py](ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py)
- [ivy_tests/test_ivy/helpers/hypothesis_helpers/general_helpers.py](ivy_tests/test_ivy/helpers/hypothesis_helpers/general_helpers.py)
- [ivy_tests/test_ivy/helpers/hypothesis_helpers/number_helpers.py](ivy_tests/test_ivy/helpers/hypothesis_helpers/number_helpers.py)
- [ivy_tests/test_ivy/helpers/multiprocessing.py](ivy_tests/test_ivy/helpers/multiprocessing.py)
- [ivy_tests/test_ivy/helpers/pipeline_helper.py](ivy_tests/test_ivy/helpers/pipeline_helper.py)
- [ivy_tests/test_ivy/helpers/test_parameter_flags.py](ivy_tests/test_ivy/helpers/test_parameter_flags.py)
- [ivy_tests/test_ivy/helpers/testing_helpers.py](ivy_tests/test_ivy/helpers/testing_helpers.py)
- [ivy_tests/test_ivy/test_frontends/config/base.py](ivy_tests/test_ivy/test_frontends/config/base.py)
- [ivy_tests/test_ivy/test_frontends/test_numpy/test_ndarray/test_ndarray.py](ivy_tests/test_ivy/test_frontends/test_numpy/test_ndarray/test_ndarray.py)
- [ivy_tests/test_ivy/test_frontends/test_tensorflow/test_tensor.py](ivy_tests/test_ivy/test_frontends/test_tensorflow/test_tensor.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_reduction_ops.py](ivy_tests/test_ivy/test_frontends/test_torch/test_reduction_ops.py)
- [ivy_tests/test_ivy/test_frontends/test_torch/test_tensor.py](ivy_tests/test_ivy/test_frontends/test_torch/test_tensor.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_creation.py](ivy_tests/test_ivy/test_functional/test_core/test_creation.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_dtype.py](ivy_tests/test_ivy/test_functional/test_core/test_dtype.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_general.py](ivy_tests/test_ivy/test_functional/test_core/test_general.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_gradients.py](ivy_tests/test_ivy/test_functional/test_core/test_gradients.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_linalg.py](ivy_tests/test_ivy/test_functional/test_core/test_linalg.py)
- [ivy_tests/test_ivy/test_functional/test_core/test_nest.py](ivy_tests/test_ivy/test_functional/test_core/test_nest.py)
- [ivy_tests/test_ivy/test_misc/test_exceptions.py](ivy_tests/test_ivy/test_misc/test_exceptions.py)
- [ivy_tests/test_ivy/test_misc/test_func_wrapper.py](ivy_tests/test_ivy/test_misc/test_func_wrapper.py)
- [ivy_tests/test_ivy/test_misc/test_shape.py](ivy_tests/test_ivy/test_misc/test_shape.py)
- [ivy_tests/test_ivy/test_stateful/test_activations.py](ivy_tests/test_ivy/test_stateful/test_activations.py)
- [ivy_tests/test_ivy/test_stateful/test_initializers.py](ivy_tests/test_ivy/test_stateful/test_initializers.py)
- [ivy_tests/test_ivy/test_stateful/test_layers.py](ivy_tests/test_ivy/test_stateful/test_layers.py)
- [ivy_tests/test_ivy/test_stateful/test_modules.py](ivy_tests/test_ivy/test_stateful/test_modules.py)
- [ivy_tests/test_ivy/test_stateful/test_norms.py](ivy_tests/test_ivy/test_stateful/test_norms.py)
- [ivy_tests/test_ivy/test_stateful/test_optimizers.py](ivy_tests/test_ivy/test_stateful/test_optimizers.py)
- [ivy_tests/test_ivy/test_stateful/test_sequential.py](ivy_tests/test_ivy/test_stateful/test_sequential.py)
- [pyproject.toml](pyproject.toml)

</details>



This glossary defines the core technical terms, abbreviations, and domain-specific concepts used throughout the Ivy codebase. It serves as a reference for engineers to understand how high-level ML concepts are mapped to specific implementation details in Ivy.

## Core Concepts & Data Structures

### Ivy Array (`ivy.Array`)
A unified array class that wraps a backend-specific native array (e.g., `torch.Tensor`, `tf.Tensor`). It provides a consistent interface for operations regardless of the active backend.
*   **Implementation**: Defined as a placeholder in `ivy/__init__.py` and implemented as a wrapper around `NativeArray`. [ivy/__init__.py:80-81]().
*   **Data Flow**: When a function is called, `inputs_to_native_arrays` extracts the underlying native tensor, and `outputs_to_ivy_arrays` wraps the result back into an `ivy.Array`. [ivy/func_wrapper.py:22-25]().

### Ivy Container (`ivy.Container`)
A recursive, dictionary-like data structure used to handle nested collections of arrays (e.g., model weights, batches of data).
*   **Implementation**: [ivy/__init__.py:76-77]().
*   **Key Feature**: `handle_nestable` allows functional API calls to be automatically mapped over every leaf in a container. [ivy/func_wrapper.py:33](), [ivy/functional/ivy/general.py:44]().

### Native Array (`ivy.NativeArray`)
The raw tensor object belonging to a specific backend framework (e.g., `tf.Tensor` in TensorFlow).
*   **Implementation**: Defined as a type placeholder. [ivy/__init__.py:56-57]().
*   **Detection**: Each backend implements `is_native_array` to identify its own tensor types. [ivy/functional/backends/tensorflow/general.py:27-35]().

### Backend Dispatch
The mechanism by which Ivy routes a call from the unified `ivy.functional` namespace to a specific framework implementation (e.g., `ivy.functional.backends.torch`).
*   **Logic**: Managed via `current_backend` and the `backend_stack`. [ivy/functional/ivy/general.py:32]().

---

## The Function Wrapping Pipeline

Ivy uses a chain of decorators defined in `FN_DECORATORS` to standardize behavior across all backend functions.

### Function Wrapping Flow
"Natural Language Space" -> "Code Entity Space"

```mermaid
graph TD
    A["Call ivy.add(x, y)"] --> B["_wrap_function in backend handler"]
    B --> C["FN_DECORATORS Chain"]
    
    subgraph "Decorator Pipeline [ivy/func_wrapper.py]"
        C1["handle_nestable"] --> C2["inputs_to_native_arrays"]
        C2 --> C3["infer_dtype"]
        C3 --> C4["Backend Implementation (e.g. tf.add)"]
        C4 --> C5["outputs_to_ivy_arrays"]
    end
    
    C5 --> D["Return ivy.Array"]
```
**Sources:** [ivy/func_wrapper.py:17-39](), [ivy/functional/ivy/general.py:35-50]()

---

## Framework Frontends

Frontends allow users to run code written in other frameworks (like PyTorch or NumPy) using Ivy as the execution engine.

### Frontend Tensor Wrappers
Classes that mimic the API of native framework tensors but store data as `ivy.Array`.
*   **`torch.Tensor` Frontend**: Wraps `ivy.Array` and implements PyTorch-specific methods like `.add_()` or `.reshape()`. [ivy/functional/frontends/torch/tensor.py:20-37]().
*   **`tf.EagerTensor` Frontend**: Equivalent for TensorFlow. [ivy/functional/frontends/tensorflow/tensor.py]().

### Frontend Mapping Diagram
"Natural Language Space" -> "Code Entity Space"

```mermaid
graph LR
    subgraph "User Code"
        UC["torch.add(a, b)"]
    end

    subgraph "Frontend Layer [ivy/functional/frontends/torch/]"
        UC --> F_OP["add() in elementwise.py"]
        F_OP --> F_WRAP["to_ivy_arrays_and_back"]
    end

    subgraph "Ivy Core"
        F_WRAP --> IVY_OP["ivy.add()"]
        IVY_OP --> BACKEND["ivy.functional.backends.torch.add()"]
    end
```
**Sources:** [ivy/functional/frontends/torch/tensor.py:163-165](), [ivy/func_wrapper.py:39]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Inplace Update** | Modifying an array's buffer directly. Handled via `ivy.inplace_update`. | [ivy/functional/frontends/torch/tensor.py:188]() |
| **Dtype Promotion** | The logic for determining the result type when operating on two different dtypes. | [ivy/functional/ivy/general.py:152-168]() |
| **Precise Mode** | A mode that uses a promotion table to avoid precision loss (e.g., keeping float64). | [ivy/functional/ivy/general.py:79-98]() |
| **Trace Graph** | Compiling a sequence of Ivy operations into a static computational graph. | [ivy_tests/test_ivy/helpers/function_testing.py:54-56]() |
| **Handle Out** | The logic for supporting the `out` argument found in NumPy/PyTorch. | [ivy/func_wrapper.py:28]() |
| **Compositional** | A function implemented using other Ivy functions rather than a native backend op. | [ivy/functional/ivy/data_type.py:158-163]() |

---

## Testing & Infrastructure

### Test Flags (`FunctionTestFlags`)
A dataclass used in the testing suite to parameterize how a function is tested (e.g., as a variable, with a container, or using a specific device).
*   **Implementation**: [ivy_tests/test_ivy/helpers/function_testing.py:23-24]().

### Backend Handler (`BackendHandler`)
A context manager used in tests to switch the active framework dynamically.
*   **Usage**: `with BackendHandler.update_backend(backend):`. [ivy_tests/test_ivy/helpers/function_testing.py:41-56]().

### Hypothesis Strategies
Custom data generators for property-based testing.
*   **`dtype_and_values`**: Generates a valid combination of dtypes and corresponding array values. [ivy_tests/test_ivy/test_frontends/test_torch/test_tensor.py:71-75]().

**Sources:**
- `ivy/__init__.py`
- `ivy/func_wrapper.py`
- `ivy/functional/ivy/general.py`
- `ivy/functional/frontends/torch/tensor.py`
- `ivy_tests/test_ivy/helpers/function_testing.py`
- `ivy/functional/backends/tensorflow/general.py`