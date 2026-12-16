<!-- source: DeepWiki mcp.deepwiki.com · repo mwaskom/seaborn · page 8 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [Makefile](Makefile)
- [ci/deps_pinned.txt](ci/deps_pinned.txt)
- [pyproject.toml](pyproject.toml)
- [seaborn/_stats/regression.py](seaborn/_stats/regression.py)
- [tests/_stats/test_regression.py](tests/_stats/test_regression.py)

</details>



This page documents the development, testing, and CI/CD systems for the Seaborn codebase. It describes how to set up a development environment, run and organize tests, use code quality tools, and understand the continuous integration pipeline.

For information about documentation generation, see [Documentation System](#9).

## Development Environment Setup

To contribute to Seaborn, set up a local development environment with all required dependencies. Seaborn uses `flit` as its build backend and manages dependencies in `pyproject.toml`.

**Development Setup Process**

```mermaid
flowchart TD
    A["CloneRepository [git clone https://github.com/mwaskom/seaborn.git]"]
    B["InstallDevDependencies [pip install -e '.[dev,stats]']"]
    C["PreCommitInstall [pre-commit install (optional)]"]
    D["ReadyForDevelopment"]

    A --> B --> C --> D
```

**Dependency Groups in `pyproject.toml`**

| Dependency Group | Purpose | Example Packages |
|------------------|---------|------------------|
| Core             | Required for basic use | numpy, pandas, matplotlib |
| Stats            | Statistical features   | scipy, statsmodels        |
| Dev              | Development/testing    | pytest, flake8, mypy, pre-commit, flit |
| Docs             | Documentation build    | sphinx, numpydoc, nbconvert |

Sources: [pyproject.toml:26-57]()

<!-- Section merged into the table above for clarity. -->

## Testing Framework

Seaborn uses `pytest` as its primary testing framework, with plugins for code coverage (`pytest-cov`) and parallel execution (`pytest-xdist`). Tests are organized to mirror the source code structure.

**Test Directory Structure**

```mermaid
flowchart TD
    subgraph "TestOrganization"
        Tests["tests/"]
        CoreTests["tests/_core/"]
        StatsTests["tests/_stats/"]
        MarksTests["tests/_marks/"]
        TestFiles["test_*.py"]
        Fixtures["conftest.py"]
    end

    Tests --> CoreTests
    Tests --> StatsTests
    Tests --> MarksTests
    CoreTests --> TestFiles
    StatsTests --> TestFiles
    MarksTests --> TestFiles
    Tests --> Fixtures
```

Sources: [tests/_stats/test_regression.py:1-62]()

### Test Structure

Test files use pytest's class-based and function-based organization. Test classes are named with a `Test` prefix and group related tests for a code entity.

**Example: Test Class for `PolyFit`**

- Uses fixtures for test data setup
- Uses assertion helpers from NumPy and Pandas
- Groups related tests in a class

```mermaid
classDiagram
    class "TestPolyFit" {
        +df() pytest.fixture
        +test_no_grouper()
        +test_one_grouper()
        +test_missing_data()
    }
    class "assert_array_equal"
    class "assert_frame_equal"
    "TestPolyFit" --> "assert_array_equal" : uses
    "TestPolyFit" --> "assert_frame_equal" : uses
```

Sources: [tests/_stats/test_regression.py:13-62]()

### Running Tests

Tests are run using the Makefile, which provides shortcuts for common development tasks.

| Makefile Target | Command Executed | Description |
|-----------------|------------------|-------------|
| test            | `pytest -n auto --cov=seaborn --cov=tests --cov-config=setup.cfg tests` | Run all tests with coverage and parallel execution |
| lint            | `flake8 seaborn/ tests/` | Run flake8 on source and test code |
| typecheck       | `mypy --follow-imports=skip seaborn/_core seaborn/_marks seaborn/_stats` | Run mypy on core modules |

To run all tests with coverage:

```bash
make test
```

Sources: [Makefile:3-10]()

## Continuous Integration (CI) Pipeline

Seaborn uses GitHub Actions for CI/CD. The pipeline is triggered on pushes to `master` and `v0.*` branches, pull requests to `master`, and on a schedule.

**CI Workflow Overview**

```mermaid
flowchart TD
    PR["PullRequestOrPush"]
    Build["build-docs (job in .github/workflows/ci.yaml)"]
    Tests["run-tests (job in .github/workflows/ci.yaml)"]
    Lint["lint (job in .github/workflows/ci.yaml)"]
    Coverage["UploadCoverage (codecov-action)"]

    PR --> Build
    PR --> Tests
    PR --> Lint
    Tests --> Coverage
```

Sources: [.github/workflows/ci.yaml:1-20]()

### CI Jobs and Code Entities

The CI pipeline consists of three main jobs, each mapped to specific code entities and scripts:

```mermaid
flowchart TD
    subgraph "CIJobs"
        BuildDocs["build-docs (job)"]
        RunTests["run-tests (job)"]
        Lint["lint (job)"]
    end

    BuildDocs -->|uses| "Makefile:doc targets"
    BuildDocs -->|installs| "pyproject.toml:[docs]"
    BuildDocs -->|caches| "seaborn-data"
    RunTests -->|runs| "make test"
    RunTests -->|installs| "pyproject.toml:[dev,stats]"
    RunTests -->|uses| "ci/deps_pinned.txt"
    RunTests -->|uploads| "codecov-action"
    Lint -->|runs| "make lint"
    Lint -->|runs| "make typecheck"
    Lint -->|uses| "flake8"
    Lint -->|uses| "mypy"
```

- **build-docs**: Installs documentation dependencies, caches datasets, builds notebooks and HTML docs.
- **run-tests**: Runs the test suite across a matrix of Python versions and dependency sets, uploads coverage.
- **lint**: Runs flake8 and mypy for code style and type checking.

Sources: [.github/workflows/ci.yaml:22-115](), [Makefile:3-10](), [pyproject.toml:37-57](), [ci/deps_pinned.txt:1-7]()

### Test Matrix

The `run-tests` job uses a matrix to test across multiple Python versions, installation types, and dependency sets.

**Test Matrix Structure**

```mermaid
flowchart TD
    subgraph "TestMatrix"
        P38["Python3.8"]
        P39["Python3.9"]
        P310["Python3.10"]
        P311["Python3.11"]
        P312["Python3.12"]
        Full["InstallType:full"]
        Light["InstallType:light"]
        Latest["Deps:latest"]
        Pinned["Deps:pinned"]
    end

    P38 --> Full --> Latest
    P38 --> Full --> Pinned
    P39 --> Full --> Latest
    P310 --> Full --> Latest
    P311 --> Full --> Latest
    P311 --> Light --> Latest
    P312 --> Full --> Latest
```

- Python versions: 3.8, 3.9, 3.10, 3.11, 3.12
- Install types: full (with stats), light (core only)
- Dependencies: latest, pinned (minimum versions in `ci/deps_pinned.txt`)

Sources: [.github/workflows/ci.yaml:56-71](), [ci/deps_pinned.txt:1-7]()

## Code Quality Tools

Seaborn enforces code quality using linting and type checking.

| Tool    | Makefile Target | Command | Scope |
|---------|----------------|---------|-------|
| Flake8  | lint           | `make lint` | `seaborn/`, `tests/` |
| Mypy    | typecheck      | `make typecheck` | `seaborn/_core`, `seaborn/_marks`, `seaborn/_stats` |

- Flake8 checks code style and potential errors.
- Mypy performs static type checking on core modules.

Sources: [Makefile:6-10]()

## Development Workflow

The standard workflow for contributing to Seaborn is as follows:

```mermaid
flowchart TD
    Fork["ForkRepository"]
    Branch["CreateFeatureBranch"]
    Develop["ImplementFeatureOrFix"]
    Test["make test"]
    Lint["make lint"]
    TypeCheck["make typecheck"]
    PR["SubmitPullRequest"]
    CI["CIChecks"]
    Review["CodeReview"]
    Merge["MergeToMaster"]

    Fork --> Branch --> Develop
    Develop --> Test
    Develop --> Lint
    Develop --> TypeCheck
    Test --> PR
    Lint --> PR
    TypeCheck --> PR
    PR --> CI --> Review --> Merge
```

Sources: [Makefile:3-10](), [.github/workflows/ci.yaml:3-7]()

## Dataset Handling in CI and Tests

Seaborn's tests and documentation builds require example datasets. To avoid race conditions during parallel execution, datasets are cached before running tests or building docs.

- The CI pipeline clones the `seaborn-data` repository and sets the `SEABORN_DATA` environment variable.
- This ensures all jobs have access to required datasets.

Sources: [.github/workflows/ci.yaml:18,42-45]()

## Test Architecture Patterns

Seaborn's tests use the following patterns:

- Fixtures for test data setup
- Assertion helpers from NumPy and Pandas
- Parametrized tests for multiple scenarios
- Grouping related tests in classes

**Test Class and Helper Relationships**

```mermaid
classDiagram
    class "TestPolyFit" {
        +df() fixture
        +test_no_grouper()
        +test_one_grouper()
        +test_missing_data()
    }
    class "assert_array_equal"
    class "assert_array_almost_equal"
    class "assert_frame_equal"
    "TestPolyFit" --> "assert_array_equal" : uses
    "TestPolyFit" --> "assert_array_almost_equal" : uses
    "TestPolyFit" --> "assert_frame_equal" : uses
```

Sources: [tests/_stats/test_regression.py:13-62]()

## Summary

Seaborn's development and testing infrastructure includes:

1. A comprehensive test suite using pytest
2. CI/CD automation via GitHub Actions
3. Code quality tools including linting and type checking
4. Testing across multiple Python versions and dependency configurations
5. Tools for generating coverage reports

This infrastructure helps maintain the library's quality and ensures compatibility across environments.

---

