<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/xgrammar · page 12 Developer Guide · fetched 2026-11-18 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)
- [cpp/tvm_ffi/CMakeLists.txt](cpp/tvm_ffi/CMakeLists.txt)

</details>



This guide provides essential information for developers contributing to or extending XGrammar. It covers the development environment setup, build system configuration, testing practices, code quality standards, and contribution workflows. The focus is on the practical aspects of working with the codebase, including both C++ and Python components.

For detailed API documentation, see [Python API Reference](#3). For C++ implementation details, see [C++ Implementation Details](#11). For system architecture overview, see [System Architecture](#10).

## Development Environment Overview

The XGrammar project uses a hybrid Python-C++ architecture with a build system that orchestrates both ecosystems. The development workflow involves editing source code, building the project, running tests, and ensuring code quality through automated checks.

### Development Workflow Diagram

The following diagram maps the high-level development process to specific code entities and configurations.

Title: Development Workflow and Entity Mapping
```mermaid
graph TB
    Developer["Developer"] --> CPPSrc["C++ Source<br/>cpp/*.cc<br/>include/xgrammar/*.h"]
    Developer --> PySrc["Python Source<br/>python/xgrammar/*.py"]
    Developer --> Tests["Tests<br/>tests/*.py<br/>tests/cpp/*.cc"]
    
    subgraph BuildConfiguration["Build Configuration"]
        PyProject["pyproject.toml"]
        CMakeLists["CMakeLists.txt"]
        ConfigCMake["cmake/config.cmake"]
    end
    
    subgraph BuildProcess["Build Process"]
        ScikitBuild["scikit-build-core"]
        CMakeBuild["CMake Build"]
        TVMFFI["apache-tvm-ffi"]
        WheelBuild["Wheel Creation"]
    end
    
    subgraph QualityChecks["Quality Checks"]
        PreCommitRun["pre-commit run"]
        PyTest["pytest"]
        CppTest["ctest"]
        RuffCheck["ruff check"]
    end
    
    subgraph Distribution["Distribution"]
        LocalInstall["pip install -e ."]
        CIBuildWheel["cibuildwheel"]
    end
    
    PyProject --> ScikitBuild
    CMakeLists --> CMakeBuild
    ConfigCMake --> CMakeLists
    
    CPPSrc --> CMakeBuild
    PySrc --> WheelBuild
    CMakeBuild --> TVMFFI
    TVMFFI --> WheelBuild
    
    ScikitBuild --> CMakeBuild
    ScikitBuild --> WheelBuild
    
    WheelBuild --> LocalInstall
    WheelBuild --> CIBuildWheel
    
    Tests --> PyTest
    Tests --> CppTest
    
    PreCommitRun --> PyTest
    RuffCheck --> PyTest
    PyTest --> CIBuildWheel
```

Sources: [CONTRIBUTING.md:1-20](), [cpp/tvm_ffi/CMakeLists.txt:1-53]()

## Quick Setup for Developers

### Prerequisites

The following tools and dependencies are required for development:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | >=3.8, <4 | Runtime and bindings |
| CMake | >=3.18 | C++ build system [cpp/tvm_ffi/CMakeLists.txt:1-53]() |
| C++ Compiler | C++17 support | Compile core library |
| scikit-build-core | >=0.10.0 | Python build backend |
| apache-tvm-ffi | >=0.1.10 | Python-C++ FFI layer [cpp/tvm_ffi/CMakeLists.txt:1-18]() |

Sources: [cpp/tvm_ffi/CMakeLists.txt:1-53](), [CONTRIBUTING.md:1-20]()

### Development Installation

For local development with editable installation:

```bash
# Clone repository
git clone --recursive https://github.com/mlc-ai/xgrammar.git
cd xgrammar

# Install in editable mode with test dependencies
pip install -e ".[test]"
```

The editable install is configured to rebuild the C++ extension automatically when source files change using `scikit-build-core`.

Sources: [CONTRIBUTING.md:1-20]()

### Directory Structure

The project structure separates high-level Python logic from performance-critical C++ core:

- **`cpp/`**: C++ source code implementation [cpp/CMakeLists.txt:1-2]() and bindings [cpp/tvm_ffi/CMakeLists.txt:1-53]().
- **`include/xgrammar/`**: Public C++ header files.
- **`python/xgrammar/`**: Python package source.
- **`tests/`**: Test suites for both Python and C++.
- **`3rdparty/`**: Third-party dependencies like `picojson`, `dlpack`, and `googletest`.

Sources: [cpp/CMakeLists.txt:1-2](), [cpp/tvm_ffi/CMakeLists.txt:1-53]()

---

## Child Pages & Core Sub-Topics

For detailed instructions and in-depth exploration of each development domain, please refer to the following child pages:

### 12.1. Build System and Configuration
Covered in detail on the child page: **Build System and Configuration**.
- CMake-based build system structure (`CMakeLists.txt`, `cpp/tvm_ffi/CMakeLists.txt`).
- Build options, `scikit-build-core` integration, and target outputs [cpp/tvm_ffi/CMakeLists.txt:38-44]().
- Swift Package/module map and web builds.

Sources: [cpp/CMakeLists.txt:1-2](), [cpp/tvm_ffi/CMakeLists.txt:1-53]()

### 12.2. Project Dependencies
Covered in detail on the child page: **Project Dependencies**.
- Core Python dependencies, platform-specific libraries, and build dependencies.
- Third-party C++ libraries in `3rdparty/` (such as `dlpack`, `picojson`, and `googletest`).

Sources: [cpp/tvm_ffi/CMakeLists.txt:1-53]()

### 12.3. Testing Framework and Practices
Covered in detail on the child page: **Testing Framework and Practices**.
- Testing infrastructure using `pytest`, `tests/python`, and `tests/cpp`.
- GoogleTest and CTest integration, conftest fixtures, HuggingFace token requirements, and coverage scripts.

Sources: [CONTRIBUTING.md:1-20]()

### 12.4. Code Quality and Pre-commit Hooks
Covered in detail on the child page: **Code Quality and Pre-commit Hooks**.
- Pre-commit configuration for formatters (`black`, `isort`, `clang-format`, etc.) and linters (`ruff`).
- Lint scripts, installation, and usage instructions (`pre-commit install`, `pre-commit run -a`) [CONTRIBUTING.md:11-16]().

Sources: [CONTRIBUTING.md:11-16]()

### 12.5. Continuous Integration and Benchmarks
Covered in detail on the child page: **Continuous Integration and Benchmarks**.
- GitHub Actions workflows for automated test execution and package verification.
- Performance regression tracking using the `examples/benchmark` suite.

Sources: [CONTRIBUTING.md:58-69]()

### 12.6. Release Process and Versioning
Covered in detail on the child page: **Release Process and Versioning**.
- Version management conventions and release automation scripts (`release_new_version.sh`).
- PyPI and conda-forge publishing pipelines via `cibuildwheel`.

Sources: [CONTRIBUTING.md:1-20]()

### 12.7. Contributing Guidelines
Covered in detail on the child page: **Contributing Guidelines**.
- Developer onboarding, coding standards, and PR naming conventions (`<type>: <brief description>`) [CONTRIBUTING.md:20-40]().
- Review requirements, community committer responsibilities, `CODEOWNERS` routing, and issue templates [CONTRIBUTING.md:49-72](), [CODEOWNERS:1-22]().

Sources: [CONTRIBUTING.md:1-72](), [CODEOWNERS:1-22]()

### 12.8. Documentation and Website
Covered in detail on the child page: **Documentation and Website**.
- Sphinx documentation setup under `docs/` and Jekyll landing page under `site/`.
- Deployment scripts and documentation build workflows.

Sources: [CODEOWNERS:1-22]()

---

