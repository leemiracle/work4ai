<!-- source: DeepWiki mcp.deepwiki.com · repo Data-Centric-AI-Community/fg-data-profiling · page 8 Testing · fetched 2026-11-19 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [make.bat](make.bat)
- [pyproject.toml](pyproject.toml)
- [tests/backends/spark_backend/test_correlations_spark.py](tests/backends/spark_backend/test_correlations_spark.py)
- [tests/backends/spark_backend/test_descriptions_spark.py](tests/backends/spark_backend/test_descriptions_spark.py)
- [tests/conftest.py](tests/conftest.py)

</details>



The `fg-data-profiling` test suite is designed to ensure the reliability of data summarization, type inference, and report rendering across multiple environments. The project follows a philosophy of rigorous regression testing for community-reported bugs and extensive coverage for both its core Pandas implementation and the distributed Spark backend.

### Test Infrastructure Overview

The testing framework is built on `pytest` and integrated into the development lifecycle via a `Makefile` and GitHub Actions workflows. The suite is categorized into unit tests, issue-specific regressions, and backend-specific validation.

#### Execution Commands
The `Makefile` and `make.bat` provide standardized entry points for running different segments of the test suite:

| Target | Command | Description |
| :--- | :--- | :--- |
| **Unit & Issues** | `make test` | Runs core unit tests and issue regression tests. [Makefile:6-11]() |
| **Spark Backend** | `make test_spark` | Runs tests specifically for the PySpark implementation. [Makefile:12-14]() |
| **Coverage** | `make test_cov` | Executes the suite with `pytest-cov` for coverage reporting. [Makefile:16-21]() |
| **Linting** | `make lint` | Runs `pre-commit` hooks (Black, Flake8, Mypy, etc.). [Makefile:49-50]() |

### System Mapping: Test Suite to Code Entities

The following diagram bridges the logical test categories to their physical locations and the core classes they exercise.

**Test Architecture and Entity Mapping**
```mermaid
graph TD
    subgraph "Test Categories"
        UT["Unit Tests"]
        IR["Issue Regressions"]
        SB["Spark Backend Tests"]
    end

    subgraph "Core Code Entities"
        PR["ProfileReport"]
        PS["ProfilingSummarizer"]
        PTS["ProfilingTypeSet"]
        S["Settings"]
    end

    UT -->|"tests/unit/"| PS
    UT -->|"tests/unit/"| PTS
    IR -->|"tests/issues/"| PR
    SB -->|"tests/backends/spark_backend/"| PS
    
    subgraph "Fixtures (conftest.py)"
        F_S["settings fixture"] --> S
        F_T["typeset fixture"] --> PTS
        F_Sum["summarizer fixture"] --> PS
    end
```
**Sources:** [tests/conftest.py:46-64](), [Makefile:6-14]()

### Global Fixtures and Configuration

The `tests/conftest.py` file defines the shared environment for the suite. It provides critical fixtures that instantiate core components with default or custom configurations, ensuring consistency across test modules.

*   **Settings and TypeSet**: Fixtures like `config()` and `typeset()` ensure that the `Settings` factory and `ProfilingTypeSet` are correctly initialized for each test. [tests/conftest.py:56-64]()
*   **Summarizer**: The `summarizer` and `summarizer_spark` fixtures provide pre-configured `ProfilingSummarizer` instances, with the latter specifically toggling the `use_spark` flag. [tests/conftest.py:46-54]()
*   **Spark Session**: For backend testing, `spark_session` handles the lifecycle of a local `SparkSession`, including setting permissive SQL configurations (e.g., `spark.sql.ansi.enabled=false`). [tests/conftest.py:109-129]()

### CI/CD Integration

Testing is automated via GitHub Actions, executing a matrix of Python versions (3.10 to 3.13) and OS environments.

**CI Workflow Entity Mapping**
```mermaid
graph LR
    subgraph "GitHub Actions (tests.yml)"
        J_T["Job: Tests"]
        J_C["Job: Coverage"]
        J_S["Job: test_spark"]
    end

    subgraph "Environment Setup"
        E_P["Python 3.10-3.13"]
        E_J["Java 17 (Temurin)"]
        E_S["PySpark 3.5/4.0"]
    end

    J_T --> E_P
    J_S --> E_J
    J_S --> E_S
    J_C -->|"codecov"| Repo["Codecov Dashboard"]
```
**Sources:** [.github/workflows/tests.yml:14-182]()

---

### Sub-Pages

#### [Unit Tests](#8.1)
Covers the fundamental components of the library, including the `describe` pipeline, type inference logic in `ProfilingTypeSet`, and individual summary algorithms. For details, see [Unit Tests](#8.1).

#### [Issue Regression Tests](#8.2)
Documents the extensive collection of tests located in `tests/issues/`. These tests ensure that once a bug is fixed (e.g., issue 545 regarding correlation edge cases), it remains fixed in future releases. For details, see [Issue Regression Tests](#8.2).

#### [Spark Backend Tests](#8.3)
Focuses on the distributed computing implementation. This includes validating that `spark_pearson_compute` and `spark_spearman_compute` yield results consistent with the Pandas implementation. For details, see [Spark Backend Tests](#8.3).

---
**Sources:**
- [.github/workflows/tests.yml:14-182]()
- [Makefile:1-61]()
- [tests/conftest.py:1-130]()
- [tests/backends/spark_backend/test_correlations_spark.py:52-87]()

---

