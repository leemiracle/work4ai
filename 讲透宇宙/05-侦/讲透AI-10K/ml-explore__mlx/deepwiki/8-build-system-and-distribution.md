<!-- source: DeepWiki mcp.deepwiki.com · repo ml-explore/mlx · page 8 Build System and Distribution · fetched 2026-11-19 -->

# Build System and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-macos/action.yml](.github/actions/build-macos/action.yml)
- [.github/actions/build/action.yml](.github/actions/build/action.yml)
- [.github/actions/test-linux/action.yml](.github/actions/test-linux/action.yml)
- [.github/actions/test-macos/action.yml](.github/actions/test-macos/action.yml)
- [.github/actions/test-wheel/action.yml](.github/actions/test-wheel/action.yml)
- [.github/actions/test-windows/action.yml](.github/actions/test-windows/action.yml)
- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [cmake/Findnvpl.cmake](cmake/Findnvpl.cmake)
- [docs/src/install.rst](docs/src/install.rst)
- [examples/extensions/pyproject.toml](examples/extensions/pyproject.toml)
- [examples/extensions/requirements.txt](examples/extensions/requirements.txt)
- [pyproject.toml](pyproject.toml)
- [python/mlx/_stub_patterns.txt](python/mlx/_stub_patterns.txt)
- [python/mlx/py.typed](python/mlx/py.typed)
- [python/tests/mlx_tests.py](python/tests/mlx_tests.py)
- [python/tests/run.py](python/tests/run.py)
- [python/tests/test_zero_copy.py](python/tests/test_zero_copy.py)
- [setup.py](setup.py)

</details>



This document describes the high-level build system and distribution infrastructure for MLX, covering CMake compilation, Python packaging, multi-stage PyPI releases, CI/CD pipelines, and documentation/benchmarking suites. 

As a parent page, this section provides an overview of the build and distribution architecture. For detailed technical specifications, configuration options, and deep dives, refer to the respective child pages:
- **[CMake Build Configuration](#8.1)** — Structure, backend selection, platform-specific settings, dependencies, and version handling.
- **[Multi-Stage Python Packaging](#8.2)** — Two-stage builds, `setup.py` configuration, wheel generation, and stub generation.
- **[CI/CD Pipeline and Testing](#8.3)** — GitHub Actions workflows, build matrices, test suites, and PyPI publishing.
- **[Documentation and Benchmarks](#8.4)** — Sphinx/Doxygen documentation sources and benchmark suites.

---

## Overview

MLX uses a hybrid build system combining CMake for C++ compilation and setuptools for Python packaging. The distribution strategy separates the main frontend package from platform-specific backend packages, allowing users to install only the hardware backends they require [setup.py:56-74](). The build process is controlled via environment variables and configuration options such as `MLX_BUILD_STAGE`, backend flags in `CMakeLists.txt`, and `CMAKE_ARGS` [setup.py:55-73](), [CMakeLists.txt:36-38]().

```mermaid
graph TB
    subgraph "Build Control"
        STAGE["MLX_BUILD_STAGE env var<br/>0=dev, 1=main pkg, 2=backend pkg"]
        CMAKE_FLAGS["CMAKE_ARGS env var<br/>MLX_BUILD_METAL/CUDA/CPU"]
    end
    
    subgraph "Build Systems"
        SETUP["setup.py<br/>Python packaging"]
        CMAKE["CMakeLists.txt<br/>C++ compilation"]
    end
    
    subgraph "Outputs"
        STAGE0["Stage 0: Editable install<br/>Local development"]
        STAGE1["Stage 1: mlx wheel<br/>Python code + bindings"]
        STAGE2_METAL["Stage 2: mlx-metal<br/>Metal backend"]
        STAGE2_CUDA["Stage 2: mlx-cuda-12/13<br/>CUDA backend"]
        STAGE2_CPU["Stage 2: mlx-cpu<br/>CPU backend"]
    end
    
    STAGE -->|"=0"| STAGE0
    STAGE -->|"=1"| STAGE1
    STAGE -->|"=2"| STAGE2_METAL
    STAGE -->|"=2"| STAGE2_CUDA
    STAGE -->|"=2"| STAGE2_CPU
    
    CMAKE_FLAGS --> CMAKE
    SETUP --> CMAKE
    CMAKE --> STAGE0
    CMAKE --> STAGE1
    CMAKE --> STAGE2_METAL
    CMAKE --> STAGE2_CUDA
    CMAKE --> STAGE2_CPU
    
    STAGE1 -.depends on.-> STAGE2_METAL
    STAGE1 -.depends on.-> STAGE2_CUDA
    STAGE1 -.depends on.-> STAGE2_CPU
```

**Sources:** [setup.py:56-74](), [CMakeLists.txt:36-38]()

---

## 8.1 CMake Build Configuration

The MLX build system uses CMake (`CMakeLists.txt`) to manage compilation of its C++ core and hardware backends. Version numbers are extracted from `mlx/version.h` via regex parsing [CMakeLists.txt:3-16]() or injected dynamically during packaging [setup.py:25-52](). 

Key build options include `MLX_BUILD_METAL`, `MLX_BUILD_CUDA`, `MLX_BUILD_CPU`, and `MLX_BUILD_PYTHON_BINDINGS` [CMakeLists.txt:32-50](). Platform detection automatically restricts Metal to macOS/iOS environments [CMakeLists.txt:59-78]() and links appropriate BLAS/LAPACK or GPU toolkits [CMakeLists.txt:159-210](), [CMakeLists.txt:242-310]().

For detailed configuration options, backend-specific compilation flags, JIT kernel settings (`MLX_METAL_JIT`), and sanitizer integrations (`USE_ASAN`, `USE_UBSAN`), see [CMake Build Configuration](#8.1).

**Sources:** [CMakeLists.txt:3-50](), [CMakeLists.txt:59-78](), [setup.py:25-52]()

---

## 8.2 Multi-Stage Python Packaging

MLX implements a multi-stage Python packaging model defined in `setup.py`. A custom `CMakeExtension` subclass intercepts `setuptools` build commands to invoke CMake [setup.py:79-169](). 

Releases are split into:
1. **Frontend Package (`mlx`)**: Contains Python frontend bindings, `mlx.core` nanobind modules, and type stubs (`.pyi`), depending on the appropriate platform backend wheel [setup.py:56-63]().
2. **Backend Packages (`mlx-metal`, `mlx-cuda-12`, `mlx-cuda-13`, `mlx-cpu`)**: Contain compiled C++ shared libraries (`libmlx.so` / `libmlx.dylib`), backend shaders (`mlx.metallib`), and hardware toolkit dependencies [setup.py:64-69]().

For details on wheel tagging strategies (`bdist_wheel`), stub generation patterns (`mlx/_stub_patterns.txt`), and editable installation workflows, see [Multi-Stage Python Packaging](#8.2).

**Sources:** [setup.py:56-169](), [python/mlx/_stub_patterns.txt:1-44]()

---

## 8.3 CI/CD Pipeline and Testing

Continuous integration and deployment are managed via GitHub Actions workflows under `.github/workflows/` (such as `release.yml`, `build_and_test.yml`, and `nightly.yml`) [.github/workflows/release.yml:1-257](), [.github/workflows/build_and_test.yml:1-205](). 

The CI matrix spans:
- **Platforms**: Linux (`x86_64`, `aarch64`), Windows (`x86_64`), and macOS (`arm64`) [.github/workflows/release.yml:55-150](), [.github/workflows/build_and_test.yml:33-87]()
- **Python Versions**: CPython 3.10 through 3.14, including free-threaded variants (`3.13t`, `3.14t`) [.github/workflows/release.yml:61]()
- **Hardware Toolkits**: CPU, Metal, and CUDA (versions 12.6, 12.9, 13.0) [.github/workflows/build_and_test.yml:36-87]()

Test suites execute both C++ unit tests (`./build/cpp/mlx/tests/tests`) and Python unit tests (`python/python/tests/run.py`), alongside distributed MPI and ring tests [.github/actions/test-linux/action.yml:18-59]().

For detailed workflow steps, bypass scripts, artifact uploading, and PyPI publishing mechanisms, see [CI/CD Pipeline and Testing](#8.3).

**Sources:** [.github/workflows/release.yml:1-257](), [.github/workflows/build_and_test.yml:1-205](), [.github/actions/test-linux/action.yml:1-60]()

---

## 8.4 Documentation and Benchmarks

MLX maintains comprehensive documentation and benchmarking tools to support developer onboarding and performance evaluation:
- **Documentation (`docs/`)**: Built using Sphinx and Doxygen, covering installation guides, user manuals, and API references [docs/src/install.rst:1-341]()
- **Benchmarks (`benchmarks/`)**: Includes comparative benchmark suites against PyTorch, per-operation throughput tests, and kernel micro-benchmarks.

For instructions on building documentation locally, running benchmark scripts, and profiling kernel performance, see [Documentation and Benchmarks](#8.4).

**Sources:** [docs/src/install.rst:1-341]()

---

