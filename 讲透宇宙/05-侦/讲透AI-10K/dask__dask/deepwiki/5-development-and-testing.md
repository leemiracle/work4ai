<!-- source: DeepWiki mcp.deepwiki.com · repo dask/dask · page 5 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/additional.yml](.github/workflows/additional.yml)
- [.github/workflows/conda.yml](.github/workflows/conda.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/test-report.yaml](.github/workflows/test-report.yaml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/upstream.yml](.github/workflows/upstream.yml)
- [codecov.yml](codecov.yml)
- [dask/tests/test_docs.py](dask/tests/test_docs.py)
- [docs/source/develop.rst](docs/source/develop.rst)
- [pixi.lock](pixi.lock)
- [pixi.toml](pixi.toml)

</details>



## Purpose and Scope

This document covers the development infrastructure, testing practices, continuous integration (CI) configuration, versioning strategy, and release management for the Dask project. Dask utilizes a modern development stack centered around `pixi` for environment management, `pytest` for testing, and `ruff` for linting.

For detailed technical explanations of specific areas, see the child pages:
- **[Testing Infrastructure](#5.1)**: Explains testing patterns (like `assert_eq`), parametrization, test organization, and how tests validate correctness across collection types.
- **[Versioning and Release Management](#5.2)**: Documents the versioning strategy (`setuptools-scm`), changelog practices, breaking change policies, and the release procedure.

For information about the build system configuration and dependency management, see **[Configuration and Build System](#1.1)**.

## Development Environment

Dask uses [pixi](https://pixi.prefix.dev/) to manage development environments and lock dependencies. This ensures that all developers and CI runners use identical environments.

### Pixi Environments and Tasks
The project defines several environments in `pixi.toml` to test against different Python versions and dependency sets [pixi.toml:182-219]().

| Environment | Purpose |
| :--- | :--- |
| `default` | Standard development environment. |
| `py310` - `py314` | Tests against specific Python versions [pixi.toml:182-213](). |
| `mindeps-*` | Tests against minimum supported versions of dependencies [pixi.toml:36-56](). |
| `nightly` | Tests against upstream development versions of NumPy, Pandas, etc [pixi.toml:220-237](). |
| `py314t` | Experimental free-threading (GIL-less) Python 3.14 support [pixi.toml:214-219](). |

Common development tasks are defined as pixi commands [docs/source/develop.rst:125-168]():
- `pixi run test`: Runs the standard test suite.
- `pixi run test-ci`: Runs tests in parallel with coverage and slow tests.
- `pixi run lint`: Executes linting checks.
- `pixi run doctest`: Validates code examples in documentation.

Sources: [pixi.toml:1-237](), [docs/source/develop.rst:104-168]()

## Testing Infrastructure Overview

Dask employs an extensive unit testing suite to ensure correctness across its various collections (Array, DataFrame, Bag).

### Test Configuration
The primary testing framework is `pytest`. Configuration is managed in `pyproject.toml`, including timeout settings and warning filters [pyproject.toml:148-194](). In CI, the timeout method is dynamically reconfigured from `thread` to `signal` for Unix platforms to ensure more reliable test termination [ .github/workflows/tests.yml:85-88]().

### CI/CD Workflows
Dask uses GitHub Actions for continuous integration.

```mermaid
graph TD
    subgraph "CI Pipeline [.github/workflows/]"
        Push["git push / PR"] --> Lint["Linting (ruff) [pre-commit.yml]"]
        Push --> Build["Conda Build [conda.yml]"]
        Push --> Tests["Test Matrix [tests.yml]"]
    end

    subgraph "Test Matrix Details"
        Tests --> PyVersions["Python 3.10 - 3.14 [tests.yml:32]"]
        Tests --> OS["Ubuntu, Windows, macOS [tests.yml:31]"]
        Tests --> Variants["mindeps, array-expr, spark [tests.yml:40-67]"]
    end

    subgraph "Scheduled Jobs"
        Daily["Daily Cron"] --> Upstream["Upstream CI [upstream.yml]"]
        Daily --> Report["Test Report [test-report.yaml]"]
    end

    Upstream --> Failure["Open Issue on Failure [upstream.yml:53-63]"]
```

Sources: [.github/workflows/tests.yml:1-108](), [.github/workflows/upstream.yml:1-63](), [.github/workflows/pre-commit.yml:1-19]()

## Code Quality and Linting

Dask maintains high code quality standards through automated linting and formatting.

### Tools and Enforcement
- **Ruff**: Acts as the primary linter and import sorter, replacing several older tools [pyproject.toml:96-136]().
- **Black**: Enforces a consistent code style.
- **Mypy**: Performs static type checking, with strict enforcement on specific modules like `dask.order` [pyproject.toml:196-217]().
- **Pre-commit**: Hooks are used to run these checks locally before every commit [.github/workflows/pre-commit.yml:18-19]().

### Documentation Testing
Documentation is treated as code. `test_docs.py` ensures that the list of pixi environments in the development guidelines matches the actual configuration in `pixi.toml` [dask/tests/test_docs.py:16-31]().

Sources: [pyproject.toml:96-217](), [dask/tests/test_docs.py:1-31](), [.github/workflows/pre-commit.yml:1-19]()

## Versioning and Release Management Overview

Dask uses a calendar-based versioning scheme (e.g., `2024.12.0`).

### Automatic Versioning
The project uses `setuptools-scm` to automatically derive version strings from Git tags [pyproject.toml:145-146](). In the development environment via pixi, a placeholder version `2099.0.0` is used to satisfy internal dependencies during builds [pixi.toml:9-11]().

### Release Process
Releases are coordinated with the `distributed` library. The CI system handles the creation of Conda packages and uploads them to the Dask channel upon successful builds on the `main` branch or when tags are pushed [.github/workflows/conda.yml:32-52]().

For a detailed breakdown of release practices, see **[Versioning and Release Management](#5.2)**.

Sources: [pyproject.toml:145-146](), [pixi.toml:9-11](), [.github/workflows/conda.yml:1-52]()

## Code Entity to System Mapping

This diagram maps specific code entities and files to the development and testing systems described above.

```mermaid
graph LR
    subgraph "Environment & Build"
        PIXI["pixi.toml"] -- "Defines" --> ENVS["Environments (py312, mindeps, etc.)"]
        PYPROJ["pyproject.toml"] -- "Configures" --> BUILD["setuptools-scm [pyproject.toml:145]"]
    end

    subgraph "Testing & Quality"
        PYPROJ -- "Rules" --> RUFF["Ruff Linter [pyproject.toml:96]"]
        PYPROJ -- "Settings" --> PYTEST["pytest [pyproject.toml:148]"]
        PRECOMMIT[".pre-commit-config.yaml"] -- "Hooks" --> RUFF
    end

    subgraph "Automation (CI)"
        TEST_YML[".github/workflows/tests.yml"] -- "Runs" --> PIXI_TASK["pixi run test-ci [tests.yml:92]"]
        UPSTREAM_YML[".github/workflows/upstream.yml"] -- "Monitors" --> NIGHTLY["Nightly Deps [upstream.yml:27]"]
    end

    ENVS --> PIXI_TASK
    PYTEST --> PIXI_TASK
```

Sources: [pixi.toml:1-237](), [pyproject.toml:1-217](), [.github/workflows/tests.yml:1-108]()

---

