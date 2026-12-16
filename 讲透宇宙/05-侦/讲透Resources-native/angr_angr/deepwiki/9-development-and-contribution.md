<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · page 9 Development and Contribution · fetched 2026-11-16 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/nightly-ci.yml](.github/workflows/nightly-ci.yml)
- [angr/__init__.py](angr/__init__.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document provides an overview of angr's development infrastructure and contribution guidelines for developers who want to extend or improve the framework. It covers the repository structure, development environment setup, core architectural patterns, and the contribution workflow.

For detailed information about specific aspects of development:
- Build system and native library compilation: see [Build System Architecture](#9.1)
- Testing infrastructure and test organization: see [Testing Infrastructure](#9.2)
- Code quality tools and standards: see [Code Quality and Standards](#9.3)
- Documentation site generation: see [Documentation Site](#9.4)

## Repository Structure

The angr repository follows a modular organization with Python code, native extensions, tests, and configuration files.

```mermaid
graph TB
    Root["angr/ repository root"]

    subgraph "Python Package"
        AngrPkg["angr/"]
        Init["__init__.py<br/>Package entry point"]
        Analyses["analyses/"]
        StatePlugins["state_plugins/"]
        Procedures["procedures/"]
        Knowledge["knowledge_plugins/"]
        ExplTech["exploration_techniques/"]
        Engines["engines/"]
        SimTypes["sim_type/"]
        Misc["misc/"]
        RustPkg["rust/<br/>Python bindings for Rust"]
        Protos["protos/<br/>Protobuf definitions"]
    end

    subgraph "Native Components"
        Native["native/"]
        Rustylib["angr/<br/>Rust code (rustylib)"]
        Unicornlib["unicornlib/<br/>C/C++ code (unicornlib)"]
    end

    subgraph "Development Infrastructure"
        Tests["tests/"]
        Docs["docs/"]
        PyProject["pyproject.toml<br/>Build config"]
        SetupPy["setup.py<br/>Native build logic"]
        PreCommit[".pre-commit-config.yaml<br/>Code quality"]
        CIWorkflows[".github/workflows/<br/>CI/CD pipelines"]
    end

    Root --> AngrPkg
    Root --> Native
    Root --> Tests
    Root --> Docs
    Root --> PyProject
    Root --> SetupPy
    Root --> PreCommit
    Root --> CIWorkflows

    AngrPkg --> Init
    AngrPkg --> Analyses
    AngrPkg --> StatePlugins
    AngrPkg --> Procedures
    AngrPkg --> Knowledge
    AngrPkg --> ExplTech
    AngrPkg --> Engines
    AngrPkg --> SimTypes
    AngrPkg --> Misc
    AngrPkg --> RustPkg
    AngrPkg --> Protos

    Native --> Rustylib
    Native --> Unicornlib
```

Sources: [angr/__init__.py:1-41](), [pyproject.toml:1-14](), [setup.py:1-164]()

### Key Directories

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `angr/` | Main Python package | `project.py`, `sim_state.py`, `__init__.py` |
| `angr/analyses/` | Analysis implementations | `analysis.py`, `cfg/`, `decompiler/` |
| `angr/misc/` | Utilities and internal tools | `loggers.py`, `bug_report.py` |
| `angr/protos/` | Protobuf definitions and generated Python code | `angr.proto`, `angr_pb2.py` |
| `angr/rust/` | Python bindings for Rust components | `analyses.py`, `knowledge_plugins.py` |
| `native/angr/` | Rust source code for `rustylib` | `Cargo.toml`, `src/` |
| `native/unicornlib/` | C/C++ source code for `unicornlib` | `Makefile`, `unicornlib.c` |
| `tests/` | Test suite | `sim/`, `analyses/`, `common.py` |
| `docs/` | Sphinx documentation source | `conf.py`, `index.rst` |

Sources: [angr/__init__.py:49-55](), [angr/__init__.py:204-205](), [pyproject.toml:108-109](), [pyproject.toml:138-141]()

## Development Environment Setup

### Prerequisites

angr requires Python 3.12 or later. Native builds require `setuptools-rust` for Rust components and a C compiler (make/nmake) for the `unicornlib` wrapper. `grpcio-tools` is also required for protobuf generation.

Sources: [pyproject.toml:7-13](), [pyproject.toml:28](), [setup.py:19-24]()

### Installation for Development

The project uses `uv` for dependency management and environment synchronization.

```bash
# Clone the repository
git clone https://github.com/angr/angr.git
cd angr

# Install with development dependencies using uv
uv sync --all-groups
```

Sources: [pyproject.toml:123-124](), [.github/workflows/ci.yml:40]()

## Build System Architecture

angr includes native components that require compilation during installation.

### Building Native Components

The build process is managed via `setup.py` and `setuptools_rust`.

1.  **Protobuf Generation**: The `build_protos` function in `setup.py` invokes `grpc_tools.protoc` to generate Python modules (`*_pb2.py`, `*_pb2.pyi`) from `.proto` files in `angr/protos/`. This ensures that the Python protobuf bindings are up-to-date.
2.  **Unicorn Wrapper (`unicornlib`)**: The `build_unicornlib` function compiles the C/C++ code in `native/unicornlib`. It requires `pyvex` to be installed first to locate necessary headers and links against `libpyvex`. The resulting shared library (`unicornlib.so`, `.dylib`, or `.dll`) is copied into the `angr/` package directory.
3.  **Rust Components (`rustylib`)**: The `setuptools-rust` extension handles the compilation of the Rust crate located at `native/angr/Cargo.toml`. The `build_rust` command ensures that `z3-solver` is installed and configures the Rust build to link against the vendored Z3 library from the `z3-solver` Python package. The compiled Rust library is exposed as `angr.rustylib`.

```mermaid
graph TD
    A[Python `setup.py`] --> B{Build Command}
    B -- "build" --> C[Call `build_protos()`]
    C --> D[Run `grpc_tools.protoc`]
    D --> E[Generate `angr/protos/*_pb2.py`]

    B -- "build" --> F[Call `build_unicornlib()`]
    F --> G[Check `pyvex` installation]
    G --> H[Locate `pyvex` headers/libs]
    H --> I[Invoke `make`/`nmake` in `native/unicornlib`]
    I --> J[Compile `unicornlib` C/C++ code]
    J --> K[Copy `unicornlib.so/dll/dylib` to `angr/`]

    B -- "build_rust" --> L[Call `configure_z3()`]
    L --> M[Locate `z3-solver` library]
    M --> N[Set `Z3_LIBRARY_PATH_OVERRIDE`]
    N --> O[Invoke `setuptools_rust` build]
    O --> P[Compile `native/angr/Cargo.toml` (rustylib)]
    P --> Q[Generate `angr.rustylib` Python extension]

    E & K & Q --> R[angr Python package]
```

Sources: [pyproject.toml:10-11](), [pyproject.toml:114-117](), [setup.py:27-64](), [setup.py:66-90](), [setup.py:92-99](), [setup.py:111-114]()

For more details, see [Build System Architecture](#9.1).

## Testing Infrastructure

angr uses `pytest` for its test suite, with heavy emphasis on parallelization and coverage collection in CI.

### Test Execution Patterns

Tests are often run using `pytest-xdist` (`-n auto`) and `pytest-split` to distribute load across multiple runners in GitHub Actions. Coverage is collected for both Python and Rust code.

```mermaid
graph TD
    A[GitHub Actions Workflow] --> B{Test Job}
    B --> C[Download Environment & Binaries]
    C --> D[Activate Python Virtual Environment]
    D --> E[Run `pytest` command]
    E -- "Arguments" --> F["-n auto --splits N --group X"]
    E -- "Arguments" --> G["--cov=angr --cov-report=xml"]
    E -- "Arguments" --> H["--store-durations"]
    E --> I[Generate `coverage.xml` (Python)]
    E --> J[Generate `junit.xml`]
    E --> K[Run `gcovr` for native C/C++ coverage]
    K --> L[Generate `coverage-native.xml`]
    B --> M[Run `cargo test` for Rust]
    M --> N[Run `cargo llvm-cov` for Rust coverage]
    N --> O[Generate `lcov.info` (Rust)]
    O --> P[Upload Artifacts (results-X)]
    P --> Q[Report Job]
    Q --> R[Download all results-X artifacts]
    R --> S[Combine Python coverage reports]
    R --> T[Combine Rust coverage reports (`llvm-profdata`, `llvm-cov`)]
    T --> U[Upload combined coverage to Codecov]
```

Sources: [pyproject.toml:216-229](), [.github/workflows/coverage.yml:1-175]()

For more details, see [Testing Infrastructure](#9.2).

## Code Quality and Standards

### Linting and Formatting

The project uses `ruff` for linting and formatting Python code. Configuration for `ruff` is found in `pyproject.toml`. Pre-commit hooks are used to ensure code quality before commits. Rust code is checked using `clippy` and `rustfmt`.

Sources: [pyproject.toml:135-194](), [.github/workflows/ci.yml:52-53]()

### CI/CD Pipelines

angr utilizes GitHub Actions for continuous integration and deployment.

-   **CI (`.github/workflows/ci.yml`)**: Runs on every pull request and push to `master`. It performs basic installation tests across various operating systems (Linux, macOS, Windows) and Python versions, and runs `clippy` and `rustfmt` checks for Rust code.
-   **Coverage (`.github/workflows/coverage.yml`)**: Collects detailed test coverage for both Python and Rust components, uploading the results to Codecov. It uses `pytest` for Python and `cargo llvm-cov` for Rust.
-   **Nightly CI (`.github/workflows/nightly-ci.yml`)**: Runs more intensive and time-consuming tests, including full test suites on Windows and macOS, on a scheduled basis.
-   **Dependabot (`.github/dependabot.yml`)**: Automatically checks for and updates dependencies (GitHub Actions, Cargo, pip) on a weekly schedule.

Sources: [.github/workflows/ci.yml:1-59](), [.github/workflows/coverage.yml:1-175](), [.github/workflows/nightly-ci.yml:1-68](), [.github/dependabot.yml:1-28]()

For more details, see [Code Quality and Standards](#9.3).

## Documentation Site

The angr documentation is built using Sphinx and hosted on Read the Docs. The source files are located in the `docs/` directory.

For more details, see [Documentation Site](#9.4).

## Extension Mechanisms

### HookSet and HookedMethod

angr uses a "hooking" mechanism to allow exploration techniques to wrap or modify `SimulationManager` methods. This is implemented in `angr/misc/hookset.py`.

-   `HookSet.install_hooks(target, **hooks)`: Replaces target methods with `HookedMethod` objects. [angr/misc/hookset.py:16-31]()
-   `HookedMethod`: Manages a stack of nested hooks in its `pending` list. [angr/misc/hookset.py:69-85]()

Sources: [angr/misc/hookset.py:10-106]()

### Bug Reporting

The `bug_report()` function in `angr/misc/bug_report.py` provides a standardized way to collect environment information, including versions of sibling modules like `cle`, `pyvex`, and `claripy`.

Sources: [angr/misc/bug_report.py:111-123]()

---

