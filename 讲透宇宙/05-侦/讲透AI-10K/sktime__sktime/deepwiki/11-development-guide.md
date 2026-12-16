<!-- source: DeepWiki mcp.deepwiki.com · repo sktime/sktime · page 11 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/website_docs_release.yml](.github/workflows/website_docs_release.yml)
- [docs/source/developer_guide.rst](docs/source/developer_guide.rst)
- [docs/source/developer_guide/coding_standards.rst](docs/source/developer_guide/coding_standards.rst)
- [docs/source/developer_guide/continuous_integration.rst](docs/source/developer_guide/continuous_integration.rst)
- [docs/source/developer_guide/dependencies.rst](docs/source/developer_guide/dependencies.rst)
- [docs/source/developer_guide/git_workflow.rst](docs/source/developer_guide/git_workflow.rst)
- [docs/source/developer_guide/release.rst](docs/source/developer_guide/release.rst)
- [docs/source/events/gsoc_2022.md](docs/source/events/gsoc_2022.md)
- [docs/source/get_involved/code_of_conduct.rst](docs/source/get_involved/code_of_conduct.rst)
- [docs/source/get_involved/contributing.rst](docs/source/get_involved/contributing.rst)
- [docs/source/get_involved/governance.rst](docs/source/get_involved/governance.rst)
- [docs/source/get_involved/meetups.rst](docs/source/get_involved/meetups.rst)
- [docs/source/get_involved/mentoring.rst](docs/source/get_involved/mentoring.rst)
- [sktime/alignment/dtw_python.py](sktime/alignment/dtw_python.py)

</details>



This guide provides technical information for contributors developing sktime's core codebase. It covers development environment setup, testing infrastructure, code quality standards, and the contribution workflow.

For detailed procedures, see the following child pages:
- [Contributing](#11.1) — Detailed contribution process, code standards, and community governance.
- [CI/CD Pipeline](#11.2) — GitHub Actions workflows, matrix testing, and release automation.
- [Documentation System](#11.3) — Sphinx setup, theme, and automated estimator overview generation.
- [Extension Templates](#11.4) — Technical requirements and templates for creating new estimators.

## Development Environment Setup

### Installation for Development

sktime uses a `dev` dependency set that includes all tools needed for local development. Contributors should install the package in "editable" mode:

```bash
pip install -e ".[dev]"
```

The `dev` dependency set is defined in `pyproject.toml` and includes tools like `pre-commit`, `pytest`, and `ruff` [pyproject.toml:211-220](). For contributors on Unix-based systems, a `Makefile` is provided to simplify common tasks [Makefile:1-111]().

**Key Makefile Commands:**
- `make install`: Installs sktime in editable mode [Makefile:23-24]().
- `make test`: Runs unit tests using `pytest` [Makefile:26-31]().
- `make lint`: Clean and check code quality (via pre-commit/ruff).
- `make docs`: Builds the documentation locally [Makefile:101-102]().

**Sources:** [pyproject.toml:211-220](), [Makefile:1-111](), [docs/source/developer_guide/continuous_integration.rst:49-55]()

## Contribution Workflow

The sktime project follows a fork-and-PR model on GitHub. 

### Git Workflow Diagram

```mermaid
graph TB
    "User_Fork[Fork: user/sktime]" -- "git clone" --> "Local_Repo[Local Repository]"
    "Local_Repo" -- "git checkout -b feature" --> "Branch[Feature Branch]"
    
    subgraph "Local Iteration"
        "Edit[Edit Code]" --> "Lint[pre-commit/ruff]"
        "Lint" --> "Test[pytest locally]"
    end
    
    "Branch" --> "Edit"
    "Test" -- "git push" --> "User_Fork"
    "User_Fork" -- "Pull Request" --> "Main_Repo[Upstream: sktime/sktime]"
    
    subgraph "Verification"
        "GHA[GitHub Actions CI]" --> "Review[Code Review]"
    end
    
    "Main_Repo" --> "GHA"
    "Review" -- "Merge" --> "Main_Repo"
```

**Sources:** [docs/source/developer_guide/git_workflow.rst:6-132](), [docs/source/get_involved/contributing.rst:1-149]()

### Community Roles
sktime is a consensus-based project with defined roles:
- **Contributors**: Anyone who contributes in concrete ways, not limited to code [docs/source/get_involved/governance.rst:78-85]().
- **Algorithm Maintainers**: Contributors who have contributed an algorithm (estimator class) and have voting rights regarding their specific algorithm [docs/source/get_involved/governance.rst:92-135]().
- **Core Developers**: Members with direct write access, issue/PR management, and voting rights [docs/source/get_involved/governance.rst:63-65]().
- **CoC Committee Members**: Responsible for Code of Conduct maintenance, investigation, and enforcement [docs/source/get_involved/governance.rst:66-68]().
- **CC Members (Community Council)**: Handle conflict resolution, technical leadership, and project management [docs/source/get_involved/governance.rst:69-71]().

For details on roles, rights, responsibilities, and appointment processes, see the [Governance documentation](docs/source/get_involved/governance.rst) [docs/source/get_involved/governance.rst:44-75](). The project also has a [Code of Conduct](docs/source/get_involved/code_of_conduct.rst) that all participants are expected to follow [docs/source/get_involved/code_of_conduct.rst:1-134]().

**Sources:** [docs/source/get_involved/governance.rst:44-75](), [docs/source/get_involved/governance.rst:78-85](), [docs/source/get_involved/governance.rst:92-135](), [docs/source/get_involved/code_of_conduct.rst:1-134]()

## Testing Framework

### Test Architecture

sktime uses `pytest` for its testing infrastructure. The framework is designed to automatically test all estimators against a suite of "contract" tests to ensure API compliance.

```mermaid
graph TD
    "Pytest[pytest]" --> "TestAllEstimators[sktime/tests/test_all_estimators.py]"
    "TestAllEstimators" --> "BaseFixtureGenerator[sktime.utils._testing.test_fixtures.BaseFixtureGenerator]"
    "BaseFixtureGenerator" --> "EstimatorChecks[sktime.utils._testing.estimator_checks.check_estimator]"
    
    subgraph "Logic Discovery"
        "BaseFixtureGenerator" -- "calls" --> "AllEstimators[sktime.registry.all_estimators]"
        "BaseFixtureGenerator" -- "retrieves" --> "GetTestParams[sktime.utils._testing.test_params.get_test_params]"
    end
    
    subgraph "Validation"
        "EstimatorChecks" -- "checks" --> "FitPredictContract[fit/predict contract]"
        "EstimatorChecks" -- "validates" --> "Tags[tag metadata]"
        "EstimatorChecks" -- "verifies" --> "SoftDependencies[Soft Dependencies]"
    end
```

**Key Testing Utilities:**
- `check_estimator`: A utility to run all contract tests on a specific estimator instance or class [docs/source/developer_guide/continuous_integration.rst:96-101]().
- `test_all_estimators`: The primary entry point for the automated test suite [sktime/tests/test_all_estimators.py:1-221]().
- Doctests: Examples embedded in docstrings are also run as part of the test suite [docs/source/developer_guide/continuous_integration.rst:126-149]().

**Sources:** [sktime/tests/test_all_estimators.py:1-221](), [docs/source/developer_guide/continuous_integration.rst:105-119](), [sktime/utils/_testing/estimator_checks.py:22-69](), [docs/source/developer_guide/continuous_integration.rst:126-149]()

## Code Quality and Dependencies

### Linting and Formatting
sktime enforces strict coding standards via `ruff` and `pre-commit` [pyproject.toml:370-399](). 
- **Pre-commit Hooks**: Automated checks for whitespace, YAML validity, and large files, configured in `.pre-commit-config.yaml` [.pre-commit-config.yaml:1-39]().
- **Ruff**: Handles linting (rules like `F`, `E`, `W`, `I`, `D`) and formatting, with configurations in `pyproject.toml` [pyproject.toml:379-399]().
- **Numpydoc**: Enforces the NumPy docstring standard [docs/source/developer_guide/coding_standards.rst:26-26]().

For local setup, `pre-commit` can be installed via `pip install -e .[dev]` and then activated with `pre-commit install` in the repository root [docs/source/developer_guide/coding_standards.rst:69-79]().

**Sources:** [docs/source/developer_guide/dependencies.rst:1-123](), [pyproject.toml:370-399](), [.pre-commit-config.yaml:1-39](), [docs/source/developer_guide/coding_standards.rst:26-26](), [docs/source/developer_guide/coding_standards.rst:69-79]()

### Soft Dependency Management
sktime aims to keep core dependencies minimal. External libraries (e.g., `pmdarima`, `prophet`) are treated as **soft dependencies** [docs/source/developer_guide/dependencies.rst:12-18]().
- Soft dependencies should generally be imported inside methods (like `_fit`) rather than at the module level to ensure they are only loaded when needed [docs/source/developer_guide/dependencies.rst:38-42]().
- Estimators using soft dependencies must populate the `python_dependencies` tag with PEP 440 compliant specifiers [docs/source/developer_guide/dependencies.rst:48-50]().
- The `tests:vm` tag should be set to `True` for estimators with soft dependencies to ensure they are tested in an environment with all dependencies installed [docs/source/developer_guide/dependencies.rst:53-55]().
- When module-level access is unavoidable, the `_safe_import` utility can be used, which returns a mock object if the dependency is not present [docs/source/developer_guide/dependencies.rst:94-113](). The `_check_soft_dependencies` utility can also be used for conditional checks [sktime/alignment/dtw_python.py:138-145]().

**Sources:** [docs/source/developer_guide/dependencies.rst:1-123](), [pyproject.toml:370-399](), [.pre-commit-config.yaml:1-39](), [sktime/alignment/dtw_python.py:138-145]()

## Extending sktime

To add a new learning task or estimator, developers must follow the interface contracts defined in base classes.

| Task | Base Class | Key Methods to Implement |
|------|------------|--------------------------|
| Forecasting | `BaseForecaster` | `_fit`, `_predict` |
| Classification | `BaseClassifier` | `_fit`, `_predict`, `_predict_proba` |
| Transformation | `BaseTransformer` | `_fit`, `_transform` |
| Alignment | `BaseAligner` | `_fit`, `_get_alignment` |

For a step-by-step guide on implementing these, see [Extension Templates](#11.4).

**Sources:** [sktime/alignment/dtw_python.py:15-107](), [sktime/utils/_testing/estimator_checks.py:22-69]()

---

