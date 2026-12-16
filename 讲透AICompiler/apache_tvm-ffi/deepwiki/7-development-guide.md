<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm-ffi · page 7 Development Guide · fetched 2026-11-17 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/detect-env-vars/action.yml](.github/actions/detect-env-vars/action.yml)
- [.github/actions/detect-skip-ci/action.yaml](.github/actions/detect-skip-ci/action.yaml)
- [.github/workflows/ci_mainline_only.yml](.github/workflows/ci_mainline_only.yml)
- [.github/workflows/ci_test.yml](.github/workflows/ci_test.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/Utils/Library.cmake](cmake/Utils/Library.cmake)
- [docs/conf.py](docs/conf.py)
- [docs/dev/ci_cd.rst](docs/dev/ci_cd.rst)
- [docs/guides/dataclass_reflection.rst](docs/guides/dataclass_reflection.rst)
- [docs/guides/export_func_cls.rst](docs/guides/export_func_cls.rst)
- [docs/index.rst](docs/index.rst)
- [include/tvm/ffi/tvm_ffi.h](include/tvm/ffi/tvm_ffi.h)
- [src/ffi/testing/testing.cc](src/ffi/testing/testing.cc)
- [tests/lint/check_version.py](tests/lint/check_version.py)

</details>



This guide is for developers who want to contribute to TVM-FFI itself. It covers setting up a development environment, understanding the build system, running tests, and the contribution workflow.

**Scope**: This page provides an overview of the development infrastructure. For detailed information on specific topics:
- Build system architecture: see [Build System Architecture](#7.1)
- Testing infrastructure and CI: see [Testing & CI](#7.2)
- Documentation generation: see [Documentation System](#7.3)

For information on using TVM-FFI in your projects, see [Getting Started](#2).

## Development Environment Setup

### Prerequisites

**Required Tools:**
- CMake >= 3.18 [CMakeLists.txt:18]()
- C++17 compatible compiler (GCC, Clang, or MSVC) [CMakeLists.txt:20]()
- Python >= 3.8 [.github/workflows/ci_test.yml:134]()
- Git with submodules support

**Optional Tools:**
- Ninja (recommended for faster builds)
- Docker (for reproducible builds)
- Doxygen (for C++ documentation) [docs/conf.py:119]()

### Initial Setup

```bash
# Clone with submodules
git clone --recursive https://github.com/apache/tvm-ffi
cd tvm-ffi

# Install development dependencies using uv (recommended)
uv sync --group dev --no-install-project
```

The environment uses `uv` for dependency management and environment synchronization [.github/workflows/ci_test.yml:74-77]().

**Sources:** [CMakeLists.txt:18-20](), [.github/workflows/ci_test.yml:74-77](), [.github/workflows/ci_test.yml:134]()

## Code Organization

The repository follows a clear separation between C++ core implementation, Cython bindings, and Python API:

### System Component Map
Title: Bridging File Structure to System Components
```mermaid
graph TB
    subgraph "Native Core [src/ffi/]"
        CoreSrc["object.cc, function.cc<br/>tensor.cc, dtype.cc"]
        ExtraSrc["extra/module.cc, serialization.cc<br/>extra/env_context.cc"]
        TestingSrc["testing/testing.cc<br/>Test utilities"]
    end
    
    subgraph "Public Headers [include/tvm/ffi/]"
        CHeaders["c_api.h, object.h, tensor.h<br/>function.h, tvm_ffi.h"]
    end
    
    subgraph "Python Layer [python/tvm_ffi/]"
        PyAPI["device.py, dtype.py<br/>registry.py"]
        DataClasses["dataclasses/_utils.py<br/>field.py"]
        CythonDir["cython/*.pxi files<br/>Bridge layer"]
    end
    
    subgraph "Build & CI"
        CMake["CMakeLists.txt<br/>Main build configuration"]
        Workflows[".github/workflows/ci_test.yml<br/>CI pipelines"]
    end

    CMake -- "Compiles" --> CoreSrc
    CMake -- "Includes" --> CHeaders
    CoreSrc -- "Implements" --> CHeaders
    CythonDir -- "Wraps" --> CHeaders
    PyAPI -- "Exposes" --> CythonDir
    DataClasses -- "Inspects" --> PyAPI
    Workflows -- "Triggers" --> CMake
```

**Key Directories:**

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `include/tvm/ffi/` | Public C++ headers | `c_api.h`, `object.h`, `tvm_ffi.h` [include/tvm/ffi/tvm_ffi.h:30-60]() |
| `src/ffi/` | C++ implementation | `object.cc`, `function.cc`, `tensor.cc` [CMakeLists.txt:63-73]() |
| `src/ffi/extra/` | Optional C++ features | `module.cc`, `serialization.cc`, `env_context.cc` [CMakeLists.txt:75-89]() |
| `src/ffi/testing/` | Test utilities | `testing.cc` [src/ffi/testing/testing.cc:19]() |
| `python/tvm_ffi/` | Python API | `device.py`, `dtype.py` |
| `python/tvm_ffi/dataclasses/` | Type reflection | `_utils.py`, `field.py` |
| `tests/cpp/` | C++ tests | GoogleTest suites [.github/workflows/ci_test.yml:161]() |
| `tests/python/` | Python tests | pytest suites [.github/workflows/ci_test.yml:141]() |
| `cmake/Utils/` | CMake utilities | `Library.cmake` [cmake/Utils/Library.cmake:26]() |

**Sources:** [CMakeLists.txt:63-89](), [include/tvm/ffi/tvm_ffi.h:30-60](), [src/ffi/testing/testing.cc:1-19](), [cmake/Utils/Library.cmake:26-144]()

## Build System Overview

TVM-FFI uses a two-stage build system that combines CMake for native compilation and scikit-build-core for Python packaging.

### Build Targets

The CMake build produces three main artifacts:

### Native Target Flow
Title: Build Target Dependencies and Options
```mermaid
graph LR
    subgraph "Build Targets"
        Objs["tvm_ffi_objs<br/>OBJECT library"]
        Shared["tvm_ffi_shared<br/>libtvm_ffi.so/.dll"]
        Static["tvm_ffi_static<br/>libtvm_ffi.a"]
        Testing["tvm_ffi_testing<br/>libtvm_ffi_testing.so"]
    end
    
    subgraph "Options [CMakeLists.txt]"
        BT["TVM_FFI_USE_LIBBACKTRACE"]
        EX["TVM_FFI_USE_EXTRA_CXX_API"]
        SG["TVM_FFI_BACKTRACE_ON_SEGFAULT"]
    end
    
    BT -.-> Objs
    EX -.-> Objs
    SG -.-> Objs
    
    Objs --> Shared
    Objs --> Static
    Shared --> Testing
```

**Build Target Details:**

| Target | Type | Description | Location |
|--------|------|-------------|----------|
| `tvm_ffi_objs` | OBJECT | Core implementation objects [CMakeLists.txt:94]() | Build intermediate |
| `tvm_ffi_shared` | SHARED | Main shared library exposing C API [CMakeLists.txt:99]() | `lib/libtvm_ffi.so` |
| `tvm_ffi_static` | STATIC | Static library for embedding [CMakeLists.txt:90]() | `lib/libtvm_ffi.a` |
| `tvm_ffi_testing` | SHARED | Testing utilities loaded on demand [CMakeLists.txt:167]() | `lib/libtvm_ffi_testing.so` |

**CMake Configuration Options:**

- `TVM_FFI_USE_LIBBACKTRACE`: Enable libbacktrace for detailed stack traces (default: ON) [CMakeLists.txt:22]()
- `TVM_FFI_USE_EXTRA_CXX_API`: Include extra C++ features like serialization and modules (default: ON) [CMakeLists.txt:23]()
- `TVM_FFI_BACKTRACE_ON_SEGFAULT`: Install signal handler to print backtrace on segfault (default: ON) [CMakeLists.txt:26]()

For more details on the build system, see [Build System Architecture](#7.1).

**Sources:** [CMakeLists.txt:22-26](), [CMakeLists.txt:90-110](), [CMakeLists.txt:167-172](), [cmake/Utils/Library.cmake:89-115]()

## Testing Infrastructure

TVM-FFI has three test suites that run on every commit:

### Running Tests Locally

**C++ Tests:**

```bash
# Configure with tests enabled
cmake . -B build_test -DTVM_FFI_BUILD_TESTS=ON -DCMAKE_BUILD_TYPE=Debug
# Build and run
cmake --build build_test --config Debug --target tvm_ffi_tests
ctest -V -C Debug --test-dir build_test --output-on-failure
```
Sources: [.github/workflows/ci_test.yml:160-162]()

**Python Tests:**

```bash
# Install in editable mode
uv pip install -e .
# Run pytest
uv run pytest -vvs tests/python
```
Sources: [.github/workflows/ci_test.yml:138-141]()

**Rust Tests:**

```bash
cd rust && cargo test
```
Sources: [docs/dev/ci_cd.rst:151]()

### CI/CD Pipeline

The CI system runs on GitHub Actions with a multi-platform test matrix including Ubuntu, Windows, and macOS [.github/workflows/ci_test.yml:132-136]().

**CI Jobs:**
1. **lint**: Runs `ruff`, `clang-format`, and `cython-lint` via `pre-commit` [.github/workflows/ci_test.yml:66-79]().
2. **clang-tidy**: Performs static analysis on changed C++ files [.github/workflows/ci_test.yml:80-103]().
3. **doc**: Builds documentation using Sphinx and Doxygen [.github/workflows/ci_test.yml:104-121]().
4. **test**: Executes native and Python tests across the platform matrix [.github/workflows/ci_test.yml:122-171]().

For more details on the CI infrastructure, see [Testing & CI](#7.2).

**Sources:** [.github/workflows/ci_test.yml:18-171](), [.pre-commit-config.yaml:18-129](), [docs/dev/ci_cd.rst:26-155]()

## Documentation System

TVM-FFI uses Sphinx for Python documentation and Doxygen for C++ API documentation, integrated via Breathe and Exhale [docs/conf.py:59-83]().

### Building Documentation

```bash
# Build HTML documentation
BUILD_CPP_DOCS=1 uv run --group docs sphinx-build -W --keep-going -b html docs docs/_build/html
```
Sources: [.github/workflows/ci_test.yml:120]()

**Documentation Configuration:**
- `docs/conf.py`: Primary Sphinx configuration, including `intersphinx_mapping` for Python, NumPy, and PyTorch [docs/conf.py:155-165]().
- `exhale_args`: Configures the C++ API index generation from Doxygen XML [docs/conf.py:110-119]().
- `myst_parser`: Enables Markdown support for guides [docs/conf.py:61]().

For more details on the documentation infrastructure, see [Documentation System](#7.3).

**Sources:** [docs/conf.py:17-165](), [.github/workflows/ci_test.yml:104-121]()

## Development Workflow

### Code Style and Conventions

**Pre-commit Hooks:**
The project uses `pre-commit` to enforce formatting and linting rules [.pre-commit-config.yaml:18-21]().
- **Python**: `ruff` for formatting and linting [.pre-commit-config.yaml:65-72]().
- **C/C++**: `clang-format` [.pre-commit-config.yaml:81-84]().
- **Cython**: `cython-lint` [.pre-commit-config.yaml:96-102]().
- **CMake**: `cmake-format` [.pre-commit-config.yaml:124-129]().

**Version Consistency:**
A dedicated linter `tests/lint/check_version.py` ensures that C++ macros in `c_api.h` match the project version derived from `setuptools_scm` [tests/lint/check_version.py:17-42]().

**Sources:** [.pre-commit-config.yaml:1-129](), [tests/lint/check_version.py:17-119](), [docs/dev/ci_cd.rst:26-70]()

---

