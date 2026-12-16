<!-- source: DeepWiki mcp.deepwiki.com · repo tile-ai/tilelang · page 11 Build System and Development · fetched 2026-11-17 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-test.txt](requirements-test.txt)
- [requirements.txt](requirements.txt)
- [tilelang/contrib/nvcc.py](tilelang/contrib/nvcc.py)
- [tilelang/engine/lower.py](tilelang/engine/lower.py)
- [tilelang/jit/adapter/libgen.py](tilelang/jit/adapter/libgen.py)

</details>



This page provides a high-level overview of the build system, testing infrastructure, packaging, and development workflows for TileLang. It explains how the project is built, tested, and distributed across supported platforms and hardware backends, and how contributors can engage with the codebase.

For details on related topics, this page links down to these child pages covering specific aspects:
- [CMake Build System](#11.1) — Native C++ compilation, backend selection, and dependency management
- [Python Package Build and Distribution](#11.2) — Python packaging with `scikit-build-core`, `cibuildwheel`, and PyPI publishing
- [CI/CD Pipeline](#11.3) — GitHub Actions workflows, local CI runners, and performance regression testing
- [CUDA Stub Libraries](#11.4) — Stub library system for portable wheels without hard CUDA dependencies
- [Environment Configuration](#11.5) — Environment variables and detection of SDKs and caches
- [Contributor Guide and Agent Skills](#11.6) — Development conventions, contribution workflow, and automated agents

---

## Build System Architecture

TileLang integrates a hybrid build system combining CMake for native C++ compilation with Python build tools for packaging and distribution. This setup supports multiple GPU backends (CUDA, ROCm, Ascend NPU, Metal) and CPU targets, ensuring cross-platform compatibility [CMakeLists.txt:4-135](), [pyproject.toml:1-94]().

- **CMake** drives the compilation of C++ sources including the core runtime, backend modules, and vendored dependencies like TVM [CMakeLists.txt:4-135]().
- **scikit-build-core** acts as a PEP 517 frontend that bridges CMake with Python packaging for wheels and source distributions [pyproject.toml:75-94]().
- **Cython** is used to generate Python extensions that enable JIT kernel invocation and interop [pyproject.toml:77](), [pyproject.toml:125-126]().
- **cibuildwheel** automates building Python wheels across multiple platforms and Python ABIs.

```mermaid
graph TB
  subgraph "Source_Code_Space"
    SrcCXX["src/*.cc"] --> LibTile["libtilelang.so"]
    PyCode["tilelang/*.py"] --> Wheel["Python Wheel (.whl)"]
    TVM["3rdparty/tvm"] --> LibTVM["libtvm.so"]
  end

  subgraph "Build_Configuration_Space"
    PyProj["pyproject.toml"] -- "scikit-build-core" --> CMake["CMakeLists.txt"]
    CMake -- "Backend flags & Toolchain" --> BackendFlags["Backend Configs"]
    VersionPy["version_provider.py"] -- "Dynamic version" --> Metadata["Package Metadata"]
  end

  subgraph "Compilation_Artifacts"
    LibTile --> Wheel
    LibTVM --> Wheel
    CythonSrc["cython_wrapper.pyx"] -- "Cython compile" --> PyExt["Python Extension"]
    PyExt --> Wheel
  end
```
**Sources:** [CMakeLists.txt:1-135](), [pyproject.toml:1-164]()

---

## Key Build Components at a Glance

| Component | Role | Relevant Files |
|---|---|---|
| **CMake** | Native build system for C++ compilation and dependency detection | [CMakeLists.txt:4-135]() |
| **scikit-build-core** | PEP 517 build backend integrating CMake and Python packaging | [pyproject.toml:75-94]() |
| **Cython** | C++/Python bindings for JIT kernel extension modules | [pyproject.toml:77](), [pyproject.toml:125-126]() |
| **cibuildwheel** | Cross-platform wheel building automation | [pyproject.toml:75-94]() |
| **CUDA/HIP Stub Libraries** | Compiled stub dynamic libraries for portable CUDA/HIP support | [tilelang/jit/adapter/libgen.py:59-151]() |
| **Custom CMake Modules** | CUDA toolkit detection, Windows import lib generation | [CMakeLists.txt:11-29](), [CMakeLists.txt:118-135]() |

**Sources:** [CMakeLists.txt:1-135](), [pyproject.toml:75-164](), [tilelang/jit/adapter/libgen.py:59-151]()

---

## CMake Build System

The CMake configuration defines the compilation process for native C++ components. It handles backend selection, compiler flags (including MSVC-specific options enforcing debug info embedding), and Python interpreter detection to support Python bindings [CMakeLists.txt:4-135]().

Key details:
- Configures CUDA detection including fallback to pip-installed CUDA toolkit [CMakeLists.txt:11-29]().
- MSVC flags set `/Z7` debug format to avoid pdb write collisions in parallel builds [CMakeLists.txt:52-53]().
- Generates Windows import libraries to smooth DLL linking [CMakeLists.txt:118-135]().

For full technical details on CMake usage, options, and dependency management, see [CMake Build System](#11.1).

**Sources:** [CMakeLists.txt:4-135]()

---

## Python Package Build and Distribution

TileLang packages as a Python module using a PEP 517-compliant backend powered by `scikit-build-core` [pyproject.toml:75-94](). The build system dynamically generates version info via `version_provider.py`, augmenting versions with git commits by default [pyproject.toml:101-102]().

Packaging includes:
- Explicit file includes in both source distributions and binary wheels (including vendored TVM and CUTLASS headers) [pyproject.toml:117-164]().
- Build-time and runtime dependencies managed in `pyproject.toml` with conditional dependencies for optional features and platform-specific tooling (e.g., NVCC on Windows) [pyproject.toml:29-92]().

For comprehensive details about the Python packaging workflow, cibuildwheel matrix builds, versioning strategy, and PyPI publishing, see [Python Package Build and Distribution](#11.2).

**Sources:** [pyproject.toml:29-94](), [pyproject.toml:117-164]()

---

## CI/CD Pipeline

TileLang's CI/CD infrastructure integrates GitHub Actions workflows that automate testing, linting, building binary distributions, and publishing to PyPI. The pipeline supports multi-architecture testing including CUDA, ROCm, Windows, and macOS environments.

- Testing workflows include unit tests and performance regression scripts.
- Documentation builds and lint checks are automated via GitHub workflows.
- Maintainers can run local CI scripts from `maint/scripts/`.

For an in-depth explanation of the CI/CD pipelines, local development runners, and lint configuration, see [CI/CD Pipeline](#11.3).

**Sources:** [pyproject.toml:168-209]()

---

## CUDA Stub Libraries

To distribute portable wheels that do not require hard CUDA dependencies, TileLang builds stub GPU libraries that link against CUDA or HIP headers but avoid linking to specific driver versions. This allows running on any supported CUDA runtime without recompilation [tilelang/jit/adapter/libgen.py:59-151]().

- The stub libraries are compiled via the `tilelang.jit.adapter.libgen.LibraryGenerator` class, which invokes platform-specific compilers such as `nvcc` or `hipcc` depending on the target backend [tilelang/jit/adapter/libgen.py:29-168]().
- The build orchestrates host/device code generation and compilation through the `BackendContext` interface in `tilelang.engine.lower`, facilitating backend-aware compilation [tilelang/engine/lower.py:109-151]().

The build system also supports stub libraries for ROCm and Ascend backends, with relevant documentation in `docs/runtime_internals/stubs.md`.

For detailed explanation of stub library design, compiling, and integration, see [CUDA Stub Libraries](#11.4).

```mermaid
graph TD
  NVCC["nvcc compiler"] -->|Compile CUDA kernels| CudaStubLib["CUDA stub library (.so / .dll)"]
  HipCC["hipcc compiler"] -->|Compile HIP kernels| HipStubLib["HIP stub library (.so)"]
  LibGen["LibraryGenerator"] -- generates --> StubLibs["Stub shared libraries"]
  StubLibs --> PythonPackage["Included in Python Wheel"]
  BackendContext -- orchestrates --> LibGen

  subgraph "Natural_Language_Space"
    env_vars["Environment Variables"]
    build_scripts["Build Scripts"]
    ci_workflows["CI/CD Workflows"]
  end
  subgraph "Code_Entity_Space"
    libgenpy["tilelang.jit.adapter.libgen.LibraryGenerator"]
    lowerpy["tilelang.engine.lower.lower_to_host_device_ir"]
    backendctx["tilelang.backend.module.BackendContext"]
  end

  env_vars -.-> build_scripts -.-> ci_workflows
  build_scripts -.-> libgenpy
  ci_workflows -.-> lowerpy
  libgenpy --> backendctx
  backendctx --> lowerpy
  lowerpy --> StubLibs
```

**Sources:** [tilelang/jit/adapter/libgen.py:29-168](), [tilelang/engine/lower.py:109-151]()

---

## Environment Configuration

TileLang's environment configuration governs hardware backend detection, caching behavior, and compilation time options [CMakeLists.txt:11-29](), [tilelang/contrib/nvcc.py:25-42]().

- CUDA toolkit presence and version detection is implemented via a custom CMake module `FindPipCUDAToolkit.cmake` [CMakeLists.txt:11-29]().
- Global environment state, including whether to clean up temporary build files and compile timeouts, is read from custom environment variables exposed in `tilelang.env` and used in stub compilation [tilelang/contrib/nvcc.py:25-42]().
- Compilation caches and incremental compilation helpers live under build support scripts.

For comprehensive environment configuration details, see [Environment Configuration](#11.5).

**Sources:** [CMakeLists.txt:11-29](), [tilelang/contrib/nvcc.py:25-42]()

---

## Contributor Guide and Agent Skills

TileLang encourages contributors through explicit contribution workflows codified in `CONTRIBUTING.md`, code formatting scripts (`format.sh`), and `.gitignore` conventions. The project provides `.agents/` and `.claude/` skill packs which capture common development patterns and automate aspects of code quality and project maintenance [pyproject.toml:177-209]().

- The `tvm.arith.Analyzer` class integrates the Z3 SMT solver for arithmetic reasoning used in TileLang's semantic checks and IR transformations. Its use is demonstrated in testing and integrated via the `FindZ3.cmake` CMake module [CMakeLists.txt:18]().
- The CI pipeline applies linters and static analysis to enforce consistent code hygiene [pyproject.toml:177-209]().

For details on contributing, agent skill pack usage, and project development conventions, see [Contributor Guide and Agent Skills](#11.6).

```mermaid
flowchart TD
  CL["CONTRIBUTING.md"] --> DevWorkflow["Development Workflow"]
  FormatSh["format.sh"] --> DevWorkflow
  GitIgnore[".gitignore"] --> DevWorkflow
  Agents[".agents/ and .claude/ skill packs"] --> DevWorkflow
  DevWorkflow --> CI["CI Pipeline linters and tests"]

  subgraph "Natural_Language_Space"
    dev_guides["Contributor Guides"]
    automation["Automation Agents"]
  end

  subgraph "Code_Entity_Space"
    analyzer["tvm.arith.Analyzer"]
    z3_find["cmake/pypi-z3/FindZ3.cmake"]
    test_arith["testing/python/arith/test_arith_hard.py"]
  end

  dev_guides -.-> CL
  dev_guides -.-> FormatSh
  dev_guides -.-> GitIgnore
  automation -.-> Agents
  automation -.-> CI
  CI --> analyzer
  analyzer --> z3_find
  test_arith --> analyzer
```

**Sources:** [CMakeLists.txt:18](), [pyproject.toml:177-209]()

---

This overview page connects the high-level concepts of TileLang's build system and development environment to concrete code components and configuration files. To dive into the details of any area, please follow the linked child page references above.

---

