<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx · page 8 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.lintrunner.toml](.lintrunner.toml)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/ONNXConfig.cmake.in](cmake/ONNXConfig.cmake.in)
- [cmake/ONNXConfigVersion.cmake.in](cmake/ONNXConfigVersion.cmake.in)
- [cmake/Utils.cmake](cmake/Utils.cmake)
- [cmake/external/googletest.cmake](cmake/external/googletest.cmake)
- [cmake/summary.cmake](cmake/summary.cmake)
- [cmake/unittest.cmake](cmake/unittest.cmake)
- [docs/CIPipelines.md](docs/CIPipelines.md)
- [pixi.lock](pixi.lock)
- [pixi.toml](pixi.toml)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-lintrunner.txt](requirements-lintrunner.txt)
- [requirements-release_test.txt](requirements-release_test.txt)

</details>



This page documents the high-level architecture of the CMake-based build system and Python packaging infrastructure used in the ONNX repository. ONNX utilizes a dual C++ and Python build architecture coordinated via CMake [CMakeLists.txt:1-4](), `scikit-build-core` [pyproject.toml:5-7](), and environment managers like `pixi` [pixi.toml:5-10](). 

The build system handles protocol buffer code generation, C++ library compilation, Python extension binding via `nanobind`, compiler hardening, and multi-platform packaging. 

```mermaid
graph TD
    subgraph "Build Orchestration"
        A1["pyproject.toml"] -->|Configures| B1["scikit_build_core.build"]
        A2["CMakeLists.txt"] -->|Coordinates| B2["cmake/Utils.cmake"]
    end

    subgraph "Code Generation & Compilers"
        C1["onnx/gen_proto.py"] -->|Generates| D1["Proto Sources"]
        C2["CMake CXX Standard"] -->|Compiles| D2["onnx Target Library"]
    end

    subgraph "Python Integration"
        E1["nanobind"] -->|Exports| F1["onnx_cpp2py_export"]
        E2["sbom.cdx.json"] -->|Embeds SBOM| F2["Wheel Packaging"]
    end

    B1 --> C2
    B2 --> D2
    D2 --> F1
```
Sources: [CMakeLists.txt:1-4](), [pyproject.toml:5-7](), [cmake/Utils.cmake:3-32](), [pixi.toml:5-10]()

---

## 8.1. CMake Build Configuration

The core C++ configuration is anchored by `CMakeLists.txt`, which establishes minimum version requirements (`CMake 3.26+`), policy settings, and configurable feature flags [CMakeLists.txt:2-56](). CMake options control features such as traditional ML support (`ONNX_ML`) [CMakeLists.txt:63-70](), compiler warnings as errors (`ONNX_WERROR`) [CMakeLists.txt:44](), code coverage (`ONNX_COVERAGE`) [CMakeLists.txt:45](), and OpenSSF-compliant compiler hardening via `cmake/Utils.cmake` [cmake/Utils.cmake:34-138](). Configuration summaries are emitted via `cmake/summary.cmake` [cmake/summary.cmake:1-90]().

For detailed documentation on configuration flags, hardening policies, and targets, see [CMake Build Configuration](#8.1).

Sources: [CMakeLists.txt:2-70](), [cmake/Utils.cmake:34-138](), [cmake/summary.cmake:1-90]()

---

## 8.2. Protocol Buffer Code Generation

ONNX relies heavily on Protocol Buffers to represent models, graphs, and nodes. The build pipeline invokes `gen_proto.py` to translate `.proto` definitions into generated C++ headers/sources and Python modules, supporting conditional compilation paths and proto3 verification options (`ONNX_VERIFY_PROTO3`) [CMakeLists.txt:72-79](), [pixi.toml:32-34]().

For detailed documentation on protobuf code generation scripts, custom protoc execution, and target integration, see [Protocol Buffer Code Generation](#8.2).

Sources: [CMakeLists.txt:72-79](), [pixi.toml:32-34]()

---

## 8.3. Python Extension Building

Python bindings and extension modules are packaged using `scikit-build-core` as specified in `pyproject.toml` [pyproject.toml:5-7](). The build workflow compiles high-performance C++ bindings using `nanobind` [pixi.toml:90]() into the `onnx_cpp2py_export` module while targeting stable ABI features (`ABI3`) for cross-version Python wheel compatibility [pyproject.toml:49]().

For detailed documentation on extension targets, packaging metadata, and `scikit-build-core` integration, see [Python Extension Building](#8.3).

Sources: [pyproject.toml:5-7](), [pyproject.toml:49](), [pixi.toml:90]()

---

## 8.4. Platform-Specific Build Configuration

ONNX compiles across diverse operating systems and target environments. Build logic accommodates Linux `manylinux` container standards [pyproject.toml:102-105](), Windows MSVC runtime selection (`ONNX_USE_MSVC_STATIC_RUNTIME`) [CMakeLists.txt:57-59](), macOS `universal2` architectures [pyproject.toml:106-108](), and WebAssembly/Pyodide (`cp314-pyodide_wasm32`) [pyproject.toml:95-96]().

For detailed documentation on platform-specific toolchains, deployment targets, and cross-compilation quirks, see [Platform-Specific Build Configuration](#8.4).

Sources: [CMakeLists.txt:57-59](), [pyproject.toml:95-108]()

---

## 8.5. Dependency Management and Requirements

Dependencies are specified through `pyproject.toml` [pyproject.toml:23-28]() and managed across environments via `pixi.toml` [pixi.toml:5-10](). Software supply chain transparency is enforced via an embedded Software Bill of Materials (`sbom.cdx.json`), queried programmatically in CMake via `sbom_get_dep` helpers [cmake/Utils.cmake:3-32](), alongside automated updates via Dependabot and Renovate [docs/CIPipelines.md:46]().

For detailed documentation on requirement files, lockfiles, SBOM generation, and vulnerability scanning, see [Dependency Management and Requirements](#8.5).

Sources: [pyproject.toml:23-28](), [pixi.toml:5-10](), [cmake/Utils.cmake:3-32](), [docs/CIPipelines.md:46]()

---

