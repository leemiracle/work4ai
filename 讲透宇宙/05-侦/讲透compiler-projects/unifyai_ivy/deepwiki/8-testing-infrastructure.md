<!-- source: DeepWiki mcp.deepwiki.com · repo unifyai/ivy · page 8 Testing Infrastructure · fetched 2026-11-19 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/commit-tests.yml](.github/workflows/commit-tests.yml)
- [.github/workflows/integration-tests.yml](.github/workflows/integration-tests.yml)
- [.github/workflows/test-frontends.yml](.github/workflows/test-frontends.yml)
- [.github/workflows/test-transpiler.yml](.github/workflows/test-transpiler.yml)
- [ivy/data_classes/container/__init__.py](ivy/data_classes/container/__init__.py)
- [ivy_tests/conftest.py](ivy_tests/conftest.py)
- [ivy_tests/test_integrations/helpers.py](ivy_tests/test_integrations/helpers.py)
- [ivy_tests/test_integrations/test_kornia.py](ivy_tests/test_integrations/test_kornia.py)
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
- [scripts/run_tests_from_diff.py](scripts/run_tests_from_diff.py)
- [scripts/shell/run_integration_tests.sh](scripts/shell/run_integration_tests.sh)
- [scripts/shell/run_transpiler_tests.sh](scripts/shell/run_transpiler_tests.sh)

</details>



Ivy's testing infrastructure is designed to ensure mathematical parity across all supported backends and frontends. It relies heavily on **Property-Based Testing (PBT)** via the [Hypothesis](https://hypothesis.readthedocs.io/) library, which generates a wide range of data types, shapes, and values to stress-test every operation.

The infrastructure is split into two primary domains:
1.  **Ivy API Testing**: Validating that `ivy.functional` operations behave identically across backends (e.g., PyTorch, TensorFlow, JAX).
2.  **Frontend Parity Testing**: Validating that Ivy's frontend implementations (e.g., `ivy.functional.frontends.torch`) match the behavior of the original framework's native functions.

### Core Testing Philosophy
Instead of writing manual test cases with fixed inputs, Ivy developers define strategies that describe valid inputs. The testing pipeline then automatically:
*   Generates random (but reproducible) tensors and parameters.
*   Executes the function using a "Ground Truth" backend (usually NumPy).
*   Executes the function using the target backend.
*   Compares the results using rigorous value assertions.

### System Architecture
The following diagram illustrates how the testing helpers bridge the gap between abstract test definitions and framework-specific execution.

**Testing Infrastructure Overview**
```mermaid
graph TD
    subgraph "Natural Language Space (Test Definitions)"
        A["Test Definition (@given)"] -- "Uses" --> B["Hypothesis Strategies"]
    end

    subgraph "Code Entity Space (Testing Helpers)"
        B -- "array_helpers.py" --> C["dtype_and_values"]
        B -- "dtype_helpers.py" --> D["get_dtypes"]
        
        A -- "Calls" --> E["test_function"]
        A -- "Calls" --> F["test_frontend_function"]
        
        E -- "Wraps" --> G["handle_test"]
        F -- "Wraps" --> H["handle_frontend_test"]
        
        G -- "Manages" --> I["BackendHandler"]
        I -- "Dispatches to" --> J["mod_backend (multiprocessing)"]
    end

    subgraph "Execution Space"
        J -- "Runs on" --> K["PyTorch / JAX / TF / NumPy"]
    end
```
**Sources:** [ivy_tests/test_ivy/helpers/function_testing.py:84-86](), [ivy_tests/test_ivy/helpers/pipeline_helper.py:21-24](), [ivy_tests/test_ivy/helpers/globals.py:30-37]()

---

### 8.1 Test Execution Pipeline & Helpers
The execution pipeline is the engine that drives every test. It handles the complexity of backend switching, device placement, and output comparison.

*   **`test_function`**: The primary entry point for testing Ivy's unified API [ivy_tests/test_ivy/helpers/function_testing.py:137-139]().
*   **`test_frontend_function`**: The entry point for validating frontend parity against native frameworks [ivy_tests/test_ivy/helpers/function_testing.py:657-659]().
*   **Multiprocessing**: To ensure backend isolation (especially for different versions of the same framework), Ivy uses `backend_proc` and `frontend_proc` to run computations in isolated processes [ivy_tests/test_ivy/helpers/multiprocessing.py:20-20]().
*   **Flags**: `FunctionTestFlags` and `FrontendFunctionTestFlags` manage variations like `as_variable`, `native_array`, and `container` inputs during a single Hypothesis run [ivy_tests/test_ivy/helpers/test_parameter_flags.py:90-121]().

For details, see [Test Execution Pipeline & Helpers](#8.1).

---

### 8.2 Hypothesis Strategies & Data Generation
Data generation is centralized in the `hypothesis_helpers` module. These helpers ensure that the generated data is valid for the specific backend being tested.

*   **`array_helpers`**: Provides strategies like `dtype_and_values` for generating tensors with specific properties [ivy_tests/test_ivy/helpers/hypothesis_helpers/array_helpers.py:291-294]().
*   **`dtype_helpers`**: Manages backend-specific data type support via `get_dtypes`, ensuring tests don't fail due to unsupported types like `bfloat16` on certain hardware [ivy_tests/test_ivy/helpers/hypothesis_helpers/dtype_helpers.py:106-115]().
*   **`general_helpers`**: Includes utilities like `apply_safety_factor` to avoid numerical overflow and `matrix_is_stable` for linear algebra testing [ivy_tests/test_ivy/helpers/hypothesis_helpers/general_helpers.py:53-63]().

For details, see [Hypothesis Strategies & Data Generation](#8.2).

---

### 8.3 CI/CD Workflows & Integration Tests
Ivy employs a comprehensive CI suite to prevent regressions across its massive matrix of backends and frontends.

*   **GitHub Actions**: Workflows are split by framework (e.g., `test-frontends.yml`) and functionality (e.g., `test-transpiler.yml`) [.github/workflows/test-frontends.yml:15-16](), [.github/workflows/test-transpiler.yml:1-12]().
*   **Integration Tests**: The suite includes high-level tests for libraries like Kornia to ensure the transpiler and unified API work in real-world scenarios [ivy_tests/test_integrations/test_kornia.py:1-10]().
*   **Test Dashboard**: Results from the CI are aggregated into a public dashboard using `update_test_dashboard` scripts to track framework coverage.

For details, see [CI/CD Workflows & Integration Tests](#8.3).

---

### Testing State Management
The testing infrastructure maintains a global state to track the `CURRENT_BACKEND`, `CURRENT_DEVICE`, and `CURRENT_RUNNING_TEST`. This allows helpers to dynamically adjust their behavior (e.g., pruning unsupported dtypes) without passing state through every function call.

**Testing State Flow**
```mermaid
sequenceDiagram
    participant P as Pytest (conftest.py)
    participant G as Globals (globals.py)
    participant B as BackendHandler
    participant H as Hypothesis Strategy

    P->>G: setup_api_test(backend, device)
    G->>G: Set CURRENT_BACKEND
    H->>G: Request valid dtypes for CURRENT_BACKEND
    G-->>H: Return filtered list
    B->>B: update_backend(CURRENT_BACKEND)
    P->>G: teardown_api_test()
```
**Sources:** [ivy_tests/test_ivy/helpers/globals.py:72-84](), [ivy_tests/test_ivy/conftest.py:64-75]()

| Component | File Path | Role |
| :--- | :--- | :--- |
| **Global State** | `ivy_tests/test_ivy/helpers/globals.py` | Tracks active backend, device, and test metadata [ivy_tests/test_ivy/helpers/globals.py:41-49]() |
| **Pipeline Core** | `ivy_tests/test_ivy/helpers/function_testing.py` | Implements the core logic for running and comparing tests [ivy_tests/test_ivy/helpers/function_testing.py:1-10]() |
| **Assertions** | `ivy_tests/test_ivy/helpers/assertions.py` | Handles mathematical parity checks and tolerance management [ivy_tests/test_ivy/helpers/function_testing.py:30-34]() |
| **CI Config** | `ivy_tests/conftest.py` | Configures Hypothesis profiles (e.g., `num_examples`, `deadline`) [ivy_tests/conftest.py:34-42]() |

---

