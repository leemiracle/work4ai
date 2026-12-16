<!-- source: DeepWiki mcp.deepwiki.com · repo unifyai/ivy · page 2 Core Architecture: Backend System · fetched 2026-11-19 -->

# Core Architecture: Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/overview/design.rst](docs/overview/design.rst)
- [docs/overview/design/building_blocks.rst](docs/overview/design/building_blocks.rst)
- [docs/overview/design/ivy_as_a_transpiler.rst](docs/overview/design/ivy_as_a_transpiler.rst)
- [ivy/__init__.py](ivy/__init__.py)
- [ivy/func_wrapper.py](ivy/func_wrapper.py)
- [ivy/functional/backends/jax/__init__.py](ivy/functional/backends/jax/__init__.py)
- [ivy/functional/backends/mxnet/__init__.py](ivy/functional/backends/mxnet/__init__.py)
- [ivy/functional/backends/numpy/__init__.py](ivy/functional/backends/numpy/__init__.py)
- [ivy/functional/backends/tensorflow/__init__.py](ivy/functional/backends/tensorflow/__init__.py)
- [ivy/functional/backends/torch/__init__.py](ivy/functional/backends/torch/__init__.py)
- [ivy/functional/ivy/__init__.py](ivy/functional/ivy/__init__.py)
- [ivy/utils/_importlib.py](ivy/utils/_importlib.py)
- [ivy/utils/backend/ast_helpers.py](ivy/utils/backend/ast_helpers.py)
- [ivy/utils/backend/handler.py](ivy/utils/backend/handler.py)
- [ivy/utils/backend/sub_backend_handler.py](ivy/utils/backend/sub_backend_handler.py)
- [ivy/utils/dynamic_import.py](ivy/utils/dynamic_import.py)
- [ivy/utils/einsum_parser.py](ivy/utils/einsum_parser.py)
- [ivy/utils/exceptions.py](ivy/utils/exceptions.py)
- [ivy/utils/profiler.py](ivy/utils/profiler.py)
- [ivy_tests/test_ivy/test_misc/test_exceptions.py](ivy_tests/test_ivy/test_misc/test_exceptions.py)
- [ivy_tests/test_ivy/test_misc/test_func_wrapper.py](ivy_tests/test_ivy/test_misc/test_func_wrapper.py)
- [ivy_tests/test_ivy/test_misc/test_shape.py](ivy_tests/test_ivy/test_misc/test_shape.py)
- [pyproject.toml](pyproject.toml)

</details>



The backend system is the foundation of Ivy's framework-agnostic capabilities. Rather than implementing its own low-level kernels, Ivy acts as a high-level dispatching layer that wraps the functional APIs of existing frameworks like **PyTorch**, **TensorFlow**, **JAX**, and **NumPy** [docs/overview/design/building_blocks.rst:9-10](). By aligning these backends into a unified syntax and semantics, Ivy allows code written in its API to execute on any supported hardware through the chosen backend.

### Backend Dispatch & Orchestration

The dispatch system determines which framework-specific implementation should be executed when an `ivy` function is called. This is managed via a `backend_stack` [ivy/utils/backend/handler.py:20](), which tracks the currently active backend.

When a function in the `ivy.functional.ivy` namespace is invoked, it typically delegates the call using `ivy.current_backend()` [ivy/functional/ivy/elementwise.py:166-168](). This utility identifies the backend to use based on the following priority [ivy/utils/backend/handler.py:147-148]():
1. The globally set backend (via `ivy.set_backend`).
2. Inferred backend from the input arguments (e.g., if a `torch.Tensor` is passed).
3. The default `implicit_backend` (defaults to `numpy`) [ivy/utils/backend/handler.py:23]().

#### System-to-Code Mapping: Dispatch Flow
The following diagram illustrates how a call to `ivy.stack` is routed to a specific framework implementation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCall["User calls ivy.stack"]
        Switch["Backend Switching"]
    end

    subgraph "Code Entity Space"
        IVY_STACK["ivy.stack (ivy/functional/ivy/manipulation.py)"]
        CURR_BACK["ivy.current_backend() (ivy/utils/backend/handler.py)"]
        BACK_STACK["backend_stack (ivy/utils/backend/handler.py)"]
        
        subgraph "Backend Implementations"
            TORCH_STACK["stack (ivy/functional/backends/torch/manipulation.py)"]
            TF_STACK["stack (ivy/functional/backends/tensorflow/manipulation.py)"]
            JAX_STACK["stack (ivy/functional/backends/jax/manipulation.py)"]
        end
    end

    UserCall --> IVY_STACK
    IVY_STACK --> CURR_BACK
    CURR_BACK -- "Reads" --> BACK_STACK
    CURR_BACK -- "Dispatches to" --> TORCH_STACK
    CURR_BACK -- "Dispatches to" --> TF_STACK
    CURR_BACK -- "Dispatches to" --> JAX_STACK
```
**Sources:** [ivy/utils/backend/handler.py:146-193](), [docs/overview/design/building_blocks.rst:11-68]()

For details on how backends are dynamically loaded and switched, see **[Backend Handler & Switching](#2.1)**.

---

### Function Wrapping Pipeline

To ensure that backend-specific functions adhere to Ivy's unified behavior, every backend function is wrapped during the backend setting process [ivy/utils/backend/handler.py:211-213](). This wrapping applies a sequence of decorators defined in `FN_DECORATORS` [ivy/func_wrapper.py:17-39]().

These decorators handle critical cross-framework concerns such as:
*   **Data Conversion:** Converting `ivy.Array` to `NativeArray` (e.g., `torch.Tensor`) before execution and back again after [ivy/func_wrapper.py:22-27]().
*   **Inplace Updates:** Managing the `out` argument across frameworks that may not support it natively [ivy/func_wrapper.py:28]().
*   **Automatic Dtype/Device:** Inferring and placing tensors on the correct device and ensuring dtype consistency [ivy/func_wrapper.py:19-20]().

For details on the specific decorators and their execution order, see **[Function Wrapping Pipeline](#2.2)**.

---

### Unified Data Structures

Ivy introduces its own data classes to wrap native framework objects, ensuring a consistent interface regardless of the backend.

*   **`ivy.Array`**: A wrapper around native tensors (e.g., `torch.Tensor`, `jax.Array`) that implements unified dunder methods and properties [ivy/__init__.py:80]().
*   **`ivy.Container`**: A recursive, dict-like structure used to handle collections of arrays, enabling "nestable" functions that can operate on entire model weights or batches of data simultaneously [ivy/__init__.py:76]().
*   **`ivy.Shape` and `ivy.Dtype`**: Standardized representations of array metadata that bridge the gap between framework-specific types like `torch.Size` or `tf.DType` [ivy/__init__.py:117](), [ivy/__init__.py:228]().

#### Data Class Association
```mermaid
graph LR
    subgraph "Data Structures"
        IA["ivy.Array"]
        IC["ivy.Container"]
        IS["ivy.Shape"]
    end

    subgraph "Backend Native Entities"
        TA["torch.Tensor"]
        TS["torch.Size"]
        JA["jax.Array"]
        NP["np.ndarray"]
    end

    IA -- "Wraps" --> TA
    IA -- "Wraps" --> JA
    IA -- "Wraps" --> NP
    IS -- "Standardizes" --> TS
    IC -- "Contains many" --> IA
```
**Sources:** [ivy/__init__.py:80-264](), [ivy/functional/backends/jax/__init__.py:57-67]()

For details on these data classes and their methods, see **[ivy.Array and ivy.Container Data Classes](#2.3)**.

---

### Data Types & Device Management

Device and Dtype management in Ivy is designed to be "soft." While each backend defines its own `valid_dtypes` and `invalid_dtypes` [ivy/functional/backends/torch/__init__.py:56-128](), Ivy provides a unified interface for casting and device placement.

*   **Dtype Promotion:** Ivy uses internal promotion tables to resolve dtypes when operations involve mixed types, ensuring behavior is consistent even if the backend frameworks differ in their default promotion rules [ivy/func_wrapper.py:46-150]().
*   **Device Placement:** Ivy abstracts device strings (e.g., `"gpu:0"`) and maps them to `NativeDevice` objects like `torch.device` [ivy/__init__.py:104]().

For details on the promotion logic and device handling, see **[Data Types & Device Management](#2.4)**.

---

### Subsystems Overview

| Subsystem | Responsibility | Key Symbols |
| :--- | :--- | :--- |
| **Backend Handler** | Manages the `backend_stack` and `set_backend` logic. | `set_backend`, `current_backend`, `backend_stack` |
| **Func Wrapper** | Applies the `FN_DECORATORS` pipeline to backend ops. | `_wrap_function`, `inputs_to_native_arrays`, `handle_nestable` |
| **Data Classes** | Provides the `ivy.Array` and `ivy.Container` wrappers. | `ivy.Array`, `ivy.Container`, `ivy.Shape` |
| **Backend Impls** | Framework-specific implementations of the Ivy API. | `ivy.functional.backends.torch`, `ivy.functional.backends.jax` |

**Sources:** [ivy/utils/backend/handler.py:20-37](), [ivy/func_wrapper.py:17-39](), [ivy/__init__.py:76-264]()

---

