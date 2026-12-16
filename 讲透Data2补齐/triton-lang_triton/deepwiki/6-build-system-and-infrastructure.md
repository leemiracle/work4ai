<!-- source: DeepWiki mcp.deepwiki.com · repo triton-lang/triton · page 6 Build System and Infrastructure · fetched 2026-11-22 -->

# Build System and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [bin/CMakeLists.txt](bin/CMakeLists.txt)
- [cmake/nvidia-toolchain-version.json](cmake/nvidia-toolchain-version.json)
- [python/build_helpers.py](python/build_helpers.py)
- [python/src/main.cc](python/src/main.cc)
- [python/test/unit/runtime/test_build.py](python/test/unit/runtime/test_build.py)
- [python/test/unit/runtime/test_compilation_listener.py](python/test/unit/runtime/test_compilation_listener.py)
- [python/triton/backends/__init__.py](python/triton/backends/__init__.py)
- [python/triton/knobs.py](python/triton/knobs.py)
- [setup.py](setup.py)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/TritonGPU/pipeline-loop-nest.mlir](test/TritonGPU/pipeline-loop-nest.mlir)
- [test/lib/CMakeLists.txt](test/lib/CMakeLists.txt)
- [test/lib/Dialect/CMakeLists.txt](test/lib/Dialect/CMakeLists.txt)
- [test/lit.site.cfg.py.in](test/lit.site.cfg.py.in)
- [third_party/proton/proton/__init__.py](third_party/proton/proton/__init__.py)

</details>



## Purpose and Scope

This document describes the build system and infrastructure that compiles Triton from source, manages dependencies (particularly LLVM), and produces distributable packages. It covers the CMake-based build configuration, CI/CD workflows for automated building and testing, and the overall architecture that ties together the C++ compiler components, Python bindings, and backend plugins.

For details on Python package installation and setup, see [Python Package Setup and Installation](#6.1). For CMake configuration specifics and LLVM integration details, see [CMake Build System and LLVM Integration](#6.2). For the backend plugin architecture, see [Backend Plugin System](#6.3).

## Build System Architecture

The Triton build system is structured as a multi-layer CMake project that orchestrates the compilation of MLIR dialects, compiler passes, backend implementations, and Python bindings.

### Build System Component Structure

```mermaid
graph TB
    Root["CMakeLists.txt<br/>(Root)"]
    
    subgraph "Core Components"
        Include["include/<br/>CMakeLists.txt"]
        Lib["lib/<br/>CMakeLists.txt"]
        Bin["bin/<br/>CMakeLists.txt"]
    end
    
    subgraph "Python Bindings"
        PythonMain["python/src/main.cc"]
        LibTriton["libtriton.so<br/>Python Extension"]
    end
    
    subgraph "Backend Plugins"
        AMD["third_party/amd/"]
        NVIDIA["third_party/nvidia/"]
        Proton["third_party/proton/"]
    end
    
    subgraph "Testing"
        Test["test/"]
        UnitTest["unittest/"]
    end
    
    subgraph "External Dependencies"
        LLVM["LLVM/MLIR<br/>Static Libraries"]
        LLD["LLD Linker"]
        Nanobind["nanobind"]
    end
    
    Root --> Include
    Root --> Lib
    Root --> Bin
    Root --> Test
    Root --> UnitTest
    
    Root --> PythonMain
    
    Root --> AMD
    Root --> NVIDIA
    Root --> Proton
    
    PythonMain --> LibTriton
    
    Lib --> LibTriton
    AMD --> LibTriton
    NVIDIA --> LibTriton
    Proton --> LibTriton
    
    LLVM --> LibTriton
    LLD --> AMD
    Nanobind --> LibTriton
```

**Sources:** [CMakeLists.txt:1-175](), [setup.py:57-126](), [python/src/main.cc:1-10](), [setup.py:23-23]()

### Build Configuration Logic

Triton uses a Python-based helper system to manage complex CMake variables and third-party dependencies, ensuring that the environment is correctly set up before the C++ compilation begins.

| Component | Logic Location | Role |
|-----------|----------------|------|
| Build Helpers | `python/build_helpers.py` | Downloads pinned dependencies (LLVM, JSON) and generates CMake variables |
| Setup Script | `setup.py` | Orchestrates the `build_ext` command and manages backend submodule initialization |
| CMake Entry | `CMakeLists.txt` | Defines targets and integrates Python-generated variable files |

**Sources:** [python/build_helpers.py:24-58](), [setup.py:195-215](), [CMakeLists.txt:121-135]()

## LLVM Dependency Management

Triton depends on a specific version of LLVM/MLIR, managed through a pinned hash system. Because LLVM does not have a stable API, Triton must build against a specific revision to ensure compatibility.

### LLVM Version Pinning

The LLVM version is controlled by metadata files in the `cmake/` directory:
- `cmake/llvm-info.json`: Contains the `llvm_hash` for standard builds [README.md:83-86]().
- `cmake/llvm-build-info.json`: Used by CI to determine the commit for automated builds [.github/workflows/llvm-build.yml:7-12]().

### LLVM Build Configuration

When building LLVM from source, Triton requires specific projects and targets to be enabled:

```mermaid
graph TB
    Config["LLVM CMake Configuration"]
    
    subgraph "Required Projects"
        MLIR["mlir"]
        LLVMCore["llvm"]
        LLD["lld"]
        Clang["clang"]
    end
    
    subgraph "Target Architectures"
        Host["host"]
        NVPTX["NVPTX"]
        AMDGPU["AMDGPU"]
    end
    
    subgraph "Build Options"
        Release["CMAKE_BUILD_TYPE=Release"]
        Assertions["LLVM_ENABLE_ASSERTIONS=ON"]
        ZstdOff["LLVM_ENABLE_ZSTD=OFF"]
    end
    
    Config --> MLIR
    Config --> LLVMCore
    Config --> LLD
    Config --> Clang
    
    Config --> Host
    Config --> NVPTX
    Config --> AMDGPU
    
    Config --> Release
    Config --> Assertions
    Config --> ZstdOff
```

**Sources:** [.github/workflows/llvm-build.yml:136-153](), [README.md:94-100]()

## Build Configuration and Options

### CMake Build Options

The root [CMakeLists.txt]() defines several build options that control the scope of the compilation:

| Option | Default | Purpose |
|--------|---------|---------|
| `TRITON_BUILD_PYTHON_MODULE` | `OFF` | Build Python Triton bindings (usually enabled by `setup.py`) |
| `TRITON_BUILD_PROTON` | `ON` | Build the Triton Proton profiler |
| `TRITON_STABLE_ABI` | `OFF` | Build with Python Stable ABI (abi3) for Python 3.12+ |
| `TRITON_BUILD_UT` | `ON` | Build C++ Triton Unit Tests |
| `TRITON_BUILD_WITH_CCACHE` | `ON` | Use ccache to speed up repeated compilations |
| `TRITON_OFFLINE_BUILD` | `OFF` | Build without downloading dependencies (requires local syspaths) |
| `TRITON_EXT_ENABLED` | `OFF` | Build with default visibility for Triton+LLVM symbol exposure to plugin extensions |

**Sources:** [CMakeLists.txt:20-27]()

### Environment Variables for Building

Users can influence the build process via environment variables, particularly for locating dependencies or optimizing build speed. These variables are often managed through the `triton.knobs.Env` class [python/triton/knobs.py:28-29]().

- `TRITON_BUILD_WITH_CLANG_LLD`: Set to `true` to use `clang` and `lld` for faster builds [README.md:119-120]().
- `TRITON_HOME`: Changes the location of the `.triton` directory for cache and downloads [README.md:124-127]().
- `MAX_JOBS`: Limits the number of concurrent compiler processes to prevent OOM [README.md:129-131]().
- `LLVM_SYSPATH`: Points to a custom LLVM installation [CMakeLists.txt:32]().
- `TRITON_PLUGIN_DIRS`: Semicolon-separated list of paths to external backend plugins [setup.py:118-121]().
- `TRITON_CACHE_PATH`: Path to the Triton cache directory [CMakeLists.txt:30]().
- `TRITON_OFFLINE_BUILD`: Boolean flag to build without downloading dependencies [CMakeLists.txt:25](), [python/build_helpers.py:72-73]().
- `TRITON_PTXAS_PATH`, `TRITON_PTXAS_BLACKWELL_PATH`, `TRITON_CUOBJDUMP_PATH`, `TRITON_NVDISASM_PATH`, `TRITON_CUDACRT_PATH`, `TRITON_CUDART_PATH`, `TRITON_CUPTI_INCLUDE_PATH`, `TRITON_CUPTI_LIB_PATH`, `TRITON_CUPTI_LIB_BLACKWELL_PATH`: Paths to specific NVIDIA toolchain components [CMakeLists.txt:34-42](), [python/triton/knobs.py:194-202]().

**Sources:** [CMakeLists.txt:30-42](), [python/triton/knobs.py:102-227](), [python/build_helpers.py:43-57]()

## CI/CD Infrastructure

The Triton project uses GitHub Actions for continuous integration, covering documentation, LLVM pre-builds, and Python wheels.

### Automated Pipelines

1.  **LLVM Build Pipeline**: Triggered by changes to `cmake/llvm-build-info.json`. It builds LLVM for Ubuntu (x64/ARM64), AlmaLinux, macOS, and Windows, then uploads the artifacts to Azure Blob Storage [.github/workflows/llvm-build.yml:1-41]().
2.  **Wheels Pipeline**: Builds binary wheels for CPython 3.10-3.14 across x86_64 and aarch64 using `cibuildwheel`. It also supports building `abi3` wheels for Python 3.12+ [.github/workflows/wheels.yml:1-114]().
3.  **Documentation Pipeline**: Automatically builds and publishes the Sphinx documentation to `gh-pages` [README.md:4]().

### Hardware Toolchain Management

Triton tracks specific versions of NVIDIA tools (ptxas, cupti, etc.) in `cmake/nvidia-toolchain-version.json` to ensure consistency across build environments [cmake/nvidia-toolchain-version.json:1-9](). The build helper `python/build_helpers.py` uses this information to download and copy the necessary binaries into the build tree [CMakeLists.txt:146-153](). The `env_nvidia_tool` class in `python/triton/knobs.py` provides a programmatic way to access these tool paths and versions [python/triton/knobs.py:176-218]().

**Sources:** [cmake/nvidia-toolchain-version.json:1-10](), [python/triton/knobs.py:176-218]()

## Development Workflow

Triton provides a `Makefile` to simplify common development tasks.

| Command | Action |
|---------|--------|
| `make dev-install` | Installs build-time dependencies and Triton in editable mode [Makefile:106-108]() |
| `make test` | Runs lit tests, C++ unit tests, and Python tests [Makefile:85-86]() |
| `make test-interpret` | Runs language tests using the Triton interpreter (no GPU required) [Makefile:63-68]() |
| `make dev-install-llvm` | Builds LLVM from source and installs Triton against it [Makefile:110-117]() |
| `make triton-opt` | Builds the `triton-opt` tool for IR inspection [Makefile:21-23]() |
| `make test-lit` | Runs MLIR LIT tests [Makefile:28-29]() |
| `make test-cpp` | Runs C++ unit tests [Makefile:31-33]() |
| `make test-unit` | Runs Python unit tests [Makefile:35-37]() |
| `make test-plugins` | Runs tests for backend plugins [Makefile:39-41]() |
| `make test-gluon` | Runs tests for the Gluon frontend [Makefile:43-45]() |
| `make test-gsan` | Runs tests for the Global Memory Sanitizer [Makefile:51-53]() |
| `make test-regression` | Runs Python regression tests [Makefile:55-57]() |
| `make test-proton` | Runs tests for the Proton profiler [Makefile:70-75]() |
| `make docs` | Builds the project documentation [Makefile:141-142]() |

**Sources:** [Makefile:1-142](), [README.md:155-171]()

---

