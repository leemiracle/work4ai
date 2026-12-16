<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/flood-forecasting · page 8 Testing · fetched 2026-11-24 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/workflows/docs-ci.yml](.github/workflows/docs-ci.yml)
- [.github/workflows/package-install.yml](.github/workflows/package-install.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/pytest-ci.yml](.github/workflows/pytest-ci.yml)
- [setup.py](setup.py)
- [test/conftest.py](test/conftest.py)
- [test/test_config_runs.py](test/test_config_runs.py)
- [test/test_uncertainty.py](test/test_uncertainty.py)

</details>



The OpenHydroNet test suite ensures the reliability of the hydrological modeling pipeline, ranging from low-level data normalization to full integration of the training and evaluation lifecycle. The repository uses `pytest` as the primary testing framework, integrated with GitHub Actions for continuous integration across Linux, macOS, and Windows environments [[.github/workflows/pytest-ci.yml:15-33]]().

## Test Architecture Overview

The testing infrastructure is divided into two main categories: unit tests for individual utility components and integration/regression tests that execute end-to-end training runs using small-scale sample data.

### Testing Component Map
The following diagram illustrates how the testing infrastructure interacts with the core library components.

**Test-to-Code Association**
```mermaid
graph TD
    subgraph "Test Space"
        A["test_config_runs.py"]
        B["test_uncertainty.py"]
        C["test_scaler.py"]
        D["test_validate_samples.py"]
    end

    subgraph "Code Entity Space"
        E["googlehydrology.run.start_training"]
        F["googlehydrology.run.start_evaluation"]
        G["googlehydrology.datautils.scaler.Scaler"]
        H["googlehydrology.evaluation.tester.UncertaintyTester"]
    end

    A -- "executes" --> E
    A -- "executes" --> F
    B -- "validates" --> H
    C -- "unit tests" --> G
    D -- "unit tests" --> I["googlehydrology.datasetzoo.validate_samples"]
```
**Sources:** [test/test_config_runs.py:28-30](), [test/test_uncertainty.py:23-25](), [test/test_config_runs.py:34-58]()

## Integration and Regression Tests

Integration tests verify the "Configure → Train → Evaluate → Validate" pipeline. These tests ensure that changes to the model architecture or data loading logic do not break the end-to-end flow.

Key features include:
*   **Full Lifecycle Execution**: Tests like `test_forecast_daily_regression` invoke `start_training` and `start_evaluation` sequentially [[test/test_config_runs.py:56-57]]().
*   **Result Validation**: The suite uses `_check_results` to compare model outputs against expected target variables stored in `test_results.zarr` [[test/test_config_runs.py:75-122]]().
*   **Smoke Test Mode**: A `--smoke-test` flag allows for faster execution by skipping redundant model/forcing combinations during CI [[test/conftest.py:24-31]]().

For details on fixture setup and regression logic, see [Integration and Regression Tests](#8.1).

**Sources:** [test/test_config_runs.py:34-73](), [test/conftest.py:24-31]()

## Unit Tests

Unit tests target isolated components of the `googlehydrology` package to ensure mathematical and logical correctness.

Key areas of coverage:
*   **Data Normalization**: Validating the `Scaler` class for various normalization types (mean/std, minmax) and ensuring NetCDF I/O integrity.
*   **Uncertainty Logic**: Verifying probabilistic outputs from the CMAL (Countable Mixture of Asymmetric Laplacians) head, including negative sample handling strategies like `clip` and `truncate` [[test/test_uncertainty.py:32-45]]().
*   **Data Integrity**: Checking sample validation logic for NaN detection and lead-time availability.

For details on component-specific tests, see [Unit Tests](#8.2).

**Sources:** [test/test_uncertainty.py:46-73](), [test/test_uncertainty.py:134-145]()

## Continuous Integration (CI)

The repository utilizes GitHub Actions to automate the testing process across multiple platforms and Python versions.

| Workflow | Purpose | Trigger |
| :--- | :--- | :--- |
| `pytest CI` | Runs the full test suite on Ubuntu, macOS, and Windows [[.github/workflows/pytest-ci.yml:29-33]](). | PR/Push to master |
| `docs check` | Ensures Sphinx documentation builds without warnings [[.github/workflows/docs-ci.yml:15-43]](). | PR to master/public |
| `package installation` | Verifies the package can be installed via `pip` [[.github/workflows/package-install.yml:15-35]](). | PR to master |
| `publish to PyPI` | Automates release distribution upon tag creation [[.github/workflows/publish-pypi.yml:16-21]](). | Tag creation |

**CI Execution Flow**
```mermaid
graph LR
    subgraph "GitHub Actions"
        PR["Pull Request"] --> ENV["Setup Miniconda"]
        ENV --> INSTALL["pip install ."]
        INSTALL --> RUN_TEST["pytest --cov"]
        RUN_TEST --> RESULT["Report Coverage"]
    end
```
**Sources:** [.github/workflows/pytest-ci.yml:38-46](), [setup.py:28-56](), [.github/workflows/package-install.yml:33-35]()

---

