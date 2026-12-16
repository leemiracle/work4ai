<!-- source: DeepWiki mcp.deepwiki.com · repo Data-Centric-AI-Community/fg-data-profiling · page 9 CI/CD and Developer Tooling · fetched 2026-11-19 -->

# CI/CD and Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pull-request.yml](.github/workflows/pull-request.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [make.bat](make.bat)

</details>



This section provides an overview of the development infrastructure used to maintain the `data-profiling` library. It covers the automated workflows, local development utilities, and release processes that ensure code quality across both pandas and Spark backends.

The infrastructure is designed to enforce strict linting, comprehensive testing across multiple Python and dependency versions, and automated documentation deployment.

## GitHub Actions Workflows

The project utilizes GitHub Actions for continuous integration and delivery. These workflows are triggered by pull requests, pushes to core branches (`master`, `develop`), and release events.

### CI/CD Pipeline Overview

The following diagram maps the relationship between GitHub events and the specific workflow files that handle them.

**Workflow Execution Map**
```mermaid
graph TD
    subgraph "GitHub Events"
        PR["Pull Request"]
        PUSH_M["Push to master/develop"]
        REL["Release Created"]
    end

    subgraph "Workflows (.github/workflows/)"
        PR_W["pull-request.yml"]
        TEST_W["tests.yml"]
        REL_W["release.yml"]
        DOC_W["docs.yaml"]
    end

    PR --> PR_W
    PR --> TEST_W
    PUSH_M --> TEST_W
    PUSH_M --> DOC_W
    REL --> REL_W

    PR_W --> LINT["make lint (pre-commit)"]
    PR_W --> VDOCS["mkdocs build"]
    TEST_W --> UNIT["make test (pytest)"]
    TEST_W --> SPARK["make test_spark"]
    REL_W --> PUB["publish-pypi"]
```

Key workflow responsibilities include:
*   **Quality Gates**: `pull-request.yml` executes `commitlint` for message standards and `make lint` to enforce formatting via pre-commit hooks [.github/workflows/pull-request.yml:13-70]().
*   **Test Matrix**: `tests.yml` runs unit tests across Python versions 3.10 through 3.13, ensuring compatibility with varying versions of `pandas` and `numpy` [.github/workflows/tests.yml:14-22]().
*   **Spark Validation**: A dedicated `test_spark` job validates the PySpark backend using Java 17 and Spark versions 3.5 and 4.0 [.github/workflows/tests.yml:124-149]().
*   **Automated Releases**: `release.yml` automates the building of distribution wheels and source distributions, uploading them as GitHub assets and publishing to PyPI [.github/workflows/release.yml:13-89]().

For details, see [GitHub Actions Workflows](#9.1).

**Sources:** [.github/workflows/pull-request.yml:1-118](), [.github/workflows/tests.yml:1-182](), [.github/workflows/release.yml:1-89]().

## Local Development Setup

Local development is standardized through a `Makefile` (and `make.bat` for Windows users) to ensure parity between developer environments and CI.

### Tooling and Environment

The development environment relies on `pre-commit` to run a suite of hooks before code is committed. This includes:
*   **Formatting**: `black` and `isort` for Python files [.pre-commit-config.yaml:9-32](), and `nbQA` for Jupyter Notebooks [.pre-commit-config.yaml:14-21]().
*   **Linting**: `flake8` with several plugins (comprehensions, simplify, etc.) [.pre-commit-config.yaml:39-50]() and `mypy` for static type checking [.pre-commit-config.yaml:70-78]().
*   **Security & Best Practices**: `tryceratops` for exception handling linting [.pre-commit-config.yaml:79-83]() and `nbstripout` to keep notebooks clean [.pre-commit-config.yaml:84-87]().

### Common Commands

Developers interact with the codebase primarily through `make` targets:

| Target | Description | Code Reference |
| :--- | :--- | :--- |
| `make install` | Installs the package in editable mode with notebook dependencies. | [Makefile:31-32]() |
| `make lint` | Runs all `pre-commit` hooks against the entire repository. | [Makefile:49-50]() |
| `make test` | Runs unit tests, issue regressions, and notebook validation. | [Makefile:6-10]() |
| `make test_spark` | Executes tests specifically for the PySpark backend. | [Makefile:12-14]() |
| `make docs` | Builds the project documentation using `mkdocs`. | [Makefile:3-4]() |

**Development Tooling Architecture**
```mermaid
graph LR
    subgraph "Developer Environment"
        CODE["Source Code"]
        PRE["pre-commit hooks"]
        MAKE["Makefile / make.bat"]
    end

    subgraph "Code Quality Tools"
        BLACK["black / isort"]
        FLAKE["flake8"]
        MYPY["mypy"]
        PYTEST["pytest"]
    end

    CODE --> PRE
    PRE --> BLACK
    PRE --> FLAKE
    PRE --> MYPY
    
    MAKE --> |"make lint"| PRE
    MAKE --> |"make test"| PYTEST
    MAKE --> |"make install"| PIP["pip install -e ."]
```

For details, see [Local Development Setup](#9.2).

**Sources:** [Makefile:1-61](), [make.bat:1-61](), [.pre-commit-config.yaml:1-88]().

---

