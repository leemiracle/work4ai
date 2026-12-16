<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tabfm · page 6 Development and CI/CD · fetched 2026-11-24 -->

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest_and_autopublish.yml](.github/workflows/pytest_and_autopublish.yml)
- [conftest.py](conftest.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of the development workflow, testing strategy, and automated release pipeline for the TabFM project. The repository is designed to support multi-backend development (JAX and PyTorch) while maintaining strict numerical parity and code quality through automated checks.

### Workflow Overview

The TabFM development cycle emphasizes cross-backend consistency. Because the model is implemented in both JAX/Flax and PyTorch, the development workflow includes specialized testing to ensure that architectural changes in one backend are correctly reflected in the other.

1.  **Environment Setup**: Developers use `pip install -e .[dev,jax,pytorch]` to install the project in editable mode with all development and backend dependencies [pyproject.toml:62-67]().
2.  **Code Quality**: The project enforces Google style-guide formatting using `pyink` and linting via `pylint` [pyproject.toml:83-88]().
3.  **Testing**: Local testing is performed using `pytest`, often with the `-n auto` flag to parallelize execution across CPU cores [.github/workflows/pytest_and_autopublish.yml:46-46]().
4.  **Automation**: GitHub Actions manage the continuous integration (CI) suite and handle automated releases to PyPI when version numbers are incremented.

### Testing Strategy

The testing infrastructure is designed to handle the optional nature of TabFM's backends. Since a user might only have JAX or PyTorch installed, the test runner dynamically adjusts its collection phase to avoid `ModuleNotFoundError` [conftest.py:29-33]().

#### Backend-Specific and Parity Testing
The suite is divided into three main categories:
*   **Core Logic Tests**: Validate the high-level `TabFMClassifier` and `TabFMRegressor` interfaces [tabfm/src/classifier_and_regressor_test.py]().
*   **Backend Implementation Tests**: Deep-dive tests for the JAX `model.py` and PyTorch `model.py` implementations.
*   **Cross-Backend Parity**: Specialized tests that compare the output of the JAX and PyTorch models on identical inputs to ensure numerical equivalence [tabfm/src/pytorch/model_test.py:44-47]().

For a detailed breakdown of the test organization and how to run specific suites, see **[Testing Infrastructure](#6.1)**.

### CI/CD and Release Automation

TabFM utilizes a unified GitHub Actions workflow to manage both quality assurance and package distribution. The pipeline ensures that no code is published to PyPI unless it passes the full test suite across all supported backends.

#### CI/CD Pipeline Flow
The following diagram illustrates the relationship between the code repository, the CI environment, and the distribution targets.

**TabFM CI/CD Pipeline**
```mermaid
graph TD
    subgraph "Local_Development"
        [Developer] -- "git push" --> GitHub_Repo["GitHub Repository"]
    end

    subgraph "GitHub_Actions_Runner"
        GitHub_Repo -- "trigger" --> Pytest_Job["pytest-job (Ubuntu 3.11)"]
        
        subgraph "Environment_Setup"
            Pytest_Job --> Install_Deps["pip install -e .[dev,jax,pytorch]"]
        end
        
        subgraph "Execution"
            Install_Deps --> Run_Pytest["pytest -vv -n auto"]
        end
        
        Run_Pytest -- "Success" --> Publish_Job["publish-job"]
    end

    subgraph "Distribution"
        Publish_Job -- "etils-actions/pypi-auto-publish" --> PyPI["PyPI (tabfm)"]
        Publish_Job -- "Release Tag" --> GitHub_Releases["GitHub Releases"]
    end

    style GitHub_Repo stroke-dasharray: 5 5
```
Sources: [.github/workflows/pytest_and_autopublish.yml:21-69](), [pyproject.toml:45-67]()

The release process is "auto-publish" based: when a developer increases the `__version__` string in the codebase and merges to `main`, the `publish-job` automatically detects the version bump and pushes the new build to PyPI [.github/workflows/pytest_and_autopublish.yml:63-69]().

For details on the specific GitHub Actions configuration and build system, see **[CI/CD Pipeline and Automated Publishing](#6.2)**.

### System Entity Mapping

To assist developers in navigating the development environment, the following diagram maps the logical development tasks to the specific configuration files and tools used in the repository.

**Development Tooling Map**
```mermaid
graph LR
    subgraph "Dependency_Management"
        [pyproject.toml] --> |"Defines Extras"| JAX_Extra["[jax]"]
        [pyproject.toml] --> |"Defines Extras"| PT_Extra["[pytorch]"]
        [pyproject.toml] --> |"Build Backend"| flit_core["flit_core.buildapi"]
    end

    subgraph "Test_Execution"
        [conftest.py] --> |"Configures"| absl_flags["absl.flags"]
        [conftest.py] --> |"Filters"| collect_ignore["collect_ignore"]
        pytest["pytest"] --> |"Reads"| [conftest.py]
    end

    subgraph "Linting_and_Formatting"
        [pyink] --> |"Style"| Google_Style["Google Style Guide"]
        [.pylintrc] --> |"Rules"| pylint["pylint"]
    end

    JAX_Extra -.-> |"Required for"| JAX_Tests["jax/model_test.py"]
    PT_Extra -.-> |"Required for"| PT_Tests["pytorch/model_test.py"]
```
Sources: [pyproject.toml:90-94](), [conftest.py:34-48](), [pyproject.toml:83-88]()

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `flit_core` | Build backend used to generate wheels and source distributions. | [pyproject.toml:93-94]() |
| `collect_ignore` | List used to skip tests if optional backends are missing. | [conftest.py:36-47]() |
| `pytest_configure` | Hook used to initialize `absl` flags for compatibility with `absltest`. | [conftest.py:50-54]() |
| `pypi-auto-publish` | Action that compares local version to PyPI and publishes on increase. | [.github/workflows/pytest_and_autopublish.yml:64-69]() |

**Sources:**
- [.github/workflows/pytest_and_autopublish.yml:1-69]()
- [pyproject.toml:1-104]()
- [conftest.py:1-54]()

---

