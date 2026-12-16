<!-- source: DeepWiki mcp.deepwiki.com · repo pandas-dev/pandas · page 8 Development Infrastructure · fetched 2026-11-19 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cache-cleanup-daily.yml](.github/workflows/cache-cleanup-daily.yml)
- [.github/workflows/cache-cleanup.yml](.github/workflows/cache-cleanup.yml)
- [.github/workflows/code-checks.yml](.github/workflows/code-checks.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/comment-commands.yml](.github/workflows/comment-commands.yml)
- [.github/workflows/deprecation-tracking-bot.yml](.github/workflows/deprecation-tracking-bot.yml)
- [.github/workflows/docbuild-and-upload.yml](.github/workflows/docbuild-and-upload.yml)
- [.github/workflows/package-checks.yml](.github/workflows/package-checks.yml)
- [.github/workflows/stale-pr.yml](.github/workflows/stale-pr.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [ci/deps/actions-311.yaml](ci/deps/actions-311.yaml)
- [environment.yml](environment.yml)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)

</details>



## Purpose and Scope

This document provides an overview of the development infrastructure supporting the pandas codebase, including the build system, dependency management, testing framework, code quality enforcement, and CI/CD pipelines. It serves as a high-level guide to the tools and configurations that enable building, testing, and extending pandas.

For detailed information on specific areas, see the following child pages:
- **[Build System and Dependencies](#8.1)**: Details on the Meson-based build system, Cython compilation, and optional dependency management.
- **[Testing and Code Quality](#8.2)**: Deep dive into the `pytest` infrastructure, linting with `ruff`, type checking with `mypy`, and GitHub Actions workflows.
- **[Extending Pandas with Custom Types](#8.3)**: Guide for implementing `ExtensionArray` and `ExtensionDtype` subclasses.

---

## Infrastructure Architecture

The pandas development infrastructure is centered around a modern PEP 517/518 compliant configuration using `pyproject.toml` [pyproject.toml:1-15](). It integrates high-performance build tools (Meson, Cython) with rigorous quality enforcement (Ruff, Mypy, Pre-commit).

### Development Lifecycle and Tooling

```mermaid
graph TB
    subgraph "Configuration & Dependencies"
        PYPROJECT["pyproject.toml<br/>[build-system]<br/>[project.optional-dependencies]"]
        ENV_YML["environment.yml<br/>Conda/Mamba Env"]
        REQ_DEV["requirements-dev.txt<br/>Pip Dev Env"]
    end
    
    subgraph "Build System (8.1)"
        MESON["Meson Build System<br/>meson.build"]
        CYTHON["Cython<br/>*.pyx -> *.c/*.cpp"]
        VERSIONEER["Versioneer<br/>_version.py"]
        WHEELS["cibuildwheel<br/>Cross-platform Wheels"]
    end
    
    subgraph "Quality & Testing (8.2)"
        PRECOMMIT[".pre-commit-config.yaml<br/>Hooks & Linters"]
        RUFF["Ruff<br/>Linter & Formatter"]
        MYPY["Mypy & Pyright<br/>Static Typing"]
        PYTEST["Pytest<br/>_testing & conftest.py"]
        ASV["ASV<br/>Benchmarks"]
    end
    
    subgraph "CI/CD Pipelines"
        GHA[".github/workflows/<br/>unit-tests.yml<br/>code-checks.yml"]
        WHEEL_GHA["wheels.yml<br/>Build & Upload"]
    end

    PYPROJECT --> MESON
    ENV_YML --> REQ_DEV
    MESON --> CYTHON
    CYTHON --> PYTEST
    PRECOMMIT --> RUFF
    PRECOMMIT --> MYPY
    PYTEST --> GHA
    WHEELS --> WHEEL_GHA
```
**Sources:** [pyproject.toml:1-144](), [.pre-commit-config.yaml:1-200](), [environment.yml:1-82](), [.github/workflows/unit-tests.yml:1-50]()

---

## Build System and Dependency Management

Pandas uses `meson-python` as its build backend [pyproject.toml:15](). This system manages the compilation of performance-critical Cython extensions (e.g., in `pandas/_libs/`) and handles versioning via `versioneer` [pyproject.toml:149-155]().

### Core Build Requirements
The build system requires several key components to compile the C/Cython extensions:
- **Meson & Ninja**: Orchestrate the build process [pyproject.toml:5-6]().
- **Cython**: Compiles `.pyx` files to C/C++ [pyproject.toml:8]().
- **NumPy**: Required at build-time for C-API compatibility [pyproject.toml:11]().

### Optional Dependencies
Pandas categorizes its vast ecosystem of integrations into "extras" in `pyproject.toml`. These allow users to install only what they need (e.g., `pip install "pandas[parquet,excel]"`).

| Group | Key Packages | Purpose |
|:---|:---|:---|
| `performance` | `bottleneck`, `numba`, `numexpr` | High-speed computation [pyproject.toml:87]() |
| `excel` | `openpyxl`, `xlrd`, `pyxlsb`, `calamine` | Excel file I/O [pyproject.toml:92]() |
| `parquet` | `pyarrow` | Columnar storage [pyproject.toml:93]() |
| `sql-other` | `SQLAlchemy`, `adbc-driver-sqlite` | Database connectivity [pyproject.toml:100]() |
| `test` | `pytest`, `hypothesis`, `pytest-xdist` | Internal testing suite [pyproject.toml:85]() |

For details on the build process and how optional dependencies are guarded at runtime, see **[Build System and Dependencies](#8.1)**.

**Sources:** [pyproject.toml:1-144](), [environment.yml:9-14]()

---

## Testing and Code Quality

Pandas maintains a rigorous testing and linting regime enforced through GitHub Actions and local pre-commit hooks.

### Testing Framework
The primary testing tool is `pytest` [pyproject.toml:85](). The suite is partitioned using markers to manage execution time and environment requirements:
- **Markers**: `slow`, `network`, `db`, `single_cpu`, and `clipboard` [pyproject.toml:167-168]().
- **CI Matrices**: Tests run across Ubuntu (x86 and ARM), Windows, macOS, and Pyodide [.github/workflows/unit-tests.yml:23-112]().
- **Benchmarks**: Performance regressions are tracked using `asv` (Airspeed Velocity) [environment.yml:72](), [.github/workflows/code-checks.yml:85-117]().

### Code Quality Tools
- **Ruff**: Handles both linting and formatting, replacing several older tools [pyproject.toml:200-262](), [.pre-commit-config.yaml:21-35]().
- **Mypy & Pyright**: Perform static type analysis [pyproject.toml:652-876](), [.pre-commit-config.yaml:113-139]().
- **Pre-commit**: Orchestrates these checks locally before every commit [.pre-commit-config.yaml:1-20]().

For details on writing tests, using the `_testing` module, and CI configurations, see **[Testing and Code Quality](#8.2)**.

**Sources:** [.github/workflows/unit-tests.yml:1-183](), [.pre-commit-config.yaml:21-149](), [pyproject.toml:160-171]()

---

## Extending Pandas

Pandas provides a formal infrastructure for third-party libraries to extend its functionality without modifying the core codebase.

### Extension Points
1. **Custom Types**: By subclassing `ExtensionDtype` and `ExtensionArray`, developers can create new data types (e.g., Cyber IP addresses, Geometry shapes) that behave like native pandas types.
2. **Plotting Backends**: Libraries like `hvplot` or `plotly` can register as backends via entry points [pyproject.toml:81-82]().
3. **Interchange Protocol**: Support for the `DataFrame` Interchange Protocol allows zero-copy data exchange between different DataFrame libraries.

For a guide on implementing these interfaces, see **[Extending Pandas with Custom Types](#8.3)**.

**Sources:** [pyproject.toml:81-82](), [.pre-commit-config.yaml:150-155]()

---

## CI/CD Pipeline Flow

The following diagram maps the CI/CD lifecycle from a Pull Request to a released Wheel.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GHA as GitHub Actions
    participant CIBW as cibuildwheel
    participant PyPI as PyPI/Anaconda

    Dev->>GHA: Submit PR
    activate GHA
    GHA->>GHA: Run Code Checks (Ruff, Mypy)
    GHA->>GHA: Run Unit Tests (Pytest)
    GHA->>GHA: Run Doc Build
    GHA-->>Dev: Feedback / Status
    deactivate GHA

    Note over GHA: On Merge to Main or Release Tag
    
    GHA->>CIBW: Trigger Wheel Build
    activate CIBW
    CIBW->>CIBW: Compile Cython (Meson)
    CIBW->>CIBW: Bundle Shared Libs (delvewheel/auditwheel)
    CIBW->>GHA: Upload Artifacts
    deactivate CIBW
    
    GHA->>PyPI: Publish sdist & wheels
```
**Sources:** [.github/workflows/wheels.yml:1-180](), [.github/workflows/unit-tests.yml:1-100](), [.github/workflows/code-checks.yml:1-84]()

---

