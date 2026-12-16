<!-- source: DeepWiki mcp.deepwiki.com · repo quantumlib/Cirq · page 10 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)
- [CITATION.cff](CITATION.cff)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SUPPORT.md](SUPPORT.md)
- [check/all](check/all)
- [check/doctest](check/doctest)
- [check/format-incremental](check/format-incremental)
- [check/mypy](check/mypy)
- [check/pylint](check/pylint)
- [check/pylint-changed-files](check/pylint-changed-files)
- [check/pytest](check/pytest)
- [check/pytest-and-incremental-coverage](check/pytest-and-incremental-coverage)
- [check/pytest-changed-files](check/pytest-changed-files)
- [check/pytest-changed-files-and-incremental-coverage](check/pytest-changed-files-and-incremental-coverage)
- [cirq-core/cirq/_doc.py](cirq-core/cirq/_doc.py)
- [cirq-core/cirq/sim/clifford/stabilizer_simulation_state_test.py](cirq-core/cirq/sim/clifford/stabilizer_simulation_state_test.py)
- [cirq-core/cirq/testing/__init__.py](cirq-core/cirq/testing/__init__.py)
- [cirq-core/cirq/testing/circuit_compare.py](cirq-core/cirq/testing/circuit_compare.py)
- [cirq-core/cirq/testing/circuit_compare_test.py](cirq-core/cirq/testing/circuit_compare_test.py)
- [cirq-core/cirq/testing/consistent_decomposition.py](cirq-core/cirq/testing/consistent_decomposition.py)
- [cirq-core/cirq/testing/consistent_decomposition_test.py](cirq-core/cirq/testing/consistent_decomposition_test.py)
- [cirq-core/cirq/testing/consistent_protocols.py](cirq-core/cirq/testing/consistent_protocols.py)
- [cirq-core/cirq/testing/consistent_protocols_test.py](cirq-core/cirq/testing/consistent_protocols_test.py)
- [cirq-core/cirq/testing/consistent_unitary.py](cirq-core/cirq/testing/consistent_unitary.py)
- [cirq-core/cirq/testing/consistent_unitary_test.py](cirq-core/cirq/testing/consistent_unitary_test.py)
- [cirq-core/cirq/testing/repr_pretty_tester.py](cirq-core/cirq/testing/repr_pretty_tester.py)
- [cirq-core/cirq/testing/repr_pretty_tester_test.py](cirq-core/cirq/testing/repr_pretty_tester_test.py)
- [cirq-core/cirq/testing/sample_gates.py](cirq-core/cirq/testing/sample_gates.py)
- [cirq-core/cirq/value/abc_alt_test.py](cirq-core/cirq/value/abc_alt_test.py)
- [cirq-web/cirq_web/src/bloch_sphere/components/meridians_test.ts](cirq-web/cirq_web/src/bloch_sphere/components/meridians_test.ts)
- [cirq-web/cirq_web/src/bloch_sphere/components/scene.ts](cirq-web/cirq_web/src/bloch_sphere/components/scene.ts)
- [cirq-web/cirq_web/src/bloch_sphere/main.ts](cirq-web/cirq_web/src/bloch_sphere/main.ts)
- [cirq-web/cirq_web/src/circuit/main.ts](cirq-web/cirq_web/src/circuit/main.ts)
- [dev_tools/__init__.py](dev_tools/__init__.py)
- [dev_tools/bash_scripts_test.py](dev_tools/bash_scripts_test.py)
- [dev_tools/check.py](dev_tools/check.py)
- [dev_tools/env_tools.py](dev_tools/env_tools.py)
- [dev_tools/git_env_tools.py](dev_tools/git_env_tools.py)
- [dev_tools/incremental_coverage.py](dev_tools/incremental_coverage.py)
- [dev_tools/packaging/generate-dev-version-id.sh](dev_tools/packaging/generate-dev-version-id.sh)
- [dev_tools/packaging/packaging_test.sh](dev_tools/packaging/packaging_test.sh)
- [dev_tools/packaging/produce-package.sh](dev_tools/packaging/produce-package.sh)
- [dev_tools/packaging/verify-published-package.sh](dev_tools/packaging/verify-published-package.sh)
- [dev_tools/prepared_env.py](dev_tools/prepared_env.py)
- [dev_tools/shell_tools.py](dev_tools/shell_tools.py)
- [dev_tools/shell_tools_test.py](dev_tools/shell_tools_test.py)

</details>



This page documents the development and testing infrastructure for the Cirq quantum computing framework. It provides guidance on setting up a development environment, running tests locally, understanding the continuous integration (CI) system, and contributing to the codebase.

## Overview of Development and Testing Infrastructure

Cirq uses a comprehensive development and testing infrastructure to maintain code quality and ensure that changes don't break existing functionality. The infrastructure includes:

- Local development tools and scripts for testing and code quality.
- Continuous integration pipelines that automatically test changes.
- Specialized testing for Jupyter notebooks.
- Tools for building, packaging, and releasing Cirq.

Sources: [CONTRIBUTING.md:104-112](), [check/all:1-27]()

## Development Environment Setup

### Cloning the Repository

```bash
git clone https://github.com/quantumlib/Cirq.git
cd Cirq
```

For contributors, it's recommended to fork the repository and clone your fork instead. [CONTRIBUTING.md:37-49]()

### Git Setup

Configure git to ignore large refactoring revisions when using blame:

```bash
git config blame.ignoreRevsFile .git-blame-ignore-revs
```

### System Dependencies

Cirq requires several system-level dependencies for its development tools, including `shellcheck`, `docker`, and `virtualenv`. These are managed via `apt` on supported Linux distributions.

### Python Environment

Create and configure a Python virtual environment. It is recommended to use `pip` to install the requirements found in `dev_tools/requirements/`. [dev_tools/packaging/verify-published-package.sh:73-78]()

Verify your setup by running tests:

```bash
./check/pytest .
```

### Editable Installation

To install Cirq in editable mode for development, use `pip install -e` on the sub-packages like `cirq-core`, `cirq-google`, etc.

Sources: [CONTRIBUTING.md:99-102](), [dev_tools/packaging/verify-published-package.sh:73-82]()

## Continuous Integration System

Cirq uses GitHub Actions for automated testing of pull requests and branches.

### CI Architecture

```mermaid
graph TD
    subgraph "Natural Language Space (Triggers)"
        PR["Pull Request"]
        Daily["Daily Schedule"]
        Push["Push to Main"]
    end
    
    subgraph "Code Entity Space (CI Logic)"
        PR --> CI_YML[".github/workflows/ci.yml"]
        Daily --> DAILY_YML[".github/workflows/ci-daily.yml"]
        Push --> RELEASE_YML[".github/workflows/release-main.yml"]
        
        CI_YML --> PytestCheck["check/pytest"]
        CI_YML --> MypyCheck["check/mypy"]
        CI_YML --> PylintCheck["check/pylint"]
        CI_YML --> FormatCheck["check/format-incremental"]
        CI_YML --> NotebookCheck["dev_tools/notebooks/notebook_test.py"]
        
        RELEASE_YML --> ProducePkg["dev_tools/packaging/produce-package.sh"]
        RELEASE_YML --> VerifyPkg["dev_tools/packaging/verify-published-package.sh"]
    end
```

Sources: [check/pytest:1-34](), [check/mypy:1-17](), [check/format-incremental:1-142](), [dev_tools/packaging/produce-package.sh:1-50](), [dev_tools/packaging/verify-published-package.sh:1-105]()

For details, see [Continuous Integration](#10.1).

## Local Testing Tools

Cirq provides scripts in the `check/` directory to run tests locally. These scripts help developers verify changes before submitting pull requests.

### Fast Checks

For quick validation during development:

- **Format checking for changed lines**: Uses `black` and `isort` to verify only modified files. [check/format-incremental:1-142]()
  ```bash
  ./check/format-incremental [--apply] [BASE_REVISION]
  ```
- **Run tests only for changed files**: Automatically identifies and runs tests associated with modified `.py` files. [check/pytest-changed-files:1-92]()
  ```bash
  ./check/pytest-changed-files [BASE_REVISION]
  ```
- **Type checking**: Runs `mypy` across the repository. [check/mypy:1-17]()
  ```bash
  ./check/mypy
  ```

### Thorough Checks

For more comprehensive testing:

- **Full Pytest Suite**: Runs all tests in parallel by default using `pytest-xdist`. [check/pytest:19-25]()
  ```bash
  ./check/pytest
  ```
- **Incremental Coverage**: Identifies lines that were changed but are not covered by tests. [check/pytest-and-incremental-coverage:1-98](), [dev_tools/incremental_coverage.py:62-117]()
  ```bash
  ./check/pytest-and-incremental-coverage [BASE_REVISION]
```
- **Run All CI Checks**: Runs a suite of checks (lint, format, tests, mypy) to approximate CI. [check/all:1-131]()
  ```bash
  ./check/all
  ```

Sources: [check/format-incremental:1-142](), [check/pytest-changed-files:1-92](), [check/pytest:1-34](), [check/all:1-131](), [dev_tools/incremental_coverage.py:1-191]()

## Notebook Testing System

Jupyter notebooks are an important part of Cirq's documentation. The testing infrastructure ensures they remain functional as the codebase evolves.

### Notebook Testing Workflow

```mermaid
graph TD
    subgraph "Notebook Execution"
        NB["*.ipynb"] --> Papermill["Papermill Engine"]
    end
    
    subgraph "Verification Tools"
        Papermill --> NB_Test["dev_tools/notebooks/notebook_test.py"]
        NB_Test --> CI["GitHub Actions"]
    end
    
    subgraph "Isolation"
        Isolated["dev_tools/notebooks/isolated_notebook_test.py"] --> Venv["Virtualenv"]
        Venv --> PipInstall["pip install cirq"]
    end
```

For details, see [Notebook Testing](#10.2).

Sources: [dev_tools/packaging/verify-published-package.sh:88-105]()

## Performance Benchmarks

Cirq includes a benchmarking suite to track the performance of core operations like circuit construction, simulation, and serialization.

For details, see [Performance Benchmarks](#10.3).

Sources: [dev_tools/incremental_coverage.py:32-32]()

## Release Process

Cirq releases are automated and verified through specialized scripts that test the package in clean environments.

- **Package Production**: `dev_tools/packaging/produce-package.sh` generates the distribution wheels. [dev_tools/packaging/produce-package.sh:1-50]()
- **Verification**: `dev_tools/packaging/verify-published-package.sh` creates a fresh virtual environment, installs the package from PyPI (Test or Prod), and runs the full test suite against the installed artifacts. [dev_tools/packaging/verify-published-package.sh:64-96]()

Sources: [dev_tools/packaging/produce-package.sh:1-50](), [dev_tools/packaging/verify-published-package.sh:1-105]()

## Testing Utilities

The `cirq.testing` module provides a rich set of assertions and helpers for writing quantum-specific tests:

| Utility | Purpose |
| :--- | :--- |
| `EqualsTester` | Validates `__eq__`, `__ne__`, and `__hash__` implementations. [cirq-core/cirq/testing/__init__.py:79]() |
| `assert_allclose_up_to_global_phase` | Compares unitaries while ignoring global phase differences. [cirq-core/cirq/testing/__init__.py:97]() |
| `assert_implements_consistent_protocols` | Ensures a gate correctly implements expected protocols (unitary, decomposition, etc.). [cirq-core/cirq/testing/__init__.py:59]() |
| `assert_json_roundtrip_works` | Verifies that an object can be serialized to and deserialized from JSON. [cirq-core/cirq/testing/__init__.py:94]() |
| `random_circuit` | Generates random circuits for fuzz testing. [cirq-core/cirq/testing/__init__.py:121]() |

Sources: [cirq-core/cirq/testing/__init__.py:15-147]()

---

