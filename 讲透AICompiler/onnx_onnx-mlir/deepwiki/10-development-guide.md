<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx-mlir · page 10 Development Guide · fetched 2026-11-17 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CODING_PRACTICE.md](CODING_PRACTICE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MLIR.cmake](MLIR.cmake)
- [README.md](README.md)
- [docs/ConstPropagationPass.md](docs/ConstPropagationPass.md)
- [docs/Workflow.md](docs/Workflow.md)
- [src/Builder/CMakeLists.txt](src/Builder/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Conversion/KrnlToLLVM/CMakeLists.txt](src/Conversion/KrnlToLLVM/CMakeLists.txt)
- [src/Dialect/Krnl/CMakeLists.txt](src/Dialect/Krnl/CMakeLists.txt)
- [src/Interface/CMakeLists.txt](src/Interface/CMakeLists.txt)
- [utils/install-mlir.sh](utils/install-mlir.sh)
- [utils/mlirAffine2cpp.py](utils/mlirAffine2cpp.py)
- [utils/testing/dim_param.py](utils/testing/dim_param.py)

</details>



This development guide provides a high-level overview of practical workflows, build processes, contribution guidelines, debugging tools, and CI/CD infrastructure for developers working on ONNX-MLIR. As a parent page, this document summarizes core concepts and links to dedicated child pages for deep technical details.

## Building ONNX-MLIR

Building ONNX-MLIR requires a two-phase build process: first, building the required LLVM/MLIR infrastructure from a specific pinned commit, and second, configuring and building ONNX-MLIR itself with dependencies like protobuf and `third_party/onnx`. 

Prerequisites include Python >= 3.11, Clang >= 18.1.3, Protobuf >= 33.5, CMake >= 3.26.0, and Make >= 4.3 or Ninja >= 1.10.2 [README.md:51-58] (with Java 21 optional for JNI support). Supported development environments include native setups on Linux, macOS, and Windows, as well as containerized Docker and devcontainer environments.

For step-by-step build instructions, prerequisite setup, MLIR dependency management, standalone builds, and Docker environments, see [Building ONNX-MLIR](#10.1).

```mermaid
graph TB
    subgraph "Code Entity Space"
        CLONE["utils/clone-mlir.sh"]
        INSTALL_MLIR["utils/install-mlir.sh"]
        ROOT_CMAKE["CMakeLists.txt"]
        MLIR_CMAKE["MLIR.cmake"]
        SRC_CMAKE["src/CMakeLists.txt"]
        BIN["onnx-mlir (Executable)"]
    end

    subgraph "Natural Language Space"
        P1["Phase 1: Build LLVM/MLIR"]
        P2["Phase 2: Configure & Build ONNX-MLIR"]
        EXE["Generate Compiler Binary"]
    end

    P1 --> CLONE
    CLONE --> INSTALL_MLIR
    INSTALL_MLIR --> P2
    P2 --> ROOT_CMAKE
    ROOT_CMAKE --> MLIR_CMAKE
    MLIR_CMAKE --> SRC_CMAKE
    SRC_CMAKE --> BIN
    BIN --> EXE
```

Sources: [README.md:48-78](), [CMakeLists.txt:4-16](), [MLIR.cmake:13-41]()

## Adding New Operations

Implementing support for new ONNX operations involves defining the operation using TableGen specifications, implementing shape inference interfaces, writing canonicalization and rewrite patterns, and lowering the high-level constructs down to the Krnl dialect. Supported operation statuses are tracked via documentation generators.

For a comprehensive guide on implementing TableGen definitions, shape inference classes, canonicalization rules, lowering strategies, and documentation generation, see [Adding New Operations](#10.2).

```mermaid
graph LR
    subgraph "Code Entity Space"
        TD["*.td (TableGen Definitions)"]
        TBLGEN["mlir-tblgen"]
        GEN_PY["utils/documentOps.py"]
        SUP_OPS["docs/SupportedONNXOps-cpu.md"]
    end

    subgraph "Natural Language Space"
        DEF["Define Operation Spec"]
        GEN["Generate Code & Headers"]
        DOC["Update Supported Ops"]
    end

    DEF --> TD
    TD --> TBLGEN
    TBLGEN --> GEN
    GEN --> GEN_PY
    GEN_PY --> SUP_OPS
```

Sources: [MLIR.cmake:87-125](), [CONTRIBUTING.md:15-26]()

## Codebase Organization and Build System

The ONNX-MLIR codebase is structured into modular directories under `src/`, covering dialects, conversion passes, optimization transformations, runtime support, and compiler drivers. The build system is driven by CMake and relies heavily on custom macros defined in `MLIR.cmake` for generating TableGen files, custom dialects, and library targets.

For a detailed walkthrough of the directory hierarchy, CMake targets, `MLIR.cmake` helper macros, library versioning, and target bindings, see [Codebase Organization and Build System](#10.3).

```mermaid
graph TB
    subgraph "Code Entity Space"
        ROOT_CM["CMakeLists.txt"]
        MLIR_CM["MLIR.cmake"]
        SRC_CM["src/CMakeLists.txt"]
        BUILDER_DIR["src/Builder/CMakeLists.txt"]
        KRNL_DIR["src/Dialect/Krnl/CMakeLists.txt"]
        OM_BUILDER["OMBuilder (Library Target)"]
        OM_KRNL["OMKrnlOps (Library Target)"]
        OM_EXEC["onnx-mlir (Executable Target)"]
    end

    subgraph "Natural Language Space"
        CFG["Configure Root Project"]
        MACRO["Process MLIR Macros"]
        TARGETS["Build Subdirectories & Libraries"]
        LINK["Link Executable"]
    end

    CFG --> ROOT_CM
    ROOT_CM --> MLIR_CM
    MLIR_CM --> SRC_CM
    SRC_CM --> BUILDER_DIR
    SRC_CM --> KRNL_DIR
    BUILDER_DIR --> OM_BUILDER
    KRNL_DIR --> OM_KRNL
    OM_BUILDER --> OM_EXEC
    OM_KRNL --> OM_EXEC
```

Sources: [CMakeLists.txt:1-173](), [MLIR.cmake:1-141](), [src/CMakeLists.txt:1-39](), [src/Builder/CMakeLists.txt:7-20]()

## Debugging and Diagnostic Tools

Debugging model compilation and execution issues requires specialized tooling. Developers can leverage utilities such as `RunONNXModel.py`, `CheckONNXModel.py`, and pass isolation utilities to debug numerical discrepancies, profile execution via instrumentation, and analyze SIMD vectorization behaviors.

For documentation on numerical debugging, profiling, instrumentation, pass isolation utilities, and location tracking, see [Debugging and Diagnostic Tools](#10.4).

```mermaid
graph TB
    subgraph "Code Entity Space"
        RUN_MODEL["RunONNXModel.py"]
        CHECK_MODEL["CheckONNXModel.py"]
        ISOLATE["IsolatePass Utility"]
        INSTRUMENT["KrnlInstrument.cpp"]
    end

    subgraph "Natural Language Space"
        EXEC["Execute Model & Validate"]
        NUM["Debug Numerical Errors"]
        PASS_DEBUG["Isolate Compiler Passes"]
        PROF["Profile & Instrument Code"]
    end

    EXEC --> RUN_MODEL
    NUM --> CHECK_MODEL
    PASS_DEBUG --> ISOLATE
    PROF --> INSTRUMENT
```

Sources: [src/Conversion/KrnlToLLVM/KrnlInstrument.cpp:1-22](), [src/CMakeLists.txt:41-45]()

## CI/CD Infrastructure

ONNX-MLIR uses automated continuous integration pipelines across multiple platforms—including GitHub Actions, CircleCI, Azure Pipelines, and Jenkins buildbots—to ensure cross-platform correctness, test suite execution, docker image publishing, and LLVM watch automation.

For details on workflow definitions, Jenkins buildbot scripts, caching strategies, docker image publishing, and pipeline configurations, see [CI/CD Infrastructure](#10.5).

```mermaid
graph TB
    subgraph "Code Entity Space"
        CIRCLE_CFG[".circleci/config.yml"]
        AZURE_CFG[".azure-pipelines/Windows-CI.yml"]
        MAC_ACTION[".github/workflows/macos-amd64-build.yml"]
        INSTALL_SH["utils/install-mlir.sh"]
    end

    subgraph "Natural Language Space"
        CI_LINUX["CircleCI Linux Build"]
        CI_WIN["Azure Pipelines Windows CI"]
        CI_MAC["GitHub Actions macOS CI"]
        CACHE["Cache MLIR Artifacts"]
    end

    CI_LINUX --> CIRCLE_CFG
    CI_WIN --> AZURE_CFG
    CI_MAC --> MAC_ACTION
    CIRCLE_CFG --> INSTALL_SH
    AZURE_CFG --> INSTALL_SH
```

Sources: [README.md:9-16](), [.circleci/config.yml:1-78](), [utils/install-mlir.sh:1-3]()

---

