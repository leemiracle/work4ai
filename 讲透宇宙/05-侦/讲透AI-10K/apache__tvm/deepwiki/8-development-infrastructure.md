<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm · page 8 Development Infrastructure · fetched 2026-11-19 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)
- [python/tvm/base.py](python/tvm/base.py)
- [python/tvm/libinfo.py](python/tvm/libinfo.py)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/src/webgpu.ts](web/src/webgpu.ts)

</details>



This page provides an overview of TVM's development infrastructure, including the build system, packaging, CI/CD pipelines, Docker environments, testing frameworks, documentation systems, and project governance. 

For information about runtime systems, see [Runtime Systems](#7). For details about specific build targets and code generation backends, see [Code Generation and Backends](#6).

---

## 8.1 Build System and Packaging

TVM uses CMake as its cross-platform build system and integrates with `scikit-build-core` and Python packaging via `pyproject.toml`. The build configuration combines traditional C++ build options with modern packaging standards, separating core dependencies like the standalone `apache-tvm-tirx` package from parent extensions such as `tvm_compiler` and `tvm_runtime_extra` loaded via `python/tvm/base.py` [python/tvm/base.py:26-45]() and `python/tvm/libinfo.py` [python/tvm/libinfo.py:37-56]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        CMakeLists["CMakeLists.txt"]
        PyProject["pyproject.toml"]
        LibInfo["python/tvm/libinfo.py"]
        BasePy["python/tvm/base.py"]
    end
    
    subgraph "Natural Language Space"
        Build["Build Configuration & Targets"]
        Packaging["scikit-build-core & Wheels"]
        LibraryLoading["Shared Library Resolution"]
    end
    
    CMakeLists --> Build
    PyProject --> Packaging
    LibInfo --> LibraryLoading
    BasePy --> LibraryLoading
```

**Sources:** [CMakeLists.txt:1-144](), [pyproject.toml:1-53](), [python/tvm/libinfo.py:37-56](), [python/tvm/base.py:26-45]()

For details, see [Build System and Packaging](#8.1).

---

## 8.2 CI/CD Pipeline

The CI/CD infrastructure orchestrates automated build, test, and lint validations across various hardware targets and operating systems using GitHub Actions and Jenkins pipelines. Helper scripts and tools coordinate status checks, test runs, and static code linting.

```mermaid
graph LR
    subgraph "Code Entity Space"
        CMakeScript["CMakeLists.txt"]
        PyProjectConfig["pyproject.toml"]
    end
    
    subgraph "Natural Language Space"
        GitHubActions["GitHub Actions Workflows"]
        Jenkins["Jenkins Generated Pipelines"]
        Lint["Lint & Static Analysis"]
    end
    
    CMakeScript --> GitHubActions
    PyProjectConfig --> Jenkins
```

**Sources:** [CMakeLists.txt:1-144](), [pyproject.toml:1-88]()

For details, see [CI/CD Pipeline](#8.2).

---

## 8.3 Docker Images and Dev Environments

TVM provides reproducible development and testing environments through Dockerfiles located in `docker/`, covering CPU, GPU, ARM, and WebAssembly targets. These images package essential toolchains like LLVM, frameworks, and vendor SDKs, complemented by WebGPU and WebAssembly runtime definitions.

```mermaid
graph TB
    subgraph "Code Entity Space"
        WebPkg["web/package.json"]
        WebGPU["web/src/webgpu.ts"]
    end
    
    subgraph "Natural Language Space"
        DevEnvs["Container Dev Environments"]
        WasmRuntime["WebAssembly & WebGPU Runtimes"]
    end
    
    WebPkg --> WasmRuntime
    WebGPU --> WasmRuntime
```

**Sources:** [web/package.json:1-31](), [web/src/webgpu.ts:50-60]()

For details, see [Docker Images and Dev Environments](#8.3).

---

## 8.4 Testing Infrastructure

TVM relies on `pytest` conventions, custom test markers, and comprehensive C++ unit tests to maintain code quality. The `tests/` directory layout organizes tests by component, supporting parallel execution, GoogleTest suites, and nightly regression checks configured via `pyproject.toml` [pyproject.toml:161-171]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        PytestConfig["pyproject.toml"]
        CMakeConfig["CMakeLists.txt"]
    end
    
    subgraph "Natural Language Space"
        PytestHelpers["pytest Conventions & Helpers"]
        CppTests["C++ GoogleTest / Sanity Tests"]
    end
    
    PytestConfig --> PytestHelpers
    CMakeConfig --> CppTests
```

**Sources:** [pyproject.toml:161-171](), [CMakeLists.txt:42]()

For details, see [Testing Infrastructure](#8.4).

---

## 8.5 Documentation System

Documentation generation is driven by Sphinx configurations (`docs/conf.py`), `sphinx-gallery` tutorials, and multi-language API references. The system automates building API documentation for Python, C++, Java, and TypeScript components using tools like TypeDoc configured in `web/package.json` [web/package.json:25]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        PackageJson["web/package.json"]
    end
    
    subgraph "Natural Language Space"
        SphinxDocs["Sphinx & Gallery Tutorials"]
        ApiLayout["API Reference Generation"]
    end
    
    PackageJson --> ApiLayout
```

**Sources:** [web/package.json:25]()

For details, see [Documentation System](#8.5).

---

## 8.6 Community and Governance

TVM operates under the Apache Software Foundation governance model. This infrastructure manages contributor workflows, code review standards, commit guidelines, submodules (`.gitmodules`), and licensing terms (`LICENSE`) tracked via project rosters and policy documents.

```mermaid
graph LR
    subgraph "Code Entity Space"
        LicenseFile["LICENSE"]
        GitModules[".gitmodules"]
    end
    
    subgraph "Natural Language Space"
        Governance["Apache Governance & Contributors"]
        ReleaseProcess["Release & Review Guidelines"]
    end
    
    LicenseFile --> Governance
    GitModules --> ReleaseProcess
```

**Sources:** [LICENSE:1-125](), [.gitmodules:1-12]()

For details, see [Community and Governance](#8.6).

---

For details on specific child pages, refer to:
- [Build System and Packaging](#8.1)
- [CI/CD Pipeline](#8.2)
- [Docker Images and Dev Environments](#8.3)
- [Testing Infrastructure](#8.4)
- [Documentation System](#8.5)
- [Community and Governance](#8.6)

---

