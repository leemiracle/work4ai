<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/jax3d · page 6 Testing Infrastructure · fetched 2026-11-24 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [jax3d/math/__init__.py](jax3d/math/__init__.py)
- [jax3d/projects/nesf/nerfstatic/datasets/dataset_test.py](jax3d/projects/nesf/nerfstatic/datasets/dataset_test.py)
- [jax3d/projects/nesf/nerfstatic/losses/losses.py](jax3d/projects/nesf/nerfstatic/losses/losses.py)
- [jax3d/projects/nesf/nerfstatic/models/grid_interpolator_test.py](jax3d/projects/nesf/nerfstatic/models/grid_interpolator_test.py)
- [jax3d/projects/nesf/nerfstatic/utils/camera_utils_test.py](jax3d/projects/nesf/nerfstatic/utils/camera_utils_test.py)
- [jax3d/projects/nesf/nerfstatic/utils/train_utils_test.py](jax3d/projects/nesf/nerfstatic/utils/train_utils_test.py)
- [jax3d/projects/nesf/utils/testing.py](jax3d/projects/nesf/utils/testing.py)
- [jax3d/utils/dataclass_utils_test.py](jax3d/utils/dataclass_utils_test.py)
- [jax3d/utils/file_utils.py](jax3d/utils/file_utils.py)
- [jax3d/utils/file_utils_test.py](jax3d/utils/file_utils_test.py)
- [jax3d/utils/jax_utils_test.py](jax3d/utils/jax_utils_test.py)
- [jax3d/utils/py_utils_test.py](jax3d/utils/py_utils_test.py)
- [jax3d/utils/shape_utils_test.py](jax3d/utils/shape_utils_test.py)
- [jax3d/utils/shape_validation_test.py](jax3d/utils/shape_validation_test.py)
- [jax3d/utils/testing.py](jax3d/utils/testing.py)
- [jax3d/utils/tree_utils_test.py](jax3d/utils/tree_utils_test.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



The `jax3d` repository employs a robust testing strategy centered around `pytest` and `chex` to ensure the correctness of complex 3D mathematical operations, neural network architectures, and data pipelines. The infrastructure is designed to handle the unique challenges of JAX-based codebases, such as validating Pytree structures and ensuring deterministic behavior across distributed devices.

## Testing Configuration and Execution

The project uses `pytest` as its primary test runner. To manage the computational load of the test suite, execution is parallelized using `pytest-xdist`.

### CI/CD Integration
Tests are automatically triggered via GitHub Actions on every push and manual dispatch [`.github/workflows/test.yml`:1-7](). The CI environment is configured to:
*   Install dependencies for both the core library and specific projects like NeSF [`.github/workflows/test.yml`:51-52]().
*   Execute tests in parallel using the `-n auto` flag [`.github/workflows/test.yml`:60]().
*   Identify performance bottlenecks by logging the 10 longest-running tests via `--durations=10` [`.github/workflows/test.yml`:61]().

### Development Dependencies
Testing-specific requirements are managed in `requirements-dev.txt`, which includes `pytest`, `pytest-xdist`, and `pyink` for formatting [`requirements-dev.txt`:1-3]().

## The jax3d.testing Module

The `jax3d.utils.testing` module provides specialized assertion utilities built on top of `chex` and `numpy`. These utilities are essential for comparing JAX Pytrees and arrays that may contain non-numeric data (like strings).

| Function | Purpose |
| :--- | :--- |
| `assert_trees_all_close` | Asserts that two Pytrees are numerically close. Unlike standard JAX assertions, it handles `str` arrays by falling back to `np.testing.assert_equal` [`jax3d/utils/testing.py`:83-93](). |
| `assert_tree_all_equal_spec` | Validates that all corresponding arrays in multiple trees have matching `shape` and `dtype` [`jax3d/utils/testing.py`:50-58](). |
| `assert_tree_all` | A generic wrapper for `chex.assert_trees_all_equal_comparator` that provides automatic error messaging for custom comparator functions [`jax3d/utils/testing.py`:26-47](). |

### Infrastructure Overview
The following diagram illustrates the relationship between the CI environment, the test runner, and the specialized testing utilities.

**Testing System Architecture**
```mermaid
graph TD
    subgraph "CI_Environment"["CI Environment (GitHub Actions)"]
        workflow[".github/workflows/test.yml"]
    end

    subgraph "Test_Runner"["Test Runner"]
        pytest["pytest"]
        xdist["pytest-xdist (Parallel Exec)"]
    end

    subgraph "Testing_Utilities"["Testing Utilities"]
        j3d_test["jax3d.utils.testing"]
        chex["chex.assert_trees_all_equal_comparator"]
        np_test["np.testing.assert_allclose"]
        
        j3d_test --> chex
        j3d_test --> np_test
    end

    workflow --> pytest
    pytest --> xdist
    pytest --> j3d_test
```
Sources: [`.github/workflows/test.yml`:54-65](), [`jax3d/utils/testing.py`:15-93](), [`requirements-dev.txt`:1-3]()

## Organization and Patterns

Tests are organized alongside the source code, typically residing in `_test.py` files within the same directory as the module they validate.

### Project-Specific Testing
Each sub-project (e.g., NeSF) may implement its own testing utilities if specific logic is required. For instance, NeSF maintains a duplicate `assert_trees_all_close` in its own utility space to handle project-specific array types [`jax3d/projects/nesf/utils/testing.py`:84-93]().

### Common Test Patterns
*   **Parameterized Testing**: Extensive use of `pytest.mark.parametrize` to test functions across different input shapes and dtypes [`jax3d/projects/nesf/nerfstatic/utils/camera_utils_test.py`:31-32]().
*   **Determinism Checks**: Dataset tests often verify that iterators produce identical sequences when restored from a specific state [`jax3d/projects/nesf/nerfstatic/datasets/dataset_test.py`:191-204]().
*   **Geometric Validation**: Math and camera utilities are validated against hardcoded expected values to ensure coordinate system consistency [`jax3d/projects/nesf/nerfstatic/utils/camera_utils_test.py`:39-55]().

**Entity Mapping: Test Logic to Code**
```mermaid
graph LR
    subgraph "Logic_Domain"["Logic Domain"]
        Shapes["Shape/Dtype Validation"]
        TreeComp["Pytree Comparison"]
        DataDet["Dataset Determinism"]
        Interp["Interpolation Correctness"]
    end

    subgraph "Code_Entity_Space"["Code Entity Space"]
        assert_spec["jax3d.testing.assert_tree_all_equal_spec"]
        assert_close["jax3d.testing.assert_trees_all_close"]
        ds_test["dataset_test.py:test_ds_iterator_deterministic"]
        grid_test["grid_interpolator_test.py:test_compute_corner_weights"]
    end

    Shapes --- assert_spec
    TreeComp --- assert_close
    DataDet --- ds_test
    Interp --- grid_test
```
Sources: [`jax3d/utils/testing.py`:50-58](), [`jax3d/projects/nesf/nerfstatic/datasets/dataset_test.py`:191-204](), [`jax3d/projects/nesf/nerfstatic/models/grid_interpolator_test.py`:63-80]()

## Unit and Integration Tests

The codebase distinguishes between granular unit tests for mathematical primitives and larger integration tests that validate the interaction between datasets, models, and training loops.

For details on specific test categories (such as volume rendering round-trips or model serialization), see [Unit and Integration Tests](#6.1).

---

