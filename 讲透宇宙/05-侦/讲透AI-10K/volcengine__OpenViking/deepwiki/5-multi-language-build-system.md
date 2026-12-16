<!-- source: DeepWiki mcp.deepwiki.com · repo volcengine/OpenViking · page 5 Multi-Language Build System · fetched 2026-11-19 -->

# Multi-Language Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/_build.yml](.github/workflows/_build.yml)
- [.github/workflows/_codeql.yml](.github/workflows/_codeql.yml)
- [.github/workflows/_publish.yml](.github/workflows/_publish.yml)
- [.github/workflows/_test_full.yml](.github/workflows/_test_full.yml)
- [.github/workflows/_test_lite.yml](.github/workflows/_test_lite.yml)
- [.github/workflows/build-docker-image.yml](.github/workflows/build-docker-image.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/schedule.yml](.github/workflows/schedule.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [crates/ragfs-python/Cargo.toml](crates/ragfs-python/Cargo.toml)
- [openviking/pyagfs/__init__.py](openviking/pyagfs/__init__.py)
- [openviking/pyagfs/exceptions.py](openviking/pyagfs/exceptions.py)
- [openviking/storage/vectordb/utils/str_to_uint64.py](openviking/storage/vectordb/utils/str_to_uint64.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [tests/misc/test_abi3_packaging_config.py](tests/misc/test_abi3_packaging_config.py)
- [tests/misc/test_bot_dependency_compatibility.py](tests/misc/test_bot_dependency_compatibility.py)
- [tests/misc/test_docker_workflow_native_multiarch.py](tests/misc/test_docker_workflow_native_multiarch.py)
- [tests/misc/test_pyagfs_loader.py](tests/misc/test_pyagfs_loader.py)
- [tests/misc/test_root_docker_image_packaging.py](tests/misc/test_root_docker_image_packaging.py)
- [tests/parse/test_ast_extractor.py](tests/parse/test_ast_extractor.py)
- [tests/vectordb/test_str_to_uint64.py](tests/vectordb/test_str_to_uint64.py)
- [uv.lock](uv.lock)

</details>



OpenViking's build system orchestrates compilation and packaging across multiple programming languages primarily: Python, C++, and Rust. This multi-language architecture enables OpenViking to combine high-level AI orchestration with performant native components and cross-platform tooling. The build process is primarily coordinated via a custom `setuptools` build extension in Python that delegates to language-specific toolchains such as Cargo for Rust and CMake for C++.

This page provides a high-level overview of OpenViking’s multi-language build system, illustrating how the various language components interoperate and how the build orchestration is structured. Detailed build and architecture information for each language component is covered in the child pages:

- **Python Core and SDK**: See [Python Core and SDK](#5.1) — Python package structure, SDK architecture, and service layer.
- **C++ Vector Extensions**: See [C++ Vector Extensions](#5.2) — Native extension compilation with pybind11 and CMake.
- **Rust RAGFS/AGFS Layer**: See [Rust RAGFS/AGFS Layer](#5.3) — Core filesystem crates and Python bindings.
- **Rust CLI Tool**: See [Rust CLI Tool](#5.4) — `ov` CLI architecture and cross-platform binaries.
- **Build Orchestration**: See [Build Orchestration](#5.5) — Setup.py coordination, environment variables, and cross-compilation support.

---

## Build System Architecture

OpenViking uses a custom subclass of `setuptools.command.build_ext` named `OpenVikingBuildExt` [setup.py:110-182]() to control the build process. This class coordinates three main build stages:

1. **Rust CLI Tool** — Building the standalone `ov` command-line binary via Cargo.
2. **Rust RAGFS Python Bindings** — Building Rust Python extensions (`ragfs_python`) via maturin, for embedding the Rust RAGFS engine.
3. **C++ Vector Extensions** — Building high-performance native vector processing extensions using CMake and pybind11.

These stages run sequentially and their produced artifacts (binaries and native extensions) are copied into the Python package tree for inclusion during wheel packaging.

### Build System Component Hierarchy

```mermaid
graph TB
    subgraph "Build Entry Points"
        pip["`pip install openviking`"]
        setup_build["`python setup.py build`"]
        pyproject["`pyproject.toml`<br/>[build-system] configuration"]
    end
    
    subgraph "Setuptools Orchestration"
        setup_py["`setup.py`<br/>`setup()` call"]
        build_ext_class["`OpenVikingBuildExt` class<br/>(setup.py:110)"]
        run_method["`run()` method<br/>(setup.py:113-123)"]
    end
    
    subgraph "Build Stages"
        rust_cli_stage["`build_ov_cli_artifact()`<br/>(build ov CLI)"]
        ragfs_stage["`build_ragfs_python_artifact()`<br/>(Rust Python bindings)"]
        cpp_stage["`build_extension()`<br/>(C++ extension build)"]
    end
    
    subgraph "Toolchains"
        cargo_compiler["Cargo<br/>Rust compiler"]
        maturin_tool["maturin<br/>Rust-Python bindings"]
        cmake_compiler["CMake + gcc/g++<br/>C++ compiler"]
    end
    
    subgraph "Build Artifacts"
        ov_cli_bin["`ov` binary<br/> (openviking/bin/)"]
        ragfs_ext_lib["`ragfs_python.*`<br/>(openviking/lib/)"]
        cpp_ext_lib["`engine.abi3.*`<br/>(openviking/storage/vectordb/engine/)"]
    end
    
    pip --> pyproject
    setup_build --> pyproject
    pyproject --> setup_py
    setup_py --> build_ext_class
    build_ext_class --> run_method
    
    run_method --> rust_cli_stage
    run_method --> ragfs_stage
    run_method --> cpp_stage
    
    rust_cli_stage --> cargo_compiler
    ragfs_stage --> maturin_tool
    cpp_stage --> cmake_compiler
    
    cargo_compiler --> ov_cli_bin
    maturin_tool --> ragfs_ext_lib
    cmake_compiler --> cpp_ext_lib
```

**Sources:** [setup.py:110-123](), [Makefile:87-132](), [Dockerfile:3-17](), [pyproject.toml:1-88]()

---

## Build Process Flow

The build process in `OpenVikingBuildExt.run()` (setup.py) executes the three key stages in order:

```mermaid
graph LR
    subgraph "Stage 1: Rust CLI Build"
        precheck["Check OV_PREBUILT_BIN_DIR / OV_SKIP_OV_BUILD"]
        cargo_build["Run `cargo build --release` with Rust >=1.91.1"]
        ov_cli_artifact["Produce `ov` binary<br/>openviking/bin/ov"]
    end

    subgraph "Stage 2: RAGFS Python Bindings"
        maturin_build["Run `maturin build --release`"]
        ragfs_artifact["Produce `ragfs_python.*`<br/>Python extension"]
    end
    
    subgraph "Stage 3: C++ Vector Extensions"
        cmake_config["Configure CMake with Python and pybind11 paths"]
        cmake_build["Build C++ vector engine with C++17 compiler"]
        cpp_artifact["Produce `engine.abi3.*`<br/>Python extension"]
    end
    
    precheck --> cargo_build
    cargo_build --> ov_cli_artifact
    ov_cli_artifact --> maturin_build
    maturin_build --> ragfs_artifact
    ragfs_artifact --> cmake_config
    cmake_config --> cmake_build
    cmake_build --> cpp_artifact
```

- The Rust CLI `ov` binary supports cross-compilation via environment variable `CARGO_BUILD_TARGET`.
- The Rust RAGFS Python bindings rely on `maturin` for building and packaging.
- The C++ extensions require a modern C++ compiler (GCC >=9 or Clang >=11) and CMake (>=3.15).

**Sources:** [setup.py:110-182](), [Makefile:70-88](), [Dockerfile:3-17]()

---

## Language Component Overview and Roles

OpenViking combines multiple languages chosen for their specific strengths:

| Language | Component(s)                          | Primary Role                                   | Build Output                           |
|----------|-------------------------------------|-----------------------------------------------|--------------------------------------|
| **Python** | Core SDK, API server, AI integration | High-level orchestration, SDK, server framework | Pure Python `.py` and `.pyd` extensions |
| **Rust** | `ov` CLI tool; RAGFS filesystem bindings | Fast CLI utility; embedded filesystem engine    | `ov` binary; `ragfs_python.*` Python bindings |
| **C++**  | Vector processing engine             | High-performance vector search and storage     | Python native extensions `.abi3.so` / `.pyd` |
| **Go**   | AGFS distributed file storage (external) | Lightweight server for storage backends          | Separate `agfs-server` binary (covered in other docs) |

### Integration of Artifacts into Python Package

OpenViking bundles native binaries and extensions into the Python wheel package under controlled paths:

```mermaid
graph TB
    subgraph "Python Package Distribution"
        py_source["Python Source<br/>openviking/**/*.py"]
        prompts["Prompt YAMLs<br/>prompts/templates/**/*.yaml"]
        ragfs_lib["RAGFS Rust extension<br/>openviking/lib/ragfs_python.*"]
        cpp_ext["C++ Vector Engine extension<br/>openviking/storage/vectordb/engine/engine.abi3.*"]
        ov_cli_bin["Rust CLI binary<br/>openviking/bin/ov (or ov.exe)"]
    end
    
    py_source --> openviking_wheel["Python Wheel Distribution"]
    prompts --> openviking_wheel
    ragfs_lib --> openviking_wheel
    cpp_ext --> openviking_wheel
    ov_cli_bin --> openviking_wheel
```

- The Rust CLI tool `ov` is installed as a binary executable under `openviking/bin/`.
- The Rust filesystem bindings (`ragfs_python.*`) reside in `openviking/lib/`.
- The C++ vector engine extensions compile as stable ABI3 extensions in the `storage/vectordb/engine/` folder.
- All are included in the final Python wheel for convenient installation.

**Sources:** [setup.py:125-140](), [Dockerfile:20-66](), [pyproject.toml:221-231]()

---

## Build Orchestration Details

### Artifact Validation

Each build stage verifies presence of required output artifacts, failing early if missing. The `_run_stage_with_artifact_checks` helper method enforces this [setup.py:141-157]().

### Environment Variables for Build Customization

The build can be customized or partially skipped using environment variables:

| Env Variable          | Purpose                                                         | Relevant Code Reference                          |
|----------------------|-----------------------------------------------------------------|-----------------------------------------------|
| `OV_PREBUILT_BIN_DIR` | If set, use pre-built binaries from this directory, skipping build steps | `build_ov_cli_artifact()` [setup.py:186-197]() |
| `OV_SKIP_OV_BUILD`    | Skip building the `ov` CLI if true                              | [setup.py:198-205]()                           |
| `CARGO_BUILD_TARGET`  | Cross-compilation target triple for Rust builds                 | [setup.py:218-221]()                           |
| `OV_SKIP_CPP_BUILD`   | Skip the C++ vector extension compilation                       | [setup.py:118-123]()                           |
| `UV_LOCK_STRATEGY`    | Controls `uv` dependency lock file handling for builds          | [Dockerfile:67-91]()                           |

### Continuous Integration and Containerized Builds

- The `Dockerfile` uses multi-stage builds combining Rust toolchain, Node.js for Web Studio, and Python environment setup to create reproducible builds of all native components [Dockerfile:3-70]().
- The Rust CLI tool requires Rust 1.91.1 or higher as validated in the Docker build [Dockerfile:5]() and Makefile [Makefile:11-11]().
- The CI workflows use `_build.yml` as a reusable GitHub Actions workflow for building multi-platform wheels using this build system [release.yml:43-55](), [_build.yml:1-180]().

**Sources:** [setup.py:100-182](), [Dockerfile:1-130](), [Makefile:70-88](), [release.yml:45-55]().

---

## Summary

OpenViking's multi-language build system is designed to tightly integrate four core language components essential for its functionality:

- **Python** for AI orchestration, service layer, SDK, and API endpoints.
- **Rust** for both rapid CLI tooling (`ov`) and embedding the RAGFS filesystem engine via Python bindings.
- **C++** for performance-critical vector database extensions accessed from Python.
- **Go** (documented elsewhere) serves as an optional external AGFS server for scalable distributed storage.

Build orchestration uses a custom Python setuptools extension (`OpenVikingBuildExt`) coordinating invocations to Cargo, maturin, and CMake toolchains with validation of produced artifacts. Containerized builds and pinned dependency locks (`uv.lock`) ensure repeatable, cross-platform builds.

This hybrid architecture balances rapid development and performance, enabling OpenViking to deliver a powerful AI-native context database with stable binary packaging for Python users.

For complete details on building and the internal structure of each language component, please consult the dedicated child pages linked above.

---

**Sources:**  
[setup.py:1-182](), [Makefile:70-88](), [pyproject.toml:1-88](), [Dockerfile:1-130](), [uv.lock:1-18](), [release.yml:45-55](), [openviking/pyagfs/__init__.py:51-69](), [openviking/pyagfs/__init__.py:101-128]()

---

