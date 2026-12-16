<!-- source: DeepWiki mcp.deepwiki.com · repo unifyai/ivy · page 9 Utilities & Developer Tools · fetched 2026-11-19 -->

# Utilities & Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/overview/design.rst](docs/overview/design.rst)
- [docs/overview/design/building_blocks.rst](docs/overview/design/building_blocks.rst)
- [docs/overview/design/ivy_as_a_transpiler.rst](docs/overview/design/ivy_as_a_transpiler.rst)
- [ivy/data_classes/array/experimental/creation.py](ivy/data_classes/array/experimental/creation.py)
- [ivy/data_classes/container/experimental/creation.py](ivy/data_classes/container/experimental/creation.py)
- [ivy/functional/backends/jax/experimental/creation.py](ivy/functional/backends/jax/experimental/creation.py)
- [ivy/functional/backends/mxnet/experimental/creation.py](ivy/functional/backends/mxnet/experimental/creation.py)
- [ivy/functional/backends/numpy/experimental/creation.py](ivy/functional/backends/numpy/experimental/creation.py)
- [ivy/functional/backends/paddle/experimental/creation.py](ivy/functional/backends/paddle/experimental/creation.py)
- [ivy/functional/backends/tensorflow/experimental/creation.py](ivy/functional/backends/tensorflow/experimental/creation.py)
- [ivy/functional/backends/torch/experimental/creation.py](ivy/functional/backends/torch/experimental/creation.py)
- [ivy/functional/ivy/experimental/creation.py](ivy/functional/ivy/experimental/creation.py)
- [ivy/utils/_importlib.py](ivy/utils/_importlib.py)
- [ivy/utils/assertions.py](ivy/utils/assertions.py)
- [ivy/utils/backend/ast_helpers.py](ivy/utils/backend/ast_helpers.py)
- [ivy/utils/backend/handler.py](ivy/utils/backend/handler.py)
- [ivy/utils/backend/sub_backend_handler.py](ivy/utils/backend/sub_backend_handler.py)
- [ivy/utils/decorator_utils.py](ivy/utils/decorator_utils.py)
- [ivy/utils/dynamic_import.py](ivy/utils/dynamic_import.py)
- [ivy/utils/einsum_parser.py](ivy/utils/einsum_parser.py)
- [ivy/utils/exceptions.py](ivy/utils/exceptions.py)
- [ivy/utils/profiler.py](ivy/utils/profiler.py)
- [ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_creation.py](ivy_tests/test_ivy/test_functional/test_experimental/test_core/test_creation.py)
- [ivy_tests/test_ivy/test_misc/test_exceptions.py](ivy_tests/test_ivy/test_misc/test_exceptions.py)
- [ivy_tests/test_ivy/test_misc/test_func_wrapper.py](ivy_tests/test_ivy/test_misc/test_func_wrapper.py)
- [pyproject.toml](pyproject.toml)

</details>



The `ivy.utils` module provides the foundational infrastructure required for framework-agnostic error handling, performance profiling, and advanced mathematical parsing. These utilities ensure that Ivy remains robust across different backends while providing developers with tools to debug and optimize their cross-framework code.

## Exception Handling & Assertions

Ivy implements a unified exception hierarchy to manage errors consistently across JAX, PyTorch, TensorFlow, and NumPy. The core of this system is the `IvyException` class, which serves as the base for specialized errors like `IvyBackendException` and `IvyValueError` [ivy/utils/exceptions.py:236-258]().

A key feature is the `handle_exceptions` decorator, which wraps functional API calls to catch native framework errors and re-raise them as Ivy-compatible exceptions [ivy/utils/exceptions.py:302-317](). Ivy also provides a sophisticated stack trace alignment system that can filter out internal Ivy wrappers or align traces to the original source code during transpilation [ivy/utils/exceptions.py:161-199]().

Complementing this is `ivy.utils.assertions`, a suite of validation helpers (e.g., `check_shape`, `check_same_dtype`, `check_less`) that enforce API contracts before execution reaches the backend [ivy/utils/assertions.py:24-199]().

For details, see [Exception Handling & Assertions](#9.1).

### Logic Flow: Exception Wrapping
The following diagram illustrates how a backend-specific error is intercepted and transformed into a unified `IvyException`.

**Exception Interception Pipeline**
```mermaid
graph TD
    subgraph "Native Space"
        A["Native Backend Call"] -->|Error| B["Native Exception (e.g. RuntimeError)"]
    end

    subgraph "Ivy Utility Space"
        B --> C["@handle_exceptions"]
        C --> D["_configure_stack_trace()"]
        D --> E["_add_native_error()"]
        E --> F["IvyException / IvyBackendException"]
    end

    subgraph "User Space"
        F --> G["Unified Error Message"]
    end
```
**Sources:** [ivy/utils/exceptions.py:161-225](), [ivy/utils/exceptions.py:302-317]()

---

## Profiler, Einsum Utilities & Dynamic Import

Ivy includes specialized tools for performance analysis and complex tensor operations:

*   **Profiler:** A context manager and decorator-based tool for measuring execution time and resource usage across different backends [ivy/utils/profiler.py]().
*   **Einsum Utilities:** The `einsum_parser` and `einsum_path_helpers` provide framework-agnostic logic for parsing Einstein summation strings and determining optimal contraction paths, which is critical for performance in linear algebra operations [ivy/utils/einsum_parser.py]().
*   **Dynamic Import & Importlib:** Custom import logic, including `IvyPathFinder` and `ImportTransformer`, allows Ivy to intercept and modify module loading, enabling features like automatic frontend conversion during import [ivy/utils/_importlib.py]().

For details, see [Profiler, Einsum Utilities & Dynamic Import](#9.2).

### System Mapping: Utility Classes
This diagram maps high-level developer tasks to the specific internal utility classes and functions.

**Developer Tooling Map**
```mermaid
graph LR
    subgraph "Developer Tasks"
        T1["Performance Debugging"]
        T2["Complex Tensor Contraction"]
        T3["Dynamic Backend Loading"]
    end

    subgraph "Code Entity Space (ivy.utils)"
        T1 --> P["Profiler class"]
        T2 --> E["einsum_parser.py"]
        T3 --> D["dynamic_import()"]
        T3 --> I["_importlib.IvyPathFinder"]
    end
```
**Sources:** [ivy/utils/profiler.py:1-50](), [ivy/utils/einsum_parser.py:1-20](), [ivy/utils/dynamic_import.py:1-15](), [ivy/utils/_importlib.py:145-160]()

---

## Backend Handler Internals

The `ivy.utils.backend.handler` is the orchestration layer for backend switching. It manages the `backend_stack`, which determines which framework's functional implementation is currently active [ivy/utils/backend/handler.py:20-41](). 

Key functions include:
*   `set_backend()`: Pushes a new backend onto the stack and updates the `ivy` namespace [ivy/utils/backend/handler.py:195-226]().
*   `current_backend()`: Infers the active backend by checking the stack or inspecting the types of input arguments [ivy/utils/backend/handler.py:146-192]().
*   `_wrap_function()`: Dynamically applies the standard Ivy wrapper pipeline (nestable, out arguments, etc.) to backend-specific functions [ivy/utils/backend/handler.py:211-213]().

**Sources:** [ivy/utils/backend/handler.py:20-226]()

## Decorator Utilities

Ivy relies heavily on decorators to maintain its unified API. `ivy.utils.decorator_utils` contains helpers for managing these decorators, such as `handle_methods` (which allows Ivy functions to be called as instance methods on arrays) and logic for tracking configuration info in stateful modules [ivy/utils/decorator_utils.py:171-246]().

**Sources:** [ivy/utils/decorator_utils.py:171-246]()

---

