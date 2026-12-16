<!-- source: DeepWiki mcp.deepwiki.com · repo numpy/numpy · page 5 Building and Testing · fetched 2026-11-19 -->

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/compiler_sanitizers.yml](.github/workflows/compiler_sanitizers.yml)
- [.github/workflows/cygwin.yml](.github/workflows/cygwin.yml)
- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/emscripten.yml](.github/workflows/emscripten.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/linux_blas.yml](.github/workflows/linux_blas.yml)
- [.github/workflows/linux_qemu.yml](.github/workflows/linux_qemu.yml)
- [.github/workflows/linux_simd.yml](.github/workflows/linux_simd.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/mypy_primer.yml](.github/workflows/mypy_primer.yml)
- [.github/workflows/scorecards.yml](.github/workflows/scorecards.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [LICENSE.txt](LICENSE.txt)
- [doc/Makefile](doc/Makefile)
- [doc/release/upcoming_changes/README.rst](doc/release/upcoming_changes/README.rst)
- [doc/release/upcoming_changes/template.rst](doc/release/upcoming_changes/template.rst)
- [doc/source/conf.py](doc/source/conf.py)
- [numpy/_core/code_generators/genapi.py](numpy/_core/code_generators/genapi.py)
- [numpy/_core/config.h.in](numpy/_core/config.h.in)
- [numpy/_core/include/numpy/_numpyconfig.h.in](numpy/_core/include/numpy/_numpyconfig.h.in)
- [numpy/_core/meson.build](numpy/_core/meson.build)
- [numpy/_core/src/common/npy_extint128.h](numpy/_core/src/common/npy_extint128.h)
- [numpy/_core/src/common/python_xerbla.c](numpy/_core/src/common/python_xerbla.c)
- [numpy/_core/src/umath/string_fastsearch.h](numpy/_core/src/umath/string_fastsearch.h)
- [numpy/_core/tests/test_multithreading.py](numpy/_core/tests/test_multithreading.py)
- [numpy/f2py/__init__.pyi](numpy/f2py/__init__.pyi)
- [numpy/fft/__init__.pyi](numpy/fft/__init__.pyi)
- [numpy/lib/introspect.py](numpy/lib/introspect.py)
- [numpy/linalg/lapack_lite/LICENSE.txt](numpy/linalg/lapack_lite/LICENSE.txt)
- [numpy/ma/__init__.pyi](numpy/ma/__init__.pyi)
- [numpy/matrixlib/__init__.pyi](numpy/matrixlib/__init__.pyi)
- [numpy/polynomial/__init__.pyi](numpy/polynomial/__init__.pyi)
- [numpy/random/__init__.pyi](numpy/random/__init__.pyi)
- [numpy/testing/__init__.pyi](numpy/testing/__init__.pyi)
- [numpy/testing/_private/utils.py](numpy/testing/_private/utils.py)
- [numpy/testing/_private/utils.pyi](numpy/testing/_private/utils.pyi)
- [numpy/testing/tests/test_utils.py](numpy/testing/tests/test_utils.py)
- [numpy/tests/test_numpy_config.py](numpy/tests/test_numpy_config.py)
- [numpy/typing/tests/data/fail/testing.pyi](numpy/typing/tests/data/fail/testing.pyi)
- [numpy/typing/tests/data/reveal/testing.pyi](numpy/typing/tests/data/reveal/testing.pyi)
- [tools/ci/push_docs_to_repo.py](tools/ci/push_docs_to_repo.py)
- [tools/ci/test_all_newsfragments_used.py](tools/ci/test_all_newsfragments_used.py)

</details>



This page provides an overview of NumPy's development infrastructure, including its build systems, testing frameworks, and CI/CD pipelines. For detailed explanations of specific components, see [Build System](#5.1), [Testing Framework](#5.2), [CI/CD and Release Process](#5.3), and [Documentation System](#5.4).

## Build System Overview

NumPy has transitioned from a legacy `distutils`-based system to a modern **Meson** build system. Meson handles complex tasks such as compiler detection, platform-specific configurations, and the generation of optimized code for various CPU architectures.

### Build Architecture and Entity Mapping

The following diagram illustrates how high-level build concepts map to specific files and tools within the NumPy repository.

```mermaid
graph TD
    subgraph "Build_Configuration"
        M["Meson (meson.build)"]
        P["pyproject.toml"]
        C["config.h / _numpyconfig.h"]
    end

    subgraph "Code_Generation"
        TG["Tempita (.src)"]
        AG["genapi.py"]
        UG["generate_ufunc_api.py"]
    end

    subgraph "External_Dependencies"
        BLAS["BLAS/LAPACK (scipy-openblas)"]
        HW["Highway (SIMD)"]
        SVML["Intel SVML"]
    end

    P -- "defines_build-backend" --> M
    M -- "checks_types/headers" --> C
    M -- "triggers" --> TG
    M -- "calls" --> AG
    M -- "links" --> BLAS
    M -- "integrates_submodules" --> HW
    M -- "detects" --> SVML

    AG -- "generates" --> MA["__multiarray_api.h"]
    UG -- "generates" --> UA["__ufunc_api.h"]
    C -- "defines" --> SIZEOF["NPY_SIZEOF_INT"]
```
Sources: [numpy/_core/meson.build:69-89](), [numpy/_core/meson.build:108-126](), [numpy/_core/meson.build:156-176](), [numpy/_core/include/numpy/_numpyconfig.h.in:1-10]()

### Key Build Features
*   **C API Versioning**: NumPy maintains strict binary compatibility. The `C_ABI_VERSION` and `C_API_VERSION` are tracked in `meson.build` and verified using `verify_c_api_version.py` during the build process [numpy/_core/meson.build:15-66]().
*   **SIMD and Accelerators**: The build system integrates specialized libraries like `highway` for SIMD abstraction and `x86-simd-sort` for optimized sorting routines [numpy/_core/meson.build:108-146]().
*   **Platform Specifics**: Handles complex platform detection, such as identifying `musl` environments or configuring 32-bit ARM compatibility [numpy/testing/_private/utils.py:98-105](), [.github/workflows/linux.yml:172-182]().
*   **Submodule Management**: The build requires several submodules including `highway`, `x86-simd-sort`, and `pythoncapi-compat` [numpy/_core/meson.build:109-151]().

For details, see [Build System](#5.1).

## Testing Framework

NumPy utilizes `pytest` as its primary testing engine, supplemented by extensive custom utilities for numerical validation and environment detection.

### Testing Infrastructure Overview

```mermaid
flowchart LR
    subgraph "Test_Execution"
        S["spin test"]
        P["pytest"]
    end

    subgraph "Validation_Utilities"
        UTIL["numpy/testing/_private/utils.py"]
        ASSERT["assert_array_equal"]
        ASSERT_AC["assert_allclose"]
    end

    subgraph "Environment_Detection"
        WASM["IS_WASM"]
        MUSL["IS_MUSL"]
        NOGIL["NOGIL_BUILD"]
    end

    S --> P
    P --> UTIL
    UTIL --> ASSERT
    UTIL --> ASSERT_AC
    UTIL --> WASM
    UTIL --> MUSL
    UTIL --> NOGIL
```
Sources: [numpy/testing/_private/utils.py:32-47](), [numpy/testing/_private/utils.py:90-108](), [numpy/testing/tests/test_utils.py:86-90]()

### Key Testing Components
*   **Numerical Assertions**: Specialized functions like `assert_array_equal` and `assert_allclose` are used extensively to validate array contents across different dtypes, including complex and string types [numpy/testing/tests/test_utils.py:103-108](), [numpy/testing/tests/test_utils.py:154-162]().
*   **Thread Safety**: Tests like `test_multithreading.py` ensure core operations remain stable in concurrent environments [numpy/_core/tests/test_multithreading.py:1-20]().
*   **Platform-Aware Skipping**: The testing suite uses flags like `IS_WASM`, `IS_PYPY`, and `NOGIL_BUILD` to skip or adjust tests based on the runtime environment [numpy/testing/_private/utils.py:90-108]().
*   **Memory and GC**: Utilities exist to check for memory usage and garbage collection cycles during execution [numpy/testing/_private/utils.py:164-183]().

For details, see [Testing Framework](#5.2).

## CI/CD and Release Process

NumPy employs a robust CI/CD pipeline to ensure cross-platform compatibility and automate the release of binary wheels.

*   **Multi-Platform Workflows**: GitHub Actions manage tests across Linux, macOS, Windows, Cygwin, and Emscripten/Pyodide [.github/workflows/linux.yml:1-10](), [.github/workflows/macos.yml:1-10](), [.github/workflows/cygwin.yml:1-10](), [.github/workflows/emscripten.yml:1-10]().
*   **Wheel Building**: The `cibuildwheel` tool is used in the `wheels.yml` workflow to produce wheels for multiple architectures, including `manylinux_x86_64`, `macosx_arm64`, and `win_arm64` [.github/workflows/wheels.yml:27-46](), [.github/workflows/wheels.yml:104-108]().
*   **Supply Chain Security**: Workflows for `scorecards` and `dependency-review` help maintain the integrity of the codebase and its dependencies [.github/workflows/scorecards.yml:1-12]().
*   **Build Variants**: CI tests various build configurations, including debug builds, free-threaded (No-GIL) builds, and builds against different BLAS backends like Apple Accelerate [.github/workflows/linux.yml:82-96](), [.github/workflows/macos.yml:111-122]().

For details, see [CI/CD and Release Process](#5.3).

## Documentation System

The documentation is built using **Sphinx**, providing both high-level user guides and low-level API references.

*   **Configuration**: The system is configured via `doc/source/conf.py`, which handles versioning, extensions (like `numpydoc` and `jupyterlite_sphinx`), and custom directives [doc/source/conf.py:97-114](), [doc/source/conf.py:140-147]().
*   **Legacy Management**: A custom `LegacyDirective` is used to flag submodules or functions that are no longer receiving updates [doc/source/conf.py:172-194]().
*   **Automated Deployment**: CircleCI is used to build documentation and deploy it to the `devdocs` and `neps` repositories using the `push_docs_to_repo.py` script [.circleci/config.yml:124-162]().
*   **Validation**: The documentation process includes `doctest` execution and `refguide_check.py` to ensure consistency between code and documentation [.circleci/config.yml:91-102]().

For details, see [Documentation System](#5.4).

## Summary Table: Development Tools

| Tool | Purpose | Primary Configuration |
| :--- | :--- | :--- |
| **Meson** | Build System | `meson.build`, `numpy/_core/meson.build` |
| **Spin** | Developer CLI | `spin` command (invokes Meson/Pytest) |
| **Pytest** | Testing Engine | `pytest.ini`, `numpy/testing/` |
| **cibuildwheel** | Wheel Production | `.github/workflows/wheels.yml` |
| **Sphinx** | Documentation | `doc/source/conf.py` |
| **CodeQL** | Security Scanning | `.github/workflows/codeql.yml` |

Sources: [numpy/_core/meson.build:1-55](), [.github/workflows/wheels.yml:104-108](), [doc/source/conf.py:11-15](), [.github/workflows/codeql.yml:12-21]()

---

