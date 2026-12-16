<!-- source: DeepWiki mcp.deepwiki.com · repo Qiskit/qiskit · page 9 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/ctests.yml](.github/workflows/ctests.yml)
- [.github/workflows/docs_deploy.yml](.github/workflows/docs_deploy.yml)
- [.github/workflows/image-tests.yml](.github/workflows/image-tests.yml)
- [.github/workflows/miri.yml](.github/workflows/miri.yml)
- [.github/workflows/qpy.yml](.github/workflows/qpy.yml)
- [.github/workflows/randomized_tests.yml](.github/workflows/randomized_tests.yml)
- [.github/workflows/rust-tests.yml](.github/workflows/rust-tests.yml)
- [.github/workflows/slow.yml](.github/workflows/slow.yml)
- [.github/workflows/test-linux.yml](.github/workflows/test-linux.yml)
- [.github/workflows/test-mac.yml](.github/workflows/test-mac.yml)
- [.github/workflows/test-windows.yml](.github/workflows/test-windows.yml)
- [.github/workflows/wheels-build.yml](.github/workflows/wheels-build.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [tox.ini](tox.ini)

</details>



This page provides an overview of the development workflows, build system, and contribution processes for Qiskit. It covers the multi-language build infrastructure, testing strategies, and the tools needed to develop and contribute to the project.

For specific topics, see:
- Build system configuration and dependency management: [Build System and Dependencies](#9.1)
- Testing infrastructure across Python, Rust, and C: [Testing Infrastructure](#9.2)
- Documentation generation and release notes: [Documentation and Release Management](#9.3)
- Contributing guidelines and code standards: [Contributing Guide](#9.4)

## Development Environment Overview

Qiskit development requires a multi-language environment supporting Python, Rust, and C. The project uses a hybrid architecture where Python provides the user-facing API while Rust implements performance-critical components. The build system orchestrates compilation across these languages to produce a single Python package with native extensions.

### Language Requirements

| Language | Minimum Version | Purpose |
|----------|----------------|---------|
| Python | 3.10 | User API and build orchestration [pyproject.toml:14]() |
| Rust | 1.87 | Performance-critical implementations [README.md:8]() |
| C compiler | Platform-dependent | C API library compilation [README.md:43]() |

The Rust toolchain is automatically managed via `rust-toolchain.toml` when using `rustup`. For Windows development, Visual C++ build tools are required for Rust to link against system libraries [CONTRIBUTING.md:138-141]().

### Virtual Environment Setup

Development uses isolated virtual environments to avoid system-wide package conflicts [CONTRIBUTING.md:61-64](). Two approaches are supported:

**Python venv**:
```bash
python3 -m venv ~/.venvs/qiskit-dev
source ~/.venvs/qiskit-dev/bin/activate
pip install -U pip
pip install -e .
```
[CONTRIBUTING.md:78-100]()

**Conda environment**:
```bash
conda create -y -n QiskitDevenv python=3
conda activate QiskitDevenv
pip install -e .
```
[CONTRIBUTING.md:118-124]()

Editable installs (`pip install -e .`) enable rapid development but require manual recompilation of Rust components after changes [CONTRIBUTING.md:149-150]().

## Build System Architecture

The build system integrates Python packaging tools with Rust's Cargo build system to produce the `qiskit._accelerate` extension module and optional C API library.

### Build System Components

```mermaid
graph TB
    subgraph "Build Configuration"
        pyproject["pyproject.toml<br/>PEP 517 metadata<br/>setuptools-rust config"]
        setup["setup.py<br/>setuptools-rust<br/>RustExtension config"]
        cargo["Cargo.toml<br/>workspace definition"]
        makefile["Makefile<br/>developer shortcuts"]
    end
    
    subgraph "Build Process"
        pip["pip install"]
        setuptools["setuptools-rust"]
        cargobuild["cargo rustc"]
        so["qiskit._accelerate.so"]
    end
    
    subgraph "Outputs"
        wheel["Python wheel<br/>platform-specific"]
        clib["libqiskit.so<br/>C API library"]
        cheaders["dist/c/include/<br/>header files"]
    end
    
    pip --> setup
    setup --> setuptools
    setuptools --> cargobuild
    cargobuild --> cargo
    cargo --> so
    so --> wheel
    
    makefile --> clib
    makefile --> cheaders
    
    pyproject -.metadata.-> setup
```
Sources: [pyproject.toml:1-9](), [Makefile:131-157]()

### Build Profiles

The build system supports compilation profiles controlled by environment variables. The `rust` tox environment specifically uses a `debug` profile to speed up linking during development [tox.ini:43-46]().

To manually recompile Rust components in an editable install:
```bash
python setup.py build_rust --inplace --release
```
[CONTRIBUTING.md:154-155]()

### Build Environment Variables

| Variable | Values | Effect |
|----------|--------|--------|
| `QISKIT_BUILD_PROFILE` | `release`, `debug` | Sets build optimization level [tox.ini:45]() |
| `QISKIT_BUILD_WITH_MIMALLOC` | `1` | Enables mimalloc allocator [Makefile:17-19]() |
| `QISKIT_NO_CACHE_GATES` | `1` | Disables Python gate object caching [CONTRIBUTING.md:162]() |

Sources: [Makefile:17-19](), [tox.ini:43-46](), [CONTRIBUTING.md:162]()

## Development Workflow Tools

### Makefile Targets

The `Makefile` provides convenient shortcuts for common development tasks:

| Target | Command | Purpose |
|--------|---------|---------|
| `make lint` | `ruff check` | Full code quality checks [Makefile:34-39]() |
| `make style` | `black --check` | Check code formatting [Makefile:41-42]() |
| `make black` | `black` | Apply code formatting [Makefile:44-45]() |
| `make test` | `unittest discover` | Run Python tests [Makefile:49-53]() |
| `make c` | `make cheader clib` | Build C library and headers [Makefile:155-156]() |
| `make ctest` | `cmake` + `ctest` | Run C API tests [Makefile:160-172]() |

Sources: [Makefile:34-172]()

### Tox Environments

The `tox.ini` configuration defines isolated test environments:

| Environment | Purpose |
|-------------|---------|
| `py310` - `py313` | Run Python tests via `stestr` [tox.ini:3]() |
| `rust` | Run Rust tests via `cargo` [tox.ini:33-37]() |
| `lint` | Run all style and lint checks [tox.ini:47-64]() |
| `docs` | Build documentation via `sphinx` and `doxygen` [tox.ini:85-99]() |

Sources: [tox.ini:1-109]()

### Code Style Tools

Qiskit enforces consistent code style across languages:

| Tool | Language | Purpose |
|------|----------|---------|
| `black` | Python | Code formatting [tox.ini:54]() |
| `ruff` | Python | Linting [tox.ini:56]() |
| `cargo fmt` | Rust | Code formatting [tox.ini:55]() |
| `cargo clippy` | Rust | Linting [tox.ini:57]() |
| `reno` | YAML | Release note linting [tox.ini:64]() |

Sources: [tox.ini:54-64]()

## Testing Infrastructure

Qiskit employs a three-tier testing strategy covering Python, Rust, and C components.

### Testing Workflow

```mermaid
graph TB
    subgraph "Python Tests"
        stestr["stestr<br/>Parallel runner"]
        unittest["unittest<br/>Standard library"]
        pytest["pytest<br/>Alternative runner"]
    end
    
    subgraph "Rust Tests"
        cargotest["cargo test<br/>Unit & Doc tests"]
    end
    
    subgraph "C API Tests"
        cmake["CMake build"]
        ctest["ctest runner"]
    end
    
    subgraph "Specialized Tests"
        randomized["Randomized tests"]
        slow["Nightly slow tests"]
    end
    
    stestr --> py_code["qiskit/"]
    cargotest --> rust_code["crates/"]
    ctest --> capi["crates/cext/"]
```
Sources: [tox.ini:31](), [tox.ini:37](), [Makefile:172](), [Makefile:60](), [Makefile:64]()

### Test Execution Commands

**Python tests**:
```bash
stestr run                    # standard CI execution [tox.ini:31]
make test                     # local unittest discovery [Makefile:53]
make pytest                   # local pytest execution [Makefile:60]
```

**Rust tests**:
```bash
python tools/run_cargo_test.py  # tox wrapper [tox.ini:37]
cargo test                      # direct execution
```

**C API tests**:
```bash
make ctest                    # full build and test [Makefile:160]
```

## Documentation Building

Documentation is generated using Sphinx for Python and Doxygen for C API documentation.

### Documentation Build Process

```mermaid
graph TB
    subgraph "Source"
        py["Python Docstrings"]
        rst["reStructuredText"]
        h["C Headers"]
    end
    
    subgraph "Process"
        doxygen["Doxygen"]
        cheader["make cheader"]
        sphinx["sphinx-build"]
    end
    
    subgraph "Output"
        html["HTML Docs"]
    end
    
    h --> doxygen
    py --> sphinx
    rst --> sphinx
    cheader --> h
    doxygen --> sphinx
    sphinx --> html
```
Sources: [tox.ini:97-99]()

### Building Documentation Locally

```bash
tox -e docs
```
This command runs `make cheader`, `doxygen`, and `sphinx-build` [tox.ini:97-99]().

## Release Notes Management

Qiskit uses `reno` for git-based release note management. Release notes are written as YAML files and integrated into the Sphinx documentation [CONTRIBUTING.md:19-20]().

### Creating Release Notes
Release notes should be added for any user-facing changes [CONTRIBUTING.md:294-392]().
```bash
reno new <slug>
```
The `lint` tox environment includes a check for stray release notes [tox.ini:62]().

## Contribution Workflow

### Pull Request Checklist

Before submitting a pull request, ensure:
1. ✅ Code follows style guidelines (`make style`) [Makefile:41]()
2. ✅ Lint checks pass (`make lint`) [Makefile:34]()
3. ✅ Tests pass (`stestr run`) [Makefile:67]()
4. ✅ Release note is included if applicable [CONTRIBUTING.md:20]()

### Dependency Management

Dependencies are managed via `pyproject.toml` for Python [pyproject.toml:3-8]() and `Cargo.toml` for Rust. Optional dependencies for visualization and other features are defined in `pyproject.toml` [pyproject.toml:55-80]().

Sources: [pyproject.toml:3-80](), [CONTRIBUTING.md:695-788]()

---

